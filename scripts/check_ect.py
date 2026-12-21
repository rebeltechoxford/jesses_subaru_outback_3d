"""Installed E8 inspection. Estimated rigid rocker and length-constrained lead."""
from ect import *
from check_water import a,p,near,triangles,build,fcl,keys,lo,hi
from check_atf import axes,crank,rot,radians,moving
from check_installed_access import closest
from scipy.spatial import cKDTree
from itertools import combinations

group={k:v[2]['ectRole'] for k,v in a.items() if v[2].get('ectRole')}
trunk='ez.LH.harness.trunk'
assert len(group)==14
pairs=set()
for k in group:
    m=p(k)
    assert m.volume()>0 and len(m.decompose())==1
    for j in near(m):
        if j==k or (j,k) in pairs:continue
        pairs.add((k,j))
        if j.startswith(('ref.','structure.')):
            assert fcl.distance(triangles(k),triangles(j))>0
        else:
            assert abs((m^p(j)).volume())<.001,(k,j)
seats=[(sender,P+'socket'),(P+'wrap',trunk),(plug,P+'latch')]
for i in '12':
    route=['socket','blade.'+i,'terminal.'+i,'core.'+i,'wire.'+i,'seal.'+i]
    seats.extend((P+l,P+r) for l,r in zip(route,route[1:]))
    seats.extend([(plug,P+'terminal.'+i),(P+'seal.'+i,plug),(P+'wire.'+i,P+'wrap')])
gaps={k+' / '+j:round(p(k).min_gap(p(j),1),6) for k,j in seats}
assert max(gaps.values())<.1,gaps
blocked=abs((p(P+'latch').translate(Z)^p(P+'socket')).volume())
assert blocked>1
ids={}
for k,role in group.items():
    if role!='flex':continue
    v,f=surface(k[len(P):],0)
    err,q=cKDTree(v).query(a[k][0])
    assert err.max()<.0001 and len(np.unique(q))==len(v)
    ids[k]=q.tolist()
print('pairs',len(pairs),'blocked',blocked,'mates',len(gaps),max(gaps.values()),flush=True)
def target(test):return build({k:a[k][:2] for k in keys if test(k)})
adjacent={keys[i] for i in np.flatnonzero(np.all((hi>[113,-270,63])&(lo<[370,-50,306]),axis=1))}-set(group)-{sender,trunk}
targets=dict(nearby=target(lambda k:k in adjacent),belt=target(lambda k:k==C+'serpentine.belt'),
    compressor=target(lambda k:k.startswith((C+'compressor.',C+'ac.'))),
    fuel=target(lambda k:k=='p08.fuel.fuel.crossover'),high=target(lambda k:k.startswith('p12.high')))
def pose(k,t,angle):
    v,f=a[k][:2]
    role=group[k]
    if role=='flex':return surface(k[len(P):],t)
    if role=='latch':v=moving(v,hinge,rot(X,radians(angle)))
    if role!='fixed':v=v+Z*t
    return v,f
def check(t,angle):
    raw={k:pose(k,t,angle) for k in group}
    body=build(raw)[0]
    clearance={s:closest(body,obj) for s,obj in targets.items()}
    assert min(d[0] for d in clearance.values())>0,(t,angle,clearance)
    solids={k:solid(*q) for k,q in raw.items()}
    worst=0.
    for k,j in combinations(list(group)+[sender,trunk],2):
        if k not in group or group[k]==group.get(j) and group[k] in ('free','fixed'):continue
        v=abs((solids[k]^(solids[j] if j in group else p(j))).volume())
        # Coplanar 166 mm interface round-trips through float32 node transforms.
        if (k,j)==(P+'socket',sender):
            assert abs(a[k][0][:,2].min()-a[j][0][:,2].max())<.00002 and v<.002
            continue
        worst=max(v,worst)
        assert v<.001,(k,j,t,angle,v)
    removed=min(solids[k].min_gap(solids[j],10) for k in group if group[k]!='fixed' for j in group if group[j]=='fixed')
    return dict(lift=t,angle=angle,clearance=clearance,worstMM3=round(worst,7),separationMM=round(removed,5))
motion=[(0,-i) for i in range(12)]+[(i/2,-11) for i in range(1,25)]+[(12,-i) for i in range(10,-1,-1)]
samples=[]
for t,r in motion:
    samples.append(check(t,r))
    if len(samples)%10==1:print(len(samples),samples[-1],flush=True)
assert samples[-1]['separationMM']>1
flex=[]
bends=[]
lengths=[]
for i in range(25):
    center,U,V,half,bend=frames(i/2)
    flex.append(np.column_stack([center,U,V,half]).round(7).tolist())
    bends.append(round(bend,4))
    lengths.append(round(float(norm(np.diff(center,axis=0),axis=1).sum()),5))
assert np.ptp(lengths)<.03
fixed=target(lambda k:k in adjacent and not k.startswith(('ez.','tm.','vt.','oil.','ezi.')))
roll=[]
for name,(origin,u) in axes.items():
    for deg in np.linspace(-3,3,25):
        R=rot(u,radians(deg))
        body=build({k:(moving(a[k][0],origin-crank,R),a[k][1]) for k in group})[0]
        gap=closest(body,fixed)
        assert gap[0]>0,(name,deg,gap)
        roll.append(dict(axis=name,deg=float(deg),gap=gap))
print('released',samples[-1],'bend',min(bends),'span',np.ptp(lengths),'roll',min(r['gap'] for r in roll))
report=dict(scope='Estimated rocker, sleeve and branch. Seated engine roll against fixed non-engine neighbors. No hand, electrical or seal validation.',
    socketSeatResidualMM3=round(abs((p(P+"socket")^p(sender)).volume()),7),installed=len(a),pairs=len(pairs),seatsMM=gaps,blockedMM3=round(blocked,5),samples=samples,bendMM=bends,lengthMM=lengths,
    roll=roll,hinge=hinge.tolist(),indices=ids,flex=flex)
Path('dist/ect-fit.json').write_text(json.dumps(report,separators=(',',':'))+'\n',newline='\n')
