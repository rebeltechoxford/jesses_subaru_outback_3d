"""Replay linked motions against the authored triangle data and fresh GLB imports."""
from pathlib import Path
import bpy, math, json, sys
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
root=Path.cwd()
viewer='--viewer' in sys.argv
if viewer:
    # Independent check of the exported triangle meshes in an empty background process.
    assert bpy.app.background and not bpy.data.filepath
    def load(name,count):
        scene=bpy.data.scenes.new(name)
        bpy.context.window.scene=scene
        bpy.ops.import_scene.gltf(filepath=str(root/('dist/assets/'+name+'.glb')))
        assert len(scene.objects)==count and all('occurrence' in o for o in scene.objects)
        return scene
    body=load('structure',641)
    structure=load('frames',906)
    s=load('suspension',1350)
    variant=load('motion',121)
else:
    assert Path(bpy.data.filepath)==root/'.work/motion/source.blend'
    body=bpy.data.scenes['BR | Surface review']
    structure=bpy.data.scenes['BR | Mount survey']
    s=bpy.data.scenes['BR | Brake survey']
    variant=bpy.data.scenes['BR | Linkage study']
for scene in [body,structure,s,variant]:scene.view_layers[0].update()
W={o['occurrence']:o for o in body.objects if o.get('layer')=='wheel'}
G={o['occurrence']:o for o in [*s.objects,*variant.objects]}
assert len(G)==1359
F={o['occurrence']:o for o in structure.objects}
def geo(items):
    vs=[];fs=[];names=[]
    for o in items:
        n=len(vs)
        vs.extend([o.matrix_world@v.co for v in o.data.vertices])
        fs.extend([tuple(n+j for j in p.vertices) for p in o.data.polygons])
        names.extend([o['occurrence']]*len(o.data.polygons))
    assert vs
    return vs,fs,names
def bvh(g,T=None):
    vs,fs,names=g
    return (BVHTree.FromPolygons([T@v for v in vs] if T else vs,fs),names)
def hits(a,b):
    return sorted({b[1][j] for i,j in a[0].overlap(b[0])})

report=json.loads((root/'linked-report.json').read_text())
envelope=bvh(geo([o for o in body.objects if o.get('layer')=='shell']+list(structure.objects)))
def tx(values):
    m=M([values[i:i+4] for i in [0,4,8]]+[[0,0,0,1]])
    m.translation*=.001
    return m
def closeTo(obj,p):
    nearest=bvh(geo([obj]))[0].find_nearest(V(p)*.001)[3]
    assert nearest*1000<.01,(obj.name,p,nearest)
total=0
for axle in ['front','rear']:
    for side in ['LH','RH']:
        key=axle+'.'+side
        rows=report[side][axle]
        tire=W['ref.'+key+'.tire']
        wheel=geo([tire,W['ref.'+key+'.barrel']])
        gear=lambda n:G['running.'+key+'.'+n]
        end=gear('tieHole') if axle=='front' else gear('control2.outer.sleeve')
        for sample in rows['samples']:
            t=sample['transforms']
            H=tx(t['hub'])
            check=bvh(wheel,H)
            assert not hits(check,envelope),(key,sample['tick'],sample['z'])
            center=V((.775 if side=='LH' else -.775,0 if axle=='front' else 2.74,.3509))
            assert abs((H@center).z-.3509-sample['z']/1000)<.000002
            if axle=='front':
                tip=V(end['pivotMM'])*.001+V((0,0,.026))
                inner=V(gear('collar')['pivotMM'])*.001
                assert ((tx(t['tie'])@tip)-(H@tip)).length<.000002
                assert ((tx(t['rack'])@inner)-(tx(t['tie'])@inner)).length<.000002
            else:
                for i,n in enumerate(['control0.ball','control1.ball','control2.outer.sleeve','control3.outer.sleeve']):
                    p=V(gear(n)['pivotMM'])*.001
                    assert ((tx(t['arm'+str(i)])@p)-(H@p)).length<.000002
            total+=1
        narrow=min(rows['samples'],key=lambda s:s['gap'])
        a,b=narrow['points']
        closeTo(F[narrow['obstacle']],b)
        closeTo(tire,tx(narrow['transforms']['hub']).inverted()@V([u*.001 for u in a])*1000)
        assert abs((V(a)-V(b)).length-narrow['gap'])<.003
        print('PASS',key,len(rows['samples']),narrow['gap'],narrow['obstacle'])
assert total==552
print('PASS',total,'linked poses','viewer' if viewer else 'source')
