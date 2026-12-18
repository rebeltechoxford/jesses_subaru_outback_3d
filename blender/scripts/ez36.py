"""Build the EZ36D exterior study in visible Blender. All shape dimensions estimated except nominal bore."""
import bpy,bmesh,math
from math import cos,sin,tau,radians
from mathutils import Matrix,Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
title='BR | EZ36 exterior'
S=bpy.data.scenes.get(title) or bpy.data.scenes.new(title)
bpy.context.window.scene=S
S.unit_settings.system='METRIC'
S.unit_settings.length_unit='MILLIMETERS'
for o in list(S.objects):
    if o.get('engineStudy'):bpy.data.objects.remove(o,do_unlink=True)
assert not len(S.objects)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
mats={}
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
    m['ezSurface']=prefix
    m['basis']='2010 ME and LU drawings, used engine photos. Finish estimated.'
    return m

for key,label in [('Alloy','Cast aluminium'),('Plenum','Moulded intake'),('Enamel','Sump enamel'),('Cut','Milled deck'),('Cam','Cover alloy')]:
    mats[key]=mapped(key,'EZ36 / '+label)
def finish(key,color,metal,rough):
    name='EZ36 / '+key
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True
    n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    n.inputs['Base Color'].default_value=(*color,1)
    n.inputs['Metallic'].default_value=metal
    n.inputs['Roughness'].default_value=rough
    mats[key]=m
finish('zinc',(.38,.33,.24),.8,.39)
finish('gasket',(.089,.085,.077),.61,.56)

finish('plate',(.29,.28,.245),.86,.31)
finish('liner',(.23,.203,.17),.83,.34)
finish('rubber',(.017,.018,.016),.018,.72)
finish('label',(.95,.51,.018),.02,.38)
finish('socket',(.028,.031,.037),.03,.37)
finish('ferrule',(.45,.44,.405),.89,.25)
finish('ceramic',(.65,.62,.53),.02,.4)
role='fixed'
parts=[]
def add(name, pts, faces, mat, move=(0,0,0), edge=0):
    mesh=bpy.data.meshes.new('EZ '+name)
    mesh.from_pydata([V(p)*.001 for p in pts],[],faces)
    mesh.materials.append(mats[mat])
    o=bpy.data.objects.new('EZ '+name,mesh)
    S.collection.objects.link(o)
    o['engineStudy']=True
    o['groupID']=group
    o['part']=name
    o['drawing']=drawing
    o['moveMM']=list(shift)
    o['channel']=channel
    o['typeID']=kind
    o['occurrence']='ez.'+channel+'.'+name.lower().replace(' ','.')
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
    tool=cyl('Tool',c,a,r,h,'plate',n=72 if r>20 else 24)
    bpy.context.view_layer.update()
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


def curve(coords):
    p=[V(a) for a in coords]
    out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        d=b.lerp(a,.45);e=b.lerp(c,.45)
        out.extend([d.lerp(b,j/10).lerp(b.lerp(e,j/10),j/10) for j in range(11)])
    return out+[p[-1]]
def tube(name,coords,r,m='tube',wall=0,steps=36):
    path=curve(coords)
    ds=[(b-a).normalized() for a,b in zip(path,path[1:])]
    ts=[ds[0]]+[(a+b).normalized() for a,b in zip(ds,ds[1:])]+[ds[-1]]
    u=ts[0].cross(X if abs(ts[0].x)<.85 else Z).normalized()
    rows=[]
    for i,t in enumerate(ts):
        if i:u=(u-t*u.dot(t)).normalized()
        v=t.cross(u)
        rows.append([path[i]+r*(u*cos(tau*j/steps)+v*sin(tau*j/steps)) for j in range(steps)])
    if wall:
        rows.extend([[a+(b-a)*((r-wall)/r) for b in row] for a,row in zip(reversed(path),reversed(rows[:]))])
    ob=loft(name,rows,m,loop=bool(wall))
    ob['sides']=steps
    return ob

