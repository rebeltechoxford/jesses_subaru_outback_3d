"""Isolated engineering preview. Never overwrite the installed source."""
import bpy,bmesh,json
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
work=root/'.work/preheat06'
layout=json.loads((work/'throttle.json').read_text())
assert bpy.app.background and len(layout)==25
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | Preheat study'
with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,dst):
    dst.materials=list({'EZ36 / '+v['mat'] for v in layout.values()})
for key,r in layout.items():
    m=bpy.data.meshes.new(r['label'])
    o=bpy.data.objects.new(r['label'],m)
    scene.collection.objects.link(o)
    o['occurrence']=key
    o['part']=r['label']
    o['studyRole']=r['role']
    o['confidence']='E'
    o['drawing']='FU-04915 / FU-05047'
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
    uv=m.uv_layers.new(name='Throttle')
    for face in m.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        for j,idx in zip(face.loop_indices,face.vertices):
            p=m.vertices[idx].co
            uv.data[j].uv=(p[(axis+1)%3]/.03,p[(axis+2)%3]/.03)
        a,b,c=[uv.data[i].uv.copy() for i in face.loop_indices]
        if abs((b-a).cross(c-a))<1.e-8:
            for j,t in zip(face.loop_indices,[(0,0),(.03,0),(.03,.05)]):uv.data[j].uv=t
    m.update()
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(root/'dist/assets/throttle06.glb'),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
aim=Vector((-.33,1,-.34))
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        region=space.region_3d
        region.view_rotation=(-aim).to_track_quat('-Z','Y')
        region.view_distance=.29
        region.view_location=(-.006,.207,.232)
        region.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(work/'Throttle.blend'),compress=True)
