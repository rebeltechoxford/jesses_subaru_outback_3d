"""FU-04653 and FU-02133 packaging study. Crank coordinates in millimeters."""
import egr as e
from egr import np,Path,M,solid,serialize,box,merge,bore,lead,loom,val,X,Y,Z,rounded,json
from water import sweep
D=Path('.work/pipe06')
hot='p08.emissions.egr.pipe'
cold='p08.emissions.egr.inlet'
head='ez.LH.cylinder.head'
plenum='ez.centre.intake.plenum'
P='trial.egr.'
base=np.array([133.,199.,174.])
angle=np.deg2rad(-10.)
u,v=np.cos(angle),np.sin(angle)
turn=np.array([[-u,0,v],[0,-1.,0],[v,0,u]])
upper=base+Y*40
lower=np.array([284.,185.,76.5])
pad=base+Y*17+Z*19
def rev(p):return base+turn@(p-[141.,218.,191.])
def direction(c):
    if np.array_equal(c,upper):return X*np.cos(np.deg2rad(45))-Z*np.sin(np.deg2rad(45))
    if np.array_equal(c,pad):return X*np.cos(np.deg2rad(30))-Y*np.sin(np.deg2rad(30))
    return X
def axes():
    for name,c,v,w,pitch in [('valve',upper,Y,X,15.5),('head',lower,Y,X,15.5),('mount',pad,-Z,X,14.5)]:
        for side in [-1,1]:
            yield name+('.i' if side<0 else '.o'),c+direction(c)*side*pitch,v
def cylinder(p,d,a,b,r,n=48):return bore(p+a*d,p+b*d,r,n)
def flange(c,d,a,b,r=10.5,w=14,ear=6):
    mid=cylinder(c,d,a,b,r)
    return merge([mid]+[cylinder(c+direction(c)*s*w,d,a,b,ear) for s in [-1,1]]).hull()
def bends(points,radii):
    # Arc tangents are shared with each straight, including the bellows sleeve.
    route=np.array(points,float)
    v=np.diff(route,axis=0)
    length=np.linalg.norm(v,axis=1)
    v/=length[:,None]
    out=[route[0]]
    remain=length.copy()
    for i,(q,r) in enumerate(zip(route[1:-1],radii)):
        t,u=v[i:i+2]
        a=np.arccos(np.dot(t,u))
        s=r*np.tan(a/2)
        remain[i:i+2]-=s
        n=(u-t*np.dot(t,u))/np.sin(a)
        start=q-s*t
        out.extend([start+r*(np.sin(b)*t+(1-np.cos(b))*n) for b in np.linspace(0,a,18)])
    assert min(remain)>.15,remain
    return np.array([*out,route[-1]])
def route():
    # Rear-facing ports with tangent bends. Bellows concentrate toward the head.
    x,y,z=upper
    i,j,k=lower
    path=bends([upper+Y*6.3,[x,265,z],[155,246,199],[185,244,199],[230,271,161],[230,271,105],[255,279,k],[i,277,k],lower+Y*6.3],[10.8,15,21,17,18,14,12])
    return path,-Z,np.array([230,271,150])
def outlet():
    return bends([pad+Z*6.3,pad+Z*25,[121.5,156,209],[100,155,195],[68,166,183],[57,132,178]],[14,18,19,14])
