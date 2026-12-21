"""FU-04653 and EC-02614. Estimated engine side of the canister purge system."""
from water import C,Path,json,np,M,bore,ring,merge,solid,serialize,bezier,sweep,X,Y,Z,load
from scipy.interpolate import CubicSpline
from numpy.linalg import norm
from itertools import combinations

D=Path('.work/purge06')
P='p08.emissions.purge.'
valve=P+'control.solenoid.valve'
plug=P+'terminal'
A=P+'vapor.hose'
B=P+'manifold.hose'
original={valve,A,B,plug}
plenum=C+'intake.plenum'
metal='Plated hardware'
black='Connector polymer'
rubber='Black elastomer'
def box(c,w):return M.cube(w,True).translate(c)
def tube(x,y,z,u,r,n=48):
    a=np.array([x,y,z])
    return bore(a,a+u,r,n)
def paths():
    return {
    B:([88,197,216],[[88,206,216],[88,221,207],[84,223,191],[68,216,177],[52,199,174],[43,178,178]],[43,169,181],Y,np.array([0.,-3.,1.])/np.sqrt(10)),
    A:([74,197,216],[[74,207,216],[80,220,223],[97,224,233],[115,224,234]],[123,224,234],Y,X),
    P+'pipe':([114,224,234],[[132,224,234],[149,218,234],[172,217,236],[195,222,240]],[205,222,240],X,X)}
def arc(k):
    a,via,b,u,w=paths()[k]
    q=np.array(via,float)
    s=np.r_[0,np.cumsum(norm(np.diff(q,axis=0),axis=1))]
    spline=CubicSpline(s,q,bc_type=((1,u),(1,w)))
    t=np.linspace(0,s[-1],72)
    curvature=norm(spline(t,1),axis=1)**3/np.maximum(norm(np.cross(spline(t,1),spline(t,2)),axis=1),1e-8)
    return [a,*spline(t),b],float(curvature.min())
def wirecore(strand):
    axis=np.gradient(strand,axis=0)
    axis[0]=Y
    axis[-1]=[-.4,.72,-.54]
    normal=X.copy()
    v=[];f=[]
    for i,(mid,u) in enumerate(zip(strand,axis)):
        u=u/norm(u)
        normal-=u*(u@normal)
        normal/=norm(normal)
        for j in range(24):
            t=j*np.pi/12
            v.append(mid+.43*(normal*np.cos(t)+np.cross(u,normal)*np.sin(t)))
            if i:
                a=24*i+j;b=24*i+(j+1)%24
                f.extend([(a-24,b-24,b),(a-24,b,a)])
    q=len(v)-24
    for j in range(1,23):f.extend([(0,j+1,j),(q,q+j,q+j+1)])
    return solid(v,f)
