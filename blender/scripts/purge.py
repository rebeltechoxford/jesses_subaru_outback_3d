"""Isolated engineering preview. Never overwrite the installed source."""
import bpy,bmesh,json,math
import numpy as np
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
work=root/'.work/purge06'
layout=json.loads((work/'purge.json').read_text())
assert bpy.app.background and len(layout)==22
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | Purge study'
with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,dst):
    dst.materials=sorted({'EZ36 / '+v['mat'] for v in layout.values() if not v['mat'].startswith('Purge ')})
def color(name,base,stripe=None):
    m=bpy.data.materials['EZ36 / Connector polymer'].copy()
    m.name='EZ36 / '+name
    m.diffuse_color=(*base,1)
    mat=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    img=bpy.data.images.new(name+' grain',width=256,height=256,alpha=False)
    rng=np.random.default_rng(25520)
    data=np.ones((256,256,4),dtype=np.float32)
    data[:,:,:3]=base
    if stripe:data[:,101:155,:3]=stripe
    data[:,:,:3]*=rng.uniform(.95,1.05,(256,256,1))
    img.pixels.foreach_set(data.ravel())
    img.update()
    img.pack()
    mat.inputs['Base Color'].links[0].from_node.image=img
color('Purge blue',(.11,.34,.66))
color('Purge RG',(.77,.08,.05),(.07,.44,.14))
color('Purge YL',(.92,.74,.12),(.08,.24,.67))
for key,r in layout.items():
    m=bpy.data.meshes.new(r['label'])
    o=bpy.data.objects.new(r['label'],m)
    scene.collection.objects.link(o)
    o['occurrence']=key
    o['part']=r['label']
    o['studyRole']=r['role']
    o['confidence']='E'
    o['drawing']='EC-02614 / WI-25520'
    mat=bpy.data.materials['EZ36 / '+r['mat']]
    m.materials.append(mat)
    v,f=r['mesh']
    m.from_pydata([tuple(s*.001 for s in p) for p in v],[],f)
    bm=bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),key
    for face in bm.faces:face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.5
    bm.to_mesh(m);bm.free()
    m.update()
    uv=m.uv_layers.new(name='Purge')
    stripe='.lead.' in key
    if stripe:
        x=107.5+5*int(key[-1])
        stations=np.array([[x,211.5,216],[x,223,216],[x,228,216],[108.5+2*int(key[-1]),232,215],[106.5+2.4*int(key[-1]),235,213]])
        angles=[]
        for vert in m.vertices:
            a,b,c=vert.co*1000
            center=np.interp(b,stations[:,1],stations[:,0])
            height=np.interp(b,stations[:,1],stations[:,2])
            angles.append(.5+math.atan2(a-center,c-height)/(2*math.pi))
    for face in m.polygons:
        if stripe:seam=np.ptp([angles[i] for i in face.vertices])>.5
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        for j,idx in zip(face.loop_indices,face.vertices):
            p=m.vertices[idx].co
            if stripe:uv.data[j].uv=(angles[idx]+int(seam and angles[idx]<.5),p.y/.012)
            else:uv.data[j].uv=(p[(axis+1)%3]/.03,p[(axis+2)%3]/.03)
        a,b,c=[uv.data[i].uv.copy() for i in face.loop_indices]
        if abs((b-a).cross(c-a))<1.e-8:
            for j,t in zip(face.loop_indices,[(0,0),(.03,0),(.03,.05)]):uv.data[j].uv=t
    m.update()
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(root/'dist/assets/purge06.glb'),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
aim=Vector((-.46,1,.58))
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        region=space.region_3d
        region.view_rotation=(-aim).to_track_quat('-Z','Y')
        region.view_distance=.29
        region.view_location=(.116,.193,.210)
        region.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(work/'Purge.blend'),compress=True)