def bolt(name,p,a,r=6):
    cyl(name+' seat',p+a*.8,a,r+1.6,1.6,'plate',n=24)
    cyl(name+' hex',p+a*4.55,a,r,6.2,'zinc',n=6)
def outline(name,c,a,b,profile,t,mat,edge=1):
    d=a.cross(b)
    return loft(name,[[V(c)+a*u+b*v+d*w for u,v in profile] for w in [-t/2,t/2]],mat,edge=edge)
def point(x,y,z):return V((k*x,y,z))
def bridge(name,a,b,r,m='Alloy'):
    return cyl(name,(a+b)/2,b-a,r,(b-a).length,m,n=24)
def rim(name,pts,r,mat='Alloy'):
    for i,b in enumerate(pts):bridge(name+' '+str(i),pts[i-1],b,r,mat)
def setgroup(g,ref,m):
    return g,ref,m,g
def perimeter(x,y):
    return [(-x+21,-y),(x-21,-y),(x,-y+21),(x,y-21),(x-21,y),(-x+21,y),(-x,y-21),(-x,-y+21)]
for k,channel in [(1,'LH'),(-1,'RH')]:
    u=X*k
    offset=k*9
    stations=[-104+offset,offset,104+offset]
    group,drawing,shift,kind=setgroup('case','ME-04494',u*64)
    # Boxer's common crankcase seam, webs and side decks
    profile=[(0,-106),(125,-106),(146,-94),(175,-74),(175,69),(149,81),(134,94),(65,94),(52,106),(0,106)]
    block=outline('Crankcase',V((0,0,0)),u,Z,profile,362,'Alloy',4)
    deck=[(-180,-57),(-165,-75),(-70,-75),(-49,-67),(-27,-75),(32,-75),(56,-67),(73,-75),(167,-75),(180,-51),(180,44),(158,73),(-154,73),(-180,46)]
    face=outline('Deck',point(180,0,0),Y,Z,deck,10,'Cut',1)
    for j,y in enumerate(stations):
        drill(block,point(117,y,0),u,49,162)
        drill(face,point(180,y,0),u,49,25)
        cyl('Cylinder liner '+str(j+1),point(110.5,y,0),u,49,149,'liner',bore=46,n=96)['boreMM']=92.
    for j,y in enumerate([-155,-53,53,155]):
        for z in [-56,55]:
            drill(face,point(182,y,z),u,5.55,37)
            drill(block,point(169,y,z),u,5.55,35)
        box('Valley web '+str(j),point(92,y,98),(76,7,12),'Alloy',2)
        bridge('Shoulder rib '+str(j),point(131,y,96),point(175,y,65),4)
    box('Crankcase joint',point(6,0,108),(12,347,6),'Alloy',1.8)
    for j,y in enumerate([-151,-59,40,136]):
        cyl('Main boss '+str(j),point(30,y,105),Z,13,9,'Alloy')
        bolt('Main cap '+str(j),point(30,y,109),Z,7)
    group,drawing,shift,kind=setgroup('gasket','ME-03338',u*127)
    gasket=outline('Head gasket',point(185.6,0,0),Y,Z,deck,1.2,'gasket',0)
    for j,y in enumerate(stations):
        drill(gasket,point(185,y,0),u,46.8,15)
        cyl('Fire ring '+str(j+1),point(185.6,y,0),u,46.8,1.23,'ferrule',bore=46.15,n=96)
    for y in [-155,-53,53,155]:
        for z in [-56,55]:drill(gasket,point(185,y,z),u,5.55,15)
    group,drawing,shift,kind=setgroup('head','ME-03338',u*187)
    headshape=[(-181,-74),(-161,-87),(-140,-87),(-128,-98),(131,-98),(146,-85),(179,-85),(185,-65),(185,86),(150,86),(138,99),(-145,99),(-165,89),(-181,89)]
    head=outline('Cylinder head',point(251.1,0,0),Y,Z,headshape,129.8,'Alloy',4)
    seat=box('Exhaust mounting face',point(254,0,-105.5),(86,252,15),'Cut',2)
    for j,y in enumerate([-82,0,82]):
        drill(seat,point(254,y,-105),Z,18,33)
        drill(head,point(254,y,-96),Z,18,68)
        for sign in [-1,1]:
            drill(seat,point(254+31*sign,y+22*sign,-106),Z,5.6,40)
            drill(head,point(254+31*sign,y+22*sign,-94),Z,5.6,44)
    for j,y in enumerate(stations):
        flange=box('Intake seat '+str(j),point(226,y,104),(76,88,12),'Cut',4)
        drill(flange,point(226,y,101),Z,24,40)
        drill(head,point(226,y,95),Z,24,68)
        for l in [-1,1]:
            box('Cam web '+str(j)+' '+str(l),point(284,y+35*l,101),(45,6,13),'Alloy',2)
    for j,y in enumerate([-120,-60,59,120]):
        for sign in [-1,1]:
            bolt('Cam carrier '+str(j)+' '+str(sign),point(306,y,98.8 if sign==1 else -97.8),Z*sign,5.5)
    # Rear casting with the gridded relief visible in take-out photos.
    box('Rear carrier',point(267,188,1),(94,9,128),'Alloy',4)
    for j in range(11):box('Rear vertical rib '+str(j),point(225+j*8,193,1),(2.2,2.5,117),'Cam',.38)
    for j in range(15):box('Rear cross rib '+str(j),point(267,193,-55+j*8),(86,2.7,2),'Cam',.6)
    group,drawing,shift,kind=setgroup('valve','ME-03338',u*260)
    coverform=[(-187,-56),(-171,-83),(-133,-91),(154,-91),(186,-68),(186,61),(165,91),(-150,91),(-187,74)]
    seal=loft('Cover seal',[[point(x,y*f,z*g) for y,z in coverform] for x,f,g in [(316,1,1),(318,1,1),(318,.969,.937),(316,.969,.937)]],'rubber',loop=True)
    flange=outline('Cover flange',point(321,0,0),Y,Z,coverform,6,'Cam',1.5)
    skin=loft('Valve cover',[[point(x,y*f,z*g) for y,z in coverform] for x,f,g in [(324,.99,.96),(352,.96,.93),(363,.9,.85)]],'Cam',edge=6)
    for j,y in enumerate(stations):
        for part in [skin,flange]:drill(part,point(343,y,0),u,18,99)
        cyl('Plug seal '+str(j),point(357,y,0),u,19,13,'rubber',bore=12)
        cyl('Coil boot '+str(j),point(343,y,0),u,11.95,53,'rubber')
        box('Ignition coil '+str(j),point(374,y,0),(20,51,40),'socket',5)
        box('Coil connector '+str(j),point(370,y,27),(14,27,17),'Plenum',2)
        bolt('Coil fastener '+str(j),point(363,y+33,0),u,5)
    for j,y in enumerate([-150,-52,52,150]):
        for sign in [-1,1]:
            cyl('Cover lug '+str(j)+' '+str(sign),point(342,y,77*sign),u,11,37,'Cam')
            bolt('Cover bolt '+str(j)+' '+str(sign),point(360,y,77*sign),u)
    for sign in [-1,1]:
        box('Cam gallery '+str(sign),point(363,0,sign*52),(5,304,6),'Cam',2)
