"""Reconstruct oil passages in the installed EZ36D, in mm. See documentation/phase06-oil.md.
Stage the previous (pre-drilling) GLBs in .work/oil06 first.
"""
import json
from pathlib import Path
from math import sin,cos,tau
import numpy as np
import trimesh
from manifold3d import CrossSection
from case_windows import PAN_OUTLINE
from passages import M,bore,pipe,merge,solid,serialize,load,pitch

folder=Path('.work/oil06')
parts=load(folder,['ez36','ez36-internals','ez36-timing'])
ref=json.loads(Path('crank-reference.json').read_text())
changes={}
paths={}
def path(name,section,obj):
    paths[name]=dict(section=section,mesh=serialize(obj.simplify(.0001 if section in ("pan","switch") else .002)))
added={}
checks={}
def original(name):
    return solid(*parts[name][:2])
def record(key,obj,**attrs):
    obj=obj.simplify(.0003)
    assert obj.status().name=='NoError' and obj.volume()>0,key
    chunks=[x for x in obj.decompose() if abs(x.volume())>.00001]
    if key.startswith('ez.centre.oil.cooler.plate.'):
        # Each interrupted fin has two arcs supported by the exchanger.
        assert len(chunks)==2 and min(m.volume() for m in chunks)>100
        changes[key]=serialize(obj)
        return
    if len(chunks)!=1:print(key,'bodies',[round(m.volume(),4) for m in chunks])
    assert len(chunks)==1,key
    data=serialize(chunks[0])
    if key=='ez.centre.upper.oil.pan':
        # At the ends of the bores, the boolean can triangulate nearly
        # collinear boundary samples together. Reconnect each middle point
        # to the opposite corner of the same flat patch before UV mapping.
        v,f=map(np.array,data)
        a,b,c=v[f].transpose(1,0,2)
        for i in np.flatnonzero(np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-5):
            face=f[i]
            k=np.argmax(np.linalg.norm(v[face]-v[np.roll(face,-1)],axis=1))
            x,y,z=np.roll(face,-k)
            j,=np.flatnonzero((f==x).any(1)&(f==y).any(1)&(np.arange(len(f))!=i))
            w,=set(f[j])-{x,y}
            assert np.ptp(v[[x,y,z,w],0])<.00001
            ref=np.cross(v[x]-v[y],v[w]-v[y])
            f[i],f[j]=[x,w,z],[w,y,z]
            for p,q,r in f[[i,j]]:
                assert np.dot(np.cross(v[q]-v[p],v[r]-v[p]),ref)>0
        assert abs(solid(v,f).volume()-chunks[0].volume())<.1
        data=[v.tolist(),f.tolist()]
    if attrs:added['oil.'+key]=dict(mesh=data,**attrs)
    else:changes[key]=data
def add(key,label,category,finish,obj,source='LU-02384'):
    record(key,obj,part=label,section=category,finish=finish,drawing=source)
def ring(a,b,R,r):
    d=np.subtract(b,a)
    return bore(a,b,R,80)-bore(a-d,b+d,r,80)
def torus(p,R,r):
    t=trimesh.creation.torus(R,r,major_sections=48,minor_sections=12)
    return solid(t.vertices,t.faces).translate(p)
def check_cut(key,cutter,stock,expected):
    outside=cutter
    for m in stock:outside=outside-m
    vents=[x for x in outside.decompose() if x.volume()>.001]
    print(key,'exits',len(vents),[round(x.volume(),3) for x in vents],flush=True)
    assert len(vents)==expected,key
    path(key,'drill',cutter-merge(vents))
    checks[key]=dict(openings=len(vents),removedMM3=round(cutter.volume()-outside.volume(),4))
