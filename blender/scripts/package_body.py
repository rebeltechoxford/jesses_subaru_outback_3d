"""Isolate and verify the visible surface study on a disposable snapshot."""
from pathlib import Path
import bpy

root = Path.cwd()
assert Path(bpy.data.filepath) == root / ".work/body-v3.blend"
scene = bpy.context.scene
assert scene.get('study') == 'BR exterior v3'
study = scene.collection.children['BR | Exterior']
assert len(study.all_objects) == 641
names = {o['occurrence'] for o in study.all_objects}
assert len(names) == 641
assert names.isdisjoint({'ref.apron0', 'ref.shield00', 'ref.shield01'})
assert all(o.type == 'MESH' for o in study.all_objects)
for other in list(bpy.data.scenes):
    if other != scene:
        bpy.data.scenes.remove(other)
# Exclude the standalone thermal samples retained in the live working file.
for mat in bpy.data.materials:
    if mat.get('surface_sample') and mat.asset_data:
        mat.asset_clear()
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(bpy.data.objects) == 641
scene.name = '02 | Body study'
study.name = '02 | Body reference'
for ob in study.objects:
    ob.name = ob['occurrence']
    if ob['layer']=='datum':
        ob.hide_set(True)
        ob.hide_render = True
textures = {n.image for ob in study.objects for n in ob.active_material.node_tree.nodes if n.type=='TEX_IMAGE'}
assert len(textures)==21 and all(im.packed_file and im.size[0] in (256,512) for im in textures)
assert sum(im.size[0]==512 for im in textures)==9
for image in textures:
    image.name = image.name.split('.')[0]
env = scene.world.node_tree.nodes.new('ShaderNodeTexEnvironment')
env.location = (-570,300)
env.image = bpy.data.images.load(str(root/'dist/assets/daylight.hdr'))
env.image.pack()
env.image.filepath = '//../../dist/assets/daylight.hdr'
bg = scene.world.node_tree.nodes.get('Background')
scene.world.node_tree.links.new(env.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = .74
bpy.ops.wm.save_as_mainfile(filepath=str(root / "blender/systems/BodyReference.blend"), compress=True, relative_remap=False)