channel='centre'
group,drawing,shift,kind=setgroup('oil','LU-02508',-Z*92)
upper=[(-156,-181),(158,-181),(164,-135),(128,-91),(118,93),(139,136),(166,154),(166,181),(-165,181),(-165,146),(-119,95),(-118,-76),(-158,-124)]
outline('Upper pan flange',(0,0,-112),X,Y,upper,12,'Cut',2)
loft('Upper oil pan',[[V((x*f,y*g,z)) for x,y in upper] for f,g,z in [(.97,.99,-117),(.94,.95,-144),(.83,.89,-187),(.79,.89,-196)]],'Alloy',edge=4)
for side in [-1,1]:
    for i,y in enumerate([-151,-96,-43,12,65,109,160]):
        x=side*(143 if abs(y)>130 else 111)
        cyl('Sump lug '+str(side)+' '+str(i),(x,y,-133),Z,10,42,'Alloy')
        bolt('Flange '+str(side)+' '+str(i),V((x,y,-154)),-Z,6)
    for i in range(5):
        y=-79+i*39
        bridge('Pan rib '+str(side)+' '+str(i),V((side*116,y,-117)),V((side*95,y,-193)),5)
lower=perimeter(105,133)
loft('Sump seal',[[V((x*f,4+y*f,z)) for x,y in lower] for f,z in [(1,-195),(1,-197),(.943,-197),(.943,-195)]],'gasket',loop=True)
group,drawing,shift,kind=setgroup('sump','LU-02508',-Z*166)
outline('Stamped lip',(0,4,-199),X,Y,lower,4,'Enamel',1)
loft('Lower oil pan',[[V((x*f,y*g+4,z)) for x,y in lower] for f,g,z in [(.92,.94,-201),(.89,.90,-214),(.85,.88,-247),(.76,.81,-256)]],'Enamel',edge=5)
for i,x in enumerate([-55,0,55]):box('Sump pressing '+str(i),(x,0,-256),(21,162,6),'Enamel',2.9)
for j,(x,y) in enumerate([(x*97,y) for x in [-1,1] for y in [-98,-48,4,58,107]]+[(x,4+y) for x in [-67,0,67] for y in [-125,125]]):
    bolt('Sump '+str(j),V((x,y,-201)),-Z,5)
