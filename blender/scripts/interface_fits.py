"""Run after finish_running.py in BR | Brake survey. All fitted details are estimates in mm.
Recesses are modeled on the receiving part. Never translate the wheel, steering axis or pivots.
"""
import bpy,bmesh,math
from math import pi,tau,cos,sin
from mathutils import Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
G=bpy.data.scenes['BR | Brake survey']
bpy.context.window.scene=G
objs={o['occurrence']:o for o in G.objects}
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def mesh(vs,faces):
    m=bpy.data.meshes.new('Interface')
    m.from_pydata([p*.001 for p in vs],[],faces)
    m.update()
    return m
def get(n):
    return objs[prefix+n]
def restore(o):
    key='Stock03 '+o['occurrence']
    if key not in bpy.data.meshes:
        blank=o.data.copy()
        blank.name=key
    if o not in changed:
        o.data=bpy.data.meshes[key].copy()
        changed.add(o)
    return o
def profile(p,d,pts,count=48,hexrad=0):
    d=d.normalized();u=d.orthogonal().normalized();v=d.cross(u)
    vs=[];fs=[]
    for row,(radius,z) in enumerate(pts):
        for i in range(count):
            angle=tau*i/count
            r=radius
            if hexrad and radius>hexrad:
                r*=cos(pi/6)/cos(angle%(pi/3)-pi/6)
            vs.append(p+z*d+r*(cos(angle)*u+sin(angle)*v))
            a=row*count;b=((row+1)%len(pts))*count
            j=(i+1)%count
            if radius==0 and pts[(row+1)%len(pts)][0]==0:continue
            face=tuple(dict.fromkeys((a+i if radius else a,a+j if radius else a,
                    b+j if pts[(row+1)%len(pts)][0] else b,b+i if pts[(row+1)%len(pts)][0] else b)))
            fs.append(face)
    return mesh(vs,fs)
def form(n,p,d,pts,count=48,hexrad=0):
    o=restore(get(n))
    data=profile(p,d,pts,count,hexrad)
    data.materials.append(o.active_material)
    for i,f in enumerate(data.polygons):
        j=i//count
        f.use_smooth=not hexrad and abs(pts[j][1]-pts[(j+1)%len(pts)][1])>.01
    o.data=data
def sleeve(n,p,d,outer,inner,lo,hi,hexrad=0):
    t=min((outer-inner)*.18,(hi-lo)*.14,.55)
    form(n,p,d,[(inner,lo),(outer-t,lo),(outer,lo+t),(outer,hi-t),(outer-t,hi),(inner,hi)],48,hexrad)
def tool(p,d,r,lo,hi):
    d=d.normalized();u=d.orthogonal().normalized();v=d.cross(u)
    count=36
    vs=[p+z*d+r*(cos(i*tau/count+.042)*u+sin(i*tau/count+.042)*v) for z in (lo,hi) for i in range(count)]
    faces=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    faces.extend([tuple(reversed(range(count))),tuple(range(count,count*2))])
    return mesh(vs,faces)
def bore(parts,p,d,r,lo,hi):
    m=tool(p,d,r,lo,hi)
    c=bpy.data.objects.new('Interface seat cutter',m)
    G.collection.objects.link(c)
    cutters.append(c)
    for n in parts.split():
        obj=restore(get(n))
        mod=obj.modifiers.new('Relief','BOOLEAN')
        mod.operation='DIFFERENCE'
        mod.solver='EXACT'
        mod.object=c
        machined.add(obj)
changed=set();cutters=[];machined=set()
for o in G.objects:
    if o.get('contactFit'):
        restore(o)
