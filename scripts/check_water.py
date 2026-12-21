"""Verify water fittings in the installed EZ36. Static geometry in mm.
Non-solid sheet references use a triangle test rather than boolean volume.
"""
from water import C,K,LH,N,T,PAD,WALL,GAL,EDGE,COVER,CLIP,SUP,RET,X,Y,Z,bore,pipe,solid,load,np,json,Path,lru_cache
from check_installed_access import assembly
from linked_sweep import build
import fcl
a=assembly()
assert len(a)==8378
@lru_cache(None)
def p(k):return solid(*a[k][:2])
@lru_cache(None)
def triangles(k):return build({k:a[k][:2]})[0]
keys=list(a)
lo=np.array([a[k][0].min(0) for k in keys])
hi=np.array([a[k][0].max(0) for k in keys])
def near(m):
    start,end=np.array(m.bounding_box()).reshape(2,3)
    return [keys[i] for i in np.flatnonzero(np.all((hi>start+.0001)&(lo<end-.0001),axis=1))]
parts=[WALL,GAL,PAD,EDGE,N,C+'radiator.bead',K,SUP,RET,LH]+[k for k in keys if
       k.startswith((CLIP,T,C+'pipe.mount.',C+'pipe.clamp.',C+'pipe.foot.'))]
"""Check the effect of holding both provisional ATF tubes fixed during engine roll."""
def sensitivity():
    from engine_motion import rot,radians,norm
    ref=json.loads(Path('dist/engine-mounts.json').read_text())
    crank,pivot,tail=[np.array(ref[key]) for key in ('crankMM','pinMM','tailMM')]
    axis=(tail-pivot)/norm(tail-pivot)
    hoses=[k for k in keys if k.startswith('p10.ATF.centre.ATF.cooler.')]
    assert len(hoses)==2
    results=[]
    for label,ax,c in [('crank',np.array([0.,1.,0.]),np.zeros(3)),('support',axis,pivot-crank)]:
        for deg in np.linspace(-3,3,25):
            R=rot(ax,radians(deg))
            # Use inverse motion of the lines to check against stationary engine geometry.
            nearest=None
            hits=[]
            for k in hoses:
                v,f,d=a[k]
                moved=(v-c)@R+c
                tube=build({k:(moved,f)})[0]
                for i in np.flatnonzero(((lo<moved.max(0)+35)&(hi>moved.min(0)-35)).all(axis=1)):
                    j=keys[i]
                    if not j.startswith(('ez.','tm.','ezi.','oil.','vt.')):continue
                    result=fcl.DistanceResult()
                    gap=fcl.distance(tube,triangles(j),fcl.DistanceRequest(enable_nearest_points=True),result)
                    if gap<=0:hits.append([k,j])
                    elif not nearest or nearest['mm']>gap:nearest=dict(tube=k,part=j,mm=round(gap,6))
            results.append(dict(axis=label,angle=deg,hits=hits,nearestClearPair=nearest))
    for label in ('crank','support'):
        d={}
        for r in results:
            if r['axis']==label:
                for x,y in r['hits']:d.setdefault(y,[]).append(float(r['angle']))
        print(label,[(k,min(v),max(v),len(v)) for k,v in d.items()])
    assert len(results)==50 and not any(r['hits'] for r in results if r['angle']==0)
    return dict(assumption='Hold the existing two ATF route proxies fixed. No flexible hose response. Angles are illustrative. Open sensitivity study, not an acceptance pass.',
        affectedPoses=sum(bool(r['hits']) for r in results),samples=results)

