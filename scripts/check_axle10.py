"""Front shaft corridor only. Steering poses from the Phase 03 linkage.
The inboard CV center is fixed and the outboard joint follows the upright.
The line between the two represents plunge. No flexible boots or shaft rotation.
"""
from linked_sweep import load,solve,build,at,V
from passages import bore
from pathlib import Path
import fcl,json
folder=Path('.work/drive10')
d=load(folder if (folder/'drive10.glb').exists() else 'dist/assets',['drive10'])
from functools import lru_cache
solve=lru_cache(None)(solve)
rows=[]
for side,s in [('LH',1),('RH',-1)]:
    obstacles=build({k:(v,f) for k,(v,f,m) in d.items() if m.get('groupID')=='Structure' and m['channel']==side})[0]
    for lift in range(-60,61,5):
        for tick in range(-32,33):
            matrix=solve(True,lift,tick*s)[0]['hub']
            inner=V(s*246,-4.5,349.2)
            outer=at(matrix,V(638,0,350.9))*V(s,1,1)
            axis=outer-inner
            bar=bore(inner+.065*axis,outer-.09*axis,11.335,28).to_mesh64()
            shaft=build({'shaft':(bar.vert_properties[:,:3],bar.tri_verts)})[0]
            res=fcl.CollisionResult()
            fcl.collide(shaft,obstacles,fcl.CollisionRequest(num_max_contacts=1),res)
            rows.append(dict(side=side,liftMM=lift,tick=tick,contact=bool(res.is_collision)))
(folder/'shaft-sample.json').write_text(json.dumps(rows,indent=2))
print(len(rows),'poses',sum(r['contact'] for r in rows),'contacts')
print(set(r['liftMM'] for r in rows if r['contact']))
