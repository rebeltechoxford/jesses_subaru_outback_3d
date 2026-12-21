"""EZ36 throttle coolant comparison. FU-05047, CO-02609 and CO-02659, crank mm."""
from water import C,Path,np,M,ring,bore,bezier,sweep,X,Y,Z,solid,serialize,json,load
from throttle import line
from scipy.interpolate import CubicSpline
from numpy.linalg import norm
from itertools import combinations

D=Path('.work/loop06')
P=C+'preheat.'
A=C+'water.outlet'
R=C+'heater.return'
short=P+'99078AA280'
long=P+'21204AB130'
elbow=C+'throttle.elbow'
straight=C+'throttle.straight'
def unit(v):return v/norm(v)

def layout():
    # Each path starts on the throttle and finishes on its proposed takeoff.
    # Straight lands on both sides of the molded sections allow for clamp seats.
    return {
    short:(A,X,np.array(line[0],float),[[64,227,192],[79.36,237.89,192],[81,258,170]],
           [81,258,168],[99,258,142],-X),
    long:(R,unit(np.subtract(line[-1],line[-2])),np.array(line[-1],float),
          [[-5,259,182],[-7.8,278.5,177.4],[9.4,296.4,174.4],[61.95,287.02,168.45],[115.58,281.89,158.49],[155,289.46,158.79],[173.62,261.61,179.14],[178,246,160]],
          [178,246,158],[178,213,128],Y)}
def path(k):
    host,u,a,q,t,b,h=layout()[k]
    t,b=np.array(t,float),np.array(b,float)
    q=np.array(q,float)
    q[0]=a+3*u
    q[-1]=t+2*Z
    s=np.r_[0,np.cumsum(norm(np.diff(q,axis=0),axis=1))]
    spline=CubicSpline(s,q,bc_type=((1,u),(1,-Z)))
    steps=np.linspace(0,s[-1],max(54,int(s[-1]/1.7)))
    rad=norm(spline(steps,1),axis=1)**3/np.maximum(norm(np.cross(spline(steps,1),spline(steps,2)),axis=1),1e-9)
    points=np.array([a-13*u,*spline(steps),t-15*Z])
    bend=9.0 if k==short else 13.
    foot=t.copy();foot[2]=b[2]
    center=foot-h*bend+Z*bend
    branch=np.array([b,*[center+bend*(h*np.sin(d)-Z*np.cos(d)) for d in np.linspace(0,np.pi/2,21)],t])
    return host,u,a,t,h,points,branch,float(rad.min())
def clamp_axes(k):
    host,u,a,t,h,pts,branch,r=path(k)
    return [(a-9.5*u,u,unit(np.cross(X,u) if k==long else .5*Y+.8660254*Z)),(t-10*Z,Z,X if k==long else -X)]

def clip(c,v,w):
    # A fork straddles a central tongue. Keep the contact ring closed at the back.
    n=np.cross(v,w)
    def block(x,y,z,l,d,h):
        return M.cube([l,d,h],True).transform(np.column_stack([v,n,w,c+x*v+y*n+z*w]))
    band=ring(c-2.84*v,c+2.84*v,7.62,6.79,64)
    band-=block(0,-3.0,6.8,2.35,6.1,5)
    for j in (-1,1):
        band-=block(2.26*j,3.0,6.8,2.08,6.1,5)
    # Pressed tabs, two on one side and a single narrower center tongue.
    for x,side in [(-2.,-1),(2.,-1),(0.,1)]:
        band+=block(x,1.6*side,9.25,1.46,1.12,4.75)
        band+=block(x,1.96*side,11.52,1.46,1.84,.88)
    return band

def jaws(c,v,w,reach):
    n=np.cross(v,w)
    def box(x,y,z,L,d,h):
        return M.cube([L,d,h],True).transform(np.column_stack([v,n,w,c+x*v+y*n+z*w]))
    m=box(0,0,12.25+reach/2,7.1,11,reach)
    for j in (-1,1):m+=box(0,j*4.3,10.8,7.1,2.35,4.2)
    return m

def generate(get):
    out={}
    def add(k,label,material,part,role):
        m=part.simplify(.00009)
        assert len(m.decompose())==1 and m.volume()>0,(k,len(m.decompose()))
        q=serialize(m)
        solid(*q)
        out[k]=dict(mesh=q,label=label,mat=material,role=role)
    for k,role in [(short,'A'),(long,'C')]:
        host,u,a,t,h,pts,branch,r=path(k)
        print(k,round(r,3),round(norm(np.diff(pts,axis=0),axis=1).sum(),2))
        primary=get(host)
        # Cope the branch against the tube, then drill into the existing bore.
        o=branch[0]
        lateral=sweep(branch,h,Z,4.4,2.85,normal=Y if k==short else X,n=48)
        lateral+=ring(t-6*Z,t-3*Z,5.03,3.9)
        wall=bore(o-10*(Y if k==short else X),o+10*(Y if k==short else X),6.75,48)
        lateral-=wall
        core=bore(o,branch[1]+h*.12,2.79,48)
        pipe=(primary-core)+lateral
        add(host,'14070 · supply branch' if k==short else '14165 · return branch','Bright steel' if k==short else 'Pressed steel',pipe,role)
        hose=sweep(pts,u,-Z,6.74,4.43,normal=Z,n=48)
        hose-=bore(a-6.01*u,a-2.99*u,5.06,48)
        hose-=bore(t-6.01*Z,t-2.99*Z,5.06,48)
        add(k,'99078AA280 · short hose' if k==short else '21204AB130 · molded hose','Black elastomer',hose,role)
        out[k]['centerline']=pts.tolist()
        for i,(c,v,w) in enumerate(clamp_axes(k)):
            band=clip(c,v,w)
            add(k+'.clip.'+str(i),'Spring band · '+role+str(i+1),'Plated hardware',band,role)
    return out

if __name__=='__main__':
    D.mkdir(exist_ok=True,parents=True)
    stock=load('dist/assets',['ez36'])
    data=generate(lambda k:solid(*stock[k][:2]))
    (D/'loop.json').write_text(json.dumps(data,separators=(',',':')))
