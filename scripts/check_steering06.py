"""Audit all installed hydraulic steering components against the integrated viewer."""
import json
from pathlib import Path
import numpy as np
import fcl
from linked_sweep import build
from check_installed_access import assembly
d=assembly()
keys=list(d)
a,b=np.array([(v.min(0),v.max(0)) for v,f,m in d.values()]).transpose(1,0,2)
cache={}
def obj(k):
    if k not in cache:cache[k]=build({k:d[k][:2]})[0]
    return cache[k]
def steering(key):
    return key.startswith('p06.') and not key.startswith('p06.e11.')
hits=[];inside=[]
for i,k in enumerate(keys):
    if not steering(k):continue
    for j in np.flatnonzero(np.all((a<b[i]+.01)&(b>a[i]-.01),axis=1)):
        q=keys[j]
        if steering(q) and i>=j:continue
        if fcl.collide(obj(k),obj(q),fcl.CollisionRequest(),fcl.CollisionResult()):
            (inside if steering(q) else hits).append((k,q))
print(len(d),len(hits),'external',len(inside),'internal')
for k,j in hits:print(k,j)
for k,j in inside:
    if k.startswith('p06.lines.') or j.startswith('p06.lines.'):print(k,j)
Path('.work/steering06/contacts.json').write_text(json.dumps(dict(external=hits,internal=inside),indent=2))
# Snapshot of known mounting and seating surfaces. Re-review any change.
expected={
    ('p06.cabin.dashboard','ref.binnacle'),
    ('p06.pump.inlet.seat','ez.centre.hydraulic.pump'),
    ('p06.pump.inlet.seat','ez.centre.pump.lug.1'),
    ('p06.pump.eye.washer.815','ez.centre.pump.fitting'),
    ('p06.pump.eye.bolt','ez.centre.pump.fitting'),
    *(('p06.reservoir.mounting.stay.'+n,'ref.RH.front.inner') for n in '12'),
    *(('p06.tie rods.'+s.lower()+'.tie.stud','running.front.'+s+'.'+t)
      for s in ['LH','RH'] for t in ['end','tieStud.seat','tieStud.head'])
}
assert set(hits)==expected,set(hits)^expected
assert not any('dashboard' in k+q for k,q in inside)
for tag in ('suction','return'):
    assert ('p06.reservoir.'+tag+'.spring.band','p06.lines.'+tag+'.hose') in inside

def distance(x,y):
    return fcl.distance(x,y,fcl.DistanceRequest(),fcl.DistanceResult())

from linked_sweep import rot,Y
crank=np.array(json.loads(Path('engine-report.json').read_text())['crankMM'])
suction='p06.lines.suction.hose'
pressure='p06.lines.pressure.hose'
primary='abs.primary.brake.pipe'
rear='p10.Fit.LH.Rear.brake.pipe'
fixed=obj('p06.lines.return.hose')
assert distance(obj('p06.cabin.dashboard'),obj('p06.column.switch.shroud'))>4.9

# Smooth end displacement between pump and stationary hose ends. This is a
# sensitivity screen only, with no hose stiffness or fluid pressure model.
def flex(k,R,t):
    v,f,_=d[k]
    p=v+crank
    u=np.clip((p[:,0]+365)/110 if k==suction else (-p[:,1]-35)/375,0,1)
    w=(u*u*(3-2*u))[:,None]
    return build({k:(v+w*(v@R.T+t-v),f)})[0]

poses=[]
for deg in range(-3,4):
    for shift in np.vstack((np.zeros(3),2*np.eye(3),-2*np.eye(3))):
        R=rot(Y,np.deg2rad(deg))
        s,h=[flex(k,R,shift) for k in (suction,pressure)]
        poses.append(dict(roll=deg,shift=shift.tolist(),brake=distance(s,obj(primary)),rear=distance(s,obj(rear)),
                          supplyReturn=distance(h,fixed),suctionReturn=distance(s,fixed),
                          suctionPressure=distance(s,h)))
Path('.work/steering06/hose-motion.json').write_text(json.dumps(poses,indent=2))
for key in ['brake','rear','supplyReturn','suctionReturn','suctionPressure']:
    print(key,round(poses[21][key],4),'neutral, minimum',round(min(p[key] for p in poses),4))
assert poses[21]["brake"]>6
assert all(row[k]>0 for row in poses for k in ['brake','rear','supplyReturn','suctionReturn','suctionPressure'])
