"""Revolve the checked ME-20 guide profile and bake a turned-alloy PBR finish.
The profile and coating are inferred. Coordinate units are mm until GLB export.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh
from check_piston_install import GUIDE, SIDES

rng=np.random.default_rng(398744300)
n=512
fine=rng.normal(size=(n,1))*.63+rng.normal(size=(n,n))*.19
grain=np.repeat(rng.normal(size=(32,1)),16,axis=0)
rough=np.clip(97+8*fine+4*grain,65,125)
rgb=np.array([187,194,198])+(8*fine+grain*2)[:,:,None]
orm=np.stack([np.full_like(rough,255),rough,np.full_like(rough,228)],axis=2)
dy,dx=np.gradient(fine*.085)
norm=np.stack([-dx,dy,np.ones_like(dy)],axis=2)
norm/=np.linalg.norm(norm,axis=2)[:,:,None]
def texture(arr):
    return Image.fromarray(np.clip(np.rint(arr),0,255).astype('uint8'))
mat=trimesh.visual.material.PBRMaterial(name='Piston guide / turned alloy estimate',
    baseColorTexture=texture(rgb),normalTexture=texture(norm*127.5+127.5),
    metallicRoughnessTexture=texture(orm),metallicFactor=1.,roughnessFactor=1.)

points,uv,faces=[],[],[]
profile=np.array([*GUIDE,GUIDE[0]],dtype=float)
station=np.r_[0,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]
for i in range(len(GUIDE)):
    base=len(points)
    for j in range(SIDES+1):
        a=j*2*np.pi/SIDES
        for k in (i,i+1):
            x,r=profile[k]
            r/=np.cos(np.pi/SIDES)
            # +X points away from the deck. GLB Y is engine Z.
            points.append([x,r*np.sin(a),-r*np.cos(a)])
            uv.append([j/SIDES,station[k]/station[-1]])
        if j<SIDES:
            o=base+2*j
            faces.extend([[o,o+1,o+2],[o+2,o+1,o+3]])
mesh=trimesh.Trimesh(np.array(points)*.001,faces,process=False)
mesh.visual=trimesh.visual.texture.TextureVisuals(uv=np.array(uv),material=mat)
if mesh.volume<0:mesh.invert()
scene=trimesh.Scene()
scene.add_geometry(mesh,node_name='ST 398744300',geom_name='H6 piston guide',
                   metadata={'occurrence':'st.398744300','basis':'ME(H6DO)-20. Estimated profile.'})
dest=Path('dist/tools/398744300.glb')
dest.parent.mkdir(exist_ok=True)
dest.write_bytes(trimesh.exchange.gltf.export_glb(scene,include_normals=True))
g=trimesh.load(dest,force='mesh',process=False)
assert np.max(abs(g.vertices*1000-points))<.00001
p=g.visual.uv[g.faces]
u,v=p[:,1]-p[:,0],p[:,2]-p[:,0]
assert np.min(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]))>1e-8
assert all(getattr(g.visual.material,k).size==(n,n) for k in ('baseColorTexture','normalTexture','metallicRoughnessTexture'))
g.merge_vertices(merge_tex=True,merge_norm=True,digits_vertex=7)
assert g.is_volume and len(g.split())==1
print(len(g.faces),'triangles, watertight, registered to checked profile, 3 mapped textures',dest.stat().st_size)
