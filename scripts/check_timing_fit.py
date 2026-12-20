"""Register the timing study to the crank, case and exterior in local mm."""
from collections import Counter, defaultdict
import math, json, fcl
from pathlib import Path
import numpy as np
from linked_sweep import load,build,rot,Y
from check_abs import hits

root=Path('dist')
assets=root/'assets'
timing=load(assets,['ez36-timing'])
layout=json.loads((root/'timing-layout.json').read_text())
routes={r['key']:r for r in layout['routes']}
groups=defaultdict(dict)
for name,(v,f,m) in timing.items():
    motion=m.get('orbit','fixed')
    if 'link' in m:
        motion='pin' if '.pin.' in name else 'plate'
    groups[m['channel'],motion][name]=(v,f)
report={'method':'FCL triangle pairs at crank 0 for each separate export. Contacts can include intended interfaces. Closed-shell containment at zero is screened separately against the exterior.'}
for fname in ['ez36','ez36-case','ez36-internals']:
    target=build({k:(v,f) for k,(v,f,m) in load(assets,[fname]).items()})
    pairs={}
    for items in groups.values():
        hits(build(items),target,pairs,0)
    print(fname,len(pairs),Counter(y for x,y in pairs).most_common(5),flush=True)
    report[fname]=dict(count=len(pairs),byPart=dict(sorted(Counter(y for x,y in pairs).items())),pairs=sorted(pairs))
# Keep the last complete report available while the 721-state check runs.
assert report['ez36-internals']['count']==0
# A surface crossing test misses a small part enclosed in solid material.
# For each connected shell whose bounds fit inside the other mesh, evaluate
# the oriented solid angle from a representative vertex in both directions.
outside=load(assets,['ez36'])
assert len(outside)==1205
def containment(a,b):
    keys=list(b)
    boxes=np.array([[v.min(0),v.max(0)] for v,f,m in b.values()])
    found=[]
    for name,(v,f,m) in a.items():
        portions=[v]
        if '.link.' in name:
            mid=(v[:,1].max()+v[:,1].min())/2
            portions=[v[v[:,1]<mid],v[v[:,1]>mid]]
        for cloud in portions:
            inside=(boxes[:,0]<=cloud.min(0)+1e-5)&(boxes[:,1]>=cloud.max(0)-1e-5)
            for i in np.flatnonzero(inside.all(axis=1)):
                p,t,_=b[keys[i]]
                rays=p-cloud[0]
                rays/=np.linalg.norm(rays,axis=1)[:,None]
                u,w,h=(rays[t[:,j]] for j in range(3))
                dot=lambda x,y:(x*y).sum(axis=1)
                angle=2*np.arctan2(dot(u,np.cross(w,h)),1+dot(u,w)+dot(w,h)+dot(h,u)).sum()
                if abs(angle)>2*math.pi:found.append((name,keys[i]))
    return found
enclosed=containment(timing,outside)+containment(outside,timing)
print('contained',len(enclosed),enclosed[:5],flush=True)
assert not enclosed
baseline=json.loads(Path('documentation/phase06-evidence/timing-before.json').read_text())
assert all(report[k]['count']==0 for k in ('ez36','ez36-case','ez36-internals'))
assert len(baseline['ez36']['pairs'])==527
with (root/'timing-resolution.csv').open('w',newline='') as f:
    import csv
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['timing_part','installed_part','geometry_change','initial_pose','motion'])
    for a,b in baseline['ez36']['pairs']:
        assert a in timing and b in outside
        if 'crankcase' in b:change='Adjuster setback and pump boss registration'
        elif any(s in b for s in ('pan','sump','stamped')):change='Through well, shaft port and raised pickup'
        elif 'cam.boss' in b:change='Hollow AVCS dome'
        elif any(s in b for s in ('chain','timing','diagonal','front.mount')):change='Open cover, extended rim and face hardware'
        else:change='Filler, pressure and coolant hardware registration'
        writer.writerow([a,b,change,'clear','checked' if 'link' in timing[a][2] or 'orbit' in timing[a][2] else 'fixed'])
exterior=build({n:(v,f) for n,(v,f,m) in outside.items()})
report['installed']={'baselinePairs':527,'resolved':527,'casePairsResolved':8,'initialContainment':enclosed,'rigidAngles':721,'chainSteps':{}}
# The crank/rod solver uses the same firing order as check_engine_case.
ref=json.loads(Path('crank-reference.json').read_text())
val={k:item['value'] for k,item in ref['values'].items()}
pitch=val['pinPitchMM']
r=val['throwMM']
length=val['rodLengthMM']
parts=load(root/'assets',['ez36-internals'])

def pose(key,theta):
    if key=='crank': return rot(Y,math.radians(theta)),np.zeros(3)
    if key=='mains': return np.eye(3),np.zeros(3)
    label,n=key.split('.')
    c=ref['cylinders'][int(n)-1]
    b=1 if c['bank']=='LH' else -1
    # Derive pin positions independently from ignition order, not phaseDeg.
    t=math.radians(theta-120*val['firingOrder'].index(int(n)))
    pin=np.array([b*r*math.cos(t),(int(n)-3.5)*pitch,-b*r*math.sin(t)])
    dx=b*math.sqrt(length**2-pin[2]**2)
    if label=='piston':return np.eye(3),np.array([pin[0]+dx,pin[1],0.])
    return rot(Y,math.atan2(pin[2],dx)),pin


