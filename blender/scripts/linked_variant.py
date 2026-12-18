"""Visible Blender MCP. Build a non-destructive variant for the linked travel study.
Run after interface_fits.py. Only changed occurrences are exported here.
"""
import bpy,bmesh,math
from mathutils import Vector as V
from math import sin,cos,tau
R='D:/3D/jesses_subaru_outback_3d/'
S=bpy.data.scenes['BR | Brake survey']
stock={o['occurrence']:o for o in S.objects}
name='BR | Linkage study'
G=bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
bpy.context.window.scene=G
G.unit_settings.system='METRIC'
G.unit_settings.length_unit='MILLIMETERS'
for ob in list(G.objects):
    if ob.get('travelOverride'):bpy.data.objects.remove(ob,do_unlink=True)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
edited={}
def change(n,src=None):
    key=prefix+n
    if key not in edited:
        original=stock[prefix+(src or n)]
        ob=original.copy()
        ob.data=original.data.copy()
        ob['occurrence']=key
        ob.name='Pose '+key
        ob['travelOverride']=True
        edited[key]=ob
        G.collection.objects.link(ob)
    return edited[key]
def surface(ob,rings,cap=True):
    mat=ob.active_material
    m=bpy.data.meshes.new(ob.name)
    n=len(rings[0])
    faces=[]
    for i in range(len(rings)-int(cap)):
        for j in range(n):
            a=i*n
            b=(i+1)%len(rings)*n
            h=(j+1)%n
            faces.append((a+j,a+h,b+h,b+j))
    if cap:faces.extend([tuple(range(n-1,-1,-1)),tuple(range((len(rings)-1)*n,len(rings)*n))])
    m.from_pydata([p*.001 for ring in rings for p in ring],[],faces)
    m.materials.append(mat)
    for p in m.polygons:p.use_smooth=len(p.vertices)==4
    ob.data=m
def tube(ob,path,r,sub=1):
    points=[]
    seq=[path[0]]+path+[path[-1]]
    for a,b,c,d in zip(seq,seq[1:],seq[2:],seq[3:]):
        for i in range(sub):
            t=i/sub
            points.append(b+(c-b)*t*t*(3-2*t)+.5*t*(1-t)*((c-a)*(1-t)-(d-b)*t))
    points.append(path[-1])
    rings=[]
    for i,p in enumerate(points):
        axis=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        u=axis.orthogonal().normalized() if not i else (u-axis*u.dot(axis)).normalized()
        w=axis.cross(u)
        rings.append([p+r*(u*cos(tau*j/24)+w*sin(tau*j/24)) for j in range(24)])
    surface(ob,rings)
def ring(ob,p,d,ri,ro,lo,hi):
    u=d.orthogonal().normalized()
    w=d.cross(u)
    surface(ob,[[p+d*h+r*(u*cos(tau*j/40)+w*sin(tau*j/40)) for j in range(40)] for r,h in [(ri,lo),(ro-.6,lo),(ro,lo+min(.6,(hi-lo)*.24)),(ro,hi-min(.6,(hi-lo)*.24)),(ro-.6,hi),(ri,hi)]],False)
