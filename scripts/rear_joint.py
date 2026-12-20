"""Stage the M7 material split and rear case faces from the ported crankcase.
Run after passages.py, before building ez36.py and ez36_case.py. Millimetres.
"""
import json
from math import sin, cos, pi
from manifold3d import CrossSection as C
from passages import root, M, bore, solid, serialize, pitch, merge


def seat():
    # 806786050. The guide and installer appear in ME-00570.
    return bore((0,177,0),(0,190,0),51.5,192)


def slab(points,y,end):
    return C([points]).extrude(end-y).transform([[1,0,0,0],[0,0,1,y],[0,1,0,0]])


def insert():
    # ME-04340. Scale z off the M7 cross bolts, x off the saddle.
    # Retain material around both holes. Perimeter and key shapes estimated.
    profile=[(-2,-57),(4,-57),(5,-55.5),(5,-40.5),(20,-40.5),
             (28,-39),(38,-31),(38,-14),(44,-14),(45.5,-3),
             (45,8),(43,16),(46,16),(46,20),(38,20),
             (38,28),(30,34),(20,41),(8,41),(5,43),(5,55),
             (4,57),(-2,57)]
    y=3*pitch
    return slab(profile,y-7,y+7)


def triangulate_land(v,f):
    # Preserve every edge at the oil channel. Retriangulate just the flat
    # land where tiny fan triangles lost their UV area at float precision.
    import shapely as shp
    faces=[t for t in f if all(v[i][2]==-40.5 for i in t)]
    xy={tuple(v[i][:2]):i for t in faces for i in t}
    def polygon(t):
        return shp.Polygon([v[i][:2] for i in t])
    edges={(a,b) for t in faces for a,b in zip(t,t[1:]+t[:1])}
    lines=[shp.LineString([v[a][:2],v[b][:2]]) for a,b in edges if (b,a) not in edges]
    region=max(shp.polygonize(lines).geoms,key=lambda p:p.area)
    assert abs(region.area-sum(polygon(t).area for t in faces))<.00001
    mesh=shp.constrained_delaunay_triangles(region)
    clockwise=not polygon(faces[0]).exterior.is_ccw
    new=[[xy[p] for p in tri.exterior.coords[:-1]] for tri in shp.orient_polygons(mesh,exterior_cw=clockwise).geoms]
    assert len(faces)==len(new) and shp.union_all([polygon(t) for t in new]).equals(region)
    f[:]=[t for t in f if not all(v[i][2]==-40.5 for i in t)]+new


def generate():
    work=json.loads((root/'passages.json').read_text())['solids']
    result={}
    def save(name,obj):
        assert obj.status().name=='NoError' and len(obj.decompose())==1,(name,[p.volume() for p in obj.decompose()])
        v,f=serialize(obj.simplify(.002) if 'centre' in name else obj)
        if name.startswith('ez.LH.'):triangulate_land(v,f)
        solid(v,f)
        result[name]=[v,f]
    for side in ['RH','LH']:
        key='ez.'+side+'.crankcase'
        v,f=work[key]
        cast=solid([(x,181 if abs(y-181)<.00003 else y,z) for x,y,z in v],f)-seat()
        shape=insert()
        if side=='RH':shape=shape.mirror((1,0,0))
        # Retain the already drilled feed and bolt axes in BOTH materials.
        iron,alloy=cast.split(shape)
        assert abs(iron.volume()+alloy.volume()-cast.volume())<.001
        save(key,alloy)
        save('ez.'+side+'.journal.insert',iron)
    # Preserve the current estimated converter interface and twelve paired
    # seat axes. The factory rear web has oblique ribs and a horizontal grid.
    # End faces partition the cast pads, web, rim and machined band.
    def disk(r,y,end,n=192):
        return bore((0,y,0),(0,end,0),r,n)
    def annulus(r,s,y,end):
        return disk(r,y,end)-disk(s,y-1,end+1)
    pads=[]
    for j in range(12):
        a=(j+.5)*pi/6
        x,z=141*cos(a),141*sin(a)
        def cylinder(r,y,end):
            return bore((x,y,z),(x,end,z),r,64)
        pads.append(cylinder(10,180,194))
        save('ez.centre.bell.seat.'+str(j),cylinder(10,181,193)-cylinder(5.2,180,194))
    pockets=merge(pads)
    save('ez.centre.bellhousing.flange',annulus(144,129,181,191)-pockets)
    save('ez.centre.machined.bell.face',annulus(144,129,191,193)-pockets)
    save('ez.centre.rear.main.housing',annulus(64,51.5,181,187))
    # Web features follow the visible family of diagonal and paired ladder
    # reinforcements. Lengths stop at the bores, avoiding double solids.
    field=annulus(129,64,181,187)
    def bar(a,b,w=4.2):
        x,z=a
        u,v=b
        d=((u-x)**2+(v-z)**2)**.5
        dx,dz=(z-v)*w/(2*d),(u-x)*w/(2*d)
        return slab([(x+dx,z+dz),(x-dx,z-dz),(u-dx,v-dz),(u+dx,v+dz)],180,189)
    ribs=[[(48,6),(137,6)],[(50,28),(126,71)],[(26,42),(104,107)],
          [(12,50),(41,142)],[(52,-24),(126,-70)],[(20,-46),(41,-140)]]
    for j,(a,b) in enumerate(ribs):
        bars=[bar(a,b)]
        if j==0:
            bars.extend([bar((48,-4),(136,-4)),bar((48,-22),(137,-22)),
                         bar((86,-22),(86,6)),bar((108,-22),(108,6))])
        if j==2:bars.append(bar((55,66),(84,55)))
        if j==4:bars.append(bar((80,-40),(128,-40)))
        obj=merge(bars)^field
        save('ez.centre.rear.rib.'+str(j),obj)
        save('ez.centre.rear.rib.'+str(11-j),obj.mirror((1,0,0)))
    (root/'rear.json').write_text(json.dumps(result,separators=(',',':')))
    print('Rear case solids',len(result))


if __name__=='__main__':
    generate()
