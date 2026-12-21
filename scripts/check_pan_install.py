"""ME-03422 / 03438 upper pan installation. Rigid study in local mm."""
from pathlib import Path
import json
import numpy as np
from manifold3d import CrossSection
from passages import M, solid, load
from check_rods import pose
from functools import lru_cache
D=Path('dist')
a=load(D/'assets',['ez36','ez36-case','ez36-seam','ez36-internals','ez36-oil'])
@lru_cache(None)
def mesh(k):return solid(*a[k][:2])
C='ez.centre.'
body=[k for k in a if k.startswith(('oil.bed.', 'oil.gallery.', 'seam.pan.',C+'pan.rib.',C+'sump.lug.')) or k in [C+x for x in ('upper.pan.flange','upper.oil.pan','upper.oil.pan.chain.land','lower.pan.land','pressure.port','pressure.boss','cooler.mount','bell.seat.8','bell.seat.9')]]
rings=['oil.ring.'+str(i) for i in range(1,11)]

layout=json.loads((D/'crank-lift.json').read_text())
fixed=set(layout['lower']+layout['upper']+layout['shaft']+[layout['seal']])|{
    k for k,(_,_,m) in a.items() if m.get('caseSeat') or m.get('upperSeat') or k.startswith('ezi.')}
bead='oil.panSeal'
body.append(bead)
assert len(fixed)==267 and len(body)==43
# The half-space bound separates the whole stroke, including the bead.
top=max(float(a[k][0][:,2].max()) for k in body)
bottom=min(float(a[k][0][:,2].min()) for k in fixed)
assert abs(top+106)<.0001 and abs(bottom-top)<.0001
travel=np.arange(0,92.25,.25)
assert min(bottom-top+92-travel)>-.0001
# Sweep the lowest support point on every internal body. Reduce to the
# convex hull of the local XZ projections since all rotations are about Y.
from scipy.spatial import ConvexHull
from collections import defaultdict
bodies=defaultdict(list)
for k in sorted(fixed):
    v,_,meta=a[k]
    if not k.startswith('ezi.'):continue
    label=meta['body']
    R,T=pose(label,0)
    bodies[label].append((v-T)@R)
closest=[]
for label,parts in bodies.items():
    v=np.vstack(parts)
    v=v[ConvexHull(v[:,[0,2]]).vertices]
    for t in np.arange(0,720.5,.5):
        R,T=pose(label,t)
        closest.append((min(v@R[2])+T[2]-top,label,t))
gap,part,angle=min(closest)
assert gap>0 and len(bodies)==14
report=dict(scope='Rigid preview. Grooves and stroke estimated. No squeeze, torque or leak model.',
           travelMM=92,stepMM=.25,steps=len(travel),railMM=round(top,5),fixed=sorted(fixed),
           pan=sorted(body),angles=1441,lowest=dict(body=part,angle=angle,aboveRailMM=round(gap,5)),
           seals=[],boltPattern=dict(figure='ME-03440',drawing=12,
             legacyHeads=sorted(k for k in a if k.startswith(C+'flange.') and k.endswith('.hex'))))
assert len(report['boltPattern']['legacyHeads'])==14,'Reconcile the old fastener pattern'
print(report['lowest'],flush=True)
banks=[mesh('case06.'+side+'.casting') for side in ('LH','RH')]
block=banks[0]+banks[1]
land=block.slice(-105.95)
flange=C+'upper.pan.flange'
gallery='oil.gallery.0'
strip=mesh(bead).slice(-106.35)
assert strip.num_contour()==1 and len(strip.decompose())==1
assert (strip-land).area()<.01 and (strip-mesh(flange).slice(-106.75)).area()<.01
report['beadAreaMM2']=round(strip.area(),3)
def volume(m):return abs(m.volume())
assert volume(mesh(bead).translate([0,0,.25])^block)>1
def section(m,x,y,w):
    # Centered transverse section at the actual port station. Extrude
    # the exact 2D contours for a thin, closed inspection slice.
    cut=m.translate([-x,-y,106]).rotate([-90,0,0]).slice(0)
    cut=(cut^CrossSection.square([w,18],center=True)).simplify(.0002)
    if cut.area()<.001:return None
    q=cut.extrude(1.5).to_mesh64()
    return dict(xyz=np.rint(q.vert_properties[:,:3]*1000).astype(int).ravel().tolist(),
                indices=q.tri_verts.ravel().tolist())
cuts=[]
for k in rings:
    ring=mesh(k)
    x,y,z,X,Y,Z=ring.bounding_box()
    cx,cy=(x+X)/2,(y+Y)/2
    band=ring.slice((Z+z)/2)
    assert abs(Z-top)<.0001 and (band-land).area()<.001
    # Conservative continuous axial envelope of this faceted O-ring.
    # Extend it upwards relative to the pan, starting at the groove floor.
    envelope=band.extrude(92+Z-z).translate([0,0,z])
    nearby=[j for j in body if (a[j][0].max(0)>[x-.6,y-.6,z-.01]).all()
           and (a[j][0].min(0)<[X+.6,Y+.6,Z+.01]).all()]
    assert gallery in nearby
    peak=max(volume(mesh(j)^envelope) for j in nearby)
    assert peak<.001,(k,nearby,peak)
    seated=min(mesh(j).min_gap(ring,3) for j in nearby)
    assert seated<.0001 and block.min_gap(ring,3)<.0001,(k,seated)
    # Require full circumferential floor material, including portions
    # where the flange and gallery share the same groove.
    radius=(X-x-Z+z)/2
    centerline=CrossSection.circle(radius+.025,48)-CrossSection.circle(radius-.025,48)
    track=centerline.translate([cx,cy])
    for j in nearby:track-=mesh(j).slice(z-.01)
    assert track.area()<.001,(k,track.area())
    error=sum(volume(mesh(j)^ring.translate([.5,0,0])) for j in nearby)
    assert error>.01
    label=a[k][2]['part'].replace(' O-ring','')
    report['seals'].append(dict(id=k,label=label,centerMM=[round(cx,3),round(cy,3)],
        diameterMM=round(X-x,2),depthMM=round(Z-z,2),gapMM=round(seated,6),
        peakBoundMM3=round(peak,7),offAxisMM3=round(error,4)))
    cut={j:section(m,cx,cy,X-x+9) for j,m in [
        ('block',block),('ring',ring),('gallery',mesh(gallery)),('flange',mesh(flange))]}
    assert all(cut[j] for j in ['ring','block','gallery'])
    for j,d in cut.items():
        if not d:continue
        heights=d['xyz'][1::3]
        assert (min(heights)>=0 if j=='block' else max(heights)<=0),j
        if j=='ring':assert max(heights)==0 and min(heights)==-round((Z-z)*1000)
    cuts.append({j:d for j,d in cut.items() if d})
print('O-ring paths',len(cuts),'steps',len(travel),'bead',report['beadAreaMM2'])
(D/'pan-install.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
(D/'pan-sections.json').write_text(json.dumps(cuts,separators=(',',':'))+'\n',newline='\n')
