"""BR front and hatch drives, park positions and washer circuit, in vehicle mm."""
import numpy as np
from math import sin,cos,pi,radians,atan2,acos,hypot
from passages import M,load,merge,bore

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
            sub('arm base',rail([arm(0),arm(.12),arm(.23)],13))
            sub('hinge pin',cyl(arm(.23),U,5,29),'Steel')
            sub('arm beam',rail([arm(t) for t in np.linspace(.22,1,8)],8))
            sub('spring',rail([arm(t,-9) for t in (.24,.36,.52)],3),'Steel')
            sub('blade adapter',cyl(plane(mid,row,20),U,11,22))
            def strip(z,r):
                return rail([plane(xi,row,z) for xi in np.linspace(mid-L/2,mid+L/2,13)],r)
            sub('rubber edge',strip(2,1.95),'Rubber')
            sub('flexor',strip(5,1.55),'Steel')
            sub('aero cover',strip(11,5.5))
            for j,sign in enumerate((-1,1)):
                sub('end cap '+str(j),cyl(plane(mid+sign*(L/2-4),row,10),X,6,10))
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
