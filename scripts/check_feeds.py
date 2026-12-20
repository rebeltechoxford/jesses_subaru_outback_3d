"""Checks for the installed filter and rotating supply ports in exported engine mm."""
import numpy as np
import trimesh
from passages import solid, bore, pitch

def check_filter(parts):
    def hardware(key):
        return solid(*parts['oil.'+key][:2])
    def center(x):
        return np.array([x,-152,-171])
    can=parts['ez.centre.spin.on.filter'][0]
    gasket=parts['ez.centre.filter.gasket'][0]
    diameter=2*np.linalg.norm(can[:,1:]-center(0)[1:],axis=1).max()
    height=gasket[:,0].max()-can[:,0].min()
    assert np.allclose([diameter,height],[80,75],atol=.001)
    # Recover both radial contours at one end, pair by polar angle,
    # then integrate one developed face along the sheet's midline.
    paper=parts['oil.media'][0]
    rim=np.unique(paper[abs(paper[:,0]+230)<.001,1:],axis=0)-center(0)[1:]
    theta=np.mod(np.arctan2(rim[:,1],rim[:,0])+.01,2*np.pi)
    order=np.argsort(theta)
    assert np.max(np.diff(theta[order].reshape(-1,2),axis=1))<.00001
    mid=rim[order].reshape(-1,2,2).mean(axis=1)
    area=np.linalg.norm(mid-np.roll(mid,1,axis=0),axis=1).sum()*np.ptp(paper[:,0])/100
    assert len(mid)==168 and abs(area-1300)<.1,(len(mid),area)
    # Test the inlets all the way into the cavity ahead of the end cap,
    # and the return from inside the core to the upper pan.
    candidates=[(k,v.min(0),v.max(0)) for k,(v,f,d) in parts.items() if v[:,0].min()<-129]
    cache={}
    def probe(p,q,r):
        tool=bore(p,q,r,48)
        for k,lo,hi in candidates:
            if np.all(lo<q+r) and np.all(hi>p-r):
                if k not in cache:cache[k]=solid(*parts[k][:2])
                assert (tool^cache[k]).volume()<.001,k
    for a in np.arange(8)*np.pi/4+.08:
        offset=22*np.array([0,np.cos(a),np.sin(a)])
        probe(center(-226)+offset,center(-214)+offset,3)
    probe(center(-245),center(-130),6)
    # Seated contact, moving disk, winding pitch and fixed retainer.
    sv,sf=parts['oil.spring'][:2]
    phase=np.arctan2(sv[:,2]+171,sv[:,1]+152)/(2*np.pi)
    t=(phase+np.rint((sv[:,0]+278.56)/3.505-phase))/4
    assert min(t)>-.0001 and max(t)<1.0001
    poppet=hardware('bypass')
    seat=hardware('seat')
    assert abs(poppet.bounding_box()[0]-seat.bounding_box()[3])<.001
    fixed=[hardware(k) for k in ('seat','domeCap','core','retainer')]
    lifts=np.linspace(0,3,31)
    for lift in lifts:
        v=sv.copy()
        v[:,0]+=lift*(1-t)
        spring=solid(v,sf)
        disk=poppet.translate([lift,0,0])
        assert (spring^disk).volume()<.001
        assert all((static^moving).volume()<.001 for static in fixed for moving in (spring,disk))
        assert abs(disk.bounding_box()[0]-seat.bounding_box()[3]-lift)<.001
    return dict(diameterMM=round(float(diameter),3),heightMM=round(float(height),3),
        areaCM2=round(float(area),2),modeledFolds=len(mid)//2,inletsChecked=8,
        returnProbeDiameterMM=12,bypassDifferentialKPa=160,illustrativeTravelMM=3,poses=len(lifts),
        source='LU(H6DO)-2. Envelope measured to gasket. Area is one developed face. Fold count and lift are estimates. No pressure-to-lift curve.')

def check_main_feeds(parts,cores):
    # Each mouth rotates inside a stationary groove. Check a continuous
    # annular clearance gauge plus a radial section at each crank angle.
    degrees=np.arange(721)
    gaps=[]
    angles={}
    for n in (1,3,5,7):
        y=(n-4)*pitch
        v=next(v for v,f,d in cores.values() if d['part']=='main'+str(n))
        rim=v[np.linalg.norm(v[:,[0,2]],axis=1)>31.95]
        a=np.arctan2(rim[:,2],rim[:,0])
        gauge=bore([0,y-1.65,0],[0,y+1.65,0],32.55,192)
        segments=[]
        for side in ('LH','RH'):
            verts,faces=parts[f'ezi.main.{n}.{side}'][:2]
            assert (solid(verts,faces)^gauge).volume()<.001
            segments.extend(trimesh.intersections.mesh_plane(trimesh.Trimesh(verts,faces,process=False),[0,1,0],[0,y,0]))
        lines=np.asarray(segments)[:,:,[0,2]]
        origin=lines[:,0]
        delta=lines[:,1]-origin
        def cross(u,v):
            return u[...,0]*v[...,1]-u[...,1]*v[...,0]
        angles[n]=[]
        for quadrant in range(4):
            arc=rim[(np.floor(np.mod(a,2*np.pi)/(np.pi/2)))==quadrant]
            assert len(arc)>10 and np.allclose([arc[:,1].min()-y,arc[:,1].max()-y],[-1.8,1.8],atol=.001)
            theta=np.arctan2(arc[:,2],arc[:,0])
            start=(theta.max()+theta.min())/2
            angles[n].append(round(float(np.degrees(start)),3))
            ray=start+np.radians(degrees)
            u=np.column_stack([np.cos(ray),np.sin(ray)])[:,None,:]
            with np.errstate(divide='ignore',invalid='ignore'):
                den=cross(u,delta)
                r=cross(origin,delta)/den
                s=cross(origin,u)/den
            radius=np.min(np.where((r>0)&(s>=-1e-6)&(s<=1.000001),r,np.inf),axis=1)
            # A supply opening or shell split may leave the ray unbounded.
            assert np.all(radius>32.55)
            gaps.append(radius-np.linalg.norm(arc[:,[0,2]],axis=1).max())
    return dict(poses=len(degrees),portSamples=int(np.size(gaps)),modeledDirectionsDeg=angles,
        minimumGrooveSpaceMM=round(float(np.min(gaps)),4),gaugeDiameterMM=65.1,gaugeWidthMM=3.3,
        method='0–720° in 1° steps. Radial gap to the shell at groove center, measured from the outermost mouth vertex. A 3.3 mm band of each 3.6 mm opening is screened continuously. Not bearing running clearance or a flow calculation.')
