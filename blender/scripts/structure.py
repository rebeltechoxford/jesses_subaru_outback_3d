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

# Underbody stampings. Overall replacement envelopes guide the sheet scale.
# Local attachment coordinates and contour heights are estimates.
from mathutils.geometry import delaunay_2d_cdt
poly=mat('Grained graphite composite',(.047,.055,.062),.06,.55)
rim=mat('Injection edge',(.073,.081,.085),.08,.43)
alu=mat('Embossed aluminized steel',(.49,.46,.393),.74,.44)
sealer=mat('Underfloor sealer',(.185,.208,.218),.35,.54)
galv=mat('Boxed reinforcement',(.24,.275,.295),.62,.39)
def step(x):
    t=clamp(x)
    return t*t*(3-2*t)
def strip(x,half,fade):
    return step((half+fade-abs(x))/fade)
def both(ps):
    return ps+[(-x,y) for x,y in reversed(ps) if x>0]
def fillet(ps,r=9):
    out=[]
    for i,q in enumerate(ps):
        b=V(q)
        a=V(ps[i-1])-b
        d=V(ps[(i+1)%len(ps)])-b
        v=b+a.normalized()*min(a.length*.36,r)
        w=b+d.normalized()*min(d.length*.36,r)
        out.extend([v*(1-t)**2+2*b*t*(1-t)+w*t*t for t in seq(4)])
    return out
def zfn(x,y):
    if part=='apron':return apronZ(x,y)
    if part in ('footwell','heel','well'):return floorHeight(x,y)
    return shieldHeight(x,y)
def sheet(n,outline,m,bores=(),pitch=22,thick=3,r=10,hem=True):
    # Constrained triangular surface with drilled holes and a closed perimeter.
    path=fillet(outline,r)
    if sum(a.x*b.y-a.y*b.x for a,b in zip(path,path[1:]+path[:1]))<0:path.reverse()
    pts=[]
    for i,a in enumerate(path):
        b=path[(i+1)%len(path)]
        count=1+int((b-a).length/pitch)
        pts.extend([mix(a,b,j/count) for j in range(count)])
    rimpts=pts[:]
    faces=[list(range(len(pts)))]
    for x,y,rad in bores:
        faces.append(list(range(len(pts),len(pts)+20)))
        pts.extend([V((x+rad*cos(j*tau/20),y+rad*sin(j*tau/20))) for j in range(20)])
    for a in range(int(min(p.x for p in rimpts)),int(max(p.x for p in rimpts)),pitch):
        for b in range(int(min(p.y for p in rimpts)),int(max(p.y for p in rimpts)),pitch):
            u=a+.17+.5*pitch*(int(b/pitch)%2)
            v=b+.43
            if all((u-x)**2+(v-y)**2>(rad+2)**2 for x,y,rad in bores):
                pts.append(V((u,v)))
    pv,edges,tris,orig,oe,of=delaunay_2d_cdt(pts,[],faces,1,.015)
    fs=[f for f,source in zip(tris,of) if source==[0]]
    assert fs,n
    used=sorted({i for f in fs for i in f})
    ix={k:i for i,k in enumerate(used)}
    vs=[V((pv[i].x,pv[i].y,zfn(pv[i].x,pv[i].y))) for i in used]
    top=[tuple(ix[k] for k in f) for f in fs]
    boundary=set()
    for f in top:
        for a,b in zip(f,f[1:]+f[:1]):
            if (b,a) in boundary:boundary.remove((b,a))
            else:boundary.add((a,b))
    count=len(vs)
    result=top+[tuple(k+count for k in reversed(f)) for f in top]
    result.extend([(a,a+count,b+count,b) for a,b in sorted(boundary)])
    ob=mesh(n,vs+[v-thick*Z for v in vs],result,m)
    for face in list(ob.data.polygons)[len(top)*2:]:face.use_smooth=False
    if hem:
        tube(n+'.hem',[(p.x,p.y,zfn(p.x,p.y)-thick*.5) for p in rimpts+[rimpts[0]]],thick*.76,rim if m==poly else m,8)
    return ob
def mount(n,x,y,z,kind='bolt',rad=6):
    # Index the local panel aperture independently of the removable retainer.
    p=V((x,y,z-3))
    collar=ring(n+'.rim',p,Z,rad+6,1.8,rad,brass if kind=='stud' else rim if kind=='clip' else zinc)
    mark(collar,p)
    collar['mountType']=kind
    if kind=='recess':return
    if kind=='clip':
        disc(n+'.cap',p-Z*4,-Z,rad+5,4,rubber,28)
        disc(n+'.pin',p-Z*6,-Z,rad*.82,2,rim,24)
    elif kind!='stud':
        fastener(n,p-Z,-Z,rad+1.3)
    else:
        ring(n+'.boss',p+Z*5,Z,rad+10,6,rad,galv)

