"""EZ36D rod joint and tool study. Uses the shipped GLB. Units in mm."""
from collections import defaultdict
from itertools import combinations
from math import acos, degrees, radians, sqrt, sin, cos, pi
import json
from pathlib import Path
import numpy as np
import fcl
import trimesh
from linked_sweep import Y, build, rot, load
from check_abs import hits
from passages import solid
from rod_layout import ANGLE, SPREAD, SEAT, L

ROOT=Path("dist")
parts=load(ROOT/"assets",["ez36-internals"])
case=load(ROOT/"assets",["ez36-case"])
ref=json.loads(Path("crank-reference.json").read_text())["values"]
r=ref["throwMM"]["value"]
pitch=ref["pinPitchMM"]["value"]
order=ref["firingOrder"]["value"]
rod=lambda n:f"ezi.cyl.{n}.rod"
sign=lambda n:1 if n%2==0 else -1
tool=dict(socket="HAZET 880-E12",length=28,tipOD=14.9,backOD=17,transition=10,
          stroke=210,flange=1.9,facets=64)


def pose(label,t):
    if label=="crank":return rot(Y,radians(t)),np.zeros(3)
    if label=="mains":return np.eye(3),np.zeros(3)
    body,num=label.split(".")
    n=int(num)
    phi=radians(t-120*order.index(n))
    b=sign(n)
    pin=np.array([b*r*cos(phi),(n-3.5)*pitch,-b*r*sin(phi)])
    dx=b*sqrt(L**2-pin[2]**2)
    if body=="piston":return np.eye(3),pin+[dx,0,-pin[2]]
    return rot(Y,np.arctan2(pin[2],dx)),pin


def audit(items,verify):
    rows=[]
    for n in range(1,7):
        suffix=rod(n)
        joint={k:solid(v,f) for k,(v,f,m) in items.items() if k.startswith(suffix)}
        assert len(joint)==9
        for a,b in combinations(joint,2):
            vol=(joint[a]^joint[b]).volume()
            if vol>.001:rows.append(dict(a=a,b=b,mm3=round(vol,4)))
        if not verify:continue
        R,P=pose("rod."+str(n),0)
        axis=R@rot(Y,-radians(sign(n)*ANGLE))
        def at(key):
            return (items[suffix+key][0]-P)@axis
        assert abs(at(".cap")[:,0].max())<.0001 and abs(at("")[:,0].min())<.0001
        for k,z in enumerate([-SPREAD,SPREAD]):
            points=at(".bolt."+str(k))
            seat=points[abs(points[:,0]+SEAT)<.0001]
            assert len(seat)>=48 and np.linalg.norm(seat.mean(0)-[-SEAT,0,z])<.0001
            radial=np.linalg.norm(seat[:,1:]-[0,z],axis=1)
            assert abs(radial.max()-6.45)<.0001
            cap=at(".cap")
            rim=cap[abs(cap[:,0]+SEAT)<.0001]
            radii=np.linalg.norm(rim[:,1:]-[0,z],axis=1)
            assert abs(radii.min()-4.28)<.0001
            assert (abs(radii-6.7)<.0001).sum()>=20
            assert abs(points[:,0].max()-14.7)<.0001
            assert abs(points[:,0].min()+SEAT+7.4)<.0001
        assert abs(at(".bearing.rod")[:,0].min())<.0001 and abs(at(".bearing.cap")[:,0].max())<.0001
    return rows


def approach(sweep=True):
    # Swept outer volume of a straight socket. Circumscribed facets.
    # Conservatively covers a straight extension of <=17 mm OD.
    a=tool["transition"]
    end=(tool["stroke"] if sweep else 0)+tool["length"]
    profile=np.array([[0.,0.],[tool["tipOD"]/2,0.],[tool["tipOD"]/2,a],
                      [tool["backOD"]/2,a],[tool["backOD"]/2,end],[0.,end]])
    profile[:,0]/=cos(pi/tool["facets"])
    g=trimesh.creation.revolve(profile,sections=tool["facets"])
    return build({"socket":(g.vertices,g.faces)})


