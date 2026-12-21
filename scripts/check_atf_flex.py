"""Independent length-preserving ATF hose screen. Estimated kinematics only."""
import fcl
from water import sweep
from check_atf import axes,moving,rot,radians,norm,np,route,nearest,installed,P,build,json,Path
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize,least_squares

def at_pose(i,label,theta,unconstrained=False):
    p=route(i)
    p=np.vstack([p[:2],np.linspace(p[0]-[11,0,0],p[2],15)[:-1],p[2:]])
    c,axis=axes[label]
    R=rot(axis,radians(theta))
    target=moving(p[-1],c,R)
    d=np.diff(p,axis=0)
    # Interpolate by distance through the curved portion only. A rigid
    # collar and adjacent straight span follow each of the two end axes.
    arc=np.r_[0,np.cumsum(norm(d,axis=1))]
    s=np.clip(((arc[1:]+arc[:-1])*.5-arc[2])/(arc[-4]-arc[2]),0,1)[:,None]
    base=s*s*(3-2*s)*radians(theta)*axis
    weights=np.hstack([np.sin(s*np.pi),np.sin(s*2*np.pi)])
    def edges(x):
        w=base+weights@x.reshape(2,3)
        return Rotation.from_rotvec(w).apply(d)
    def error(x):return p[0]+edges(x).sum(0)-target
    # Keep the shape close to the unstrained reference. End position alone
    # is underdetermined and also permits an inverted bend.
    def energy(x):
        delta=base+weights@x.reshape(2,3)
        return (np.diff(delta,axis=0)**2 / np.diff((arc[1:,None]+arc[:-1,None])*.5,axis=0)).sum()
    if unconstrained:
        # Reproduce the exploratory end-position-only solve as a sensitivity control.
        fit=least_squares(error,np.zeros(6),gtol=1e-11,xtol=1e-12,ftol=1e-12)
    else:
        fit=minimize(energy,np.zeros(6),method='SLSQP',constraints={'type':'eq','fun':error},
                     options={'ftol':1e-10,'maxiter':120})
    assert fit.success,fit.message
    e=edges(fit.x)
    assert norm(error(fit.x))<1.e-5,(i,label,theta,error(fit.x))
    assert np.max(np.abs(norm(e,axis=1)-norm(d,axis=1)))<1e-8
    t=e/norm(e,axis=1)[:,None]
    radius=(norm(e[:-1],axis=1)+norm(e[1:],axis=1))*.5/np.maximum(1e-8,norm(np.diff(t,axis=0),axis=1))
    return p[0]+np.vstack([np.zeros(3),np.cumsum(e,axis=0)]),radius.min()

def solve(unconstrained=False):
    a=installed()
    nearby={k:(v,f) for k,(v,f,m) in a.items() if (v.max(0)>[95,-95,390]).all() and (v.min(0)<[346,215,682]).all() and not k.startswith(P)}
    gearbox={k:v for k,v in nearby.items() if k.startswith(('p10.Case.','p10.Pump.','p10.Control.','ez.','vt.','tm.','oil.','ezi.'))}
    surroundings=build({k:v for k,v in nearby.items() if k not in gearbox})
    case=build(gearbox)
    results=[]
    for label,(c,axis) in axes.items():
        for angle in np.linspace(-3,3,25):
            R=rot(axis,radians(angle))
            case[0].setTransform(fcl.Transform(R,c-R@c))
            pairs=[]
            radii=[]
            for i in [4,5]:
                pts,r=at_pose(i,label,angle,unconstrained)
                assert r>7.5
                radii.append(round(r,4))
                model=sweep(pts,[-1.,0.,0.],R@[-1.,0.,0.],7.5,4.1,normal=[0.,0.,1.],n=48)
                m=model.to_mesh64()
                pairs.append(build({P+'Transmission.hose.'+str(i-4):(m.vert_properties[:,:3],m.tri_verts)}))
            closest=min([nearest(t,obs) for t in pairs for obs in (case,surroundings)]+[nearest(*pairs)],key=lambda q:q['mm'])
            if not unconstrained:assert closest['mm']>0,(label,angle,closest)
            results.append(dict(axis=label,angle=angle,radiiMM=radii,closest=closest))
    if unconstrained:
        flagged=[r for r in results if r['closest']['mm']<=0]
        print('Alternate hose contacts',len(flagged))
        Path('documentation/phase06-evidence/atf-endpoint-control.json').write_text(
            json.dumps(dict(scope='End position only. Possible alternate bends, no stiffness model.',samples=len(results),
                            flagged=flagged),indent=2)+'\n',newline='\n')
        return
    print(min(results,key=lambda r:r['closest']['mm']))
    doc=dict(scope='Separate fixed segment length reconstruction. Unmeasured bends, no stress or kink prediction. Local hardware and hose pair only, excludes ATF end fittings and bands.',poses=results)
    Path('dist/atf-flex.json').write_text(json.dumps(doc,indent=2)+'\n',newline='\n')

if __name__=='__main__':
    import sys
    solve('--endpoint-control' in sys.argv)
