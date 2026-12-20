"""Front joint seating and interference in the installed GLBs. Units are mm."""
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import trimesh

from engine_motion import ASSETS, build, load, nearest
from passages import solid

joint = load(ASSETS, ['front-mount'])
origin = np.array(json.loads(Path('engine-report.json').read_text())['crankMM'])
for n,(v,f,m) in load(ASSETS,['ez36']).items():
    if n.startswith('ez.centre.front.mount'):
        joint[n] = (v+origin,f,m)
assert len(joint)==33
items = {n:build({n:(v,f)}) for n,(v,f,m) in joint.items()}
volumes = {n:solid(v,f) for n,(v,f,m) in joint.items()}
for n,(v,f,_) in joint.items():
    g=trimesh.Trimesh(v,f,process=False)
    g.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
    assert g.is_volume and g.body_count==1 and g.nondegenerate_faces().all(),n

# Closed solids. Check shared volume even for containment with no surface crossing.
touches = []
worst = 0
for a,b in combinations(items,2):
    gap = nearest(items[a],items[b])['mm']
    volume = abs((volumes[a]^volumes[b]).volume())
    assert volume < .01, (a,b,volume)
    worst = max(worst,volume)
    if gap < .001:
        touches.append([a,b])
connected = {next(iter(items))}
for _ in items:
    for pair in touches:
        if connected.intersection(pair):
            connected.update(pair)
assert connected==set(items), set(items)-connected

def bearing(a,b):
    assert sorted([a,b]) in contacts,(a,b)

def limits(key,i):
    v = joint[key][0][:,i]
    return np.array([v.min(),v.max()])

def same(value,expected):
    assert np.max(np.abs(value-expected))<.001,(value,expected)

contacts = [sorted(pair) for pair in touches]
c = 'fit.centre.'
pin = c+'through.pin'
arm = c+'tapered.arm'
pad = 'ez.centre.front.mount'
same(limits(pin,0),[-57,40])
same(limits(pin,1),[-626,-616])
same(limits(c+'inner.sleeve',0),[-32,32])
same(limits(c+'isolator.shell',0),[-24,24])
bearing(c+'inner.sleeve',c+'bonded.cushion')
bearing(c+'bonded.cushion',c+'isolator.shell')
bearing(c+'isolator.shell',arm)
bearing(c+'clevis.seat',pin)
bearing(c+'clevis.seat','fit.LH.clevis.ear')
bearing(c+'clevis.nut.flange','fit.RH.clevis.ear')
bearing(arm,pad)
frames = load(ASSETS,['frames'])
rows = []
for side,x in [('LH',32.5),('RH',-32.5)]:
    s='fit.'+side+'.'
    bearing(c+'inner.sleeve',s+'clevis.ear')
    cover = pad+'.'+str(x)+'.seat'
    bearing(cover,arm)
    bearing(cover,pad)
    same(limits(cover,1),[-537.15,-505.5])
    same(limits(cover,0).mean(),x)
    for j in ['0','1']:
        bolt = s+'saddle.bolt.'+j+'.seat'
        boss = s+'saddle.boss.'+j
        bearing(bolt,boss)
        bearing(boss,c+'cradle.saddle')
        for i in [0,1]:
            same(limits(bolt,i).mean(),limits(boss,i).mean())
        same(limits(bolt,2),[323,394.65] if j=='0' else [344,365.65])
        for n in ['structure.bow','structure.bow.rib0']:
            v,f,m = frames[n]
            assert abs(m['receiverBoreMM']-11.2)<.001
            result = nearest(items[bolt],build({n:(v,f)}))
            assert result['mm']>.59,(bolt,n,result)
            rows.append([bolt,n,result['mm']])
report = dict(parts=len(joint),pairs=len(items)*(len(items)-1)//2,
              maxSharedMM3=round(worst,6),touches=touches,cradleGaps=rows,
              transverseBoltMM=97,nominalDiameterMM=10,
              measuredShellWidthMM=round(float(np.ptp(limits(c+'isolator.shell',0))),3),
              measuredSleeveWidthMM=round(float(np.ptp(limits(c+'inner.sleeve',0))),3))
Path('dist/mount-joint.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
print(len(touches),'seated pairs, max numerical overlap',worst,'minimum to bow',min(r[2] for r in rows))