layer='front'
part='apron'
profile=both([(0,-842),(86,-841),(99,-895),(195,-891),(204,-862),(252,-862),(264,-886),(389,-879),(401,-851),(530,-843),(554,-864),(611,-864),(673,-827),(658,-538),(642,-335),(620,-330),(626,-234),(644,-229),(620,-136),(598,-143),(573,-110),(495,-119),(499,-246),(419,-253),(306,-489),(113,-496),(108,-628),(0,-631)])
# Wider left wing and the two return pockets at the front lip, from the underside photograph.
profile[21:24]=[(423,-111),(405,-135),(362,-302)]
bosses=[(x*k,y,7) for k in (-1,1) for x,y in [(552,-480),(139,-566)]]
clips=[(x*k,y,5.5) for k in (-1,1) for x,y in [(86,-741),(587,-262)]]
ports=[(x*k,y,5) for k in (-1,1) for x,y in [(651,-736),(471,-722),(472,-787),(280,-510),(472,-282)]]
def apronZ(x,y):
    a=abs(x)
    v=247-15*strip(y+580,50,39)+48*step((-y-697)/197)+10*step((y+461)/330)+10*step((a-463)/169)
    v+=12*strip(a-358,93,12)*strip(y+760,66,17)
    v+=21*strip(a-235,19,8)*strip(y+773,26,9)
    v+=5*strip(a-235,27,6)*strip(y+777,57,8)
    v+=(15-9*strip(a,12,10))*strip(a,122,15)*strip(y+755,47,12)
    v-=8*strip(y+649,10,17)
    for u,b,rad in bosses:
        v+=14*step((38-math.hypot(x-u,y-b))/19)
    return v
sheet('ub.apron',profile,poly,bosses+clips+ports,7,3,13)
for i,(x,y,r) in enumerate(bosses+clips):
    n='ub.apron.m'+str(i)
    mount(n,x,y,apronZ(x,y),'clip' if i>=4 else ('recess' if i%2 else 'bolt'),r)
    if i<4:
        ring(n+'.well',(x,y,apronZ(x,y)-1),Z,18,2,r+6,rim)
for side,k in [('LH',1),('RH',-1)]:
    n='ub.apron.'+side
    for i,(x,y) in enumerate([(610,-187),(654,-532),(664,-693)]):
        z=apronZ(x*k,y)
        pressing(n+'.ear'+str(i),[(k*x,y-24,z+15,6,41),(k*x,y,z+22,6,51),(k*x,y+24,z+17,6,42)],poly,False)
        disc(n+'.socket'+str(i),(k*(x+4),y,z+30),k*X,6,8,void,18)
    tube(n+'.crease',[(k*(640-18*t),-830+t*459,apronZ(k*(640-18*t),-830+t*459)-3) for t in seq(36)],3,rim)
    for x in [206,250,402]:
        path=[(k*x,y,apronZ(k*x,y)-3) for y in range(-840,-680,9)]
        tube(n+'.fin'+str(x),path,3,rim)


# Paired center under covers and the automatic-specific tunnel shield.
def shieldHeight(x,y):
    a=abs(x)
    if part=='underL' or part=='underR':
        z=276+33*step((y-1645)/290)+12*step((813-y)/232)
        z+=17*step((a-722)/99)-27*step((y-1580)/229)*step((a-667)/88)+29*step((334-a)/113)
        z-=13*strip(a-491,78,25)*strip(y-1210,457,58)
        for u in (393,622,710):
            z-=7*strip(a-u,8,13)*strip(y-1220,487,36)
        for b in (762,1057,1473,1735):
            z+=9*strip(y-b-.15*(a-490),10,13)*strip(a-505,153,36)
        return z
    if part=='heat':
        w=121+19*step((y-699)/240)
        z=531-126*step((a-w)/59)+16*step((y-354)/332)
        z-=17*strip(a,78,18)*strip(y-594,82,32)
        z+=17*strip(a,54,36)*strip(y-897,67,43)
        for b in [284,363,748,1019]:
            z+=9*strip(y-b,9,14)
        return z
    # Broad outer returns, narrow crown and transverse pressings over each muffler.
    u=a-483
    z=572-92*step((abs(u)-111)/104)-12*step((y-3480)/197)
    z+=12*strip(u+20,24,16)
    z-=22*step((y-3660)/55)
    for b in [3130,3285,3465,3610]:
        z+=11*strip(y-b-.17*u,16,18)
    z-=86*step((3318-y)/205)
    z-=72*step((363-a)/83)*strip(y-3379,165,95)
    return z
