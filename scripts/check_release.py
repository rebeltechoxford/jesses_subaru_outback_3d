"""Closed-mesh fit and reversible access screens. Trial only, engine millimeters."""
from release_fit import *
from check_water import a,p,near,build
from check_atf import axes,crank,rot,moving,radians
from engine_motion import nearest
from check_installed_access import closest
from functools import lru_cache
from preheat_loop import short,long,path
import fcl,hashlib
assets=Path("dist/assets")
trial=load(assets,['release06'])
previous=load(assets,['throttle06','purge06','loop06'])
throttle=load(assets,['throttle06'])
prior=a|previous
removed={I+'bellows.fold.'+str(i) for i in range(7)}
model={k:v for k,v in (prior|trial).items() if k not in removed}
boot={k for k in trial if k.startswith(I)}
connector={k for k in trial if k.startswith(P)}
mounts={k for k,v in throttle.items() if v[2]['studyRole']=='mount'}
fixed={T+'flange',T+'seal'}
plate={k for k,v in throttle.items() if v[2]['studyRole']=='moving'}
cast=set(throttle)-mounts-fixed
hoses={k for k in model if k.startswith(C+'preheat.')}
blow='p08.emissions.blow.by.hose'
assert len(a)==8442 and len(trial)==36 and len(boot)==6 and len(connector)==26 and len(cast)==15
@lru_cache(None)
def m(k):return solid(*model[k][:2])
@lru_cache(None)
def old(k):return solid(*prior[k][:2])
def vol(x,y):return abs((x^y).volume())
def mesh(keys):return build({k:model[k][:2] for k in sorted(keys)})
def raw(q):return build({'g':tuple(np.array(t) for t in serialize(q))})
def nearby(q):return (set(near(q))|set(previous)|set(trial))-removed
def check(q,skip):
    hits={}
    for j in sorted(nearby(q)-skip):
        if j.startswith(('structure.','ref.')):continue
        v=vol(q,m(j))
        if v>.001:hits[j]=round(v,5)
    return hits
# Sweep every trial component against installed neighbors, including substituted geometry.
paired={};flags={}
for k in trial:
    obj=m(k)
    assert len(obj.decompose())==1 and obj.volume()>0
    for j in sorted(nearby(obj)):
        if j in trial and j<=k or j.startswith(('structure.','ref.')):continue
        if (np.array(obj.bounding_box()[3:])<np.array(m(j).bounding_box()[:3])).any():continue
        v=vol(obj,m(j))
        paired[k+' / '+j]=v
        if v>.001:flags[k+' / '+j]=round(v,6)
print('static',len(paired),flags,flush=True)
assert all(blow in pair and v<.01 for pair,v in flags.items())
seats={}
for k,j in [(duct,bell),(duct,res),(duct,I+'air.flow.meter.tube'),(duct,blow),(motor,P+'plug'),(P+'plug',P+'tab')]:
    seats[k+' / '+j]=round(m(k).min_gap(m(j),2),6)
for i in range(2):
    band=I+'boot.clamp.'+str(i)
    for k in [duct,I+'worm.drive.'+str(i)]:
        seats[k+' / '+band]=round(m(k).min_gap(m(band),2),6)
for i in range(6):
    c=P+'contact.'+str(i+1);wire=P+'wire.'+str(i+1)
    for k,j in [(T+'pin.'+str(5-i),c),(c,wire),(wire,P+'seal.'+str(i+1)),(wire,P+'copper.'+str(i+1)),(P+'plug',c)]:
        seats[k+' / '+j]=round(m(k).min_gap(m(j),2),6)
print('seats',len(seats),max((d,k) for k,d in seats.items()),flush=True)
assert max(seats.values())<.25
probe=bore([12,298,234],[60,298,234],7,48)
passage=sum(vol(probe,m(k)) for k in (duct,res))
closed=sum(vol(probe,old(k)) for k in (duct,res))
print('resonator',passage,closed,flush=True)
assert passage<.001 and closed>100
controls={}
tools=[]
for i in range(4):
    bolt=T+str(i)+'.hex'
    gauge=tool(i,7.2,112)
    original={j:round(vol(gauge,old(j)),5) for j in (body,motor) if vol(gauge,old(j))>.001}
    seated=check(gauge,{bolt})
    large=check(tool(i,9.5,112),boot|hoses|connector|{bolt})
    print('tool',i,original,seated,large,flush=True)
    assert set(seated)<=boot
    tools.append(dict(lug=lug(i).tolist(),earlier=original,bootOn=seated,large=large))
    for j in seated:controls['access.'+str(i)+'.'+j]=serialize(gauge^m(j))
    for j in original:controls['original.'+str(i)+'.'+j]=serialize(gauge^old(j))
    controls['socket.'+str(i)]=serialize(gauge-bore(lug(i)+Y*12,lug(i)+Y*20,5.99,6))
