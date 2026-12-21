"""Twin head outlets, sender, heater supply and upper hoses. Crank-local mm.
Run from 0aafc1d with the original engine/cooling GLBs copied to .work/hot06/old.
"""
from water import *
h=Path('.work/hot06')
stem={'LH':(210,-154,133),'RH':(-215,-172,146)}
def ports(bank):
 x,y,z=stem[bank]
 rail=[209.83,-110.8,62.07] if bank=='LH' else [-209.83,-159.8,62.07]
 return [rail,[x,y,62],[x,y,105]]
def axis(bank):
 x,y,z=stem[bank]
 return [[x,y,91 if bank=='LH' else 85],[x,y,z]]+([[-248,-193,z]] if x<0 else [[210,-197,z],[219,-241,z]])+[[219 if x>0 else -248,-280,z]]
def rubber(bank):
 x,y,z=axis(bank)[-1]
 t=121 if x>0 else -88
 a=np.array([t,-453,239.6])
 q=np.array([x,-250,z])
 reach,back=(126,111) if x>0 else (111,121)
 return [a]+bezier(a+Y*33,a+Y*reach,q-Y*back,q-Y*45,48)+[q]
def supply():
 return [[99,104,112]]+bezier(np.array([99,104,118]),np.array([99,104,139]),np.array([99,127,142]),np.array([99,147,142]),32)+[[99,332,142]]

def throat(side):
 return pipe(2.65,*ports(side))
def generate(get):
 d={}
 coolant={}
 for side in ('LH','RH'):
    head='ez.'+side+'.cylinder.head'
    shell=get(head)
    d[head]=shell-throat(side)
    path=axis(side)
    x,y,z=path[-1]
    v=np.array([x,y,z])
    # The narrow RH passage fits between the timing seal and intake seat.
    neck=pipe(4.65 if x<0 else 10,*path)
    neck+=pipe(14,*path[1:]) if x>0 else pipe(10,*path[1:])+pipe(14,*path[2:])
    neck+=M.sphere(10 if x>0 else 7,40).translate(path[1])
    neck+=bore(v+Y*4,v+Y*8,15,48)
    neck-=pipe(2.65,*path)
    neck-=bore(v-Y,[x,-244 if x>0 else -202,z],11.25,48)
    if x>0:
        def post(lo,hi,r,n=48):return bore([210,-177,lo],[210,-177,hi],r,n)
        neck=(neck+post(137,151,10.5))-post(131,153,5.55)
        d[C+'coolant.sender']=post(136,145,2.7)+post(142,154,5.5)+post(152,154,9)+post(153,162,9.65,6)+post(161,166,6)
        d[C+'sender.plug']=post(166,185,7.8)+post(171,174,8.7)
        d[C+'sender.gasket']=post(151,152,9.1)-post(150,153,5.6)
    d[C+'head.outlet.'+side]=(neck-pipe(7.6 if x>0 else 6.5,*path[1:]))-shell
    # Replace the joined rear header. Each radiator stub has its own sleeve.
    tag='p07.'+side+'.'
    start=np.array(rubber(side)[0])
    mouth=tag+'in.mouth'
    coolant[mouth]=ring(start-Y*26.5,start+Y*27,14,11,48)
    hose=sweep(rubber(side),Y,Y,17.8,13.98,normal=Z,n=48)
    sleeve=bore(v-.004*Y,v+31*Y,14.002,48)+bore(v+Y*3.998,v+Y*8.002,15.002,48)
    coolant[tag+'upper']=hose-coolant[mouth]-sleeve-d[C+'head.outlet.'+side]
    for label,q in [('engineClamp',v+Y*18),('tankClamp',start+Y*12)]:
        name=tag+label
        clip=ring(q-4*Y,q+4*Y,19.1,17.845)
        coolant[name]=clip
        for j in (-1,1):
            t=q+j*2.6*X
            coolant[name+'.ear'+str(j)]=bore(t+18.2*Z,t+23.6*Z,1.68,24)-clip
 # The prior single rear exit is now the heater supply only.
 c=np.array([99.,104.,100.])
 base=bore(c-10*Z,c+12*Z,12,48)-get('ez.LH.crankcase')
 d[C+'water.gallery']=base-bore(c-11*Z,c+13*Z,5.8,48)
 tube=sweep(supply(),Z,Y,7.85,5.95,n=48)
 tip=np.array([99,332,142])
 tube+=ring(tip-9*Y,tip-5*Y,7.895,7.3,64)
 d[C+'water.outlet']=tube
 d[C+'hose.bead']=ring(tip-34*Y,tip-31*Y,9.1,7.3)-tube
 return d,coolant
if __name__=='__main__':
 a=load(h/'old',['ez36','cooling07'])
 def get(k):
    v,f=a[k][:2]
    return solid(v-([0,-267,590] if k.startswith('p07.') else np.zeros(3)),f)
 d,cooling=generate(get)
 for name,group in [('water',d),('cooling',cooling)]:
    out={}
    for k,m in group.items():
        m=m.simplify(.00009)
        if name=='cooling':m=m.translate([0,-267,590])
        assert len(m.decompose())==1 and m.volume()>0,(k,len(m.decompose()),m.status())
        out[k]=serialize(m)
        solid(*out[k])
    (h/(name+'.json')).write_text(json.dumps(out,separators=(',',':')))