layer='floor'
center=[(411,458),(553,458),(557,552),(599,601),(732,620),(785,694),(802,876),(802,1530),(827,1580),(827,1805),(769,1935),(515,1979),(304,1964),(221,1870),(233,1498),(263,1352),(281,1071),(412,1042),(431,883),(326,853),(316,727),(380,648),(411,646)]
for side,k in [('LH',1),('RH',-1)]:
    part='underL' if k>0 else 'underR'
    n='ub.center.'+side
    sites=[(k*x,y,5) for x,y in [(481,493),(509,1063),(437,1640)]]
    pins=[(k*x,y,5) for x,y in [(441,599),(702,661),(777,846),(778,1095),(777,1386),(796,1663),(755,1896),(282,1843),(269,1520),(313,1135)]]
    sheet(n,[(k*x,y) for x,y in center],poly,sites+pins,14,3,27)
    for i,(x,y,rad) in enumerate(sites+pins):
        mount(n+'.fix'+str(i),x,y,zfn(x,y),'bolt' if i<3 else 'clip',rad)
    for j,x in enumerate([315,376,681,746]):
        path=[(x*k,y,zfn(x*k,y)-2) for y in range(1100 if x<400 else 731,1865,10)]
        tube(n+'.rib'+str(j),path,3.6,rim)
layer='transmission'
part='heat'
tunnel=both([(0,194),(87,194),(106,222),(168,222),(182,334),(165,491),(183,693),(225,834),(221,957),(186,982),(169,1083),(0,1083)])
sites=[(x*k,y,5.5) for k in (-1,1) for x,y in [(67,223),(199,916)]]
sheet('ub.tunnel',tunnel,alu,sites,10,2,20)
for i,(x,y,rad) in enumerate(sites):mount('ub.tunnel.fix'+str(i),x,y,zfn(x,y))
layer='rear'
tailshield=[(216,3192),(242,3108),(361,3119),(396,3117),(516,3117),(538,3111),(716,3139),(745,3204),(754,3461),(721,3604),(631,3690),(431,3740),(345,3708),(326,3628),(246,3593)]
for side,k in [('LH',1),('RH',-1)]:
    n='ub.muffler.'+side
    part='heatL' if k>0 else 'heatR'
    shield=[(x*k,y+(0 if k>0 else 15*step((x-420)/270))) for x,y in tailshield]
    sites=[(x*k,y,5) for x,y in [(396,3146),(581,3154),(397,3641),(576,3628)]]
    sheet(n,shield,alu,sites,11,2,23)
    for i,(x,y,rad) in enumerate(sites):mount(n+'.fix'+str(i),x,y,zfn(x,y),'screw',rad)


# The pan rises above the center tunnel, rear axle and longitudinal rails.
def floorHeight(x,y):
    a=abs(x)
    if part=='footwell':
        width=120+73*step((1230-y)/410)
        z=408+39*step((a-704)/124)+67*step((718-y)/194)
        z+=(181+39*step((1196-y)/357))*strip(a,width,83)
        for b in (319,488,672):
            z-=13*strip(a-b,20,19)*strip(y-1280,500,63)
        for b in (851,1318,1721):
            z+=13*strip(y-b,23,27)*strip(a-466,229,63)
        return z+36*step((y-1812)/135)
    if part=='heel':
        z=444+112*step((y-1947)/168)+119*step((y-2274)/322)
        z+=181*strip(a,120,83)*(1-step((y-1947)/541))
        z-=31*strip(a-358,127,87)*strip(y-2197,109,114)
        z+=47*step((a-505)/101)*step((y-2280)/147)
        for b in [148,285,471]:
            z+=13*strip(a-b,19,19)*strip(y-2495,281,79)
        return z-36*strip(y-2815,53,67)*strip(a,304,91)
    rr=math.hypot(x,(y-3379)*.97)
    z=675-242*step((360-rr)/97)
    z+=22*strip(rr,53,27)+11*strip(rr-199,12,15)
    z-=18*strip(a-578,56,22)*strip(y-3381,210,68)
    z+=17*strip(y-3725,20,17)
    return z
