"""Estimated PB-00212 installation in the linked vehicle frame, millimetres."""
from abs_routes import *

out = Path('.work/epb')
out.mkdir(exist_ok=True)
radius = 5.25

def path(side,M):
    s = 1 if side=='LH' else -1
    def p(x,y,z):return V(s*x,y,z)
    base = [V(-242+s*143,2060,364),V(-242+s*172,2060,364)]
    if s>0:base.extend([p(174,2060,364),p(331,2060,364),p(379,2110,374)])
    else:base.extend([p(452,2060,364),p(454,2140,364)])
    points=np.array([*base,p(313,2180,420),p(300,2270,480),p(300,2355,480),p(304,2395,336),p(440,2400,333),p(540,2410,338),p(592,2450,366)])
    u=np.r_[0,np.cumsum(norm(np.diff(points,axis=0),axis=1))]
    fixed=CubicSpline(u,points,bc_type=((1,p(1,0,0)),(1,unit(p(52,40,28)))))(np.linspace(0,u[-1],181))
    a=fixed[-1]
    b=at(M['hub'],p(736,2667,379))
    # Control the entry directions at the last support and cable gland.
    v=unit(a-fixed[-2])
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
