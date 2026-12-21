"""EZ36 crankcase assembly access. RH above LH, crank-local mm.
Inspect rigid stacks independently, no preload, thread cutting, torque or tools in hand.
"""
from pathlib import Path
import csv,json
from functools import lru_cache
import numpy as np
import fcl
from passages import load,solid,bore
from linked_sweep import build
from check_abs import hits

base=Path('dist')
assembly=json.loads((base/'crank-lift.json').read_text())
drawing=list(csv.DictReader(Path('documentation/phase06-case-bolts.csv').open()))
order=['M4.high','M4.low','M3.high','M5.low','M3.low','M5.high','M2.low',
       'M6.high','M2.high','M6.low','M1.high','M7.low','M1.low','M7.high']
assert [d['seat'] for d in sorted(drawing,key=lambda x:int(x['ME03432']))]==order
mains=json.loads((base/'case-joint.json').read_text())['seats']
tops=json.loads((base/'upper-joint.json').read_text())['bolts']
a=load(base/'assets',['ez36','ez36-internals','ez36-case','ez36-seam'])
fixed=set(assembly['upper']+assembly['lower']+assembly['shaft'])
extras={k for k in a if '.valley.web.' in k or '.shoulder.rib.' in k}
hardware={k:m.get('caseSeat') or m.get('upperSeat') for k,(_,_,m) in a.items() if m.get('caseSeat') or m.get('upperSeat')}
assert len(hardware)==45 and len(fixed)==83
bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in a.items()}
@lru_cache(None)
def shape(k):
    return solid(*a[k][:2])

def group(keys):
    return build({k:a[k][:2] for k in sorted(keys)})

def near(keys,y,z):
    return sorted(k for k in keys if (bounds[k][0]<[31,y+13,z+13]).all()
                  and (bounds[k][1]>[-360,y-13,z-13]).all())

def sample(site):
    upper=site.startswith('U')
    row=tops[int(site[1])-1] if upper else next(r for r in mains if r['site']==site)
    y,z=row['yMM'],row['zMM']
    ids=sorted(k for k,s in hardware.items() if s==site)
    inlay=not upper and not site.startswith('M7.')
    expected={'bolt'} if upper else {'bolt','washer','inlay'} if inlay else {'bolt','washer'}
    assert {k.split('.')[-1] for k in ids}==expected
    if not upper:
        assert inlay==(next(r for r in drawing if r['seat']==site)['inlay']=='yes')
        assert abs(z)==(49.3 if site.startswith('M7.') else 60)
    for k in ids:
        lo,hi=bounds[k]
        assert np.linalg.norm((lo+hi)[1:]/2-[y,z])<.02
    bolt=next(k for k in ids if k.endswith('.bolt'))
    face=-38 if upper else -105
    end=237 if upper else 238
    assert abs(bounds[bolt][1][0]-end+210)<.001
    others={k for k in hardware if hardware[k]!=site and (upper or not hardware[k].startswith('U'))}
    candidates=near(fixed | extras | others,y,z)
    stat=group(candidates)
    moving=group(ids)
    errors={}
    for i in range(end*4,0,-1):
        moving[0].setTransform(fcl.Transform(np.eye(3),np.array([-i*.25,0.,0.])))
        hits(moving,stat,errors,i)
    assert not errors,(site,[(k,len(v),min(v),max(v)) for k,v in errors.items()][:6])
    # At the endpoint the flange or washer face bears directly on the RH case.
    seat=bolt if upper else next(k for k in ids if k.endswith('.washer'))
    assert shape(seat).min_gap(shape('case06.RH.casting'),1)<.001
    peak=max(abs((shape(k)^shape(t)).volume()) for k in ids for t in candidates)
    assert peak<.01,(site,peak)
    # Sweep an external socket OD to the outer head shoulder, excluding the
    # working stack itself. The envelope fills the drive interior deliberately.
    stop=-39.95 if upper else -107.15
    tool=bore((-210,y,z),(stop,y,z),9.25,96)
    gap,obstacle=min((tool.min_gap(shape(k),12),k) for k in candidates)
    assert gap>.2,(site,gap,obstacle)
    # Off-axis check at the blind end must find the wall, including U5.
    bad=abs((shape(bolt).translate([0,.35,0])^shape('case06.LH.casting')).volume())
    if bad<.001:
        bad+=abs((shape(bolt).translate([0,.35,0])^shape('case06.LH.journal.insert')).volume())
    assert bad>.001,(site,bad)
    # Recheck corresponding installed casting/deck and integral iron against
    # fitted hardware, independently of the cutaway's extra faces.
    installed=near({k for k in a if k.startswith(('ez.LH.','ez.RH.')) and
                    k.endswith(('.crankcase','.deck','.journal.insert'))},y,z)
    peak2=max(abs((shape(k)^shape(t)).volume()) for k in ids for t in installed)
    gap2=min(tool.min_gap(shape(k),12) for k in installed)
    assert peak2<.01 and gap2>.2,(site,peak2,gap2)
    print(site,'poses',4*end+1,'tool',round(gap,5),obstacle,'offset',round(bad,5),flush=True)
    return dict(site=site,figure=None if upper else order.index(site)+1,yMM=y,zMM=z,
                ids=ids,washer='flange' if upper else 'inlay' if inlay else 'plain',
                travelMM=end,samples=4*end+1,stopMM=stop,seatMM=face,toolGapMM=round(gap,6),
                nearest=obstacle,installedGapMM=round(gap2,6),peakMM3=round(max(peak,peak2),7),
                negativeMM3=round(bad,5),neighbors=len(candidates))

rows=[sample(s) for s in order+['U'+str(i) for i in range(1,6)]]
out=dict(scope='Bare RH approach. Straight translation of a rigid stack. Socket OD only. No service or torque decision.',
         stepMM=.25,toolODmm=18.5,startMM=-210,offsetMM=.35,positions=rows,
         samples=sum(r['samples'] for r in rows))
print('Total',out['samples'])
(base/'case-install.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
