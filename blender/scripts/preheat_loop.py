"""Isolated engineering preview. Never overwrite the installed source."""
import bpy,bmesh,json,math
import numpy as np
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
work=root/'.work/loop06'
layout=json.loads((work/'loop.json').read_text())
assert bpy.app.background and len(layout)==8
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | Preheat study'
with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,dst):
    dst.materials=sorted({'EZ36 / '+v['mat'] for v in layout.values()})
# Subtle diagonal fabric imprint, mapped along the molded hose rather than world axes.
rubber=bpy.data.materials['EZ36 / Black elastomer'].copy()
rubber.name='EZ36 / Preheater EPDM'
rubber.diffuse_color=(.023,.024,.026,1)
node=next(n for n in rubber.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
tex=bpy.data.images.new('EPDM bias texture',width=512,height=512,alpha=False)
v,u=np.mgrid[0:512,0:512]/512
warp=np.cos(2*math.pi*(u*18+v*17))
weft=np.cos(2*math.pi*(u*18-v*17))
grain=np.random.default_rng(21204).normal(0,.049,u.shape)
data=np.ones((512,512,4),dtype=np.float32)
data[:,:,:3]=(1+.074*warp+.066*weft+.042*weft*warp+grain)[:,:,None]*[.169,.172,.182]
tex.pixels.foreach_set(data.ravel())
tex.update()
tex.pack()
node.inputs['Base Color'].links[0].from_node.image=tex
def wrap(m,pts):
    d=np.diff(pts,axis=0)
    lengths=np.linalg.norm(d,axis=1)
    s=np.r_[0,np.cumsum(lengths)]
    tang=d/lengths[:,None]
    normal=np.array([0.,0.,1.])
    axes=[]
    for t in tang:
        normal-=t*(t@normal)
        normal/=np.linalg.norm(normal)
        axes.append(normal.copy())
    angles=[];length=[]
    for vert in m.vertices:
        a=np.array(vert.co)*1000-pts[:-1]
        h=np.clip(np.sum(a*tang,axis=1),0,lengths)
        offsets=a-h[:,None]*tang
        i=np.argmin((offsets**2).sum(axis=1))
        delta=offsets[i]
        angles.append(.5+math.atan2(delta@np.cross(tang[i],axes[i]),delta@axes[i])/(2*math.pi))
        length.append((s[i]+h[i])/41.)
    return angles,length
for key,r in layout.items():
    m=bpy.data.meshes.new(r['label'])
    o=bpy.data.objects.new(r['label'],m)
    scene.collection.objects.link(o)
    o['occurrence']=key
    o['part']=r['label']
    o['studyRole']=r['role']
    o['confidence']='E'
    o['drawing']='FU-05047 / CO-02609 / CO-02659'
    mat=bpy.data.materials['EZ36 / '+r['mat']]
    m.materials.append(rubber if 'centerline' in r else mat)
    v,f=r['mesh']
    m.from_pydata([tuple(s*.001 for s in p) for p in v],[],f)
    bm=bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),key
    for face in bm.faces:face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.5
    bm.to_mesh(m);bm.free()
    m.update()
    uv=m.uv_layers.new(name='Preheat')
    stripe='centerline' in r
    if stripe:angles,length=wrap(m,np.array(r['centerline']))
    for face in m.polygons:
        if stripe:seam=np.ptp([angles[i] for i in face.vertices])>.5
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        for j,idx in zip(face.loop_indices,face.vertices):
            p=m.vertices[idx].co
            if stripe:uv.data[j].uv=(angles[idx]+int(seam and angles[idx]<.5),length[idx])
            else:uv.data[j].uv=(p[(axis+1)%3]/.03,p[(axis+2)%3]/.03)
        a,b,c=[uv.data[i].uv.copy() for i in face.loop_indices]
        if abs((b-a).cross(c-a))<1.e-8:
            for j,t in zip(face.loop_indices,[(0,0),(.03,0),(.03,.05)]):uv.data[j].uv=t
    m.update()
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(root/'dist/assets/loop06.glb'),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
aim=Vector((-.46,1,.58))
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        region=space.region_3d
        region.view_rotation=(-aim).to_track_quat('-Z','Y')
        region.view_distance=.78
        region.view_location=(.094,.158,.025)
        region.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(work/'Preheat.blend'),compress=True)