def crank():
    # 104-H6 220 and ME-03958. Only the near mouths and shell pattern are
    # visible. Cross drilling and the branch-to-pin assignments are estimates.
    Y=np.array([0.,1.,0.])
    journal={}
    cutters={}
    for n in range(1,8,2):
        y=(n-4)*pitch
        journal[n]=bore(Y*(y-8),Y*(y+8),32,96)
        axes=[np.array([cos(a),0,sin(a)]) for a in [-tau/12,tau/12]]
        cutter=merge([bore(Y*y-36*v,Y*y+36*v,1.8,32) for v in axes])
        check_cut(f'main{n}',cutter,[journal[n]],4)
        cutters[n]=[cutter]
    for c in ref['cylinders']:
        n=c['n']
        main=n if n%2 else n+1
        y=(main-4)*pitch
        web='front' if n%2 else 'rear'
        phi=c['phaseDeg']*tau/360
        R=np.array([cos(phi),0,sin(phi)])
        T=np.array([-sin(phi),0,cos(phi)])
        P=Y*((n-3.5)*pitch)+R*ref['values']['throwMM']['value']
        # Straight 3 mm diameter drilling from the pin to the main cross.
        pin=P+26*(R*sin(tau/36)+T*cos(tau/36))
        A=Y*y
        tool=bore(A,pin+.12*(pin-A),1.5,32)
        w=f'ezi.crank.web.{n}.{web}'
        b=f'ezi.crank.pin.{n}'
        stock=[journal[main],original(w),bore(P-9*Y,P+9*Y,26,96)]
        check_cut('throw'+str(n),tool,stock,1)
        checks['throw'+str(n)].update(main=main,web=web,
            modelAxisDeg=round(float(np.degrees(np.arccos(abs(pin[1]-y)/np.linalg.norm(pin-A)))),4),
            basis='Straight branch to assumed cross-drill. Drilling angle not published.')
        cutters[main].append(tool)
        record(w,stock[1]-tool)
        record(b,stock[2]-tool)
    for n in journal:
        record(f'ezi.crank.journal.{n}',journal[n]-merge(cutters[n]))
    from main_shell import make,finish
    finish()
    for n in range(1,8):
        for half in ['LH','RH']:
            name=f'ezi.main.{n}.{half}'
            record(name,make(original(name),n,half,pitch,bore,merge))
crank()

C='ez.centre.'
def at(x,y=0,z=0):return np.array([x,y-152,z-171.])
def sleeve(a,b,R,r):return ring(at(a),at(b),R,r)
def filter_pack():
    def put(name,label,finish,m):add(name,label,'cartridge',finish,m,'LU-02561 • 15208AA031 cut-open comparison')
    can=C+'spin.on.filter'
    # LU(H6DO)-2 nominal envelope. Shallow wrench lands, then a round
    # shoulder. Return on the inside so the dome supports the washer.
    profile=[(-290,15,0),(-289.6,23,0),(-288,30,0),(-285,36,0),
             (-282.5,39,0),(-280.6,40,1),(-268,40,1),(-262,40,0),
             (-221,40,0),(-221,38,0),(-222,36.5,0),(-280.75,36.3,0),
             (-284.5,33,0),(-287,27,0),(-288,21,0)]
    N=180
    verts=[]
    faces=[]
    for x,r,flat in profile:
        for a in np.arange(N)*tau/N:
            radius=min(r,39.6/cos(a%(tau/15)-tau/30)) if flat else r
            verts.append(at(x,radius*cos(a),radius*sin(a)))
    for row in range(len(profile)-1):
        for j in range(N):
            a=row*N+j
            b=row*N+(j+1)%N
            faces.extend([[a,b,b+N],[a,b+N,a+N]])
    for i in (0,len(verts)-N):
        faces.extend([[i,i+j,i+j+1] for j in range(1,N-1)])
    shell=trimesh.Trimesh(verts,faces)
    shell.fix_normals()
    record(can,solid(shell.vertices,shell.faces))
    # Match the 90-sided perimeter of the existing stamped plate.
    record(C+'filter.rolled.edge',bore(at(-221),at(-217),40,N)-bore(at(-222),at(-216),38,90))
    record(C+'threaded.insert',sleeve(-228.5,-221,14,10))
    # Solve for developed media area at the sheet midline. The fold
    # count, radial thickness and active length remain assumptions.
    count=84
    angle=tau/(2*count)
    low=18-.675
    flank=130000/(2*count*49)
    high=low*cos(angle)+np.sqrt(flank**2-(low*sin(angle))**2)
    def folded(offset):
        return [(r*cos(i*angle),r*sin(i*angle)) for i in range(2*count)
                 for r in [(high if i%2 else low)+.675+offset]]
    paper=(CrossSection([folded(0)])-CrossSection([folded(-1.35)]))
    put('media','Pleated filter medium','Cellulose',paper.extrude(49).rotate([0,90,0]).translate(at(-279)))
    put('inletCap','Open end cap','Tinplate',sleeve(-230,-228.5,34.25,10.4))
    put('domeCap','Bypass end cap','Tinplate',sleeve(-280.5,-279,34.25,7.6))
    tube=sleeve(-279,-230,16.55,15.5)
    holes=[]
    for j in range(7):
        p=at(-275+j*6.75)
        for i in range(6):
            a=(i+.5*(j%2))*tau/12
            v=np.array([0,cos(a),sin(a)])*18
            holes.append(bore(p-v,p+v,2.2,12))
    put('core','Perforated center tube','Tinplate',tube-merge(holes))
    put('seat','Bypass valve seat','Steel',sleeve(-282,-280.5,10,6.45))
    put('bypass','Filter bypass poppet','Rubber',bore(at(-280.5),at(-279.1),7.38,48))
    put('retainer','Spring retainer','Steel',sleeve(-264,-262.7,15.49,3.1)-merge([
        bore(at(-265,9.5*cos(a),9.5*sin(a)),at(-262,9.5*cos(a),9.5*sin(a)),3,20)
        for a in np.arange(6)*tau/6]))
    circles=[]
    for a in np.linspace(0,tau*4,105):
        circles.append([at(-278.56+a/(tau*4)*14.02+.53*sin(b),(4.92+.53*cos(b))*cos(a),
                            (4.92+.53*cos(b))*sin(a)) for b in np.arange(10)*tau/10])
    spring=trimesh.Trimesh(np.vstack(circles),[
        tri for i in range(len(circles)-1) for j in range(10)
        for a,b in [(10*i+j,10*i+(j+1)%10)] for tri in [[a,b,b+10],[a,b+10,a+10]]]+
        [[0,i,i+1] for i in range(1,9)]+[[1040,i+1,i] for i in range(1041,1049)])
    spring.fix_normals()
    put('spring','Bypass spring','Steel',solid(spring.vertices,spring.faces))
    # Stamped wave seat spanning the dome.
    wave=CrossSection([[(16,0),(19,0),(26,6.6),(30,6.6),(30,7.5),(25.6,7.5),(18.6,.9),(16,.9)]]).revolve(72)
    put('preload','Cartridge preload washer','Tinplate',wave.rotate([0,90,0]).translate(at(-288)))
