"""Phase 04. Run in the visible Blender session via Blender MCP.
Local millimetres, Y toward the cabin. BR-00076 mounting face is Y=0.
"""
import bpy, bmesh, math
from math import cos, sin, tau, radians
from mathutils import Vector as V, Matrix
R = 'D:/3D/jesses_subaru_outback_3d/'
title = 'BR | Pedal and hydraulics'
S = bpy.data.scenes.get(title) or bpy.data.scenes.new(title)
bpy.context.window.scene = S
S.unit_settings.system = 'METRIC'
S.unit_settings.length_unit = 'MILLIMETERS'
for o in list(S.objects):
    if o.get('brakeStudy'): bpy.data.objects.remove(o, do_unlink=True)
assert not len(S.objects)
X,Y,Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
mats = {}
def material(name, color, metal, rough):
    m = bpy.data.materials.get('BC '+name) or bpy.data.materials.new('BC '+name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m.diffuse_color = (*color,1)
    p.inputs['Base Color'].default_value = (*color,1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    mats[name] = m
material('shell',(.032,.041,.052),.56,.28)
material('enamel',(.062,.074,.088),.54,.38)
material('cast',(.44,.48,.52),.78,.38)
material('plate',(.29,.33,.36),.78,.29)
material('zinc',(.52,.43,.245),.8,.29)
material('nickel',(.58,.6,.64),.87,.21)
material('rubber',(.016,.019,.022),.04,.69)
material('tread',(.028,.032,.038),.03,.57)
material('nylon',(.80,.745,.57),.01,.37)
material('ivory',(.94,.89,.74),.03,.32)
material('cap',(.024,.028,.034),.04,.38)
material('mark',(.94,.59,.044),.035,.38)
material('switch',(.092,.22,.23),.04,.39)
parts=[]
def add(name, pts, faces, mat, move=(0,0,0), edge=0):
    mesh=bpy.data.meshes.new('BC '+name)
    mesh.from_pydata([V(p)*.001 for p in pts],[],faces)
    mesh.materials.append(mats[mat])
    o=bpy.data.objects.new('BC '+name,mesh)
    S.collection.objects.link(o)
    o['brakeStudy']=True
    o['groupID']=group
    o['part']=name
    o['spreadMM']=list(move)
    o['occurrence']='brake.'+group+'.'+name.lower().replace(' ','.')
    parts.append(o)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if edge:
        bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.45],offset=edge*.001,segments=4,clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    return o
def loft(name,rows,mat,move=(0,0,0),edge=0,loop=False):
    n=len(rows[0])
    faces=[] if loop else [list(range(n)),list(range((len(rows)-1)*n,len(rows)*n))]
    for j in range(len(rows) if loop else len(rows)-1):
        k=(j+1)%len(rows)
        for i in range(n):
            q=(i+1)%n
            faces.append((j*n+i,j*n+q,k*n+q,k*n+i))
    return add(name,[p for row in rows for p in row],faces,mat,move,edge)
def spin(name,c,axis,profile,mat,move=(0,0,0),bore=0,n=64):
    a=axis.normalized()
    u=Z if abs(a.z)<.001 else X
    v=a.cross(u)
    rows=list(profile)
    if bore: rows.extend([(profile[-1][0],bore),(profile[0][0],bore)])
    return loft(name,[[V(c)+a*t+r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)] for t,r in rows],mat,move,loop=bool(bore))
def cyl(name,c,a,r,h,m,move=(0,0,0),bore=0,n=48):
    b=min(.48,r*.10,h*.18)
    return spin(name,c,a,[(-h/2,r-b),(-h/2+b,r),(h/2-b,r),(h/2,r-b)],m,move,bore,n)
def box(name,c,size,m,edge=1,move=(0,0,0),angle=0,axis='X'):
    rot=Matrix.Rotation(radians(angle),3,axis)
    return loft(name,[[V(c)+rot@V((x*size[0]/2,y*size[1]/2,z*size[2]/2)) for x,y in [(-1,-1),(-1,1),(1,1),(1,-1)]] for z in (-1,1)],m,move,edge)
