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
assert len(a)==8442 and len(trial)==45 and len(boot)==7 and len(connector)==26 and len(cast)==15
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
assert not flags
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
    rest=mesh(region(ids,240)-hidden-(retainer if boot<=hidden else set()))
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
from collector import stay,bolts,tabs,sleeve,runners,vertical,side,rounded,hose as prototype_hose
retainer={k for k in trial if k.startswith(bolts[0])}
support={k for k,v in trial.items() if v[2]['studyRole']=='support'}
assert len(retainer)==2 and len(support)==5
# Open hood assumed for tool entry. Confirm both the shaft and the drive envelope.
access=vertical(-125,262.65,287,9)+vertical(-125,286,411,5.2)
entry=check(access,retainer)
print('access',entry,flush=True)
controls['socket.B']=serialize(access-vertical(-125,261,271,5.93,6))
paths['retainer']=travel(retainer,{'ref.front.deck'},axial(Z,56))
print('B',paths['retainer'][-1],flush=True)
def retract(v,mm):
    # Schematic change in reach over the free end, fixed at the head.
    w=v.copy()
    w[:,0]+=mm*np.clip((170-v[:,0])/126,0,1)
    return w
v,f,_=model[blow]
hoseRest=mesh(region({blow},60))
paths['vent']=[]
for step in range(25):
    delta=retract(v,step)
    gap,j=closest(build({blow:(delta,f)})[0],hoseRest)
    paths['vent'].append([step,0,0,gap,j])
print('hose',min(paths['vent'],key=lambda t:t[3]),flush=True)
# Independent bent passage test. The old long straight rod runs through
# the new elbow. Retain that interference as an explicit sensitivity check.
probePath=rounded([[44,268,242],[94,268,242],[120,285,215],[159,294,204],[217,250,215],[272,180,206],[319,113,153],[319,98,99.04]])
port=tube([[15,268,242],*probePath[1:-1],[319,99,101]],3.49)
rodMM3=vol(side(15,99,3.49),m(blow))
assert rodMM3>100
plugged=vol(side(15,99,3.49),old(duct))
leak=vol(port,m(duct))+vol(port,m(blow))
miss=vol(port.translate(3*Z),m(duct))+vol(port.translate(3*Z),m(blow))
print('vent',plugged,leak,miss,flush=True)
controls['bore.vent']=serialize(port)

lead='p11.wiring.e18.valve.lead'
oldClashes={}
for i in range(2):
    for k,j in [(tabs[i],stay),(tabs[i],runners[i]),(tabs[i],bolts[i]+'.seat'),(bolts[i]+'.seat',bolts[i]+'.hex')]:
        oldClashes[k+' / '+j]=round(vol(old(k),old(j)),5)
interfaces={}
for i in range(2):
    h=bolts[i]+'.hex'
    w=bolts[i]+'.seat'
    for k,j in [(tabs[i],stay),(tabs[i],runners[i]),(h,tabs[i]),(w,h),(w,sleeve if not i else stay)]:
        interfaces[k+' / '+j]=round(m(k).min_gap(m(j),4),6)
for k,j in [(stay,sleeve),(sleeve,duct),(stay,'p08.emissions.purge.clip'),(blow,'ez.LH.cylinder.head')]:
    interfaces[k+' / '+j]=round(m(k).min_gap(m(j),4),6)
# A pressure-seated hose is not simulated. Compare two end-displacement fields.
# The earlier routing carries the full shift to the first bend and drives it into E18.
controls['prior.breather']=serialize(prototype_hose(tube,True).simplify(.00008))
earlier,earlyFaces=map(np.array,controls['prior.breather'])
def controlPull(mm):
    w=earlier.copy()
    w[:,0]+=mm*np.clip((195-earlier[:,0])/90,0,1)
    return w
def hoseGap(w,faces=f):
    return closest(build({blow:(w,faces)})[0],mesh({lead}))[0]
wireMM=[hoseGap(retract(v,i)) for i in range(25)]
oldWireMM=[hoseGap(controlPull(i),earlyFaces) for i in range(25)]
bad=solid(controlPull(24),earlyFaces)^m(lead)
controls['clash.vent.e18']=serialize(bad)
print('interface',max(interfaces.values()),'old',oldClashes,flush=True)
print('E18',min(wireMM),oldWireMM.index(0.),abs(bad.volume()),flush=True)
assert min(wireMM)>2 and min(oldWireMM)==0 and abs(bad.volume())>40
assert not entry and len(paths['retainer'])==56 and min(r[3] for r in paths['retainer'])>0
assert max(interfaces.values())<.17 and min(r[3] for r in paths['vent'])>0
assert plugged>100 and leak<.001 and miss>500
collector=dict(rodMM3=round(rodMM3,5),interfaces=interfaces,oldMM3=oldClashes,priorBoreMM3=round(plugged,6),boreMM3=round(leak,6),
    offsetMM3=round(miss,6),wireMM=wireMM,controlMM=oldWireMM,overlapMM3=round(abs(bad.volume()),4),
    lead=lead,retainer=sorted(retainer),support=sorted(support),hose=blow)

