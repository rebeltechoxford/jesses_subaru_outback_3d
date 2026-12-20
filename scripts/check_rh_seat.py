"""Check the packaged LH and RH stacks in a single crank-local frame, millimeters."""
import fcl
from linked_sweep import build
from itertools import combinations
from check_installed_access import assembly
from passages import solid
import numpy as np

# Import from the installed export so the test includes the same offsets as
# the anatomy viewer. Runners and heat shielding are in the exhaust sweep.
parts = assembly()
for bank in ('RH', 'LH'):
    components = (
        f'h6.{bank}.head.flange', f'h6.{bank}.manifold.gasket',
        f'h6.{bank}.port.1.', f'h6.{bank}.port.2.', f'h6.{bank}.port.3.',
        f'ez.{bank}.cylinder.head', f'ez.{bank}.exhaust.mounting.face',
        'ez.centre.pressure.boss', 'ez.centre.upper.pan.flange',
        'ez.centre.upper.oil.pan', 'ez.centre.pressure.port',
        'ez.centre.oil.pressure.switch', 'oil.panSeal',
    )
    names = [k for k in parts if k.startswith(components) and not k.endswith('runner')]
    assert len(names) == 28
    assert sum('.stud.' in k for k in names) == 5
    assert sum(k.endswith('fire.ring') for k in names) == 3
    threads = []
    rings = []
    worst = 0.
    bounds = {k:np.array([parts[k][0].min(0),parts[k][0].max(0)]) for k in names}
    models = {k:solid(*parts[k][:2]) for k in names}
    for a,b in combinations(names,2):
        if np.any(np.minimum(bounds[a][1],bounds[b][1]) < np.maximum(bounds[a][0],bounds[b][0])):
            continue
        shared = (models[a]^models[b]).volume()
        stud, other = (a,b) if '.stud.' in a else (b,a)
        if '.stud.' in stud and (other.removesuffix('.flange') == stud.replace('.stud.', '.nut.')
                                 or other == f'ez.{bank}.exhaust.mounting.face'):
            # Only a fitted thread flank qualifies, never penetration or a
            # stud hanging loose inside an oversize cylindrical hole.
            if other.startswith('h6.'):
                assert np.allclose(bounds[stud].mean(0)[:2], bounds[other].mean(0)[:2], atol=.001)
            assert abs(shared)<.001,(stud,other,shared)
            tools=[build({key:parts[key][:2]})[0] for key in (stud,other)]
            gap=fcl.distance(*tools)
            assert 0 < gap < .07,(stud,other,gap)
            threads.append(gap)
        elif f'ez.{bank}.exhaust.mounting.face' in (a,b) and (a.endswith('fire.ring') or b.endswith('fire.ring')):
            # Blender floats in two different coordinate systems. Require the
            # seating planes to meet within 0.0001 mm across the joint.
            ring = a if a.endswith('ring') else b
            assert abs(bounds[ring][1,2]-bounds[f'ez.{bank}.exhaust.mounting.face'][0,2]) < .0001
            assert shared < .03, (a,b,shared)
            rings.append(ring)
        else:
            worst = max(worst,shared)
            assert shared < .01, (a,b,shared)
    assert len(threads) == 15 and len(rings) == 3
    print(bank, '28 solids, 378 pairs. Matched',len(threads),'thread regions',min(threads),max(threads),'and',len(rings),'seals.')
    print('Largest other intersection in cubic mm',worst)
