"""Installed H6 rack and LH steering column. Estimated profiles in vehicle mm."""
from pathlib import Path
import json
import numpy as np
from passages import M, bore, pipe, merge, serialize

X,Y,Z=np.eye(3)
parts={}
section='Rack'
def put(key,body,mat='Alloy',side='centre'):
    k='p06.'+section.lower()+'.'+key.lower().replace(' ','.')
    body=body.simplify(.0005)
    assert body.volume()>.001 and body.status().name=='NoError' and k not in parts,k
    parts[k]=dict(occurrence=k,part=key,finish=mat,channel=side,section=section,
                  drawing='PS-01063' if section=='Rack' else 'PS-01102',mesh=serialize(body))
def drum(c,n,r,w,ri=0,s=36):
    n=n/np.linalg.norm(n)
    m=bore(c-n*w/2,c+n*w/2,r,s)
    return m-bore(c-n*(w/2+1),c+n*(w/2+1),ri,s) if ri else m
def box(c,size,r):
    return M.cube(np.array(size)-2*r,True).minkowski_sum(M.sphere(r,12)).translate(c)
def station(x):
    return np.array([x,168,377.])
def line(c,n,start,end,r,ri=0):
    return drum(c+(start+end)/2*n,n,r,end-start,ri)
def shell(a,b,r,h):
    return line(station(0),X,a,b,r,h)
# The Phase 03 collar and moving shaft remain in place.
put('Assist cylinder',shell(-328,165,20.96,16),'Steel')
put('Hydraulic piston',shell(-30,-6,15,8.25),'Zinc')
put('Piston band',shell(-27,-9,15.97,15),'Rubber')
for side,x in [('RH',-320),('LH',157)]:
    put(side+' rod guide',shell(x-8,x+8,15.99,8.25),'Lead',side)
    put(side+' guide seal',shell(x-5,x+5,8.25,8.16),'Rubber',side)
for side,s in [('RH',-1),('LH',1)]:
    put(side+' boot land',drum(station(350*s),X,20,34,11),'Alloy',side)
    put(side+' clamp',drum(station(362*s),X,21.6,6,20),'Zinc',side)
    put(side+' retaining ring',drum(station(370.5*s),X,16,7,11.05),'Steel',side)
put('End bushing RH',shell(-333,-328,22,8.25),'Rubber','RH')
# Steering valve axis tilts rearward towards the dash.
q=np.array([242.,194.,380.])
n=np.array([0,.29,.957]);n/=np.linalg.norm(n)
gear=shell(165,333,23,11)+line(q,n,-13,34,22)
for j,y in enumerate([120,216]):
    s=np.array([242,y,366.])
    gear+=drum(s+4.4*Z,Z,18,8)+bore(s+[0,0,1],station(242),8)
    gear-=drum(s,Z,6,35)+drum(s+Z*12,Z,8.2,7)+drum(s-6*Z,Z,19.4,10)+drum(s-4*Z,Z,11.4,8.4)
    put('Steering anchor '+str(j+1),drum(s-Z*7.55,Z,5.9,32.9)+drum(s+Z*11.5,Z,8,6,0,6),'Zinc')
gear-=shell(164,334,11,0)+line(q,n,-14,38,16.5)
put('Pinion case',gear)
put('Pinion input shaft',line(q,n,-12,118,8),'Collar')
put('Pinion',line(q,n,-8,15,15.3,8),'Steel')
valve=line(q,n,34,99,23,16)
for i,z in enumerate([436,459]):
    c=np.array([259.,177.,z])
    boss=drum(c+22*Y,Y,10,24,4)
    valve+=boss
    put(['Feed union','Return union'][i],drum(c+5*Y,Y,9,10,4,6),'Zinc')
put('Rotary valve body',valve-line(q,n,33,100,16))
put('Control spool',line(q,n,16,98,13,8),'Collar')
for i in range(4):
    put('Valve seal '+str(i+1),line(q,n,39+i*16,43+i*16,16,13),'Rubber')