for front in (True,False):
    axle='front' if front else 'rear'
    prefix='running.'+axle+'.pair.'
    path=[(553,84,331.514),(502,108,333),(456,133,292),(435,163,224),(406,194,205),(354,226,206),(319,259,222),(290,291,251),(268,292,252),(247,292,252),(207,292,252),(0,292,252)] if front else [(632,2867,365.987),(612,2955,373),(555,3067,347),(470,3126,312),(355,3130,318),(314,3130,318),(277,3130,318),(220,3130,318),(140,3130,318),(70,3130,318),(0,3130,318)]
    tube(change('antiroll'),[V(v) for v in path+[(-x,y,z) for x,y,z in reversed(path[:-1])]],11.5 if front else 9,8)
    if front:
        rack=change('rack','antiroll')
        rack['part']='tie'
        tube(rack,[V((j*380,168,377)) for j in (-1,1)],8)
    for side,k in [('LH',1),('RH',-1)]:
        prefix='running.'+axle+'.'+side+'.'
        a=X*k
        p=V((568*k,82,331.514) if front else (632*k,2850,365.98678))
        q=V((574*k,77,269) if front else (609*k,2850,262))
        old=V((568*k,82,308) if front else (613*k,2850,372))
        tube(change('dropLink'),[p,q],6.5)
        for tag in ('linkEye0 linkFix0.seat linkFix0.head').split():
            for vertex in change(tag).data.vertices:
                v=vertex.co*1000
                vertex.co=(v+p-old)*.001
        # Provide the upper pan with space to swivel on the resilient bearing.
        height=944 if front else 670
        for tag in ('seat1').split():
            for vertex in change(tag).data.vertices:
                v=vertex.co*1000
                vertex.co=(v-Z*max(0,v.z-height+24)*(.41 if front else .095))*.001
        if front:
            ring(change('upperPad','rubber'),V((594*k,76,944)),Z,15.2,26,-15.95,-9.92)
            old=V((340*k,168,377));new=V((380*k,168,377));tip=V((711.76627*k,155,365))
            for tag in ('end tieBoot tieHole tieStud.head tieStud.seat steerArm.end').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(v+a*6.76627)*.001
            for tag in ('steerArm').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(v+a*6.76627*max(0,min(1,(v.y-80)/50)))*.001
            change('tieHole')['pivotMM']=list(tip-26*Z)
            d=(tip-new).normalized()
            turn=(tip-6.76627*a-old).rotation_difference(tip-new)
            for tag in ('collar '+' '.join('bellows'+str(j) for j in range(10))).split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(new+turn@(v-old))*.001
            change('collar')['pivotMM']=list(new)
            # Forged outer tie end clears the inner rim during combined lock and rebound.
            # Preserve both joint centers. The rod threads into the inboard end.
            tube(change('rod'),[new+2.45*d,tip-145.85*d],7.7)
            tube(change('adjust'),[tip-145*d,tip-116*d,tip-82*d-18*Y,tip-52*d-18*Y,tip-17*d-5*Y+3*Z],9.4,7)
            ring(change('collar'),new,a,9.35,10.85,-13.0,3.4)
            ring(change('bellows0'),new,d,13.2,22,-4.4,4.4)
            # Tilt relief across the rear bushing of the front arm.
            def ramp(v):
                return v+Z*min(8,max(0,(469-v.x*k-8)*.21)) + Z*1.25
            for tag in ('trailingSeat').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(ramp(v))*.001
            # Narrow the pressed outer shoulder where the rotor passes at lock.
            ball=V(stock[prefix+'ball']['pivotMM'])
            def shoulder(v):
                f=max(0,min(1,(k*v.x-665)/54))
                return v-Y*max(0,v.y-ball.y-22)*.96*f
            for tag in ('wishbone').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(shoulder(v))*.001
            for tag in ('brace.end').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(v+a*max(0,438-k*v.x)*.8)*.001
            # Keep the flexible folds outside the telescoping body.
            b=V((642*k,21,381))
            axis=(V((594*k,76,944))-b).normalized()
            ring(change('dustSeat'),V((594*k,76,944)),axis,11.2,31,-58.5,-57.55)
            def flare(v):
                r=v-b-axis*(v-b).dot(axis)
                return v+r.normalized()*6.2
            for tag in (' '.join('gaiter'+str(j) for j in range(9))).split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(flare(v)+(v-b-axis*(v-b).dot(axis))*.03)*.001
            for tag in ('lowerSocket').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(v+Z*max(0,297-v.z)*.29)*.001
        else:
            # Radial clearance above the lower bushing as the carrier rolls.
            def arch(v):
                if v.z>285:return v
                return v+Z*max(0,272-v.z)*.41
            for tag in ('upright').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(arch(v))*.001
            # RS-13, two coaxial inboard seats feeding the upper wishbone.
            pin=V((387*k,2740,512))
            # SAB-B9R1 dimensions are catalog references, not Subaru tolerances.
            for suffix,off in [('',-19),('.aft',19)]:
                center=pin+off*Y
                for item,ri,ro,width in [('eye',17,22,14),('bond',9,17,14.6),('sleeve',6,9,15.25)]:
                    n='control0.inner.'+item
                    ob=change(n+suffix,n)
                    ring(ob,center,Y,ri,ro,-width,width)
                    if item=='sleeve':ob['pivotMM']=list(center)
            for n,h in [('control0',-1),('control0.start',1)]:
                tube(change(n),[pin+19*h*Y+18.4*a,V((444*k,2740+h*19,502)),V((493*k,2740+h*44,487)),V((530*k,2740+h*26,475)),V((612*k,2735+h*9,466)),V((704*k,2731,461))],12,6)
            def relief(v):
                return v-Z*max(0,1-abs(v.x*k-474)/70)*28
            for tag in ('control1').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(relief(v))*.001
            def tail(v):
                w=max(0,min(1,(v.y-2499)/47,(2684-v.y)/64))
                return v-29*w*a-12*w*Z-a*max(0,v.x*k-689)*.94
            for tag in ('control3').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(tail(v))*.001
            def lower(v):
                return v-Z*max(0,1-abs(v.x*k-519)/60)*9
            for tag in ('control2').split():
                for vertex in change(tag).data.vertices:
                    v=vertex.co*1000
                    vertex.co=(lower(v))*.001
            for j in [-1,1]:
                for tag in ('forkFoot'+str(j)).split():
                    for vertex in change(tag).data.vertices:
                        v=vertex.co*1000
                        vertex.co=(v-Z*max(0,237-v.z)*.47)*.001
for ob in edited.values():
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0,ob.name
    bm.to_mesh(ob.data)
    ob.data.update()
    bm.free()
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for ob in edited.values():ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/motion.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/motion/source.blend',copy=True,compress=True)
bpy.context.window.scene=S
print('Linkage variant',len(edited))
