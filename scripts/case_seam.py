"""RH joint inspection, crank-local mm. From the 2010 H6DO section ME-101/102.
Input: rear_joint.py and the staged service manual. Output: Blender staging only.
"""
from pathlib import Path
import json
import numpy as np
import pymupdf
from scipy.interpolate import PchipInterpolator
from shapely import LineString, Polygon, Point
from passages import load, solid, root, merge, serialize

work=Path('.work/seam06')
work.mkdir(exist_ok=True)
assets=Path('dist/assets')
seats=np.array([49.2*(i-3) for i in range(7)])
def surface(items,side):
    # Intersect the two actual bank sections. Preserve coolant openings,
    # bolt entries, M7 iron and the little rear cross passage.
    result=None
    for label in ('crankcase','journal.insert'):
        mesh=solid(*items['ez.'+side+'.'+label][:2])
        section=mesh.transform([[0,1,0,0],[0,0,1,0],[1,0,0,0]]).slice(-.01 if side=='RH' else .01)
        loops=section.to_polygons()
        for ring in sorted(loops,key=lambda r:-Polygon(r).area):
            p=Polygon(ring)
            result=p if result is None else result.symmetric_difference(p)
    return result.buffer(.00006).buffer(-.00006)

def drawing():
    # Identify the ink by width and region, independent of PDF path order.
    with pymupdf.open('.work/datum03/h6.pdf') as doc:
        assert 'ME-03431' in doc[209].get_text()
        strokes=[p for p in doc[209].get_drawings() if p['width']==1.25 and p['rect'].y1<285]
    rings=[p['rect'] for p in strokes if len(p['items'])==4]
    assert len(strokes)==16 and len(rings)==14
    centers=np.array(sorted([(r.x0+r.x1,r.y0+r.y1) for r in rings]))
    gain,zero=np.polyfit(centers[::2,0],seats,1)
    zmid=centers[:12,1].mean()
    height=120/(centers[1:12:2,1].mean()-centers[:12:2,1].mean())
    assert max(abs(centers[::2,0]*gain+zero-seats))<1
    features=[]
    for r in strokes:
        if len(r['items'])==4:continue
        pts=[]
        for segment in r['items']:
            v=np.array([list(p) for p in segment[1:]])*2
            for t in np.arange(12)/12:
                a=v.copy()
                while len(a)>1:a=a[:-1]*(1-t)+a[1:]*t
                pts.append(a[0])
        pts.append(v[-1])
        pts=np.array(pts)
        features.append(LineString(np.c_[pts[:,0]*gain+zero,(zmid-pts[:,1])*height]))
    radius=np.mean([r.width for r in rings])*gain
    return dict(gain=round(gain,5),height=round(height,5),radius=round(radius,4),
                maxRegistrationMM=round(max(abs(centers[::2,0]*gain+zero-seats)),4)),sorted(features,key=lambda p:-p.length)

def routes():
    # Fit the two paths independently to the real mesh lands. The drawing
    # is schematic. Keep the dips under the four transverse bolt stations
    # and pass ahead of the coolant crossing on the rear step.
    upper=[(-180,104),(-178,104),(-174,108.6),(-171,109),(-165,111.5),
           (-154,111.3),(-149,107.5),(-144,99.5),(-138,97.4),(-132,99.7),
           (-124,109.4),(-117,111.8),(-92,111.5),(-85,109),(-76,102.3),
           (-73,102),(-60,109.6),(-53,111.4),(4,111.4),(12,109.5),
           (21,103),(24,102.5),(38,111.4),(99,111.8),(114,110.6),
           (122,107.1),(129,108),(135,106.5),(139,101.7),
           (142.6,83),(142.7,71),(145,66),(161,58.5),(164,57.3),(176,57.3)]
    lower=[(176,-54.5),(164,-54.5),(159,-61.2),(153.5,-79.2),
           (154,-83),(156.7,-88.7),(157,-95),(157,-105)]
    for label,points in [('crown',upper),('return',lower)]:
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        n=int(np.ceil(t[-1]/.72))
        yield label,PchipInterpolator(t,points)(np.linspace(0,t[-1],n+1)),False
    for j,y in enumerate(seats):
        for sign,level in [(1,'high'),(-1,'low')]:
            # Fit the estimated rings to the available common lands.
            # The wider M7 pads allow a closer match to the scaled ink.
            r=6.80 if j==6 else 6.64
            z=sign*(49.3 if j==6 else 60.)
            t=np.arange(128)*np.pi/64
            yield f'M{j+1}.{level}',np.c_[y+r*np.cos(t),z+r*np.sin(t)],True

def rear():
    # Only split parts that straddle a parting plane. Reuse intact
    # features by ID. All source objects stay unchanged in the Full model.
    source=json.loads((root/'rear.json').read_text())
    for k,(v,f) in source.items():
        if not k.startswith('ez.centre.'):continue
        origin=solid(v,f)
        top,lower=origin.split_by_plane([0,0,1],-106.)
        left,right=top.split_by_plane([1,0,0],0)
        shapes={owner:m for owner,m in [('LH',left),('RH',right),('pan',lower)] if not m.is_empty()}
        assert abs(sum(m.volume() for m in shapes.values())-origin.volume())<.001
        for owner,m in shapes.items():
            assert len(m.decompose())==1,(owner,k,m.volume())
            yield k,owner,serialize(m.simplify(.0002)) if len(shapes)>1 else None

def generate():
    section=load(assets,['ez36'])
    face=surface(section,'LH').intersection(surface(section,'RH'))
    fit,paths=drawing()
    study=dict(registration=fit,traces={},web=[],drawing='ME-03431')
    print(fit)
    for key,coords,closed in routes():
        path=LineString(np.vstack([coords,coords[0]]) if closed else coords)
        gap=path.distance(face.boundary)
        assert face.covers(path) and gap>.5,(key,gap,path.difference(face))
        raw=paths[key=='return'] if not closed else Point(*coords.mean(0)).buffer(fit['radius'],quad_segs=64).exterior
        study['traces'][key]=dict(closed=closed,points=coords.round(6).tolist(),edgeMM=round(gap,5),
            projectedOffFaceMM=round(raw.difference(face).length,4),maxDeviationMM=round(path.hausdorff_distance(raw),4))
        print(key,round(path.length,3),round(gap,4),round(raw.difference(face).length,4))
    for name,owner,mesh in rear():
        study['web'].append(dict(source=name,owner=owner,mesh=mesh))
    print('web pieces',len(study['web']),'new',sum(bool(x['mesh']) for x in study['web']))
    (work/'seam.json').write_text(json.dumps(study,separators=(',',':')))

if __name__=='__main__':generate()
