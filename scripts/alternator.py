"""2010 3.6R A3TJ3591 generator. SC(H4SO)-3, -7, -21 through -25.
Nominal slip rings, brush length. Covers, claws, winding count, clocking and
mount profiles estimated from 23700AA620 and AS-PL A5141 replacement photos.
"""
from water import M,solid,np,merge
from manifold3d import CrossSection as CS
from math import sin,cos,pi

C='ez.centre.'
A=C+'generator.'
O=np.array([-25.069,0.,189.156])
CAST='Cast aluminium'
STEEL='Ground steel'
COPPER='Winding copper'
BLACK='Connector polymer'
ZINC='Plated hardware'
SPIN={A+k for k in ('rotor.shaft','rotor.front','rotor.back','rotor.field','fan.front','fan.rear','slip.0','slip.1','sleeve')}
def turn(m,d):
    return m.rotate([0,-d,0])
def tube(y,b,r,n=96):
    return M.cylinder(b-y,r,r,n).rotate([-90,0,0]).translate([0,y,0])
def ring(y,b,r,ri,n=96):
    return tube(y,b,r,n)-tube(y-1,b+1,ri,n)
def point(angle,r):
    t=angle*pi/180
    return np.array([r*cos(t),0,r*sin(t)])
def box(x,y,z,w,l,h):
    return M.cube([w,l,h]).translate([x,y,z])
def lathe(profile):
    poly=np.array(profile,dtype=float)
    if (poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1)).sum()<0:poly=poly[::-1]
    return M.revolve(CS([poly]),96).rotate([-90,0,0])
def slot(r0,r1,width,y,b):
    # Radiused through-windows in the die casting.
    rect=CS.square([r1-r0-2,width-2]).translate([r0+1,1-width/2]).offset(1,quality=16)
    return rect.extrude(b-y).rotate([-90,0,0]).translate([0,y,0])
def winding(front=-206):
    # One continuous round conductor per tooth. Four complete racetrack
    # turns leave the lamination stack and wrap around both exposed ends.
    vs=[]
    fs=[]
    samples=[]
    for i in range(4):
        for j in range(9):
            theta=-pi/2+pi*j/8
            samples.append((i+j/20,-170+3.9*cos(theta),theta))
        for j in range(9):
            theta=pi/2+pi*j/8
            samples.append((i+.5+j/20,front+3.9*cos(theta),theta))
    n=8
    for i,(u,y,t) in enumerate(samples):
        for j in range(n):
            p=j*2*pi/n
            v=.9*cos(p)
            vs.append([45.5+2.23*u+.9*sin(p),y+v*cos(t),(3.9+v)*sin(t)])
        if not i:continue
        for j in range(n):
            a=(i-1)*n+j
            b=(i-1)*n+(j+1)%n
            fs.extend([[a,b,b+n],[a,b+n,a+n]])
    k=len(vs)-n
    for j in range(1,n-1):
        fs.extend([[0,j+1,j],[k,k+j,k+j+1]])
    v,f=np.array(vs),np.array(fs)
    aa,bb,cc=v[f].transpose(1,0,2)
    if np.sum(aa*np.cross(bb,cc))<0:f=f[:,::-1].copy()
    return solid(v,f)
