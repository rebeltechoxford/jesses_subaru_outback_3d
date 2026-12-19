"""Check the exported timing study, in engine-local mm. No service tolerances inferred."""
import csv,json,math
from pathlib import Path
import numpy as np
import shapely
from shapely import Polygon
from linked_sweep import build,load,rot,Y
from check_abs import hits
import trimesh,fcl
from itertools import combinations
root=Path('dist')
model=load(root/'assets',['ez36-timing'])
layout=json.loads((root/'timing-layout.json').read_text())
routes={r['key']:r for r in layout['routes']}
assert len(model)==940
groups={}
for key,(v,f,m) in model.items():
    mesh=trimesh.Trimesh(v,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    assert mesh.is_volume and mesh.nondegenerate_faces(height=1e-7).all(),key
    group=(m['channel'],'chain' if 'link' in m else m.get('orbit','fixed'))
    groups.setdefault(group,{})[key]=(v,f)
objects={k:build(d) for k,d in groups.items()}
pairs={}
for a,b in combinations(objects,2):
    hits(objects[a],objects[b],pairs,0)
print('contacts at zero',len(pairs),list(pairs)[:8],flush=True)
assert not pairs
report=dict(meshes=len(model),sampleStepDegrees=1,poses=721,routes={},methods=[
    'Projected roller circles against the exported sprocket teeth, including opposite wrap on the water pump.',
    'Triangle contact of plates and rollers against guides over one full alternating link period. Rigid groups compared at zero.',
    'Exported inner and outer pump meshes at each degree. Estimated lobes and eccentricity. No hydraulic performance inferred.',
    'See timing-fit.json for installed checks. No fastener access, chain dynamics, load, wear or AVCS phasing test.'])
rows=[]
degrees=np.arange(721)
for k,r in routes.items():
    n=r['count'];p=r['pitch'];bank=groups[k,'chain']
    assert len(bank)==2*n
    pts=np.array(r['samples'])
    assert len(pts)==12*n
    def pose(deg):
        t=(np.arange(n)+r['offset']/p+deg*r['advance']/360)*12
        i=t.astype(int)
        return pts[i%len(pts)]+(pts[(i+1)%len(pts)]-pts[i%len(pts)])*(t-i)[:,None]
    start=pose(0)
    ids=['tm.%s.pin.%d'%(k,j) for j in range(n)]
    anchors=np.array([(bank[key][0].min(0)+bank[key][0].max(0))/2 for key in ids])
    assert abs(anchors[:,1]+r['depth']).max()<.001
    assert abs(anchors[:,[0,2]]-start).max()<.001
    q=np.array([pose(t) for t in degrees])
    chord=np.linalg.norm(q-np.roll(q,-1,axis=1),axis=2)
    error=abs(chord-p).max()
    assert error<.09,(k,error)
    assert abs(q[-1]-np.roll(q[0],-2*r['advance'],axis=0)).max()<.001
    clear={}
    for g in r['gears']:
        key='tm.'+k+'.'+g['key']+'.wheel'
        v,f,m=model[key]
        assert m['teeth']==g['n']
        center=np.array([g['x'],g['z']])
        poly=np.unique(v[:,[0,2]],axis=0)-center
        poly=poly[np.linalg.norm(poly,axis=1)>g['r']-3]
        profile=Polygon(poly[np.argsort(np.arctan2(poly[:,1],poly[:,0]))])
        assert profile.is_valid
        # Undo the wheel's rotation before querying its original outline.
        x,z=np.moveaxis(q-center,-1,0)
        ang=np.deg2rad(degrees*m['rate'])[:,None]
        assert abs(g['n']*abs(m['rate'])-r['advance'])<1e-6
        mask=np.hypot(x,z)<g['r']+5
        local=shapely.points((x*np.cos(ang)-z*np.sin(ang))[mask],(z*np.cos(ang)+x*np.sin(ang))[mask])
        gap=shapely.distance(profile,local).min()-2.02
        clear[g['key']]=round(float(gap),4)
    print(k,'roller proxy gaps',clear,'pitch error',round(error,4),flush=True)
    # At the next two pitches only indices change, so evaluate each unique
    # integer-degree configuration of the alternating plates once.
    period=int(720/r['advance'])
    static=objects[k,'fixed']
    contacts={}
    for deg in range(period):
        old=np.roll(start,-1,axis=0)-start
        new=np.roll(q[deg],-1,axis=0)-q[deg]
        delta=np.arctan2(old[:,1],old[:,0])-np.arctan2(new[:,1],new[:,0])
        group={}
        for name,(v,f) in bank.items():
            j=model[name][2]['link']
            vv=v.copy()
            vv[:,[0,2]]=(v[:,[0,2]]-start[j])@rot(Y,delta[j])[[0,2]][:,[0,2]].T+q[deg,j]
            group[name]=(vv,f)
        hits(build(group),static,contacts,deg)
    print(k,'static contacts',list(contacts)[:6],flush=True)
    report['routes'][k]=dict(links=n,pitchMM=p,uniqueGuidePoses=period,guidePairs=len(contacts),maxChordErrorMM=round(float(error),5),rollerProfileGapMM=clear)
    assert not contacts
    for i in degrees:
        if k=='main':rows.append([i,i/2,i*7/16,-int(i)])
        rows[i].extend(np.round(q[i,0],5))
inner=objects['pump','inner'][0];outer=objects['pump','outer'][0]
housing=objects['pump','fixed'][0]
z=layout['idlerZ'];e=layout['pump']['e']
def turn(o,deg,x):
    a=rot(Y,math.radians(deg));center=np.array([x,0,z])
    o.setTransform(fcl.Transform(a,center-a@center))
def distance(a,b):
    return fcl.distance(a,b,fcl.DistanceRequest(),fcl.DistanceResult())
v=model['tm.pump.annulus'][0]
assert abs(np.ptp(v[:,0])-76)<.001 and abs(np.ptp(v[:,1])-30.2)<.001
assert model['tm.pump.rotor'][2]['teeth']==7 and model['tm.pump.annulus'][2]['teeth']==8
for i in degrees:
    turn(inner,i*.5,0)
    turn(outer,i*7/16,-e)
    gaps=[distance(inner,outer),distance(inner,housing),distance(outer,housing)]
    assert min(gaps)>0,(i,gaps)
    rows[i].extend(round(x,6) for x in gaps)
report['pump']=dict(innerTeeth=7,outerTeeth=8,outerDiameterMM=76,thicknessMM=30.2,minimumModelGapsMM=np.min(np.array(rows)[:,-3:],axis=0).tolist())
print(report['pump'],flush=True)
assert all(min(v['rollerProfileGapMM'].values())>0 for v in report['routes'].values())
with (root/'timing-sweep.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('crank_deg idler_and_cam_deg outer_rotor_deg water_deg main_x main_z LH_x LH_z RH_x RH_z rotor_pair_mm inner_to_body_mm ring_to_body_mm'.split())
    w.writerows(rows)
(root/'timing-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