def drill(o,c,a,r,h):
    tool=cyl('Tool',c,a,r,h,'plate')
    mod=o.modifiers.new('Bore','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=tool
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    parts.remove(tool)
    bpy.data.objects.remove(tool,do_unlink=True)
def nut(name,c,axis,r,h,inner,move=(0,0,0)):
    cyl(name+' flange',V(c)-axis*(h/2+.72),axis,r+1,1.44,'plate',move,inner)
    return cyl(name,c,axis,r,h,'zinc',move,inner/cos(tau/12),6)
group='booster'
spin('Tandem vacuum shell',(0,0,0),Y,[(-146,52),(-145,71),(-142,90),(-138,99),(-133,106),(-129,109),(-124,110),(-99,114),(-97,118),(-86,119),(-82,122),(-72,125),(-64,126),(-28,126),(-22,124),(-17,120),(-11,109),(-5,91),(-2,78),(0,68)],'shell',n=128)
spin('Rolled shell seam',(0,0,0),Y,[(-60,126.1),(-59,129),(-58,130.5),(-56,131),(-43,131),(-41,130.5),(-40,129),(-39,126.1)],'enamel',bore=126,n=128)
cyl('Forward press step',(0,-97,0),Y,119.8,3,'enamel',bore=114,n=96)
cyl('Vacuum grommet',(-47,-145,60),Y,16,12,'rubber',bore=9)
cyl('Check valve',(-47,-155,60),Y,13,10,'cap')
cyl('Vacuum elbow',(-47,-164,60),Y,8,12,'cap')
cyl('Hose spigot',(-47,-166,76),Z,7,33,'cap',bore=4.5)
cyl('Spigot bead',(-47,-166,90),Z,8,3,'cap',bore=7)
for s in [-1,1]:
    cyl('Master stud '+str(s),(s*43,-163,0),Y,4,34,'plate')
    nut('Master nut '+str(s),(s*43,-160.44,0),-Y,7.7,6,4.1,(0,-146,0))
    for t in [-1,1]:
        k=str(s)+' '+str(t)
        cyl('Bulkhead stud '+k,(s*34,18,t*43),Y,4,36,'plate')
        nut('Bulkhead nut '+k,(s*34,12.94,t*43),Y,7.8,7,4.1,(0,145,0))
group='linkage'
spin('Input bellows',(0,0,0),Y,[(0,29),(4,30),(14,29),(16,26),(26,26),(29,22),(34,22),(37,16),(39,16),(41,22),(45,22),(48,16),(50,16),(53,21),(57,21),(60,15),(62,15),(65,20),(69,20),(72,11),(74,10)],'rubber',bore=6)
cyl('Operating rod',(0,86,0),Y,5.8,55,'nickel',(0,36,0))
nut('Rod locknut',(0,101,0),Y,10.5,8,6,(0,36,0))
box('Clevis shoulder',(0,110,0),(25,10,22),'zinc',2,(0,36,0))
for s in [-1,1]:
    lug=box('Clevis ear '+str(s),(s*10,130,0),(5,38,22),'zinc',2,(0,36,0))
    drill(lug,(s*10,136.5,0),X,5.2,10)
cyl('Clevis pin',(1.5,136.5,0),X,5,29,'nickel',(70,36,0))
cyl('Pin head',(-14.5,136.5,0),X,8,3,'nickel',(70,36,0))
cyl('Pin clip',(14,136.5,0),X,6.5,1,'zinc',(96,36,0),5)
group='pedal'
p=(0,146,0)
plate=box('Pedal mounting plate',(0,4,0),(108,8,118),'plate',3,p)
drill(plate,(0,4,0),Y,33,20)
for s in [-1,1]:
    for t in [-1,1]:drill(plate,(34*s,4,43*t),Y,4.4,20)
    cheek=loft('Pivot cheek '+str(s),[[(s*(31+16*max(0,min(1,(64-y)/25)))+x,y,z) for y,z in [(8,13),(8,58),(39,73),(64,85),(112,108),(154,106),(170,69),(157,49),(123,47),(64,30),(39,22)]] for x in [-2,2]],'plate',p,1)
    drill(cheek,(s*31,128,72),X,7.4,15)
    box('Bracket return '+str(s),(s*24,86,95),(15,55,3),'plate',.9,p,25.3)
sw=box('Switch mount',(0,159,41),(65,5,42),'plate',1,p)
drill(sw,(0,159,34),Y,7.3,14)
cyl('Pivot bolt',(0,128,72),X,7,86,'nickel',p)
cyl('Pivot barrel',(0,128,72),X,14,50,'enamel',p,9)
cyl('Pivot bushing',(0,128,72),X,9,56,'rubber',p,7.1)
cyl('Pivot head',(-37,128,72),X,12,8,'plate',p,n=6)
nut('Pivot nut',(37.94,128,72),X,11.8,7,7.1,p)
arm=loft('Formed pedal arm',[[ (x,y+dy*w,z) for x,dy in [(-6,-1),(6,-1),(6,1),(-6,1)]] for y,z,w in [(128,62,11),(131,39,14),(139,-38,14),(141,-55,13.5),(143,-73,13),(146,-89,12.5),(150,-105,12),(155,-121,12),(161,-136,12),(169,-151,11.5),(178,-165,11),(189,-180,11),(201,-194,11),(221,-214,5)]],'enamel',p,1.6)
drill(arm,(0,136.5,0),X,5.25,24)
cyl('Stop switch plunger',(0,149,34),Y,4.5,8,'ivory',p)
cyl('Stop switch thread',(0,165,34),Y,7,26,'cap',p)
nut('Switch locknut',(0,165.94,34),Y,10,6,7.1,p)
box('Stop light switch',(0,188,34),(26,24,24),'switch',3,p)
box('Switch socket',(0,205,34),(20,14,16),'cap',2,p)
def pad(name,c,size,mat,e,shift):
    box(name,V((0,224,-216))+Matrix.Rotation(radians(-26),3,'X')@V(c),size,mat,e,(0,146+shift,0),-26)
pad('Shoe plate',(0,0,0),(101,6,55),'enamel',2,0)
pad('Automatic pedal pad',(0,9,0),(112,13,64),'rubber',6,55)
for t in (-1,1):
    for i in range(-6,7):
        pad('Tread '+str(t)+' '+str(i),(7.55*i,16.5,t*13),(3,2.2,21),'tread',1,55)
pad('Center rib',(0,16.5,0),(99,2.2,2.6),'tread',1,55)
group='master'
m=(0,-102,0)
cyl('Face seal',(0,-147,0),Y,28,2,'rubber',(0,-52,0),16)
base=box('Mounting flange',(0,-152,0),(105,8,28),'cast',3,m)
for s in [-1,1]:
    drill(base,(43*s,-152,0),Y,4.4,20)
drill(base,(0,-152,0),Y,12.1,20)
spin('Tandem cylinder',(0,0,0),Y,[(-295,15),(-292,18),(-281,18),(-279,20),(-270,20),(-266,18),(-218,18),(-211,20),(-200,20),(-190,23),(-178,27),(-165,30),(-155,32),(-148,32)],'cast',m,11.9,80)
cyl('Nose blank',(0,-296,0),Y,15,2,'cast',m)
cyl('Primary piston face',(0,-150,0),Y,11.8,6,'nickel',m)
for i,y in enumerate([-268,-208]):
    for s in [-1,1]:
        cyl('Cast boss '+str(i)+str(s),(s*21,y,0),X,12.5,17,'cast',m,4.8)
        if s==1:cyl('Circuit outlet '+str(i+1),(31,y,0),X,10.6,3,'nickel',m,4.8)
    cyl('Feed tower '+str(i+1),(0,y,24),Z,13.6,18,'cast',m,7.8)
    cyl('Reservoir seal '+str(i+1),(0,y,34.5),Z,11.5,4,'rubber',(0,-102,30),6.1)
    group='reservoir'
    cyl('Feed neck '+str(i+1),(0,y,40),Z,6,15,'nylon',(0,-102,69),3.8)
    group='master'
tab=box('Retainer boss',(0,-237,25),(13,22,26),'cast',2,m)
drill(tab,(0,-237,31),X,2.4,25)
cyl('Tank roll pin',(0,-237,31),X,2.2,33,'plate',(73,-102,0),1.4)
group='reservoir'
tankMove=(0,-102,69)
for s in [-1,1]:
    tab=box('Tank clip '+str(s),(s*10,-237,36),(5,17,21),'nylon',2,tankMove)
    drill(tab,(s*10,-237,31),X,2.4,10)
def tank(name,levels,mat):
    # Rounded asymmetric mould, with the filler toward the nose.
    rows=[]
    for z,w,l,r in levels:
        row=[]
        for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(9):
                angle=(i+j/8)*tau/4
                row.append((a*(w-r)+r*cos(angle),-237+b*(l-r)+r*sin(angle),z))
        rows.append(row)
    return loft(name,rows,mat,tankMove)
tank('Reservoir lower shell',[(46,23,45,16),(48,26,48,19),(53,28,51,20),(81,32,55,23),(83,32.3,55.3,23)],'nylon')
tank('Mould seam',[(83,34,57,24),(84,35,58,25),(87,35,58,25),(88,34,57,24)],'ivory')
tank('Reservoir lid',[(88,32.5,55,23),(97,31,53,22),(100,29,51,21),(102,26,48,21)],'ivory')
cyl('Filler neck',(0,-257,108),Z,22,12,'nylon',tankMove,18)
cyl('Filler lip',(0,-257,115),Z,23,3,'ivory',tankMove,18)
box('Fluid level sender',(27,-232,60),(15,28,17),'cap',2,tankMove)
box('Level connector',(36,-232,60),(12,21,12),'enamel',1.5,tankMove)
for z in [63,76]:
    box('Level mark '+str(z),(-30-(z-63)*.14,-238,z),(1.6,22,1.3),'ivory',.4,tankMove)
f=(0,-102,124)
spin('Filler filter',(0,-257,0),Z,[(103,12),(104,14),(116.5,16),(117,19),(118,19)],'nylon',f,11)
cyl('Filter screen',(0,-257,104),Z,11,1.5,'plate',f)
cap=(0,-102,171)
spin('Reservoir cap',(0,-257,0),Z,[(112,24.3),(113,25),(123,25),(125,23)],'cap',cap,23.1)
cyl('Cap crown',(0,-257,124),Z,23,3,'cap',cap)
for i in range(36):
    a=tau*i/36
    box('Cap grip '+str(i),(25*cos(a),-257+25*sin(a),118),(2,2.5,9),'tread',.65,cap,math.degrees(a),'Z')
cyl('Cap emblem',(0,-257,125.85),Z,9,.7,'mark',cap,7.7)
box('Emblem stroke',(0,-257,125.85),(2,7,.7),'mark',.28,cap)
cyl('Emblem dot',(0,-262.5,125.85),Z,1.1,.7,'mark',cap)
assert len({o['occurrence'] for o in parts})==len(parts)
for o in parts:
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0,o.name
    for face in bm.faces: face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.68
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/brake-control.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=(0,-.02,-.04)
        rv.view_distance=.84
        rv.view_rotation=V((-1,.48,-.32)).to_track_quat('-Z','Y')
S['status']='Phase 04 local brake controls preview. See documentation/brake-control.md'
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/control-source.blend',copy=True,compress=True)
print('Brake control export',len(parts))
