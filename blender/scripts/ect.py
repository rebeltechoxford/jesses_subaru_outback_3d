"""Apply the E8 harness branch to the unmodified 7bb4675 engine."""
import bpy,bmesh,json
from pathlib import Path
import numpy as np
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
stage=root/'.work/ect06'
dest=stage/'new'
dest.mkdir(exist_ok=True,parents=True)
layout=json.loads((stage/'e8.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/systems/EngineExterior.blend'))
scene=bpy.context.scene
objects={o.get('occurrence'):o for o in scene.objects}
def finish(name,base,rgb,stripe=None):
    # Preserve the source surface's normal, packed metallic and roughness maps.
    mat=bpy.data.materials['EZ36 / '+base].copy()
    mat.name='EZ36 / '+name
    mat['basis']='WI-25518 conductor colors. Surface grain and shade estimated.'
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    image=bpy.data.images.new(name+' grain',width=512,height=512,alpha=False)
    rng=np.random.default_rng(25518)
    y,x=np.indices((512,512))
    tone=np.ones((512,512,4),np.float32)
    tone[:,:,:3]=rgb
    if stripe:
        # U wraps around the wire. Continuous narrow axial tracer.
        tone[(x>=90)&(x<=166),:3]=stripe
    grain=rng.normal(0,.016,(512,512))+.009*np.sin(.37*x+y*.019)
    tone[:,:,:3]=np.clip(tone[:,:,:3]*(1+grain[:,:,None]),0,1)
    image.pixels.foreach_set(tone.ravel())
    image.update()
    image.pack()
    shader.inputs['Base Color'].links[0].from_node.image=image
    return mat

finish('E8 brown','Moulded intake',(.46,.235,.145))
finish('E8 silicone','Black elastomer',(.78,.31,.125))
brass=finish('E8 brass','Plated hardware',(.84,.629,.31))
finish('E8 YG','Moulded intake',(.94,.75,.09),(.035,.42,.19))
finish('E8 BrW','Moulded intake',(.405,.215,.115),(.87,.86,.81))
sensor=objects['ez.centre.coolant.sender']
sensor.data.materials[0]=brass
sensor['finish']=brass.name
for key,row in layout.items():
    if key in objects:
        o=objects[key]
        m=o.data
        m.clear_geometry()
        m.materials.clear()
    else:
        m=bpy.data.meshes.new(row['label'])
        o=bpy.data.objects.new('EZ '+row['label'],m)
        scene.collection.objects.link(o)
    mat=bpy.data.materials['EZ36 / '+row['mat']]
    m.materials.append(mat)
    for k,v in dict(occurrence=key,part=row['label'],finish=mat.name,groupID='loom',typeID='loom',
                    engineStudy=True,confidence='E',drawing='WI-25518 / WI-25617',channel='LH',
                    basis='E8 two-pole brown. Connector dimensions, latch and routing estimated.',
                    moveMM=[0.,0.,12.],ectRole=row['role']).items():o[k]=v
    verts,faces=row['mesh']
    m.from_pydata([tuple(t*.001 for t in v) for v in verts],[],faces)
    m.update()
    bm=bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,key
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.56
    bm.to_mesh(m);bm.free()
    m.update()
    uv=m.uv_layers.active or m.uv_layers.new(name='E8 surface')
    for f in m.polygons:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        rows=[i//24 for i in f.vertices]
        azimuth=[i%24 for i in f.vertices]
        for j,idx,angle,station in zip(f.loop_indices,f.vertices,azimuth,rows):
            v=m.vertices[idx].co
            if '.wire.' in key and max(rows)-min(rows)==1:
                u=24 if angle==0 and 23 in azimuth else angle
                uv.data[j].uv=(u/24,station/16)
            else:
                uv.data[j].uv=(v[(axis+1)%3]/.027,v[(axis+2)%3]/.027)
        a,b,c=[uv.data[i].uv.copy() for i in f.loop_indices]
        if abs((b-a).cross(c-a))<1e-8:
            for j,t in zip(f.loop_indices,[(0,0),(.03,0),(.03,.05)]):uv.data[j].uv=t
    m.update()
assert len(scene.objects)==1245,len(scene.objects)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(dest/'ez36.glb'),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'EngineExterior.blend'),compress=True,copy=True,relative_remap=False)
