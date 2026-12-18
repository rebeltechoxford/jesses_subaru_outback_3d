"""Phase 04. Run in the visible Blender session via Blender MCP.
Run after assigning routes from scripts/abs_routes.py in the same MCP call.
Vehicle coordinates, mm. See documentation/abs.md.
"""
import bpy, bmesh, math
from math import cos, sin, tau, radians
from mathutils import Vector as V, Matrix
R = 'D:/3D/jesses_subaru_outback_3d/'
title = 'BR | ABS and lines'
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
    m = bpy.data.materials.get('VDC '+name) or bpy.data.materials.new('VDC '+name)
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
    mesh=bpy.data.meshes.new('VDC '+name)
    mesh.from_pydata([V(p)*.001 for p in pts],[],faces)
    mesh.materials.append(mats[mat])
    o=bpy.data.objects.new('VDC '+name,mesh)
    S.collection.objects.link(o)
    o['brakeStudy']=True
    o['groupID']=group
    o['part']=name
    o['role']=role
    o['channel']=channel
    o['typeID']=kind
    o['occurrence']='abs.'+channel+'.'+name.lower().replace(' ','.')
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
    u=a.orthogonal().normalized()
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

material('blue',(.015,.19,.55),.08,.4)
material('red',(.6,.045,.02),.05,.38)
material('green',(.32,.61,.16),.04,.41)
material('pipe',(.25,.29,.28),.55,.35)
def shaft(name,a,b,r,m,n=24):
    d=b-a
    return cyl(name,(a+b)*.5,d,r,d.length,m,n=n)
def tube(name,path,r,m):
    p=[V(a) for a in path]
    ds=[(b-a).normalized() for a,b in zip(p,p[1:])]
    ts=[ds[0]]+[(a+b).normalized() for a,b in zip(ds,ds[1:])]+[ds[-1]]
    def alignment(e):return abs(e.dot(ts[0]))
    u=ts[0].cross(min([X,Y,Z],key=alignment)).normalized()
    rows=[]
    for i,t in enumerate(ts):
        if i:u=u-(ts[i-1]+t)*u.dot(t)/(1+ts[i-1].dot(t))
        v=t.cross(u)
        rows.append([a+r*(u*cos(tau*j/12)+v*sin(tau*j/12)) for a in [p[i]] for j in range(12)])
    return loft(name,rows,m)
group='module'
channel='VDC'
role='fixed'
kind='unit'
B=V(routes['block'])
body=box('Hydraulic valve block',B,(126,48,100),'cast',2.3)
box('Solenoid housing',B+Y*44,(125,40,96),'cap',4)
box('ECU gasket',B+Y*65,(127,4,98),'rubber',1)
box('Controller cover',B+Y*71,(123,9,95),'enamel',3)
box('Harness socket',B+V((-77,46,-3)),(33,57,80),'cap',4)
box('Lock lever',B+V((-90,46,-2)),(14,65,87),'enamel',3)
for i in range(5):box('Connector rib '+str(i),B+V((-97,44,i*10-21)),(3,28,3),'tread',1)
C=B-Z*9
spin('ABS return pump motor',C,-Y,[(24,34),(25,37),(27,38),(29,38),(30,36),(82,36),(85,35),(87,31),(88,26)],'shell',n=80)
cyl('Pump end seat',C-Y*89,Y,14,3,'plate')
cyl('Pump cap',C-Y*91,Y,10,3,'shell')
for i in [-1,1]:
    cyl('Motor bolt '+str(i),C+X*42*i-Y*27,Y,5,6,'plate',n=6)
    for j in [0,1]:
        cyl('Valve plug '+str(i)+' '+str(j),B+X*64*i-Z*(j*24-1),X,9,3,'plate')
    cyl('Isolator '+str(i),B+V((i*46,16,-58)),Z,13,16,'rubber')
    cyl('Mount screw '+str(i),B+V((i*46,16,-74)),Z,7,9,'zinc',n=6)
box('Mount tray',B+V((0,10,-68)),(146,93,4),'plate',1.8)
box('Mount return',B+V((71,10,-78)),(4,92,21),'plate')
for i in [-1,1]:
    box('Stay '+str(i),B+V((-71,i*29,-100)),(6,26,69),'plate',2)
    box('Shoe '+str(i),B+V((-99+i*2.5,i*29,-135)),(58-i*5,26,5),'plate',2)
    cyl('Stay bolt '+str(i),B+V((-100+i*4,i*29,-129)),Z,7,8,'zinc',n=6)
