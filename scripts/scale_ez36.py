"""Reproduce the Phase 06 scale checks without distributing source images.
Numbers are approximate image landmarks. Run with Python and NumPy.
"""
from math import hypot
import numpy as np

# Subaru 104-H6 page 73, photo 219 in crop (338,145,574,692), 2.42 px per PDF point.
# Centers of metal journal bands, front to rear. Ratios cancel common scale.
mains = np.array([91,160,229,298,366,435,507])
pins = np.array([124,196,266,332,402,468])
# #4 is obscured by the rod. Report the unobscured within-bank spans as well.
print('normalized stagger', 98.4*np.diff(pins)/np.mean(pins[2:]-pins[:-2]))
print('pitch from RH pins (pixels)', np.diff(pins[::2]))
print('opposed offsets (mm)', 98.4*(pins[1::2]-pins[::2])/np.mean(np.diff(pins[::2])))
print('main pitch (mm)', 98.4*np.diff(mains)/np.mean(np.diff(pins[::2])))
# ME-03430, PDF p209, crop (178,211,398,322), 3 px per PDF point.
print('deck RH pitch and half pitch', (514-145)/2*92/176, (514-145)/4*92/176)
# ME-00586 p218, crop (380,391,514,503), 7 px per PDF point.
# 166 deck, 457 H3, 615 inboard line. Width between 178 and 501.
print('liner depth from H3 and bore', (615-166)*80/(457-166), (615-166)*92/(501-178))

# 12100AA480 Subarak photo 3936, 800x800. Near-face rim picks (u,v,rx,ry).
# Assume coplanar circles under perspective. For homogeneous conics A,B,
# normalize the middle generalized eigenvalue to 1. Remaining eigenvalues sum
# to 1+(rB²-d²)/rA², and their product is rB²/rA². Their ratio cancels scale.
# Big bore proxy uses nominal 52 mm journal plus two 1.5 mm shells.
def conic(x,y,u,v,angle):
    t=np.deg2rad(angle)
    c,s=np.cos(t),np.sin(t)
    H=np.array([[c,s,-x*c-y*s],[-s,c,x*s-y*c],[0,0,1]])
    return H.T @ np.diag([u**-2,v**-2,-1]) @ H

def estimate(A,B):
    values=np.linalg.eigvals(np.linalg.solve(conic(*A),conic(*B)))
    assert np.max(abs(values.imag)) < 1e-7
    roots=values.real[values.real<0]
    assert len(roots)==2
    a,b=27.5,11
    return np.sqrt(a*a+b*b-a*b*roots.sum()/np.sqrt(roots.prod()))

a=(231,378,92,86,18)
b=(647,489,41,36,0)
est=[estimate((a[0],a[1],a[2]+q,a[3]+q,t),(b[0],b[1],b[2]+p,b[3]+p,0))
     for q in [-3,0,3] for p in [-2,0,2] for t in [-25,0,25]]
print('rod proxy and sensitivity (mm)',estimate(a,b),min(est),max(est))
# Also cross-check the second oblique view (3935). High foreshortening makes this noisy.
print('second view',estimate((351,451,118,64,-6),(586,228,41,18,0)))
