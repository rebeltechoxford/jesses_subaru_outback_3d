"""EZ36D direct bucket valvetrain. Run after scripts/valve_layout.py in Blender 4.5."""
import bpy,bmesh,json,math
from math import pi,sin,cos,radians,atan2
from mathutils import Vector as V
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
assert bpy.app.background
d=json.loads((ROOT/'dist/valvetrain.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='EZ36 | Valves and dual AVCS'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
parts=[]
M={}
for key,title,color,metal,rough in [
 ('steel','Ground cam journals',(.48,.52,.58),.88,.23),
 ('blank','Forged cam core',(.132,.146,.17),.86,.42),
 ('face','Nitrided tappets',(.27,.31,.38),.83,.28),
 ('spring','Spring steel',(.15,.20,.28),.91,.25),
 ('seat','Stellite seat',(.31,.30,.27),.88,.3),
 ('bronze','Guide alloy',(.55,.28,.086),.78,.37),
 ('seal','Valve stem seals',(.032,.073,.071),.04,.46),
 ('vane','AVCS vane rotor',(.64,.34,.09),.82,.29),
 ('hot','Exhaust valve steel',(.35,.29,.26),.9,.36)]:
    mat=bpy.data.materials.new(title);mat.use_nodes=True;mat.diffuse_color=(*color,1)
    node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for key2,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:node.inputs[key2].default_value=value
    M[key]=mat
with bpy.data.libraries.load(str(ROOT/'blender/systems/EngineExterior.blend')) as (_,out):
    out.materials=['EZ36 / Cast aluminium']
M['cast']=out.materials[0]
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def mesh(key,label,mat,rows,loop=False,motion='fixed',**extras):
    n=len(rows[0]);m=len(rows);fs=[]
    if not loop:fs=[list(range(n)),list(range((m-1)*n,m*n))]
    for j in range(m if loop else m-1):
        a=j*n;b=(j+1)%m*n
        for i in range(n):
            h=(i+1)%n
            fs.append((a+i,a+h,b+h,b+i))
    name='vt.'+bank+'.'+kind+'.'+key
    geo=bpy.data.meshes.new(name)
    geo.from_pydata([p*.001 for row in rows for p in row],[],fs)
    geo.materials.append(M[mat])
    bm=bmesh.new();bm.from_mesh(geo)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert bm.calc_volume(signed=True)>0 and all(e.is_manifold and e.is_contiguous for e in bm.edges),name
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.47
    bm.to_mesh(geo);bm.free();geo.update()
    if mat=='cast':
        uv=geo.uv_layers.new(name='Cast grain')
        for f in geo.polygons:
            a=max(range(3),key=lambda j:abs(f.normal[j]))
            for i in f.loop_indices:
                pt=geo.vertices[geo.loops[i].vertex_index].co
                uv.data[i].uv=pt[(a+1)%3]/.124,pt[(a+2)%3]/.124
    o=bpy.data.objects.new(name,geo)
    scene.collection.objects.link(o)
    for k,value in dict(occurrence=name,channel=bank,kind=kind,part=label,finish=M[mat].name,
        groupID='valvetrain',motion=motion,drawing='ME-04445' if 'valveId' in extras else '104-H6 190–195' if key.startswith('avcs') else 'ME-03338',**extras).items():o[k]=value
    parts.append(o)
    return o
def turn(key,label,mat,c,a,profile,bore=0,n=40,closed=False,**props):
    u=a.orthogonal().normalized();v=a.cross(u)
    if bore:profile=profile+[(profile[-1][0],bore),(profile[0][0],bore)]
    rows=[[c+a*t+r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n)) for j in range(n)] for t,r in profile]
    return mesh(key,label,mat,rows,closed or bool(bore),**props)
def tube(key,label,mat,c,a,lo,hi,r,bore=0,**props):
    e=min(.32,(hi-lo)*.22,(r-bore)*.22)
    return turn(key,label,mat,c,a,[(lo,r-e),(lo+e,r),(hi-e,r),(hi,r-e)],bore,**props)
