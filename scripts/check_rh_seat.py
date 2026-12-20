"""Check the packaged RH stack in a single crank-local frame, millimeters."""
from itertools import combinations
from check_installed_access import assembly
from passages import solid
import numpy as np

# Import from the installed export so the test includes the same offsets as
# the anatomy viewer. Runners and heat shielding are in the exhaust sweep.
parts = assembly()
components = (
    'h6.RH.head.flange', 'h6.RH.manifold.gasket',
    'h6.RH.port.1.', 'h6.RH.port.2.', 'h6.RH.port.3.',
    'ez.RH.cylinder.head', 'ez.RH.exhaust.mounting.face',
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
    # Only the threaded nut / stud pairs and their integral collars are
    # intentionally concentric. Verify the matching IDs and axes, too.
    stud, nut = (a,b) if '.stud.' in a else (b,a)
    if '.stud.' in stud and nut.removesuffix('.flange') == stud.replace('.stud.', '.nut.'):
        assert np.allclose(bounds[stud].mean(0)[:2], bounds[nut].mean(0)[:2], atol=.001)
        assert 8 < shared < 19
        threads.append((stud,nut))
    elif 'ez.RH.exhaust.mounting.face' in (a,b) and (a.endswith('fire.ring') or b.endswith('fire.ring')):
        # Blender floats in two different coordinate systems. Require the
        # seating planes to meet within 0.0001 mm across the joint.
        ring = a if a.endswith('ring') else b
        assert abs(bounds[ring][1,2]-bounds['ez.RH.exhaust.mounting.face'][0,2]) < .0001
        assert shared < .03, (a,b,shared)
        rings.append(ring)
    else:
        worst = max(worst,shared)
        assert shared < .01, (a,b,shared)
assert len(threads) == 10 and len(rings) == 3
print('28 solids, 378 pairs. Matched',len(threads),'thread regions and',len(rings),'seals.')
print('Largest other intersection in cubic mm',worst)
