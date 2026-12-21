"""Independent installed checks for LU-02384. Local mm. No pressure claim."""
from saddle import (C,ROOT,EDGE,PAD,WALL,SEAL,COVER,GAL,CLIP,SUP,RET,axial,
                    solid,bore,json,Path,np,lru_cache)
import fcl
from linked_sweep import build
from manifold3d import CrossSection as CS
from check_installed_access import assembly
a=assembly()
@lru_cache(None)
def p(k):return solid(*a[k][:2])
changes=json.loads((ROOT/'saddle.json').read_text())
keys=list(a)
lo=np.array([a[k][0].min(0) for k in keys])
hi=np.array([a[k][0].max(0) for k in keys])
def near(m):
 start,end=np.array(m.bounding_box()).reshape(2,3)
 return [keys[i] for i in np.flatnonzero(np.all((hi>start+.0001)&(lo<end-.0001),axis=1))]
def check():
    # Non-volume bodywork stays in the triangle-distance check.
    joins={}
    for k in changes:
        islands=p(k).decompose()
        assert len(islands)==(2 if k.endswith(('plate.4','plate.5')) else 1)
        assert all(m.volume()>0 for m in islands)
        for j in near(p(k)):
            if j==k:continue
            if j.startswith(('ref.','structure.')):
                assert fcl.distance(build({k:a[k][:2]})[0],build({j:a[j][:2]})[0])>0
                continue
            overlap=abs((p(k)^p(j)).volume())
            if overlap>.00001:joins[k+' / '+j]=round(overlap,6)
            assert overlap<(.02 if k in (WALL,PAD) else .001),(k,j,overlap)
    # Project the inboard pad profile onto the metal backing behind the front
    # chain land and above the split. Test full contours, including both ports.
    def cut(k,x):return p(k).rotate([0,-90,0]).slice(x)
    face=cut(PAD,-129.02)^CS.square([100,59]).translate([90,-176.9])
    assert face.num_contour()==3 and face.area()>2900
    sections=[]
    for x in [-128.999,-128.98,*np.arange(-128.75,-122.99,.25)]:
        residue=face-cut(WALL,x)-cut(GAL,x)
        assert residue.area()<.001,(x,residue.area())
        sections.append(dict(xMM=x,missingMM2=round(residue.area(),7)))
    rays=json.loads(Path('dist/sump-fit.json').read_text())['coolerReview']['sections']
    assert [q['zMM'] for q in rays]==[-188,-184,-181] and all(abs(q['splitMM'])<.0001 for q in rays)
    # Both annular lips should touch the groove floor and the opposite
    # face should be fully supported. Independent of the passage check.
    ring=C+'cooler.o.ring'
    ringChecks=[]
    for k,x,direction in [(PAD,-164,1),(C+'heat.exchanger',-169,-1)]:
        imprint=cut(ring,x-direction*.001)
        assert len(imprint.decompose())==(2 if k==PAD else 1)
        gap=p(k).min_gap(p(ring),.25)
        missing=(imprint-cut(k,x+direction*.001)).area()
        assert gap<.0001 and missing<.001 and abs((p(k)^p(ring)).volume())<.001,(k,gap,missing)
        ringChecks.append(dict(part=k,gapMM=round(gap,6),bands=len(imprint.decompose()),
                               areaMM2=round(imprint.area(),3),unsupportedMM2=round(missing,6)))
    ports=[]
    for label,z,r1,r2,c in [('feed',-150,3.7,6.8,3.4),('return',-171,6.5,7.23,3.9)]:
        g=axial(-159,-123,r2,z)-axial(-160,-122,r1,z)
        probe=axial(-159,-123,c,z)
        for k in (PAD,WALL,GAL):
            g-=p(k)
            assert abs((p(k)^probe).volume())<.0001
        assert abs(g.volume())<.001
        negative=(probe.translate([0,1,0])^p(GAL)).volume()
        assert negative>30
        ports.append(dict(label=label,zMM=z,probeRadiusMM=c,wallBandMM=[r1,r2],
                          missingMM3=round(g.volume(),6),offsetOverlapMM3=round(negative,4)))
    # The pump shaft has an intentional opening in the front casting.
    # Check its throat, pin and coupling independently of the cooler.
    gauge=bore([0,-182,-153.89],[0,-167,-153.89],18.4,96)
    for k in (WALL,EDGE,SEAL,COVER):
        assert abs((gauge^p(k)).volume())<.0001
        for name in ('shaft','pin','coupling'):
            assert abs((p('tm.pump.'+name)^p(k)).volume())<.0001
    shifted=abs((gauge.translate([1,0,0])^p(EDGE)).volume())
    assert shifted>10
    pairs=[(SUP,PAD),(SUP,'oil.nipple.0'),(RET,'oil.nipple.1'),(RET,C+'cooler.crossover'),
           (SUP,CLIP+'0'),(SUP,CLIP+'1')]
    for k,j in pairs:assert p(k).min_gap(p(j),2)<.0001,(k,j)
    for i in range(8):
        for fin in p(C+'oil.cooler.plate.'+str(i)).decompose():
            assert fin.min_gap(p(C+'heat.exchanger'),2)<.0001
    gaps={k:round(p(k).min_gap(p(COVER),50),5) for k in [PAD,SUP,RET,CLIP+'0',CLIP+'1']}
    assert min(gaps.values())>.05
    out=dict(scope="Rigid installed estimate. Nominally joined castings. No pressure, leak, flow or service approval.",
        installed=len(a),changed=len(changes),frontToBackMM=[-129.02,-123],
        backingAreaMM2=round(face.area(),4),sections=sections,rays=rays,ports=ports,
        pumpPort=dict(radiusMM=18.4,offsetOverlapMM3=round(shifted,4)),
        coverGapsMM=gaps,residualMM3=joins,ringChecks=ringChecks,
        pending="Casting thickness estimated. Check hose end assignments against LU-02562 and photo 209. The provisional water stub stops inside the pad. Review LH thermostat connections.")
    Path('dist/cooler-fit.json').write_text(json.dumps(out,indent=2)+'\n',newline='\n')
    print(len(sections),ports,gaps)
if __name__=='__main__':check()
