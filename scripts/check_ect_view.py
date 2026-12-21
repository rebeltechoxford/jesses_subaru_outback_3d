"""Run after node scripts/test-ect.mjs. Compare in installed millimetres."""
from ect import *
from check_water import a
from check_atf import rot,moving,radians
order=json.loads((root/'order.json').read_text())
fit=json.loads(Path('dist/ect-fit.json').read_text())
peak=0.
with (root/'positions.bin').open('rb') as fd:
    for row in fit['samples']:
        t,r=row['lift'],row['angle']
        for k,n in order:
            actual=np.fromfile(fd,dtype=np.float64,count=3*n).reshape(-1,3)
            v,_,meta=a[k]
            role=meta['ectRole']
            if role=='flex':
                v=surface(k[len(P):],t)[0][fit['indices'][k]]
            if role=='latch':v=moving(v,hinge,rot(X,radians(r)))
            if role in ('latch','free'):v=v+t*Z
            d=norm(actual-v,axis=1).max()
            assert d<.0001,(k,t,r,d)
            peak=max(d,peak)
    assert not fd.read(1)
print('Compared',sum(n for k,n in order)*len(fit['samples']),'vertices. Peak deviation in mm',peak)
