"""Phase 02 dimensional envelope. Section contours are estimates in millimeters."""
import bpy, bmesh, math
from mathutils import Vector, Quaternion
from math import pi, sin, cos
R='D:/3D/jesses_subaru_outback_3d/'
assert bpy.data.filepath.endswith('Steering.blend')
assert '02 | Body reference' not in bpy.data.collections
s=bpy.data.scenes.new('02 | Body study')
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
c=bpy.data.collections.new('02 | Body reference')
s.collection.children.link(c)
def material(name,color,metal,rough):
    mat=bpy.data.materials.new('Study | '+name)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1)
    node=mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*color,1)
    node.inputs['Metallic'].default_value=metal
    node.inputs['Roughness'].default_value=rough
    return mat
alloy=material('Satin silver',(.41,.485,.56),.62,.32)
glass=material('Tinted glazing',(.021,.053,.079),.47,.19)
trim=material('Charcoal',(.027,.035,.044),.13,.43)
tire=material('Tire envelope',(.019,.021,.026),0,.66)
light=material('Headlamp',(.68,.81,.91),.32,.22)
red=material('Tail lamp',(.58,.025,.019),.24,.25)
guide=material('Datums',(.98,.33,.035),.15,.38)
def part(name,verts,faces,mat,group='shell',smooth=False):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(p)*.001 for p in verts],[],faces)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for f in bm.faces: f.smooth=smooth
    if smooth:
        for e in bm.edges:
            if e.is_manifold:e.smooth=e.calc_face_angle()<.72
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new('ref.'+name,mesh)
    c.objects.link(obj)
    mesh.materials.append(mat)
    obj['occurrence']=obj.name
    obj['layer']=group
    obj['confidence']='E' if group!='datum' else 'A'
    return obj

def loft(name,rows,mat,group='shell',closed=False):
    n=len(rows[0])
    faces=[]
    for j in range(len(rows) if closed else len(rows)-1):
        a=j*n
        b=((j+1)%len(rows))*n
        for i in range(n):
            k=(i+1)%n
            faces.append((a+i,a+k,b+k,b+i))
    if not closed:faces.extend([tuple(range(n)),tuple(range(n*(len(rows)-1),n*len(rows)))])
    return part(name,[v for row in rows for v in row],faces,mat,group,True)
def bar(name,a,b,r,mat,group='shell'):
    a,b=Vector(a),Vector(b)
    q=Vector((0,0,1)).rotation_difference((b-a).normalized())
    return loft(name,[[p+q@Vector((r*cos(i*pi/12),r*sin(i*pi/12),0)) for i in range(24)] for p in (a,b)],mat,group)

def apply(o,md):
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=md.name)

# Longitudinal stations, half width, belt height and lower edge.
sections=[(-920,550,704,430),(-899,665,768,370),(-836,755,865,345),(-700,835,931,327),(-475,879,991,312),(-220,906,1032,302),(0,910,1053,299),(330,901,1088,299),(545,887,1100,299),(1180,879,1110,299),(1890,882,1135,299),(2380,895,1154,299),(2740,910,1167,310),(3060,899,1164,358),(3400,873,1146,396),(3600,839,1110,417),(3770,787,1016,431),(3836,698,804,453),(3860,539,728,476)]
rows=[]
for y,w,z,b in sections:
    half=[(0,b),(w*.88,b),(w*.96,b+38),(w*.987,b+108),(w,b+260),(w,z-129),(w*.985,z-64),(w*.94,z-18),(w*.81,z),(w*.54,z+18),(0,z+25)]
    rows.append([(x,y,h) for x,h in half]+[(-x,y,h) for x,h in half[-2:0:-1]])
body=loft('body',rows,alloy)
# A wheel opening is not an axle survey. Its clearance here is illustrative.
for label,y in [('front',0),('rear',2740)]:
    for sign in (-1,1):
        tool=bar('cut',(sign*580,y,350.9),(sign*1100,y,350.9),414,trim)
        mod=body.modifiers.new('Arch','BOOLEAN')
        mod.object=tool
        mod.operation='DIFFERENCE'
        apply(body,mod)
        bpy.data.objects.remove(tool,do_unlink=True)
