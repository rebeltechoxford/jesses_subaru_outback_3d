"""Phase 04. Run in the visible Blender session via Blender MCP.
Run after assigning routes from scripts/parking_routes.py in the same MCP call.
Vehicle coordinates, mm. See documentation/epb.md.
"""
import bpy, bmesh, math
from math import cos, sin, tau, radians
from mathutils import Vector as V, Matrix
R = 'D:/3D/jesses_subaru_outback_3d/'
title = 'BR | Parking drive'
S = bpy.data.scenes.get(title) or bpy.data.scenes.new(title)
bpy.context.window.scene = S
S.unit_settings.system = 'METRIC'
S.unit_settings.length_unit = 'MILLIMETERS'
for o in list(S.objects):
    if o.get('parkingStudy'): bpy.data.objects.remove(o, do_unlink=True)
assert not len(S.objects)
X,Y,Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
mats = {}
def material(name, color, metal, rough):
    m = bpy.data.materials.get('EPB '+name) or bpy.data.materials.new('EPB '+name)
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
    mesh=bpy.data.meshes.new('EPB '+name)
    mesh.from_pydata([V(p)*.001 for p in pts],[],faces)
    mesh.materials.append(mats[mat])
    o=bpy.data.objects.new('EPB '+name,mesh)
    S.collection.objects.link(o)
    o['parkingStudy']=True
    o['groupID']=group
    o['part']=name
    o['role']=role
    o['channel']=channel
    o['typeID']=kind
    o['occurrence']='epb.'+channel+'.'+name.lower().replace(' ','.')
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
def tube(name,path,r,m,bore=0):
    n=24 if group=='exhaust' else 12
    p=[V(a) for a in path]
    ds=[(b-a).normalized() for a,b in zip(p,p[1:])]
    ts=[ds[0]]+[(a+b).normalized() for a,b in zip(ds,ds[1:])]+[ds[-1]]
    def alignment(e):return abs(e.dot(ts[0]))
    u=ts[0].cross(min([X,Y,Z],key=alignment)).normalized()
    rows=[]
    for i,t in enumerate(ts):
        if i:u=u-(ts[i-1]+t)*u.dot(t)/(1+ts[i-1].dot(t))
        v=t.cross(u)
        rows.append([a+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for a in [p[i]] for j in range(n)])
    if bore:
        rows.extend([[a+(b-a)*(bore/r) for b in row] for a,row in zip(reversed(p),reversed(rows[:]))])
    return loft(name,rows,m,loop=bool(bore))
# Remote EPB. PB-3 and used assemblies establish form, not installed dimensions.
group='drive'
channel='EPB'
role='fixed'
kind='actuator'
C=V((-242,2060,364))
def local(x,y,z):return C+V((x,y,z))
box('Motor and spindle housing',C,(216,88,74),'cap',9)
box('Lower cover',local(0,0,-38),(211,86,7),'shell',3)
box('Cover joint',local(0,0,-34),(218,90,3),'rubber',1)
box('Upper moulding',local(0,0,37),(205,78,9),'cap',4)
box('Motor shoulder',local(-41,44,0),(118,24,60),'cap',8)
box('ID pad',local(-65,-8,-42),(52,46,1.4),'ivory',.55)
for i in range(16):
    box('Label stripe '+str(i),local(-83+i*2.3,-20,-42.8),(.55+(i%3)*.38,10,.18),'shell',.04)
for i in range(3):
    box('Data line '+str(i),local(-65,-6+5*i,-42.8),(41-i*4,.94,.18),'plate',.03)
# Moulded stiffener lattice on the underside
for j in range(3):
    for i in range(10 if j!=1 else 8):
        if j==0 and i>6:continue
        cyl('Cell '+str(j)+' '+str(i),local(-27+12*i+6*(j%2),-26+j*10.4,-43.4),Z,7.05,5,'cap',bore=5.36,n=6)
for i in range(6):
    box('Case rib '+str(i),local(-79+i*30,-44,-2),(3,6,50),'cap',1)
