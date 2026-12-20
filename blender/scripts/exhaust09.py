"""Phase 09 generator, millimetres in the vehicle frame.
First run under system Python with scripts and .work/motion/lib on PYTHONPATH.
Then run this same file as a background Blender script to package PBR meshes.
"""
import json,sys
from pathlib import Path
from math import pi,cos,sin,tau
root=Path(__file__).resolve().parents[2]
tmp=root/'.work/exhaust09'
tmp.mkdir(exist_ok=True)
data=tmp/'geometry.json'
if 'bpy' in sys.modules:
    import bpy,bmesh
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='BR | Phase 09 rear exhaust'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    mats={}
    names={'Blow':'Moulded intake','Alloy':'Cast aluminium','Zinc':'Plated hardware','Steel':'Pressed steel','Rubber':'Black elastomer','Socket':'Connector polymer','Collar':'Bright steel'}
    with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,out):
        out.materials=['EZ36 / '+v for v in names.values()]
    for k,m in zip(names,out.materials):
        assert m
        mats[k]=m
    with bpy.data.libraries.load(str(root/'blender/systems/FrontExhaust.blend')) as (src,out):
        out.materials=['H6 / Stamped heat shield','BR | Flange plate']
    for k,m in zip(('Stamping','Plate'),out.materials):
        assert m
        names[k]=k
        mats[k]=m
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
    bpy.ops.export_scene.gltf(filepath=str(tmp/'exhaust09.glb'),export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/Exhaust09.blend'),compress=True)
else:
    import numpy as np
    from passages import M,pipe,bore,solid,load,serialize,merge
    from manifold3d import CrossSection
    parts={}
    def add(name,m,finish='Blow',tag=None):
        sid='p09.'+group+'.'+(tag or name.lower().replace(' ','.'))
        assert sid not in parts
        # Retain the connected body after trimming joint faces.
        m=max(m.decompose(),key=lambda o:o.volume()).simplify(.018)
        assert m.volume()>.01 and m.status().name=='NoError',sid
        parts[sid]=dict(occurrence=sid,part=name,groupID="exhaust",section=group,channel='centre',confidence='E',
                        finish=finish,drawing=source,basis='H6DO layout reconstruction. Dimensions and placement estimated.',mesh=serialize(m))
    def block(p,s,r=0):
        m=M.cube(np.array(s)-2*r,True)
        if r:m=m.minkowski_sum(M.sphere(r,12))
        return m.translate(p)
    def cyl(p,a,r,h,ri=0,n=32):
        p=np.array(p)
        m=bore(p-h*a/2,p+h*a/2,r,n)
        if ri:m=m-bore(p-(h+2)*a/2,p+(h+2)*a/2,ri,n)
        return m
    X,Y,Z=np.eye(3)
    def tube(pts,r,n=12):
        p=np.array(pts,dtype=float)
        return merge([bore(a,b,r,n) for a,b in zip(p,p[1:])]+[M.sphere(r,n).translate(c) for c in p[1:-1]])
    source='EX-02587, EX-02541, EX-02542'
    epb=load('dist/assets',['epb'])
    retired=[]
    def original(key):
        key='epb.H6.'+key
        retired.append(key)
        return solid(*epb[key][:2])
    def shrink(m,p,f):
        return m.translate(-np.array(p)).scale(f).translate(p)
    group='resonator'
    case=original('chamber')
    # Preserve the outer stations and structural welds. Provide a continuous
    # expansion volume and staggered perforations through the existing pipe.
    case-=cyl((0,1584,334),Y,49.27,400,n=61)
    for j in [-1,1]:
        case-=cyl((0,1584+211.7*j,334),Y,44.18,30,n=61)
    add('Chamber jacket',case,'Steel')
    center=original('centre.pipe')
    holes=[]
    for i in range(12):
        p=np.array([0,1416+30*i,334])
        for j in range(4):
            a=pi*(j+.19*i)/4
            holes.append(cyl(p,np.array([cos(a),0,sin(a)]),3.5,70,n=12))
    center-=merge(holes)
    group='junction'
    blockY=original('collector')
    cavity=bore([0,2900,276],[0,2950,270],24)
    for s in [-1,1]:cavity+=bore([0,2950,270],[s*60,2966,267],22)
    add('Hollow Y junction',blockY-cavity,'Steel')
    group='resonator'
    add('Perforated centre pipe',center-cavity,'Steel')
    for s,side in [(1,'left'),(-1,'right')]:
        def item(name,m,mat='Steel'):
            add(side+' '+name,m,mat)
        def old(name):return original(side+'.'+name)
        group=side+' muffler'
        branch=old('branch')
        outlet=old('outlet')
        item('branch',branch-cavity)
        item('tail pipe',outlet,'Collar')
        # Bore the end plates with the swept entry and exit profiles.
        shell=old('muffler')
        inside=shrink(shell,(s*482,3331,357),(.981,.982,.973))
        entry=tube([(s*451,3150,259),(s*465,3190,281),(s*470,3233,333)],28,32)
        exit=tube([(s*538,3448,364),(s*547,3481,374),(s*579,3502,373)],28.5,32)
        item('pressed shell',shell-inside-entry-exit)
        for j,y in enumerate([3217,3440]):
            item('rolled seam '+str(j),old('roll.'+str(j))-shrink(shell,(s*482,3331,357),(.997,1.03,.997))-entry-exit,'Collar')
        # Two communicating bulkheads. The factory diagram shows complete
        # muffler assemblies only. Port counts and positions are illustrative.
        for j,y in enumerate([3273,3386]):
            plate=inside ^ block((s*482,y,357),(300,1.8,200))
            plate-=cyl((s*(450+j*60),y,357),Y,27,10)
            for z in [-39,39]:
                for x in range(430,551,20):plate-=cyl((s*x,y,357+z),Y,4,10,n=16)
            item('perforated baffle '+str(j+1),plate)
        group='joints'
        a=np.array((s*442,3120,255))
        u=np.array((s*.34,.94,.03));u/=np.linalg.norm(u)
        for j in [-1,1]:
            item('joint face '+str(j),cyl(a+j*u*4.4,u,33,7,26)-branch)
            retired.append('epb.H6.'+side+'.flange.'+str(j))
        item('flange gasket',cyl(a,u,32,1.8,26)-branch,'Zinc')
    group='hangers'
    # Two per muffler, plus the single rear-pipe support.
    for key,s,x,y,z,h in [('left inner',1,342,3260,365,674),('left outer',1,622,3410,365,430),
                           ('right inner',-1,342,3260,365,674),('right outer',-1,622,3410,365,430),
                           ('pipe',1,125,2860,284,363)]:
        p=np.array([s*x,y,z],float)
        link=block(p+Z*20,(33,21,72),8)
        for dz in [0,40]:link-=cyl(p+Z*dz,Y,5.9,34)
        link-=cyl(p+Z*20,Y,7,34)
        add(key+' cushion',link,'Rubber')
        edge=(578 if x>500 else 379) if key!='pipe' else 59
        add(key+' hanger',tube([(s*edge,y+22,z),(s*x,y+22,z),(s*x,y-18,z)],6,20),'Steel')
        anchor=[(s*x,y-21,h)]
        if x==622:anchor.extend([(s*685,y-21,h),(s*685,y-21,674)])
        if key=='pipe':anchor.append((x,2948,h))
        add(key+' support',tube([(s*x,y+18,z+40),(s*x,y-21,z+40)]+anchor,6,20),'Zinc')
    group='front protection'
    source='EX-02587 and front pipe protector study'
    front=load('dist/assets',['upstream'])
    for key in ('h6.LH.converter.upper','h6.RH.converter.upper','h6.joint.hanger.upstand'):
        v,f,_=front[key]
        v=v.copy()
        x,y,z=v.T
        if 'hanger' in key:
            x+=61
            add('Offset hanger upstand',solid(v,f),'Plate')
        else:
            # A small local relief at the transfer bridge avoids pressing the
            # whole guard inward against the converter shell and welds.
            relief=block((np.sign(x.mean())*83,430,409),(14,18,32),3)
            add(key[3:5]+' upper catalyst protector',solid(v,f)-relief,'Stamping')
        retired.append(key)
    (tmp/'retire.json').write_text(json.dumps(retired))
    data.write_text(json.dumps(parts,separators=(',',':')))
    print(len(parts),'parts')
