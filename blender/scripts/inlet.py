"""H6 PS-01065 inlet study. All inferred dimensions in mm, grade E."""
import bpy, bmesh, math
from math import sin, cos, pi
from mathutils import Vector, Quaternion
R='D:/3D/jesses_subaru_outback_3d/'
assert bpy.data.filepath.replace(chr(92),'/')==R+'blender/systems/Steering.blend'
s=bpy.context.scene
assert 'ps.pump.042' in s.objects and 'ps.inlet.elbow' not in s.objects
bpy.ops.object.select_all(action='DESELECT')
P=Vector((-266,-246,280))
B=P+Vector((20,-11,0))
new=[]
def tag(o,key,material,sku=None):
    o.name='ps.inlet.'+key
    o.data.name=o.name
    o['occurrence']=o.name
    o['confidence']='E'
    o['id']=5 if key in ('hose','clamp','tank-clamp') else 4
    o['reference']='H6 PS-01065 / 2010 Outback pump diagram 2'
    if sku: o['sku']=sku
    o.data.materials.append(bpy.data.materials[material])
    for c in list(o.users_collection): c.objects.unlink(o)
    bpy.data.collections['04 | Power steering pump' if o['id']==4 else '05 | Reservoir & hoses'].objects.link(o)
    new.append(o)
    return o

def solid(name,verts,faces,center):
    m=bpy.data.meshes.new(name)
    m.from_pydata([tuple((Vector(v)-center)*.001) for v in verts],[],faces)
    m.update()
    o=bpy.data.objects.new(name,m)
    s.collection.objects.link(o)
    o.location=center*.001
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return o

def lathe(center,profile,n=64,axis=(0,0,1)):
    q=Vector((0,0,1)).rotation_difference(Vector(axis).normalized())
    verts=[center+q@Vector((r*cos(i*2*pi/n),r*sin(i*2*pi/n),h)) for r,h in profile for i in range(n)]
    return loft(verts,n,center)

def loft(verts,n,center):
    faces=[]
    for j in range(len(verts)//n):
        a=j*n
        b=(a+n)%len(verts)
        for i in range(n):
            k=(i+1)%n
            faces.append((a+i,a+k,b+k,b+i))
    return solid('section',verts,faces,center)

def sweep(rows,n=40):
    # Successive section frames stay perpendicular to the hose path.
    frames=[]
    u=Vector((0,1,0))
    for i,(p,r,t) in enumerate(rows):
        d=(rows[min(i+1,len(rows)-1)][0]-rows[max(i-1,0)][0]).normalized()
        u=(u-u.dot(d)*d).normalized()
        frames.append((p,u,d.cross(u),r,t))
    vs=[]
    for sections,k in [(frames,3),(frames[::-1],4)]:
        for f in sections:
            p,u,v=f[:3]
            vs.extend([p+f[k]*(u*cos(2*pi*i/n)+v*sin(2*pi*i/n)) for i in range(n)])
    return loft(vs,n,rows[0][0])

def cylinder(p,r,lo,hi,n=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r*.001,depth=(hi-lo)*.001,location=(p+Vector((0,0,(lo+hi)/2)))*.001)
    return bpy.context.object

def modify(o,mod):
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)

def boolean(o,tool,op='DIFFERENCE'):
    mod=o.modifiers.new('Profile','BOOLEAN')
    mod.operation=op
    mod.object=tool
    modify(o,mod)
    bpy.data.objects.remove(tool,do_unlink=True)

