"""Apply scripts/sump.py output on a staged copy, before chain_lands.export."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
stage=root/'.work/sump06'
dest=stage/'new'
dest.mkdir(exist_ok=True)
layout=json.loads((stage/'sump.json').read_text())
for source,output in [('EngineExterior','ez36'),('EngineOil','ez36-oil')]:
    bpy.ops.wm.open_mainfile(filepath=str(root/('blender/systems/'+source+'.blend')))
    scene=bpy.context.scene
    exterior=output=='ez36'
    objects={o.get('occurrence'):o for o in scene.objects}
    if exterior:
        k='ez.centre.sump.magnet'
        if k not in objects:
            m=bpy.data.meshes.new('Sump magnet')
            obj=bpy.data.objects.new('EZ Sump magnet',m)
            scene.collection.objects.link(obj)
            m.materials.append(bpy.data.materials['EZ36 / Pressed steel'])
            for attr,value in dict(occurrence=k,part='Sump magnet',groupID='sump',typeID='sump',
                engineStudy=True,confidence='E',drawing='LU-02508',catalogue='31392AA030',
                channel='centre',finish=obj.active_material.name,moveMM=[0.,0.,-166.]).items():obj[attr]=value
            objects[k]=obj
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
        tag=' LU-02377 / ME-03441. Profile, installed bead, drill and thread sizes estimated.'
        if key.startswith('ez.centre.sump.') and key.split('.')[-2].isdigit():
            n=int(key.split('.')[-2])+1
            o['part']='Lower pan '+('bolt ' if key.endswith('hex') else 'washer ')+str(n)
            o['sumpSite']=n
            o['drawing']='ME-03441'
            o['catalogue']='800506350'
        if key.endswith('sump.seal'):
            o['drawing']='LU-02377'
            o['part']='Lower pan liquid gasket'
        if key.endswith('lower.oil.pan'):o['catalogue']='11109AA180'
        if tag.strip() not in o.get('basis',''):o['basis']=(o.get('basis','')+tag).strip()
        m.update()
        count+=1
    print(source,'revised',count,'objects',len(scene.objects),flush=True)
    assert count=={'ez36':48,'ez36-oil':2}[output]
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(dest/(output+'.glb')),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(source+'.blend')),compress=True,copy=True,relative_remap=False)
