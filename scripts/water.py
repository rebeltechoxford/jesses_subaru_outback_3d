"""CO-02659, CO-02613, LU-02508, LU-02562, ME-04263. Crank-local mm.
Run on the 7a45827 engine after the cooler saddle and full precision sump.
"""
from saddle import (C,CLIP,WALL,LAND,PAD,EDGE,SEAL,SUP,RET,GAL,COVER,stock,
    M,bore,merge,bezier,solid,load,serialize,trimesh,Path,np,json,lru_cache)
from passages import pipe
from math import pi
ROOT=Path('.work/water06')
T=C+'thermostat.'
K=C+'cooler.crossover'
LH=K+'.elbow'
N=C+'lower.water.neck'
X,Y,Z=np.eye(3)
def ring(a,b,r,ri,n=48):
    u=np.subtract(b,a)
    u=u/np.linalg.norm(u)
    return bore(a,b,r,n)-bore(a-u,b+u,ri,n)
def band(a,b,hose):
    return ring(a,b,8.35,6.5)-hose
def circle(x,y,z,t,r,n=72):return bore((x,y,z),(t,y,z),r,n)
def sweep(points,start,end,r=7,ri=5.25,normal=(1.,0.,0.),n=36):
    """Parallel-transport the annular wall. Match the actual end planes."""
    pts=np.array(points)
    tang=np.gradient(pts,axis=0)
    tang[0],tang[-1]=start,end
    tang/=np.linalg.norm(tang,axis=1)[:,None]
    u=np.array(normal,dtype=float)
    rings=[]
    t=np.arange(n)*2*np.pi/n
    for c,v in zip(pts,tang):
        u-=v*np.dot(u,v)
        u/=np.linalg.norm(u)
        offset=np.outer(np.cos(t),u)+np.outer(np.sin(t),np.cross(v,u))
        rings.append(offset)
    verts=np.concatenate([pts[:,None,:]+width*np.array(rings)
                          for width in (r,ri)]).reshape(-1,3)
    faces=[]
    rows=len(pts)
    order=[*range(rows),*range(2*rows-1,rows-1,-1)]
    for a,b in zip(order,order[1:]+order[:1]):
        for i in range(n):
            j=(i+1)%n
            faces.extend([[a*n+i,a*n+j,b*n+j],[a*n+i,b*n+j,b*n+i]])
    return solid(verts,faces)

def routes(d):
    # LU-02508 item 5. Route the aft elbow to the rear of the RH pad.
    u=np.array([0.,11.,-38.])/np.hypot(11,38)
    a=np.array([-197.25,-132.,-186.])+21*u
    c=np.array([-156.,-99.,-163.])
    start=a+11*u
    radius=(-99-start[1])/(1-u[2])
    t=np.linspace(np.arctan2(u[1],u[2]),0,39)
    path=[a]+[np.array([a[0],-99+radius*(np.cos(q)-1),start[2]+radius*(u[1]-np.sin(q))]) for q in t]
    t=np.linspace(0,np.pi/2,29)
    path+=[np.array([a[0]+27*(1-np.cos(q)),-99,-190+27*np.sin(q)]) for q in t]+[c]
    d[RET]=sweep(path,u,X)
    d[CLIP+'0']=band(a+2*u,a+8*u,d[RET])
    d[CLIP+'1']=band(c-10*X,c-4*X,d[RET])
    # LU-02508 item 6. The front connection reaches a transverse metal pipe.
    a=np.array([-197.25,-193.,-164.])
    b=np.array([-112.,-248.,-165.])
    e=np.array([95.,-248.,-165.])
    path=[a]+bezier(a-14*Y,a-57*Y,b-60*X,b-16*X,38)+[b]
    d[SUP]=sweep(path,-Y,X)
    d[CLIP+'2']=band(a-3*Y,a-9*Y,d[SUP])
    d[CLIP+'3']=band(b-X*10,b-X*4,d[SUP])
    d[K]=ring(b,e,6,4.5)
    # LU-02508 item 8. Keep below the chain cover until behind its angled flange.
    f=np.array([151.,-214.,-238.])
    g=np.array([151.,-126.,-201.])
    d[LH]=sweep([e]+bezier(e+13*X,e+46*X,f-40*Y,f,36)
        +bezier(f,f+44*Y,g-Z*37,g-13*Z,33)[1:]+[g],X,Z,normal=Y)
    d[CLIP+'4']=band(e+3*X,e+9*X,d[LH])
    d[CLIP+'5']=band(g-10*Z,g-4*Z,d[LH])
    # Two independent mounting tabs against the chain cover.
    for i,x in enumerate((-61,62)):
        loc=np.array([x,-248.,-165.])
        strap=ring(loc-5*X,loc+5*X,7.6,6)
        j=np.array([x,-241.,-150.])
        foot=(bore(j,j+4*Y,6.5)+M.cube([10,4,15]).translate([x-5,-241,-165]))
        stud=bore(j-Y,j+5*Y,3.25)
        d[C+f'pipe.clamp.{i}']=strap
        d[C+f'pipe.foot.{i}']=foot-stud-bore(loc-6*X,loc+6*X,7.6,48)
        d[C+f'pipe.mount.{i}']=bore(j-4.5*Y,j-1*Y,5.77,6)+bore(j-Y,j,6)+bore(j,j+4*Y,2.95)
    return c,g