def helix(key,label,c,a,t,h,radius,wire,wraps,**props):
    u=a.orthogonal().normalized();v=a.cross(u)
    rows=[]
    count=int(wraps*40)
    for i in range(count+1):
        f=i/count;theta=f*wraps*2*pi
        e=u*cos(theta)+v*sin(theta)
        axis=(a*radius*wraps*2*pi-(-u*sin(theta)+v*cos(theta))*h).normalized()
        center=c+a*(t+f*h)+radius*e
        rows.append([center+wire*(cos(j*pi/6)*e+sin(j*pi/6)*axis) for j in range(12)])
    o=mesh(key,label,'spring',rows,**props)
    if 'valveId' in props:
        # Move the helix centers without scaling the wire diameter.
        o.shape_key_add(name='Installed')
        target=o.shape_key_add(name='Spring travel')
        target.slider_min=-1
        for j,p in enumerate(target.data):
            p.co-=a*(.001*d['events'][kind]['lift']*(j//12)/count)
def profile(g,t):
    u=t/g['half']
    return g['rise']*max(0,1-u*u)**g['exponent']
def disc(key,label,mat,C,pts,lo,hi,**props):
    return mesh(key,label,mat,[[C+X*x+Z*z+Y*y for x,z in pts] for y in (lo,hi)],**props)
for i,v in enumerate(d['valves']):
    bank=v['bank'];kind=v['kind'];g=d['events'][kind]
    n=v['n'];side=v['slot'];yt=v['y'];name=str(n)+side+'.'
    A=V(v['axis']);P=V(v['origin']);C=P+A*g['distance']
    peak=d['firing'].index(n)*120+g['mid']
    lift=max(0,profile(g,((360-peak)%720-360)/2)-g['lash'])
    data=dict(valveId=i,cylinder=n,initial=lift)
    moving=dict(motion='lift',**data)
    base=P-lift*A
    r=g['radius'];stem=g['stem']/2;L=g['length']
    # A tulip, keeper groove, tip and 45 degree conical seat.
    edge=1 if kind=='intake' else 1.2
    turn(name+'valve',kind.title()+' valve '+str(n)+side,'hot' if kind=='exhaust' else 'steel',base,A,
        [(0,r-.24),(.24,r),(edge,r),(edge+1.4,r-1.4),(edge+2.8,8.2),(5.6,5.5),(8,3.5),(12,stem),(96.2,stem),(96.6,2.28),(98.5,2.28),(99,stem),(L-.22,stem),(L,stem-.22)],n=56,**moving)
    turn(name+'seat','Valve seat insert','seat',P,A,[(edge+.1,r+1.31),(7.9,r+1.31),(7.9,r-1.83),(edge+2.05,r-1.83),(edge+.1,r+.12)],closed=True,n=56,**data)
    tube(name+'guide','Valve guide','bronze',P,A,30,70.2 if kind=='intake' else 72.3,5.1,2.758,n=64,**data)
    tube(name+'seal','Stem seal','seal',P,A,66,73,6.3,5.11,**data)
    tube(name+'spring.seat','Spring seat','seat',P,A,61.42,63,14.4,5.2,**data)
    helix(name+'spring','Valve spring',P,A,64.62,27.76-lift,11.3,1.6,5.25,motion='spring',**data)
    turn(name+'retainer','Spring retainer','steel',base,A,[(94,13.45),(95.2,13.45),(96.45,10),(97.2,6)],4.55,**moving)
    tube(name+'collet','Keeper pair envelope','blank',base,A,93.7,100,4.52,2.76,**moving)
    turn(name+'bucket','Direct bucket lifter','face',base,A,[(L+2.638,16.13),(L+2.3,16.483),(82.3,16.483),(82,16.25),(82,14.94),(L-.4,14.94),(L+.02,14.65)],n=64,**moving)
    # Convex cam from its flat-follower support function, h*n + h' * tangent.
    angle=atan2(-A.z,-A.x)+radians(peak/2)
    pts=[]
    for j in range(360):
        t=j-180;u=t/g['half'];a=angle+radians(t)
        h=18+profile(g,t)
        der=0 if abs(u)>=1 else -2*g['rise']*g['exponent']*u*(1-u*u)**(g['exponent']-1)/radians(g['half'])
        pts.append((h*cos(a)-der*sin(a),h*sin(a)+der*cos(a)))
    inner=[(10.04*cos(atan2(z,x)),10.04*sin(atan2(z,x))) for x,z in pts]
    mesh(name+'lobe','Cam lobe '+str(n)+side,'steel',[[C+Y*y+X*x+Z*z for x,z in shape] for shape,y in [(pts,-5.5),(pts,5.5),(inner,5.5),(inner,-5.5)]],loop=True,motion='cam',**data)
for bank,b in d['banks'].items():
    for kind,s in [('intake',1),('exhaust',-1)]:
        k=b['k'];D=b['depth'];C=V((d['camX']*k,0,d['camZ']*s))
        cam=dict(motion='cam')
        tube('shaft',kind.title()+' camshaft','blank',C,Y,-D+9.9,174,10,3.8,**cam)
        for j,y in enumerate(b['journals']):
            r=18.978 if not j else 12.978
            width=5.85 if j==0 else 5.7
            tube('journal.'+str(j),'Cam journal '+str(j+1),'steel',C,Y,y-width,y+width,r,10.03,n=80,**cam)
            outer=21.05 if not j else 18.7
            tube('cap.'+str(j),'Front cap' if not j else 'Cam bearing cap '+str(j+1),'cast',C,Y,y-width+.3,y+width-.3,outer,r+.04,n=96)
            for hand in [-1,1]:
                loc=C+Y*(y+3.75 if j==0 else y)+Z*hand*(outer+(2.45 if not j else 3.1))
                tag=str(j)+'.'+str(hand)
                tube('stand.'+tag,'Cam carrier pedestal','cast',loc,X*k,-43.43,6,4.02 if not j else 4.75,2.6)
                tube('cap.bolt.'+tag,'Cap fastener','steel',loc,X*k,6.02,10.6,3.9 if not j else 4.5,n=6)
        for j in [-1,1]:
            tube('band.'+str(j),'Oil feed land','steel',C,Y,-177+j*1.8,-175+j*1.8,15.8,10.05,**cam)
        tube('signal','Cam sensor reluctor','face',C,Y,149,153.5,15.9,10.04,**cam)
        for j in [0,1,3]:
            a=j*pi/2
            tube('tooth.'+str(j),'Reluctor feature','blank',C+16*(cos(a)*X+sin(a)*Z),Y,149.2,153.3,2.4,n=16,**cam)
        # The two oil control valves per bank are located on the front cap.
        Q=C-k*33*X-s*16*Z
        turn('ocv','Oil control spool valve','steel',Q,Y,[(-173,6),(-171,7.3),(-168,7.3),(-167,5.4),(-162,5.4)],2.4)
        for j in range(3):tube('ocv.seal.'+str(j),'Oil control valve seal','seal',Q,Y,-166.9+j*1.6,-165.8+j*1.6,6.6,5.42)
        tube('ocv.filter','Oil feed screen','bronze',Q,Y,-162,-160.2,4.5,2.6)
        # H6 photos 190–195. Sprocket-driven stops alternate with cam vanes.
        A=C-Y*D
        back=tube('avcs.back','Phaser back plate','face',A,Y,9.64,10.95,40.8,11,motion='stator')
        turn('avcs.hub','AVCS rotor hub','vane',A,Y,[(1.88,15.65),(2.2,15.9),(9.55,15.9),(9.55,10),(9.9,10)],5.2,**cam)
        def sector(j,rotor):
            angle=radians(j*120+((12.5 if s>0 else -10) if rotor else 60))
            width=radians(13 if rotor else 29)
            inner,outer=(15.8,36.28) if rotor else (16.22,36.33)
            pts=[(r*cos(a),r*sin(a)) for r,sign in [(outer,1),(inner,-1)] for a in [angle+sign*width*(i/14-1) for i in range(29)]]
            return disc('avcs.'+('rotor.' if rotor else 'stop.')+str(j),'Rotor vane' if rotor else 'Sprocket chamber wall','vane' if rotor else 'face',A,pts,1.94,9.49,motion='cam' if rotor else 'stator')
        vanes=[sector(j,True) for j in range(3)]
        for j in range(3):sector(j,False)
        pin=radians(12.5 if s>0 else -10)
        lock=A+25*(cos(pin)*X+sin(pin)*Z)
        cutter=tube('tool','Tool','steel',lock,Y,0,13,3.88,n=36)
        bpy.context.view_layer.update()
        for obj in [vanes[0],back]:
            mod=obj.modifiers.new('Lock pin bore','BOOLEAN')
            mod.operation='DIFFERENCE';mod.object=cutter
            bpy.context.view_layer.objects.active=obj
            bpy.ops.object.modifier_apply(modifier=mod.name)
            obj.data.materials.clear();obj.data.materials.append(M['vane' if obj==vanes[0] else 'face'])
        parts.remove(cutter);bpy.data.objects.remove(cutter,do_unlink=True)
        tube('avcs.lock','AVCS lock pin','steel',lock,Y,3.24,10.7,3.7,motion='pin')
        if s<0:helix('avcs.return','Exhaust return spring',A,Y,12,6.6,18.6,.91,3.05,motion='stator')
assert len(parts)==len({o['occurrence'] for o in parts})
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(ROOT/'dist/assets/ez36-valves.glb'),use_selection=True,export_extras=True,export_yup=True,export_format='GLB')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/EngineValvetrain.blend'),compress=True)
print('Valvetrain meshes',len(parts))
