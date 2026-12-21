"""ATF line fit in vehicle millimetres. Estimated motion, no hydraulic claims."""
from atf import P,BELL,BARREL,FRAME,route,points,solid,bore,Path,np,json,X,Y,Z,trimesh
from engine_motion import build,load,rot,norm,radians,nearest
from functools import lru_cache
import fcl

ref=json.loads(Path('dist/engine-mounts.json').read_text())
crank,pivot,tail=[np.array(ref[key]) for key in ('crankMM','pinMM','tailMM')]
axes={'crank':(crank,Y),'support':(pivot,(tail-pivot)/norm(tail-pivot))}
def moving(v,c,R):return (v-c)@R.T+c
def influence(v,p):
    # Project onto the actual curved reference centre line. Leave straight
    # collars rigid and blend just the hose wall between the two collars.
    from scipy.spatial import cKDTree
    arc=np.r_[0.,np.cumsum(norm(np.diff(p,axis=0),axis=1))]
    pos=np.linspace(0,arc[-1],3001)
    dense=np.column_stack([np.interp(pos,arc,q) for q in p.T])
    t=np.clip((pos[cKDTree(dense).query(v)[1]]-11)/(arc[-1]-22),0,1)
    return (t*t*(3-2*t))[:,None]

class Lines:
    def __init__(self,vehicle):
        self.data={k:v for k,v in vehicle.items() if k.startswith(P)}
        assert len(self.data)==34
        self.weights={}
        for k,(v,f,m) in self.data.items():
            if m['atfRole']=='Flex':
                self.weights[k]=influence(v,route(4+m['atfCircuit']))
    def pose(self,label,theta):
        c,axis=axes[label]
        R=rot(axis,radians(theta))
        mesh={}
        for k,(v,f,m) in self.data.items():
            if m['atfRole']=='Case elbow':v=moving(v,c,R)
            elif k in self.weights:v=v+self.weights[k]*(moving(v,c,R)-v)
            mesh[k]=(v,f)
        return mesh
    def change(self,label,theta):
        c,axis=axes[label]
        R=rot(axis,radians(theta))
        changes=[]
        for i in [4,5]:
            p=route(i)
            u=p+influence(p,p)*(moving(p,c,R)-p)
            changes.append(round(norm(np.diff(u,axis=0),axis=1).sum()-norm(np.diff(p,axis=0),axis=1).sum(),4))
        return changes

def sensitivity(engine,vehicle):
    # Both tests use exactly the same poses and all installed engine solids.
    # The first holds every part fixed for comparison with the original pair.
    # The second holds the pipe on the rail and moves the gearbox with the engine.
    lines=Lines(vehicle)
    fixed=build(lines.pose('crank',0))
    rows=[]
    for label,(c,axis) in axes.items():
        for deg in np.linspace(-3,3,25):
            R=rot(axis,radians(deg))
            engine[0].setTransform(fcl.Transform(R,c-R@c))
            held=nearest(fixed,engine)
            moved=lines.pose(label,deg)
            live=nearest(build(moved),engine)
            for q in [held,live]:
                assert q['mm']>0,(label,deg,q)
            if deg==0:assert abs(live['mm']-held['mm'])<.0001
            def pair(q):
                return dict(tube=q['engine'],part=q['fixed'],mm=q['mm'])
            rows.append(dict(axis=label,angle=deg,hits=held['contacts'],nearestClearPair=pair(held),
                             flexPair=pair(live),estimatedHoseLengthChangeMM=lines.change(label,deg)))
    print('ATF screen',len(rows),min(r['nearestClearPair']['mm'] for r in rows),min(r['flexPair']['mm'] for r in rows))
    return dict(assumption='Vehicle frame. All 34 line parts held fixed, then the gearbox follows engine roll and both rear hoses blend from their frame ends. Estimated motion only.',
                affectedPoses=sum(bool(r['hits']) for r in rows),samples=rows)

def installed():
    from check_installed_access import assembly,ENGINE
    a={k:(v+crank,f,d) for k,(v,f,d) in assembly().items()}
    assert len(a)==8404
    return a

