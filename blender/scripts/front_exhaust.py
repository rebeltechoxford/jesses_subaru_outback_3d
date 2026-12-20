"""2010 Outback H6 front exhaust study. Run via visible MCP after h6_finishes.py."""
import bpy,bmesh,math
from math import cos,sin,tau,radians
from mathutils import Matrix,Vector as V
R='D:/3D/jesses_subaru_outback_3d/'
import sys
sys.path.insert(0,R+'blender/scripts')
from flange06 import bank_flange, STUD_Y, thread_mesh
title='BR | H6 front exhaust'
S=bpy.data.scenes.get(title) or bpy.data.scenes.new(title)
bpy.context.window.scene=S
S.unit_settings.system='METRIC'
S.unit_settings.length_unit='MILLIMETERS'
for o in list(S.objects):
    if o.get('frontExhaust'):bpy.data.objects.remove(o,do_unlink=True)
assert not len(S.objects)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
mats={'tube':bpy.data.materials['BR | Heat tinted tube'],
      'plate':bpy.data.materials['BR | Flange plate'],
      'weld':bpy.data.materials['BR | Heat affected weld'],'lip':bpy.data.materials['BR | Crimped seam']}
def mapped(prefix,label):
    m=bpy.data.materials.get(label) or bpy.data.materials.new(label)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    nodes.clear()
    def node(kind,x,y):
        n=nodes.new(kind)
        n.location=(x,y)
        return n
    def link(a,b):m.node_tree.links.new(a,b)
    p=node('ShaderNodeBsdfPrincipled',0,250)
    link(p.outputs[0],node('ShaderNodeOutputMaterial',340,250).inputs[0])
    def tex(suffix,y):
        n=node('ShaderNodeTexImage',-690,y)
        im=bpy.data.images.load(R+'.work/thermal/'+prefix+suffix+'.png',check_existing=False)
        if suffix!='Color': im.colorspace_settings.name='Non-Color'
        im.pack()
        n.image=im
        n.label=suffix
        return n.outputs[0]
    link(tex('Color',440),p.inputs['Base Color'])
    split=node('ShaderNodeSeparateColor',-315,100)
    link(tex('ORM',105),split.inputs[0])
    link(split.outputs[1],p.inputs['Roughness'])
    link(split.outputs[2],p.inputs['Metallic'])
    bump=node('ShaderNodeNormalMap',-310,-190)
    link(tex('Normal',-235),bump.inputs['Color'])
    link(bump.outputs[0],p.inputs['Normal'])
    m['h6Surface']=prefix
    m['basis']='Estimated from 2010 manual and 2011 / 2013 3.6R photos'
    return m
mats['shell']=mapped('Converter','H6 / Heat tinted converter')
mats['cover']=mapped('HotSheet','H6 / Stamped heat shield')
def finish(key,color,metal,rough):
    name='H6 / '+key
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True
    n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    n.inputs['Base Color'].default_value=(*color,1)
    n.inputs['Metallic'].default_value=metal
    n.inputs['Roughness'].default_value=rough
    mats[key]=m
finish('zinc',(.38,.33,.24),.8,.39)
finish('gasket',(.089,.085,.077),.61,.56)
finish('ceramic',(.66,.61,.52),.03,.39)
finish('wire',(.025,.022,.02),.09,.68)
finish('socket',(.071,.086,.093),.21,.48)
finish('sleeve',(.19,.16,.105),.15,.74)
finish('steel',(.44,.44,.40),.83,.31)
role='fixed'
parts=[]
def add(name, pts, faces, mat, move=(0,0,0), edge=0):
    mesh=bpy.data.meshes.new('H6 '+name)
    mesh.from_pydata([V(p)*.001 for p in pts],[],faces)
    mesh.materials.append(mats[mat])
    o=bpy.data.objects.new('H6 '+name,mesh)
    S.collection.objects.link(o)
    o['frontExhaust']=True
    o['groupID']=group
    o['part']=name
    o['role']=role
    o['channel']=channel
    o['typeID']=kind
    o['occurrence']='h6.'+channel+'.'+name.lower().replace(' ','.')
    parts.append(o)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if edge:
        bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.45],offset=edge*.001,segments=4,clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    return o
