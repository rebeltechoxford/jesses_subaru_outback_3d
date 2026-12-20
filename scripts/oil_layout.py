"""Reconstruct oil passages in the installed EZ36D, in mm. See documentation/phase06-oil.md.
Stage the previous (pre-drilling) GLBs in .work/oil06 first.
"""
import json
from pathlib import Path
from math import sin,cos,tau
import numpy as np
import trimesh
from manifold3d import CrossSection
from passages import M,bore,pipe,merge,solid,serialize,load,pitch

folder=Path('.work/oil06')
parts=load(folder,['ez36','ez36-internals','ez36-timing'])
ref=json.loads(Path('crank-reference.json').read_text())
changes={}
paths={}
def path(name,section,obj):
    paths[name]=dict(section=section,mesh=serialize(obj.simplify(.002)))
added={}
checks={}
def original(name):
    return solid(*parts[name][:2])
def record(key,obj,**attrs):
    obj=obj.simplify(.0003)
    assert obj.status().name=='NoError' and obj.volume()>0,key
    chunks=[x for x in obj.decompose() if abs(x.volume())>.00001]
    if len(chunks)!=1:print(key,'bodies',[round(m.volume(),4) for m in chunks])
    assert len(chunks)==1,key
    data=serialize(chunks[0])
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
    Y=np.array([0.,1.,0.])
    for c in ref['cylinders']:
        n=c['n']
        y=(n-4)*pitch
        phi=c['phaseDeg']*tau/360
        R=np.array([cos(phi),0,sin(phi)])
        T=np.array([-sin(phi),0,cos(phi)])
        P=Y*(y+pitch/2)+R*ref['values']['throwMM']['value']
        # An angled cross-feed from the journal groove, dogleg inside the main.
        tool=pipe(1.5,Y*y+R*36,Y*y+R*18,P+T*30)
        keys=['ezi.crank.'+x for x in (f'journal.{n}',f'web.{n}.front',f'pin.{n}')]
        stock=[bore(Y*(y-8),Y*(y+8),32,96),original(keys[1]),bore(P-9*Y,P+9*Y,26,96)]
        check_cut('throw'+str(n),tool,stock,2)
        for key,m in zip(keys,stock):record(key,m-tool)
    for n in range(1,8):
        y=(n-4)*pitch
        r,dy=(.43,5.925) if n==7 else (.81,6.39)
        groove=bore(Y*(y-1.7),Y*(y+1.7),32.68,96)
        end=np.array([-12.65,y,-29.53])
        feed=bore((-20,y+dy,-44),end+.15*(end-[-20,y+dy,-44]),r)
        for half in ['LH','RH']:
            name=f'ezi.main.{n}.{half}'
            record(name,original(name)-groove-feed)
crank()

