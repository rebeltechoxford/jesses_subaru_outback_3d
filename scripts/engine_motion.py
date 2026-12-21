"""Cross the linked front sweep with hypothetical engine movement.

Use the previous checked engine-report.json datum, GLBs and linked-report.json.
Positive engine angles use the right-hand rule about +Y (aft). Each engine state
holds the body fixed and has one fixed-geometry result shared across all corners.
Distances use triangle surfaces in mm. No load, stiffness or tolerance model.
"""
from installed_structure import current_structure
import csv
import json
from math import radians
from pathlib import Path

import fcl
import numpy as np

from abs_routes import master, matrix, report, spans, tube
from check_abs import hits
from linked_sweep import V, Y, at, build, groups, load, norm, rot

ASSETS = 'dist/assets'
CLAMP = 'ez.RH.loom.clamp.1'
PIPE = 'abs.RR.brake.pipe'
ANGLES = range(-3, 4)


def nearest(a, b):
    """Return a zero gap with every colliding pair if a surface is touched."""
    result = fcl.DistanceResult()
    gap = fcl.distance(a[0], b[0], fcl.DistanceRequest(enable_nearest_points=True), result)
    if gap <= 0:
        pairs = {}
        hits(a, b, pairs, None)
        assert pairs
        first, second = min(pairs)
        return dict(mm=0, engine=first, fixed=second, localMM=None, contacts=sorted(pairs))

    def part(mesh, index):
        return mesh[2][np.searchsorted(mesh[1], index, side='right')]

    points = np.asarray(result.nearest_points)
    assert abs(norm(points[0] - points[1]) - gap) < 1e-4
    return dict(mm=round(gap, 4), engine=part(a, result.b1), fixed=part(b, result.b2),
                localMM=points.round(4).tolist(), contacts=[])


def fixed_sweep(engine, parts, body, hydraulic, crank):
    # Work in crank-relative coordinates. All running front components including
    # their fixed ends are covered in corner_sweep. The rear axle is remote.
    structure = build({n: (v-crank, f) for n, (v, f, m) in body.items()
                       if not n.startswith('running.') and m.get('layer') != 'wheel'})
    pipes = build({n: (v-crank, f) for n, (v, f, m) in hydraulic.items() if m['role'] == 'fixed'})
    controls = build({n: (v+master-crank, f) for n, (v, f, _) in load(ASSETS, ['brake-control']).items()})
    clamp = build({CLAMP: parts[CLAMP][:2]})
    vertices, faces, meta = hydraulic[PIPE]
    assert meta['role'] == 'fixed'
    line = build({PIPE: (vertices-crank, faces)})
    states = []
    for angle in ANGLES:
        rotation = rot(Y, radians(angle))

        def check(offset):
            transform = fcl.Transform(rotation, offset)
            engine[0].setTransform(transform)
            clamp[0].setTransform(transform)
            return dict(structure=nearest(engine, structure), abs=nearest(engine, pipes),
                        clamp=nearest(clamp, line))

        row = dict(degrees=angle, **check(np.zeros(3)))
        row['controls'] = nearest(engine, controls)
        # A 2 mm displacement toward this closest point is a separate stress
        # test of the clamp only. Axis samples can miss a diagonal contact.
        entry = row['clamp']
        if entry['contacts']:
            row['towardPipe'] = None
        else:
            delta = np.diff(entry['localMM'], axis=0)[0]
            toward = (2*delta/norm(delta)).round(8)
            clamp[0].setTransform(fcl.Transform(rotation, toward))
            row['towardPipe'] = dict(translationMM=toward.tolist(), clamp=nearest(clamp, line))
        # Six separate translations in vehicle coordinates. Never add these
        # axis samples together, and do not treat them as a motion envelope.
        row['shifts'] = [dict(translationMM=t.tolist(), **check(t))
                         for t in np.vstack((-2*np.eye(3), 2*np.eye(3)))]
        states.append(row)
        print(angle, 'fixed gaps', [row[k]['mm'] for k in ('structure', 'abs', 'controls', 'clamp')],
              'minimum shifted pipe gap', min(r['abs']['mm'] for r in row['shifts']), flush=True)
    return states


