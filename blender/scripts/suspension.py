"""Phase 03 suspension study. Run in the visible Blender 4.5 session.
Wheel centers, PCD, offset and body references follow the 2010 manuals. Profiles are E. Origin at ground
below front axle. No steering alignment or clearance is implied.
"""
import bpy, bmesh, math, random
from math import pi, sin, cos, sqrt, exp, atan2
from mathutils import Vector, Quaternion
R='D:/3D/jesses_subaru_outback_3d/'
def V(a):return Vector(a)
tau=2*pi
def seq(n):
    return [i/n for i in range(n+1)]
def clamp(x):
    return max(0,min(1,x))
def mix(a,b,t):
    return a+(b-a)*t
def bell(x):
    return exp(-x*x)
def hermite(xs,vs,x):
    if x<=xs[0]:return vs[0]
    for j in range(1,len(xs)):
        if x<=xs[j]:
            i=j-1
            a=max(i-1,0)
            b=min(j+1,len(xs)-1)
            d=xs[j]-xs[i]
            t=(x-xs[i])/d
            m=(vs[j]-vs[a])*d/(xs[j]-xs[a])
            n=(vs[b]-vs[i])*d/(xs[b]-xs[i])
            return mix(vs[i],vs[j],t*t*(3-2*t))+t*(1-t)*((1-t)*m-t*n)
    return vs[-1]
def curve(points):
    xs,vs=zip(*points)
    def evaluate(x):return hermite(xs,vs,x)
    return evaluate
def smooth(ps,n=5,loop=False):
    p=list(map(V,ps))
    q=[p[-1] if loop else p[0]]+p+([p[0],p[1]] if loop else [p[-1]])
    out=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        for j in range(n):
            t=j/n
            out.append(mix(b,c,t*t*(3-2*t))+.5*t*(1-t)*((c-a)*(1-t)-(d-b)*t))
    return out+([p[0]] if loop else [p[-1]])
def mat(name,rgb,metal=0,rough=.35,coat=0):
    m=bpy.data.materials.new('BR / '+name)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    m.use_backface_culling=False
    bs=m.node_tree.nodes.get('Principled BSDF')
    for k,val in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.105)]:
        bs.inputs[k].default_value=val
    return m
def mesh(name,vs,fs,m,out=None,soft=True):
    key='running.'+layer+'.'+side+'.'+name
    if key in c.objects:raise ValueError(key)
    data=bpy.data.meshes.new(key)
    data.from_pydata([tuple(.001*V(v)) for v in vs],[],fs)
    data.update()
    if out is not None:
        hint=V(out)
        score=sum(p.area*p.normal.dot(hint) for p in data.polygons)
        if score<0:data.flip_normals()
    if soft:data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    data.materials.append(m)
    ob=bpy.data.objects.new(key,data)
    c.objects.link(ob)
    ob['occurrence']=key
    ob['layer']=layer
    ob['confidence']='E'
    ob['part']=state['part']
    ob['side']=side
    return ob
def grid(name,rows,m,out=None,loop=False,wrap=False,soft=True):
    n=len(rows[0])
    N=len(rows)
    fs=[]
    for j in range(N if wrap else N-1):
        a=j*n
        b=(j+1)%N*n
        for i in range(n if loop else n-1):
            k=(i+1)%n
            fs.append((a+i,a+k,b+k,b+i))
    return mesh(name,[v for row in rows for v in row],fs,m,out,soft)
def tube(name,path,r,m,n=8):
    p=[V(v) for v in path]
    rings=[]
    closed=(p[-1]-p[0]).length<.001
    if closed:p=p[:-1]
    for i,pt in enumerate(p):
        d=(p[(i+1)%len(p) if closed else min(i+1,len(p)-1)]-p[i-1 if closed else max(0,i-1)]).normalized()
        if i==0:u=d.orthogonal().normalized()
        u=(u-d.dot(u)*d).normalized()
        v=d.cross(u)
        rings.append([pt+r*(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)])
    return grid(name,rings,m,None,True,closed)
def ell(name,ctr,sz,m,n=32,h=16):
    return grid(name,[[V(ctr)+V((sz[0]*cos(tau*k/n)*sin(t),-sz[1]*sin(tau*k/n)*sin(t),sz[2]*cos(t))) for k in range(n)] for t in [0.001+(pi-.002)*f for f in seq(h)]],m,None,True)
