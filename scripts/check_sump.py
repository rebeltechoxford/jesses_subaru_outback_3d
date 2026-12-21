"""Check LU-02377 / ME-03441 in the exported vehicle frame. No service signoff."""
from functools import lru_cache
import fcl
from check_installed_access import assembly
from linked_sweep import build
from sump import C,LAND,WALL,LIP,PAN,SEAL,MAG,DRAIN,SITES,ROOT,cyl,solid,Path,json,np

a=assembly()
changed=json.loads((ROOT/'sump.json').read_text())
assert len(changed)==50
low={k for k,(_,_,d) in a.items() if d.get('groupID')=='sump'}|{SEAL}
fix={k for k in a if k.startswith(('tm.pump.','oil.valve.','oil.bed.','oil.gallery.'))}|{'oil.strainerSeal'}
fix.update(json.loads(Path('dist/pan-install.json').read_text())['pan'])
assert len(low)==36 and MAG in low
@lru_cache(None)
def p(k):return solid(*a[k][:2])
keys=list(a)
lo=np.array([a[k][0].min(0) for k in keys])
hi=np.array([a[k][0].max(0) for k in keys])
def near(start,end):
    return [keys[i] for i in np.flatnonzero(np.all((hi>start)&(lo<end),axis=1))]
def check(m,exclude):
    bounds=np.array(m.bounding_box()).reshape(2,3)
    return {k:v for k in near(bounds[0]+.0001,bounds[1]-.0001)
            if k not in exclude and (v:=abs((m^p(k)).volume()))>1e-6}
maxima={}
for k in changed:
    assert len(p(k).decompose())==1 and p(k).volume()>0
    overlap=check(p(k),{k})
    if overlap:maxima[k]=max(overlap.values())
    assert max(overlap.values(),default=0)<(.001 if k in low else .02),(k,overlap)
# Independent closure checks. No unbacked segment or cut into the bead by
# a bolt. Mouth has one intended opening, floor one drain and no other holes.
bead=p(SEAL).slice(-196.3)
assert bead.num_contour()==2 and len(bead.decompose())==1 and p(SEAL).genus()==1
for k,z in [(LAND,-195.99),(LIP,-196.7)]:
    assert (bead-p(k).slice(z)).area()<.001
    assert p(SEAL).min_gap(p(k),1)<.0001
assert p(LIP).genus()==14 and p(PAN).genus()==1
assert (p(PAN).slice(-199.01)-p(LIP).slice(-198.99)).area()<.01
for n in range(3):
    assert p(C+f'sump.pressing.{n}').min_gap(p(PAN),1)<.0001
assert p(MAG).min_gap(p(PAN),1)<.0001
boss=C+'drain.boss'
washer=C+'drain.plug.seat'
plug=C+'drain.plug.hex'
axis=cyl(*DRAIN,-269,-245,9.8)
assert p(boss).genus()==p(washer).genus()==1
for k in (boss,washer,PAN):assert axis.min_gap(p(k),1)>.29
assert (axis^p(plug)).volume()>4000
for k,j in [(plug,washer),(washer,boss),(boss,PAN)]:assert p(k).min_gap(p(j),1)<.0001
# Bound the displayed axial withdrawal including the hex flange.
for m in [cyl(*DRAIN,-282.6,-246.6,9.96),cyl(*DRAIN,-289.5,-260.6,12.76)]:
    assert not check(m,{plug}),(plug,check(m,{plug}))
sites=[]
for i,(x,y) in enumerate(SITES):
    k=C+f'sump.{i}.hex'
    w=k[:-3]+'seat'
    assert a[k][2]['sumpSite']==a[w][2]['sumpSite']==i+1
    assert p(k).min_gap(p(w),1)<.0001 and p(w).min_gap(p(LIP),1)<.0001
    assert abs(p(k).bounding_box()[5]+187.3)<.0001
    # Continuous shank and head envelopes over 22 mm travel.
    for m in [cyl(x,y,-223,-187.3,2.96),cyl(x,y,-227,-199,6.5)]:
        assert not check(m,{k,w}),(k,check(m,{k,w}))
    support=cyl(x,y,-195.99,-187.3,4.1)-cyl(x,y,-197,-186,3.16)
    assert (support-p(LAND)-p(WALL)).volume()<.001
    assert p(SEAL).min_gap(p(k),10)>4
    assert (p(k).translate([.65,0,0])^p(LAND)).volume()>1
    hits=check(cyl(x,y,-320,-200.31,8),{k})
    sites.append(dict(site=i+1,id=k,washer=w,centerMM=[x,y],probeHits=sorted(hits)))
    assert not hits,(k,hits)
