"""Check the paired EZ36D drain proxies in the installed crank frame, mm.

Run after check_passages, the passage export and check_oil. The castings
are estimates. A descending centerline says nothing about retained oil
below the side opening, vehicle attitude, flow rate or windage.
"""
import json
from pathlib import Path

import fcl
import numpy as np

from linked_sweep import build, load
from passages import M, RETURN_RADIUS, RETURN_ROUTE, config, pipe, root, solid


def route_clearance(sign, bank, base, valves, passages, guides, pan):
    upper = np.asarray(RETURN_ROUTE) * [sign, 1, 1]
    lower = np.asarray(pan[bank+'ReturnMM'])
    assert np.array_equal(upper[-1], [102*sign, 167, -108])
    assert np.array_equal(lower[0], [102*sign, 167, -106.06])
    # Truncate the two cutter extensions at the same planes as the GLB.
    start = upper[0]
    start += (upper[1]-start)*((286*sign-start[0])/(upper[1, 0]-start[0]))
    upper[-1, 2] = -106
    delta = np.diff(np.vstack((upper, lower)), axis=0)
    assert np.all(delta[:, 2] < 0), (bank, delta)
    slope = np.degrees(np.arctan2(-delta[:, 2], np.linalg.norm(delta[:, :2], axis=1)))

    # Check the actual displayed paths on either side of the 0.06 mm
    # mating-plane gap. A thinner probe allows for mesh quantization.
    assert RETURN_RADIUS == 3.05
    upper[0] += .05*(upper[1]-upper[0])
    upper[-1, 2] += .1
    lower[0, 2] -= .1
    lower[-1] += .05*(lower[-2]-lower[-1])
    for route, volume in [(upper, passages['flow.return']), (lower, guides[bank+' drain'])]:
        probe = pipe(2.9, *route)
        missing = (probe-volume).volume()
        assert missing < .001, (bank, missing)

    # A widened cutter should still break through only at the two ends.
    large = pipe(4.42, *(np.asarray(RETURN_ROUTE)*[sign, 1, 1]))
    for fluid in ['coolant', 'pressure']:
        assert (large ^ passages['flow.'+fluid]).volume() < .001
    outside = large
    for part in ['crankcase', 'deck', 'head.gasket', 'cylinder.head']:
        outside -= solid(*base['ez.'+bank+'.'+part][:2])
    openings = [p.bounding_box() for p in outside.decompose() if p.volume()>.05]
    assert len(openings)==2 and any(p[5]<-105.9 for p in openings)
    assert any(min(abs(p[0]), abs(p[3]))>285.9 for p in openings)

    # The rear exhaust bucket skirts the entrance. Sweep the followers,
    # retainers and valves through their complete illustrative lift.
    axis = np.array(next(v['axis'] for v in config['valves']
                         if v['bank']==bank and v['kind']=='exhaust'))
    moving = build({key:(v+axis*m['initial'], f) for key,(v,f,m) in valves.items()
                    if (m['channel'],m['kind'],m['motion'])==(bank,'exhaust','lift')})[0]
    wet = passages['flow.return'].to_mesh64()
    drains = build({'return':(np.asarray(wet.vert_properties),np.asarray(wet.tri_verts))})[0]
    gaps = []
    for lift in np.linspace(0, config['events']['exhaust']['lift'], 41):
        moving.setTransform(fcl.Transform(np.eye(3), -lift*axis))
        gaps.append(fcl.distance(drains, moving, fcl.DistanceRequest(), fcl.DistanceResult()))
    assert min(gaps)>0, (bank, min(gaps))
    print(bank, 'minimum fall angle', round(min(slope), 4),
          'deg, 41 exhaust lifts, minimum gap', round(min(gaps), 4), 'mm')


if __name__ == '__main__':
    assets = Path('dist/assets')
    base = load(root, ['unported'])
    valves = load(assets, ['ez36-valves'])
    passages = {k:solid(v,f) for k,(v,f,m) in load(assets, ['ez36-passages']).items()}
    guides = {m['part']:solid(v,f) for v,f,m in load(assets, ['ez36-galleries']).values()
              if m['part'] in ['LH drain','RH drain']}
    pan = json.loads(Path('dist/oil-report.json').read_text())
    for sign, bank in [(-1,'RH'),(1,'LH')]:
        route_clearance(sign, bank, base, valves, passages, guides, pan)
