"""Visible-session final machining of the Phase 03 pivot seats.
Run once after suspension.py and wheel_solids.py. All radii below are estimated
seat envelopes. Coordinates are in the same millimeter frame as suspension.py.
"""
import bpy,bmesh
from mathutils import Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
G=bpy.data.scenes['BR | Brake survey']
F=bpy.data.scenes['BR | Mount survey']
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def setup(scene):
    bpy.context.window.scene=scene
    bpy.ops.object.select_all(action='DESELECT')
    return {m['occurrence']:m for m in scene.objects}
def drill(part,p,d,r,h=110):
    # Work from the original local casting on subsequent inspection passes.
    if part.name not in done:
        backup='Blank '+part['occurrence']
        if backup not in bpy.data.meshes:
            source=part.data.copy()
            source.name=backup
        part.data=bpy.data.meshes[backup].copy()
        bm=bmesh.new();bm.from_mesh(part.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00000025)
        if '.toe' in part.name and '.end' in part.name:
            bmesh.ops.solidify(bm,geom=list(bm.faces),thickness=.0012)
        bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(part.data);bm.free()
        done.add(part.name)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.001*r,depth=.001*h,location=.001*V(p))
    cutter=bpy.context.object
    cutter.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    mod=part.modifiers.new('Seat bore','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.object=cutter
    bpy.context.view_layer.update()
    bm=bmesh.new()
    bm.from_object(part,bpy.context.evaluated_depsgraph_get())
    part.modifiers.remove(mod)
    bpy.data.objects.remove(cutter,do_unlink=True)
    assert len(bm.faces)>5 and all(e.is_manifold for e in bm.edges),part.name
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(part.data)
    bm.free()
    part.data.update()
    part['seatReview']=True
def publish(asset,snapshot,scene):
    bpy.ops.object.select_all(action='DESELECT')
    for o in scene.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=R+'dist/assets/'+asset+'.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=R+'.work/'+snapshot+'.blend',copy=True,compress=True)
done=set()
fixed=setup(F)
for side,k in [('LH',1),('RH',-1)]:
    prefix='structure.rear.'+side+'.'
    for j in ('-1','1'):
        for key,y,z in [('clevis'+j,2740,512),('bore'+j,2740,512),('toe'+j,2950,320),('toe'+j+'.end-1',2950,320)]:
            drill(fixed[prefix+key],(k*387,y,z),Y,6.6,180)
publish('frames','frames-source',F)
parts=setup(G)
for side,k in [('LH',1),('RH',-1)]:
    def cut(names,p,d,r,h=110):
        for n in names.split():drill(parts[prefix+n],p,d,r,h)
    def land(n,p,d,r,w):
        # Rolled edge of each bushing eye. The earlier end plate covered the bore.
        import math
        ob=parts[prefix+n]
        m=bpy.data.meshes.new(n+' seat')
        q=d.to_track_quat('Z','Y')
        pts=[];faces=[]
        for radius,z in [(r*.82,w-.6),(r+1,w-.6),(r+1,w+.8),(r*.82,w+.8)]:
            for i in range(36):
                a=math.tau*i/36
                pts.append(.001*(V(p)+q@V((radius*math.cos(a),radius*math.sin(a),z))))
        for i in range(4):
            a=i*36;b=((i+1)%4)*36
            for j in range(36):
                l=(j+1)%36
                faces.append((a+j,a+l,b+l,b+j))
        m.from_pydata(pts,[],faces)
        m.materials.append(ob.active_material)
        m.update()
        ob.data=m
    prefix='running.front.'+side+'.'
    land('wishbone.start',(465*k,-54,264),Y,31,31)
    land('brace.end',(469*k,304,267),Z,48,32)
    cut('wishbone',(465*k,-54,264),Y,25.4)
    cut('brace',(469*k,304,267),Z,39.3)
    cut('frontEar-1 frontEar1',(465*k,-54,264),Y,6.4)
    cut('trailingSeat',(469*k,304,267),Z,6.4)
    cut('knuckle',(740*k,16,272),Z,21.8,46)
    prefix='running.rear.'+side+'.'
    for j,(x,y,z) in enumerate([(387,2740,512),(387,2510,307),(387,2950,320),(560,2464,264)]):
        n='control'+str(j)
        land(n+'.start',(x*k,y,z),k*X if j==3 else Y,31 if j==3 else 22,23)
        cut(n,(x*k,y,z),X if j==3 else Y,25.3 if j==3 else 18)
    land('control3.end',(676*k,2708,282),k*X,21,18)
    cut('control3',(676*k,2708,282),X,17.2)
    cut('trailingBoss',(676*k,2708,282),X,6.4)
    cut('lowerFork-1 lowerFork1',(704*k,2785,242),Y,6.4)
    land('upright.end',(704*k,2785,242),Y,21,18)
    cut('lowerFork-1 lowerFork1 upright',(704*k,2785,242),Y,21.3,37.5)
    cut('trailingBoss',(676*k,2708,282),X,21.45,40.5)
    cut('upright',(724*k,2731,461),Z,20.8,39)
    land('upright.start',(724*k,2731,461),-Z,15,21.5)
    cut('toeBoss',(696*k,2640,323),Z,20.8,39)
publish('suspension','brake-source',G)
print('Reviewed pivot fits',len(done))
