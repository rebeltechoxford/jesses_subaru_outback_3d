"""Inspection copy. No second layer in the installed vehicle or closed case."""
from pathlib import Path
import math,json
import bpy,bmesh
from mathutils import Vector

assert bpy.app.background
ROOT=Path(__file__).resolve().parents[2]
study=json.loads((ROOT/'.work/seam06/seam.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36D | Joint section'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
wanted=['Cast aluminium','Milled deck','Cover alloy','Grey silicone FIPG']
with bpy.data.libraries.load(str(ROOT/'blender/systems/EngineExterior.blend')) as (src,dst):
    dst.materials=['EZ36 / '+name for name in wanted]


def mesh(name,label,side,source,finish,v,f,**info):
    data=bpy.data.meshes.new(name)
    data.from_pydata([Vector(p)*.001 for p in v],[],f)
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    data.materials.append(bpy.data.materials['EZ36 / '+finish])
    for k,x in dict(occurrence=name,part=label,feature=label,phase06=True,
                    groupID='seam',channel=side,confidence='E',drawing=source,
                    finish=data.materials[0].name,**info).items():obj[k]=x
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,name
    assert min(t.calc_area() for t in bm.faces)>1e-15,name
    for t in bm.faces:t.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.55
    bm.to_mesh(data)
    bm.free()
    data.update()
    uv=data.uv_layers.new(name='Seam')
    scale=.019 if 'sealTrack' in info else .13
    for t in data.polygons:
        axis=max(range(3),key=lambda i:abs(t.normal[i]))
        for i in t.loop_indices:
            p=data.vertices[data.loops[i].vertex_index].co
            uv.data[i].uv=(p[(axis+1)%3]/scale,p[(axis+2)%3]/scale)
    data.update()


for piece in study['web']:
    if not piece['mesh']:continue
    source,owner=piece['source'],piece['owner']
    suffix=source.removeprefix('ez.centre.')
    material='Milled deck' if suffix.startswith('machined') else 'Cover alloy' if suffix.startswith('rear') else 'Cast aluminium'
    mesh('seam.'+owner+'.'+suffix,owner+' · '+suffix.replace('.',' '),owner,
         'ME-04340 / ME-03431',material,*piece['mesh'],parentPart=source,
         basis='Section of the installed '+suffix.replace('.',' ')+'. Parting planes estimated.')


# The centerline is offset by the radius to touch the RH split face.
# This is uncompressed stock in the open view, never a closed-case gap.
for key,track in study['traces'].items():
    line=[Vector((.5,y,z)) for y,z in track['points']]
    n=len(line)
    loop=track['closed']
    v=[]
    f=[]
    sides=16
    for i,p in enumerate(line):
        a=line[i-1] if i or loop else p
        b=line[(i+1)%n] if i<n-1 or loop else p
        axis=(b-a).normalized()
        normal=Vector((0,-axis.z,axis.y))
        for j in range(sides):
            t=2*math.pi*j/sides
            v.append(p+Vector((.5*math.cos(t),0,0))+normal*(.5*math.sin(t)))
            if loop or i<n-1:
                start=i*sides
                end=(i+1)%n*sides
                k=(j+1)%sides
                f.append([start+j,start+k,end+k,end+j])
    if not loop:
        f.extend([list(range(sides)),list(reversed(range((n-1)*sides,n*sides)))])
    label={'crown':'Upper run','return':'Rear return'}.get(key,key.replace('.',' · ')+' ring')
    mesh('seam.trace.'+key,label,'RH','ME-03431','Grey silicone FIPG',v,f,sealTrack=key,
         basis='Liquid gasket shown before assembly. Estimated path on the RH land. No compression model.')

assert len(scene.objects)==32
bpy.ops.export_scene.gltf(filepath=str(ROOT/'dist/assets/ez36-seam.glb'),export_format='GLB',
                          export_yup=True,export_extras=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/CaseSeam.blend'),compress=True)
print('Seam',len(scene.objects),'parts')
