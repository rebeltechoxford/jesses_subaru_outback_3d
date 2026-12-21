"""Compare the exported prototype to the installed model, excluding superseded parts."""
from throttle import *
from check_water import a,near,p,keys,lo,hi,build
from check_atf import axes,crank,rot,moving,radians
from check_installed_access import closest
new=load('dist/assets',['throttle06'])
old=set(new)&a.keys()
assert len(old)==14 and len(new)==25
before=overlaps({k:p(k) for k in sorted(old)})
print('Baseline',len(before),sum(before.values()),flush=True)
solids={k:solid(*q[:2]) for k,q in new.items()}
pairs=overlaps(solids)
print('internal',pairs,flush=True)
assert not pairs and len(before)==8
checked=0
for k,m in solids.items():
    assert len(m.decompose())==1 and m.volume()>0
    for j in near(m):
        if j in old or j.startswith(('ref.','structure.')):continue
        v=abs((m^p(j)).volume())
        checked+=1
        assert v<.001,(k,j,v)
probe=pipe(1.9,*line)
sides=merge([solids[C+'throttle.'+k] for k in ('straight','elbow','body')])
hit=abs((probe^sides).volume())
blocked=abs((probe.translate(3*Z)^sides).volume())
assert hit<.001 and blocked>20,(hit,blocked)
stationary=build({k:v[:2] for k,v in new.items() if v[2]['studyRole']!='moving'})
motion=[]
for deg in range(91):
    body=build({k:(moving(v,pivot,rot(X,radians(deg))),f) for k,(v,f,m) in new.items() if m['studyRole']=='moving'})
    clearance=closest(body[0],stationary)
    assert clearance[0]>0,(deg,clearance)
    motion.append(clearance[0])
print('plate',min(motion),'probe',blocked,flush=True)
# Boot and its clamp follow the throttle end. Keep the vehicle-side lines fixed.
targets={keys[i] for i in np.flatnonzero(np.all((hi>[-175,95,100])&(lo<[150,335,375]),axis=1)) if not keys[i].startswith(('ez.','tm.','ezi.','oil.','vt.'))}
boot={'p08.intake.'+k for k in ['intake.boot','boot.clamp.1','worm.drive.1','boot.resonator']}
fixed=build({k:a[k][:2] for k in targets-boot})
bootbody=build({k:a[k][:2] for k in boot})
neck=C+'intake.bell'
bootgap=closest(build({k:v[:2] for k,v in new.items() if k!=neck})[0],bootbody)
print('boot',bootgap,flush=True)
assert bootgap[0]>0
roll=[]
for name,(origin,u) in axes.items():
    for deg in np.linspace(-3,3,25):
        R=rot(u,radians(deg))
        body=build({k:(moving(v,origin-crank,R),f) for k,(v,f,m) in new.items()})[0]
        gap=closest(body,fixed)
        roll.append(dict(axis=name,deg=float(deg),gap=gap))
print('roll',min((r['gap'],r['axis'],r['deg']) for r in roll))
assert all(r['gap'][0]>0 for r in roll)
result=dict(scope='Isolated fit study. Current installed geometry remains unchanged. Estimated sizes, motion and coolant path.',
    beforeIds=sorted(old),beforeMM3=before,afterMM3=pairs,installed=len(a),externalPairs=checked,prototype=len(new),pivot=pivot.tolist(),
    line=line,probeMM3=hit,offsetMM3=blocked,plateMM=motion,boot=bootgap,roll=roll)
if (root/'final-sweeps.json').exists():result['sweeps']=json.loads((root/'final-sweeps.json').read_text())
Path('dist/throttle-fit.json').write_text(json.dumps(result,indent=2)+'\n',newline='\n')
