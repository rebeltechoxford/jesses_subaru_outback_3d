"""Replay linked poses with the installed EPB variants and ABS routing."""
from parking_routes import *
from check_abs import hits,show
import csv

folder='dist/assets'
data=load(folder)
extra=load(folder,['epb'])
hyd=load(folder,['abs'])
assert len(extra)==324
for k,(v,f,m) in extra.items():
    mesh=trimesh.Trimesh(v,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
    assert mesh.is_volume and mesh.nondegenerate_faces().all(),k
    if 'replaces' in m:
        orig=data.pop(m['replaces'])
        assert abs(v.min(0)-orig[0].min(0)).max()<.01
        assert abs(v.max(0)-orig[0].max(0)).max()<.01
def consider(body,obstacles):
    result=fcl.DistanceResult()
    d=fcl.distance(body[0],obstacles[0],fcl.DistanceRequest(enable_nearest_points=True),result)
    assert d>0,(body[2][0],obstacles[2][0])
    def part(obj,n):return obj[2][np.searchsorted(obj[1],n,side='right')]
    return dict(mm=round(d,3),source=part(body,result.b1),target=part(obstacles,result.b2),points=np.round(result.nearest_points,5).tolist())

def inspect():
    # The shell study used a flat end closure at y=2315 and an apron
    # continuing through the whole tank bay. Report those conflicts before
    # substituting the installed covers behind the forward floor panels.
    old=build({k:data[k][:2] for k in ['ref.apron1','ref.shield11']})
    touched={}
    hits(old,build({n:(v,f) for n,(v,f,m) in extra.items() if m['role']=='fixed'}),touched,0)
    assert set(a for a,b in touched)=={'ref.apron1','ref.shield11'}
    del data['ref.shield11']
    v,f,m=data['ref.apron1']
    apron=trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(v,f,process=False),[0,-1,0],[0,1988,0])
    data['ref.apron1']=(apron.vertices,apron.faces,m)
    # Replace the generic box under the rear silencers, retaining the
    # individual rear heat shields, floor, valance and exhaust outlets.
    rearProxy=['ref.apron2','ref.shield20','ref.shield21']
    hits(build({k:data[k][:2] for k in rearProxy}),build({n:(v,f) for n,(v,f,m) in extra.items() if m['groupID']=='exhaust'}),touched,0)
    for k in rearProxy:del data[k]
    categories={}
    for n,(v,f,m) in extra.items():
        if m['role']!='fixed':continue
        g=m['typeID'] if m['groupID']=='tank' else m['groupID']
        categories.setdefault(g,{})[n]=(v,f)
    solids={k:build(v) for k,v in categories.items()}
    results={}
    for a,b in combinations(solids,2):hits(solids[a],solids[b],results,0)
    expected={('epb.LH.tunnel.clip.stud','epb.Fuel.shield.front.attachment'),
              ('epb.LH.band.clip.stud','epb.LH.band.clip.seat')}
    for s,name,hand in [('LH','left','1'),('RH','right','-1')]:
        a='epb.'+s+'.'
        expected.update(('epb.EPB.'+name+'.'+end,a+'bowden.casing') for end in ['boot.0','boot.1','boot.2','sheath.seat'])
        expected.add(('epb.Fuel.saddle.tank.envelope',a+'tank.band'))
        for j in ['0','1']:
            expected.add((a+'tank.band',a+'protector.boss.'+j))
            expected.update((a+'tank.protector','epb.Fuel.shield.'+part+'.'+hand+'.'+j) for part in ['spacer','ear'])
    assert set(results)==expected,set(results)^expected
    # Reject self-intersecting faces even when edge topology is watertight.
    for n,(v,f,m) in extra.items():
        if m['groupID'] not in ['tank','exhaust']:continue
        t=trimesh.Trimesh(v,f,process=False)
        t.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
        obj=build({n:(t.vertices,t.faces)})[0]
        r=fcl.CollisionResult()
        fcl.collide(obj,obj,fcl.CollisionRequest(num_max_contacts=500000,enable_contact=True),r)
        assert len(r.contacts)<500000,n
        ij=np.array([(c.b1,c.b2) for c in r.contacts if c.b1<c.b2])
        if len(ij):
            adjacent=(t.faces[ij[:,0],:,None]==t.faces[ij[:,1],None,:]).any(axis=(1,2))
            assert adjacent.all(),(n,len(ij)-adjacent.sum())
        if n.endswith('saddle.tank.envelope'):
            volume=round(t.volume/1.e6,3)
            # Thin-wall sensitivity using SU3A listing, not an OEM wall thickness.
            wall=1.016
            inner=round((t.volume-wall*t.area)/1.e6,3)
            assert inner>70
            dimensions=dict(bounds=np.ptp(t.vertices,axis=0).round(3).tolist(),areaM2=round(t.area/1e6,5),thinWallLitres=inner,scenarios=[])
            # Falsification check only. Catalogue dimensions have no datum.
            fixtures=build({k:(x,i) for k,(x,i,_) in {**data,**extra,**hyd}.items() if k.startswith(('structure.','epb.EPB.','abs.')) and x[:,1].max()>1750 and x[:,1].min()<2900})
            for name,size in [('SU3A',[1041,787,343]),('42012AJ01A listing',np.array([46.3,34.5,11])*25.4)]:
                c=(v.min(0)+v.max(0))/2
                scaled=c+(v-c)*size/np.ptp(v,axis=0)
                collisions={}
                hits(build({n:(scaled,f)}),fixtures,collisions,name)
                dimensions['scenarios'].append(dict(name=name,size=np.round(size,2).tolist(),contacts=sorted(b for a,b in collisions)))
    print('Envelope volume, L',volume)
    body=build({n:data[n][:2] for n in data if n.startswith('structure.ub.muffler.')})
    targets={k:solids[k] for k in ['vessel','guard','shield']}
    targets['muffler']=body
    targets['exhaust']=solids['exhaust']
    fixed={'drive':solids['drive']}
    for side in ['LH','RH']:
        fixed[side]=build({k:obj for k,obj in categories['route'].items() if k.startswith('epb.'+side+'.') and k.endswith(('bowden.casing','chafe.sleeve'))})
    gaps={k:{g:consider(o,t) for g,t in targets.items()} for k,o in fixed.items()}
    gaps['exhaust']={k:consider(solids['exhaust'],targets[k]) for k in ['vessel','guard','shield','muffler']}
    structure=build({k:(v,f) for k,(v,f,m) in data.items() if k.startswith(('structure.','ref.')) and not k.endswith('.exhaust') and m.get('layer')!='wheel' and v[:,1].max()>1150})
    gaps['exhaust']['structure']=consider(solids['exhaust'],structure)
    for k,a in gaps.items():print(k,[(g,d['mm']) for g,d in a.items()])
    return dict(dimensions=dimensions,grossLitres=volume,fixed=gaps,priorShellContacts=sorted(touched),staticPairs=sorted(results)),targets

