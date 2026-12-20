"""Phase 10 independent GLB, factory count and candidate contact checks in vehicle mm."""
from linked_sweep import load,build
from pathlib import Path
import numpy as np, trimesh, json, fcl, sys
from collections import Counter
folder=Path('.work/drive10')
folder.mkdir(exist_ok=True,parents=True)
root=Path('dist/assets')
d=load(folder if (folder/'drive10.glb').exists() else root,['drive10'])
report={'meshCount':len(d), 'groups':Counter(m['groupID'] for v,f,m in d.values()),'triangleCount':sum(len(f) for v,f,m in d.values())}
parts=[m for v,f,m in d.values()]
assert all(m['confidence']=='E' and m.get('finish') and m.get('drawing') and m['occurrence']==k and k.startswith('p10.') for k,(v,f,m) in d.items())
def named(s):return [m for m in parts if m['part']==s]
def field(s,key):return [m[key] for m in named(s)]
assert field('Torque converter shell','nominalOD')==[246]
for tag,sun,planet,ring in [('Front',50,28,106),('Middle',42,18,78),('Rear',62,24,110)]:
    assert sun+2*planet==ring
    assert field(tag+' sun','teeth')==[sun] and field(tag+' annulus','teeth')==[ring]
    assert all(field(tag+' planet '+str(i),'teeth')==[planet] for i in range(1,5))
assert field('Pump inner rotor','teeth')==[9] and field('Pump outer rotor','teeth')==[10]
assert field('Transfer 41T drive','teeth')==field('Transfer 41T driven','teeth')==[41]
assert field('Hypoid crown','teeth')==[37,37] and field('Drive pinion','teeth')==[12,12]
assert sum(bool(m.get('solenoid')) for m in parts)==8
for tag,count in [('Front brake',2),('Input clutch',6),('High low reverse',4),('Direct clutch',5),('Reverse brake',5),('Forward brake',5),('VTD transfer clutch',3)]:
    assert len([m for m in parts if m['part'].startswith(tag+' drive plate ')])==count
for idx,span,od in [(1,562,63.5),(2,828,57.5)]:
    key='Prop tube '+str(idx)
    assert field(key,'jointSpanMM')==[span] and field(key,'nominalDiameterMM')==[od]
    p=d['p10.Propeller.centre.'+key.replace(' ','.')][0]
    assert np.allclose(np.ptp(p,axis=0),[od,span-74,od],atol=.01)
for k,(v,f,m) in d.items():
    if m['part']!='Axle bar':continue
    length,diam=(352.4,22.67) if 'Front' in k else (394.3,22)
    _,_,axes=np.linalg.svd(v-v.mean(0),full_matrices=False)
    assert abs(np.ptp(v@axes[0])-length)<.01
    assert abs(np.linalg.norm((v-v.mean(0))@axes[1:].T,axis=1).mean()*2-diam)<.01

for k,(v,f,a) in d.items():
    mesh=trimesh.Trimesh(v,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
    assert mesh.is_volume and mesh.nondegenerate_faces(height=1e-7).all(),k
print(len(d),Counter(m['groupID'] for v,f,m in d.values()),flush=True)
other=load(root,['suspension','motion','frames','epb','upstream','front-mount','structure','abs'])
other.update({k:(v+[0,-267,590],f,a) for k,(v,f,a) in load(root,['ez36','ez36-internals','ez36-oil','ez36-valves','ez36-timing']).items()})
other={k:x for k,x in other.items() if not k.startswith(('ref.shield','ref.apron','structure.pitch.'))}
for name in ['fuel08','cooling07','exhaust09']:
    parent=Path('.work')/name
    if (root/(name+'.glb')).exists():parent=root
    if (parent/(name+'.glb')).exists():
        other.update(load(parent,[name]))
        for key in json.loads(Path('dist/systems/index.json').read_text())[name]['retire']:other.pop(key,None)
bySource={m['replaces']:k for k,(v,f,m) in d.items() if m.get('replaces')}
legacy={k:other[k][:2] for k in bySource}
for k in dict.fromkeys([*bySource,'structure.LH.web.end0','structure.RH.web.end0']):other.pop(k,None)
def hits(g,h):
    v,n,k=g; w,m,l=h
    req=fcl.CollisionRequest(num_max_contacts=100000,enable_contact=True)
    res=fcl.CollisionResult()
    fcl.collide(v,w,req,res)
    assert len(res.contacts)<100000
    return {(k[np.searchsorted(n,c.b1,side='right')],l[np.searchsorted(m,c.b2,side='right')]) for c in res.contacts}
# Per-item bounding boxes, then BVH on distinct neighbors.
overlaps=set()
lower=np.array([v.min(0) for v,f,a in d.values()]);upper=np.array([v.max(0) for v,f,a in d.values()])
main=build({k:(v,f) for k,(v,f,a) in other.items() if ((lower<v.max(0))&(upper>v.min(0))).all(1).any()})
for s in sorted(set(a['section'] for v,f,a in d.values())):
    overlaps.update(hits(build({k:(v,f) for k,(v,f,a) in d.items() if a['section']==s}),main))
baseline={(bySource[k],n) for k,n in hits(build(legacy),main)}
inherited=overlaps&baseline
report.update(inheritedPairs=sorted(inherited),newPairs=sorted(overlaps-baseline))
(folder/'new.txt').write_text('\n'.join(k+' '+n for k,n in sorted(overlaps-baseline)))
print(len(overlaps),'external candidates',len(inherited),'inherited')
(folder/'external.txt').write_text('\n'.join(k+' '+n for k,n in sorted(overlaps)))
if '--quick' in sys.argv:sys.exit()
from passages import solid
cache={}
def part(k):
    if k not in cache:cache[k]=solid(*d[k][:2])
    return cache[k]
rows=[]
keys=list(d);lo=np.array([v.min(0) for v,f,m in d.values()]);hi=np.array([v.max(0) for v,f,m in d.values()])
for i,k in enumerate(keys):
    for j in np.flatnonzero(((hi[i]>lo+.025)&(lo[i]<hi-.025)).all(axis=1)):
        if i<=j:continue
        q=keys[j]
        if '--all' not in sys.argv and 'Fit' not in (d[k][2]['section'],d[q][2]['section']) and (d[k][2]['section']!=d[q][2]['section'] or not any('.'+z+'.' in k for z in ['Gear.train','VTD','Clutches'])):continue
        volume=(part(k)^part(q)).volume()
        if volume>.05:rows.append((round(volume,3),k,q))
(folder/('all.txt' if '--all' in sys.argv else 'inside.txt')).write_text('\n'.join(' '.join(map(str,row)) for row in sorted(rows,reverse=True)))
print(len(rows),'internal candidates')
report.update(externalPairs=sorted(overlaps),otherOccurrences=len(other),allInternal='--all' in sys.argv,internalPairs=sorted(rows,reverse=True),includedAssets=['suspension','motion','frames','epb','upstream','front-mount','structure','abs','ez36','ez36-internals','ez36-oil','ez36-valves','ez36-timing']+[n for n,t in [('fuel08','p08.'),('cooling07','p07.'),('exhaust09','p09.')] if any(k.startswith(t) for k in other)])
(folder/('drive10-all.json' if '--all' in sys.argv else 'drive10-check.json')).write_text(json.dumps(report,indent=2))