filter_pack()
def cooler():
    name=C+'heat.exchanger'
    # Opposite headers. Leave islands of metal around the other fluid's vias.
    water_axes=[(-21,5),(15,-16)]
    oil_axes=[(0,21),(0,-21)]
    def via(offsets,r,x0=-216,x1=-168):
        return merge([bore(at(x0,y,z),at(x1,y,z),r) for y,z in offsets])
    oil=[via([oil_axes[0]],3.55,-209,-166),via([oil_axes[1]],3.55,-216,-178),
         sleeve(-216,-212.8,26.6,16)]
    water=[via(water_axes,3.55,-210,-174)]
    for j in range(7):
        x=-210+j*5.65
        layer=sleeve(x,x+2.85,31.7,14.4)
        if j%2:oil.append(layer-via(water_axes,5.4)-merge([bore(at(-197.25,dy,dz),at(-197.25,dy*2.2,dz*2.2),5) for dy,dz in water_axes]))
        else:water.append(layer-via(oil_axes,5.4))
    # Short radial connections into water headers, between the fins.
    sockets=[]
    for (dy,dz),p,q in zip(water_axes,[at(-192,-30,7),at(-192,20,-15)],[at(-192,-74,7),at(-192,31,-53)]):
        u=(q-p)/np.linalg.norm(q-p)
        start=p+[-5.25,0,0]
        end=start+u*(11 if dy<0 else 21)
        sockets.append(bore(start,end,7,48))
        water.append(pipe(3.2,at(-197.25,dy,dz),start,end+u))
    wet,lube=merge(water),merge(oil)
    assert (wet^lube).volume()<1.e-6
    assert len(wet.decompose())==len(lube.decompose())==1
    # Two socket exteriors meet the hose ends. Cut the intervening fins
    # independently to avoid obstructed water paths and doubled metal.
    for j,m in enumerate(sockets):
        add('nipple.'+str(j),'Coolant '+('inlet' if j==0 else 'outlet')+' neck','cooler',
            'Aluminum',m-original(name)-wet)
    for j in (4,5):
        key=C+'oil.cooler.plate.'+str(j)
        record(key,original(key)-merge(sockets))
    path('Water stack','cooler',wet^(original(name)+merge(sockets)))
    path('Oil stack','cooler',lube^original(name))
    record(name,original(name)-wet-lube)
    # Cooler adapter, separate feed and hollow union return.
    plate=C+'cooler.mount'
    # AJUSA 24018000 cross-reference. Lip shape and gland depth estimated.
    profile=CrossSection([[(30,0),(33,0),(33,4.4),(32.55,5),(32.1,5),(31.7,4.5),
                           (31.25,4.5),(30.85,5),(30.4,5),(30,4.45)]])
    record(C+'cooler.o.ring',profile.revolve(96).rotate([0,90,0]).translate(at(-169)))
    record(plate,original(plate)-sleeve(-168,-163.98,33.15,29.85)-bore(at(-170),at(-161.9),10.03,96)-bore(at(-170,0,21),at(-127,0,21),3.55))
    path('Supply to cooler','cooler',bore(at(-169,0,21),at(-129,0,21),3.55))
    path('Filtered return','cooler',bore(at(-228),at(-129),6.2))
    checks['cooler']=dict(oilLayers=3,waterLayers=4,sharedMM3=round((wet^lube).volume(),6))
