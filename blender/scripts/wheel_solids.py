"""Apply after wheelhouses.py in the visible review session. Keep all four wheels instanced."""
import bpy, bmesh, math
from math import sin,cos,atan2,pi,tau
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
R='D:/3D/jesses_subaru_outback_3d/'
scene=bpy.data.scenes['BR | Surface review']
bpy.context.window.scene=scene
bpy.ops.object.select_all(action='DESELECT')
wheels={o['occurrence'][4:]:o for o in scene.objects if o['layer']=='wheel'}
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
C=V((775,0,350.9))
def wheel(n):return wheels['front.LH.'+n]
def update(n,bm):
    ob=wheel(n)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),n
    assert all(f.calc_area()>1.e-15 for f in bm.faces),n
    uv=bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            v=loop.vert.co*1000-C
            loop[uv].uv=(v.x/225+.5,atan2(v.y,v.z)/tau+.5) if n=='tire' else (v.y/435+.5,v.z/435+.5)
    data=bpy.data.meshes.new('Review | '+n)
    data.materials.append(ob.active_material)
    bm.to_mesh(data);bm.free()
    data.update()
    for prefix in ['front.LH.','front.RH.','rear.LH.','rear.RH.']:
        wheels[prefix+n].data=data
    return ob
def mesh(n,vs,fs,m=None,hint=None,soft=True):
    bm=bmesh.new()
    v=[bm.verts.new(p*.001) for p in vs]
    for f in fs:bm.faces.new([v[i] for i in f]).smooth=soft
    return update(n,bm)
def spin(n,profile,N=96):
    v=[C+h*X+r*(cos(j*tau/N)*Y+sin(j*tau/N)*Z) for r,h in profile for j in range(N)]
    faces=[]
    for i in range(len(profile)):
        for j in range(N):
            a=i*N;b=(i+1)%len(profile)*N
            h=(j+1)%N
            faces.append((a+j,a+h,b+h,b+j))
    return mesh(n,v,faces)
def close_ends(n):
    bm=bmesh.new()
    bm.from_mesh(wheel(n).data)
    edges=[e for e in bm.edges if e.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    update(n,bm)
def bead(n):
    bm=bmesh.new()
    bm.from_mesh(wheel(n).data)
    if any(e.is_boundary for e in bm.edges):
        ring=[e for e in bm.edges if e.is_boundary]
        bmesh.ops.bridge_loops(bm,edges=ring)
    update(n,bm)
def relief(n):
    bm=bmesh.new()
    bm.from_mesh(wheel(n).data)
    if any(e.is_boundary for e in bm.edges):
        bmesh.ops.solidify(bm,geom=list(bm.faces),thickness=.00028)
    update(n,bm)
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


# Tire casing returns from the outer bead to a vaulted internal crown.
outer=[(225,-96),(228,-101),(239,-108),(264,-112.5),(283,-112),(306,-108),(321,-104),(329,-101),(338,-97),(345,-89),(349,-78),(350.9,-59),(350.9,-56),(344,-54),(344,-47),(350.9,-46),(350.9,-22),(344,-21),(344,-15),(350.9,-14)]
inner=[(225,-90),(229,-85),(243,-94),(264,-101),(281,-101),(304,-97),(319,-91),(328,-83),(334,-65),(335,-47)]
spin('tire',outer+[(r,-x) for r,x in reversed(outer)]+[(r,-x) for r,x in inner]+inner[::-1])
for i in range(6):bead('sidewall'+str(i))
for n in ['sipes','shoulder.ribs']:relief(n)
# Bead ledge, drop well and folded inboard lip. The angled bore is shared by all instances.
rim=spin('barrel',[(217,-103),(223,-102),(224,-97),(218,-85),(216,82),(223,93),(224,100),(221,105),(214,106),(209,101),(205,88),(201,72),(198,-82),(204,-95),(210,-102)],128)
angle=.41+pi/5
radial=Y*cos(angle)+Z*sin(angle)
d=(.71*X-.70*radial).normalized()
p=C+223*radial+54*X
bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.0064,depth=.09,location=.001*(p+20*d))
tool=bpy.context.object
tool.rotation_euler=d.to_track_quat('Z','Y').to_euler()
modifier=rim.modifiers.new('Valve bore','BOOLEAN')
modifier.operation='DIFFERENCE'
modifier.object=tool
modifier.solver='EXACT'
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
bm=bmesh.new()
bm.from_object(rim,deps)
rim.modifiers.remove(modifier)
bpy.data.objects.remove(tool,do_unlink=True)
assert len(bm.verts)-len(bm.edges)+len(bm.faces)==-2
update('barrel',bm)
bead('machined.lip')
holes=[(0,0,28.5)]
for j in range(5):
    t=j*tau/5+.41
    holes.append((50*cos(t+pi/5),50*sin(t+pi/5),7.3))
    vs=[];faces=[]
    for r,width,h in [(64,24,89),(70,26,95),(78,27,99),(103,30,104),(136,36,109),(172,46,111),(193,53,110),(202,58,106),(210,64,103)]:
        for u,z in [(-1,-35),(-1,-24),(-.95,-10),(-.91,-6),(-.83,-3),(-.56,-1),(0,0),(.56,-1),(.83,-3),(.91,-6),(.95,-10),(1,-24),(1,-35),(.82,-39),(-.82,-39)]:
            a=t+atan2(u*width,r)
            vs.append(C+X*(h+z)+r*(Y*cos(a)+Z*sin(a)))
    for i in range(len(vs)//15-1):
        for j0 in range(15):
            a=i*15+j0;b=i*15+(j0+1)%15
            faces.append((a,b,b+15,a+15))
    faces+=[tuple(range(14,-1,-1)),tuple(range(len(vs)-15,len(vs)))]
    mesh('spoke'+str(j),vs,faces)
    for part in ['lug','pin']:close_ends(part+str(j))
    # Countersunk annular land retains an open center.
    q=C+50*(cos(t+pi/5)*Y+sin(t+pi/5)*Z)
    profile=[(7.2,84),(14,84),(14.4,89),(13,92),(11.4,92),(10,88),(7.2,87)]
    vs=[q+h*X+r*(Y*cos(i*tau/36)+Z*sin(i*tau/36)) for r,h in profile for i in range(36)]
    mesh('seat'+str(j),vs,[(36*i+j0,36*i+(j0+1)%36,36*((i+1)%7)+(j0+1)%36,36*((i+1)%7)+j0) for i in range(7) for j0 in range(36)])
drilled('hub',C+84*X,1,69,holes,36,None)
for part in ['cap','cap.face','cap.oval']:close_ends(part)
bpy.ops.object.select_all(action='DESELECT')
for ob in scene.objects:
    if ob['layer']=='datum':ob.hide_set(False)
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/structure.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/body-v3.blend',copy=True,compress=True)
bpy.context.window.scene=bpy.data.scenes['BR | Brake survey']
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/brake-source.blend',copy=True,compress=True)
print('Wheel solids and valve bore verified')
