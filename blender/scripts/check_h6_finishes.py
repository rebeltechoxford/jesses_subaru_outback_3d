"""Check both packed Blender studies after reopening in background Blender."""
import bpy
from pathlib import Path
assert bpy.app.background
key=Path(bpy.data.filepath).stem
count,finished,groups={'Subframes':(906,6,{'Press'}),'ParkingBrake':(324,61,{'Press','Pipe','Case','Chamber'})}[key]
objs=list(bpy.context.scene.objects)
assert len(objs)==count and sum('finish' in o for o in objs)==finished
mats={o.active_material for o in objs if o.get('finish')}
assert not any(m.get('surface_sample') for m in mats)
assert {m['h6Surface'] for m in mats if m.get('h6Surface')}==groups
for m in mats:
    if not m.get('h6Surface'):continue
    imgs=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(imgs)==3 and all(i.packed_file and tuple(i.size)==(512,512) for i in imgs)
    assert all(o.data.uv_layers.get('BR finish') for o in objs if o.active_material==m)
print('PASS',key,count,finished,sorted(groups))
