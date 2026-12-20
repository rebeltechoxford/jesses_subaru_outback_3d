from check_abs import *
from collections import Counter
d=load('dist/assets')
u=load('dist/assets',['upstream'])
e=load('dist/assets',['epb'])
a=load('dist/assets',['abs'])
control=load('dist/assets',['brake-control'])
solid=build({n:p[:2] for n,p in u.items()})
fixed={n:(v,f) for n,(v,f,m) in d.items() if m.get('layer')!='wheel' and not n.startswith('running.') and v[:,1].min()<1300}
static={**fixed,**{n:(v,f) for n,(v,f,m) in a.items() if m['role']=='fixed'},**{n:(v+master,f) for n,(v,f,m) in control.items()}}

import csv
out=Path('.work/epb')
def distance(b):
    result=fcl.DistanceResult()
    gap=fcl.distance(solid[0],b[0],fcl.DistanceRequest(enable_nearest_points=True),result)
    def name(x,i):return x[2][np.searchsorted(x[1],i,side='right')]
    row=dict(mm=round(gap,4),source=name(solid,result.b1),target=name(b,result.b2),points=np.round(result.nearest_points,4).tolist())
    assert gap>0,row
    return row
def static_check():
    assert len(u)==281
    for bank,mirror in [('RH',-1),('LH',1)]:
        prefix=f'h6.{bank}.port.'
        studs={(1,1):-104, (2,1):-43, (3,1):104, (2,-1):-52, (3,-1):52}
        assert {k for k in u if k.startswith(prefix) and '.stud.' in k}=={
            f'{prefix}{n}.stud.{sign}' for n,sign in studs}
        for (n,sign),y in studs.items():
            vertices=u[f'{prefix}{n}.stud.{sign}'][0]
            assert np.allclose((vertices.min(0)+vertices.max(0))/2,
                               [mirror*(254+31*sign),y-267,469.25],atol=.001,rtol=0)
            washer=u[f'{prefix}{n}.nut.{sign}.flange'][0]
            assert abs(washer[:,2].max()-463)<.001
        assert u[f'h6.{bank}.manifold.gasket'][2]['catalogue']=='44011AG040'
        assert abs(u[f'h6.{bank}.head.flange'][0][:,1].min()+382.5)<.001
    for n,(v,f,m) in u.items():
        t=trimesh.Trimesh(v,f,process=False)
        t.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
        assert t.is_volume and t.nondegenerate_faces().all(),n
    # Separate mating half of the existing joint and provisional floor closure.
    proxies={};contacts={}
    hits(solid,build(static),proxies,0)
    assert {y for x,y in proxies}=={'ref.shield10'}
    body={k:q for k,q in static.items() if k!='ref.shield10'}
    hits(solid,build({n:p[:2] for n,p in e.items()}),contacts,0)
    matches={('h6.joint.outlet.gasket','epb.H6.'+t) for t in ['centre.pipe','inlet.joint']}
    matches.update({('h6.joint.spring.joint.'+s+'.shaft','epb.H6.'+t+'.stud') for s,t in [('-1','right'),('1','left')]})
    assert set(contacts)==matches,contacts
    obj={n:build({n:(v,f)})[0] for n,(v,f,m) in u.items()}
    adj={n:set() for n in obj}
    for x,y in combinations(obj,2):
        if fcl.collide(obj[x],obj[y],fcl.CollisionRequest(),fcl.CollisionResult()):
            adj[x].add(y);adj[y].add(x)
    for bank in ('LH','RH'):
        assert adj[f'h6.{bank}.manifold.gasket']=={f'h6.{bank}.port.{i}.fire.ring' for i in (1,2,3)}
    # A running clearance separates the helical thread surfaces.
    for stud in (k for k in u if '.port.' in k and '.stud.' in k):
        assert not adj[stud],(stud,adj[stud])
        for suffix in ('','.flange'):
            nut=stud.replace('.stud.','.nut.')+suffix
            gap=fcl.distance(obj[stud],obj[nut])
            assert 0 < gap < .07,(stud,nut,gap)
            adj[stud].add(nut)
            adj[nut].add(stud)
    st=[next(iter(obj))];seen=set()
    while st:
        z=st.pop()
        if z not in seen:seen.add(z);st.extend(adj[z])
    assert len(seen)==len(u),set(u)-seen
    def subset(prefix):return distance(build({k:q for k,q in body.items() if k.startswith(prefix)}))
    gaps=dict(body=distance(build(body)),crossmember=subset('structure.bridge'),transmission=subset('structure.gear.'),floorShield=subset('structure.ub.tunnel'),hydraulics=subset('abs.'))
    (out/'front-static.json').write_text(json.dumps(dict(gaps=gaps,connected=len(seen),substituted=sorted(proxies),joint=sorted(contacts))))
    print({k:[v['mm'],v['source'],v['target']] for k,v in gaps.items()})
