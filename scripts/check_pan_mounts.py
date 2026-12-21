"""Compare the twelve ME-03440 axes with installed GLBs and stripped tool access."""
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
from passages import bore, solid, load
from check_installed_access import assembly
from pan_mounts import station, C, FLANGE, seat

a=assembly()
report=json.loads(Path('dist/pan-install.json').read_text())
study=set(report['fixed']+report['pan']+[row['id'] for row in report['seals']])
# The installation stage uses the case and rear split copies.
bench={k:a[k] for k in study if k in a}
bench.update({k:v for k,v in load('dist/assets',['ez36-case','ez36-seam']).items() if k in study})
assert set(bench)==study
assert not any(k.startswith((C+'flange.',C+'sump.lug.')) for k in a)
@lru_cache(None)
def shape(k):
    return solid(*(a[k] if k in a else bench[k])[:2])
def candidates(m,items):
    box=np.array(m.bounding_box()).reshape(2,3)
    return [k for k in items if np.all(box[1]>bounds[k][0]+.0001)
            and np.all(box[0]<bounds[k][1]-.0001)]
bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in {**a,**bench}.items()}
def overlap(m,k):return abs((m^shape(k)).volume())
def check(m,items,skip):
    return {k:round(v,5) for k in candidates(m,items) if k not in skip and (v:=overlap(m,k))>.002}
sites=[]
for i in range(1,13):
    x,y,rear,z=station(i)
    name=C+f'pan.mount.{i}.'
    lug,bolt=name+'boss',name+'bolt'
    bank='ez.'+seat(x,y)+'.crankcase'
    copy='case06.'+seat(x,y)+'.casting'
    sh=shape(bolt)
    support=shape(lug)
    if rear:
        # A continuous clearance check catches even a submicron end membrane.
        assert shape(C+'lower.pan.land').min_gap(bore((x,y,-198),(x,y,-188),7.5,48),2)>1.45
    assert a[bolt][2]['panSite']==a[lug][2]['panSite']==i
    for k in (bolt,lug):
        assert len(shape(k).decompose())==1 and shape(k).volume()>0
        hit=check(shape(k),a,{k})
        assert not hit,(i,k,hit)
    assert sh.min_gap(support,1)<.0001 and support.min_gap(shape(FLANGE),1)<.0001
    assert abs(sh.bounding_box()[5]-(z+40))<.0001
    # Continuous upper bound on unthreaded translation through the seated pan.
    def rod(start,end,r):return bore((x,y,start),(x,y,end),r,64)
    shank=rod(z-45,z+40,3.99)
    head=rod(z-52.3,z,7.02)
    # Straight key extension, actual key size/length not established.
    probe=rod(z-145,z-7.31,5)
    for vol in [shank,head,probe]:
        hit=check(vol,bench,set())
        assert not hit,(i,'bench',hit)
    for k in (bank,copy):
        assert overlap(shank,k)<.001
        assert .18<sh.min_gap(shape(k),.4)<.32
        # Solid support around the receiving pocket up to the chosen bolt tip.
        wall=rod(-106,z+40,5)-rod(-107,z+41,4.21)
        assert abs((wall-shape(k)).volume())<.003
    fail=overlap(sh.translate([.75,0,0]),bank)
    assert fail>1
    # The two swept solids bound the entire stroke. Also measure the
    # exported fastener against its boss and receiver at every slider stop.
    for step in range(181):
        d=step*.25
        moving=sh.translate([0,0,-d])
        assert moving.min_gap(shape(copy),1)>.18
        gap=moving.min_gap(support,1)
        assert gap>.18 if step else gap<.0001,(i,step,gap)
    obstacles=sorted(set(check(probe,a,{bolt}))|set(check(head,a,{bolt})))
    sites.append(dict(site=i,id=bolt,boss=lug,centerMM=[x,y],seatMM=z,
        caseDepthMM=z+40+106,offAxisMM3=round(fail,4),installedObstacles=obstacles))
    print(i,obstacles[:6],flush=True)
out=dict(scope='ME-03440 order. 800408100 candidate. 40 mm nominal, smooth shank. Reconstructed seats and 10 mm driver envelope. No tightening or service approval.',
         installed=len(a),strokeMM=45,stepMM=.25,positions=181*12,sites=sites)
Path('dist/pan-mounts.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
