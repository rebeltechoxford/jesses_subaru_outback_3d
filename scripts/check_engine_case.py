"""Check the exported study independently of Blender's vertex-sampling sweep."""
from pathlib import Path
from collections import defaultdict
import json, math
import numpy as np
import trimesh, fcl
from linked_sweep import load, build, rot, Y
from check_abs import hits

root=Path('dist')
ref=json.loads(Path('crank-reference.json').read_text())
val={k:item['value'] for k,item in ref['values'].items()}
pitch=val['pinPitchMM']
r=val['throwMM']
length=val['rodLengthMM']
parts=load(root/'assets',['ez36-internals'])
case=load(root/'assets',['ez36-case'])
old=load(root/'assets',['ez36'])
assert len(case)==10 and len(parts)==167
report={'stepDeg':1,'states':360,'caseMeshes':len(case),'liners':[]}
for key,(v,f,m) in case.items():
    geom=trimesh.Trimesh(v,f,process=False)
    geom.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    assert geom.is_volume and geom.nondegenerate_faces(height=1e-7).all(),key
    if 'liner' not in key:continue
    n=m['cylinder']
    b=1 if m['channel']=='LH' else -1
    y=(n-3.5)*pitch
    centre=(v.max(0)+v.min(0))/2
    err=np.linalg.norm(centre[1:]-[y,0])
    rad=np.linalg.norm(v[:,1:]-[y,0],axis=1)
    bore=rad.min()*2*math.cos(math.pi/192)
    assert err<.001 and abs(bore-val['boreMM'])<.001
    assert abs(min(v[:,0]*b)-val['linerStartMM'])<.001
    assert abs(max(v[:,0]*b)-val['deckMM'])<.001
    original=old['ez.'+m['channel']+'.cylinder.liner.'+str((n+1)//2)][0]
    previous=(original[:,1].min()+original[:,1].max())/2
    assert abs(abs(previous-y)-15.6)<.001
    report['liners'].append(dict(cylinder=n,oldY=round(previous,3),newY=round(y,3),boreMM=round(bore,3),
                                 errorMM=round(err,5),startMM=val['linerStartMM']))

def pose(key,theta):
    if key=='crank': return rot(Y,math.radians(theta)),np.zeros(3)
    if key=='mains': return np.eye(3),np.zeros(3)
    label,n=key.split('.')
    c=ref['cylinders'][int(n)-1]
    b=1 if c['bank']=='LH' else -1
    # Derive pin positions independently from ignition order, not phaseDeg.
    t=math.radians(theta-120*val['firingOrder'].index(int(n)))
    pin=np.array([b*r*math.cos(t),(int(n)-3.5)*pitch,-b*r*math.sin(t)])
    dx=b*math.sqrt(length**2-pin[2]**2)
    if label=='piston':return np.eye(3),np.array([pin[0]+dx,pin[1],0.])
    return rot(Y,math.atan2(pin[2],dx)),pin

by=defaultdict(dict)
for key,(v,f,m) in parts.items():
    label=m['body']
    R,P=pose(label,0)
    by[label][key]=((v-P)@R,f)
bodies={k:build(mesh) for k,mesh in by.items()}
# Reproduce surface hits against the previous case, at the original pose.
previous=build({n:(v,f) for n,(v,f,m) in old.items() if n.endswith('.crankcase') or '.cylinder.liner.' in n})
target=build({n:(v,f) for n,(v,f,m) in case.items()})
before={};now={}
for theta in range(360):
    for label,body in bodies.items():
        if theta and label=='mains': continue
        R,P=pose(label,theta)
        body[0].setTransform(fcl.Transform(R,P))
        if theta==0:hits(body,previous,before,theta)
        hits(body,target,now,theta)
    if theta%90==0:print(theta,'before',len(before),'now',len(now),list(now)[:5],flush=True)
report['oldCasePairsAtZero']=sorted(before)
report['collisions']=[dict(moving=k[0],case=k[1],angles=a) for k,a in sorted(now.items())]
report['notes']=['Case fit experiment in engine-local mm. Crank motion repeats after 360 degrees.',
                 'Tests triangle contacts against case, deck and liners. Rings retain nominal bore size.',
                 'Estimated webs and inboard liner length. No fluid galleries, load or thermal deformation.']
(root/'case-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
print(len(before),len(now),[(n,len(v)) for n,v in list(now.items())[:12]])
assert before and not now
