"""Package a neutral, assembled copy of the linked study for Blender inspection."""
import bpy,re
from pathlib import Path
root=Path.cwd()
assert bpy.app.background and Path(bpy.data.filepath)==root/'.work/motion/source.blend'
study=bpy.data.scenes['BR | Linkage study']
gear=bpy.data.scenes['BR | Brake survey']
body=bpy.data.scenes['BR | Surface review']
members={o['occurrence']:o for o in gear.objects}
members.update({o['occurrence']:o for o in study.objects})
assert len(members)==1359
for o in members.values():
    if not o.get('travelOverride'):study.collection.objects.link(o)
wheels=bpy.data.collections.new('Wheels | toggle to inspect hubs')
study.collection.children.link(wheels)
for o in body.objects:
    if o.get('layer')=='wheel' and not re.search(r'\.(rotor|disc\.shadow|wear\d+|caliper)$',o['occurrence']):
        wheels.objects.link(o)
assert len(wheels.objects)==140
wheels.hide_viewport=True
bpy.context.window.scene=study
study['motionReport']='../../linked-report.json'
study['note']='Neutral pose of the fitted kinematic preview. See documentation/linked.md.'
for s in list(bpy.data.scenes):
    if s!=study:bpy.data.scenes.remove(s)
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(study.objects)==1499
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=(0,1.37,.48)
        rv.view_distance=4.6
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/LinkedTravel.blend'),compress=True)
print('Packaged',len(study.objects))