cyl('Drain boss',(48,-83,-256),Z,14,6,'Enamel')
bolt('Drain plug',V((48,-83,-259)),-Z,10)
group,drawing,shift,kind=setgroup('cooling','LU-02384',V((-55,-104,-93)))
center=V((-103,-159,-160))
cyl('Cooler mount',center,Y,40,44,'Alloy')
cyl('Cooler O ring',center-Y*23,Y,35,2,'rubber',bore=31)
cyl('Heat exchanger',center-Y*44,Y,37,40,'Cam')
for j in range(6):cyl('Oil cooler plate '+str(j),center-Y*(28+j*6),Y,39,2,'plate')
cyl('Filter gasket',center-Y*65,Y,32,2,'rubber',bore=28)
cyl('Spin on filter',center-Y*105,Y,34,78,'Enamel')
cyl('Filter rolled edge',center-Y*69,Y,35,4,'Enamel')
for j in range(12):
    theta=tau*j/12
    cyl('Filter flute '+str(j),center-Y*130+32*(X*cos(theta)+Z*sin(theta)),Y,3,25,'Enamel',n=16)
tube('Cooler supply',[(-72,-210,-161),(-48,-210,-161),(-30,-190,-161),(-30,-155,-161)],8,'rubber')
tube('Cooler return',[(-110,-205,-191),(-110,-205,-217),(-61,-205,-221),(-54,-205,-175),(-54,-179,-158)],7,'rubber')
for j,(x,y,z) in enumerate([(-110,-205,-207),(-30,-176,-161)]):
    cyl('Cooler clip '+str(j),(x,y,z),Z if j==0 else Y,9,7,'ferrule',bore=7)
group,drawing,shift,kind=setgroup('service','ME-04494',V((0,124,-28)))
cyl('Oil pressure sensor',(-138,-142,-142),X,10,33,'zinc',n=6)
cyl('Pressure connector',(-161,-142,-142),X,8,17,'socket')
box('Level switch',(118,79,-152),(37,32,16),'socket',4)
bolt('Level switch',V((136,79,-151)),X,5)
cyl('Rear crank seal',(0,182,0),Y,52,10,'rubber',bore=38)
cyl('Crank outlet',(0,183,0),Y,38,12,'Cut')
for j in range(8):
    a=tau*j/8
    cyl('Flange plug '+str(j),(27*cos(a),189,27*sin(a)),Y,4,2,'socket',n=24)
