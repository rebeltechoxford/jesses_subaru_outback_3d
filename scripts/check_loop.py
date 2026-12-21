"""Verify the fitted preheater loop against both the installed and comparison models."""
from preheat_loop import *
# Stock parent interfaces should survive the branch bores outside the takeoffs.
from check_water import a,near,p,build
from check_atf import axes,crank,rot,moving,radians
from check_installed_access import closest
from engine_motion import nearest
from passages import pipe
import hashlib
assets=Path('dist/assets')
trial=load(assets,['loop06'])
throttle=load(assets,['throttle06'])
purge=load(assets,['purge06'])
assert len(a)==8641 and len(trial)==8 and set(trial)&set(a)=={A,R}
revised=trial|throttle|purge
assert len(set(a)&set(revised))==20
data=a|revised
def mesh(d):return build({k:v[:2] for k,v in d.items()})
def pick(ids):return mesh({k:data[k] for k in sorted(ids)})
def volume(m,n):return abs((m^n).volume())
parts={k:solid(*v[:2]) for k,v in revised.items()}
old={}
external={};internal={}
for k in sorted(trial):
    m=parts[k]
    assert len(m.decompose())==1 and m.volume()>0,k
    for j in near(m):
        if j in trial or j.startswith(('ref.','structure.')):continue
        v=volume(m,p(j))
        if v>.001:old[k+' / '+j]=round(v,4)
        if j not in revised:external[k+' / '+j]=v
    for j in sorted(revised):
        if j in trial and j<=k:continue
        internal[k+' / '+j]=volume(m,parts[j])
print('rest',old,len(external),len(internal),max(external.values()),max(internal.values()),flush=True)
problems={k:v for k,v in (internal|external).items() if v>.001}
assert not problems,problems
accessContext={}
gauges={}
seats={}
routes={}
for k,l,fitting in [(short,'A',straight),(long,'C',elbow)]:
    host,u,a0,t,h,pts,branch,r=path(k)
    assert r>10
    routes[l]=dict(hose=k,lengthMM=round(float(norm(np.diff(pts,axis=0),axis=1).sum()),3),
                   minBendMM=round(r,3),port=fitting,branch=host)
    for j in (host,fitting,k+'.clip.0',k+'.clip.1'):
        seats[k+' / '+j]=round(parts[k].min_gap(parts[j],1),6)
    if k==short:lineA=[*branch,*pts[-2:0:-1]]
    else:lineC=[*pts[1:-1],*branch[::-1]]
    for i,(c,v,w) in enumerate(clamp_axes(k)):
        clipId=k+'.clip.'+str(i)
        record=dict(id=clipId,center=c.tolist(),axis=v.tolist(),direction=w.tolist())
        for reach in (8,85):
            gauge=jaws(c,v,w,reach)
            overlaps={}
            for j in set(near(gauge))|set(revised):
                if j.startswith(('ref.','structure.')):continue
                vol=volume(gauge,parts[j] if j in revised else p(j))
                if vol>.001:
                    overlaps[j]=round(vol,4)
                    accessContext['tool.'+l+str(i+1)+'.'+str(reach)+'.'+j]=serialize(gauge^p(j))
            record[str(reach)]=overlaps
            if reach==8:assert all(j.startswith(('p08.intake.intake.boot','p08.intake.boot.')) for j in overlaps),(clipId,overlaps)
            record['tipMM']=round(gauge.min_gap(parts[clipId],1),5)
        gauges[l+str(i+1)]=record
assert all(j.startswith(('p08.intake.intake.boot','p08.intake.boot.')) for g in gauges.values() for j in g['85'])
print('clamps',[(k,v['85'],v['tipMM']) for k,v in gauges.items()],flush=True)
print('seats',seats,flush=True)
assert max(seats.values())<.06
route=[*lineA,*line,*lineC]
probe=pipe(1.75,*route)
wet=sum(volume(probe,m) for m in parts.values())
blocked={k:round(volume(probe,p(k)),4) for k in [A,R]}
offset=volume(probe.translate(4*Z),parts[short])+volume(probe.translate(4*Z),parts[long])
print('continuity',wet,blocked,offset,flush=True)
assert wet<.001 and min(blocked.values())>5 and offset>50
# Include the new takeoffs in the motion checks. The old parent pipes and both
# flexible cabin heater attachments have their own installed audit.
group={k:v[:2] for k,v in trial.items() if k not in (A,R)}
for k in (short,long):
    host,u,a0,t,h,pts,branch,r=path(k)
    q=parts[host]
    lower=np.min(branch,axis=0)-7
    size=np.ptp(branch,axis=0)+14
    section=q^M.cube(size).translate(lower)
    group[host]=tuple(np.array(a) for a in serialize(section))