def loft(name,rows,mat,move=(0,0,0),edge=0,loop=False):
    n=len(rows[0])
    faces=[] if loop else [list(range(n)),list(range((len(rows)-1)*n,len(rows)*n))]
    for j in range(len(rows) if loop else len(rows)-1):
        k=(j+1)%len(rows)
        for i in range(n):
            q=(i+1)%n
            faces.append((j*n+i,j*n+q,k*n+q,k*n+i))
    return add(name,[p for row in rows for p in row],faces,mat,move,edge)
def spin(name,c,axis,profile,mat,move=(0,0,0),bore=0,n=64):
    a=axis.normalized()
    u=a.orthogonal().normalized()
    v=a.cross(u)
    rows=list(profile)
    if bore: rows.extend([(profile[-1][0],bore),(profile[0][0],bore)])
    return loft(name,[[V(c)+a*t+r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)] for t,r in rows],mat,move,loop=bool(bore))
def cyl(name,c,a,r,h,m,move=(0,0,0),bore=0,n=48):
    b=min(.48,r*.10,h*.18)
    return spin(name,c,a,[(-h/2,r-b),(-h/2+b,r),(h/2-b,r),(h/2,r-b)],m,move,bore,n)
def box(name,c,size,m,edge=1,move=(0,0,0),angle=0,axis='X'):
    rot=Matrix.Rotation(radians(angle),3,axis)
    return loft(name,[[V(c)+rot@V((x*size[0]/2,y*size[1]/2,z*size[2]/2)) for x,y in [(-1,-1),(-1,1),(1,1),(1,-1)]] for z in (-1,1)],m,move,edge)
def drill(o,c,a,r,h):
    cut_by(o,cyl('Tool',c,a,r,h,'plate'))