cyl('Service boss',local(80,-21,-42),Z,15,7,'enamel')
cyl('O ring',local(80,-21,-46),Z,12,2,'rubber',bore=10)
cyl('Release cap',local(80,-21,-49),Z,11.5,6,'cap',n=6)
box('Release index',local(80,-21,-52),(13,2.1,1),'mark',.35)
box('Socket',local(-8,-54,4),(38,23,29),'shell',4)
box('Weather seal',local(-8,-66,4),(34,4,26),'red',1.5)
box('Cord connector',local(-8,-77,4),(34,22,25),'cap',3)
box('Connector latch',local(-8,-72,-10),(15,24,4),'zinc',1)
for i,m in enumerate(['shell','blue','mark','red']):
    x=-17+i*6
    tube('Cord '+str(i),[local(x,-87,4),local(x,-92,4),local(-8+i*2-3,-98,13)],1.55,m)
tube('Cord boot',[local(-8,-98,13),local(-8,-100,20),local(-8,-100,29)],6.8,'rubber')
for i in range(3):cyl('Cord relief '+str(i),local(-8,-100,20+i*4),Z,8,2,'cap')
for s in [-1,1]:
    key='Left' if s==1 else 'Right'
    spin(key+' socket',C,s*X,[(106,24),(113,24),(116,18),(127,18),(130,13),(135,13)],'shell',bore=6)
    cyl(key+' union',local(133*s,0,0),X,13.9,14,'zinc',bore=6,n=6)
    cyl(key+' sheath seat',local(141*s,0,0),X,8.2,8,'plate',bore=5.26)
    for i in range(3):cyl(key+' boot '+str(i),local((146+3*i)*s,0,0),X,8.3-i*.7,3.2,'rubber',bore=5.22)
kind='mount'
# Upper saddle, slotted lower stay and offset rear support.
box('Upper saddle',local(-18,-17,43),(171,37,4),'enamel',1.4)
for i,x in enumerate([-86,22]):
    k=str(i+1)
    box('Fold '+k,local(x,-34,64),(27,4,45),'enamel',1)
    tab=box('Wing '+k,local(x,-46,87),(32,32,4),'enamel',1.6)
    drill(tab,local(x,-49,87),Z,9,12)
    cyl('Isolator '+k,local(x,-49,87),Z,9,13,'rubber',bore=5.6)
    cyl('Top hat '+k,local(x,-49,92),Z,11.5,4,'rubber',bore=5.6)
    cyl('Spacer '+k,local(x,-49,95),Z,5.6,31,'plate',bore=4)
    cyl('Floor seat '+k,local(x,-49,100),Z,9,13,'enamel',bore=4)
    cyl('Stud '+k,local(x,-49,92),Z,4,42,'plate')
    nut('Saddle bolt '+k,local(x,-49,77),-Z,7.6,5,0)
stay=box('Lower bracket',local(-11,29,-43),(127,26,4),'enamel',1.6)
for i,x in enumerate([-61,39]):
    cyl('Bracket washer '+str(i),local(x,29,-46),Z,10,2,'plate')
    cyl('Bracket hex '+str(i),local(x,29,-50),Z,7.2,6,'zinc',n=6)
