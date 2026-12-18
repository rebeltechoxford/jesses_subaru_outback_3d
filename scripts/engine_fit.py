"""Check the fixed engine fit and reuse the wheel travel solver from the exhaust study."""
from check_abs import *
import upstream_sweep as sweep
out=Path('.work/ez')
out.mkdir(exist_ok=True,parents=True)
summary={'crankMM':[0,-267,590]}
from collections import Counter
d=load('dist/assets',['ez36'])
u=load('dist/assets')
a=load('dist/assets',['abs'])
masterParts=load('dist/assets',['brake-control'])
base=build({n:(v+np.array([0,-267,590]),f) for n,(v,f,m) in d.items()})
for label,mesh in [('structure',u),('abs',a),('controls',{n:(v+master,f,m) for n,(v,f,m) in masterParts.items()})]:
    contacts={}
    hits(base,build({n:(v,f) for n,(v,f,m) in mesh.items() if v[:,1].min()<600}),contacts,0)
    if label=='structure':
        # Pin every legacy proxy contact. A change to this list requires review.
        expected=[
            "ez.centre.cooler.connector",
            "ez.centre.cooler.mount",
            "ez.centre.cooler.o.ring",
            "ez.centre.cooler.return",
            "ez.centre.filter.base",
            "ez.centre.filter.gasket",
            "ez.centre.filter.rolled.edge",
            "ez.centre.heat.exchanger",
            "ez.centre.lower.oil.pan",
            "ez.centre.lower.pan.land",
            "ez.centre.lower.water.neck",
            "ez.centre.oil.cooler.plate.0",
            "ez.centre.oil.cooler.plate.1",
            "ez.centre.oil.cooler.plate.2",
            "ez.centre.oil.cooler.plate.3",
            "ez.centre.oil.cooler.plate.4",
            "ez.centre.oil.cooler.plate.5",
            "ez.centre.oil.cooler.plate.6",
            "ez.centre.oil.cooler.plate.7",
            "ez.centre.spin.on.filter",
            "ez.centre.stamped.lip",
            "ez.centre.sump.seal",
            "ez.centre.thermostat.housing",
            "ez.centre.thermostat.seat",
            "ez.centre.threaded.insert",
            "ez.centre.upper.oil.pan"
        ]
        assert set(contacts)=={(n,'ref.shield01') for n in expected},contacts
        summary['proxyContacts']=sorted(contacts)
    else:assert not contacts,contacts
    subset=build({n:(v,f) for n,(v,f,m) in mesh.items() if v[:,1].min()<600 and n!='ref.shield01'})
    res=fcl.DistanceResult()
    gap=fcl.distance(base[0],subset[0],fcl.DistanceRequest(enable_nearest_points=True),res)
    assert gap>0
    summary[label]=dict(mm=round(gap,4),source=base[2][np.searchsorted(base[1],res.b1,side='right')],target=subset[2][np.searchsorted(subset[1],res.b2,side='right')])
sweep.solid=base
sweep.u={n:(v+summary['crankMM'],f,m) for n,(v,f,m) in d.items()}
sweep.out=out
for side in ['LH','RH']:sweep.run(side)
rows=sum([json.loads((out/('front-'+s+'.json')).read_text()) for s in ['LH','RH']],[])
assert len(rows)==520
summary['poses']=len(rows)
summary['closest']=min(rows,key=lambda r:r['mm'])
summary['flex']=min(r['flex'] for r in rows)
summary['spin']=min(r['spin'] for r in rows)
Path('engine-report.json').write_text(json.dumps(summary,indent=2)+'\n',newline='\n')
import csv
with open('dist/engine-sweep.csv','w',newline='') as fh:
    w=csv.writer(fh,lineterminator='\n')
    keys='side z angle mm source target flex spin'.split()
    w.writerow('side hub_mm steering_deg nearest_mm engine_part running_part hose_or_lead_mm spin_lateral_bound_mm'.split())
    for r in rows:w.writerow([r[k] for k in keys])
print(summary['abs'],summary['closest'])