group,drawing,shift,kind=setgroup('timing','ME-04256',-Y*120)
chain=[(-345,-70),(-330,-102),(-288,-107),(-244,-95),(-166,-95),(-138,-116),(138,-116),(163,-95),(258,-95),(303,-109),(334,-98),(348,-65),(348,58),(330,92),(297,101),(253,89),(222,70),(111,80),(73,107),(-122,107),(-168,81),(-226,66),(-265,94),(-328,94),(-345,72)]
loft('Chain case seal',[[V((x*f,y,z*g)) for x,z in chain] for y,f,g in [(-181,1,1),(-185,1,1),(-185,.977,.942),(-181,.977,.942)]],'gasket',loop=True)
timing=outline('Timing cover',(0,-199,0),X,Z,chain,29,'Alloy',7)
drill(timing,V((0,-194,0)),Y,35,72)
cyl('Oil seal',(0,-215,0),Y,38,10,'rubber',bore=29)
for k,channel in [(1,'LH'),(-1,'RH')]:
    for j,z in enumerate([-53,50]):
        spin('Cam boss '+str(j),point(291,-214,z),-Y,[(-4,54),(3,52),(12,49),(17,45),(18,42)],'Cam')
        cyl('Cam centre '+str(j),point(291,-232,z),Y,8,2,'Cam')
        bridge('Diagonal web '+str(j),point(244,-215,z),point(92,-214,z-18*k),4,'Alloy')
    for j,x in enumerate([53,127,199,252,330]):
        for sign in [-1,1]:
            z=sign*([94,85,70,66,75][j])
            p=point(x,-216,z)
            cyl('Chain lug '+str(j)+' '+str(sign),p,Y,10,19,'Alloy')
            bolt('Cover screw '+str(j)+' '+str(sign),p-Y*9,-Y,5.5)
    box('Chain tower',point(204,-210,68),(39,36,46),'Alloy',6)
    cyl('Cam sensor',point(204,-213,103),Z,12,26,'socket')
    box('Sensor plug',point(211,-213,117),(29,19,13),'socket',2)
channel='centre'
group,drawing,shift,kind=setgroup('hardware','ME-04411',V((0,-179,10)))
spin('Crank damper',(0,-216,0),-Y,[(-18,28),(7,28),(11,72),(16,79),(44,79),(46,73)],'Enamel',bore=11)
for j in range(6):cyl('Belt rib '+str(j),(0,-236-j*4.1,0),Y,80,1.7,'plate',bore=78)
cyl('Damper hub',(0,-261,0),Y,33,9,'liner',bore=11)
bolt('Crank',V((0,-265.4,0)),-Y,14)
for j,(x,z) in enumerate([(-153,62),(-103,95),(95,63),(145,74),(22,93),(-56,62)]):
    cyl('Accessory mount '+str(j),(x,-225,z),Y,13,34,'Cut',bore=5.1)
for j,(x,z,a,b) in enumerate([(-153,62,-103,95),(95,63,145,74),(22,93,-56,62)]):
    bridge('Mount stay '+str(j),V((x,-218,z)),V((a,-218,b)),9)
    bridge('Bracket rib '+str(j),V((x,-218,z)),V((a,-218,z-25)),6)
    bridge('Bracket brace '+str(j),V((a,-218,z-25)),V((a,-218,b)),6)