for i in range(3):drill(stay,local(-34+i*23,29,-43),Z,7,10)
box('Tank bracket return',local(-35,54,-43),(40,32,4),'enamel',1)
web=box('Tank bracket',local(-35,68,39),(40,4,165),'enamel',1.4)
for z in [2,37,72]:drill(web,local(-35,68,z),Y,11,12)
for s in [-1,1]:box('Gusset '+str(s),local(-35+19*s,63,39),(3,10,163),'enamel',1)
box('Tank flange',local(-35,54,122),(40,31,4),'enamel',1.1)
cyl('Lower bush',local(-35,50,133),Z,14,19,'rubber',bore=6)
cyl('Rear spacer',local(-35,50,134),Z,6,21,'plate')
box('Rear floor foot',local(-35,50,150),(31,21,16),'enamel',3)
cyl('Rear fastener',local(-35,50,117),Z,8.8,7,'zinc',n=6)
for channel,s in [('LH',1),('RH',-1)]:
    def p(x,y,z):return V((x*s,y,z))
    group='route'
    kind='cable'
    role='fixed'
    f=[V(a) for a in routes[channel]['fixed']]
    tube('Bowden casing',f,5.25,'tread')
    for j,idx in enumerate(([118,167] if s==1 else [56,155])):
        a=f[idx]
        axis=(f[idx+1]-f[idx-1]).normalized()
        name=['Floor','Rail'][j]
        cyl(name+' cushion',a,axis,7.25,23,'rubber',bore=5.4)
        cyl(name+' strap',a,axis,9.1,15,'plate',bore=7.2)
        if j==0:
            box('Outer flag',a+p(12,0,9),(24,15,3),'plate',1)
            box('Outer bend',a+p(21,0,14),(3,15,11),'plate',1)
            box('Outer lug',a+p(24,0,19),(14,17,3),'plate',1)
            cyl('Outer stud',a+p(22,0,27),Z,4,21,'plate')
            cyl('Outer bolt',a+p(21,0,15),Z,6,5,'zinc',n=6)
        else:
            box('Rail flag',a+p(0,10,-9.9),(14,23,3),'plate',1)
            box('Rail fold',a+p(0,19,-11.9),(14,3,4.8),'plate',1)
            box('Rail foot',a+p(-7,19,-15.4),(22,14,3),'plate',1)
            cyl('Rail bolt',a+p(-12,19,-10.5),Z,5.6,6,'zinc',n=6)
    tube('Chafe sleeve',f[124:162] if s==1 else f[65:147],7.25,'rubber',5.32)
    if s==1:
        for label,idx in [('Tunnel',21),('Band',55)]:
            a=f[idx]
            axis=(f[idx+1]-f[idx-1]).normalized()
            cyl(label+' cushion',a,axis,7.2,20,'rubber',bore=5.36)
            cyl(label+' clasp',a,axis,9,14,'plate',bore=7.15)
            box(label+' tail',a+p(0,12,9),(15,28,3),'plate',.85)
            cyl(label+' clip bolt',a+p(0,21,6),Z,6,6,'zinc',n=6)
            cyl(label+' clip stud',a+p(0,21,13),Z,3.4,10,'plate')
    role='flex'
    tube('Free span',routes[channel]['flex'],5.25,'rubber')
    group='drum'
    role='hub'
    kind='anchor'
    def variant(part,name,c,r):
        key='running.rear.'+channel+'.'+part
        src=next(o for o in bpy.data.scenes['BR | Brake survey'].objects if o.get('occurrence')==key)
        ob=add(name,[v.co*1000 for v in src.data.vertices],[tuple(f.vertices) for f in src.data.polygons],'enamel')
        ob['replaces']=key
        drill(ob,c,X,r,24)
        return ob
    seat=p(755,2667,379)
    variant('shoePlate','Cable back plate',seat,6.3)
    cyl('Crimp sleeve',seat-p(14,0,0),X,7.6,12,'plate',bore=2)
    cyl('Cable gland',seat-p(5,0,0),X,10,6.2,'enamel',bore=2)
    cyl('Plate spigot',seat+p(1,0,0),X,6,8,'plate',bore=2)
    cyl('Locking clip',seat+p(3,0,0),X,8.4,2.2,'zinc',bore=5.9)
    box('Clip ear',seat+p(3,-8,0),(2,5,6),'zinc',.7)
    kind='linkage'
    P=p(784,2788,409)
    variant('web0','Secondary web',P,3.3)
    lever=loft('Operating lever',[[p(x,y,z) for y,z in [(2780,411),(2785,416),(2794,414),(2811,371),(2811,342),(2802,306),(2796,296),(2785,296),(2785,306),(2795,312),(2800,349),(2799,367)]] for x in [775,780]],'plate',edge=.9)
    drill(lever,P-p(6,0,0),X,3.35,18)
    cyl('Lever pin',P-p(3,0,0),X,3.16,15,'zinc')
    cyl('Wave washer',P-p(3,0,0),X,5.9,2,'shell',bore=3.25)
    cyl('Retainer',P+p(3,0,0),X,5,2,'zinc',bore=3.1)
    cyl('Rivet head',P-p(10,0,0),X,5,2,'zinc')
    wire=[p(x,y,z) for x,y,z in [(744,2667,379),(759,2667,379),(763,2668,377),(766,2670,373),(766,2672,363),(766,2674,345),(766,2679,326),(766,2689,309),(766,2703,298),(766,2719,293),(766,2736,292),(766,2758,294),(766,2789,301)]]
    tube('Inner wire',wire,1.68,'nickel')
    tube('Entry guide',wire[2:10],3.4,'shell',2.1)
    for i,j in enumerate([5,8]):
        cyl('Guide foot '+str(i),wire[j]-p(6.3,0,0),X,3,7.6,'enamel')
    cyl('Cable nipple',p(771,2789,301),X,3.9,12,'zinc')
    box('Lever fork',p(772,2794,301),(9,4,10),'plate',1)
    box('Hook',p(768,2791,305),(3,8,3),'plate',.85)
