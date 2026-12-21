"""Test the exported display volumes against the rest of the registered engine.
Run after check_passages and ez36_passages. Dimensions in mm.
"""
from pathlib import Path
import json
import numpy as np
import trimesh
from linked_sweep import load,build
from check_abs import hits

base=Path('dist')
assets=base/'assets'
out=base/'passage-report.json'
report=json.loads(out.read_text())
fills=load(assets,['ez36-passages'])
engine=load(assets,['ez36','ez36-valves','ez36-oil','ez36-internals','ez36-timing'])
neighbors={n:obj[:2] for n,obj in engine.items() if n not in report['castings'] and not n.endswith('.journal.insert')}
assert len(engine)==2784 and len(neighbors)==2774
assert sum(k.endswith('.chain.land') for k in neighbors)==5
assert sum('.rod.bolt.' in k for k in neighbors)==12
assert set(fills)=={'flow.coolant','flow.pressure','flow.return'}
for n,(p,f,meta) in fills.items():
    part=trimesh.Trimesh(p,f,process=False)
    part.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    assert part.is_volume and part.nondegenerate_faces(height=1e-7).all(),n
    result=report['cores'][meta['channel']]
    assert part.body_count==result['connectedVolumes']
    result['fillVolumeMM3']=round(float(part.volume),3)
    assert abs(part.volume-result['expectedCutMM3'])<2
    print(n,part.body_count,part.volume)
pairs={}
hits(build({n:m[:2] for n,m in fills.items()}),build(neighbors),pairs,0)
print('passage contacts',len(pairs),sorted(pairs))
assert not pairs
report['installed']={'otherMeshes':len(neighbors),'otherSurfaceContacts':len(pairs),
 'crankDegrees':0,'note':'Triangle contacts at installed zero. The ten excluded pieces comprise eight casting study parts and two journal inserts.'}
out.write_text(json.dumps(report,indent=2)+'\n',newline='\n')