def corner_sweep(side, engine, parts, body, hydraulic, crank, pivot=None, axis=Y, pose_meshes=None):
    sign = 1 if side == 'LH' else -1
    corner = groups(body, 'front', side)
    del corner['structure']
    for n, (v, f, m) in hydraulic.items():
        if m.get('channel') == 'F'+side[0] and m['role'] not in ('fixed', 'flex'):
            corner[m['role']][n] = (v, f)
    meshes = {k: build(group) for k, group in corner.items()}
    # Circumscribed cylinder swept by a wheel about the moving hub axis,
    # projected onto the lateral axis as in upstream_sweep.run.
    center = V(sign*775, 0, 350.9)
    wheel = np.concatenate([v for n, (v, _, m) in body.items()
                            if '.front.'+side+'.' in n and
                            (m.get('layer') == 'wheel' or m.get('part') == 'sensor')]) - center
    radius = norm(wheel[:, 1:], axis=1).max()
    assert radius > 320
    lo, hi = wheel[:, 0].min(), wheel[:, 0].max()
    cloud = np.concatenate([v for v, _, _ in parts.values()])
    transforms = {}
    for degree in ANGLES:
        rotation = rot(axis, radians(degree))
        offset = crank if pivot is None else pivot + rotation @ (crank-pivot)
        edge = (sign * (cloud @ rotation[0] + offset[0])).max()
        transforms[degree] = fcl.Transform(rotation, offset), edge

    # Optional already-posed vehicle meshes allow a fixed pipe, flexible
    # hose and bolted gearbox elbow to share each wheel sample.
    if pose_meshes is not None:
        transforms = {deg: (fcl.Transform(), max((sign*v[:,0]).max() for v,f in pose_meshes[deg].values()))
                      for deg in ANGLES}
        posed = {deg:build(mesh) for deg,mesh in pose_meshes.items()}
    rows = []
    for sample in report[side]['front']['samples']:
        M = matrix(sample)
        h = M['hub']
        M.update(tire=h, barrel=h)
        for k, mesh in meshes.items():
            r, t = M[k][:3, :3], M[k][:3, 3]
            if k == 'spring':
                # The spring compresses, so this transform is not rigid.
                meshes[k] = build({n: (v@r.T+t, f) for n, (v, f) in corner[k].items()})
            else:
                mesh[0].setTransform(fcl.Transform(r.copy(), t.copy()))
        flex = build({n: tube(p, r) for n, (r, p) in spans('front', side, M).items()})
        rim = sign*at(h, center)[0] + min(lo*sign*h[0, 0], hi*sign*h[0, 0]) - radius*norm(h[0, 1:3])
        for degree, (transform, edge) in transforms.items():
            if pose_meshes is not None:engine=posed[degree]
            engine[0].setTransform(transform)
            # Both meshes in vehicle coordinates, so localMM is now vehicle XYZ.
            rigid = [nearest(engine, mesh) for mesh in meshes.values()]
            best = min(rigid, key=lambda r: r['mm'])
            span = nearest(engine, flex)
            pairs = [pair for row in rigid+[span] for pair in row['contacts']]
            rows.append(dict(side=side, z=sample['z'], angle=sample['tick']*18, degrees=degree,
                             mm=best['mm'], source=best['engine'], target=best['fixed'],
                             points=best['localMM'], flex=span['mm'], spin=round(rim-edge, 3),
                             contacts=pairs))
        if len(rows) % (65*len(ANGLES)) == 0:
            print(side, len(rows), flush=True)
    assert len(rows) == 260*len(ANGLES)
    return rows


def minima(rows):
    return dict(poses=len(rows), closest=min(rows, key=lambda r: r['mm']),
                flex=min(r['flex'] for r in rows), spin=min(r['spin'] for r in rows),
                contactPoses=sum(bool(r['contacts']) for r in rows))


def run():
    baseline = json.loads(Path('engine-report.json').read_text())
    crank = np.array(baseline['crankMM'], float)
    parts = load(ASSETS, ['ez36','ez36-internals','ez36-timing','ez36-valves','ez36-oil'])
    body = current_structure(ASSETS)
    hydraulic = load(ASSETS, ['abs'])
    engine = build({k: v[:2] for k, v in parts.items()})
    states = fixed_sweep(engine, parts, body, hydraulic, crank)
    rows = [r for side in ('LH', 'RH')
            for r in corner_sweep(side, engine, parts, body, hydraulic, crank)]
    assert len(set((r['side'], r['z'], r['angle'], r['degrees']) for r in rows)) == 3640
    for state in states:
        selected = [r for r in rows if r['degrees'] == state['degrees']]
        state.update(minima(selected))
        if state['degrees'] == 0:
            # Cross-check every no-roll pose against the independent installed sweep.
            with Path('dist/engine-sweep.csv').open() as stream:
                for r, ref in zip(selected, csv.DictReader(stream), strict=True):
                    assert (r['side'], r['z'], r['angle']) == (
                        ref['side'], int(ref['hub_mm']), int(ref['steering_deg']))
                    for key, col in [('mm', 'nearest_mm'), ('flex', 'hose_or_lead_mm'),
                                     ('spin', 'spin_lateral_bound_mm')]:
                        assert abs(r[key] - float(ref[col])) < .002, (r, ref)
    summary = dict(crankMM=crank.tolist(), **minima(rows), rolls=states)
    print(minima(rows))
    with Path('dist/engine-motion.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow('side hub_mm steering_deg roll_deg nearest_mm engine_part running_part hose_or_lead_mm spin_lateral_bound_mm x1 y1 z1 x2 y2 z2 contacts'.split())
        for r in rows:
            writer.writerow([r[k] for k in 'side z angle degrees mm source target flex spin'.split()]
                            + (sum(r['points'], []) if r['points'] else ['']*6)
                            + ['|'.join(':'.join(pair) for pair in r['contacts'])])
    Path('dist/engine-motion.json').write_text(json.dumps(summary, indent=2)+'\n', newline='\n')


if __name__ == '__main__':
    run()
