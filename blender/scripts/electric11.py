"""Phase 11 generator, millimetres in the vehicle frame.
First run under system Python with scripts and .work/motion/lib on PYTHONPATH.
Then run this same file as a background Blender script to package PBR meshes.
"""
import json,sys
from pathlib import Path
from math import pi,cos,sin,tau
root=Path(__file__).resolve().parents[2]
tmp=root/'.work/electric11'
tmp.mkdir(exist_ok=True)
data=tmp/'geometry.json'
if 'bpy' in sys.modules:
    import bpy,bmesh
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='BR | Phase 11 electrical'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    mats={}
    names={'Blow':'Moulded intake','Alloy':'Cast aluminium','Zinc':'Plated hardware','Steel':'Pressed steel','Rubber':'Black elastomer','Socket':'Connector polymer','Collar':'Bright steel'}
    with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,out):
        out.materials=['EZ36 / '+v for v in names.values()]
    for k,m in zip(names,out.materials):
        assert m
        mats[k]=m
    for label,col,metal,rough in [('Pale nylon',(.77,.7,.53),0,.44),('Copper',(.80,.32,.105),.93,.31),('Positive',(.71,.018,.014),0,.37),('Amber',(.94,.41,.044),.06,.29),('Blade',(.14,.24,.58),0,.31),('Grey',(.45,.45,.43),0,.34),('Lead',(.24,.25,.29),.78,.41),('Clip',(.16,.43,.31),.08,.32),('Safety tab',(.83,.18,.04),.05,.4),('Vapor',(.095,.125,.13),.15,.57)]:
        mat=bpy.data.materials.new(label)
        mat.diffuse_color=(*col,1)
        mat.use_nodes=True
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(*col,1)
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        mats[label]=mat
    for k,c in {'Brown':(.29,.082,.027),'Green':(.03,.42,.14),'Clear':(.74,.73,.65),'Fuse red':(.69,.035,.022)}.items():
        m=mats['Blade'].copy()
        m.name=k
        m.diffuse_color=(*c,1)
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*c,1)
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
    bpy.ops.export_scene.gltf(filepath=str(tmp/'electric11.glb'),export_extras=True,export_yup=True,export_format='GLB')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active
            s.overlay.show_overlays=False
            s.shading.color_type='MATERIAL'
            s.region_3d.view_location=(.456,-.415,.851)
            s.region_3d.view_distance=.51
            s.region_3d.view_rotation=Vector((-.5,.9,-1.6)).to_track_quat('-Z','Y')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/Electric11.blend'),compress=True)
