"""CO-02659. Screen the registered return line independently from the source solids."""
from check_water import a,keys,p,near,triangles,fcl,build
from return_pipe import X,Y,bore,C,H,P,B,S,A,U,WALL,curves,load,json,Path,np,pipe,solid
from check_atf import axes,crank,rot,radians
from check_installed_access import closest
from check_thermostat import pose

def tool_checks():
    # Local seating and open approach are different questions. Model two
    # outside radii, suppressing only the fastener engaged by the gauge.
    trials={}
    for i,(q,u) in enumerate([([150,94,-134],X),([215,200,36],Y)]):
        def screen(radius,length):
            m=bore(q+4.8*u,q+length*u,radius,48)
            return sorted(j for j in near(m) if j!=P+'mount.'+str(i) and abs((m^p(j)).volume())>.001)
        local=screen(7.4,20)
        wide=screen(8.5,20)
        approach=screen(7.4,115)
        assert not local and P+'tab.'+str(i) in wide
        assert any(k.startswith(('h6.LH.' if i==0 else 'p11.')) for k in approach)
        bolt=p(P+'mount.'+str(i))
        travel=[]
        for mm in np.arange(0,15.1,.5):
            m=bolt.translate(mm*u)
            blocked=[j for j in near(m) if j!=P+'mount.'+str(i) and abs((m^p(j)).volume())>.001]
            if blocked: travel.append([float(mm),blocked])
        trials['front' if not i else 'rear']=dict(local7_4mm=local,local8_5mm=wide,
            straight7_4mm=approach,fastenerTravelBlocked=travel)
    return trials

def check():
    ids=sorted(k for k in a if k.startswith(C+'heater.'))
    assert len(ids)==11
    pairs=set()
    worst=0
    for k in ids:
        m=p(k)
        assert len(m.decompose())==1 and m.volume()>0
        for j in near(m):
            if j==k or (j,k) in pairs:continue
            pairs.add((k,j))
            if j.startswith(('structure.','ref.')):
                assert fcl.distance(triangles(k),triangles(j))>0
                continue
            v=abs((m^p(j)).volume())
            worst=max(worst,v)
            assert v<.001,(k,j,v)
    joints=[(H,B),(H,'p07.LH.heater'),(H,P+'jumper'),(S,P+'jumper')]
    for i,host in enumerate([WALL,'ez.LH.cylinder.head']):
        tab,pad,bolt,clip=[P+k+'.'+str(i) for k in ['tab','pad','mount','clamp']]
        joints.extend([(clip,P+'jumper'),(pad,host),(tab,pad),(tab,H),(bolt,tab)])
    gaps={k+' / '+j:round(p(k).min_gap(p(j),1),6) for k,j in joints}
    assert max(gaps.values())<.01,gaps
    # The original shortcut from the hot outlet no longer exists.
    assert p(H).min_gap(p(C+'water.outlet'),100)>20
    jumper,tube=curves()
    line=[[145,-129,-165],A]+jumper[:-1]+tube[1:]+[[147,272,128]]
    link=[A+12*U,A,[145,-129,-165],[144,-128.2,-168.6],[127,-128.2,-168.6],[127,-145,-165],[126,-145,-156],[99,-145,-156],[99,-145,-162.8873],[99,-166,-162.8873]]
    gauge=pipe(4,*line)
    bypass=pipe(.49,*link)
    def obstruction(m):
        blocked={}
        for k in near(m):
            if k.startswith(('ref.','structure.')):continue
            v=abs((m^p(k)).volume())
            if v>.00001:blocked[k]=round(v,6)
        assert not blocked,blocked
    obstruction(gauge)
    obstruction(bypass)
    assert (gauge^bypass).volume()>5
    offset=abs((gauge.translate([5,0,0])^p(H)).volume())
    assert offset>100
    motion=[]
    for lift in np.linspace(0,9,37):
        residue=sum(abs((bypass^m).volume()) for m in pose(lift).values())
        assert residue<.001,(lift,residue)
        motion.append(round(residue,6))
    cores=load('dist/assets',['ez36-galleries','ez36-passages'])
    assert len(cores)==31
    for k,(v,f,d) in cores.items():
        if d['part'] in ('Jacket bridge','Parallel coolant jackets'):continue
        m=solid(v,f)
        assert abs((gauge^m).volume())+abs((bypass^m).volume())<.001,k
    def radius(pts):
        dv=np.diff(pts,axis=0)
        u=dv/np.linalg.norm(dv,axis=1)[:,None]
        chord=np.linalg.norm(dv[:-1]+dv[1:],axis=1)
        return round(float(min(chord/np.maximum(1.e-10,2*np.linalg.norm(np.cross(u[:-1],u[1:]),axis=1)))),4)
    bend=[radius(pts) for pts in [jumper,tube]]
    assert min(bend)>20
    groups=dict(steering=('p06.lines.',),hvac=('p12.',),atf=('p10.ATF.',),
                exhaust=('h6.',),cooler=(C+'cooler.',),starter=('p11.electrical.starter.',),
                emissions=('p08.emissions.',))
    # Conservative bound with surrounding systems held fixed, plus static
    # co-moving results. No claim about the ability of the heater hose to flex.
    body=build({k:a[k][:2] for k in ids})[0]
    clearance={}
    for group,prefix in groups.items():
        target=build({k:a[k][:2] for k in keys if k.startswith(prefix)})
        for axis,(origin,u) in axes.items():
            pivot=origin-crank
            rows=[]
            for angle in np.linspace(-3,3,25):
                r=rot(u,radians(angle))
                body.setTransform(fcl.Transform(r,pivot-r@pivot))
                gap,k=closest(body,target)
                rows.append([float(angle),gap,k])
            assert rows[12][1]>0,(group,rows[12])
            clearance[group+'.'+axis]=dict(static=rows[12],minimum=min(rows,key=lambda row:row[1]),
                                           contactDegrees=[row[0] for row in rows if row[1]<=0])
    assert all(t['minimum'][1]>1.5 and not t['contactDegrees'] for t in clearance.values())
    report=dict(tools=tool_checks(),scope="Estimated CO-02659 cold fit. Bypass gauge is geometric only. Two 25-pose rigid roll trials per group, with surroundings held fixed.",
        installed=len(keys),parts=ids,staticPairs=len(pairs),worstMM3=round(worst,8),seatsMM=gaps,
        boreProbeMM=4,offsetOverlapMM3=round(offset,3),bypassProbeMM=.49,bypassMM3=motion,
        hoseAndPipeBendMM=bend,clearance=clearance,
        hosePathMM=np.round(jumper,5).tolist(),pipePathMM=np.round(tube,5).tolist())
    print(len(pairs),worst,max(gaps.values()),bend)
    for k,v in clearance.items():print(k,v['static'][1],v['minimum'],len(v['contactDegrees']))
    Path('dist/heater-return.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
if __name__=='__main__':check()
