"""Registered replacement battery, clamps and cables vs engine and front running gear."""
from check_atf import axes,crank,moving,rot,radians
from engine_motion import current_structure,corner_sweep,ANGLES,minima,ASSETS,load,build
from check_installed_access import closest
from pathlib import Path
import json,numpy as np,hashlib
stage=Path('.work/electric11')
pack=load(stage,['electric11'])
parts={k:q for k,q in pack.items() if (' · Battery' in q[2]['drawing'] and 'box' not in k) or
 k in ('p11.wiring.starter.feed','p11.wiring.battery.earth','p11.wiring.battery.link')}
assert len(parts)==33 and len(pack)==322
engine=load(ASSETS,['ez36','ez36-timing','ez36-valves','ez36-internals','ez36-oil'])
def pose(axis,deg):
    o,d=axes[axis]
    R=rot(d,radians(deg))
    out={}
    for k,(v,f,m) in parts.items():
        # Fix the battery and blend the final cable leg to the moving starter.
        if k.endswith('starter.feed'):
            w=np.clip((v[:,1:2]+322)/380,0,1)
            v=v+(moving(v,o,R)-v)*(w*w*(3-2*w))
        out[k]=(v,f)
    return out
body=current_structure(ASSETS)
hydraulic=load(ASSETS,['abs'])
report={'sha256':hashlib.sha256((stage/'electric11.glb').read_bytes()).hexdigest(),'scope':'Battery assembly with estimated starter cable flex. Spin is a conservative lateral projection only.'}
for label,(o,d) in axes.items():
    roll=[]
    for deg in np.linspace(-3,3,25):
        R=rot(d,radians(deg))
        assembly=build({k:(moving(v+crank,o,R),f) for k,(v,f,m) in engine.items() if v[:,0].max()>250})
        battery=build({k:(v,f) for k,(v,f) in pose(label,deg).items() if not k.endswith('starter.feed')})
        roll.append([float(deg),*closest(battery[0],assembly)])
    print(label,'tray and fixed pack',min(roll,key=lambda x:x[1]),flush=True)
    poses={deg:pose(label,deg) for deg in ANGLES}
    rows=[r for side in ('LH','RH') for r in corner_sweep(side,None,parts,body,hydraulic,crank,pose_meshes=poses)]
    result=minima(rows)
    print(label,result,flush=True)
    assert result["poses"]==3640 and not result["contactPoses"] and min(result["flex"],result["closest"]["mm"])>0
    assert min(row[1] for row in roll)>0
    report[label]=dict(**result,roll=roll)
assert report["sha256"]==hashlib.sha256((stage/'electric11.glb').read_bytes()).hexdigest()
Path('dist/electrical-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
