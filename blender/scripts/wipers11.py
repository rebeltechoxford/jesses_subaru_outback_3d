"""BR front and hatch drives, park positions and washer circuit, in vehicle mm."""
import numpy as np
from math import sin,cos,pi,radians,atan2,acos,hypot
from passages import M,load,merge,bore,solid
from manifold3d import triangulate

def populate(add,line,block,cyl,parts,tap,jacket):
    X,Y,Z=np.eye(3)
    surfaces=load('dist/assets',['structure'])
    def item(label,obj,finish='Socket',move=None):
        add(label,obj,finish)
        record=parts[next(reversed(parts))]
        record['section']=section
        if move:record.update(sweep=move)
        return record
    def route(label,ps,r,finish='Rubber'):
        line(label,ps,r,finish)
        parts[next(reversed(parts))]['section']=section
    def plug(name,center,count,finish='Grey'):
        p=np.array(center)
        cols=(count+1)//2
        item(name+' connector',block(p,(cols*4+6,16,14),1.6)+block(p+7*Z,(6,9,3),.6),finish)
        item(name+' contacts',merge([cyl(p+X*4*(i%cols-(cols-1)*.5)+Y*9+Z*(i//cols*4-2),Y,.85,2,n=8) for i in range(count)]),'Copper')
    # Planar crank-rocker and equal-length slave rocker. Dimensions estimated.
    a=radians(344)
    cx,cy=393+44*cos(a),44*sin(a)
    d=hypot(cx-570,cy)
    t=atan2(cy,cx-570)+acos((d*d+65**2-169**2)/(2*d*65))
    dx,dy=65*cos(t),65*sin(t)
    for rear in (False,True):
        section='Rear wiper' if rear else 'Front wipers'
        origin=np.array([0,3575,1236] if rear else [0,400,1105])
        U=np.array([0,-.77,.638] if rear else [0,.835,.55])
        U/=np.linalg.norm(U)
        N=np.cross(X,U)*(-1 if rear else 1)
        def pt(x,y,h=0):return origin+x*X+y*U+h*N
        # Least squares fit to the actual registered glass, in the sweep plane.
        v=surfaces['ref.hatch.glass' if rear else 'ref.windshield'][0]-origin
        u,w=(v@X/800)**2,v@U/800
        co=np.linalg.lstsq(np.stack([u**i*w**j for i in range(4) for j in range(5)],axis=1),v@N,rcond=None)[0]
        def skin(x,y):return sum(co[5*i+j]*(x/800)**(2*i)*(y/800)**j for i in range(4) for j in range(5))
        def plane(x,y,h):return pt(x,y,skin(x,y)+h)
        def rail(points,r):
            return jacket(np.array(points,float),r,12)
        mx,my=(48,0) if rear else (393,0)
        title='Hatch' if rear else 'Front'
        item(title+' gearcase',cyl(pt(mx,my,-78),N,47,36,8),'Alloy')
        item(title+' park cover',cyl(pt(mx,my,-58),N,45,4,7),'Grey')
        item(title+' reducer hub',cyl(pt(mx,my,-74),N,7.8,47),'Steel')
        motor=pt(mx-82,my+29,-82)
        item(title+' motor can',cyl(motor,X,26,92,23),'Steel')
        item(title+' armature',cyl(motor,X,19,64,4.1),'Copper')
        item(title+' motor shaft',cyl(motor+X*14,X,4,132),'Zinc')
        item(title+' commutator',cyl(motor-X*38,X,13,11,4),'Copper')
        item(title+' end cap',cyl(motor-X*49,X,26,6),'Socket')
        item(title+' mounting ears',merge([bore(pt(mx,my,-80),pt(mx+x,my+y,-80),7,12) for x,y in [(-105,-31),(60,-18),(20,67)]]),'Alloy')
        for j,(x,y) in enumerate([(-105,-31),(60,-18),(20,67)]):
            p=pt(mx+x,my+y,-80)
            item(title+' isolator '+str(j),cyl(p,N,12,15,4.5),'Rubber')
            item(title+' mount bolt '+str(j),cyl(p,N,4,32)+cyl(p+N*11,N,7,6,n=6),'Zinc')
        if not rear:
            item('Front linkage carrier',bore(pt(-112,0,-88),pt(636,0,-88),10,16),'Alloy')
            item('Crank arm',bore(pt(393,0,-123),pt(cx,cy,-123),9,16),'Steel','crank')
            item('Crank spindle',cyl(pt(393,0,-110),N,7,29),'Zinc')
            item('Motor pushrod',bore(pt(cx,cy,-137),pt(570+dx,dy,-137),6,16),'Steel','rod')
            item('Synchronizer link',bore(pt(-44+dx,dy,-164),pt(570+dx,dy,-164),7,16),'Zinc','tie')
            item('Crank ball socket',M.sphere(10,16).translate(pt(cx,cy,-132)),'Pale nylon','crank')
        bp=motor-X*39+U*32
        code='D43' if rear else 'B8'
        plug(code,bp,4 if rear else 5)
        if rear:rearPlug=bp+10*Y
        else:frontPlug=bp+10*Y
        for name,x,L,mid,row in ([('Rear',48,350,-135,52)] if rear else [('Driver',570,650,218,127),('Passenger',-44,475,-419,107)]):
            mode=name.lower()
            def sub(label,shape,finish='Socket',move=mode):
                return item(name+' '+label,shape,finish,move)
            h=skin(x,0)
            sub('pivot sleeve',cyl(pt(x,0,-59),N,15,60,8),'Alloy',None)
            sub('spindle',cyl(pt(x,0,(h-121)/2),N,7.6,h+163),'Zinc')
            sub('weather seal',cyl(pt(x,0,h+4),N,23,10,8),'Rubber',None)
            sub('retaining nut',cyl(pt(x,0,h+30),N,13,9,8,6),'Zinc')
            record=sub('pivot cap',cyl(pt(x,0,h+38),N,18,8),'Socket')
            record.update(glassFit=list(co),pivotMM=x,bladeMM=L)
            if not rear:
                sub('rocker',bore(pt(x,0,-151),pt(x+dx,dy,-151),10,16),'Steel')
                sub('ball pin',cyl(pt(x+dx,dy,-150),N,6,38),'Zinc')
                sub('ball joint',M.sphere(10,16).translate(pt(x+dx,dy,-164)),'Pale nylon')
            def arm(t,offset=0):return plane(x+(mid-x)*t,row*t**1.4,22+6*t+offset)
            # Sweep a closed section through glass coordinates. Each station holds
            # longitudinal offset, transverse centre, base height, width and rise.
            def loft(profile,stations):
                v=[];f=[]
                profile=np.asarray(profile,float)
                n=len(profile)
                for i,(sx,sy,z,w,h) in enumerate(stations):
                    v.extend(plane(mid+sx,row+sy+y*w,z+u*h) for y,u in profile)
                    if i:
                        for j in range(n):
                            a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                            f.extend([(a,b,b+n),(a,b+n,a+n)])
                caps=triangulate([profile])
                f.extend(caps[:,::-1]);f.extend(caps+len(v)-n)
                return solid(v,np.asarray(f)[:,::-1] if rear else f)
            def strip(profile,a,b,y=0,z=0):
                return loft(profile,[(s,y,z,1,1) for s in np.linspace(a,b,int(np.ceil((b-a)/10))+1)])
            flat=[(-.43,0),(.43,0),(.5,.16),(.5,.84),(.43,1),(-.43,1),(-.5,.84),(-.5,.16)]
            def beam(a,b):
                return loft(flat,[(midpoint-mid,row*t**1.4-row,16+9*t,22-12*t,11-7*t)
                    for t in np.linspace(b,a,15) for midpoint in [x+(mid-x)*t]])
            sub('arm base',beam(0,.23))
            sub('hinge pin',cyl(arm(.23),U,4,25),'Steel')
            sub('arm beam',beam(.23,1))
            sub('spring',rail([arm(t,-9) for t in (.24,.36,.52)],2.6),'Steel')
            def blade(label,shape,finish='Socket'):
                sub(label,shape,finish)['blade']=name+' blade'
            half=L/2
            # The contact lip, neck, shoulders and spline slots are one refill.
            refill=[(.32,.05),(.4,1.1),(1.95,3.35),(1.95,3.85),(.46,3.85),
                    (.46,4.8),(3.55,4.8),(3.55,5.6),(1.55,5.6),(1.55,6.55),
                    (3.55,6.55),(3.55,7.65),(2.8,8.15)]
            blade('rubber edge',strip(refill+[(-u,z) for u,z in refill[::-1]],-half,half),'Rubber')
            claw=[(-5,5.7),(-3.7,5.7),(-3.7,6.5),(-4.2,6.5),(-4.2,8.55),
                  (4.2,8.55),(4.2,6.5),(3.7,6.5),(3.7,5.7),(5,5.7),(5,9.7),(-5,9.7)]
            for j,sign in enumerate((-1,1)):
                blade('flexor '+str(j),strip([(-1.15,5.7),(1.15,5.7),(1.15,6.45),(-1.15,6.45)],-half+1,half-1,2.85*sign),'Steel')
                def segment(profile,points):
                    return loft(profile,sorted([(sign*s,0,z,w,h) for s,z,w,h in points]))
                seats=[.28,.88] if rear else [.19,.53,.9]
                for k,t in enumerate(seats):
                    u=sign*t*half
                    blade(f'claw {j} {k}',strip(claw,u-3.6,u+3.6),'Socket' if rear else 'Steel')
                # A low arched equalizer with an exposed pin at the main bridge.
                pivot=half*(.58 if rear else .53)
                blade(f'equalizer {j}',segment(flat,[(half*seats[0]-4,9.65,9.7,2.2),
                   (pivot-9,13,11,4),(pivot+9,13,11,4),(half*seats[-1]+4,9.65,9.7,2.2)]))
                if not rear:
                    blade(f'centre foot {j}',segment(flat,[(pivot-4,9.65,9,3.35),(pivot+4,9.65,9,3.35)]))
                blade(f'bridge {j}',segment(flat,[(12,17,14,5.6),(pivot*.63,18,13,4.5),(pivot+5,16.95,12,3.4)]))
                blade(f'yoke rivet {j}',cyl(plane(mid+sign*pivot,row,16.95),U,1.55,13.6),'Zinc')
                if not rear:
                    # Open underneath, with a swept, asymmetric leading edge.
                    shell=[(-.62,0),(-.53,0),(-.39,.49),(-.19,.83),(.22,.83),(.4,.55),(.44,0),
                           (.52,0),(.48,.64),(.27,.96),(.21,1),(-.22,1),(-.45,.6)]
                    blade(f'inner spoiler {j}',segment(shell,[(24,9,21,16),(pivot*.72,9,19,15),(pivot,9,17,13.5)]))
                    blade(f'outer spoiler {j}',segment(shell,[(pivot+1.5,9,17,13.5),(.8*half,8.9,15,9.5),(half-9,8.9,13,5)]))
                blade(f'end cap {j}',segment(flat,[(half-9,8.2,13,4 if rear else 5.7),(half-3,8.2,12,4),(half,8.2,9,2)]))
            # Clevis cheeks, cross pin and separate top latch.
            for j,sign in enumerate((-1,1)):
                blade(f'adapter cheek {j}',loft(flat,[(s,sign*8,base,3,rise) for s,base,rise in
                    [(-24,15,7),(-13,13,15),(-7,12,19),(7,12,19),(14,13,14),(24,15,7)]]))
            blade('adapter pin',cyl(plane(mid,row,21),U,3.1,20),'Steel')
            blade('blade adapter',loft(flat,[(-15,0,13,13,5),(-9,0,11,13,13.95),(9,0,11,13,13.95),(15,0,13,13,5)])
                  -cyl(plane(mid,row,21),U,3.15,18))
            if not rear:
                blade('lock tab',loft(flat,[(-13,0,27.8,18,2),(-7,0,30.9,18,2.2),(7,0,30.9,18,2.2),(10,0,29.9,17,2.3)]))
                for j in range(3):
                    blade(f'grip rib {j}',cyl(plane(mid-5+3*j,row,33.1),U,.52,11),'Rubber')
    section='Washer system'
    tank=np.array([596,-591,600])
    item('Washer tank 4.5 L nominal',block(tank,(135,128,244),24)-block(tank,(129,122,238),21),'Pale nylon')
    route('Filler neck',[tank+Z*122,[583,-642,744],[488,-651,779],[468,-674,840]],18,'Pale nylon')
    item('Washer flip cap',cyl((468,-674,845),Z,31,10)+block((468,-704,845),(16,19,7),2),'Amber')
    item('Washer cap hinge',cyl((468,-643,840),X,4,24),'Amber')
    for i,code in enumerate(['B146','B147']):
        p=tank+[76,24-47*i,-66]
        item(code+' pump motor',cyl(p,Z,15,54),'Socket')
        item(code+' pump head',cyl(p-Z*32,Z,17,14),'Grey')
        item(code+' inlet seal',cyl(p-Z*32-X*11,X,10,16,5),'Rubber')
        plug(code,p+Z*34,2,'Socket')
        route(code+' lead',[p+Z*34+Y*10,p+Z*56+Y*34,[618,-592,692],[600,-519,808],[570,-345,856],[545,-242,869]],3.1)
        if i:rp=p-Z*32+X*16
        else:fp=p-Z*32+X*16
    item('Washer level float',cyl((570,-591,515),Z,14,13),'Pale nylon')
    item('Washer level probe',cyl((570,-591,500),Z,6,59),'Grey')
    plug('B396',[570,-591,472],2,'Brown')
    route('B396 lead',[(570,-581,472),(570,-560,455),(657,-557,457),(679,-555,708),(600,-519,808),(570,-345,856),(545,-242,869)],2.3)
    route('Front washer hose',[fp,[703,-568,548],[685,-551,725],[581,-294,927],[556,-155,982],[548,118,1000],[524,310,1054],[335,392,1072]],3)
    item('Front washer tee',cyl((335,392,1072),X,5,27),'Pale nylon')
    for s in [-1,1]:
        x=s*349
        route(('LH' if s>0 else 'RH')+' nozzle tube',[(335+s*12,392,1072),(335+s*28,392,1072),(x,408,1088),(x,422,1107)],2.9)
        item(('LH' if s>0 else 'RH')+' cowl fan nozzle',block((x,422,1113),(19,14,14),3))
    route('Rear washer hose',[rp,[705,-597,548],[699,-543,717],[587,-291,937],[561,-156,992],[579,154,1008],[691,492,1058],[608,1150,1479],[615,2860,1488],[485,3070,1480],[0,3130,1498],[0,3160,1547]],3)
    item('Rear twin nozzle',block((0,3160,1553),(25,16,13),3))
    for i in [-1,1]:item('Rear jet '+str(i),cyl((i*6,3168,1553),Y,2.6,4,.85),'Zinc')
    section='Wiper controls'
    plug('B70',[328,776,871],18,'Pale nylon')
    item('Wiper switch body',block((328,748,871),(66,40,50),6))
    item('Combination stalk',rail([[299,748,875],[240,742,894],[153,751,902]],8))
    for label,x,length,r in [('Grip',193,58,15),('Interval ring',239,24,16),('Rear selector',150,27,16)]:
        item(label,cyl((x,749,900),X,r,length))
    for i in range(18):
        th=2*pi*i/18
        item('Interval grip '+str(i),cyl([239,749+16*cos(th),900+16*sin(th)],X,1.2,22),'Vapor')
    route('B8 motor harness',[[407,499,710],[378,396,897],[352,348,968],[288,357,1019],frontPlug],5)
    route('B70 switch harness',[[407,499,710],[372,533,764],[367,679,842],[345,816,867],[328,786,871]],5)
    route('D43 gate harness',[[660,3535,1007],[673,3493,1165],[577,3194,1446],[489,3110,1486],[314,3190,1458],[89,3470,1240],rearPlug],4.5)
