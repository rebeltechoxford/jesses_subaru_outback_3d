"""Phase 10 · US 2010 Outback H6 VTD five speed. Background Blender 4.5.
See documentation/phase10.md for the fit limits and evidence register.
"""
import bpy, bmesh, math, json, sys
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[2]
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name="BR | TG5D8CJAAA · 5AT and VTD"
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
labels=dict(cast="Cast aluminium",seal="Black elastomer",plate="Pressed steel",gear="Ground steel",bright="Bright steel",bolt="Plated hardware",pan="Sump enamel",fiber="Composite gasket",poly="Connector polymer",wire="Winding copper",gold="Safety yellow nylon")
with bpy.data.libraries.load(str(ROOT/"blender/systems/EngineExterior.blend")) as (src,dst):
    dst.materials=['EZ36 / '+v for v in labels.values()]
materials=dict(zip(labels,dst.materials))
assert all(materials.values()),materials
coll={}
for i in ['Converter','Pump','Gear train','Clutches','VTD','Case','Control','ATF','Front final','Rear final','Propeller','Front axles','Rear axles']:
    coll[i]=bpy.data.collections.new(i)
    scene.collection.children.link(coll[i])
X,Y,Z=(V(a) for a in [(1,0,0),(0,1,0),(0,0,1)])
C=Z*590
D=Z*429
def start(k,ref,s='centre'):
    global section,drawing,side
    section=k;drawing=ref;side=s
def emit(name,vs,fs,mat='cast',**kw):
    group='transmission' if section in ['Converter','Pump','Gear train','Clutches','VTD','Case','Control','ATF'] else 'differential' if 'final' in section else 'drivetrain'
    key='p10.'+section.replace(' ','.')+'.'+side+'.'+name.replace(' ','.')
    assert bpy.data.objects.get(key) is None,key
    m=bpy.data.meshes.new(key);m.from_pydata([p*.001 for p in vs],[],fs);m.update()
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    assert bm.calc_volume(signed=True)>0 and all(e.is_manifold and e.is_contiguous for e in bm.edges),name
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<.54
    bm.to_mesh(m);bm.free();m.update()
    project(m)
    o=bpy.data.objects.new(key,m);coll[section].objects.link(o);m.materials.append(materials[mat])
    for k,v in dict(occurrence=key,part=name,channel=side,section=section,groupID=group,drawing=drawing,finish=labels[mat],confidence='E',basis='Factory layout study. Fit and profiles estimated.',**kw).items():o[k]=v
    return o
def project(m):
    uv=m.uv_layers.active or m.uv_layers.new(name='Drive')
    for f in m.polygons:
        a=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:
            q=m.vertices[m.loops[j].vertex_index].co
            uv.data[j].uv=(q[(a+1)%3]/.13,q[(a+2)%3]/.13)
