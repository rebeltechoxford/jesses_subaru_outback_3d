"""Phase 06 crank sweep. Run from the project root:
  blender -b --factory-startup --python scripts/check_crank.py

Reads the exported GLBs (not the generator), drives every rigid body from
crank-reference.json, and writes dist/crank-sweep.csv, dist/crank-report.json
and dist/crank-reference.csv. Fails loudly on kinematic errors. Contacts are
recorded, never suppressed. Clearances are vertex-to-surface distances, so
they are upper bounds on the true minimum.
"""
import bpy, json, math, csv
from pathlib import Path
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path.cwd()
assert (ROOT / 'crank-reference.json').exists(), 'run from the project root'
REF = json.loads((ROOT / 'crank-reference.json').read_text(encoding='utf-8'))
val = {k: v['value'] for k, v in REF['values'].items()}
r, L, pitch, deck, RB = val['throwMM'], val['rodLengthMM'], val['pinPitchMM'], val['deckMM'], val['boreMM'] / 2
cyls = {c['n']: c for c in REF['cylinders']}
pinY = {n: -2.5 * pitch + (n - 1) * pitch for n in cyls}
mainY = [(j - 4) * pitch for j in range(1, 8)]

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    out = {}
    for o in set(bpy.data.objects) - before:
        if o.type == 'MESH' and o.get('occurrence'):
            assert o['occurrence'] not in out
            out[o['occurrence']] = o
    return out


internal = load(ROOT / 'dist/assets/ez36-internals.glb')
exterior = load(ROOT / 'dist/assets/ez36.glb')
assert len(internal) == 179, len(internal)
assert len(exterior) == 1234, len(exterior)


def mm(o):
    """World vertices in mm and triangle indices at the imported pose."""
    o.data.calc_loop_triangles()
    vs = np.array([o.matrix_world @ v.co for v in o.data.vertices]) * 1000
    tris = [tuple(t.vertices) for t in o.data.loop_triangles]
    return vs, tris


def rot(deg): return Matrix.Rotation(math.radians(deg), 4, 'Y')


def state(n, theta):
    c = cyls[n]
    b = 1 if c['bank'] == 'LH' else -1
    phi = math.radians(c['phaseDeg'] - theta)
    P = V((r * math.cos(phi), pinY[n], r * math.sin(phi)))
    s = b * P.x + math.sqrt(L * L - P.z * P.z)
    W = V((b * s, pinY[n], 0))
    d = W - P
    return P, W, math.degrees(math.atan2(-d.z, d.x)), b, s


def body_matrix(body, theta):
    if body == 'crank': return rot(theta)
    kind, _, n = body.partition('.')
    if kind == 'mains': return None
    P, W, psi, b, s = state(int(n), theta)
    if kind == 'rod': return Matrix.Translation(P) @ rot(psi)
    return Matrix.Translation(W) @ rot(0 if b > 0 else 180)


# Local geometry for each internal object relative to its rigid body frame.
objs = []
for occ, o in internal.items():
    vs, tris = mm(o)
    B0 = body_matrix(o['body'], 0)
    local = vs
    if B0 is not None:
        Bm = np.array(B0)
        # The exported pose must equal the kinematic pose at cycle 0.
        om = np.array(o.matrix_world)
        om[:3, 3] *= 1000
        assert np.allclose(om, Bm, atol=1e-3), (occ, om, Bm)
        inv = np.linalg.inv(Bm)
        local = (np.c_[vs, np.ones(len(vs))] @ inv.T)[:, :3]
    objs.append(dict(occ=occ, body=o['body'], local=local, tris=tris, cyl=o.get('cylinder')))
bodies = sorted({x['body'] for x in objs})


def world(x, theta):
    B = body_matrix(x['body'], theta)
    if B is None: return x['local']
    return (np.c_[x['local'], np.ones(len(x['local']))] @ np.array(B).T)[:, :3]


def grouped(occ_prefix, vs_by):
    return np.vstack([vs_by[x['occ']] for x in objs if x['occ'].startswith(occ_prefix)])


# ---- Phase 05 references from the exported exterior
def centre(occ):
    vs = mm(exterior[occ])[0]
    return (vs.min(0) + vs.max(0)) / 2
liners = {}
for bank, ns in [('RH', [1, 3, 5]), ('LH', [2, 4, 6])]:
    for j, n in enumerate(ns, 1):
        vs = mm(exterior['ez.%s.cylinder.liner.%d' % (bank, j)])[0]
        lo, hi = vs.min(0), vs.max(0)
        c = (lo + hi) / 2
        liners[n] = dict(y=float(c[1]), z=float(c[2]), boreMM=float(np.linalg.norm(vs[:,1:]-c[1:],axis=1).min()*2*math.cos(math.pi/192)),
                         innerX=float(min(abs(lo[0]), abs(hi[0]))), outerX=float(max(abs(lo[0]), abs(hi[0]))))
        assert abs(liners[n]['y'] - pinY[n]) < 0.01, (n, liners[n])
