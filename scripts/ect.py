"""WI-25518, WI-25519, WI-25520, WI-25617 and FU-05055.
Crank-local millimetres. E8 dimensions and branch bends are estimates.
"""
from water import bore,solid,ring,serialize,merge,M,Path,json,X,Y,Z
import numpy as np
from scipy.interpolate import CubicSpline
from numpy.linalg import norm
from functools import lru_cache

root=Path('.work/ect06')
C='ez.centre.'
P=C+'e8.'
plug=C+'sender.plug'
sender=C+'coolant.sender'
B=np.array([210.,-177.,0.])
hinge=B+[0,-7.65,180.8]
tilt=-11.
def box(x,y,z,w,d,h):
    return M.cube([w,d,h],True).translate(B+[x,y,z])
def cyl(x,y,z0,z1,r):
    return bore(B+[x,y,z0],B+[x,y,z1],r,32)
def rounded(x,y,z,w,d,h,r):
    return merge([cyl(x+i*(w/2-r),y+j*(d/2-r),z-h/2,z+h/2,r) for i in (-1,1) for j in (-1,1)]).hull()
def spline(t,raiseZ):
    k=np.array([[210,-177,191+t],[215,-173,205+.7*t],[228,-167,210+.45*t+raiseZ],[248,-156,202],[266,-156,185],[277,-160,163],[277,-154,151],[277,-142,149]],float)
    ts=np.r_[0,np.cumsum(norm(np.diff(k,axis=0),axis=1))]
    sp=CubicSpline(ts,k,bc_type=((1,[0,0,1]),(1,[0,1,0])))
    u=np.linspace(0,ts[-1],901)
    dist=np.r_[0,np.cumsum(norm(np.diff(sp(u),axis=0),axis=1))]
    return sp,u,dist
@lru_cache(None)
def frames(t):
    from scipy.optimize import brentq
    total=spline(0,0)[2][-1]
    dz=brentq(lambda d:spline(t,d)[2][-1]-total,-6,8)
    sp,u,dist=spline(t,dz)
    s=np.linspace(0,total,101)
    tau=np.interp(s,dist,u)
    ds=sp(tau,1)
    bend=norm(ds,axis=1)**3/np.maximum(norm(np.cross(ds,sp(tau,2)),axis=1),1.e-10)
    centers=np.vstack((B+[0,0,181+t],B+[0,0,188+t],sp(tau)))
    axes=np.vstack((Z,Z,ds/norm(ds,axis=1)[:,None]))
    normal=X.copy()
    normals=[]
    for axis in axes:
        normal-=axis*(axis@normal)
        normal/=norm(normal)
        normals.append(normal.copy())
    # A pair of parallel leads leaves the connector, then gathers into tape.
    u=np.clip((np.r_[-10.,-3.,s]-1)/19,0,1)
    half=2.35-1.2*u*u*(3-2*u)
    return centers,np.array(normals),np.cross(axes,normals),half,float(bend.min())
def surface(name,t):
    # Same station index for each insulation, conductor and wrap vertex.
    center,U,V,half,_=frames(t)
    wrap=name=='wrap'
    core=name.startswith('core')
    offset=0 if wrap else (-1 if name.endswith('1') else 1)
    center=center+(offset*half[:,None])*U
    if wrap:center,U,V=center[19:],U[19:],V[19:]
    radii=(3.22,2.18) if wrap else (.415,) if core else (.94,.425)
    N=24
    theta=np.arange(N)*2*np.pi/N
    units=U[:,None,:]*np.cos(theta)[None,:,None]+V[:,None,:]*np.sin(theta)[None,:,None]
    v=np.concatenate([center[:,None,:]+units*r for r in radii]).reshape(-1,3)
    n=len(center)
    rows=list(range(n))
    if not core:rows+=list(range(2*n-1,n-1,-1))+[0]
    f=[]
    for a,b in zip(rows,rows[1:]):
        for i in range(N):
            j=(i+1)%N
            f.extend([[a*N+i,a*N+j,b*N+j],[a*N+i,b*N+j,b*N+i]])
    if core:
        q=(n-1)*N
        for i in range(1,N-1):f.extend([[0,i+1,i],[q,q+i,q+i+1]])
    return v,np.array(f)
