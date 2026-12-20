"""Package a staged GLB, validate selectable nodes and update the local viewer index."""
import sys, gzip, json, re
from pathlib import Path
from collections import Counter
from linked_sweep import load
import trimesh,numpy as np
folder=Path('dist/systems')
path=folder/'index.json'
manifest=json.loads(path.read_text(encoding='utf8')) if path.exists() else {}
name=sys.argv[1]
phase=name[-2:]
stage=Path('.work')/name
raw=(stage/(name+'.glb')).read_bytes()
doc=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
parts=load(stage,[name])
assert len(parts)==len(doc['nodes'])==len(doc['scenes'][0]['nodes'])
groups=Counter()
sections={}
faces=0
for k,(v,f,d) in parts.items():
    assert k.startswith('p'+phase+'.') and d['part'] and d['drawing'] and d['finish'],k
    assert np.isfinite(v).all() and np.max(np.abs(v))<5000,k
    mesh=trimesh.Trimesh(v,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    assert mesh.is_volume and mesh.nondegenerate_faces(height=1e-7).all(),k
    group=d['groupID']
    groups[group]+=1
    sections.setdefault(group,set()).add(d.get('section',''))
    faces+=len(f)
for material in doc['materials']:
    p=material['pbrMetallicRoughness']
    for term in ['metallicFactor','roughnessFactor']:
        assert 0<=p.get(term,1)<=1
packed=gzip.compress(raw,compresslevel=7,mtime=0)
assert len(packed)<25*1024*1024 and gzip.decompress(packed)==raw
removed=json.loads(sys.argv[2]) if len(sys.argv)>2 else []
manifest[name]=dict(phase=phase,parts=len(parts),groups=groups,sections={k:sorted(s) for k,s in sections.items()},
    materials=len(doc['materials']),images=len(doc.get('images',[])),faces=faces,retire=removed)
print(name,groups,faces,len(packed))
(folder/(name+'.bin')).write_bytes(packed)
path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n',encoding='utf8',newline='\n')