def lathe(name,ctr,axis,profile,m,n=48,soft=True):
    q=V((0,0,1)).rotation_difference(V(axis).normalized())
    return grid(name,[[V(ctr)+q@V((r*cos(k*tau/n),r*sin(k*tau/n),z)) for k in range(n)] for r,z in profile],m,None,True,False,soft)
def disc(name,ctr,axis,r,d,m,n=48):
    return lathe(name,ctr,axis,[(r*.96,-d),(r,-d*.87),(r,-d*.2),(r*.96,0),(.01,0)],m,n,n>8)
def panel(name,path,m,hint):
    p=list(map(V,path))
    if (p[-1]-p[0]).length<.01:p=p[:-1]
    center=sum(p,V((0,0,0)))/len(p)
    return grid(name,[[mix(center,x,u) for x in p] for u in (.001,.45,.8,.98,1)],m,hint,True)
def viewport(pos,dist=4.2,focus=(0,1.4,.8)):
    v=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D').spaces.active
    rv=v.region_3d
    rv.view_location=focus
    rv.view_distance=dist
    rv.view_rotation=(-V(pos)).to_track_quat('-Z','Y')
    rv.view_perspective='ORTHO'
    v.overlay.show_overlays=False
    v.shading.type='MATERIAL'
    v.shading.studio_light='studio.exr'
    v.shading.studiolight_rotate_z=.45
    v.shading.studiolight_background_alpha=.18

s=bpy.data.scenes.new('BR | Brake survey')
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
c=bpy.data.collections.new('03 | Running gear')
s.collection.children.link(c)
iron=mat('Cast housing',(.19,.20,.205),.68,.43)
alloy=mat('Machined steel',(.59,.61,.62),.88,.25)
plate=mat('Warm zinc',(.42,.35,.21),.78,.35)
rub=mat('Boot rubber',(.022,.024,.028),.04,.62)
enamel=mat('Spring enamel',(.058,.077,.097),.66,.23,.38)
coat=mat('Black phosphate',(.053,.062,.069),.59,.42)
seal=mat('Bearing seal',(.26,.059,.029),.08,.55)
paint=mat('Spring inspection paint',(.76,.42,.08),.12,.42)
X=V((1,0,0))
Y=V((0,1,0))
Z=V((0,0,1))
def ring(name,p,a,r,h,b,m,n=36):
    e=min(h*.25,(r-b)*.32)
    return lathe(name,p,a,[(b,-h),(r-e,-h),(r,-h+e),(r,h-e),(r-e,h),(b+e,h),(b,h-e),(b,-h)],m,n)

def rod(n,p,q,r,m):
    d=q-p
    return lathe(n,p,d,[(.01,0),(r*.88,0),(r,2),(r,d.length-2),(r*.93,d.length),(.01,d.length)],m,24)
def bushing(n,p,a,r,w):
    ring(n+'.eye',p,a,r,w,r*.81,iron)
    ring(n+'.bond',p,a,r*.82,w+1,8,rub)
    sleeve=ring(n+'.sleeve',p,a,9,w+4,6,plate)
    sleeve['pivotMM']=list(p)
    sleeve['axis']=list(a)
def bolt(n,p,d,r):
    ring(n+'.seat',p+d*1.5,d,1.32*r,1.5,.6*r,alloy)
    disc(n+'.head',p+d*(r+3),d,r,r,plate,6)
def linkage(n,path,w,h,m):
    pts=smooth(path,5)
    rows=[]
    for i,p in enumerate(pts):
        along=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        u=along.cross(Y if abs(along.z)>.8 else Z).normalized()
        v=along.cross(u).normalized()
        taper=1-.2*sin(pi*i/(len(pts)-1))
        rows.append([p+(u*a*w+v*b*h)*taper for a,b in [(-.93,-.68),(-.76,-1),(.76,-1),(.93,-.68),(1,.65),(.75,1),(.55,.94),(0,.80),(-.55,.94),(-.75,1),(-1,.65)]])
    grid(n,rows,m,None,True)
    panel(n+'.start',rows[0],m,pts[0]-pts[1])
    panel(n+'.end',rows[-1],m,pts[-1]-pts[-2])