def static(a):
    keys=list(a)
    lo=np.array([a[k][0].min(0) for k in keys])
    hi=np.array([a[k][0].max(0) for k in keys])
    @lru_cache(None)
    def shape(k):return build({k:a[k][:2]})[0]
    @lru_cache(None)
    def volume(k):return solid(*a[k][:2])
    pairs=set()
    attached=[]
    largest=0
    for k,(v,f,m) in Lines(a).data.items():
        assert len(volume(k).decompose())==1
        for i in np.flatnonzero(((lo<v.max(0)+.01)&(hi>v.min(0)-.01)).all(axis=1)):
            j=keys[i]
            if k==j or (j,k) in pairs:continue
            pairs.add((k,j))
            gap=fcl.distance(shape(k),shape(j))
            if j.startswith(('ref.','structure.')):
                assert gap>0,(k,j,gap)
            else:
                residue=abs((volume(k)^volume(j)).volume())
                largest=max(residue,largest)
                assert residue<.01,(k,j,residue)
            if gap<.002:attached.append([k,j])
    # Every component must be supported and every connection must exist.
    def need(k,j):
        assert [k,j] in attached or [j,k] in attached,(k,j)
    probes=[]
    for i,(port,case,line) in enumerate([('p07.RH.atf',BELL,'supply'),('p07.LH.atf',BARREL,'return')]):
        s=str(i)
        path=[port,P+'Radiator.hose.'+s,P+'ATF.cooler.'+line,P+'Transmission.hose.'+s,
              P+'ATF.case.elbow.'+s,P+'Seal.washer.'+s+'0',P+'Case.pad.'+s,case]
        for k,j in zip(path,path[1:]):need(k,j)
        for j in range(3):
            tab=P+'Rail.bracket.'+str(j)
            need(path[2],tab)
            need(tab,FRAME)
            need(tab,P+'Rail.bolt.'+str(j))
        need(path[4],P+'Seal.washer.'+s+'1')
        need(P+'Union.screw.'+s,P+'Seal.washer.'+s+'1')
        for k in range(4):
            pos=np.array(points()[i+2*k][0])
            direction=Y if k<2 else -X
            probe=bore(pos-direction*3,pos+direction*3,3.6,48)
            pair=path[k:k+2]
            lost=sum(abs((volume(j)^probe).volume()) for j in pair)
            offset=sum(abs((volume(j)^probe.translate(4*Z)).volume()) for j in pair)
            assert lost<.001 and offset>1,(pair,lost,offset)
            probes.append(dict(joint=pair,center=pos.tolist(),obstructionMM3=round(lost,6),offsetMM3=round(offset,5)))
    assert all(any(k in row for row in attached) for k in Lines(a).data)
    print('Static',len(pairs),largest,len(attached),len(probes))
    return dict(installation=len(keys),candidates=len(pairs),maxResidueMM3=round(largest,7),joints=attached,probes=probes)

def rolling_neighbors(a,lines):
    # Side clearance to the pressure line, starter, level guide, harness,
    # strut and other surrounding parts. Conservatively hold accessories fixed.
    # Case-side hardware that travels with the box keeps its static registration.
    targets={k:(v,f) for k,(v,f,d) in a.items() if
        (v.max(0)>[45,-83,360]).all() and (v.min(0)<[379,235,691]).all()
        and not k.startswith((P,'ez.','tm.','ezi.','oil.','vt.','p10.Case.'))}
    obstacle=build(targets)
    rows=[]
    for label in axes:
        for theta in np.linspace(-3,3,25):
            moved=lines.pose(label,theta)
            flex=build({k:v for k,v in moved.items() if a[k][2]['atfRole'] in ['Flex','Case elbow']})
            other=nearest(flex,obstacle)
            assert other['mm']>0,other
            pair=[build({k:v for k,v in moved.items() if a[k][2].get('atfCircuit')==i}) for i in [0,1]]
            both=nearest(*pair)
            assert both['mm']>0,both
            rows.append(dict(axis=label,angle=theta,nearby=other,between=both))
    return {k:min(rows,key=lambda r:r[k]['mm']) for k in ['nearby','between']}

def corners(a,lines):
    from engine_motion import current_structure,corner_sweep,ANGLES,minima,ASSETS
    body=current_structure(ASSETS)
    hydraulic=load(ASSETS,['abs'])
    out={}
    for label in axes:
        poses={deg:lines.pose(label,deg) for deg in ANGLES}
        rows=[r for side in ('LH','RH') for r in corner_sweep(side,None,lines.data,body,hydraulic,crank,pose_meshes=poses)]
        result=minima(rows)
        print(label,result,flush=True)
        assert result['poses']==3640 and not result['contactPoses'] and min(result['flex'],result['spin'])>0
        out[label]=dict(**result,states=[dict(degrees=d,**minima([r for r in rows if r['degrees']==d])) for d in ANGLES])
    return out

if __name__=='__main__':
    a=installed()
    report=static(a)
    lines=Lines(a)
    report['scope']='Estimated 5AT interfaces. Dry contacts, no pressure, service, stretch or fatigue approval.'
    report['neighbors']=rolling_neighbors(a,lines)
    print('Nearby',report['neighbors'],flush=True)
    report['wheels']=corners(a,lines)
    Path('dist/atf-fit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
