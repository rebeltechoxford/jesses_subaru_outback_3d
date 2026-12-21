"""CO-02420 minimum-lift study. Use the installed millimetre meshes, not CAD inputs."""
from check_water import T,X,a,keys,near,p,solid,np,Path,json
from water import circle,bore,pipe,WALL
from itertools import combinations

def wire_at(v,lift):
    # Match cooler-study.js. Recover fractional turn on the cold helix.
    x,y,z=v.T
    phase=np.arctan2(z+156,y+145)/(2*np.pi)
    turns=phase+np.round((x-139)/4.4-phase)
    out=v.copy()
    out[:,0]-=lift*np.clip(turns/5,0,1)
    return out

def pose(lift):
    v,f,_=a[T+'spring']
    return {T+'spring':solid(wire_at(v,lift),f),
            **{T+k:p(T+k).translate(-X*lift) for k in ('capsule','poppet')}}

def passages(cold,opened):
    # A continuous 2.7 mm diameter gauge threads the lifted poppet edge.
    # The full path continues through the new pump inlet.
    def obstruction(gauge,moving):
        blocked={}
        for k in near(gauge):
            v=abs((gauge^moving.get(k,p(k))).volume())
            if v>.00001:blocked[k]=round(v,6)
        return blocked
    route=[[176,-145,-168],[159,-145,-168],[159,-145,-175.5],[145,-145,-175.5]]
    gauge=pipe(1.35,*route)
    shut=obstruction(gauge,cold)
    clear=obstruction(gauge,opened)
    assert set(shut)=={T+'poppet'} and shut[T+'poppet']>10 and not clear,(shut,clear)
    lo,hi=np.array(p('tm.LH.water.shaft').bounding_box()).reshape(2,3)
    x,_,z=(lo+hi)/2
    # Recheck the former blind web, stopping the 6 mm gauge just
    # upstream of the impeller. A smaller path passes the cage rim.
    link=[[128,-145,-156],[x,-145,-156],[x,-145,z],[x,-166,z]]
    blocked=obstruction(pipe(3,*link),opened)
    assert not blocked,blocked
    full=route+[[143,-145,-175.5],[143,-145,-177],[126,-145,-177],[126,-145,-156]]+link[1:]
    # Extend across the front of the boss into the side lobe, on the
    # chamber side of the new rear wall at Y=-165.
    full.extend([[x-16,-166,z+16],[x-16,-170,z+16]])
    clearFull=obstruction(pipe(.49,*full),opened)
    closedFull=obstruction(pipe(.49,*full),cold)
    assert not clearFull and set(closedFull)=={T+'poppet'},(clearFull,closedFull)
    return dict(throughValve=dict(pathMM=route,radiusMM=1.35,coldMM3=shut,at9MM3=clear),
        pumpStudy=dict(trialPathMM=link,radiusMM=3,blockedMM3=blocked,
            inletMM=full,gaugeRadiusMM=.49,coldMM3=closedFull,at9MM3=clearFull,
            pending='Check actual sizes, heater return and discharge to the water jacket.'))

def check():
    states=[]
    # Broad phase over the union of the entire stroke and static installed scene.
    # Keep touching faces as candidates even at the end points.
    cold=pose(0)
    moving=set(cold)
    pairs=set(combinations(sorted(moving),2))
    for k,m in cold.items():
        bounds=(m+m.translate(-9*X)).hull()
        targets=set(near(bounds))|{T+j for j in ('flange','cage','bridge','seat','stem','jiggle.pin')}
        pairs.update((k,j) for j in targets-moving)
    fixed={j:p(j) for _,j in pairs if j not in moving}
    for lift in np.arange(37)*.25:
        q=pose(lift)
        for k,m in q.items():
            assert len(m.decompose())==1 and m.volume()>0,(lift,k)
        q.update(fixed)
        def gap(k,j):return q[T+k].min_gap(q[T+j],25)
        worst=max((abs((q[k]^q[j]).volume()),k,j) for k,j in sorted(pairs))
        assert worst[0]<.001,(lift,worst)
        contacts=[gap('spring',j) for j in ('cage','poppet')]+[gap('poppet','capsule')]
        assert max(contacts)<.0001,(lift,contacts)
        seat=gap('poppet','flange')
        assert abs(seat-lift)<.0001,(lift,seat)
        guide=gap('capsule','cage')
        rod=gap('capsule','stem')
        end=gap('capsule','seat')
        assert guide>.64 and .099<rod<.101 and end>5.99,(lift,guide,rod,end)
        engagement=q[T+'capsule'].bounding_box()[3]-q[T+'stem'].bounding_box()[0]
        assert engagement>=5.999 and gap('spring','capsule')>1.95
        # Bound the space between adjacent turns using the actual wire vertices.
        x,y,z=wire_at(a[T+'spring'][0],lift).T
        pitch=(22-lift)/5
        phase=np.arctan2(z+156,y+145)/(2*np.pi)
        error=(x-139)/pitch-phase
        band=pitch*(1-np.ptp(error-np.round(error)))
        assert band>.54,(lift,band)
        states.append(dict(liftMM=float(lift),faceGapMM=round(seat,6),guideMM=round(guide,6),
            stemGapMM=round(rod,6),engagedMM=round(engagement,6),axialTurnGapMM=round(band,6),
            chamberMM=round(end,6),largestContactGapMM=round(max(contacts),7),maxOverlapMM3=round(worst[0],8)))
    # Negative controls. Restore the old 8 mm ID web and offset the spindle.
    old=circle(136,-145,-156,138,6.65)-circle(135,-145,-156,139,4)
    trapped=abs((q[T+'capsule']^old).volume())
    offset=abs((q[T+'capsule']^p(T+'stem').translate([0,.5,0])).volume())
    assert trapped>120 and offset>5
    report=dict(scope='Section study of minimum travel. Estimated fit, no thermal curve, pressure or flow validation.',
      drawing='2010 H6 CO-02613 / CO-02420',openingC=[80,84],minimumLiftAt95C_MM=9,
      **passages(cold,q),installed=len(keys),pairs=sorted(pairs),states=states,oldWebMM3=round(trapped,4),offsetStemMM3=round(offset,4))
    Path('dist/thermostat-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
    print(len(states),len(pairs),states[-1],trapped,offset)
if __name__=='__main__':check()
