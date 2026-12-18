"""Generate deterministic wheel brake PBR textures in millimetres. Visual estimates."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
out=Path('.work/thermal')
out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(26700)
def finish(name,n,size,base,rough,metal,relief):
    def noise(s):
        v=gaussian_filter(rng.normal(size=(n,n)),s,mode='wrap')
        return v/v.std()
    grain=noise(.56)
    cast=noise(2.4)
    broad=noise(24)
    value=4*broad+3*cast+5*grain
    r=rough+.024*cast+.035*grain+.018*broad
    height=(grain*.61+cast*.4)*relief
    if name=='Disc':
        y,x=np.mgrid[:n,:n]
        radius=np.hypot(y+.5-n/2,x+.5-n/2)
        turning=np.interp(radius,np.arange(n),rng.normal(size=n))
        value=2*grain+9*turning+3*broad
        r+=.06*turning
        height+=.009*turning
    if name=='Lining':
        inclusions=np.clip((grain-1.75)*2,0,1)
        value+=inclusions*44
        r-=.16*inclusions
        metal=metal+.26*inclusions
    rgb=np.array(base)+value[:,:,None]
    step=size/n
    def slope(i):return (np.roll(height,1,i)-np.roll(height,-1,i))/(2*step)
    normal=np.stack((slope(1),-slope(0),np.ones_like(r)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    orm=np.stack((np.ones_like(r),r,np.full_like(r,metal)),axis=2)
    for suffix,im in [('Color',rgb),('ORM',255*orm),('Normal',127.5*(1+normal))]:
        Image.fromarray(np.clip(im,0,255).round().astype('uint8')).save(out/(name+suffix+'.png'))
finish('Disc',1024,336,[170,166,158],.34,.88,.004)
finish('Lining',512,95,[56,52,48],.78,.07,.019)
finish('Backing',512,208,[58,61,63],.49,.25,.015)
finish('Casting',512,144,[149,146,136],.55,.65,.033)
