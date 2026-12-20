"""Clearance proxies. No tool outside dimension is an OEM measurement."""
import fcl
import numpy as np
from linked_sweep import build,load,rot
from passages import bore

def access(parts):
    station=np.array([0,-152,-171])
    fixed={}
    movable={}
    for k,(v,f,m) in parts.items():
        if m['groupID']=='filter' or m.get('section')=='cartridge':
            movable[k]=(v-station,f)
        elif (v.min(0)<[-180,-65,-80]).all() and (v.max(0)>[-450,-241,-255]).all():
            fixed[k]=(v,f)
    for k,(v,f,m) in load('dist/assets',['upstream']).items():
        fixed[k]=(v-[0,-267,590],f)
    cup=bore([-300,0,0],[-269,0,0],43,96)-bore([-296,0,0],[-268,0,0],40.25,96)
    mesh=cup.to_mesh64()
    cupBody=build({'cup':(mesh.vert_properties,mesh.tri_verts)})[0]
    package=build(movable)[0]
    assert fcl.distance(cupBody,package)>.15
    housing='ez.centre.heat.exchanger'
    union='ez.centre.cooler.connector'
    # Inspect union fit separately. Keep the gasket seated in frame 0.
    surrounding=build({k:a for k,a in fixed.items() if k not in (union,housing)})
    full=build(fixed)
    grip=build({k:a for k,a in fixed.items() if k.startswith(('ez.centre.pressure.','ez.centre.oil.pressure.'))})
    def gap(obj,against):
        res=fcl.DistanceResult()
        distance=fcl.distance(obj,against[0],fcl.DistanceRequest(),res)
        return distance,against[2][np.searchsorted(against[1],res.b2,side='right')]
    turns=np.arange(241)/24
    travel=np.r_[turns*1.5,np.arange(16,85)]
    rows=[]
    for dx in travel:
        move=fcl.Transform(rot([1,0,0],-2*np.pi*min(dx/1.5,10)),station-[dx,0,0])
        package.setTransform(move)
        cupBody.setTransform(move)
        outer,k=gap(package,surrounding)
        tool,t=gap(cupBody,full)
        sensor,_=gap(package,grip)
        if dx>0 and dx<=16:
            complete,m=gap(package,full)
            assert complete>0,(dx,m,complete)
        rows.append((float(dx),outer,k,tool,t,sensor))
    def summary(i):
        r=min(rows,key=lambda a:a[i])
        return dict(mm=round(float(r[i]),4),atMM=r[0],part=r[i+1] if i<5 else 'pressure switch assembly')
    result=dict(filter=summary(1),cup=summary(3),switch=summary(5),samples=len(rows),
        method='M20 × 1.5 lead, 10 illustrative turns in 15° steps then straight to 84 mm. 86 mm OD × 31 mm cup proxy. Engine and headers only. Filter gap excludes the mating adapter and exchanger, checked separately during disengagement.')
    print('Filter access',result,flush=True)
    assert min(result[k]['mm'] for k in ['filter','cup','switch'])>0
    return result
if __name__=='__main__':
    access(load('dist/assets',['ez36','ez36-timing','ez36-valves','ez36-internals','ez36-oil']))
