"""Generate periodic 36 mm grey silicone PBR maps for the chain cover seal."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

def generate():
    folder=Path('.work/thermal')
    folder.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(1217)
    def surface(sigma):
        t=gaussian_filter(rng.normal(size=(512,512)),sigma,mode='wrap')
        return t/t.std()
    flow=surface((3,16))
    grain=surface(.86)
    broad=surface(11)
    height=.0019*grain+.004*flow+.006*broad
    slope=lambda i:(np.roll(height,1,i)-np.roll(height,-1,i))*512/72
    n=np.stack([slope(1),-slope(0),np.ones_like(height)],axis=-1)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    albedo=(1.8*broad+1.4*grain+1.6*flow)[:,:,None]+np.array([139,142,143])
    rough=np.clip(.61+.014*grain+.028*flow+.022*broad,.44,.78)
    packed=np.stack([np.ones_like(rough),rough,np.zeros_like(rough)],axis=-1)
    for key,a in [('Color',albedo),('Normal',(n+1)*127.5),('ORM',packed*255)]:
        Image.fromarray(np.clip(a,0,255).round().astype('uint8')).save(folder/('RTV'+key+'.png'))

if __name__=='__main__':generate()
