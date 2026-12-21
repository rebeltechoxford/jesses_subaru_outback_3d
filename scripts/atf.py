"""AT-05474, AT-05505, AT-05510, AT-05638 and A45001370.
Vehicle mm. Estimated ATF pipe centre lines, dry interfaces and end fittings.
"""
import json
from pathlib import Path
import numpy as np
from water import ring,sweep
from passages import bore,solid,serialize,load,M,trimesh
ROOT=Path('.work/atf06')
P='p10.ATF.centre.'
BELL='p10.Case.centre.Converter.bell'
BARREL='p10.Case.centre.Transmission.barrel'
FRAME='structure.ub.LH.longeron'
X,Y,Z=np.eye(3)
def points():
    # Ordered radiator to case. The names on the two fixed pipes retain
    # the previous occurrence IDs. Flow direction is still under review.
    return [
    [(-245,-693,463.5),(-245,-625,463.5),(-179,-620,466),(-113,-655,490),(180,-655,490),(303,-655,485),(365,-602,454),(365,-567,454)],
    [(80,-693,463.5),(80,-606,463.5),(149,-596,463),(240,-600,459),(313,-600,431),(365,-593,431),(365,-567,431)],
    [(365,-567,454),(365,-555,454),(377,-519,427),(377,-155,427),(343,-67,470),(343,-21,502),(343,8,502),(288,8,502)],
    [(365,-567,431),(365,-555,431),(377,-519,404),(377,-155,404),(343,-67,447),(343,-21,479),(343,8,479),(288,8,479)],
    [(288,8,502),(208,8,502),(205,43,567),(178,43,567)],
    [(288,8,479),(201,8,479),(185,131,542),(164,131,542)],
    [(178,43,567),(136,43,567),(136,76,567)],
    [(164,131,542),(128,131,542),(128,104,542)]]
def rounded(coords,radius):
    p=np.array(coords,dtype=float)
    path=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u,v=b-a,c-b
        r,s=np.linalg.norm(u),np.linalg.norm(v)
        u,v=u/r,v/s
        angle=np.arccos(np.clip(u@v,-1,1))
        if angle<.002:continue
        w=v-u*(v@u)
        w/=np.linalg.norm(w)
        rad=min(radius,.45*min(r,s)/np.tan(angle/2))
        assert rad>9,rad
        center=b-rad*np.tan(angle/2)*u+rad*w
        for t in np.linspace(0,angle,2+int(angle*13)):
            path.append(center+rad*(u*np.sin(t)-w*np.cos(t)))
    return np.array(path+[p[-1]])
def route(i):
    pts=rounded(points()[i],[36,32,42,42,35,35,17,15][i])
    # Keep both interfaces exactly planar. Insert short samples on long
    # straight runs so tangents are accurate near the arcs.
    rows=[pts[0]]
    for a,b in zip(pts,pts[1:]):
        length=np.linalg.norm(b-a)
        if length>5:rows.extend([a+(b-a)*2/length,b-(b-a)*2/length])
        rows.append(b)
    return np.array(rows)
def straight(a,b,r):
    return bore(a,b,r,48)
def band(a,b,ri,ro):
    return ring(a,b,ro,ri,48)
def block(x,y,z,w,d,h):
    return M.cube([w,d,h]).translate([x,y,z])
