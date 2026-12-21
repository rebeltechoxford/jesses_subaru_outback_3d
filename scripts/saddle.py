"""EZ36D cooler saddle. LU-02384/5, 104-H6 photo 209.
Use after sump.py on the staged pre-saddle export. Millimetres, crank frame.
"""
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
from passages import M,merge,load,bore,solid,serialize,trimesh
from sump import C,WALL,LAND
ROOT=Path('.work/saddle06')
PAD=C+'cooler.mount'
EDGE=WALL+'.chain.land'
SUP=C+'cooler.supply'
RET=C+'cooler.return'
CLIP=C+'cooler.clip.'
COVER=C+'timing.cover'
SEAL=C+'chain.case.seal'
GAL='oil.gallery.0'
def axial(a,b,r,z=-171,n=96):return bore((a,-152,z),(b,-152,z),r,n)
def water(x,z,y,t,r):return bore((x,y,z),(x,t,z),r,48)
def tube(points,start,end,reduce=False):
    """Parallel-transport the annular wall. Match the actual end planes."""
    pts=np.array(points)
    tang=np.gradient(pts,axis=0)
    tang[0],tang[-1]=start,end
    tang/=np.linalg.norm(tang,axis=1)[:,None]
    u=np.array([1.,0.,0.])
    rings=[]
    n=36
    t=np.arange(n)*2*np.pi/n
    for c,v in zip(pts,tang):
        u-=v*np.dot(u,v)
        u/=np.linalg.norm(u)
        offset=np.outer(np.cos(t),u)+np.outer(np.sin(t),np.cross(v,u))
        rings.append(offset)
    taper=np.clip(1-np.linalg.norm(pts-pts[-1],axis=1)/20,0,1) if reduce else np.zeros(len(pts))
    verts=np.concatenate([pts[:,None,:]+(r-taper*d)[:,None,None]*np.array(rings)
                          for r,d in [(7,1),(5.25,.75)]]).reshape(-1,3)
    faces=[]
    rows=len(pts)
    order=[*range(rows),*range(2*rows-1,rows-1,-1)]
    for a,b in zip(order,order[1:]+order[:1]):
        for i in range(n):
            j=(i+1)%n
            faces.extend([[a*n+i,a*n+j,b*n+j],[a*n+i,b*n+j,b*n+i]])
    return solid(verts,faces)
