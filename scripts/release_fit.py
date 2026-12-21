"""Trial removal geometry for FU-05046/47, IN-02774 and WI-25519. Crank mm."""
from throttle import *
from water import ring
from preheat_loop import clamp_axes,long,clip as spring_band
def clocked(k,i,c,v,w):
    if k!=long or i!=0:return w
    return (w+np.cross(v,w))/np.sqrt(2)
D=Path('.work/release06')
P='trial.e57.'
I='p08.intake.'
T=C+'throttle.'
bell=C+'intake.bell'
body=T+'body'
motor=T+'actuator'
duct=I+'intake.boot'
res=I+'boot.resonator'
fittings={T+'straight',T+'elbow'}
colors=['BL','BW','YG','Or','LY','W']
def end(x,y,z,a,b,r,n=48):
    p=np.array([x,y,z],float)
    return bore(p+Z*a,p+Z*b,r,n)
def tool(i,r,reach):
    c=lug(i)
    return bore(c+Y*12.62,c+Y*38,r,64)+bore(c+Y*36,c+Y*(38+reach),4.94,48)
def neck(y0,y1,r):
    return bore([0,y0,242],[0,y1,242],r,144)
def tube(v,r):
    return merge([bore(a,b,r,28) for a,b in zip(v,v[1:])]+[M.sphere(r,28).translate(c) for c in v[1:-1]])
def make():
    data={}
    def add(key,label,mat,m,role):
        m=m.simplify(.00008)
        assert len(m.decompose())==1 and m.volume()>0,(key,len(m.decompose()))
        shape=serialize(m)
        solid(*shape)
        data[key]=dict(mesh=shape,label=label,mat=mat,role=role)
    c,v,w=clamp_axes(long)[0]
    add(long+'.clip.0','C1 · revised ear angle','Plated hardware',spring_band(c,v,clocked(long,0,c,v,w)),'clamp')
    source=generate()
    def original(k):return solid(*source[k]['mesh'])
    # Leave the plate, spindle, bore axes, seal, flange and both nipples in place.
    center=lug(3)
    relief=bore(center+Y*14,center+Y*63,7.80,80)
    add(body,'Lower lug relief','Cast aluminium',original(body)-relief,'casting')
    # Keep the estimated motor clear of the lower RH bolt cylinder.
    actuator=original(motor)-box([-34,212,211],[26,32,30])
    actuator+=bore([-55,212,211],[-46.9,212,211],12.8,64)
    actuator-=cross(-53,-40,5.05)
    actuator+=box([-75.4,204,270],[2,6.4,2.5])
    add(motor,'Throttle motor and socket','Connector polymer',actuator,'motor')
    add(bell,'Throttle inlet with land','Milled deck',(neck(231,240.5,39)+neck(239,257,36))-neck(229,258,34),'casting')
    # Preserve both ends. Offset the bend to clear E57.
    start=np.array([-447.,-37.98,294.])
    stations=[start,[-447,17,294],[-328,127,344],[-271.206,147.324,352.795],[-118,247,307],[-52,287,296],[-22,301,283],[0,304,262],[0,297,242],[0,277,242],[0,240.52,242]]
    skin=tube(stations,38)
    boot=skin
    boot-=neck(239,257.12,36.04)
    for j in range(4):
        o=np.array([-447,-21+j*8,294.])
        boot+=ring(o-1.87*Y,o+1.87*Y,42,37,56)
    # Trim the last rib where the bore starts curving toward the throttle.
    inside=tube([start-Y,*stations[1:-1],[0,239,242]],34)
    from collector import build_collector
    boot=build_collector(add,boot,tube,inside)
    # A side branch couples the acoustic chamber to the main duct.
    def chamber(d):
        return M.cube([26,43,76],True).minkowski_sum(M.sphere(9-d,16)).translate([58,308,242])
    branch=bore([26,298,234],[61,298,234],8.65,48)
    volume=(chamber(0)+bore([25,298,234],[46,298,234],13,48))-chamber(3)-branch
    add(res,'Hollow side resonator','Moulded intake',volume-tube(stations,38.018),'boot')
    boot-=branch
    add(duct,'Air boot · four ribs and vent','Black elastomer',boot,'boot')
    for i,o in enumerate(([-447,-32,294],[0,251,242])):
        v=np.array(o,float)
        collar=ring(v-4.5*Y,v+4.5*Y,40.5,38.06,64)
        clip=I+'boot.clamp.'+str(i)
        # Match the existing rear bend at the throttle cuff.
        collar-=skin
        add(clip,'Meter band' if not i else 'Throttle band','Bright steel',collar,'boot')
        w=v+42*Z
        worm=bore(w-12*X,w+12*X,4,40)+bore(w+10*X,w+16*X,4.65,6)
        worm-=box(w+16*X,[2,9,1])
        add(I+'worm.drive.'+str(i),'Band adjuster '+str(i+1),'Plated hardware',worm-bore(v-7*Y,v+7*Y,40.515,64)-skin,'boot')
    # Six wire-side receptacles, contact sleeves, seal rings and short leads.
    tray=box([-68,204,270.23],[9.56,28.5,9.82])+box([-68,204,281],[16.8,34,11.9])
    tray+=box([-68,204,275.7],[15.2,30,1.1])
    tray+=box([-68,204,285],[17.7,34.8,1.6])
    # Approximate flexure center. A round guide constrains the inspection rotation.
    tray+=box([-78,198.15,280.4],[5.,1.6,2.4])+box([-78,209.85,280.4],[5.,1.6,2.4])
    tray+=bore([-79.4,198,280.4],[-79.4,210,280.4],.64,40)
    tab=box([-79.4,204,277.0],[2.05,9.4,19.9])-box([-79.4,204,271.9],[4.,6.9,5.4])
    tab+=box([-77.9,204,267.78],[5.,9.4,1.24])
    for z in [283,285,287]:tab+=box([-80.76,204,z],[.9,10,1.])
    tab-=bore([-79.4,198,280.4],[-79.4,210,280.4],.70,40)
    add(P+'tab','Spring latch · travel estimated','Connector polymer',tab,'plug')
    for i,col in enumerate(colors):
        # Harness mating face, latch above (toward -X), viewed from below.
        y=214-4*i
        def post(a,b,r):return end(-68,y,0,a,b,r,36)
        tray-=box([-68,y,270],[2.8,3.08,11.6])+post(273,288,1.18)
        recept=box([-68,y,270.4],[2.65,2.94,10])-box([-68,y,268],[.92,1.74,6.8])
        recept-=post(273,276,1.09)
        s=str(i+1)
        add(P+'contact.'+s,'E57 terminal '+s,'E8 brass',recept,'brass')
        add(P+'seal.'+s,'E57 rear seal '+s,'E8 silicone',post(286.95,290.5,1.8)-post(286,291,1.09),'plug')
        add(P+'wire.'+s,'Pin '+s+' · '+col,'Wire '+col,post(273.1,308,1.04)-post(272,309,.47),'wire')
        add(P+'copper.'+s,'Conductor '+s,'Winding copper',post(273.1,308,.45),'copper')
    add(P+'plug','E57 · six-way harness connector','Connector polymer',tray,'plug')
    return data
if __name__=='__main__':
    D.mkdir(exist_ok=True,parents=True)
    data=make()
    (D/'release.json').write_text(json.dumps(data,separators=(',',':')))
    print('parts',len(data))
