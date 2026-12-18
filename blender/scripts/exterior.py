"""2010 US Outback BR, exterior surface study. All section coordinates in mm.
Run in Blender 4.5 via MCP. Build in a separate scene. The factory datums are
recorded in data/dimensions.json. All trim details and panel surfaces are E.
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
def begin():
    s=bpy.data.scenes.new('BR | Surface review')
    bpy.context.window.scene=s
    s.unit_settings.system='METRIC'
    s.unit_settings.length_unit='MILLIMETERS'
    s['study']='BR exterior v3'
    c=bpy.data.collections.new('BR | Exterior')
    s.collection.children.link(c)
    s.world=bpy.data.worlds.new('BR | Stage')
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.55,.59,.65,1)
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    return s,c
def mat(name,rgb,metal=0,rough=.35,coat=0):
    m=bpy.data.materials.new('BR / '+name)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    m.use_backface_culling=False
    bs=m.node_tree.nodes.get('Principled BSDF')
    for k,val in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.105)]:
        bs.inputs[k].default_value=val
    return m
def materials():
    paint=mat('Ice silver metallic',(.433,.445,.461),.66,.262,.82)
    glass=mat('Solar glass',(.021,.045,.05),.24,.128,.59)
    darkglass=mat('Privacy glass',(.009,.014,.017),.19,.145,.51)
    chrome=mat('Chrome',(.82,.83,.85),.975,.125,.17)
    steel=mat('Brushed steel',(.32,.35,.37),.85,.36)
    rim=mat('Clear coated alloy',(.59,.615,.64),.78,.265,.42)
    black=mat('Shadow',(.0009,.001,.0013),.16,.84)
    liner=mat('Fender liner',(.012,.014,.016),0,.73)
    absMat=mat('Grained cladding',(.012,.013,.015),.05,.505)
    rubber=mat('Tire',(.010,.011,.012),0,.652)
    wire=mat('Black lacquer',(.006,.008,.012),.24,.21,.65)
    red=mat('Ruby lens',(.38,.004,.006),.29,.19,.68)
    lens=mat('Refractor',(.53,.56,.59),.71,.24,.61)
    reflect=mat('Polished reflector',(.84,.85,.87),.9,.205,.8)
    white=mat('Frosted reflector',(.68,.71,.76),.42,.285,.7)
    amber=mat('Amber lens',(.86,.154,.007),.32,.21,.85)
    blue=mat('Badge enamel',(.006,.032,.116),.47,.16,1)
    guide=mat('Datums',(.98,.33,.035),.15,.38)
    return paint,glass,darkglass,chrome,steel,rim,black,liner,absMat,rubber,wire,red,lens,reflect,white,amber,blue,guide
def mesh(name,vs,fs,m,out=None,soft=True):
    key='ref.'+name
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
    ob['confidence']='A' if layer=='datum' else 'E'
    return ob
def grid(name,rows,m,out=None,loop=False,wrap=False,soft=True):
    n=len(rows[0])
    N=len(rows)
    fs=[]
    aperture = lampHole() if name in ('front.1','LH.skin','RH.skin') else []
    for j in range(N if wrap else N-1):
        a=j*n
        b=(j+1)%N*n
        for i in range(n if loop else n-1):
            k=(i+1)%n
            if aperture:
                v=(V(rows[j][i])+V(rows[j+1][k]))*.5
                if v.y< -300 and v.z>700 and v.z<975 and abs(v.x)>425:
                    if insideLamp(aperture,abs(v.x)+v.y,v.z):continue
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

# The y station increases rearward. The door skins, fenders and arches
# share the same transverse function, so trim follows the actual curvature.
def belt(x):
    xs,vs=zip(*[(-520,941),(-320,977),(0,1019),(380,1056),(630,1067),(1600,1087),(2400,1117),(2900,1144),(3250,1160),(3460,1143)])
    return hermite(xs,vs,x)
def width(x):
    xs,vs=zip(*[(-520,846),(-439,847),(-310,870),(0,887),(510,870),(1150,864),(1750,867),(2280,877),(2680,888),(3100,891),(3460,865)])
    return hermite(xs,vs,x)
def floor(x):
    xs,vs=zip(*[(-520,288),(0,307),(460,294),(1800,297),(2340,303),(2740,315),(3140,337),(3460,326)])
    return hermite(xs,vs,x)
def edgeZ(y):
    d=min(abs(y),abs(y-2740))
    return max(floor(y),350.9+sqrt(max(0,422**2-d*d))) if d<=422 else floor(y)
def sideX(y,z):
    t=belt(y)-z
    r=math.hypot(min(abs(y),abs(y-2740)),z-350.9)
    x=width(y)-.000147*(z-792)**2
    x+=12*bell((t-92)/67)-3*bell((t-27)/22)-13*bell(t/25)
    x+=6*bell((z-464)/62)-4*bell((z-535)/58)-5*bell((z-680)/148)
    x+=33*bell((r-450)/84)+4*bell((r-439)/21)-5*bell((r-521)/29)
    # Softly limit flare at the factory half-width.
    x-=40*clamp((z-808)/156)**2*bell((y+493)/310)
    # Keep curvature through the flare instead of clipping a flat patch.
    return .5*(x+910-sqrt((x-910)**2+162))
def skin(sign,y,z,offset=0):
    return (sign*(sideX(y,z)+offset),y,z)
def face(x,z,rear=False,off=0):
    y=3460 if rear else -520
    w=sideX(y,z)
    if rear:
        m=3860-51*bell((z-856)/218)-59*bell((z-1143)/140)-34*bell((z-353)/64)-65*exp(-((x/352)**6+((z-805)/128)**6))
    else:
        # Two distinct folds in the cover. The lateral one sweeps up
        # towards the wing. In plan the bumper changes direction at x=440.
        zfold=620+68*clamp((abs(x)-416)/423)
        z0=z- (zfold-620)*clamp((z-482)/110)
        m=hermite([270,343,415,458,473,481,610,619,627,660,701,810,873,917,941],
                  [-870,-872,-873,-882,-899,-909,-916,-915,-908,-875,-854,-825,-793,-742,-669],z0)
        if z>735:
            m=mix(m,hermite([730,813,871,907,932,941],[-841,-824,-800,-758,-699,-663],z),clamp((z-735)/103))
        w0=max(1,w-430)
        k=clamp((abs(x)-430)/w0)
        # Keep a narrow chamfer between frontal and swept planes.
        shoulder=1-(1-k)**.42*(1-.508*k)
        f=.045*(min(1,abs(x)/430))**2+.955*shoulder
        f+=.008*bell((abs(x)-431)/14)
        return (x,mix(m,-520,clamp(f))-off,z)
    return (x,y+(m-y)*max(0,1-(abs(x)/w)**3.8)**.41+(off if rear else -off),z)
def front(x,z,d=0):return face(x,z,False,d)
def back(x,z,d=0):return face(x,z,True,d)
def crown(y,u):
    a=abs(u)
    if y<550:
        return (22*(1-a*a)+23*bell((a-.74)/.148)+4*bell((a-.58)/.045))*(1-.28*clamp((y+170)/620))
    return 40*(1-a*a)
def hood(u,t,rear=False):
    end=3460 if rear else -520
    last=3450 if rear else 476
    z=belt(end)
    x=sideX(end,z)*u
    f=face(x,z,rear)
    y=mix(f[1],last,t)
    edge=clamp((abs(u)-.65)/.35)**2
    return (mix(mix(x,sideX(last,belt(last))*u,t),sideX(y,belt(y))*u,edge),y,
        mix(mix(z,belt(last),t) + (0 if rear else 15*sin(pi*t)),belt(y),edge) + (crown(y,u)-edge*crown(y,1))*(1-(1-t)**4)+(0 if rear else 19*t**5*(1-u*u)))
def shell():
    for sign,L in [(1,'LH'),(-1,'RH')]:
        normal=(sign,0,0)
        def S(y,z,d=0):return skin(sign,y,z,d)
        # Vertical columns go all the way to the opening edge. No overlapping arch cut-outs.
        ys=[-520,-502,-475,-446,-429,-422.2]
        for axle in (0,2740):
            if axle:ys.extend(mix(423,2317,k) for k in seq(92))
            ys.extend(axle-422*cos(pi*t) for t in seq(88))
        ys.extend([3162.2,3168,3180,3210,3270,3340,3400,3440,3460])
        for k,material in enumerate((absMat,paint)):
            rows=[]
            for y in ys:
                base=edgeZ(y)
                top=belt(y)
                cut=max(base+.03,456-104*bell((y+510)/220)-49*bell((y-3290)/232)+.009*y)
                a,b=(base,cut) if not k else (cut,top)
                rows.append([S(y,mix(a,b,t)) for t in seq(10 if not k else 54)])
            grid(L+('.skin' if k else '.cladding'),rows,material,normal)
        for y,label in [(0,'front'),(2740,'rear')]:
            rows=[]
            for t in seq(96):
                p=y-422*cos(pi*t)
                z=350.9+422*sin(pi*t)
                w=sideX(p,z)
                rows.append([(sign*x,p,z) for x in (w,w-7,570)])
            grid(L+'.'+label+'.well',rows,liner)
            panel(L+'.'+label+'.inner',[(sign*570,y-422*cos(pi*t),350.9+422*sin(pi*t)) for t in seq(56)],black,normal)
            strip=[]
            for t in seq(96):
                row=[]
                for r in [421.5,423,425,430,434]:
                    p=y-r*cos(pi*t)
                    z=350.9+r*sin(pi*t)
                    row.append(S(p,z,1.3+1.5*bell((r-425)/4)))
                strip.append(row)
            grid(L+'.'+label+'.hem',strip,paint,normal)
        grid(L+'.rocker',[[S(y,z,d) for z,d in [(303,-18),(309,4),(337,10),(352,8),(364,1),(370,-2)]] for y in [mix(437,2303,t) for t in seq(68)]],absMat,normal)
        grid(L+'.plaque',[[S(y,z,4) for z in [401,405,428,432]] for y in [601,852]],steel,normal)
        for j,points in enumerate([
            [(498,302),(509,493),(494,856),(506,1010),(570,1065)],
            [(1610,305),(1624,565),(1626,946),(1614,1087)],
            [(2261,311),(2275,467),(2343,593),(2490,735),(2567,817),(2600,934),(2560,1121)],
            [(-522,799),(-414,734),(-347,708),(-226,714)],
            [(2984,709),(3177,735),(3343,752),(3459,792)]
        ]):
            tube(L+'.gap'+str(j),[S(y,z,1) for y,z in smooth(points,12)],2.6,black)
        for j,y in enumerate([1428,2329]):
            z=936+32*j
            x=sideX(y,z)
            ell(L+'.handle.cup'+str(j),(sign*(x+2),y,z),(7,106,37),steel)
            ell(L+'.handle.shadow'+str(j),(sign*(x+6),y,z+2),(10,85,23),black)
            grid(L+'.handle'+str(j),[[S(y+dy,z+6+th*sin(tau*u/16),dist+th*.88*cos(tau*u/16)) for u in range(16)] for dy,dist,th in [(-95,6,3),(-90,10,14),(-67,14,16),(-51,20,15),(0,25,14),(41,22,14),(64,15,16),(83,10,16),(96,8,9),(98,5,1)]],paint,None,True)
            tube(L+'.handle.flash'+str(j),[S(y+t,z+16,30) for t in (-62,0,62)],2,chrome)
        if sign==-1:
            pts=[(2990,908),(2990,1023),(3015,1042),(3160,1042),(3182,1024),(3182,916),(3160,895),(3012,895)]
            tube('fuel.flap',[S(y,z,1) for y,z in smooth(pts,6,True)],2.1,black)
    for rear,end in [(False,-520),(True,3460)]:
        label='rear' if rear else 'front'
        bottom=floor(end)
        top=belt(end)
        for j,matl in enumerate([absMat,paint]):
            cut=474 if not rear else 443
            rows=[]
            for t in seq(20 if j==0 else 56):
                z=mix(*((bottom,cut) if not j else (cut,top)),t)
                row=[]
                for a in seq(112):
                    u=sin(pi*(a-.5))
                    x=sideX(end,z)*u
                    h=0 if rear else (18*bell((abs(x)-700)/120)-118*clamp((abs(x)-735)/104)**1.5)*clamp((z-287)/187)*clamp((708-z)/234)
                    X,Y,Z=face(sideX(end,z+h)*u,z+h,rear)
                    row.append((X,Y,Z))
                rows.append(row)
            grid(label+'.'+str(j),rows,matl,(0,1 if rear else -1,0))
        grid(label+'.deck',[[hood(sin(pi*(a-.5)),t,rear) for a in seq(112)] for t in seq(52)],paint,(0,0,1))
    # Roll the moulded bumper edges underneath the car to their lower returns.
    for rear,end in [(False,-520),(True,3460)]:
        rows=[]
        for u in seq(90):
            z=floor(end)+27*abs(2*u-1)**5
            x=sideX(end,z)*sin(pi*(u-.5))
            p=face(x,z,rear)
            rows.append([(x*k,mix(p[1],end,t),z+dz) for k,t,dz in [(1,0,0),(1.001,.027,-14),(.994,.071,-22),(.965,.225,-29),(.756,.95,-22)]])
        grid('return'+str(int(rear)),rows,absMat,(0,0,-1))
    for sign in (-1,1):
        # Continue the shut line directly out of the headlamp brow.
        edge=[lampPoint(sign,687,930,13)]
        edge.extend(hood(sign*(.866-.063*t),t) for t in seq(60))
        tube('hood.reveal'+str(sign),edge,2.1,black)
    # Leave the engine bay open for structure.ub.apron and its service cutout.
    # Keep the original IDs of the center and rear cosmetic closures.
    for i,(y0,y1) in enumerate([(425,2315),(3163,3540)],start=1):
        section=[(-752,381),(-733,314),(-634,283),(-496,251),(496,251),(634,283),(733,314),(752,381)]
        ends=[]
        for j,t in enumerate(seq(10)):
            z0=(70*t if i==2 else 0)+21*(2*t-1)**6
            ends.append([(x*(.929-.172*(2*t-1)**8),mix(y0,y1,t),z+z0+10) for x,z in section])
        grid('apron'+str(i),ends,liner,(0,0,-1))
        for j,row in enumerate([ends[0],ends[-1]]):
            grid('shield'+str(i)+str(j),[[(x,y,z),(x,y,456)] for x,y,z in row],black,(0,2*j-1,0))
    grid('floor',[[(-625,y,318),(625,y,318)] for y in (-760,3600)],liner,(0,0,-1))

def cabinH(y):
    return hermite([409,505,750,992,1150,1300,1580,2100,2680,2910,3130,3230,3370,3565],[1066,1131,1298,1458,1521,1542,1554,1562,1558,1545,1512,1440,1320,1101],y)
def sideglass(y,z):
    h=z-belt(y)
    return sideX(y,belt(y))-h*.286-.000117*h*h+6*bell((h-22)/28)
def cabpoint(u,y,d=0):
    z=cabinH(y)
    a=abs(u)
    x=u*sideglass(y,z)
    return (x,y,z+(1-a*a)*35+10*(1-a**8)+d)
def greenhouse():
    # Curved glazing follows the crown of the roof.
    def topPanel(key,a,b,m):
        grid(key,[[cabpoint(u,y) for u in [2*t-1 for t in seq(56)]] for y in [mix(a,b,t) for t in seq(36)]],m,(0,0,1))
    topPanel('windshield',430,1130,glass)
    grid('cowl',[[cabpoint(u,y,d) for y,d in [(435,-41),(444,-15),(460,-12),(497,-22),(511,-55)]] for u in [2*t-1 for t in seq(56)]],liner,(0,0,1))
    topPanel('roof',1130,3120,paint)
    topPanel('hatch.glass',3120,3570,darkglass)
    for j,x in enumerate([-.69,-.46,-.23,0,.23,.46,.69]):
        grid('roof.stamping'+str(j),[[cabpoint(x+dx,y,h*min(1,t*14,(1-t)*14)) for dx,h in [(-.045,-1),(-.034,1),(-.026,4),(0,5),(.026,4),(.034,1),(.045,-1)]] for t in seq(42) for y in [mix(1740,2990,t)]],paint,(0,0,1))
    for j in range(12):
        y=3172+j*27
        tube('demister'+str(j),[cabpoint(u,y,-2) for u in [1.81*t-.905 for t in seq(28)]],.76,steel,5)
    for label,y in [('windshield.lower',462),('windshield.top',1129),('hatch.top',3122),('hatch.lower',3510)]:
        tube(label,[cabpoint(2*t-1,y) for t in seq(64)],9,wire)
    for j,y in enumerate((486,501)):
        tube('wiper'+str(j),[cabpoint(-.86+j*.89+t*.72,y+16*sin(pi*t),5) for t in seq(18)],6,absMat)
    tube('rear.wiper',[cabpoint(-.57+t*.66,3470-16*sin(pi*t),14) for t in seq(22)],10,absMat)
    ell('hatch.pivot',cabpoint(.08,3471,15),(31,16,16),absMat)
    for sig,L in [(1,'LH'),(-1,'RH')]:
        hint=(sig,0,0)
        def S(y,z,offset=0):
            return (sig*(sideglass(y,z)+offset),y,z)
        # Glass cut line reconstructed from side, front and rear views.
        def glassTop(y):
            return hermite([530,660,874,1070,1250,1470,2040,2430,2730,2890,3010,3140,3210],[1089,1186,1330,1432,1479,1497,1502,1500,1495,1480,1435,1339,1259],y)
        def glassBottom(y):
            return hermite([530,1180,1760,2370,2740,3010,3160,3210],[1089,1100,1117,1143,1166,1194,1220,1259],y)
        # Leave actual openings for the solar glass. The trim covers the returns.
        for j,(lo,hi) in enumerate(((430,530),(3210,3568))):
            grid(L+'.pillar.body'+str(j),[[S(y,mix(belt(y)-4,max(belt(y)+1,cabinH(y)),v)) for v in seq(18)] for y in [mix(lo,hi,t) for t in seq(32)]],paint,hint)
        for j in (0,1):
            rows=[]
            for y in [mix(530,3210,t) for t in seq(128)]:
                a,b=(belt(y)-4,glassBottom(y)+2) if not j else (glassTop(y)-1,cabinH(y))
                rows.append([S(y,mix(a,b,t)) for t in seq(8)])
            grid(L+'.cant'+str(j),rows,paint,hint)
        ts=[mix(530,3210,i) for i in seq(128)]
        xp=[S(y,glassTop(y),5) for y in ts]+[S(y,glassBottom(y),5) for y in ts[-2::-1]]
        tube(L+'.weatherstrip',xp,12,wire)
        tube(L+'.brightwork',[(x+sig*9,y,z) for x,y,z in xp],5.8,chrome)
        for k,(a,b,da,db,mt) in enumerate([(530,1575,0,74,glass),(1575,2490,74,-156,darkglass),(2490,3210,-156,0,darkglass)]):
            grid(L+'.window'+str(k),[[S(y,mix(glassBottom(y),glassTop(y),t),6) for y in [mix(a+t*da,b+t*db,u) for u in seq(42)]] for t in seq(14)],mt,hint)
        for k,(y0,dy,width0) in enumerate([(1575,74,99),(2490,-156,72)]):
            grid(L+'.pillar'+str(k),[[S(y,mix(glassBottom(y),glassTop(y),t),10) for y in [y0+t*dy+(u-.5)*width0 for u in seq(6)]] for t in seq(24)],wire,hint)
            tube(L+'.divider'+str(k),[S(y,mix(glassBottom(y),glassTop(y),t),11) for t in seq(28) for y in [y0+dy*t]],3,black)
        tube(L+'.window.channel',[S(2555-t*125,mix(glassBottom(2555-t*125),glassTop(2555-t*125),t),9) for t in seq(18)],7,wire)
        tube(L+'.roof.seal',[cabpoint(sig*.985,y) for y in [mix(501,3467,t) for t in seq(120)]],5,absMat)
        tube(L+'.A',[cabpoint(sig*.996,y,1) for y in [mix(453,1160,t) for t in seq(42)]],12,paint)
        tube(L+'.D',[cabpoint(sig*.99,y) for y in [mix(3100,3550,t) for t in seq(32)]],23,paint)
        # Stowed integrated roof bars with two fairings and a bridge.
        for j,(start,end) in enumerate([(1140,1740),(2480,3060)]):
            rows=[]
            for t in seq(24):
                y=mix(start,end,t)
                h=hermite([0,.12,.29,.68,.88,1],[3,45,83,90,64,5],t)
                b=cabinH(y)+10
                rows.append([(sig*(591+dx),y,b+dz) for dx,dz in [(-54,-8),(52,-8),(48,h*.44),(29,h),(12,h+3),(-23,h+3),(-40,h)]])
            grid(L+'.tower'+str(j),rows,absMat,None,True)
        grid(L+'.roofrail', [[(sig*(589+x),y,1630+z+24*sin(pi*t)) for x,z in [(-47,-14),(47,-14),(50,-4),(43,10),(26,16),(-29,16),(-49,8)]] for t in seq(40) for y in [mix(1325,2860,t)]],absMat,None,True)
        # Mirror sail, arm, housing and glass.
        panel(L+'.sail',[S(y,z,16) for y,z in [(524,1080),(755,1080),(640,1161)]],wire,hint)
        tube(L+'.arm',[(sig*818,628,1106),(sig*887,650,1094),(sig*951,680,1114)],26,absMat,18)
        ell(L+'.mirror.base',(sig*961,655,1120),(126,70,45),absMat)
        grid(L+'.mirror.cap',[[(sig*(963+w*cos(tau*i/32)),659+d*sin(tau*i/32),z-10*cos(tau*i/32)) for i in range(32)] for z,w,d in [(1112,113,64),(1117,127,75),(1123,129,79),(1156,124,75),(1183,108,66),(1203,74,51),(1213,31,23),(1214,.2,.2)]],paint,None,True)
        ell(L+'.mirror.surround',(sig*970,696,1136),(118,38,67),wire)
        ell(L+'.mirror.glass',(sig*974,710,1138),(111,28,58),chrome)
        for ob in list(c.objects):
            if ob.name.startswith('ref.'+L+'.mirror') or ob.name=='ref.'+L+'.arm':ob['layer']='mirror'
    grid('spoiler', [[(u*694,y,1519+z-47*u*u) for y,z in [(3040,-18),(3090,16),(3210,15),(3254,2),(3258,-21),(3090,-26)]] for u in [2*t-1 for t in seq(48)]],paint,None,True)
    tube('third.stop',[(u*295,3260,1505-8*u*u) for u in [2*t-1 for t in seq(30)]],8,red)

def cabin():
    # Only silhouettes visible through the glass. No cabin survey implied.
    for m,alpha in [(glass,.55),(darkglass,.84)]:
        m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=alpha
        m.surface_render_method='BLENDED'
    for sig,L in [(1,'LH.'),(-1,'RH.')]:
        for j,y in enumerate([1455,2350]):
            x=sig*408
            pts=[(245,650,0),(254,855,52),(240,1047,96),(211,1136,127),(194,1160,135),(135,1171,135),(4,1171,135)]
            grid(L+'backrest'+str(j),[[(x+w*cos(u*tau/32),y+offset+95*sin(u*tau/32),h) for u in range(32)] for w,h,offset in pts],absMat,None,True)
            for i,dx in enumerate([-66,66]):
                tube(L+'post'+str(j)+str(i),[(x+dx,y+135,1160),(x+dx,y+148,1224)],6,chrome)
            grid(L+'rest'+str(j),[[(x+w*cos(u*tau/24),y+154+d*sin(u*tau/24),z-55*j) for u in range(24)] for w,d,z in [(1,1,1190),(128,69,1193),(147,81,1220),(141,78,1349),(116,64,1387),(1,1,1394)]],absMat,None,True)
        grid(L+'liner',[[skin(sig,y,z,-48) for z in (480,760,1008,belt(y)-7)] for y in [mix(489,3425,t) for t in seq(48)]],liner,(-sig,0,0))
        tube(L+'inner.A',[cabpoint(sig*.967,y,-16) for y in [mix(484,1130,t) for t in seq(28)]],23,liner)
    ell('dash',(0,768,937),(802,370,133),absMat)
    ell('binnacle',(410,807,1031),(255,173,110),liner)
    ell('rearview',(0,1086,1374),(134,37,45),wire)
    tube('rearview.mount',[(0,1069,1366),(0,1010,1487)],20,liner)
    tube('steering.silhouette',[(413+181*cos(t*tau),979-59*sin(t*tau),983+168*sin(t*tau)) for t in seq(60)],17,wire,12)
    ell('load.cover',(0,3003,988),(788,672,62),liner)
    grid('headliner',[[cabpoint(.952*(2*t-1),y,-21) for t in seq(30)] for y in [mix(1140,3090,t) for t in seq(24)]],liner,(0,0,-1))

# Unwrap the lamp and bumper mouldings through the corner of each wing.
def wrap(pt,rear,d):
    a,z=pt
    sign=1 if a>=0 else -1
    u=abs(a)
    end=3460 if rear else -520
    direction=1 if rear else -1
    w=sideX(end,z)
    if u<=700:return face(a,z,rear,d)
    # Sample the elliptical corner in near-arc length increments.
    if u<=996:
        t=(u-700)/296
        x=700+(w-700)*(1-(1-t)**2.5)
        p=face(sign*x,z,rear)
        return (p[0]+sign*t*d,p[1]+direction*(1-t)*d,z)
    y=end-direction*(u-996)
    return skin(sign,y,z,d)
def relief(name,border,mt,rear=False,d=6,bulge=0,edge=None,r=3):
    pts=smooth(border,5,True)[:-1]
    ctr=sum(pts,V((0,0)))/len(pts)
    grid(name,[[wrap(mix(ctr,p,t),rear,d+bulge*(1-t*t)) for p in pts] for t in [.002,.18,.32,.48,.61,.72,.82,.91,.97,1]],mt,(0,1 if rear else -1,0),True)
    if edge:
        tube(name+'.rim',[wrap(p,rear,d+1) for p in pts+[pts[0]]],r,edge)
def strip(name,pts,r,mt,rear=False,d=8):
    tube(name,[wrap(p,rear,d) for p in smooth(pts,8)],r,mt)
def band(name,upper,lower,mt,rear=False,d=8,depth=4):
    top=smooth(upper,8)
    bottom=smooth(lower,8)
    grid(name,[[wrap(mix(a,b,t),rear,d+h*depth) for t,h in [(0,0),(.1,.65),(.24,.95),(.6,1),(.92,.5),(1,0)]] for a,b in zip(top,bottom)],mt,(0,1 if rear else -1,0))
def emblem(rear,z,span,y):
    k='hatch' if rear else 'grille'
    direction=1 if rear else -1
    ell(k+'.oval',(0,y,z),(span,18,span*.498),chrome,64)
    ell(k+'.badge',(0,y+direction*5,z),(span*.926,17,span*.438),blue,64)
    for j,(x,h,r) in enumerate([(-.42,.095,.342),(-.23,-.202,.143),(.1,.014,.135),(.22,-.223,.132),(.51,.16,.18),(.58,-.105,.136)]):
        path=[]
        for a in range(8):
            rad=r*span*(.305 if a%2 else 1)
            X=x*span+cos(a*pi/4)*rad
            Z=h*span+sin(a*pi/4)*rad*.63
            path.append((X,y+direction*(6.5+17*sqrt(max(0,1-(X/(span*.926))**2-(Z/(span*.438))**2))),z+Z))
        panel(k+'.star'+str(j),path,reflect,(0,direction,0))
def optics(k,s,x,z,r,depth,fog=False):
    p=V(wrap((s*x,z),False,depth))
    if fog:p.y-=13
    axis=V((s*(.41 if fog else .42 if x>660 else .19),-1,.12)).normalized()
    lathe(k+'.bezel',p,axis,[(r*.94,-22),(r,0),(r*.95,6),(r*.8,7),(r*.78,1),(.01,0)],black,48)
    lathe(k+'.ring',p,axis,[(r*.98,3),(r*.94,9),(r*.84,11),(r*.77,6),(r*.74,2)],chrome,64)
    lathe(k+'.bowl',p,axis,[(r*.72,5),(r*.63,7),(r*.44,10),(.01,9)],steel,32,False)
    lathe(k+'.optic',p,axis,[(r*.605,8),(r*.58,14),(r*.47,18),(r*.3,21),(.01,23)],darkglass if x>660 else lens)
    lathe(k+'.pupil',p,axis,[(r*.42,19),(r*.34,22),(.01,24)],wire if x>660 else reflect)
    lathe(k+'.lip',p,axis,[(r*.63,10),(r*.62,14),(r*.58,15)],reflect)
def lampPoint(sign,u,h,depth=0):
    # Unwrapped lamp stations from the inboard corner to the wing.
    x,y,z=wrap((sign*u,h),False,0)
    a=clamp((u-440)/590)
    # Smoothly carry the reflector across the corner rather than inheriting
    # the bumper break and the bonnet's rolled leading edge.
    if u>488:
        xx=hermite([488,630,700,760,830,900,990,1070,1160],[488,630,700,760,810,838,855,868,883],u)
        yy=hermite([488,630,700,760,830,900,990,1070,1160],[-786,-688,-641,-601,-569,-540,-507,-456,-350],u)
        xx-=clamp((u-685)/195)*45*clamp((h-820)/130)**2
        yy+=(h-815)*.125+42*clamp((h-855)/79)**2*(1-clamp((u-670)/230))
        t=.85*sin(pi*clamp((u-478)/719))**.61
        x=mix(x,sign*xx,t)
        y=mix(y,yy,t)
    return V((x+sign*depth*sin(a*1.56),y-depth*cos(a*1.56),z))
def lampRim():
    border=[(426,698),(435,726),(470,792),(481,815),(575,856),
            (645,896),(692,930),(752,944),(892,948),(1025,955),(1157,969),
            (1158,951),(1101,862),(1031,802),(922,769),(813,747),
            (742,737),(710,746),(683,741),(570,724),(461,705)]
    outline=smooth(border,5,True)[:-1]
    return outline
def lampHole():
    # Cut the aperture in the bumper and wing by projecting along their
    # common outward diagonal. Leave an overlap under the perimeter gasket.
    path=[]
    for u,z in lampRim():
        x,y,h=lampPoint(1,u,z,10)
        path.append((mix(x+y,50,.067),mix(h,826,.12)))
    return path
def insideLamp(path,x,y):
    inside=False
    a,b=path[-1]
    for c0,d in path:
        if (b>y)!=(d>y) and x<(c0-a)*(y-b)/(d-b)+a:inside=not inside
        a,b=c0,d
    return inside
def lampAssembly(sign,L,clear,optic):
    # Upper aperture is the continuation of the bonnet cut line.
    outline=lampRim()
    hint=(sign*.57,-1,.15)
    def Q(u,z,d=0):return lampPoint(sign,u,z,d)
    def outlineLayer(key,mt,depth,dome,inset,pts,ctr):
        rows=[]
        for f in [.001,.12,.23,.34,.44,.54,.64,.71,.78,.83,.88,.92,.96,.99,1]:
            row=[]
            for point in pts:
                u,z=mix(ctr,point,f)
                d=depth+dome*(1-f*f)
                if inset:
                    d-=38*bell((u-682)/65)*bell((z-813)/58)
                    d-=33*bell((u-556)/49)*bell((z-780)/47)
                pt=Q(u,z,d)
                if inset:
                    # Carry recess depth along the optical axis. Fade it
                    # before the gasket, leaving the outer lens unchanged.
                    well=31*bell(((u-686)/85)**2)*bell(((z-808)/67)**2)
                    well+=39*bell(((u-547)/69)**2)*bell(((z-779)/58)**2)
                    pt.y+=well*clamp((1-f)*6)
                row.append(pt)
            rows.append(row)
        grid(L+key,rows,mt,hint,True)
    # Continuous transparent capsule over a silvered bucket with two wells.
    outlineLayer('lamp',lens,7,5,True,outline,V((732,834)))
    outlineLayer('lamp.cover',clear,15,32,False,outline,V((732,834)))
    grid(L+'lamp.gasket',[[Q(u,z,d) for d in (-5,2,10,14)] for u,z in outline],wire,hint,False,True)
    # Skirt below the seal closes the cut even under oblique inspection.
    grid(L+'lamp.return',[[Q(u,z,-35+33*clamp((z-888)/52)),Q(u,z,-3),Q(u,z,8)] for u,z in outline],liner,hint,False,True)
    tube(L+'lamp.reveal',[Q(u,z,12) for u,z in outline+[outline[0]]],4,black,10)
    tube(L+'lamp.rim',[Q(u,z,15) for u,z in outline+[outline[0]]],2.15,reflect)
    for k,ps,r,m,d in [
        ('top',[(483,797),(560,838),(634,879),(693,917),(775,932),(937,936),(1114,954)],5,white,14),
        ('bottom',[(450,712),(546,730),(695,750),(745,744),(878,768),(1006,801)],4,reflect,12),
        ('divider',[(598,742),(607,798),(639,866)],5,steel,16),
        ('divider.flash',[(589,740),(598,793),(630,862)],3,chrome,17)]:
        tube(L+'lamp.'+k,[Q(u,z,d) for u,z in smooth(ps,8)],r,m)
    # Faceted high beam cup, cylindrical projector and retaining rings.
    for j,(u,z,r) in enumerate([(684,805,57),(546,780,41)]):
        name=L+('low' if not j else 'high')
        p=Q(u,z,-6 if not j else 2)
        p.y+=27 if not j else 32
        axis=V((sign*(.36 if not j else .39),-1,.10)).normalized()
        lathe(name+'.bucket',p,axis,[(r*1.05,-19),(r*1.11,-9),(r*1.075,6),(r,10),(r*.97,8),(r*.84,-3),(.1,-9)],steel,72)
        lathe(name+'.ring',p,axis,[(r,6),(r*1.011,10),(r*.977,13),(r*.91,14),(r*.885,12),(r*.875,8)],reflect,72)
        rot=V((0,0,1)).rotation_difference(axis)
        rows=[]
        count=32 if j else 52
        for k in range(count):
            for b,offset in [(0,-.6),(.17,.4),(.85,1.1)]:
                a=tau*(k+b)/count
                rows.append([p+rot@V((r*t*cos(a),r*t*sin(a),h+offset)) for t,h in [(.31,2),(.45,3),(.72,6),(.86,12),(.92,13)]])
        grid(name+'.scallops',rows,chrome,axis,False,True,False)
        if not j:
            lathe(name+'.mask',p,axis,[(54,7),(51,15),(47,18),(44,17),(42,13),(.1,12)],wire,72)
            lathe(name+'.inner',p,axis,[(48,13),(47,18),(43,19),(42,16)],chrome,72)
            lathe(name+'.iris',p,axis,[(39,14),(37,17),(31,19),(.1,20)],blue,64)
            lathe(name+'.lens',p,axis,[(42,16),(41,20),(38,24),(33,28),(26,31),(18,33),(9,34),(.02,34.5)],optic,72)
        else:
            disc(name+'.socket',p+axis*8,axis,15,11,steel)
            lathe(name+'.bulb',p,axis,[(10,7),(11,13),(9,17),(6,20),(.1,21)],white)
            lathe(name+'.cap',p,axis,[(10,18),(10,21),(7,23),(.1,24)],chrome)
    # Flutes stamped into the triangular return above the two reflectors.
    for n in range(11):
        u=704+13*n
        tube(L+'prism.return'+str(n),[Q(u+t*9,916-15*((n-4)/10)**2+t*13,13) for t in seq(4)],1.14,reflect,6)
    grid(L+'lamp.upper.shelf',[[Q(u,v,d) for v,d in [(900-18*(t-.3)**2,7),(911,14),(921,11),(931,9)]] for t in seq(24) for u in [700+t*158]],reflect,hint)
    path=[(771,749),(803,798),(827,865),(853,937)]
    tube(L+'marker.split',[Q(u,z,11) for u,z in smooth(path,8)],3.7,chrome,10)
    # Upper turn signal and wraparound amber side reflector, independent optics.
    border=smooth([(833,813),(862,861),(918,868),(1031,877),(1093,891),
                   (1033,822),(965,801),(875,798)],4,True)[:-1]
    outlineLayer('indicator',amber,11,5,False,border,V((937,834)))
    tube(L+'marker.bezel',[Q(u,z,13) for u,z in border+[border[0]]],3,reflect)
    for i in range(21):
        u=862+8*i
        tube(L+'marker.prism'+str(i),[Q(u+14*t,811+max(0,i-10)*2.2+43*t,16) for t in seq(4)],1.45,amber,5)
    p=Q(934,897,8)
    axis=V((sign*.81,-1,.29)).normalized()
    lathe(L+'signal.cup',p,axis,[(34,-13),(34,1),(32,8),(29,9),(24,6),(11,4),(.1,1)],chrome,24,False)
    lathe(L+'signal.bulb',p,axis,[(15,3),(15,9),(12,12),(7,14),(.1,18)],amber,36)
    for j in range(7):
        u=481+j*14
        tube(L+'lamp.flute'+str(j),[Q(u+8*t,724+(u-481)*.14+13*t,10) for t in seq(4)],1.4,reflect,5)
def fascia():
    clear=mat('Polycarbonate lens',(.44,.507,.55),.26,.128,.76)
    optic=mat('Projector glass',(.079,.087,.099),.38,.14,.92)
    for m,alpha in [(clear,.29),(optic,.81)]:
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Alpha'].default_value=alpha
        bs.inputs['IOR'].default_value=1.585 if m==clear else 1.515
        m.surface_render_method='BLENDED'
        m.use_backface_culling=True
    grille=[(-392,810),(-353,852),(-265,861),(0,865),(265,861),(353,852),(392,810),(374,736),(347,662),(318,651),(0,647),(-318,651),(-347,662),(-374,736)]
    relief('grille.recess',grille,black,False,8,4,chrome,9)
    grid('grille.return',[[front(x,z,d) for d in (-8,4,11)] for x,z in smooth(grille,6,True)[:-1]],steel,None,False,True)
    strip('bonnet.parting',[(-392,816),(-379,833),(-350,857),(-250,866),(0,869),(250,866),(350,857),(379,833),(392,816)],3.4,black,False,18)
    for i,(w,z,h,sag) in enumerate([(391,841,56,7),(374,763,20,16),(357,709,18,12)]):
        rows=[]
        for u in [2*t-1 for t in seq(80)]:
            x=u*w
            tip=abs(u)**9
            a=z-sag*(1-u*u)-tip*(12 if i==0 else -6)
            b=a-h+(11 if i==0 else -3)*tip
            out=19 if i==0 else 13
            rows.append([front(x*(1-.042*f),mix(a,b,f),d) for f,d in [(0,3),(0,out),(.05,out+4),(.2,out+9),(.78,out+9),(.94,out+7),(1,out+4),(1,2)]])
        grid('blade'+str(i),rows,chrome if i==0 else rim,(0,-1,0))
        for side,row in enumerate((rows[0],rows[-1])):
            panel('blade.end'+str(i)+str(side),row,steel,(-1+side*2,0,0))
    ell('grille.pad',(0,-846,792),(92,29,39),wire,48,16)
    emblem(False,791,84,-866)
    relief('lower.intake',[(-421,461),(-331,470),(0,470),(331,470),(421,461),(389,355),(339,337),(-339,337),(-389,355)],black,False,4,1,absMat,5)
    for i,z in enumerate((379,402,425,448)):
        strip('intake.rib'+str(i),[(-394,z),(0,z),(394,z)],3,absMat)
    # Ribbed aluminium-coloured lower garnish.
    # Three recessed trapezoidal channels in a continuous rolled skid garnish.
    rows=[]
    for x in [mix(-364,364,t) for t in seq(180)]:
        g=sum(exp(-((x-k)/36)**6) for k in [-194,0,194])
        rows.append([front(x,z-g*dz,d-g*r) for z,d,r,dz in [(285,-5,0,0),(288,14,8,0),(295,29,22,0),(302,32,23,0),(341,33,22,2),(347,30,19,5),(355,21,7,3),(368,6,0,0),(374,0,0,0)]])
    grid('valance',rows,rim,(0,-1,0))
    for side,row in enumerate((rows[0],rows[-1])):
        panel('valance.end'+str(side),row,rim,(-1+2*side,0,0))
    for sign,L in [(1,'LH.'),(-1,'RH.')]:
        def P(ps):return [(sign*x,z) for x,z in ps]
        lampAssembly(sign,L,clear,optic)
        pod=P([(491,344),(520,432),(542,466),(688,494),(787,500),(834,466),(845,384),(801,366),(614,344)])
        relief(L+'fog.recess',pod,absMat,False,7,4,black,5)
        relief(L+'fog.insert',P([(536,360),(552,445),(661,472),(754,488),(793,472),(807,399),(755,379)]),rim,False,17,11,steel,4)
        optics(L+'fog',sign,709,431,50,25,True)
        strip(L+'bumper.cut',P([(465,327),(640,341),(807,365),(977,369)]),6,absMat)
        strip(L+'hood.seam',P([(394,816),(445,811),(487,814)]),2.4,black,False,14)
    relief('tow.cap',[(-455,512),(-451,566),(-401,566),(-403,514)],paint,False,2,0,steel,1)
    # Flat plate bracket spanning the bumper step, no registration marks.
    plate=[(-149,431),(-149,554),(-145,561),(-138,562),(138,562),(145,561),(149,554),(149,431),(145,424),(138,423),(-138,423),(-145,424)]
    plane=[(x,-924,z) for x,z in plate]
    panel('front.mount',plane,absMat,(0,-1,0))
    grid('front.mount.return',[[front(x,z,-2),(x,-923,z)] for x,z in plate],black,None,False,True)
    tube('front.mount.edge',plane+[plane[0]],3.5,wire)
    for j,x in enumerate([-108,108]):
        disc('fastener'+str(j),(x,-928,544),(0,-1,0),6,5,steel,6)
def tail():
    emblem(True,1041,84,3814)
    strip('liftgate.lower',[(-746,1119),(-739,920),(-699,673),(-643,588),(-475,576),(0,572),(475,576),(643,588),(699,673),(739,920),(746,1119)],3,black,True,4)
    band('liftgate.garnish',[(-532,958),(-313,956),(0,954),(313,956),(532,958)],[(-517,935),(-333,924),(0,924),(333,924),(517,935)],chrome,True,12)
    strip('tailgate.seal',[(-793,1139),(-470,1135),(0,1130),(470,1135),(793,1139)],4,wire,True,5)
    for j,x in enumerate((-108,108)):
        disc('plate.screw'+str(j),back(x,825,8),(0,1,0),6,5,steel,6)
    for sign,L in [(1,'LH.'),(-1,'RH.')]:
        def P(ps):return [(sign*x,z) for x,z in ps]
        relief(L+'tail',P([(495,938),(554,1057),(684,1096),(794,1127),(935,1134),(1068,1131),(1157,1117),(1191,1084),(1091,1012),(956,927),(815,879),(735,924)]),red,True,12,16,wire,4)
        relief(L+'reverse',P([(524,948),(558,1001),(657,1000),(662,949)]),white,True,29,6,chrome,2)
        relief(L+'rear.signal',P([(748,920),(833,930),(974,973),(1068,1000),(960,931),(818,884),(753,890)]),lens,True,23,3,chrome,3)
        strip(L+'lamp.split',P([(734,1109),(740,1023),(740,925)]),5,wire,True,36)
        for j in range(4):
            strip(L+'tail.flute'+str(j),P([(778,967+j*26),(902,982+j*29),(996,1018+j*24),(1090,1043+j*18)]),3,red,True,22)
        for j in range(6):
            x=559+j*17
            strip(L+'reverse.flute'+str(j),P([(x,955),(x+6,993)]),1.75,reflect,True,36)
        relief(L+'reflector',P([(780,505),(785,626),(790,673),(843,680),(858,671),(858,532),(850,497),(792,492)]),red,True,7,4,black,6)
        strip(L+'bumper.joint',P([(717,793),(869,793),(998,792)]),2.5,black,True,4)
        lathe(L+'exhaust',(sign*593,3711,371),(0,1,0),[(51,-184),(51,28),(50,31),(44,31),(43,24),(43,-120)],steel)
        disc(L+'exhaust.inner',(sign*593,3695,371),(0,1,0),44,10,black)
    # Blank, recessed US-format plate carrier and screw heads.
    relief('plate.holder',[(-163,723),(-160,875),(-126,881),(126,881),(160,875),(163,723),(122,713),(-122,713)],absMat,True,14,1,wire,4)
    for j,x in enumerate([-92,92]):
        disc('plate.fastener'+str(j),back(x,857,28),(0,1,0),7,7,chrome,8)
    lettering('subaru','SUBARU',426,848,31)
    lettering('awd','AWD',502,798,22)
    lettering('outback','OUTBACK',-657,847,28)
    lettering('engine','3.6R',-608,791,27)
    band('sill.pad',[(-555,557),(0,549),(555,557)],[(-547,522),(0,520),(547,522)],absMat,True,8)

def lettering(name,word,x,z,h):
    # Raised trim approximated with small chamfered strokes, no external fonts.
    strokes={
        'A':['072','35'],'B':['0678543','35210'],'C':['8763012'],
        'D':['0675210'],'K':['06','832'],'O':['678521036'],'S':['876345210'],
        'T':['678','71'],'U':['6301258'],'W':['60428'],'R':['0678543','42'],
        '3':['6785210','35'],'6':['8763012543'],'.':['14']}
    # Stroke grid uses keypad order from the lower left.
    for i,ch in enumerate(word):
        for j,line in enumerate(strokes[ch]):
            path=[]
            for digit in line:
                n=int(digit)
                X=x+((len(word)-i-1)*1.22+(2-n%3)*.46)*h
                Z=z+h*(n//3)*(.5 if ch!='.' else .12)
                path.append(back(X,Z,9))
            tube('trim.'+name+str(i)+'.'+str(j),path,h*.086,chrome,8)

def wheels():
    # A single shared mesh set for four corners. Local X is outboard.
    origin=V((775,0,350.9))
    a=(1,0,0)
    k='front.LH.'
    start=len(c.objects)
    def point(r,t,h):
        return origin+V((h,r*cos(t),r*sin(t)))
    def spin(key,profile,m,n=96):
        lathe(k+key,origin,a,profile,m,n)
    spin('tire',[(214,-96),(227,-101),(239,-108),(264,-112.5),(283,-112),(306,-108),(321,-104),(329,-101),(338,-97),(345,-89),(349,-78),(350.9,-59),(350.9,-56),(344,-54),(344,-47),(350.9,-46),(350.9,-22),(344,-21),(344,-15),(350.9,-14),(350.9,14),(344,15),(344,21),(350.9,22),(350.9,46),(344,47),(344,54),(350.9,56),(350.9,59),(349,78),(345,89),(338,97),(329,101),(321,104),(306,108),(283,112),(264,112.5),(239,108),(227,101),(214,96)],rubber)
    for j,(r,h) in enumerate([(229,103),(242,109),(296,110),(303,109),(319,105),(323,104)]):
        spin('sidewall'+str(j),[(r-1,h-1),(r,h+1),(r+1,h-1)],rubber)
    # Short radial ridges around the raised sidewall, interrupted at the label pads.
    ridges=[]
    faces=[]
    for j in range(244):
        t=j*tau/244
        if abs(sin(2*t))>.6:
            b=len(ridges)
            ridges.extend([point(r,t+d,h) for r,h in [(299,110.8),(316,106)] for d in (-.004,.004)])
            faces.append((b,b+1,b+3,b+2))
    mesh(k+'shoulder.ribs',ridges,faces,absMat,a,False)
    # Moulded grooves turn from the running surface down both shoulders.
    blocks=[]
    faces=[]
    for j in range(76):
        for sign in (-1,1):
            base=j*tau/76+.019*sign
            for path in [[(98,337,.014),(92,344,0),(78,349.6,-.004),(56,350.9,.015)],[(46,350.9,0),(22,350.9,.018)],[(14,350.9,.019),(0,350.9,.008)]]:
                b=len(blocks)
                for u,r,t in path:
                    for dx in (-.006,.006):
                        blocks.append(point(r,base+t*sign+dx,sign*u))
                for i in range(len(path)-1):
                    q=b+2*i
                    faces.append((q,q+1,q+3,q+2))
    mesh(k+'sipes',blocks,faces,black,None,False)
    spin('barrel',[(217,-103),(223,-102),(224,-97),(218,-85),(216,82),(223,93),(224,100),(221,105),(214,106),(209,101),(205,88),(201,72),(198,-82)],rim)
    spin('machined.lip',[(222,103),(222,105),(218,107),(214,105)],reflect)
    spin('rotor',[(10,26),(154,26),(155,30),(155,43),(153,44),(95,44),(86,46),(74,56),(5,56)],steel)
    for j in range(5):
        spin('wear'+str(j),[(99+12*j,44.1),(100+12*j,44.2)],chrome)
    spin('disc.shadow',[(3,17),(195,17),(195,18),(2,18)],liner)
    disc(k+'hub',origin+V((93,0,0)),a,69,44,rim)
    disc(k+'cap',origin+V((96,0,0)),a,34,12,chrome)
    disc(k+'cap.face',origin+V((98,0,0)),a,29,4,rim)
    ell(k+'cap.oval',origin+V((98,0,0)),(4,24,12),steel,24,10)
    ell(k+'caliper',origin+V((39,132,23)),(29,49,83),absMat)
    for j in range(5):
        t=j*tau/5+.41
        rows=[]
        for r,w,h in [(49,31,92),(65,31,95),(78,29,99),(103,30,104),(136,36,109),(172,46,111),(193,53,110),(202,58,106),(210,67,104),(218,71,102)]:
            rows.append([point(r,t+atan2(w*x,r),h+d) for x,d in [(-1,-43),(-1,-24),(-.95,-10),(-.91,-6),(-.83,-3),(-.56,-1),(0,0),(.56,-1),(.83,-3),(.91,-6),(.95,-10),(1,-24),(1,-43)]])
        grid(k+'spoke'+str(j),rows,rim,a)
        center=point(50,t+pi/5,97)
        lathe(k+'seat'+str(j),center,a,[(16,-14),(15,0),(13,2),(12,1),(.1,0)],black,24)
        disc(k+'lug'+str(j),center+V((8,0,0)),a,10.8,16,chrome,6)
        disc(k+'pin'+str(j),center+V((8.5,0,0)),a,5,2,steel,20)
    parts=len(c.objects)-start
    for key,reverse,y in [('front.RH.',True,0),('rear.LH.',False,2740),('rear.RH.',True,2740)]:
        for ob in list(c.objects)[start:start+parts]:
            duplicate=ob.copy()
            duplicate['occurrence']=ob['occurrence'].replace(k,key)
            duplicate.name=duplicate['occurrence']
            duplicate.location.y=y*.001
            if reverse:duplicate.rotation_euler.z=pi
            c.objects.link(duplicate)
def datums():
    for y,L in [(0,'front'),(2740,'rear')]:
        tube(L+'.track',[(-775,y,0),(775,y,0)],10,guide)
    tube('wheelbase',[(0,0,0),(0,2740,0)],9,guide)

def calibrate():
    # Constrain the bumper skins including the badge relief, exclude the mirrors.
    bpy.context.view_layer.update()
    skins=[ob for ob in c.objects if ob['layer']=='shell']
    verts=[v for ob in skins for v in ob.data.vertices]
    left=max(abs(v.co.x) for v in verts)
    nose=min(v.co.y for v in verts)
    tail=max(v.co.y for v in verts)
    for v in verts:
        x,y,z=v.co
        if y<-.37:v.co.y=-.37+(y+.37)*.55/(-nose-.37)
        if y>3.12:v.co.y=3.12+(y-3.12)*.74/(tail-3.12)
        v.co.x=x*.910/left
    for ob in skins:
        key=ob['occurrence']
        if key.startswith(('ref.hatch.glass','ref.hatch.lower','ref.rear.wiper','ref.hatch.pivot','ref.demister')):
            for v in ob.data.vertices:
                x,y,z=v.co
                v.co.y+=.173*clamp((y-3.11)/.435)**2*(1-(x/.867)**2)
        # The upper rear corners taper inward towards the D-pillars.
        # Compress the rear shelf without changing the bumper extremum.
        for v in ob.data.vertices:
            x,y,z=v.co
            if y>3.46 and z>.76:
                v.co.y-=.088*clamp((z-.76)/.38)**2*clamp((y-3.46)/.305)
        ob.data.update()
    # Average split normals along the nose break line, preserving the
    # separate removable meshes and silhouette of the rolled lip.
    for end in ('front','rear'):
        noseMesh=next(ob.data for ob in skins if ob['occurrence']=='ref.'+end+'.1')
        hoodMesh=next(ob.data for ob in skins if ob['occurrence']=='ref.'+end+'.deck')
        a=[v.normal.copy() for v in noseMesh.vertices]
        b=[v.normal.copy() for v in hoodMesh.vertices]
        for i in range(113):
            n=(a[-113+i]+b[i]).normalized()
            a[-113+i]=n
            b[i]=n
        # End columns share the wing tangent. Avoid an artificial vertical
        # highlight where the front cap and side shell are separate objects.
        for j in range(len(a)//113):
            for idx,sign in [(113*j,-1),(113*j+112,1)]:
                _,y,z=noseMesh.vertices[idx].co
                sy=3460 if end=='rear' else -520
                h=1000*z
                dy=(sideX(sy+2,h)-sideX(sy-2,h))/4
                dh=(sideX(sy,h+2)-sideX(sy,h-2))/4
                a[idx]=V((sign,-dy,-dh)).normalized()
        noseMesh.normals_split_custom_set_from_vertices(a)
        hoodMesh.normals_split_custom_set_from_vertices(b)
    bpy.context.view_layer.update()
s,c=begin()
paint,glass,darkglass,chrome,steel,rim,black,liner,absMat,rubber,wire,red,lens,reflect,white,amber,blue,guide=materials()
layer='shell'
shell()
greenhouse()
cabin()
fascia()
tail()
layer='wheel'
wheels()
layer='datum'
datums()
calibrate()
viewport((3,-4,1),3.95)
# Continue with exterior_finish.py in the same scene.
