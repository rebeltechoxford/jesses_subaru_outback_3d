"""Axial translations of unloaded hardware, after thread release. No tool forces."""
from pathlib import Path
import json
import numpy as np
import fcl

from check_installed_access import assembly, closest
from linked_sweep import build

parts = assembly()
c = 'fit.centre.'
nut = [c+'clevis.nut', c+'clevis.nut.flange']
specs = [('Through bolt', [c+'through.pin',c+'clevis.hex',c+'clevis.seat'],[1,0,0],107,nut),
         ('Flange nut',nut,[-1,0,0],24,[])]
for side, x in [('LH',32.5),('RH',-32.5)]:
    specs.append((side+' cover',[f'ez.centre.front.mount.{x}.'+s for s in ('seat','hex')],[0,-1,0],36,[]))
    for j,d in [(0,75),(1,25)]:
        specs.append((side+(' long' if not j else ' short'),[f'fit.{side}.saddle.bolt.{j}.'+s
                      for s in ('seat','hex')],[0,0,1],d,[]))
# ME-04441 before ME-04442. Compare the same long bolts after the
# transverse fastener and engine-side unit have been removed.
removed = [n for n in parts if n.startswith(('fit.centre.clevis.', 'fit.centre.through.',
          'fit.centre.inner.', 'fit.centre.cast.', 'fit.centre.bonded.',
          'fit.centre.isolator.', 'fit.centre.tapered.', 'ez.centre.front.mount.'))]
for label,ids,direction,length,_ in list(specs):
    if label.endswith('long'):
        specs.append((label+' · bracket only',ids,direction,length,removed))
bounds = {n:(v.min(0),v.max(0)) for n,(v,_,_) in parts.items()}
results=[]
for label,ids,direction,length,hide in specs:
    m = build({n:parts[n][:2] for n in ids})[0]
    v=np.vstack([parts[n][0] for n in ids])
    cloud=np.vstack([v,v+np.array(direction)*length])
    lo,hi=cloud.min(0)-15,cloud.max(0)+15
    nearby={n:parts[n][:2] for n,(a,b) in bounds.items()
            if n not in ids+hide and (a<hi).all() and (b>lo).all()}
    target=build(nearby)
    gaps=[]
    for step in range(1,length*2+1):
        m.setTransform(fcl.Transform(np.eye(3),np.array(direction)*step*.5))
        gap,key=closest(m,target)
        if gap<=0:
            key=next(n for n,mesh in nearby.items()
                     if fcl.collide(m,build({n:mesh})[0],fcl.CollisionRequest(),fcl.CollisionResult()))
        gaps.append([max(0,gap),key])
    first=next((i/2 for i,(g,k) in enumerate(gaps,1) if not g),None)
    print(label,first,min(gaps),len(nearby),flush=True)
    results.append(dict(label=label,ids=ids,direction=direction,hide=hide,
                        firstBlock=first,gaps=gaps,candidates=len(nearby)))
Path('dist/mount-paths.json').write_text(json.dumps(results,separators=(',',':'))+'\n',newline='\n')