def wheelend(k,axle):
    a=X*k
    p=V((775*k,axle,350.9))
    state['part']='knuckle'
    ring('knuckle',p-35*a,a,69,26,48,iron)
    for j in [-1,1]:
        for l in [-1,1]:
            q=p-34*a+Y*j*46+Z*l*46
            ring('lug'+str(j)+str(l),q,a,20,24,7,iron)
            bolt('keeper'+str(j)+str(l),q-24*a,-a,10)
    state['part']='bearing'
    ring('carrier',p-7*a,a,48,31,40,alloy)
    ring('innerRace',p-7*a,a,29,36,21,alloy)
    for j in [-1,1]:
        ring('seal'+str(j),p+a*(j*28-7),a,42,3,28,seal)
        ring('lip'+str(j),p+a*(j*31-7),a,45,1,34,coat)
        for i in range(14):
            ang=tau*i/14
            q=p+a*(j*12-7)+35*(Y*cos(ang)+Z*sin(ang))
            ell('ball'+str(j)+'.'+str(i),q,(6,6,6),alloy,12,8)
    state['part']='hub'
    flange=lathe('flange',p,a,[(20,23),(35,23),(37,27),(65,29),(69,31),(69,40),(67,41),(29,41),(29,48),(28,50),(20,50),(20,23)],alloy,72)
    flange['wheelCenterMM']=list(p)
    flange['offsetMM']=48
    flange['faceOffsetMM']=41
    ring('pilot',p+a*53,a,28,5,20,iron)
    ring('machining',p+a*40.85,a,62,.15,60,iron)
    disc('nut',p+a*69,a,19,19,plate,6)
    disc('stub',p+a*72,a,12,5,iron,24)
    for j in range(5):
        t=tau*j/5+.41+pi/5
        q=p+a*48+50*(Y*k*cos(t)+Z*sin(t))
        stud=rod('stud'+str(j),q-13*a,q+42*a,6,plate)
        stud['faceMM']=list(q)
        ring('shoulder'+str(j),q-9*a,a,7,2,4,iron)
        for v in [12,18,24,30,36]:
            ring('thread'+str(j)+'.'+str(v),q+a*v,a,6.4,.6,5.7,alloy)
def damper(k,front):
    state['part']='damper'
    bot=V((642*k,21,381) if front else (519*k,2840,251))
    top=V((594*k,76,944) if front else (534.75*k,2881,670))
    a=(top-bot).normalized()
    u=a.cross(Y).normalized()
    v=a.cross(u)
    length=(top-bot).length
    lower=length*(.595 if front else .334)
    upper=length-44
    start=bot+a*lower
    end=bot+a*upper
    radius=78 if front else 62
    rod('damper.body',bot,bot+a*(lower+42),26 if front else 23,coat)
    ring('seal',bot+a*(lower+37),a,27,6,12,alloy)
    rod('piston',bot+a*lower,top,11,alloy)
    if not front:bushing('eye',bot,Y,25,23)
    for j in range(9):
        at=upper-31-j*13
        lathe('gaiter'+str(j),bot+a*at,a,[(24,-7),(32,-3),(32,1),(24,7)],rub,32)
    for j,pos in enumerate([start,end]):
        d=a if j==0 else -a
        lathe('seat'+str(j),pos,d,[(22,-24),(46,-11),(radius,-7),(radius+13,-8),(radius+14,5),(radius+10,6),(radius+7,-2),(radius,0),(39,-5),(22,-17)],coat)
        ring('isolator'+str(j),pos+d*2,a,radius+6,3,radius-9,rub)
    state['part']='mount'
    # Body seat planes in structure.py. Only the leading hole has a factory span.
    if front:
        seats=[(k*568,0,963),(k*638,144,963),(k*515,95,963)]
        lathe('cap',top,Z,[(22,-10),(63,-9),(90,-6),(95,0),(95,9),(64,8),(54,0),(22,0),(22,-10)],iron,64)
    else:
        seats=[(k*534.5,2828,701),(k*535,2934,701)]
        ring('cap',top,Z,70,7,21,iron)
    ring('rubber',top+Z*(7 if front else 14),Z,45 if front else 32,7,13,rub)
    bolt('pistonNut',top+a*(15 if front else 21),a,13)
    for j,point in enumerate(seats):
        q=V(point)
        n='mount'+str(j)
        stem=rod(n+'.stem',V((q.x,q.y,top.z-8)),q+Z*23,5,plate)
        stem['seatMM']=list(q)
        ring(n+'.collar',V((q.x,q.y,top.z-7)),Z,11,3,5,coat)
        ring(n+'.seat',q+Z*5,Z,12,1,5,alloy)
        disc(n+'.nut',q+Z*11,Z,9.5,10,plate,6)
    state['part']='spring'
    pts=[]
    for t in seq(216):
        phase=tau*(5.25 if front else 6.2)*t
        r=radius-8*abs(2*t-1)**7
        rise=t-.42*sin(tau*t)/tau
        pts.append(mix(start+12*a,end-12*a,rise)+r*(cos(phase)*u+sin(phase)*v))
    tube('coil',pts,7 if front else 6.5,enamel,12)
    tube('index',pts[116:119],7.25 if front else 6.75,paint,12)

