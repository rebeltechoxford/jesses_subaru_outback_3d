"""Installed accessory screen in crank-local mm."""
from check_installed_access import assembly
from accessory_drive import *
from functools import lru_cache
from linked_sweep import build
import fcl,sys

a=assembly()
if '--stage' in sys.argv:
    b=load(ROOT/'new',['ez36'])
    for j in list(a):
        if j.startswith('ez.') and j not in b:del a[j]
    a.update(b)
keys=list(a)
lo=np.array([a[k][0].min(0) for k in keys])
hi=np.array([a[k][0].max(0) for k in keys])
@lru_cache(None)
def p(k):return solid(*a[k][:2])
def near(m,allow=.03):
    l,h=np.array(m.bounding_box()).reshape(2,3)
    return [keys[i] for i in np.flatnonzero(((lo<h+allow)&(hi>l-allow)).all(axis=1))]
if __name__=='__main__':
    keys2=[k for k in keys if a[k][2].get('accessory')]
    pairs=set()
    residual={}
    for k in keys2:
        m=p(k)
        for j in near(m):
            if j==k or (j,k) in pairs:continue
            pairs.add((k,j))
            if j.startswith(('structure.','ref.')):
                d=fcl.distance(*[build({s:a[s][:2]})[0] for s in (k,j)])
                assert d>0,(k,j,d)
                continue
            v=abs((m^p(j)).volume())
            if v>.00001:residual[k+' / '+j]=round(v,7)
            if v>.001:print(k,j,round(v,6),flush=True)
    result=dict(scope="Installed static screen of tagged parts. Chassis by FCL, other solids by volume. Not an in-bay removal test.",
                parts=len(keys2),pairs=len(pairs),worstMM3=max(residual.values(),default=0),residualMM3=residual)
    assert len(keys2)==119 and len(pairs)>1000 and result["worstMM3"]<.001,result
    from linked_sweep import rot
    from math import radians
    arm={k for k in keys if k.startswith(C+'tensioner.') or k==C+'tension.arm'}
    hinge=np.array([-92.,0,104])
    lo2=np.array([-148.,-292,20.]);hi2=np.array([-38.,-240,125.])
    stationary=[keys[i] for i in np.flatnonzero(((lo<hi2)&(hi>lo2)).all(axis=1)) if keys[i] not in arm|{B}]
    assert len(arm)==10
    body=build({k:a[k][:2] for k in arm})[0]
    fixed={k:build({k:a[k][:2]})[0] for k in stationary}
    gaps={k:100 for k in fixed}
    for degrees in np.linspace(0,30,61):
     r=rot(np.array([0.,1.,0.]),radians(degrees))
     body.setTransform(fcl.Transform(r,hinge-r@hinge))
     for k,x in fixed.items():
        d=fcl.distance(body,x)
        gaps[k]=min(gaps[k],d)
    pivot=C+'lever.pivot.1'
    assert abs(gaps.pop(pivot))<.0001
    assert min(gaps.values())>.08,gaps
    result['arm']={'samples':61,'estimatedDegrees':30,'excluded': [B,pivot],
                   'obstacles':len(fixed),'minimumMM':round(min(gaps.values()),6),'nearest':min(gaps,key=gaps.get)}
    if '--stage' not in sys.argv:
        Path('dist/accessory-fit.json').write_text(json.dumps(result,indent=2)+'\n',newline='\n')
    print(len(keys2),len(pairs),len(residual),max(residual.values(),default=0))
