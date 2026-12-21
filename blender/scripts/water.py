"""Apply scripts/water.py output on a staged copy, before chain_lands.export."""
import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
valve_only='--thermostat' in sys.argv
stage=root/('.work/thermo06' if valve_only else '.work/water06')
dest=stage/'new'
dest.mkdir(exist_ok=True)
layout=json.loads((stage/'water.json').read_text())
for source,output in [('EngineExterior','ez36'),('EngineOil','ez36-oil')]:
    if valve_only and source!='EngineExterior':continue
    if '--oil-only' in sys.argv and source!='EngineOil':continue
    bpy.ops.wm.open_mainfile(filepath=str(root/('blender/systems/'+source+'.blend')))
    scene=bpy.context.scene
    exterior=output=='ez36'
    objects={o.get('occurrence'):o for o in scene.objects}
    count=0
    for name,data in layout.items():
        key=name
        if exterior == key.startswith('oil.'):continue
        if key not in objects:
            k=key.removeprefix('ez.centre.')
            label,finish={
                'cooler.crossover.elbow':('LH cooler hose','Black elastomer'),
                'thermostat.gasket':('Thermostat gasket','Black elastomer'),
                'thermostat.flange':('Thermostat valve seat','Bright steel'),
                'thermostat.capsule':('Wax capsule','Winding copper'),
                'thermostat.poppet':('Thermostat valve','Pressed steel'),
                'thermostat.spring':('Thermostat spring','Ground steel'),
                'thermostat.stem':('Thermostat stem','Ground steel'),
                'thermostat.jiggle.pin':('Jiggle pin','Plated hardware'),
                'thermostat.cage':('Thermostat spring cage','Pressed steel'),
                'thermostat.bridge':('Thermostat bridge','Bright steel'),
            }.get(k,('Cooler clip '+k[-1],'Bright steel') if k.startswith('cooler.clip.')
                  else ('Pipe bracket bolt '+k[-1],'Plated hardware'))
            mesh=bpy.data.meshes.new(label)
            obj=bpy.data.objects.new('EZ '+label,mesh)
            scene.collection.objects.link(obj)
            mesh.materials.append(bpy.data.materials['EZ36 / '+finish])
            for attr,value in dict(occurrence=key,part=label,groupID='cooling',typeID='cooling',
                engineStudy=True,confidence='E',drawing='CO-02659' if k.startswith('thermostat') else 'LU-02508',
                channel='centre',finish=obj.active_material.name,
                moveMM=[68.,-49.,-26.] if k.startswith('thermostat') else [0.,-95.,-25.]).items():obj[attr]=value
            objects[key]=obj
        o=objects[key]
        verts,faces=data
        m=o.data
        m.clear_geometry()
        # Gallery cut faces share the exported flow cores. Convert units
        # before float32 rounding to preserve their common coordinates.
        xyz=[tuple(x*.001 for x in v) for v in verts] if not exterior else [Vector(v)*.001 for v in verts]
        m.from_pydata(xyz,[],faces)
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
                # Tiny facets at the water fillet can lose UV area when
                # exported as floats. Use local projected axes at those seams.
                a,b,c=[uv.data[j].uv.copy() for j in f.loop_indices]
                if abs((b-a).cross(c-a))<1e-7 or min((b-a).length,(c-a).length,(b-c).length)<1e-6:
                    a,b,c=[m.vertices[i].co for i in f.vertices]
                    u=(b-a).normalized()
                    height=u.cross(c-a).length
                    for j,t in zip(f.loop_indices,[(0.,1.),((b-a).length/.003,1.),
                                  ((c-a).dot(u)/.003,1-max(height/.003,.00001))]):
                        uv.data[j].uv=t
        tag=' LU-02562 / CO-02659. Ports, routes and fastening dimensions estimated.'
        if key.startswith('ez.centre.thermostat.') and valve_only:
            tag=' CO-02420. Minimum 9 mm lift at 95 C. Guide, stem and cage dimensions estimated.'
        for suffix,label in [('cooler.return','Aft cooler elbow'),('cooler.supply','Front cooler hose'),
                             ('cooler.crossover','Cooler water pipe')]:
            if key=='ez.centre.'+suffix:o['part']=label
        if tag.strip() not in o.get('basis',''):o['basis']=(o.get('basis','')+tag).strip()
        m.update()
        count+=1
    print(source,'revised',count,'objects',len(scene.objects),flush=True)
    assert count==(3 if valve_only else 37 if exterior else 1)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(dest/(output+'.glb')),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(source+'.blend')),compress=True,copy=True,relative_remap=False)
