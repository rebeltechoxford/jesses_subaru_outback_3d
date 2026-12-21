"""Inspect the installed EZ36 upper joint, with and without top-side hardware."""
from pathlib import Path
import json
import numpy as np
from passages import bore, load, solid, root

assets=Path("dist/assets")
items=load(assets,["ez36"])
section=load(assets,["ez36-case"])
duct=load(".work/fuel08",["fuel08"])
items.update({k:(v-[0,-267,590],f,m) for k,(v,f,m) in duct.items()})
items.update(section)
assert not any(".main.boss." in k or ".main.cap." in k or k.endswith(".crankcase.joint") for k in items)
bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in items.items()}
cache={}
def shape(k):
    if k not in cache:
        cache[k]=solid(*items[k][:2])
        # Two separate pads share the LH chain land occurrence in the installed export.
        pieces=cache[k].decompose()
        if k=="ez.LH.crankcase.chain.land":
            assert np.allclose(sorted(s.volume() for s in pieces),[1799.0507,8665.6616],atol=.01)
        else:
            assert len(pieces)==1,k
    return cache[k]

def gap(a,b):
    return shape(a).min_gap(shape(b),100)

installed=["ez.RH.crankcase","ez.LH.crankcase"]
studied=["case06.RH.casting","case06.LH.casting"]
output={"scope":"Illustrative head-off access from RH to X -210 mm with an 18.5 mm socket envelope. No service decision or tool articulation.","bolts":[]}
for idx,(y,z) in enumerate([(-171,115.3),(-74.2,108.4),(23.6,108.4),(121.7,113.3),(165.5,173)],1):
    name=f"ez.RH.upper.joint.u{idx}.bolt"
    part=shape(name)
    assert items[name][2]["upperSeat"]=="U"+str(idx)
    low,high=bounds[name]
    assert np.linalg.norm((low+high)[1:]/2-[y,z])<.02
    assert abs(high[0]-27)<.001 and abs(low[0]+45.9)<.001
    tool=bore((-210,y,z),(-39.95,y,z),9.25,64)
    holes=bore((-210,y,z),(29.95,y,z),3.98,64)
    blocked=[]
    wall=[]
    for k,(a,b) in bounds.items():
        if k==name or (a>[32,y+11,z+11]).any() or (b<[-210,y-11,z-11]).any():continue
        m=shape(k)
        intrusion=abs((part^m).volume())
        assert intrusion<.01,(name,k,intrusion)
        if k in installed+studied or ".valley.web." in k or ".shoulder.rib." in k:
            wall.append(tool.min_gap(m,10))
        if abs((tool^m).volume())>.01:
            blocked.append(k)
    assert min(wall)>.25,(name,wall)
    for right,left in [installed,studied]:
        points=shape(left).ray_cast((-210,y,z),(32,y,z))
        assert len(points)==1 and abs(points[0].position[0]-30)<.001
        assert shape(right).min_gap(part,1)<.001
        for k in [left,right]:
            assert abs((shape(k)^holes).volume())<.0001
    print(name,round(min(wall),4),blocked,flush=True)
    output["bolts"].append(dict(id=f"U{idx}",yMM=y,zMM=z,bareGapMM=round(min(wall),4),installedBlockers=sorted(blocked)))
cases=[shape(k) for k in installed]
limits={}
for k in ["intake.plenum","throttle.flange","timing.cover","generator.stack","generator.cover.rear"]:
    limits[k]=round(min(c.min_gap(shape("ez.centre."+k),100) for c in cases),5)
    assert limits[k]>0,(k,limits)
# Isolate the high rear ear from the earlier lower bell joint.
from manifold3d import Manifold as M
tower=M.cube([105,80,98]).translate([-52.5,105,106.02])
for k in ["bellhousing.flange","bell.seat.2","bell.seat.3","rear.rib.2","rear.rib.3"]:
    g=min((c^tower).min_gap(shape("ez.centre."+k),50) for c in cases)
    assert g>0,(k,g)
    limits["towerTo."+k]=round(g,5)
print(limits,flush=True)
output["clearanceMM"]=limits
boot="p08.intake.intake.boot"
plenum="ez.centre.intake.plenum"
joints=[
    (boot,"ez.centre.intake.bell"),(boot,"p08.intake.boot.clamp.1"),
    (boot,"p08.intake.boot.resonator"),(boot,"p08.emissions.blow.by.hose"),
    ("p08.emissions.blow.by.hose","ez.LH.cylinder.head"),
    ("p08.emissions.egr.inlet","p08.emissions.egr.valve"),
    ("p08.emissions.purge.manifold.hose","p08.emissions.purge.control.solenoid.valve"),
    ("ez.centre.throttle.flange",plenum),
    *[(plenum,"p08.emissions."+s) for s in ["egr.inlet","pcv.hose","purge.manifold.hose"]]]
for a,b in joints:
    distance=gap(a,b)
    overlap=abs((shape(a)^shape(b)).volume())
    assert distance<.001 and overlap<.01,(a,b,distance,overlap)
assert gap("p08.emissions.egr.inlet","p08.emissions.purge.manifold.hose")>10
assert gap("ez.centre.throttle.stay","ez.centre.throttle.flange")>.1
output["intakeInterfaces"]=len(joints)
Path("dist/upper-joint.json").write_text(json.dumps(output,indent=2)+"\n",newline="\n")
print("Upper case and",len(joints),"connections verified")

# Separate hood proximity screen. Transform the intake hard parts with
# the engine at each crank-axis roll. The duct is fixed in vehicle space.
from linked_sweep import build, rot, Y
from math import radians
import fcl
body=load(assets,["structure"])
hood=build({k:(p,t) for k,(p,t,m) in body.items() if k=="ref.front.deck"})[0]
upper=build({k:(p,t) for k,(p,t,m) in items.items() if k.startswith(
    ("ez.centre.throttle","ez.centre.plenum","ez.centre.intake.","ez.centre.stay."))})[0]
bell=build({k:(p,t) for k,(p,t,m) in duct.items() if k.startswith("p08.intake.")})[0]
roll=[]
for angle in range(-3,4):
    upper.setTransform(fcl.Transform(rot(Y,radians(angle)),np.array([0.,-267.,590.])))
    roll.append(fcl.distance(upper,hood,fcl.DistanceRequest(),fcl.DistanceResult()))
fixed=fcl.distance(bell,hood,fcl.DistanceRequest(),fcl.DistanceResult())
assert min(roll)>0 and fixed>0
print("Hood gaps in mm, minimum intake across seven rolls and fixed duct", min(roll), fixed)