def make():
    old=load(ROOT/'old',['ez36','ez36-oil'])
    cast=json.loads(Path('.work/saddle06/saddle.json').read_text())
    @lru_cache(None)
    def orig(k):
        if k in cast:return solid(*cast[k])
        return solid(*old[k][:2])
    d={}
    c,g=routes(d)
    d[PAD]=stock(False)[PAD]
    # An angled passage links the aft elbow to the extant jacket. Run the
    # drill through the sleeve too so that the wall cannot cap the waterway.
    a=np.array([-87.,-73.,-142.])
    b=np.array([-137.,-99.,-163.])
    branch=pipe(8.4,a,b,c+14*X)+bore(c,c+16*X,6.25,48)
    core=pipe(4.2,a,b,c-X)
    gallery=orig(GAL)
    jacket=next(solid(v,f) for v,f,t in load('dist/assets',['ez36-galleries']).values() if t['part']=='Jacket bridge')
    wall=orig(WALL)
    d[GAL]=gallery-core
    d[WALL]=(wall+(branch-gallery-jacket))-core
    thermostat(d,g,orig)
    return d

def wire(points):
    n=12
    t=np.arange(n)*2*pi/n
    vs=[]
    for c,v in zip(points,np.gradient(points,axis=0)):
        v=v/np.linalg.norm(v)
        u=np.cross(v,X)
        u=u/np.linalg.norm(u)
        vs.extend(c+np.outer(np.cos(t),u)+np.outer(np.sin(t),np.cross(v,u)))
    f=[]
    for i in range(len(points)-1):
        for j in range(n):
            x,y=i*n+j,i*n+(j+1)%n
            f.extend([[x,y,y+n],[x,y+n,x+n]])
    last=len(vs)-n
    for j in range(1,n-1):
        f.extend([[0,j+1,j],[last,last+j,last+j+1]])
    return solid(vs,f)+M.sphere(1,16).translate(points[0])+M.sphere(1,16).translate(points[-1])

def valve_fit():
    # CO-02420 specifies >=9 mm at 95 C. Guide sizes and the stepped
    # capsule are estimates from 21200AA170 photos, not service dimensions.
    def cyl(x,t,r):return circle(x,-145,-156,t,r)
    cage=cyl(136,138,20.4)-cyl(135,139,6.65)
    arms=merge([M.cube([27,2,5]).translate([137,-145+r,-158.5]) for r in [-20,18]])
    capsule=(cyl(138,164,6)+cyl(164,170,4.4))-cyl(153,171,2.3)
    return {T+'cage':cage+arms,T+'capsule':capsule,T+'stem':cyl(155,173,2.2)}

