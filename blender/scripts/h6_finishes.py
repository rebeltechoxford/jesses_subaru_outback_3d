"""Finish both current Blender studies via visible MCP. Run after geometry and sample generation."""
import bpy,math
from mathutils import Vector
R='D:/3D/jesses_subaru_outback_3d/'
frames=bpy.data.scenes['BR | Mount survey']
parking=bpy.data.scenes['BR | Parking drive']
assert len(frames.objects)==906 and len(parking.objects)==324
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
    m['h6Surface']=prefix
    m['basis']='Estimated from 2010 manual and 2011 / 2013 3.6R photos'
    return m
press=finish('Press','BR | Pressed shield sheet')
chamber=finish('Chamber','BR | Chamber with pressings')
pipe=finish('Pipe','BR | Heat tinted tube')
case=finish('Case','BR | Rolled silencer case')
def simple(label,c,metal,rough):
    m=bpy.data.materials.get('BR | '+label) or bpy.data.materials.new('BR | '+label)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for name,val in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough)]:
        p.inputs[name].default_value=val
    return m
edge=simple('Folded shield edge',(.46,.44,.40),.79,.42)
roll=simple('Crimped seam',(.29,.245,.19),.82,.39)
tip=simple('Tail collar',(.52,.52,.51),.88,.25)
weld=simple('Heat affected weld',(.155,.096,.062),.68,.52)
flange=simple('Flange plate',(.22,.20,.18),.73,.49)
def apply(o,mat,category):
    o.data.materials[0]=mat
    o['finish']=category
    o['finishEvidence']='Appearance estimate'
    if mat not in (press,chamber,pipe,case):return
    mesh=o.data
    uv=mesh.uv_layers.get('BR finish') or mesh.uv_layers.new(name='BR finish')
    # Loft rows follow the bending tube, with angular seams split in UV only.
    coords={}
    if mat==pipe and o['part']!='Collector':
        length=0
        rows=len(mesh.vertices)//24
        assert rows*24==len(mesh.vertices)
        for j in range(rows):
            cen=sum((mesh.vertices[j*24+i].co for i in range(24)),Vector((0,0,0)))/24
            if j:length+=(cen-last).length
            last=cen
            for i in range(24):coords[j*24+i]=(i/24,length/.193)
    for face in mesh.polygons:
        ref=None
        for k in face.loop_indices:
            i=mesh.loops[k].vertex_index
            x,y,z=mesh.vertices[i].co
            if mat==press:
                u=(x+math.copysign(max(0,.37-z)*.83,x) if o.get('part')=='Tunnel heat shield' else x)/.256
                v=y/.256
            elif mat==chamber:
                u=math.atan2(z-.334,x)/math.tau
                v=(y-1.324)/.52
            elif mat==case:
                cx=math.copysign(.473+.018*max(0,min(1,(y-3.29)/.15)),x)
                if abs(face.normal.y)>.9:
                    u,v=x/.29,z/.29
                else:
                    u=math.atan2((z-.357)/.077,(x-cx)/.104)/math.tau
                    v=(y-3.2)/.29
            elif coords:u,v=coords[i]
            else:u,v=(x+z*.37)/.16,(y+z*.41)/.19
            if ref is None:ref=u
            if mat!=press:u+=round(ref-u)
            uv.data[k].uv=(u,v)
    mesh.update()
for o in frames.objects:
    if o['part'] in ('heat','heatL','heatR') and '.fix' not in o['occurrence']:
        apply(o,edge if o['occurrence'].endswith('.hem') else press,'Shield')
for o in parking.objects:
    name=o['part']
    if name=='Tunnel heat shield':apply(o,press,'Shield')
    elif name.startswith('Shield ') and not name.startswith(('Shield bolt','Shield spacer')):apply(o,edge,'Shield trim')
    elif o['groupID']=='exhaust':
        if name=='Chamber':apply(o,chamber,'Chamber')
        elif name.endswith('muffler'):apply(o,case,'Silencer')
        elif name.endswith('adapter'):apply(o,tip,'Outlet collar')
        elif 'roll ' in name or 'ring ' in name:apply(o,roll,'Rolled edge')
        elif name.startswith('Weld'):apply(o,weld,'Weld')
        elif name=='Collector' or name.endswith((' pipe',' branch',' outlet')):apply(o,pipe,'Tube')
        elif name.endswith(('stud','head')) or 'fastener' in name or 'hex' in name:
            o['finish']='Hardware'
            o['finishEvidence']='Appearance estimate'
        else:apply(o,flange,'Flange')
for scene,key in [(frames,'frames'),(parking,'epb')]:
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in scene.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=R+'dist/assets/'+key+'.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=R+'.work/'+key+'-source.blend',copy=True,compress=True)
    print(key,'finished',sum('finish' in o for o in scene.objects))