layer='floor'
part='footwell'
sheet('ub.frontPan',both([(0,529),(629,529),(752,617),(820,773),(820,1931),(676,1947),(0,1947)]),sealer,(),16,2,38)
part='heel'
sheet('ub.heelPan',both([(0,1947),(686,1947),(820,2007),(811,2181),(613,2404),(593,2958),(520,2990),(0,2990)]),sealer,(),16,2,28)
part='well'
sheet('ub.cargo',both([(0,2990),(559,2990),(611,3130),(764,3223),(765,3623),(716,3741),(590,3781),(0,3781)]),sealer,[(0,3379,9)],13,2,40)
mount('ub.spare',0,3379,zfn(0,3379),'stud',9)
for j in range(10):
    a=tau*j/10
    pts=[]
    for r in range(83,273,7):
        x=r*cos(a)
        y=3379+r*sin(a)/.97
        pts.append((x,y,zfn(x,y)+.6))
    tube('ub.spare.flute'+str(j),pts,4,sealer,10)

# Folded longitudinal sills, arched rails and three rear floor crosspieces.
for side,k in [('LH',1),('RH',-1)]:
    n='ub.'+side
    layer='floor'
    part='sill'
    pressing(n+'.sill',[(k*x,y,z,w,h) for x,y,z,w,h in [(635,424,431,91,105),(748,609,394,115,117),(792,823,382,123,121),(792,1866,396,125,128),(731,2185,436,124,122),(599,2390,517,103,96)]],galv)
    tube(n+'.pinch',smooth([(k*x,y,z) for x,y,z in [(698,570,345),(782,745,332),(808,1096,325),(807,1753,336),(753,2140,367)]],12),5,iron)
    for j in range(7):
        y=821+170*j
        disc(n+'.plug'+str(j),(k*794,y,449 if j<5 else 463),Z,12,4,rubber,24)
    part='aftRail'
    pressing(n+'.rearRail',[(k*x,y,z,w,h) for x,y,z,w,h in [(570,1898,394,123,69),(569,2184,413,134,95),(488,2420,507,134,115),(481,2573,583,126,122),(493,2766,609,124,128),(482,2970,575,127,112),(465,3094,572,122,113),(487,3297,636,91,67),(494,3728,639,101,82)]],galv)
    layer='front'
    part='noseRail'
    pressing(n+'.longeron',[(k*x,y,z,w,h) for x,y,z,w,h in [(465,-811,473,89,103),(476,-565,459,96,114),(491,-242,482,111,113),(494,141,542,112,148),(487,351,526,113,135),(460,505,478,135,109),(420,693,394,124,91),(354,887,383,108,65)]],galv)
    for j,y in enumerate([-712,-603,-391,-289]):
        disc(n+'.railPort'+str(j),(k*(522+4*j),y,468),k*X,15,6,void,24)
layer='floor'
part='ribs'
symmetric('ub.kick',[(0,1932,574,90,72),(152,1932,561,86,71),(257,1932,435,92,65),(545,1932,420,98,73),(734,1932,439,78,75)],galv)
symmetric('ub.heelBrace',[(0,2573,622,116,80),(275,2573,610,129,84),(469,2573,590,139,109)],galv)
symmetric('ub.aftBrace',[(0,2981,631,87,81),(311,2981,622,92,78),(468,2981,577,97,87)],galv)
# Tie the body-side bracket bores to explicit subframe axes, without registering the rack.
def bracket(n,key,offset,w,h):
    ref=c.objects['structure.'+key]
    x,y,z=ref['anchorMM']
    z+=offset
    p=V((x,y,z))
    ob=ring(n+'.flange',p+Z*5,Z,w,5,12,galv)
    mark(ob,p)
    ob['mountType']='socket'
    ob['mate']=ref['occurrence']
    lathe(n+'.cone',p,Z,[(w-5,9),(w,13),(.81*w,h-6),(.74*w,h),(12,h),(12,9),(w-5,9)],galv)
    ring(n+'.insert',p+Z*8,Z,17,9,8,brass)
    for i in (-1,1):
        pressing(n+'.wing'+str(i),[(x,y+i*16,z+h-6,w*1.28,11),(x,y+i*(w-2),z+h*.65,w*1.57,13),(x,y+i*(w+33),z+h*.85,w*1.24,12)],galv,False)
