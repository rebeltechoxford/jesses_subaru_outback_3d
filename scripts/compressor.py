"""2010 US H6 Denso TSE14C envelope. AC-02153, AC-02061, AC-02105.
Crank frame, mm. Estimated castings and bolt locations, no pressure model.
"""
from water import M,X,Y,Z,np,solid,bore,merge,Path
from linked_sweep import load

C='ez.centre.'
P=C+'compressor.'
x,z=142.437,165.226

def cyl(r,s,e,u=x,v=z,n=64):
    return bore([u,s,v],[u,e,v],r,n)
def top(r,s,e,u,v,n=40):
    return bore([u,v,s],[u,v,e],r,n)
def bar(r,s,e,u,v,n=40):
    return bore([s,u,v],[e,u,v],r,n)
def block(p,q):
    return M.cube(np.subtract(q,p)).translate(p)
def ramp(s,e,r,t):
    return M.cylinder(e-s,r,t,72).rotate([-90,0,0]).translate([x,s,z])
def pin(q,r):
    return M.sphere(r,20).translate(q)
def tube(points,r):
    return merge([bore(s,e,r,24) for s,e in zip(points,points[1:])]+[pin(q,r) for q in points[1:-1]])

def make(a):
    out={}
    def put(k,m,label,finish='Cast aluminium',shift=(0,0,65)):
        m=m.simplify(.00013)
        out[k]=(m,label,finish,list(shift))
    def get(k):return solid(*a[C+k][:2])
    # Continuous stepped casting with rounded shoulders at both ends.
    body=merge([cyl(22,-251,-242),ramp(-247,-241,25,42),
        ramp(-241,-236,42,48.4),ramp(-236,-233,48.4,49.4),
        cyl(49.4,-233,-202),ramp(-202,-201,49.4,50.9),
        cyl(50.9,-201,-199),ramp(-199,-198,50.9,49),
        cyl(47.7,-198.2,-154),ramp(-197,-196,49,50.3),
        cyl(50.3,-196,-195),cyl(48.6,-195,-158),
        ramp(-159,-158,48.6,50.7),cyl(50.7,-158,-156),
        ramp(-156,-155,50.7,48.6),cyl(50.5,-154.25,-152),
        ramp(-152,-150,50.5,47),cyl(47,-150,-132),
        ramp(-132,-125,47,42),ramp(-125,-121,42,28),cyl(21,-122,-120)])
    # Longitudinal casting ribs and reliefs on the cylinder jacket.
    for j in range(12):
        t=np.pi*j/6
        u,v=x+48*np.cos(t),z+48*np.sin(t)
        body+=cyl(2,-198.5,-157,u,v,20)
    # The existing lower bracket eyes and upper rib remain the model datums.
    # Use circular saddles, never fill a bracket bore with the housing.
    for u,v in [(110,119),(166,115)]:
        body-=cyl(11.005,-241,-215,u,v,48)+cyl(10,-253,-241,u,v,48)
    body-=get('upper.gusset.1')
    body-=cyl(8,-255,-221)
    # Mounting ears with transverse M8 passages per A732001132. The two
    # lower eyes are offset from the upper pair as on the installed envelope.
    for i,(y,h,side) in enumerate([(-220,215,1),(-138,207,1),(-204,111,-1),(-140,111,-1)],1):
        boss=bar(7.2,98,189,y,h)+bar(9.5,98,110,y,h)+bar(9.5,177,189,y,h)
        for u,sign in ((101,1),(182,-1)):
            tang=bar(7,u,u+4,y,h)
            root=bar(10,u,u+4,y,h-26*side)
            inner=bar(4,u+17*sign,u+17*sign+4,y,h-14*side)
            boss+=(tang+root+inner).hull()
        body=(body+boss)-bar(4.35,80,208,y,h)
        stud=bar(3.94,94,189,y,h)+bar(7.4,189,190.5,y,h)+bar(6.9,190.4,195.7,y,h,6)
        put(P+'mount.'+str(i),stud,'Compressor bolt '+str(i)+' · M8 × 95','Plated hardware',(90,0,0))
    # Axial fasteners run inside cast ridges across the three main sections.
    bores=[]
    for i,(dx,dz) in enumerate([(37,30),(-37,30),(-37,-29),(37,-29)],1):
        u,h=x+dx,z+dz
        boss=cyl(6.2,-238,-126,u,h,32)
        body+=boss
        bores.extend([cyl(3,-249,-127,u,h,32),cyl(6.1,-245,-238,u,h,32)])
        screw=cyl(2.85,-238,-127,u,h,32)+cyl(5.8,-239.1,-238,u,h,32)+cyl(5.35,-243,-239,u,h,6)
        put(P+'tie.'+str(i),screw,'Compressor case screw '+str(i),'Plated hardware',(0,-65,0))
    # Rear capacity-control solenoid pocket, sealed insert, connector and lead.
    u,h=191.,148.
    body+=(cyl(13,-154,-125,u,h)+cyl(13,-154,-125,168,151)).hull()
    body-=cyl(10,-148,-119,u,h)+cyl(11.1,-125,-119,u,h)
    valve=cyl(9.9,-148,-123,u,h)+cyl(11,-125,-122,u,h)
    put(P+'regulator',valve,'Displacement control solenoid','Ground steel',(0,36,0))
    put(P+'coil',cyl(8.8,-122,-120,u,h),'Solenoid terminal potting','Connector polymer',(0,48,0))
    path=[[191,-120,148],[191,-116,148],[204,-116,156],[209,-126,166],[204,-136,186],[204,-136,203]]
    put(P+'lead',tube(path,2.6),'Compressor control pigtail','Black elastomer',(35,22,0))
    plug=block([197,-141,203],[211,-131,224])+block([199,-143,206],[209,-140,220])
    plug-=block([198.6,-139.7,212],[209.4,-132.3,225])
    plug+=block([197.4,-141.6,207],[210.6,-130.5,209.5])
    plug+=block([197.3,-141.8,220],[210.7,-130.2,222])
    put(P+'plug',plug,'Control valve socket','Connector polymer',(38,22,0))
    for i,s in enumerate([201.5,206.5]):
        put(P+'pin.'+str(i),block([s-.8,-136.5,212],[s+.8,-135.5,220]),'Valve contact '+str(i+1),'Bright steel',(38,22,10))
    # Machine the two refrigerant pads and individual clamping screws.
    # Keep the swept end bends at the actual Phase 12 endpoints.
    hvac=load(Path('.work/hvac12'),['hvac12'])
    for i,(u,v,diam,k) in enumerate([(130.437,-195.,9.6,'high'),(157.437,-166.,12.,'low')]):
        name='Discharge' if not i else 'Suction'
        s=u-18
        pad=(top(11.85,196,222,u,v)+top(8,196,222,s,v)).hull()
        pad+=(top(13,217,221,u,v)+top(9,217,221,s,v)).hull()
        for side in [-1,1]:
            pad+=(top(2.0,207,219,u+side*10,v)+top(2.0,202,205,u+side*18,v)).hull()
        body=(body+pad)-top(diam/2,188,225,u,v)-top(3.2,204,225,s,v)
        flange=(top(11,222,229,u,v)+top(7.8,222,229,s,v)).hull()
        flange+=top(8.6,228,230.6,u,v)
        flange-=top(3.25,220,231,s,v)+top(diam/2,220,231,u,v)
        put(C+'ac.port.'+str(i),flange,name+' fitting','Milled deck',(0,0,90))
        screw=top(2.95,204,229,s,v)+top(6.3,229,230.4,s,v)+top(5.9,230.2,235,s,v,6)
        put(P+'port.bolt.'+str(i),screw,name+' fitting screw','Plated hardware',(0,0,115))
        stub=get('ac.stub.'+str(i))
        # Join the existing slightly oblique inlet cut to the machined flat.
        stub+=top(8,230.6,232.2,u,v,36)-top(diam/2,230,233,u,v,36)
        w,f,_=hvac['p12.'+k]
        stub-=solid(w+[0,267,-590],f)
        put(C+'ac.stub.'+str(i),stub,name+' elbow','Milled deck',(0,0,100))
    # Front upper sensor socket with a keyed latch on the connector body.
    body+=top(11,199,229,141,-219)
    sensor=top(8,229,232,141,-219)+block([134,-235,230],[148,-214,239])
    sensor+=block([133,-234,229],[149,-232,240])+block([137,-232,238],[145,-217,241])
    sensor-=block([135.5,-236,231.5],[146.5,-224,237.5])
    put(P+'sensor',sensor,'Compressor sensor plug','Connector polymer',(0,-18,70))
    body-=bar(4.35,80,208,-220,215)
    body-=merge(bores)
    put(P+'shell',body,'TSE14C · compressor housing')
    return out
