"""Check exported bolt motion at the six seated installation positions.
ME-03437 and 104-H6 p.72. No thread, torque or tool simulation.
"""
from math import radians
import json

import numpy as np

from check_piston_install import (ROOT, ANGLE, Y, matching, transform, pose,
                                  distance, build, move, sign, rot, bodies,
                                  local, installed, fixed, section, collision)
from rod_layout import SEAT, SPREAD
from passages import solid

TURN = 360
PATH = [[40., (TURN-i)*.5] for i in range(TURN)] + [
    [i/10, 0.] for i in range(400, -1, -1)]


def single(n, k, station):
    t, R, B, W = transform(n, matching(0))
    frame = R @ rot(Y, -radians(sign(n)*ANGLE))
    axis = -frame[:, 0]
    assert np.allclose(station['axis'],axis) and np.allclose(station['origin'],B)
    assert station['crankDeg']==t%360 and station['cylinder']==n
    label = f'rod.{n}'
    part = f'ezi.cyl.{n}.rod'
    name = part+'.bolt.'+str(k)
    # Inspect each position with the other bolt retained in its seat.
    features = local[label]
    seat = B + frame @ [-SEAT, 0., (2*k-1)*SPREAD]
    rod = build({i:o for i,o in features.items() if i!=name})
    bolt = build({name:features[name]})
    web = build({i:o for i,o in local['crank'].items() if '.web.' in i})
    move(rod,R,B)
    for obj in (web,bodies['crank']):
        move(obj,*pose('crank',t))
    piston = bodies[f'piston.{n}']
    move(piston,np.eye(3),W)
    others = []
    for j in range(1,n):
        for what in ['piston','rod']:
            key = f'{what}.{j}'
            move(bodies[key],*pose(key,t))
            others.append(bodies[key])
    returns = {i:o[:2] for i,o in installed.items() if 'chainLand' in o[2]}
    assert len(returns)==5
    targets = [fixed,section,bodies['crank'],bodies['mains'],piston,
               build(returns),*others]
    def position(h,drop=0,lateral=0):
        move(bolt,R,B+h*axis+frame[:,2]*lateral-[0,0,drop])

    # Read actual flange datum, cap bore, rod bore and shank from vertices.
    def points(i):
        return (features[i][0]@R.T+B-seat)@frame
    def radial(v):
        return np.linalg.norm(v[:,1:],axis=1)
    pts=points(name)
    lead=pts[:,0].max()
    flange=pts[np.abs(pts[:,0])<.0001]
    assert abs(lead-28.2)<.0001 and abs(radial(flange).max()-6.45)<.0001
    assert np.linalg.norm(flange[:,1:].mean(0))<.0001
    shank=radial(pts[pts[:,0]>1]).max()
    cap=points(part+'.cap')
    through=radial(cap[abs(cap[:,0])<.0001]).min()
    bore=points(part)
    mouth=radial(bore[abs(bore[:,0]-SEAT)<.0001]).min()
    bottom=bore[(radial(bore)<4.02)&(bore[:,0]>SEAT),0].max()
    assert np.allclose([shank,through,mouth,bottom],[3.95,4.28,4.01,28.8],atol=.0001)
    gaps=[]
    for i,(h,drop) in enumerate(PATH):
        position(h,drop)
        for other in targets:
            hits=collision(bolt,other,i)
            assert not hits,(name,i,hits[:2])
        joint=collision(bolt,rod,i)
        if h:
            assert not joint,(name,i,joint[:2])
        else:
            assert all(pair[1]==part+'.cap' for pair in joint)
            assert distance(bolt,rod)<.0001
            # Distinguish intentional flange seating from interpenetration.
            fastener=solid(*features[name])
            for ident,g in features.items():
                if ident!=name:
                    assert abs((fastener^solid(*g)).volume())<.001
        gaps.append([round(distance(bolt,a),5) for a in (fixed,web)])
    assert np.min(gaps)>0
    # Check the axial alternative up to 240 mm, without a socket.
    blocked=None
    for q in range(161,961):
        position(q/4)
        hit=collision(bolt,fixed,q)
        if hit:
            assert collision(bolt,section,q)
            blocked=dict(offset=q/4,part=hit[0][1])
            break
        assert not collision(bolt,rod,q)
        for other in targets[1:]:
            assert not collision(bolt,other,q), (name,q)
    faults=[]
    for h,e,key in [(20,.65,part+'.cap'),(6,.18,part),(-.2,0,part+'.cap')]:
        position(h,0,e)
        hits=collision(bolt,rod,0)
        assert (name,key) in hits,(name,h,e,hits)
        faults.append(key)
    print(name,np.min(gaps,axis=0),blocked,flush=True)
    return dict(cylinder=n,role='AB'[k],id=name,seat=seat.tolist(),axis=axis.tolist(),
                crankDeg=t%360,peer=part+'.bolt.'+str(1-k),gaps=gaps,
                tipToBottomMM=round(float(bottom-lead),4),
                radialMM=[round(float(v-shank),4) for v in (through,mouth)],
                straightHit=blocked,faults=faults)


if __name__=='__main__':
    caps=json.loads((ROOT/'cap-travel.json').read_text())['stations']
    rows=[single(n,k,caps[n-1]) for n in range(1,7) for k in range(2)]
    report=dict(scope='Estimated smooth shank translation only. Opposite bolt seated. No threads, tool, hand or torque approval.',
                path=PATH,turn=TURN,pathUnits=['axial offset mm','drop mm'],
                gapUnits=['case and hardware mm','crank web mm'],
                samples=len(rows)*len(PATH),stations=rows,straightLimitMM=240,
                faults=sum(len(s['faults']) for s in rows))
    (ROOT/'rod-bolts.json').write_text(json.dumps(report,separators=(',',':'))+'\n',newline='\n')