# Separate the pressing and gasket with the bolts removed. Check every
# displayed position against the registered surroundings, including the pump.
body=low-{k for row in sites for k in (row['id'],row['washer'])}
def group(names):return build({k:a[k][:2] for k in sorted(names)})
mov=group(body)[0]
adjacent=set(near(np.array([-111,-187,-370]),np.array([111,93,-186])))-low
pickup=group({k for k in fix if k.startswith('tm.pump.')})[0]
fixed=group(adjacent)
# The final common plane at -196 is intentional seating contact.
gaps=[]
for j in range(369):
    mov.setTranslation(np.array([0.,0.,-j*.25]))
    if j:
        res=fcl.DistanceResult()
        gap=fcl.distance(mov,fixed[0],fcl.DistanceRequest(),res)
        assert gap>0,(j,fixed[2][np.searchsorted(fixed[1],res.b2,side='right')])
    gaps.append(fcl.distance(mov,pickup))
assert min(gaps)>0
# Bound outer draft overhang at the horizontal casting split. Check the
# distinct cooler interface independently of the horizontal sump bead.
footprint=p(WALL).slice(-189.99)
rail=p(LAND).slice(-190.01)
assert (footprint-rail.offset(1.25)).area()<.001
def hits(k,z,y):
    xs=[]
    for loop in p(k).slice(z).to_polygons():
        for (x1,y1),(x2,y2) in zip(loop,np.roll(loop,1,axis=0)):
            if min(y1,y2)<y<=max(y1,y2):
                xs.append(float(x1+(x2-x1)*(y-y1)/(y2-y1)))
    return sorted(xs)

interface=[]
for z in (-188,-184,-181):
    edge=hits(C+'cooler.mount',z,-159)[-1]
    shell=[x for x in hits(WALL,z,-159) if x<0]
    interface.append(dict(zMM=z,plateEndMM=round(edge,5),
                          splitMM=round(shell[0]-edge,5) if shell else None))
    assert shell and abs(shell[0]-edge)<.0001,(z,edge,shell)
# Underside figure picks in the 572 px wide page render. Normalize using
# the modeled extreme axes, not a claimed physical scale for the drawing.
pixels=[(300,730),(255,726),(233,685),(218,638),(220,598),(225,559),(264,541),(331,541),(376,572),(376,613),(375,653),(363,690),(343,726)]
for site,(u,v) in zip(sites,pixels):
    x,y=site['centerMM']
    site['projectionDeltaMM']=round(float(np.hypot(x-(u-297)*186/158,y-((v-541)*245/189-169))),2)
out=dict(scope="Lower pan rigid preview. Reconstructed dimensions, clearances and installed bead. No sealing, service or tool approval.",
         installed=len(a),changed=len(changed),withdrawalMM=22,strokeMM=92,stepMM=.25,positions=len(gaps),
         moving=sorted(body),fixed=sorted(fix),sites=sites,beadAreaMM2=round(bead.area(),3),
         pumpMinMM=round(min(gaps),5),screenFloorMM=round(p(PAN).min_gap(p('tm.pump.screen'),20),5),
         coolerReview=dict(yMM=-159,sections=interface,
           scope="All three RH pad rays meet the backing. See cooler-fit.json for port checks. Physical sealing remains unverified."),
         maxJoinResidueMM3=round(max(maxima.values()),6))
print({k:v for k,v in out.items() if not isinstance(v,list)})
Path('dist/sump-fit.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
