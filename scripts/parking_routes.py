"""Estimated PB-00212 installation in the linked vehicle frame, millimetres."""
from abs_routes import *

out = Path('.work/epb')
out.mkdir(exist_ok=True)
radius = 5.25

def path(side,M,metrics=None):
    s = 1 if side=='LH' else -1
    def p(x,y,z):return V(s*x,y,z)
    base = [V(-242+s*143,2060,364),V(-242+s*172,2060,364)]
    # PB-00171. Follow the leading lip and then the outside edges.
    if s>0:
        base.extend([p(14,2027,362),p(207,2027,362),p(367,2027,362),p(448,2053,358)])
    else:
        base.extend([p(448,2072,362)])
    points=np.array([*base,p(485,2120,352),p(488,2180,345),p(481,2250,337),p(477,2310,332),p(500,2370,334),p(540,2410,338),p(592,2450,366)])
    u=np.r_[0,np.cumsum(norm(np.diff(points,axis=0),axis=1))]
    # Preserve the exit axes of the existing left and right support fittings.
    # Use their vectors for both spline and free span, independent of sampling.
    v=unit(p(.71590613,.57065980,.40227579) if s==1 else p(.71880965,.56849532,.40015717))
    fitted=CubicSpline(u,points,bc_type=((1,p(1,0,0)),(1,v)))
    fixed=fitted(np.linspace(0,u[-1],181))
    a=fixed[-1]
    b=at(M['hub'],p(736,2667,379))
    # Control the entry directions at the last support and cable gland.
    w=M['hub'][:3,:3]@p(1,0,0)
    t=np.linspace(0,1,57)[:,None]
    def bezier(h):
        return (1-t)**3*a+3*(1-t)**2*t*(a+v*99)+3*t*t*(1-t)*(b-w*h)+t**3*b
    def error(h):return norm(np.diff(bezier(h),axis=0),axis=1).sum()-291
    line=bezier(brentq(error,35,350))
    if metrics is not None:
        def min_radius(curve,s):
            d,dd=curve(s,1),curve(s,2)
            r=norm(d,axis=1)**3/np.maximum(1e-12,norm(np.cross(d,dd),axis=1))
            j=r.argmin()
            return [round(float(r[j]),3),np.round(curve(s[j]),4).tolist()]
        metrics['casing']=min_radius(fitted,np.unique(np.r_[u,np.linspace(0,u[-1],4097)]))
        # Interpolation reproduces the cubic Bezier in its original parameter.
        metrics['free']=min_radius(CubicSpline(t.ravel(),line),np.linspace(0,1,4097))
        metrics['combined']=min(metrics.values(),key=lambda r:r[0])
    return fixed,line
def exhaust():
    # EX-02587, oriented left/right in the vehicle's body frame.
    runs={'Centre pipe' : (27,[[0,1215,334],[0,1610,334],[0,1780,334],[0,1850,334],[0,1955,313],[2,2020,299],[10,2230,283],[18,2350,274],[2,2460,249],[0,2520,241],[2,2585,241],[32,2660,251],[91,2730,277],[99,2795,280],[57,2865,279],[0,2920,275],[0,2968,270]])}
    for s,label in [(1,'Left'),(-1,'Right')]:
        runs[label+' branch']=(25,[[s*10,2950,271],[s*103,2980,263],[s*250,3010,258],[s*366,3035,257],[s*430,3095,257],[s*451,3150,259],[s*465,3190,281],[s*470,3233,333]])
        runs[label+' outlet']=(26,[[s*538,3448,364],[s*547,3481,374],[s*579,3502,373],[s*588,3524,371]])
    result={}
    for key,(r,ps) in runs.items():
        p=np.array(ps,float)
        u=np.r_[0,np.cumsum(norm(np.diff(p,axis=0),axis=1))]
        a=CubicSpline(u,p,bc_type='natural')(np.linspace(0,u[-1],int(u[-1]/8)+1))
        result[key]=(r,a)
    return result

def neutral():
    result=dict(pipes=exhaust())
    for side in ['LH','RH']:
        fixed,flex=path(side,{'hub':I})
        result[side]=dict(fixed=fixed,flex=flex)
    (out/'neutral.json').write_text(json.dumps(result,default=encode,separators=(',',':')))
if __name__=='__main__':neutral()
