"""Promote the checked 5AT pack. Reject unintended changes to other sections."""
from atf import ROOT,P,load,json,Path,np,trimesh
import gzip,shutil,struct
from collections import Counter
base=Path('dist/systems')
stage=ROOT/'new/drive10.glb'
old=load(ROOT/'old',['drive10'])
new=load(ROOT/'new',['drive10'])
keys={k for k in new if k.startswith(P)}
assert len(keys)==34 and not old.keys()-new.keys() and len(new)==796
for k,(v,f,m) in new.items():
    if k not in keys:
        x,y,t=old[k]
        assert np.array_equal(v,x) and np.array_equal(f,y) and m==t,k
    else:
        mesh=trimesh.Trimesh(v,f,process=False)
        mesh.merge_vertices(merge_tex=True,merge_norm=True,digits_vertex=4)
        assert mesh.is_volume and mesh.nondegenerate_faces(height=1e-7).all(),k
manifest=json.loads((base/'index.json').read_text())
data=stage.read_bytes()
doc=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
manifest['drive10'].update(parts=len(new),faces=sum(len(f) for v,f,m in new.values()),
    images=len(doc['images']),materials=len(doc['materials']),
    groups=Counter(m['groupID'] for v,f,m in new.values()))
(base/'drive10.bin').write_bytes(gzip.compress(data,compresslevel=9,mtime=0))
shutil.copyfile(stage,'.work/drive10/drive10.glb')
shutil.copyfile(ROOT/'new/Drive10.blend','blender/systems/Drive10.blend')
(base/'index.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n',newline='\n')
print(manifest['drive10']['groups'])
