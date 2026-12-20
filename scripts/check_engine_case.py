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
installed=load(root/'assets',['ez36','ez36-oil'])
assert len(case)==12 and len(parts)==179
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
    original=installed['ez.'+m['channel']+'.cylinder.liner.'+str((n+1)//2)][0]
    actual=(original[:,1].min()+original[:,1].max())/2
    previous=ref['cylinders'][n-1]['phase05Y']
    assert abs(actual-y)<.001 and abs(abs(previous-y)-15.6)<.001
    assert abs(min(original[:,0]*b)-val['linerStartMM'])<.001
    report['liners'].append(dict(cylinder=n,oldY=round(previous,3),newY=round(y,3),installedY=round(actual,3),boreMM=round(bore,3),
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
# Check the installed assembly too, including caps, covers and the oil pan.
target=build({n:(v,f) for n,(v,f,m) in case.items()})
engine=build({n:(v,f) for n,(v,f,m) in installed.items()})
# Two coplanar joins split one rotating shaft across GLBs. Check the
# entire mechanism's axial bounds against both exterior ends instead of
# counting thousands of coplanar triangles as independent penetrations.
mates={'ez.centre.crank.snout':(-1,'ezi.crank.nose'),'ez.centre.crank.outlet':(1,'ezi.crank.tail')}
allY=np.concatenate([v[:,1] for v,f,m in parts.values()])
report['shaftJoints']=[]
for match,(direction,end) in mates.items():
    tip=(installed[match][0][:,1]*direction).min()
    y=(parts[end][0][:,1]*direction).max()
    assert abs(tip-y)<.001 and abs((direction*allY).max()-y)<.001
    report['shaftJoints'].append(dict(internal=end,exterior=match,planeMM=round(direction*tip,3)))
# The other groups still see every exterior mesh.
fixed=build({n:(v,f) for n,(v,f,m) in installed.items() if n not in mates})
now={};extra={}
report['installedMeshes']=len(installed)
for theta in range(360):
    for label,body in bodies.items():
        if theta and label=='mains': continue
        R,P=pose(label,theta)
        body[0].setTransform(fcl.Transform(R,P))
        hits(body,fixed if label=='crank' else engine,extra,theta)
        hits(body,target,now,theta)
    if theta%90==0:print(theta,'engine',len(extra),'now',len(now),list(now)[:5],flush=True)
report['installedContacts']=[dict(moving=k[0],part=k[1],angles=a) for k,a in sorted(extra.items())]
report['collisions']=[dict(moving=k[0],case=k[1],angles=a) for k,a in sorted(now.items())]
report['notes']=['Case fit experiment in engine-local mm. Crank motion repeats after 360 degrees.',
                 'Tests triangle contacts against case, deck and liners. Rings retain nominal bore size.',
                 'Shaft joins checked by axial extents. Estimated webs and inboard liner length. No fluid flow, load or thermal deformation.']
(root/'case-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
print(len(extra),len(now),[(n,len(v)) for n,v in list(extra.items())[:14]])
assert not now and not extra