def build():
    original=load(ROOT/'old',['drive10'])
    frame=load('dist/assets',['frames'],include_mirrors=True)[FRAME]
    out={}
    def add(name,m,mat,kind,side=None):
        data=serialize(m)
        part=solid(*data)
        assert len(part.decompose())==1 and part.volume()>0,name
        out[name]=dict(mesh=data,material=mat,kind=kind,circuit=side)
    for i in range(8):
        s=i%2
        pts=route(i)
        start,end=[(q-p)/np.linalg.norm(q-p) for p,q in ((pts[0],pts[1]),(pts[-2],pts[-1]))]
        hose=i in (0,1,4,5)
        body=sweep(pts,start,end,7.5 if hose else 5.4,4.1,normal=X if i<4 else Z,n=48)
        if i<2:
            add('Radiator hose '+str(s),body,'seal','Radiator',s)
            a=pts[0]
            add('Radiator union '+str(s),band(a,a+21*Y,7,9)-body,'seal','Radiator',s)
            for j in range(2):
                t=a+(3+14*j)*Y
                add('Hose crimp '+str(s)+str(j),band(t,t+4*Y,9,10),'bright','Radiator',s)
        elif i<4:
            add('ATF cooler '+['supply','return'][s],body,'coated','Frame pipe',s)
        elif i<6:
            add('Transmission hose '+str(s),body,'seal','Flex',s)
        else:
            # Butt the bent short pipe to a banjo eye, with the passage
            # drilled radially to the hollow bolt. End at the case face.
            c=pts[-1]
            eye=band(c-6*X,c+6*X,6.1,11)
            pocket=straight(c-7*X,c+7*X,6.1)
            eye=((eye+body)-pocket-straight(c-end*11.6,c,4.08)).simplify(.00015)
            add('ATF case elbow '+str(s),eye,'plate','Case elbow',s)
            carrier=solid(*original[[BELL,BARREL][s]][:2])
            land=band(c-(32.3 if s else 26)*X,c-7.5*X,4.1,9.92)-carrier
            face=max(land.decompose(),key=lambda x:x.volume()).simplify(.00015)
            add('Case pad '+str(s),face,'cast','Case elbow',s)
            for j,offset in enumerate([-7.5,6]):
                t=c+offset*X
                add('Seal washer '+str(s)+str(j),band(t,t+1.5*X,6.1,9.5),'wire','Case elbow',s)
            bolt=straight(c-7.5*X,c+8*X,6)+bore(c+7.5*X,c+13*X,9.8,6)
            bolt-=straight(c-9*X,c+5*X,3.8)+straight(c-8*end,c+8*end,3)
            add('Union screw '+str(s),bolt,'bolt','Case elbow',s)
        if hose:
            for j,(a,v) in enumerate([(pts[0],start),(pts[-1],-end)]):
                if i<2 and not j:continue
                # Closed spring bands at the hose ends, sized to the actual outer surface.
                cuff=band(a+3*v,a+8*v,7,8.5)-body
                add('Hose clip '+str(i)+str(j),cuff,'bright','Radiator' if i<2 else ('Case elbow' if j else 'Frame pipe'),s)
    supports(add,out,frame)
    (ROOT/'atf.json').write_text(json.dumps(out,separators=(',',':')))
    print('ATF',len(out))
    return out
def supports(add,out,frame):
    # AT-05638. Two forward fasteners and one rear. Project each
    # mating tab to the local side rail surface in the installed mesh.
    v,f,_=frame
    for i,(y,z) in enumerate([(-495,460),(-463,463),(-218,486)]):
        tri=v[f]
        x=tri[(tri[:,:,1].min(1)<=y+9)&(tri[:,:,1].max(1)>=y-9)&
              (tri[:,:,2].min(1)<=z+9)&(tri[:,:,2].max(1)>=z-9)]
        # Clip frame triangles to the square contact footprint.
        def clip(p,idx,h,sign):
            out=[]
            for a,b in zip(p,p[1:]+p[:1]):
                ia,ib=(a[idx]-h)*sign>=0,(b[idx]-h)*sign>=0
                if ia:out.append(a)
                if ia!=ib:out.append(a+(b-a)*((h-a[idx])/(b[idx]-a[idx])))
            return out
        contacts=[]
        for poly in x:
            pts=list(poly)
            for idx,mid in [(1,y),(2,z)]:
                for sign in [-1,1]:pts=clip(pts,idx,mid-sign*9,sign)
            contacts+=pts
        edge=min(p[0] for p in contacts)-.00008
        print(i,edge)
        loc=np.array([edge,y,z])
        foot=block(edge-4,y-9,z-9,4,18,18)
        strap=block(377,y-5,404,7.1,10,23)
        for j,key in enumerate(['ATF cooler supply','ATF cooler return']):
            o=np.array([377,y,427-23*j])
            strap+=straight(o-5*Y,o+5*Y,7.12)
        for j,key in enumerate(['ATF cooler supply','ATF cooler return']):
            o=np.array([377,y,427-23*j])
            strap-=solid(*out[key]['mesh'])+straight(o-7*Y,o+7*Y,4.8)
        # Pressed strap runs up the outboard side of the pipes.
        arm=block(382.9,y-5,419,2.6,10,z-426)+block(383,y-5,z-9,edge-386,10,2.15)
        tab=(strap+arm+foot)-straight(loc-6*X,loc+X,3.4)
        add('Rail bracket '+str(i),tab.simplify(.00006),'coated','Frame pipe')
        screw=straight(loc-4*X,loc,3)+straight(loc-5*X,loc-4*X,6.5)+bore(loc-9*X,loc-5*X,5.77,6)
        add('Rail bolt '+str(i),screw,'bolt','Frame pipe')
if __name__=='__main__':build()
