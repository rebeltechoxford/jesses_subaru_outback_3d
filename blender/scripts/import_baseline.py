import bpy
from mathutils import Quaternion
R='D:/3D/jesses_subaru_outback_3d/'
assert not bpy.data.is_dirty and not bpy.data.filepath and set(o.name for o in bpy.data.objects)=={'Cube','Light','Camera'}
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o,do_unlink=True)
s=bpy.context.scene
s.name='Outback 2010 | Hydraulic steering'
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
s.unit_settings.scale_length=1
bpy.ops.import_scene.gltf(filepath=R+'.work/steering.glb')
objs=[o for o in s.objects if o.type=='MESH']
assert len(objs)==len({o['occurrence'] for o in objs})==753
main=bpy.data.collections.new('01 | Hydraulic steering')
s.collection.children.link(main)
for o in list(s.objects):
    if o.type=='EMPTY':
        for old in list(o.users_collection): old.objects.unlink(o)
        main.objects.link(o)
for o in objs:
    name='0'+str(o['id'])+' | '+o.parent.name
    if name not in bpy.data.collections:
        main.children.link(bpy.data.collections.new(name))
    for old in list(o.users_collection): old.objects.unlink(o)
    bpy.data.collections[name].objects.link(o)
    assert o.data.materials and len(o.data.polygons)
bpy.ops.object.select_all(action='DESELECT')
area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
v=area.spaces.active
v.overlay.show_overlays=False
v.shading.type='SOLID'
v.shading.color_type='MATERIAL'
v.shading.show_cavity=True
v.clip_start=.001
rv=v.region_3d
rv.view_perspective='ORTHO'
rv.view_rotation=Quaternion((.81,.52,.15,.23)).normalized()
rv.view_location=(0,.25,.21)
rv.view_distance=2.05
bpy.context.view_layer.update()
print(len(objs),sum(len(o.data.polygons) for o in objs),bpy.data.objects['ps.pump.001'].matrix_world.translation[:],bpy.data.objects['ps.wheel.001'].dimensions[:])
bpy.ops.wm.save_as_mainfile(filepath=R+'blender/systems/Baseline-review.blend',compress=True)
