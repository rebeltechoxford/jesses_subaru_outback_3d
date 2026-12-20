"""EZ36D paired removal study. Exported engine meshes, mm and degrees.
ME-03423 through ME-03428 show order and direction. The path is inferred.
No assumption about hand access, cap release or reinsertion of sprung rings.
"""
import json
from math import asin, atan2, cos, degrees, hypot, radians, sin, acos

import fcl
import numpy as np
from check_rods import (parts, case, pose, order, pitch, sign, ANGLE, L, r,
                        ROOT, load, build, rot, Y)
from check_abs import hits

MID = degrees(acos(r / (2*L)))
RELEASE = 130.
END = 375.
PAIR = [(1,4), (2,5), (3,6)]
fit = json.loads((ROOT/'rod-fit.json').read_text())
installed = load(ROOT/'assets', ['ez36'])
names = {k: k.replace('case06.', 'ez.').replace('.casting', '.crankcase') for k in case}
for k in case:
    if '.liner.' in k:
        names[k] = k.replace('case06.', 'ez.').split('liner.')[0]+'cylinder.liner.'+str((int(k[-1])+1)//2)
assert len(set(names.values())) == 12
joints = [k for k,(_,_,m) in installed.items() if 'caseSeat' in m or 'upperSeat' in m]
assert len(joints) == 45
fixed = build({k: installed[k][:2] for k in [*names.values(), *joints]})
section = build({k: item[:2] for k, item in case.items()})
local = {}
for k, (v, f, m) in parts.items():
    label = m['body']
    R, P = pose(label, 0)
    local.setdefault(label, {})[k] = ((v-P)@R, f)
bodies = {b:build(items) for b,items in local.items()}
loose = {}
for n in range(1,7):
    full = local[f'rod.{n}']
    keep = {k:g for k,g in full.items() if not k.endswith(('.cap','.bolt.0','.bolt.1'))}
    assert len(keep) == 5 and len(local[f'piston.{n}']) == 14
    loose[n] = build(keep)


def travel():
    # alpha is measured down from the bank's outward axis. During pin
    # release the displacement follows the split normal, keeping the
    # fixed-length rod pivoted around a wrist on the bore centreline.
    rows = []
    for i in range(131):
        h = i/2
        a = radians(MID + (RELEASE-MID)*i/130)
        d = radians(ANGLE)
        u, v = L+h*cos(d), h*sin(d)
        phi = asin(r*sin(a)/hypot(u,v)) - atan2(v,u)
        x = r*cos(a)+u*cos(phi)-v*sin(phi)
        rows.append([degrees(a), x, degrees(phi)])
    # Straighten while the open big end is still inboard of the liner.
    a, x, phi = rows[-1]
    for i in range(1, 41):
        rows.append([a, x+(171.5-x)*i/40, phi*(1-i/40)])
    # The end of the skirt and the entire split face must clear the deck.
    for i in range(1,408):
        rows.append([a, 171.5+i/2, 0.])
    assert rows[-1][1] == END
    return rows


def move(b, R, P):
    b[0].setTransform(fcl.Transform(R, P))


def collision(a,b,i):
    if fcl.collide(a[0],b[0],fcl.CollisionRequest(),fcl.CollisionResult()):
        pairs = {}
        hits(a,b,pairs,i)
        return sorted(pairs)
    return []


def transform(n, row):
    alpha, x, phi = row
    b = sign(n)
    R = rot(Y, radians(-phi if b>0 else phi-180))
    W = np.array([b*x,(n-3.5)*pitch,0.])
    B = W - L*R[:,0]
    t = order.index(n)*120+b*alpha
    return t, R, B, W


def check(n, rows):
    first = n if n<=3 else n-3
    group = PAIR[first-1]
    others = [j for p in PAIR[first:] for j in p]
    if n<=3:
        others.append(n+3)
    rod, piston = loose[n], bodies[f'piston.{n}']
    crank, mains = bodies['crank'], bodies['mains']
    label = f'rod.{n}'
    b = sign(n)
    # The second member follows its pin with external support until it
    # reaches the mirrored midpoint. Its cap was removed with the first.
    prefix = []
    if n>3:
        for a in np.linspace(120-RELEASE, MID, 181)[:-1]:
            z = r*sin(radians(a))
            phi = asin(z/L)
            prefix.append([float(a),r*cos(radians(a))+L*cos(phi),degrees(phi)])
    start, R0, B0, W0 = transform(n,rows[0])
    installedR, installedB = pose(label,start)
    assert np.linalg.norm(R0-installedR)<1.e-9 and np.linalg.norm(B0-installedB)<1.e-8
    if n<=3:
        assert abs(start%360-fit['stages'][n-1]['midDeg'])<.0001
    else:
        assert abs((transform(first,rows[-1])[0]-transform(n,prefix[0])[0]+180)%360-180)<.00001
    neighbors = {f'{kind}.{j}': (loose[j] if kind=='rod' and j in group
                 else bodies[f'{kind}.{j}']) for j in others for kind in ['piston','rod']}
    geom = np.concatenate([local[label][k][0] for k in rod[2]])
    rod_radius = np.linalg.norm(geom[:,1:],axis=1).max()
    aligned_gap = 46-rod_radius
    assert aligned_gap>0
    liner = names[f"case06.{'LH' if b==1 else 'RH'}.liner.{n}"]
    cylinder = build({liner:installed[liner][:2]})
    nearest = (float('inf'),None)
    gaps = []
    last = None
    max_err = 0.
    critical = {}
    for i,row in enumerate(prefix+rows, -len(prefix)):
        t,R,B,W = transform(n,row)
        move(rod,R,B)
        move(piston,np.eye(3),W)
        if t != last:
            move(crank,*pose('crank',t))
            for name, body in neighbors.items():
                move(body,*pose(name,t))
            last = t
        for a in (rod,piston):
            for obj in (fixed,section,crank,mains,*neighbors.values()):
                clash=collision(a,obj,i)
                assert not clash, (n,i,clash[:4])
        gap = fcl.distance(rod[0],cylinder[0],fcl.DistanceRequest(),fcl.DistanceResult())
        assert gap>0, (n,i,gap)
        nearest = min(nearest, (float(gap),i))
        gaps.append(round(float(gap),5))
        # Wrist remains in the eye. Rod, bush and piston casting share
        # no volume. The pin and bush have their intended running gap.
        clash=collision(rod,piston,i)
        assert not clash,(n,i,clash[:4])
        max_err = max(max_err,abs(np.linalg.norm(B-W)-L))
        if i in [0,130,170,len(rows)-1]:
            big=geom@R.T+B
            low,high = (b*big[:,0]).min(), (b*big[:,0]).max()
            critical[str(i)] = dict(crankDeg=round(t%360,6),wristMM=round(row[1],6),
                                   bigEndMM=np.round(B,6).tolist(),trailingMM=round(float(low),5))
        if i == 170:
            head = local[label][f'ezi.cyl.{n}.rod'][0]@R.T+B
            # Check the wide split shoulders. The narrow shank already enters.
            assert (b*head[abs(head[:,2])>28,0]).max()<78
    assert low>202 and max_err<.00001
    # Capture both physical witnesses at the sampled minimum for the detail
    # camera. FCL returns these in the same engine frame as the case mesh.
    _,R,B,_ = transform(n,(prefix+rows)[nearest[1]+len(prefix)])
    move(rod,R,B)
    result = fcl.DistanceResult()
    distance = fcl.distance(rod[0],cylinder[0],fcl.DistanceRequest(enable_nearest_points=True),result)
    pts = np.array(result.nearest_points)
    assert abs(distance-nearest[0])<.00001
    assert abs(np.linalg.norm(pts[0]-pts[1])-distance)<.00001
    assert abs(pts[0,1]-(n-3.5)*pitch)<.001
    assert 78 <= b*pts[1,0] <= 202
    assert abs(np.linalg.norm(pts[1,1:]-[(n-3.5)*pitch,0])-46)<.01
    # Negative controls isolate an unsafe straight tug on a seated pin
    # and an uncentered big end in the liner. Both must be detectable.
    move(crank,*pose('crank',start))
    move(rod,R0,B0+[b*5,0,0])
    pin_hits=collision(rod,crank,0)
    assert any(k==f'ezi.crank.pin.{n}' for _,k in pin_hits),pin_hits
    _,R,B,_ = transform(n,[RELEASE,245,6])
    move(rod,R,B)
    bore_hits=collision(rod,fixed,1)
    bore=liner
    assert any(k==bore for _,k in bore_hits),bore_hits
    print(n,len(prefix)+len(rows),'samples',len(neighbors),'neighbors',round(aligned_gap,4),round(low-202,4),flush=True)
    return dict(cylinder=n,first=first,bank='LH' if b>0 else 'RH',pairedWith=group[1] if n<=3 else first,
                neighbors=others,preRoll=prefix,keys=critical,alignedRadialMM=round(float(aligned_gap),5),
                deckExitMM=round(float(low-202),5),samples=len(rows)+len(prefix),rodErrorMM=round(float(max_err),8),
                closestLinerMM=round(nearest[0],5),closestSample=nearest[1],
                rodToLinerMM=gaps,witnessesMM=pts.round(6).tolist(),
                controls=[f'ezi.crank.pin.{n}',bore])


if __name__ == '__main__':
    rows=travel()
    stations=[check(n,rows) for pair in PAIR for n in pair]
    result=dict(scope='Inspection only. Assumes the engine stripped, both caps off and external support. Angles, path and section shapes estimated.',
                columns=['downwardAngleDeg','wristOutMM','rodInclinationDeg'],
                path=rows,stations=stations,order=PAIR,contacts=0,samples=sum(s['samples'] for s in stations),
                caseMeshes=len(case),installedMeshes=len(names),jointHardware=len(joints),release=130,aligned=170)
    (ROOT/'extraction.json').write_text(json.dumps(result,separators=(',',':'))+'\n',newline='\n')
