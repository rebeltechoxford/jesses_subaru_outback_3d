"""FU-04915, FU-05047 and 16112AA320 comparison. Engine-local mm."""
from water import X,Y,Z,C,M,Path,np,json,bore,ring,pipe,merge,serialize,solid,load
from itertools import combinations
root=Path('.work/preheat06')
pivot=np.array([0.,207.,242.])
def box(mid,dims):return M.cube(dims,True).translate(mid)
def cross(x0,x1,r):return bore(pivot+x0*X,pivot+x1*X,r,72)
def air(y0,y1,r):return bore([0,y0,242],[0,y1,242],r,144)
def lug(i):
    return np.array([[38,180,280],[-38,180,280],[-38,180,204],[38,180,204]][i],float)
# Under-bore casting. Forward directions are hypotheses for a fit study only.
line=[[61,227,192],[21,227,192],[14,227,192],[10,229,192],[10,231,192],[6,244,186],[-2,255,183]]
def generate():
    out={}
    def add(key,name,mat,m,role):
        s=m.simplify(.0001)
        assert len(s.decompose())==1 and s.volume()>0,(key,len(s.decompose()))
        data=serialize(s)
        solid(*data)
        out[C+key]=dict(mesh=data,label=name,mat=mat,role=role)
    alloy='Cast aluminium'
    steel='Bright steel'
    zinc='Plated hardware'
    plastic='Connector polymer'
    # The plate passes through a slot in the shaft. Two screws pass through both.
    shaft=cross(-52,47,4.75)-box(pivot,[68,2.06,12])
    plate=air(206,208,33.68)
    for i,x in enumerate([-16,16]):
        v=pivot+x*X
        hole=bore(v-Y*9,v+Y*9,1.66,32)
        plate-=hole
        shaft-=hole
        screw=bore(v-4.4*Y,v+4.8*Y,1.51,32)+bore(v+4.75*Y,v+6.8*Y,2.92,36)
        for size in ([4,1.8,.82],[.82,1.8,4]):screw-=box(v+6.65*Y,size)
        add('throttle.screw.'+str(i),'Plate screw '+str(i+1),zinc,screw,'moving')
    add('butterfly','Throttle plate',zinc,plate,'moving')
    add('butterfly.shaft','Slotted spindle',steel,shaft,'moving')
    # Stepped flange and annular seal seat.
    flange=box([0,171,242],[106,18,95])-air(160,182,34)-air(178,182,37.5)
    add('throttle.seal','Throttle seal','Black elastomer',ring([0,178,242],[0,180,242],37.45,34.13,144),'seal')
    shell=air(180,231,43)+cross(-49,49,10)
    for i in range(4):
        v=lug(i)
        pad=bore(v,v+Y*11,8.6,48)
        shell+=merge([pad, pad.translate((pivot-v)*[.33,0,.33])]).hull()
        hole=bore(v-Y*14,v+Y*13,3.32,40)
        shell-=hole
        flange-=hole
        add('throttle.'+str(i)+'.seat','Flange washer '+str(i+1),'Pressed steel',ring(v+Y*11,v+Y*12.5,7.4,3.23,48),'mount')
        bolt=bore(v-Y*13,v+Y*13,3.07,36)+bore(v+Y*12.5,v+Y*18.1,5.76,6)
        add('throttle.'+str(i)+'.hex','Mounting bolt '+str(i+1),zinc,bolt,'mount')
    add('throttle.flange','Manifold flange','Milled deck',flange,'flange')
    # Rounded actuator end cover, gear boss, motor barrel and connector.
    cover=merge([bore([-75,y,z],[-60,y,z],5,32) for y in (189,224) for z in (201,260)]).hull()
    cover+=cross(-78,-49,19)
    cover+=bore([-61,212,211],[-30,212,211],13,64)
    cover-=cross(-53,-40,5.05)
    plug=box([-68,204,267],[13,32,16])-box([-68,204,270],[9.8,28.8,14])
    add('throttle.actuator','Motor and six-way housing',plastic,cover+plug,'motor')
    for i in range(6):
        add('throttle.pin.'+str(i),'Actuator pin '+str(i+1),steel,box([-68,194+4*i,268],[.75,1.5,6]),'motor')
    # Straight and angled steel nipples with raised retention beads.
    wet=pipe(2.65,*line)
    shell+=pipe(8.6,[41,227,192],*line[1:4],[10,230,192])
    shell+=box([12,218,199],[26,19,10])
    first=bore([34,227,192],line[0],4.4,48)+bore([55,227,192],[58,227,192],5.03,48)
    u=np.subtract(line[-2],line[-1]);u=u/np.linalg.norm(u)
    last=pipe(4.4,*line[3:])+bore(line[-1]+u*3,line[-1]+u*6,5.03,48)
    shell=shell-air(170,250,34)-cross(-51,51,4.89)-cover-first-last-wet
    add('throttle.body','Throttle casting',alloy,shell,'casting')
    add('intake.bell','Intake neck','Milled deck',air(231,240.5,39)-air(230,242,34),'casting')
    add('throttle.straight','Straight coolant fitting',steel,first-wet,'port')
    add('throttle.elbow','Angled coolant fitting',steel,last-wet,'port')
    return out
def overlaps(parts):
    pairs={}
    for (k,s),(j,t) in combinations(parts.items(),2):
        v=abs((s^t).volume())
        if v>.001:pairs[k+' / '+j]=round(v,6)
    return pairs
if __name__=='__main__':
    d=generate()
    print(len(d))
    pairs=overlaps({k:solid(*r['mesh']) for k,r in d.items()})
    print(pairs)
    (root/'throttle.json').write_text(json.dumps(d,separators=(',',':')))
