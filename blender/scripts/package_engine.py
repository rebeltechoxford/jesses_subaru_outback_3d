"""Extract the EZ36 exterior study from its disposable copy and verify the isolated asset."""
import bpy,bmesh
from pathlib import Path
root=Path.cwd()
src=root/'.work/ez36-source.blend'
dst=root/'blender/systems/EngineExterior.blend'
path=Path(bpy.data.filepath)
assert bpy.app.background and path in [src,dst]
s=bpy.data.scenes['BR | EZ36 exterior']
bpy.context.window.scene=s
if path==src:
    for ob in list(bpy.data.scenes):
        if ob!=s:bpy.data.scenes.remove(ob)
    for m in bpy.data.materials:
        if m.get('surface_sample') and m.asset_data:m.asset_clear()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(bpy.data.scenes)==1 and len(s.objects)==len({o['occurrence'] for o in s.objects})==625
for o in s.objects:
    assert o['engineStudy'] and o['confidence']=='E'
    bm=bmesh.new()
    bm.from_mesh(o.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
    assert bm.calc_volume(signed=True)>0 and min(f.calc_area() for f in bm.faces)>1.e-15,o.name
    bm.free()
    if path==src:
        o.name=o['occurrence']
        o.data.name=o.name
    if o.active_material.get('ezSurface'):
        assert o.data.uv_layers.active
        textures=[n.image for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE']
        assert len(textures)==3 and all(i.packed_file for i in textures)
if path==src:bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('PASS EZ36',path.name,len(s.objects))
