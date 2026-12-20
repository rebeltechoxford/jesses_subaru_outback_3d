"""Check final staged rear exhaust including the transfer section and mounts."""
from linked_sweep import load,build
from passages import solid
import fcl,json
import numpy as np
from pathlib import Path

stage=Path('.work/exhaust09')
exc=json.loads((stage/'retire.json').read_text())
g=load(stage,['exhaust09'])
assert len(g)==41
d=load('dist/assets',['structure','frames','epb','upstream','abs','motion','suspension'])
for name in ['fuel08','drive10','electric11','hvac12']:
    if Path(f'.work/{name}/{name}.glb').exists():d.update(load('.work/'+name,[name]))
assert all(k in d for k in exc)
for k in list(d):
    if k in exc+['ref.apron1','ref.apron2','ref.shield10','ref.shield11','ref.shield20','ref.shield21','epb.Fuel.saddle.tank.envelope','ref.RH.liner']:del d[k]
both={**d,**g}
bounds={k:(v.min(0),v.max(0)) for k,(v,f,_) in both.items()}
cache={}
def obj(k):
    if k not in cache:cache[k]=build({k:both[k][:2]})[0]
    return cache[k]
internal=[];external=[]
for k,(v,f,_) in g.items():
    m=solid(v,f)
    assert m.volume()>1 and len(m.decompose())==1,(k,len(m.decompose()))
    a,b=bounds[k]
    for j,(p,q) in bounds.items():
        if (j in g and j<=k) or np.any(q<a-.02) or np.any(b<p-.02):continue
        if fcl.collide(obj(k),obj(j),fcl.CollisionRequest(),fcl.CollisionResult()):
            (internal if j in g else external).append((k,j))
for side in ['left','right']:
    shell=g[f'p09.{side} muffler.{side}.pressed.shell']
    ref=load('dist/assets',['epb'])[f'epb.H6.{side}.muffler']
    assert solid(*shell[:2]).volume()<solid(*ref[:2]).volume()*.15
print(len(g),'solids',len(internal),'internal',len(external),'external')
(stage/'contacts.json').write_text(json.dumps(dict(internal=internal,external=external),indent=2))
for k,j in external:print(k,j)
