"""Per-occurrence mesh and contact review. Run on the saved GUI snapshot, or supply --viewer."""
from itertools import product
import bpy, bmesh, sys, math, re, json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
viewer='--viewer' in sys.argv
def scene(name,asset):
    if not viewer:return bpy.data.scenes[name]
    assert bpy.app.background and not bpy.data.filepath
    s=bpy.data.scenes.new(name)
    bpy.context.window.scene=s
    bpy.ops.import_scene.gltf(filepath=str(Path.cwd()/('dist/assets/'+asset+'.glb')))
    return s
s=scene('BR | Brake survey','suspension')
body=scene('BR | Surface review','structure')
frame=scene('BR | Mount survey','frames')
for a in (s,body,frame): a.view_layers[0].update()
def wheel(o):
    return o.get('layer')=='wheel' and not re.search(r'\.(rotor|disc\.shadow|wear\d+|caliper)$',o['occurrence'])
linked="--linked" in sys.argv
lookup={o["occurrence"]:o for o in s.objects}
if linked:
    variant=scene("BR | Linkage study","motion")
    variant.view_layers[0].update()
    lookup.update({o["occurrence"]:o for o in variant.objects})
items=list(lookup.values())+[o for o in body.objects if wheel(o)]
fixed=[o for o in frame.objects]+[o for o in body.objects if o.get('layer')=='shell']
geo={};result={}
def build(o):
    if o not in geo:
        m=o.data
        verts=[(o.matrix_world@v.co)*1000 for v in m.vertices]
        m.calc_loop_triangles()
        fs=[tuple(f.vertices) for f in m.loop_triangles]
        geo[o]=(BVHTree.FromPolygons(verts,fs,all_triangles=True),verts,fs)
    return geo[o]
def box(o):
    a=[o.matrix_world@V(v)*1000 for v in o.bound_box]
    return [(min(v[i] for v in a),max(v[i] for v in a)) for i in range(3)]
boxes={o:box(o) for o in items+fixed}
def name(o):return o['occurrence']
def candidate(a,b):
    return all(u<=q+2 and p<=v+2 for (u,v),(p,q) in zip(boxes[a],boxes[b]))
def views(o,tree,vs):
    # Isolate and project the part along 6 face, 12 edge and 8 corner directions.
    # Rays through triangle centers supplement the grid for narrow and hollow parts.
    c=V([(a+b)*.5 for a,b in boxes[o]])
    width=V([b-a for a,b in boxes[o]]).length*1.04
    directions=[V(v).normalized() for v in product([-1,0,1],repeat=3) if any(v)]
    m=o.data
    probes=[o.matrix_world@m.polygons[i].center*1000 for i in range(0,len(m.polygons),max(1,len(m.polygons)//23))]
    counts=[];back=0
    for d in directions:
        u=d.orthogonal().normalized()*width/9
        v=d.cross(u)
        count=0
        for p in probes+[c+u*i+v*j for i in range(-4,5) for j in range(-4,5)]:
            pt,n,idx,dist=tree.ray_cast(p+d*width,-d,2*width)
            if idx is not None:
                count+=1
                if d.dot(n)<-.005:back+=1
        counts.append(count)
    return counts,back
for o in items:
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    tree,vs,fs=build(o)
    pairs=tree.overlap(tree)
    bad=sum(1 for i,j in pairs if i<j and not set(fs[i])&set(fs[j]) and not any((vs[u]-vs[v]).length<.001 for u in fs[i] for v in fs[j]))
    result[name(o)]=dict(group=o.get('part','wheel'),boundary=sum(e.is_boundary for e in bm.edges),nonmanifold=sum(not(e.is_boundary or e.is_manifold) for e in bm.edges),degenerate=sum(f.calc_area()<1e-15 for f in bm.faces),selfPairs=bad,intersects=[],near=[])
    if '--angles' in sys.argv:
        counts,back=views(o,tree,vs)
        result[name(o)].update(projections=counts,reverseRays=back,
            winding=sum(not e.is_contiguous for e in bm.edges),
            volume=round(bm.calc_volume(signed=True)*1e9,7))
    bm.free()
for i,o in enumerate(items):
    a,vs,fa=build(o)
    for ob in items[i+1:]+fixed:
        if not candidate(o,ob):continue
        b,ws,fb=build(ob)
        if a.overlap(b):kind='intersects'
        elif any(b.find_nearest(p,2)[0] is not None for p in vs) or any(a.find_nearest(p,2)[0] is not None for p in ws):kind='near'
        else:continue
        result[name(o)][kind].append(name(ob))
        if name(ob) in result:result[name(ob)][kind].append(name(o))
assert len(result)==len(items)
for key in ['boundary','nonmanifold','degenerate','selfPairs']:
    print(key,sum(1 for m in result.values() if m[key]))
print('isolated',sum(not (m['near'] or m['intersects']) for m in result.values()))
print('reviewed',len(items),len(fixed))
Path(('.work/motion/' if linked else '.work/')+('viewer-' if viewer else '')+'contacts.json').write_text(json.dumps(result,indent=1))
# Connectivity at the occurrence level. Look for whole disconnected groups as
# well as single floating parts. A near contact is a candidate, not a fastening.
visited=set()
free=[]
for label in result:
    if label in visited:continue
    stack=[label];connected=set();support=set()
    while stack:
        node=stack.pop()
        if node not in result:support.add(node);continue
        if node in connected:continue
        connected.add(node)
        stack.extend(result[node]['intersects']+result[node]['near'])
    visited.update(connected)
    if not support:free.append(sorted(connected))
print('unsupported groups',len(free),[g[:2] for g in free][:8])
if '--angles' in sys.argv:
    print('angle checks',sum(len(m['projections']) for m in result.values()),'zero ray hits',sum(m['projections'].count(0) for m in result.values()),'reverse hits',sum(m['reverseRays'] for m in result.values()))
assert len(items)==(1499 if linked else 1490)
assert not free
assert not any(m['boundary'] or m['nonmanifold'] or m['selfPairs'] or m['degenerate'] for m in result.values())
if '--angles' in sys.argv:
    flagged=[k for k,m in result.items() if m['winding'] or m['volume']<=0 or not min(m['projections'])]
    print('winding, volume or visibility flags',len(flagged),flagged[:8])
    assert not flagged