# BR-2 through BR-5 and PB-2. All profiles use mm from the wheel centre.
from mathutils.geometry import delaunay_2d_cdt
cut=mat('Turned friction surface',(.39,.385,.36),.8,.36)
casting=mat('Caliper cast zinc',(.28,.267,.223),.59,.54)
hat=mat('Rotor iron',(.22,.207,.19),.76,.52)
lining=mat('Friction compound',(.081,.063,.049),.18,.83)
polish=mat('Burnished edge',(.61,.63,.65),.93,.23)
springSteel=mat('Tempered hardware',(.21,.255,.31),.75,.37)
def drilled(n,p,k,r,holes,thick,m):
    # Constrained triangulation of the pilot, jacking holes and five stud bores.
    pts=[];loops=[]
    for y,z,rad in [(0,0,r)]+holes:
        count=128 if rad>20 else 24
        loops.append(list(range(len(pts),len(pts)+count)))
        pts.extend([V((y+rad*cos(tau*i/count),z+rad*sin(tau*i/count))) for i in range(count)])
    vs,_,fs,_,_,orig=delaunay_2d_cdt(pts,[],loops,1,.0001)
    top=[tuple(f) for f,o in zip(fs,orig) if o==[0]]
    boundary=set()
    for f in top:
        for i,j in zip(f,f[1:]+f[:1]):
            if (j,i) in boundary:boundary.remove((j,i))
            else:boundary.add((i,j))
    v=[p+k*Y*u.x+Z*u.y for u in vs]
    b=len(v)
    return mesh(n,v+[q-X*k*thick for q in v],top+[tuple(i+b for i in reversed(f)) for f in top]+[(i,i+b,j+b,j) for i,j in sorted(boundary)],m,None,False)

