"""EZ36D water pump envelope from CO-02659, CO-02377 and 09-83-21R.
Estimated crank-local mm. The return pipe and discharge path are separate work.
"""
from water import C,T,WALL,M,X,Y,Z,solid,merge,serialize,bore,pipe,Path,np,json,load
from manifold3d import CrossSection as CS
from math import pi

ROOT=Path('.work/pump06')
P=C+'water.pump.'
S=T+'seat'
L=WALL+'.chain.land'
ax=np.array([99.,-162.88730772])
# CO-02377 mounting order, front view. Origin at the driven spindle.
sites=np.array([[28,-14],[-31,9],[4,31],[-19,-23],[-30,29],[29,23]])+ax

def tube(r,y,e,pos=ax,n=64):
    x,z=pos
    return bore([x,y,z],[x,e,z],r,n)

def slab(section,y,e):
    return section.extrude(e-y).rotate([90,0,0]).translate([0,e,0])

def circle(r,c=ax):
    return CS.circle(r,64).translate(c)

def chamber():
    return (circle(18.8)+circle(6.8,ax+[-16,16])).hull()

def cuts(allowance=0):
    # Reuse the same cutters in both castings. The bolt bottoms remain blind.
    return slab(chamber().offset(-allowance),-182,-165)+merge([tube(2.55-allowance,-182,-173.5,s,32) for s in sites])

def build(original):
    cup=chamber()
    # Register a cast shoulder on the inside face and leave metal behind
    # the impeller. Feed from the thermostat recess into the impeller eye.
    x,z=ax
    route=[[x,-169,z],[x,-145,z],[x,-145,-156],[127,-145,-156]]
    wet=pipe(8.4,*route)
    back=slab(cup.offset(2.8),-176,-162)
    neck=pipe(11.8,*route[:-1],[121,-145,-156])
    seat=original(S)
    extra=(back+neck).trim_by_plane([-1,0,0],-120)
    wall=(original(WALL)+extra)-cuts()-wet
    out={S:seat-wet,WALL:wall}
    # Rear face has a shaped groove, six ears and a short front bearing tower.
    # The service bulletin's wet face has a second scallop, and the
    # orange seal loops around the two fasteners on the thermostat side.
    pocket=cup+(circle(5.1,ax+[16,-10])+circle(14)).hull()
    outer=pocket.offset(3.6)
    track=pocket.offset(1.6)
    for s in (sites[0],sites[5]):
        outer+=(circle(5.05,s)+circle(5.6,ax+.4*(s-ax))).hull()
        track+=circle(3.5,s)
    groove=outer-track
    outline=pocket.offset(5.6)
    for s in sites:
        foot=s+(ax-s)*.58
        outline+=(circle(6.3,s)+circle(8.0,foot)).hull()
    plate=slab(outline,-188,-181)+tube(13.8,-193,-187)
    gasket=slab(groove,-182.5,-181)
    relief=slab(pocket-circle(11.1),-183.5,-180)
    plate=plate-gasket-tube(9.75,-194,-180)-relief
    for i,s in enumerate(sites,1):
        plate-=tube(2.95,-189,-180,s,32)
        out[P+'bolt.'+str(i)]=tube(2.4,-188.5,-173.5,s,32)+tube(5.6,-189,-188,s,32)+tube(5.1,-193,-188.8,s,6)
    out[P+'body']=plate
    out[P+'gasket']=gasket
    out[P+'bearing']=tube(9.75,-190.46,-185)-tube(5.52,-191,-184)
    out[P+'seal']=tube(9.75,-185,-181)-tube(5.52,-186,-180)
    # Driven wheel axis and rate come from the existing LH chain layout.
    # Eight swept vanes, disk, boss and shouldered spindle rotate together.
    wheel=tube(5.5,-190.48,-167.25)+tube(14.8,-179.4,-177.9)+tube(6.6,-178,-173)
    blade=CS([np.array([[5.7,-1],[10,-.25],[15.6,2.7],[15.25,4.1],[9.7,1.15],[5.7,.6]])])
    for i in range(8):
        wheel+=slab(blade.rotate(i*45).translate(ax),-178.35,-168.55)
    # Root reliefs and pilot recess visible in the wet-face photo.
    for i in range(8):
        theta=(i*45+27)*pi/180
        wheel-=tube(1.35,-180,-177,ax+10.8*np.array([np.cos(theta),np.sin(theta)]),24)
    out[P+'impeller']=wheel-tube(1.95,-172,-166)
    return out

if __name__=='__main__':
    ROOT.mkdir(parents=True,exist_ok=True)
    raw=json.loads(Path('.work/water06/water.json').read_text())
    data={}
    for k,m in build(lambda k:solid(*raw[k])).items():
        m=m.simplify(.00012)
        pieces=[q for q in m.decompose() if abs(q.volume())>.00005]
        assert len(pieces)==1 and pieces[0].volume()>0,(k,[q.volume() for q in pieces])
        data[k]=serialize(pieces[0])
        print(k,len(data[k][1]))
        solid(*data[k])
    (ROOT/'water.json').write_text(json.dumps(data,separators=(',',':')))