def plate(lo,hi,r1,r2):
    vs=[p+Vector((r*cos(i*pi/24),r*sin(i*pi/24),z)) for p,r in [(P,r1),(B,r2)] for z in (lo,hi) for i in range(48)]
    o=solid('casting',vs,[],P)
    bm=bmesh.new()
    bm.from_mesh(o.data)
    hull=bmesh.ops.convex_hull(bm,input=list(bm.verts))
    loose=[v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    return o

def edge(o,w):
    mod=o.modifiers.new('Edge radius','BEVEL')
    mod.width=w*.001
    mod.segments=3
    mod.angle_limit=.48
    modify(o,mod)

cast='Cast aluminum'
zinc='Zinc plated steel'
seat=plate(-24,0,13,10)
boolean(seat,cylinder(P,7.65,-26,2))
boolean(seat,cylinder(B,4.05,-26,2))
edge(seat,.55)
tag(seat,'seat',cast)

flange=plate(0,4.5,11.5,8.5)
boolean(flange,cylinder(B,4.45,-2,7))
# Through passage, retaining lip and underside spigot.
rows=[(P+Vector((0,0,h)),r,5.15) for h,r in [(-10,6.1),(-9,7.25),(-5,7.25),(-4.75,5.95),(-2.3,5.95),(-2.05,7.25),(5,7.25),(6,8),(10,8)]]
for i in range(1,25):
    a=pi*i/48
    rows.append((P+Vector((13*cos(a)-13,0,10+13*sin(a))),8,5.15))
for x,r in [(15,8),(17,6.65),(34,6.65),(35,7.5),(37,7.5),(39,6.65),(41,6.65),(42,6.15)]:
    rows.append((P+Vector((-x,0,23)),r,5.15))
elbow=sweep(rows,64)
# Make the flange aperture before joining the tube.
boolean(flange,cylinder(P,6.25,-1,6))
edge(flange,.45)
boolean(elbow,flange,'UNION')
tag(elbow,'elbow',cast,'34431AE030')
bpy.ops.mesh.primitive_torus_add(major_radius=.00678,minor_radius=.00082,major_segments=72,minor_segments=20,location=(P+Vector((0,0,-3.5)))*.001)
tag(bpy.context.object,'seal','Nitrile seal','34439AE021')
washer=lathe(B,[(4.3,4.5),(8.1,4.5),(8.5,4.9),(8.5,6),(8.1,6.4),(4.3,6.4)])
tag(washer,'washer',zinc,'800508310')
bolt=cylinder(B,3.9,-17,7)
head=cylinder(B,7.35,6.4,12.1,6)
edge(head,.42)
boolean(bolt,head,'UNION')
edge(bolt,.18)
tag(bolt,'bolt',zinc,'800508310')

def bezier(a,b,c,d,t):
    return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3

points=[Vector(p) for p in [(-440,-119,152),(-440,-177,152),(-398,-198,139),(-374,-216,185),(-350,-234,231),(-370,-246,303),(-326,-246,303)]]
path=[bezier(*points[k:k+4],i/48) for k in (0,3) for i in range(48)]
path.extend([Vector((x,-246,303)) for x in (-326,-312,-302,-297,-291,-286)])
hose=sweep([(p,9.5,7.55) for p in path],32)
tag(hose,'hose','EPDM hose','34611AJ04A')
for name,p,d in [('clamp',Vector((-293,-246,303)),Vector((1,0,0))),('tank-clamp',path[4],path[5]-path[3])]:
    band=lathe(p,[(9.52,-4),(10.15,-4),(10.34,-3.7),(10.34,3.7),(10.15,4),(9.52,4)],axis=d)
    tag(band,name,'Machined steel')
for o in new:
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bad=sum(not e.is_manifold for e in bm.edges)
    print(o.name,len(bm.faces),bad,round(bm.calc_volume(signed=True)*1e9))
    assert len(bm.faces) and not bad and bm.calc_volume(signed=True)>0
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle()<.52
    bm.to_mesh(o.data)
    bm.free()

retired=['ps.pump.%03d'%i for i in (42,43,44)]+['ps.lines.%03d'%i for i in range(71,84)]
for key in retired:
    bpy.data.objects.remove(s.objects[key],do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in s.objects:
    o.hide_set(False)
    if o.type=='MESH' and (o.get('id')==4 or o.name.startswith('ps.inlet.')):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/inlet.glb',use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
v=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D').spaces.active
v.region_3d.view_location=(-.26,-.24,.268)
v.region_3d.view_distance=.24
v.region_3d.view_rotation=Quaternion((.80,.40,-.20,-.40)).normalized()
v.shading.type='MATERIAL'
v.overlay.show_overlays=False
for o in s.objects:
    if o.type=='MESH':o.hide_set(o.get('id')!=4 and not o.name.startswith('ps.inlet.'))
print('Mesh count',sum(o.type=='MESH' for o in s.objects))
for o in bpy.context.scene.objects:o.hide_set(False)
v=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D').spaces.active
v.region_3d.view_location=(0,.25,.21)
v.region_3d.view_distance=1.85
v.region_3d.view_rotation=Quaternion((.81,.52,.15,.23)).normalized()
bpy.ops.wm.save_as_mainfile(filepath=R+'blender/systems/Steering.blend',compress=True)