hub, seal = centre('ez.centre.crank.hub'), centre('ez.centre.rear.crank.seal')
axis = dict(pulleyHub=[round(float(v), 4) for v in hub], rearSeal=[round(float(v), 4) for v in seal],
            offAxisMM=round(float(max(np.hypot(hub[0], hub[2]), np.hypot(seal[0], seal[2]))), 4))

# ---- Kinematic sweep over the full 720 degree cycle at 1 degree
rows, worst = [], dict(rodLength=0, wristToEye=0, axisDrift=0)
deckMin, stepMax = 1e9, 0
def feature_points(theta):
    vs = {x['occ']: world(x, theta) for x in objs if x['body'] != 'crank' and x['body'] != 'mains'}
    return vs
prev = None
for theta in range(0, 721):
    vs = feature_points(theta)
    pts = {}
    for n in cyls:
        big = np.vstack([vs['ezi.cyl.%d.rod.bearing.rod' % n], vs['ezi.cyl.%d.rod.bearing.cap' % n]]).mean(0)
        eye = vs['ezi.cyl.%d.rod.bush' % n].mean(0)
        pin = vs['ezi.cyl.%d.pin' % n].mean(0)
        crown = np.vstack([vs['ezi.cyl.%d.piston.crown' % n], vs['ezi.cyl.%d.piston' % n]])
        P, W, psi, b, s = state(n, theta)
        rodErr = abs(np.linalg.norm(eye - big) - L)
        eyeErr = np.linalg.norm(eye - pin)
        drift = math.hypot(pin[1] - pinY[n], pin[2])
        clearance = deck - (b * crown[:, 0]).max()
        worst['rodLength'] = max(worst['rodLength'], rodErr)
        worst['wristToEye'] = max(worst['wristToEye'], eyeErr)
        worst['axisDrift'] = max(worst['axisDrift'], drift)
        deckMin = min(deckMin, clearance)
        assert np.linalg.norm(big - np.array(P)) < 1e-3, (n, theta)
        pts[n] = pin
        travel = (r + L) - s
        rows.append([theta, n, cyls[n]['bank'], round(travel, 4), *[round(float(v), 4) for v in pin], *[round(v, 4) for v in P],
                     round(math.degrees(math.atan2(-P.z, b * (W.x - P.x))), 4), f'{rodErr:.2e}', f'{drift:.2e}', round(float(clearance), 4)])
    if prev is not None:
        stepMax = max(stepMax, max(np.linalg.norm(pts[n] - prev[n]) for n in cyls))
    if theta == 0: first = pts
    if theta in (360, 720):
        assert all(np.linalg.norm(pts[n] - first[n]) < 1e-6 for n in cyls), 'wraparound'
    prev = pts
assert worst['rodLength'] < 1e-3 and worst['wristToEye'] < 1e-3 and worst['axisDrift'] < 1e-3, worst
assert abs(deckMin - val['deckClearanceMM']) < 0.05, deckMin
assert stepMax < r * math.radians(1) * 1.6, stepMax

# Dead centres from the sweep itself
dead = {}
for n in cyls:
    t = [row for row in rows if row[1] == n and row[0] < 360]
    tdc, bdc = min(t, key=lambda x: x[3]), max(t, key=lambda x: x[3])
    dead[n] = dict(tdcDeg=tdc[0], bdcDeg=bdc[0], strokeMM=round(bdc[3] - tdc[3], 4))
    assert abs(dead[n]['strokeMM'] - val['strokeMM']) < 1e-3
# Firing TDC every 120 degrees in the given order must coincide with a mechanical TDC.
order = val['firingOrder']
for k, n in enumerate(order):
    assert (k * 120) % 360 == dead[n]['tdcDeg'], (n, k, dead[n])
fires = {n: k * 120 for k, n in enumerate(order)}
pairs = sorted({tuple(sorted(n for n in cyls if dead[n]['tdcDeg'] == dead[m]['tdcDeg'])) for m in cyls})
assert pairs == [(1, 2), (3, 4), (5, 6)], pairs

# ---- Interference sweep: every pair of rigid bodies at 2 degree steps
def tree(vs, tris): return BVHTree.FromPolygons([tuple(v) for v in vs], tris)
fixed = {x['occ']: (x['local'], tree(x['local'], x['tris'])) for x in objs if x['body'] == 'mains'}
contacts, clear = {}, {}
def keypair(a, b):
    a, b = sorted([a, b])
    return a + ' | ' + b