e4='p11.wiring.e4.valve.lead'
bounds=np.vstack([row[0] for row in group.values()])
nearby={k for k,(v,_,_) in data.items() if k not in trial and (v.max(0)>bounds.min(0)-55).all() and (v.min(0)<bounds.max(0)+55).all()}
attached={k for k in nearby if k.startswith(('ez.','ezi.','tm.','vt.','oil.','p08.emissions.purge','p08.emissions.egr','p08.intake.intake.boot','p08.intake.boot','p11.wiring.e4'))}
fixed=pick(nearby-attached)
wire=pick([e4])
follow=pick(attached-{straight,elbow})
local=nearest(build(group),follow)
print('local',local,flush=True)
assert local['mm']>0
roll=[]
for label,(origin,u) in axes.items():
    for deg in np.linspace(-3,3,25):
        matrix=rot(u,radians(deg))
        current=build({k:(moving(v,origin-crank,matrix),f) for k,(v,f) in group.items()})[0]
        roll.append(dict(axis=label,deg=float(deg),fixed=closest(current,fixed),leadFixed=closest(current,wire)))
print('roll',min(r['fixed'] for r in roll),min(r['leadFixed'] for r in roll),flush=True)
assert all(min(r['fixed'][0],r['leadFixed'][0])>0 for r in roll)
context=accessContext.copy()
for k in sorted(oldkey for oldkey in a if oldkey.startswith(('p08.intake.intake.boot','p08.intake.boot.','p08.intake.worm.drive.1','p08.emissions.purge.vapor.hose','p08.emissions.purge.control.solenoid.valve'))):
    v,f,_=a[k]
    context[k]=[np.round(v,5).tolist(),f.tolist()]
for k in [short,long]:
    for j in sorted(context):
        if k+' / '+j not in old:continue
        hit=parts[k]^p(j)
        context['hit.'+k]=serialize(hit)
        routes['A' if k==short else 'C']['interference']=np.array(hit.bounding_box()).reshape(2,3).mean(0).round(4).tolist()
Path('dist/preheat-context.json').write_text(json.dumps(context,separators=(',',':'))+'\n',newline='\n')
supports={}
for host,peers in [(A,[C+'water.gallery',C+'hose.bead','p07.RH.heater']),
                    (R,[C+'heater.bead',C+'heater.pipe.tab.0',C+'heater.pipe.tab.1',C+'heater.pipe.jumper','p07.LH.heater'])]:
    for neighbor in peers:
        limit=2
        before=p(host).min_gap(p(neighbor),limit)
        after=parts[host].min_gap(p(neighbor),limit)
        supports[host+' / '+neighbor]=[round(before,6),round(after,6)]
        assert abs(before-after)<.001
print('parent seats',supports,flush=True)
report=dict(parentSeatsMM=supports,scope='Separate preheater fit comparison in engine mm. Port pairing, clamp orientation, clearance and movement are estimates. No flow or repair validation.',
            installed=len(a),parts=len(trial),installedInterferencesMM3=old,outerPairs=len(external),comparisonPairs=len(internal),
            worstPair=max(external|internal,key=(external|internal).get),worstMM3=round(max(max(internal.values()),max(external.values())),7),seatsMM=seats,routes=routes,
            gauges=gauges,line=np.round(route,5).tolist(),passMM3=round(wet,6),originalBlockageMM3=blocked,offsetMM3=round(offset,4),
            local=local,roll=roll,nearby=len(nearby))
if (D/'sweeps.json').exists():
    sw=json.loads((D/'sweeps.json').read_text())
    for name in ['throttle06','purge06','loop06']:
        assert sw[name]==hashlib.sha256((assets/(name+'.glb')).read_bytes()).hexdigest()
    report['wheels']=sw
Path('dist/preheat-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