for front in (True,False):
    axle=0 if front else 2740
    for side,k in [('LH',1),('RH',-1)]:
        prefix='running.'+('front.' if front else 'rear.')+side+'.'
        a=X*k
        p=V((775*k,axle,350.9))
        # Double row bearing. The rotating lip lies just outside the seal face.
        sleeve('carrier',p,a,47.85,41.12,-38,20)
        for j in [-1,1]:
            sleeve('lip'+str(j),p+a*(j*29-9),a*j,44.7,34,.08,1.58)
        sleeve('nut',p,a,19,12.2,51,69,13)
        # Hollow strut guide with an oil seal seated on its end. Reduced threaded
        # end on the piston, with an annular seat and a round bore in the hex.
        bot=V((642*k,21,381) if front else (519*k,2840,251))
        top=V((594*k,76,944) if front else (534.75*k,2881,670))
        b=(top-bot).normalized()
        length=(top-bot).length
        lower=length*(.595 if front else .334)
        rad=26 if front else 20
        low=0 if front else 24.75
        form('damper.body',bot,b,[(0,low),(rad-2,low),(rad,low+2),(rad,lower+30.4),(rad-1,lower+30.9),(11.45,lower+30.9),(11.45,low+15),(0,low+15)])
        sleeve('seal',bot,b,rad+1,11.18,lower+31,lower+43)
        tip=length+(15 if front else 21)
        form('piston',bot,b,[(0,lower-45),(10.5,lower-45),(11,lower-44),(11,tip-.45),(7.2,tip+.25),(7.2,tip+15.4),(0,tip+15.4)])
        sleeve('pistonNut.seat',bot,b,17,7.68,tip+.22,tip+2.95)
        sleeve('pistonNut.head',bot,b,13,7.36,tip+3,tip+16,8)
        sleeve('dustSeat',bot,b,25,11.1,length-58.5,length-57.55)
        # Formed lower and upper spring pans. Upper neck finishes normal
        # to the horizontal mounting plate despite the inclined shock axis.
        sr=78 if front else 62
        for j in range(2):
            axis=b if not j else -b
            loc=bot+lower*b if not j else top-44*b
            throat=rad+.08 if not j else 17.3
            neck=-24 if not j else -34
            form('seat'+str(j),loc,axis,[(throat,neck),(throat+4,neck),(throat+4,-19),(46,-11),(sr,-7),(sr+13,-8),(sr+14,5),(sr+10,6),(sr+7,-2),(sr,0),(39,-5),(throat,-17)],64)
            if j:
                for pt in get('seat1').data.vertices[:128]:
                    pt.co.z=(top.z-(10.14 if front else 7.15))*.001
        for j in range(3 if front else 2):
            n='mount'+str(j)
            x,y,z=get(n+'.stem')['seatMM']
            q=V((x,y,z))
            sleeve(n+'.seat',q,Z,12,5.18,4.1,6.08)
            sleeve(n+'.nut',q,Z,9.5,5.23,6.1,18.1,5.8)
            sleeve(n+'.collar',V((x,y,top.z)),Z,11,5.16,-11.5,-8.8 if front else -7.12)
            bore('cap',q,Z,5.35,-52,3)
        # Recess the carrier for a real guide pin, boot and piston travel.
        rotorRadius,back,cr,w,boreR=(158,-9,130.5,65,21.4) if front else (145,-15.5,127.5,47.75,20.2)
        phi=pi-.12 if front else .16
        radial=Y*cos(phi)+Z*sin(phi);t=Z*cos(phi)-Y*sin(phi)
        def at(x,y,z):return p+a*x+radial*y+t*z
        for i,z in enumerate([-30,30] if front else [0]):
            q=at(back-16.4,cr-4,z)
            n=str(i)
            form('pot'+n,q,a,[(boreR+.18,-8),(boreR+7,-8),(boreR+9,-13),(boreR+8,-35),(boreR+3,-40),(1,-40),(1,-28),(boreR+.18,-28)])
            cast='spine finger0 finger1 ear0 ear1'
            if front:
                sleeve('spine.'+('start' if i==0 else 'end'),q,a,boreR+8.45,boreR+7.2,-34,-32)
                sleeve('ear'+str(i)+'.start',q,a,boreR+9.26,boreR+7.1,-11.45,-9.2)
            else:
                cast+=' ear0.start ear1.start'
                for key in ('spine','spine.start','spine.end'):
                    o=restore(get(key))
                    for vtx in o.data.vertices:vtx.co-=.028*a
            bore(cast,q,a,boreR+.32,-27.1,2)
            bore(cast,q,a,boreR+2.28,-8.2,2.1)
        for i,h in enumerate([-1,1]):
            n=str(i)
            pin=at(back-23,cr-12,h*(w+10))
            bore('ear'+n+' carrier'+n,pin,a,5.25,-39,19)
            bore('ear'+n+' carrier'+n,pin,a,9.21,-17.1,-.75)
            sleeve('slide'+n+'.seat',pin,a,10.56,5.16,-25,-22)
            sleeve('ear'+n+'.end',pin,a,9.62,5.32,-.68,.4)
            sleeve('slide'+n+'.head',pin,a,8,5.21,-33,-25,5.5)
            for j in range(4):
                sleeve('rib'+n+'.'+str(j),pin,a,9,5.12,4*j-16.9,4*j-13.1)
            q=at(back-21,86,h*(w+8))
            sleeve('carrier'+n+'.start',q,-a,10,5.4,-4,6.53)
            bore('carrier'+n,q,-a,5.36,-12,14)
            sleeve('brakeEar'+n,q,-a,13,5.6,6.65,16.6)
            for vtx in get('brakeEar'+n).data.vertices:
                dp=vtx.co*1000-q
                into=-dp.dot(radial)
                if into>0 and math.hypot(into,dp.dot(t))>11:
                    vtx.co+=.001*(into/13)**2*(-32*radial+(50-w-8)*h*t)
            for ext in ['.head','.seat']:
                ob=restore(get('mountBolt'+n+ext))
                for pt in ob.data.vertices:pt.co-=a*.0167
            if not front:bore('upright',q,-a,13.4,16.58,31)
            bore('carrier'+n,pin,a,9.95,-2,.63)
        # Bleeder projects from the inboard piston boss. Turn its cap
        # into an actual sleeve, with an external shoulder and closed tip.
        q=at(back-56.3,cr-3.4,-31.2 if front else 0)
        bleed=(-a+.4*Z).normalized()
        form('bleed',q,bleed,[(1.15,-5),(3.4,-5),(3.4,1),(5.3,1),(5.3,5),(3.3,6),(3.3,12),(4,13),(3.8,14),(1.15,14)])
        form('capBleed',q,bleed,[(4.08,7),(5.3,7),(5.3,15),(4.7,16),(0,16),(0,14.13),(4.08,14.13)])
        bore('pot0 '+('finger0 finger0.start' if front else 'spine'),q,bleed,3.68,-6.15,.93)
        bore('pot0 '+('finger0 finger0.start' if front else 'spine'),q,bleed,5.58,.83,19)
        # Clearance for the four hub keeper heads and the washer shoulder.
        for h in (-1,1):
            for l in (-1,1):
                q=p-62*a+Y*h*50+Z*l*50
                bore('upright '+('clevis0 clevis1' if front else 'trailingBoss'),q,-a,13.42,-.15,15)
        block=V((k*(247 if front else 314),292 if front else 3130,252 if front else 318))
        bore('clampFoot',block,X,23.1,-35,35)
        sleeve('clamp',block,X,26,23.18,-17,17)
        # Separate the stabilizer ball housing from the bent end of the bar.
        eye=V((k*568,82,308) if front else (k*613,2850,372))
        bar=objs['running.'+('front' if front else 'rear')+'.pair.antiroll']
        objs[prefix+'barTool']=bar
        bore('barTool',eye,Z,15.25,-19,18)
        q=V((k*574,77,269) if front else (k*609,2850,262))
        if front:bore('brace',q,X,16.45,-15,15)
        sleeve('linkTab',q,a,10.9,4.55,14.2,20.8)
        for pt in get('linkTab').data.vertices:
            v=pt.co*1000-q
            if v.y<0 and math.hypot(v.y,v.z)>8:
                pt.co+=.001*(v.y/10.9)**2*(V((0,-22,-9)) if front else V((0,-38,-21)))
        for ext in ['.seat','.head']:
            ob=restore(get('linkFix1'+ext))
            for pt in ob.data.vertices:pt.co+=.0069*a
        # Valve cap is open on the stem side.
        radial=Y*(k*cos(.41+pi/5))+Z*sin(.41+pi/5)
        d=(a*.71-radial*.70).normalized()
        q=p+radial*223+a*54
        bore('tpms',q+radial*28-7*a,radial,8.17,-4.14,12)
        form('valveCap',q,d,[(5.11,39),(5.6,39),(5.6,50),(5.2,51),(0,51),(0,45.3),(5.11,45.3)])
        if front:
            joint=V(get('ball')['pivotMM'])
            bore('wishbone',joint,Z,19.22,-39,13)
            sleeve('wishbone.end',joint,Z,23,19.25,-22,-12)
            # The tie rod boot wraps the lower shoulder of the ball housing.
            q=V((705*k,155,339))
            form('tieBoot',q,Z,[(11,12.1),(16,12.1),(17,13),(16,16),(16,17.8),(14,15.8)])
            # Preserve the bore through the steering arm. Put its end land
            # around the boss rather than inside the solid center.
            bore("steerArm",q,Z,8.24,-24,24)
            sleeve("steerArm.end",q,Z,21.1,19.45,-10.4,-7.6)
            for i,(x,y,z) in enumerate([(497,125,266),(454,211,274),(607,33,263)]):
                q=V((k*x,y,z))
                bore('brace'+(' wishbone brace.start' if i==2 else ''),q,Z,11.2,-18,25)
                sleeve('swage'+str(i),q,Z,15.2,11,-4,1.5)
                form('recess'+str(i),q,Z,[(0,-4),(10.68,-4),(10.68,-1),(10,-.7),(0,-.7)])
            # Threaded tie adjuster and boot clamp. Keep the measured axis.
            u=V((340*k,168,377))
            delta=V((705*k,155,365))-u
            bore('end',u,delta,8.17,delta.length-25,delta.length+.3)
            sleeve('adjust',u,delta,12,8.14,.65*delta.length,.90*delta.length)
            sleeve('collar',u,delta,22,8.15,-9.5,-4.62)
            sleeve('swayBushing',block,X,23,13.18,-18.5,18.5)
            bore('frontEar-1 frontEar1',V((465*k,-54,264)),Y,32.5,-33.36,33.36)
        else:
            sleeve('swayBushing',block,X,23,10.55,-17,17)
            for j in (0,1):
                q=p+Y*(81*(1-2*j))
                bore('web'+str(j)+' shoePlate',q,a,3.23,-28,13)
            sleeve('adjuster',p-Z*72+Y*12+a*16,Y,7.25,5.16,-3,3)
            for j in (0,1):
                o=restore(get('return'+str(j)))
                for vtx in o.data.vertices:
                    vtx.co+=.0058*a+(.00245 if not j else -.00445)*Z
                    vtx.co.y=2.74+(vtx.co.y-2.74)*.95
            # Individual rear ball sockets retain their recorded pivot origins.
            for j,c0 in enumerate([(k*724,2731,461),(k*696,2640,323)]):
                q=V(c0)
                axis=Z if j else -Z
                n='control'+str(j)
                far=33.55 if j else 33.2
                bore(n,q,axis,17.62,-46,46)
                sleeve(n+'.end',q,axis,23,17.4,-11,11)
                form(n+'.ball',q,axis,[(0,-15),(6,-15),(12,-10.5),(15.5,-6),(17,0),(15.5,6),(11,10.5),(5,14),(5,far+12),(0,far+12)])
                form(n+'.boot',q,axis,[(10.9,11),(17,11),(18,13),(12,16),(10,19.1),(5.24,19.1),(5.24,14.3)])
                sleeve(n+'.stud.seat',q,axis,10.45,5.16,far+.16,far+2.75)
                sleeve(n+'.stud.head',q,axis,8.7,5.18,far+2.9,far+11.1,6)
                if not j:
                    sleeve('upright.start',q,axis,15,5.75,20.98,22.16)
                    bore('upright',q,axis,5.64,12,65)
                    bore('upright',q,axis,19.25,5,20.7)
                    bore('upright',q,axis,11,far,67)
            q=V((704*k,2785,242))
            bore('control2',q,Y,17.38,-68,68)
            sleeve('control2.end',q,-Y,21.8,17.38,17.6,18.64)
            for h in [-1,1]:
                # The forged shoulder turns inward above the outside eye.
                tag='lowerFork'+str(h)
                sleeve(tag,q,Y*h,12.4,6.25,21.4,31.8)
                o=get(tag)
                for pt in o.data.vertices:
                    dv=pt.co*1000-q
                    if dv.z>0 and dv.length>0 and math.hypot(dv.z,dv.x)>10:
                        lift=27*(dv.z/12.4)**3
                        pt.co.z+=lift*.001
                        pt.co.y-=h*max(0,lift-15)*.00108
                bore(tag,q,Y,22.42,-21.35,21.35)
            sleeve('upright.end',q,Y,10.1,6.3,20.08,21.32)
            for j in (-1,1):
                sleeve('fork'+str(j),V((519*k,2840+j*29,251)),Y,20,7.15,-4,4)

bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
result={}
for o in machined:
    bm=bmesh.new()
    bm.from_object(o,graph)
    result[o]=bm
for o in machined:o.modifiers.clear()
for c in cutters:bpy.data.objects.remove(c,do_unlink=True)
faults=[]
for o in changed:
    bm=result.get(o)
    if bm is None:
        bm=bmesh.new()
        bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000009)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0000005)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4],ngon_method='BEAUTY')
    if not bm.faces or not all(e.is_manifold for e in bm.edges):
        faults.append(o['occurrence'])
    else:
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(o.data)
        o.data.update()
        o['contactFit']=True
    bm.free()
if faults:print('Review rejected',faults[:18])
else:
    bpy.ops.object.select_all(action='DESELECT')
    for ob in G.objects:ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=R+'dist/assets/suspension.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=R+'.work/brake-source.blend',copy=True,compress=True)
    print('Interface review',len(changed),len(machined),len(G.objects))
