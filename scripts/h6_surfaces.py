"""Deterministic PBR textures for the BR 3.6R exhaust study, no photo pixels."""
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
from pathlib import Path

out=Path('.work/thermal')
out.mkdir(exist_ok=True,parents=True)
N=512
y,x=np.mgrid[:N,:N]/N
rng=np.random.default_rng(59024)
def grain(w,h=None):
    h=h or w
    return map_coordinates(rng.normal(size=(h,w)),[y*h,x*w],mode='grid-wrap',order=3)

def surface(key,base,rough,corrosion):
    fine=grain(500)
    mottling=grain(5)*.62+grain(12)*.35+grain(58)*.16
    hair=grain(350,16)
    scale=grain(104)*.56+fine*.44+grain(36)*.32+mottling*.4
    oxide=np.clip((scale+corrosion-1.98)*2,0,1)
    shade=8*mottling+2.5*hair+3*fine
    rgb=shade[:,:,None]+np.array(base)
    rgb+=mottling[:,:,None]*np.array([5,0,-6])
    rgb=rgb*(1-oxide[:,:,None]*.76)+oxide[:,:,None]*np.array([74,47,31])
    metal=.84-.46*oxide
    r=rough+.028*hair+.045*fine+.044*mottling+.23*oxide
    height=.008*fine+.006*hair+.011*scale-.026*oxide
    if key=='Chamber':
        # Six shallow transverse pressings, relieved seam and paired spot welds.
        v=(y-.5)/.8
        stop=np.clip((.5-np.abs(v))*32,0,1)
        rib=np.exp(-((v*6%1-.5)/.16)**2)
        edge=np.minimum(x%0.5,.5-x%0.5)
        seam=np.exp(-(edge/.013)**2)
        cap=np.clip((edge-.012)*20,0,1)
        dots=np.exp(-((edge-.16)/.012)**2-((v*6%1-.5)/.065)**2)
        height+=stop*(6.7*rib*cap+1.3*seam-.7*dots)
        rgb+=((rib*32-15)*cap-26*dots-44*seam)[:,:,None]*stop[:,:,None]
        r+=.1*seam-.105*rib*stop
    if key=='Converter':
        # Temper colours along rolled shoulders, interrupted by scale.
        edge=np.exp(-((np.abs(y-.5)-.28+.008*mottling)/.09)**2)
        seam=np.exp(-((x-.25)/.006)**2)
        rgb+=(edge*(1-oxide))[:,:,None]*[7.,-9.,-22.]-seam[:,:,None]*22
        r+=.06*edge
        height+=.38*seam
    if key=='Case':
        seam=np.exp(-((x-.25)/.006)**2)
        height+=.52*seam
        rgb-=seam[:,:,None]*27
    # Texel pitch on typical developed sheets, in mm.
    pitch={'Chamber':(.64,1.02),'Case':(.56,.56),'Pipe':(.33,.38),'Press':(.50,.50),
           'Converter':(.67,.41),'HotSheet':(.50,.50)}[key]
    def slope(i):return (np.roll(height,1,i)-np.roll(height,-1,i))/(2*pitch[1-i])
    normal=np.stack((slope(1),-slope(0),np.ones_like(x)),axis=2)
    normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    for k,t in [('Color',rgb),('Normal',127.5*(1+normal)),('ORM',np.stack((np.ones_like(r),r,metal),axis=2)*255)]:
        Image.fromarray(np.clip(t,0,255).round().astype('uint8')).save(out/(key+k+'.png'))
surface('Press',[198,194,184],.415,-.32)
surface('Chamber',[174,155,130],.48,.63)
surface('Pipe',[136,122,110],.56,.68)
surface('Case',[185,181,169],.41,.33)
surface('Converter',[157,137,113],.46,.40)
surface('HotSheet',[172,161,142],.44,.20)
