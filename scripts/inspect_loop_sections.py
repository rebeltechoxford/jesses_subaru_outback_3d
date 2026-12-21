"""Sample radial sections on finished hose, fitting and clip meshes, in crank mm."""
from preheat_loop import short,long,path,load,unit,solid,np,norm,clamp_axes,straight,elbow,X,Y,Z

stock=load('dist/assets',['loop06','throttle06'])
def profile(m,p,t,length):
    n=unit(np.cross(t,Z if abs(t@Z)<.85 else Y))
    rows=[]
    for j in range(48):
        angle=(j+.371)*np.pi/24
        u=n*np.cos(angle)+np.cross(t,n)*np.sin(angle)
        hits=m.ray_cast(p,p+u*length)
        rows.append([norm(np.array(h.position)-p) for h in hits])
    return rows

def part(k):return solid(*stock[k][:2])

for key,stub in [(short,straight),(long,elbow)]:
    host,u,start,end,_,pts,branch,_=path(key)
    hose=part(key)
    radii=[]
    # Middle of each segment avoids choosing the tangent on a polygon edge.
    for a,b in zip(pts[1:-2],pts[2:-1]):
        radii.extend(profile(hose,(a+b)*.5,unit(b-a),8.8))
    assert all(len(x)==2 for x in radii)
    wall=np.diff(radii,axis=1)
    print(key,len(wall),'wall',round(wall.min(),4),round(wall.max(),4))
    assert wall.min()>2.15
    for i,(c,v,w) in enumerate(clamp_axes(key)):
        fitting=part(stub if i==0 else host)
        band=part(key+'.clip.'+str(i))
        f=np.array(profile(fitting,c,v,6.5))
        rubber=np.array(profile(hose,c,v,8.8))
        tab=profile(band,c,v,8.6)
        assert f.shape==rubber.shape==(48,2)
        inner=rubber[:,0]-f[:,1]
        outer=np.array([m[0]-s[1] for m,s in zip(tab,rubber) if m])
        tip=start if i==0 else end
        bead=np.array(profile(fitting,tip-4.44*v,v,6))
        bore=np.array(profile(hose,tip-4.44*v,v,8.8))
        beadGap=bore[:,0]-bead[:,1]
        print(i,'tube / rubber / band',inner.min(),outer.min(),len(outer),'bead',beadGap.min(),'wall',np.diff(bore,axis=1).min())
        assert min(inner)>0 and min(outer)>0 and len(outer)>=38
        assert min(beadGap)>0 and np.diff(bore,axis=1).min()>1.6