for i in [-1,1]:box('Tray edge '+str(i),B+V((0,10+45*i,-75)),(146,3,14),'plate')
group='fixed'
for channel,path in routes['pipes'].items():
    kind='hard'
    tube('Brake pipe',path,2.375,'pipe')
    a=V(path[0])
    t=(V(path[1])-a).normalized()
    cyl('Port seat',a+t*1.5,t,8.2,3,'plate',bore=2.4)
    cyl('Flare nut',a+t*8,t,7.6,10,'zinc',bore=2.4,n=6)
    cyl('Nut collar',a+t*14,t,5.2,3,'nickel',bore=2.4)
    b=V(path[-1])
    t=(V(path[-2])-b).normalized()
    cyl('Pipe union',b+t*9,t,7,14,'zinc',bore=2.4,n=6)
    if len(channel)>2:
        cyl('Master fitting',b+t*2,t,8,4,'nickel',bore=2.4)
    else:
        cyl('Hose socket',b,t,9.6,9,'plate')
        box('Spring clip',b,(19,22,3),'enamel')
    if channel in ('RL','RR'):
        for j,y in enumerate([663,1025,1371,1712,2010]):
            pt=next(p for p in path if 601<p[1]<2040)
            x=pt[0]
            cyl('Floor retainer '+str(j),(x,y,531),Y,5,12,'cap',bore=2.4)
        a,b=next((V(p),V(q)) for p,q in zip(path,path[1:]) if p[1]>2200 and min(abs(p[0]),abs(q[0]))<=398<=max(abs(p[0]),abs(q[0])))
        t=(b-a).normalized()
        cyl('Rear pass',a+t*((398 if channel=='RL' else -398)-a.x)/t.x,t,8,18,'rubber',bore=2.4)
        for j,y in enumerate([615,2142]):
            a,b=next((V(p),V(q)) for p,q in zip(path,path[1:]) if p[1]<y<=q[1])
            t=(b-a).normalized()
            cyl('Union '+str(j),a+t*(y-a.y)/t.y,t,6,23,'plate',bore=2.4,n=6)
    elif channel in ("FL","FR"):
        for j,x in enumerate([422,466]):
            a,b=next((V(p),V(q)) for p,q in zip(path,path[1:]) if min(abs(p[0]),abs(q[0]))<=x<=max(abs(p[0]),abs(q[0])) and p[0]*path[-1][0]>0)
            t=(b-a).normalized()
            cyl('Apron pass '+str(j),a+t*((x if channel=='FL' else -x)-a.x)/t.x,t,8,18,'rubber',bore=2.4)
for channel,spans in routes['spans'].items():
    front=channel.startswith('F')
    s=1 if channel.endswith('L') else -1
    group='corner'
    kind='hose'
    def pos(x,y,z):return V((x*s,y,z))
    for n,(r,line) in spans.items():
        kind=n.split('.')[0]
        role='flex'
        ob=tube(n,line,r,'rubber' if kind=='hose' else 'cap')
        ob['radius']=r
    kind='hose'
    role='hub'
    seat=V(spans['hose.lower'][1][0])
    cyl('Banjo eye',seat+X*s*6,X,10,12,'plate',bore=4)
    cyl('Union bolt',seat-X*s*3,X,8.8,7,'zinc',n=6)
    cyl('Sealing washer',seat+X*s*12.65,X,10,1.3,'zinc',bore=4)
    cyl('Banjo neck',seat+X*s*14,X,8,3,'plate')
    def ferrule(name,pts):
        a=V(pts[0])
        d=(V(pts[1])-a).normalized()
        cyl(name,a+d*10,d,7,19,'plate',bore=5.1)
        for i in [3,16]:cyl(name+' band '+str(i),a+d*i,d,7.6,2,'nickel',bore=7)
    ferrule('Ferrule',spans['hose.lower'][1])
    a=V(spans['hose.upper'][1][0])
    cyl('Mount collar',a,Z,9,16,'zinc')
    b=pos(626,31,501) if front else pos(706,2870,393)
    shaft('Hose stay',a,b,4.5,'plate')
    cyl('Stay screw',a+Z*8,Z,6,5,'plate',n=6)
    role='fixed'
    kind='lead'
    plug=V(spans['lead.upper'][1][-1])
    box('Harness plug',plug,(18,28,15),'cap',2)
    box('Connector latch',plug+Z*9,(10,16,5),'plate',1)
    cyl('Weather boot',plug+Y*14,Y,7.6,9,'rubber')
    shaft('Plug tab',plug,pos(476,125,631) if front else pos(555,2520,563),3.8,'plate')
    if not front:
        shaft('Frame tab',pos(549,2980,526),pos(503,3018,562),4,'plate')
    else:
        shaft('Apron tab',pos(522,-64,611),pos(467,-58,606),3.8,'plate')
    role='hub'
    sensor=V(spans['lead.lower'][1][0])
    cyl('Probe barrel',sensor+X*s*12,X,6,23,'cap')
    box('Magnetic pickup',sensor+X*s*35.81,(27.02,7,7),'cap',1)
    box('Sensor ear',sensor+X*s*19-Y*9,(7,26,13),'enamel',2)
    cyl('Sensor bolt',sensor+X*s*13-Y*16,X,5,6,'zinc',n=6)
    cyl('Sensor boss',sensor+X*s*25-Y*16,X,6,11,'plate')
    if front:
        q=V(spans['lead.upper'][1][0])
        shaft('Strut clip',q,pos(636,41,485),4,'plate')
        cyl('Cable bush',q,Z,6,14,'cap')
    else:
        role='arm0'
        u=V(spans['lead.arm'][1][0])
        v=V(spans['lead.arm'][1][-1])
        shaft('Upper arm strap',u,v,3.6,'plate')
        for i,a in enumerate([u,v]):
            b=a+Y*(62-i*8)-Z*13
            shaft('Arm tab '+str(i),a,b,3.8,'plate')
            cyl('Cable bush '+str(i),a,X,6.6,14,'cap')
            cyl('Arm tab screw '+str(i),b,Z,5.5,10,'zinc',n=6)
    a=V(spans['lead.upper'][1][0])
    b=V(spans['lead.upper'][1][1])
    cyl('ID collar',a,(b-a),4.2,9,'blue' if front else 'green' if s==1 else 'red')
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
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/abs.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=(0,1.32,.52)
        rv.view_distance=4.6
        rv.view_rotation=V((-1,.48,-.32)).to_track_quat('-Z','Y')
S['status']='Phase 05 EZ36 packaging estimate. See documentation/abs.md'
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/abs-source.blend',copy=True,compress=True)
print('ABS routing export',len(parts))
