"""Apply the localized accessory rebuild to a staged copy of EngineExterior."""
import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
import numpy as np
assert bpy.app.background
root=Path(__file__).resolve().parents[2]
stage=root/'.work/access06'
dest=stage/'new'
layout=json.loads((stage/'layout.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/systems/EngineExterior.blend'))
scene=bpy.context.scene
objects={o.get('occurrence'):o for o in scene.objects}
for key in layout['drop']:
    if key in objects:bpy.data.objects.remove(objects.pop(key),do_unlink=True)

def rubber():
    # A lightly abraded woven EPDM backing. Keep the six ribs in geometry.
    mat=bpy.data.materials['EZ36 / Black elastomer'].copy()
    mat.name='EZ36 / Woven drive belt'
    mat['basis']='6PK backing. Estimated EPDM grain and woven texture.'
    bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    yy,xx=np.indices((512,512))
    rng=np.random.default_rng(1625)
    grain=rng.normal(0,.012,xx.shape)
    weave=np.sin((xx+yy/10)*np.pi/2)*np.cos((xx-yy/10)*np.pi/3)
    wear=np.sin(yy*.47)*.009
    gray=np.clip(.159+weave*.025+grain+wear,.09,.25)
    def texture(name,values,srgb):
        image=bpy.data.images.new(name,width=512,height=512,alpha=False)
        if not srgb:image.colorspace_settings.name='Non-Color'
        image.pixels.foreach_set(np.dstack([values,np.ones_like(gray)]).astype(np.float32).ravel())
        image.update()
        image.pack()
        return image
    bsdf.inputs['Base Color'].links[0].from_node.image=texture('Belt weave',np.dstack((gray*.95,gray,gray*1.03)),True)
    normal=bsdf.inputs['Normal'].links[0].from_node
    height=.037*weave+grain*.72
    dx=height-np.roll(height,1,axis=1)
    dy=height-np.roll(height,3,axis=0)
    normal.inputs['Color'].links[0].from_node.image=texture('Belt grain',np.dstack([dx,dy,np.sqrt(1-dx*dx-dy*dy)])*.5+.5,False)
    return mat
belt=rubber()
exterior=True
for key,row in layout['parts'].items():
    data=row['mesh']
    if key not in objects:
        m=bpy.data.meshes.new(row['label'])
        o=bpy.data.objects.new('EZ '+row['label'],m)
        scene.collection.objects.link(o)
        objects[key]=o
    o=objects[key]
    mat=belt if key=='ez.centre.serpentine.belt' else bpy.data.materials['EZ36 / '+row['mat']]
    if o.data.materials:o.data.materials[0]=mat
    else:o.data.materials.append(mat)
    drawing={'alternator':'SC-02376','compressor':'AC-02105','belt':'ME-00474'}[row['unit']]
    for k,v in dict(occurrence=key,part=row['label'],finish=mat.name,groupID=row['group'],typeID=row['group'],
        drawing=drawing,confidence='E',engineStudy=True,channel='centre',moveMM=row['move'],accessory=row['unit'],
        rotorSpin=row['rotor'],basis='2010 H6 drive. Reconstructed shapes and placements.').items():o[k]=v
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
    if key=='ez.centre.serpentine.belt':
        uv=m.uv_layers.active or m.uv_layers.new(name='Woven backing')
        coords=layout['beltUV']
        for f in m.polygons:
            uvs=[coords[i] for i in f.vertices]
            seam=max(u for u,v in uvs)-min(u for u,v in uvs)>2
            for j,(u,v) in zip(f.loop_indices,uvs):
                uv.data[j].uv=(u+5 if seam and u<2 else u,v)
            x,y,z=[uv.data[i].uv.copy() for i in f.loop_indices]
            if abs((y-x).cross(z-x))<1e-8:
                for j,t in zip(f.loop_indices,[(0,0),(.03,0),(.03,.05)]):uv.data[j].uv=t
    else:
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

    m.update()
assert len(scene.objects)==layout['count']-5,len(scene.objects)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(dest/'ez36.glb'),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'EngineExterior.blend'),compress=True,copy=True,relative_remap=False)
