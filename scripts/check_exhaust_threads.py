"""Sample actual helical hardware in the installed mesh. No tool or torque model."""
import json
from pathlib import Path
import fcl
import numpy as np
from check_installed_access import assembly
from linked_sweep import build, rot

parts = assembly()
# EX-02573 order from below, keyed by port and outboard (+) / inboard (-).
order = [(1,1),(2,1),(3,1),(2,-1),(3,-1)]
cases = [('LH',order),('RH',order[3:]+order[:3])]
rows = []
bounds = {k:(v.min(0),v.max(0)) for k,(v,_,_) in parts.items()}
for side, sequence in cases:
    for station, hand in sequence:
        stem = f'h6.{side}.port.{station}.'
        stud = stem + 'stud.' + str(hand)
        nut = stem + 'nut.' + str(hand)
        washer = nut + '.flange'
        low, high = bounds[stud]
        center = (low + high)/2
        pitch = parts[stud][2]['threadPitchMM']
        assert abs(high[2]-low[2]-42.5)<.001 and pitch==1.25
        assert abs(bounds[washer][1][2]-bounds[f'h6.{side}.head.flange'][0][2])<.001
        assert abs(high[2]-bounds[f'ez.{side}.exhaust.mounting.face'][0][2]-13.5)<.001
        row = dict(bank=side,number=len(rows)+1,stud=stud,nut=nut,center=center.round(3).tolist())
        for key,moving,radius,travel in [('nut',[nut,washer],10.1,20),('stud',[stud],5.1,20)]:
            # The stud-only check omits the nut and flange washer. The plate
            # and gasket stay fitted. Zero travel is checked by the seat test.
            absent = {nut,washer,*moving}
            floor = min(bounds[k][0][2] for k in moving)-travel
            ceiling = max(bounds[k][1][2] for k in moving)
            targets = {k:parts[k][:2] for k,(a,b) in bounds.items() if k not in absent
                       and b[2]>=floor and a[2]<=ceiling
                       and np.all(a[:2]<=center[:2]+radius) and np.all(b[:2]>=center[:2]-radius)}
            fixed = build(targets)
            tool = build({k:parts[k][:2] for k in moving})[0]
            # Include angular offsets between aligned mesh facets at every
            # half facet, plus all integer degrees of the first eighth turn.
            count = int(travel*48/pitch)
            angles = sorted(set(i*7.5 for i in range(1,count+1)) | set(range(1,46)))
            for degrees in angles:
                distance = pitch*degrees/360
                rotation = rot(np.array([0.,0.,1.]),-np.deg2rad(degrees))
                offset = center-rotation@center-[0,0,distance]
                tool.setTransform(fcl.Transform(rotation,offset))
                result=fcl.CollisionResult()
                if fcl.collide(tool,fixed[0],fcl.CollisionRequest(enable_contact=True),result):
                    idx=np.searchsorted(fixed[1],result.contacts[0].b2,side='right')
                    raise AssertionError((stud,key,degrees,distance,fixed[2][idx]))
            row[key+'Steps']=count
            row[key+'Tested']=len(angles)
        print(side,stud,row['number'],'clear',flush=True)
        rows.append(row)
assert len(rows)==10
out=dict(pitchMM=pitch,stepDegrees=7.5,total=sum(r['nutTested']+r['studTested'] for r in rows),rows=rows)
Path('dist/exhaust-threads.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
print(out['total'],'moving poses passed')
