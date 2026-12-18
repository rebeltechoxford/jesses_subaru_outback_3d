"""Package a disposable copy from the visible MCP session and link it in the master."""
import bpy
from pathlib import Path

root=Path.cwd()
assert Path(bpy.data.filepath)==root/'.work/frames-source.blend'
s=bpy.context.scene
assert s.name=='BR | Structure'
c=s.collection.children['02 | Subframes']
assert len(c.objects)==len({o['occurrence'] for o in c.objects})==332
assert sum('anchorMM' in o for o in c.objects)==22
assert all(o.type=='MESH' and o['confidence']=='E' and o['part'] for o in c.objects)
for other in list(bpy.data.scenes):
    if other!=s:bpy.data.scenes.remove(other)
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(bpy.data.objects)==332
for o in c.objects:
    o.name=o['occurrence']
    o.data.name=o.name
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/Subframes.blend'),compress=True)
master=root/'blender/master/Subaru_Outback_2010_Master.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene
if '02 | Subframes' not in s.collection.children:
    frame_path=root/'blender/systems/Subframes.blend'
    with bpy.data.libraries.load(str(frame_path),link=True) as (source,target):
        target.collections=['02 | Subframes']
    frames=target.collections[0]
    assert len(frames.all_objects)==332
    s.collection.children.link(frames)
    bpy.context.view_layer.layer_collection.children[frames.name].exclude=True
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
assert len(s.collection.children['02 | Subframes'].all_objects)==332
print('PASS linked structure package')