liner_need = {n: 0.0 for n in cyls}
by_body = {}
for x in objs: by_body.setdefault(x['body'], []).append(x)


def pose(theta, only=None):
    W, T, box = {}, {}, {}
    for x in objs:
        if only and x['body'] not in only: continue
        vs = W[x['occ']] = world(x, theta)
        T[x['occ']] = fixed[x['occ']][1] if x['occ'] in fixed else tree(vs, x['tris'])
        box[x['occ']] = (vs.min(0), vs.max(0))
    return W, T, box


def check_pair(a, b, theta, W, T, box, stride=3):
    near = 1e9
    for xa in by_body[a]:
        la, ha = box[xa['occ']]
        for xb in by_body[b]:
            lb, hb = box[xb['occ']]
            if np.any(la > hb + 12) or np.any(lb > ha + 12): continue
            if np.all(la <= hb) and np.all(lb <= ha) and T[xa['occ']].overlap(T[xb['occ']]):
                contacts.setdefault(keypair(xa['occ'], xb['occ']), []).append(theta)
            small, big = (xa, xb) if len(W[xa['occ']]) < len(W[xb['occ']]) else (xb, xa)
            for v in W[small['occ']][::stride]:
                hit = T[big['occ']].find_nearest(V(v), 12)
                if hit[0] is not None: near = min(near, hit[3])
    if near < 1e9:
        k = keypair(a, b)
        if near < clear.get(k, (1e9,))[0]: clear[k] = (round(near, 3), theta)


for theta in range(0, 360, 2):
    W, T, box = pose(theta)
    for i, a in enumerate(bodies):
        for b in bodies[i + 1:]:
            check_pair(a, b, theta, W, T, box)
    # Liner wall exclusion: moving parts within a 46-52 mm ring around each bore axis.
    for n, c in cyls.items():
        bdir = 1 if c['bank'] == 'LH' else -1
        for x in objs:
            if x['body'] in ('mains', 'piston.%d' % n): continue
            vs = W[x['occ']]
            rad = np.hypot(vs[:, 1] - pinY[n], vs[:, 2])
            m = (rad >= RB) & (rad <= RB + 6) & (bdir * vs[:, 0] > 0)
            if m.any(): liner_need[n] = max(liner_need[n], float((bdir * vs[m, 0]).max()))

# ---- Refine every pair closer than 3 mm at 0.25 degrees with every vertex.
coarse = {k: v for k, v in clear.items() if v[0] < 3 and not k.startswith('crank | mains')}
refined = {}
for k, (mm0, t0) in coarse.items():
    a, b = k.split(' | ')
    for t in np.arange(t0 - 2, t0 + 2.001, .25):
        W, T, box = pose(float(t), only={a, b})
        check_pair(a, b, float(t) % 360, W, T, box, stride=1)
    refined[k] = dict(coarseMM=mm0, refinedMM=clear[k][0], atDeg=round(float(clear[k][1]), 2))

# ---- Phase 05 conflicts, recorded and kept
def body_tree(body, theta=0):
    out = []
    for x in objs:
        if x['body'] == body: out.append(tree(world(x, theta), x['tris']))
    return out
case_hits = {}
for occ in ['ez.LH.crankcase', 'ez.RH.crankcase', 'ez.LH.journal.insert', 'ez.RH.journal.insert'] + ['ez.%s.cylinder.liner.%d' % (s, j) for s in ('LH', 'RH') for j in (1, 2, 3)]:
    t = tree(*mm(exterior[occ]))
    hits = sorted(b for b in bodies if any(t.overlap(tb) for tb in body_tree(b)))
    case_hits[occ] = hits

