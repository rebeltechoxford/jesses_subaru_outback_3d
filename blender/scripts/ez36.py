"""Build the EZ36D exterior. See documentation/phase05-fit.md for measured and inferred dimensions."""
import bpy,bmesh,math
from math import cos,sin,tau,radians
from mathutils import Matrix,Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
import sys
sys.path.insert(0,R+'blender/scripts')
from flange06 import STUD_Y,bank_flange,thread_mesh
mountStudy='--front-mount' in sys.argv
title='BR | EZ36 front mount' if mountStudy else 'BR | EZ36 exterior'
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

for key,label in [('OilMark','Oil cap lettering'),('GoldPoly','Safety yellow nylon'),('Alloy','Cast aluminium'),('Plenum','Moulded intake'),('Enamel','Sump enamel'),('Cut','Milled deck'),('Cam','Cover alloy')]:
    mats[key]=mapped(key,'EZ36 / '+label)
for key,label in [('rubber','Black elastomer'),('socket','Connector polymer'),('red','Terminal boot'),('gasket','Composite gasket'),('plate','Pressed steel'),('zinc','Plated hardware'),('copper','Winding copper'),('liner','Ground steel'),('ferrule','Bright steel')]:
    mats[key]=mapped(key,'EZ36 / '+label)
mats['RTV']=mapped('RTV','EZ36 / Grey silicone FIPG')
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
    cut_by(o,cyl('Tool',c,a,r,h,'plate',n=72 if r>20 else 24))
