"""Apply scripts/saddle.py output on a staged copy, before chain_lands.export."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
stage=root/'.work/saddle06'
dest=stage/'new'
dest.mkdir(exist_ok=True)
layout=json.loads((stage/'saddle.json').read_text())
for source,output in [('EngineExterior','ez36')]:
    bpy.ops.wm.open_mainfile(filepath=str(root/('blender/systems/'+source+'.blend')))
    scene=bpy.context.scene
    exterior=output=='ez36'
    objects={o.get('occurrence'):o for o in scene.objects}
    count=0
    for name,data in layout.items():
        key=name
        if key not in objects:continue
        o=objects[key]
        verts,faces=data
        m=o.data
        m.clear_geometry()
        m.from_pydata([Vector(v)*.001 for v in verts],[],faces)
        m.update()
        bm=bmesh.new()
        bm.from_mesh(m)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,key
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<.57
        bm.to_mesh(m)
        bm.free()
        m.update()
        if key!='oil.panSeal':
            uv=m.uv_layers.active or m.uv_layers.new(name='Engine surface')
            scale={'zinc':.062,'Cut':.155}.get(o.active_material.get('ezSurface'),.142)
            for f in m.polygons:
                axis=max(range(3),key=lambda i:abs(f.normal[i]))
                for j in f.loop_indices:
                    v=m.vertices[m.loops[j].vertex_index].co
                    uv.data[j].uv=(v[(axis+1)%3]/scale,v[(axis+2)%3]/scale)
                # Tiny facets at the saddle fillet can lose UV area when
                # exported as floats. Use local projected axes at those seams.
                a,b,c=[uv.data[j].uv.copy() for j in f.loop_indices]
                if abs((b-a).cross(c-a))<1e-8:
                    a,b,c=[m.vertices[i].co for i in f.vertices]
                    u=(b-a).normalized()
                    height=u.cross(c-a).length
                    for j,t in zip(f.loop_indices,[(0.,1.),((b-a).length/.003,1.),
                                  ((c-a).dot(u)/.003,1-max(height/.003,.00001))]):
                        uv.data[j].uv=t
        tag=' LU-02384 / 104-H6 photo 209. Estimated cast backing, water necks and hose path.'
        if tag.strip() not in o.get('basis',''):o['basis']=(o.get('basis','')+tag).strip()
        m.update()
        count+=1
    print(source,'revised',count,'objects',len(scene.objects),flush=True)
    assert count==14
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(dest/(output+'.glb')),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(source+'.blend')),compress=True,copy=True,relative_remap=False)