bev=body.modifiers.new('Lip','BEVEL')
bev.width=.008
bev.segments=3
bev.angle_limit=.55
apply(body,bev)
# Glasshouse and roof.
cab=[(427,804,1102,1092),(526,810,1165,1090),(890,796,1394,1098),(1090,779,1514,1100),(1230,770,1553,1105),(1480,765,1566,1110),(2280,759,1571,1135),(2810,746,1569,1150),(3000,739,1551,1152),(3210,744,1436,1150),(3470,768,1222,1135),(3550,762,1157,1120)]
rows=[]
for y,w,t,b in cab:
    half=[(0,b-47),(w+21,b-47),(w+34,b),(w-75,b+(t-b)*.95),(w-101,t),(0,t+14)]
    rows.append([(x,y,h) for x,h in half]+[(-x,y,h) for x,h in half[-2:0:-1]])
loft('glazing',rows,glass)
rows=[]
for y,w,t,b in cab[3:9]:
    rows.append([(x,y,z) for x,z in [(-w+61,t-28),(0,t-24),(w-61,t-28),(w-70,t+9),(w-140,t+25),(0,t+30),(-w+140,t+25),(-w+70,t+9)]])
loft('roof',rows,alloy)
for sign,side in [(1,'LH'),(-1,'RH')]:
    def rail(label,path,r,mat):
        for j in range(len(path)-1):
            bar(side+'.'+label+str(j),path[j],path[j+1],r,mat)
    rail('cantrail',[(sign*(w-69),y,t-15) for y,w,t,b in cab[1:11]],24,alloy)
    rail('sill',[(sign*(w+32),y,b+3) for y,w,t,b in cab[1:11]],15,alloy)
    rail('roofbar',[(sign*589,1210,1567),(sign*589,1400,1638),(sign*589,1680,1652),(sign*589,2780,1652),(sign*589,2980,1560)],18,trim)
    for label,y,w,t,b,slant,r in [('A',541,806,1500,1098,519,32),('B',1570,767,1547,1112,67,44),('C',2600,752,1540,1148,-120,42),('D',3400,754,1544,1148,-440,65)]:
        bar(side+'.pillar'+label,(sign*(w+29),y,b),(sign*(w-65),y+slant,t),r,alloy if label in ('A','D') else trim)
    bar(side+'.rocker',(sign*848,426,342),(sign*848,2317,342),54,trim)
    for idx,y in enumerate((1250,2320)):
        bar(side+'.handle'+str(idx),(sign*890,y,1028),(sign*890,y+138,1028),14,alloy)
    for name,y,coords,mat in [('head',-865,[(330,714),(669,680),(796,800),(695,870),(356,839)],light),('tail',3672,[(406,887),(759,849),(842,1048),(445,1078)],red)]:
        loft(side+'.'+name,[[(sign*x,y+(x-330)*(.23 if name=='head' else -.15)+d,z) for x,z in coords] for d in (-28,28)],mat)
for k in range(4):
    bar('grille'+str(k),(-345,-917+k*5,638+k*53),(345,-917+k*5,638+k*53),20,trim)

# Nominal tire envelopes, wheel centers and reference axes.
for end,y in [('front',0),('rear',2740)]:
    bar(end+'.track',(-775,y,0),(775,y,0),10,guide,'datum')
    for sign,side in [(1,'LH'),(-1,'RH')]:
        ring=[]
        for dx,r in [(-112.5,216),(-112.5,310),(-105,334),(-85,350.9),(85,350.9),(105,334),(112.5,310),(112.5,216)]:
            ring.append([(sign*(775+dx),y+r*cos(i*pi/40),350.9+r*sin(i*pi/40)) for i in range(80)])
        loft(end+'.'+side+'.tire',ring,tire,'wheel',True)
        ring=[]
        for dx,r in [(89,200),(89,216),(112,216),(112,200)]:
            ring.append([(sign*(775+dx),y+r*cos(i*pi/40),350.9+r*sin(i*pi/40)) for i in range(80)])
        loft(end+'.'+side+'.rim',ring,alloy,'wheel',True)
        bar(end+'.'+side+'.center',(sign*775,y,350.9),(sign*900,y,350.9),36,guide,'wheel')
        for j in range(5):
            a=2*pi*j/5
            bar(end+'.'+side+'.spoke'+str(j),(sign*875,y,350.9),(sign*875,y+205*cos(a),350.9+205*sin(a)),17,alloy,'wheel')
bar('wheelbase',(0,0,0),(0,2740,0),9,guide,'datum')
v=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D').spaces.active
v.region_3d.view_location=(0,1.43,.78)
v.region_3d.view_distance=5.0
v.region_3d.view_rotation=Quaternion((.79,.51,.20,.32)).normalized()
v.shading.type='MATERIAL'
v.overlay.show_overlays=False
bpy.context.view_layer.update()
print(len(c.objects),body.dimensions[:])

