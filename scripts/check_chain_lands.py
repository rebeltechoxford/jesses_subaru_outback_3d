"""ME-03499 projected rear support at the chain-case joint and component fits."""
import json

import fcl
import numpy as np
from shapely.geometry import Polygon
from shapely import union_all
from shapely.validation import make_valid

from chain_lands import CENTRE, TAG, ROOT, solid
from check_installed_access import assembly
from linked_sweep import build


def area(s,y):
    out=Polygon()
    for loop in s.slice(y).to_polygons():
        out=out.symmetric_difference(make_valid(Polygon(loop)))
    return out


def check():
    p=assembly()
    lands=sorted(k for k,(_,_,d) in p.items() if TAG in d)
    assert len(lands)==5
    seal=solid(*p[CENTRE+'chain.case.seal'][:2]).rotate((-90,0,0))
    loops=sorted(seal.slice(181.1).to_polygons(),key=lambda l:-np.ptp(l[:,0]))
    perim=Polygon(loops[0])
    film=perim-Polygon(loops[1])
    report=dict(scope="Projected support in mm², measured 0.02 mm behind joint. No pressure or leak certification.",
                filmMM2=film.area,landChecks=[])
    before=[]
    after=[]
    for k,(v,f,d) in p.items():
        if not k.startswith('ez.') or v[:,1].min()>-180.98 or v[:,1].max()<-180.98 or v[:,2].min()>140:
            continue
        # Check the cast apertures before the pump and screws fill them.
        if k.startswith(CENTRE+'water.pump.'):continue
        shape=area(solid(v,f).rotate((-90,0,0)),180.98)
        after.append(shape)
        if k not in lands:
            before.append(shape)
    report['baselineMissingMM2']=(film-union_all(before)).area
    covered=union_all(after)
    report['missingMM2']=(film-covered).area
    assert report['baselineMissingMM2']>7800 and report['missingMM2']<.001
    holes=[h for h in (perim-covered).geoms if h.area>.01]
    from water_pump import sites,chamber,ax
    assert len(holes)==13,len(holes)
    from shapely.geometry import Point
    fasteners=[]
    for x,z in sites:
        h=next(h for h in holes if h.contains(Point(x,z)))
        assert abs(np.sqrt(h.area/np.pi)-2.51)<.01
        fasteners.append(round(h.area,5))
    volute=next(h for h in holes if h.contains(Point(*ax)))
    assert abs(volute.area-chamber().offset(-.04).area())<.01
    report['waterPump']=dict(portMM2=volute.area,holesMM2=fasteners)
    for x,z,r in [(0,0,34),(0,-153.89,18.5)]+[(x,z,21.5) for x in (-329.457,329.457) for z in (-57,57)]:
        h=min(holes,key=lambda a:np.linalg.norm(np.array(a.centroid.coords[0])-[x,z]))
        assert np.linalg.norm(np.array(h.centroid.coords[0])-[x,z])<.3
        assert abs(np.sqrt(h.area/np.pi)-r)<.25
    report['openings']=['crank','pump','RH intake','RH exhaust','LH intake','LH exhaust']
    for key in lands:
        v,f,d=p[key]
        a=solid(v,f)
        obj=build({key:(v,f)})[0]
        near={}
        for k,(w,t,meta) in p.items():
            if k==key or (w.max(0)<v.min(0)-.002).any() or (w.min(0)>v.max(0)+.002).any():
                continue
            ref=build({k:(w,t)})[0]
            if fcl.distance(obj,ref)<.002:
                assert k.startswith('ez.'), (key,k)
                volume=abs((a^solid(w,t)).volume())
                # Single precision on nominally coincident, triangulated
                # mating surfaces. Retain all residuals in the report.
                assert volume<.02,(key,k,volume)
                near[k]=round(volume,6)
        assert d[TAG] in near and CENTRE+'chain.case.seal' in near
        report['landChecks'].append(dict(part=key,volumeMM3=a.volume(),nearbyOverlapMM3=near))
    print('Unsupported footprint',report['baselineMissingMM2'],report['missingMM2'])
    (ROOT.parent/'chain-lands.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')


if __name__=='__main__':
    check()
