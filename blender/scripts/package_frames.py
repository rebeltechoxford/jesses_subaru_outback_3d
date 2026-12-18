"""Package a disposable copy from the visible MCP session and link it in the master."""
import bpy
from pathlib import Path

root=Path.cwd()
assert Path(bpy.data.filepath)==root/'.work/frames-source.blend'
s=bpy.context.scene
assert s.name=='BR | Mount survey'
c=s.collection.children['02 | Survey']
assert len(c.objects)==len({o['occurrence'] for o in c.objects})==906
assert sum('anchorMM' in o for o in c.objects)==103
assert all(o.type=='MESH' and o['confidence']=='E' and o['part'] for o in c.objects)
# Verify topology, machined openings, and panel interference on the disposable copy.
import bmesh
from mathutils.bvhtree import BVHTree
def tree(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def intersects(a,b):
    return all(min(v[i] for v in a.bound_box)<=max(v[i] for v in b.bound_box)
               and max(v[i] for v in a.bound_box)>=min(v[i] for v in b.bound_box)
               for i in range(3))
openings={'apron':18,'center.LH':13,'center.RH':13,'tunnel':4,'muffler.LH':4,'muffler.RH':4,
          'frontPan':0,'heelPan':6,'cargo':1,'LH.rearCrown':3,'RH.rearCrown':3,'LH.cupTop':4,'RH.cupTop':4}
for name,holes in openings.items():
    ob=c.objects['bs.ub.'+name]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges),name
    assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2-2*holes,name
    bm.free()
    if ob['part'] in ('footwell','heel','well','rearSockets','tower'):continue
    panel=tree(ob)
    for other in c.objects:
        if other['part']==ob['part'] or not intersects(ob,other):continue
        assert not panel.overlap(tree(other)),(name,other.name)
print('PASS thirteen closed panels, aperture counts and six shield surface interference checks')
for other in list(bpy.data.scenes):
    if other!=s:bpy.data.scenes.remove(other)
# Keep the optional thermal library out of installed packages.
for mat in bpy.data.materials:
    if mat.get('surface_sample') and mat.asset_data:mat.asset_clear()
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert len(bpy.data.objects)==906
c.name='02 | Subframes'
s.name='BR | Structure'
for o in c.objects:
    o.name=o['occurrence']
    o.data.name=o.name
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/Subframes.blend'),compress=True)
import sys
if '--frames-only' in sys.argv:
    print('Finished isolated subframes')
    raise SystemExit(0)
master=root/'blender/master/Subaru_Outback_2010_Master.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene
if '02 | Subframes' not in s.collection.children:
    frame_path=root/'blender/systems/Subframes.blend'
    with bpy.data.libraries.load(str(frame_path),link=True) as (source,target):
        target.collections=['02 | Subframes']
    frames=target.collections[0]
    assert len(frames.all_objects)==906
    s.collection.children.link(frames)
    bpy.context.view_layer.layer_collection.children[frames.name].exclude=True
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
assert len(s.collection.children['02 | Subframes'].all_objects)==906
print('PASS linked structure package')
