"""Pinhole check of manual marks in the two 900x600 reference frames.
Vehicle coordinates are mm, X driver left, Y rearward and Z up.
"""
import numpy as np
from scipy.optimize import least_squares
import json
def project(p, pts):
    x,y,z,yaw,tilt,f=p
    r=np.array([np.cos(yaw),np.sin(yaw),0.])
    d=np.array([-np.sin(yaw),np.cos(yaw),0])
    up=np.array([0.,0.,1.])
    h=np.cos(tilt)*up-np.sin(tilt)*d
    fwd=np.cos(tilt)*d+np.sin(tilt)*up
    q=np.array(pts)-[x,y,z]
    return [450,300]+f*(q@np.array([r,-h]).T)/(q@fwd)[:,None]
def fit(pts,guess):
    data=np.array(pts)
    def error(p):
        return ((project(p,data[:,:3])-data[:,3:5])/data[:,5:6]).ravel()
    p=least_squares(error,guess).x
    print('camera',np.round(p,4))
    print('anchor reprojection',np.round(project(p,data[:,:3]),1).tolist())
    return p
# Hub caps sit outboard of the track center. Tire contacts are nominal.
oblique=fit([
 (873,0,351,390,402,2),(873,2740,351,750,380,2),
 (775,0,0,383,474,4),(775,2740,0,741,438,4),
 (-775,0,0,192,443,7),(-775,2740,0,543,420,10),
 (0,-920,804,130,302,7),(0,-935,487,116,369,7),
 (590,1410,1650,593,150,9),(590,2780,1652,713,157,10),
 (973,659,1140,517,237,7)], [6600,-4400,800,.92,0,1560])
straight=fit([
 (0,-920,804,448,253,6),(0,-935,487,449,417,6),
 (-152,-935,487,370,417,5),(152,-935,487,528,417,5),
 (-775,0,0,159,523,12),(775,0,0,740,523,12),
 (-900,-320,550,71,334,10),(900,-320,550,828,334,10),
 (-590,1410,1660,320,10,10),(590,1410,1660,589,10,10),
 (-1075,663,1140,157,121,9),(1075,663,1140,753,121,9)],
 [0,-3100,870,0,-.035,1150])
print(json.dumps([oblique.tolist(),straight.tolist()]))
