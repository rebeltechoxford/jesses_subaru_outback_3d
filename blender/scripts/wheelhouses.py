"""Phase 03 wheel openings. Apply in visible Blender after exterior_finish and structure.
Uses the unmodified surface study and the measured floor as shared references, in mm.
On repeated passes the local backup mesh retains the original authored contour.
"""
import bpy, bmesh, math
from math import pi, sin, cos, exp, sqrt
from mathutils import Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
body=bpy.data.scenes['BR | Surface review']
structure=bpy.data.scenes['BR | Mount survey']
bpy.context.window.scene=body
B={m['occurrence'][4:]:m for m in body.objects}
F={m['occurrence']:m for m in structure.objects}
assert len(B)==641 and len(F)==906
def original(key):
    name='Wheelhouse original '+key
    if name not in bpy.data.meshes:
        base=B[key].data.copy()
        base.name=name
    return bpy.data.meshes[name]
def ease(t):
    v=min(1,max(0,t))
    return v*v*(3-2*v)
def bell(t):return exp(-t*t)
def patch(rows,rev=False):
    n=len(rows[0])
    a=len(verts)
    verts.extend([V(v) for row in rows for v in row])
    for j in range(len(rows)-1):
        for i in range(n-1):
            k=a+j*n+i
            q=(k,k+1,k+n+1,k+n)
            faces.append(q[::-1] if rev else q)
verts=[];faces=[]
def strut_return(k):
    # Rolled edge of the front tower opening, centered on the upper seat
    # section below the BS-85 #13 mounting plane. Interpolate cut edges once.
    edge={}
    def dist(v):return math.hypot(abs(v.x)-604,v.y-68)-111
    def intersect(i,j):
        key=tuple(sorted([i,j]))
        if key not in edge:
            a=verts[i];b=verts[j]
            t=dist(a)/(dist(a)-dist(b))
            v=a.lerp(b,t)
            edge[key]=len(verts)
            verts.append(v)
        return edge[key]
    clipped=[];flange=[]
    for face in faces:
        poly=[];rim=[]
        for i,j in zip(face,face[1:]+face[:1]):
            if dist(verts[i])>=0:poly.append(i)
            if (dist(verts[i])>=0)!=(dist(verts[j])>=0):
                cut=intersect(i,j)
                poly.append(cut);rim.append(cut)
        if len(poly)>2:clipped.append(poly)
        if len(rim)==2:flange.append(rim)
    faces[:]=clipped
    # Share the original loop so there is no crack between adjacent faces.
    # The mouth of the drawn neck meets the 145–153 mm cup rim.
    rings={}
    for v in {index for pair in flange for index in pair}:
        p=verts[v]
        radial=V((p.x-604*k,p.y-68,0)).normalized()
        rings[v]=[v]
        for radius,z,shift in [(108,p.z+4,0),(109,p.z+16,0),
                               (115,p.z+22,0),(133,886,.66),(149,898,1)]:
            rings[v].append(len(verts))
            verts.append(V((k*(604-10*shift),68+8*shift,z))+radius*radial)
    assert len(rings)==len(flange) and rings
    for i,j in flange:
        a,b=rings[i],rings[j]
        for t in range(len(a)-1):
            faces.append((a[t],b[t],b[t+1],a[t+1]))
def start():
    verts.clear();faces.clear()
def finish(key):
    obj=B[key]
    m=bpy.data.meshes.new('Phase 03 | '+key)
    used=sorted({i for row in faces for i in row})
    index={old:new for new,old in enumerate(used)}
    m.from_pydata([verts[i]*.001 for i in used],[],[tuple(index[i] for i in row) for row in faces])
    if key.endswith('.inner'):
        bm=bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        # One outside border, plus a single front strut aperture.
        assert len(bm.verts)-len(bm.edges)+len(bm.faces)==int('.rear.' in key)
        assert all(e.is_boundary or e.is_manifold for e in bm.edges)
        bm.to_mesh(m)
        bm.free()
    m.materials.append(obj.active_material)
    m.update()
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    obj.data=m
    obj['studyRevision']='BR wheel openings'
# BS-45/46. Reuse the actual three formed steel sheets, including tunnel,
# heel rise, spare wheel pan and drain, instead of an engine-to-hatch plane.
start()
for panel in ('frontPan','heelPan','cargo'):
    src=F['structure.ub.'+panel]
    idx=len(verts)
    verts.extend([v.co*1000 for v in src.data.vertices])
    faces.extend([tuple(idx+i for i in f.vertices) for f in src.data.polygons])
finish('floor')

