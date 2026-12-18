"""Apply in visible Blender after assembling the wheel study and generating brake_surfaces.py maps."""
import bpy
from mathutils import Vector
R='D:/3D/jesses_subaru_outback_3d/'
scene=bpy.data.scenes['BR | Brake survey']
current=bpy.context.scene
bpy.context.window.scene=scene
assert len(scene.objects)==1350
def mapped(prefix,label):
    m=bpy.data.materials.get(label) or bpy.data.materials.new(label)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    nodes.clear()
    def node(kind,x,y):
        n=nodes.new(kind)
        n.location=(x,y)
        return n
    def link(a,b):m.node_tree.links.new(a,b)
    p=node('ShaderNodeBsdfPrincipled',0,250)
    link(p.outputs[0],node('ShaderNodeOutputMaterial',340,250).inputs[0])
    def tex(suffix,y):
        n=node('ShaderNodeTexImage',-690,y)
        im=bpy.data.images.load(R+'.work/thermal/'+prefix+suffix+'.png',check_existing=False)
        if suffix!='Color': im.colorspace_settings.name='Non-Color'
        im.pack()
        n.image=im
        n.label=suffix
        return n.outputs[0]
    link(tex('Color',440),p.inputs['Base Color'])
    split=node('ShaderNodeSeparateColor',-315,100)
    link(tex('ORM',105),split.inputs[0])
    link(split.outputs[1],p.inputs['Roughness'])
    link(split.outputs[2],p.inputs['Metallic'])
    bump=node('ShaderNodeNormalMap',-310,-190)
    link(tex('Normal',-235),bump.inputs['Color'])
    link(bump.outputs[0],p.inputs['Normal'])
    m['brakeSurface']=prefix
    m['basis']='Appearance estimate from the wheel brake study'
    return m

coatings={key:mapped(key,'BR | '+name) for key,name in [
    ('Disc','Turned brake track'),('Backing','Stamped shield finish'),
    ('Casting','Textured caliper casting'),('Lining','Pad and shoe compound')]}
counts={key:0 for key in coatings}
for ob in scene.objects:
    name=ob['occurrence'].split('.')[-1]
    group=ob['part']
    mat=ob.active_material
    key=mat.get('brakeSurface')
    if group=='rotor' and name in ('friction0','friction1'):key='Disc'
    elif group=='shield' or (group=='parking' and name=='shoePlate'):key='Backing'
    elif 'Friction compound' in mat.name:key='Lining'
    elif 'Caliper cast zinc' in mat.name:key='Casting'
    if key not in coatings:continue
    counts[key]+=1
    ob.active_material=coatings[key]
    ob['brakeFinish']=key
    mesh=ob.data
    uv=mesh.uv_layers.active or mesh.uv_layers.new(name='Brake finish')
    center=sum((Vector(c) for c in ob.bound_box),Vector())/8
    pitch={'Disc':.336,'Backing':.208,'Casting':.144,'Lining':.095}[key]
    for f in mesh.polygons:
        weights=[abs(q) for q in f.normal]
        axis=weights.index(max(weights))
        for i in f.loop_indices:
            point=mesh.vertices[mesh.loops[i].vertex_index].co-center
            uv.data[i].uv=(.5+point[(axis+1)%3]/pitch,.5+point[(axis+2)%3]/pitch)
    mesh.update()
    mesh.calc_loop_triangles()
    for t in mesh.loop_triangles:
        a,b,c=[uv.data[i].uv.copy() for i in t.loops]
        assert abs((b-a).cross(c-a))>1e-11,ob.name
assert counts['Disc']==8 and counts['Lining']==20,counts
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/suspension.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/brake-source.blend',copy=True,compress=True)
bpy.context.window.scene=current
print('Wheel brake surfaces',counts)
