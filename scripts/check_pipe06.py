"""Local FU-02133 trial. Report first sampled contacts, never authorize removal."""
from egr import *
from check_water import a, build
from check_installed_access import closest
from functools import lru_cache
import fcl
import pipe06 as p
assets=Path('dist/assets')
proto=load(p.D,['pipe06'])
assert len(a)==8641 and len(proto)==67
model=a|load(assets,['throttle06','purge06','loop06','release06'])|proto
for i in range(7):model.pop(I+'bellows.fold.'+str(i))
@lru_cache(None)
def m(k):return solid(*model[k][:2])
def volume(p,q):return round(abs((p^q).volume()),6)
def old(k):return solid(*a[k][:2])
def mesh(ids):
    return build({k:model[k][:2] for k in sorted(ids)})
def single(k,v):return build({k:(v,model[k][1])})[0]
bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in model.items()}
keys=list(model)
low,high=(np.array(row) for row in zip(*bounds.values()))
def near(b,d=0):
    l,h=b
    return {keys[i] for i in np.flatnonzero(np.all((low<h+d)&(high>l-d),axis=1))}
def region(ids,d):return set().union(*(near(bounds[k],d) for k in ids))-ids


pipe='p08.emissions.egr.pipe'
inlet='p08.emissions.egr.inlet'

for k in [val,p.head]:
 print('pipe overlap mm3',k,'installed',volume(old(k),old(pipe)),'trial',volume(m(k),m(pipe)))
hits={}
for k in sorted(proto):
 for j in sorted(near(bounds[k])):
    if j in proto and j<=k or j.startswith(('structure.','ref.')):continue
    if k in (p.head,p.plenum) and j not in proto:continue
    v=volume(m(k),m(j))
    if v>.001:hits[k+' / '+j]=v
print('other overlaps',hits,flush=True)
tubeSet={pipe}|{k for k in proto if k.startswith((p.P+'fold',p.P+'pad.head',p.P+'pad.valve',p.P+'lip.valve',p.P+'lip.head'))}
bolts={k for k in proto if k.startswith(p.P+'bolt.')}
off={k for k in model if 'starter' in k or k.startswith('p08.intake.')}
def pull(group,axis,remove,count):
 obs=mesh(region(group,25)-remove)
 body=mesh(group)[0]
 result=[]
 for i in range(count+1):
    body.setTransform(fcl.Transform(np.eye(3),i*axis))
    result.append(closest(body,obs))
    if result[-1][0]<=0:break
 return result
for key,c,v in p.axes():
 k=p.P+'bolt.'+key
 rows=pull({k},v,off,24 if key.startswith('mount') else 18)
 print(k,'first contact mm',len(rows)-1 if rows[-1][0]<=0 else None,'minimum',min(rows))
rows=pull(tubeSet,Y,off|bolts,25)
print('tube first contact mm',len(rows)-1 if rows[-1][0]<=0 else None,'minimum',min(rows))
