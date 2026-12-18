"""Phase 02 structure study. Run in the visible Blender 4.5 session.
All surface and interface geometry is estimated in mm. Origin at ground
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
    key='structure.'+name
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
    ob['part']=part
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

s=bpy.data.scenes.new('BR | Structure')
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
c=bpy.data.collections.new('02 | Subframes')
s.collection.children.link(c)
c['basis']='US BR 36D / 5EAT. Concept geometry E. Registration pending measurement.'
steel=mat('E-coat graphite',(.075,.093,.108),.68,.36,.18)
lip=mat('Folded seams',(.115,.131,.145),.64,.33,.2)
iron=mat('Cast steel',(.15,.175,.185),.71,.46)
zinc=mat('Zinc plate',(.44,.48,.52),.82,.28)
brass=mat('Passivated sleeve',(.42,.323,.17),.79,.32)
rubber=mat('Bonded isolator',(.017,.021,.024),0,.68)
void=mat('Recess',(.004,.005,.007),0,.88)
Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))
def pressing(name,stations,m=steel,bead=True):
    path=smooth([p[:3] for p in stations],6)
    sizes=smooth([p[3:] for p in stations],6)
    rows=[]
    ridges=[[],[]]
    for i,(pt,sz) in enumerate(zip(path,sizes)):
        along=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
        lateral=Z.cross(along).normalized()
        w,h=sz*.5
        ring=[(-.68,-1),(.68,-1),(.78,-.95),(.87,-.77),(.95,-.13),(.96,-.1),(1.07,-.08),(1.07,.02),(.97,.04),(.94,.14),(.83,.77),(.76,.93),(.62,1),(.45,1.01),(0,1.035),(-.45,1.01),(-.62,1),(-.76,.93),(-.83,.77),(-.94,.14),(-.97,.04),(-1.07,.02),(-1.07,-.08),(-.96,-.1),(-.95,-.13),(-.87,-.77),(-.78,-.95)]
        rows.append([pt+w*a*lateral+h*b*Z for a,b in ring])
        for k in range(2):
            ridges[k].append(pt+(k-.5)*.93*w*lateral+Z*h)
    grid(name,rows,m,None,True)
    for j in (0,-1):
        panel(name+'.end'+str(j),rows[j],m,path[j]-path[1 if j==0 else -2])
    if bead:
        tube(name+".lower", [p-Z*(sz.y*.50) for p,sz in zip(path,sizes)][2:-2],6,lip,14)
        for k in range(2):tube(name+'.rib'+str(k),ridges[k][2:-2],4.5,lip,12)
def ring(name,p,a,r,h,b,m):
    e=min(h*.25,(r-b)*.32)
    return lathe(name,p,a,[(b,-h),(r-e,-h),(r,-h+e),(r,h-e),(r-e,h),(b+e,h),(b,h-e),(b,-h)],m,36)
def mark(o,p):
    o['anchorMM']=list(map(float,p))
def fastener(n,p,d=Z,r=11):
    p=V(p)
    ring(n+'.seat',p+2*d,d,1.55*r,2,r*.52,zinc)
    lathe(n+'.hex',p,d,[(r,3),(r,r+2),(.88*r,r+3),(.01,r+3)],zinc,6,False)
    disc(n+'.stamp',p+(r+3.2)*d,d,.53*r,.5,iron,18)
def tower(n,p,r,h):
    p=V(p)
    mark(ring(n+'.cup',p,Z,r,h,r*.82,steel),p)
    ring(n+'.bush',p,Z,r*.83,h+2,17,rubber)
    ring(n+'.sleeve',p,Z,18,h+8,8,brass)
    for j in (1,-1):
        ring(n+'.stop'+str(j),p+Z*j*(h-3),Z,r+3,3,r*.72,lip)
        ring(n+'.land'+str(j),p+Z*j*(h+2),Z,r*.63,2,20,rubber)
def seat(n,p):
    p=V(p)
    ring(n+'.collar',p,Z,31,11,9,iron)
    fastener(n,p+Z*11)
    mark(c.objects['structure.'+n+'.collar'],p)
def symmetric(n,half,m=steel):
    pressing(n,[(-p[0],*p[1:]) for p in reversed(half[1:])]+half,m)

layer='front'
part='cradle'
symmetric('bow',[(0,-583,299,77,78),(305,-581,300,83,76),(426,-563,305,103,78),(475,-507,318,120,85)])
symmetric('bridge',[(0,149,266,189,91),(134,146,275,174,93),(243,140,290,202,108),(345,126,303,242,115),(438,101,315,193,100)])
for side,k in [('LH',1),('RH',-1)]:
    part='cradle'
    pressing(side+'.rail',[(x*k,y,z,w,h) for x,y,z,w,h in [(462,-538,313,108,78),(504,-466,324,122,89),(501,-348,333,114,101),(449,-222,321,99,93),(425,-83,311,101,87),(436,95,313,139,110),(445,215,325,128,101),(468,351,349,115,82),(464,478,363,138,76)]])
    for i,(y,z,x) in enumerate([(-490,364,494),(-307,379,487),(290,381,457),(433,401,466)]):
        n=side+'.swage'+str(i)
        ring(n,(x*k,y,z),Z,20,3,13,lip)
        disc(n+'.shadow',(x*k,y,z+1),Z,13,5,void)
    tower(side+'.nose',(448*k,-522,322),46,43)
    tower(side+'.tail',(459*k,487,369),51,47)
    pressing(side+'.web',[(k*434,7,337,85,56),(k*365,50,328,106,63),(k*234,108,314,76,52)],lip,False)
    for j in (0,1):
        p=(k*(474+70*j),-319,302)
        ring(side+'.ear'+str(j),p,X,40,7,14,iron)
    pressing(side+'.gusset',[(k*463,-506,350,72,34),(k*504,-445,368,95,23),(k*503,-372,373,73,21)],lip,False)
    pressing(side+'.joint',[(k*485,-334,317,74,67),(k*534,-328,316,75,47)],steel,False)
    part='brace'
    pressing(side+'.stay',[(k*454,489,315,90,17),(k*551,487,318,65,17),(k*567,397,323,54,16),(k*566,328,327,67,15)],iron,False)
    for j,(y,z) in enumerate([(489,326),(338,335)]):fastener(side+'.stay'+str(j),(k*563,y,z))
    part='h6'
    x=k*338
    pressing(side+'.pad',[(x,31,360,119,26),(x,90,368,143,29),(x,153,361,126,26)],iron,False)
    for j in (-1,1):fastener(side+'.pad'+str(j),(x+48*j,58,378),Z,9)
    p=V((x,91,382))
    mark(lathe(side+'.cushion',p,Z,[(12,-2),(55,0),(57,11),(46,16),(43,35),(38,49),(35,63),(28,69),(8,69)],rubber),p)
    ring(side+'.bucket',p+Z*8,Z,56,9,42,lip)
    ring(side+'.cap',p+Z*69,Z,32,3,6,iron)
    disc(side+'.stud',p+Z*99,Z,7,30,zinc,20)
    fastener(side+'.nut',p+Z*72)
part='center'
pressing('pitch.foot',[(x,-580,346,w,24) for x,w in [(-112,64),(0,83),(112,64)]],iron,False)
for j in (-1,1):
    fastener('pitch.fix'+str(j),(j*89,-580,358))
    pressing('pitch.wall'+str(j),[(j*46,-608,388,14,95),(j*46,-576,396,14,113),(j*46,-545,387,14,86)],iron,False)
p=V((0,-574,425))
mark(ring('pitch.eye',p,X,44,39,36,lip),p)
ring('pitch.bond',p,X,36,40,14,rubber)
ring('pitch.sleeve',p,X,15,54,8,brass)
part='rack'
for j in (-1,1):
    y=168+j*48
    p=V((242,y,348))
    n='pinion.'+str(j)
    mark(ring(n+'.seat',p,Z,25,14,18,iron),p)
    ring(n+'.bush',p,Z,19,16,10,rubber)
    ring(n+'.inner',p,Z,11,18,7,brass)
    seat('clamp.'+str(j),(-257,168+j*43,343))
p=V((-257,168,377))
mark(ring('rack.saddle',p,X,35,25,27,iron),p)
ring('rack.liner',p,X,28,26,21,rubber)
layer='transmission'
part='cross'
symmetric('gear.support',[(0,928,282,132,54),(139,930,286,132,52),(203,946,299,126,62),(283,962,359,120,47),(356,963,366,114,37),(405,957,365,97,33)])
for side,k in [('LH',1),('RH',-1)]:
    seat(side+'.transmission',(k*361,960,384))
    ring(side+'.emboss',(k*134,930,313),Z,21,3,14,lip)
    disc(side+'.recess',(k*134,930,313),Z,14,2,void)
part='mount'
pressing('gear.foot',[(-83,928,317,83,14),(0,928,317,113,14),(83,928,317,83,14)],iron,False)
for j in (-1,1):
    p=V((j*44,928,325))
    mark(lathe('gear.core'+str(j),p,Z,[(1,0),(33,0),(35,6),(28,18),(32,35),(33,41),(1,41)],rubber),p)
    fastener('gear.bolt'+str(j),(j*63,928,254),-Z)
pressing('gear.cap',[(-100,928,400,76,17),(-64,928,388,94,20),(0,928,373,85,22),(64,928,388,94,20),(100,928,400,76,17)],lip,False)

layer='rear'
part='rear'
symmetric('rear.leading',[(0,2558,328,96,100),(198,2554,322,112,104),(302,2531,338,119,109),(434,2459,362,117,89)])
symmetric('rear.trailing',[(0,2955,401,119,138),(158,2954,408,128,139),(272,2959,411,113,126),(426,3029,418,114,94)])
for side,k in [('LH',1),('RH',-1)]:
    part='rear'
    n='rear.'+side
    pressing(n+'.arch',[(k*x,y,z,w,h) for x,y,z,w,h in [(428,2462,365,115,101),(332,2544,353,119,101),(309,2646,415,93,115),(303,2740,457,85,106),(316,2860,448,103,89),(343,2980,411,103,124),(424,3030,423,109,109)]])
    for j in (-1,1):
        p=V((k*83,2955,399))
        if j==1:
            ring(n+'.diff',p,Y,41,68,29,lip)
            ring(n+'.isolator',p,Y,30,70,12,rubber)
            ring(n+'.inner',p,Y,13,73,7,brass)
        pressing(n+'.clevis'+str(j),[(k*308,2740+j*48,452,18,99),(k*371,2740+j*48,487,18,136),(k*416,2740+j*48,508,18,89)],iron,False)
        ring(n+'.pivot'+str(j),(k*387,2740+j*48,512),Y,20,12,9,lip)
        disc(n+'.bore'+str(j),(k*387,2740+j*61,512),j*Y,9,25,void)
        ring(n+'.link'+str(j),(k*387,2510+j*40,307),Y,33,8,11,iron)
        pressing(n+'.toe'+str(j),[(k*296,2950+j*48,387,18,74),(k*344,2950+j*48,350,18,103),(k*387,2950+j*48,320,18,63)],steel,False)
    pressing(n+'.joint',[(k*331,2537,316,80,53),(k*389,2506,325,90,46)],lip,False)
    part='rearSeats'
    tower(n+'.forward',(k*436,2450,366),60,67)
    tower(n+'.aft',(k*436,3040,421),55,74)
    part='supports'
    pressing(n+'.support',[(k*433,2453,285,96,21),(k*462,2359,285,71,27),(k*542,2270,309,65,23),(k*581,2200,326,65,18)],iron)
    seat(n+'.tie',(k*573,2212,336))
    fastener(n+'.lower',(k*436,2450,275),-Z,15)
viewport((1,-.22,1.75),3.03,(0,1.21,.38))
print(s.name,c.name,len(c.objects))
bpy.ops.object.select_all(action='DESELECT')
for ob in c.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/frames.glb',use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/frames-source.blend',copy=True,compress=True)
print(len(c.objects),sum('anchorMM' in o for o in c.objects))
