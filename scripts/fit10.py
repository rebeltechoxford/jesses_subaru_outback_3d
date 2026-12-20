"""Stage fitted legacy components for Phase 10. All dimensions estimated, vehicle mm."""
from pathlib import Path
from linked_sweep import load
from passages import bore,solid,serialize
import json,numpy as np,trimesh
root=Path('.work/drive10')
root.mkdir(exist_ok=True,parents=True)
d=load('dist/assets',['frames','suspension','upstream','abs'])
rows=[]
def fade(x,r):
    u=np.clip(1-np.abs(x)/r,0,1)
    return u*u*(3-2*u)
def write(k,title,material,group,s=None):
    vertices,faces,meta=d[k]
    v=vertices.copy()
    x,y,z=v.T
    if group=='Structure':
        # Depress the top of both pressings, keeping the original underside.
        z-=41*fade(y+3,80)*np.clip((z-(298 if '.web' in k else 248))/(55 if '.web' in k else 82),0,1)
        # Additional smooth, lateral ramp through the entire cross section.
        # Keep the wall thickness rather than flattening the upper flange.
        q=np.clip((np.abs(y+3)-39)/51,0,1)
        z-=28*(1-q*q*(3-2*q))*np.clip((np.abs(x)-210)/175,.20,1.22)
    if 'upright' in k:
        core=solid(v,faces)
        collar=bore([683*s,0,350.9],[713*s,0,350.9],28,44)
        aperture=bore([640*s,0,350.9],[750*s,0,350.9],17.7,44)
        v,faces=serialize((core+collar)-aperture)
        v=np.array(v)
    if 'damper' in k:
        z+=9*fade(z-377,42)
    if 'lead' in k:
        y-=30*fade(abs(x)-610,74)*fade(z-364,81)
    if 'brake.pipe' in k:
        x-=72*fade(np.maximum(0,np.abs(y-470)-33),87)
    mesh=trimesh.Trimesh(v,faces,process=False)
    mesh.merge_vertices(merge_tex=True,merge_norm=True,digits_vertex=4)
    if group=='Structure':
        from scipy.spatial import cKDTree
        vv=mesh.vertices.tolist()
        ff=mesh.faces.tolist()
        tree=cKDTree(mesh.vertices)
        for path in mesh.outline().discrete:
            idx=tree.query(path)[1]
            c=len(vv)
            vv.append(path[:-1].mean(0).tolist())
            ff.extend([[int(a),int(b),c] for a,b in zip(idx,idx[1:])])
        mesh=trimesh.Trimesh(vv,ff)
        mesh.fix_normals()
    assert mesh.is_volume,k
    rows.append(dict(source=k,name=title,side='LH' if s==1 else 'RH' if s==-1 else 'centre',finish=material,group=group,vs=mesh.vertices.tolist(),fs=mesh.faces.tolist()))
for s,side in [(1,'LH'),(-1,'RH')]:
    for k,desc in [('rail','Side rail'),('rail.rib0','Rail rib A'),('rail.rib1','Rail rib B'),('web','Cradle web')]:
        write('structure.'+side+'.'+k,desc,'pan','Structure',s)
    write('running.front.'+side+'.upright','Front upright with shaft opening','cast','Suspension',s)
    write('running.front.'+side+'.damper.body','Front damper tube','pan','Suspension',s)
    write('abs.F'+side[0]+'.lead.lower','Wheel sensor lead','seal','Brakes',s)
    write('abs.R'+side[0]+'.brake.pipe','Rear brake pipe','bolt','Brakes',s)
(root/'fitted.json').write_text(json.dumps(rows))
(root/'retire.json').write_text(json.dumps([r['source'] for r in rows]+['structure.'+s+'.web.end0' for s in ['LH','RH']],indent=2))
print(len(rows),'replacement parts staged')
