"""Rebuild EXPORTED upper pan mount areas on a staged copy of each engine.
Use after scripts/pan_mounts.py. Run chain_lands.export on the staged exterior.
"""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
stage=root/'.work/panbolt06'
dest=stage/'new'
dest.mkdir(exist_ok=True)
layout=json.loads((stage/'mounts.json').read_text())
prefix='ez.centre.pan.mount.'
for source,output in [('EngineExterior','ez36'),('EngineCase','ez36-case'),('EngineOil','ez36-oil')]:
    bpy.ops.wm.open_mainfile(filepath=str(root/('blender/systems/'+source+'.blend')))
    scene=bpy.context.scene
    exterior=output=='ez36'
    for o in list(scene.objects):
        k=o.get('occurrence','')
        if exterior and k.startswith(('ez.centre.sump.lug.','ez.centre.flange.',prefix)):
            bpy.data.objects.remove(o,do_unlink=True)
    objects={o.get('occurrence'):o for o in scene.objects}
    if exterior:
        for k in layout:
            if not k.startswith(prefix):continue
            n=int(k.split('.')[-2])
            fast=k.endswith('.bolt')
            label='Upper pan '+('socket bolt ' if fast else 'boss ')+str(n)
            mesh=bpy.data.meshes.new(label)
            obj=bpy.data.objects.new('EZ '+label,mesh)
            scene.collection.objects.link(obj)
            mesh.materials.append(bpy.data.materials['EZ36 / '+('Plated hardware' if fast else 'Cast aluminium')])
            for attr,value in dict(occurrence=k,part=label,groupID='oil',typeID='oil',
                engineStudy=True,confidence='E',drawing='ME-03440',panSite=n,
                channel='centre',finish=obj.active_material.name,moveMM=[0.,0.,-92.]).items():obj[attr]=value
            objects[k]=obj
    count=0
    for name,data in layout.items():
        key=name
        if output=='ez36-case':
            if not key.endswith('crankcase'):continue
            key='case06.'+key.split('.')[1]+'.casting'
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
        tag=' ME-03440. Mount position, thread envelope, tool and casting shape estimated.'
        if tag.strip() not in o.get('basis',''):o['basis']=(o.get('basis','')+tag).strip()
        m.update()
        count+=1
    print(source,'revised',count,'objects',len(scene.objects),flush=True)
    assert count=={'ez36':28,'ez36-case':2,'ez36-oil':3}[output]
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(dest/(output+'.glb')),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(source+'.blend')),compress=True,copy=True,relative_remap=False)
