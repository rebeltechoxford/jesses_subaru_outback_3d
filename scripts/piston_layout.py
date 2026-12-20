"""EZ36D piston prototype. Local mm from pin center, +X crown and -Y front.
2010 H6 ME-03958, ME-02066/7, ME-03609, ME-00175 and ME-00591.
Clocking follows the drawings. Cast profiles and unlisted dimensions estimated.
"""
from pathlib import Path
from math import radians, cos, sin, pi
import json
import numpy as np
from PIL import Image
from manifold3d import Manifold as M, CrossSection
from passages import serialize, merge, bore

folder=Path('.work/rings06')
folder.mkdir(exist_ok=True,parents=True)
out={}
def save(name,s):
    s=s.simplify(.0003)
    assert s.status().name=='NoError' and s.volume()>0 and len(s.decompose())==1,name
    out[name]=serialize(s)
    print(name,s.num_tri(),round(s.volume(),4))

def xdisk(a,b,r):
    return bore([a,0,0],[b,0,0],r,160)
def ydisk(a,b,r):
    return bore([0,a,0],[0,b,0],r,128)
def box(lo,hi):
    return M.cube(np.subtract(hi,lo)).translate(lo)

# Islands meet on shared planes. No zones of double aluminum between the
# belt and crown, skirts or bosses. Clip grooves are recessed in the bosses.
body=xdisk(14,28.9,45.95)-xdisk(13,24,39)
for a,b in [(16.6,19.4),(22.3,23.7),(26.8,28.2)]:
    body-=xdisk(a,b,47)-xdisk(a-1,b+1,42.2)
for side in [-1,1]:
    for d in [-24,-12,0,12,24]:
        ray=np.array([0,sin(radians(d)),side*cos(radians(d))])
        body-=bore([18,0,0]+ray*37,[18,0,0]+ray*44,1.05,16)
save('piston',body)
height=json.loads(Path('crank-reference.json').read_text())['values']['compressionHeightMM']['value']
assert height==31
crown=xdisk(28.9,30.4,45.95)+M.cylinder(.6,45.95,45.3,160).rotate((0,90,0)).translate((30.4,0,0))
# Four crescent pockets clipped to the outer part of the crown.
# Approximate cut depths only. Keep material above the top ring groove.
for y in [-20,20]:
    for side in [-1,1]:
        tool=bore([29.86,y,side*24],[36,y,side*24],15.45,72)
        tool=tool.rotate((side*y*.25,0,0))
        tool=tool ^ (xdisk(29,37,42)-xdisk(28,38,32.2))
        crown-=tool
for z in [-7.2,7.2]:
    crown-=bore([30.32,-29,z],[32,-29,z],1.27,36)
save('piston.crown',crown)

for side,name in [(-1,"front"),(1,"rear")]:
    boss=ydisk(9.2,32,16)+box((0,9.2,-15.5),(24,32,15.5))
    boss-=ydisk(9,33,11.003/cos(pi/128))
    boss-=ydisk(30.08,31.18,11.84)
    if side<0:boss=boss.mirror((0,1,0))
    save('piston.boss.'+name,boss)
for side,name in [(-1,"lower"),(1,"upper")]:
    # Flared shoulders and bottom cutbacks in the coated skirt.
    skirt=xdisk(-19.5,14,45.95)-xdisk(-20,15,43.2)
    shoulder=[(14,24.5),(-13.7,23.5),(-15,10),(-19.5,7)]
    xy=shoulder+[(x,-y) for x,y in reversed(shoulder)]
    limit=CrossSection([xy]).extrude(48)
    if side<0:limit=limit.mirror((0,0,1))
    save("piston.skirt."+name,skirt^limit)

def finish(key,base,rough,metal,seed):
    rng=np.random.default_rng(seed)
    n=512
    def noise(h,w):
        return np.array(Image.fromarray(rng.standard_normal((h,w)).astype('float32')).resize((n,n),Image.Resampling.BICUBIC))
    cut=noise(n,1)*.62+noise(n,8)*.38+noise(n,n)*.32
    variation=noise(8,9)*.6+noise(52,39)*.4
    if key=="graphite":cut=noise(n,n)*.55+noise(8,n)*.3
    if key=="alloy":cut=cut*.6+noise(n,n)*.32
    def write(label,arr):
        Image.fromarray(np.clip(np.rint(arr),0,255).astype("uint8")).save(folder/(key+label+".png"))
    write("Color",np.array(base)+(cut*7+variation*5)[:,:,None])
    write("ORM",np.stack((np.full_like(cut,255),rough+cut*13+variation*7,metal+variation*2),2))
    dy,dx=np.gradient(cut*.075)
    normal=np.stack((-dx,dy,np.ones_like(cut)),axis=2)
    write("Normal",127.5+127.5*normal/np.linalg.norm(normal,axis=2,keepdims=True))
finish("alloy",[194,196,195],101,219,3609)
finish("graphite",[43,45,44],155,34,651)
finish("spring",[116,118,119],85,237,2067)
finish("rail",[182,178,169],73,237,2066)
(folder/"piston.json").write_text(json.dumps(out,separators=(',',':')))
