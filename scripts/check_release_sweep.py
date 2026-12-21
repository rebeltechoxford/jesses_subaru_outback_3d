"""Full coupled wheel sweeps with the proposed throttle and revised boot, E57, purge and coolant hardware."""
from engine_motion import ASSETS,load,build,current_structure,corner_sweep,minima,Path,json
from check_atf import axes,crank
import hashlib,sys
from engine_motion import np,V,norm,at,report,matrix,rot,radians,ANGLES

def spin_certificate(parts,side,origin,axis):
    # A global X projection straddles the elevated airbox cuff and the tire.
    # Partition whole triangles. Require positive vertical separation for the
    # outboard boot faces AND lateral separation for all remaining geometry.
    sign=1 if side=='LH' else -1
    center=V(sign*775,0,350.9)
    wheel=np.concatenate([v for n,(v,f,m) in body.items() if '.front.'+side+'.' in n and
        (m.get('layer')=='wheel' or m.get('part')=='sensor')])-center
    radius=norm(wheel[:,1:],axis=1).max()
    lo,hi=wheel[:,0].min(),wheel[:,0].max()
    low=[];high=[];nfaces=0
    for k,(v,f,_) in parts.items():
        if not k.startswith('p08.intake.'):
            low.append(v)
            continue
        outside=(v[f,0].min(1)<-310)
        high.append(v[f[outside]].reshape(-1,3))
        low.append(v[f[~outside]].reshape(-1,3))
        nfaces+=int(outside.sum())
    high=np.concatenate(high)
    low=np.concatenate(low)
    heights={}
    for deg in ANGLES:
        r=rot(axis,radians(deg))
        delta=origin+r@(crank-origin)
        heights[deg]=((high@r[2]+delta[2]).min(),(sign*(low@r[0]+delta[0])).max())
    z=[];x=[]
    for sample in report[side]['front']['samples']:
        h=matrix(sample)['hub']
        edge=sign*at(h,center)[0]+min(sign*h[0,0]*lo,sign*h[0,0]*hi)-radius*norm(h[0,1:3])
        top=at(h,center)[2]+max(h[2,0]*lo,h[2,0]*hi)+radius*norm(h[2,1:3])
        for bottom,inner in heights.values():
            z.append(float(bottom-top))
            x.append(float(edge-inner))
    assert len(x)==len(z)==1820 and nfaces>0
    return dict(poses=len(x),outboardFaces=nfaces,aboveMM=round(min(z),4),inboardMM=round(min(x),4))
names=['purge06','throttle06','loop06','release06']
withPipe='--pipe' in sys.argv
withE18='--e18' in sys.argv
assert not (withE18 and withPipe)
if withPipe:names.append('pipe06')
if withE18:names.append('egr06')
def stamps():
    return {name:hashlib.sha256(((Path('.work/pipe06') if name=='pipe06' else Path(ASSETS))/(name+'.glb')).read_bytes()).hexdigest() for name in names}
initial=stamps()
parts=load(ASSETS,['ez36','ez36-internals','ez36-timing','ez36-valves','ez36-oil'])
new=load(ASSETS,['throttle06'])
assert len(parts.keys()&new.keys())==14
parts.update(new)
valve=load(ASSETS,['purge06'])
assert len(valve)==22 and not parts.keys()&valve.keys()
parts.update(valve)
branches=load(ASSETS,['loop06'])
assert len(branches)==8 and len(parts.keys()&branches.keys())==2
parts.update(branches)
release=load(ASSETS,['release06'])
assert len(release)==45 and len(parts.keys()&release.keys())==11
parts.update(release)
if withE18:
    egr=load(ASSETS,['egr06'])
    assert len(egr)==40 and not parts.keys()&egr.keys()
    parts.update(egr)
if withPipe:
    pipe=load('.work/pipe06',['pipe06'])
    assert len(pipe)==67 and parts.keys()&pipe.keys()=={'ez.LH.cylinder.head','ez.centre.intake.plenum'}
    parts.update(pipe)
body=current_structure(ASSETS)
hydraulic=load(ASSETS,['abs'])
both={}
for label,(origin,axis) in axes.items():
    if label=='support':
        for n,(v,f,m) in load(ASSETS,['front-mount']).items():
            if m['groupID']=='isolator' and n!='fit.centre.bonded.cushion':
                parts[n]=(v-crank,f,m)
    limits={side:spin_certificate(parts,side,origin,axis) for side in ['LH','RH']}
    print(label,limits,flush=True)
    assert all(min(v['aboveMM'],v['inboardMM'])>0 for v in limits.values())
    engine=build({k:v[:2] for k,v in parts.items()})
    rows=[r for side in ('LH','RH') for r in corner_sweep(side,engine,parts,body,hydraulic,crank,origin,axis)]
    assert len({(r['side'],r['z'],r['angle'],r['degrees']) for r in rows})==3640
    both[label]=result=minima(rows)
    result['wholeLateralMM']=result.pop('spin')
    result['partitions']=limits
    result['spin']=min(min(v['aboveMM'],v['inboardMM']) for v in limits.values())
    print(label,result,flush=True)
    assert not result['contactPoses'] and min(result['closest']['mm'],result['flex'],result['spin'])>0
assert initial==stamps()
both.update(initial)
(Path('.work/pipe06' if withPipe else '.work/egr06' if withE18 else '.work/release06')/'sweeps.json').write_text(json.dumps(both))