else:
    import numpy as np
    from passages import M,bore,solid,load,serialize,merge
    from manifold3d import CrossSection
    parts={}
    def add(name,m,finish='Blow',tag=None):
        sid='p11.'+group+'.'+(tag or name.lower().replace(' ','.'))
        assert sid not in parts
        m=m.simplify(.001)
        assert m.volume()>.01 and m.status().name=='NoError',sid
        parts[sid]=dict(occurrence=sid,part=name,groupID=group,channel='LH' if name.startswith('LH ') else 'RH' if name.startswith('RH ') else 'centre',confidence='E',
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
    def line(label,pts,r=4,finish='Rubber'):
        add(label,tube(pts,r),finish)
        parts['p11.'+group+'.'+label.lower().replace(' ','.')]['wireMM']=np.asarray(pts).tolist()
    group='electrical'
    source='WI-15, WI-72, WI-215 · Battery'
    def batt(x,y,z):return np.array((468+x,-480+y,z))
    from battery25 import donor_components
    fit=donor_components()
    # Interstate MT-25 top-post fitment, height includes both lead posts.
    length,width,height=np.array([9+1/16,6+7/8,8])*25.4
    cradle=block(batt(0,0,716),(201,248,8),3)
    for j in [-1,1]:cradle-=cyl(batt(j*94,0,716),Z,3.5,15)
    add('LH battery cradle',cradle,'Steel')
    body=fit('case',batt(0,0,801.5),(166,218,163))
    for j in [-1,1]:
        body+=fit('foot',batt(j*84,0,727),(6,206,11))
        for x in [-54,54]:body+=block(batt(x,j*110,798),(12,6,115),2)
    add('Battery case',body,'Blow')
    add('Battery lid',fit('lid',batt(0,0,891.5),(width,length,17)),'Socket')
    add('Vent carrier',fit('cover',batt(-39,0,901.75),(43,216,3.5)),'Vapor')
    for i in range(6):
        p=batt(-39,(i-2.5)*35,906)
        add('Cell vent '+str(i+1),fit('cap',p,(23,23,5))-block(p+Z*2,(17,3,2.8)),'Socket')
    # Polarity is left positive from the long face nearest the posts.
    for j,sign in [(-1,'Positive'),(1,'Negative')]:
        p=batt(42,j*86,904)
        diam=19.5 if j<0 else 17.9
        add(sign+' shoulder',fit('base',p-Z*2,(34,34,4)),'Positive' if j<0 else 'Vapor')
        add(sign+' post',fit(sign.lower(),p+Z*9.6,(diam,diam,height-184)),'Lead')
        badge=batt(43,j*56,900.65)
        glyph=block(badge,(2.8,14,1.3),.4)
        if j<0:glyph+=block(badge,(14,2.8,1.3),.4)
        add(sign+' polarity',glyph,'Positive' if j<0 else 'Pale nylon')
        collar=cyl(p+Z*8,Z,14,13,diam/2+.1)+block(p+[18,0,8],(13,14,12),2)
        collar-=block(p+[17,0,8],(16,1.5,18))
        collar-=cyl(p+[18,0,8],Y,3.1,38)
        add(sign+' terminal clamp',collar,'Zinc')
        add(sign+' pinch bolt',cyl(p+[18,0,8],Y,3,25)+cyl(p+[18,10,8],Y,5,5,0,6),'Steel')
        add(sign+' pinch nut',cyl(p+[18,-9.5,8],Y,5.6,5,3.6,6),'Zinc')
        add(sign+' cable lug',block(p+[29.5,0,8],(10,18,8),2),'Copper')
        q=batt(j*94,0,814)
        add('Stay hook '+sign,cyl(q+Z*2,Z,3,199),'Zinc')
        add('Stay nut '+sign,cyl(q+Z*98.5,Z,6,6,3.6,6),'Steel')
    add('Positive boot',block(batt(50,-86,915),(52,42,28),5)-block(batt(54,-86,912),(58,36,28),3),'Positive')
    hold=block(batt(0,0,906.5),(198,10,6),2)
    for x in [-72,34]:hold+=block(batt(x,0,902),(17,10,4),1)
    for j in [-1,1]:hold-=cyl(batt(j*94,0,906.5),Z,3.3,12)
    add('Hold down strap',hold,'Steel')
    # Turn the long case and both clamps as a unit. LH is +X and aft is +Y.
    for key,row in parts.items():
        if key.endswith('cradle'):
            row['mesh'][0]=(np.array(row['mesh'][0])+Z*18).tolist()
            continue
        v,f=row['mesh']
        row['mesh']=[((np.array(v)-batt(0,0,0))*[-1,-1,1]+batt(0,0,18)).tolist(),f]
    # Main box positions transcribed from WI-25393, x is LH and y aft.
    def mb(u,v,h=887):return np.array([415+(v-670)*.119,-207+(u-609)*.278,h])
    add('LH main fuse box',block(mb(609,670,870),(116,179,34),4),'Socket')
    add('Main box cover',block(mb(609,670,903),(120,183,40),5)-block(mb(609,670,898),(117,180,43),4)-block((414,-298,897),(20,13,27),1)-block((366,-298,907),(16,14,40),1))
    source='WI-15 · WI-25393'
    mf=[(1,843,354),(2,843,389)]+[(i,782,749+(i-3)*35) for i in range(3,10)]+[(10,796,1050)]+[(i,590,451+(i-11)*36) for i in range(11,20)]+[(20,446,343),(21,843,551),(22,843,586),(23,803,254),(24,766,254),(25,765,375),(26,765,411),(27,671,758),(28,671,795),(29,671,832),(30,746,1095),(31,709,1095),(32,532,249),(33,495,249),(34,514,698),(35,514,737),(36,838,1095),(37,560,1090),(38,427,249),(39,370,585)]
    ratings=json.loads((root/'electrical-ratings.json').read_text())
    def fuse(label,p,sz,i):
        box='F' if label.startswith('Cabin') else 'M' if label.startswith('Main') else 'S'
        amp=ratings[box][i-1]
        if amp is None:
            add(label,block(p,sz,.72)-block(np.array(p)+([0,3,0] if box=='F' else [0,0,3]),np.array(sz)-1.6,.4),'Socket')
            return
        color={7.5:'Brown',10:'Fuse red',15:'Blade',20:'Amber',25:'Clear',30:'Green'}.get(amp,'Pale nylon')
        add(label,block(p,sz,.72),color if box!='S' else 'Grey')
    for i,u,v in mf:
        fuse('Main box fuse '+str(i),mb(u,v,894),(3.5,13,14) if i not in [10,23,24,30,31,32,33,36,37,38] else (8,6,14),i)
    for i,(u,v) in enumerate([(671,545),(484,473),(484,556),(866,748),(866,829),(866,911),(866,992),(590,392),(569,805),(484,805),(552,948),(467,948)],2):
        fuse('Slow blow link '+str(i),mb(u,v,897),(7.5,17,20) if i!=2 else (13,17,20),i)
    for nm,u,v in [('Horn',606,283),('Low beam',691,283),('High beam',778,483),('Tail illumination',484,640),('Power window',691,653),('Rear defogger',824,664),('Wiper',662,922),('Front fog',628,1063)]:
        wide=nm in ('Tail illumination','High beam','Power window','Rear defogger')
        w,l=(7,29) if wide else (13,18)
        if nm=='Wiper':w,l=14,31
        center=mb(u,v,901)
        item=block(center,(w,l,28),1.1)+block(center+[0,0,-11],(w+.5,l+.5,2.8),.6)
        item-=block(center+[0,0,14],(w-2,l-3,1.3),.35)
        add(nm+' relay',item,'Socket')
    add('Main fusible link',block(mb(370,746,896),(10.6,17,18),2),'Pale nylon')
    for v,nm in [(665,'Battery'),(828,'Generator')]:
        add(nm+' supply stud',cyl(mb(370,v,898),Z,4,22,0,6),'Zinc')
    add('LH auxiliary relay carrier',block((433,-68,865),(73,49,26),4),'Socket')
    add('LH main fan relay',block((418,-67,890),(24,27,24),2),'Vapor')
    add('LH daytime running light relay',block((451,-76,890),(24,20,24),2),'Vapor')
    add('LH auxiliary relay cover',block((433,-68,892),(78,54,35),4)-block((433,-68,888),(75,51,38),4))
    source='WI-215 · WI-25594 · B14'
    def st(x,y,z):return np.array([185+x,y,636+z])
    add('Starter motor yoke',cyl(st(0,46,0),Y,37,98,32),'Steel')
    add('Starter end plate',cyl(st(0,101,0),Y,36,12,6),'Alloy')
    add('Starter armature shaft',cyl(st(0,25,0),Y,5.8,171),'Collar')
    add('Starter commutator',cyl(st(0,82,0),Y,18,19,6),'Copper')
    add('Starter laminated core',cyl(st(0,37,0),Y,17.15,67,5.8),'Steel')
    for i in range(12):
        radial=cos(i*pi/6)*X+sin(i*pi/6)*Z
        add('Armature coil '+str(i+1),cyl(st(0,37,0)+radial*23,Y,5.85,67),'Copper')
    for i in (-1,1):
        add('Starter carbon brush '+str(i),block(st(23*i,82,0),(10,10,10),1),'Vapor')
        line('Starter braid '+str(i),[st(28*i,82,0),st(30*i,88,0),st(30*i,97,0)],1.8,'Copper')
    add('Starter nose casting',cyl(st(0,-18,0),Y,33,30,7)+block(st(-32,-15,0),(36,14,36),5),'Alloy')
    add('Starter drive clutch',cyl(st(0,-44,0),Y,17,21,6),'Zinc')
    add('Starter solenoid',cyl(st(0,39,54),Y,18,72),'Zinc')
    add('Solenoid mounting lug',block(st(0,21,40),(23,27,17),3)-cyl(st(0,46,0),Y,37,98)-cyl(st(0,39,54),Y,18,72),'Alloy')
    add('Starter solenoid cap',cyl(st(0,83,54),Y,17,16),'Socket')
    add('Motor B stud',cyl(st(0,98,49),Y,5,14),'Copper')
    add('B14 starter terminal',block(st(0,97,63),(10,13,8),1),'Socket')
    source='WI-241, WI-242 · WI-25613'
    def controller(label,pos,sz,connectors):
        x,y,z=pos
        w,d,h=sz
        add(label,block(pos,sz,4),'Alloy' if 'BIU' not in label else 'Socket')
        for j in range(6):
            add(label+' fin '+str(j),block((x+(j-2.5)*w*.143,y-d/2-2,z),(5,4,h*.81),1),'Alloy')
        for j,(name,count) in enumerate(connectors):
            p=np.array([x,y+d/2+12,z+(j-(len(connectors)-1)*.5)*(h/len(connectors))])
            add(name+' '+str(count)+' way plug',block(p,(64,24,23),3),'Pale nylon')
            add(name+' lock',block(p+Z*12.5,(23,17,4),1),'Grey')
            # H6 connector faces, WI-25520. Preserve the keyed voids on all four rows.
            rows={'B134':['1111111','1111111111','1111111111','1111100011'],
                  'B135':['11011111','111111111111','111100110011','111100110011'],
                  'B136':['1111011','1111111111','11111111111','11100011111'],
                  'B137':['1111111','1111111111','1111110011','1100110011']}
            if name in rows:
                contacts=[cyl(p+[(i-(len(r)-1)/2)*(5 if j else 6.6),13,(1.5-j)*4.7],Y,.86,2,0,12)
                          for j,r in enumerate(rows[name]) for i,t in enumerate(r) if t=='1']
                assert len(contacts)==count,name
            else:contacts=[cyl(p+[(i%18-8.5)*3.14,13,(i//18-.5)*6],Y,.83,2,0,8) for i in range(count)]
            add(name+' contact array',merge(contacts),'Copper')
    controller('RH ECM',(-410,445,693),(121,41,176),[('B137',31),('B136',35),('B135',35),('B134',34)])
    controller('LH TCM',(405,465,700),(99,35,128),[('B55',35),('B54',35)])
    controller('LH BIU',(539,465,714),(106,43,107),[('B281',35),('B280',34)])
    add('B40 diagnostic port',block((410,559,616),(54,27,22),4)-block((410,559,610),(46,20,21),3),'Pale nylon')
    add('Diagnostic port contacts',merge([cyl((410+(i%8-3.5)*5,554+10*(i//8),614),Z,.8,12,0,8) for i in range(16)]),'Zinc')
    source='WI-16 · WI-24813'
    add('Cabin fuse panel',block((644,508,740),(116,29,102),4),'Socket')
    for i in range(1,34):
        row,col=(i+1)%7,(i+1)//7
        fuse('Cabin fuse '+str(i),[619+col*17,528,778-row*12],(13,11,5),i)
    for i,name in enumerate(('Ignition two','Accessory')):
        add('Cabin '+name+' relay',block((668,484,774-66*i),(19,19,23),2),'Vapor')
    # WI-242 puts B220 beside the passenger-side ECM, separate from the F/B.
    source='WI-16, WI-137, WI-242 · B220'
    add('B220 relay holder',block((-505,445,693),(38,25,132),3),'Socket')
    for j,name in enumerate(['Main','Ignition','Air fuel sensor','Throttle','Fuel pump']):
        pos=np.array([-505,470,743-25*j])
        add('Cabin '+name+' relay',block(pos,(21,25,23),2)+block(pos-Y*10,(23,4,24),1),'Vapor')
    source='WI-241, WI-242 · start and reverse'
    add('Start relay carrier',block((500,462,638),(90,23,34),2),'Socket')
    for j,name in enumerate(['Starter','Inhibitor','Back up light']):
        add(name+' relay',block((471+j*29,486,638),(23,25,26),2),'Vapor')
    source='WI-250, WI-251 · instrument panel'
    add('Instrument relay carrier',block((633,426,648),(95,25,38),3),'Socket')
    for j,name in enumerate(['Seat heater','Mirror heater','Wiper deicer']):
        add(name+' relay',block((603+j*30,451,648),(24,25,27),2),'Vapor')
    add('Blower motor relay',block((-560,468,660),(25,27,28),2),'Vapor')
    group='wiring'
    source='WI-72 · WI-25448 · WI-215'
    def plug(label,pos,count,finish='Grey',rows=1):
        p=np.array(pos)
        cols=(count+rows-1)//rows
        w=cols*3.6+5
        add(label+' plug',block(p,(w,17,rows*4+6),2),finish)
        add(label+' latch',block(p+Z*(rows*2+4),(6,10,2.5),.8),'Vapor')
        add(label+' terminals',merge([cyl(p+[(i%cols-(cols-1)/2)*3.6,10,(i//cols-(rows-1)/2)*4],Y,.86,3,0,8) for i in range(count)]),'Copper')
    plug('B471 generator',(-34,-400,785),3,'Clip')
    add('B515 charge lug',cyl((3,-403,786),Y,10,8,4),'Copper')
    add('B515 stud',cyl((3,-401,786),Y,3.9,19),'Zinc')
    add('Charge boot',cyl((3,-397,786),Y,13,18)-cyl((3,-402,786),Y,11,20),'Rubber')
    line('Charge lead',[[4,-387,786],[40.8,-375.4,827],[28.1,-395.4,854.4],[7,-367,843],[87,-387,875],[286,-377,866],[373,-349,862],[431,-309,857],[434,-288,865]],5)
    line('Battery link',[(398,-387,930),(385,-387,930),(381,-374,936),(390,-352,927),(393,-322,899),(414,-298,899),(414,-276.5,899)],6.1)
    line('Starter feed',[[398,-401,930],[377,-401,930],[329,-388,934],[326,-354,882],[340,-322,851],[334,-70,830],[319.4,22.6,832.8],[285,58,796],[223,139,701],[185,118,685],[185,103,685]],5.5)
    line('B14 start lead',[[185,103,699],[185,122,699],[243,161,761],[370.2,247.5,852.9],[378,245,845]],2.5,'Pale nylon')
    line('Battery earth',[(398,-566,930),(382,-566,930),(383,-529,948),(409,-496,957),(460,-467,951),(465,-382,948),(455,-355,934),(461,-342,884),(462,-337,803),(484,-340,750)],6)
    line('Engine earth strap',[(484,-340,750),(439,-334,731),(388,-289,696),(355,-285,682)],5,'Steel')
    for i,p in enumerate([(484,-340,750),(355,-285,682)]):
        add('Earth lug '+str(i),cyl(p,Z,10,4,4),'Copper')
        add('Earth bolt '+str(i),cyl(p,Z,3.9,12)+cyl(np.array(p)+Z*5,Z,6,6,0,6),'Zinc')
    source='WI-234, WI-235, WI-247, WI-248 · WI-25611, WI-25617'
    plug('RH B3 air meter',(-405,-329,927),5,'Socket')
    line('MAF and temperature branch',[[-405,-319,927],[-346,-248,931],[-316,-165,839],[-308,86,845],[-344,172,803]],4)
    line('B471 signal',[[-34,-389,785],[-11.3,-377.8,837.4],[-48,-363,857],[-123,-356,880],[-245,-329,850],[-297,-257,797],[-314,-111,837],[-308,86,845]],3)
    plug('B21 engine',(-232,86,780),54,'Socket',3)
    plug('B22 engine',(-150,86,780),16,'Pale nylon',2)
    line('Engine loom crossover',[(-277,-114,739),(-255,-31,769),(-232,77,780)],7)
    line('Engine loom LH',[[277,-119,739],[274.3,-126.1,753.5],[254,24,777],[245,47,808.4],[231,108,774],[95,122,775],[-42,123,773],[-150,77,780]],6)
    line('Engine bulkhead branch',[(-150,96,780),(-211,120,787),(-232,96,780),(-301,168,796),(-344,172,803)],9)
    line('E4 valve lead',[(105,-19,789),(119,2,763),(145,84,769),(143,119,775)],3)
    line('E18 valve lead',[[147,-27,798],[159,-15,823],[171,32,827],[211,106,801],[231,108,774]],3)
    for sign,bank,x in [(-1,'RH ',-277),(1,'LH ',277)]:
        add(bank+'cam position pickup',cyl((sign*330,-198,700),Z,8,24),'Socket')
        line(bank+'cam lead',[(sign*330,-198,712),(sign*307,-206,731),(x,-221,739)],2.6)
    source='WI-229, WI-235, WI-242'
    line('Main bulkhead harness',[[-344,172,803],[-244,193.9,832.8],[-240,202,825],[184,219,833],[359.2,226.5,840.1],[377.7,245.3,842.7],[419,288,785],[416,407,742],[407,499,710]],11)
    line('ECM bulkhead branch',[(-344,172,803),(-373,311,767),(-355,432,722),(-353,512,710),(-410,510,710)],10)
    for i in range(4):
        z=693+(i-1.5)*44
        line('ECM branch '+str(i),[(-410,490,z),(-410,510,z),(-410,510,710)],5)
    for i in [-1,1]:
        line('TCM branch '+str(i),[(405,507,700+i*32),(406,527,700+i*32),(406,527,710),(407,499,710)],5)
        line('BIU branch '+str(i),[(539,511,714+i*27),(539,530,714+i*27),(539,536,708),(500,524,688)],5)
    line('Cabin distribution',[(407,499,710),(421,526,697),(500,524,688),(577,536,690),(586,512,714)],8)
    line('DLC branch',[(410,559,627),(408,563,654),(461,541,670),(500,524,688)],4)
    line('Main box trunk',[[415,-126,867],[381,-104,836],[378,-52,825],[364,92,836],[341.6,161.9,830],[370.7,246.4,846.4]],9)
    line('Fan harness',[(51,-688,766),(47,-667,736),(-70,-647,728),(-176,-650,736),(-291,-664,737),(-291,-673,766)],4)
    line('Fan power',[[51,-687,763],[59.4,-685.5,753.1],[63,-633,753],[290,-623,708],[337,-613,727],[345,-579,850],[353,-351,917],[366,-309,917],[371,-287,870]],5)
    source='WI-69 to WI-71 · CAN bus'
    # Visual sample of an exposed twisted pair. Pitch, colors and exits estimated.
    for j,color in enumerate(['Clip','Pale nylon']):
        line('CAN pair '+str(j+1),[(413+1.28*cos(t*.54+j*pi),508+t,709+1.28*sin(t*.54+j*pi)) for t in range(19)],.9,color)
    group='lighting'
    source='WI-154 to WI-156 · WI-234 and WI-235'
    for s,B,code in [(1,'LH ','B477'),(-1,'RH ','B487')]:
        def c(x,y,z):return (s*x,y,z)
        plug(B+code,c(608,-577,797),8,'Grey',2)
        for j,(label,x,y,z) in enumerate([('dip',670,-584,804),('main',530,-660,779)]):
            add(B+label+' lamp holder',cyl(c(x,y+8,z),Y,17,23,7),'Socket')
            add(B+label+' dust seal',cyl(c(x,y+4,z),Y,21,10,17),'Rubber')
            line(B+label+' pigtail',[c(x,y+15,z),c(x,y+28,z),c(608,-569,797)],3.6)
        line(B+'combination lamp branch',[c(608,-566,797),c(590,-493,805),c(583,-369,878),c(473,-334,962),c(421,-303,960),c(395,-275,945)] + ([(344,-282,921),(344,-235,858),(363,-235,858)] if s==1 else [(-356,-245,921)]),4)
    source='WI-262, WI-263 · WI-25623'
    for s,B,code in [(1,'LH ','R28'),(-1,'RH ','R26')]:
        plug(B+code,c(660,3544,1007),4,'Pale nylon')
        for j,name in enumerate(['Turn','Stop and tail']):
            z=975+67*j
            add(B+name+' socket',cyl(c(664,3591,z),Y,15,32,7),'Socket')
            add(B+name+' globe',M.sphere(13,24).translate(c(664,3615,z)),'Amber' if not j else 'Pale nylon')
            line(B+name+' lead',[c(664,3576,z),c(649,3560,z),c(660,3555,1007)],3)
        group='wiring'
        line(B+'rear harness',[c(660,3535,1007),c(654,3427,953),c(645,3138,935),c(718,2816,941),c(725,2301,809),c(603,2040,620),c(603,786,620),c(514,589,640),c(419,524,685)] + ([] if s==1 else [(-410,510,710)]),7)
        group='lighting'
    group='wiring'
    line('Pump branch',[(-603,2040,620),(-491,2075,603),(-277,2108,570),(-250,2202,514)],4)
    # FU-04999 / FU-04961 / FU-05070. Use existing floor curvature so
    # covers seat on their flanges without adding a second complete floor.
    source='FU-04999, FU-04961, FU-05070'
    group='Structure'
    panel=solid(*load('dist/assets',['frames'])['structure.ub.heelPan'][:2])
    for name,x,y,r in [('Pump',-250,2236,75),('Sender',252,2190,64)]:
        point=np.array([x,y,525])
        outer=cyl(point,Z,r+9,110,n=73)
        inner=cyl(point,Z,r,110,n=71)
        lid=(panel^outer).translate((0,0,2.25))
        if x<0:
            loom=[(-277,2108,570),(-250,2202,514)]
            opening=tube(loom,9,32)
            lid-=opening
            gland=(tube(loom,11,32)-tube(loom,4.4,32)) ^ block((-255,2180,528),(40,45,11))
            gland-=lid
            add('Pump lead grommet',gland,'Rubber')
        add(name+' service cover',lid,'Steel')
        panel-=inner
    add('Heel pan with two service openings',panel,'Steel')
    data.write_text(json.dumps(parts,separators=(',',':')))
    print(len(parts),'parts')
