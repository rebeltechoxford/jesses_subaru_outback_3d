"""EZ36 main bearing details, crank frame mm. All local dimensions estimated.

ME-03958 distinguishes grooved, plain and flanged shells. ME-101 identifies
a locking lip but does not dimension or clock it. See phase06-shells.md.
"""
from math import cos, sin, radians
import numpy as np
from manifold3d import Manifold as M

def box(lo,hi):
    return M.cube(np.subtract(hi,lo)).translate(lo)

def hand(obj,side):
    return obj if side=='LH' else obj.rotate((0,180,0))

def pocket(y,side):
    # A recess open to the parting plane, leaving clearance on the three
    # other sides. The iron insert is separated from the case after this cut.
    return hand(box((-.2,y-5.55,33.4),(2.85,y-2.35,35.35)),side)

def direction(side,angle):
    t=radians(angle)
    return np.array([cos(t),0,sin(t)]) * (1 if side=='LH' else -1)

def make(blank,n,side,pitch,bore,merge):
    y=(n-4)*pitch
    center=np.array([0,y,0])
    # Preserve width and station. The previous 96-sided bore compensated
    # for facet sag only on the inner surface and lost lining thickness.
    # Use concentric polygons and the same 2 mm modeled wall on both.
    segments=384
    ri=32.01/cos(np.pi/segments)
    ro=ri+2.
    def disk(r,start,end,facets=segments):
        return bore(center+[0,start,0],center+[0,end,0],r,facets)
    width=7.96 if n==7 else 7.50
    assert abs(blank.bounding_box()[1]-y+width)<.001
    sleeve=disk(ro,-width,width)
    if n==7:
        sleeve=sleeve+disk(37.7,-width,-6.52,96)+disk(37.7,6.52,width,96)
    stock=sleeve-disk(ri,-9,9)
    blank=stock.trim_by_plane((1 if side=='LH' else -1,0,0),0)
    # The pressed lip remains attached to the back of the shell.
    lip=box((.16,y-5.35,33.5),(2.6,y-2.55,35.12))
    bevel=M.cube((4,4,4)).rotate((0,45,0)).translate((1.8,y-5.9,35.12))
    lip=hand(lip-bevel,side)
    # Relief below the lip, plus central notches at the split edges.
    tools=[hand(box((-.2,y-5.35,30),(2.45,y-2.55,33.10)),side)]
    for sign in (-1,1):
        tools.append(box((-1.75,y-1.53,sign*33-3),(1.75,y+1.53,sign*33+3)))
    if n%2:
        tools.append(bore(center-[0,1.7,0],center+[0,1.7,0],32.68,segments))
    # Fit one port over the existing oblique LH passage. The remaining
    # openings are shell features, not additional feeds through the case.
    for angle in (-66.5,32):
        v=direction(side,angle)
        tools.append(bore(center+30*v,center+36*v,2.4,48))
    result=((blank+lip)-merge(tools)).simplify(.0003)
    assert len(result.decompose())==1 and result.volume()>0
    return result

def finish():
    """Repeatable satin shell finish. Horizontal lines follow the circumference."""
    from PIL import Image
    from pathlib import Path
    folder=Path('.work/shell06')
    folder.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(3958)
    n=512
    def noise(rows,cols):
        src=rng.standard_normal((rows,cols)).astype('float32')
        return np.asarray(Image.fromarray(src).resize((n,n),Image.Resampling.BICUBIC))
    cut=.45*noise(n,1)+.4*noise(n,9)+.15*noise(n,n)
    variation=.5*noise(40,4)+.5*noise(6,8)
    def save(name,arr):
        Image.fromarray(np.clip(np.round(arr),0,255).astype('uint8')).save(folder/(name+'.png'))
    save('Color',np.array([191,189,184])+(cut*7+variation*4)[:,:,None])
    save('ORM',np.stack([np.full_like(cut,255),86+cut*11+variation*8,232+variation*3],axis=2))
    y,x=np.gradient(cut*.068)
    normal=np.stack([-x,y,np.ones_like(x)],axis=2)
    save('Normal',127.5+127.5*normal/np.linalg.norm(normal,axis=2,keepdims=True))

if __name__=='__main__':
    finish()
    from passages import load,solid,serialize,bore,merge,pitch
    import json
    from pathlib import Path
    folder=Path('.work/oil06')
    parts=load(folder,['ez36-internals'])
    path=folder/'layout.json'
    layout=json.loads(path.read_text())
    for n in range(1,8):
        for side in ('LH','RH'):
            key=f'ezi.main.{n}.{side}'
            stock=solid(*parts[key][:2])
            new=make(stock,n,side,pitch,bore,merge)
            layout['changes'][key]=serialize(new)
            print(key,round(new.volume(),4),new.num_tri())
    path.write_text(json.dumps(layout,separators=(',',':')))
