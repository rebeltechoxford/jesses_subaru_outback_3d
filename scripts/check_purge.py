"""Audit current installed solids and a local EC-02614 replacement in crank mm."""
from purge import *
from check_water import a,p,near,keys,lo,hi,build
from check_atf import axes,crank,rot,moving,radians
from engine_motion import nearest
from check_installed_access import closest
from passages import pipe
import hashlib

assets=Path('dist/assets')
new=load(assets,['purge06'])
tb=load(assets,['throttle06'])
assert len(a)==8641 and len(new)==22 and len(tb)==25
assert new.keys()&a.keys()==original
e4='p11.wiring.e4.valve.lead'
E='p08.emissions.egr.'
def mesh(d):return build({k:v[:2] for k,v in d.items()})
def group(ids):return mesh({k:a[k] for k in ids})
def volume(m,n):return abs((m^n).volume())
def hits(parts,ignore):
    pairs=set();clashes={}
    for k,m in parts.items():
        for j in near(m):
            if j in ignore or j.startswith(('ref.','structure.')):continue
            pairs.add((k,j))
            v=volume(m,p(j))
            if v>.001:clashes[k+' / '+j]=round(v,5)
    return len(pairs),clashes
baseline={k:p(k) for k in sorted(original)}
_,was=hits(baseline,original)
for (k,s),(j,t) in combinations(baseline.items(),2):
    v=volume(s,t)
    if v>.001:was[k+' / '+j]=round(v,5)
print('baseline',len(was),flush=True)
solids={k:solid(*q[:2]) for k,q in new.items()}
for k,m in solids.items():
    assert m.volume()>0 and len(m.decompose())==1,k
count,clashes=hits(solids,original|set(tb))
residual=max(volume(s,t) for s,t in combinations(solids.values(),2))
print('external',count,clashes,'internal',residual,flush=True)
assert not clashes and residual<.001
joints=[(valve,plug),(valve,A),(valve,B),(valve,P+'bracket'),(A,P+'pipe'),(B,P+'nipple'),
        (P+'nipple',plenum),(P+'clip',C+'throttle.stay'),(P+'clip',P+'pipe'),
        (P+'bracket',P+'bolt'),(P+'bracket',P+'pad'),(P+'pad','ez.LH.intake.runner.2'),
        (P+'plug',plug),(P+'wrap',e4)]
for i in '01':
    route=[plug,P+'blade.'+i,P+'slot.'+i,P+'copper.'+i,P+'lead.'+i,P+'wrap']
    joints.extend(zip(route,route[1:]))
    joints.extend([(P+'plug',P+'slot.'+i),(P+'plug',P+'seal.'+i),(P+'seal.'+i,P+'lead.'+i)])
seats={k+' / '+j:round(solids[k].min_gap(solids[j] if j in solids else p(j),1),6) for k,j in joints}
print('joints',len(seats),max((g,k) for k,g in seats.items()),flush=True)
assert max(seats.values())<.2
throttle=mesh(tb)
candidate=mesh(new)
old=nearest(throttle,group([B]))
gap=nearest(throttle,candidate)
hose=nearest(throttle,mesh({B:new[B]}))
print('rest',old,gap,hose,flush=True)
assert gap['mm']>5 and hose['mm']>8
# The EGR valve, its pipe and actuator attach to the same manifold / head.
# E4 is tested for continuity at rest and assumed to follow the connector.
nearby={keys[i] for i in np.flatnonzero(np.all((hi>[-25,65,85])&(lo<[280,310,320]),axis=1))
        if not keys[i].startswith(('ez.','tm.','ezi.','oil.','vt.'))}-original
