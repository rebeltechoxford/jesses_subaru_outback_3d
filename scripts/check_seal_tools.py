"""Rigid mock-ups of the EZ36 guide and installer for the stripped case.
Local mm, +Y aft. Dimensions are hypotheses. No rubber or tool load model.
"""
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
from manifold3d import CrossSection
from passages import load,solid,bore,M

base=Path('dist')
a=load(base/'assets',['ez36','ez36-case','ez36-seam','ez36-internals'])
assembly=json.loads((base/'crank-lift.json').read_text())
joint=json.loads((base/'rear-joint.json').read_text())
outlet='ez.centre.crank.outlet'
seal=assembly['seal']
fixed=set(assembly['upper']+assembly['lower']+assembly['shaft'])
fixed.update(k for k,(_,_,m) in a.items() if m.get('caseSeat') or m.get('upperSeat'))
assert len(fixed)==128

@lru_cache(None)
def mesh(k):
    return solid(*a[k][:2])

def turned(profile):
    # Profile in (radius, axial station). Spin about Z then map Z to +Y.
    return CrossSection([profile]).revolve(96).rotate([-90,0,0])

def shift(m,d):
    return m.translate([0,float(d),0])

def volume(p,q):
    return abs((p^q).volume())

def gap(p,q):
    return p.min_gap(q,12)

# ST1. Two opposed holes registered to the drive-plate axes, not an invented
# centre drilling in the installed export. Relief under the centre is tentative.
guide=turned([(0,196.5),(19,196.5),(19,189.5),(19.5,189),(42.65,189),
              (42.9,189.25),(42.9,193),(42.75,200.7),(42.6,201),
              (8.4,201),(8,201.4),(8,218),(7,219),(0,219)])
pins={}
axes=[]
for i in [0,4]:
    name=f'ez.centre.drive.plate.{i}.'
    v=a[name+'seat'][0]
    x,z=((v.min(0)+v.max(0))/2)[[0,2]]
    ref=joint['driveHoles'][i]
    assert np.linalg.norm([x-ref['xMM'],z-ref['zMM']])<.001
    axes.append([round(float(x),5),round(float(z),5)])
    guide-=bore((x,188,z),(x,202,z),4.95,64)
    # Existing seat and hexagon, with an illustrative cylindrical shank.
    pin=mesh(name+'seat')+mesh(name+'hex')+bore((x,182,z),(x,202,z),4.4,64)
    pins['bolt'+str(i)]=pin
assert np.linalg.norm(np.sum(axes,axis=0))<.001
# ST2. Recess clears the guide and heads. The face bears on the outer seal
# annulus. Central relief accepts the guide post for this orientation trial.
driver=turned([(46.6,187),(50.45,187),(50.8,187.35),(50.8,191),
               (53.4,192.2),(54,193),(54,217),(53,218),(26,218),
               (24,220),(24,258),(23,259),(23,265),(21,267),(0,267),
               (0,241),(12,241),(12,214),(13,213),(43.75,213),
               (44.2,212.55),(44.2,188.2),(45.4,187.5),(46.1,187.5)])
# Register nominal planes to the exported faces after glTF metre conversion.
origin=float(a[outlet][0][:,1].max()-189)
face=float(a[seal][0][:,1].max()-187)
assert max(abs(origin),abs(face))<.00002
guide=shift(guide,origin)
driver=shift(driver,face)
pins={k:shift(p,origin) for k,p in pins.items()}
tools={'guide':guide,**pins,'driver':driver}
for k,m in tools.items():
    assert m.status().name=='NoError' and len(m.decompose())==1 and m.volume()>0,(k,m.volume())
print('tool volumes',[(k,round(m.volume())) for k,m in tools.items()],flush=True)
# Only parts that meet the tool envelope in crank-local space.
near=[k for k in sorted(fixed) if a[k][0][:,1].max()>=181.99 and
      np.all(a[k][0][:,[0,2]].min(axis=0)<54.01) and np.all(a[k][0][:,[0,2]].max(axis=0)>-54.01)]
assert outlet in near and all('seam.'+b+'.rear.main.housing' in near for b in ['LH','RH'])
print('near',near,flush=True)
# A conservative continuous bound for the portions through free air. Check
# driver wall to the rear casting independently of the working face contact.
rear={k:mesh(k) for k in near if k!=outlet}
front=mesh(outlet)
ring=mesh(seal)
assert gap(front,guide)<.001 and gap(driver,ring)<.001
for k,p in pins.items():
    assert gap(p,guide)<.001 and volume(p,guide)<.001
    assert gap(p,front)>.1
