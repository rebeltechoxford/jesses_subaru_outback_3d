"""Audit rear case interfaces in the shipped meshes. Coordinates in crank-local mm."""
from itertools import combinations
from pathlib import Path
import json
import numpy as np
from passages import load,solid,bore,M,merge

assets=Path("dist/assets")
section=load(assets,["ez36-case"])
parts=load(assets,["ez36","ez36-oil","ez36-internals","ez36-valves","ez36-timing"])
for pack in json.loads(Path("dist/systems/index.json").read_text()):
    parts.update({k:(v-[0,-267,590],f,m) for k,(v,f,m) in load(Path(".work")/pack,[pack]).items()})
C="ez.centre."
seal=C+"rear.crank.seal"
land=C+"crank.outlet"
housing=C+"rear.main.housing"
rim=C+"bellhousing.flange"
face=C+"machined.bell.face"
disc=C+"signal.disc"
cache={}
def shape(k):
    if k not in cache:
        cache[k]=solid(*parts[k][:2])
    return cache[k]
def gap(k,l):
    return shape(k).min_gap(shape(l),120)
def volume(k,l):
    return abs((shape(k)^shape(l)).volume())

bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in parts.items()}
scope={k for k,(v,f,m) in parts.items() if k.startswith("ez.") and
       (m.get("groupID")=="rear" or k.endswith(".journal.insert"))}
assert len(scope)==31
# The engine is exported in its local frame while the transmission is
# exported in vehicle coordinates. Quantify the rounding at their common
# face before comparing the two solids at the nominal y=193 plane.
plane=[]
tested=0
bad=[]
worst=0
worstPair=None
for k in sorted(scope):
    low,high=bounds[k]
    for n,(a,b) in bounds.items():
        if n in scope and n<=k:continue
        if np.any(low>b+.001) or np.any(high<a-.001):continue
        overlap=volume(k,n)
        if (k==face or k.startswith(C+"bell.seat.")) and n.startswith("p10.Case.centre."):
            delta=high[1]-a[1]
            if abs(delta)<.00001:
                plane.append([k,n,round(float(delta),9),round(overlap,7)])
                overlap=abs((shape(k)^shape(n).translate([0,delta,0])).volume())
        tested+=1
        if overlap>worst:
            worst=overlap
            worstPair=(k,n)
        if overlap>.01:
            print("Intrusion",k,n,round(overlap,6),flush=True)
            bad.append([k,n,overlap])
print("AABB candidates",tested,"worst mm3",worst,flush=True)
assert len(plane)>=13
report=dict(planeRegistration=dict(planeMM=193,axes="Engine Y. Per pair, raw plane delta in mm and shared volume in mm3 before registration. Correction below 0.00001 mm.",pairs=plane),scope="Static material interfaces in engine frame. Includes registered system packs. No loaded fit, rubber deformation or service specifications.",
            testedPairs=tested,worstPair=worstPair,maxOverlapMM3=round(worst,6),inserts={},seatAxes=[],driveHoles=[])
# Conservative surface of revolution around every exported outlet vertex.
# A circumscribed prism between successive axial rings bounds all angles.
# The designed rubber lip contact is checked separately at nominal size.
v=parts[land][0]
segments=256
profile=[(177,37.99),(177.5,37.99),(178.3,43),(188.52,43),(189,42.52)]
radius=np.linalg.norm(v[:,[0,2]],axis=1)
assert np.all(radius<=np.interp(v[:,1],*zip(*profile))+.001)
scale=1/np.cos(np.pi/segments)
envelope=merge([M.cylinder(b-a,(r+.002)*scale,(s+.002)*scale,segments)
                .rotate([-90,0,0]).translate([0,a,0])
                for (a,r),(b,s) in zip(profile,profile[1:])])
assert abs((shape(land)-envelope).volume())<.1
for bank in ("LH","RH"):
    iron="ez."+bank+".journal.insert"
    case="ez."+bank+".crankcase"
    half="ezi.main.7."+bank
    match=solid(*section["case06."+bank+".journal.insert"][:2])
    assert abs(match.volume()-shape(iron).volume())<.005
    assert gap(iron,case)<.001
    assert gap(iron,half)>0
    report["inserts"][bank]=dict(volumeMM3=round(match.volume(),3),bearingGapMM=round(gap(iron,half),5))
    clearance=gap(case,land)
    assert clearance>.75,(bank,clearance)
    report['inserts'][bank]['landToCaseMM']=round(clearance,5)
    swept=envelope.min_gap(shape(case),20)
    assert swept>.75
    report['inserts'][bank]['fullRotationBoundMM']=round(swept,5)
    for key in [rim,housing,seal]:
        assert gap(case,key)<.001,(case,key,gap(case,key))
v,_,m=parts[seal]
r=np.linalg.norm(v[:,[0,2]],axis=1)
dims=[round(float(x),3) for x in [2*r.min(),2*r.max(),np.ptp(v[:,1])]]
assert dims==[86.,103.,10.] and m["catalogue"]=="806786050"
assert gap(land,seal)<.001 and gap(seal,housing)<.001
assert gap(seal,disc)>1.99 and gap(housing,disc)>1.99
report["seal"]=dict(part=m["catalogue"],nominalMM=dims,toDiscMM=round(gap(seal,disc),4))
for j in range(12):
    rib=C+"rear.rib."+str(j)
    seat=C+"bell.seat."+str(j)
    mate="p10.Case.centre.Bell.ear."+str(j)
    assert gap(rib,rim)<.001 and gap(rib,housing)<.001
    assert gap(seat,face)<.001 and gap(seat,mate)<.001
    x,y,z=np.mean(bounds[seat],axis=0)
    offset=float(np.linalg.norm((np.mean(bounds[mate],axis=0)-[x,y,z])[[0,2]]))
    assert offset<.001
    probe=bore((x,181,z),(x,193,z),5.15,48)
    for k in (rim,face,seat):
        assert abs((probe^shape(k)).volume())<.001
    report["seatAxes"].append(dict(index=j,errorMM=round(offset,6)))
for j in range(8):
    x,y,z=np.mean(bounds[C+"drive.plate."+str(j)+".seat"],axis=0)
    probe=bore((x,182,z),(x,201,z),4.65,64)
    for k in [land,disc,C+"drive.plate",C+"reinforcement"]:
        assert abs((probe^shape(k)).volume())<.001,(j,k)
    report["driveHoles"].append(dict(index=j,xMM=round(x,4),zMM=round(z,4)))
print(report["inserts"],report["seal"])
assert not bad
Path("dist/rear-joint.json").write_text(json.dumps(report,indent=2)+"\n",newline="\n")
