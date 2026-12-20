"""Installed EZ36D oil hardware. Run after oil_layout.py."""
import bpy,json,bmesh
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='EZ36D | Oil circuit hardware'
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
materials={}
for finish,color,metal,rough in [
    ('Copper',(.77,.28,.09),.92,.31),
    ('Tinplate',(.43,.48,.49),.88,.3),('Steel',(.22,.24,.26),.9,.38),
    ('Cellulose',(.73,.375,.092),0,.86),('Rubber',(.018,.023,.025),0,.68),
    ('Sealant',(.17,.19,.21),.05,.62)]:
    mat=bpy.data.materials.new(finish)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for attr,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:
        bs.inputs[attr].default_value=value
    materials[finish]=mat
with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (lib,out):
    out.materials=['EZ36 / Cast aluminium']
materials['Aluminum']=out.materials[0]
for name,info in json.loads((root/'.work/oil06/layout.json').read_text())['added'].items():
    v,f=info.pop('mesh')
    label=info['part']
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
    o=bpy.data.objects.new(name,mesh)
    s.collection.objects.link(o)
    mesh.materials.append(materials[info['finish']])
    if info['finish']=='Aluminum':
        mesh.update()
        uv=mesh.uv_layers.new(name='Casting')
        for face in mesh.polygons:
            ax=max(range(3),key=lambda i:abs(face.normal[i]))
            for i in face.loop_indices:
                p=mesh.vertices[mesh.loops[i].vertex_index].co
                uv.data[i].uv=(p[(ax+1)%3]/.142,p[(ax+2)%3]/.142)
    for k,x in dict(occurrence=name,channel='centre',groupID='oilDetail',confidence='E',
          basis='Reconstructed internal profile and placement. Dimensions estimated.',**info).items():o[k]=x
bpy.ops.export_scene.gltf(filepath=str(root/'dist/assets/ez36-oil.glb'),export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/EngineOil.blend'),compress=True)
