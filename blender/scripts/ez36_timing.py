"""Standalone EZ36D timing drive and pump section in crank-local mm (Blender 4.5)."""
import bpy,bmesh,json,math
from math import pi,sin,cos,atan2,hypot
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
data=json.loads((ROOT/'dist/timing-layout.json').read_text())
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name='EZ36 | Timing and oil pump'
S.unit_settings.system='METRIC'
S.unit_settings.length_unit='MILLIMETERS'
M={}
for k,title,col,metal,rough in [
('edge','Polished link steel',(.49,.525,.56),.85,.31),
('side','Blued link steel',(.19,.23,.285),.86,.4),
('gold','Gold timing index',(.98,.485,.04),.55,.29),
('blue','Blue timing index',(.028,.26,.85),.42,.31),
('hub','Turned alloy',(.55,.57,.59),.8,.3),
('gear','Machined sprocket steel',(.26,.3,.34),.92,.29),
('dark','Phosphate steel',(.074,.086,.113),.78,.39),
('slide','Amber wear strip',(.51,.245,.081),0,.46),
('seal','Pump seals',(.019,.024,.026),0,.68),
('oil','Oil film',(.115,.049,.009),.13,.15),
('ring','Sintered outer rotor',(.33,.365,.39),.82,.41),
('coat','Drive pin',(.64,.48,.23),.86,.26)]:
    m=bpy.data.materials.new(title);m.use_nodes=True;m.diffuse_color=(*col,1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for attr,v in [('Base Color',(*col,1)),('Metallic',metal),('Roughness',rough)]:bs.inputs[attr].default_value=v
    M[k]=m
with bpy.data.libraries.load(str(ROOT/'blender/systems/EngineExterior.blend')) as (lib,out):
    out.materials=['EZ36 / Cast aluminium']
M['cast']=out.materials[0]
parts=[];cache={}
recut=json.loads((ROOT/'.work/oil06/layout.json').read_text())['changes']
def build(key,label,mat,pts,faces,c=(0,0),rot=0,shared=None,**props):
    name='tm.'+bank+'.'+key
    mesh=cache.get(shared)
    if mesh is None:
        mesh=bpy.data.meshes.new(name)
        if name in recut:
            assert not rot
            points,faces=recut[name]
            pts=[(x-c[0],z-c[1],-y) for x,y,z in points]
        mesh.from_pydata([(x*.001,-y*.001,z*.001) for x,z,y in pts],[],faces)
        mesh.materials.append(M[mat])
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,name
        assert min(f.calc_area() for f in bm.faces)>1e-15,name
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<.55
        bm.to_mesh(mesh);bm.free();mesh.update()
        if mat=='cast':
            uv=mesh.uv_layers.new(name='Casting')
            for f in mesh.polygons:
                ax=max(range(3),key=lambda i:abs(f.normal[i]))
                for i in f.loop_indices:
                    p=mesh.vertices[mesh.loops[i].vertex_index].co
                    uv.data[i].uv=(p[(ax+1)%3]/.12,p[(ax+2)%3]/.12)
        if shared:cache[shared]=mesh
    o=bpy.data.objects.new(name,mesh);S.collection.objects.link(o)
    o.location=(c[0]*.001,0,c[1]*.001);o.rotation_euler[1]=-rot
    for k,v in dict(occurrence=name,groupID='timingStudy',channel=bank,part=label,finish=M[mat].name,phase06=True,
                    drawing='LU-02509' if bank=='pump' else 'ME-04428',**props).items():o[k]=v
    parts.append(o)
    return o

def u(a):return cos(a),sin(a)
def pt(c,r,a):return (c[0]+r*cos(a),c[1]+r*sin(a))
def solid(poly,y,h):
    n=len(poly)
    return ([(x,z,d) for d in [y-h/2,y+h/2] for x,z in poly],
            [list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def rim(rows):
    n=len(rows[0]);f=[]
    for j in range(len(rows)):
        a=j*n;b=(j+1)%len(rows)*n
        for i in range(n):
            k=(i+1)%n;f.append((a+i,a+k,b+k,b+i))
    return [p for row in rows for p in row],f
def circle(r,n,phase=0):return [pt((0,0),r,i*2*pi/n+phase) for i in range(n)]
def ring(outline,inside,y,h):
    return rim([[(x,z,d) for x,z in row] for row,d in [(outline,y-h/2),(outline,y+h/2),(inside,y+h/2),(inside,y-h/2)]])
def join(*geos):
    pts=[];fs=[]
    for vs,faces in geos:
        fs.extend([i+len(pts) for i in f] for f in faces);pts.extend(vs)
    return pts,fs
def cyl(key,label,mat,c,y,r,h,hole=0,n=48,**props):
    e=min(.46,h*.21,r*.12,(r-hole)*.23)
    if hole:
        vs,fs=rim([[(x,z,d) for x,z in circle(rad,n)] for rad,d in [(r-e,y-h/2),(r,y-h/2+e),(r,y+h/2-e),(r-e,y+h/2),(hole,y+h/2),(hole,y-h/2)]])
    else:vs,fs=solid(circle(r,n),y,h)
    return build(key,label,mat,vs,fs,c,**props)
def shoe(pts,lo,hi):
    def line(i,h):
        x,z=pts[i]
        a,b=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]
        dx=b[0]-a[0];dz=b[1]-a[1];d=h/hypot(dx,dz)
        return (x-d*dz,z+d*dx)
    return [line(i,lo) for i in range(len(pts))]+[line(i,hi) for i in reversed(range(len(pts)))]
def post(key,label,mat,a,b,r,n=24):
    A=Vector(a);B=Vector(b);d=(B-A).normalized()
    e=d.orthogonal().normalized();g=d.cross(e)
    v=[tuple(c+r*(e*cos(t*2*pi/n)+g*sin(t*2*pi/n))) for c in (A,B) for t in range(n)]
    return build(key,label,mat,v,solid(circle(r,n),0,1)[1])
def sample(s):
    t=s*12/P
    i=math.floor(t)
    f=t-i
    return tuple(a+(b-a)*f for a,b in zip(line[i%len(line)],line[(i+1)%len(line)]))
def guide(i,mode,sign,start,end):
    a,b=route['spans'][i];c=a+(b-a)*start;d=a+(b-a)*end
    path=[sample(c+(d-c)*t/60) for t in range(61)]
    lever=mode=='lever'
    lab={'lever':'Tensioner arm','cam':'Between-cam guide','guide':'Fixed chain guide'}[mode]
    inner=4.1 if bank=='main' else 3.7
    w=10 if mode=='cam' else 14 if bank=='main' else 18
    def strip(k,label,m,r1,r2,depth,h):
        build(mode+'.'+k,label,m,*solid(shoe(path,sign*r1,sign*r2),depth,h))
    strip('track',lab+' slipper','slide',inner,inner+2.6,Y,9)
    strip('web',lab+' casting','cast',inner+2.6,w,Y,6)
    strip('rib',lab+' flange','hub',w-1.8,w,Y+3.7,1.4)
    strip('lip',lab+' edge','hub',inner+2.6,inner+4,Y+3.7,1.4)
    face=shoe(path,sign*(w+inner+2.6)/2,sign*w)
    for j in ([54] if lever else [7,53]):
        p=face[j]
        cyl(mode+'.pivot.'+str(j),lab+' shaft','hub',p,Y+3.7,5,2.4)
        cyl(mode+'.hex.'+str(j),lab+' bolt','dark',p,Y+6.2,3.7,2.6,n=6)
    for j in (16,31,46):
        if mode!='cam':
            post(mode+'.brace.'+str(j),lab+' rib','hub',(*face[j],Y+3.55),(*face[-1-j],Y+3.55),.96)
    if lever:
        j=14 if bank!='LH' else 41
        ax=face[-1-j]
        v=Vector(ax)-Vector(face[j]);v.normalize()
        # Main adjuster mounts forward of the block face at Y=-181.
        pad=Y+(3 if bank=='main' else 0)
        def endpt(s):return (*tuple(Vector(ax)+v*s),pad)
        for k,aa,bb,r,mat in [('plunger',0,12,4,'edge'),('body',12,40,8,'cast'),('foot',40,44,9,'hub')]:
            post('adjuster.'+k,'Hydraulic tensioner '+k,mat,endpt(aa),endpt(bb),r)
        for j in (-1,1):
            x,z,_=endpt(31);p=(x+j*v.y*9,z-j*v.x*9)
            cyl('adjuster.lug.'+str(j),'Tensioner ear','cast',p,pad,5.8,8)
            cyl('adjuster.bolt.'+str(j),'Tensioner bolt','dark',p,pad+5.5,4,3,n=6)
for route in data['routes']:
    bank=route['key'];Y=route['depth'];P=route['pitch'];line=route['samples']
    marks={}
    for g in route['gears']:
        k=g['key'];n=g['n'];r=g['r'];c=(g['x'],g['z'])
        info=dict(orbit=k,rate=-1.0 if g['reverse'] else 1.0 if k=='crank' else .5)
        label=dict(crank='Crank sprocket',idler='Compound idler',intake='Intake AVCS',exhaust='Exhaust AVCS',water='Water pump')[k]
        # Each valley is centered on a chain pin. Profile is a running proxy.
        a=g['phase'];outer=[]
        for j in range(n):
            for f,h in [(0,-2.55),(.14,-2.3),(.245,-1.6),(.32,.5),(.39,1.65),(.61,1.65),(.68,.5),(.755,-1.6),(.86,-2.3)]:
                outer.append(pt((0,0),r+h,a+2*pi*(j+f)/n))
        hole=15 if k=='crank' else 9
        build(k+'.wheel',label+' gear','gear',*ring(outer,circle(hole,len(outer),a),Y,3.6),c,teeth=n,**info)
        if k in ('intake','exhaust'):
            cyl(k+'.drum',label+' phaser shell','dark',c,Y-5.7,41,7.8,36.5,**info)
            cyl(k+'.cap',label+' cover','hub',c,Y+5,42,6.4,9,**info)
            cyl(k+'.band',label+' turned rim','edge',c,Y+8.8,40,1.2,37,**info)
            cyl(k+'.collar',label+' boss','gear',c,Y+9.5,19,2.6,9,**info)
            cyl(k+'.hex',label+' central bolt','dark',c,Y+11.8,11,5,n=6,**info)
            for j in range(5):
                cyl(k+'.bolt.'+str(j),label+' cover fastener','dark',pt(c,30,j*2*pi/5),Y+9.6,3.75,2.8,n=6,**info)
        elif k=='idler':
            cyl(k+'.drum',label+' web','hub',c,Y+4.6,r-8,5.6,9,**info)
            cyl(k+'.seat',label+' seat','dark',c,Y+9,r-25,3.2,9,**info)
            for j in range(4):
                cyl(k+'.port.'+str(j),label+' recess','dark',pt(c,r-16,j*pi/2),Y+7.55,4.9,.3,**info)
            if bank=='RH':cyl('idler.hex','Idler bolt','gear',c,Y+13,13,6,n=6,**info)
        else:
            hole=15 if k=='crank' else 9
            cyl(k+'.boss',label+' hub','dark',c,Y+4.9,r-6,6.2,hole,**info)
            if k=='water':
                cyl(k+'.shaft',label+' spindle','hub',c,Y-1,8.96,21,**info)
                cyl(k+'.cap',label+' face','edge',c,Y+10,15,3,7,**info)
        if 'mark' in g:
            color='gold' if k in ('crank','idler') else 'blue'
            marks[g['mark']]=color
            cyl(k+'.index',label+' index','gold' if color=='gold' else 'blue',pt(c,r-5.3,g['dot']),Y+2.35,1.85,1.1,**info)
    # Alternating paired plates, pin lands and rollers. Shared mesh data across links.
    for j in range(route['count']):
        s=route['offset']+j*P;c=sample(s);q=sample(s+P)
        angle=atan2(q[1]-c[1],q[0]-c[0])
        col=marks.get(j,'edge' if j%2==0 else 'side')
        rad=P*.35
        outline=[pt((P,0),rad,-pi/2+i*pi/10) for i in range(11)]+[pt((0,0),rad,pi/2+i*pi/10) for i in range(11)]
        off=3.94 if j%2==0 else 2.64
        prop=dict(link=j,marker=marks.get(j,''))
        build('link.'+str(j),'Chain plate pair '+str(j+1),col,
              *join(*(solid(outline,Y+d*off,1.03) for d in (-1,1))),c,angle,(bank,col,j%2),**prop)
        pin=rim([[(x,z,Y+d) for x,z in circle(r,16)] for r,d in
                 [(1.52,-4.95),(1.52,-2.08),(2.02,-2.08),(2.02,2.08),(1.52,2.08),(1.52,4.95),(.16,4.95),(.16,-4.95)]])
        build('pin.'+str(j),'Chain roller '+str(j+1),'gear',*pin,c,angle,(bank,'pin'),**prop)
    if bank=='main':
        guide(1,'guide',1,.14,.87)
        guide(0,'lever',1,.15,.86)
    elif bank=='RH':
        guide(0,'guide',1,.07,.94)
        guide(1,'lever',1,.09,.88)
        guide(2,'cam',-1,.328,.672)
    else:
        guide(1,'guide',1,.08,.82)
        guide(3,'lever',1,.1,.89)
        guide(0,'cam',-1,.328,.672)
bank='pump'
p=data['pump'];z=data['idlerZ'];c=(0,z);ecc=(-p['e'],z)
w=p['width'];r=p['diameter']/2
cyl('shaft','Idler drive shaft','gear',c,175,8.95,84,**dict(orbit='inner',rate=.5))
cyl('pin','Oil pump locating pin','coat',(0,z-14),179,3.2,14,orbit='inner',rate=.5)
cyl('coupling','Drive flange','hub',c,172,20,8,9,orbit='inner',rate=.5)
build('rotor','Inner rotor · 7 lobes','hub',*ring(p['inner'],circle(9,len(p['inner'])),141,w),c,orbit='inner',rate=.5,teeth=7)
build('annulus','Outer rotor · 8 lobes','ring',*ring(circle(r,len(p['outer'])),p['outer'],141,w),ecc,orbit='outer',rate=.4375,teeth=8)
cyl('housing','Oil pump body','cast',ecc,141,47,30.5,38.19,n=144)
cyl('back','Cavity back plate','dark',ecc,122,47,7.4,11.6,n=96)
cyl('lid','Front pump cover','cast',ecc,160,47,7.45,12,n=96,cover=True)
cyl('seal','Shaft seal','seal',c,165,17,2.5,9,cover=True)
for j in range(6):
    # Keep upper bosses and oil seats under the crankcase split.
    v=pt(ecc,46,j*pi/3)
    cyl('ear.'+str(j),'Oil pump mounting boss','cast',v,141,7,40,3.4)
    cyl('bolt.'+str(j),'Cover bolt','gear',v,163,5,6,n=6,cover=True)
for j in [-1,1]:
    v=(ecc[0]+j*53,z+25)
    cyl('port.'+str(j),'Oil passage seat','cast',v,132,12,22,7)
    cyl('oring.'+str(j),'Upper pan O-ring','seal',v,144,9.5,2,7)
post('pickup','Strainer neck','cast',(0,z-41,131),(0,z-68,120),12)
post('bend','Oil pickup elbow','cast',(0,z-68,120),(0,z-68,74),12)
cyl('screen','Pickup strainer bell','gear',(0,z-68),68,24,10,10)
for j in range(-3,4):
    post('grate.'+str(j),'Strainer rib','edge',(-12,z-68+3*j,62),(12,z-68+3*j,62),.74,10)
assert len({o['occurrence'] for o in parts})==len(parts)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(ROOT/'dist/assets/ez36-timing.glb'),use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/EngineTiming.blend'),compress=True)
print('Timing study',len(parts),'meshes',len(M),'materials')
