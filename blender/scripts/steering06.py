"""Phase 06 steering integration, millimetres in the vehicle frame.
First run under system Python with scripts and .work/motion/lib on PYTHONPATH.
Then run this same file as a background Blender script to package PBR meshes.
"""
import json,sys
from pathlib import Path
from math import pi,cos,sin,tau
root=Path(__file__).resolve().parents[2]
tmp=root/'.work/steering06'
tmp.mkdir(exist_ok=True)
data=tmp/'geometry.json'
if 'bpy' in sys.modules:
    import bpy,bmesh
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='BR | Installed steering'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    mats={}
    names={'Blow':'Moulded intake','Alloy':'Cast aluminium','Zinc':'Plated hardware','Steel':'Pressed steel','Rubber':'Black elastomer','Socket':'Connector polymer','Collar':'Bright steel'}
    with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,out):
        out.materials=['EZ36 / '+v for v in names.values()]
    for k,m in zip(names,out.materials):
        assert m
        mats[k]=m
    for label,col,metal,rough in [('Nylon',(.64,.57,.39),0,.43),('Cap',(.9,.61,.05),0,.42),('Leather',(.036,.039,.044),0,.62),('Lead',(.34,.38,.42),.83,.4)]:
        mat=bpy.data.materials.new(label)
        mat.diffuse_color=(*col,1)
        mat.use_nodes=True
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(*col,1)
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        mats[label]=mat
    for sid,it in json.loads(data.read_text()).items():
        v,f=it.pop('mesh')
        mesh=bpy.data.meshes.new(sid)
        mesh.from_pydata([Vector(x)*.001 for x in v],[],f)
        mesh.update()
        bm=bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,sid
        for face in bm.faces:face.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<.49
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        k=it['finish']
        if k in names:
            uv=mesh.uv_layers.new(name='Grain')
            for face in mesh.polygons:
                ax=max(range(3),key=lambda i:abs(face.normal[i]))
                for i in face.loop_indices:
                    p=mesh.vertices[mesh.loops[i].vertex_index].co
                    uv.data[i].uv=(p[(ax+1)%3]/.055,p[(ax+2)%3]/.055)
        mesh.materials.append(mats[k])
        obj=bpy.data.objects.new(sid,mesh)
        scene.collection.objects.link(obj)
        for key,val in it.items():obj[key]=val
    bpy.ops.export_scene.gltf(filepath=str(tmp/'steering06.glb'),export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/PowerSteering06.blend'),compress=True)
else:
    import numpy as np
    import trimesh
    from scipy.interpolate import CubicSpline
    from passages import M,merge,solid,load,bore,serialize
    X,Y,Z=np.eye(3)
    parts=json.loads((tmp/'rack.json').read_text())
    section='Pump'
    def add(name,obj,finish='Zinc',sku=''):
        k='p06.'+section.lower()+'.'+name.lower().replace(' ','.')
        assert k not in parts and obj.volume()>.0001,k
        drawing='PS-01065' if section=='Pump' else 'PS-01103'
        parts[k]=dict(occurrence=k,part=name,finish=finish,section=section,
            drawing=drawing,catalogue=sku,channel='RH' if section!='Lines' else 'centre',mesh=serialize(obj))
    def block(p,s,r):
        return M.cube(np.array(s)-2*r,True).minkowski_sum(M.sphere(r,12)).translate(p)
    def cyl(p,a,r,h,ri=0,n=40):
        p=np.asarray(p)
        m=bore(p-h*a/2,p+h*a/2,r,n)
        if ri:m-=bore(p-(h+1)*a/2,p+(h+1)*a/2,ri,40)
        return m
    # Register the separate inspection model once at the installed pump.
    # Existing belt, pulley, casting and four bolts are shared in the viewer.
    study=load('dist/assets',['inlet'])
    for key,mat in [('elbow','Alloy'),('bolt','Zinc'),('washer','Zinc'),('seal','Rubber'),('seat','Alloy')]:
        v,f,m=study['ps.inlet.'+key]
        add('Inlet '+key,solid(v,f).translate([59,-193,531]),mat,m.get('sku',''))
    add('Banjo eye',cyl((-164,-461,824),Z,13,16,7),'Steel','34610AJ07A')
    for z in (815,833):
        add('Eye washer '+str(z),cyl((-164,-461,z),Z,12.6,2,7.1),'Zinc')
    add('Eye bolt',cyl((-164,-461,824),Z,6.96,20,3.2)+cyl((-164,-461,838),Z,11,8,n=6))
    section='Reservoir'
    C=np.array([-365,-307,807])
    # Two moulded sections, raised seam and separate fill neck and cap.
    top=block(C+[0,0,13],(79,61,58),9)-block(C+[0,0,9],(74,56,60),7)
    bot=block(C-[0,0,29],(77,59,34),8)-block(C-[0,0,25],(72,54,36),6)
    top-=cyl(C+Z*40,Z,19,15)
    for x,z in [(-16,-25),(24,18)]:
        rad=7.6 if x<0 else 6.4
        title='Suction' if x<0 else 'Return'
        pos=C+[x,-41,z]
        port=cyl(pos,Y,rad,28,rad-2)+cyl(pos-9*Y,Y,rad+.85,2,rad-2)
        if x<0:bot-=cyl(pos,Y,rad,44)
        else:top-=cyl(pos,Y,rad,44)
        add(title+' spigot',port,'Nylon')
        add(title+' spring band',cyl(pos-3*Y,Y,11.3 if x<0 else 8,7,9.57 if x<0 else 6.68),'Steel')
    add('Reservoir shell',top,'Nylon','34630AJ00A')
    add('Reservoir cup',bot,'Nylon')
    add('Reservoir seam',block(C-Z*14,(84,67,5),2)-block(C-Z*14,(73,54,9),4),'Nylon')
    add('Filler neck',cyl(C+Z*49,Z,22,14,19),'Nylon')
    add('Cap gasket',cyl(C+Z*56,Z,22,1.8,19.1),'Rubber')
    ribs=[cyl(C+[26*cos(i*tau/36),26*sin(i*tau/36),62],Z,.94,8,n=12) for i in range(36)]
    add('Reservoir cap',merge([cyl(C+Z*62,Z,26.3,11),block(C+Z*68,(58,10,6),2)]+ribs),'Cap','34631AG00A')
    for i in [-1,1]:
        add('Level mark '+str(i),block(C+[i*11,-30,14],(2.4,3,47),1),'Nylon')
    # Two arms carry the bottle to the RH inner panel. Survey required.
    for i,(y,x1,y1,z1) in enumerate([(-321,-438,-276,725),(-291,-435,-263,748)]):
        pos=np.array([-413,y,790])
        foot=np.array([x1,y1,z1])
        arm=block((-405,y,790),(26,14,6),2)+cyl(pos,Z,9,6)
        arm-=cyl(pos,Z,3.35,12)
        add('Tank mounting ear '+str(i+1),arm,'Nylon')
        add('Tank bolt '+str(i+1),cyl(pos+Z*6,Z,5.75,5,n=6)+cyl(pos-Z*2,Z,3,14)+cyl(pos+Z*3,Z,7,.99))
        add('Mounting stay '+str(i+1),bore(pos-Z*8,foot,5.5)+cyl(pos-Z*6,Z,8,6)-cyl(pos-Z*5,Z,3.35,13),'Steel')
    section='Lines'
    def line(name,ps,r,sku,inner,mat='Rubber'):
        p=np.asarray(ps,float)
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        c=CubicSpline(t,p,bc_type='natural')
        ts=np.linspace(0,t[-1],int(t[-1]/3)+1)
        rows=[];u=Z
        for point,w in zip(c(ts),c(ts,1)):
            w=w/np.linalg.norm(w)
            u=u-w*(u@w);u=u/np.linalg.norm(u)
            v=np.cross(w,u)
            rows.extend([point+(u*cos(i*tau/24)+v*sin(i*tau/24))*radius for radius in (r,inner) for i in range(24)])
        faces=[]
        def join(a,b):
            for i in range(24):
                j=(i+1)%24
                faces.extend([(a+i,b+i,b+j),(a+i,b+j,a+j)])
        for k in range(0,len(rows)-48,48):
            join(k,k+48);join(k+72,k+24)
        join(24,0);join(len(rows)-48,len(rows)-24)
        obj=trimesh.Trimesh(rows,faces)
        obj.fix_normals()
        add(name,solid(obj.vertices,obj.faces),mat,sku)
    line('Suction hose',[[-235,-439,834],[-251,-439,834],[-272,-403,796],[-302,-340,783],[-339,-360,777],[-369,-380,780],[-381,-370,782],[-381,-343,782]],9.6,'34611AJ04A',7.1)
    add('Inlet clamp',cyl((-240,-439,834),X,11,7,9.54),'Steel')
    line('Pressure hose',[[-164,-452,824],[-164,-439,824],[-155,-430,839],[-104,-429,893],[-68,-399,929],[4,-327,935],[76,-255,941],[112,-219,941],[148,-183,923],[184,-111,851],[208,-93,815],[220,-93,743],[232,-57,707],[250,-21,671],[250,-21,599],[250,-9,563],[250,27,527],[238,63,491],[238,99,455],[252,123,438],[259,146,436],[259,177,436]],7.3,'34610AJ07A',4.1)
    line('Return hose',[[-341,-343,825],[-341,-366,825],[-314,-351,881],[-290,-303,935],[-236,-249,935],[-128,-159,935],[-20,-51,935],[34,3,935],[88,57,905],[142,75,851],[160,75,797],[208,75,743],[256,81,689],[280,117,635],[280,117,527],[280,120,484],[265,137,462],[259,155,459],[259,177,459]],6.7,'34611AJ05A',4.9)
    for tag,r,z in [('Pressure',7.3,436),('Return',6.7,459)]:
        add(tag+' crimp',cyl((259,166,z),Y,r+2.1,20,r-.05),'Collar')
    bridge=block((259,166,447.5),(15,8,31),2)
    for z,r in [(436,9.4),(459,8.8)]:
        bridge-=cyl((259,166,z),Y,r,30)
    add('Pipe retaining bridge',bridge,'Zinc')
    for it in parts.values():
        it.update(groupID='cabin' if it['section']=='Cabin' else 'steering',confidence='E',basis='Factory layout. Installed shape, dimensions and finish estimated.')
    data.write_text(json.dumps(parts,separators=(',',':')))
    print(len(parts),'installed steering meshes')
