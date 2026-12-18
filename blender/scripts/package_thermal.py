"""Isolate packed material assets from the disposable copy, then verify on reopen."""
from pathlib import Path
import bpy
root=Path.cwd()
src=root/'.work/thermal-source.blend'
dst=root/'blender/materials/Thermal.blend'
path=Path(bpy.data.filepath)
assert bpy.app.background and path in (src,dst)
s=bpy.data.scenes['BR | Thermal surface samples']
bpy.context.window.scene=s
if path==src:
    for scene in list(bpy.data.scenes):
        if scene!=s:bpy.data.scenes.remove(scene)
    keep={ob.active_material for ob in s.objects}
    for block in [bpy.data.materials,bpy.data.images,bpy.data.objects,bpy.data.meshes,bpy.data.collections]:
        for item in list(block):
            if item not in keep and item.use_fake_user:item.use_fake_user=False
    bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(s.objects)==3 and len(bpy.data.scenes)==1
materials={ob.active_material for ob in s.objects}
assert len(materials)==2 and len(bpy.data.objects)==3
for m in materials:
    assert m.asset_data and m['tile_mm']==152.4
    textures=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(textures)==3 and all(im.packed_file and im.size[0]==1024 for im in textures)
if path==src:
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('Checked library',len(materials),len(s.objects),len(bpy.data.images))
