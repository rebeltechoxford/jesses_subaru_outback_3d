"""EZ36 EGR stepper and E18 comparison in crank mm. FU-02133/04674, WI-25520."""
from release_fit import *
from collector import rounded
from math import cos,sin,radians
D=Path('.work/egr06')
lead='p11.wiring.e18.valve.lead'
loom='p11.wiring.engine.loom.lh'
act='p08.emissions.egr.actuator'
val='p08.emissions.egr.valve'
blow='p08.emissions.blow.by.hose'
K='trial.e18.'
origin=np.array([141.,246.,191.])
clock=60
def frame(deg):
    a=radians(deg)
    return np.column_stack((sin(a)*X+cos(a)*Z,Y,-cos(a)*X+sin(a)*Z))
R=frame(clock)
hinge=np.array([0,11.85,39.])
codes=['BL','YL','BOr','YR','YL','Y']
def cavity(i):return (4.2*(1-i%3),2.1 if i<3 else -2.1)
def local(p):return origin+R@p
def barrel(a,b,r,n=64):return bore([0,a,0],[0,b,0],r,n)
def post(x,z,a,b,r,n=40):return bore([x,a,z],[x,b,z],r,n)
def plate(a,b,w,r):
    return M.hull_points([(x*r0+cos(j*np.pi/16)*r,y,z*r0+sin(j*np.pi/16)*r)
      for r0 in [w-r] for x in (-1,1) for z in (-1,1) for y in (a,b) for j in range(32)])
def make(loom_mesh):
    data={}
    def add(k,label,mat,m,role,world=False):
        if not world:m=m.transform(np.column_stack((R,origin)))
        m=m.simplify(.00008)
        assert len(m.decompose())==1 and m.volume()>0,(k,len(m.decompose()))
        shape=serialize(m)
        solid(*shape)
        data[k]=dict(mesh=shape,label=label,mat=mat,role=role)
    # Retain the existing valve face. Four separate tie screws cross the stepped heat break.
    foot=barrel(-27.95,-24,21.5)+plate(-26,-20,20.2,4.3)+barrel(-21,-6.15,13.1)
    foot+=plate(-10,-6.15,20.3,4.5)
    for n in range(16):
        foot+=box([0,-14.9,14.6],[2.3,10.7,4.6]).rotate([0,n*22.5,0])
    head=plate(-6.09,-2.3,20.3,4.5)+barrel(-3,11.9,16.5)
    head+=barrel(10.9,13.1,15.9)+barrel(13,18.6,8.6)+barrel(18,19.2,7.75)
    for i,(x,z) in enumerate([(-16,-16),(-16,16),(16,16),(16,-16)]):
        foot+=post(x,z,-20.2,-9.9,3.64)
        hole=post(x,z,-24,-2,2.29)
        foot-=hole
        head-=hole
        bolt=post(x,z,-23.8,-2,2.17)+post(x,z,-2.25,-1.37,4.02)+post(x,z,-1.42,1.16,3.53)
        for size in [[4.4,1.65,.81],[.81,1.65,4.4]]:bolt-=box([x,.92,z],size)
        add(K+'tie.'+str(i),'Tie screw '+str(i+1),'Plated hardware',bolt,'tie')
    add(K+'bridge','Finned EGR bridge','Cast aluminium',foot,'bridge')
    # Rectangular socket with polarizing ribs and a raised catch.
    shroud=box([0,3,23],[19,15.8,23.4])
    for x in (-5.65,5.65):shroud+=box([x,11,24.1],[1.55,1.2,11.2])
    shroud+=box([0,11.4,29],[5,1.4,2.65])
    shroud-=box([0,3,30.8],[15.3,11.9,13.3])
    head+=shroud
    plug=box([0,3,30.2],[15,11.6,11.8])+box([0,3,41.5],[19.5,15.6,13.2])
    plug+=box([0,3,46],[20.8,16.5,1.55])
    for x in [-5.45,5.45]:plug+=box([x,10.95,39],[1.55,3,4])
    latch=box([0,11.85,36.8],[8.85,1.43,21])-box([0,11.85,29],[6.3,2.8,4.2])
    for z in [42,44,46]:latch+=box([0,12.7,z],[9,1.1,1.05])
    latch+=bore([-4.4,11.85,39],[4.4,11.85,39],1.19,40)
    plug-=box([0,10.54,42.4],[9.22,2.95,12.1])
    plug+=bore([-5,11.85,39],[5,11.85,39],.74,40)
    latch-=bore([-5,11.85,39],[5,11.85,39],.79,40)
    add(K+'lock','Spring catch','Connector polymer',latch,'lock')
    for i,code in enumerate(codes):
        x,y=cavity(i);y+=3
        n=str(i+1)
        def block(a,b,w,h):return box([x,y,(a+b)/2],[w,h,b-a])
        def stem(a,b,r):return bore([x,y,a],[x,y,b],r,36)
        head-=block(22,25,1.73,.85)
        plug-=block(24,37.4,3.18,2.96)+stem(36,49,1.2)
        female=block(24.44,37.25,3.,2.77)-block(23,33,1.8,.86)-stem(34.3,38,1.14)
        add(K+'pin.'+n,'Valve blade '+n,'E8 brass',block(22.1,32.1,1.57,.69),'blade')
        add(K+'female.'+n,'Harness terminal '+n,'E8 brass',female,'terminal')
        add(K+'seal.'+n,'Wire seal '+n,'E8 silicone',stem(48.16,51.1,1.77)-stem(47,52,1.13),'seal')
        add(K+'wire.'+n,'Circuit '+n+' · '+code,'Wire '+code,stem(34.38,66.96,1.06)-stem(33,68,.48),'jacket')
        add(K+'copper.'+n,'Conductor '+n,'Winding copper',stem(34.38,66.96,.45),'copper')
    add(act,'EGR stepper and socket','Connector polymer',head,'motor')
    add(K+'plug','Dark gray E18 harness plug','Wire charcoal',plug,'plug')
    # Short termination diagram at the wrap. Beyond this station the bundle is a single envelope.
    link=box([0,3,69.35],[11.1,6.6,4.62])+bore([0,3,70],[0,3,75],4.1,48)
    add(K+'boot','Harness transition','Black elastomer',link,'boot')
    path=rounded([local([0,3,75.05]).tolist(),local([0,3,87]).tolist(),[129,265,273],[162,283,261],[182,314,244],[208,357,224],[231,375,184]])
    branch=(tube(path,3.15)-loom_mesh)
    add(lead,'E18 branch to LH loom','Black elastomer',max(branch.decompose(),key=lambda m:m.volume()),'bundle',True)
    return data
if __name__=='__main__':
    D.mkdir(exist_ok=True,parents=True)
    from check_water import a
    data=make(solid(*a[loom][:2]))
    (D/'egr.json').write_text(json.dumps(data,separators=(',',':')))
    print(len(data),'parts')