def brakes(k,front,axle):
    a=X*k
    p=V((k*775,axle,350.9))
    R,T,H=(158,30,57) if front else (145,18,63.5)
    r=100 if front else 106
    back=48-H
    face=back+T
    mid=(face+back)*.5
    state['part']='rotor'
    bores=[(0,0,29)]
    for j in range(5):
        ang=tau*j/5+.41+pi/5
        bores.append((50*cos(ang),50*sin(ang),6.55))
    for j in (0,1):
        ang=.41+j*pi
        bores.append((59*cos(ang),59*sin(ang),4))
    if not front:
        bores.append((0,-78,7.5))
        disc('adjustPlug',p+49*a-78*Z,a,8,9,rub)
    ob=drilled('hat',p+48*a,k,r-6,bores,7,cut)
    ob['nominalMM']=[R*2,T,H]
    ob['sku']='26300AG02A' if front else '26700AJ010'
    drum=88 if front else 95
    lathe('bell',p,a,[(drum,41),(drum,back+2),(r,back+2),(r+2,face-.5),(r,face+1),(r-3,44),(r-6,47.8),(r-6,41),(drum,41)],hat,112)
    fin=8.5 if front else 5
    for i,x in enumerate([back,face-fin]):
        lathe('friction'+str(i),p,a,[(r,x),(R-1,x),(R,x+1),(R,x+fin-1),(R-1,x+fin),(r,x+fin),(r,x)],cut,144)
        for j in range(9):
            rad=r+2+(R-r-4)*(j+.15*sin(j*3.3))/9
            ring('turn'+str(i)+'.'+str(j),p+a*(x+fin+.08 if i else x-.08),a,rad,.065,rad-.38,alloy,128)
    # Web count and casting details are visual estimates.
    def sector(n,lo,hi,start,end,x1,x2,m,num=32):
        rows=[]
        for t in seq(num):
            ang=start+(end-start)*t
            d=Y*cos(ang)+Z*sin(ang)
            rows.append([p+a*x+d*y for x,y in [(x1,lo),(x2,lo),(x2,hi),(x1,hi)]])
        # Closed ends at the relief slots, vane tips and ends of the shoe webs.
        faces=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(num) for j in range(4)]
        faces.extend([(3,2,1,0),tuple(range(num*4,num*4+4))])
        return mesh(n,[pt for row in rows for pt in row],faces,m,None,False)
    for i in range(44):
        ang=tau*i/44
        sector('vane'+str(i),r+1,R-2,ang-.014,ang+.014,back+fin,face-fin,hat,2)
    state['part']='shield'
    phi=pi-.12 if front else .16
    sector('backplate',68,R+3,phi+.82,phi+tau-.82,back-5,back-3,coat,104)
    sector('fold',R+2,R+4,phi+.82,phi+tau-.82,back-5,back+3,coat,104)
    sector('pressing',R-19,R-14,phi+.92,phi+tau-.92,back-7,back-4,iron,104)
    if not front:
        state['part']='parking'
        ring('shoePlate',p+a*(back-5),a,99,2,64,coat,88)
        for j in (0,1):
            theta=pi*j
            arc=165.8/(94.5*2)
            sector('shoe'+str(j),89,91.7,theta-1.12,theta+1.12,-4,26,iron)
            sector('liner'+str(j),91.7,94.5,theta-arc,theta+arc,-4,26,lining)
            sector('web'+str(j),73,90,theta-1.26,theta+1.26,7,11,plate)
            q=p+Y*(81*(1-2*j))
            rod('post'+str(j),q-21*a,q+29*a,3,plate)
            ring('cup'+str(j),q+26*a,a,8,2,3,alloy)
            tube('hold'+str(j),[q+a*(11+14*t)+5*(Y*cos(t*tau*4)+Z*sin(t*tau*4)) for t in seq(60)],1.2,springSteel,8)
        for j,h in enumerate([74,-72]):
            cen=p+Z*h+a*16
            rod('bar'+str(j),cen-40*Y,cen+40*Y,5,plate)
            cen+=a*7
            tube('return'+str(j),[cen+Y*(t*94-47)+4.3*(Z*cos(t*tau*18)+a*sin(t*tau*18)) for t in seq(220)],1.4,springSteel,8)
        ring('adjuster',p-Z*74+Y*12+a*15,Y,9,3,4,alloy,18)
    state['part']='pads'
    d=Y*cos(phi)+Z*sin(phi)
    v=Z*cos(phi)-Y*sin(phi)
    def at(x,y,z):return p+a*x+d*y+v*z
    length,width,cr,bore=(130,53.5,130.5,42.8) if front else (95.5,34.8,127.5,40.4)
    arc=length/(cr*2)
    for j,(start,end,sg) in enumerate([(face+.28,face+11.28,1),(back-11.28,back-.28,-1)]):
        for h in [-1,1]:
            sector('pad'+str(j)+'.'+str(h),cr-width/2,cr+width/2,phi+h*.012,phi+h*arc,start,end,lining)
        x=end if j==0 else start
        sector('shim'+str(j),cr-width/2-1,cr+width/2+1,phi-arc-.03,phi+arc+.03,x,x+sg*4,coat)
        sector('clip'+str(j),cr-width/2+2,cr+width/2-2,phi-arc,phi+arc,x+sg*4,x+sg*5,alloy)
    state['part']='caliper'
    # Bridged floating housing with a central inspection window and cast fingers.
    for i,z in enumerate([-30,30] if front else [0]):
        q=at(back-16.4,cr-4,z)
        ring('piston'+str(i),q-8*a,a,bore/2,8,bore/2-3,polish)
        ring('boot'+str(i),q-5*a,a,bore/2+2,3,bore/2,rub)
        lathe('pot'+str(i),q,a,[(bore/2,-8),(bore/2+7,-8),(bore/2+9,-13),(bore/2+8,-35),(bore/2+3,-40),(1,-40),(1,-28),(bore/2,-28),(bore/2,-8)],casting,48)
    w=length*.5
    for j,h in enumerate([-1,1]):
        z=h*w*.47
        def path(coords):return [at(*q) for q in coords]
        linkage('finger'+str(j),path([(back-45,cr-7,z),(back-36,R-11,z),(back-19,R+12,z),(face+11,R+13,z),(face+24,R-4,z),(face+24,cr-6,z)]),10,17 if front else 13,casting)
        linkage('ear'+str(j),path([(back-29,cr-3,z),(back-24,cr-10,h*w),(back-21,cr-12,h*(w+10))]),12,12,casting)
        pin=at(back-20,cr-12,h*(w+10))
        rod('guide'+str(j),pin-26*a,pin+12*a,5,polish)
        for b in range(4):ring('rib'+str(j)+'.'+str(b),pin+a*(b*4-15),a,9,1.9,5,rub,20)
        bolt('slide'+str(j),pin-22*a,-a,8)
        linkage('carrier'+str(j),path([(back-21,86,h*(w+8)),(back-16,cr-6,h*(w+14)),(back-10,cr+23,h*(w+14)),(mid,cr+25,h*(w+14)),(face+12,cr+19,h*(w+14)),(face+14,cr-4,h*(w+13))]),7,7,iron)
        bolt('mountBolt'+str(j),at(back-21,86,h*(w+8)),-a,10)
    # Arched cast outer face and reinforcing lip.
    for j,(x0,x1,ri,ro) in enumerate([(face+18,face+30,cr-12,cr+16),(face+28,face+32,cr+12,cr+17)]):
        sector('bridge'+str(j),ri,ro,phi-arc*.8,phi+arc*.8,x0,x1,casting)
    for j in [-1,1]:
        ell('boss'+str(j),at(face+24,cr,j*.46*w),(10,19,15),casting)
    sector('bridgeBand',cr-8,cr+15,phi-arc*.48,phi+arc*.48,face+29,face+33,casting)
    linkage('spine',[at(back-27,cr+2,z) for z in [-w*.62,0,w*.62]],11,10,casting)
    nipple=at(back-47,cr+3,w*.52)
    rod('bleed',nipple,nipple+15*Z,4,plate)
    disc('capBleed',nipple+20*Z,Z,5,9,rub,16)

