"""Check exported Phase 08 meshes and preserve the unresolved static contact register."""
from pathlib import Path
import json
from linked_sweep import *
import fcl
import trimesh
from passages import M,solid,bore
d=load('dist/assets',['structure','frames','epb','abs','motion','suspension','upstream','ez36','front-mount'])
d={k:(v+([0,-267,590] if k.startswith('ez.') else [0,0,0]),f) for k,(v,f,m) in d.items() if not k.startswith(('ref.apron','ref.shield','structure.pitch.')) and k not in ['epb.Fuel.saddle.tank.envelope','ref.RH.liner']}
bounds={k:np.stack([v.min(0),v.max(0)]) for k,(v,f) in d.items()}
keys=list(d)
a,b=np.array(list(bounds.values())).transpose(1,0,2)
cache={}
def collisions(v,f):
 obj=build(dict(x=(v,f)))[0]
 out=[]
 for i in np.where(np.all((a<v.max(0)-.03)&(b>v.min(0)+.03),axis=1))[0]:
  k=keys[i]
  if k not in cache:cache[k]=build({k:d[k]})[0]
  if fcl.collide(obj,cache[k],fcl.CollisionRequest(),fcl.CollisionResult()):out.append(k)
 return out

def getAsset(name):
 path=Path('.work')/name
 if not (path/(name+'.glb')).exists():path=Path('dist/assets')
 return load(path,[name])
parts=getAsset('fuel08')
assert len(parts)==161 and 'p08.fuel.tank' in parts
liner=solid(*parts['p08.cabin.rh.quarter.trim.with.filler.relief'][:2])
for end in ('neck','vent'):
 assert (liner ^ solid(*parts['p08.fuel.filler.'+end][:2])).volume()<.0001
register={}
for k,(v,f,m) in parts.items():
 assert k.startswith('p08.') and m['confidence']=='E'
 assert m['part'] and m['drawing']
 g=trimesh.Trimesh(v,f,process=False)
 g.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
 assert g.is_volume,k
 hits=collisions(v,f)
 if hits:register[k]=hits
pack=Path('.work/fuel08')
pack.mkdir(exist_ok=True,parents=True)
(pack/'contacts.json').write_text(json.dumps(register,indent=2))
print(len(parts),'meshes',sum(len(l) for l in register.values()),'external surface candidates')
for k,hits in register.items():
 if not any(t in k for t in ('upper.seal','nozzle.seat','sender.leads','motor.lead')):print(k,hits[:10])
