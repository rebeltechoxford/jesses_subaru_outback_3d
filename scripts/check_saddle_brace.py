"""Compare two provisional 41031W placements without changing the installed assembly."""
from pathlib import Path
import json
import numpy as np
import fcl
from linked_sweep import build,load
from passages import M,solid
from check_switch_tools import describe
from check_installed_access import assembly

def capsule(span,diameter,thickness):
    c=M.cylinder(thickness,diameter/2,diameter/2,48,True)
    return M.batch_hull([c.translate([sign*span/2,0,0]) for sign in [-1,1]])

def crossing_segments(a,b):
    """Intersect all triangle edges in both directions for the drawn lines."""
    points=[]
    for p,q in [(a,b),(b,a)]:
        u,v=q[1]-q[0],q[2]-q[0]
        n=np.cross(u,v)
        for start,end in zip(p,np.roll(p,-1,axis=0)):
            delta=end-start
            denom=delta@n
            if abs(denom)<1e-10:continue
            t=((q[0]-start)@n)/denom
            if -.000001<=t<=1.000001:
                point=start+t*delta
                x,y=np.linalg.lstsq(np.stack([u,v],axis=1),point-q[0],rcond=None)[0]
                if x>=-1e-6 and y>=-1e-6 and x+y<=1.000001:points.append(point)
    if len(points)<2:return []
    pair=max(((p,q) for p in points for q in points),key=lambda pts:np.linalg.norm(pts[0]-pts[1]))
    return list(pair) if np.linalg.norm(pair[0]-pair[1])>.0001 else []

def run():
    root=Path("dist")
    parts=assembly()
    datum=np.array(json.loads(Path("engine-report.json").read_text())["crankMM"])
    foot="fit.centre.cradle.flange"
    cases=[]
    for j,y,z in [(0,-605,333),(1,-642,347-15*14/39)]:
        # Outer bores follow the installed saddle spacing. The inner pair and
        # slotted center are a shape study from A410001281, not OE dimensions.
        ids=[f'fit.{s}.saddle.bolt.{j}.seat' for s in ['RH','LH']]
        raw=[parts[n][0]+datum for n in ids]
        xs=[(v[:,0].max()+v[:,0].min())/2 for v in raw]
        assert abs(xs[1]-xs[0]-96.80687)<.001
        mid=sum(xs)/2
        stock=capsule(xs[1]-xs[0],20,2).translate((mid,y,z-1))
        stock-=capsule(22,10,8).translate((mid,y,z-1))
        for x in [*xs,mid-26,mid+26]:
            stock-=M.cylinder(8,5.6,5.6,48,True).translate((x,y,z-1))
        v,f=describe(stock)
        # Follow the inclined flange at the short pair with a vertical shear.
        # Keep bores parallel with the vertical axes in both comparisons.
        if j: v[:,2]-=(v[:,1]-y)*14/39
        v-=datum
        piece=solid(v,f)
        volume=(piece^solid(*parts[foot][:2])).volume()
        assert abs(volume)<.1,volume
        obj=build({'trial':(v,f)})[0]
        contacts=[]
        trace=[]
        for n,(vertices,faces,meta) in parts.items():
            if n==foot or (vertices.min(0)>v.max(0)).any() or (vertices.max(0)<v.min(0)).any():continue
            other=build({n:(vertices,faces)})[0]
            hits=fcl.CollisionResult()
            if fcl.collide(obj,other,fcl.CollisionRequest(num_max_contacts=5000,enable_contact=True),hits):
                contacts.append(n)
                assert len(hits.contacts)<5000
                for h in hits.contacts:
                    trace.extend(crossing_segments(v[f[h.b1]],vertices[faces[h.b2]]))
        assert bool(trace)==bool(contacts)
        line=[(p+datum).round(5).tolist() for p in trace]
        reach=round(z-2-raw[0][:,2].min(),4)
        assert not set(ids).intersection(contacts)
        print(j,contacts,'shank below plate',reach,'seat residual',volume)
        cases.append(dict(label=('Long pair','Short pair')[j],head=ids,
            center=[mid,y,z],contacts=sorted(contacts),projection=reach,trace=line,
            mesh=[(v+datum).round(6).tolist(),f.tolist()]))
    (root/'saddle-brace.json').write_text(json.dumps(cases,separators=(',',':'))+'\n',newline='\n')

if __name__=='__main__':run()
