"""Generate deterministic EZ36 exterior PBR textures in millimetres. Visual estimates."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
out=Path('.work/thermal')
out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(3630)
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
    if name=='Alloy':
        oxide=np.clip(noise(7)*.56+grain*.38+broad*.42-1.35,0,1)
        metal=metal-.38*oxide
        r+=.19*oxide
        value+=oxide*23-9*np.clip(-cast-1.8,0,1)
        height+=.013*oxide
    if name=='Plenum':
        value*=.38
        r+=.023*noise(8)
    if name=='Enamel':
        value*=.42
    if name=='Cut':
        lines=noise(.6).mean(axis=0)*130
        r+=lines*.008
        value=.5*value+lines
        height+=lines*.002
    rgb=np.array(base)+value[:,:,None]
    step=size/n
    def slope(i):return (np.roll(height,1,i)-np.roll(height,-1,i))/(2*step)
    normal=np.stack((slope(1),-slope(0),np.ones_like(r)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    orm=np.stack((np.ones_like(r),r,np.full_like(r,metal)),axis=2)
    for suffix,im in [('Color',rgb),('ORM',255*orm),('Normal',127.5*(1+normal))]:
        Image.fromarray(np.clip(im,0,255).round().astype('uint8')).save(out/(name+suffix+'.png'))

finish('Alloy',512,142,[164,162,154],.55,.69,.027)
finish('Plenum',512,108,[44,44,43],.39,.025,.011)
finish('Enamel',512,204,[39,41,44],.32,.16,.006)
finish('Cut',512,155,[195,193,187],.32,.87,.005)
finish('Cam',512,168,[190,186,171],.43,.66,.013)
