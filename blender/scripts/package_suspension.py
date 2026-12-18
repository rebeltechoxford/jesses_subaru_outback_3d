"""Isolated packaging and static wheel fit tests on a copy made in the GUI."""
import bpy
from pathlib import Path
root=Path.cwd()
assert Path(bpy.data.filepath)==root/'.work/brake-source.blend'
s=bpy.context.scene
c=s.collection.children['03 | Running gear']
assert len(c.objects)==len({o['occurrence'] for o in c.objects})==1350
assert sum('faceMM' in o for o in c.objects)==20
assert 'BR | Surface review' in bpy.data.scenes
def verify_wheels(s):
    from mathutils import Vector
    body=bpy.data.scenes['BR | Surface review']
    s=bpy.context.scene
    body.view_layers[0].update()
    ws={o['occurrence']:o for o in body.objects if o.get('layer')=='wheel'}
    errors=[]
    for o in s.objects:
        if 'faceMM' in o:
            key=o['occurrence'].replace('running.','ref.').replace('stud','lug')
            w=ws[key]
            center=w.matrix_world@(sum((Vector(v) for v in w.bound_box),Vector((0,0,0)))/8)
            errors.append((Vector(o['faceMM'])[1]-center[1]*1000)**2+(Vector(o['faceMM'])[2]-center[2]*1000)**2)
    print(len(errors),max(errors)**.5)
    assert len(errors)==20 and max(errors)**.5<.01
    from mathutils.bvhtree import BVHTree
    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
    s=bpy.context.scene
    body=bpy.data.scenes['BR | Surface review']
    for wheel in body.objects:
        if not wheel.get('occurrence','').endswith(('.tire','.barrel')):continue
        a=tree(wheel)
        hits=[]
        for o in s.objects:
            if o['side'] not in [wheel['occurrence'].split('.')[2],'pair'] or o['layer']!=wheel['occurrence'].split('.')[1]:continue
            if a.overlap(tree(o)):hits.append(o.name)
        assert not hits,hits

    print('PASS stud axes and static wheel sections, including valve pass-through')
verify_wheels(s)
for other in list(bpy.data.scenes):
    if other!=s:bpy.data.scenes.remove(other)
for mat in bpy.data.materials:
    if mat.get('surface_sample') and mat.asset_data:
        mat.asset_clear()
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(bpy.data.objects)==1350
c.name='03 | Suspension'
assert c.name=='03 | Suspension'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/Suspension.blend'),compress=True)
import sys
if '--isolated' in sys.argv:
    print('PASS isolated suspension package')
    raise SystemExit(0)
master=root/'blender/master/Subaru_Outback_2010_Master.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene
if '03 | Suspension' not in s.collection.children:
    system03=root/'blender/systems/Suspension.blend'
    if system03.is_file():
        with bpy.data.libraries.load(str(system03),link=True) as (src,dst):
            dst.collections=['03 | Suspension']
        running=dst.collections[0]
        assert len(running.all_objects)==1350
        s.collection.children.link(running)
        bpy.context.view_layer.layer_collection.children[running.name].exclude=True
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
assert len(s.collection.children['03 | Suspension'].all_objects)==1350
print('PASS suspension package')