def generate():
    out={}
    def add(key,label,mat,m,role):
        if isinstance(m,tuple):
            v,f=m
            data=[v.round(6).tolist(),f.tolist()]
        else:
            m=m.simplify(.00005)
            assert len(m.decompose())==1 and m.volume()>0,(key,m.status(),len(m.decompose()))
            data=serialize(m)
        solid(*data)
        out[key]=dict(mesh=data,label=label,mat=mat,role=role)
    # Sensor-side shroud has a shallow lock lug and two isolated brass blades.
    shroud=rounded(0,0,172,14.4,11.4,12,4.3)-rounded(0,0,174,11.9,8.9,12,3.05)
    shroud+=box(0,-6.6,173.0,3.6,1.96,1.7)
    add(P+'socket','E8 sensor socket','E8 brown',shroud,'fixed')
    # Harness housing. Two terminals enter from the back into separate cavities.
    hood=rounded(0,0,174.6,17.9,14.8,11.8,5.1)-rounded(0,0,172,14.7,11.7,13,4.45)
    hood-=box(0,-7,175.5,6.9,4,15)
    hood+=rounded(0,0,179.2,10.6,5.9,18.8,.9)
    hood+=box(0,3.1,183,1.15,1.05,8.8)
    # Slot below the resilient rocker. Two trunnions capture its pivot.
    shaft=bore(hinge-4.5*X,hinge+4.5*X,.72,32)
    for sign in (-1,1):
        hood+=box(sign*3.92,-6.24,179.98,1.65,4.2,3.2)
    hood-=shaft
    latch=box(0,-7.65,178.65,5.65,1.28,15.3)-box(0,-7.65,173.2,4.3,3,2.95)
    latch+=bore(hinge-4.43*X,hinge+4.43*X,.71,32)
    for z in [183,184.3,185.6]:latch+=box(0,-8.42,z,5.6,.39,.44)
    add(P+'latch','E8 release tab','E8 brown',latch,'latch')
    for i,sign in enumerate((-1,1),1):
        x=sign*2.35
        hood-=box(x,0,175.7,3.62,3.15,13.3)+cyl(x,0,182,190,1.87)
        add(P+'blade.'+str(i),'E8 blade '+str(i),'E8 brass',box(x,0,172.1,1.56,.55,8.2),'fixed')
        female=box(x,0,175.65,3.58,3.11,11.3)-box(x,0,173.6,1.60,.58,8.9)
        female-=cyl(x,0,181,182,.96)
        add(P+'terminal.'+str(i),'Receptacle '+str(i),'Plated hardware',female,'free')
        boot=cyl(x,0,182.35,189.1,1.53)
        for z in [183,184.45,185.9,187.35]:boot+=cyl(x,0,z,z+.62,1.85)
        add(P+'seal.'+str(i),'Wire seal '+str(i),'E8 silicone',boot-cyl(x,0,182,191,.95),'free')
        add(P+'core.'+str(i),'Copper conductor '+str(i),'Winding copper',surface('core.'+str(i),0),'flex')
        code='YG' if i==1 else 'BrW'
        add(P+'wire.'+str(i),'E8 pin '+str(i)+' · '+code,'E8 '+code,surface('wire.'+str(i),0),'flex')
    add(plug,'E8 · brown two-way plug','E8 brown',hood,'free')
    add(P+'wrap','LH branch wrap','Black elastomer',surface('wrap',0),'flex')
    return out
if __name__=='__main__':
    out=generate()
    print(len(out),list(out))
    (root/'e8.json').write_text(json.dumps(out,separators=(',',':')))