def contacts(side,result,total):
    # Only the two casing terminations, the existing shoe hardware and the
    # specified mounting interfaces may touch. Static pairs are evaluated once.
    a='epb.'+side+'.'
    b='running.rear.'+side+'.'
    seats=['epb.EPB.'+k for k in ['floor.seat.1','floor.seat.2','rear.floor.foot','spacer.1','spacer.2','stud.1','stud.2']]
    seats.append(a+'front.band.anchor')
    allowed={(k,p) for k in seats for p in ['ref.floor','structure.ub.heelPan']}
    allowed.add((a+'rear.band.ear','structure.rear.leading'))
    allowed.update((a+'outer.'+k,'structure.ub.'+side+'.rearRail') for k in ['stud','lug'])
    allowed.add((a+'rail.foot','structure.rear.'+side+'.support.rib'+('1' if side=='LH' else '0')))
    allowed.update((a+'secondary.web',b+n) for n in ['bar0','bar1','hold0','shoe0'])
    allowed.update(('epb.H6.'+label+'.tip.adapter','ref.'+hand+'.exhaust') for label,hand in [('left','LH'),('right','RH')])
    for end in ['bowden.casing','crimp.sleeve']:
        pair=('span',a+end)
        allowed.add(pair)
        assert len(result[pair])==total
    assert (a+'outer.stud','structure.ub.'+side+'.rearRail') in result
    assert (a+'rear.band.ear','structure.rear.leading') in result
    assert not set(result)-allowed,set(result)-allowed
    assert (a+'rail.foot','structure.rear.'+side+'.support.rib'+('1' if side=='LH' else '0')) in result
    for k in ['epb.EPB.floor.seat.1','epb.EPB.floor.seat.2','epb.EPB.rear.floor.foot',a+'front.band.anchor']:
        assert (k,'structure.ub.heelPan') in result