followers={k for k in nearby if k.startswith(E)}|{e4}
fixed=group(nearby-followers)
egr=group(followers-{e4})
egrgap=nearest(candidate,egr)
assert egrgap['mm']>0
oldB=group([B])
def model(d,o,R):return build({k:(moving(v,o,R),f) for k,(v,f,m) in d.items()})
roll=[]
for name,(origin,u) in axes.items():
    for deg in np.linspace(-3,3,25):
        R=rot(u,radians(deg))
        t=model(tb,origin-crank,R)
        g=model(new,origin-crank,R)
        # Map the fixed control back into throttle-local coordinates for inspection.
        b_in_engine=model({B:a[B]},origin-crank,R.T)
        sample=nearest(throttle,b_in_engine)
        mounted=closest(model({B:a[B]},origin-crank,R)[0],t)
        assert abs(mounted[0]-old['mm'])<.001
        row=dict(axis=name,deg=float(deg),relative=closest(g[0],t),fixed=closest(g[0],fixed),
                 witness=sample['localMM'],oldMounted=mounted[0],
                 oldFixed=closest(oldB[0],t),egrFixed=closest(g[0],egr))
        assert abs(sample['mm']-row['oldFixed'][0])<.001
        assert abs(row['relative'][0]-gap['mm'])<.001 and row['fixed'][0]>0,row
        roll.append(row)
print('roll',min(r['fixed'] for r in roll),min(r['oldFixed'] for r in roll),'EGR fixed',sum(r['egrFixed'][0]<=0 for r in roll),flush=True)
# Keep the earlier fixed-hose scenario as an explicit control, not a travel limit.
assert abs(min(r['oldFixed'][0] for r in roll)-.38857)<.001
routes={}
for k,(start,via,end,u,w) in paths().items():
    if k==P+'pipe':continue
    line,bend=arc(k)
    line=[start-7*Y,*line]
    if k==B:line.append(end+12*w)
    else:line+=arc(P+'pipe')[0][1:]
    # Test blind nipples only up to the modeled bore ends.
    test=pipe(1.38,*line)
    v=sum(volume(test,m) for m in solids.values())
    bad=volume(test.translate(2.8*X),solids[k])
    print(k,bend,v,bad,flush=True)
    assert v<.001 and bad>5
    routes['A' if k==A else 'B']=dict(points=np.round(line,4).tolist(),bendMM=round(bend,4),
        overlapMM3=round(v,6),displacedMM3=round(bad,4))
context={}
for key in sorted(followers|{B}):
    v,f,_=a[key]
    context[key]=[np.round(v,5).tolist(),f.tolist()]
Path('dist/purge-context.json').write_text(json.dumps(context,separators=(',',':'))+'\n',newline='\n')
toolbase=np.array([99.,162.1,236.5])
socket=bore(toolbase,toolbase+43*Y,8.15,48)+bore(toolbase+40*Y,toolbase+133*Y,5.,36)
pull=bore(toolbase,toolbase+31*Y,7,48)
access={}
for name,tool in [('driver',socket),('withdrawal',pull)]:
    _,foreign=hits({name:tool},original|set(tb))
    local={k:round(volume(tool,m),5) for k,m in (solids|{k:solid(*v[:2]) for k,v in tb.items()}).items()
           if k!=P+'bolt' and volume(tool,m)>.001}
    print(name,foreign,local,flush=True)
    assert not foreign and not (local.keys()-{A,B})
    access[name]=local
report=dict(accessMM3=access,toolMM=[[toolbase.tolist(),(toolbase+43*Y).tolist(),8.15],[(toolbase+40*Y).tolist(),(toolbase+133*Y).tolist(),5]],axes={key:dict(center=(o-crank).tolist(),unit=u.tolist()) for key,(o,u) in axes.items()},scope='Engine-side comparison only. Both hoses move with the engine. Pipe ends at the modeled stub. No flow, pressure or actual strain validation.',
    installed=len(a),beforeMM3=was,parts=len(new),pairs=count,worstInternalMM3=round(residual,7),
    seatsMM=seats,originalHose=old,candidate=gap,hose=hose,egr=egrgap,followers=sorted(followers),
    roll=roll,routes=routes)
if (D/'sweeps.json').exists():
    sw=json.loads((D/'sweeps.json').read_text())
    for k in ['purge06','throttle06']:assert sw[k]==hashlib.sha256((assets/(k+'.glb')).read_bytes()).hexdigest()
    report['wheels']=sw
Path('dist/purge-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
