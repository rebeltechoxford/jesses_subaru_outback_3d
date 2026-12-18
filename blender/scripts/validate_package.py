import bpy,sys,json
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
s=bpy.context.scene
system=root/'blender/systems/Steering.blend'
assert Path(bpy.data.filepath)==root/'.work/datum-source.blend'
parts={o['occurrence']:o for o in s.objects if o.type=='MESH'}
assert len(parts)==729
assert len([k for k in parts if k.startswith('ps.inlet.')])==8
count=0
for row in json.loads((root/'data/steering-baseline.json').read_text()):
    if row['key'] in {'ps.pump.%03d'%i for i in range(1,18)}: continue
    if row['key'] in {'ps.pump.%03d'%i for i in range(42,45)}: continue
    if row['key'] in {'ps.lines.%03d'%i for i in range(71,84)}: continue
    x,y,z=row['originMM']
    o=parts[row['key']]
    assert (o.matrix_world.translation*1000-Vector((x,-z,y))).length<.003,row['key']
    count+=1
assert count==720
assert abs(parts['ps.wheel.001'].dimensions.x-.375)<1e-6
assert len(bpy.data.collections['00 | Vehicle datums'].objects)==8
materials={m for m in bpy.data.materials if m.asset_data}
assert len(materials)==6
bpy.data.libraries.write(str(root/'blender/materials/Automotive.blend'),materials,compress=True,fake_user=True)
# Package a lightweight master using only the local system just saved in the GUI.
local=bpy.data.collections['01 | Hydraulic steering']
bpy.data.batch_remove(ids=list(local.all_objects)+list(local.children)+[local])
bpy.ops.outliner.orphans_purge(do_recursive=True)
with bpy.data.libraries.load(str(system),link=True) as (src,dst):
    dst.collections=['01 | Hydraulic steering']
linked=dst.collections[0]
assert sum(o.type=='MESH' for o in linked.all_objects)==729
holder=bpy.data.collections.new('Unregistered | rack-local origin')
s.collection.children.link(holder)
holder.children.link(linked)
holder['alignment']='Pending physical rack mount survey. Do not infer vehicle clearance.'
# Link the independently packaged body scene.
body_path = root/'blender/systems/BodyReference.blend'
with bpy.data.libraries.load(str(body_path),link=True) as (source,target):
    target.collections=['02 | Body reference']
assert len(target.collections[0].all_objects)==644
s.collection.children.link(target.collections[0])
frame_path=root/'blender/systems/Subframes.blend'
with bpy.data.libraries.load(str(frame_path),link=True) as (source,target):
    target.collections=['02 | Subframes']
frames=target.collections[0]
assert len(frames.all_objects)==906
s.collection.children.link(frames)
bpy.context.view_layer.layer_collection.children[frames.name].exclude=True
system03=root/'blender/systems/Suspension.blend'
if system03.is_file():
    with bpy.data.libraries.load(str(system03),link=True) as (src,dst):
        dst.collections=['03 | Suspension']
    running=dst.collections[0]
    assert len(running.all_objects)==1350
    s.collection.children.link(running)
    bpy.context.view_layer.layer_collection.children[running.name].exclude=True
# Open on the vehicle reference. The unregistered steering remains accessible separately.
layer=bpy.context.view_layer.layer_collection.children[holder.name]
layer.exclude=True
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            rv=area.spaces.active.region_3d
            rv.view_location=(0,1.43,.78)
            rv.view_distance=4.6


s['configuration']='US Outback 3.6R Limited | 2010-02 | EZ36D | 5EAT | LHD'
s['axes']='+X driver, -Y forward, +Z up. Vehicle origin on ground below front axle.'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/master/Subaru_Outback_2010_Master.blend'),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('PASS',count,'origins, wheel scale, six materials, linked assembly:',linked.library.filepath)
