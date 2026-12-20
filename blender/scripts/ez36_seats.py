"""Inspection copy. No second layer in the installed vehicle or closed case."""
from pathlib import Path
import json
import numpy as np
import bpy,bmesh
from mathutils import Vector

assert bpy.app.background
ROOT=Path(__file__).resolve().parents[2]
study=json.loads((ROOT/'.work/shell06/sections.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | Bearing seats'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
wanted=['Cast aluminium','Ground steel']
with bpy.data.libraries.load(str(ROOT/'blender/systems/EngineExterior.blend')) as (src,dst):
    dst.materials=['EZ36 / '+name for name in wanted]


def mesh(name,label,side,source,finish,v,f,**info):
    data=bpy.data.meshes.new(name)
    data.from_pydata([Vector(p)*.001 for p in v],[],f)
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    data.materials.append(bpy.data.materials['EZ36 / '+finish])
    for k,x in dict(occurrence=name,part=label,feature=label,phase06=True,
                    groupID='seat',channel=side,confidence='E',drawing=source,
                    finish=data.materials[0].name,**info).items():obj[k]=x
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,name
    assert min(t.calc_area() for t in bm.faces)>1e-15,name
    for t in bm.faces:t.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.55
    bm.to_mesh(data)
    bm.free()
    data.update()
    uv=data.uv_layers.new(name='Seam')
    scale=.055
    for t in data.polygons:
        pts=np.array([tuple(data.vertices[data.loops[i].vertex_index].co) for i in t.loop_indices])
        cross=np.cross(pts[1]-pts[0],pts[2]-pts[0])
        axis=int(np.argmax(abs(cross)))
        # The feed bore meets a shallow cast facet. Center the UV island
        # of those subpixel slivers to retain float precision on export.
        if abs(cross[axis])<1e-10:pts=(pts-pts[0])*4
        for i,p in zip(t.loop_indices,pts):
            uv.data[i].uv=(p[(axis+1)%3]/scale,p[(axis+2)%3]/scale)
    data.update()


oil=bpy.data.materials.new('EZ36 / Oil guide')
oil.use_nodes=True
shader=next(q for q in oil.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
shader.inputs['Base Color'].default_value=(1,.27,.006,1)
shader.inputs['Roughness'].default_value=.31
for row in study:
    mesh(row['name'],row['label'],row['side'],'ME-03958 / 104-H6 photo 221',
         row['material'],*row['mesh'],parentPart=row['source'],shellID=row['shellID'],
         basis='Cut from the installed model. Dimensions and lip location estimated.')
assert len(scene.objects)==21
bpy.ops.export_scene.gltf(filepath=str(ROOT/'dist/assets/ez36-seats.glb'),export_format='GLB',
                          export_yup=True,export_extras=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/MainSeats.blend'),compress=True)
print('Seats',len(scene.objects),'parts')
