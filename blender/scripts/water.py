"""Apply scripts/water.py output on a staged copy, before chain_lands.export."""
import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
valve_only='--thermostat' in sys.argv
pump_only='--water-pump' in sys.argv
outlet='--outlet' in sys.argv
return_only='--return-pipe' in sys.argv
hot='--hot-outlets' in sys.argv
stage=root/('.work/hot06' if hot else '.work/return06' if return_only else '.work/outlet06' if outlet else '.work/pump06' if pump_only else '.work/thermo06' if valve_only else '.work/water06')
dest=stage/'new'
dest.mkdir(exist_ok=True)
layout=json.loads((stage/'water.json').read_text())
for source,output in [('EngineExterior','ez36'),('EngineOil','ez36-oil')]:
    if (hot or valve_only or pump_only or return_only) and source!='EngineExterior':continue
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
                'sender.gasket':('ECT sealing washer','Plated hardware'),
                **{'head.outlet.'+s:(s+' cylinder head outlet','Cast aluminium') for s in ('LH','RH')},
                'heater.pipe.jumper':('Return connector hose','Black elastomer'),
                **{f'heater.pipe.{item}.{i}':(label+(' · rear' if i else ' · front'),finish)
                    for i in (0,1) for item,label,finish in [
                        ('clamp','Heater hose spring clamp','Plated hardware'),
                        ('tab','Water return bracket','Sump enamel'),
                        ('pad','Water return boss','Cast aluminium'),
                        ('mount','Water return bolt','Plated hardware')]},
                'water.pump.body':('Water pump housing','Cast aluminium'),
                'water.pump.gasket':('Water pump gasket','Black elastomer'),
                'water.pump.bearing':('Pump bearing sleeve','Ground steel'),
                'water.pump.seal':('Pump shaft seal','Black elastomer'),
                'water.pump.impeller':('Water pump impeller','Cover alloy'),
                **{f'water.pump.bolt.{i}':(f'Water pump bolt {i}','Plated hardware') for i in range(1,7)},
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
        if hot and key.startswith('ez.centre.'):
            o['drawing']='FU-05055 / CO-02609' if 'sender' in key else 'CO-02609' if 'head.outlet' not in key else 'CO-02605 / 104-H6 fig 232'
            o['basis']='Estimated front head outlets and separate heater supply. Verify physical stations.'
            o['confidence']='E'
            if key.endswith(('LH','RH')):o['channel']=key[-2:]
            if key.endswith('water.outlet'):o['part']='Heater supply pipe'
            if key.endswith('water.gallery'):o['part']='Heater supply boss'
            if key.endswith('hose.bead'):o['part']='Heater supply lip'
        if return_only and '.heater.' in key:
            o['drawing']='CO-02659'
            o['confidence']='E'
            o['basis']='Return pipe and connector. Estimated bends and supports.'
            if key in ('ez.centre.heater.return','ez.centre.heater.bead'):
                o.data.materials[0]=bpy.data.materials['EZ36 / Sump enamel']
                o['finish']=o.active_material.name
                o['part']='Heater return pipe' if key.endswith('return') else 'Heater return lip'
        if key=='ez.centre.water.pump.gasket':
            # 09-83-21R, p.3. Retain the rubber normal and roughness maps.
            import numpy as np
            mat=bpy.data.materials['EZ36 / Black elastomer'].copy()
            if o.active_material.name=='EZ36 / Water pump seal orange':
                o.active_material.name='Retired pump seal'
            mat.name='EZ36 / Water pump seal orange'
            mat['basis']='Subaru bulletin 09-83-21R, example 1. Replacement gasket color estimated.'
            bsdf=next(node for node in mat.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
            sampler=bsdf.inputs['Base Color'].links[0].from_node
            src=sampler.image
            w,h=src.size
            pixels=np.empty(w*h*4,dtype=np.float32)
            src.pixels.foreach_get(pixels)
            tone=pixels.reshape(-1,4)
            gain=np.clip(tone[:,0]/.0144,.55,1.4)
            tone[:,:3]=np.clip(gain[:,None],[.88],[1.12])*[.76,.335,.175]
            image=bpy.data.images.new('Pump gasket · orange elastomer',width=w,height=h,alpha=False)
            image.pixels.foreach_set(pixels)
            image.update()
            image.pack()
            sampler.image=image
            o.data.materials[0]=mat
            o['finish']=mat.name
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
        if hot:tag=' Head paths and heater supply estimated.'
        elif pump_only:
            tag=' CO-02659 / CO-02377 / 09-83-21R. Reconstructed pocket and pump dimensions.'
            if key.startswith('ez.centre.water.pump.'):
                o['drawing']='CO-02377'
                o['moveMM']=[0.,-85.,0.]
                if key.endswith('impeller'):
                    o['channel']='LH'
                    o['orbit']='water'
                    o['rate']=-1.
        if key.startswith('ez.centre.thermostat.') and valve_only:
            tag=' CO-02420. Minimum 9 mm lift at 95 C. Guide, stem and cage dimensions estimated.'
        for suffix,label in [('cooler.return','Aft cooler elbow'),('cooler.supply','Front cooler hose'),
                             ('cooler.crossover','Cooler water pipe')]:
            if key=='ez.centre.'+suffix:o['part']=label
        if tag.strip() not in o.get('basis',''):o['basis']=(o.get('basis','')+tag).strip()
        m.update()
        count+=1
    print(source,'revised',count,'objects',len(scene.objects),flush=True)
    assert count==(10 if hot else 12 if return_only else 1 if outlet else 13 if pump_only else 3 if valve_only else 37 if exterior else 1)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(dest/(output+'.glb')),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(source+'.blend')),compress=True,copy=True,relative_remap=False)
