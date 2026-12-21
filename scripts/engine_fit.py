"""Check the fixed engine fit and reuse the wheel travel solver from the exhaust study."""
from installed_structure import current_structure
from check_abs import *
import upstream_sweep as sweep
out=Path('.work/ez')
out.mkdir(exist_ok=True,parents=True)
summary={'crankMM':[0,-267,590]}
from collections import Counter
d=load('dist/assets',['ez36'])
u=current_structure('dist/assets')
a=load('dist/assets',['abs'])
masterParts=load('dist/assets',['brake-control'])
exterior=build({n:(v+np.array([0,-267,590]),f) for n,(v,f,m) in d.items()})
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
# Replay the retired 14 triangles from bd06289 as a regression fixture only.
# The active scene must not contain any of these presentation surfaces.
assert not {'ref.shield01','ref.apron0','ref.shield00'}.intersection(u)
edge=[(-565.2543,412),(-550.9726,345),(-476.5574,314),(-372.8273,282)]
edge+= [(-x,z) for x,z in reversed(edge)]
wall=np.array([(x,-420.268834,h) for x,z in edge for h in (z,456.)])
faces=np.array([(i,i+j,i+k) for i in range(0,14,2) for j,k in [(1,3),(3,2)]],dtype=np.uint64)
old=build({'ref.shield01':(wall,faces)})
previous={}
hits(exterior,old,previous,0)
d.update(load('dist/assets',['ez36-internals','ez36-timing','ez36-valves','ez36-oil']))
assert len(d)==2812
summary['installedMeshes']=len(d)
base=build({n:(v+np.array([0,-267,590]),f) for n,(v,f,m) in d.items()})
# Retain the 28 historical rows even when parts clear the obsolete plane.
historic=['ez.centre.thermostat.ear.0','ez.centre.thermostat.0.seat']
cleared=historic+['ez.centre.cooler.return']
added=['ez.centre.cooler.crossover.elbow']+['ez.centre.thermostat.'+k for k in
       ('gasket','cage','flange','spring','poppet','bridge')]
actual={x for x,y in previous}
assert actual==set(expected+historic+added)-set(cleared),previous
apron={n:item for n,item in u.items() if n.startswith('structure.ub.apron')}
assert len(apron)==60 and 'structure.ub.apron' in apron
def nearest(source,target):
    res=fcl.DistanceResult()
    gap=fcl.distance(source[0],target[0],fcl.DistanceRequest(enable_nearest_points=True),res)
    assert gap>0
    return dict(mm=round(gap,4),source=source[2][np.searchsorted(source[1],res.b1,side='right')],target=target[2][np.searchsorted(target[1],res.b2,side='right')])
summary['retiredSheet']={'baseline':'bd06289','reproduced':len(actual.intersection(expected)),'additional':added,'cleared':cleared}
summary['proxyContacts']=[]
for label,mesh in [('structure',u),('abs',a),('controls',{n:(v+master,f,m) for n,(v,f,m) in masterParts.items()}),('underCover',apron)]:
    contacts={}
    subset=build({n:(v,f) for n,(v,f,m) in mesh.items()})
    hits(base,subset,contacts,0)
    assert not contacts,(label,contacts)
    summary[label]=dict(**nearest(base,subset),checked=len(mesh),contacts=len(contacts))
    if label=='underCover':
        import csv
        with Path('dist/engine-apron.csv').open('w',newline='') as stream:
            writer=csv.writer(stream,lineterminator='\n')
            writer.writerow(['engine_piece','retired_surface','nearest_cover_piece','gap_mm','installed_contacts'])
            for name in expected+historic+added:
                v,f,_=d[name]
                row=nearest(build({name:(v+summary['crankMM'],f)}),subset)
                writer.writerow([name,'ref.shield01',row['target'],row['mm'],0])
        moving={n:(v+summary['crankMM'],f) for n,(v,f,m) in d.items() if m.get('groupID')=='filter' or m.get('section')=='cartridge'}
        gaps=[nearest(build({n:(v-[mm,0,0],f) for n,(v,f) in moving.items()}),subset)['mm'] for mm in range(85)]
        summary['filterToCover']={'samples':len(gaps),'minimumMM':min(gaps),'atMM':gaps.index(min(gaps))}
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
