"""Isolated EZ36D case fit study. Run in Blender 4.5 background with factory startup."""
import bpy, bmesh, json, math
from mathutils import Vector
from pathlib import Path
from math import pi, cos, sin

ROOT=Path(__file__).resolve().parents[2]
assert bpy.app.background, 'Run this isolated build in a background Blender process'
ref=json.loads((ROOT/'crank-reference.json').read_text())
v={k:e['value'] for k,e in ref['values'].items()}
pitch=v['pinPitchMM']
deck=v['deckMM']
floor=v['linerStartMM']
rb=v['boreMM']/2
mains=[(i-3)*pitch for i in range(7)]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | Section study'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
with bpy.data.libraries.load(str(ROOT/'blender/systems/EngineExterior.blend')) as (source, dest):
    dest.materials=[m for m in source.materials if m in ('EZ36 / Cast aluminium','EZ36 / Ground steel','EZ36 / Milled deck')]
alloy,steel,cut=[bpy.data.materials['EZ36 / '+k] for k in ('Cast aluminium','Ground steel','Milled deck')]
parts=[]
import sys
blank='--case-blank' in sys.argv
ported={} if blank or '--uncut' in sys.argv else json.loads((ROOT/'.work/station06/passages.json').read_text())['solids']

if ported:
    ported.update(json.loads((ROOT/'.work/station06/rear.json').read_text()))

def loft(rows,loop=False):
    size=len(rows[0])
    faces=[] if loop else [list(reversed(range(size))),list(range(size*(len(rows)-1),size*len(rows)))]
    for j in range(len(rows) if loop else len(rows)-1):
        for i in range(size):
            a,b=j*size,((j+1)%len(rows))*size
            q=(i+1)%size
            faces.append((a+i,a+q,b+q,b+i))
    mesh=bpy.data.meshes.new('Casting')
    mesh.from_pydata([Vector(p)*.001 for row in rows for p in row],[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    o=bpy.data.objects.new('Casting',mesh)
    scene.collection.objects.link(o)
    return o

def bore(axis,lo,hi,p,q,r,segments=64):
    ring=[(p+r*cos(2*pi*i/segments),q+r*sin(2*pi*i/segments)) for i in range(segments)]
    return loft([[(t,a,b) if axis=='X' else (a,t,b) for a,b in ring] for t in (lo,hi)])

def remove(o,tool):
    mod=o.modifiers.new('Cut','BOOLEAN')
    mod.solver='EXACT'
    mod.operation='DIFFERENCE'
    mod.object=tool
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)

def finish(o,key,label,mat,source,basis):
    if ported and key in ('casting','deck'):
        name='ez.'+side+('.deck' if key=='deck' else '.crankcase')
        points,faces=ported[name]
        if key=='casting':
            # Staged GLB vertices have already been rounded to float metres.
            # Restore the nominal pan datum before the same single mm-to-m
            # conversion used by the ten seals and the continuous bead.
            points=[(x,y,-106.0 if abs(z+106.0)<.00003 else z) for x,y,z in points]
        o.data.clear_geometry()
        o.data.from_pydata([Vector(p)*.001 for p in points],[],faces)
        o.data.update()
        basis+=' Reconstructed coolant and lubrication cavities.'
    o.name=o.data.name='case06.'+side+'.'+key
    o.data.materials.append(mat)
    for k,x in dict(occurrence=o.name,part=label,feature=side+' bank',channel=side,
                    confidence='E',basis=basis,drawing=source,finish=mat.name,
                    phase06=True,groupID='section').items(): o[k]=x
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.00000015)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print(o.name,len(bm.faces),bm.calc_volume(signed=True),[(tuple(e.verts[0].co),len(e.link_faces)) for e in bm.edges if not e.is_manifold][:5])
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
    assert min(f.calc_area() for f in bm.faces)>1.e-15,o.name
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.48
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    uv=o.data.uv_layers.new(name='Case surface')
    for f in o.data.polygons:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        for i in f.loop_indices:
            p=o.data.vertices[o.data.loops[i].vertex_index].co
            uv.data[i].uv=(p[(axis+1)%3]/.148,p[(axis+2)%3]/.148)
    parts.append(o)

