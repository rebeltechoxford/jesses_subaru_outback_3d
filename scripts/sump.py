"""Lower oil pan from ME-03441, LU-02377 and 104-H6 photos 197–200.
Inputs are the pre-sump exterior and oil meshes (revision 7b6d317).
All lengths in local mm. Outline, installed bead and thread fits estimated.
"""
from pathlib import Path
import json
import numpy as np
from manifold3d import CrossSection as CS
from passages import solid,serialize,load,merge,M
from pan_mounts import C,LAND,FLANGE,cyl

ROOT=Path('.work/sump06')
WALL=C+'upper.oil.pan'
LIP=C+'stamped.lip'
PAN=C+'lower.oil.pan'
SEAL=C+'sump.seal'
MAG=C+'sump.magnet'
DRAIN=(-34,25)
# Underside, front up, vehicle RH = -X. Station numbers 1..13 in ME-03441.
SITES=[(0,76),(-51,71),(-76,19),(-93,-40),(-93,-91),(-87,-144),
       (-47,-169),(47,-169),(92,-126),(93,-74),(93,-23),(78,25),(52,71)]

def disk(x,y,r):return CS.circle(r,64).translate([x,y])
def slab(section,z,h):return section.extrude(h).translate([0,0,z])
def section(profile):return CS([profile]).revolve(64)
def stamp(x):
    # Capsule with rolled edges along the three pressed reinforcement flutes.
    def rib(r,z):
        return slab(CS.square([.1,102]).translate([x-.05,-128]).offset(r,quality=32),z,.1)
    return M.batch_hull([rib(r,z) for r,z in [(7,-255.9),(6,-257.6),(4,-258.7),(2.6,-259)]])

