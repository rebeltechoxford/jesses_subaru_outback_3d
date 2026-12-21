"""Full coupled wheel sweeps with the proposed throttle and local purge and coolant hardware."""
from engine_motion import ASSETS,load,build,current_structure,corner_sweep,minima,Path,json
from check_atf import axes,crank
import hashlib
names=['purge06','throttle06','loop06']
def stamps():
    return {name:hashlib.sha256((Path(ASSETS)/(name+'.glb')).read_bytes()).hexdigest() for name in names}
initial=stamps()
parts=load(ASSETS,['ez36','ez36-internals','ez36-timing','ez36-valves','ez36-oil'])
new=load(ASSETS,['throttle06'])
assert len(parts.keys()&new.keys())==14
parts.update(new)
valve=load(ASSETS,['purge06'])
assert len(valve)==22 and not parts.keys()&valve.keys()
parts.update(valve)
branches=load(ASSETS,['loop06'])
assert len(branches)==8 and len(parts.keys()&branches.keys())==2
parts.update(branches)
body=current_structure(ASSETS)
hydraulic=load(ASSETS,['abs'])
both={}
for label,(origin,axis) in axes.items():
    if label=='support':
        for n,(v,f,m) in load(ASSETS,['front-mount']).items():
            if m['groupID']=='isolator' and n!='fit.centre.bonded.cushion':
                parts[n]=(v-crank,f,m)
    engine=build({k:v[:2] for k,v in parts.items()})
    rows=[r for side in ('LH','RH') for r in corner_sweep(side,engine,parts,body,hydraulic,crank,origin,axis)]
    assert len({(r['side'],r['z'],r['angle'],r['degrees']) for r in rows})==3640
    both[label]=result=minima(rows)
    print(label,result,flush=True)
    assert not result['contactPoses'] and min(result['closest']['mm'],result['flex'],result['spin'])>0
assert initial==stamps()
both.update(initial)
Path('.work/loop06/sweeps.json').write_text(json.dumps(both))
