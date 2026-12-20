"""EZ36D insertion study, in engine-local millimeters. Subaru ME-20/105/106.
Guide and loose hoop dimensions are visualization estimates, not service data.
"""
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin
import json
import numpy as np
import fcl
from check_piston_paths import (
    ANGLE, L, ROOT, r, loose, local, parts, bodies, joints, installed,
    fixed, section, transform, move, collision, build, sign, pose, pitch,
    rot, Y, order
)

# Each profile pair is [distance out from deck, radius]. The entry taper
# ends 6 mm above the deck. The display sleeve is a separate service tool.
DECK = 202.
GUIDE = [[0,46],[6,46],[39,48],[40,48.35],[40,54.2],[39.2,55],
         [37,55],[36.7,54.72],[36.3,54.72],[36,55],[4,55],[3.7,54.72],
         [3.3,54.72],[3,55],[.8,55],[0,54.2]]
SIDES = 192
# Loose radial increments and neutral radii. Gap angle derives from the
# same neutral arc length as the installed ring. No closed-hoop scaling.
RINGS = {'top':(1.35,44.185), 'second':(1.25,44.185),
         'oil.upper':(.96,44.305),'oil':(.65,43.76),'oil.lower':(.96,44.305)}
PISTONS = json.loads((ROOT/'pistons.json').read_text())['stations']
PARK, SEAT = 135.,65.


def matching(h):
    # Pin advances with the shaft as the rod-side seat approaches it
    # along its split normal. The wrist stays on the bore axis.
    a = radians(SEAT + (PARK-SEAT)*h/68)
    d = radians(ANGLE)
    u,v = L+h*cos(d),h*sin(d)
    phi = asin(r*sin(a)/hypot(u,v))-atan2(v,u)
    return [degrees(a), r*cos(a)+u*cos(phi)-v*sin(phi), degrees(phi)]


def itinerary():
    rows = []
    # Leading end clears tool. Finer sampling through the taper and
    # the ring-to-liner handover. Crank stays parked for insertion.
    for x in np.arange(384,230,-.5):
        rows.append([PARK,float(x),0.])
    for x in np.arange(230,172,-.25):
        rows.append([PARK,float(x),0.])
    rows.append([PARK,172.,0.])
    approach = len(rows)-1
    _,w,q = matching(68)
    for i in range(1,41):
        u = i/40
        rows.append([PARK,172+(w-172)*u,q*u])
    engage = len(rows)-1
    for i in range(1,137):
        rows.append(matching(68-i/2))
    return rows,approach,engage


def sleeve(n):
    vs,fs = [],[]
    for i,(h,rad) in enumerate(GUIDE):
        for j in range(SIDES):
            a=2*pi*j/SIDES
            v=rad/cos(pi/SIDES)
            vs.append([sign(n)*(DECK+h),(n-3.5)*pitch+v*cos(a),v*sin(a)])
            k=i*SIDES+j
            m=i*SIDES+(j+1)%SIDES
            l=(k+SIDES)%(len(GUIDE)*SIDES)
            o=(m+SIDES)%(len(GUIDE)*SIDES)
            fs.extend([[k,m,l],[m,o,l]])
    return build({'398744300':(np.array(vs),np.array(fs))})


def rise(x,low):
    return max(0.,(x+low-DECK-6)*2/33)


def spread(x,key,meta):
    # Axial edges enter at different times. Keep the corrugated spacer
    # inside the rails and let it follow the first rail into the throat.
    if key=='oil':
        return spread(x,'oil.lower',meta)*RINGS[key][0]/RINGS['oil.lower'][0]
    return min(RINGS[key][0],rise(x,meta[key]['axialMM'][0]))


def deflect(v,key,meta,offset,bank):
    if offset<=0:
        return v
    p=v.copy()
    a=bank*radians(meta[key]['deg'])
    rad=np.hypot(v[:,1],v[:,2])
    t=(np.arctan2(v[:,2],v[:,1])-a)%(2*pi)
    neutral=RINGS[key][1]
    t=a+pi+(t-pi)*neutral/(neutral+offset)
    p[:,1]=(rad+offset)*np.cos(t)
    p[:,2]=(rad+offset)*np.sin(t)
    return p


def pack(n, x, offset):
    meta=PISTONS[n-1]['rings']
    return {k: (deflect(v,k.split('.ring.')[1],meta,offset[k.split('.ring.')[1]],sign(n)),f)
            for k,(v,f) in local[f'piston.{n}'].items() if '.ring.' in k}


def distance(a,b):
    return float(fcl.distance(a[0],b[0],fcl.DistanceRequest(),fcl.DistanceResult()))


