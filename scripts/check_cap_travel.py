"""Matched EZ36 cap and bearing travel at the six insertion endpoints.
Estimated path in mm. ME(H6DO)-106 does not dimension this approach.
"""
from math import radians
import json
import numpy as np
from check_piston_install import (ROOT, ANGLE, Y, matching, transform, pose,
                                  distance, build, move, sign, rot, bodies,
                                  loose, local, installed, fixed, section, collision)

# Translate up the open sump, then perpendicular to the modeled seam.
TURN = 360
PATH = [[35., (TURN-i)/2] for i in range(TURN)] + [
    [i/4, 0.] for i in range(140, -1, -1)]


def check(n, row):
    t, R, B, W = transform(n, row)
    axis = -R @ rot(Y, -radians(sign(n)*ANGLE))[:, 0]
    label = f'rod.{n}'
    cap = build({k:v for k,v in local[label].items() if k.endswith('.cap')})
    assert len(cap[2]) == 2
    pinID = f'ezi.crank.pin.{n}'
    pin = build({pinID:local['crank'][pinID]})
    webs = build({k:v for k,v in local['crank'].items() if '.web.' in k})
    for obj in [bodies['crank'], pin, webs]:
        move(obj, *pose('crank',t))
    neighbors = {f'{k}.{j}':bodies[f'{k}.{j}']
                 for j in range(1,n) for k in ['rod','piston']}
    for name, obj in neighbors.items():
        move(obj, *pose(name,t))
    move(loose[n], R, B)
    piston = bodies[f'piston.{n}']
    move(piston, np.eye(3), W)
    returns = {k:item[:2] for k,item in installed.items() if 'chainLand' in item[2]}
    assert len(returns)==5
    # Same crank station for the whole path. All five new casting
    # regions are ahead of the most forward cap and outside its sweep.
    assert max(v[:,1].max() for v,_ in returns.values()) < min(
        ((local[label][k][0]@R.T)+B)[:,1].min() for k in cap[2])
    assert abs(axis[1])<1e-12
    targets = [bodies['crank'], bodies['mains'], fixed, section, piston,
               *neighbors.values()]
    probes = []
    for i, (h,z) in enumerate(PATH):
        move(cap, R, B+axis*h-[0.,0.,z])
        for obj in targets:
            hits = collision(cap,obj,i)
            assert not hits, (n,i,hits[:3])
        # The coincident split faces at the final step are intentional.
        if h:
            assert not collision(cap,loose[n],i)
        gaps = [distance(cap,o) for o in (fixed, webs, pin)]
        assert min(gaps)>0
        probes.append([round(v,5) for v in gaps])
    R0,B0 = pose(label,t)
    assert np.allclose(R,R0) and np.allclose(B,B0)
    # Attempting a single straight pull along the seam normal hits the
    # casting. Keep the first blocked sample, without altering the block.
    for q in range(1,801):
        move(cap,R,B+axis*q/4)
        hit = collision(cap,fixed,q)
        if hit:
            break
    assert hit
    # A premature turn also fouls the active journal.
    move(cap,R,B+axis*5-[0.,0.,2.])
    pinHits = collision(cap,pin,0)
    assert pinHits
    results = np.array(probes)
    print(n,results.min(0),results.argmin(0),q/4,hit[0],flush=True)
    return dict(cylinder=n,crankDeg=t%360,axis=axis.tolist(),origin=B.tolist(),
                parts=cap[2],minima=results.argmin(0).tolist(),gaps=probes,
                blockedNormalMM=q/4,blocker=hit[0],earlyTurn=pinHits[0])


if __name__ == '__main__':
    data = json.loads((ROOT/'insertion.json').read_text())
    assert np.allclose(data['path'][-1],matching(0))
    stations = [check(n,data['path'][-1]) for n in range(1,7)]
    report = dict(scope='Estimated cap and shell translation with external support. Bolts absent. No tool, hand or torque verification.',
                  path=PATH,turn=TURN,pathUnits=['split normal mm','drop mm'],
                  gapUnits=['installed case and hardware mm','web mm','pin mm'],
                  samples=6*len(PATH),contacts=0,stations=stations)
    (ROOT/'cap-travel.json').write_text(json.dumps(report,separators=(',',':'))+'\n',newline='\n')
