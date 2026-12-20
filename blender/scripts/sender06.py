"""Build the installed E11 pack. Run under system Python, then Blender 4.5."""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
work=ROOT/'.work/sender06'
work.mkdir(exist_ok=True,parents=True)
route=json.loads((ROOT/'dist/e11-route.json').read_text())

if 'bpy' not in sys.modules:
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    # Tile around the conductor and along its length. GOr is a continuous
    # tracer. The covered section has a subdued tape overlap, not bare copper.
    y,x=np.indices((512,512))/512.
    rng=np.random.default_rng(1106)
    for prefix in ['wire','wrap']:
        grain=gaussian_filter(rng.standard_normal(x.shape),1.4,mode='wrap')
        if prefix=='wire':
            t=np.minimum(x,1-x)
            rgb=np.where((t<.047)[...,None],[248,125,42],[16,101,62])
            h=.16*grain+.07*np.exp(-(t/.045)**2)
            rough=123+grain*17
        else:
            seam=(2*y+x)%1
            rgb=np.asarray([36,39,42])*(1.0-.20*np.exp(-seam/.035))[...,None]
            h=.24*grain+.54*seam
            rough=148+grain*30+12*seam
        dy,dx=[(np.roll(h,-1,i)-np.roll(h,1,i))*.55 for i in (0,1)]
        norm=np.stack([-dx,dy,np.ones_like(x)],axis=-1)
        norm/=np.linalg.norm(norm,axis=2,keepdims=True)
        for suffix,values in [('Color',rgb+grain[...,None]*6),('Normal',(norm+1)*127.5),
                ('ORM',np.stack([np.full_like(x,255),rough,np.zeros_like(x)],axis=-1))]:
            Image.fromarray(np.rint(values).clip(0,255).astype('uint8')).save(work/(prefix+suffix+'.png'))
    sys.exit()

import bpy,bmesh
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='BR | E11 engine harness'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
origin=np.asarray(json.loads((ROOT/'engine-report.json').read_text())['crankMM'])
def material(key,name,color,metal,rough):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*color,1)
    nodes=m.node_tree.nodes
    p=nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if key in ['wrap','wire']:
        def link(a,b):m.node_tree.links.new(a,b)
        def tex(s,y):
            n=nodes.new('ShaderNodeTexImage')
            n.location=(-820,y)
            n.image=bpy.data.images.load(str(work/(key+s+'.png')))
            if s!='Color':n.image.colorspace_settings.name='Non-Color'
            n.image.pack()
            return n.outputs[0]
        link(tex('Color',420),p.inputs['Base Color'])
        split=nodes.new('ShaderNodeSeparateColor')
        split.location=(-470,120)
        link(tex('ORM',110),split.inputs[0])
        link(split.outputs[1],p.inputs['Roughness'])
        link(split.outputs[2],p.inputs['Metallic'])
        normal=nodes.new('ShaderNodeNormalMap')
        normal.location=(-435,-240)
        link(tex('Normal',-215),normal.inputs['Color'])
        link(normal.outputs[0],p.inputs['Normal'])
    return m

def add(key,title,geometry,finish,color,metal,rough,along=None):
    v,f=geometry
    mesh=bpy.data.meshes.new(title)
    mesh.from_pydata(((np.array(v)+origin)*.001).tolist(),[],np.array(f).tolist())
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,key
    bm.free()
    if along is not None:
        uv=mesh.uv_layers.new(name='Harness')
        for face in mesh.polygons:
            ring=np.array(face.vertices)//32
            j=np.array(face.vertices)%32
            u=j/32.
            if j.max()-j.min()>16:u[u==0]=1
            # The annular end has distinct inner and outer radii at the
            # same station. A longitudinal projection would collapse it.
            cap=len(set(ring % (len(along)//2 if key=='wrap' else len(along))))==1
            face.use_smooth=not cap
            for i,a,x,r in zip(face.loop_indices,j,u,ring):
                theta=a*np.pi/16
                radius=.158 if key=='wrap' and r>=len(along)//2 else .42
                uv.data[i].uv=(.5+radius*np.cos(theta),.5+radius*np.sin(theta)) if cap else (x,along[r])
    mesh.materials.append(material(key,finish,color,metal,rough))
    obj=bpy.data.objects.new('E11 · '+title,mesh)
    scene.collection.objects.link(obj)
    for prop,val in dict(occurrence='p06.e11.'+key,part=title,groupID='wiring',channel='RH',
        section='Oil pressure switch',drawing='ME-04149 · WI-173 · WI-247',finish=finish,
        confidence='E',basis='Factory connector and circuit. Estimated route, profile and finish.').items():obj[prop]=val

def tube(points,normals,r,inner=0):
    tangent=np.gradient(points,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    b=np.cross(tangent,normals)
    a=np.arange(32)[:,None]*np.pi/16
    unit=normals[:,None,:]*np.cos(a)+b[:,None,:]*np.sin(a)
    verts=(points[:,None,:]+r*unit).reshape((-1,3))
    faces=[]
    for i in range(len(points)-1):
        for j in range(32):
            x,y=i*32+j,i*32+(j+1)%32
            faces.extend([[x,y,y+32],[x,y+32,x+32]])
    end=len(verts)-32
    if inner:
        n=len(verts)
        verts=np.vstack([verts,(points[:,None,:]+inner*unit).reshape((-1,3))])
        faces.extend([[z+n,y+n,x+n] for x,y,z in faces])
        for j in range(32):
            k=(j+1)%32
            faces.extend([[j,j+n,k+n],[j,k+n,k],[end+j,end+k,end+k+n],[end+j,end+k+n,end+j+n]])
    else:
        for j in range(1,31):faces.extend([[0,j+1,j],[end,end+j,end+j+1]])
    return verts,faces

sample=json.loads((ROOT/'dist/e11.json').read_text())['meshes']
add('sleeve','E11 connector',sample['Natural sleeve'],'Natural nylon',(.74,.69,.56),0,.47)
add('terminal','E11 female terminal',sample['Tin receptacle'],'Tin plated brass',(.56,.61,.65),.85,.3)
add('copper','E11 conductor at crimp',tube(np.array([[-209.,-166,-122.1],[-205.,-166,-122.1]]),np.array([[0,-1,0],[0,-1,0]]),.46),'Copper',(.75,.26,.08),.9,.3)
add('clip','Rocker cover loom clip',route['clipMesh'],'Black nylon',(.019,.021,.023),0,.6)
p=np.array(route['pointsMM'])
normals=np.array(route['normals'])
length=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
i=route['sleeveStartIndex']
add('wire','E11 pressure lead · GOr',tube(p,normals,route['diameterMM']/2),'GOr insulation',(.02,.2,.06),0,.48,length/13)
add('wrap','RH loom wrap',tube(p[i:],normals[i:],route['sleeveDiameterMM']/2,1.05),'Harness tape',(.024,.026,.030),0,.58,np.tile(length[i:]/22,2))
bpy.ops.export_scene.gltf(filepath=str(work/'sender06.glb'),export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/Sender06.blend'),compress=True)