box('Front mount',(0,-208,-115),(133,62,28),'Alloy',8)
for x in [-48,48]:bolt('Front mount '+str(x),V((x,-239,-114)),-Y,8)
group,drawing,shift,kind=setgroup('cooling','ME-04256',V((0,-62,115)))
tube('Water outlet',[(95,-161,85),(95,-161,136),(95,-207,153),(95,-258,153)],17,'Cam',2.8)
cyl('Hose bead',(95,-253,153),Y,18.5,5,'Cut',bore=14.2)
box('Thermostat boss',(95,-164,106),(51,48,26),'Alloy',6)
cyl('Coolant sender',(122,-161,106),X,9,18,'zinc',n=6)
cyl('Sender plug',(136,-161,106),X,8,15,'socket')
tube('Filler tube',[(289,-143,76),(297,-142,121),(307,-171,142)],21,'Enamel',3)
cyl('Oil filler cap',(307,-171,146),Z,28,13,'label')
box('Oil cap grip',(307,-171,154),(46,10,11),'label',3)
tube('Dipstick guide',[(-131,-138,-135),(-184,-152,-84),(-207,-156,21),(-236,-168,116),(-236,-168,133)],5,'plate')
cyl('Dipstick grip',(-236,-168,145),Y,15,8,'label',bore=9)
group,drawing,shift,kind=setgroup('intake','FU-04653',Z*155)
box('Intake plenum',(0,19,196),(164,310,97),'Plenum',30)
box('Resonator',(0,7,245),(137,184,21),'Plenum',9)
for j,y in enumerate([-82,90]):box('Plenum seam '+str(j),(0,y,198),(166,4,91),'Plenum',1.4)
for k,channel in [(1,'LH'),(-1,'RH')]:
    for j,y in enumerate([-104+9*k,9*k,104+9*k]):
        cyl('Intake gasket '+str(j),point(226,y,111),Z,32,2,'rubber',bore=24)
        cyl('Runner base '+str(j),point(226,y,119),Z,33,14,'Plenum',bore=24)
        tube('Intake runner '+str(j),[point(226,y,125),point(226,y,174),point(187,y,206),point(138,y,215),point(56,y,211)],29,'Plenum',4)
        for i,x in enumerate([96,154]):cyl('Runner bead '+str(j)+' '+str(i),point(x,y,213),X,30.5,5,'Plenum',bore=26)
        for side in [-1,1]:
            box('Intake ear '+str(j)+' '+str(side),point(226,y+side*34,118),(23,21,14),'Plenum',3)
            bolt('Intake '+str(j)+' '+str(side),point(226,y+side*34,125),Z,5)
    box('Fuel rail',point(268,0,117),(16,298,23),'plate',4)
    for j,y in enumerate([-104+9*k,9*k,104+9*k]):
        bridge('Injector '+str(j),point(268,y,117),point(249,y,93),8,'socket')
    for j,y in enumerate([-69,70]):
        box('Rail bracket '+str(j),point(271,y,102),(42,17,9),'plate',2)
        bolt('Rail '+str(j),point(283,y,106.4),Z,5)
channel='centre'
box('Throttle flange',(0,171,196),(106,18,95),'Cut',6)
cyl('Throttle body',(0,205,196),Y,43,52,'Alloy',bore=34)
cyl('Intake bell',(0,235,196),Y,39,11,'Cut',bore=34)
cyl('Butterfly',(0,207,196),Y,33.7,2,'zinc')
bridge('Butterfly shaft',V((-44,210,196)),V((44,210,196)),4,'ferrule')
box('Throttle actuator',(-57,202,196),(44,55,69),'socket',9)
for j in range(4):
    a=tau*j/4+tau/8
    bolt('Throttle '+str(j),V((54*cos(a),180,196+54*sin(a))),Y)
for ob in parts:
    mesh=ob.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0,ob.name
    for face in bm.faces:face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.64
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob['confidence']='E'
    mat=ob.active_material
    ob['finish']=mat.name
    if not mat.get('ezSurface'):continue
    uv=mesh.uv_layers.new(name='Engine surface')
    pitch={'Cam':.168,'Plenum':.108,'Cut':.155,'Enamel':.204,'Alloy':.142}[mat['ezSurface']]
    for f in mesh.polygons:
        w=[abs(c) for c in f.normal]
        axis=w.index(max(w))
        for i in f.loop_indices:
            p=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=(p[(axis+1)%3]/pitch,p[(axis+2)%3]/pitch)
    mesh.update()
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
assert len(parts)==len({o['occurrence'] for o in parts})
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/ez36.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=V((0,0,0))
        rv.view_distance=1.54
        rv.view_rotation=V((.28,-.1,1)).to_track_quat('-Z','Y')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/ez36-source.blend',copy=True,compress=True)
print('Exported EZ36 study',len(parts))
