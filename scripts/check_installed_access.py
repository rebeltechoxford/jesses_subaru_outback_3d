"""Registered assembly clearance screen in mm. This is an inspection, not a repair procedure."""
import gzip
import json
from pathlib import Path

import fcl
import numpy as np

from linked_sweep import build, load, rot
from passages import bore

DIST = Path('dist')
ASSETS = DIST / 'assets'
ENGINE = ('ez36', 'ez36-internals', 'ez36-timing', 'ez36-valves', 'ez36-oil')
CHASSIS = ('structure', 'frames', 'suspension', 'motion', 'brake-control',
           'abs', 'epb', 'upstream', 'front-mount')


def assembly():
    """Mirror the viewer's retired IDs, part replacement and per-file offsets."""
    datum = np.array(json.loads(Path('engine-report.json').read_text())['crankMM'])
    master = np.array(json.loads(Path('abs-index.json').read_text())['master'])
    manifest = json.loads((DIST / 'systems/index.json').read_text())
    retired = {k for entry in manifest.values() for k in entry['retire']}
    removed = {'ref.apron1', 'ref.apron2', 'ref.shield10', 'ref.shield11',
               'ref.shield20', 'ref.shield21'}
    assert gzip.decompress((ASSETS / 'ez36.bin').read_bytes() + (ASSETS / 'ez36-tail.bin').read_bytes()) == (ASSETS / 'ez36.glb').read_bytes()
    parts = {}
    for name in (*CHASSIS, *ENGINE, *manifest):
        folder = ASSETS
        if name in manifest:
            folder = Path('.work') / name
            assert gzip.decompress((DIST / f'systems/{name}.bin').read_bytes()) == (folder / (name+'.glb')).read_bytes()
        offset = np.zeros(3) if name in ENGINE else (master if name == 'brake-control' else np.zeros(3)) - datum
        for k, (v, f, meta) in load(folder, [name], include_mirrors=True).items():
            if k in retired or k in removed or k.startswith('structure.pitch.'):
                continue
            parts.pop(meta.get('replaces'), None)
            assert k not in parts or name == 'motion', k
            parts[k] = (v+offset, f, meta)
    return parts


def closest(body, target):
    result = fcl.DistanceResult()
    distance = fcl.distance(body, target[0], fcl.DistanceRequest(), result)
    key = target[2][np.searchsorted(target[1], result.b2, side='right')]
    return round(float(distance), 5), key


def inspect(parts):
    center = np.array([0, -152, -171])
    origin = np.array([-164, -141, -114])
    cartridge, obstacles, switch, surroundings = {}, {}, {}, {}
    switch_ids = {'ez.centre.oil.pressure.switch', 'ez.centre.pressure.connector', 'ez.centre.pressure.terminal'}
    for k,(v,f,m) in parts.items():
        if m.get('groupID') == 'filter' or m.get('section') == 'cartridge':
            cartridge[k] = (v-center, f)
        elif (v.min(0)<[-100,-65,-65]).all() and (v.max(0)>[-535,-265,-277]).all():
            obstacles[k] = (v,f)
        if k in switch_ids or k.startswith('oil.switch.'):
            switch[k] = (v-origin, f)
        # The terminal is unplugged and the pigtail parked for the switch study.
        elif not k.startswith('p06.e11.') and k != 'ez.centre.pressure.boss' and (v.min(0)<origin+[65,75,75]).all() and (v.max(0)>origin-[140,75,75]).all():
            surroundings[k]=(v,f)
    print(len(parts),len(cartridge),len(switch),len(obstacles),len(surroundings),flush=True)
    manifest=json.loads((DIST/'systems/index.json').read_text())
    # Count both the retained model and the system replacements. The
    # exterior now includes five front mating lands in the 2,800 engine meshes.
    assert sum('chainLand' in meta for _,_,meta in parts.values())==5
    assert len(parts)==3847+2812+sum(m['parts']-len(m['retire']) for m in manifest.values())
    assert len(cartridge)==14 and len(switch)==6
    moving = build(cartridge)[0]
    tool = bore([-300,0,0],[-269,0,0],43,96)-bore([-296,0,0],[-268,0,0],40.25,96)
    mesh = tool.to_mesh64()
    cup = build({'cup':(mesh.vert_properties,mesh.tri_verts)})[0]
    all_fixed = build(obstacles)
    outside = build({k:g for k,g in obstacles.items() if k not in ('ez.centre.heat.exchanger','ez.centre.cooler.connector')})
    nonengine = build({k:g for k,g in obstacles.items() if not k.startswith(('ez.', 'tm.', 'oil.', 'vt.', 'h6.'))})
    rows=[]
    for dx in np.r_[np.arange(241)/16, np.arange(16,141)]:
        transform = fcl.Transform(rot([1,0,0], -2*np.pi*min(dx/1.5,10)),center-[dx,0,0])
        moving.setTransform(transform)
        cup.setTransform(transform)
        rows.append([float(dx), *closest(moving,outside), *closest(cup,all_fixed),
                     *closest(moving,nonengine), *closest(cup,nonengine)])
    for idx in (1,3,5,7):
        print(idx,min(rows[:310],key=lambda row:row[idx]),next((r for r in rows if r[idx]<=0),None),flush=True)
    sender=build(switch)[0]
    static=build(surroundings)
    samples=[]
    for dx in np.r_[np.arange(289)/24*25.4/28, np.arange(12,46)]:
        row=[float(dx)]
        for lift in [0,5]:
            rise = lift*np.clip((dx-15)/15,0,1)
            sender.setTransform(fcl.Transform(rot([1,0,0],-2*np.pi*min(dx*28/25.4,12)),origin+[-dx,0,rise]))
            row.extend(closest(sender,static))
        samples.append(row)
    print('switch',next((r for r in samples if r[1]<=0),None),min(samples,key=lambda r:r[3]))
    assert rows[309][0]==84
    assert min(r[1] for r in rows[:310])>3 and min(r[3] for r in rows[:310])>2.4
    assert min(r[1] for r in samples)>0 and samples[-1][0]==45
    # An extended straight pull is intentionally a negative control. Revisit
    # the boundary if the apron or inner fender geometry changes.
    assert len(samples)==323
    assert next(r[0] for r in rows if r[3]<=0)==106
    assert next(r[0] for r in rows if r[1]<=0)==123
    return rows,samples


if __name__ == '__main__':
    inspect(assembly())
