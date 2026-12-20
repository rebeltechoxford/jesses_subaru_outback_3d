"""Couple steering and suspension with roll about the estimated front-to-rear support line."""
from engine_motion import (ASSETS, ANGLES, Path, json, np, load, build, norm, corner_sweep,
                           current_structure, minima, csv)

ref = json.loads(Path('dist/engine-mounts.json').read_text())
crank, pivot, tail = [np.array(ref[key]) for key in ('crankMM', 'pinMM', 'tailMM')]
axis = (tail - pivot) / norm(tail - pivot)
parts = load(ASSETS, ['ez36','ez36-internals','ez36-timing','ez36-valves','ez36-oil'])
for n,(v,f,m) in load(ASSETS,['front-mount']).items():
    if m['groupID']=='isolator' and n!='fit.centre.bonded.cushion':
        parts[n] = (v-crank, f, m)
body = current_structure(ASSETS)
hydraulic = load(ASSETS,['abs'])
engine = build({k:v[:2] for k,v in parts.items()})
rows = [r for side in ('LH','RH')
        for r in corner_sweep(side,engine,parts,body,hydraulic,crank,pivot,axis)]
assert len({(r['side'],r['z'],r['angle'],r['degrees']) for r in rows}) == 3640
with Path('dist/engine-sweep.csv').open() as stream:
    for r, baseline in zip((r for r in rows if not r['degrees']),csv.DictReader(stream),strict=True):
        assert (r['side'],r['z'],r['angle']) == (baseline['side'],int(baseline['hub_mm']),int(baseline['steering_deg']))
        assert abs(r['mm'] - float(baseline['nearest_mm'])) < .002
        assert abs(r['flex'] - float(baseline['hose_or_lead_mm'])) < .002
out = dict(**minima(rows), pinMM=pivot.tolist(), tailMM=tail.tolist(),
           angles=[dict(degrees=d, **minima([r for r in rows if r['degrees']==d])) for d in ANGLES])
print(minima(rows))
Path('dist/support-sweep.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
with Path('dist/support-sweep.csv').open('w', newline='') as stream:
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerow('side hub_mm steering_deg roll_deg nearest_mm engine_part running_part hose_or_lead_mm spin_lateral_bound_mm contacts'.split())
    for r in rows:
        writer.writerow([r[k] for k in 'side z angle degrees mm source target flex spin'.split()]
                        + ['|'.join(':'.join(pair) for pair in r['contacts'])])