def generate(host):
    out={}
    def add(key,label,mat,m,role):
        m=m.simplify(.0001)
        assert len(m.decompose())==1 and m.volume()>0,(key,len(m.decompose()),m.volume())
        q=serialize(m)
        solid(*q)
        out[key]=dict(mesh=q,label=label,mat=mat,role=role)
    def cx(x0,x1,r):return tube(x0,184,216,(x1-x0)*X,r,64)
    housing=cx(67,92,11.6)+cx(92,115,10.2)+cx(66,68,10.4)+cx(114,116,9.2)
    for x in (68.6,90.2):housing+=cx(x,x+1.1,12.1)
    housing+=cx(94,95.7,10.95)+cx(112,113.8,10.87)
    for x in (74,88):
        housing+=tube(x,192,216,13.8*Y,2.86)+tube(x,194,216,2.7*Y,4.25)
        housing-=tube(x,188,216,19*Y,1.91)
    add(valve,'Purge solenoid · two ports',black,housing,'valve')
    # Split connector and two pins. E4 loom ends are a separate study.
    shroud=box([110,200,216],[15,20,13])-box([110,205,216],[12,13.4,10])
    shroud+=box([110,203,222.75],[5,6,1.1])
    add(plug,'E4 two-way socket',black,shroud-housing,'valve')
    for i in range(2):
        add(P+'blade.'+str(i),'E4 terminal '+str(i+1),'E8 brass',box([107.5+5*i,202.8,216],[1.7,9,.66]),'valve')
    # Carrier with integral boss against manifold side of the rear runner.
    bolt=np.array([99.,159.,236.5])
    hole=bore(bolt-11*Y,bolt+8*Y,3.3,40)
    pad=bore(bolt-23*Y,bolt,8.8,48)-host('ez.LH.intake.runner.2')-hole
    pad=max(pad.decompose(),key=lambda s:s.bounding_box()[4])-host('ez.LH.runner.bead.2.0')
    add(P+'pad','Mounting boss','Cast aluminium',pad,'mount')
    eye=bore(bolt,bolt+3*Y,8,48)
    strap=ring([96,184,216],[102,184,216],11.73,10.23,64)
    foot=merge([box([99,174,221],[6,3,8]),box([99,160.5,232],[6,3,9])]).hull()
    boltspace=bore(bolt+3*Y,bolt+18*Y,8.4,40)
    bracket=(eye+strap+foot)-hole-boltspace-cx(95.8,102.2,10.23)-housing
    add(P+'bracket','Solenoid saddle','Pressed steel',bracket,'mount')
    add(P+'bolt','Saddle bolt',metal,bore(bolt-10*Y,bolt+4*Y,3.08,40)+bore(bolt+3*Y,bolt+4.25*Y,7,48)+bore(bolt+4*Y,bolt+9*Y,6.25,6),'mount')
    # E4, blue two-way plug with a short extension to the existing wire envelope.
    plugbody=box([110,204.9,216],[11.88,12.9,9.88])+box([110,215,216],[15.9,9.3,13.7])
    plugbody+=box([110,215,223.6],[6.4,7,2.2])
    plugbody+=box([110,213,225],[6.4,3.7,1.5])
    sleeveaxis=np.array([-.4,.72,-.54]);sleeveaxis/=norm(sleeveaxis)
    sleeve=np.array([107.7,235.,213.])
    lateral=X-sleeveaxis*sleeveaxis[0];lateral/=norm(lateral)
    for i in range(2):
        x=107.5+5*i
        socket=box([x,205.6,216],[3.3,14.2,2.8])-box([x,203,216],[1.78,9.7,.78])
        socket-=tube(x,211.5,216,2*Y,1.04)
        add(P+'slot.'+str(i),'Receptacle '+str(1+i),metal,socket,'E4')
        plugbody-=box([x,205.6,216],[3.4,14.4,2.9])+tube(x,212,216,8*Y,1.22)
        boot=ring([x,219.65,216],[x,222.85,216],2,1.21,32)
        add(P+'seal.'+str(i),'Rear seal '+str(1+i),'E8 silicone',boot,'E4')
        wire=np.array([[x,211.5,216],[x,223,216],[x,228,216],[108.5+i*3,232,215],sleeve+lateral*(2*i-1)*1.20])
        sp=CubicSpline([0,11.5,16.5,21,25],wire,bc_type=((1,Y),(1,[-.4,.72,-.54])))
        strand=sp(np.linspace(0,25,50))
        strand=np.vstack([strand,strand[-1]+1.5*sleeveaxis])
        # Circular profile with parallel transported axes and a centered copper strand.
        conductor=wirecore(strand)
        insulation=sweep(strand,Y,[-.4,.72,-.54],1.01,.44,n=24)
        add(P+'copper.'+str(i),'Copper '+str(1+i),'Winding copper',conductor,'E4')
        add(P+'lead.'+str(i),'Pin 1 · YL' if not i else 'Pin 2 · RG','Purge YL' if not i else 'Purge RG',insulation,'E4')
    add(P+'plug','E4 · blue two-way plug','Purge blue',plugbody,'E4')
    # Existing E4 branch starts at [105,248,199] with this normal.
    a=np.array([107.7,235.,213.])
    b=np.array([105.,248.,199.])
    u=np.array([14.,21.,-26.]);u/=norm(u)
    strand=[a]+bezier(a+1.5*sleeveaxis,a+6*sleeveaxis,b-6*u,b,36)
    jacket=sweep(strand,[-.4,.72,-.54],u,3,2.29,n=32)
    # Join the simplified, solid downstream lead at a closed transition.
    cap=bore(a+1.51*sleeveaxis,a+2.5*sleeveaxis,2.5,48)
    add(P+'wrap','E4 loom extension',rubber,jacket+cap,'E4')
    for k in paths():
        first,_,last,u,w=paths()[k]
        pts,radius=arc(k)
        print(k,'bend',round(radius,2))
        if k==P+'pipe':
            segment=sweep(pts,u,w,2.87,1.95,normal=Z)
            add(k,'Evaporation pipe · local end',metal,segment,'A')
        else:
            segment=sweep(pts,u,w,4.58,2.92,normal=X)
            add(k,'A · fuel pipe hose' if k==A else 'B · manifold hose',rubber,segment,'A' if k==A else 'B')
    # Estimated support from rear face of the existing cross-stay to the pipe.
    arm=merge([box([128,183,249],[10,2,7]),box([128,219.5,234],[7,3,6])]).hull()
    pipepts=arc(P+'pipe')[0]
    profile=sweep(pipepts,X,X,2.87,1.95,normal=Z)
    clip=ring([124,224,234],[131,224,234],4.75,2.92,48)+arm
    boreline=bore([120,224,234],[135,224,234],2.91,48)
    add(P+'clip','Pipe support · estimated','Pressed steel',clip-boreline-profile,'mount')
    _,_,b,_,w=paths()[B]
    nipple=bore(b-w*8.7,b+w*26,2.86,48)+bore(b+w*.2,b+w*15,5.45,6)+bore(b+w*7,b+w*23,4.75,48)
    nipple=nipple-bore(b-w*9,b+w*27,1.95,48)-host(plenum)
    add(P+'nipple','Manifold nipple',metal,nipple,'B')
    return out

if __name__=='__main__':
    D.mkdir(exist_ok=True,parents=True)
    stock=load('dist/assets',['ez36'])
    d=generate(lambda k:solid(*stock[k][:2]))
    (D/'purge.json').write_text(json.dumps(d,separators=(',',':')))
    print('parts',len(d))