# Wrap the light studies around the estimated bumper corners.
for sign,side in [(1,'LH'),(-1,'RH')]:
    for label,rows,mat in [
        ('head',[(367,-904,704,819),(550,-883,685,852),(710,-844,684,868),(790,-772,713,891),(845,-660,772,908),(872,-515,903,930)],light),
        ('tail',[(485,3814,817,958),(679,3793,789,993),(789,3740,804,1031),(837,3643,836,1082),(877,3500,883,1098),(889,3328,981,1038)],red)]:
        bpy.data.objects.remove(bpy.data.objects['ref.'+side+'.'+label],do_unlink=True)
        dy=1 if label=='head' else -1
        loft(side+'.'+label,[[(sign*(x+dx),y+off*dy,h) for dx,off,h in [(0,0,b),(0,0,t),(-44,80,t),(-44,80,b)]] for x,y,b,t in rows],mat)
    for end,yy in [('front',0),('rear',2740)]:
        path=[(sign*(891+17*sin(i*pi/24)),yy+422*cos(i*pi/24),350.9+422*sin(i*pi/24)) for i in range(25)]
        # A continuous reference lip keeps wheel-opening edges legible.
        rings=[]
        for i,(x,y,z) in enumerate(path):
            rings.append([(x+12*cos(j*pi/8),y+16*sin(j*pi/8)*cos(i*pi/24),z+16*sin(j*pi/8)*sin(i*pi/24)) for j in range(16)])
        loft(side+'.'+end+'.lip',rings,trim)
    bar(side+'.beltline',(sign*845,515,1085),(sign*819,3270,1142),12,trim)
    for i,y in enumerate([510,1640,2450]):
        bar(side+'.seam'+str(i),(sign*882,y,399 if i<2 else 740),(sign*886,y-18,1078),3.2,trim)
loft('lower-grille',[[(x,-918+abs(x)*.08,425),(x,-923+abs(x)*.08,575),(x,-807,575),(x,-807,425)] for x in (-486,0,486)],trim)
loft('bumper',[[(x,-918+abs(x)*.066,365),(x,-918+abs(x)*.066,430),(x,-784,430),(x,-784,365)] for x in (-648,0,648)],trim)
for o in c.objects:
    if o.name.startswith('ref.grille'):
        for vert in o.data.vertices:vert.co.y+=.020
v.region_3d.view_rotation=Quaternion((.78,.56,.18,.28)).normalized()
v.region_3d.view_distance=4.3

body=bpy.data.objects['ref.body']
body.hide_set(False)
for vert in body.data.vertices:
    x,y,z=vert.co
    if y<-.38:
        vert.co.y+=.083*min(1,(-y-.38)/.43)
for o in c.objects:
    if o.name.startswith('ref.grille'):
        for vert in o.data.vertices:vert.co.y-=.013
    if o.name=='ref.lower-grille':
        for vert in o.data.vertices:
            if vert.co.y<-.91:vert.co.y=-.918
    if o.name.endswith('.head'):
        for vert in o.data.vertices:
            if abs(vert.co.x)>.76:vert.co.x+=.018*(1 if vert.co.x>0 else -1)
    if o.name=='ref.bumper':
        for vert in o.data.vertices:
            if vert.co.y<-.90:vert.co.y=-.920
body.data.update()
v.region_3d.view_rotation=Quaternion((.78,.56,.18,.28)).normalized()

for o in c.objects:
    if o.name.startswith('ref.grille'):o.location.y+=.011
    if o.name.endswith('.head'):
        for vert in o.data.vertices:
            vert.co.x*=.98
    if o.name.endswith('.lip'):o.scale.x=.986
    if o.name.endswith('.rocker'):o.scale.x=.997
    if o.name.endswith('.tail'):o.scale.x=.991
    if o.name.endswith('pillarD'):o.scale.x=.96
bpy.context.view_layer.update()
bounds=[(min((o.matrix_world@p.co)[k] for o in c.objects for p in o.data.vertices),max((o.matrix_world@p.co)[k] for o in c.objects for p in o.data.vertices)) for k in range(3)]
print(bounds)
print([o.name for o in c.objects if max(abs((o.matrix_world@p.co).x) for p in o.data.vertices)>.9101])

assert abs(bounds[0][1]-bounds[0][0]-1.82)<.0001
assert abs(bounds[1][1]-bounds[1][0]-4.78)<.0001
assert abs(bounds[2][1]-1.67)<.0001
bpy.ops.object.select_all(action='DESELECT')
for obj in c.objects:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/structure.glb',use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/body-source.blend',copy=True,compress=True)
