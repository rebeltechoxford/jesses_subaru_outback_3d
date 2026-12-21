"""Independent ME-101 to ME-104 fit study. Model coordinates in mm, RH up.
No support, bolt, sealant, tool or lip deformation simulation.
"""
import json
from pathlib import Path
import numpy as np
import fcl
from linked_sweep import build
from passages import load, solid
from check_abs import hits

base = Path('dist')
layout = json.loads((base / 'crank-lift.json').read_text())
parts = load(base / 'assets', ['ez36', 'ez36-internals', 'ez36-case', 'ez36-seam'])
lh, rh, shaft = [set(layout[key]) for key in ('lower', 'upper', 'shaft')]
seal = layout['seal']
webs = {k for k in shaft if k.startswith('ezi.crank.web.')}
assert len(lh | rh | shaft | {seal}) == 84 and len(webs) == 12
assert all(parts[k][0][:, 0].min() >= -.0001 for k in lh)
assert all(parts[k][0][:, 0].max() <= .0001 for k in rh)

def shape(k):
    return solid(*parts[k][:2])

def group(keys):
    return build({key: parts[key][:2] for key in sorted(keys)})

def move(g, x):
    g[0].setTransform(fcl.Transform(np.eye(3), np.array([x, 0., 0.])))

def samples(distance):
    return np.arange(distance*4, -1, -1) / 4.

def web_sweep(bank, distance, sign):
    """Relative motion. Compute all web-to-bank surface minima by step."""
    best = float('inf')
    for d in samples(distance):
        move(web, sign*d)
        result = fcl.DistanceResult()
        gap = fcl.distance(web[0], bank[0], fcl.DistanceRequest(), result)
        assert gap > 0 and np.isfinite(gap)
        if gap < best:
            best = gap
            row = dict(gapMM=round(gap, 6), remainingMM=float(d),
                       web=str(web[2][np.searchsorted(web[1], result.b1, side='right')]),
                       target=str(bank[2][np.searchsorted(bank[1], result.b2, side='right')]))
    return row

shells = []
controls = []
for i in range(1, 8):
    j = f'ezi.crank.journal.{i}'
    for side, bank, sign in [('LH', lh, 1), ('RH', rh, -1)]:
        k = f'ezi.main.{i}.{side}'
        assert k in bank and j in shaft and parts[k][2]['station'] == i
        shell, journal = shape(k), shape(j)
        gap = shell.min_gap(journal, 1)
        assert 0 < gap < .1
        # A deliberate radial displacement into each bearing must fail.
        overlap = abs((shell ^ journal.translate([sign*.1, 0, 0])).volume())
        assert overlap > .001, (k, overlap)
        controls.append(round(overlap, 6))
        shells.append(dict(id=k, journal=j, gapMM=round(gap, 6)))
assert {s['id'] for s in shells} == {s['id'] for s in layout['shells']}
lower, upper, crank, web = map(group, (lh, rh, shaft, webs))
errors = {}
# Installation starts with the RH half off the bench and the rear seal absent.
for d in samples(120):
    move(crank, -d)
    hits(crank, lower, errors, d)
assert not errors, errors
left_gap = web_sweep(lower, 120, -1)
print('LH seated', left_gap, flush=True)
# The split plane separates all RH and LH objects. Only the crank crosses it.
for d in samples(240):
    move(upper, -d)
    hits(upper, crank, errors, d)
assert not errors, errors
right_gap = web_sweep(upper, 240, 1)
print('RH closed', right_gap, flush=True)

# Fresh seal approaches the joined housing axially after the case bolt stage.
# Bound candidates by the entire swept envelope. Allow only tangent contacts.
ring = shape(seal)
v = parts[seal][0]
lo, hi = v.min(axis=0), v.max(axis=0) + [0, 44, 0]
near = {k:shape(k) for k in sorted(lh | rh | shaft)
        if np.all(parts[k][0].max(axis=0) >= lo-.001)
        and np.all(parts[k][0].min(axis=0) <= hi+.001)}
first, peak = {}, 0
for d in samples(44):
    shifted = ring.translate([0, d, 0])
    for k, mesh in near.items():
        if parts[k][0][:, 1].max() < lo[1]+d-.001:
            continue
        volume = abs((mesh ^ shifted).volume())
        assert volume < .001, (k, d, volume)
        peak = max(peak, volume)
        if k not in first and mesh.min_gap(shifted, .01) < .001:
            first[k] = float(d)
for k in ['seam.LH.rear.main.housing','seam.RH.rear.main.housing','ez.centre.crank.outlet']:
    assert k in first, first
bad = abs((ring.translate([.5, 0, 0]) ^ shape('seam.LH.rear.main.housing')).volume())
assert bad > .001
print('Joined seal', first, peak, bad, flush=True)
report = dict(scope='Stripped model at 0 degrees. Independent fit studies only. Support and fastening assumed.',
              stepMM=.25, stages={
                  'shaft':dict(endMM=120,samples=481,web=left_gap,surfaceHits=0),
                  'case':dict(endMM=240,samples=961,web=right_gap,surfaceHits=0),
                  'seal':dict(endMM=44,samples=177,firstContactRemainingMM=first,
                              peakPairOverlapMM3=round(peak,8),candidates=sorted(near))},
              shells=shells, controls=dict(offsetJournalMM=.1,overlapMM3=controls,
                                          offsetSealMM=.5,sealOverlapMM3=round(bad,6)))
(base/'crank-assembly.json').write_text(json.dumps(report, indent=2)+'\n', newline='\n')
