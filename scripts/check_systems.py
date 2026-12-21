"""Exercise published packs and screen all phase 06-12 interfaces against each other.
Creates missing local QA inputs. Rejects divergent staged exports without overwriting them.
"""
from pathlib import Path
import gzip,json
import numpy as np
import fcl
from linked_sweep import load,build

folder=Path('dist/systems')
packs=json.loads((folder/'index.json').read_text())
items={}
owner={}
retire=set()
for name,spec in packs.items():
    work=Path('.work')/name
    work.mkdir(exist_ok=True,parents=True)
    raw=gzip.decompress((folder/(name+'.bin')).read_bytes())
    stage=work/(name+'.glb')
    if not stage.exists():stage.write_bytes(raw)
    assert stage.read_bytes()==raw,stage
    data=load(work,[name])
    assert len(data)==spec['parts'] and not items.keys()&data.keys()
    assert sum(len(f) for v,f,m in data.values())==spec['faces']
    items.update(data)
    owner.update(dict.fromkeys(data,name))
    assert not retire.intersection(spec['retire'])
    retire.update(spec['retire'])
    if name in ['drive10','exhaust09']:
        path=work/'retire.json'
        if not path.exists():path.write_text(json.dumps(spec['retire']))
        assert json.loads(path.read_text())==spec['retire']
base=load('dist/assets',['structure','frames','epb','upstream','abs','suspension','motion','ez36'])
assert not retire-set(base)
keys=list(items)
lo=np.array([v.min(0) for v,f,m in items.values()])
hi=np.array([v.max(0) for v,f,m in items.values()])
cache={}
def obj(k):
    if k not in cache:cache[k]=build({k:items[k][:2]})[0]
    return cache[k]
pairs=[]
for i,k in enumerate(keys):
    for j in np.flatnonzero(((lo<hi[i]+.01)&(hi>lo[i]-.01)).all(axis=1)):
        if j<=i or owner[k]==owner[keys[j]]:continue
        if fcl.collide(obj(k),obj(keys[j]),fcl.CollisionRequest(),fcl.CollisionResult()):
            pairs.append([k,keys[j]])
Path('.work/system-contacts.json').write_text(json.dumps(pairs,indent=2))
print(len(items),'meshes',len(retire),'superseded',(3847+2812)+len(items)-len(retire),'total',len(pairs),'cross-system contacts')
for k,j in pairs:print(k,j)
review=json.loads(Path('documentation/system-contacts.json').read_text())
assert {tuple(sorted(r)) for r in pairs}=={tuple(sorted(r)) for r in review},'Review changed cross-system contacts'
for key,limit in [('p08.intake.boot.resonator',5),('p08.emissions.blow.by.hose',15)]:
    gap=min(fcl.distance(obj('p07.'+side+'.upper'),obj(key),fcl.DistanceRequest(),fcl.DistanceResult()) for side in ('RH','LH'))
    assert gap>=limit,(key,gap)
    print(key,round(gap,4),'mm from upper hoses')