put('Dust cover',line(q,n,99,105,21,8),'Rubber')
for i,(x,y,z) in enumerate([(-206,203,368),(102,188,357)]):
    put('Cylinder union '+str(i+1),drum(station(x)+24*Y,Y,7,10,2,6),'Zinc')
    put('Assist pipe '+str(i+1),pipe(3.1,(x,197,377),(x,y+12,z),(193,y+12,z-8),(206,222-i*15,z+13),(208,228-i*21,411+22*i),(224,212-i*2,419+22*i)),'Steel')
section='Column'
a=q+n*124
b=np.array([363.,599.,608.])
hub=np.array([410.,1182.,966.])
axis=hub-b; length=np.linalg.norm(axis);axis/=length
lower=b-a; length2=np.linalg.norm(lower);lower/=length2
for i,c in enumerate([a,b]):
    put('Universal cross '+str(i+1),drum(c,X,7,38)+drum(c,Y,7,38),'Collar')
    put('Joint yoke '+str(i+1),drum(c,X,17,34,13),'Steel')
put('Intermediate shaft',line(a,lower,10,length2-10,10),'Steel')
put('Slip sleeve',line(a,lower,68,222,14,10),'Zinc')
put('Steering shaft',line(hub,axis,11-length,-24,11),'Collar')
put('Column jacket',line(hub,axis,18-length,-112,19,11.1),'Steel')
put('Telescopic sleeve',line(hub,axis,-295,-112,23,19),'Zinc')
put('Switch shroud',line(hub,axis,-112,-64,44,11.1),'Blow')
put('Spiral cable',line(hub,axis,-64,-48,53,11),'Socket')
put('Wheel mounting boss',line(hub,axis,-48,-18,32,11.05),'Alloy')
put('Steering wheel nut',line(hub,axis,-24,-16,10),'Zinc')
# Factory outside diameter 375. Revolve padded rim in the tilted wheel plane.
up=np.cross(X,axis)
from manifold3d import CrossSection
m=CrossSection.circle(16.5,28).translate((171,0)).revolve(128)
rim=m.transform(np.column_stack((X,up,-axis,hub)))
put('Steering wheel rim',rim,'Leather')
pad=drum(hub,axis,74,58)+drum(hub+32*axis,axis,62,8)-line(hub,axis,-34,-15,32.08)
put('Airbag cover',pad,'Blow')
put('Hub badge',drum(hub+37*axis,axis,20,2),'Collar')
for side,s in [('LH',1),('RH',-1)]:
    control=drum(hub+X*s*98+axis*18-up*6,axis,18,8)
    put(side+' spoke',bore(hub+s*X*65,hub+s*X*165-up*20,20)-pad-rim-control,'Socket',side)
    put(side+' wheel controls',control,'Blow',side)
    for j in range(3):
        put(side+' switch '+str(j),drum(hub+X*s*98+axis*23+up*(j*10-16),axis,4,2),'Socket',side)
    put(side+' stalk',pipe(7,hub-axis*93+X*s*42,hub-axis*62+X*s*128,hub-axis*57+X*s*166),'Blow',side)
    put(side+' paddle',bore(hub-axis*49+X*s*49,hub-axis*48+X*s*122+up*32,10),'Socket',side)
put('Lower spoke',bore(hub-up*70,hub-up*163,18)-pad-rim,'Socket')
# Complete the two visible stud seats through the existing 16 mm knuckle bores.
from linked_sweep import load, outer
section='Tie rods'
for side,s in [('LH',1),('RH',-1)]:
    c=outer*[s,1,1]
    put(side+' tie stud',line(c,Z,-41,-38,5.39)+line(c,Z,-38,-15,7.85),'Zinc',side)
# Preserve the dashboard envelope. Wall thickness and column relief are estimates.
section='Cabin'
v,_,_=load('dist/assets',['structure'])['ref.dash']
centre=(v.min(0)+v.max(0))/2
skin=M.hull_points(v)-M.hull_points(centre+(v-centre)*[.997,.994,.985])
put('Dashboard',skin-line(hub,axis,-length,50,49),'Blow')
parts['p06.cabin.dashboard']['drawing']='Estimated column opening'
folder=Path('.work/steering06')
folder.mkdir(exist_ok=True,parents=True)
(folder/'rack.json').write_text(json.dumps(parts))
print(len(parts),'rack and column objects')
