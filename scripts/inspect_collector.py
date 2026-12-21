"""Radial checks on exported hardware, and comparative A1 reach in crank mm."""
from collector import sleeve,stay,bolts,tabs,blow
from preheat_loop import clamp_axes,jaws,short,unit
from release_fit import X,Y,Z,duct,load,solid,np

parts=load('dist/assets',['release06'])
def mesh(k):
    return solid(*parts[k][:2])

def radii(k,p,axis,limit,count):
    obj=mesh(k)
    first=unit(np.cross(axis,Y))
    second=np.cross(axis,first)
    hits=[]
    c=np.array(p)
    for angle in (np.arange(96)+.271)*np.pi/48:
        u=first*np.cos(angle)+second*np.sin(angle)
        d=sorted(np.linalg.norm(np.array(hit.position)-c) for hit in obj.ray_cast(c,c+u*limit))
        assert len(d)==count,(k,p,d)
        hits.append(d)
    return np.array(hits)

for x in [45.5,53.5,59,63.5]:
    c=[x,268,242]
    fitting=radii(duct,c,X,8.5,2)
    rubber=radii(blow,c,X,8.5,2)
    gap=rubber[:,0]-fitting[:,1]
    print('Spigot',x,'gap',gap.min().round(4),'wall',np.diff(fitting).min().round(4),np.diff(rubber).min().round(4))
    assert .15<gap.min() and gap.max()<.55
    assert np.diff(fitting).min()>1.17 and np.diff(rubber).min()>2.45
for i,x in enumerate([-125,125]):
    stack=[(240,tabs[i]),(249,stay)]
    if i==0:stack.append((257,sleeve))
    for z,k in stack:
        p=[x,174,z]
        shank=radii(bolts[i]+'.hex',p,Z,4,1)
        wall=radii(k,p,Z,4,1)
        gap=wall-shank
        print(k,gap.min().round(4),gap.max().round(4))
        assert gap.min()>.09 and gap.max()<.46
# Compare the A1 approach against the hose throughout the retraction.
tool=jaws(*clamp_axes(short)[0],85)
v,f,_=parts[blow]
blocked=[]
for i in range(25):
    w=v.copy()
    w[:,0]+=i*np.clip((170-v[:,0])/126,0,1)
    blocked.append(round(abs((solid(w,f)^tool).volume()),5))
print('Hose against A1',blocked)
assert min(blocked[:12])>1 and max(blocked[12:])<.001
