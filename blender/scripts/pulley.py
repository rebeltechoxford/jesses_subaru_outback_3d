import bpy, math, bmesh
from math import pi,cos,sin
R='D:/3D/jesses_subaru_outback_3d/'
assert bpy.data.filepath.endswith('Baseline-review.blend')
s=bpy.context.scene
coll=bpy.data.collections['04 | Power steering pump']
assert 'ps.pump.pulley' not in bpy.data.objects
origin=(-.238,-.310,.231)
# Section in mm (radius, forward offset). E reconstruction within inherited belt envelope.
section=[(5,-14),(12,-14),(14,8),(16,10),(48,10),(51,7),(51,-13),(56,-13),(57.5,-12),(57.5,-10.5)]
for i in range(6):
    z=-10.5+i*3.5
    section.extend([(55.2,z+1.45),(55.2,z+2.05),(57.5,z+3.5)])
section.extend([(57.5,12),(56,13),(51,13),(49,15),(16,15),(13,17),(11,20),(5,20)])
n=128
verts=[(r*cos(2*pi*i/n)/1000,-z/1000,r*sin(2*pi*i/n)/1000) for r,z in section for i in range(n)]
faces=[]
for j in range(len(section)):
    a=j*n
    b=((j+1)%len(section))*n
    for i in range(n):
        k=(i+1)%n
        faces.append((a+i,a+k,b+k,b+i))
m=bpy.data.meshes.new('H6 | Grooved pulley')
m.from_pydata(verts,[],faces)
m.update()
o=bpy.data.objects.new('ps.pump.pulley',m)
coll.objects.link(o)
o.location=origin
o['occurrence']=o.name
o['confidence']='E'
o['id']=4
o['reference']='PS-01065 | H6 | item 2'
bpy.ops.object.select_all(action='DESELECT')
for i in range(4):
    a=.72+i*pi/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.012,depth=.06,rotation=(pi/2,0,0),location=(origin[0]+.033*cos(a),origin[1],origin[2]+.033*sin(a)))
    tool=bpy.context.object
    mod=o.modifiers.new('Face opening','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=tool
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)
bev=o.modifiers.new('Edge breaks','BEVEL')
bev.width=.00036
bev.segments=3
bev.limit_method='ANGLE'
bev.angle_limit=.56
bpy.ops.object.modifier_apply(modifier=bev.name)
bm=bmesh.new()
bm.from_mesh(o.data)
print(len(bm.verts),bm.calc_volume(signed=True),sum(not e.is_manifold for e in bm.edges))
assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges)
for f in bm.faces: f.smooth=True
for e in bm.edges: e.smooth=e.calc_face_angle()<.65
bm.to_mesh(o.data)
bm.free()
for name,color,metal,rough in [
 ('Black oxide | pulley',(.066,.076,.09),.76,.32),
 ('Cast aluminum',(.44,.46,.48),.85,.49),
 ('Zinc plated steel',(.6,.61,.59),.9,.30),
 ('Nitrile seal',(.012,.014,.017),0,.59),
 ('EPDM hose',(.021,.023,.025),0,.66),
 ('Machined steel',(.38,.4,.42),.93,.24)]:
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1)
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    mat.use_fake_user=True
    mat.asset_mark()
o.data.materials.append(bpy.data.materials['Black oxide | pulley'])
for i in range(1,18):
    bpy.data.objects.remove(bpy.data.objects['ps.pump.%03d'%i],do_unlink=True)
o.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/pulley.glb',use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
print(o.dimensions[:])