# Retain the retracted vent line as a real obstacle in the lift tests.
attached=model[blow]
model[blow]=(delta,f,{})
bounds[blow]=(delta.min(0),delta.max(0))
paths['locked']=travel(boot,set(),axial(Y,4))
assert paths['locked'][-1][4] in retainer and paths['locked'][-1][3]==0
paths['boot']=travel(boot,retainer,axial(Y,20)+[Y*20+d for d in axial(Z,90)])
paths['plug']=travel(connector,boot,axial(Z,18),True)
for i in range(4):
    group={T+str(i)+'.'+k for k in ['hex','seat']}
    paths['bolt'+str(i)]=travel(group,boot|connector|hoses,axial(Y,65))
paths['body']=travel(cast,boot|connector|hoses|mounts,axial(Y,30)+[Y*30+d for d in axial(Z,95)])
# The hood skin is the closed-pose reference. Its removal here models open
# access only, not hinge travel. The straight control retains the hood.
for key,ids,ignore,w in [('boot',boot,retainer,20),('body',cast,boot|connector|hoses|mounts,30)]:
    end=np.array([-40.,80.,12.])
    poses=axial(Y,w)+[w*Y+(end-w*Y)*i/80 for i in range(1,81)]+[end+d for d in axial(Z,168)]
    paths[key+'Offset']=travel(ids,ignore|{'ref.front.deck'},poses)
for k,q in paths.items():print(k,len(q),q[-1],min(t[3] for t in q),flush=True)
assert len(paths['plug'])==18 and paths['plug'][-1][3]>0
assert all(len(paths['bolt'+str(i)])==65 and paths['bolt'+str(i)][-1][3]>0 for i in range(4))
model[blow]=attached
bounds[blow]=(v.min(0),v.max(0))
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
# Compare the same 85 mm A1 gauge before and after the vent hose is released.
# The final reading removes the boot, sleeve, bands and bracket bolt only.
a1=jaws(*clamp_axes(short)[0],85)
controls['socket.A1']=serialize(a1)
a1Volumes=[]
for i in range(25):
    hit=solid(retract(attached[0],i),attached[1])^a1
    overlap=round(abs(hit.volume()),5)
    if overlap>.001:controls['access.A1.'+str(i)]=serialize(hit)
    a1Volumes.append(overlap)
remainder=check(a1,boot|retainer|{blow})
assert not remainder and min(a1Volumes[:12])>1 and max(a1Volumes[12:])<.001
hit=m(res)^a1
assert abs(hit.volume())>60
controls['access.resonator']=serialize(hit)
ends=['p08.emissions.egr.actuator','p08.emissions.egr.valve','p11.wiring.engine.loom.lh']
wireEnds={k:round(vol(m(lead),m(k)),5) for k in ends}
collector.update(a1MM3=a1Volumes,remainingA1=remainder,ends=ends,wireEndsMM3=wireEnds)
print('A1',a1Volumes,'existing E18 end volumes',wireEnds,flush=True)

# Meter fixed, deflect the duct across its ribbed region. Use the complete
# opening assemblies for a hood and steering return clearance screen.
fixedTargets={'ref.front.deck','p06.lines.return.hose',I+'air.flow.meter.tube'}
others=region(boot|connector|cast|support|{blow},70)-fixedTargets-boot-connector-cast-mounts-fixed-hoses-{blow}-support-retainer
external=mesh({k for k in others if not k.startswith(('ez.','ezi.','tm.','oil.','vt.','p08.emissions.purge','p08.emissions.egr'))})
shield=mesh({'ref.front.deck'})
steering=mesh({'p06.lines.return.hose'})
roll=[]
for label,(o,axis) in axes.items():
    for angle in np.linspace(-3,3,25):
        g={}
        for k in sorted(boot|connector|cast|mounts|support|retainer|{blow}):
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
for k in [lead,*ends,*runners,'p06.lines.return.hose',I+'air.flow.meter.tube',I+'air.flow.meter']:
    v,f,_=model[k]
    context[k]=[np.round(v,5).tolist(),f.tolist()]
for k,v in controls.items():context[k]=v
for k,ids in [('boot',boot),('body',cast)]:
    last=paths[k][-1]
    for j in sorted(ids):
        hit=m(j).translate(last[:3])^m(last[4])
        if abs(hit.volume())>.00001:context['clash.'+k+'.'+j]=serialize(hit)
Path('dist/release-context.json').write_text(json.dumps(context,separators=(',',':'))+'\n',newline='\n')
report=dict(collector=collector,scope='Estimated access study only. Paths assume prerequisites removed. No clamp force, thread, strain, hand access or service validation.',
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