# Installed envelope from FU-05148 and FU-04997/8. Coordinate estimates only.
role='fixed'
group='tank'
kind='vessel'
channel='Fuel'
material('tank',(.149,.17,.18),.71,.37)
material('guard',(.047,.056,.067),.15,.53)
material('foil',(.64,.65,.62),.79,.39)
# Transverse stations. Follow the raised centre saddle, two deep sumps,
# step above the differential and right front recess behind the EPB.
sections=[]
for x,front,rear,bottom,top in [
    (-451,2172,2248,309,475),(-446,2165,2256,281,475),(-427,2146,2272,256,482),
    (-402,2142,2270,245,490),(-371,2142,2312,245,490),
    (-346,2142,2400,245,490),(-327,2142,2440,245,490),
    (-300,2142,2452,245,490),(-253,2142,2454,245,490),(-204,2142,2454,245,490),
    (-157,2142,2454,245,490),(-138,2142,2454,256,490),
    (-115,2132,2454,321,490),(-98,2112,2454,392,490),(-78,2086,2454,412,482),
    (-57,2075,2454,416,482),(0,2072,2454,416,491),
    (67,2072,2454,416,491),(92,2072,2454,405,491),(108,2072,2454,365,491),
    (125,2072,2454,293,491),(141,2072,2454,254,491),(163,2072,2454,245,491),
    (220,2072,2454,245,491),(282,2072,2454,245,491),(319,2072,2445,245,491),
    (345,2072,2402,245,491),(374,2072,2312,245,491),(408,2076,2270,245,491),
    (428,2085,2264,255,480),(444,2097,2255,277,475),(451,2120,2234,309,475)]:
    mid=(front+rear)/2
    e=max(0,min(1,(288-abs(x))/57))
    tail=rear+e*203
    extra=max(0,min(1,(abs(x)-98)/30,(402-abs(x))/50))
    top+=19*extra
    crown=top+43*extra*max(0,min(1,(rear-2310)/110))
    shoe=max(0,min(1,(abs(x)-(213 if x<0 else 126))/40,(407-abs(x))/38))
    nose=front-shoe*(143 if x<0 else 66)
    mid=(rear+nose)*.5
    if abs(x)<100:bottom=min(bottom,399)
    if abs(x)<100:top+=17 if x>=0 else 7
    # Widen the stamped shoulders below the side rails, away from the bands.
    if abs(x)>402:x+=math.copysign(min(12,(abs(x)-402)*.26),x)
    if abs(x)<110 and x>=0:crown+=49
    if -110<x<0 and x not in (-78,-57):crown+=19
    sections.append([V((x,y,z)) for y,z in [
        (front,min(450,bottom+69)),(front-2-shoe*7,min(443,bottom+59)),(nose+13*shoe,min(439,bottom+51)),(nose+2*shoe,min(434,bottom+40)),
        (nose,min(428,bottom+32)),(nose+5,min(424,bottom+14)),(nose+16,bottom+4),(nose+24,bottom),
        (mid,bottom),(rear-29,bottom),(rear-12,bottom+6),(rear,min(431,bottom+24)),
        (rear+2,436),(rear+6,446),(rear+11+e*80,453),(tail+15,463),
        (tail+15,crown-9),(tail+8,crown-2),(rear,crown),(min(rear-25,2321),top),(front+28,top),
        (front+9,top-8),(front,top-24)]])
