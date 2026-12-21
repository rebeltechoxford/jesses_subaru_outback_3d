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
    for k,c in {'Felt green':(.041,.24,.093),'Brown':(.29,.082,.027),'Green':(.03,.42,.14),'Clear':(.74,.73,.65),'Fuse red':(.69,.035,.022)}.items():
        m=mats['Blade'].copy()
        m.name=k
        m.diffuse_color=(*c,1)
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*c,1)
        mats[k]=m
    paint=bpy.data.materials.new("Panel legends / printed resin")
    paint.use_nodes=True
    nodes=paint.node_tree.nodes
    bs=nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.34
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(tmp/'legends.png'))
    tex.image.pack()
    paint.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    mats['Print']=paint
    def print_uv(tile):
        uv=mesh.uv_layers.new(name="Printed face")
        lo=[min(p[j] for p in v) for j in range(3)]
        hi=[max(p[j] for p in v) for j in range(3)]
        left,top=tile
        for face in mesh.polygons:
            visible=face.normal.z>.82 and face.center.z*1000>hi[2]-1
            for i in face.loop_indices:
                p=v[mesh.loops[i].vertex_index]
                a,b=[(p[j]-lo[j])/(hi[j]-lo[j]) for j in (0,1)]
                if hi[1]-lo[1]>hi[0]-lo[0]:a,b=b,1-a
                du,dv=(10+236*a,246-236*b) if visible else (6,6)
                uv.data[i].uv=((left+du)/1024,1-(top+dv)/1024)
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
        if k=='Print':print_uv(it.pop('tile'))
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
    from electric_print import atlas
    tiles=atlas(tmp)
    parts={}
    def add(name,m,finish='Blow',tag=None,tile=None):
        sid='p11.'+group+'.'+(tag or name.lower().replace(' ','.'))
        assert sid not in parts
        m=m.simplify(.001)
        assert m.volume()>.01 and m.status().name=='NoError',sid
        parts[sid]=dict(occurrence=sid,part=name,groupID=group,channel='LH' if name.startswith('LH ') else 'RH' if name.startswith('RH ') else 'centre',confidence='E',
                        finish=finish,drawing=source,basis='H6DO layout reconstruction. Dimensions and placement estimated.',mesh=serialize(m))
        if finish=='Print':parts[sid]['tile']=tiles[tile or name.split()[0]]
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
    def soften(label,pts,r):
        # Logical waypoints remain stable for trace slices even after tessellation.
        p=np.array(pts,float)
        if label.startswith('CAN pair'):return p,list(range(len(p)))
        samples=[p[0]]
        stops=[0]
        for i,(a,b,c) in enumerate(zip(p,p[1:],p[2:]),1):
            u,v=a-b,c-b
            la,lb=np.linalg.norm(u),np.linalg.norm(v)
            trim=min(la*.44,lb*.44,8*r)
            x,y=b+u*trim/la,b+v*trim/lb
            steps=2*max(2,int(np.ceil(np.arccos(np.clip(-u@v/la/lb,-1,1))/.45)))
            stops.append(len(samples)+steps//2)
            for t in np.linspace(0,1,steps+1):
                samples.append((1-t)**2*x+2*t*(1-t)*b+t*t*y)
        stops.append(len(samples))
        return np.array(samples+[p[-1]]),stops
    def tap(key,i):
        cable=parts['p11.'+key]
        return cable['wireMM'][cable['wireStops'][i]]
    def jacket(p,r,n=16):
        # Parallel transport keeps the cross-section circular through the bend.
        # Union short collars where the local radius would fold a swept ring.
        unit=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
        d=unit(np.diff(p,axis=0))
        if np.any(np.linalg.norm(p[2:]-p[:-2],axis=1) <
                  2.2*r*np.linalg.norm(np.cross(d[:-1],d[1:]),axis=1)):
            return tube(p,r,n)
        tangents=np.vstack((d[0],unit(d[:-1]+d[1:]),d[-1]))
        u=np.eye(3)[np.argmin(abs(d[0]))]
        v,f=[],[]
        for i,(q,t) in enumerate(zip(p,tangents)):
            u=unit(u-t*(u@t))
            w=np.cross(t,u)
            for j in range(n):
                a=tau*j/n
                v.append(q+r*(cos(a)*u+sin(a)*w))
                if i:
                    x,y=i*n+j,i*n+(j+1)%n
                    f.extend([[x-n,y-n,x],[y-n,y,x]])
        k=len(v)-n
        for j in range(1,n-1):
            f.extend([[0,j+1,j],[k,k+j,k+j+1]])
        return solid(v,f)
    def line(label,pts,r=4,finish='Rubber'):
        curve,stops=soften(label,pts,r)
        add(label,jacket(curve,r),finish)
        item=parts['p11.'+group+'.'+label.lower().replace(' ','.')]
        item.update(wireMM=curve.tolist(),wireStops=stops)
    group='electrical'
    source='WI-15, WI-72, WI-215 · Battery'
    def batt(x,y,z):return np.array((468+x,-480+y,z))
    from battery25 import donor_components
    fit=donor_components()
    # Owner label and AutoZone 249474. Group 26 includes both top posts.
    length,width,height=np.array([8.6875,6.8125,7.6875])*25.4
    drop=203.2-height
    cradle=block(batt(0,0,716),(201,248,8),3)
    for j in [-1,1]:cradle-=cyl(batt(j*94,0,716),Z,3.5,15)
    add('LH battery cradle',cradle,'Steel')
    body=fit('case',batt(0,0,801.5-drop/2),(165,211,163-drop))
    for j in [-1,1]:
        body+=fit('foot',batt(j*83,0,727),(6,201,11))
        for x in [-54,54]:body+=block(batt(x,j*106,798),(12,5,115),2)
        for y in range(-90,91,30):body+=block(batt(j*82,y,821),(4,3.6,100),1.4)
    add('Battery case',body,'Blow')
    lid=fit('lid',batt(0,0,891.5),(width,length,17))
    lid+=block(batt(0,0,884.5),(width,length,3),1)
    for x in [-82,82]:
        for y in [-52,52]:lid+=block(batt(x,y,900),(3,86,2.4),.85)
    add('Battery lid',lid,'Socket')
    # Two clipped-corner vent covers flank the hold-down. Handle shown folded.
    for j,half in [(-1,'Rear'),(1,'Front')]:
        c=batt(-16,j*56,900)
        ring=CrossSection([[(-22,-45),(22,-45),(28,-39),(28,39),(22,45),(-22,45),(-28,39),(-28,-39)]])
        add(half+' vent bank',ring.extrude(3.4).translate(c),'Blow')
        add(half+' vent lip',(ring.offset(-1)-ring.offset(-2.3)).extrude(.85).translate(c+Z*3.4),'Socket')
        add(half+' battery label',block(c+Z*3.62,(49,75,.44),.12),'Print')
    handle=block(batt(-63,0,901.5),(21,201,3),1.3)
    for j in (-1,1):
        handle+=block(batt(-39,j*105,901.5),(69,7,3),1.3)
        handle+=cyl(batt(-9,j*105.5,902),Z,4.15,4)
        for t in (-6,0,6):handle+=block(batt(-63+t,j*58,903),(2,60,1.6),.6)
    handle-=block(batt(-63,0,903),(14,84,1.8),.75)
    add('Folding battery handle',handle,'Blow')
    # Polarity is left positive from the long face nearest the posts.
    for j,sign in [(-1,'Positive'),(1,'Negative')]:
        p=batt(42,j*86,904)
        diam=19.5 if j<0 else 17.9
        add(sign+' shoulder',cyl(p-Z*2,Z,19,4),'Positive' if j<0 else 'Felt green')
        add(sign+' post',fit(sign.lower(),p+Z*9.6,(diam,diam,19.2)),'Lead')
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
        q=batt(j*94,0,814-drop/2)
        add('Stay hook '+sign,cyl(q+Z*2,Z,3,199-drop),'Zinc')
        add('Stay nut '+sign,cyl(q+Z*(98.5-drop/2),Z,6,6,3.6,6),'Steel')
    top=batt(50,-86,915)
    boot=block(top,(52,42,28),5)-block(top+[4,0,-3],(58,36,28),3)-cyl(batt(42,-86,902),Z,19.3,5)
    boot+=block(top+Z*14,(3,15,1.6),.6)+block(top+Z*14,(15,3,1.6),.6)
    add('Positive boot',boot,'Positive')
    hold=block(batt(0,0,906.5),(198,14,6),2)
    for x in [-30,34]:hold+=block(batt(x,0,902),(17,12,4),1)
    for y in (-5,5):hold+=block(batt(0,y,909.5),(148,2,3),.9)
    for j in [-1,1]:hold-=cyl(batt(j*94,0,906.5),Z,3.3,12)
    add('Hold down strap',hold,'Steel')
    # Turn the long case and both clamps as a unit. LH is +X and aft is +Y.
    for key,row in parts.items():
        if key.endswith('cradle'):
            row['mesh'][0]=(np.array(row['mesh'][0])+Z*18).tolist()
            continue
        v,f=row['mesh']
        shift=18 if key.endswith(('battery.case','stay.hook.positive','stay.hook.negative','stay.nut.positive','stay.nut.negative')) else 18-drop
        row['mesh']=[((np.array(v)-batt(0,0,0))*[-1,-1,1]+batt(0,0,shift)).tolist(),f]
    # WI-15 identities registered to the lid-off view. +Y goes to firewall.
    source='WI-15 · WI-25393'
    ratings=json.loads((root/'electrical-ratings.json').read_text())
    def mb(x,y,z):return np.array((352+x,-296+y,z))
    def profile(outline,d=0):
        return CrossSection([outline]).offset(d, quality=12)
    edge=[(0,33),(38,33),(85,0),(164,0),(164,29),(192,29),
          (192,113),(170,113),(170,130),(34,130),(34,115),(0,115)]
    def plate(outline,z,h,d=0):
        return profile(outline,d).extrude(h).translate(mb(0,0,z))
    deck=plate(edge,853,34,1.5)
    deck+=plate(edge,885,6,1.5)-plate(edge,884,8,.2)
    frames=[]
    def surround(x,y,w,h,t):
        p=mb(x,y,887+t/2)
        frames.append(block(p,(w+2.3,h+2.3,t),.65)-block(p,(w+.5,h+.5,t+1),.35))
    def fuse(label,p,sz,i):
        box='F' if label.startswith('Cabin') else 'M' if label.startswith('Main') else 'S'
        amp=ratings[box][i-1]
        if amp is None:
            add(label,block(p,sz,.72)-block(np.array(p)+([0,3,0] if box=='F' else [0,0,3]),np.array(sz)-1.6,.4),'Socket')
            return
        if box=='F':
            color={7.5:'Brown',10:'Fuse red',15:'Blade',20:'Amber',25:'Clear',30:'Green'}[amp]
            add(label,block(p,sz,.72),color)
            return
        w,h,t=sz
        form=block(p,(w-.65,h-.65,t-.2),.55).translate([0,0,-.1])
        form+=block(p+Z*(t/2-1.45),(w,h,2.9),.43)
        add(label,form,'Print',tile=('S' if box=='S' else 'B')+str(amp))
    # Narrow blades nearest the battery and far end are rotated 90 degrees.
    mf=[(41,121),(48,121)]+[(112+i*6.65,92) for i in range(7)]+[(176,101)]
    mf+=[(57+i*6.6,62) for i in range(9)]+[(38,43),(80,121),(87,121),
          (17,111),(17,104.5),(46,104),(52,104),(112,76),(119,76),(126,76),
          (182,91),(182,84),(16,50),(16,56.5),(102,46),(109,46),(182,107.5),
          (181,43),(16,40),(80,16)]
    for i,(x,y) in enumerate(mf,1):
        w,h=(10,4.1) if i in (10,23,24,30,31,32,33,36,37,38) else (4.1,10)
        surround(x,y,w,h,7.5)
        fuse('Main box fuse '+str(i),mb(x,y,893),(w,h,12),i)
    for i,(x,y) in enumerate([(74,88),(55,42),(72,42),(114,120),(129,120),(144,120),(159,120),
                              (40,69),(124,61),(124,46),(154,46),(139,46)],2):
        w,h=(22,13) if i==2 else (12.5,12.5)
        surround(x,y,w,h,11)
        if i==13:
            pull=block(mb(x,y,895),(9,11,16),1)-block(mb(x,y,899),(4,14,16),1)
            add("Stored blade puller",pull,"Pale nylon",tag="slow.blow.link.13")
        else:fuse('Slow blow link '+str(i),mb(x,y,895),(w,h,16),i)
    for nm,x,y,w,h in [('Horn',15,75,21,13),('Low beam',15,94,21,13),('High beam',63,112,13,21),
                       ('Tail illumination',90,44,13,21),('Power window',94,87,13,21),
                       ('Rear defogger',98,114,13,21),('Wiper',151,73,25,21),('Front fog',178,62,21,13)]:
        center=mb(x,y,901)
        item=block(center,(w,h,28),1.2)+block(center-Z*9,(w+.6,h+.6,2.2),.6)
        surround(x,y,w+1,h+1,21)
        if nm=='Wiper':add(nm+' relay',item,'Grey')
        else:add(nm+' relay',item,'Print',tile='Relay')
    # Main link between the two cable lugs and the white puller in its cradle.
    add('Main fusible link',block(mb(121,16,896),(22,16,18),1.2),'Print',tile='S120')
    for x,nm in [(102,'Battery'),(140,'Generator')]:
        p=mb(x,16,889)
        add(nm+' supply stud',block(p,(16,16,4),.7)+cyl(p+Z*3,Z,6.8,2)+cyl(p+Z*7,Z,5.3,6,0,6),'Zinc')
    deck+=merge(frames)
    for x in (102,140):deck-=block(mb(x,1,891),(15,10,15),1)
    for x in (5,71,174):deck+=block(mb(x,32,872),(9,4.5,15),1)
    add('LH main fuse box',deck,'Socket')
    def cover(outline):
        return plate(outline,882,40,4)-plate(outline,881,38,2)
    lid=cover(edge)-block(mb(102,-2,892),(18,13,21),1)-block(mb(140,-2,892),(18,13,21),1)
    add('Main box cover',lid)
    aux=[(174,18),(194,18),(211,-4),(211,-42),(174,-17)]
    # Counterclockwise winding for the separate triangular wing.
    aux.reverse()
    auxbody=plate(aux,853,34,1)
    for x,y,w,h in [(185,3,19,20),(201,-21,11,13)]:
        p=mb(x,y,893)
        auxbody+=block(p,(w+3,h+3,12),1)-block(p,(w+1,h+1,13),.5)
    add('LH auxiliary relay carrier',auxbody,'Socket')
    add('LH main fan relay',block(mb(185,3,898),(19,20,22),2),'Grey')
    add('LH daytime running light relay',block(mb(201,-21,897),(11,13,20),1),'Grey')
    add('LH auxiliary relay cover',cover(aux))
    # Photos 1–2. Only the visible portion of the apron is reconstructed.
    # Neither the bolt nor the cut end of the lead identifies a circuit.
    source='Owner 1–2 · LH fuse support'
    p=mb(131,151,873)
    q=mb(86,175,872)
    apron=block(p+[-10,12,-2],(114,46,2),.8)
    apron-=block((415,-149,871),(25,32,6),1)
    tab=block(p,(95,27,2),.85)+block(p+[0,-16,-4],(95,7,10),1)
    tab-=block(p+[0,10,0],(24,15,5),1)
    # Drop flange lands on the rear face, below the removable lid skirt.
    apron-=cyl(q,Z,3.35,8)
    for i in [-1,1]:
        h=p+i*34*X
        tab-=cyl(h,Z,3.4,6)
        apron-=cyl(h,Z,3.4,10)
        bolt=cyl(h-Z*5,Z,3,12)+cyl(h+Z*1.8,Z,7,1.6)+cyl(h+Z*4.6,Z,5.7,4,0,6)
        bolt-=cyl(h+Z*6.3,Z,2.3,2,0,6)
        add('Fuse support bolt '+str(i),bolt,'Zinc')
    apron-=cyl(p+Y*9,Z,4,8)
    add('LH apron mounting pad',apron,'Steel')
    add('Fuse support bracket',tab,'Blow')
    add('Support locating clip',cyl(p+Y*9-Z*3,Z,3.8,4)+cyl(p+Y*9,Z,6.5,2,2),'Grey')
    add('Yellow witness sleeve',cyl(p-X*34+[-7.8,5.95,6],Z,2.8,10,1.6),'Amber')
    # Visible eyelet, rolled crimp and lead towards the box. Stop at occlusion.
    ring=cyl(q+Z,Z,7,2,3.45)+block(q+[-9,0,1],(9,6,2),.7)
    ring+=cyl(q+[-16,0,3],X,3,9,2.1)
    add('LH body eyelet',ring,'Zinc')
    add('LH body earth fastener',cyl(q-Z*4,Z,3,12)+cyl(q+Z*2.8,Z,6.6,1.6)+cyl(q+Z*6,Z,5.8,4.8,0,6),'Zinc')
    line('LH body lead visible end',[q+[-20.5,0,3],q+[-24,0,3],q+[-28,-4,3],
         q+[-29,-15,3],q+[-34,-24,2],q+[-42,-29,6],q+[-44,-33,8]],2)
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
    add('Cabin fuse panel',block((679,508,740),(166,29,102),4),'Socket')
    ribs=[]
    for i in range(1,34):
        row,col=(i+1)%7,(i+1)//7
        x,z=648+col*17,778-row*12
        fuse('Cabin fuse '+str(i),[x,528,z],(13,11,5),i)
        ribs.append(block((x,525,z),(16,5,9),.6)-block((x,525,z),(13.5,8,6)))
    add('Cabin blade retainers',merge(ribs),'Pale nylon')
    for i,name in enumerate(('Ignition two','Accessory')):
        add('Cabin '+name+' relay',block((739,484,774-66*i),(19,19,23),2),'Vapor')
    # WI-16 front is viewed from inside the car. A–H wire counts per WI-20/21.
    fb=[('i5',20,608,740,1),('i152',20,625,740,1),
        ('B52',24,692,750,-1),('B152',10,658,721,-1),
        ('B158',8,714,764,-1),('B159',9,714,717,-1),
        ('AB35',2,612,746,-1),('i193',2,612,720,-1)]
    for name,count,x,z,side in fb:
        y=508+side*14.5
        h=count*2.1+8
        add(name+' FB plug',block((x,y+side*8,z),(14,16,h),1.1)
            +block((x+6,y+side*9,z),(4,7,8),.5),'Grey' if name=='B152' else 'Brown' if name=='B159' else 'Pale nylon')
        add(name+' FB contacts',merge([cyl((x+2.6*(-1)**i,y+side*17,z+4.2*(i//2-(count//2-1)/2)),Y,.85,2,0,8) for i in range(count)]),'Copper')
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
    add('Charge boot',cyl((3,-397,786),Y,13,18)-cyl((3,-402,786),Y,11,22)-cyl((4,-388,786),Y,5.4,12),'Positive')
    line('Charge lead',[[4,-387,786],[40.8,-375.4,827],[41,-390,855],[59,-389,869],[87,-387,875],[286,-377,866],[373,-349,862],[442,-318,857],[492,-312,892],[492,-285,894]],5)
    line('Battery link',[(398,-387,922.0625),(385,-387,922.0625),(381,-374,936),(390,-352,927),(432,-326,895),(454,-309,894),(454,-285,894)],6.1)
    line('Starter feed',[[398,-401,922.0625],[377,-401,922.0625],[329,-388,934],[326,-354,882],[340,-322,851],[334,-70,830],[319.4,22.6,832.8],[285,58,796],[223,139,701],[185,118,685],[185,103,685]],5.5)
    line('B14 start lead',[[185,103,699],[185,122,699],[243,161,761],[370.2,247.5,852.9],[378,245,845]],2.5,'Pale nylon')
    line('Battery earth',[(398,-566,922.0625),(382,-566,922.0625),(376,-542,914),(362,-495,936),(360,-456,934),(365,-400,901),(365,-354,895),(461,-342,884),(462,-337,803),(484,-340,750)],6)
    line('Engine earth strap',[(484,-340,750),(439,-334,731),(388,-289,696),(355,-285,682)],5,'Steel')
    for i,p in enumerate([(484,-340,750),(355,-285,682)]):
        add('Earth lug '+str(i),cyl(p,Z,10,4,4),'Copper')
        add('Earth bolt '+str(i),cyl(p,Z,3.9,12)+cyl(np.array(p)+Z*5,Z,6,6,0,6),'Zinc')
    source='WI-234, WI-235, WI-247, WI-248 · WI-25611, WI-25617'
    plug('RH B3 air meter',(-405,-329,927),5,'Socket')
    line('MAF and temperature branch',[[-405,-320.5,927],[-346,-248,931],[-316,-165,839],[-308,86,845],[-344,172,803]],4)
    line('B471 signal',[[-34,-391.5,785],[-11.3,-377.8,837.4],[-48,-363,857],[-123,-356,880],[-245,-329,850],[-297,-257,797],[-314,-111,837],tap('wiring.maf.and.temperature.branch',3)],3)
    plug('B21 engine',(-232,86,780),54,'Socket',3)
    plug('B22 engine',(-150,86,780),16,'Pale nylon',2)
    line('Engine loom crossover',[(-277,-114,739),(-255,-31,769),(-232,77.5,780)],7)
    line('Engine loom LH',[[277,-119,739],[274.3,-126.1,753.5],[254,24,777],[245,47,808.4],[231,108,774],[95,122,775],[-42,123,773],[-150,77.5,780]],6)
    line('Engine bulkhead branch',[(-150,94.5,780),(-211,120,787),(-232,96,780),(-301,168,796),(-344,172,803)],9)
    line('E4 valve lead',[(105,-19,789),(119,2,763),(145,84,769),tap('wiring.engine.loom.lh',5)],3)
    line('E18 valve lead',[[147,-27,798],[159,-15,823],[171,32,827],[211,106,801],tap('wiring.engine.loom.lh',4)],3)
    for sign,bank,x in [(-1,'RH ',-277),(1,'LH ',277)]:
        add(bank+'cam position pickup',cyl((sign*330,-198,700),Z,8,24),'Socket')
        line(bank+'cam lead',[(sign*330,-198,712),(sign*307,-206,731),(x,-221,739)],2.6)
    source='WI-229, WI-235, WI-242'
    line('Main bulkhead harness',[[-344,172,803],[-244,193.9,832.8],[-240,202,825],[184,219,833],[359.2,226.5,840.1],[377.7,245.3,842.7],[419,288,785],[416,407,742],[407,499,710]],11)
    line('ECM bulkhead branch',[(-344,172,803),(-373,311,767),(-355,432,722),(-353,512,710),(-410,510,710)],10)
    for i in range(4):
        z=693+(i-1.5)*44
        line('ECM branch '+str(i),[(-410,489.5,z),(-410,510,z),(-410,510,710)],5)
    line('Cabin distribution',[(407,499,710),(421,526,697),(500,524,688),(577,536,690),(596,512,714)],8)
    for i in [-1,1]:
        line('TCM branch '+str(i),[(405,506.5,700+i*32),(406,527,700+i*32),(406,527,710),(407,499,710)],5)
        line('BIU branch '+str(i),[(539,510.5,714+i*27),(539,530,714+i*27),(539,536,708),tap('wiring.cabin.distribution',2)],5)
    line('DLC branch',[(410,559,627),(408,563,654),(461,541,670),tap('wiring.cabin.distribution',2)],4)
    line('Main box trunk',[[415,-164.5,867],[415,-146,867],[381,-104,836],[378,-52,825],[364,92,836],[341.6,161.9,830],[370.7,246.4,846.4]],9)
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
            line(B+label+' pigtail',[c(x,y+15,z),c(x,y+28,z),c(608,-568.5,797)],3.6)
        line(B+'combination lamp branch',[c(608,-568.5,797),c(590,-493,805),c(583,-369,878),c(473,-334,962),c(421,-303,960),c(395,-275,945)] + ([(344,-282,921),(344,-235,858),(350.5,-235,858)] if s==1 else [(-356,-245,921)]),4)
    source='WI-262, WI-263 · WI-25623'
    for s,B,code in [(1,'LH ','R28'),(-1,'RH ','R26')]:
        plug(B+code,c(660,3544,1007),4,'Pale nylon')
        for j,name in enumerate(['Turn','Stop and tail']):
            z=975+67*j
            add(B+name+' socket',cyl(c(664,3591,z),Y,15,32,7),'Socket')
            add(B+name+' globe',M.sphere(13,24).translate(c(664,3615,z)),'Amber' if not j else 'Pale nylon')
            line(B+name+' lead',[c(664,3576,z),c(649,3560,z),c(660,3552.5,1007)],3)
        group='wiring'
        line(B+'rear harness',[c(660,3535.5,1007),c(654,3427,953),c(645,3138,935),c(718,2816,941),c(725,2301,809),c(603,2040,620),c(603,786,620),c(514,589,640),c(419,524,685)] + ([] if s==1 else [(-410,510,710)]),7)
        group='lighting'
    group='wiring'
    line('Pump branch',[tap('wiring.rh.rear.harness',5),(-491,2075,603),(-277,2108,570),(-250,2203,509)],4)
    # WI-234/235 identify the harness regions, not mounting coordinates.
    # Representative five-way natural housings with recessed bus contacts.
    source='WI-24, WI-25, WI-235 · Ground junctions'
    for code,center,via,takeoff in [
        ('B478',[368,-591,755],[347,-609,739],tap('wiring.fan.power',4)),
        ('B479',[505,-317,934],[482,-332,939],tap('lighting.lh.combination.lamp.branch',3)),
        ('B483',[-505,-317,934],[-482,-332,939],tap('lighting.rh.combination.lamp.branch',3))]:
        p=np.array(center)
        shell=block(p,(25,15,14),1.4)+block(p+Y*7,(8,4,8),1)
        bus=block(p-Z*1.6,(20.8,2,1),.25)
        shell-=block(p-Z*1.6,(21,2.2,1.2),.25)
        for j in range(-2,3):
            t=p+X*(4.3*j)
            shell-=block(t+Z*3,(3.25,6.6,9),.35)
            bus+=block(t+Z,(1.8,1,5),.22)
        add(code+' housing',shell,'Pale nylon')
        add(code+' terminals',bus,'Copper')
        line(code+' loom branch',[p-Z*7,p-Z*15,p-Z*18-X*np.sign(p[0])*18,via,takeoff],3.1)
    group='electrical'
    source='WI-16 · WI-24813'
    for j,(name,count,x,z,side) in enumerate(fb):
        y=508+side*32.5
        line(name+' FB loom',[(x,y,z),(x,y+side*16,z),(x-14,y+side*24,672-6*j),
            (565,y+side*15,668-6*j),(548,534,685),tap('wiring.cabin.distribution',2)],3+count*.08)
    from wipers11 import populate
    source='WW-00644/45/61/62 · WI-151–152, 196–197'
    populate(add,line,block,cyl,parts,tap,jacket)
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
            loom=[(-277,2108,570),(-250,2203,509)]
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
