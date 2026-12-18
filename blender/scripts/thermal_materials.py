"""Run in visible Blender via MCP after scripts/thermal_surfaces.py and the parking study."""
import bpy, math
from mathutils import Vector
R='D:/3D/jesses_subaru_outback_3d/'
base=bpy.data.scenes['BR | Parking drive']
title='BR | Thermal surface samples'
S=bpy.data.scenes.get(title) or bpy.data.scenes.new(title)
bpy.context.window.scene=S
for ob in list(S.objects):
    if ob.get('thermalSample'):bpy.data.objects.remove(ob,do_unlink=True)
assert not len(S.objects)
def finish(prefix,label):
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
    m['tile_mm']=152.4
    m['surface_sample']=prefix
    m.asset_mark()
    m.asset_data.description=label+' | 152.4 mm UV repeat, packed PBR maps. Appearance only.'
    return m
def sample(key,part,mat,offset):
    src=next(o for o in base.objects if o.get('part')==part)
    mesh=src.data.copy()
    mesh.name='BR surface '+key
    mesh.materials.clear()
    mesh.materials.append(mat)
    ob=bpy.data.objects.new('BR '+key,mesh)
    ob['thermalSample']=key
    S.collection.objects.link(ob)
    ob.location=(offset,0,0)
    uv=mesh.uv_layers.new(name='Thermal')
    center=Vector((0,1.584,.334) if part=='Chamber' else (0,2.26,.33))
    for vert in mesh.vertices:vert.co-=center
    for face in mesh.polygons:
        ref=None
        for i in face.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            if part=='Chamber':
                a=math.atan2(z,x)/math.tau
                if ref is None:ref=a
                a+=round(ref-a)
                # Two tile repeats around the barrel, one tape course per turn.
                U=2*a
                V=y/.1524+(a*.25 if key=='wrap' else 0)
            else:
                U=(x+math.copysign(max(0,.04-z)*.83,x))/.1524
                V=y/.1524
            uv.data[i].uv=(U,V)
    mesh.update()
    ob.select_set(True)
    return ob
wrap=finish('Basalt','BR | Basalt twill · spiral lap')
foil=finish('Alloy','BR | Embossed alloy · heat shield')
sample('wrap','Chamber',wrap,-.216)
sample('foil','Chamber',foil,-.072)
sample('shield','Tunnel heat shield',foil,.156)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/thermal.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB',export_tangents=True)
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/thermal-source.blend',copy=True,compress=True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=Vector((0,0,0))
        rv.view_distance=.83
        rv.view_rotation=Vector((-.44,.21,-1)).to_track_quat('-Z','Y')
print('Thermal library',len(S.objects))