def pieces():
    src=load(ROOT/'old',['ez36','ez36-oil'])
    def original(k):
        v,f,_=src[k]
        v=v.copy()
        for h in [-196,-190,-118,-106]:
            v[abs(v[:,2]-h)<.00005,2]=h
        return solid(v,f)
    land=original(LAND)
    pad=original(C+'cooler.mount')
    wall=original(WALL)
    flange=original(FLANGE)
    # Preserve the four rear tool bores. Replace just the old through well.
    opening=CS.hull_points([(-77,-45),(-77,-122),(-59,-147),(-36,-154),
                            (36,-154),(61,-147),(77,-122),(77,-30),(46,50),
                            (35,57),(-35,57),(-46,50)])
    opening=opening.offset(-15).offset(15,quality=64)
    # Clearance for the two low oil pump ears, including their bolt heads.
    nose=CS.square([58,30]).translate([-29,-163]).offset(5.6,quality=48)
    opening=(opening+nose).offset(4,quality=48).offset(-4).simplify(.06)
    outer=CS.hull_points(SITES).offset(7.65,quality=64)
    strip=opening.offset(5.9,quality=64)-opening.offset(2.25,quality=64)
    assert (strip-outer).area()<.00001
    # Reconstitute the flat, originally pierced casting in the well region.
    blank=slab(CS.square([172,237]).translate([-86,-173]),-196,6)
    land=(land+blank)-slab(opening,-197,9)-pad
    # Terminate at the land plane. Remove the top overlap at the
    # machined underside, preserving the upper passage recesses.
    wall=wall.trim_by_plane((0,0,1),-190)-flange
    wall-=original(C+'level.switch')
    wall-=original(C+'thermostat.seat')
    wall-=original(C+'cooler.crossover')
    # Ribs meet the exterior. Discard the old intruding tips on the wet side.
    changes={}
    for side in (-1,1):
        for i,y in enumerate([-64,-32,0,32,64]):
            k=C+f'pan.rib.{side}.{i}'
            # Rounded casting runout, anchored vertically to the land.
            if side==1 and i==3:y=16
            dx=0 if side<0 else 9-i*2
            stock=M.batch_hull([cyl(side*(x+dx),y,z,z+1,r,32)
                for x,z,r in [(102,-190,3.6),(112,-136,5),(118,-119,5),(102,-119,4)]])
            body=stock-wall-flange-original(C+'level.switch')
            outside=max(body.decompose(),key=lambda m:abs(m.bounding_box()[0]+m.bounding_box()[3]))
            changes[k]=outside
    # Shanks are integral to the heads. Washers remain independently selectable.
    # Keep full precision at the upper bolt sleeves. Re-exporting their
    # float32 surface twice would push the bed into those bores.
    mounts=json.loads(Path('.work/panbolt06/mounts.json').read_text())
    beds={k:solid(*mounts[k]) for k in ('oil.bed.RH','oil.bed.LH')}
    lip=slab(outer-opening,-199,3)
    seal=slab(strip,-196.65,.65)
    lip-=seal
    for j,(x,y) in enumerate(SITES):
        axis=C+f'sump.{j}.'
        drill=cyl(x,y,-201,-184.6,3.14)
        collar=cyl(x,y,-190,-183,6.65)
        land=(land+(collar-wall))-drill
        wall-=drill
        for k in beds:beds[k]-=collar
        for k in changes:
            if 'pan.rib' in k:changes[k]-=collar
        lip-=cyl(x,y,-200,-195,3.45)
        changes[axis+'seat']=cyl(x,y,-200.3,-199,6.5)-cyl(x,y,-201,-198,3.22)
        head=cyl(x,y,-204.45,-200.3,5.77,6)
        shaft=section([(0,0),(2.95,0),(2.95,12.5),(2.45,13),(0,13)])
        changes[axis+'hex']=head+shaft.translate([x,y,-200.3])
    changes.update(beds)
    # Draw the pressing from two rounded, tapered shells. The flange and
    # bowl meet at -199. The bead lives inside a recess in the top surface.
    def well(delta,inner):
        rows=[(0,-199),(-1,-212),(-3,-242),(-4,-247),(-6,-250),(-10,-252),(-15,-253)] if inner else [
               (3,-199),(2,-212),(0,-242),(-1,-247),(-3,-251.5),(-6,-254),(-10,-255.5),(-15,-256)]
        # Nonconvex nose around the pump only needed at the mouth. Keep
        # the actual mouth profile through the first part of the draw.
        top=slab(opening if inner else opening.offset(3,quality=64),-207,9 if inner else 8)
        base=opening if inner else opening.offset(delta,quality=64)
        def loft(a,b):
            r,z=a
            t,end=b
            sx,sy=1+r/76,1+r/112
            scale=[(1+t/76)/sx,(1+t/112)/sy]
            return base.translate([0,56]).scale([sx,sy]).extrude(end-z,scale_top=scale).translate([0,-56,z])
        rows[0]=(delta,-207)
        return top+merge([loft(a,b) for a,b in zip(rows[:0:-1],rows[-2::-1])])
    bowl=well(3,False)-well(0,True)
    for i,x in enumerate([-40,0,40]):
        m=stamp(x)
        pocket=M.batch_hull([slab(CS.square([.1,100]).translate([x-.05,-127]).offset(r,quality=32),z,.1)
                           for z,r in [(-255.5,2),(-254.8,3.5),(-252,5)]])
        bowl-=pocket
        changes[C+f'sump.pressing.{i}']=m-bowl
    # LU-02508 items 16–19. Approximate magnetic ring and M20 plain
    # envelope. The outlet is open through the bowl and threaded boss.
    x,y=DRAIN
    bore=cyl(x,y,-269,-242,10.15)
    boss=cyl(x,y,-259,-248,14.2)
    changes[PAN]=bowl-boss
    changes[C+'drain.boss']=boss-bore
    changes[C+'drain.plug.seat']=cyl(x,y,-260.6,-259,13.5)-cyl(x,y,-261,-258,10.3)
    plug=section([(0,-1.6),(12.1,-1.6),(12.75,-1.1),(12.75,0),(9.95,0),
                  (9.95,13.2),(9.15,14),(0,14)]).translate([x,y,-260.6])
    changes[C+'drain.plug.hex']=plug+cyl(x,y,-267.4,-262.2,9.815,6)
    changes[MAG]=section([(6,0),(11,0),(11.4,.4),(11.4,3.6),(11,4),(6,4),
                          (5.6,3.6),(5.6,.4)]).translate([19,25,-253])
    changes.update({LAND:land,WALL:wall,LIP:lip,SEAL:seal})
    return changes

def build():
    data={}
    for k,m in pieces().items():
        m=m.simplify(.00025)
        chunks=[p for p in m.decompose() if abs(p.volume())>.0001]
        assert len(chunks)==1 and chunks[0].volume()>0,(k,[p.volume() for p in chunks])
        data[k]=serialize(chunks[0])
        if k==WALL:
            # Two samples of the machined rail round to a single Blender
            # coordinate. Weld at exported metre precision before import.
            v,f=map(np.array,data[k])
            mm=(v.astype(np.float32)*np.float32(.001)).astype(float)*1000
            _,index,key=np.unique(mm,axis=0,return_index=True,return_inverse=True)
            faces=key[f]
            data[k]=[v[index].tolist(),faces[(np.diff(np.sort(faces),axis=1)>0).all(1)].tolist()]
        try:solid(*data[k])
        except AssertionError:raise AssertionError(k)
    (ROOT/'sump.json').write_text(json.dumps(data,separators=(',',':')))
    print('Sump pieces',len(data))
if __name__=='__main__':build()
