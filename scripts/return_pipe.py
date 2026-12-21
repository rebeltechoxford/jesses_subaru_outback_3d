"""Estimated CO-02659 return line, crank-local mm. Retain the heater hose datum."""
from water import C,T,WALL,X,Y,Z,M,ring,sweep,bore,pipe,solid,merge,load,np,Path,json,bezier,serialize
H=C+'heater.return'
B=C+'heater.bead'
P=C+'heater.pipe.'
S=T+'seat'
D=Path('.work/return06')
U=np.array([.51,1.,0.])
U/=np.linalg.norm(U)
A=np.array([145.,-124.,-165.])
E=np.array([167.,-42.,-156.])
END=np.array([147.,264.,128.])
# A is inside the thermostat recess, E is the end of the hose.
def curves():
    start=A+18*U
    tubeStart=E-15*Y
    bend=bezier(start+15*U,start+36*U,tubeStart-15*Y,tubeStart,28)
    jumper=[start]+bend+[E]
    # Smooth transition between the exhaust and starter before the upper bend.
    p=[tubeStart,E+144*Y]
    b=np.array([232.,207.,-73.])
    p+=bezier(p[-1],p[-1]+65*Y,b-68*Z,b,79)[1:]
    p+=[np.array([232.,207.,44.])]
    u=np.array([182.,213.,128.])
    p+=bezier(p[-1],p[-1]+24*Z,u+29*X,u,39)[1:]
    p+=[u-12*X]
    p+=bezier(p[-1],p[-1]-13*X,END-42*Y,END-28*Y,31)[1:]+[END]
    return jumper,p

def build(initial):
    d={}
    jumper,points=curves()
    # Through-drill in the stationary casting, outside the valve envelope.
    b=A+32*U
    boss=bore(A+7*U,b,7.8,48)+bore(A+26*U,A+29*U,8.4,48)
    seat=initial(S)
    d[S]=(seat+boss)-bore(A-9*U,b+U,6.4,48)
    tube=sweep(points,Y,Y,7.8,6.5,normal=X,n=48)
    # No return branch into the hot water outlet. Meet the LH matrix hose instead.
    tube+=ring(END-16*Y,END-12*Y,7.895,7.3,64)
    d[H]=tube
    d[B]=ring(END-32*Y,END-28*Y,9.1,7.4)-tube
    d[P+'jumper']=sweep(jumper,U,Y,10.6,7.78,normal=Z,n=48)-d[S]-tube
    for i,(v,u) in enumerate([(A+23*U,U),(E-8*Y,Y)]):
        clip=ring(v-3.6*u,v+3.6*u,11.75,10.602)
        # Raised ears for spring-band pliers.
        for j in (-1,1):
            o=v+np.cross(u,Z)*j*2.25
            clip+=bore(o+Z*11,o+Z*16,1.35,20)
        d[P+'clamp.'+str(i)]=clip-d[P+'jumper']
    # Separate saddle, mounting eye and threaded pad at each support.
    for i,(contact,axis,bolt,normal,host) in enumerate([
        ([167,94,-156],Y,[150,94,-134],X,WALL),
        ([232,207,36],Z,[215,200,36],Y,'ez.LH.cylinder.head')]):
        c=np.array(contact,dtype=float)
        j=np.array(bolt,dtype=float)
        strap=bore(c-5*axis,c+5*axis,9.55,48)
        eye=bore(j,j+3.4*normal,8.5,48)
        leg=(bore(j,j+3.4*normal,5.8,32)+bore(c-3*axis,c+3*axis,5.7,32)).hull()
        boltHole=bore(j-11*normal,j+5*normal,3.4,40)
        # Keep the pipe interior free and follow the actual cross-section.
        d[P+'tab.'+str(i)]=(strap+eye+leg)-bore(c-8*axis,c+8*axis,7.79,48)-tube-boltHole-bore(j+3.4*normal,j+20*normal,7.5,48)
        pad=bore(j-(42 if i==0 else 15)*normal,j,8.5,48)
        if i==0:
            # Stop at the outer surface of the pan. Discard the back of the cutter.
            pad=max((pad-initial(host)).decompose(),key=lambda m:m.bounding_box()[3])
        d[P+'pad.'+str(i)]=pad-boltHole
        d[P+'mount.'+str(i)]=bore(j-10.5*normal,j+4*normal,3.05,40)+bore(j+3.4*normal,j+4.7*normal,7,40)+bore(j+4.6*normal,j+9.2*normal,6.35,6)
    return d

if __name__=='__main__':
    (D/'new').mkdir(exist_ok=True,parents=True)
    a=load('dist/assets',['ez36'])
    seat=solid(*json.loads(Path('.work/pump06/water.json').read_text())[S])
    data={}
    for k,m in build(lambda k:seat if k==S else solid(*a[k][:2])).items():
        m=m.simplify(.00009)
        assert len(m.decompose())==1 and m.volume()>0,k
        data[k]=serialize(m)
        solid(*data[k])
    (D/'water.json').write_text(json.dumps(data,separators=(',',':')))