cooler()

def relief(out,delivery):
    # Photo 235 locates the valve in the cover plane. The internal shape,
    # 7 mm demonstration stroke and suction return are reconstructed.
    def v(x):return (x,-104,-172)
    def cylinder(x,y,r,n=64):return bore(v(x),v(y),r,n)
    def put(key,label,finish,obj):
        add('valve.'+key,label,'relief',finish,obj,'104-H6 photo 235')
    # Pressure beneath the spool nose. A 4 mm return window opens over travel.
    feed=[out,(-49,-109,-154),(-49,-104,-172),v(-41)]
    drain=[(-37.5,-104,-177),(-37.5,-104,-192),(-25,-104,-210),(12,-120,-210),(12,-120,-222)]
    exhaust=pipe(2,*drain)
    supply=pipe(2.8,*feed)
    # Bore in a reinforced aluminium sleeve with a narrow vent at the plug.
    casting=cylinder(-55,16,10.3)+pipe(5,*feed)+pipe(4.7,*drain[:-1],(12,-120,-211))
    slide=cylinder(-41,10,6.04)
    mouth=cylinder(8,17,7.15)
    vent=bore((3,-104,-170),(3,-104,-159),.85)
    put('body','Relief valve housing','Aluminum',casting-slide-mouth-vent-supply-exhaust-delivery)
    plunger=cylinder(-41,-25,5.97)-cylinder(-37,-24,4.86)
    put('piston','Pressure regulating plunger','Tinplate',plunger)
    cap=cylinder(8,16.8,7.08)+cylinder(16.8,21,9.2)
    cap=cap-cylinder(17.3,22,4.7,6)
    put('plug','Recessed hex plug','Steel',cap)
    put('washer','Plug sealing washer','Copper',ring(v(16),v(16.8),9.1,7.18))
    # Closed wire mesh. Axial pitch changes in the inspection view.
    circles=[]
    for a in np.linspace(0,tau*10,301):
        circles.append([[ -36.36+a/(tau*10)*43.72+.63*sin(b),
                         -104+(3.85+.63*cos(b))*cos(a),-172+(3.85+.63*cos(b))*sin(a)]
                        for b in np.arange(12)*tau/12])
    spring=trimesh.Trimesh(np.vstack(circles),[
        tri for i in range(300) for j in range(12)
        for a,b in [(12*i+j,12*i+(j+1)%12)] for tri in [[a,b,b+12],[a,b+12,a+12]]]+
        [[0,i,i+1] for i in range(1,11)]+[[3600,i+1,i] for i in range(3601,3611)])
    spring.fix_normals()
    put('spring','Relief spring','Steel',solid(spring.vertices,spring.faces))
    path('Relief feed','relief',supply)
    path('Return window','relief',exhaust-slide)
    return casting,exhaust,supply

