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

s=bpy.data.scenes.new('BR | Running gear')
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
c=bpy.data.collections.new('03 | Suspension')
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
def ring(name,p,a,r,h,b,m):
    e=min(h*.25,(r-b)*.32)
    return lathe(name,p,a,[(b,-h),(r-e,-h),(r,-h+e),(r,h-e),(r-e,h),(b+e,h),(b,h-e),(b,-h)],m,36)

def rod(n,p,q,r,m):
    d=q-p
    return lathe(n,p,d,[(.01,0),(r*.88,0),(r,2),(r,d.length-2),(r*.93,d.length),(.01,d.length)],m,24)
def bushing(n,p,a,r,w):
    ring(n+'.eye',p,a,r,w,r*.81,iron)
    ring(n+'.bond',p,a,r*.82,w+1,8,rub)
    ring(n+'.sleeve',p,a,9,w+4,6,plate)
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
    flange=lathe('flange',p,a,[(20,23),(35,23),(37,31),(65,36),(69,38),(69,46),(67,48),(30,48),(30,58),(29,60),(20,60),(20,23)],alloy,72)
    flange['wheelCenterMM']=list(p)
    flange['offsetMM']=48
    ring('pilot',p+a*52,a,29,6,20,iron)
    ring('machining',p+a*48,a,62,.2,60,iron)
    disc('nut',p+a*69,a,19,19,plate,6)
    disc('stub',p+a*72,a,12,5,iron,24)
    for j in range(5):
        t=tau*j/5+.41+pi/5
        q=p+a*48+50*(Y*k*cos(t)+Z*sin(t))
        stud=rod('stud'+str(j),q-13*a,q+42*a,6,plate)
        stud['faceMM']=list(q)
        ring('shoulder'+str(j),q+2*a,a,7,2,4,iron)
        for v in [12,18,24,30,36]:
            ring('thread'+str(j)+'.'+str(v),q+a*v,a,6.4,.6,5.7,alloy)
def damper(k,front):
    state['part']='damper'
    bot=V((642*k,21,381) if front else (519*k,2794,251))
    top=V((594*k,76,926) if front else (534.75*k,2881,670))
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
        seats=[(k*568,0,945),(k*638,144,945),(k*515,95,945)]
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

state={}
for front in [True,False]:
    layer='front' if front else 'rear'
    axle=0 if front else 2740
    for side,k in [('LH',1),('RH',-1)]:
        wheelend(k,axle)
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
            joint=V((704*k,-8,245))
            linkage('upright',[joint,hub,V((711*k,12,447)),V((651*k,25,453))],26,23,iron)
            for j in (0,1):
                p=V((668*k,24,413+62*j))
                ring('clevis'+str(j),p,Y,24,26,8,iron)
                bolt('strutBolt'+str(j),p-Y*26,-Y,12)
            linkage('steerArm',[hub,V((690*k,91,348)),V((642*k,141,339))],17,15,iron)
            ring('tieHole',V((642*k,141,339)),Z,20,12,8,iron)
            state['part']='arm'
            f=V((454*k,-122,282))
            b=V((482*k,334,267))
            linkage('wishbone',[f,V((601*k,-91,252)),joint,V((606*k,149,259)),b],34,18,coat)
            linkage('brace',[V((549*k,-102,258)),V((554*k,51,251)),V((551*k,228,260))],23,14,coat)
            bushing('forward',f,Y,31,31)
            bushing('trailing',b,Z,48,32)
            state['part']='joint'
            lathe('ball',joint,Z,[(1,-21),(23,-21),(27,-15),(25,4),(17,16),(11,22),(10,47)],alloy)
            lathe('boot',joint,Z,[(24,1),(27,6),(21,10),(25,13),(15,21),(13,28)],rub)
            ring('band',joint+Z*5,Z,28,1.6,24,plate)
        else:
            upper=V((724*k,2731,461))
            lower=V((704*k,2785,242))
            linkage('upright',[upper,hub,lower],28,21,iron)
            state['part']='rearLinks'
            pivots=[(V((385*k,2740,506)),upper),(V((393*k,2580,330)),V((708*k,2662,304))),(V((370*k,2950,323)),lower),(V((622*k,2238,300)),V((696*k,2710,284)))]
            for j,(p,q) in enumerate(pivots):
                n='control'+str(j)
                mid=mix(p,q,.5)
                mid.z+=(37 if j==0 else -30 if j==2 else 4)
                path=[p,mid,q]
                if j==3:path=[p,V((595*k,2420,288)),V((605*k,2550,270)),V((639*k,2648,272)),q]
                linkage(n,path,32 if j in [2,3] else 21,18 if j!=1 else 13,coat if j!=0 else iron)
                d=Y if j<3 else X
                bushing(n+'.inner',p,d,31 if j==3 else 22,23)
                bushing(n+'.outer',q,d,21,18)
                bolt(n+'.bolt',p+d*27,d,11)
            linkage('fork',[V((524*k,2868,251)),V((519*k,2814,250)),V((520*k,2794,251))],17,16,iron)
        state['part']='stabilizer'
        y=222 if front else 2999
        p=V((k*568,70,296) if front else (k*583,2817,369))
        q=V((k*574,94,250) if front else (k*565,2837,263))
        rod('dropLink',p,q,7,alloy)
        for j,v in enumerate([p,q]):
            ell('linkEye'+str(j),v,(14,15,16),coat,20,12)
            bolt('linkFix'+str(j),v+14*a,a,8)
        block=V((k*334,y,295 if front else 369))
        ring('swayBushing',block,X,23,23,12,rub)
        ring('clamp',block,X,26,17,23,alloy)
    side='pair'
    state['part']='stabilizer'
    path=[(568,70,296),(514,182,301),(454,223,295),(334,222,295),(208,224,295),(121,241,307),(0,241,307)] if front else [(583,2817,369),(521,2968,371),(465,3002,369),(334,2999,369),(186,2999,372),(99,3023,350),(0,3023,350)]
    tube('antiroll',smooth(path+[(-x,y,z) for x,y,z in reversed(path[:-1])],8),11.5 if front else 9,enamel,16)
viewport((2,-3,1.5),1.95,(0,0,.55))
print(s.name,len(c.objects))
bpy.ops.object.select_all(action='DESELECT')
for ob in c.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/suspension.glb',use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/suspension-source.blend',copy=True,compress=True)
print(len(c.objects),sum('faceMM' in o for o in c.objects))