def inspect(n,rows,approach,engage):
    b=sign(n)
    rod=loose[n]
    piston=bodies[f'piston.{n}']
    crank,mains=bodies['crank'],bodies['mains']
    neighbors={f'{kind}.{j}':bodies[f'{kind}.{j}'] for j in range(1,n)
               for kind in ['rod','piston']}
    tool=sleeve(n)
    bank='LH' if b==1 else 'RH'
    linerID=f'ez.{bank}.cylinder.liner.{(n+1)//2}'
    liner=build({linerID:installed[linerID][:2]})
    pinID=f'ezi.crank.pin.{n}'
    pin=build({pinID:local['crank'][pinID]})
    meta=PISTONS[n-1]['rings']
    support={k:g for k,g in local[f'piston.{n}'].items() if '.ring.' not in k}
    core=build(support)
    casting=build(support)
    assert len(support)==9
    # Actual installed deck and liner face are intentional tool seats.
    assert abs((installed[linerID][0][:,0]*b).max()-DECK)<.0001
    profile={k:g[:2] for k,g in installed.items() if k in joints or
             k.startswith(('ez.LH.cylinder.liner','ez.RH.cylinder.liner')) or k.endswith(('.deck','.crankcase'))}
    # Move a tenth of a micron out from the coplanar face for this test only.
    move(tool,np.eye(3),[b*.0001,0,0])
    assert not collision(tool,build(profile),0)
    move(tool,np.eye(3),[0,0,0])
    last=None
    data=[]
    free={k:g[0] for k,g in RINGS.items()}
    prev=None
    lastState = None
    for i,row in enumerate(rows):
        t,R,B,W=transform(n,row)
        move(rod,R,B)
        move(core,np.eye(3),W)
        move(piston,np.eye(3),W)
        if last!=t:
            move(crank,*pose('crank',t))
            move(pin,*pose('crank',t))
            for name,obj in neighbors.items():
                move(obj,*pose(name,t))
                assert not collision(obj,tool,i)
            last=t
        opening={k:spread(row[1],k,meta) for k in RINGS}
        state=tuple(opening.values())
        if state!=lastState:
            meshes=pack(n,row[1],opening)
            rings=build(meshes)
            assert not collision(casting,rings,i)
            for key,(v,f) in meshes.items():
                k=key.split('.ring.')[1]
                outer=np.linalg.norm(v[:,1:],axis=1).max()
                assert abs(outer-opening[k]-(44.97 if k=='oil' else 45.99))<.0001
            lastState=state
        move(rings,np.eye(3),W)
        # Keep the real, changing ring pack in every interference test.
        for a in (rod,core,rings):
            for obj in (fixed,section,crank,mains,tool,*neighbors.values()):
                clash=collision(a,obj,i)
                assert not clash,(n,i,clash[:3])
        assert not collision(rod,piston,i)
        lg=distance(rod,liner)
        pg=distance(rod,pin)
        assert min(lg,pg)>0,(n,i,lg,pg)
        assert prev is None or all(v<=prev[k]+.000001 for k,v in opening.items())
        prev=opening
        data.append([round(lg,5),round(pg,5)])
    R0,P0=pose(f'rod.{n}',t)
    assert np.linalg.norm(R-R0)<1.e-7 and np.linalg.norm(B-P0)<1.e-7
    assert np.linalg.norm(W-pose(f'piston.{n}',t)[1])<1.e-7
    assert all(v==0 for v in opening.values())
    # Final configuration has its matched cap and both fasteners.
    capped=bodies[f'rod.{n}']
    move(capped,R0,P0)
    for other in (fixed,section,crank,mains,tool,piston,*neighbors.values()):
        assert not collision(capped,other,i)
    # Three faults must be caught, independent of sampled path success.
    g=build(pack(n,202.,free))
    move(g,np.eye(3),[b*202,(n-3.5)*pitch,0])
    assert collision(g,tool,0)
    _,R1,B1,_=transform(n,[PARK,245,6])
    move(rod,R1,B1)
    assert collision(rod,liner,0)
    move(rod,R0,P0-[b*3,0,0])
    assert collision(rod,pin,0)
    gaps=np.array(data)
    print(n,len(rows),gaps.min(0),gaps[:engage+1,1].min(),flush=True)
    return dict(cylinder=n,bank=bank,previous=list(range(1,n)),distancesMM=data,
                linerMin=int(gaps[:,0].argmin()),pinMin=int(gaps[:,1].argmin()),
                pinBeforeTurnMM=float(gaps[:engage+1,1].min()),
                faultHits=['loose pack / guide',linerID,pinID])


if __name__=='__main__':
    rows,approach,engage=itinerary()
    stations=[inspect(n,rows,approach,engage) for n in range(1,7)]
    info=PISTONS[0]['rings']
    spreadRows=[[round(spread(row[1],k,info),8) for k in RINGS] for row in rows]
    result=dict(scope='Estimated cold inspection only. No force, spring rate, installer access, torque or fit guidance.',
             tool='398744300',profile=GUIDE,sides=SIDES,deck=DECK,ringKeys=list(RINGS),
             ringParams=RINGS,openingMM=spreadRows,columns=['bankAngleDeg','wristOutMM','rodInclinationDeg'],
             distances=['rod to liner','rod to crankpin including rod-side bearing'],
             path=rows,approach=approach,engage=engage,stations=stations,contacts=0,
             samples=len(rows)*len(stations),hardware=len(joints))
    (ROOT/'insertion.json').write_text(json.dumps(result,separators=(',',':'))+'\n',newline='\n')