assert volume(driver,ring)<.001
peak=0.
mins={}
def check(label,p,q):
    global peak
    dist=gap(p,q)
    mins[label]=min(mins.get(label,12),dist)
    if dist<.001:
        vol=volume(p,q)
        assert vol<.001,(label,vol)
        peak=max(peak,vol)

for remaining in np.arange(176,-1,-1)/4:
    # Guide advances over the first 24 mm. The opposed bolt envelopes then
    # continue the final 20 mm to the face, with no tightening simulation.
    g=shift(guide,max(0,remaining-20))
    check('guideToOutlet',g,front)
    for k,p in pins.items():
        b=shift(p,remaining)
        check('boltToOutlet',b,front)
        check('boltToGuide',b,g)
    # Fitted guide. The seal and driver move in unison relative
    # to the fixed guide. The original assembly sweep covers the seal to case.
    d=shift(driver,remaining)
    s=shift(ring,remaining)
    check('driverToGuide',d,guide)
    check('driverToOutlet',d,front)
    check('sealToGuide',s,guide)
    for k,p in pins.items():
        check('driverToBolt',d,p)
        check('sealToBolt',s,p)
    if remaining<=7:
        for q in rear.values():
            check('driverToCasting',d,q)
# Verify the complete guide and bolt approach envelope to the case.
barrel=bore((0,182,0),(0,254,0),43.05,96)
for q in rear.values():
    assert q.bounding_box()[4]<=193.001
    assert volume(q,barrel)<.001
for k in ['driverToGuide','driverToBolt','sealToGuide','sealToBolt','driverToOutlet','driverToCasting','boltToOutlet']:
    assert mins[k]>.005,(k,mins[k])
print('minima',mins,peak,flush=True)
bad={
  'guideShifted1mm':volume(guide.translate([1,0,0]),pins['bolt0']),
  'driverOvertravel1mm':volume(shift(driver,-1),ring),
  'guidePostInSolidOutlet':volume(bore((0,178,0),(0,189,0),8,64),front),
  'sealOffAxisHalfMM':volume(shift(ring,11).translate([.5,0,0]),guide)}
assert min(bad.values())>.01,bad
print('controls',bad,flush=True)
# Compare an alternate centre register without changing the vehicle.
boss=bore((0,189,0),(0,195,0),18,96)
assert gap(boss,guide)>.9
data=dict(scope='Estimated ME-00570 tooling study. Rigid bodies only. No approved dimensions or procedure.',
          stepMM=.25,travelMM=44,guideMM=24,boltMM=20,guidePoses=177,driverPoses=177,
          exportCorrectionMM=[origin,face],seatAxes=axes,driveHoles=[0,4],neighbors=near,
          minimaMM={k:round(float(v),6) for k,v in mins.items()},
          peakMM3=round(peak,8),negativeMM3={k:round(v,5) for k,v in bad.items()},
          testRegister=dict(radiusMM=18,depthMM=6,gapMM=round(gap(boss,guide),5)))
# True solid half sections through the opposing bolt axes.
normal=np.array([axes[0][1],0,-axes[0][0]])
normal/=np.linalg.norm(normal)
def export(m):
    t=m.to_mesh64()
    return dict(xyz=np.rint(t.vert_properties[:,:3]*1000).astype(int).ravel().tolist(),
                indices=t.tri_verts.ravel().tolist())
rearParts={'outlet':front,'seal':ring}
for side in ('LH','RH'):
    rearParts[side]=mesh('seam.'+side+'.rear.main.housing')
    rearParts[side+'Case']=mesh('case06.'+side+'.casting')^M.cube([126,15,126]).translate([-63,168,-63])
section={k:export(m.trim_by_plane(normal,0)) for k,m in {**tools,**rearParts}.items()}
display=dict(full={k:export(m) for k,m in tools.items()},section=section)
(base/'seal-tools.json').write_text(json.dumps(data,indent=2)+'\n',newline='\n')
(base/'seal-tool-meshes.json').write_text(json.dumps(display,separators=(',',':'))+'\n',newline='\n')