# Offset controls for contact on the extended release latch and rigid hose lips.
hinge=np.array([-79.4,204,280.4])
tab=P+'tab'
def rock(d):return m(tab).translate(-hinge).rotate([0,d,0]).translate(hinge)
locked=vol(rock(0).translate(2*Z),m(motor))
assert locked>5
latch=mesh(connector-{tab}|{motor})
def rockgap(d):return closest(raw(rock(d))[0],latch)[0]
rotation=[rockgap(d/4) for d in range(33)]
print('latch',locked,min(rotation),flush=True)
assert min(rotation)>0
beads={}
for k,fitting in [(short,T+'straight'),(long,T+'elbow')]:
    u=path(k)[1]
    beads[k]=round(vol(m(k).translate(4*u),m(fitting)),4)
print('rigid hoses',beads,flush=True)
assert min(beads.values())>0
# Pose tests use the full registered obstacles, with the listed prerequisites suppressed.
bounds={k:(v.min(0),v.max(0)) for k,(v,f,_) in model.items()}
def region(group,margin):
    lo=np.min([bounds[k][0] for k in group],axis=0)-margin
    hi=np.max([bounds[k][1] for k in group],axis=0)+margin
    return {k for k,(v,w) in bounds.items() if (v<hi).all() and (w>lo).all()}-group
def travel(ids,hidden,poses,deflect=False):
    rest=mesh(region(ids,240)-hidden)
    movingParts=mesh(ids)
    if deflect:
        movingParts=build({k:tuple(map(np.array,serialize(rock(8)))) if k==tab else model[k][:2] for k in sorted(ids)})
    result=[]
    for d in poses:
        movingParts[0].setTransform(fcl.Transform(np.eye(3),d))
        gap,key=closest(movingParts[0],rest)
        result.append([*d.tolist(),gap,key])
        if gap<=0:break
    return result
def axial(axis,n):return [axis*i for i in range(1,n+1)]
paths={}
paths['boot']=travel(boot,{blow},axial(Y,20)+[Y*20+d for d in axial(Z,90)])
paths['plug']=travel(connector,boot,axial(Z,18),True)
for i in range(4):
    group={T+str(i)+'.'+k for k in ['hex','seat']}
    paths['bolt'+str(i)]=travel(group,boot|connector|hoses,axial(Y,65))
paths['body']=travel(cast,boot|connector|hoses|mounts,axial(Y,30)+[Y*30+d for d in axial(Z,95)])
# The hood skin is the closed-pose reference. Its removal here models open
# access only, not hinge travel. The straight control retains the hood.
for key,ids,ignore,w in [('boot',boot,{blow},20),('body',cast,boot|connector|hoses|mounts,30)]:
    end=np.array([-40.,80.,12.])
    poses=axial(Y,w)+[w*Y+(end-w*Y)*i/80 for i in range(1,81)]+[end+d for d in axial(Z,168)]
    paths[key+'Offset']=travel(ids,ignore|{'ref.front.deck'},poses)
for k,q in paths.items():print(k,len(q),q[-1],min(t[3] for t in q),flush=True)
assert len(paths['plug'])==18 and paths['plug'][-1][3]>0
assert all(len(paths['bolt'+str(i)])==65 and paths['bolt'+str(i)][-1][3]>0 for i in range(4))
# Plate rotation at the revised lower casting.
rest=mesh(cast-plate)
position=np.array([0,207,242.])
valve=[closest(build({k:(moving(model[k][0],position,rot(X,radians(d))),model[k][1]) for k in plate})[0],rest)[0] for d in range(91)]
assert min(valve)>.13
print('plate',min(valve),flush=True)

assert all(paths[k][-1][4]=='p06.lines.return.hose' and paths[k][-1][3]<=0 for k in ['boot','body'])
for k,n in [('bootOffset',268),('bodyOffset',278)]:
    assert len(paths[k])==n and min(row[3] for row in paths[k])>0