def make(a):
    d={}
    def add(name,m,label,finish=CAST,dy=0,dz=0):
        d[A+name]=(m.translate(O),label,finish,[0,dy,dz])
    def neighbor(name):return solid(*a[C+name][:2]).translate(-O)
    # Front bearing shoulder and an open return to the stator stack.
    front=lathe([(23.5,-233),(28,-233),(30,-231),(46,-227),(54,-226),
                 (59,-224),(62,-221),(63,-218),(63,-198),(56.5,-198),
                 (56.5,-218),(51,-221),(26,-224),(26,-214),(23.5,-214)])
    rear=lathe([(56.5,-177),(63,-177),(63,-158),(61,-153),(57,-149),
                (50,-146),(44,-145),(17,-145),(17,-149),(44,-149),
                (51,-152),(56.5,-157)])
    # Four banks of radial face vents, diagonal ribs, and edge intake vents.
    vents=[]
    back=[]
    for quadrant in range(4):
        t=90*quadrant
        for j in [-3,-2,-1,0,1,2,3]:
            vents.append(turn(slot(50,67,6.7,-229,-203),t+j*10))
            back.append(turn(slot(52,68,6.5,-174,-146),t+j*10))
        for j in [-1.5,-.5,.5,1.5]:
            vents.append(turn(slot(30.5,44,7.4,-235,-217),t+j*15))
        vents.append(tube(-235,-216,3.25,24).translate(point(t+45,37)))
    for j in range(18):
        t=10+20*j
        if 0<t<135:continue
        back.append(turn(slot(23,48,6.9,-156,-143),t))
    front-=merge(vents)
    rear-=merge(back)
    # Four long frame screws across the stack, in raised corner bosses.
    holes=[]
    for i in range(4):
        u=point(45+i*90,64.7)
        front+=tube(-224,-198,5.2,32).translate(u)
        rear+=tube(-177,-152,5.2,32).translate(u)
        holes.append(tube(-225,-156,2.5,24).translate(u))
        bolt=tube(-225,-156,2.15,24)+tube(-225.4,-224,4.85,32)+tube(-229,-225,4.3,6)
        add('tie.'+str(i),bolt.translate(u),'Frame screw '+str(i+1),ZINC,-67)
    front-=merge(holes)
    rear-=merge(holes)
    for key in ['upper.ear.0','upper.ear.1','upper.stay.0','upper.mount.0.seat','bracket.eye.4']:
        front-=neighbor(key)
    # Outer band, axial tooth slots and the exposed coil ends.
    stack=ring(-198,-177,61.7,56)
    tooth=box(44,-198,-3,13,21,6)
    coil=winding()
    tucked=winding(-198.1)
    for i in range(24):
        ang=i*15+7.5
        stack+=turn(tooth,ang)
        add('coil.'+str(i),turn(tucked if i in (12,23) else coil,ang),'Stator winding '+str(i+1),COPPER,0,16)
    add('stack',stack,'Laminated stator', 'Pressed steel')
    add('cover.front',front,'Front vented casting',CAST,-94)
    add('bearing.front',ring(-228,-214,23.5,8.5),'Drive bearing',STEEL,-47)
    # Nominal running clearances across the two bearings and brush tracks.
    add('rotor.shaft',tube(-221,-150,8.48),'Field shaft',STEEL,25)
    add('bearing.rear',ring(-170,-162,15,8.5),'Rear bearing',STEEL,52)
    add('sleeve',ring(-162,-150,10,8.48),'Slip ring carrier',BLACK,62)
    for i,y in enumerate([-161,-155.5]):
        add('slip.'+str(i),ring(y,y+4.5,11.35,10),'Slip ring '+str(i+1),COPPER,65)
    add('rotor.field',ring(-197,-178,30,8.48),'Field coil',COPPER,21)
    # Interleaved claw poles tapered toward the opposite rotor face.
    for side,y,b,phase,tip in [('front',-201,-197,0,-179),('back',-178,-174,30,-196)]:
        plate=ring(y,b,40,8.48)
        root=box(32,y,-9,9,b-y,18)
        end=box(32,tip,-1.5,9,.5,3)
        pole=(root+end).hull()
        for i in range(6):plate+=turn(pole,phase+60*i)
        add('rotor.'+side,plate,'Claw pole '+side,STEEL,-14 if side=='front' else 45)
    for side,y in [('front',-202.5),('rear',-174)]:
        fan=ring(y,y+1.5,36,8.48)
        vane=box(22,y-6 if side=='front' else y+1,-.8,18,6.5,1.6)
        vane=vane.rotate([0,22,0]).translate([2,0,10])
        for i in range(12):
            fan+=turn(vane,i*30)
        add('fan.'+side,fan,side.title()+' internal fan','Bright steel',-28 if side=='front' else 47)
    # Bearing bridge, integrated brush regulator and rectifier modules.
    rear+=ring(-170,-149,17,15)
    rear+=tube(-149,-145,18)
    rear-=box(-7,-162,12,14,13,6)
    for i,y in enumerate([-160.7,-155.2]):
        add('brush.'+str(i),box(-2.5,y,11.35,5,3.9,18.5),'Carbon brush '+str(i+1),BLACK,76,30)
    reg=box(-13,-162,17,26,13,17)
    for y in [-160.7,-155.2]:reg-=box(-2.5,y,16,5,3.9,13.85)
    add('regulator',reg,'Regulator and brush holder',BLACK,88,25)
    bridge=ring(-155,-149,42,24)-box(-15,-156,10,30,9,36)
    for i in range(12):
        t=126+i*26
        u=point(t,33)
        bridge-=tube(-156,-148,3.75,24).translate(u)
        add('diode.'+str(i),tube(-157,-149,3.75,24).translate(u),'Rectifier diode '+str(i+1),BLACK,86)
    add('rectifier',bridge,'Rectifier heat sink','Milled deck',73)
    # The two connector datums follow the installed harness, not an
    # assumed aftermarket clocking. Keep the stud and plug seats distinct.
    add('socket',box(-41.9-O[0],-145,190-O[2],15.8,3.49995,10),'Regulator socket',BLACK,130)
    stud=np.array([3.,0.,196.])-O
    add('post',tube(-145,-143.50005,6.8,32).translate(stud),'B+ insulating boss',BLACK,125)
    add('cover.rear',rear,'Rear vented casting',CAST,112)
    return d
