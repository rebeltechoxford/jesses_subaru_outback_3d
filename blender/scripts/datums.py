import bpy
R='D:/3D/jesses_subaru_outback_3d/'
assert bpy.data.filepath.endswith('Steering.blend')
s=bpy.context.scene
c=bpy.data.collections.new('00 | Vehicle datums')
s.collection.children.link(c)
def datum(name,loc,kind,size,grade):
    o=bpy.data.objects.new(name,None)
    c.objects.link(o)
    o.location=loc
    o.empty_display_type=kind
    o.empty_display_size=size
    o['confidence']=grade
    o['source']='2010 US owner manual 12-2' if grade=='A' else 'Nominal tire radius or coordinate convention'
    return o
datum('Ground | Front axle projection',(0,0,0),'ARROWS',.3,'F')
datum('Centerline',(0,1.37,0),'PLAIN_AXES',1.37,'A').scale=(.001,1,.001)
for axle,y in [('Front',0),('Rear',2.740)]:
    datum(axle+' | Ground projection',(0,y,0),'PLAIN_AXES',.775,'A').scale=(1,.001,.001)
    for side,x in [('LH',.775),('RH',-.775)]:
        ref=datum(axle+' '+side+' | Nominal wheel',(x,y,.3509),'CIRCLE',.3509,'E')
        ref.rotation_euler.z=1.57079632679
        ref['loaded_height_verified']=False
        ref['ground_track_mm']=1550
        ref['track_confidence']='A'
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/datum-source.blend',copy=True,compress=True)
bpy.data.batch_remove(ids=list(c.objects)+[c])