report = dict(
    reference='crank-reference.json',
    meshes=len(internal), bodies=bodies,
    crankAxis=axis,
    kinematics=dict(samples=len(rows), cycleDeg=[0, 720], maxRodLengthErrorMM=float(worst['rodLength']),
                    maxWristToEyeMM=float(worst['wristToEye']), maxBoreAxisDriftMM=float(worst['axisDrift']),
                    minDeckClearanceMM=round(float(deckMin), 4), maxStepPerDegreeMM=round(float(stepMax), 4),
                    wraparound='360 and 720 equal 0', firingTDCDeg=fires, sharedTDCPairs=pairs),
    deadCentres=dead,
    interference=dict(stepDeg=2, frames=180, pairsWithContact=len(contacts), refinedQuarterDegree=refined,
                      method='BVH triangle overlap between rigid bodies; clearance is vertex-to-surface (upper bound). Near each coarse minimum below 3 mm, every vertex was sampled at 0.25 degree steps over a four-degree window, excluding crank to mains.',
                      history=['documentation/phase06-evidence/sweep-1-full-skirt.json: 54 contact pairs (bolt heads in own pin, full skirts hit opposed pins)',
                               'documentation/phase06-evidence/sweep-2-long-pin.json: 18 pairs (74 mm pin and bosses hit the next web)'],
                      contacts={k: v[:5] + (['…%d frames' % len(v)] if len(v) > 5 else []) for k, v in sorted(contacts.items())},
                      minClearanceMM={k: dict(mm=v[0], atDeg=v[1]) for k, v in sorted(clear.items(), key=lambda kv: kv[1][0])}),
    linerWall=dict(note='Moving parts (not the own piston) found 46-52 mm from each bore axis. A plain liner must end farther from the crank than this, or be notched.',
                   needsBottomAtLeastMM={n: round(v, 2) for n, v in liner_need.items()},
                   linerBottomMM={n: round(liners[n]['innerX'], 2) for n in cyls}),
    installed=dict(linerAxes={n: dict(y=round(liners[n]['y'], 4), z=round(liners[n]['z'], 4), revisedY=round(pinY[n], 4),
                                     deltaMM=round(pinY[n] - liners[n]['y'], 4), boreMM=round(liners[n]['boreMM'], 3)) for n in cyls},
                 overlapsAtZero=case_hits,
                 note='Installed hollow case. Full revolution against the installed exterior is checked in case-fit.json.'),
)
(ROOT / 'dist/crank-report.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
with open(ROOT / 'dist/crank-sweep.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['cycle_deg', 'cylinder', 'bank', 'piston_travel_from_tdc_mm', 'wrist_x', 'wrist_y', 'wrist_z', 'pin_x', 'pin_y', 'pin_z',
                'rod_angle_from_bore_deg', 'rod_length_error_mm', 'bore_axis_drift_mm', 'deck_clearance_mm'])
    w.writerows(rows)
units = dict(linerStartMM='mm',strokeMM='mm', throwMM='mm', boreMM='mm', deckMM='mm', mainJournalDiaMM='mm', crankpinDiaMM='mm', pistonPinDiaMM='mm',
             mainShellMM='mm', rodShellMM='mm', pinPitchMM='mm', rodLengthMM='mm', deckClearanceMM='mm', compressionHeightMM='mm',
             pistonPinOffsetMM='mm', mainWidthMM='mm', pinWidthMM='mm', counterweightRadiusMM='mm')
affects = dict(linerStartMM='case06.*.liner.*',strokeMM='ezi.crank.pin.*, all pistons', throwMM='ezi.crank.pin.*', boreMM='ezi.cyl.*.ring.*',
               deckMM='ezi.cyl.*.piston.crown', mainJournalDiaMM='ezi.crank.journal.*', crankpinDiaMM='ezi.crank.pin.*',
               pistonPinDiaMM='ezi.cyl.*.pin, ezi.cyl.*.rod.bush', mainShellMM='ezi.main.*', rodShellMM='ezi.cyl.*.rod.bearing.*',
               mainCount='ezi.crank.journal.*, ezi.main.*', firingOrder='ezi.crank.pin.* phase', pinPitchMM='all station Y positions',
               rodLengthMM='ezi.cyl.*.rod*', compressionHeightMM='ezi.cyl.*.piston*', rotation='cycle angle sign', caseSplit='ezi.main.*.LH/RH',
               thrust='ezi.main.7.LH / RH', mainWidthMM='ezi.crank.journal.*', pinWidthMM='ezi.crank.pin.*', counterweightRadiusMM='ezi.crank.web.*')
with open(ROOT / 'dist/crank-reference.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['item', 'value', 'units', 'confidence', 'source', 'meshes'])
    for k, v in REF['values'].items():
        value = '-'.join(map(str, v['value'])) if isinstance(v['value'], list) else v['value']
        w.writerow([k, value, units.get(k, ''), v['confidence'], v['source'], affects.get(k, '')])
    for c in REF['cylinders']:
        w.writerow(['cylinder %d' % c['n'], '%s bank, pin %g mm aft, phase %d deg' % (c['bank'], pinY[c['n']], c['phaseDeg']), 'mm, deg', 'E',
                    'Phase 05 liner at %g mm. Revised from ME-03430 and 104-H6 photographs.' % c['phase05Y'], 'ezi.cyl.%d.*, ezi.crank.pin.%d' % (c['n'], c['n'])])
print('PASS crank kinematics', len(rows), 'samples; contacts', len(contacts), '; firing', fires)
print(json.dumps(report['interference']['minClearanceMM'], indent=0)[:1500])
print('liner', report['linerWall'])
print('phase05', json.dumps(case_hits)[:1500])