for side,k in [('LH',1),('RH',-1)]:
    prefix=side+'.'
    # FS-9 measures vertical hub-to-lip distance. Preserve the horizontal
    # opening width and smooth the crown up into the existing fender.
    for name in ['skin','cladding','front.hem','rear.hem','gap2','gap3','gap4']:
        key=prefix+name
        m=original(key).copy()
        for v in m.vertices:
            x,y,z=v.co*1000
            rear=y>1370
            d=abs(y-(2740 if rear else 0))
            if d>=422:continue
            arc=sqrt(max(0,1-(d/422)**2))
            rise=(52 if rear else 47)*arc**2
            band=1-ease((z-350.9-422*arc-14)/147)
            v.co.z+=.001*rise*band
        m.update()
        B[key].data=m
    # The dark interior trim terminates above the rear tub. Keep the belt
    # line and the door trim on either side of the tub unchanged.
    key=prefix+'liner'
    m=original(key).copy()
    for v in m.vertices:
        x,y,z=v.co*1000
        crown=399*sqrt(max(0,1-((y-2740)/495)**2))
        v.co.z+=.001*crown*(1-ease((z-480)/538))
    m.update()
    B[key].data=m
    for axle,label in [(0,'front'),(2740,'rear')]:
        key=prefix+label+'.well'
        base=original(key)
        assert len(base.vertices)==291
        front=not axle
        height=469 if front else 474
        def shape(i,u):
            t=i/96
            theta=pi*t
            sn=sin(theta);cs=cos(theta)
            outer=base.vertices[3*i].co*1000
            # Thin rolled lip, stepped clip seats, raised crown and inboard cutback.
            width=(274-83*sn**3-40*bell((t-.56)/.12)+28*bell((t-.17)/.11) if front else
                   212+43*sn**2-61*bell((t-.51)/.13)+48*bell((t-.84)/.09))
            width+=9*cos(8*theta)-18*ease((t-.9)/.09)
            x=abs(outer.x)-width*u
            recess=8*bell((u-.13)/.027)+5*bell((u-.86)/.052)
            if front:
                recess+=12*bell((t-.17)/.048)*ease((u-.27)/.08)+9*bell((t-.76)/.065)*ease((u-.52)/.09)
            else:
                recess+=11*ease((.067-abs(t-.49))/.022)*ease((.33-abs(u-.54))/.07)
                recess+=8*bell((t-.825)/.023)*ease((u-.28)/.07)
            r=ease(u/.25)*(14+9*sn)+recess+9*u**3
            return V((k*x,outer.y-cs*r,outer.z+(height-422)*sn**2+sn*r))
        start()
        us=[0,.012,.03,.055,.085,.11,.13,.15,.185,.23,.31,.40,.49,.58,.67,.75,.8,.83,.86,.89,.93,.965,.99,1]
        patch([[shape(i,u) for u in us] for i in range(97)],k<0)
        # Edge return and molded crown fastener bosses.
        patch([[shape(i,1)+V((-k*dx,-cos(i*pi/96)*d,sin(i*pi/96)*d)) for dx,d in [(0,0),(5,1),(9,7),(10,14)]] for i in range(97)],k<0)
        for i in ([7,18,32,48,61,76,89] if front else [10,22,40,57,71,85]):
            ang=pi*i/96
            r=V((0,-cos(ang),sin(ang)))
            tan=V((0,sin(ang),cos(ang)))
            p=shape(i,.31)
            patch([[p+(tan*sin(j*pi/10)+V((k*cos(j*pi/10),0,0)))*radius-r*h
                   for j in range(21)] for radius,h in [(13,-2),(12,1),(9,2),(7,2),(6,4),(5,5),(.1,5)]],k<0)
        # Front bumper wing with curved stiffeners, rear splash return and small forward air flap.
        for i in [0,96]:
            end=1 if i==96 else -1
            length=(296 if front else 61) if not i else (34 if front else 118)
            rows=[]
            for j in range(25):
                t=j/24
                row=[]
                for h in range(33):
                    u=h/32
                    p=shape(i,u)
                    bend=1-ease(t/.33)
                    dx=(43+41*u)*ease(t)*(-1 if front and not i else 1)
                    y=p.y+end*(length*t**1.5+13*sin(pi*t))*(1-.16*u)
                    z=p.z-(70 if front else 56)*(1-bend)+14*t*t
                    z+=6*(1-bend)*sum(bell((u-q-.12*t*t)/.031) for q in (.15,.37,.61))
                    if not front and i:z+=24*ease((u-.55)/.16)*ease((t-.42)/.14)
                    row.append((p.x-k*dx,y,z))
                rows.append(row)
            patch(rows,k*end>0)
        finish(key)
        B[key]['archMM']=height
        B[key]['reference']='EI-02618'
        # BS-43, 99, 173 and 175. The backing is an arched stamping with a
        # suspension opening. The crown turns up at the damper pass-through.
        start()
        rows=[]
        for i in range(97):
            t=i/96
            sn=sin(pi*t);cs=cos(pi*t)
            p=shape(i,1)
            row=[]
            for j in range(25):
                u=j/24
                v=ease(u/.64)
                # Continuous wheel apron inboard of the coil. Keep a generous
                # radius around the shoulders, then turn down at the frame.
                xc=422+9*sn if front else 398+12*sn
                x=(1-v)*abs(p.x)+v*xc
                y=(1-v)*p.y+v*(axle-446*cs)
                z=(1-v)*p.z+v*(350.9+492*sn)
                x+=v*(5*bell((u-.82)/.035)+4*cos(t*12*pi))
                fold=ease((u-.59)/.41)
                y+=fold*cs*62
                z-=fold*sn*(372 if front else 381)
                if not front:z+=fold*102*ease((.12-abs(t-.5))/.065)
                x-=fold*18
                # Recesses and rolled edge above the open shaft and link path.
                x+=fold*9*sum(bell((t-q)/.02) for q in [.24,.39,.61,.76])
                x-=ease((u-.91)/.09)*14
                row.append((k*x,y,z))
            rows.append(row)
        patch(rows,k<0)
        if front:strut_return(k)
        finish(prefix+label+'.inner')
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for ob in body.objects:
    if ob['layer']=='datum':ob.hide_set(False)
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/structure.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/body-v3.blend',copy=True,compress=True)
bpy.context.window.scene=bpy.data.scenes['BR | Brake survey']
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/brake-source.blend',copy=True,compress=True)
print('Wheelhouse revision',len(B),len(F))
