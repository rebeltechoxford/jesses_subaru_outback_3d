"""Validate and package the visible body study from an isolated snapshot."""
from pathlib import Path
import bpy

root = Path.cwd()
assert Path(bpy.data.filepath) == root / ".work/body-source.blend"
scene = bpy.context.scene
assert scene.name == "02 | Body study"
study = scene.collection.children["02 | Body reference"]
assert len(study.all_objects) == 118
assert all(o.type == "MESH" and o.get("occurrence") for o in study.all_objects)
assert len(bpy.data.scenes) == 2
other = bpy.data.scenes["Outback 2010 | Hydraulic steering"]
assert other != scene
bpy.data.scenes.remove(other)
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(bpy.data.objects) == 118
bpy.ops.wm.save_as_mainfile(filepath=str(root / "blender/systems/BodyReference.blend"), compress=True)
