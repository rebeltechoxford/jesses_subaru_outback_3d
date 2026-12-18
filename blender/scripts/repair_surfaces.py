"""Repair only singular UV faces after the stock Blender surface passes.
Use the visible session for export. Run in the live study with all four scenes present.
"""
import bpy,bmesh
R='D:/3D/jesses_subaru_outback_3d/'
targets={'frames':'BR | Mount survey','epb':'BR | Parking drive',
         'thermal':'BR | Thermal surface samples','structure':'BR | Surface review'}

def repair(mesh,pitch):
    # The two top rings meet at the fore/aft extrema of each backrest.
    # Weld those coincident vertices before measuring the UV Jacobian.
    if 'backrest' in mesh.name:
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    uv=mesh.uv_layers.active.data
    def collapsed(tri):
        a,b,c=[uv[i].uv.copy() for i in tri.loops]
        return abs((b-a).cross(c-a))<=1e-11
    mesh.calc_loop_triangles()
    singular={t.polygon_index for t in mesh.loop_triangles if collapsed(t)}
    if not singular:return 0
    for faceID in sorted(singular):
        face=mesh.polygons[faceID]
        # Preserve the developed surface on the barrel. Give flat returns,
        # rim edges and shield hems a separate planar projection in local metres.
        normals=[abs(i) for i in face.normal]
        axis=normals.index(max(normals))
        scale=pitch
        if face.area<1e-9:scale=.035
        for i in face.loop_indices:
            co=mesh.vertices[mesh.loops[i].vertex_index].co
            uv[i].uv=(co[(axis+1)%3]/scale,co[(axis+2)%3]/scale)
    mesh.update()
    mesh.calc_loop_triangles()
    assert not any(collapsed(t) for t in mesh.loop_triangles),mesh.name
    return len(singular)

def update_study(key):
    scene=bpy.data.scenes[targets[key]]
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    seen=set()
    count=0
    for ob in scene.objects:
        ob.select_set(True)
        data=ob.data
        if data in seen or not data.uv_layers:continue
        seen.add(data)
        mat=ob.active_material
        if not (mat and mat.use_nodes and any(n.type=='TEX_IMAGE' for n in mat.node_tree.nodes)):continue
        pitch={'structure':.435,'thermal':.1524,'epb':.256,'frames':.256}[key]
        if mat.get('h6Surface')=='Pipe':pitch=.17
        if mat.get('h6Surface')=='Chamber':pitch=.33
        count+=repair(data,pitch)
    print('Reprojected',key,count,flush=True)
    bpy.context.view_layer.update()
    directory=R+'dist/assets/'
    bpy.ops.export_scene.gltf(filepath=directory+key+'.glb',use_selection=True,
        use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB',export_tangents=key=='thermal')
    bpy.ops.object.select_all(action='DESELECT')
    if not bpy.app.background:
        source='body-v3' if key=='structure' else key+'-source'
        bpy.ops.wm.save_as_mainfile(filepath=R+'.work/'+source+'.blend',copy=True,compress=True)
    print('UV pass',key,flush=True)

current=bpy.context.scene
for key in targets:update_study(key)
bpy.context.window.scene=current