def cut_by(o,tool):
    bpy.context.view_layer.update()
    mod=o.modifiers.new('Bore','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=tool
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    parts.remove(tool)
    bpy.data.objects.remove(tool,do_unlink=True)
def nut(name,c,axis,r,h,inner,move=(0,0,0)):
    cyl(name+' flange',V(c)-axis*(h/2+.72),axis,r+1,1.44,'plate',move,inner)
    return cyl(name,c,axis,r,h,'zinc',move,inner/cos(tau/12),6)


def curve(coords):
    p=[V(a) for a in coords]
    out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        d=b.lerp(a,.45);e=b.lerp(c,.45)
        out.extend([d.lerp(b,j/10).lerp(b.lerp(e,j/10),j/10) for j in range(11)])
    return out+[p[-1]]
def tube(name,coords,r,m='tube',wall=0,steps=36):
    path=curve(coords)
    ds=[(b-a).normalized() for a,b in zip(path,path[1:])]
    ts=[ds[0]]+[(a+b).normalized() for a,b in zip(ds,ds[1:])]+[ds[-1]]
    u=ts[0].cross(X if abs(ts[0].x)<.85 else Z).normalized()
    rows=[]
    for i,t in enumerate(ts):
        if i:u=(u-t*u.dot(t)).normalized()
        v=t.cross(u)
        rows.append([path[i]+r*(u*cos(tau*j/steps)+v*sin(tau*j/steps)) for j in range(steps)])
    if wall:
        rows.extend([[a+(b-a)*((r-wall)/r) for b in row] for a,row in zip(reversed(path),reversed(rows[:]))])
    ob=loft(name,rows,m,loop=bool(wall))
    ob['sides']=steps
    return ob
def shell(name,stations,upper):
    # Open-edged pressed sheet with rolled lips and a finite wall.
    rows=[]
    for x,y,z,r in stations:
        row=[]
        for i in range(41):
            start=.21 if name=='Collector lower' else .017
            a=(start+(1-2*start)*i/40)*math.pi
            row.append(V((x+r*cos(a),y,z+upper*r*sin(a))))
        row.extend([V((x+(q.x-x)*(r-1.4)/r,y,z+(q.z-z)*(r-1.4)/r)) for q in reversed(row[:])])
        rows.append(row)
    return loft(name,rows,'cover')
def shieldPair(key,stations):
    shell(key+' upper',stations,1)
    shell(key+' lower',stations,-1)
def joint(key,x,y,z):
    for j in [-1,1]:
        cyl(key+' plate '+str(j),(x,y+j*5,z),Y,38,9,'plate',bore=22)
        for i in [-1,1]:box(key+' lug '+str(j)+' '+str(i),(x+i*39,y+j*5,z),(27,9,25),'plate',3)
    cyl(key+' gasket',(x,y,z),Y,34,1.2,'gasket',bore=22)
    for i in [-1,1]:
        c=V((x+i*41,y,z))
        cyl(key+' fastener '+str(i),c,Y,5,35,'zinc')
        cyl(key+' bolt '+str(i),c-Y*13,Y,9,7,'steel',n=6)
        nut(key+' nut '+str(i),c+Y*14,Y,9,7,4.8)
def sensor(name,c,axis):
    a=axis.normalized()
    cyl(name+' bung',c+a*24,a,13,12,'weld',bore=8)
    cyl(name+' seal',c+a*30,a,12,2,'steel',bore=8)
    cyl(name+' hex',c+a*37,a,12,12,'zinc',n=6)
    spin(name+' probe',c,a,[(7,6),(14,7),(43,7),(47,10),(61,9),(64,7)],'steel')
    cyl(name+' insulator',c+a*67,a,6,12,'ceramic')
    for j in range(3):cyl(name+' ridge '+str(j),c+a*(51+j*4),a,9.8,1.7,'plate')
    end=c+a*80+Z*53+Y*19
    tube(name+' harness',[c+a*70,c+a*86,c+a*88+Z*18,end],3.6,'wire',steps=12)
    box(name+' plug',end,(15,18,26),'socket',2)
    box(name+' latch',end+X*7,(5,9,11),'wire',1)
for k,channel in [(1,'LH'),(-1,'RH')]:
    def p(x,y,z):return V((k*x,y,z))
    group='header'
    kind='manifold'
    head=bank_flange(loft,channel,'Head flange',469,12,'plate',-267)
    shim=bank_flange(loft,channel,'Manifold gasket',476,1.9,'gasket',-267)
    shim['catalogue']='44011AG040'
    for j,y in enumerate([-349,-267,-185]):
        tag='Port '+str(j+1)
        drill(head,p(254,y,469),Z,18,29)
        cyl(tag+' fire ring',p(254,y,476),Z,23,2,'gasket',bore=18)
        drill(shim,p(254,y,476),Z,23,12)
        for side in [-1,1]:
            if (j,side) not in STUD_Y:continue
            stud_y=-267+STUD_Y[j,side]
            C=p(254+31*side,stud_y,469)
            drill(head,C,Z,5.6,32)
            drill(shim,C,Z,5.6,32)
            thread_mesh(add,tag+' stud '+str(side),C.x,C.y,448)
            # Nut center below the head flange midplane by half plate,
            # integrated bearing flange and half nut.
            nut_depth=6+1.44+4.5
            label=tag+' nut '+str(side)
            # 36D 902370009, replaced by 902370010. FA1 988-1092.10 is a
            # cross-reference for width and lip OD, not a measured OE nut.
            bearing=cyl(label+' flange',C-Z*6.72,-Z,9.5,1.44,'zinc')
            hexagon=cyl(label,C-Z*nut_depth,-Z,7/cos(tau/12),9,'zinc',n=6)
            for piece in (bearing,hexagon):
                piece['catalogue']='902370009'
                piece['replacement']='902370010'
                piece['widthAcrossFlatsMM']=14
                piece['basis']='FA1 988-1092.10 equivalent 14 mm AF, 19 mm flange. Heights and finish estimated.'
            cut_by(bearing,thread_mesh(add,'Tool',C.x,C.y,448,82,99,True))
            cut_by(hexagon,thread_mesh(add,'Tool',C.x,C.y,448,25,90,True))
        a=[p(254,y,463),p(254,y,398),p(228,y+21,363),p(193,y+48,357)]
        tube(tag+' runner',a,20.5,'tube',2.5)
    # Tapered common plenum and neck. Separate two-piece collector cover.
    manifold=[(-325,16),(-310,26),(-273,31),(-210,32),(-150,34),(-120,29),(-94,23)]
    spin('Collector',p(193,0,357),Y,manifold,'tube',bore=14)
    group='shields'
    kind='header cover'
    # Welded skirt return lands share the runner neck with the flange.
    # Outboard edge stops below the runner entrances.
    for j,y in enumerate([-349,-267,-185]):
        cyl('Port skirt '+str(j),p(254,y,437),Z,25,48,'cover',bore=23.5)
        cyl('Port lip '+str(j),p(254,y,461),Z,25,3,'lip',bore=20.2)
        cyl('Skirt bead '+str(j),p(254,y,455),Z,26,4,'lip',bore=24)
    shell('Collector lower',[(193*k,y,351,r+6) for y,r in manifold],-1)
    for j,y in enumerate([-289,-202,-129]):
        box('Collector ear '+str(j),p(163,y,329),(35,20,6),'cover',1)
        cyl('Collector screw '+str(j),p(151,y,328),Z,6,9,'zinc',n=6)
    group='pipes'
    kind='front pipe'
    tube('Front pipe',[p(193,-95,357),p(192,-61,359),p(158,-2,408),p(148,59,430),p(148,170,438),p(148,221,404),p(148,268,394)],23,'tube',1.7)
    group='shields'
    kind='pipe cover'
    shell('Pipe upper',[(k*x,y,z,r) for x,y,z,r in [(192,-87,357,28),(190,-64,360,40),(176,-32,385,41),(157,4,410,39),(150,38,426,30),(148,78,431,28),(148,142,436,29),(148,163,435,29)]],1)
    for j,(y,z) in enumerate([(72,431),(150,436)]):
        cyl('Clamp liner '+str(j),p(148,y,z),Y,28.4,7,'lip',bore=22.65)
        cyl('Pipe clamp '+str(j),p(148,y,z),Y,30.8,9,'lip',bore=28)
        box('Pipe clamp boss '+str(j),p(119,y,z),(11,12,14),'steel',2)
        cyl('Clamp fastener '+str(j),p(118,y,z),Z,5,21,'zinc',n=6)
    group='converters'
    kind='catalyst'
    # EX-02586. Two successive cases per bank with adjacent rolled collars.
    for name,lo,hi in [('Front',267,402),('Rear',402,547)]:
        profile=[(lo,23),(lo+6,24),(lo+18,44),(lo+26,54),(lo+32,55),(hi-32,55),(hi-26,54),(hi-18,44),(hi-6,24),(hi,23)]
        spin(name+' converter',p(148,0,394),Y,profile,'shell',bore=21.3)
        for j,t in enumerate([lo+30,hi-30]):
            cyl(name+' collar '+str(j),p(148,t,394),Y,56.8,6,'lip',bore=54.6)
            cyl(name+' weld '+str(j),p(148,t-4,394),Y,55.6,2,'weld',bore=53)
    group='shields'
    kind='converter cover'
    stations=[(261,28),(270,35),(288,57),(299,62),(305,63),(310,61),(371,61),(376,63),(382,60),(401,57),(421,60),(428,63),(434,61),(508,61),(514,63),(522,60),(538,39),(548,30)]
    shieldPair('Converter',[(148*k,y,394,r) for y,r in stations])
    for j,y in enumerate([312,506]):
        cyl('Shield support '+str(j),p(148,y,394),Y,60.2,6,'lip',bore=54.85)
    for j,y in enumerate([311,399,506]):
        for s in [-1,1]:
            c=p(148+70*s,y,394)
            tag='Tab '+str(j)+' '+str(s)
            for z in [-1,1]:
                box(tag+' lip '+str(z),c+Z*z*2,(25,24,3.2),'cover',1)
            cyl(tag+' screw',c,Z,4.2,16,'plate')
            cyl(tag+' head',c-Z*6,Z,7,5,'zinc',n=6)
            cyl(tag+' seat',c+Z*6,Z,7,5,'lip',n=6)
    group='sensors'
    kind='oxygen sensor'
    sensor('AF',p(148,248,398),p(1,0,.18))
    sensor('Oxygen',p(146,566,387),p(1,0,.19))
    group='pipes'
    kind='front pipe'
    path=[p(148,547,394),p(147,572,387),p(132,632,362),p(133,695,359),p(135,820,359),p(135,872,351)]
    if k<0:
        path+=[p(103,921,349),p(55,958,344),p(55,991,344)]
    else:
        path+=[p(121,933,347),p(82,997,344),p(46,1066,341),p(0,1136,334),p(0,1214,334)]
    tube('Return pipe',path,23 if k<0 else 25,'tube',1.8)
    group='shields'
    kind='pipe cover'
    shell('Return upper',[(x*k,y,z,r) for x,y,z,r in [(134,636,362,29),(133,646,361,30),(133,675,360,30),(134,689,360,31)]],1)
    cyl('Rear strap',p(133,675,360),Y,32,9,'lip',bore=29)
    cyl('Rear sleeve',p(133,675,360),Y,29.4,5,'lip',bore=22.6)
    box('Rear ear',p(101,675,364),(11,12,9),'plate',2)
    cyl('Rear screw',p(101,675,365),Z,5,14,'zinc',n=6)
channel='joint'
group='pipes'
kind='merge'
joint('Bank union',-55,992,344)
tube('Crossover stub',[(-55,993,344),(-55,1015,344),(-41,1049,342),(21,1105,337)],23,'tube',1.8)
cyl('Outlet cone',(0,1209,334),Y,31,11,'lip',bore=23)
cyl('Outlet gasket',(0,1215.5,334),Y,29,2.4,'gasket',bore=25)
cyl('Outlet flange',(0,1202,334),Y,42,10,'plate',bore=25)
for i in [-1,1]:
    key='Spring joint '+str(i)
    box(key+' tab',(i*45,1202,334),(29,10,31),'plate',3)
    cyl(key+' shaft',(i*49,1193,334),Y,4.9,34,'steel')
    cyl(key+' cap',(i*49,1179,334),Y,9,6,'zinc',n=6)
    pts=[(i*49+8*cos(tau*j/14),1182+15*j/56,334+8*sin(tau*j/14)) for j in range(57)]
    tube(key+' spring',pts,1.68,'plate',steps=10)
# EX-02539 paired hanger ears on a provisional gearbox bracket.
group='hanger'
kind='hanger'
box('Hanger bridge',(0,848,363),(151,18,26),'plate',3)
box('Hanger upstand',(0,851,397),(46,12,57),'plate',3)
for s in [-1,1]:
    tag='Stay '+str(s)
    box(tag+' foot',(s*93,848,354),(49,9,18),'plate',3)
    cyl(tag+' bolt',(s*71,848,356),Y,6,30,'zinc')
    cyl(tag+' head',(s*71,836,356),Y,10,9,'steel',n=6)
    cyl(tag+' pipe band',(s*135,848,355),Y,28,12,'weld',bore=22.8)
for ob in parts:
    mesh=ob.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    if '.port.' in ob['occurrence'] and '.nut.' in ob['occurrence']:
        # At a thread exit Blender may join three collinear points on a
        # bearing plane. Change only the diagonal of that planar pair.
        for face in list(bm.faces):
            if not face.is_valid or face.calc_area()>1e-13:continue
            edge=max(face.edges,key=lambda e:e.calc_length())
            assert len(edge.link_faces)==2
            heights=[v.co.z for f in edge.link_faces for v in f.verts]
            assert max(heights)-min(heights)<1e-7
            assert bmesh.utils.edge_rotate(edge,True) is not None
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0,ob.name
    for face in bm.faces:face.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.64
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob['confidence']='E'
    ob['drawing']='EX-02573 / EX-02586' if ob['groupID']=='header' else 'EX-02586'
    mat=ob.active_material
    ob['finish']=mat.name
    if not mat.get('h6Surface'):continue
    uv=mesh.uv_layers.new(name='Formed surface')
    ctr=sum((v.co for v in mesh.vertices),V((0,0,0)))/len(mesh.vertices)
    for face in mesh.polygons:
        normals=[abs(q) for q in face.normal]
        axis=normals.index(max(normals))
        ref=None
        for idx in face.loop_indices:
            vert=mesh.vertices[mesh.loops[idx].vertex_index]
            x,y,z=vert.co
            if ob.get('sides'):
                n=ob['sides']
                u=(vert.index%n)/n
                v=(vert.index//n)/36
            elif mat==mats['shell']:
                if abs(face.normal.y)>.99:
                    u=.5+(x-ctr.x)/.14
                    v=.5+(z-ctr.z)/.14
                else:
                    u=math.atan2(z-ctr.z,x-ctr.x)/tau
                    v=.5+(y-ctr.y)/.21
            else:
                u,v=[(y,z),(x,z),(x,y)][axis]
                u/=.247
                v/=.247
            if ref is None:ref=u
            if mat==mats['tube'] or (mat==mats['shell'] and abs(face.normal.y)<=.99):u+=round(ref-u)
            uv.data[idx].uv=(u,v)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
assert len(parts)==len({o['occurrence'] for o in parts})
bpy.ops.export_scene.gltf(filepath=R+'dist/assets/upstream.glb',use_selection=True,use_active_scene=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_location=V((0,.42,.40))
        rv.view_distance=1.54
        rv.view_rotation=V((.28,-.1,1)).to_track_quat('-Z','Y')
bpy.ops.wm.save_as_mainfile(filepath=R+'.work/upstream-source.blend',copy=True,compress=True)
print('Exported H6 upstream',len(parts))