def check(side,targets,quick=False):
    sign=1 if side=='LH' else -1
    sub=groups(data,'rear',side)
    for k,(v,f,m) in hyd.items():
        if m['role']=='fixed' or m['channel']=='R'+side[0] and m['role']!='flex':
            sub[m['role']][k]=(v,f)
    # Include the central tunnel forward of the wheel group's broad phase.
    sub['structure'].update({n:(v,f) for n,(v,f,m) in data.items() if n.startswith(('ref.','structure.')) and m.get('layer')!='wheel' and v[:,1].max()>=1150 and v[:,1].max()<1850})
    rigid={k:build(v) for k,v in sub.items()}
    ep={k:build({n:(v,f) for n,(v,f,m) in extra.items() if m['channel'] in (side,'EPB','Fuel','H6') and m['role']==k}) for k in ['fixed','hub']}
    result={}
    samples=[]
    rotations=[]
    p=V(sign*775,2740,350.9)
    for part,angles in [('sensor',range(0,360,3)),('spoke',range(0,72,6))]:
        items={n:o for n,o in sub['hub'].items() if (data[n][2].get('part')=='sensor' if part=='sensor' and n in data else '.spoke' in n)}
        assert len(items)==5
        obj=build(items)
        rotations.extend((obj,angle,move(p,rot(X,np.deg2rad(angle)))) for angle in angles)
    for idx,sample in enumerate(report[side]['rear']['samples']):
        z=sample['z']
        if quick and z not in (-25,0,50):continue
        M=matrix(sample)
        M.update(structure=I,tire=M['hub'],barrel=M['hub'])
        bend={}
        fixed,line=path(side,M,bend)
        assert abs(norm(np.diff(line,axis=0),axis=1).sum()-291)<.001
        flex=build({'span':tube(line,radius)})
        bundles=build({n:tube(a,r) for n,(r,a) in spans('rear',side,M).items()})
        T=M['hub']
        ep['hub'][0].setTransform(fcl.Transform(T[:3,:3].copy(),T[:3,3].copy()))
        probes=[flex,*ep.values()]
        for k,(o,_,_) in rigid.items():
            if k=='spring':
                rigid[k]=build({n:(v@M[k][:3,:3].T+M[k][:3,3],f) for n,(v,f) in sub[k].items()})
            else:o.setTransform(fcl.Transform(M[k][:3,:3].copy(),M[k][:3,3].copy()))
            for g,obj in enumerate(probes):
                if idx and g==1 and k in ('structure','fixed'): continue
                hits(obj,rigid[k],result,z)
        for obj in probes:hits(obj,bundles,result,z)
        for a,b in combinations(probes,2):hits(a,b,result,z)
        if not quick:
            for obj,angle,spin in rotations:
                T=M['hub']@spin
                obj[0].setTransform(fcl.Transform(T[:3,:3].copy(),T[:3,3].copy()))
                for m in probes:
                    assert not fcl.collide(obj[0],m[0],fcl.CollisionRequest(),fcl.CollisionResult()),(side,z,angle)
        gap=min(fcl.distance(flex[0],rigid[k][0]) for k in ['tire','barrel'])
        def clearance(o):
            result=fcl.DistanceResult()
            gap=fcl.distance(flex[0],o[0],fcl.DistanceRequest(enable_nearest_points=True),result)
            return gap,o[2][np.searchsorted(o[1],result.b2,side='right')],np.round(result.nearest_points,5).tolist()
        nearby,obstacle,points=min(clearance(o) for o in [bundles,*rigid.values()])
        zone={name:consider(flex,target) for name,target in targets.items()}
        # The sweep uses the exported casing and the solved, changing span.
        assert bend['combined'][0]>radius
        moving=[o for k,o in rigid.items() if k not in ('structure','fixed')]+[bundles,ep['hub']]
        suspension=min((consider(targets['exhaust'],o) for o in moving),key=lambda d:d['mm'])
        samples.append(dict(z=z,bend=bend,exhaustMoving=suspension,zone=zone,line=np.round(line,5).tolist(),wheel=round(gap,3),nearest=round(nearby,3),obstacle=obstacle,points=points))
    contacts(side,result,len(samples))
    print(side,min(a['wheel'] for a in samples),min(a['nearest'] for a in samples))
    return dict(samples=samples,rotations=len(samples)*len(rotations),contacts=[[x,y,len(l)] for (x,y),l in sorted(result.items())])
if __name__=='__main__':
    # Swept spans stay on their own side of the centre plane, well aft of
    # front running gear. The centre-mounted drive is shared and stationary.
    assert min(v[:,1].min() for v,_,_ in extra.values())>1150
    assert max(v[:,1].max() for k,(v,_,_) in data.items() if '.front.' in k and k.startswith(('running.','ref.front.')))<1100
    for side,sign in [('LH',1),('RH',-1)]:
        for n,(v,f,m) in extra.items():
            if m['channel']==side and m['role']!='fixed':assert min(v[:,0]*sign)>550
        for s in report[side]['rear']['samples']:
            assert min(path(side,matrix(s))[1][:,0]*sign)>550
    left,right=[build({n:(v,f) for n,(v,f,m) in extra.items() if m['channel']==s and m['role']=='fixed'}) for s in ['LH','RH']]
    assert fcl.distance(left[0],right[0])>0
    quick='quick' in sys.argv
    installation,targets=inspect()
    logs={side:check(side,targets,quick) for side in ('LH','RH')}
    if not quick:
        Path('epb-report.json').write_text(json.dumps(dict(radius=radius,installation=installation,**logs),separators=(',',':'))+'\n',newline='\n')
        with open('dist/epb-sweep.csv','w',newline='') as file:
            w=csv.writer(file,lineterminator='\n')
            w.writerow(['side','travel_mm','free_span_mm','span_to_tire_or_barrel_mm','span_to_surroundings_mm','nearest_part','span_to_tank_mm','span_to_protector_mm','span_to_tunnel_shield_mm','span_to_rear_shields_mm','span_to_exhaust_mm','fixed_min_radius_mm','flex_min_radius_mm','run_min_radius_mm','exhaust_to_moving_mm','nearest_moving_part'])
            for side,row in logs.items():
                for s in row['samples']:w.writerow([side,s['z'],291,s['wheel'],s['nearest'],s['obstacle'],*[s['zone'][k]['mm'] for k in targets],*[s['bend'][k][0] for k in ['casing','free','combined']],s['exhaustMoving']['mm'],s['exhaustMoving']['target']])
