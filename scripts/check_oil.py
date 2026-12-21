"""Verify exported solids, mating points and inspection volumes, in crank-local mm."""
from passages import load,solid
from pathlib import Path
from linked_sweep import build
import fcl
import json
import numpy as np
import trimesh

assets='dist/assets'
layout=json.loads(Path('.work/oil06/layout.json').read_text())
report=layout['checks']
parts=load(assets,['ez36','ez36-timing','ez36-internals','ez36-valves','ez36-oil'])
cores=load(assets,['ez36-galleries'])
oil={k for k in parts if k.startswith('oil.')}
assert len(parts)==2825 and len(cores)==28 and len(oil)==34
def volume(obj):
    v,f=obj[:2]
    return trimesh.Trimesh(v,f,process=False).volume

# Rear cast features are now built against the final pan plane by
# rear_joint.py. Their bead/solid contacts are tested in check_rear_joint.
rear=json.loads(Path('.work/station06/rear.json').read_text())
recuts={k:v for k,v in layout['changes'].items() if k not in rear}
mounts=json.loads(Path('.work/panbolt06/mounts.json').read_text())
mounts.update(json.loads(Path('.work/sump06/sump.json').read_text()))
mounts.update(json.loads(Path('.work/saddle06/saddle.json').read_text()))
mounts.update(json.loads(Path('.work/water06/water.json').read_text()))
mounts.update(json.loads(Path('.work/pump06/water.json').read_text()))
mounts.update(json.loads(Path('.work/outlet06/water.json').read_text()))
for k,raw in {**recuts,**{k:v['mesh'] for k,v in layout['added'].items()}}.items():
    raw=mounts.get(k,raw)
    m=solid(*parts[k][:2])
    assert abs(m.volume()-volume(raw))<max(.003,.000025*m.volume()),k
for k,(v,f,d) in cores.items():
    m=solid(v,f)
    assert m.volume()>0 and len(m.decompose())==1,k
    if d['section']=='drill':
        name=d['part']
        row=report[name]
        n=name[-1]
        assert abs(m.volume()-row['removedMM3'])<.02,(name,m.volume(),row)
        items=([f"journal.{row['main']}",f'pin.{n}',f"web.{n}.{row['web']}"]
               if 'web' in row else [f'journal.{n}'])
        residue=sum((m^solid(*parts['ezi.crank.'+item][:2])).volume() for item in items)
        assert residue<.005,(n,residue)
        row['remainingMM3']=round(residue,6)
        if 'web' in row:
            axis=np.linalg.svd(v-v.mean(0),full_matrices=False)[2][0]
            measured=np.degrees(np.arccos(abs(axis[1])))
            assert abs(measured-row['modelAxisDeg'])<1,(name,measured,row)
stacks=[solid(v,f) for v,f,d in cores.values() if d['part'].endswith('stack')]
assert len(stacks)==2 and (stacks[0]^stacks[1]).volume()<1.e-6
# Test across files, including glTF quantization. A port through a
# gasket can have a short gap. This is a registration check only.
paths={d['part']:build({k:(v,f)})[0] for k,(v,f,d) in cores.items()}
report['interfaceGapsMM']={}
for a,b in [('Pickup bore','Pickup to pump'),('Pickup to pump','Inlet pocket'),
            ('Delivery pocket','Pump to cooler'),('Pump to cooler','Supply to cooler'),
            ('Supply to cooler','Oil stack'),('Filtered return','Bearing supply'),
            ('Front sensing rail','Switch port'),('Switch port','Sensing chamber'),
            ('Relief feed','Delivery pocket'),('Return window','Pickup bore')]:
    gap=max(0,fcl.distance(paths[a],paths[b]))
    assert gap<.001,(a,b,gap)
    report['interfaceGapsMM'][a+' / '+b]=round(gap,6)
for i in range(1,7):
    branch='throw'+str(i)
    main='main'+str(report[branch]['main'])
    assert fcl.distance(paths[branch],paths[main])<.001
from check_feeds import check_filter,check_main_feeds
report['filter']=check_filter(parts)
report['mainFeeds']=check_main_feeds(parts,cores)
# Nominal (free-state) seal dimensions compared with each exported GLB.
for name,(pn,id_mm,od_mm,height) in report['sealSchedule'].items():
    v=parts[name][0]
    axis=0 if pn=='21370KA001' else 2
    mid=(v.min(0)+v.max(0))/2
    rad=np.linalg.norm(np.delete(v-mid,axis,1),axis=1)
    assert np.allclose([2*min(rad),2*max(rad),np.ptp(v[:,axis])],[id_mm,od_mm,height],atol=.002),name
    if pn=='806914120':
        assert abs(mid[2]+125.05)<.001
        label='Delivery pocket' if name.endswith('-1') else 'Inlet pocket'
        face=next(v for v,f,d in cores.values() if d['part']==label)
        rim=face[abs(face[:,2]+125)<.001]
        assert np.linalg.norm((rim.max(0)+rim.min(0))[:2]/2-mid[:2])<.001
assert len(report['sealSchedule'])==13
# Check the exported valve assembly through 71 positions. Pitch changes
# around the stationary plug, preserving wire gauge and end turns.
def valve(part):
    return parts['oil.valve.'+part][:2]