for side,k in [('LH',1),('RH',-1)]:
    n='ub.'+side
    layer='front'
    part='frontSockets'
    bracket(n+'.front',side+'.nose.cup',51,52,46)
    bracket(n+'.back',side+'.tail.cup',55,55,37)
    layer='transmission'
    part='gearSocket'
    bracket(n+'.at',side+'.transmission.collar',26,38,35)
    pressing(n+'.atWing',[(k*354,846,407,100,34),(k*361,959,439,122,28),(k*392,1063,410,90,28)],galv,False)
    layer='rear'
    part='rearSockets'
    bracket(n+'.rf','rear.'+side+'.forward.cup',75,62,61)
    bracket(n+'.ra','rear.'+side+'.aft.cup',82,57,55)
    part='ears'
    # Sheet-metal returns below the rear towers and on the outboard clevises.
    for j in [-1,1]:
        pressing(n+'.skirt'+str(j),[(k*420,3040+j*40,368,14,64),(k*466,3040+j*40,353,14,91),(k*507,3040+j*40,346,14,65)],lip,False)
        ring(n+'.skirtEye'+str(j),(k*478,3040+j*40,337),Y,21,10,9,iron)
        pressing(n+'.truss'+str(j),[(k*299,2603+j*19,388,46,53),(k*346,2594+j*29,416,31,51),(k*388,2598+j*39,421,14,59)],lip,False)
    ring(n+'.joint',(k*373,2597,437),Z,24,10,13,iron)
    ring(n+'.tieSeat',(k*573,2212,364),Z,34,9,12,galv)


# 51675B/C wheel-apron suspension towers, separate from cradle receivers.
layer='front'
part='tieBar'
symmetric('ub.radiator',[(0,-777,354,86,80),(267,-777,352,91,77),(431,-770,368,101,96),(517,-767,405,105,122)],galv)
for side,k in [('LH',1),('RH',-1)]:
    n='ub.'+side
    part='tieBar'
    pressing(n+'.corner',[(k*491,-786,403,76,104),(k*488,-694,400,94,76),(k*476,-579,422,97,62)],galv,False)
    for i in (0,1):
        ring(n+'.rad'+str(i),(k*(164+195*i),-777,395),Z,19,5,11,rubber)
    part='tower'
    # Cross-section from the inner frame rail up to the strut flange.
    rows=[]
    for t in seq(24):
        z=479+372*t
        x=455+86*t+12*sin(pi*t)
        half=246-81*t
        rows.append([(k*(x+94*(2*u-1)**2+4*sin(6*pi*u)),44+(2*u-1)*half,z+19*sin(u*pi)) for u in seq(38)])
    grid(n+'.apronWall',rows,sealer,(k,0,0))
    for j in (-1,1):
        path=[row[0 if j<0 else -1] for row in rows]
        tube(n+'.wallReturn'+str(j),path,7,galv,12)
    for i,y in enumerate([-102,192]):
        pressing(n+'.web'+str(i),[(k*479,y,572,56,111),(k*528,y,663,63,160),(k*576,y,772,50,126)],galv,False)
    ctr=V((k*617,43,867))
    lathe(n+'.cupTop',ctr,Z,[(153,-46),(150,-20),(143,-9),(108,13),(96,16),(62,16),(58,12),(58,7),(97,9),(136,-17),(145,-47),(153,-46)],galv,64)
    ring(n+'.turret',ctr+14*Z,Z,69,5,53,lip)
    for i in range(3):
        a=tau*i/3+.24
        p=ctr+V((k*86*cos(a),86*sin(a),19))
        ob=ring(n+'.strutSeat'+str(i),p,Z,13,3,6,zinc)
        mark(ob,p)
        ob['mountType']='strut'
        disc(n+'.strutBore'+str(i),p+Z,Z,6,5,void,24)
    part='noseRail'
    pressing(n+'.toe',[(k*474,451,463,109,84),(k*603,501,449,118,81),(k*728,606,411,89,76)],galv)
    layer='floor'
    part='sill'
    # Side channels follow the forward and rear returns of each cover.
    pressing(n+'.floorBox',[(k*x,y,z,w,h) for x,y,z,w,h in [(448,575,368,77,62),(494,837,353,79,69),(494,1229,346,85,91),(459,1685,358,87,87),(504,1941,392,89,78)]],galv)
    pressing(n+'.inside',[(k*x,y,z,w,h) for x,y,z,w,h in [(336,1113,358,56,105),(272,1475,362,64,98),(290,1824,383,77,94),(347,1948,415,95,83)]],galv,False)
    layer='front'

viewport((1,-.2,-2),4,(0,1.41,.49))
bpy.ops.object.select_all(action='DESELECT')
for ob in c.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/frames.glb',use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/frames-source.blend',copy=True,compress=True)
print(len(c.objects),sum('anchorMM' in o for o in c.objects))