def check():
    assert len(parts)==39
    pairs=set()
    residual={}
    for k in parts:
        pieces=p(k).decompose()
        assert len(pieces)==1 and pieces[0].volume()>0,(k,len(pieces))
        for j in near(p(k)):
            if j==k or (j,k) in pairs:continue
            pairs.add((k,j))
            if j.startswith(('ref.','structure.')):
                assert fcl.distance(triangles(k),triangles(j))>0,(k,j)
                continue
            v=abs((p(k)^p(j)).volume())
            if v>.00001:residual[k+' / '+j]=round(v,7)
            # Allow only float export residue on the large mating faces.
            limit=.02 if {k,j}.intersection([WALL,GAL,PAD,EDGE]) else .001
            assert v<limit,(k,j,v)
    joints=[(RET,WALL),(RET,'oil.nipple.1'),(SUP,'oil.nipple.0'),(SUP,K),(LH,K),
            (LH,T+'seat'),(N,T+'housing'),(N,C+'radiator.bead'),(T+'seat',WALL)]
    joints.extend((k,CLIP+str(i)) for i,k in enumerate([RET,RET,SUP,SUP,LH,LH]))
    for i in ['0','1']:
        strap,foot,bolt=[C+'pipe.'+k+'.'+i for k in ('clamp','foot','mount')]
        joints.extend([(strap,K),(strap,foot),(foot,COVER),(bolt,foot),(bolt,COVER),
                       (T+i+'.hex',T+i+'.seat'),(T+i+'.seat',T+'ear.'+i),(T+'ear.'+i,T+'seat')])
    for k,j in [('gasket','seat'),('gasket','housing'),('flange','gasket'),('poppet','flange'),
                ('spring','poppet'),('spring','cage'),('cage','flange'),('capsule','poppet'),
                ('stem','capsule'),('stem','bridge'),('bridge','housing'),('flange','jiggle.pin')]:
        joints.append((T+k,T+j))
    for k,j in joints:
        gap=p(k).min_gap(p(j),3)
        assert gap<.0001,(k,j,gap)
    # Nonzero probes pass each joint and stop within the corresponding
    # receiver. Offset probes must encounter metal or hose wall.
    probes={}
    def test(name,tool,shift,targets):
        inside=sum(abs((tool^p(k)).volume()) for k in targets)
        off=sum(abs((tool.translate(shift)^p(k)).volume()) for k in targets)
        print(name,inside,off)
        assert inside<.001 and off>1,(name,inside,off)
        probes[name]=dict(obstructionMM3=round(inside,6),offsetMM3=round(off,4),targets=targets)
    inlet=np.array([-197.25,-132.,-186.])
    u=np.array([0.,11.,-38.])/np.hypot(11,38)
    test('aft nipple',bore(inlet+18*u,inlet+26*u,3),5*X,[RET,'oil.nipple.1'])
    test('front nipple',bore([-197.25,-190,-164],[-197.25,-198,-164],3),5*X,[SUP,'oil.nipple.0'])
    test('transverse pipe',bore([-119,-248,-165],[102,-248,-165],4),5*Y,[SUP,K,LH])
    test('thermostat branch',bore([151,-126,-206],[151,-126,-159],3.8,48),5*X,[LH,T+'seat',WALL])
    branch=pipe(3.5,[-87,-73,-142],[-137,-99,-163],[-160,-99,-163])
    test('aft branch',branch,5*Z,[RET,WALL,GAL,PAD])
    for v,f,t in load('dist/assets',['ez36-galleries']).values():
        overlap=abs((branch^solid(v,f)).volume())
        if t['part']=='Jacket bridge':
            jacket=round(overlap,4)
            assert jacket>100
        else:assert overlap<.001,t['part']
    clearances={}
    for k in (RET,SUP,LH,N,K):
        for j in [COVER,'p10.ATF.centre.ATF.cooler.supply','p10.ATF.centre.ATF.cooler.return']:
            gap=fcl.distance(triangles(k),triangles(j))
            assert gap>.05,(k,j,gap)
            clearances[k+' / '+j]=round(gap,5)
    print(len(pairs),len(joints),jacket,min(clearances.values()))
    report=dict(scope='Installed cold preview. Rigid nominal contacts only. Ports and bends estimated. No pressure, leak, flow or service approval.',
        installed=len(keys),checked=parts,candidates=len(pairs),residualMM3=residual,contacts=joints,
        gauges=probes,jacketIntersectionMM3=jacket,gapsMM=clearances,
        fixedATF=sensitivity(),
        pending='Confirm hose bend radii and seats, bracket fasteners, thermostat dimensions and hot travel, chamber to pump and radiator connections.')
    Path('dist/water-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
if __name__=='__main__':check()
