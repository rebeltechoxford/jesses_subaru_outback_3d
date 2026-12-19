"""Display-only negative spaces for the EZ36D. Never add to collision solids."""
import bpy,json,bmesh
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='EZ36D | Lubrication and cooling cores'
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
cores=json.loads((root/'.work/station06/wet.json').read_text())
for key,label,color,drawing in [
    ('coolant','Parallel coolant jackets',(.012,.48,.88),'104-H6 fig 232'),
    ('pressure','Bearing and cam oil feeds',(1,.378,.014),'104-H6 photos 182–187'),
    ('return','Head oil drains',(.85,.065,.043),'104-H6 photo 210')]:
    v,f=cores[key]
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata([Vector(p)*.001 for p in v],[],f)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0
    for face in bm.faces:face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.55
    bm.to_mesh(mesh)
    bm.free()
    o=bpy.data.objects.new('flow.'+key,mesh)
    s.collection.objects.link(o)
    mat=bpy.data.materials.new(label)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=.34
    shader.inputs['Metallic'].default_value=.19
    mesh.materials.append(mat)
    for k,x in dict(occurrence=o.name,part=label,drawing=drawing,finish='Inspection color',channel=key,
           confidence='E',groupID='passages',basis='Fluid space only. Routes and bore sizes estimated.').items():o[k]=x
bpy.ops.export_scene.gltf(filepath=str(root/'dist/assets/ez36-passages.glb'),export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/EnginePassages.blend'),compress=True)