# Sticky contacts in the earlier duct and the new plug's obstruction before rerouting.
legacySeat={k:round(vol(old(duct),old(k)),5) for k in sorted(removed|{I+'air.flow.meter.tube',I+'boot.clamp.0'})}
legacyPlug=sum(vol(old(duct),m(k)) for k in connector)
print('old E57',legacyPlug,flush=True)
# Re-evaluate close clamp / resonator conditions after hollowing the chamber.
from preheat_loop import jaws,clamp_axes
clips={}
for k,letter in [(short,'A'),(long,'C')]:
    for i,(c,v,w) in enumerate(clamp_axes(k)):
        w=clocked(k,i,c,v,w)
        clips[letter+str(i+1)]={r:check(jaws(c,v,w,r),set()) for r in (8,85)}
print('clips',clips,flush=True)
# Meter fixed, deflect the duct across its ribbed region. Use the complete
# opening assemblies for a hood and steering return clearance screen.
fixedTargets={'ref.front.deck','p06.lines.return.hose',I+'air.flow.meter.tube'}
others=region(boot|connector|cast,70)-fixedTargets-boot-connector-cast-mounts-fixed-hoses-{blow}
external=mesh({k for k in others if not k.startswith(('ez.','ezi.','tm.','oil.','vt.','p08.emissions.purge','p08.emissions.egr'))})
shield=mesh({'ref.front.deck'})
steering=mesh({'p06.lines.return.hose'})
roll=[]
for label,(o,axis) in axes.items():
    for angle in np.linspace(-3,3,25):
        g={}
        for k in sorted(boot|connector|cast|mounts):
            v,f,_=model[k]
            x=moving(v,o-crank,rot(axis,radians(angle)))
            if k==duct:
                t=np.clip((v[:,1]+26)/111,0,1)
                x=v+(x-v)*(t*t*(3-2*t))[:,None]
            if k in (I+'boot.clamp.0',I+'worm.drive.0'):x=v
            g[k]=(x,f)
        pose=build(g)
        roll.append(dict(axis=label,deg=float(angle),hood=closest(pose[0],shield)[0],
              returnMM=closest(pose[0],steering)[0],fixed=closest(pose[0],external)))
print('roll',min(r['hood'] for r in roll),min(r['returnMM'] for r in roll),min((r['fixed'],r['axis'],r['deg']) for r in roll),flush=True)
# Viewer references only. The installed view keeps all its original identities.
assert all(r['hood']>0 and r['returnMM']>0 and r['fixed'][0]>0 for r in roll)
context={}
for k in ['p06.lines.return.hose',I+'air.flow.meter.tube',blow,I+'air.flow.meter']:
    v,f,_=model[k]
    context[k]=[np.round(v,5).tolist(),f.tolist()]
for k,v in controls.items():context[k]=v
for k,ids in [('boot',boot),('body',cast)]:
    last=paths[k][-1]
    for j in sorted(ids):
        hit=m(j).translate(last[:3])^m(last[4])
        if abs(hit.volume())>.00001:context['clash.'+k+'.'+j]=serialize(hit)
Path('dist/release-context.json').write_text(json.dumps(context,separators=(',',':'))+'\n',newline='\n')
report=dict(scope='Estimated access study only. Paths assume prerequisites removed. No clamp force, thread, strain, hand access or service validation.',
    installed=len(a),prototype=len(trial),staticPairs=len(paired),contactsMM3=flags,seatsMM=seats,colors=colors,
    boot=sorted(boot),connector=sorted(connector),casting=sorted(cast),tools=tools,paths=paths,
    sideBoreMM3=round(passage,7),originalBoreMM3=round(closed,4),oldSeatMM3=legacySeat,plugBeforeMM3=round(legacyPlug,5),
    tabGapMM=rotation,hinge=hinge.tolist(),lockedMM3=round(locked,5),rigidBeadsMM3=beads,clamps=clips,plateMM=valve,roll=roll)
# Permit running this check concurrently with the wheel sweep. Never publish
# a report with missing results or old asset hashes.
import sys,time
stamps={key:hashlib.sha256((assets/(key+'.glb')).read_bytes()).hexdigest()
        for key in ['throttle06','purge06','loop06','release06']}
until=time.monotonic()+(360 if '--wait-sweep' in sys.argv else 0)
while True:
    try:
        sw=json.loads((D/'sweeps.json').read_text())
        if all(sw.get(k)==v for k,v in stamps.items()):
            report['wheels']=sw
            break
    except (FileNotFoundError,json.JSONDecodeError):
        pass
    if time.monotonic()>=until:raise RuntimeError('Run check_release_sweep.py for these assets first')
    time.sleep(2)
Path('dist/release-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