sv,sf=valve('spring')
spool=solid(*valve('piston'))
body=solid(*valve('body'))
stop=solid(*valve('plug'))
phase=np.arctan2(sv[:,2]+172,sv[:,1]+104)/(2*np.pi)
t=(phase+np.rint((sv[:,0]+36.36)/4.372-phase))/10
assert min(t)>-.0001 and max(t)<1.0001
window=next(v for v,f,d in cores.values() if d['part']=='Return window')
lip=window[window[:,2]>-179,0]
loX,hiX=min(lip),max(lip)
assert -41<loX<hiX<-34
sweep=[]
for lift in np.linspace(0,7,71):
    v=sv.copy()
    v[:,0]+=lift*(1-t)
    spring=solid(v,sf)
    moving=spool.translate([lift,0,0])
    assert (spring^moving).volume()<.001 and (spring^stop).volume()<.001
    assert (body^moving).volume()<.002 and (body^spring).volume()<.001
    assert (moving^stop).volume()<.001
    fraction=np.clip((-41+lift-loX)/(hiX-loX),0,1)
    sweep.append([round(float(lift),2),round(float(fraction),4)])
assert sweep[0][1]==0 and sweep[-1][1]==1 and np.all(np.diff(np.array(sweep)[:,1])>=0)
report['relief']=dict(poses=len(sweep),travelMM=7,windowXMM=[round(float(x),4) for x in (loX,hiX)],
   clearanceMethod='Boolean interference screen, 0.002 mm³ maximum threshold. Window fraction measures exposed axial width only, not flow or pressure.',liftMMAndExposedWidth=sweep)
transfer=sorted(k for k in oil if k.startswith('oil.ring.'))
assert len(transfer)==10
ports=load(assets,['ez36-passages'])
from check_access import access
report['filterAccess']=access(parts)
from check_switch import verify_switch
report['switch'].update(verify_switch(parts,cores,ports))
mouths=[]
for name in ['flow.coolant','flow.pressure']:
    for v in solid(*ports[name][:2]).decompose():
        points=v.to_mesh64().vert_properties
        face=points[abs(points[:,2]+106)<.0005]
        for side in transfer:
            ring=parts[side][0]
            center=(ring.min(0)+ring.max(0))/2
            rim=face[np.linalg.norm(face[:,:2]-center[:2],axis=1)<9]
            if len(rim):
                assert np.linalg.norm((rim.max(0)+rim.min(0))[:2]/2-center[:2])<.01
                mouths.append(side)
assert sorted(mouths)==transfer
for side in transfer:
    p=parts[side][0]
    xy=(p.max(0)+p.min(0))[:2]/2
    n=int(side.split('.')[-1])
    tag='Bearing supply' if n<8 else 'Front sensing rail' if n==8 else 'Jacket bridge'
    v=next(v for v,f,d in cores.values() if d['part']==tag)
    face=v[(v[:,2]>-106.1)&(np.linalg.norm(v[:,:2]-xy,axis=1)<9)]
    assert len(face)>=12 and np.linalg.norm((face.max(0)+face.min(0))[:2]/2-xy)<.01,side
report.update(transferRings=len(mouths),installedParts=len(parts),hardware=len(oil),
              recut=len(recuts),inspectionVolumes=len(cores))
# Screen both containment and intersections against the complete assembly.
keys=list(parts)
lo=np.array([parts[k][0].min(0) for k in keys])
hi=np.array([parts[k][0].max(0) for k in keys])
tests=0
bad=[]
for k in sorted(oil):
    i=keys.index(k)
    a=solid(*parts[k][:2])
    for j in np.flatnonzero(((lo<hi[i])&(hi>lo[i])).all(axis=1)):
        name=keys[j]
        if name in oil and name<=k:continue
        b=solid(*parts[name][:2])
        overlap=(a^b).volume()
        tests+=1
        if overlap>.01:bad.append((k,name,round(overlap,5)))
# Screen the fluid volumes independently. A valid shell may still cap a
# passage in its neighbor. Keep the selected housing in this comparison.
residuals={}
for v,f,d in cores.values():
    if d['section']=='drill':continue
    wet=solid(v,f)
    nearby=np.flatnonzero(((lo<v.max(0))&(hi>v.min(0))).all(axis=1))
    volume,name=max(((wet^solid(*parts[keys[i]][:2])).volume(),keys[i]) for i in nearby)
    residuals[d['part']]=round(volume,6)
    assert volume<.01,(d['part'],name,volume)
report['maxObstructionMM3']=residuals
for j,hose in enumerate(['supply','return']):
    v=parts['ez.centre.cooler.'+hose][0]
    start=np.array([-197.25,-193,-164]) if j==0 else np.array([-197.25,-132,-186])+np.array([0,11,-38])*21/np.hypot(11,38)
    normal=np.array([0,-1,0]) if j==0 else np.array([0,11,-38])/np.hypot(11,38)
    for key,cloud,r in [('hose',v,5.25),('neck',parts['oil.nipple.'+str(j)][0],3.2)]:
        face=cloud[np.abs((cloud-start)@normal)<.001]
        radial=np.linalg.norm(face-start,axis=1)
        assert len(face)>=36 and abs(min(radial)-r)<.001 and abs(max(radial)-7)<.001,(j,key)
print('Oil hardware',tests,'candidate pairs',bad,flush=True)
assert not bad
report.update(hardOverlaps=len(bad),boundsCandidates=tests,
    method='As-exported oil hardware at crank zero against the installed engine and itself. Boolean intersection above 0.01 cubic mm after bounding-box screening. Physical pairs exclude display volumes. maxObstructionMM3 independently checks each non-crank passage against physical parts. No hydraulic seal or pressure test.')
Path('dist/oil-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