def model(a):
    stock=lambda k:solid(*a[k][:2])
    data=e.make(stock(loom))
    del data[lead]
    for row in data.values():
        v,f=row['mesh']
        row['mesh']=[(base+(np.array(v)-[141,218,191])@turn).tolist(),f]
    def add(k,label,mat,m,role):
        m=m.simplify(.00005)
        assert len(m.decompose())==1 and m.volume()>0,(k,len(m.decompose()))
        shape=serialize(m)
        solid(*shape)
        data[k]=dict(mesh=shape,label=label,mat=mat,role=role)
    wrap=rounded([rev(e.local([0,3,75.05])),rev(e.local([0,3,81])),[149,187,261],[176,206,263],[196,254,254],[206,327,239],[211,357,221],[231,375,184]])
    branch=e.tube(wrap,3.15)-stock(loom)
    add(lead,'E18 branch · forward actuator','Black elastomer',max(branch.decompose(),key=lambda m:m.volume()),'bundle')
    # Open, simplified port. Contact geometry is separate from gas-side validation.
    block=cylinder(base,Y,0,4,19.6)+cylinder(base,Y,3,39,14.8)
    block+=flange(upper,Y,-13,0,13,15.5,6.4)
    block+=flange(pad,Z,-33,0,14,14.5,7)
    block-=cylinder(upper,Y,-30,2,6.5)+cylinder(pad,Z,-20,2,6.5)
    block-=cylinder(pad,Z,-37,-30,8.1)
    hosts={'valve':block,'head':stock(head)-cylinder(lower,Y,-15,3,6.5)}
    metal='Plated hardware'
    for name,c in [('valve',upper),('head',lower),('mount',pad)]:
        mount=name=='mount'
        d=Z if mount else Y
        seal=flange(c,d,.05,.55,11 if mount else 10,14.5 if mount else 15.5,6.5 if mount else 5.6)
        plate=flange(c,d,.60,6.25,12 if mount else 10.5,14.5 if mount else 15.5,7 if mount else 5.9)
        for key,p,v in axes():
            if not key.startswith(name):continue
            drill=cylinder(p,d,-41,20,4.36 if mount else 3.29)
            seal-=drill
            plate-=drill
            if mount:
                hosts['valve']-=drill
                end=33.05
                hosts["valve"]-=cylinder(p,v,33,42,7.42)
                bolt=cylinder(p,v,-5.85,end,3.91)+cylinder(p,v,end,end+1.5,6.8)+cylinder(p,v,end+1.4,end+7,7.24,6)
            else:
                hosts[name]-=cylinder(p,d,-10.4,1,3.06)
                end=6.32
                bolt=cylinder(p,d,-9.68,end,2.91)+cylinder(p,d,end,end+1.15,5.83)+cylinder(p,d,end+1.1,end+5,5.67,6)
            add(P+'bolt.'+key,key+' · flange bolt',metal,bolt,'bolt')
        port=cylinder(c,d,-1,12,6.54)
        add(P+'seal.'+name,name+' · '+('14719AA040' if mount else '14719AA033'),'Composite gasket',seal-port,'gasket')
        add(P+'pad.'+name,name+' · pipe flange','Pressed steel',plate-port,'flange')
    add(val,'EGR metering body · open passage','Pressed steel',hosts['valve'],'valve')
    add(head,'LH head · trial rear port','Cast aluminium',hosts['head'],'host')
    path,u,start=route()
    add(hot,'14726AA170 · return tube','Heat steel',sweep(path,Y,-Y,8,6.4,normal=X,n=56),'tube')
    # Seven formed crowns over the continuous sleeve. Fold thickness is estimated.
    for i in range(7):
        c=start+u*(i*4.8)
        rib=merge([cylinder(c,u,-2.26,2.26,8.84),cylinder(c,u,-.86,.86,10.42)]).hull()-cylinder(c,u,-3,3,8.04)
        add(P+'fold.'+str(i),'Bellows crown '+str(i+1),'Bright steel',rib,'fold')
    for name,c,d in [('head',lower,Y),('valve',upper,Y),('mount',pad,Z)]:
        lip=cylinder(c,d,6.29,7.88,9.19)-cylinder(c,d,6,8.5,8.12)
        add(P+'lip.'+name,name+' · weld collar','Weld steel',lip,'weld')
    # Keep the existing manifold envelope. A local port ends in the undetailed plenum.
    neck=np.array(outlet(),float)
    final=neck[-1]-neck[-2];final/=np.linalg.norm(final)
    add(cold,'Manifold transfer · provisional','Heat steel',sweep(neck,Z,final,8,6.4,normal=X,n=48)-stock(plenum),'return')
    add(plenum,'Manifold · trial EGR mouth','Cast aluminium',stock(plenum)-bore(neck[-2],neck[-1]+final*4,6.5,56),'host')
    return data
if __name__=='__main__':
    from check_water import a
    D.mkdir(exist_ok=True,parents=True)
    data=model(a)
    (D/'pipe.json').write_text(json.dumps(data,separators=(',',':')))
    (D/'frame.json').write_text(json.dumps(dict(turn=turn.tolist(),base=base.tolist())))
    print(len(data),'parts')