# ME-03430/31. Retain the previous deck height and outer envelope. The seven
# webs, oblong bays, liner depth, fastener seats and port reliefs are a fit model.
for side,k in [('LH',1),('RH',-1)]:
    bank=[(c['n'],(c['n']-3.5)*pitch) for c in ref['cylinders'] if c['bank']==side]
    shape=[(0,-106),(125,-106),(146,-94),(192,-74),(192,69),(149,81),(134,94),(65,94),(52,106),(0,106)]
    block=loft([[(k*x,y,z) for x,z in shape] for y in (-181,181)])
    # Seven 15 mm-wide bearing saddles. A relieved center passage through
    # the webs leaves the split main bearing housings at the crank axis.
    remove(block,bore('Y',-183,183,0,0,34.04,128))
    remove(block,bore('Y',155.5,183,0,0,40,128))
    bays=[(-165,mains[0]-7.5)]+[(a+7.5,b-7.5) for a,b in zip(mains,mains[1:])]+[(mains[-1]+7.5,165)]
    # Narrow the #7 saddle between the opposed thrust faces.
    bays[-2]=(bays[-2][0],mains[-1]-6.5)
    bays[-1]=(mains[-1]+6.5,bays[-1][1])
    for a,b in bays:
        outline=[(-3,-92),(60,-92),(74,-84),(86,-72),(86,70),(73,83),(50,91),(-3,91)]
        remove(block,loft([[(k*x,y,z) for x,z in outline] for y in (a,b)]))
    # Case bolt cuts are asymmetric. Generate a closed blank for passages.py
    # so the old counterbores never survive inside the LH bank.
    deckform=[(-180,-56),(-159,-74),(159,-74),(180,-50),(180,48),(159,72),(-159,72),(-180,48)]
    face=loft([[(k*x,y,z) for y,z in deckform] for x in (192,deck)])
    for n,y in bank:
        # The cut continues inboard to relieve the estimated slipper skirt.
        remove(block,bore('X',47*k,205*k,y,0,48.93,192))
        remove(face,bore('X',188*k,205*k,y,0,48.93,192))
        # Keep the 92 mm inscribed circle through the full polygonal bore.
        # 192 facets, matching the socket, independent of piston tessellation.
        rings=[]
        for x,r in [(floor,48.93),(deck,48.93),(deck,rb/cos(pi/192)),(floor,rb/cos(pi/192))]:
            # Keep the thrust sides long and scallop the two pin-facing edges.
            def edge(t):
                if x != floor: return x
                a=max(0,min(1,(abs(cos(t))-.46)/.23))
                return floor+7*a*a*(3-2*a)
            rings.append([(k*edge(i*pi/96),y+r*cos(i*pi/96),r*sin(i*pi/96)) for i in range(192)])
        liner=loft(rings,True)
        liner['cylinder']=n
        finish(liner,'liner.'+str(n),'Liner #'+str(n),steel,'ME-03430',
               '92 mm nominal bore. Estimated 124 mm depth, relieved locally to 117 mm. ME-00586 and 104-H6 photo 221.')
    for y in [bank[0][1]-42,bank[0][1]+pitch,bank[1][1]+pitch,bank[2][1]+42]:
        for z in (-46.45,46.45):
            remove(face,bore('X',189*k,206*k,y,z,5.55,32))
            remove(block,bore('X',131*k,206*k,y,z,5.55,32))
    finish(block,'casting','Hollow crankcase',alloy,'ME-03431',
           'Seven saddles. Six alternating bottom openings per ME-03422 and 104-H6 photos 210, 215 and 221. RH access and LH blind holes per ME-03430–32. Openings, pan supports, bore sizes and depth estimated.')
    if ported:
        points,faces=ported['ez.'+side+'.journal.insert']
        obj=bpy.data.objects.new('M7',bpy.data.meshes.new('M7'))
        scene.collection.objects.link(obj)
        obj.data.from_pydata([Vector(p)*.001 for p in points],[],faces)
        obj.data.update()
        finish(obj,'journal.insert','Cast-in iron · M7',steel,'ME-04340',
               'Sintered iron cast into the rear web. Fitted contour, finish and keys estimated. Stays with the bank.')
    finish(face,'deck','Deck face',cut,'ME-03430','202 mm from the crank axis. Estimated outline and holes.')
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
assert len(parts)==(12 if ported else 10)
bpy.ops.outliner.orphans_purge(do_recursive=True)
out=ROOT/('.work/station06/case-blank.glb' if blank else 'dist/assets/ez36-case.glb')
bpy.ops.export_scene.gltf(filepath=str(out),use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
if not blank:bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/EngineCase.blend'),compress=True)
print('Phase 06 case',len(parts),'meshes')
