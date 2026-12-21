"""Installed EZ36 water pump. All checks use exported parts, in local mm."""
from check_water import a,p,near,triangles,keys,build,fcl
from water_pump import P,WALL,S,L,chamber,slab,pipe,ax,tube,sites,Path,np,json,Y
from linked_sweep import rot
from math import radians
from pump_outlet import branch,R,ROUTE
from water import GAL,load
from check_water import solid
from check_chain_lands import area

def discharge():
    # Inspect actual independent display volumes, including both block sockets.
    cores=load('dist/assets',['ez36-galleries','ez36-passages'])
    assert len(cores)==31
    paths={k:(solid(v,f),t['part']) for k,(v,f,t) in cores.items()}
    probe=branch(4.2)
    def clear(m):
        nearby=near(m)
        total=sum(abs((m^p(k)).volume()) for k in nearby)
        assert total<.001,(total,nearby)
        return round(total,7)
    off={k:abs((probe.translate([4,0,0])^p(k)).volume()) for k in [WALL,GAL]}
    assert min(off.values())>50
    report=dict(routeMM=ROUTE,estimatedRadiusMM=R,probeRadiusMM=4.2,obstructionMM3=clear(probe),
                offsetOverlapMM3=off,cores=len(paths),banks={})
    # Thin clearance slice behind the spindle, overlapping the bore probe.
    outline=chamber().offset(-.23)
    sample=slab(outline,-167.1,-165.25)
    assert abs((sample^probe).volume())>90
    report['lobe']=dict(xzMM=np.round(outline.to_polygons()[0],5).tolist(),
                        frontMM=-167.1,backMM=-165.25,obstructionMM3=clear(sample),
                        probeOverlapMM3=abs((sample^probe).volume()))
    coolant=['Jacket bridge','Parallel coolant jackets']
    for name,m in [('outlet',probe)]+[(name,pipe(4.2,ROUTE[-1],[s*87,-73,-142],[s*87,-73,-100]))
                                      for name,s in [('RH',-1),('LH',1)]]:
        overlaps={}
        for k,(v,label) in paths.items():
            volume=abs((v^m).volume())
            if label in coolant:overlaps[label]=volume
            else:assert volume<.001,(name,k,label,volume)
        assert overlaps['Jacket bridge']>350
        if name=='outlet':
            report['bridgeMM3']=overlaps['Jacket bridge']
            report['oilGapMM'],report['nearestOil']=min((m.min_gap(v,30),label) for v,label in paths.values() if label not in coolant)
            assert report['oilGapMM']>10
        else:
            assert overlaps['Parallel coolant jackets']>300
            joint=abs((probe^m).volume())
            assert joint>50
            report['banks'][name]=dict(probeOverlapMM3=joint,obstructionMM3=clear(m),jacketMM3=overlaps['Parallel coolant jackets'])
    return report

def check():
    pump=sorted(k for k in keys if k.startswith(P))
    assert len(pump)==11
    pairs=set()
    residual={}
    for k in pump:
        m=p(k)
        assert len(m.decompose())==1 and m.volume()>0
        for j in near(m):
            if j==k or (j,k) in pairs:continue
            pairs.add((k,j))
            if j.startswith(('ref.','structure.')):
                assert fcl.distance(triangles(k),triangles(j))>0
                continue
            v=abs((m^p(j)).volume())
            if v>.000001:residual[k+' / '+j]=round(v,7)
            assert v<.001,(k,j,v)
    body,gasket,bearing,seal,wheel=[P+k for k in ('body','gasket','bearing','seal','impeller')]
    seats=[(body,L),(gasket,L),(body,gasket),(seal,body),(bearing,body),(bearing,seal)]
    for i in range(1,7):
        screw=P+'bolt.'+str(i)
        seats.extend([(screw,body),(screw,WALL)])
    for k,j in seats:
        assert p(k).min_gap(p(j),1)<.0001,(k,j)
    # Check both sides of the entire compressed gasket, including the lobe.
    def section(k,y):return area(p(k).rotate((-90,0,0)),y)
    band=section(gasket,181.25)
    assert len(band.interiors)==3
    missing=[(band-section(k,y)).area for k,y in [(body,182.55),(L,180.95)]]
    displaced=abs((p(gasket).translate([1.5,0,0])^p(body)).volume())
    assert max(missing)<.001 and displaced>50,(missing,displaced)
    # Follow the inlet, pocket and new branch up to the jacket opening.
    x,z=ax
    route=[[x,-169,z],[x,-145,z],[x,-145,-156],[127,-145,-156]]
    def core(d):
        return (slab(chamber().offset(d),-180.95,-165+d)+pipe(8.4+d,*route)).trim_by_plane([-1,0,0],-122.7)
    bridge=pipe(7.47,[-87,-73,-106.06],[-87,-73,-142],[87,-73,-142],[87,-73,-106.06])
    band3=(core(1.3)+branch(R+1.3))-(core(.07)+branch(R+.07))-bridge
    guard=band3
    for k in [WALL,S,L,GAL]:guard-=p(k)
    assert abs(guard.volume())<.001
    # A displaced plate or missing land must fail even on a closed GLB.
    missingLand=(band3-p(WALL)-p(S)-p(GAL)).volume()
    assert missingLand>400
    shaft='tm.LH.water.shaft'
    drive=a[shaft][2]
    assert drive['rate']==a[wheel][2]['rate']==-1 and drive['orbit']==a[wheel][2]['orbit']=='water'
    origin=np.array([x,0,z])
    rotor=build({wheel:a[wheel][:2]})[0]
    axle=build({shaft:a[shaft][:2]})[0]
    # Check the mating ends separately. The timing model ends just before
    # the impeller journal to avoid two coincident faces across exports.
    seam=p(wheel).min_gap(p(shaft),1)
    assert .019<seam<.021
    targets={'journal':[bearing,seal],'housing':[body,gasket,L,WALL,S]}
    fixed={name:build({k:a[k][:2] for k in group})[0] for name,group in targets.items()}
    motion=[]
    for degree in range(721):
        r=rot(Y,radians(-degree))
        t=fcl.Transform(r,origin-r@origin)
        rotor.setTransform(t)
        axle.setTransform(t)
        d=[fcl.distance(rotor,other) for other in fixed.values()]
        d.append(fcl.distance(axle,fixed['housing']))
        assert min(d)>.012,(degree,d)
        motion.append([degree,*[round(v,6) for v in d]])
    negative=abs((p(wheel).translate([0,0,.35])^p(bearing)).volume())
    assert negative>1
    report=dict(scope='Installed preview, estimated geometry. Coolant discharge reconstructed. No flow, pressure, seal or service validation.',
        discharge=discharge(),source='CO-02659, CO-02377, Subaru 09-83-21R and 104-H6 figs 223-225, 232',installed=len(keys),parts=pump,candidates=len(pairs),
        seats=seats,residualMM3=residual,sealMM2=band.area,unsupportedMM2=missing,shiftedSealMM3=displaced,
        guardMM3=band3.volume(),missingMM3=abs(guard.volume()),withoutLandMM3=missingLand,
        shaftJoinMM=seam,offsetShaftMM3=negative,minimumMM=np.min(motion,axis=0)[1:].tolist(),
        columns=['crankDeg','journalMM','impellerToHousingMM','spindleToHousingMM'],sweep=motion)
    Path('dist/water-pump.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
    print(len(pairs),len(seats),band.area,missing,report['minimumMM'],len(motion))
if __name__=='__main__':check()
