"""Complete in the visible review after machine_fits.py.
Shape the three forged mounting ears around open pin axes. Replace the tiny
pole loops on turned parts with shared vertices before GLB triangulation.
"""
import bpy,bmesh,math
from mathutils import Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
scene=bpy.data.scenes['BR | Brake survey']
bpy.context.window.scene=scene
parts={o['occurrence']:o for o in scene.objects}
def forged(n,center,axis,reach,bore,rad,w):
    obj=parts[n]
    along=V(axis).normalized()
    radial=V(reach).normalized()
    tangent=along.cross(radial)
    path=[(bore,-w),(0,-w),(1,-w+.8),(1,w-.8),(0,w),(bore,w)]
    vs=[];fs=[]
    for z,(r,h) in enumerate(path):
        for j in range(48):
            a=math.tau*j/48
            u=math.cos(a);v=math.sin(a)
            d=r if r>1 else rad-1+r
            # Extend the loaded side into an elongated neck.
            span=max(0,u)**4*V(reach).length if r<=1 else 0
            vs.append(.001*(V(center)+along*h+radial*(u*d+span)+tangent*v*d))
            b=z*48;c=(z+1)%len(path)*48
            t=(j+1)%48
            fs.append((b+j,b+t,c+t,c+j))
    data=bpy.data.meshes.new(n+' forged')
    data.from_pydata(vs,[],fs)
    data.materials.append(obj.active_material)
    data.update()
    obj.data=data
for side,k in [('LH',1),('RH',-1)]:
    forged('running.front.'+side+'.trailingSeat',(469*k,304,308),(0,0,1),(-49*k,0,0),6.5,17,7)
    forged('running.rear.'+side+'.trailingBoss',(704*k,2708,282),(k,0,0),(0,7,28),6.5,15,7)
    forged('running.rear.'+side+'.toeBoss',(696*k,2640,350),(0,0,1),(20*k,41,0),5.6,14,6.5)
for obj in scene.objects:
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000026)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00000045)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4],ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.faces,obj.name
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
bpy.ops.object.select_all(action='DESELECT')
for ob in scene.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/suspension.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/brake-source.blend',copy=True,compress=True)
print('Finalized',len(scene.objects))