def main():
    overlaps=audit(parts,True)
    print("joint overlaps",len(overlaps),overlaps[:3],flush=True)
    assert not overlaps
    by=defaultdict(dict)
    for k,(v,f,m) in parts.items():
        R,P=pose(m["body"],0)
        by[m["body"]][k]=((v-P)@R,f)
    bodies={name:build(items) for name,items in by.items()}
    block=build({k:(v,f) for k,(v,f,_) in case.items()})
    # Independent installed export includes the same crankcase under different IDs.
    exterior=load(ROOT/"assets",["ez36"])
    installed=build({side+"."+key:exterior["ez."+side+"."+key][:2]
                     for side in ("LH","RH") for key in ("crankcase","journal.insert")})
    contact={}
    screened=0
    probe=approach()
    socket=approach(False)
    midpoints={}
    sweep={str(n):[[],[]] for n in range(1,7)}
    def place(t):
        for name,body in bodies.items():
            R,P=pose(name,t)
            body[0].setTransform(fcl.Transform(R,P))
    def check(n,k,t,details=False):
        nonlocal screened
        R,P=pose("rod."+str(n),t)
        axis=R@rot(Y,-radians(sign(n)*ANGLE))
        start=P+axis@[-SEAT-tool["flange"],0,(2*k-1)*SPREAD]
        tip=start-axis[:,0]*(tool["stroke"]+tool["length"])
        if not details and tip[2]>-125:return ["outside bottom approach"]
        if not details:screened+=1
        probe[0].setTransform(fcl.Transform(axis@rot(Y,-pi/2),start))
        pairs={}
        hits(probe,block,pairs,t)
        for body in bodies.values():hits(probe,body,pairs,t)
        own=rod(n)+".bolt."+str(k)
        if details:
            actual={}
            hits(probe,installed,actual,t)
            assert {b.split(".")[0] for a,b in actual}=={b.split('.')[1] for a,b in pairs if b.startswith('case06.')}
            socket[0].setTransform(fcl.Transform(axis@rot(Y,-pi/2),start))
            seated={}
            hits(socket,block,seated,t)
            for body in bodies.values():hits(socket,body,seated,t)
            actual={}
            hits(socket,installed,actual,t)
            assert {b.split(".")[0] for a,b in actual}=={b.split(".")[1] for a,b in seated if b.startswith("case06.")}
            # First actual case surface intersection on the centre ray.
            # Two-sided tests, case is stationary in this engine frame.
            impact=[]
            for name,(v,f,m) in case.items():
                a,b,c=v[f].transpose(1,0,2)
                e1,e2=b-a,c-a
                direction=-axis[:,0]
                h=np.cross(direction,e2)
                det=(h*e1).sum(1)
                inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1e-10)
                q=np.cross(start-a,e1)
                u=((start-a)*h).sum(1)*inv
                w=(q@direction)*inv
                d=(q*e2).sum(1)*inv
                keep=(u>=0)&(w>=0)&(u+w<=1)&(d>0)&(d<tool['stroke']+tool['length'])
                if keep.any():impact.append((d[keep].min(),name))
            info=dict(start=start.round(5).tolist(),tip=tip.round(5).tolist(),
                     seated=sorted({b for a,b in seated if b!=own}))
            if impact:
                d,name=min(impact)
                info.update(hit=(start-d*axis[:,0]).round(5).tolist(),blocker=name,depth=round(float(d),3))
            midpoints[own]=info
        return sorted({b for a,b in pairs if b!=own})
    for t in range(360):
        place(t)
        for name,b in bodies.items():
            if not name.startswith("rod"):continue
            hits(b,block,contact,t)
            for other,c in bodies.items():
                if not other.startswith("rod") or other>name:hits(b,c,contact,t)
            n=int(name[-1])
            for k in (0,1):
                if not check(n,k,t):sweep[str(n)][k].append(t)
    assert not contact,contact
    stages=[]
    for i in (1,2,3):
        t=(120*order.index(i)+sign(i)*degrees(acos(r/(2*L))))%360
        place(t)
        targets=[str(n) for n in (i,i+3)]
        checks={key:[check(int(key),k,t,True) for k in (0,1)] for key in targets}
        common=sorted(set.intersection(*(set(a) for key in targets for a in sweep[key])))
        stages.append(dict(pair=targets,midDeg=round(t,4),atMid=checks,shared=common))
        print("mid",round(t,2),checks,"common",len(common),flush=True)
    for n,(a,b) in sweep.items():print(n,len(a),len(b),len(set(a)&set(b)))
    result=dict(tool=tool,seat=SEAT,spread=SPREAD,angle=ANGLE,
                audit=dict(parts=54,pairs=216,overlapMM3Threshold=.001,overlaps=overlaps,
                           phases=360,movingContacts=len(contact),bottomCandidates=screened,installedComparisons=24),
                stages=stages,midpoints=midpoints,clearAngles=sweep,
                scope="Estimated geometry. Sump and heads off. No extraction, torque or hand clearance. Degrees are model poses only.")
    (ROOT/"rod-fit.json").write_text(json.dumps(result,indent=2)+"\n",newline="\n")


if __name__=="__main__":
    main()
