"""Estimated PB-00212 installation in the linked vehicle frame, millimetres."""
from abs_routes import *

out = Path('.work/epb')
out.mkdir(exist_ok=True)
radius = 5.25

def path(side,M):
    s = 1 if side=='LH' else -1
    def p(x,y,z):return V(s*x,y,z)
    base = [V(-242+s*143,2060,364),V(-242+s*172,2060,364)]
    # PB-00171. Follow the leading lip and then the outside edges.
    if s>0:
        base.extend([p(14,2027,362),p(207,2027,362),p(367,2027,362),p(448,2053,358)])
    else:
        base.extend([p(444,2067,362)])
    points=np.array([*base,p(485,2120,352),p(488,2180,345),p(481,2250,337),p(477,2310,332),p(500,2370,334),p(540,2410,338),p(592,2450,366)])
    u=np.r_[0,np.cumsum(norm(np.diff(points,axis=0),axis=1))]
    # Preserve the exit axes of the existing left and right support fittings.
    # Use their vectors for both spline and free span, independent of sampling.
    v=unit(p(.71590613,.57065980,.40227579) if s==1 else p(.71880965,.56849532,.40015717))
    fixed=CubicSpline(u,points,bc_type=((1,p(1,0,0)),(1,v)))(np.linspace(0,u[-1],181))
    a=fixed[-1]
    b=at(M['hub'],p(736,2667,379))
    # Control the entry directions at the last support and cable gland.
    w=M['hub'][:3,:3]@p(1,0,0)
    t=np.linspace(0,1,57)[:,None]
    def bezier(h):
        return (1-t)**3*a+3*(1-t)**2*t*(a+v*99)+3*t*t*(1-t)*(b-w*h)+t**3*b
    def error(h):return norm(np.diff(bezier(h),axis=0),axis=1).sum()-291
    line=bezier(brentq(error,35,350))
    return fixed,line
def neutral():
    result={}
    for side in ['LH','RH']:
        fixed,flex=path(side,{'hub':I})
        result[side]=dict(fixed=fixed,flex=flex)
    (out/'neutral.json').write_text(json.dumps(result,default=encode,separators=(',',':')))
if __name__=='__main__':neutral()