state={}
for front in [True,False]:
    layer='front' if front else 'rear'
    axle=0 if front else 2740
    for side,k in [('LH',1),('RH',-1)]:
        wheelend(k,axle)
        brakes(k,front,axle)
        damper(k,front)
        a=X*k
        hub=V((740*k,axle,350.9))
        state['part']='sensor'
        angle=.41+pi/5
        radial=V((0,k*cos(angle),sin(angle)))
        base=V((775*k,axle,350.9))
        pos=base+radial*223+a*54
        d=(a*.71-radial*.70).normalized()
        tang=a.cross(radial)
        rod('valve',pos,pos+45*d,5,rub)
        ring('valveGrommet',pos+13*d,d,9,6,4,rub)
        disc('valveCap',pos+51*d,d,5.6,12,coat,20)
        ell('tpms',pos+radial*22-a*11,(17,19,17),coat,24,12)
        ring('transmitterSeat',pos+radial*32,radial,8,4,3,plate)
        state['part']='knuckle'
        if front:
            # FS-2 projected inclination and caster about the estimated top centre.
            joint=V((k*(594+669*math.tan(math.radians(12+20/60))),76-669*math.tan(math.radians(5+5/60)),275))
            linkage('upright',[joint,hub,V((711*k,12,447)),V((651*k,25,453))],26,23,iron)
            for j in (0,1):
                p=V((668*k,24,413+62*j))
                ring('clevis'+str(j),p,Y,24,26,8,iron)
                bolt('strutBolt'+str(j),p-Y*26,-Y,12)
            linkage('steerArm',[hub,V((708*k,91,348)),V((705*k,155,339))],17,15,iron)
            tip=V((705*k,155,339))
            ring('tieHole',tip,Z,20,12,8,iron)['pivotMM']=list(tip)
            state['part']='tie'
            end=tip+Z*26
            inner=V((340*k,168,377))
            rod('rod',inner,end,8,alloy)
            rod('adjust',mix(inner,end,.65),mix(inner,end,.9),12,iron)
            ell('end',end,(19,19,16),iron)
            ring('tieBoot',tip+Z*16,Z,16,4,6,rub)
            bolt('tieStud',tip-12*Z,-Z,9)
            for j in range(10):
                ring('bellows'+str(j),mix(inner,end,j*.028),a,24-.66*j,4.1,11,rub)
            ring('collar',inner,a,24,5,11,plate)['pivotMM']=list(inner)
            state['part']='arm'
            f=V((465*k,-54,264))
            b=V((484*k,334,267))
            linkage('wishbone',[f,V((541*k,28,260)),V((634*k,34,251)),joint],39,17,coat)
            linkage('brace',[V((591*k,29,255)),V((508*k,108,253)),V((452*k,220,255)),b],30,16,coat)
            for j,(x,y) in enumerate([(497,125),(454,211),(630,32)]):
                ring('swage'+str(j),V((k*x,y,277)),Z,15,2,11,iron)
                disc('recess'+str(j),V((k*x,y,277)),Z,11,2,rub)
            bushing('forward',f,Y,31,31)
            bushing('trailing',b,Z,48,32)
            state['part']='joint'
            lathe('ball',joint,Z,[(1,-21),(23,-21),(27,-15),(25,4),(17,16),(11,22),(10,47)],alloy)['pivotMM']=list(joint)
            lathe('boot',joint,Z,[(24,1),(27,6),(21,10),(25,13),(15,21),(13,28)],rub)
            ring('band',joint+Z*5,Z,28,1.6,24,plate)
        else:
            upper=V((724*k,2731,461))
            lower=V((704*k,2785,242))
            linkage('upright',[upper,hub,lower],28,21,iron)
            state['part']='rearLinks'
            pivots=[(V((387*k,2740,512)),upper),(V((387*k,2510,307)),V((708*k,2662,304))),(V((387*k,2950,320)),lower),(V((469*k,2504,288)),V((696*k,2710,284)))]
            for j,(p,q) in enumerate(pivots):
                n='control'+str(j)
                mid=mix(p,q,.5)
                mid.z+=(37 if j==0 else -30 if j==2 else 4)
                path=[p,mid,q]
                if j==2:path=[p,V((519*k,2840,251)),V((575*k,2817,261)),q]
                if j==3:path=[p,V((565*k,2531,286)),V((625*k,2623,278)),q]
                linkage(n,path,32 if j in [2,3] else 21,18 if j!=1 else 13,coat if j!=0 else iron)
                d=Y if j<3 else X
                bushing(n+'.inner',p,d,31 if j==3 else 22,23)
                if j in (0,1):
                    axis=Z if j==1 else -Z
                    ell(n+'.ball',q,(21,21,16),iron)['pivotMM']=list(q)
                    ring(n+'.boot',q+14*axis,axis,17,7,6,rub)
                    bolt(n+'.stud',q+axis*21,axis,8)
                else:bushing(n+'.outer',q,d,21,18)
                bolt(n+'.bolt',p+d*27,d,11)
            for j in [-1,1]:
                ring('fork'+str(j),V((k*519,2840+j*27,251)),Y,20,4,7,iron)
            rod('lowerBolt',V((k*519,2805,251)),V((k*519,2875,251)),7,plate)
        state['part']='stabilizer'
        y=222 if front else 2999
        p=V((k*568,70,296) if front else (k*583,2817,369))
        q=V((k*574,56,258) if front else (k*575,2817,261))
        rod('dropLink',p,q,7,alloy)
        for j,v in enumerate([p,q]):
            ell('linkEye'+str(j),v,(14,15,16),coat,20,12)
            bolt('linkFix'+str(j),v+14*a,a,8)
        block=V((k*334,y,295 if front else 369))
        ring('swayBushing',block,X,23,23,12,rub)
        ring('clamp',block,X,26,17,23,alloy)
    side='pair'
    state['part']='stabilizer'
    path=[(568,70,296),(453,151,291),(408,208,295),(334,222,295),(208,224,295),(121,241,307),(0,241,307)] if front else [(583,2817,369),(521,2968,371),(465,3002,369),(334,2999,369),(186,2999,372),(99,3023,350),(0,3023,350)]
    tube('antiroll',smooth(path+[(-x,y,z) for x,y,z in reversed(path[:-1])],8),11.5 if front else 9,enamel,16)
viewport((3,-1.75,1),.67,(.775,0,.35))
print(s.name,len(c.objects))
bpy.ops.object.select_all(action='DESELECT')
for ob in c.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/suspension.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/brake-source.blend',copy=True,compress=True)
print(len(c.objects),sum('faceMM' in o for o in c.objects))
