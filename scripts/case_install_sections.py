"""Section blocks around the nineteen axes, intersected from installed meshes.
Only used in the cutaway. Path tests use whole parts.
"""
import json
from pathlib import Path
from functools import lru_cache
from passages import load,solid
import numpy as np
from manifold3d import Manifold as M
base=Path("dist")
rows=json.loads((base/"case-install.json").read_text())["positions"]
a=load(base/"assets",["ez36-case","ez36"])
@lru_cache(None)
def mesh(k):
    return solid(*a[k][:2])

sections={}
for row in rows:
    y,z=row['yMM'],row['zMM']
    # Front face is exactly through the bolt axis, looking aft.
    lo=np.array([-205,y,z-24])
    hi=np.array([42,y+16,z+24])
    slab=M.cube(hi-lo).translate(lo)
    faces=[]
    for k,(v,f,m) in a.items():
        if not ((k in row["ids"] and k.endswith((".washer",".inlay"))) or k.startswith("case06.") or ".valley.web." in k or ".shoulder.rib." in k):continue
        if (v.max(0)<lo).any() or (v.min(0)>hi).any():continue
        part=mesh(k)^slab
        if part.volume()<.01:continue
        data=part.simplify(.0005).to_mesh64()
        p=np.array(data.vert_properties)[:,:3]
        assert p[:,1].min()>=y-.001
        faces.append(dict(id=k,xyz=np.rint((p-[0,y,z])*1000).astype(int).ravel().tolist(),
                          indices=np.array(data.tri_verts).ravel().tolist()))
    assert all(any(k["id"]=="case06."+s+".casting" for k in faces) for s in ("LH","RH"))
    sections[row["site"]]=faces
    print(row["site"],len(faces),sum(len(k["indices"])//3 for k in faces))
(base/"case-install-sections.json").write_text(json.dumps(sections,separators=(",",":"))+"\n",newline="\n")
