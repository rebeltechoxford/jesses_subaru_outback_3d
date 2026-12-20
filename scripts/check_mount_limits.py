"""Find sampled rigid roll contact onsets, in the installed vehicle frame (mm).

Uses the same mesh groups as engine_mounts.py. The pin is transverse. The
alternate axis runs *from* its midpoint to the provisional rear mount center.
The study does not predict the actual axis of a loaded compliant installation.
"""
import json
from math import radians
from pathlib import Path

import fcl
import numpy as np
import trimesh

from passages import solid

from linked_sweep import build, load, rot
from check_abs import hits

ASSETS = 'dist/assets'
reference = json.loads(Path('dist/engine-mounts.json').read_text())
crank, pin, tail = (np.array(reference[k], dtype=float) for k in ('crankMM', 'pinMM', 'tailMM'))
engine = load(ASSETS, ['ez36', 'ez36-internals', 'ez36-timing', 'ez36-valves', 'ez36-oil'])
mount = load(ASSETS, ['front-mount'])
structure = load(ASSETS)
hydraulic = load(ASSETS, ['abs'])
header = load(ASSETS, ['upstream'])

def group(data, test=lambda k, m: True, offset=0):
    return {k: (v + offset, f) for k, (v, f, m) in data.items() if test(k, m)}


arm = group(mount, lambda k, m: m['groupID']=='isolator' and k!='fit.centre.bonded.cushion')
bracket = group(mount, lambda k, m: m['groupID']=='bracket')
body = group(structure, lambda k, m: not k.startswith('structure.pitch.'))
rails = group(structure, lambda k, m: not k.startswith(('structure.pitch.', 'running.'))
              and m.get('layer')!='wheel')
lines = group(hydraulic, lambda k, m: m['role']=='fixed')
power = group(engine, offset=crank)
pipes = group(header)
moving = {**power, **arm, **pipes}
fixed = {**body, **lines, **bracket}
# No double counting of the ears within the bracket or the RR line in ABS.
groups = [(build(arm), build({**bracket, **body, **lines})),
          (build(power), build({**bracket, **rails, **lines})),
          (build(pipes), build(bracket))]


def inspect(name, origin, axis, sign):
    axis = axis/np.linalg.norm(axis)

    def transform(angle):
        r = rot(axis, radians(angle))
        return fcl.Transform(r, origin-r@origin)

    def collisions(angle):
        pose = transform(angle)
        found = {}
        for a, b in groups:
            a[0].setTransform(pose)
            hits(a, b, found, None)
        return set(found)

    assert not collisions(0)
    poses = [collisions(sign*i/10) for i in range(31)]
    # Keep the old complete degree sweep as an independent cross-check.
    for row in reference['motion' if name=='crank' else 'alternate']:
        degree = row['degrees']*sign
        if degree>=0:
            expected = {tuple(pair) for obj in row.values() if isinstance(obj,dict)
                        for pair in obj['contacts']}
            assert poses[10*degree]==expected, (name, sign, degree, poses[10*degree], expected)
    onset = next(i for i, pairs in enumerate(poses) if pairs)
    lo, hi = (onset-1)*1000, onset*1000
    while hi-lo>1:
        mid = (lo+hi)//2
        if collisions(sign*mid/10000):
            hi = mid
        else:
            lo = mid
    clear, first = sign*lo/10000, sign*hi/10000
    assert not collisions(clear)
    involved = sorted(collisions(first))
    a, b = involved[0]
    component = build({a:moving[a]})[0]
    neighbor = build({b:fixed[b]})[0]

    def gap(angle):
        component.setTransform(transform(angle))
        query = fcl.DistanceResult()
        d = fcl.distance(component, neighbor, fcl.DistanceRequest(enable_nearest_points=True), query)
        return max(0.,d), np.mean(query.nearest_points, axis=0) if d>0 else None

    gap_clear, point = gap(clear)
    assert point is not None and gap(first)[0]==0
    samples = [[sign*i/10,round(gap(sign*i/10)[0],5)] for i in range(31)]
    for (_,d),pairs in zip(samples, poses):
        assert (d==0)==((a,b) in pairs)
    # Boolean volumes are meaningful only for closed oriented solids.
    # The bridge and longeron consist of separate open sheet surfaces.
    extreme = []
    r = rot(axis, radians(sign*3))
    for source, target in sorted(poses[-1]):
        v, f = moving[source]
        w, g = fixed[target]
        t = trimesh.Trimesh(w,g,process=False)
        t.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
        volume = None
        if t.is_volume:
            x = solid((v-origin)@r.T+origin,f)
            y = solid(w,g)
            volume = round(float((x^y).volume()),6)
            assert volume>0
        else:
            assert not t.is_watertight and target.startswith('structure.ub.')
        extreme.append(dict(moving=source, fixed=target, sharedMM3=volume))

    angular = dict(pivot=name, origin=origin.tolist(), axis=axis.tolist(), degrees=first,
                   clearDegrees=clear, moving=a, fixed=b, point=point.round(4).tolist(),
                   samples=samples, pinTravelMM=round(float(np.linalg.norm(
                       (rot(axis,radians(first))-np.eye(3))@(pin-origin))),5),
                   onsetPairs=involved, allPairs=sorted(set.union(*poses)), extremePairs=extreme)
    print(name, first, a, b, point, 'neutral gap',samples[0][1],
          'pin travel',angular['pinTravelMM'], 'pairs',len(angular['allPairs']), flush=True)
    return angular


cases = [inspect(name, origin, axis, sign)
         for name,origin,axis in [('crank',crank,np.array([0.,1.,0.])), ('pin',pin,tail-pin)]
         for sign in (-1,1)]
Path('dist/mount-limits.json').write_text(json.dumps(dict(cases=cases),indent=2)+'\n',newline='\n')
