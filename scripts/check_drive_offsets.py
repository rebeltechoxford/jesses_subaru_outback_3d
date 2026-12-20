"""Side-step tests for blocked straight approaches. Fixed orientation, bare socket."""
import json
from pathlib import Path
import numpy as np
import fcl
from check_installed_access import assembly, closest
from linked_sweep import build
from check_exhaust_drive import barrel,describe,Z

parts=assembly()
data=json.loads(Path('dist/exhaust-drive.json').read_text())
bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in parts.items() if not k.startswith('structure.ub.apron')}
results=[]
for case in data['cases']:
    if case['filterOff'] or not case['entryBlocks'] or case['tool']=='long':continue
    origin=np.array(case['mouth'])
    # First 16 mm on axis uses the actual hollow socket. Once the stud is
    # clear, screen the full lateral segment and vertical drop with a wider
    # closed cylinder and its convex sweep. No removal of the cartridge.
    if case['entry'][0][0]<=16:continue
    nearby={k:parts[k][:2] for k,(a,b) in bounds.items()
            if np.all(a<=origin+[102,102,-15]) and np.all(b>=origin-[102,102,301])}
    target=build(nearby)
    length=case['length']
    cap=barrel(-16-length,-16,10.2,n=32)
    column=build({'sweep':describe(barrel(-240-length,-16,10.2,n=32))})[0]
    def clears(o):
        return not fcl.collide(o,target[0],fcl.CollisionRequest(),fcl.CollisionResult())
    def search():
        for radius in range(5,91,5):
            for deg in range(0,360,15):
                shift=np.round(radius*np.array([np.cos(np.deg2rad(deg)),np.sin(np.deg2rad(deg)),0]),4)
                column.setTranslation(origin+shift)
                if not clears(column):continue
                bridge=build({'sweep':describe((cap+cap.translate(shift)).hull())})[0]
                bridge.setTranslation(origin)
                if clears(bridge):return shift
    offset=search()
    if offset is None:
        print(case['number'],case['tool'],'no bypass',flush=True)
        continue
    tool=build({'socket':tuple(map(np.array,data['mesh'][case['tool']]))})[0]
    steps=int(np.ceil(np.linalg.norm(offset)*2))
    pts=[origin-Z*16+offset*(i/steps) for i in range(steps+1)]
    pts.extend(origin+offset-Z*(16+i/2) for i in range(1,449))
    nearest=[]
    for i,pt in enumerate(pts):
        tool.setTranslation(pt)
        gap,key=closest(tool,target)
        assert gap>0,(i,key,pt)
        nearest.append((gap,key,i))
    row=dict(number=case['number'],tool=case['tool'],offset=offset.tolist(),
             lateralSteps=steps,checks=len(pts),minimum=min(nearest))
    print(row,flush=True)
    results.append(row)
Path('dist/drive-offsets.json').write_text(json.dumps(results,indent=2)+'\n',newline='\n')
