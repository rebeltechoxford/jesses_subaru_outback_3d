"""EZ36D pressure-switch and upper-pan checks in local engine millimetres."""
import numpy as np
import fcl
from linked_sweep import build,rot
from passages import solid, bore, pipe, M

def verify_switch(parts,cores,ports):
    c='ez.centre.'
    exterior=[c+k for k in ('pressure.boss','pressure.port','oil.pressure.switch','pressure.connector','pressure.terminal')]
    assert parts[exterior[2]][2]['catalogue']=='25240KA040'
    probe={k:build({k:parts[k][:2]})[0] for k in exterior+[c+'timing.cover',c+'upper.pan.flange']}
    def gap(a,b):return max(0,fcl.distance(probe[c+a],probe[c+b]))
    assert gap('upper.pan.flange','pressure.boss')<.001
    assert min(gap(k[len(c):],'timing.cover') for k in exterior)>1
    body=[solid(*parts[k][:2]) for k in exterior]
    for i,a in enumerate(body):
        for j,b in enumerate(body[:i]):
            vol=(a^b).volume()
            assert vol<.005,(exterior[i],exterior[j],vol)
    assert gap('pressure.boss','oil.pressure.switch')<.001
    assert gap('pressure.connector','pressure.terminal')<.001
    # Pierced spade and continuous sensing bore.
    assert (body[4]^bore([-199.6,-166,-123.1],[-199.6,-166,-121.1],.94)).volume()<.0001
    assert all((m^bore([-171.45,-166,-119],[-131,-166,-119],.56,32)).volume()<.001 for m in body)
    wet={d['part']:solid(v,f) for v,f,d in cores.values() if d['section'] in ('pan','switch')}
    assert len(wet)==9
    before=wet['Front sensing rail']
    assert (before^wet['Bearing supply']).volume()<.001
    # The two front seats have to meet the SAME block crossover. A ring
    # near an unrelated pressure volume is insufficient. The display
    # cores stop at metal faces, leaving a nominal 0.06 mm flange gap.
    ends=[(-94,-164),(94,-164)]
    checks=[]
    for fluid,locations,names in [('pressure',ends,['Bearing supply','Front sensing rail']),
            ('return',[(-102,167),(102,167)],['RH drain','LH drain'])]:
        block=solid(*ports['flow.'+fluid][:2]).decompose()
        hits=[]
        for (x,y),label in zip(locations,names):
            pin=bore([x,y,-108],[x,y,-104],2.5,36)
            ids=[i for i,m in enumerate(block) if (m^pin).volume()>38]
            assert len(ids)==1 and (wet[label]^pin).volume()>37,(label,ids,(wet[label]^pin).volume())
            hits.append(ids[0])
            checks.append(label)
        assert (hits[0]==hits[1])==(fluid=='pressure'),hits
    # A chain of probes checks the exported cavities end to end, rather
    # than just the two seats. Allow 0.06 mm between pan and case faces.
    # Guide is the upstream portion rendered alongside the three switch cores.
    guide=[[-128,-152,-171],[-115,-152,-171],[-94,-164,-151],[-94,-164,-116],
           [-94,-164,-89],[-94,-177,-89],[94,-177,-89],[94,-164,-89],[94,-164,-113.5]]
    # Round the inside corner of the intersecting drillings. A centered
    # 1.8 mm radius ball at the square end would enter the casting.
    sense=guide[-1:]+[[93,-164.81818,-114.5],[91,-166.45455,-115.72727],[83,-173,-115],[-108.5,-173,-115]]
    port=sense[-1:]+[[-120,-173,-115],[-130,-166,-119],[-139,-166,-119],[-155,-166,-119]]
    chamber=[port[-1],[-171.4,-166,-119]]
    segments=[
        (wet['Bearing supply'],1.8,guide[:4]+[[-94,-164,-106.06]]),
        (solid(*ports['flow.pressure'][:2]),1.8,[[-94,-164,-106],*guide[4:8],[94,-164,-106]]),
        (wet['Front sensing rail'],1.4,[[94,-164,-106.06],*sense]),
        (wet['Switch port'],1.8,port),
        (wet['Sensing chamber'],.56,chamber)]
    missing=[]
    for volume,radius,path in segments:
        deficit=(pipe(radius,*path)-volume).volume()
        assert deficit<.002,(path,deficit)
        missing.append(round(deficit,6))
    for n,x in [(7,-94),(8,94)]:
        bridge=bore([x,-164,-108.5],[x,-164,-105.5],1.8)
        assert (bridge^solid(*parts['oil.ring.'+str(n)][:2])).volume()<.001
    gasket=solid(*parts['oil.panSeal'][:2])
    # The front edge is deliberately open between the two turned ends.
    assert (gasket^M.cube([275,14,3],True).translate([0,-176,-106])).volume()<.001
    for x in [-152,154]:
        assert (gasket^bore([x,-174.2,-107],[x,-174.2,-105],.7)).volume()>.9
    # Each open return must extend into the bowl, below the lower-pan lip.
    # Check all the projected ports from the actual exported path vertices.
    for side,s in [('LH',1),('RH',-1)]:
        path=wet[side+' drain']
        assert path.bounding_box()[2]<-216
        assert (path^bore([s*24,40,-217],[s*24,40,-214],1.5)).volume()>16
        assert (path^solid(*parts['oil.bed.'+side][:2])).volume()<.001
    # A manual contact stroke only. Clamp the membrane's outside edge.
    disk=solid(*parts['oil.switch.contact'][:2])
    v,f=parts['oil.switch.diaphragm'][:2]
    rad=np.linalg.norm(v[:,1:]+[166,119],axis=1)
    flex=np.clip((7.4-rad)/3.4,0,1)
    assert min(flex)<.001 and max(flex)>.999
    sv,sf=parts['oil.switch.spring'][:2]
    phase=np.arctan2(sv[:,2]+119,sv[:,1]+166)/(2*np.pi)
    turn=(phase+np.rint((sv[:,0]+176.68)/1.32-phase))/3
    assert min(turn)>-.0001 and max(turn)<1.0001
    assert abs(disk.bounding_box()[3]+171.95)<.001
    assert abs(wet['Sensing chamber'].bounding_box()[0]-min(v[:,0])-.45)<.001
    poses=np.linspace(0,.65,27)
    for stroke in poses:
        p=v.copy()
        p[:,0]-=stroke*flex
        q=sv.copy()
        q[:,0]-=stroke*turn
        moving=[disk.translate([-stroke,0,0]),solid(p,f),solid(q,sf)]
        for i,a in enumerate(moving):
            for b in body[2:]+moving[:i]:
                assert (a^b).volume()<.001,(stroke,i,(a^b).volume())
        assert abs(moving[2].bounding_box()[0]+176.95)<.001
        assert abs(moving[2].bounding_box()[3]-moving[0].bounding_box()[0])<.001
        assert abs(moving[0].bounding_box()[3]-moving[1].bounding_box()[0])<.001
    # Sweep the cartridge out along the provisional thread, then
    # straight outboard. Exclude the mating tap and the absent harness.
    moving=set(exterior[2:])|{k for k in parts if k.startswith('oil.switch.')}
    origin=np.array([-164,-166,-119])
    assy=build({k:(parts[k][0]-origin,parts[k][1]) for k in sorted(moving)})[0]
    nearby=build({k:(v,f) for k,(v,f,_) in parts.items()
                  if k not in moving and k!=exterior[0] and
                  (v.min(0)<origin+[20,25,25]).all() and
                  (v.max(0)>origin-[95,25,25]).all()})
    turns=np.arange(289)/24
    distances=np.r_[turns*25.4/28,np.linspace(12,45,34)]
    def sweep(offset):
        for x in distances:
            R=rot([1,0,0],-2*np.pi*min(x*28/25.4,12))
            rise=offset*np.clip((x-15)/15,0,1)
            assy.setTransform(fcl.Transform(R,origin+[-x,0,rise]))
            res=fcl.DistanceResult()
            clearance=fcl.distance(assy,nearby[0],fcl.DistanceRequest(),res)
            yield clearance,nearby[2][np.searchsorted(nearby[1],res.b2,side='right')],x
    hits=[(key,float(x)) for clearance,key,x in sweep(0) if clearance<=0]
    gaps=list(sweep(5))
    least,key,at=min(gaps)
    print('Switch sweep',hits[:1],least,key,at)
    assert least>0,(key,at,least)
    gap=fcl.distance(*[build({label:(v,f)})[0] for v,f,d in cores.values()
                       for label in [d['part']] if label in ('Front sensing rail','Bearing supply')])
    assert gap>0
    return dict(removal=dict(poses=len(gaps),minimumMM=round(least,4),atMM=round(float(at),4),neighbor=key,
        straightHits=hits,offsetMM=5,
        method='12 turns in 15 degree steps using estimated pitch, then to 45 mm. Raise 5 mm between 15 and 30 mm on the offset path. Engine only. Mating threads, wiring and tool access excluded.'),
        guideMM=guide,probeRadiiMM=[row[1] for row in segments],probeDeficitsMM3=missing,feedToSupplyMM=round(gap,4),poses=len(poses),contactTravelMM=.65,registered=checks,freeExits=2,bladeHoleProbeMM=1.88,
        panPassages=5,openReturns=2,portProbeMM=1.12,commonBlockCrossover=True,
        method='Geometric probes on the reconstructed assembly. The proposed LH feed and contact stroke are not factory measurements.')