def thermostat(d,g,orig):
    # CO-02659 housing. Axis points outward on the vehicle LH side.
    y,z=-145.,-156.
    def cyl(x,t,r,n=72):return circle(x,y,z,t,r,n)
    def rim(x,t,r,ri):return cyl(x,t,r)-cyl(x-1,t+1,ri)
    # Recover casting material removed by the superseded seat and pipe.
    upstream=json.loads(Path('.work/oil06/layout.json').read_text())
    region=M.cube([110,105,130]).translate([116,-198,-220])
    # Reconstruct just the affected window to avoid coplanar seams.
    raw=solid(*upstream['changes'][WALL])
    flange=orig(C+'upper.pan.flange')
    restore=raw.trim_by_plane(Z,-190)-flange
    wall=(d[WALL]-region)+(restore^region)
    # Continuous bowl, inboard recess and gasket groove. Keep the junction
    # to the left water chamber clear of the chain cover.
    boss=cyl(124,166,30.7)
    inlet=bore(g,g+Z*24,6.4,48)+bore(g+Z*13,g+Z*36,8.2,48)
    boreIn=bore(g-Z,g+Z*43,4.5,48)
    inside=cyl(123,162,21.7)+cyl(162,168,28)
    stop=cyl(120,124,24)
    seat=(boss+stop+inlet)-inside-boreIn
    housing=rim(166,175,30.3,15.5)
    housing-=cyl(165,168,28)
    # Two opposing tabs in the lower-outboard and upper-inboard quadrants.
    for i,(yy,zz) in enumerate([(-166,-181),(-124,-131)]):
        centre=np.array([166.,yy,zz])
        ear=bore(centre,centre+9*X,8.5,48)
        screw=bore(centre-17*X,centre+10*X,3.3,48)
        stock=bore(centre-20*X,centre,8.5,48)
        seat=(seat+stock)-screw
        boss+=stock
        d[T+f'ear.{i}']=ear-screw-cyl(165,168,28)
        housing-=ear
        d[T+f'{i}.seat']=ring(centre+9*X,centre+10.5*X,6.4,3.15)
        d[T+f'{i}.hex']=bore(centre+10.5*X,centre+15*X,5.77,6)+bore(centre-14*X,centre+10.5*X,2.96,36)
    d[WALL]=wall-boss-inlet-stop
    d[T+'seat']=seat-inside-boreIn
    d[T+'housing']=housing
    # Lower radiator pipe and rolled bead, on the same flow axis.
    a=np.array([175.,y,z])
    b=np.array([219.,-211.,-195.])
    path=bezier(a,a+52*X,b+48*Y,b,55)+[b-18*Y]
    d[N]=sweep(path,X,-Y,18,15.5,normal=Y,n=64)
    d[C+'radiator.bead']=ring(b-15*Y,b-10*Y,19.6,17,64)-d[N]
    d[T+'gasket']=rim(162,168,28,24)
    d[T+'flange']=rim(164,166,24,15)
    # Static cold study. Seat ring and poppet face touch at X=164.
    d[T+'poppet']=cyl(162,164,17.5)-cyl(161,165,6)
    d.update(valve_fit())
    d[T+'bridge']=M.cube([2,35,3]).translate([173,y-17.5,z-1.5])
    d[T+'housing']-=d[T+'bridge']
    turn=np.linspace(0,10*pi,351)
    points=np.column_stack((139+22*turn/(10*pi),y+9*np.cos(turn),z+9*np.sin(turn)))
    spring=wire(points)
    d[T+'spring']=spring
    peg=np.array([164.,y,z+20])
    d[T+'flange']-=bore(peg-X,peg+3*X,1.25,32)
    d[T+'jiggle.pin']=bore(peg-X,peg,1.9,32)+bore(peg,peg+2.7*X,.78,32)+bore(peg+2.7*X,peg+3.5*X,1.7,32)

def build(valve_only=False):
    data={}
    target=Path('.work/thermo06') if valve_only else ROOT
    target.mkdir(parents=True,exist_ok=True)
    for k,m in (valve_fit() if valve_only else make()).items():
        m=m.simplify(.00015)
        pieces=[q for q in m.decompose() if abs(q.volume())>.00005]
        assert len(pieces)==1 and pieces[0].volume()>0,(k,[q.volume() for q in pieces])
        data[k]=serialize(pieces[0])
        try:solid(*data[k])
        except AssertionError:raise AssertionError(k)
    (target/'water.json').write_text(json.dumps(data,separators=(',',':')))
    print('changed',len(data))
if __name__=='__main__':
    import sys
    build('--thermostat' in sys.argv)