loft('Saddle tank envelope',sections,'tank')
# Recessed pump and sub sender service rings on the crown.
for label,x,y,r,h in [('Pump',-250,2236,61,509),('Sender',252,2190,45,510)]:
    cyl(label+' ring',(x,y,h+2),Z,r+7,5,'plate',bore=r-5)
    cyl(label+' gasket',(x,y,h+1),Z,r-5,3,'rubber')
    cyl(label+' cover',(x,y,h+5),Z,r-6,7,'enamel')
    for j in range(8):
        angle=tau*j/8
        cyl(label+' nut '+str(j),(x+r*cos(angle),y+r*sin(angle),h+6),Z,4.6,4,'zinc',n=6)
for s in [-1,1]:
    channel='LH' if s==1 else 'RH'
    def P(x,y,z):return V((s*x,y,z))
    kind='band'
    front=2072 if s==1 else 2142
    band=[]
    turn=front-66 if s==1 else front-16
    for x,y,z,dy,dz in [(190,front-15,403,1,0),(190,front-15,322,1,0),(190,front-22,309,.4,-.9),(190,turn-11,305,.5,-.86),(190,turn-15,289,1,0),(193,turn-10,254,.82,.56),(196,turn+3,241,.4,.91),(202,turn+23,243,0,1),(257,2260,243,0,1),(294,2416,243,0,1),(301,2446,242,0,1),(301,2460,248,-.67,.73),(301,2465,264,-1,0),(301,2465,365,-1,0)]:
        band.append([P(x+u,y+t*dy,z+t*dz) for u,t in [(-14,-2),(14,-2),(14,2),(-14,2)]])
    loft('Tank band',band,'plate')
    box('Front band stay',P(190,front-15,437),(29,5,72),'plate',1)
    box('Front band pad',P(190,front-25,474),(34,27,5),'enamel',1.4)
    cyl('Front stay bolt',P(190,front-26,469),Z,8,7,'zinc',n=6)
    box('Rear band ear',P(301,2468,365),(32,15,31),'enamel',2)
    cyl('Rear stay bolt',P(301,2457,365),Y,8,7,'zinc',n=6)
    cyl('Front band anchor',P(190,front-26,492 if s==1 else 505),Z,8,38 if s==1 else 66,'plate')
    if s==1:box('Band clip seat',P(202,2053,375),(38,14,4),'enamel',1)
    kind='guard'
    rows=[]
    for y,u,v in [(front-4,164,377),(front+14,144,416),(front+50,135,441),(2258,134,432),(2290,135,403),(2362,137,356),(2410,147,342),(2424,165,332)]:
        rows.append([P(x,y,z) for x,z in [(u,235),(u+12,225),(u+32,222),(v-32,222),(v-12,226),(v,231),(v,235),(v-13,230),(v-33,226),(u+33,226),(u+13,229),(u,239)]])
    loft('Tank protector',rows,'guard')
    for j,x in enumerate([179,229,280]):
        box('Guard bead '+str(j),P(x,2284,221),(8,232,5),'guard',2)
    for j,(x,y) in enumerate([(212 if s==-1 else 232,front+54),(282,2369)]):
        cyl('Protector boss '+str(j),P(x,y,233),Z,11,18,'enamel')
        cyl('Protector washer '+str(j),P(x,y,221),Z,11,2,'plate')
        cyl('Protector nut '+str(j),P(x,y,217),Z,6,6,'zinc',n=6)
channel='Fuel'
kind='shield'
rows=[]
for y,w,z in [(2080,49,375),(2101,65,378),(2124,78,382),(2205,79,382),(2290,77,381),(2357,76,380),(2417,86,377),(2440,88,376)]:
    profile=[(-w-32,267),(-w-20,275),(-w, z-18),(-w+14,z-3),(-w+26,z),(w-26,z),(w-14,z-3),(w,z-18),(w+20,275),(w+32,267)]
    rows.append([V((x,y,h)) for x,h in profile]+[V((x,y,h+3)) for x,h in reversed(profile)])
loft('Tunnel heat shield',rows,'foil')
box('Shield front attachment',(14,2066,376),(27,48,3),'foil',1)
for j,y in enumerate([2115,2190,2265,2340,2410]):
    tube('Shield pressing '+str(j),[(-68,y,374),(-49,y,380),(49,y,380),(68,y,374)],3.2,'foil')
