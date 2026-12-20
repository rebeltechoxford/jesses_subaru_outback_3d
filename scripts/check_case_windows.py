"""Verify the lower crank bays and the actual exported upper-pan joint in mm.
Use the same environment and staging as check_passages.py.
"""
from pathlib import Path
import json
from math import atan2, degrees, hypot
from manifold3d import CrossSection
from scipy.spatial import cKDTree
from case_windows import profile, windows
from passages import load, solid, merge, root, pitch

assets=Path("dist/assets")
installed=load(assets,["ez36","ez36-oil"])
study=load(assets,["ez36-case"])
report=dict(units="mm", scope="Reconstructed static geometry. Planar support only. No seal compression or leak test.",banks={},bays=[],seals=[])
halves=[]
for side in ("LH","RH"):
    v,f,_=installed[f"ez.{side}.crankcase"]
    u,g,_=study[f"case06.{side}.casting"]
    bank=solid(v,f)
    assert v[:,2].min()==u[:,2].min()==installed['oil.panSeal'][0][:,2].max()
    # Material UV island boundaries split vertices differently in each export.
    deviation=max(cKDTree(u).query(v)[0].max(),cKDTree(v).query(u)[0].max())
    assert deviation<.0001 and abs(bank.volume()-solid(u,g).volume())<.05
    assert len(bank.decompose())==1
    report["banks"][side]=dict(vertexDeviationMM=round(float(deviation),6))
    halves.append(bank)
case=merge(halves)
face=case.slice(-105.95)
pan=solid(*installed["ez.centre.upper.pan.flange"][:2])
bead=solid(*installed["oil.panSeal"][:2]).slice(-106.35)
report["bead"]=dict(areaMM2=round(bead.area(),3),
                    offBlockMM2=round((bead-face).area(),4),
                    offFlangeMM2=round((bead-pan.slice(-106.75)).area(),4))
assert report["bead"]["offBlockMM2"]<.01 and report["bead"]["offFlangeMM2"]<.01
cut=windows(pitch)
for i in range(1,11):
    ring=solid(*installed[f"oil.ring.{i}"][:2])
    z0,z1=ring.bounding_box()[2::3]
    assert z1==installed['oil.panSeal'][0][:,2].max()
    seat=ring.slice((z0+z1)/2)
    missing=(seat-face).area()
    gap=cut.min_gap(ring,50)
    assert missing<.001 and gap>2
    report["seals"].append(dict(ring=i,windowGapMM=round(gap,4),offBlockMM2=round(missing,4)))
for n in range(1,7):
    mouth=profile(n,pitch)
    # The 14 mm floor must be absent over the whole plan. Test a
    # reduced section through 16 mm to avoid coincident boundary faces.
    missing=(mouth^face).area()
    residual=(mouth.offset(-.05).extrude(16).translate([0,0,-106])^case).volume()
    assert missing<.005 and abs(residual)<.00001
    xmin,ymin,xmax,ymax=mouth.bounds()
    assert abs(ymax-ymin-26)<.001
    # Check a centre strip through both casting and the previous floor.
    # The end walls must still separate all six neighboring openings.
    assert all((mouth^profile(k,pitch)).area()==0 for k in range(1,n))
    mid=(n-3.5)*pitch
    for x in [-21,21]:
        for y in [mid-pitch/2,mid+pitch/2]:
            pad=CrossSection.square([5,14],center=True).translate([x,y])
            assert (pad-face).area()<.001
    report["bays"].append(dict(cylinder=n,centerY=round(mid,2),width=round(ymax-ymin,2),
                              xRange=[round(xmin,3),round(xmax,3)],areaMM2=round(mouth.area(),2),
                              floorResidualMM3=round(residual,6)))
cores=json.loads((root/"passages.json").read_text())["cores"]
report["windowToCoreMM"]={name:round(cut.min_gap(solid(*m),50),4) for name,m in cores.items()}
assert min(report["windowToCoreMM"].values())>4
for name in ("ez.centre.upper.oil.pan","ez.centre.upper.pan.flange"):
    gap=cut.min_gap(solid(*installed[name][:2]),50)
    assert gap>10
    report[name]=round(gap,4)
# Independent 2010 New Car Information drawing picks. See documentation
# for the exact crops. These are perspective estimates, never tolerances.
axis=degrees(atan2(433-366,372-155))
bolt=degrees(atan2(688-634,833-755))
report['drawingEstimates']=dict(
    source='ME-04340 and ME-04343, scaled drawings',
    splitDeg=round(bolt-axis,2),
    crankToFaceByDeckMM=round(404*(536-366)/(783-55),2),
    crankToFaceByPitchMM=round(pitch*6*(406-281)/(484-81),2),
    rodByThrowMM=round(hypot(217,67)*45.5/hypot(419-372,433-366),2),
    modelCrankToFaceMM=106)
Path("dist/case-windows.json").write_text(json.dumps(report,indent=2)+"\n",newline="\n")
print("Six through-openings, seven saddle bridges, ten ring lands and matching castings")
print(report["bead"],report["windowToCoreMM"])