C='ez.centre.'
def at(x,y=0,z=0):return np.array([x,y-152,z-171.])
def sleeve(a,b,R,r):return ring(at(a),at(b),R,r)
def filter_pack():
    def put(name,label,finish,m):add(name,label,'cartridge',finish,m,'LU-02561 • 15208AA031 cut-open comparison')
    can=C+'spin.on.filter'
    record(can,original(can)-bore(at(-291),at(-220),36.3,96))
    # Pleated annulus, a single folded sheet between two stamped caps.
    def folded(offset):
        return [(r*cos(i*tau/120),r*sin(i*tau/120)) for i in range(120)
                 for r in [(33.5 if i%2 else 18)+offset]]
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
    put('bypass','Bypass poppet · seated','Rubber',bore(at(-280.5),at(-279.1),7.38,48))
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
    wave=CrossSection([[(16,0),(19,0),(26,9.6),(30,9.6),(30,10.5),(25.6,10.5),(18.6,.9),(16,.9)]]).revolve(72)
    put('preload','Cartridge preload washer','Tinplate',wave.rotate([0,90,0]).translate(at(-291)))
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
    for (dy,dz),p,q in zip(water_axes,[at(-192,-30,7),at(-192,20,-15)],[at(-192,-74,7),at(-192,31,-53)]):
        u=(q-p)/np.linalg.norm(q-p)
        water.append(pipe(3.2,at(-197.25,dy,dz),p+[-5.25,0,0],p+u*14+[-5.25,0,0]))
    wet,lube=merge(water),merge(oil)
    assert (wet^lube).volume()<1.e-6
    assert len(wet.decompose())==len(lube.decompose())==1
    path('Water stack','cooler',wet^original(name))
    path('Oil stack','cooler',lube^original(name))
    record(name,original(name)-wet-lube)
    # Cooler adapter, separate feed and hollow union return.
    plate=C+'cooler.mount'
    record(plate,original(plate)-bore(at(-170),at(-161.9),10.03,96)-bore(at(-170,0,21),at(-127,0,21),3.55))
    path('Supply to cooler','cooler',bore(at(-169,0,21),at(-129,0,21),3.55))
    path('Filtered return','cooler',bore(at(-228),at(-129),6.2))
    checks['cooler']=dict(oilLayers=3,waterLayers=4,sharedMM3=round((wet^lube).volume(),6))
cooler()