for s in [-1,1]:
    for j,y in enumerate([2170,2380]):
        x=s*126
        box('Shield tab '+str(s)+' '+str(j),(s*110,y,265),(24,23,4),'foil',1)
        box('Shield return '+str(s)+' '+str(j),(s*117,y,251),(14,18,25),'foil',1)
        box('Shield ear '+str(s)+' '+str(j),(s*133,y,239),(40,18,3),'foil',1)
        cyl('Shield spacer '+str(s)+' '+str(j),(s*146,y,239),Z,6,16,'plate')
        cyl('Shield bolt '+str(s)+' '+str(j),(s*117,y,261),Z,7,6,'zinc',n=6)
# H6 EX-02587. Exterior clearance study, upstream section ends at the joint.
group='exhaust'
channel='H6'
kind='pipe'
material('inox',(.34,.298,.231),.82,.34)
material('steel',(.275,.294,.32),.81,.28)
material('seam',(.184,.137,.09),.69,.42)
for label,spec in routes['pipes'].items():
    r,path=spec
    tube(label,path,r,'inox',r-1.6)
# Stamped chamber and rolled ends
spin('Chamber',(0,1584,334),Y,[(-260,29),(-242,30),(-222,48),(-208,52),(208,52),(222,48),(242,30),(260,29)],'steel',bore=27)
for i in [-1,1]:
    cyl('Chamber ring '+str(i),(0,1584+208*i,334),Y,53.6,6,'inox',bore=51)
    cyl('Weld '+str(i),(0,1584+258*i,334),Y,30,6,'seam',bore=27)
cyl('Inlet joint',(0,1223,334),Y,44,13,'plate',bore=27)
for s in [-1,1]:
    label='Left' if s==1 else 'Right'
    box(label+' lug',(s*45,1223,334),(29,12,34),'plate',4)
    cyl(label+' stud',(s*49,1230,334),Y,5,40,'zinc')
    cyl(label+' head',(s*49,1251,334),Y,9,6,'plate',n=6)
box('Collector',(0,2950,269),(72,72,55),'inox',22)
kind='silencer'
for s in [-1,1]:
    label='Left' if s==1 else 'Right'
    def oval(y,w,h):
        row=[]
        for i in range(48):
            a=tau*i/48
            x=cos(a)
            z=sin(a)
            row.append(V((s*(473+18*max(0,min(1,(y-3290)/150))+.90*w*math.copysign(abs(x)**.74,x)),y,357+h*math.copysign(abs(z)**.74,z))))
        return row
    spin(label+' tip adapter',(s*588.82,3523.5,371),Y,[(-13,27),(-7,34),(-3,50),(1,51.4)],'steel',bore=24)
    loft(label+' muffler',[oval(y,w,h) for y,w,h in [(3203,99,61),(3209,111,73),(3220,115,77),(3440,115,77),(3454,109,72),(3460,97,60)]],'steel')
    for j,y in enumerate([3217,3440]):
        loft(label+' roll '+str(j),[oval(y+d,w,h) for d,w,h in [(-3,114,76),(-2,118,80),(2,118,80),(3,114,76)]],'inox')
    # Y-branch two-bolt joint ahead of each silencer
    a=V((s*442,3120,255))
    axis=V((s*.34,.94,.03)).normalized()
    up=V((axis.y,-axis.x,0)).normalized()
    for j in [-1,1]:
        cyl(label+' flange '+str(j),a+j*axis*4,axis,33,7.8,'plate',bore=24)
        b=a+j*up*39
        box(label+' tab '+str(j),b,(29,16,28),'plate',4,angle=-20*s,axis='Z')
        cyl(label+' joint fastener '+str(j),b,axis,5,30,'zinc')
        cyl(label+' hex '+str(j),b+axis*11,axis,8.5,6,'plate',n=6)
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
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/epb.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=(0,2.39,.4)
        rv.view_distance=2.45
        rv.view_rotation=V((-1,.48,-.32)).to_track_quat('-Z','Y')
S['status']='Phase 04 EPB preview. See documentation/epb.md'
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/epb-source.blend',copy=True,compress=True)
print('EPB export',len(parts))
