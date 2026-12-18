"""Static triangle intersections and sampled rigid sweeps, in a disposable Blender copy.
Call after suspension.py, before package_suspension.py. No articulation solver.
"""
from pathlib import Path
import bpy, math, json
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
root=Path.cwd()
assert Path(bpy.data.filepath)==root/'.work/brake-source.blend'
body=bpy.data.scenes['BR | Surface review']
structure=bpy.data.scenes['BR | Mount survey']
s=bpy.context.scene
for scene in [body,structure,s]:scene.view_layers[0].update()
W={o['occurrence']:o for o in body.objects if o.get('layer')=='wheel'}
G={o['occurrence']:o for o in s.objects}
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
def around(q,rot):return M.Translation(q)@rot@M.Translation(-q)
def diff(a,b):return round(1000*(a-b).length,4)
def center(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V((0,0,0)))/8)
def contacts(g,T,moving,target):
    # Ray-test edges of the overlapping tire polygons for surface crossings.
    found=[]
    vs,fs,_=g
    for index in sorted(set(i for i,j in moving[0].overlap(target[0]))):
        row=[T@vs[j] for j in fs[index]]
        for a,b in zip(row,row[1:]+row[:1]):
            hit=target[0].ray_cast(a,(b-a).normalized(),(b-a).length)[0]
            if hit and all((hit-p).length>.05 for p in found):
                found.append(hit)
                break
        if len(found)==12:break
    return [[round(v*1000,1) for v in pt] for pt in found]

out={}
shell=bvh(geo([o for o in body.objects if o.get('layer')=='shell']))
frame=bvh(geo(structure.objects))
for axle in ['front','rear']:
    front=axle=='front'
    for side,k in [('LH',1),('RH',-1)]:
        key=axle+'.'+side
        wheel=lambda n: W['ref.'+key+'.'+n]
        objs=[o for o in s.objects if o['layer']==axle and o['side'] in (side,'pair')]
        gear=lambda n:G['running.'+key+'.'+n]
        group=lambda *parts:geo([o for o in objs if o['part'] in parts])
        saved=out[key]={}
        tire=geo([wheel('tire')])
        rim=geo([wheel('barrel')])
        spokes=geo([wheel('spoke'+str(j)) for j in range(5)])
        fixed=bvh(group('arm','stabilizer') if front else group('rearLinks','stabilizer'))
        cast=bvh(group('caliper','pads','shield'))
        disc=bvh(group('rotor'))
        suspension=bvh(group('spring','damper','knuckle'))
        static=bvh(geo([o for o in objs if o['part']!='sensor']))
        saved['static']={n:hits(bvh(g),static) for n,g in [('tire',tire),('rim',rim)]}
        saved['rotorHits']=hits(disc,cast)
        saved['rotorOther']=hits(disc,bvh(group('joint','arm','knuckle','damper','tie') if front else group('knuckle','rearLinks','damper','parking')))
        c=V((k*.775,0 if front else 2.74,.3509))
        saved['spokes']={}
        for angle in range(0,72,6):
            spun=bvh(spokes,around(c,M.Rotation(math.radians(angle),4,'X')))
            saved['spokes'][angle]=hits(spun,cast)
        if front:
            low=.001*V(gear('ball')['pivotMM'])
            top=V((k*.594,.076,.926))
            axis=(top-low).normalized()
            outer=.001*V(gear('tieHole')['pivotMM'])+V((0,0,.026))
            inner=.001*V(gear('collar')['pivotMM'])
            length=(outer-inner).length
            tie=geo([gear('rod'),gear('adjust'),gear('end')])
            assert abs(math.degrees(math.atan2(-k*axis.x,axis.z))-(12+20/60))<.001
            assert abs(math.degrees(math.atan2(axis.y,axis.z))-(5+5/60))<.001
        else:
            def mid(stem):
                return .5*(center(F['structure.rear.'+side+'.'+stem+'-1'])+center(F['structure.rear.'+side+'.'+stem+'1']))
            seat=[mid('pivot'),mid('link')]
            saved['seatErrorMM']=[diff(center(gear('control'+str(i)+'.inner.sleeve')),seat[i]) for i in range(2)]
            assert max(saved['seatErrorMM'])<.01
        samples=saved['samples']=[]
        for pos in (range(-8,9) if front else range(1)):
            angle=(38.4 if pos*k>0 else 34.1)*pos/8
            rot=around(low,M.Rotation(math.radians(angle),4,axis)) if front else M.Identity(4)
            if front:
                tip=rot@outer
                delta=tip-inner
                dx=math.sqrt(length**2-delta.y**2-delta.z**2)
                start=V((tip.x-k*dx,inner.y,inner.z))
                turn=(outer-inner).rotation_difference(tip-start).to_matrix().to_4x4()
                rod=bvh(tie,M.Translation(start-inner)@around(inner,turn))
            for lift in [-25,0,25,50]:
                move=M.Translation(V((0,0,lift/1000)))@rot
                wheelmesh=bvh(tire,move)
                sample={'angle':round(angle,4),'lift':lift,'body':hits(wheelmesh,shell),'structure':hits(wheelmesh,frame)}
                sample['points']=contacts(tire,move,wheelmesh,shell)+contacts(tire,move,wheelmesh,frame)
                if lift==0:
                    barrel=bvh(rim,move)
                    sample['arms']=sorted(set(hits(wheelmesh,fixed)+hits(barrel,fixed)))
                    if front:
                        sample['tie']=sorted(set(hits(wheelmesh,rod)+hits(barrel,rod)))
                        sample['tieFixed']=hits(rod,fixed)
                        sample['rackMM']=round(1000*(start.x-inner.x),2)
                samples.append(sample)
        print(key,{n:v for n,v in saved.items() if n!='samples' and (n!='spokes' or any(v.values()))})
        for n in ['body','structure','arms','tie','tieFixed']:
            found=[r for r in samples if r.get(n)]
            print(key,n,len(found),sorted({m for r in found for m in r[n]})[:14])
for row in out.values():
    assert not any(row['spokes'].values()) and not any(row['static'].values())
    assert not row['rotorHits'] and not row['rotorOther']
    assert all(not any(r.get(n) for n in ('arms','tie','tieFixed')) for r in row['samples'])
(root/'clearance-report.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
