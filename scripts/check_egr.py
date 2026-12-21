"""Check the actual exported E18 meshes, in crank mm. Never substitute the installed baseline."""
from egr import *
from check_water import a,build
from check_atf import axes,crank,rot,moving,radians
from check_installed_access import closest
from functools import lru_cache
import fcl,hashlib
assets=Path('dist/assets')
parent=load(assets,['throttle06','purge06','loop06','release06'])
trial=load(assets,['egr06'])
assert len(a)==8442 and len(trial)==40 and set(a)&set(trial)=={lead,act}
model=a|parent|trial
for i in range(7):model.pop(I+'bellows.fold.'+str(i))
def group(roles):return {k for k,(_,_,meta) in trial.items() if meta['studyRole'] in roles}
plug=group({'plug','terminal','lock','jacket','seal','copper','boot'})
fixed=set(trial)-plug-{lead}
lock=K+'lock'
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

pairs={};hits={}
for k in sorted(trial):
    assert len(m(k).decompose())==1 and m(k).volume()>0
    for j in sorted(near(bounds[k])):
        if j in trial and j<=k or j.startswith(('structure.','ref.')):continue
        amount=volume(m(k),m(j))
        pairs[k+' / '+j]=amount
        if amount>.001:hits[k+' / '+j]=amount
print('pairs',len(pairs),hits,flush=True)
baseline={k:volume(old(k),old(lead)) for k in [act,loom]}
baseline['valvePipe']=volume(old(val),old('p08.emissions.egr.pipe'))
print('existing',baseline,flush=True)
seats={}
def measure(k,j):seats[k+' / '+j]=round(m(k).min_gap(m(j),3),5)
for k,j in [(val,K+'bridge'),(K+'bridge',act),(lead,loom),(lead,K+'boot'),(act,K+'plug'),(K+'plug',lock)]:measure(k,j)
for i in range(4):
    for k in [act,K+'bridge']:measure(K+'tie.'+str(i),k)
for i in range(1,7):
    row=[K+k+'.'+str(i) for k in ['pin','female','wire','copper']]
    for k,j in zip(row,row[1:]):measure(k,j)
    for k,j in [(act,row[0]),(K+'plug',row[1]),(row[2],K+'seal.'+str(i)),(K+'seal.'+str(i),K+'plug'),(row[2],K+'boot')]:measure(k,j)
print('seats',len(seats),max(seats.values()),[(k,t) for k,t in seats.items() if t>.23],flush=True)
def tab(deg):
    return moving(trial[lock][0],local(hinge),rot(R[:,0],radians(deg)))
rest=mesh((fixed|plug)-{lock})
latch=[closest(single(lock,tab(i/4)),rest) for i in range(41)]
withdrawal=build({k:(tab(10) if k==lock else trial[k][0],trial[k][1]) for k in sorted(plug)})[0]
stationary=mesh(fixed)
localPull=[]
for i in range(21):
    withdrawal.setTransform(fcl.Transform(np.eye(3),i*R[:,2]))
    localPull.append(closest(withdrawal,stationary))
locked=volume(m(lock).translate(R[:,2]*2),m(act))
print('latch',min(latch),'locked',locked,'pull',min(localPull),localPull[-1],flush=True)
# Preserve previous housing and lead as a comparator. Keep the bent cuff held at each tested offset.
vent=[]
unit=mesh(set(trial))
for step in range(25):
    v=model[blow][0].copy()
    v[:,0]+=step*np.clip((170-v[:,0])/126,0,1)
    vent.append(closest(single(blow,v),unit))
print('vent',min(vent),flush=True)
# Compare a straight socket clock to the proposed rotated trial against installed solids.
def clockTest(angle):
    axis=rot(Y,radians(angle-clock))
    # positive rotation about Y sends +Z toward +X
    return build({k:(moving(trial[k][0],origin,axis),trial[k][1]) for k in sorted(fixed|plug)})[0]
