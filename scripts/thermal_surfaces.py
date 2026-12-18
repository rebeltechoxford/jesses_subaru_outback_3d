"""Procedural automotive thermal surfaces. Each periodic tile spans 152.4 mm."""
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
from pathlib import Path

folder=Path('.work/thermal')
folder.mkdir(exist_ok=True,parents=True)
N=1024
v,u=np.mgrid[:N,:N].astype(float)/N
rng=np.random.default_rng(201002)
def noise(w,h=None):
    h=h or w
    return map_coordinates(rng.normal(size=(h,w)),[v*h,u*w],mode='grid-wrap',order=3)
def save(name,h,c,r,m):
    # Derivatives in millimetres. The image row direction is opposite to UV V.
    def slope(i):
        return (np.roll(h,-1,i)-np.roll(h,1,i))*N/304.8
    normal=np.stack([-slope(1),slope(0),np.ones_like(h)],axis=2)
    normal=normal/np.linalg.norm(normal,axis=2)[:,:,None]
    for key,t in [('Color',c),('Normal',127.5*(normal+1)),('ORM',np.stack([np.full_like(h,255),r*255,m*255],axis=2))]:
        img=np.clip(t,0,255).round().astype('uint8')
        Image.fromarray(img).save(folder/(name+key+'.png'),compress_level=9)

def weave():
    # Three-over-three diagonal twill and four exposed tape courses.
    s=noise(7)
    a=u*96+.057*noise(12,25)+.064*s
    b=v*96+.072*noise(21,13)+.044*s
    i,j=np.floor(a),np.floor(b)
    up=(i-j)%6<3
    across=np.where(up,a,b)
    long=np.where(up,b-i+2,a-j)
    # Warp over rows i-2..i, weft over columns j+3..j+5.
    crown=np.sin(np.pi*(across%1))**.42
    arch=np.sin(np.pi*(long%3)/3)**.6
    strand=np.where(up,noise(410,18),noise(19,395))
    fibre=np.sin(2*np.pi*(across*3+strand*.12))+.7*strand
    grain=noise(950)
    band=(4*v+.012*noise(9,4)+.004*noise(67,4)+.002*grain)%1
    edge=np.exp(-((band-.028)/.027)**2)
    shadow=np.exp(-((1-band)/.057)**2)
    relief=arch*crown
    height=.195*relief+.023*fibre+.008*grain+.24*edge-.23*shadow+.048*s
    value=63+74*relief+8*fibre+6*grain+8*noise(4)+7*s+11*up+19*edge-41*shadow
    color=value[:,:,None]*np.array([1.08,.915,.695])+np.array([2,3,7])
    save('Basalt',height,color,.79-.18*relief+.023*strand,.025+0*grain)

def foil():
    grain=noise(895)
    brush=noise(30,680)
    form=noise(6)
    x=u*20+.023*noise(9)
    y=v*20+.024*noise(8)
    def dist(dx,dy):
        return np.hypot((x+dx)%1-.5,(y+dy)%1-.5)
    rad=np.minimum(dist(0,0),dist(.5,.5))
    dome=np.maximum(0,1-(rad/.317)**2)**1.6
    crease=np.exp(-((rad-.307)/.033)**2)
    scratch=np.maximum(0,brush-1.5)
    height=.61*dome-.038*crease+.008*grain+.008*brush+.038*noise(80)+.07*form
    patina=np.clip(.37+.22*form+.14*noise(21)+.04*grain,0,1)
    shade=202+12*dome-12*crease+3*brush+4*grain+8*scratch-15*patina
    color=shade[:,:,None]+patina[:,:,None]*[9.,1.,-15.]
    save('Alloy',height,color,.325+.16*patina+.034*brush-.06*dome,.93-.08*patina)

weave()
foil()
