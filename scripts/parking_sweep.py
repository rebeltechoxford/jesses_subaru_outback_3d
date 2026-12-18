"""Replay linked poses with the installed EPB variants and ABS routing."""
from parking_routes import *
from check_abs import hits,show
import csv

folder='dist/assets'
data=load(folder)
extra=load(folder,['epb'])
hyd=load(folder,['abs'])
assert len(extra)==189
for k,(v,f,m) in extra.items():
    mesh=trimesh.Trimesh(v,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
    assert mesh.is_volume and mesh.nondegenerate_faces().all(),k
    if 'replaces' in m:
        orig=data.pop(m['replaces'])
        assert abs(v.min(0)-orig[0].min(0)).max()<.01
        assert abs(v.max(0)-orig[0].max(0)).max()<.01
def contacts(side,result,total):
    # Only the two casing terminations, the existing shoe hardware and the
    # specified mounting interfaces may touch. Static pairs are evaluated once.
    a='epb.'+side+'.'
    b='running.rear.'+side+'.'
    seats=['epb.EPB.'+k for k in ['floor.seat.1','floor.seat.2','rear.floor.foot','spacer.1','spacer.2','stud.1','stud.2']]
    seats.extend([a+'clamp.pad',a+'clamp.stud'])
    allowed={(k,p) for k in seats for p in ['ref.floor','structure.ub.heelPan']}
    allowed.add((a+'rail.foot','structure.rear.'+side+'.support.rib'+('1' if side=='LH' else '0')))
    allowed.update((a+'secondary.web',b+n) for n in ['bar0','bar1','hold0','shoe0'])
    for end in ['bowden.casing','crimp.sleeve']:
        pair=('span',a+end)
        allowed.add(pair)
        assert len(result[pair])==total
    assert not set(result)-allowed,set(result)-allowed
    assert (a+'rail.foot','structure.rear.'+side+'.support.rib'+('1' if side=='LH' else '0')) in result
    for k in ['epb.EPB.floor.seat.1','epb.EPB.floor.seat.2','epb.EPB.rear.floor.foot',a+'clamp.stud']:
        assert (k,'structure.ub.heelPan') in result

def check(side,quick=False):
    sign=1 if side=='LH' else -1
    sub=groups(data,'rear',side)
    for k,(v,f,m) in hyd.items():
        if m['role']=='fixed' or m['channel']=='R'+side[0] and m['role']!='flex':
            sub[m['role']][k]=(v,f)
    rigid={k:build(v) for k,v in sub.items()}
    ep={k:build({n:(v,f) for n,(v,f,m) in extra.items() if m['channel'] in (side,'EPB') and m['role']==k}) for k in ['fixed','hub']}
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
        fixed,line=path(side,M)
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
        samples.append(dict(z=z,line=np.round(line,5).tolist(),wheel=round(gap,3),nearest=round(nearby,3),obstacle=obstacle,points=points))
    contacts(side,result,len(samples))
    print(side,min(a['wheel'] for a in samples),min(a['nearest'] for a in samples))
    return dict(samples=samples,rotations=len(samples)*len(rotations),contacts=[[x,y,len(l)] for (x,y),l in sorted(result.items())])
if __name__=='__main__':
    # Swept spans stay on their own side of the centre plane, well aft of
    # front running gear. The centre-mounted drive is shared and stationary.
    assert min(v[:,1].min() for v,_,_ in extra.values())>1900
    assert max(v[:,1].max() for k,(v,_,_) in data.items() if '.front.' in k and k.startswith(('running.','ref.front.')))<1100
    for side,sign in [('LH',1),('RH',-1)]:
        for n,(v,f,m) in extra.items():
            if m['channel']==side and m['role']!='fixed':assert min(v[:,0]*sign)>550
        for s in report[side]['rear']['samples']:
            assert min(path(side,matrix(s))[1][:,0]*sign)>550
    left,right=[build({n:(v,f) for n,(v,f,m) in extra.items() if m['channel']==s and m['role']=='fixed'}) for s in ['LH','RH']]
    assert fcl.distance(left[0],right[0])>0
    quick='quick' in sys.argv
    logs={side:check(side,quick) for side in ('LH','RH')}
    if not quick:
        Path('epb-report.json').write_text(json.dumps(dict(radius=radius,**logs),separators=(',',':'))+'\n',newline='\n')
        with open('dist/epb-sweep.csv','w',newline='') as file:
            w=csv.writer(file,lineterminator='\n')
            w.writerow(['side','travel_mm','free_span_mm','span_to_tire_or_barrel_mm','span_to_surroundings_mm','nearest_part'])
            for side,row in logs.items():
                for s in row['samples']:w.writerow([side,s['z'],291,s['wheel'],s['nearest'],s['obstacle']])