checkClock=mesh(region(set(trial),95)-{val})
clocks=[closest(clockTest(i),checkClock) for i in range(0,91)]
print('clock',clocks[0],clocks[clock],flush=True)
# Bracket and EGR move with the engine. The bundle ends in the engine loom.
# Also test a fully stationary harness envelope outside the branch and its parent.
exclude={'ez.','ezi.','vt.','tm.','oil.','p08.emissions.egr','p08.emissions.purge','p08.intake.intake.boot','p08.emissions.blow.by.'}
targets=region(set(trial),55)-{loom}
obstacles=mesh({k for k in targets if not k.startswith(tuple(exclude))})
assembly=mesh(set(trial))[0]
roll=[]
for label,(o,axis) in axes.items():
    for deg in np.linspace(-3,3,25):
        rotation=rot(axis,radians(deg))
        c=o-crank
        assembly.setTransform(fcl.Transform(rotation,c-rotation@c))
        roll.append([label,float(deg),*closest(assembly,obstacles)])
print('roll',min(roll,key=lambda x:x[2]),'contact',sum(r[2]<=0 for r in roll),flush=True)

# E4 is attached to the purge connector and engine loom, as in check_purge.py.
# Retain the clamped-in-space case as a sensitivity test, including its failures.
e4='p11.wiring.e4.valve.lead'
control=roll
attached=mesh({e4})
other=mesh({k for k in targets-{e4} if not k.startswith(tuple(exclude))})
roll=[]
for label,(o,axis) in axes.items():
    for deg in np.linspace(-3,3,25):
        rotation=rot(axis,radians(deg))
        c=o-crank
        t=fcl.Transform(rotation,c-rotation@c)
        assembly.setTransform(t)
        attached[0].setTransform(t)
        roll.append([label,float(deg),*closest(assembly,attached),*closest(assembly,other)])
print('co-moving',min(r[2] for r in roll),min(r[4:] for r in roll),flush=True)
assert len(pairs)>=560 and not hits and len(seats)==62 and max(seats.values())<.16
assert baseline[act]>110 and baseline[loom]>190 and baseline['valvePipe']>1700
assert min(latch)[0]>.04 and locked>2 and min(localPull)[0]>.08 and localPull[-1][0]>9
assert min(vent)[0]>6 and clocks[0][0]==0 and clocks[clock][0]>4
assert len(roll)==len(control)==50 and min(r[2] for r in roll)>6 and min(r[4] for r in roll)>13
assert max(r[2] for r in roll)-min(r[2] for r in roll)<.001
assert {r[3] for r in control if r[2]<=0}=={e4}
assert codes==['BL','YL','BOr','YR','YL','Y']
# Viewed into the valve socket along -local Z with the latch above the blades.
for i in range(6):
    centers=[]
    for key in ['pin','female','seal','wire','copper']:
        points=(trial[K+key+'.'+str(i+1)][0]-origin)@R
        centers.append((points.max(0)+points.min(0))/2)
    assert np.allclose(np.array(centers)[:,:2],[[[4.2,0,-4.2][i%3],5.1 if i<3 else .9]],atol=.001)
wheels=json.loads((D/'sweeps.json').read_text())
for name in ['egr06','release06','loop06','throttle06','purge06']:
    assert wheels[name]==hashlib.sha256((assets/(name+'.glb')).read_bytes()).hexdigest()
for name in axes:assert wheels[name]['poses']==3640 and wheels[name]['contactPoses']==0
report=dict(units='crank mm, degrees, mm3',prototype=len(trial),pairs=len(pairs),hits=hits,seats=seats,
    baselineMM3=baseline,colors=codes,plug=sorted(plug),hinge=local(hinge).tolist(),right=R[:,0].tolist(),axis=R[:,2].tolist(),
    lockedAt2MM3=locked,latch=latch,pull=localPull,vent=vent,clock=clock,clockSweep=clocks,roll=roll,
    fixedControl=control,wheels=wheels,scope='Comparison only. Local release after valve removal, branch suppressed. E4 follows engine. Roll columns are axis, degrees, E4 gap and ID, stationary envelope gap and ID. The fixed E4 control fails. Valve and pipe still overlap.')
Path('dist/egr-fit.json').write_text(json.dumps(report,separators=(',',':'))+'\n',newline='\n')
