"""Postprocess the original EZ36 castings after rear_joint and oil_layout.
Coordinates in local mm. ME-03440 numbers. Poses/section dimensions estimated.
"""
from pathlib import Path
import json
import numpy as np
from manifold3d import CrossSection as CS
from passages import M, bore, merge, solid, serialize

ROOT=Path('.work/panbolt06')
C='ez.centre.'
FLANGE=C+'upper.pan.flange'
LAND=C+'lower.pan.land'
SITES=[(-139,60),(20,161),(139,60),(-42,161),(-164,-45),(121,161),
       (166,-45),(-121,161),(-186,-168),(151,193),(190,-143),(-153,193)]
def station(i):
    x,y=SITES[i-1]
    rear=y==161
    level=-135 if rear else -125 if i==9 else -129
    return x,y,rear,level
def cyl(x,y,z,h,r,n=64):return bore((x,y,z),(x,y,h),r,n)
def seat(x,y):return 'LH' if x>0 else 'RH'
def wing(x,y):
    # Cast arm from the existing perimeter out to each attachment.
    sign=1 if x>0 else -1
    a,b={60:(116,60),-45:(116,-49),-168:(154,-168),
         -143:(156,-143),193:(149,176)}[y]
    return CS.hull_points(np.vstack([
        CS.circle(r,48).translate([u,v]).to_polygons()[0]
        for u,v,r in [(x,y,8.6 if y==-168 else 10.3),(sign*a,b,7.4 if y==-168 else 9.5)]]))
def case_support(bank,stock):
    for i in range(1,13):
        x,y,rear,level=station(i)
        if seat(x,y)!=bank:continue
        if not rear:
            stock+=wing(x,y).extrude(24 if i==9 else 21).translate([0,0,-106])
        stock-=cyl(x,y,-107,level+41.5,4.18)
    return stock
def bolt(x,y,z):
    # A40810, 8 x 40 x 22 catalog comparison. Smooth thread envelope.
    stock=CS([[(0,-7.3),(6.2,-7.3),(6.55,-6.9),(6.55,-1.6),
              (7,-1.15),(7,-.25),(6.75,0),(3.98,0),(3.98,17.8),
              (3.92,18.05),(3.92,39.3),(3.25,40),(0,40)]]).revolve(48)
    return (stock-cyl(0,0,-8,-3.1,3.49,6)).translate([x,y,z])
def build():
    ROOT.mkdir(exist_ok=True)
    oil=json.loads(Path('.work/oil06/layout.json').read_text())
    raw=json.loads(Path('.work/station06/rear.json').read_text())
    def detail(k):return solid(*oil['added'][k]['mesh'])
    changes={}
    for bank in ['LH','RH']:
        k='ez.'+bank+'.crankcase'
        v,f=raw[k]
        v=np.array(v)
        v[abs(v[:,2]+106)<.00003,2]=-106.
        changes[k]=case_support(bank,solid(v,f))
    land=solid(*oil['changes'][LAND])
    beds={'oil.bed.'+s:detail('oil.bed.'+s) for s in ('LH','RH')}
    old=detail('oil.panSeal')
    v,f=oil['changes'][FLANGE]
    v=np.array(v)
    for h in [-118,-106,-106.72]:
        v[abs(v[:,2]-h)<.00005,2]=h
    flange=solid(v,f)+old
    strip=old.slice(-106.35)
    added={}
    for i in range(1,13):
        x,y,rear,z=station(i)
        if rear:
            # Cantilevered lands keep the liquid gasket inboard of the
            # through-hole, returning to the aft rail between the four sites.
            def tongue(r):
                return (CS.circle(r,64).translate([x,y])+
                        CS.square([2*r,18]).translate([x-r,y]))
            flange+=tongue(14).extrude(12).translate([0,0,-118])
            outer=tongue(11.7)
            inner=tongue(9.1)
            strip=(strip-inner)+((outer-inner)^CS.square([32,36.5]).translate([x-16,141]))
            # Leave the underside open for the socket driver.
            barrel=cyl(x,y,-196,-118,9)
            # Overrun the exported lower surface. Stopping at nominal
            # -196 leaves a 15 nanometre face across the tool opening.
            land-=cyl(x,y,-198,-188,9)
            for k in beds:beds[k]-=barrel
            lug=barrel-cyl(x,y,-197,z,7.85)
        else:
            flange+=wing(x,y).extrude(12).translate([0,0,-118])
            lug=cyl(x,y,z,-118,8.35 if i==9 else 9.2)
        drill=cyl(x,y,z-1,-105,4.5)
        flange-=drill
        added[C+'pan.mount.'+str(i)+'.boss']=lug-drill
        added[C+'pan.mount.'+str(i)+'.bolt']=bolt(x,y,z)
    assert len(strip.decompose())==1 and strip.num_contour()==1,(len(strip.decompose()),strip.num_contour())
    bead=strip.extrude(.72).translate([0,0,-106.72])
    changes.update({FLANGE:flange-bead, LAND:land, 'oil.panSeal':bead,**beds,**added})
    data={}
    for k,m in changes.items():
        m=m.simplify(.0002)
        chunks=[p for p in m.decompose() if abs(p.volume())>.0001]
        assert len(chunks)==1 and chunks[0].volume()>0,(k,[p.volume() for p in chunks])
        data[k]=serialize(chunks[0])
        if k==FLANGE:
            # Reconnect a collinear boundary sample to its neighboring
            # triangle. Work at the actual exported float metre precision.
            verts,f=map(np.array,data[k])
            v=(verts.astype('float32')*np.float32(.001)).astype(float)*1000
            for n in range(40):
                a,b,c=v[f].transpose(1,0,2)
                slivers=np.flatnonzero(np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-7)
                if not len(slivers):break
                i=slivers[0]
                face=f[i]
                longest=np.argmax(np.linalg.norm(v[face]-v[np.roll(face,-1)],axis=1))
                x,y,z=np.roll(face,-longest)
                j,=np.flatnonzero((f==x).any(1)&(f==y).any(1)&(np.arange(len(f))!=i))
                w,=set(f[j])-{x,y}
                f[i],f[j]=[x,w,z],[w,y,z]
            assert n<39 and abs(solid(verts,f).volume()-chunks[0].volume())<.1
            data[k][1]=f.tolist()
        try:solid(*data[k])
        except AssertionError:raise AssertionError(k)
    (ROOT/'mounts.json').write_text(json.dumps(data,separators=(',',':')))
    print('mounts',len(added),'castings and gasket',len(data)-len(added))
if __name__=='__main__':build()