def cut_by(o,tool):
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
def tube(name,coords,r,m='tube',wall=0,steps=36,formed=False):
    path=[V(q) for q in coords] if formed else curve(coords)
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
def export_parts(asset):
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
        pitch={'RTV':.036,'rubber':.073,'socket':.062,'red':.056,'gasket':.074,'plate':.127,'zinc':.062,'copper':.06,'liner':.105,'ferrule':.087,'GoldPoly':.056,'OilMark':.036,'Cam':.168,'Plenum':.108,'Cut':.155,'Enamel':.204,'Alloy':.142}[mat['ezSurface']]
        for f in mesh.polygons:
            w=[abs(c) for c in f.normal]
            axis=w.index(max(w))
            for i in f.loop_indices:
                p=mesh.vertices[mesh.loops[i].vertex_index].co
                if mat==mats['OilMark']:
                    q=p-V((.307,-.206,.192))
                    uv.data[i].uv=(.5+q.x/pitch,.5+q.y/pitch) if axis==2 else (.02+q[1-axis]/2,.018+q.z*6)
                else:
                    uv.data[i].uv=(p[(axis+1)%3]/pitch,p[(axis+2)%3]/pitch)
        mesh.update()
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    assert len(parts)==len({o['occurrence'] for o in parts})
    bpy.ops.export_scene.gltf(filepath=R+'dist/assets/'+asset+'.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.object.select_all(action='DESELECT')

# Independent fit study in vehicle mm. The old cradle center guide is
# replaced in this view. BS-86/87 locates two nut seats only.
def build_mount():
    global group, drawing, shift, kind, channel
    channel='centre'
    group,drawing,shift,kind=setgroup('bracket','ME-04442',-Z*80)
    xR=-(462.5-math.sqrt(422**2-49**2-58**2))
    xL=462.5-math.sqrt(420**2-49**2-58**2)
    pin=V((0,-621,410))
    # A410001281 H6. Four base locations, a taller pair of rear bosses
    # and a separate through bolt. Only rear shank length and transverse
    # shank length are catalog values. Other proportions are fitted.
    foot=outline('Cradle flange',(1,0,0),Y,Z,[(-657,347),(-618,333),(-560,333),(-560,340),(-596,355),(-657,355)],126,'plate',1.6)
    base=box('Cradle saddle',(1,-624,358),(125,61,6),'Alloy',2)
    hexR=14/(2*cos(tau/12))
    for x,side in [(xL,'LH'),(xR,'RH')]:
        channel=side
        for j,(u,y,h,length,code) in enumerate([(x,-605,32,70,'901000354'),(x,-642,3,20,'010110200')]):
            c=V((u,y,355))
            drill(foot,c,Z,5.6,80)
            drill(base,c,Z,5.6,42)
            boss=cyl('Saddle boss '+str(j),c+(6+h/2)*Z,Z,10.5,h,'Cut',bore=5.6)
            if j==0:
                boss['bsPoint']=93
                boss['anchorMM']=list(c)
            p=c+(6+h)*Z
            seat=spin('Saddle bolt '+str(j)+' seat',p,Z,[(-length,4.45),(-length+.6,5),
                      (0,5),(0,9.1),(.35,9.6),(1.36,9.6),(1.65,9.2)],'zinc',n=48)
            head=cyl('Saddle bolt '+str(j)+' hex',p+4.75*Z,Z,hexR,6.2,'zinc',n=6)
            for item in (head,seat):
                item['catalogue']=code
                item['basis']='A410001281 H6. Smooth shank, estimated head and seat.'
        ear=outline('Clevis ear',(36*math.copysign(1,x),-621,410),Y,Z,
             [(-12,-49),(7,-49),(8,-18),(9,-3),(9,3),(8,8),(5,12),
              (0,13),(-6,12),(-10,8),(-12,3),(-12,-9)],8,'Alloy',1.15)
        drill(ear,pin,X,5.55,100)
    channel='centre'
    shaft=cyl('Through pin',pin-8.5*X,X,5,97,'zinc',n=72)
    shaft['lengthMM']=97.
    shaft['nominalDiameterMM']=10.
    seat=cyl('Clevis seat',pin+40.85*X,X,10.3,1.7,'zinc')
    head=cyl('Clevis hex',pin+44.85*X,X,hexR,6.3,'zinc',n=6)
    for item in (shaft,head,seat):
        item['catalogue']='901000353'
        item['basis']='A410001281 M000353, M10 x 97. Smooth shank, head dimensions estimated.'
    nut('Clevis nut',pin-45.44*X,-X,9,8,5.1)
    for item in parts[-2:]:item['catalogue']='902370047'
    cyl('Inner sleeve',pin,X,8.6,64,'Cut',bore=5.15,n=96)
    group,drawing,shift,kind=setgroup('isolator','ME-04443',-Y*60)
    cushion=cyl('Bonded cushion',pin,X,21,47,'rubber',bore=8.6,n=96)
    # Relieved web, estimated from the front cushion photo. Keep the
    # inner collar and outer bond continuous through both windows.
    for sign in [-1,1]:
        arc=[(r*cos(radians(a+.52)),sign*r*sin(radians(a+.52))) for r,seq in
             [(18,range(35,146,10)),(11,range(145,34,-10))] for a in seq]
        cut_by(cushion,outline('Window',pin,Y,Z,arc,55,'rubber',0))
    shell=cyl('Isolator shell',pin,X,25,48,'Alloy',bore=21,n=96)
    def trim(obj,tool):
        cutter=tool.copy()
        S.collection.objects.link(cutter)
        parts.append(cutter)
        cut_by(obj,cutter)
    # Integral flared casting with two separate landing holes at the cover.
    arm=outline('Tapered arm',pin,Y,Z,[(23,-7),(73,27),(91,41),(91,65),
              (65,47),(17,16)],36,'Alloy',2)
    flange=outline('Flare',(0,-525.25,464),X,Z,[(-46,-6),(-41,-13),(-27,-14),
        (-18,-12),(18,-12),(27,-14),(41,-13),(46,-6),(46,6),(40,13),
        (30,14),(17,12),(-17,12),(-30,14),(-40,13),(-46,6)],20.5,'Alloy',1.8)
    bpy.context.view_layer.update()
    mod=arm.modifiers.new('Cast flange','BOOLEAN')
    mod.operation='UNION'
    mod.object=flange
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.modifier_apply(modifier=mod.name)
    parts.remove(flange)
    bpy.data.objects.remove(flange,do_unlink=True)
    for x in (-32.5,32.5):drill(arm,V((x,-525,464)),Y,5.6,40)
    for x in (-11,0,11):
        rib=outline('Cast rib '+str(x),pin+X*x,Y,Z,[(11,21),(22,12),(89,60),
                (88,66),(72,60),(40,43)],4,'Cam',.65)
        trim(rib,arm)
        trim(rib,shell)
    cut_by(arm,cyl('Shell envelope',pin,X,25,48,'Alloy',n=96))
    for o in parts:
        o['occurrence']=o['occurrence'].replace('ez.','fit.',1)
        if 'catalogue' not in o:
            o['catalogue']='41032AJ010' if o['groupID']=='bracket' else '41022AJ01A'
        if o['part']=='Inner sleeve':o['catalogue']='41022AJ01A'
        if 'basis' not in o:o['basis']='ME-04441 to 443 and part photos. Dimensions estimated.'
    export_parts('front-mount')
    print('Mount registration',len(parts),xR,xL)

if mountStudy:
    build_mount()
else:
    import json
    ref=json.loads(open(R+'crank-reference.json',encoding='utf-8').read())
    halfStagger=ref['values']['pinPitchMM']['value']/2
    # Use the same twelve solids as the section viewer. Preserve every
    # installed ID, move vector, material and selection target.
    with bpy.data.libraries.load(R+'blender/systems/EngineCase.blend') as (available, case):
        case.objects=[n for n in available.objects if n.startswith('case06.')]
    studies={o['occurrence']:o for o in case.objects}
    assert len(studies)==12
    def installed(key,label,material):
        source=studies['case06.'+channel+'.'+key]
        mesh=source.data
        result=add(label,[],[],material)
        result.data=mesh.copy()
        result.data.materials.clear()
        result.data.materials.append(mats[material])
        for layer in list(result.data.uv_layers):result.data.uv_layers.remove(layer)
        result['basis']=source['basis']
        result['drawing']=source['drawing']
        return result
    for k,channel in [(1,'LH'),(-1,'RH')]:
        u=X*k
        # ME-110 block and ME-92 head. Pitch is a secondary EZ36 reference.
        offset=k*halfStagger
        stations=[-98.4+offset,offset,98.4+offset]
        group,drawing,shift,kind=setgroup('case','ME-04494',u*64)
        block=installed('casting','Crankcase','Alloy')
        iron=installed('journal.insert','Journal insert','liner')
        iron['part']='Cast-in iron · M7'
        deck=[(-180,-56),(-159,-74),(159,-74),(180,-50),(180,48),(159,72),(-159,72),(-180,48)]
        face=installed('deck','Deck','Cut')
        for j,y in enumerate(stations):
            n=2*j+(2 if k>0 else 1)
            installed('liner.'+str(n),'Cylinder liner '+str(j+1),'liner')['boreMM']=92.
        for j,y in enumerate([stations[0]-42,offset-49.2,offset+49.2,stations[2]+42]):
            # Shallow RH lands clear the socket at U2–U4.
            relief=k<0 and j in (1,2,3)
            box('Valley web '+str(j),point(92,y,94.5 if relief else 98),(76,7,5 if relief else 12),'Alloy',2)
            bridge('Shoulder rib '+str(j),point(131,y,94.5 if relief else 96),point(175,y,65),4)
        group,drawing,shift,kind=setgroup('gasket','ME-03338',u*127)
        gasket=outline('Head gasket',point(202.6,0,0),Y,Z,deck,1.2,'gasket',0)
        for j,y in enumerate(stations):
            drill(gasket,point(202,y,0),u,46.8,15)
            cyl('Fire ring '+str(j+1),point(202.6,y,0),u,46.8,1.23,'ferrule',bore=46.15,n=96)
        for y in [stations[0]-42,offset-49.2,offset+49.2,stations[2]+42]:
            for z in [-46.45,46.45]:drill(gasket,point(202,y,z),u,5.55,15)
        group,drawing,shift,kind=setgroup('head','ME-03338',u*187)
        # Ported casting from valve_layout.py, with bucket wells and cam galleries.
        with open(R+'.work/station06/heads.json') as stream:
            points,faces=json.load(stream)[channel]
        head=add('Cylinder head',[(k*x,y,z) for x,y,z in points],faces,'Alloy')
        head['basis']='ME-03338 and ME-04445. Port and chamber contours estimated.'
        seat=bank_flange(loft,channel,'Exhaust mounting face',-105.5,15,'Cut')
        for j,y in enumerate([-82,0,82]):
            drill(seat,point(254,y,-105),Z,18,33)
            for sign in [-1,1]:
                if (j,sign) not in STUD_Y:continue
                ys=STUD_Y[j,sign]
                cut_by(seat,thread_mesh(add,'Tool',k*(254+31*sign),ys,-142,180,290,True))
        for j,y in enumerate(stations):
            flange=box('Intake seat '+str(j),point(234,y,104),(61,88,12),'Cut',4)
            drill(flange,point(234,y,101),Z,24,40)
            for l in [-1,1]:
                box('Cam web '+str(j)+' '+str(l),point(283,y+30*l,93 if k==1 and j==2 and l==1 else 101),(24,5,26 if k==1 and j==2 and l==1 else 10),'Alloy',2)
        for j,y in enumerate([-120,-60,59,120]):
            for sign in [-1,1]:
                bolt('Cam carrier '+str(j)+' '+str(sign),point(306,y,98.94 if sign==1 else -97.8),Z*sign,5.5)
        # Rear casting with the gridded relief visible in take-out photos.
        box('Rear carrier',point(276,188,1),(94,9,128),'Alloy',4)
        for j in range(11):box('Rear vertical rib '+str(j),point(234+j*8,193,1),(2.2,2.5,117),'Cam',.38)
        for j in range(15):box('Rear cross rib '+str(j),point(276,193,-55+j*8),(86,2.7,2),'Cam',.6)
        group,drawing,shift,kind=setgroup('valve','ME-03338',u*260)
        def outboard(x,y,z):return point(x+11.2,y,z)
        coverform=[(-181,-83),(-175,-93),(-149,-96),(155,-96),(185,-86),(185,84),(167,96),(-153,96),(-181,94)]
        seal=loft('Cover seal',[[outboard(x,y*f,z*g) for y,z in coverform] for x,f,g in [(316,1,1),(318,1,1),(318,.969,.937),(316,.969,.937)]],'rubber',loop=True)
        flange=loft('Cover flange',[[outboard(x,y*f,z*g) for y,z in coverform] for x,f,g in [(318,1,1),(324,1,1),(324,.969,.937),(318,.969,.937)]],'Cam',loop=True)
        skin=loft('Valve cover',[[outboard(x,y*f,z*g) for y,z in coverform] for x,f,g in [(363,.91,.87),(361,.935,.91),(352,.99,.98),(324,1,1),(324,.974,.944),(352,.964,.94),(359,.92,.875)]],'Cam')
        for sign in [-1,1]:
            for part in [seal,flange,skin]:
                drill(part,point(329.457,-181,57*sign),Y,22,22)
        for j,y in enumerate(stations):
            drill(skin,outboard(343,y,0),u,18,99)
            cyl('Plug seal '+str(j),outboard(357,y,0),u,19,13,'rubber',bore=12)
            cyl('Coil boot '+str(j),outboard(343,y,0),u,11.95,53,'rubber')
            box('Ignition coil '+str(j),outboard(374,y,0),(20,51,40),'socket',5)
            box('Coil connector '+str(j),outboard(376,y,27),(14,27,17),'Plenum',2)
            box('Coil lug '+str(j),outboard(368,y+30,0),(12,19,17),'socket',3)
            for l in range(3):box('Socket rib '+str(j)+' '+str(l),outboard(383,y,23+4*l),(2,22,1.6),'socket',.5)
            bolt('Coil fastener '+str(j),outboard(373.9,y+33,0),u,5)
        for j,y in enumerate([-150,-52,52,150]):
            for sign in [-1,1]:
                cyl('Cover lug '+str(j)+' '+str(sign),outboard(355.95,y,77*sign),u,10,19,'Cam')
                bolt('Cover bolt '+str(j)+' '+str(sign),outboard(365.45,y,77*sign),u)
        for sign in [-1,1]:
            box('Cam gallery '+str(sign),outboard(363,0,sign*52),(5,304,6),'Cam',2)
    channel='centre'
    group,drawing,shift,kind=setgroup('oil','LU-02508',-Z*92)
    upper=[(-156,-181),(158,-181),(164,-135),(128,-91),(118,93),(135,136),(157,159),(166,181),(-165,181),(-155,151),(-119,95),(-118,-76),(-158,-124)]
    # LU-02508, 104-H6 figures 197-200. The two cast flanges are rings.
    # The upper shell tapers into the open pickup well at the lower land.
    def panring(profile,y0,sections):
        return [[V((x*f,y0+y*g,z)) for x,y in profile] for f,g,z in sections]
    loft('Upper pan flange',panring(upper,0,[(1,1,-106),(1,1,-118),(.88,.95,-118),(.88,.95,-106)]),'Cut',loop=True)
    upperBody=loft('Upper oil pan',panring(upper,0,[(.97,.99,-117),(.94,.985,-144),(.87,.978,-185),(.86,.978,-195),(.81,.94,-195),(.82,.94,-185),(.89,.945,-144),(.92,.95,-117)]),'Alloy',loop=True)
    drill(upperBody,V((0,-174,-153.887)),Y,22.5,40)
    for side in [-1,1]:
        for i,y in enumerate([-105,-78,-43,1,75,109,157]):
            x=side*[146,130,125,121,120,129 if side==1 else 138,164][i]
            cyl('Sump lug '+str(side)+' '+str(i),(x,y,-133),Z,10,42,'Alloy')
            bolt('Flange '+str(side)+' '+str(i),V((x,y,-154)),-Z,6)
        for i in range(5):
            y=[-64,-32,17,62,86][i]
            bridge('Pan rib '+str(side)+' '+str(i),V((side*115,y,-117)),V((side*94,y,-193)),5)
    # LU-02562 underside. Fit the sump nose, exhaust studs and cooler in one frame.
    lower=[(-65,-133),(65,-133),(90,-119),(104,-92),(104,9),(72,101),(60,128),(49,133),(-49,133),(-60,128),(-72,101),(-104,9),(-104,-92),(-90,-119)]
    sy=-48
    # The front wall tapers toward the strainer. Cut through the land
    # independently because its outer contour has a different vertex count.
    land=loft('Lower pan land',panring(upper,0,[(.86,.978,-190),(.86,.978,-196)]),'Alloy')
    def throat(z):
        return [V((x*.78,sy+y*(.92 if y<0 else .81),z)) for x,y in lower]
    tool=loft('Tool',[throat(-203),throat(-185)],'plate')
    bpy.context.view_layer.update()
    mod=land.modifiers.new('Pickup well','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=tool
    bpy.context.view_layer.objects.active=land
    bpy.ops.object.modifier_apply(modifier=mod.name)
    parts.remove(tool)
    bpy.data.objects.remove(tool,do_unlink=True)
    loft('Sump seal',panring(lower,sy,[(1,1,-196),(1,1,-197),(.943,.943,-197),(.943,.943,-196)]),'gasket',loop=True)
    group,drawing,shift,kind=setgroup('sump','LU-02508',-Z*166)
    loft('Stamped lip',panring(lower,sy,[(1,1,-197),(1,1,-201)])+[throat(-201),throat(-197)],'Enamel',loop=True)
    bowl=panring(lower,sy,[
        (.75,.79,-256),(.783,.819,-255),(.804,.834,-252),(.815,.844,-248),(.82,.85,-244),
        (.84,.86,-214),(.842,.86,-201),(.814,.838,-201),(.812,.838,-214),(.792,.828,-244),
        (.781,.816,-248),(.765,.801,-251),(.735,.769,-253)])
    for row in bowl:
        for p in row:
            if p.y<sy:p.y-=max(0,1-abs(p.z+201)/28)*min(15.5,(sy-p.y)*.15)
    loft('Lower oil pan',bowl,'Enamel')
    for i,x in enumerate([-45,0,45]):box('Sump pressing '+str(i),(x,sy-23,-256),(14,117,5),'Enamel',2.4)
    positions=[(s*x,y) for s in [-1,1] for x,y in [(86,-117),(95,-86),(95,-42),(95,10),(75,71),(45,124)]]+[(0,124)]
    for j,(x,y) in enumerate(positions):
        bolt('Sump '+str(j),V((x,sy+y,-201)),-Z,5)
    cyl('Drain boss',(-39,sy+78,-256),Z,14,6,'Enamel')
    bolt('Drain plug',V((-39,sy+78,-259)),-Z,10)
    group,drawing,shift,kind=setgroup('cooling','LU-02384',V((-55,-104,-93)))
    center=V((-148,-152,-171))
    cyl('Cooler mount',center,X,39,38,'Alloy',bore=9)
    seal=cyl('Cooler O ring',center-X*20,X,35,2,'red',bore=31)
    seal['catalogue']='21370KA001'
    cyl('Heat exchanger',center-X*44,X,36,46,'Cam',bore=10)
    for j in range(8):cyl('Oil cooler plate '+str(j),center-X*(24+j*5.6),X,38,2,'plate',bore=35.75)
    spin('Cooler connector',center,-X,[(14,9.95),(67,9.95),(68,9.9),(79,9.9),(80,9)],'Cut',bore=6.3)
    group,drawing,shift,kind=setgroup('filter','LU-02561',V((-160,-104,-93)))
    cyl('Filter gasket',center-X*68,X,34,2,'rubber',bore=29,n=90)
    base=cyl('Filter base',center-X*71,X,38,4,'plate',bore=10,n=90)
    for j in range(8):
        a=tau*j/8+.08
        drill(base,center-X*71+22*(cos(a)*Y+sin(a)*Z),X,3.7,20)
    cyl('Threaded insert',center-X*76,X,14,9,'Cut',bore=10)
    # Rounded transition from rolled can to the 80 mm class 15-flat cup.
    rows=[]
    for h,r,w in [(70.5,37,0),(72,40.7,0),(117,40.7,0),(123,40.7,1),(139,40.7,1),(142,39,1),(145,36,1),(147,31,0),(148,22,0),(148.4,12,0)]:
        row=[]
        for j in range(180):
            a=tau*j/180
            radius=r*((1-w)+w*cos(tau/30)/cos(a%(tau/15)-tau/30))
            row.append(center-X*h+radius*(Y*cos(a)+Z*sin(a)))
        rows.append(row)
    # Extend the closed shell to the mounting plate with a recessed base.
    rows=rows[::-1]
    for h,r in [(70.5,36.5),(74,36.5),(81,30),(82,15)]:
        rows.append([center-X*h+r*(Y*cos(tau*j/180)+Z*sin(tau*j/180)) for j in range(180)])
    shell=loft('Spin on filter',rows,'Enamel')
    shell['catalogue']='15208AA031'
    shell['flats']=15
    cyl('Filter rolled edge',center-X*72,X,41.7,4.6,'Enamel',bore=37.8,n=90)
    group,drawing,shift,kind=setgroup('cooling','LU-02384',V((-55,-104,-93)))
    tube('Cooler supply',[(-197.25,-193,-164),(-197.25,-226,-164),(-147,-226,-164),(-147,-163,-164)],7,'rubber',1.75)
    hoseEnd=V((-197.25,-132,-186))+V((0,11,-38)).normalized()*21
    tube('Cooler return',[hoseEnd,(-197.25,-117.5,-236.09090909),(-192,-162,-252),(-138,-208,-225),(-88,-244,-189)],7,'rubber',1.75)
    tube('Cooler crossover',[(-88,-244,-189),(-76,-244,-160),(-47,-244,-160),(104,-244,-160),(152,-241,-200),(164,-172,-198),(145,-165,-163)],6,'Cam',1.5)
    for j,x in enumerate([-46,65]):
        cyl('Pipe clamp '+str(j),(x,-244,-160),X,8,8,'plate',bore=5.95)
        bridge('Pipe foot '+str(j),V((x,-244,-160)),V((x,-236,-152)),4,'Cam')
    for j,(x,y,z) in enumerate([(-197.25,-212,-164),(-147,-208,-164)]):
        cyl('Cooler clip '+str(j),(x,y,z),Y,9,7,'ferrule',bore=6.9)
    group,drawing,shift,kind=setgroup('service','LU-02560',V((-54,-55,0)))
    bridge('Pressure port',V((-138,-247,-118)),V((-135,-235,-110)),7,'Alloy')
    cyl('Pressure boss',(-144,-247,-118),X,10,30,'Alloy')
    switch=cyl('Oil pressure switch',(-170,-247,-118),X,10,22,'zinc',n=6)
    switch['catalogue']='25240KA040'
    switch['terminal']='E11 / 1'
    cyl('Pressure connector',(-188,-247,-118),X,7,15,'socket')
    cyl('Pressure terminal',(-199,-247,-118),X,2,9,'zinc')
    group,drawing,shift,kind=setgroup('service','LU-02593',V((74,0,-42)))
    cyl('Level switch',(119,38,-164),X,14,30,'socket')
    cyl('Level switch lip',(126,38,-164),X,16,4,'plate')
    for j,x in enumerate([-1,1]):
        box('Level ear '+str(j),(125,38+20*x,-164),(12,14,14),'Alloy',2)
        bolt('Level switch '+str(j),V((131,38+20*x,-164)),X,5)
    tube('Switch tail',[(133,38,-164),(150,38,-164),(150,-20,-164),(150,-77,-152)],3.3,'rubber')
    group,drawing,shift,kind=setgroup('rear','ME-04494',V((0,105,0)))
    # ME-00570. G78605. Revolved twin lip is illustrative, 86 x 103 x 10 nominal.
    c=V((0,182,0))
    outlineSeal=[(-5,51),(-4.5,51.5),(4.5,51.5),(5,51),(5,46),(4,45.5),
                 (3,43),(2.65,43),(2,45.6),(-.15,45.6),(-2.4,43),(-2.85,43),
                 (-4.25,44.3),(-4.25,46),(-2.1,46.6),(2,47.4),(2,49),(-5,49)]
    seal=loft('Rear crank seal',[[c+Y*y+r*(X*cos(tau*i/192)+Z*sin(tau*i/192))
               for i in range(192)] for y,r in outlineSeal],'rubber',loop=True)
    seal['catalogue']='806786050'
    seal['drawing']='ME-00570'
    seal['basis']='G78605 nominal 86 × 103 × 10 mm. Lip shape, seating depth and fit estimated.'
    # Clear the stationary counterbore shoulder before expanding to the
    # seal land. The first lip begins at y=179.15.
    land=spin('Crank outlet',c,Y,[(-5,37.99),(-4.5,37.99),(-3.7,43),
                                  (6.52,43),(7,42.52)],'Cut',n=192)
    land['basis']='ME-00570 and 104-H6 photo 220. 86 mm seal land. Transition and drive holes estimated.'
    # Cold reconstruction of the two cast halves and pan extension as a
    # shared rear assembly. The split plane through the web is still open.
    with open(R+'.work/station06/rear.json') as stream:
        backing=json.load(stream)
    for label,mat in [('Rear main housing','Cam'),('Bellhousing flange','Alloy'),
                      ('Machined bell face','Cut')]+[pair for j in range(12)
                      for pair in [('Bell seat '+str(j),'Alloy'),('Rear rib '+str(j),'Cam')]]:
        v,f=backing['ez.centre.'+label.lower().replace(' ','.')]
        ob=add(label,v,f,mat)
        ob['drawing']='ME-04340 / ME-00570'
        ob['basis']='Rear web pattern reconstructed. Twelve estimated axes retained for converter registration.'
    group,drawing,shift,kind=setgroup('plate','ME-03958',V((0,189,0)))
    disc=spin('Signal disc',c,Y,[(7,54),(9,56),(11,56)],'liner',bore=19)
    for j in range(36):
        a=tau*j/36
        box('Reluctor tab '+str(j),c+Y*9+V((58*cos(a),0,58*sin(a))),(6,4,6),'liner',.35,angle=-j*10,axis='Y')
    plate=cyl('Drive plate',c+Y*13,Y,115,4,'plate',bore=18,n=101)
    ring=cyl('Reinforcement',c+Y*17,Y,47,4,'Cut',bore=19,n=96)
    spin('Drive plate rim',c,Y,[(11,114),(13,124),(19,126),(21,124),(16,112)],'plate',bore=110,n=112)
    for j in range(8):
        a=tau*j/8+.074
        e=X*cos(a)+Z*sin(a)
        drill(plate,c+e*83,Y,22 if j%2==0 else 17,64)
        hole=c+e*34
        for part in [plate,ring,disc]:drill(part,hole,Y,5,58)
        drill(land,hole+Y*10,Y,4.75,22)
        bolt('Drive plate '+str(j),hole+Y*19,Y,7)
        if j%2==0:
            lug=box('Converter tab '+str(j),c+e*115+Y*22,(19,6,26),'Cut',2,angle=-45*j-4.24,axis='Y')
            drill(lug,c+e*115,Y,4.5,70)

    group,drawing,shift,kind=setgroup('timing','ME-04256',-Y*120)
    # ME-03499 and 104-H6 figs. 141-147. The rear is open against
    # the heads, crankcase and upper pan. Dimensions are fitted to the drive.
    chain=[(-399,-79),(-385,-106),(-349,-128),(-302,-132),(-245,-139),
        (-176,-139),(-154,-150),(-148,-195),(-122,-208),(-59,-213),(-26,-224),
        (36,-224),(60,-211),(119,-205),(147,-198),(160,-170),(236,-160),
        (298,-145),(348,-129),(386,-108),(399,-79),(399,76),(386,109),
        (346,132),(289,132),(264,115),(228,80),(191,81),(150,71),
        (116,81),(75,108),(-118,108),(-158,85),(-211,91),(-240,100),
        (-288,122),(-347,121),(-380,102),(-399,74)]
    def section(depth,offset):
        # Intersect adjacent displaced lines for an even return wall.
        row=[]
        for j,(x,z) in enumerate(chain):
            p=V((x,z))
            u=(p-V(chain[j-1])).normalized()
            v=(V(chain[(j+1)%len(chain)])-p).normalized()
            a,b=(u+v)*(offset/(1+u.dot(v)))
            row.append(V((x-b,-depth,z+a)))
        return row
    # ME-03499 / ME-03545. The 3.5 ± 0.5 mm diameter is before compression.
    film=loft('Chain case seal',[section(d,f) for d,f in [
        (181,.42),(181.04,.32),(181.1,.30),(181.16,.32),(181.2,.42),
        (181.2,4.58),(181.16,4.68),(181.1,4.7),(181.04,4.68),(181,4.58)]],'RTV',loop=True)
    film['drawing']='ME-03545'
    film['basis']='Liquid gasket perimeter. 3.5 ± 0.5 mm applied bead. Compressed thickness estimated.'
    film['filmMM']=.20
    timing=loft('Timing cover',[section(d,f) for d,f in
        [(233.5,8),(230,5),(181.2,5),(181.2,0),(232,0),(235,1),(237,4)]],'Alloy')
    drill(timing,V((0,-235,0)),Y,35,72)
    drill(timing,V((307,-206,129)),Z,17,50)
    G=V((.32,0,1)).normalized()
    D=V((194,-206,7))
    drill(timing,D+G*67,G,4.8,61)
    cyl('Oil seal',(0,-235,0),Y,38,10,'rubber',bore=29,n=192)
    for k,channel in [(1,'LH'),(-1,'RH')]:
        for j,z in enumerate([-57,57]):
            c=point(329.457,-237,z)
            drill(timing,c,Y,46,32)
            # Open-backed AVCS dome. The last two rings close the crown.
            spin('Cam boss '+str(j),c,-Y,[(8,8),(7,24),(6,34),(4,41),
                (2,45),(0,46),(-1,46),(-1,52),(2,52),(5,50),(8,44),
                (10,35),(11,23),(12,8)],'Cam',bore=6)
            cyl('Cam centre '+str(j),c-Y*10,Y,8,5,'Cam')
            bridge('Diagonal web '+str(j),point(279,-238,z),point(62,-238,z-22*k),4,'Alloy')
        if k<0:
            box('Chain tower',point(211,-231,68),(27,12,46),'Alloy',3)
            cyl('Cam sensor',point(211,-231,103),Z,12,26,'socket')
            box('Sensor plug',point(211,-231,117),(29,19,13),'socket',2)
    channel='centre'
    # ME-04264. Keep all 39 fasteners and register the seats to the new face.
    group,drawing,shift,kind=setgroup('timing','ME-04264',-Y*120)
    with open(R+'dist/chain-bolts.json') as stream:
        stations=json.load(stream)
    assert len(stations)==39
    # End at the cover skin until the tapped seats and depths are known.
    for spec in sorted(stations,key=lambda s:s['id']):
        j=spec['id']
        c=V((spec['x'],-237,spec['z']))
        name='Cover screw '+str(j)
        lug=cyl('Chain lug '+str(j),c-Y*.50,Y,7.45,1,'Alloy',bore=3.3)
        seat=cyl(name+' seat',c-Y*1.65,Y,7,1.3,'plate',bore=3.12)
        # Match ring counts through the recessed hex and its lead-in chamfer.
        external=spec['drive']=='external'
        def ring(depth,r,hexagonal=False):
            row=[]
            for i in range(48):
                a=tau*i/48
                radius=r/cos(a%(tau/6)-tau/12) if hexagonal else r
                row.append(c+V((radius*cos(a),-depth,radius*sin(a))))
            return row
        profile=[(.1,2.72),(0.25,3),(2.3,3)]
        if external:
            rows=[ring(*s) for s in profile]+[ring(d,r,True) for d,r in [(2.3,4.7),(2.58,5),(6.16,5),(6.6,4.55)]]
        else:
            rows=[ring(*s) for s in profile+[(2.3,5.05),(2.54,5.35),(6.92,5.35),(7.3,4.96)]]
            rows.extend([ring(d,r,True) for d,r in [(7.3,2.76),(7.06,2.51),(4.12,2.51),(3.95,2.37)]])
        cap=loft(name+' hex',rows,'zinc')
        for ob in (lug,seat,cap):
            ob['drawing']='ME-04264 / ME-04266'
            ob['sequence']=spec['number']
            ob['boltGroup']=spec['group']
            ob['lengthMM']=spec['length']
            ob['driveType']=spec['drive']
            ob['basis']='104-H6 figures 143-144. Estimated seat and head dimensions. Hidden shank omitted.'
        cap['part']='Cover '+str(spec['number'])+' · M6 × '+str(spec['length'])+(' external hex' if external else ' socket head')

    # Shared six-pulley reference path, coordinates from model.js shifted to crank origin.
    group,drawing,shift,kind=setgroup('hardware','ME-04411',V((0,-137,0)))
    # ME-04443. The two bolts bear on the removable arm in front of this
    # cover pad. Keep fitted blind sockets inside the pad, clear of the idler.
    pad=box('Front mount',(0,-242.5,-126),(104,11,35),'Alloy',2)
    pad['drawing']='ME-04443'
    pad['basis']='Estimated cover landing, pitch and blind socket depth.'
    for x in [-32.5,32.5]:
        c=V((x,-268.5,-126))
        drill(pad,c+19*Y,Y,5.15,22)
        name='Front mount '+str(x)
        stem=spin(name+' seat',c,-Y,[(-30,4.45),(-29.55,5),(0,5),
                  (0,9.2),(.32,9.6),(1.32,9.6),(1.65,9.18)],'zinc',n=48)
        head=cyl(name+' hex',c-4.75*Y,-Y,14/(2*cos(tau/12)),6.2,'zinc',n=6)
        for item in (stem,head):
            item['catalogue']='010110307'
            item['drawing']='A410001281 / ME-04443'
            item['basis']='0101S*C. Estimated smooth M10 x 30 envelope, head and flange.'
    for j,(x,z,xx,zz) in enumerate([(-178,60,-164,115),(-133,61,-116,149),(136,43,110,119),(167,59,166,115),(-40,92,-28,125)]):
        cyl('Accessory mount '+str(j),(x,-239,z),Y,12,6,'Cut',bore=4.8)
        bridge('Bracket '+str(j),V((x,-236,z)),V((xx,-236,zz)),4.8)
        cyl('Bracket eye '+str(j),(xx,-228,zz),Y,11,26,'Alloy',bore=5)
        bolt('Bracket bolt '+str(j),V((xx,-241,zz)),-Y,7)
        bolt('Mount stud '+str(j),V((x,-242, z)),-Y,7)
    group,drawing,shift,kind=setgroup('drive','ME-04411',-Y*182)
    wheels=[(-164.087,164.087,58.114),(34.185,121.926,-38.743),(-25.069,189.156,31.906),(142.437,165.226,63.812),(0,0,63.812),(-74.067,72.928,-38.743)]
    names=['Steering pump','Idler','Alternator','AC clutch','Crank','Tensioner']
    angles=[]
    for i,(x,z,r) in enumerate(wheels):
        q,h,t=wheels[(i+1)%6]
        angles.append(math.atan2(h-z,q-x)+math.acos((r-t)/math.hypot(q-x,h-z)))
    belt=[]
    for i,(x,z,pitchR) in enumerate(wheels):
        c=V((x,-268,z))
        label=names[i]
        radius=abs(pitchR)-2.15
        delta=angles[i]-angles[i-1]
        if pitchR>0:
            while delta>0:delta-=tau
        else:
            while delta<0:delta+=tau
        for j in range(81):
            a=angles[i-1]+delta*j/80
            e=V((cos(a),0,sin(a)))
            belt.append([c+e*(pitchR+dr)+Y*y for dr,y in [(-2.16,-10.6),(2.16,-10.6),(2.16,10.6),(-2.16,10.6)]])
        cyl(label+' rim',c,Y,radius,25,'Enamel',bore=radius-6,n=96)
        web=cyl(label+' pulley',c+Y*4,Y,radius-5.92,7,'Enamel',bore=min(radius*.54,25)-.1,n=96)
        if i in [0,3,4]:
            for j in range(4 if i!=3 else 3):
                a=tau*j/(4 if i!=3 else 3)+.72
                drill(web,c+V((radius*.61*cos(a),0,radius*.61*sin(a))),Y,8 if i!=4 else 9,36)
        cyl(label+' lip',c-Y*12.7,Y,radius,.96,'plate',bore=radius-4,n=96)
        cyl(label+' hub',c,Y,min(radius*.54,25),29,'liner' if i!=2 else 'Cut',bore=8,n=48)
        bolt(label+' nut',c-Y*14.5,-Y,13 if i==4 else 9)
        if i!=4:
            cyl(label+' shaft',c+Y*28,Y,7.99,38,'Cut')
        else:
            spin('Crank snout',c,Y,[(-13,7.99),(14.5,7.99),(14.5,28.5),(15,28.99),(54,28.99)],'Cut',bore=7)
            cyl('Damper edge',c-Y*6,Y,47,5,'rubber',bore=42)
            cyl('Damper plate',c-Y*1.5,Y,52,4,'liner',bore=25,n=96)
    loft('Serpentine belt',belt,'rubber',loop=True)['route']='3-2-1-5-6-4-3'
    group,drawing,shift,kind=setgroup('accessories','ME-04411',V((0,-123,94)))
    for i in [0,2,3]:
        x,z,_=wheels[i]
        c=V((x,-226,z))
        if i==2:
            cyl('Stator winding',c+Y*43,Y,58,61,'copper')
            for a in range(28):
                t=tau*a/28
                e=X*cos(t)+Z*sin(t)
                bridge('Stator bar '+str(a),c+e*60+Y*6,c+e*60+Y*79,3.7,'Cam')
                bridge('Vent spoke '+str(a),c+e*31,c+e*61+Y*6,3,'Cam')
            for j,b in enumerate([6,32,53,79]):
                cyl('Alternator band '+str(j),c+Y*b,Y,64,6,'Alloy',bore=56)
            cyl('Generator face',c,Y,35,14,'Alloy',bore=7.99)
            cyl('Generator back',c+Y*81,Y,59,8,'Alloy')
            box('Insulator boot',c+V((0,46,64)),(32,33,24),'red',6)
            tube('Alternator lead',[c+V((0,46,68)),c+V((32,47,66)),c+V((64,39,48)),c+V((94,37,8)),c+V((110,32,-13))],5,'rubber')
        elif i==0:
            cyl('Hydraulic pump',c+Y*39,Y,44,75,'Alloy',n=24)
            for j,b in enumerate([8,21,69]):
                cyl('Pump land '+str(j),c+Y*b,Y,47,5,'Cam',n=24)
            for j in range(4):
                t=tau*j/4+.78
                p=c+44*(X*cos(t)+Z*sin(t))
                cyl('Pump lug '+str(j),p+Y*37,Y,9,76,'Alloy')
                bolt('Pump bolt '+str(j),p-Y,-Y)
            cyl('Pump fitting',c+V((0,32,51)),Z,13,18,'zinc',n=6)
            tube('Pump inlet',[c+V((-24,63,22)),c+V((-45,59,49)),c+V((-78,61,58))],9,'Enamel',2)
        else:
            cyl('Compressor shell',c+Y*40,Y,52,78,'Alloy',n=48)
            for j in range(10):
                t=tau*j/10
                p=c+51*(X*cos(t)+Z*sin(t))
                cyl('Compressor web '+str(j),p+Y*43,Y,4,64,'Cam',n=16)
            for j,b in enumerate([9,65,76]):cyl('Compressor land '+str(j),c+Y*b,Y,55,7,'Cam')
            for j,offset in enumerate([-12,15]):
                p=c+V((offset,31+29*j,46))
                cyl('AC port '+str(j),p+Z*9,Z,12,24,'Cut',bore=6)
                tube('AC stub '+str(j),[p+V((20-20*cos(a),0,20+20*sin(a))) for a in [tau*j/64 for j in range(17)]]+[p+V((50,0,40)),p+V((91,0,18))],8,'Cam',2,formed=True)
    for j,x in enumerate([-96,52]):
        p=V((x,-213,181))
        bridge('Upper stay '+str(j),p,V((x,-214,226)),8)
        bridge('Upper gusset '+str(j),p,V((x+(-26 if x<0 else 44),-211,177)),9)
        bridge('Upper ear '+str(j),p,V((x+(17 if x<0 else -24),-213,181)),10)
        bolt('Upper mount '+str(j),p-Y*10,-Y)
    box('Top harness stay',(-22,-240,225),(162,6,12),'Cut',2)
    for j,x in enumerate([-96,52]):
        bridge('Stay tab '+str(j),V((x,-240,225)),V((x,-214,225)),6,'Cut')
        bolt('Harness fixing '+str(j),V((x,-243,225)),-Y,5)
    bridge('Idler carrier',V((34,-228,122)),V((88,-228,58)),12)
    bridge('Tension arm',V((-74,-228,73)),V((-92,-228,104)),13)
    for j,(x,z) in enumerate([(88,58),(-92,104)]):
        cyl('Lever pivot '+str(j),(x,-223,z),Y,13,36,'Cam')
        bolt('Pivot fixing '+str(j),V((x,-241,z)),-Y,7)

    group,drawing,shift,kind=setgroup('cooling','CO-02609',V((0,80,65)))
    tube('Water outlet',[(99,104,102)]+[(99,128-24*cos(a),111+24*sin(a)) for a in [tau*j/72 for j in range(19)]]+[(99,219,135)],14,'Cam',2.8,formed=True)
    cyl('Hose bead',(99,212,135),Y,15.6,5,'Cut',bore=11.2)
    waterGallery=box('Water gallery',(99,104,105),(51,42,26),'Alloy',5)
    if '--uncut' not in sys.argv:
        # Receiver for the common outlet at the top of the block.
        drill(waterGallery,V((99,104,99)),Z,5.2,21)
    cyl('Coolant sender',(127,104,106),X,9,18,'zinc',n=6)
    cyl('Sender plug',(141,104,106),X,8,15,'socket')
    tube('Heater return',[(99,182,136),(135,180,133),(147,198,128),(147,240,128)],8,'Cam',1.4)
    cyl('Heater bead',(147,234,128),Y,9,4,'Cut',bore=6.6)
    group,drawing,shift,kind=setgroup('cooling','CO-02659',V((68,-49,-26)))
    cyl('Thermostat seat',(149,-164,-159),X,29,33,'Alloy',bore=16)
    cyl('Thermostat housing',(170,-164,-159),X,28,10,'Cut',bore=16)
    tube('Lower water neck',[(174+45*sin(a),-164-40*(1-cos(a)),-159-36*sin(a)**2) for a in [tau*j/96 for j in range(25)]]+[(219,-229,-195)],18,'Cam',2.7,formed=True)
    cyl('Radiator bead',(219,-223,-195),Y,19.6,5,'Cut',bore=15.3)
    for j,t in enumerate([-1,1]):
        p=V((165,-148,-182) if t<0 else (165,-164,-132))
        cyl('Thermostat ear '+str(j),p,X,9,20,'Alloy')
        bolt('Thermostat '+str(j),p+10*X,X,5)

    # LU-02555 and the 36D oil filler catalogue place both controls on LH chain cover.
    group,drawing,shift,kind=setgroup('filler','LU-02555',-Y*120)
    P=V((307,-206,43))
    spin('Filler neck',P,Z,[(84,20),(93,20),(105,20),(123,21),(125,23),(131,23),(132,22)],'Alloy',bore=17,n=96)
    cyl('Filler seat',P+Z*132.45,Z,22,.95,'Cut',bore=17,n=96)
    bridge('Neck buttress',P+V((-19,0,107)),V((266,-207,111)),4,'Alloy')
    group,drawing,shift,kind=setgroup('cap','LU-02555',V((0,-120,70)))
    # Lobed perimeter with radiused roots, tapered mould release and a recessed pad.
    rows=[]
    for z,r,f in [(134.9,23.2,2.5),(135.3,23.9,3.15),(136.2,24.4,3.55),(145.7,24.2,3.55),(147.4,23.8,3.25),(148.4,23,2.5),(149,21.7,1.4),(149.2,19.7,0),(149.05,18.4,0),(148.7,18.05,0),(148.54,17.9,0)]:
        row=[]
        for j in range(192):
            a=tau*j/192
            radius=r+f*(.5+.5*math.tanh(2.35*cos(a*8)))
            row.append(P+V((cos(a)*radius,sin(a)*radius,z)))
        rows.append(row)
    cap=loft('Oil filler cap',rows,'GoldPoly')
    cap['catalogue']='15255AA100'
    cap['replacesWith']='15255AA170'
    cyl('Cap legend',P+148.63*Z,Z,17.87,.20,'OilMark',n=96)
    spin('Cap spigot',P,Z,[(120.5,14.5),(121.5,15.45),(131.8,15.45),(132.2,16.2),(134.95,16.2)],'GoldPoly',bore=12.8,n=80)
    # Indicative thread, uncalibrated pitch. Bottom of skirt is hollow.
    rows=[]
    for j in range(151):
        a=tau*j/80
        h=121.8+j*.061
        depth=min(1,.13+j*.16,.13+(150-j)*.16)
        rows.append([P+V((r*cos(a),r*sin(a),z)) for r,z in [(15.38,h-.88),(15.4+1.16*depth,h-.34),(15.4+1.16*depth,h+.35),(15.38,h+.89)]])
    loft('Cap thread',rows,'GoldPoly')
    group,drawing,shift,kind=setgroup('oring','LU-02555',V((0,-120,31)))
    loft('Filler gasket',[[P+V(((19+1.58*cos(b))*cos(a),(19+1.58*cos(b))*sin(a),133.91+1.02*sin(b))) for a in [tau*j/96 for j in range(96)]] for b in [tau*i/16 for i in range(16)]],'rubber',loop=True)
    group,drawing,shift,kind=setgroup('filler','LU-02555',-Y*120)
    spin('Gauge boss',D,G,[(53,13),(74,11),(89,8.6)],'Alloy',bore=4.8)
    cyl('Dipstick guide',D+G*109,G,6.4,44,'plate',bore=4.25)
    cyl('Guide lip',D+G*131,G,7.3,4,'Cut',bore=4.25)
    group,drawing,shift,kind=setgroup('gauge','LU-02555',-Y*120+G*64)
    cyl('Gauge stem',D+G*106,G,4.18,56,'liner')
    cyl('Gauge O ring',D+G*133.4,G,6.8,1.5,'rubber',bore=4)
    spin('Gauge plug',D,G,[(134,7.6),(136,9),(143,8.5),(146,10)],'GoldPoly')
    box('Dipstick grip',D+G*150,(30,17,10),'GoldPoly',4,angle=12,axis='Z')
    for j in [-1,0,1]:
        box('Grip rib '+str(j),D+G*150+V((-j*.7,j*3.2,5)),(21,1.2,.95),'GoldPoly',.3,angle=12,axis='Z')

    group,drawing,shift,kind=setgroup('intake','FU-04653',Z*155)
    # FU-05047 and a rear EZ36 photograph. The branch interfaces remain
    # fixed. The raised throttle neck passes over the rear joint tower.
    def plenum_section(y,w,low,high,r):
        ring=[]
        for i,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(7):
                t=tau*(i+j/6)/4
                ring.append((sx*(w-r)+r*cos(t),y,(high-r if sz>0 else low+r)+r*sin(t)))
        return ring
    plenum=loft('Intake plenum',[plenum_section(*p) for p in [
        (-101,56,174,218,14),(-96,69,160,232,17),(-83,79,150,242,20),
        (-71,82,147.5,244.5,20),(90,82,147.5,244.5,20),
        (106,82,147.5,244.5,20),(119,81,149,260,20),
        (133,76,158,280,19),(148,66,184,282,17),(156,57,193,285,14),
        (162,52,197,286,11)]],'Plenum')
    throttleZ=242
    drill(plenum,V((0,154,throttleZ)),Y,34,40)
    plenum['basis']='FU-05047. Elevated rear neck estimated from EZ36 photo. Internal distribution incomplete.'
    box('Resonator',(0,24,245),(137,158,21),'Plenum',9)
    for j,y in enumerate([-54,115]):box('Plenum seam '+str(j),(0,y,198),(166,4,91),'Plenum',1.4)
    for k,channel in [(1,'LH'),(-1,'RH')]:
        for j,y in enumerate([-98.4+halfStagger*k,halfStagger*k,98.4+halfStagger*k]):
            cyl('Intake gasket '+str(j),point(234,y,111),Z,32,2,'rubber',bore=24)
            cyl('Runner base '+str(j),point(234,y,119),Z,33,14,'Plenum',bore=24)
            # Keep the existing plenum and accessory interfaces fixed as the head moves.
            top=(j-1)*98.4+9*k
            tube('Intake runner '+str(j),[point(234,y,125),point(220,top,174),point(183,top,206),point(138,top+7,215),point(56,top+10,211)],29,'Plenum',4)
            for i,x in enumerate([96,154]):cyl('Runner bead '+str(j)+' '+str(i),point(x,top+7,213),X,30.5,5,'Plenum',bore=26)
            for side in [-1,1]:
                box('Intake ear '+str(j)+' '+str(side),point(234,y+side*36,118),(23,21,14),'Plenum',3)
                bolt('Intake '+str(j)+' '+str(side),point(234,y+side*39,125),Z,5)
        box('Fuel rail',point(277,0,126),(15,290,17),'plate',4)
        for j,y in enumerate([-98.4+halfStagger*k,halfStagger*k,98.4+halfStagger*k]):
            bridge('Injector '+str(j),point(277,y,126),point(262,y,98),5,'socket')
        for j,y in enumerate([-83.4+halfStagger*k,83.4+halfStagger*k]):
            box('Rail bracket '+str(j),point(282,y,108),(31,12,21),'plate',2)
            bolt('Rail '+str(j),point(292,y,118),Z,5)
    channel='centre'
    throttle=box('Throttle flange',(0,171,throttleZ),(106,18,95),'Cut',6)
    drill(throttle,V((0,171,throttleZ)),Y,34,51)
    cyl('Throttle body',(0,205.5,throttleZ),Y,43,51,'Alloy',bore=34)
    cyl('Intake bell',(0,235.75,throttleZ),Y,39,9.5,'Cut',bore=34)
    cyl('Butterfly',(0,207,throttleZ),Y,33.7,2,'zinc')
    bridge('Butterfly shaft',V((-44,210,throttleZ)),V((44,210,throttleZ)),4,'ferrule')
    box('Throttle actuator',(-60,208,throttleZ),(43,46,56),'socket',9)
    for j in range(4):
        a=tau*j/4+tau/8
        bolt('Throttle '+str(j),V((54*cos(a),180,throttleZ+54*sin(a))),Y)

    # FU(H6DO)-8/9/10. Upper clips attach to the rail stays, with a separate
    # return across each coil bank. Stations inferred from injector pitch and
    # donor photographs. Engine-side endpoints only.
    group,drawing,shift,kind=setgroup('loom','ME-04534',V((0,26,113)))
    for k,channel in [(1,'LH'),(-1,'RH')]:
        drawing='ME-04534'
        cyl('Harness trunk',point(277,6,149),Y,7,296,'rubber')
        for j in range(49):
            cyl('Conduit rib '+str(j),point(277,-138+j*6,149),Y,7.8,2.5,'socket',bore=6.9,n=20)
        for j,y in enumerate([-98.4+halfStagger*k,halfStagger*k,98.4+halfStagger*k]):
            tube('Injector lead '+str(j),[point(277,y-16,149),point(262,y-12,141),point(261,y,116),point(270,y,112)],2.9,'rubber')
        for j,y in enumerate([halfStagger*k,98.4+halfStagger*k]):
            box('Loom support '+str(j),point(277,y,137),(10,10,7),'plate',1)
            cyl('Loom clamp '+str(j),point(277,y,149),Y,10,10,'socket',bore=7.6)
            box('Clip tang '+str(j),point(279,y,159),(7,8,4),'socket',1)
        tube('Wiring bend',[point(277,153,149),point(277,181,149),point(249,207,156),point(186,207,164)],7,'rubber')
        box('Engine coupler',point(178,207,164),(29,27,26),'socket',3)
        box('Coupler lock',point(175,207,178),(14,18,4),'zinc',1)
        drawing='ME-04149'
        tube('Coil feed',[point(277,143,149),point(294,163,114),point(339,126,105),point(366,101,99),point(389,99,85),point(388,106,56),point(388,60,56),point(388,-146,56)],5.1,'rubber')
        for j,y in enumerate([-98.4+halfStagger*k,halfStagger*k,98.4+halfStagger*k]):
            tube('Coil tail '+str(j),[point(388,min(y,86),56),point(387.2,y,45)],4.4,'rubber')
            box('Harness plug '+str(j),point(387.2,y,41),(14,21,15),'socket',2)
            box('Lock tab '+str(j),point(395.2,y,40),(4,10,9),'zinc',1)
            for t in range(5):
                cyl('Sleeve rib '+str(j)+' '+str(t),point(388,min(y,84)+3*t-18,56),Y,5.8,1.6,'socket',bore=5,n=20)
    channel='centre'
    group,drawing,shift,kind=setgroup('intake','FU-04653',Z*155)
    box('Resonator lip',(0,23,249),(140,162,5),'Plenum',2)
    for k,channel in [(1,'LH'),(-1,'RH')]:
        for j,y in enumerate([-98.4+halfStagger*k,halfStagger*k,98.4+halfStagger*k]):
            top=(j-1)*98.4+9*k
            tube('Runner mould seam '+str(j),[point(260,y,131),point(244,top,188),point(191,top,232),point(138,top+7,243),point([68,74,78][j],top+9,240)],1.55,'Plenum')
            cyl('Runner collar '+str(j),point(234,y,138),Z,30.5,4,'Plenum',bore=28)
    channel='centre'
    # Arched stay spans the new throttle flange and keeps both fasteners.
    loft('Throttle stay',[[(x,174+a,z+b) for a,b in [(-8,-4),(8,-4),(8,4),(-8,4)]]
         for x,z in [(-136,249),(-88,249),(-79,258),(-67,288),(-59,294),
                     (59,294),(67,288),(79,258),(88,249),(136,249)]],'Cam',1.2)
    for j,x in enumerate([-125,125]):
        bolt('Stay fastener '+str(j),V((x,174,253)),Z,6)
        bridge('Plenum tab '+str(j),V((x,174,247)),V((x,118 if x>0 else 100,230)),7,'Cam')
    if '--uncut' not in sys.argv:
        with open(R+'.work/station06/passages.json') as stream:
            solids=json.load(stream)['solids']
        with open(R+'.work/oil06/layout.json') as stream:
            changes=json.load(stream)['changes']
        changes={k:v for k,v in changes.items() if k not in backing}
        solids.update(changes)
        for ob in parts:
            name=ob['occurrence']
            if name in changes or (name in solids and name.endswith(('.head.gasket','.cylinder.head'))):
                v,f=solids[name]
                ob.data.clear_geometry()
                ob.data.from_pydata([V(p)*.001 for p in v],[],f)
                ob.data.update()
                ob['basis']='ME-03338, 104-H6 fig 232. Reconstructed coolant and lubrication cavities.'
                if name in changes:ob['basis']='LU-02384 / ME-03422. Internal shape and routing estimated.'
                if 'pressure.' in name and name in changes:
                    ob['basis']='ME-03445, LU-02560 and photo 209. Registered pan location. Thread, feed and depth estimated.'
    # ME-03430–32. The two rear washers lack the inlay (104-H6 p.73).
    # Geometry is estimated. Recess and receiver are cut by case_joint.py.
    sys.path.insert(0,R+'scripts')
    from case_joint import sites, SEAT, UPPER, UPPER_SEAT
    channel='RH'
    group,drawing,shift,kind=setgroup('case','ME-03432',-X*64)
    for index,(site,y,z) in enumerate(sites(halfStagger*2)):
        label='Case joint '+site+' '
        origin=V((-SEAT,y,z))
        sealed=index<12
        seat=cyl(label+'washer',origin-X,X,9,2,'plate',bore=6.55 if sealed else 5.25,n=48)
        seat['catalogue']='11034AA010' if sealed else '803010120'
        items=[seat]
        if sealed:
            insert=spin(label+'inlay',origin,X,[(-2,6.32),(-1.79,6.55),(-.21,6.55),(0,6.32)],'rubber',bore=5.1,n=48)
            items.append(insert)
        # Single-piece, chamfered 12 mm AF study head and reduced shank.
        # Sample a right-handed thread over the final 20 mm. The LH
        # receiver is a major-diameter envelope without female threads.
        def row(x,r,hexagon=False):
            points=[]
            for i in range(24):
                a=tau*i/24
                rad=r if not hexagon else r/cos((a%(tau/6))-tau/12)
                points.append((x,y+rad*cos(a),z+rad*sin(a)))
            return points
        rows=[row(-SEAT+t,r,h) for t,r,h in [
              (-10,5.45,True),(-9.4,6,True),(-3.8,6,True),
              (-3.4,7.45,False),(-3.18,7.75,False),(-2.22,7.75,False),
              (-2,7.55,False),(-2,5.1,False),(-1.62,4.83,False),
              (2,4.83,False),(3,4.48,False)]]
        rows.append(row(7.65,4.48))
        for step in range(129):
            x=8+1.25*step/8
            ring=[]
            for i in range(24):
                a=tau*i/24
                phase=abs((step/8-i/24)%1-.5)
                r=4.28+min(.67,max(0,(.43-phase)*1.95))
                r=min(r,4.28+(x-8)*.84,4.1+(28-x)*.85)
                ring.append((x,y+r*cos(a),z+r*sin(a)))
            rows.append(ring)
        fastener=loft(label+'bolt',rows,'zinc')
        fastener['catalogue']='10941AA020'
        items.append(fastener)
        for item in items:
            item['caseSeat']=site
            item['feature']='Cross bolt · '+site
            item['basis']='ME-03430–32 and 104-H6 p.73. Position and hardware profile estimated.'
            item['part']=site+' · '+('Cross bolt' if item==fastener else
                'Rubber inlay' if item!=seat else 'Sealing washer' if sealed else 'Plain washer')
    # Upper joint. ME-03433 and 104-H6 photo 221. A70862 is tentative.
    group,drawing,shift,kind=setgroup('case','ME-03433',-X*64)
    for j,(y,z,_) in enumerate(UPPER):
        rows=[row(-UPPER_SEAT+t,r,h) for t,r,h in [
              (-7.9,5.4,True),(-7.35,6,True),(-1.9,6,True),
              (-1.55,7.45,False),(-1.3,7.95,False),(-.22,7.95,False),
              (0,7.7,False),(0,4.15,False),(.35,3.92,False),
              (2,3.92,False),(3,3.8,False)]]
        rows.append(row(6.6,3.8))
        for step in range(129):
            x=7+1.25*step/8
            ring=[]
            for i in range(24):
                a=tau*i/24
                phase=abs((step/8-i/24)%1-.5)
                rad=3.27+min(.67,max(0,(.43-phase)*1.95))
                rad=min(rad,3.27+(x-7)*.84,3.15+(27-x)*.85)
                ring.append((x,y+rad*cos(a),z+rad*sin(a)))
            rows.append(ring)
        boltID='U'+str(j+1)
        fastener=loft('Upper joint '+boltID+' bolt',rows,'zinc')
        fastener['upperSeat']=boltID
        fastener['feature']='Upper joint'
        fastener['basis']='ME-03433. A70862 candidate. Locations, head and thread profile estimated.'
        fastener['part']=boltID+' · '+('Raised rear bolt' if j==4 else 'Upper case bolt')
    export_parts('ez36')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            rv=area.spaces.active.region_3d
            rv.view_location=V((0,0,0))
            rv.view_distance=1.54
            rv.view_rotation=V((.28,-.1,1)).to_track_quat('-Z','Y')
    bpy.ops.wm.save_as_mainfile(filepath=R+'.work/ez36-source.blend',copy=True,compress=True)
    print('Exported EZ36 study',len(parts))
