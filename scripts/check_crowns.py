"""Check EZ36D compression TDC and exported crown-to-valve gaps.
Run after check_crank.py and check_valves.py. Units are mm and crank degrees.
"""
import csv
import json
from pathlib import Path

import fcl
import numpy as np
from linked_sweep import load, build

root = Path('dist')
parts = load(root/'assets', ['ez36-internals', 'ez36-valves'])
layout = json.loads((root/'valvetrain.json').read_text())
firing = [1, 6, 3, 2, 5, 4]  # 2010 US H6 ME-2, ignition order
assert layout['firing'] == firing
with (root/'crank-sweep.csv').open() as f:
    crank = list(csv.reader(f))[1:]
with (root/'valve-sweep.csv').open() as f:
    lifts = [row for row in csv.DictReader(f) if row['phase'] == 'base']
assert len(lifts) == 721
angles = np.arange(721)
sequence = []
results = []
for n in range(1, 7):
    idx = firing.index(n)*120
    rows = [r for r in crank if int(r[1]) == n]
    assert np.array_equal([int(r[0]) for r in rows], angles)
    travel = np.array([float(r[3]) for r in rows])
    # Both TDCs must be present. The exhaust valve is still open at the
    # overlap TDC in the base schedule. Only the other TDC is compression.
    tdcs = np.flatnonzero(np.abs(travel[:720]) < .00001)
    assert len(tdcs) == 2 and tdcs[1]-tdcs[0] == 360
    closed = [int(i) for i in tdcs if all(float(lifts[i][f'{n}_{k}_mm']) == 0
                                         for k in ('intake', 'exhaust'))]
    assert closed == [idx], (n, closed)
    sequence.append(dict(cylinder=n, compressionTDC=idx, overlapTDC=(idx+360)%720))
    prefix = f'ezi.cyl.{n}.'
    cv, cf, _ = parts[prefix+'piston.crown']
    wrist = parts[prefix+'pin'][0]
    base = (wrist[:, 0].min()+wrist[:, 0].max())/2
    b = 1 if n % 2 == 0 else -1
    assert abs(base-float(rows[0][4])) < .0001
    crown = build({'crown': (cv, cf)})[0]
    # Use independent exported wrist coordinates for every crank degree.
    dx = np.array([float(r[4]) for r in rows])-base
    # Travel and wrist X are independently rounded to four decimals in the CSV.
    assert np.max(abs(travel+b*(dx-dx[idx]))) <= .0001 + 1.e-9
    for val in layout['valves']:
        if val['n'] != n:
            continue
        kind = val['kind']
        name = f"vt.{val['bank']}.{kind}.{n}{val['slot']}.valve"
        vv, vf, props = parts[name]
        valve = build({name: (vv, vf)})[0]
        a = np.asarray(val['axis'])
        g = layout['events'][kind]
        phases = np.linspace(0, g['range'], abs(g['range'])+1)
        theta = angles[:, None] + phases[None, :] - idx
        x = ((theta-g['mid']+360)%720-360)/(2*g['half'])
        lift = np.maximum(0, g['rise']*np.maximum(0, 1-x*x)**g['exponent']-g['lash'])
        assert np.max(abs(lift[:,0]-[float(r[f'{n}_{kind}_mm']) for r in lifts])) < .000001
        advance = props['initial']-lift
        # Distance between axial support planes bounds the mesh distance below.
        # Visit candidates in order until no remaining pose can beat the best.
        bound = (vv[:,0]*b).min() - (cv[:,0]*b).max() + b*(a[0]*advance-dx[:,None])
        best = float('inf')
        samples = 0
        for cell in np.argsort(bound, axis=None):
            i, j = np.unravel_index(cell, bound.shape)
            if bound[i,j] > best+1.e-6:
                break
            delta = a*advance[i,j] - [dx[i], 0., 0.]
            valve.setTranslation(delta)
            gap = fcl.distance(valve, crown, fcl.DistanceRequest(), fcl.DistanceResult())
            assert gap > 0 and gap+.0001 >= bound[i,j], (name, gap, i, j)
            samples += 1
            if gap < best:
                best, at, phase, offset = gap, int(i), float(phases[j]), delta
        assert np.isfinite(best)
        valve.setTranslation(offset - [b*(best+2.), 0., 0.])
        assert fcl.collide(valve, crown, fcl.CollisionRequest(), fcl.CollisionResult()), name
        results.append(dict(id=name, minimumMM=round(float(best), 5), crankDeg=at,
                            phaseDeg=phase, grid=int(bound.size), exactTests=samples,
                            planeMinMM=round(float(bound.min()),5)))
        print(name, round(best,5), at, phase, samples, flush=True)

sequence.sort(key=lambda r:r['compressionTDC'])
assert [r['cylinder'] for r in sequence] == firing and len(results) == 24
report = dict(scope='Cold model. Integer crank and AVCS degrees. No dynamic, production or service clearance claim.',
              method='Exported crank sweep and timing base cross-checked at 721 positions. Axial lower bound, then FCL mesh distances. Forced interference control for every valve.',
              cycle=sequence, combinations=sum(r['grid'] for r in results),
              meshTests=sum(r['exactTests'] for r in results), valves=results)
(root/'crown-clearance.json').write_text(json.dumps(report, indent=2)+'\n', newline='\n')
