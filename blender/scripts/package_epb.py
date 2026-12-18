"""In background Blender, verify the source copy or reopen the packaged study."""
import bpy,bmesh
from pathlib import Path
root=Path.cwd()
src=root/'.work/epb-source.blend'
dst=root/'blender/systems/ParkingBrake.blend'
path=Path(bpy.data.filepath)
assert bpy.app.background and path in (src,dst)
s=bpy.data.scenes['BR | Parking drive']
bpy.context.window.scene=s
assert len(s.objects)==len({o['occurrence'] for o in s.objects})==324
for ob in s.objects:
    assert ob['parkingStudy']
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
    assert bm.calc_volume(signed=True)>0 and min(f.calc_area() for f in bm.faces)>1.e-15,ob.name
    bm.free()
if path==src:
    for scene in list(bpy.data.scenes):
        if scene!=s:bpy.data.scenes.remove(scene)
    # Keep the optional thermal library out of installed packages.
    for mat in bpy.data.materials:
        if mat.get('surface_sample') and mat.asset_data:mat.asset_clear()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for o in s.objects:
        o.data.name=o.name
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
else:
    assert len(bpy.data.scenes)==1
assert not any(m.get('surface_sample') for m in bpy.data.materials)
assert sum('finish' in o for o in s.objects)==61
print('Checked',path.name,len(s.objects))
