"""Audit assembled main shells and reversible inspection arcs, crank frame mm.

Uses published assets. The crank and opposite bank are absent during the
inspection sweep. Neither the assumed lip geometry nor the path is OEM CAD.
"""
from pathlib import Path
import json
import numpy as np
import fcl
from linked_sweep import build, rot, Y
from check_abs import hits
from passages import load, solid, bore

parts=load(Path("dist/assets"),["ez36","ez36-case","ez36-internals","ez36-passages","ez36-seam"])
lift=json.loads(Path("dist/crank-lift.json").read_text())
table={r["id"]:r for r in lift["shells"]}
shapes={}
def shape(key):
    if key not in shapes:
        shapes[key]=solid(*parts[key][:2])
    return shapes[key]

def group(keys):
    return build({key:parts[key][:2] for key in sorted(keys)})

def vol(a,b):
    return abs((a^b).volume())

def wall(v,f,y,sign):
    # Intersect an uninterrupted band 4 mm aft of the center, away from
    # the reliefs, holes and flanges. Sample both faces in the same ray.
    import trimesh
    lines=trimesh.intersections.mesh_plane(
        trimesh.Trimesh(v,f,process=False),[0,1,0],[0,y+4,0])[:,:,[0,2]]
    origin=lines[:,0,:]
    delta=lines[:,1,:]-origin
    theta=np.radians(np.arange(-88,89,.5)+.08)
    rays=sign*np.column_stack((np.cos(theta),np.sin(theta)))[:,None,:]
    def cross(a,b):
        return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    with np.errstate(invalid="ignore",divide="ignore"):
        det=cross(rays,delta)
        radii=cross(origin,delta)/det
        t=cross(origin,rays)/det
    valid=(t>=-1e-8)&(t<=1+1e-8)&(radii>0)
    thickness=np.where(valid,radii,-np.inf).max(1)-np.where(valid,radii,np.inf).min(1)
    assert thickness.min()>1.9997 and thickness.max()<2.0001
    return [round(float(t),6) for t in (thickness.min(),thickness.max())]

report=dict(scope="One stripped bank. No crank, opposite bank, preload, tooling or retention model.",
            stepDeg=.5,endDeg=180,stations=[])
pressure=shape("flow.pressure")
for side in ["LH","RH"]:
    sign=1 if side=="LH" else -1
    bank=set(lift["lower" if side=="LH" else "upper"])
    assert len(bank)==27
    for n in range(1,8):
        key=f"ezi.main.{n}.{side}"
        v,f,d=parts[key]
        y=(n-4)*49.2
        assert key in bank and table[key]["bank"]==side and d["station"]==n
        kind=17 if n==7 else 15 if n%2 else 16
        assert d["shellType"]==kind
        half=shape(key)
        assert len(half.decompose())==1 and half.volume()>2600
        center=np.array([0,y,0])
        # Check the lip and groove with independent solid gauges.
        # Use the opposite corner for groove depth to avoid the port holes.
        lip=v[(v[:,2]*sign>35.09)&(v[:,1]-y>-5.4)&(v[:,1]-y<-2.5)]
        assert len(lip)>=4 and np.all(lip[:,0]*sign<2.7),key
        assert abs(lip[:,2]*sign-35.12).max()<.001
        for s in (-1,1):
            g=bore(center+[sign*.8,0,s*30],center+[sign*.8,0,s*35],.4,20)
            assert vol(g,half)<.0001
        probes=[]
        for angle in [-66.5,32]:
            theta=np.radians(angle)
            r=sign*np.array([np.cos(theta),0,np.sin(theta)])
            gauge=bore(center+r*30,center+r*36,2.38,64)
            collar=bore(center+r*30,center+r*36,2.54,64)
            assert vol(gauge,half)<.0001 and vol(collar,half)>.8
            supplied=vol(gauge,pressure)
            assert (supplied>.2)==(side=="LH" and angle<0),(key,angle,supplied)
            probes.append(dict(deg=angle,pressureOverlapMM3=round(supplied,4)))
        assert vol(pressure,half)<.001
        feed_margin=None
        if side=="LH":
            # Extend the final oblique axis past the lining. Merely
            # touching the blind end of a gallery can hide a blocked port.
            radius,offset=(.43,5.925) if n==7 else (.81,6.39)
            start=np.array([20,y+offset,-44])
            end=np.array([12.65,y,-29.53])
            gauge=bore(start,end+.2*(end-start),radius,64)
            feed_margin=round(half.min_gap(gauge,3),5)
            assert feed_margin>.7
        thickness=wall(v,f,y,sign)
        radial=sign*np.array([1,0,0])
        def witness(r,dy):
            a=center+radial*r+np.array([0,dy,0])
            return vol(bore(a,a+radial*.18,.08,16),half)>.001
        assert witness(32.2,0)==(n%2==0)
        assert witness(32.2,2.1) and witness(32.8,0)
        assert witness(36,7)==witness(36,-7)==(n==7)
        # M7 seats in the iron reinforcement. Cross-check both exports.
        insert=n==7
        k="case06."+side+(".journal.insert" if insert else ".casting")
        installed="ez."+side+(".journal.insert" if insert else ".crankcase")
        seat=shape(k)
        gap=seat.min_gap(half,1)
        assert 0<gap<.05 and abs(gap-shape(installed).min_gap(half,1))<.0001
        assert vol(half,seat)<.0001 and vol(half,shape(installed))<.0001
        # 26 stationary pieces include the other six shells, liners and
        # rear web sections. A wrong-way control must foul the lip pocket.
        a=group([key])
        b=group(bank-{key})
        wrong=vol(half.rotate((0,12,0)),seat)
        assert wrong>1,(key,wrong)
        contacts={}
        for i in range(361):
            deg=i*.5
            a[0].setTransform(fcl.Transform(rot(Y,np.radians(-deg)),np.zeros(3)))
            hits(a,b,contacts,deg)
        assert not contacts,(key,contacts)
        row=dict(id=key,bank=side,main=n,journal=table[key]["journal"],seat=k,
                 installedSeat=installed,yMM=round(y,2),item=kind,groove=bool(n%2),
                 flanges=2 if insert else 0,lipZ=sign,ports=probes,
                 liningRangeMM=thickness,feedProbeGapMM=feed_margin,
                 seatGapMM=round(gap,6),reverseOverlapMM3=round(wrong,4),
                 samples=361,contacts=len(contacts))
        report["stations"].append(row)
        print(key,probes,round(gap,5),round(wrong,4),flush=True)
assert len(report["stations"])==14
Path("dist/main-shells.json").write_text(json.dumps(report,indent=2)+"\n",newline="\n")
