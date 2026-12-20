"""Verify exported solids, mating points and inspection volumes, in crank-local mm."""
from passages import load,solid
from pathlib import Path
from linked_sweep import build
import fcl
import json
import numpy as np
import trimesh

assets='dist/assets'
layout=json.loads(Path('.work/oil06/layout.json').read_text())
report=layout['checks']
parts=load(assets,['ez36','ez36-timing','ez36-internals','ez36-valves','ez36-oil'])
cores=load(assets,['ez36-galleries'])
oil={k for k in parts if k.startswith('oil.')}
assert len(parts)==2737 and len(cores)==18 and len(oil)==24
def volume(obj):
    v,f=obj[:2]
    return trimesh.Trimesh(v,f,process=False).volume

for k,raw in {**layout['changes'],**{k:v['mesh'] for k,v in layout['added'].items()}}.items():
    m=solid(*parts[k][:2])
    assert abs(m.volume()-volume(raw))<max(.003,.000025*m.volume()),k
for k,(v,f,d) in cores.items():
    m=solid(v,f)
    assert m.volume()>0 and len(m.decompose())==1,k
    if d['section']=='drill':
        n=d['part'][-1]
        assert abs(m.volume()-report['throw'+n]['removedMM3'])<.01
        residue=sum((m^solid(*parts['ezi.crank.'+item][:2])).volume()
                    for item in (f'journal.{n}',f'pin.{n}',f'web.{n}.front'))
        assert residue<.005,(n,residue)
        report['throw'+n]['remainingMM3']=round(residue,6)
stacks=[solid(v,f) for v,f,d in cores.values() if d['part'].endswith('stack')]
assert len(stacks)==2 and (stacks[0]^stacks[1]).volume()<1.e-6
# Test across files, including glTF quantization. A port through a
# gasket can have a short gap. This is a registration check only.
paths={d['part']:build({k:(v,f)})[0] for k,(v,f,d) in cores.items()}
report['interfaceGapsMM']={}
for a,b in [('Pickup bore','Pickup to pump'),('Pickup to pump','Inlet pocket'),
            ('Delivery pocket','Pump to cooler'),('Pump to cooler','Supply to cooler'),
            ('Supply to cooler','Oil stack'),('Filtered return','Bearing supply')]:
    gap=max(0,fcl.distance(paths[a],paths[b]))
    assert gap<.001,(a,b,gap)
    report['interfaceGapsMM'][a+' / '+b]=round(gap,6)
transfer=sorted(k for k in oil if k.startswith('oil.ring.'))
assert len(transfer)==10
ports=load(assets,['ez36-passages'])
mouths=[]
for name in ['flow.coolant','flow.pressure']:
    for v in solid(*ports[name][:2]).decompose():
        points=v.to_mesh64().vert_properties
        face=points[abs(points[:,2]+106)<.0005]
        for side in transfer:
            ring=parts[side][0]
            center=(ring.min(0)+ring.max(0))/2
            rim=face[np.linalg.norm(face[:,:2]-center[:2],axis=1)<9]
            if len(rim):
                assert np.linalg.norm((rim.max(0)+rim.min(0))[:2]/2-center[:2])<.01
                mouths.append(side)
assert sorted(mouths)==transfer
for side in transfer:
    p=parts[side][0]
    xy=(p.max(0)+p.min(0))[:2]/2
    n=int(side.split('.')[-1])
    tag='Bearing supply' if n<8 else 'Front pocket' if n==8 else 'Jacket bridge'
    v=next(v for v,f,d in cores.values() if d['part']==tag)
    face=v[(v[:,2]>-106.1)&(np.linalg.norm(v[:,:2]-xy,axis=1)<9)]
    assert len(face)>=12 and np.linalg.norm((face.max(0)+face.min(0))[:2]/2-xy)<.01,side
report.update(transferRings=len(mouths),installedParts=len(parts),hardware=len(oil),
              recut=len(layout['changes']),inspectionVolumes=len(cores))
# Screen both containment and intersections against the complete assembly.
keys=list(parts)
lo=np.array([parts[k][0].min(0) for k in keys])
hi=np.array([parts[k][0].max(0) for k in keys])
tests=0
bad=[]
for k in sorted(oil):
    i=keys.index(k)
    a=solid(*parts[k][:2])
    for j in np.flatnonzero(((lo<hi[i])&(hi>lo[i])).all(axis=1)):
        name=keys[j]
        if name in oil and name<=k:continue
        b=solid(*parts[name][:2])
        overlap=(a^b).volume()
        tests+=1
        if overlap>.01:bad.append((k,name,round(overlap,5)))
print('Oil hardware',tests,'candidate pairs',bad,flush=True)
assert not bad
report.update(hardOverlaps=len(bad),boundsCandidates=tests,
    method='As-exported oil hardware at crank zero against the installed engine and itself. Boolean intersection above 0.01 cubic mm after bounding-box screening. Negative spaces excluded. No hydraulic seal or pressure test.')
Path('dist/oil-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