def pressure_switch():
    # LU-02560 and LU-00129, 25240KA040. Keep the single blade and
    # mounting axis separate from the electrical oil level switch.
    def pt(x): return np.array([x,-141.,-114.])
    def cyl(a,b,r,n=64): return bore(pt(a),pt(b),r,n)
    def item(name,label,finish,m):
        add('switch.'+name,label,'switch',finish,m,'LU-00129 · estimated section')
    # Provisional 1/8-28 external helix from the ST-07009 interchange.
    # Use smooth runouts and a smooth tapped-hole envelope.
    lead=25.4/28
    rows=133
    count=48
    verts=[]
    faces=[]
    for j,x in enumerate(np.linspace(-166,-155,rows)):
        for i in range(count):
            a=tau*i/count
            crest=1-abs(2*((x/lead-i/count)%1)-1)
            r=4.42+.48*crest*min(1,(-155-x)*2,(166+x)*2)
            verts.append(pt(x)+[0,r*cos(a),r*sin(a)])
            if j:
                v=j*count+i
                w=j*count+(i+1)%count
                faces.extend([[v,w,w-count],[v,w-count,v-count]])
    for k in (0,(rows-1)*count):
        faces.extend([[k,k+i,k+i+1] for i in range(1,count-1)])
    thread=trimesh.Trimesh(verts,faces)
    thread.fix_normals()
    stem=solid(thread.vertices,thread.faces)
    # A cylindrical seat and diaphragm chamber behind the wrench flats.
    case=cyl(-179,-177.5,12.6)+cyl(-177.5,-167.5,13/cos(tau/12),6)+cyl(-167.5,-166,12.6)+stem
    # The 041 successor drawing shows a reduced pressure orifice.
    sensing=cyl(-171.5,-168,7.35)+cyl(-168,-163,.62)+cyl(-163,-155,2.15)
    case=case-cyl(-181,-172,9.2)-cyl(-172,-168,7.4)-cyl(-169,-162,.62)-cyl(-163,-154,2.15)
    record(C+'oil.pressure.switch',case)
    boot=cyl(-188,-179,8.25)+cyl(-180,-179,11.9)+cyl(-179,-177.35,9.2)
    record(C+'pressure.connector',boot-cyl(-189,-177,2))
    # Pierced tab, shank and internal terminal pad.
    tab=M.cube([14,6.3,.8],True).translate(pt(-196)+[0,0,-3.1])
    tab=tab-bore(pt(-199.6)-[0,0,4.1],pt(-199.6)-[0,0,2.1],1.03,32)
    heel=M.cube([.85,5.6,4.3],True).translate(pt(-189.3)+[0,0,-1.35])
    record(C+'pressure.terminal',tab+heel+cyl(-189.35,-188,2.8)+cyl(-188,-177.35,2)+cyl(-177.35,-176.95,4.1))
    # The tapped boss belongs to the pan, not the timing cover.
    # Use the shank as the female thread cutter at the engagement.
    # ME-03445, LU-02560 and photograph 209. Shoulder above and aft of
    # the exchanger. Keep the boss on the pan side of the open seal land.
    roof=M.cube([100,100,40],True).translate([-150,-141,-86.90])
    collar=(cyl(-164,-139,8.8)+cyl(-158,-139,10))-roof
    boss=collar-stem-cyl(-155,-138,2.05)
    record(C+'pressure.boss',boss)
    port=[pt(-139),pt(-130),(-121,-173,-115),(-108.5,-173,-115)]
    rib=pipe(7,*port)
    lumen=pipe(2.05,*port)
    record(C+'pressure.port',rib-lumen)
    # Disk seated on a grounded shoulder. The spring connects it to E11.
    # Rings on both faces preserve the clamped rim during flexure.
    verts=[]
    faces=[]
    for x,r in [(-171.95,4),(-171.95,7.4),(-171.5,7.4),(-171.5,4)]:
        for a in np.arange(64)*tau/64:
            verts.append(pt(x)+[0,r*cos(a),r*sin(a)])
    for j in range(3):
        for i in range(64):
            u,w=j*64+i,j*64+(i+1)%64
            faces.extend([[u,w,w+64],[u,w+64,u+64]])
    for k in (0,192):
        faces.extend([[k,k+i,k+i+1] for i in range(1,63)])
    membrane=trimesh.Trimesh(verts,faces)
    membrane.fix_normals()
    name='oil.switch.diaphragm'
    added[name]=dict(part='Pressure diaphragm',section='switch',finish='Rubber',drawing='LU-00129 · estimated section',
                     mesh=serialize(solid(membrane.vertices,membrane.faces)))
    item('contact','Ground contact and follower','Tinplate',cyl(-172.45,-172,8.45)+cyl(-172,-171.95,4))
    rings=[]
    for a in np.linspace(0,tau*3,91):
        rings.append([pt(-176.68+a/(3*tau)*3.96+.27*sin(b))+
            [0,(3.1+.27*cos(b))*cos(a),(3.1+.27*cos(b))*sin(a)] for b in np.arange(12)*tau/12])
    spring=trimesh.Trimesh(np.vstack(rings),[
        tri for i in range(90) for j in range(12)
        for a,b in [(12*i+j,12*i+(j+1)%12)] for tri in [[a,b,b+12],[a,b+12,a+12]]]+
        [[0,i,i+1] for i in range(1,11)]+[[1080,i+1,i] for i in range(1081,1091)])
    spring.fix_normals()
    item('spring','Conductive return spring','Steel',solid(spring.vertices,spring.faces))
    path('Sensing chamber','switch',sensing)
    path('Switch port','switch',lumen+cyl(-155,-139,2.05))
    checks['switch']=dict(oe='25240KA040',terminal='E11 / 1',warningKPa=14.7,proofMinimumKPa=980,
       source='LU(H6DO)-2, -8, -14. Thread proxy 1/8-28. Diaphragm, dry contacts and route from LH front transfer estimated.')
    return collar+rib,port[-1]

