"""In background Blender, verify the source copy or reopen the packaged study."""
import bpy,bmesh
from pathlib import Path
root=Path.cwd()
src=root/'.work/control-source.blend'
dst=root/'blender/systems/BrakeControls.blend'
path=Path(bpy.data.filepath)
assert bpy.app.background and path in (src,dst)
s=bpy.data.scenes['BR | Pedal and hydraulics']
bpy.context.window.scene=s
assert len(s.objects)==len({o['occurrence'] for o in s.objects})==157
for ob in s.objects:
    assert ob['brakeStudy']
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
    assert bm.calc_volume(signed=True)>0 and min(f.calc_area() for f in bm.faces)>1.e-15,ob.name
    bm.free()
if path==src:
    for scene in list(bpy.data.scenes):
        if scene!=s:bpy.data.scenes.remove(scene)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for o in s.objects:
        o.data.name=o.name
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
else:
    assert len(bpy.data.scenes)==1
print('Checked',path.name,len(s.objects))