def run(side):
    g=groups(d,'front',side)
    del g['structure']
    for key,(v,f,m) in a.items():
        if m.get('channel')=='F'+side[0] and m['role'] not in ['fixed','flex']:
            g[m['role']][key]=(v,f)
    # Bound every angle of wheel rotation by axial coordinate and radial extent.
    sign=1 if side=='LH' else -1
    center=V(sign*775,0,350.9)
    radius=0;lo=1e9;hi=-lo
    for k,(v,f,m) in d.items():
        if (m.get('layer')=='wheel' or m.get('part')=='sensor') and '.front.'+side+'.' in k:
            r=v-center
            radius=max(radius,np.max(norm(r[:,1:],axis=1)))
            lo=min(lo,r[:,0].min());hi=max(hi,r[:,0].max())
    assert radius>320
    width=max((v[:,0]*sign).max() for v,f,m in u.values())
    meshes={k:build(p) for k,p in g.items()}
    rows=[]
    for s in report[side]['front']['samples']:
        M=matrix(s);M.update(tire=M['hub'],barrel=M['hub'])
        h=M['hub'];spinGap=sign*at(h,center)[0]+min(lo*sign*h[0,0],hi*sign*h[0,0])-radius*norm(h[0,1:3])-width
        assert spinGap>0
        best=None
        for k,b in meshes.items():
            if k=='spring':
                b=build({n:(v@M[k][:3,:3].T+M[k][:3,3],f) for n,(v,f) in g[k].items()})
            else:b[0].setTransform(fcl.Transform(M[k][:3,:3].copy(),M[k][:3,3].copy()))
            row=distance(b)
            if best is None or row['mm']<best['mm']:best=row
        flex=distance(build({n:tube(p,r) for n,(r,p) in spans('front',side,M).items()}))
        rows.append(dict(side=side,z=s['z'],angle=s['tick']*18,spin=round(spinGap,3),flex=flex['mm'],**best))
    assert len(rows)==260
    print(side,min(rows,key=lambda r:r['mm']),min(r['spin'] for r in rows))
    (out/('front-'+side+'.json')).write_text(json.dumps(rows))
def merge():
    summary=json.loads((out/'front-static.json').read_text())
    rows=sum([json.loads((out/('front-'+s+'.json')).read_text()) for s in ['LH','RH']],[])
    assert len(rows)==520
    summary['closest']=min(rows,key=lambda r:r['mm'])
    summary['spin']=min(r['spin'] for r in rows)
    summary['flex']=min(r['flex'] for r in rows)
    Path('upstream-report.json').write_text(json.dumps(summary,indent=2)+'\n',newline='\n')
    with open('dist/upstream-sweep.csv','w',newline='') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow('side hub_mm steering_deg nearest_mm source target hose_or_lead_mm spin_lateral_bound_mm x1 y1 z1 x2 y2 z2'.split())
        for r in rows:w.writerow([r[k] for k in ['side','z','angle','mm','source','target','flex','spin']]+sum(r['points'],[]))
if __name__=='__main__':
    if sys.argv[1]=='merge':merge()
    elif sys.argv[1]=='static':static_check()
    else:run(sys.argv[1])
