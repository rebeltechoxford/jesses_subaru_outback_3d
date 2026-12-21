"""Isolated engineering preview. Never overwrite the installed source."""
import sys,bpy,bmesh,json,math
import numpy as np
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
pipe='--pipe' in sys.argv
work=root/('.work/pipe06' if pipe else '.work/egr06')
layout=json.loads((work/('pipe.json' if pipe else 'egr.json')).read_text())
assert bpy.app.background and len(layout)==(67 if pipe else 40)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | EGR tube and seats' if pipe else 'EZ36D | E18 and EGR stepper'
with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,dst):
    dst.materials=sorted({'EZ36 / '+v['mat'] for v in layout.values() if not v['mat'].startswith('Wire ') and v['mat'] not in ('Heat steel','Weld steel')})
def color(name,base,stripe=None):
    m=bpy.data.materials['EZ36 / Connector polymer'].copy()
    m.name='EZ36 / '+name
    m.diffuse_color=(*base,1)
    mat=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    img=bpy.data.images.new(name+' grain',width=256,height=256,alpha=False)
    rng=np.random.default_rng(25520)
    data=np.ones((256,256,4),dtype=np.float32)
    data[:,:,:3]=base
    if stripe:data[:,101:155,:3]=stripe
    data[:,:,:3]*=rng.uniform(.95,1.05,(256,256,1))
    img.pixels.foreach_set(data.ravel())
    img.update()
    img.pack()
    mat.inputs['Base Color'].links[0].from_node.image=img
black=(.075,.08,.092)
white=(.85,.84,.78)
blue=(.06,.26,.73)
yellow=(.94,.75,.11)
color('Wire BL',black,blue)
color('Wire YL',yellow,blue)
color('Wire BOr',black,(.96,.40,.08))
color('Wire YR',yellow,(.84,.08,.06))
color('Wire Y',yellow)
color('Wire charcoal',(.18,.19,.21))
if pipe:
    from mathutils import Matrix
    params=json.loads((work/'frame.json').read_text())
    inverse=Matrix(params['turn']).transposed()
    base=Vector(params['base'])
    for name,rgb in [('Heat steel',(.76,.615,.43)),('Weld steel',(.44,.30,.21))]:
        m=bpy.data.materials['EZ36 / Bright steel'].copy()
        m.name='EZ36 / '+name
        m.diffuse_color=(*rgb,1)
        nodes=m.node_tree.nodes
        socket=next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
        tex=socket.links[0].from_node
        image=tex.image.copy()
        tex.image=image
        a=np.array(image.pixels[:],dtype=np.float32).reshape((-1,4))
        a[:,:3]*=rgb
        image.pixels.foreach_set(a.ravel())
        image.update()
        image.pack()
origin=Vector((141,246,191))
right=Vector((math.sin(math.pi/3),0,.5))
for key,r in layout.items():
    m=bpy.data.meshes.new(r['label'])
    o=bpy.data.objects.new(r['label'],m)
    scene.collection.objects.link(o)
    o['occurrence']=key
    o['part']=r['label']
    o['studyRole']=r['role']
    o['confidence']='E'
    o['drawing']='FU-04653 / FU-02133 / FU-04674 / WI-25520'
    mat=bpy.data.materials['EZ36 / '+r['mat']]
    m.materials.append(mat)
    v,f=r['mesh']
    m.from_pydata([tuple(s*.001 for s in p) for p in v],[],f)
    bm=bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),key
    for face in bm.faces:face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.5
    bm.to_mesh(m);bm.free()
    m.update()
    uv=m.uv_layers.new(name='EGR')
    stripe='.wire.' in key
    if stripe:
        i=int(key[-1])-1
        x,y=4.2*(1-i%3),249+(2.1 if i<3 else -2.1)
        def angle(p):
            v=p.co*1000
            if pipe:v=Vector((141,218,191))+inverse@(v-base)
            return (.73+math.atan2(v.y-y,(v-origin).dot(right)-x)/(2*math.pi))%1
        angles=[angle(p) for p in m.vertices]
    for face in m.polygons:
        if stripe:seam=np.ptp([angles[i] for i in face.vertices])>.5
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        for j,idx in zip(face.loop_indices,face.vertices):
            p=m.vertices[idx].co
            if stripe:uv.data[j].uv=(angles[idx]+int(seam and angles[idx]<.5),p.z/.012)
            else:uv.data[j].uv=(p[(axis+1)%3]/.03,p[(axis+2)%3]/.03)
        a,b,c=[uv.data[i].uv.copy() for i in face.loop_indices]
        if abs((b-a).cross(c-a))<1.e-8:
            for j,t in zip(face.loop_indices,[(0,0),(.03,0),(.03,.05)]):uv.data[j].uv=t
    m.update()
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str((work/'pipe06.glb' if pipe else root/'dist/assets/egr06.glb')),use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
if pipe:
    for o in scene.objects:
        if o.get('studyRole')=='host':o.hide_set(True)
aim=Vector((.62,1,.46) if pipe else (-.46,1,.58))
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        region=space.region_3d
        region.view_rotation=(-aim).to_track_quat('-Z','Y')
        region.view_distance=.39 if pipe else .21
        region.view_location=(.173,.225,.166) if pipe else (.141,.251,.218)
        region.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(work/('Pipe.blend' if pipe else 'EGR.blend')),compress=True)