def bore(housing,tool):
    mod=housing.modifiers.new("Pinion throat","BOOLEAN")
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
    bpy.context.view_layer.objects.active=housing
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(housing.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(housing.data);bm.free()
    housing.data.update();project(housing.data)
def loft(name,rows,mat,loop=False,**kw):
    n=len(rows[0]);h=len(rows)
    fs=[]
    for j in range(h if loop else h-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;c=(j+1)%h*n
            fs.append([a,b,c+(i+1)%n,c+i])
    if not loop:fs.extend([list(range(n-1,-1,-1)),list(range((h-1)*n,h*n))])
    return emit(name,[p for row in rows for p in row],fs,mat,**kw)
def tube(name,org,axis,profile,mat='cast',n=32,loop=True,phase=0,**kw):
    u=(Y if abs(axis.dot(X))>.8 else X)
    u=(u-u.dot(axis)*axis).normalized()
    v=axis.cross(u)
    rows=[[org+axis*y+(u*cos(a)+v*sin(a))*r for a in [phase+tau*j/n for j in range(n)]] for y,r in profile]
    return loft(name,rows,mat,loop,**kw)
def cyl(name,p,q,r,mat='gear',hole=0,n=28,**kw):
    p,q=V(p),V(q);length=(q-p).length
    return tube(name,p,(q-p).normalized(),[(0,r),(length,r)]+([(length,hole),(0,hole)] if hole else []),mat,n,bool(hole),**kw)
def box(name,p,d,mat='cast',axis=Y,a=0):
    from mathutils import Quaternion
    Q=Quaternion(axis,a)
    return loft(name,[[V(p)+Q@V((i*d[0]/2,j*d[1]/2,k*d[2]/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (-1,1)],mat)
def shaft(name,y0,y1,r,mat='gear',hole=0,org=C,n=40,**kw):
    return cyl(name,org+Y*y0,org+Y*y1,r,mat,hole,n,**kw)
def cog(name,p,axis,width,teeth,pitch,rim,inside=False,phase=0,helix=0):
    # Symmetric tooth approximations. Pitch radii are shared within each set.
    u=Y if axis==X else X;v=axis.cross(u);mod=2*pitch/teeth
    profile=[(-.5,-.83),(-.34,-.83),(-.15,.76),(.15,.76),(.34,-.83)]
    rows=[]
    for y,toothed in [(0,True),(width,True),(width,False),(0,False)]:
        row=[]
        for i in range(teeth):
            for f,h in profile:
                a=phase+tau*(i+f)/teeth+helix*y/width
                r=pitch+mod*h*(-1 if inside else 1) if toothed else rim
                row.append(p+axis*y+(u*cos(a)+v*sin(a))*r)
        rows.append(row)
    return loft(name,rows,'gear',True,teeth=teeth)
def polyline(name,ps,r,mat):
    points=[V(p) for p in ps]
    dirs=[(b-a).normalized() for a,b in zip(points,points[1:])]
    rows=[];prev=dirs[0];u=prev.orthogonal().normalized()
    for i,p in enumerate(points):
        t=(dirs[max(0,i-1)]+dirs[min(i,len(dirs)-1)]).normalized()
        u=prev.rotation_difference(t)@u;v=t.cross(u)
        rows.append([p+r*(u*cos(j*tau/16)+v*sin(j*tau/16)) for j in range(16)])
        prev=t
    return loft(name,rows,mat)
def circle(y,r,n,org=C):
    for i in range(n):
        a=tau*i/n
        yield i,org+Y*y+r*(X*cos(a)+Z*sin(a)),a
def pack(label,y,count,ri,ro,org=C):
    for i in range(count):
        t=y+i*3.4
        shaft(label+' drive plate '+str(i+1),t,t+1.8,ro,'fiber',ri,org)
        shaft(label+' driven plate '+str(i+1),t+1.9,t+3.26,ro+1.6,'bright',ri+2,org)
    shaft(label+' piston',y-4,y,ro+2,'cast',ri,org)
    shaft(label+' piston seal',y-3,y-1.1,ro+3.1,'seal',ro+2,org)
    shaft(label+' retainer',y+count*3.4,y+count*3.4+2,ro+2,'bolt',ri,org)
    shaft(label+' hub',y-4,y+count*3.4+2,ri,'plate',ri-3,org)
def converter():
    start('Converter','5AT-2 · AT-05549')
    tube('Torque converter shell',C,Y,[(-56,20),(-56,104),(-49,117),(-37,123),(18,123),(37,114),(49,93),(54,41),(54,22),(49,22),(49,39),(45,90),(33,110),(16,118),(-36,118),(-46,112),(-51,102),(-51,20)],'plate',n=72,nominalOD=246)
    shaft('Circumferential weld',-7,-4,124.5,'plate',123)
    shaft('Cover pilot',-56,-51,20)
    for i,p,a in circle(-60,111,4):
        q=C+Y*(-60)+115*(X*cos(a+.074)+Z*sin(a+.074))
        cyl('Drive lug '+str(i),q,q+Y*8,7,'plate',4.5)
    shaft('Lock-up lining',-51,-49,101,'fiber',77)
    shaft('Lock-up piston',-49,-45,100,'plate',26)
    shaft('Turbine hub',-43,-12,27,'gear',15)
    shaft('Turbine backing',-43,-40,96,'plate',27)
    shaft('Stator sprag race',-11,18,32,'gear',21)
    shaft('Stator carrier',-9,15,46,'plate',32)
    shaft('Impeller backing',37,41,92,'plate',22)
    for label,begin,end,r,outer,n,lean in [('Impeller',4,36,50,105,27,.14),('Turbine',-39,2,50,106,29,-.12),('Stator',-8,14,46,49,15,.28)]:
        for i in range(n):
            rows=[]
            for j in range(5):
                f=j/4;ang=i*tau/n+lean*f
                c=C+Y*(begin+f*(end-begin))
                rows.append([c+rr*(X*cos(a)+Z*sin(a)) for rr,a in [(r,ang),(r,ang+.024),(outer,ang+.024),(outer,ang)]])
            loft(label+' vane '+str(i+1),rows,'bright')
    shaft('Impeller sleeve',41,69,22,'bright',20)
    shaft('Stator shaft',-11,112,20,'gear',15.3)
    shaft('Turbine input',-39,425,15,'gear')
    start('Pump','5AT-2 · AT-05572')
    shaft('Oil pump cover',64,70,99,'cast',22.1)
    for teeth,r,inside,offset,base in [(9,30,20.25,0,'inner'),(10,33.7,47,3.3,'outer')]:
        rows=[]
        for t,f in [(70,1),(84,1),(84,0),(70,0)]:
            p=C+Y*t+X*offset
            rows.append([p+(X*cos(a)+Z*sin(a))*((r+(-1 if offset else 1)*2.2*cos(teeth*a)) if f else inside) for a in [j*tau/180 for j in range(180)]])
        loft('Pump '+base+' rotor',rows,'gear',True,teeth=teeth)
    shaft('Oil pump body',70,84,101,'cast',48,C+X*3.3)
    shaft('Oil pump back plate',84,89,101,'cast',20.1)
    for i,p,a in circle(89,94,10):
        cyl('Oil pump bolt '+str(i+1),p,p+Y*5,4.7,'bolt',0,6)

def gears():
    start('Gear train','5AT-2 · AT-05573')
    for label,y,sun,planet,ring,mod in [('Front',134,50,28,106,1.37),('Middle',221,42,18,78,1.79),('Rear',310,62,24,110,1.32)]:
        width=22
        p=C+Y*y
        cog(label+' sun',p,Y,width,sun,mod*sun/2,15.5)
        cog(label+' annulus',p,Y,width,ring,mod*ring/2,84,True)
        for i,q,a in circle(y,mod*(sun+planet)/2,4):
            cog(label+' planet '+str(i+1),q,Y,width,planet,mod*planet/2,6.8,False,((sun+planet)*a+pi)/planet)
            cyl(label+' planet pin '+str(i+1),q-Y*.2,q+Y*22.2,6.7)
        for i in [y-4.2,y+22.2]:
            shaft(label+' carrier '+str(i),i,i+4,70,'plate',20)
    shaft('Output shaft',425,514,16,'gear')
    for j,y in enumerate((115,184,214,248,296,344,385,423)):
        shaft('Thrust washer '+str(j+1),y,y+1.2,27,'bright',15.2)
    for j,y in enumerate((117,387)):
        shaft('One way clutch outer race '+str(j+1),y,y+12,35,'gear',30)
        shaft('One way clutch inner race '+str(j+1),y,y+12,24,'gear',15.3)
        for i,p,a in circle(y,27,12):
            cyl('Sprag '+str(j+1)+'-'+str(i+1),p,p+12*Y,2.9,'bright',0,12)
    start('Clutches','5AT-2 · AT-05572 / 02019 / 05559')
    for label,y,count in [('Front brake',103,2),('Input clutch',165,6),('High low reverse',197,4),('Direct clutch',258,5),('Reverse brake',283,5),('Forward brake',349,5)]:
        pack(label,y,count,39,81)
        shaft(label+' drum',y-4,y+3.4*count+2,88,'plate',85)
    start('VTD','5AT-3 · AT-05595')
    cog('Transfer 41T drive',C+Y*435,Y,24,41,80.5,16.1,False,0,.086)
    cog('Transfer 41T driven',D+Y*435,Y,24,41,80.5,16.1,False,pi/41,-.086)
    # Compound planet center differential. Tooth counts here are schematic.
    cog('VTD sun',C+Y*471,Y,26,32,36,16.1)
    cog('VTD ring',C+Y*471,Y,26,68,76.5,83,True)
    for i,p,a in circle(471,56.25,4):
        cog('Compound pinion '+str(i),p,Y,26,18,20.25,8,False,((32+18)*a+pi)/18)
        cyl('Transfer pin '+str(i),p-Y*1,p+Y*27,7.9)
    for j in (466,498):shaft('Planet carrier '+str(j),j,j+4,75,'cast',16.2)
    pack('VTD transfer clutch',520,3,32,62)
    shaft('Rear transfer end bearing',534,544,45,'bolt',17)
    shaft('VTD output end',514,550,16,'gear')
    shaft('Drive pinion shaft',98,410,16,'gear',8,D)
    # Lower output rides at the propeller station.
    shaft('Driven transfer shaft',410,938,16,'gear',0,D)
    shaft('Stationary pinion sleeve',98,410,21,'cast',16.1,D)
    for i,y in enumerate((482,514,548,919)):
        shaft('Transfer bearing '+str(i),y,y+14,28 if i<3 else 20,'bright',16.2,D)
        shaft('Transfer bearing seat '+str(i),y,y+14,(39,36,35,22)[i],'cast',28 if i<3 else 20,D)
def housings():
    start('Case','AT-05549 · AT-05574 · AT-05595')
    tube('Converter bell',C,Y,[(-74,144),(-68,144),(-68,138),(34,137),(70,118),(90,118),(90,107),(66,107),(32,130),(-74,130)],n=64)
    for i in range(12):
        a=tau*(i+.5)/12
        p=C-66*Y+141*(X*cos(a)+Z*sin(a))
        cyl('Bell ear '+str(i),p-8*Y,p+6*Y,9,'cast',5.5)
        cyl('Bell fastener '+str(i),p+6*Y,p+12*Y,7,'bolt',0,6)
    for i,p,a in circle(-67,139,16):
        if i in (2,3,12):continue
        box('Bell web '+str(i),p+50*Y,(8,100,4),'cast',Y,-a)
    tube('Transmission barrel',C,Y,[(90,117),(109,117),(127,104),(407,104),(417,109),(429,109),(429,95),(118,95),(106,107),(90,107)],n=56)
    for i,y in enumerate((138,186,234,282,330,378)):
        shaft('Barrel hoop '+str(i),y,y+5,109,'cast',104)
    for i,p,a in circle(259,106,14):
        if sin(a)<-.9:continue
        box('Barrel stringer '+str(i),p,(7,270,5),'cast',Y,-a)
    tube('Transfer housing',C,Y,[(464,98),(500,98),(533,78),(551,56),(555,26),(555,20),(546,20),(546,50),(533,68),(505,88),(464,92)],n=48)
    # Single figure-eight window across both transfer gear pitches.
    rows=[]
    for y,r in [(429,90),(464,90),(464,85),(429,85)]:
        rows.append([q+Y*y+r*(X*cos(a)+Z*sin(a)) for q,j in [(C,0),(D,1)] for a in [(j+i/24)*pi for i in range(25)]])
    loft("Transfer bridge",rows,'cast',True)
    tube('Output case',D,Y,[(464,72),(485,52),(524,47),(565,43),(690,39),(736,32),(820,32),(927,38),(940,33),(940,27),(930,27),(820,23),(736,23),(565,36),(520,37),(484,41),(464,64)],n=48)
    for j,y in enumerate((566,611,658,911)):
        shaft('Tail collar '+str(j),y,y+7,46 if j<3 else 40,'cast',(43,42,40,37)[j],D)
    for i,p,a in circle(430,102,12):
        if sin(a)<-.68:continue
        cyl('Extension stud '+str(i),p-Y*2,p+Y*20,6.2,'bolt',0,6)
    shaft('Output lip seal',939,946,27,'seal',21,D)
    shaft('Slip yoke barrel',938,1046,21,'bright',14,D)
    shaft('Yoke dust protection',947,963,32,'pan',21,D)
    start('Control','AT-05574 · AT-04871')
    box('Valve block',(0,295,473),(175,221,16))
    box('Separator gasket',(0,295,464),(175,221,2),'fiber')
    box('Control gallery plate',(0,295,459),(175,221,8),'plate')
    for i in range(8):
        x=(i-3.5)*20
        cyl('Spool land '+str(i+1),(x,190,483.6),(x,400,483.6),2.45,'bolt',1.2,20)
    for i,name in enumerate(['High low reverse','Input clutch','Direct clutch','Front brake','Line pressure','Lock-up','Forward brake','Transfer']):
        x=(-1 if i<4 else 1)*(49+5*(i%2));y=213+52*(i%4)
        cyl(name+' solenoid',(x-17,y,445),(x+17,y,445),10,'bright',0,20,solenoid=True)
        cyl(name+' solenoid cap',(x+17,y,445),(x+22,y,445),9,'poly')
        box(name+' connector',(x+25,y,445),(6,12,10),'poly')
    for s in [-1,1]:box('Sump shoulder '+str(s),(s*84,295,436),(5,233,37),'pan')
    for s in [-1,1]:box('Oil pan return '+str(s),(s*53.5,295,416),(66,233,4),'pan')
    for y in [178,411]:
        for s in [-1,1]:box('Pan end '+str(y)+' '+str(s),(s*56,y,456),(66,5,76),'pan')
    for s in [-1,1]:
        box('Sump side rail '+str(s),(s*93,295,477),(11,231,8))
    cyl('Pan drain gasket',(41,351,412),(41,351,414),10,'fiber',6)
    cyl('Pan drain screw',(41,351,405),(41,351,412),10,'bolt',0,6)
    for x in [-94,94]:
        for i in range(9):cyl('Pan bolt '+str(x)+' '+str(i),(x,192+i*26,481),(x,192+i*26,492),5.5,'bolt',0,6)

def harness():
    start('Control','AT-05574 · 5AT-12')
    for label,x,y,z in [('Front speed',96,157,632),('Turbine speed 1',102,110,637),('Rear speed',87,493,634)]:
        cyl(label+' sensor',(x,y,z),(x+24,y,z),9,'poly')
        cyl(label+' O ring',(x+5,y,z),(x+7,y,z),10,'seal',9)
        box(label+' socket',(x+32,y,z),(16,17,13),'poly')
        polyline(label+' lead',[(x+40,y,z),(x+45,y,z+14),(132,y,663)],3,'seal')
    polyline('Transmission harness',[(150,101,682),(132,107,663),(132,490,663),(132,493,663)],6,'seal')
    box('Bulkhead plug',(153,95,688),(28,22,18),'poly')
    for i in (144,269,377,460):
        box('Harness stand '+str(i),(101,i,663),(57,9,3),'plate')
        cyl('Harness clip '+str(i),(132,i-4,663),(132,i+4,663),8,'poly',6)
    polyline('ATF level guide',[(87,199,473),(125,194,514),(149,140,617),(163,124,714)],6,'plate')
    cyl('Level gauge foot',(163,124,714),(163,124,728),7,'gold')
    cyl('Level gauge handle',(163,119,739),(163,129,739),13,'gold',9)
    start('Case','AT-05549 · AT-05574')
    for s in [-1,1]:
        box('Front gearcase upright '+str(s),(s*45,7,439),(9,72,40))
        for i in range(4):
            box('Front gearcase gusset '+str(s)+' '+str(i),(s*61,-31+i*23,443),(11,6,68))
        for i in range(6):
            box('Pan stay '+str(s)+' '+str(i),(s*84,203+i*37,508),(8,5,54))
    for i,p,a in circle(30,139,16):
        if i in (3,12):continue
        cyl('Bell perimeter boss '+str(i),p-Y*23,p+11*Y,8,'cast',4.5)
        cyl('Bell perimeter head '+str(i),p+11*Y,p+17*Y,6.8,'bolt',0,6)
def final(rear):
    start(('Rear' if rear else 'Front')+' final','DI-2 · VA2 XC' if rear else '5AT-13 · AT-03801')
    y,z=(2740,388) if rear else (-5,349)
    center=V((0,y,z));sgn=-1 if rear else 1
    pc=V((0,y,429));dir=Y*sgn
    # X-axis final drive carrier and surround.
    cyl('Side shaft',center-X*125,center+X*125,15,'gear')
    cyl('Differential carrier',center-X*58,center+X*28,44,'cast',36)
    for s in [-1,1]:
        cyl('Side bevel '+str(s),center+X*(s*21),center+X*(s*(27.8 if s>0 else 35)),31,'gear',15.1)
        cyl('Spider gear '+str(s),center+Z*(s*17),center+Z*(s*33),14,'gear',4)
        cyl('Spider pin '+str(s),center+Z*(s*15),center+Z*(s*35.96),4,'bolt')
        cyl('Taper bearing '+str(s),center+X*(s*60),center+X*(s*80),32,'bright',15.25)
        cyl('Side bearing cap '+str(s),center+X*(s*78),center+X*(s*112),42,'cast',32.1)
        cyl('Output oil seal '+str(s),center+X*(s*107),center+X*(s*112),32,'seal',15.5)
        cyl('Output stub '+str(s),center+X*(s*112),center+X*(s*(153 if rear else 207)),17,'gear',15)
        cyl('Output splines '+str(s),center+X*(s*125),center+X*(s*(153 if rear else 207)),14.98,'gear')
    cog('Hypoid crown',center+28*X,X,21,37,66,35)
    cyl('Crown flange',center+28*X,center+37*X,35,'plate',15)
    for i in range(8):
        a=i*tau/8
        p=center+X*49+45*(Y*cos(a)+Z*sin(a))
        cyl('Ring gear bolt '+str(i),p,p+7*X,5,'bolt',0,6)
    # Hypoid mesh is an envelope. The 37/12 ratio is authoritative.
    cog('Drive pinion',pc+dir*(49 if not rear else 54),dir,24,12,24.65,10.08)
    cyl('Pinion shaft',pc+dir*(19 if not rear else 48),pc+dir*(230 if rear else 103),10,'gear')
    cyl('Pinion bearing',pc+dir*96,pc+dir*(212 if rear else 103),16,'bright',10)
    housing=tube('Final drive casting',center,X,[(-89,43),(-72,73),(-47,78),(58,78),(72,72),(89,43),(89,42.1),(64,42.1),(58,72),(-48,72),(-61,67),(-72,42.1),(-89,42.1)],'pan' if rear else 'cast',n=48)
    bore(housing,cyl('Pinion throat',pc+dir*13.41,pc+dir*96.18,28.61,'cast',0,29))
    if rear:
        tube('Rear snout',pc,-Y,[(75,45),(111,47),(138,31),(194,31),(214,35),(214,21),(207,21),(190,23),(139,23),(110,40),(75,37)],'pan')
        cyl('Pinion flange',pc-230*Y,pc-214*Y,43,'plate',10)
        for i,p,a in circle(2509,36,4,D):
            cyl('Flange bolt '+str(i),p,p+Y*18,5,'bolt',0,6)
        for dx in [-53,53]:
            box('Rear cover rib '+str(dx),(dx,2811,415),(8,20,93))
        box('Housing cover',(0,2823,413),(141,12,100))
        for i in range(7):box('Cooling fin '+str(i),(0,2835,372+i*13),(114,12,4))
        for s in [-1,1]:
            cyl('Rear mount stud '+str(s),(83*s,2821,399),(83*s,2882,399),10,'gear')
            box('Rear support '+str(s),(s*79,2814,408),(17,18,61))
        cyl('Drain plug',(0,2740,303),(0,2740,311),10,'bolt',0,6)
def halfshafts(rear,s):
    start('Rear axles' if rear else 'Front axles','DS-3 · DS-04209' if rear else 'DS-3 · DS-00478','LH' if s>0 else 'RH')
    x0=153 if rear else 207
    p=V((s*x0,2740 if rear else -5,388 if rear else 349))
    q=V((s*638,2740 if rear else 0,350.9))
    u=(q-p).normalized()
    length=394.3 if rear else 352.4
    r=11 if rear else 11.335
    end=q-u*35
    a=end-u*length
    cyl('Axle bar',a,end,r,'gear',0,28,nominalLengthMM=length,nominalDiameterMM=2*r)
    tube('DOJ cup' if rear else 'AAR cup',p,u,[(0,23),(10,34),(63,34),(63,30),(14,30),(6,14),(0,14)],'gear')
    cyl('Inboard trunnion',p+u*14,a,r+2,'bright')
    for i in range(3 if not rear else 6):
        ang=i*tau/(3 if not rear else 6)
        perp=u.orthogonal().normalized()
        v=perp*cos(ang)+u.cross(perp)*sin(ang)
        cp=p+u*39+v*21
        cyl('Roller '+str(i),cp-u*10,cp+u*10,7.5,'bright',2,18)
    tube('EBJ outer race' if rear else 'AC outer race',q,X*s,[(-30,35),(18,35),(35,29),(43,22),(43,15),(21,15),(10,32),(-30,32)],'gear')
    cyl('Outer stub',q+s*X*18,q+s*X*186,14.8,'gear')
    cyl('Outer CV star',end,q+u*12,16.55,'gear')
    for i in range(6):
        ang=i*tau/6
        cp=q+24*(Y*cos(ang)+Z*sin(ang))
        tube('CV ball '+str(i),cp,X,[(7.0*cos(j*pi/12),7.0*sin(j*pi/12)) for j in range(1,12)],'bright',16,False)
    cyl('Outer CV cage',q-s*X*23,q-s*X*15,31,'plate',20.2)
    for b,origin,dr,begin,big,small in [('Inner',p,u,54,34.5,r+2),('Outer',q,-u,22,(37.0 if rear else 35.4),r+2)]:
        length=83 if b=='Outer' else (91 if rear else 65)
        profile=[(begin,big+3),(begin+10,big+3)]
        for j in range(1,11):
            profile.append((begin+10+j*(length-22)/11,big+(small-big)*j/11+(3 if j%2==0 else -3)))
        profile.extend([(begin+length-12,small+2),(begin+length,small+2)])
        tube(b+' articulated boot',origin,dr,profile+[(t,rr-2.1) for t,rr in profile[::-1]],'seal',32)
        for i,t,rr in [(0,begin+2,big+3),(1,begin+length-9,small+2)]:
            cyl(b+' clamp '+str(i),origin+dr*t,origin+dr*(t+6),rr+1,'bright',rr,32)
def propeller():
    start('Propeller','DS-2 · DS-0430 · DS-00471')
    for idx,y in enumerate((1083,1645,2473)):
        p=D+Y*y
        cyl('Cardan cross '+str(idx),p-32*X,p+32*X,10,'gear')
        for s in [-1,1]:
            cyl('Vertical trunnion '+str(idx)+' '+str(s),p+s*Z*10,p+s*Z*32,10,'gear')
            for j,axis in enumerate([X,Z]):
                cp=p+axis*(s*25);dr=Y if j else -Y
                cyl('Cross cap '+str(idx)+' '+str(j)+' '+str(s),cp-axis*7,cp+axis*7,15,'bright',10)
                box('Yoke ear '+str(idx)+' '+str(j)+' '+str(s),cp+dr*21.7,(13,12.6,26) if not j else (26,12.6,13),'gear')
        for s in [-1,1]:
            shaft('Yoke root '+str(idx)+' '+str(s),y+s*28,y+s*37,33,'gear',13,D)
    for j,(ya,yb,od) in enumerate([(1083,1645,63.5),(1645,2473,57.5)]):
        shaft('Prop tube '+str(j+1),ya+37,yb-37,od/2,'pan',od/2-2,D,48,jointSpanMM=yb-ya,nominalDiameterMM=od)
        for k,t in enumerate((ya+37,yb-42)):
            shaft('Weld '+str(j)+' '+str(k),t,t+5,od/2+1,'plate',od/2,D)
        box('Balance tab '+str(j),(0,ya+98,429+od/2+.8),(17,29,1.8),'bolt')
    shaft('Centre bearing',1510,1540,35,'gear',31.8,D)
    shaft('Centre rubber mount',1502,1548,38,'seal',35,D)
    shaft('Bearing hoop',1510,1540,40,'plate',38,D)
    for s in (-1,1):
        box('Carrier ear '+str(s),(s*58,1525,437),(42,30,5),'plate')
        cyl('Support bolt '+str(s),(s*73,1525,430),(s*86,1525,449),6,'bolt',0,6)
def cooling():
    # Generate from scripts/atf.py against the pre-revision case.
    start('ATF','5AT-59 to 61 / A45001370')
    data=json.loads((ROOT/'.work/atf06/atf.json').read_text())
    assert len(data)==34
    # 45522AJ00A photo. Reuse the enamel maps with a separate part finish.
    labels['coated']='Black coated steel'
    materials['coated']=materials['pan'].copy()
    materials['coated'].name='EZ36 / '+labels['coated']
    for name,row in data.items():
        vertices,faces=row['mesh']
        obj=emit(name,[V(p) for p in vertices],faces,row['material'],atfRole=row['kind'])
        if row['circuit'] is not None:obj['atfCircuit']=row['circuit']
        obj['basis']='5AT cooler layout. Estimated dimensions, terminal axes and brackets. No flow or motion approval.'
converter();gears();housings()
for rear in [False,True]:
    final(rear)
    for sign in (-1,1):halfshafts(rear,sign)
propeller();cooling();harness()
coll['Fit']=bpy.data.collections.new('Fit')
scene.collection.children.link(coll['Fit'])
for row in json.loads((ROOT/'.work/drive10/fitted.json').read_text()):
    start('Fit','Phase 03/04 estimate · shaft corridor',row['side'])
    obj=emit(row['name'],[V(p) for p in row['vs']],row['fs'],row['finish'],replaces=row['source'])
    obj['groupID']=row['group']
print('Drive meshes',len(scene.objects))
staging='--stage-atf' in sys.argv
target=ROOT/'.work/atf06/new'
bpy.ops.export_scene.gltf(filepath=str(target/'drive10.glb' if staging else ROOT/'.work/drive10/drive10.glb'),export_extras=True,export_yup=True,export_format='GLB')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target/'Drive10.blend' if staging else ROOT/'blender/systems/Drive10.blend'),compress=True)