by=defaultdict(dict)
for key,(v,f,m) in parts.items():
    label=m['body']
    R,P=pose(label,0)
    by[label][key]=((v-P)@R,f)
bodies={k:build(mesh) for k,mesh in by.items()}

# One complete alternating-link period covers every integer-degree pose
# against the circular nose. All other crank parts are behind these planes.
otherY=min(v[:,1].min() for k,(v,f,m) in parts.items() if k!='ezi.crank.nose')
nose=build({'ezi.crank.nose':parts['ezi.crank.nose'][:2]})
collision={}
for k,rte in routes.items():
    chain={**groups[k,'pin'],**groups[k,'plate']}
    assert max(v[:,1].max() for v,f in chain.values())<otherY
    # A conservative bound for each link uses its furthest vertex from the
    # link midpoint and the minimum midpoint radius over the repeating period.
    pts=np.array(rte['samples'])
    period=int(720/rte['advance'])
    t=(np.arange(rte['count'])+rte['offset']/rte['pitch']+np.arange(period)[:,None]*rte['advance']/360)*12
    i=t.astype(int)
    p=pts[i%len(pts)]+(pts[(i+1)%len(pts)]-pts[i%len(pts)])*(t-i)[:,:,None]
    start=p[0]
    old=np.roll(start,-1,axis=0)-start
    for angle,row in enumerate(p):
        new=np.roll(row,-1,axis=0)-row
        delta=np.arctan2(old[:,1],old[:,0])-np.arctan2(new[:,1],new[:,0])
        posed={}
        for name,(v,f) in chain.items():
            j=timing[name][2]['link']
            vv=v.copy()
            vv[:,[0,2]]=(v[:,[0,2]]-start[j])@rot(Y,delta[j])[[0,2]][:,[0,2]].T+row[j]
            posed[name]=(vv,f)
        hits(build(posed),exterior,collision,angle)
    report['installed']['chainSteps'][k]=period
    print('installed',k,len(collision),list(collision)[:3],flush=True)
    assert not collision
    # The browser rotates rigid plates around their leading pin. Carry
    # the initial half-chord with that rotation, including pitch variation.
    delta=np.roll(p,-1,axis=1)-p
    lengths=np.linalg.norm(delta,axis=2,keepdims=True)
    # Conservatively enclose every index of the alternating chain.
    allowance=(lengths.max()-lengths.min())/2
    p=(p+np.roll(p,-1,axis=1))/2
    reach=max(np.linalg.norm(v[:,[0,2]]-p[0,timing[name][2]['link']],axis=1).max() for name,(v,f) in chain.items())
    ys=max(v[:,1].max() for v,f in chain.values())
    shaft=parts['ezi.crank.nose'][0]
    radius=14.901 if ys<-182.001 else 30.001
    assert np.linalg.norm(shaft[shaft[:,1]<-182.001][:,[0,2]],axis=1).max()<14.901
    assert np.linalg.norm(shaft[:,[0,2]],axis=1).max()<30.001
    margin=np.linalg.norm(p,axis=2).min()-reach-radius-allowance
    print(k,'conservative chain radial margin',margin,ys,flush=True)
    report[k+'NoseLowerBoundMM']=round(float(margin),4)
    assert margin>0
check=[]
for (bank,key),items in groups.items():
    if key in ('plate','pin'):continue
    # Only the nose extends into the front planes.
    bodiesHere=bodies if max(v[:,1].max() for v,f in items.values())>=otherY else {'crank':nose}
    target=build(items)
    center=np.zeros(3)
    rate=0
    if key!='fixed':
        gear=next((g for g in routes.get(bank,{}).get('gears',[]) if g['key']==key),{})
        center=np.array([gear.get('x', -layout['pump']['e'] if key=='outer' else 0),0,gear.get('z',layout['idlerZ'])])
        rate=timing[next(iter(items))][2]['rate']
    check.append((target,bodiesHere,center,rate))
for degree in range(721):
    for label,body in [*bodies.items(),('crank',nose)]:
        R,P=pose(label,degree)
        body[0].setTransform(fcl.Transform(R,P))
    for target,subset,center,rate in check:
        R=rot(Y,math.radians(degree*rate))
        target[0].setTransform(fcl.Transform(R,center-R@center))
        if rate:hits(target,exterior,collision,degree)
        for body in subset.values():
            hits(body,target,collision,degree)
    if degree%180==0: print(degree,len(collision),list(collision)[:3],flush=True)
assert not collision
report['movingFit']={'states':721,'crankMechanismToRigidDrivePairs':len(collision),'method':'Integer-degree triangle sweep against rotating gears, pump and fixtures. Chains bounded by link reach, nose radius and axial planes. Installed exterior checked against rigid rotation and all repeating alternating plate positions. Alternate case static only.'}
# Never publish a partial sweep to a parallel browser or build check.
from tempfile import NamedTemporaryFile
with NamedTemporaryFile('w',dir=root,delete=False,encoding='utf8',newline='\n') as pending:
    pending.write(json.dumps(report,indent=2)+'\n')
Path(pending.name).replace(root/'timing-fit.json')