def pan():
    z=json.loads(Path('dist/timing-layout.json').read_text())['idlerZ']
    center=-json.loads(Path('dist/timing-layout.json').read_text())['pump']['e']
    shaft='tm.pump.'
    # 104-H6 photos 197–200, LU-02380. Recess the pickup and delivery
    # kidneys in the back plate, leaving the rotor running face intact.
    # LU-02380 and photos 198–200. Offset upper seats on a common plane.
    x0,x1=-49,-4
    inlet=(x1,-97,-126)
    outlet=(x0,-109,-126)
    seats=[]
    for sign,(x,y,h) in [(-1,outlet),(1,inlet)]:
        kidney=[(center+sign*31*cos(a),-125.35,z+31*sin(a)) for a in np.linspace(.62,-.64,8)]
        trace=[(x,y,h-17),(center+sign*27,y,-141),kidney[0]]
        tool=pipe(3.6,(x,y,h+1),*trace,*kidney[1:])
        if sign<0:valve,exhaust,supply=relief((x0,-109,-143),tool)
        seats.append(tool)
        cap=bore((x,y,h-18),(x,y,h),12,48)+pipe(6.6,*trace)
        for item in ['housing','back']:cap=cap-original(shaft+item)
        cap=cap-bore((center,-157,z),(center,-118,z),38.35,144)
        if sign<0:cap=cap-valve-supply
        record(shaft+'port.'+str(sign),cap-tool)
        record(shaft+'oring.'+str(sign),torus((x,y,h+.95),8.05,.95))
        path('Delivery pocket' if sign<0 else 'Inlet pocket','pump',tool^M.cube([200,100,250]).translate([-100,-125.72,-250]))
    pocket=merge(seats)
    for item in ['housing','back']:
        name=shaft+item
        record(name,original(name)-pocket)
    # Inlet passage within the pan reaches the strainer neck at the low boss.
    stem=(18,-120,z-68)
    knee=(0,-120,z-68)
    tip=(0,-74,z-68)
    neck=pipe(5.9,(18,-120,z-68),knee,(0,-72,z-68))
    record(shaft+'pickup',pipe(11,stem,knee,(0,-110,z-68))-neck-valve-exhaust)
    record(shaft+'bend',ring((0,-110,z-68),tip,11,5.9)-valve-exhaust)
    path('Pickup bore','pump',neck)
    add('strainerSeal','Strainer liquid gasket','seals','Sealant',
        ring(tip,(0,-73,z-68),11.95,10),'LU-02588')
    suction=[inlet,(x1,-97,-117),(20,-97,-117),(44,-97,-138),(58,-103,-160),(58,-111,-193),(37,-120,z-68),stem]
    pressure=[outlet,(x0,-109,-117),(-65,-130,-117),(-76,-144,-140),(-111,-152,-150),(-129,-152,-150)]
    clean=[(-129,-152,-171),(-115,-152,-171),(-94,-164,-151),(-94,-164,-116),
           (-94,-122,-116),(-62,-85,-116),(-62,-51,-116),(44,-51,-116)]
    jacket=[(-87,-73,-106.06),(-87,-73,-142),(87,-73,-142),(87,-73,-106.06)]
    stations=[(44,(j-3)*pitch,2.35) for j in range(1,7)]+[(-94,-164,3),(94,-164,3)]
    # Proposed sensing branch. The block crossover pressurizes the LH
    # return port. Keep the front rail separate from the RH main feed.
    switch_cut,branch_end=pressure_switch()
    front=[(94,-164,-116),(83,-173,-115),branch_end]
    holes=[pipe(3.55,*pressure),pipe(4,*clean),pipe(4,(44,-98.4,-116),(44,148,-116)),pipe(7.4,*jacket),pipe(4.5,*suction)]
    stock=[pipe(7,*pressure),pipe(7.6,*clean),pipe(7.6,(44,-98.4,-116),(44,148,-116)),pipe(10.6,*jacket),pipe(7.2,*suction)]
    holes.append(pipe(2.05,*front))
    stock.append(pipe(5.6,*front))
    # Block outlets above an open sloping bed. No tubes in the mating-face
    # photograph of 11120AA080. The red paths are clearance gauges only.
    for sign,side in [(-1,'RH'),(1,'LH')]:
        trace=[(sign*102,167,-106.06),(sign*102,167,-118),
               (sign*92,151,-131),(sign*68,123,-148),
               (sign*48,94,-164),(sign*26,59,-182),
               (sign*24,48,-196),(sign*24,40,-217)]
        path(side+' drain','pan',pipe(3.05,*trace))
        checks[side+'ReturnMM']=trace
        # Top of the bed falls forward toward the existing sump cutout.
        # The four lips increase crossfall at the walls of the casting.
        verts=[]
        faces=[]
        rows=[(59,89),(70,90),(85,91),(103,94),(125,99),(151,108),(168,115)]
        fractions=[0,.22,.45,.64,.78,.87,.94,1]
        for y,width in rows:
            for q in fractions:
                z=-189.1+.337*(y-59)+(.1+.9*(y-59)/109)*19*q**3
                verts.append([q*width,y,z])
        n=len(verts)
        verts.extend([[x,y,-190] for x,y,z in verts[:n]])
        N=len(fractions)
        for j in range(len(rows)-1):
            for i in range(N-1):
                a=j*N+i
                for k in (a,a+n):
                    faces.extend([[k,k+1,k+N+1],[k,k+N+1,k+N]])
        for edge in [range(N),range(n-N,n),range(0,n,N),range(N-1,n,N)]:
            for a,b in zip(edge,edge[1:]):
                faces.extend([[a,b,b+n],[a,b+n,a+n]])
        bed=trimesh.Trimesh(verts,faces)
        bed.fix_normals()
        ramp=solid(bed.vertices,bed.faces).scale([sign,1,1])
        for k in [C+'upper.oil.pan',C+'lower.pan.land']+[C+'pan.rib.'+str(sign)+'.'+str(i) for i in range(5)]:
            ramp=ramp-original(k)
        add('bed.'+side,side+' open return slope','pan','Aluminum',ramp,'104-H6 photo 209 · 11120AA080 comparison')
    seatsCut=[]
    for x,y,h in (inlet,outlet):
        stock.append(bore((x,y,h),(x,y,h+12),12,48))
        holes.append(bore((x,y,h-1),(x,y,h+9),3.6))
        seatsCut.append(torus((x,y,h+.95),8.05,1.04))
    # Support the LH front transfer at the pan wall.
    stock.append(M.cube([15,14,12],True).translate([94,-172,-115]))
    recess=[]
    checks['sealSchedule']={}
    for j,(x,y,r) in enumerate(stations+[(-87,-73,7.4),(87,-73,7.4)]):
        pn,ID,section=(('806911040',11.6,2.1) if j<7 else
                       ('806915100',15.8,2.4) if j==7 else ('806936020',36.9,2.7))
        R=(ID+section)/2
        seat=(x,y,-106-section/2)
        stock.append(bore((x,y,-121),(x,y,-106.06),R+section/2+1.6,64))
        holes.append(bore((x,y,-116.4),(x,y,-105),r))
        # ME-03422 places the rings on the block before the pan arrives.
        # Leave an open axial approach. A toroidal cutter traps the rigid ring
        # under a lip and leaves a gap at its base. Estimate a flat groove
        # floor at the free section height, without simulating squeeze.
        floor=-106-section
        recess.append(bore((x,y,floor),(x,y,-105),R+section/2+.15,48)-
                      bore((x,y,floor-.5),(x,y,-104),R-section/2-.15,48))
        checks['sealSchedule']['oil.ring.'+str(j+1)]=[pn,ID,ID+2*section,section]
        label='Main feed '+str(j+2) if j<6 else ('Front transfer' if j<8 else 'Coolant transfer')+(' RH' if x<0 else ' LH')
        add('ring.'+str(j+1),label+' O-ring','seals','Rubber',torus(seat,R,section/2),'ME-03422 · '+pn)
    for sign in [-1,1]:
        checks['sealSchedule'][shaft+'oring.'+str(sign)]=['806914120',14.2,18,1.9]
    checks['sealSchedule'][C+'cooler.o.ring']=['21370KA001',60,66,5]
    # Place the liquid bead within the upper flange width.
    outline=PAN_OUTLINE
    def line(f):return CrossSection([[(x*(1-.12*f),y*(1-.05*f)) for x,y in outline]])
    # ME-03438 and 104-H6 fig. 226 show an open front, with short
    # outward tails at the timing face. The lower pan has a closed bead.
    strip=(line(.26)-line(.5))-CrossSection.square((380,30),True).translate((0,-190))
    for x in [-151,153]:
        strip+=CrossSection.square((9.4,2.2),True).translate((x,-174.2))
    bead=strip.extrude(.72).translate([0,0,-106.72])
    assert len(strip.decompose())==1 and strip.num_contour()==1
    for name in ['bellhousing.flange','bell.seat.7','bell.seat.10','rear.rib.8','rear.rib.9']:
        record(C+name,original(C+name)-bead)
    add('panSeal','Upper pan liquid gasket','seals','Sealant',bead,'ME-03438')
    channels=merge(holes)
    if len(channels.decompose())!=5:
        from itertools import combinations
        print([(i,j,round((holes[i]^holes[j]).volume(),3)) for i,j in combinations(range(len(holes)),2) if (holes[i]^holes[j]).volume()>.01])
    assert len(channels.decompose())==5
    for component in channels.decompose():
        x,y,h,X,Y,H=component.bounding_box()
        label=('Jacket bridge' if X>80 and x<0 and y>-100 else 'Pickup to pump' if h<-200 else
               'Front sensing rail' if X>80 else 'Bearing supply' if Y>0 else 'Pump to cooler')
        path(label,'pan',component^M.cube([300,400,150]).translate([-150,-200,-256.06]))
    cuts=merge(holes+recess+seatsCut)
    print('Gallery circuits',len(merge(holes).decompose()),flush=True)
    wall=merge(stock)-cuts-bead-switch_cut
    for seat in ['bell.seat.7','bell.seat.10']:
        wall=wall-original(C+seat)
    # Integrate the cast network with the upper pan. Trim the flange, lower
    # land and pan skins at the new ribs so there is no double wall.
    for item in ['upper.pan.flange','upper.oil.pan','lower.pan.land']:
        name=C+item
        part=original(name)
        if item=='upper.oil.pan':
            # Cast saddle and web down to the cooler pad. Join to the
            # RH upper wall before cutting the pressure drilling and socket.
            bridge=M.cube([16,19,17],True).translate([-148,-141,-125.5])
            part=(part+bridge)-bore(at(-169),at(-128.98),39,96)
            # These selectable skins share a casting. Remove the original
            # 1 mm modeling lap while preserving the exterior and the land.
            part=part-original(C+'upper.pan.flange')
        trimmed=sorted((part-merge(stock)-bead-merge(recess)-switch_cut).decompose(),key=lambda m:-m.volume())
        assert sum(abs(m.volume()) for m in trimmed[1:])<2
        record(name,trimmed[0])
    # Split physically separate galleries for the inspection controls.
    for j,m in enumerate(sorted(wall.decompose(),key=lambda a:a.volume(),reverse=True)):
        if m.volume()<.001:continue
        print('gallery',j,round(m.volume()),np.round(m.bounding_box(),1))
        add('gallery.'+str(j),'Upper pan gallery '+str(j+1),'pan','Aluminum',m,'ME-03422 • LU-02509')
pan()
(folder/'layout.json').write_text(json.dumps(dict(changes=changes,added=added,checks=checks,paths=paths),separators=(',',':')))
print(len(changes),'recut',len(added),'added')