def pan():
    z=json.loads(Path('dist/timing-layout.json').read_text())['idlerZ']
    center=-json.loads(Path('dist/timing-layout.json').read_text())['pump']['e']
    shaft='tm.pump.'
    # 104-H6 photos 197–200, LU-02380. Recess the pickup and delivery
    # kidneys in the back plate, leaving the rotor running face intact.
    x0,x1=center-53,center+53
    high=z+25
    inlet=(x1,-145,high)
    outlet=(x0,-145,high)
    seats=[]
    for sign,x in [(-1,x0),(1,x1)]:
        kidney=[(center+sign*31*cos(a),-125.35,z+31*sin(a)) for a in np.linspace(.62,-.64,8)]
        tool=pipe(3.6,(x,-146,high),(x,-127,high),(x-sign*14,-127,high),*kidney)
        seats.append(tool)
        # Keep the seat bore blind behind the side branch.
        cap=bore((x,-143,high),(x,-121,high),12,48)+pipe(6,(x,-127,high),(x-sign*19,-127,high),kidney[0])
        for item in ['housing','back']:cap=cap-original(shaft+item)
        # End the shoulder at the rotor running clearance cylinder.
        cap=cap-bore((center,-157,z),(center,-118,z),38.35,144)
        record(shaft+'port.'+str(sign),cap-tool)
        path('Delivery pocket' if sign<0 else 'Inlet pocket','pump',tool)
    pocket=merge(seats)
    for item in ['housing','back']:
        name=shaft+item
        record(name,original(name)-pocket)
    # Inlet passage within the pan reaches the strainer neck at the low boss.
    stem=(18,-120,z-68)
    knee=(0,-120,z-68)
    tip=(0,-74,z-68)
    neck=pipe(5.9,(19,-120,z-68),knee,(0,-72,z-68))
    record(shaft+'pickup',pipe(11,stem,knee,(0,-110,z-68))-neck)
    record(shaft+'bend',ring((0,-110,z-68),tip,11,5.9))
    path('Pickup bore','pump',neck)
    add('strainerSeal','Strainer liquid gasket','seals','Sealant',
        ring(tip,(0,-73,z-68),11.95,10),'LU-02588')
    suction=[inlet,(x1,-154,high),(62,-154,-154),(62,-142,-190),(37,-120,z-68),stem]
    pressure=[outlet,(x0,-154,high),(-75,-154,-150),(-111,-152,-150),(-129,-152,-150)]
    clean=[(-129,-152,-171),(-115,-152,-171),(-94,-164,-151),(-94,-164,-116),
           (-94,-105,-116),(-32,-105,-116),(-32,148,-116)]
    jacket=[(-104,-93,-106.06),(-104,-93,-142),(104,-93,-142),(104,-93,-106.06)]
    stations=[(-32,(j-3)*pitch,2.35) for j in range(1,7)]+[(-94,-164,3),(94,-164,3)]
    # The front crossover is in the block. The opposite port terminates
    # at a short blind pocket in the pan (downstream consumer unresolved).
    holes=[pipe(3.55,*pressure),pipe(4,*clean),pipe(7.4,*jacket),pipe(4.5,*suction)]
    stock=[pipe(7,*pressure),pipe(7.6,*clean),pipe(10.6,*jacket),pipe(7.2,*suction)]
    for sign in [-1,1]:
        x=center+sign*53
        stock.append(bore((x,-154,high),(x,-145,high),10.5,40))
        holes.append(bore((x,-146,high),(x,-144,high),4.5))
    # Join the blind port to the front wall with a cast web.
    stock.append(M.cube([15,14,12],True).translate([94,-172,-115]))
    recess=[]
    for j,(x,y,r) in enumerate(stations+[(-104,-93,7.4),(104,-93,7.4)]):
        R=r+2.3
        seat=(x,y,-106.94)
        stock.append(bore((x,y,-121),(x,y,-106.06),R+2.8,48))
        holes.append(bore((x,y,-116.4),(x,y,-105),r))
        recess.append(torus(seat,R,1.11))
        label='Main feed '+str(j+2) if j<6 else ('Front transfer' if j<8 else 'Coolant transfer')+(' RH' if x<0 else ' LH')
        add('ring.'+str(j+1),label+' O-ring','seals','Rubber',torus(seat,R,.94),'ME-03422')
    # Place the liquid bead within the upper flange width.
    outline=[(-156,-181),(158,-181),(164,-135),(128,-91),(118,93),(135,136),(157,159),(166,181),(-165,181),(-155,151),(-119,95),(-118,-76),(-158,-124)]
    def line(f):return CrossSection([[(x*(1-.12*f),y*(1-.05*f)) for x,y in outline]])
    bead=(line(.26)-line(.5)).extrude(.72).translate([0,0,-106.72])
    for name in ['bellhousing.flange','bell.seat.7','bell.seat.10','rear.rib.8','rear.rib.9']:
        record(C+name,original(C+name)-bead)
    add('panSeal','Upper pan liquid gasket','seals','Sealant',bead,'ME-03438')
    channels=merge(holes)
    assert len(channels.decompose())==5
    for component in channels.decompose():
        x,y,h,X,Y,H=component.bounding_box()
        label=('Jacket bridge' if X>100 else 'Pickup to pump' if h<-200 else
               'Front pocket' if x>80 else 'Bearing supply' if Y>0 else 'Pump to cooler')
        path(label,'pan',component)
    cuts=merge(holes+recess)
    print('Gallery circuits',len(merge(holes).decompose()),flush=True)
    wall=merge(stock)-cuts-bead
    # Integrate the cast network with the upper pan. Trim the flange, lower
    # land and pan skins at the new ribs so there is no double wall.
    for item in ['upper.pan.flange','upper.oil.pan','lower.pan.land']:
        name=C+item
        part=original(name)
        record(name,part-cuts-wall-bead)
    # Split physically separate galleries for the inspection controls.
    for j,m in enumerate(sorted(wall.decompose(),key=lambda a:a.volume(),reverse=True)):
        if m.volume()<.001:continue
        print('gallery',j,round(m.volume()),np.round(m.bounding_box(),1))
        add('gallery.'+str(j),'Upper pan gallery '+str(j+1),'pan','Aluminum',m,'ME-03422 • LU-02509')
pan()
(folder/'layout.json').write_text(json.dumps(dict(changes=changes,added=added,checks=checks,paths=paths),separators=(',',':')))
print(len(changes),'recut',len(added),'added')
