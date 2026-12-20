"""Display-only negative spaces for the EZ36D. Never add to collision solids."""
import bpy,json,bmesh
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='EZ36D | Oil passage sections'
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
cores=json.loads((root/'.work/oil06/layout.json').read_text())['paths']
for i,(label,core) in enumerate(cores.items()):
    v,f=core['mesh']
    key=core['section']
    drawing={'switch':'LU-02560','relief':'104-H6 photo 235','drill':'ME-03958','pan':'ME-03422','pump':'LU-02509','cooler':'LU-02384'}[key]
    color=((.01,.41,.9) if label.startswith(('Water','Jacket')) else
           (.8,.08,.02) if label.startswith(('Inlet','Pickup','Return','LH drain','RH drain')) else (.03,.76,.48) if label in ('Front sensing rail','Sensing chamber','Switch port') else (1,.42,.02))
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
    o=bpy.data.objects.new('core.'+str(i),mesh)
    s.collection.objects.link(o)
    mat=bpy.data.materials.new(label)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=.34
    shader.inputs['Metallic'].default_value=.19
    mesh.materials.append(mat)
    for k,x in dict(occurrence=o.name,part=label,drawing=drawing,finish='Inspection color',section=key,channel='centre',
           confidence='E',groupID='oilCore',basis='Fluid space only. Routes and bore sizes estimated.').items():o[k]=x
bpy.ops.export_scene.gltf(filepath=str(root/'dist/assets/ez36-galleries.glb'),export_extras=True,export_yup=True,export_format='GLB')