def bezier(a,b,c,d,count):
    return [(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for t in np.linspace(0,1,count)]
def hoses():
    # Sweep a U bend between the existing water neck and the cast stub.
    # Both spring bands sit on straight portions of the hose.
    bottom=np.array([-197.25,-215.,-164.])
    top=np.array([-158.75,-215.,-185.])
    j=np.array([0.,1.,0.])
    arc=[(bottom+top)/2+(bottom-top)/2*np.cos(t)-j*22*np.sin(t) for t in np.linspace(0,np.pi,45)]
    m=tube([bottom+j*22,*arc,top+j*14],-j,j)
    yield SUP,m
    for i,(x,y,z) in enumerate([(-197.25,-207,-164),(-158.75,-208,-185)]):
        yield CLIP+str(i),water(x,z,y-3.5,y+3.5,8.15)-water(x,z,y-4,y+4,6.8)-m
    # Reach the actual face of the crossover with matching tangent.
    start=np.array([-197.25,-132.,-186.])
    u=np.array([0.,11.,-38.])/np.hypot(11,38)
    end=np.array([-88.,-244.,-189.])
    v=np.array([12.,0.,29.])/np.hypot(12,29)
    a=start+21*u
    b=np.array([-177.,-164.,-249.])
    c=np.array([-125.,-247.,-232.])
    p=np.array([.44,-.898,0.])
    q=np.array([.92,-.1,.37])
    path=bezier(a,a+40*u,b-32*p,b,35)
    path+=bezier(b,b+33*p,c-28*q,c,39)[1:]
    path+=bezier(c,c+21*q,end-30*v,end,34)[1:]
    yield RET,tube(path,u,v,True)
def stock(front_stub=True):
    # The front relief is behind the original groove and ahead of the RTV.
    # The gland, connector lead-in, feed opening and exterior face are retained.
    a=load(ROOT/'old',['ez36','ez36-oil'])
    upstream=json.loads(Path('.work/sump06/sump.json').read_text())
    @lru_cache(None)
    def p(k):
        if k==WALL:return solid(*upstream[k])
        v,f,_=a[k]
        v=v.copy()
        for axis,z in [(0,-129),(1,-177),(2,-190),(2,-196)]:
            v[abs(v[:,axis]-z)<.00005,axis]=z
        if k==PAD:
            # Land the two lips on the existing 5 mm nominal ring. The first
            # layout left a 0.02 mm modeling stand-off at the groove floor.
            r=np.linalg.norm(v[:,1:]-[-152,-171],axis=1)
            face=(abs(v[:,0]+163.98)<.00005)&(r>29)&(r<34)
            assert face.sum()>100
            v[face,0]=-164
        return solid(v,f)
    flat=M.cube([48,28,110]).translate([-163.7,-209,-228])
    # Add a step down to the clean passage, inside the existing connector seat.
    shoulder=axial(-160,-129,10.6)-axial(-161,-128,6.38)
    pad=(p(PAD)+shoulder)-flat
    # Reconstruct backing metal over the RH corner. Cut the whole circular
    # pad profile at the true plane. Continue both galleries through the back.
    back=axial(-158,-121,40.6).trim_by_plane((0,1,0),-177).trim_by_plane((0,0,1),-190)
    # Draw the underside of the backing into the existing lower rail.
    back=back.trim_by_plane((.25,0,1),-222.25/np.hypot(.25,1))
    opening=axial(-162,-129,39,-171,48)
    sleeve=merge([axial(-129,-120,r,z,20) for z,r in [(-171,7.6),(-150,7)]])
    wall=(p(WALL)+back)-opening-sleeve
    # Water stub ends in the adapter. The upstream jacket is pending.
    stub=water(-158.75,-185,-201,-179,4.8)+water(-158.75,-185,-201,-195,6.6)
    if front_stub:pad=(pad+stub)-water(-158.75,-185,-202,-174,3.25)
    changes={WALL:wall,PAD:pad,**dict(hoses())}
    for i in range(8):
        k=C+'oil.cooler.plate.'+str(i)
        changes[k]=p(k)-p(C+'heat.exchanger')
    return changes
def build():
    data={}
    for k,m in stock().items():
        m=m.simplify(.00018)
        chunks=[g for g in m.decompose() if abs(g.volume())>.0001]
        assert len(chunks)==(2 if k.endswith(("plate.4","plate.5")) else 1) and all(g.volume()>0 for g in chunks),(k,[g.volume() for g in chunks])
        data[k]=serialize(merge(chunks))
        if k==WALL:
            # Quantize as Blender will. Flip a collapsed diagonal to the
            # opposite corner of its adjacent face, preserving the vertices.
            v,f=map(np.array,data[k])
            xyz=(v.astype('float32')*np.float32(.001)).astype(float)*1000
            for attempt in range(20):
                g=trimesh.Trimesh(xyz,f,process=False)
                bad=np.flatnonzero(~g.nondegenerate_faces())
                if not len(bad):break
                i=bad[0]
                edge=np.argmax(np.linalg.norm(xyz[f[i]]-xyz[np.roll(f[i],-1)],axis=1))
                a,b,c=np.roll(f[i],-edge)
                j,=np.flatnonzero((f==a).any(1)&(f==b).any(1)&(np.arange(len(f))!=i))
                d,=set(f[j])-{a,b}
                f[i],f[j]=[a,d,c],[d,b,c]
            assert attempt<19 and g.is_volume and abs(g.volume-m.volume())<.5
            data[k][1]=f.tolist()
        try:solid(*data[k])
        except AssertionError:raise AssertionError(k)
    (ROOT/'saddle.json').write_text(json.dumps(data,separators=(',',':')))
    print('reconstructed',len(data))
if __name__=='__main__':build()
