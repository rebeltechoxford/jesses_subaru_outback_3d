"""Pressure tool registration, axis projection and fit. Millimetres.
The catalog references constrain some dimensions. See documentation/phase06-tools.md
for section assumptions and why a positive surface gap is not a service verdict.
"""
import json
from pathlib import Path
import numpy as np
from manifold3d import CrossSection as CS
import fcl
from passages import M, serialize
from check_installed_access import assembly, closest
from linked_sweep import build, rot

ORIGIN=np.array([-164.,-141.,-114.])
X,Y,Z=np.eye(3)
SWITCH={'ez.centre.'+s for s in ['oil.pressure.switch','pressure.terminal','pressure.connector']}

def axial(a,b,r,t=None,n=80):
    # Tool mouth at x=-166. Local axial distances increase toward drive end.
    return M.cylinder(b-a,r,r if t is None else t,n).rotate((0,-90,0)).translate((-2-a,0,0))

def socket(special,small=False):
    # D1 / D2 / H1 / H2 / L from 4300H and 4300M. Taper position inferred.
    rear,depth,total,reach=(13.5,19,57,40) if special else (16,27,77,56)
    if small:depth=17
    mouth=16.25 if small else 17.5
    start=23 if special else 31
    end=start+6
    outer=(axial(0,.7,mouth-.7,mouth)+axial(.7,start,mouth)+axial(start,end,mouth,rear)
           +axial(end,total-1,rear)+axial(total-1,total,rear,rear-1))
    if special:
        # H3 is the 24 mm drive hex across flats.
        flats=axial(44,total+1,18)-axial(43,total+2,12/np.cos(np.pi/6),n=6)
        outer-=flats
    nose=axial(-1,depth,(12.12 if small else 13.12)/np.cos(np.pi/6),n=6)
    relief=axial(depth-.1,reach,10.15)
    drive=M.cube([total-reach+1,12.85,12.85],True).translate([-2-(total+reach+1)/2,0,0])
    return outer-nose-relief-drive

def foot():
    # 540/26 envelope. 45 wide, 47 long, 8 thick and 27.6 centre offset.
    # The open jaws face -Z. Registration allowance is 0.12 mm per flat.
    head=CS.circle(22.5,80).translate((0,8))
    head^=CS.square((48,47),True).translate((0,15.5))
    slot=CS.square((26.24,36),True).translate((0,-2))
    slot=slot.offset(-2.0).offset(2.0)
    def slab(shape,a,b):
        return shape.extrude(b-a).transform([[0,0,1,a],[1,0,0,0],[0,1,0,0]])
    outer=slab(head-slot,-12.5,-4.5)
    neck=CS.square((22.8,22.8),True).offset(-2).offset(2).translate((0,27.6))
    outer+=slab(neck,-20.5,-4.5)
    return outer-slab(CS.square((9.65,9.65),True).translate((0,27.6)),-22,-3)

def describe(m):
    assert m.status().name=='NoError' and len(m.decompose())==1 and m.volume()>0
    v,f=serialize(m)
    return np.array(v),np.array(f)

def inspect():
    parts=assembly()
    tools=dict(special=socket(True),deep=socket(False),foot=foot(),small=socket(True,True))
    neighbors={k:(v,f) for k,(v,f,d) in parts.items() if not k.startswith(('p06.e11.','structure.ub.apron'))
               and (v.min(0)<ORIGIN+[60,125,125]).all() and (v.max(0)>ORIGIN-[255,125,125]).all()}
    sender={k:vf for k,vf in neighbors.items() if k in SWITCH or k.startswith('oil.switch.')}
    assert len(sender)==6
    static={k:vf for k,vf in neighbors.items() if k not in sender}
    bounds={k:(v.min(0),v.max(0)) for k,(v,f) in static.items()}
    fasteners=build(sender)
    cache={}
    def target(k):
        if k not in cache:cache[k]=build({k:static[k]})[0]
        return cache[k]
    surroundings=build(static)
    results={}
    for name,m in tools.items():
        v,f=describe(m)
        obj=build({name:(v,f)})[0]
        def pose(R,t):
            obj.setTransform(fcl.Transform(np.ascontiguousarray(R),np.ascontiguousarray(t)))
            vs=v@R.T+t
            low,high=vs.min(0),vs.max(0)
            hits=[]
            for k,(a,b) in bounds.items():
                if (a>high).any() or (b<low).any():continue
                if fcl.collide(obj,target(k),fcl.CollisionRequest(),fcl.CollisionResult()):hits.append(k)
            return sorted(hits)
        if name=='foot':
            steps=[(deg,rot(X,np.deg2rad(deg)),ORIGIN) for deg in range(0,360,60)]
        else:
            steps=[(dx,np.eye(3),ORIGIN-dx*X) for dx in range(0,161)]
        samples=[]
        for value,R,p in steps:
            hits=pose(R,p)
            if name!='small':
                gap,part=closest(obj,fasteners)
                assert gap>0,(name,value,gap,part)
            clearance,neighbor=closest(obj,surroundings)
            samples.append(dict(value=value,hits=hits,gap=clearance,neighbor=neighbor))
        if name in ('deep','special'):
            assert all(not row['hits'] and row['gap']>0 for row in samples)
            print('tightest',name,min(samples,key=lambda d:d['gap']),flush=True)
        print(name,'nominal',samples[0],'counts',[len(s['hits']) for s in samples[::1 if name=='foot' else 10]],flush=True)
        results[name]=dict(mesh=[v.round(6).tolist(),f.tolist()],samples=samples)
    # Sensitivity only. A hypothetical axis pivots through the same point.
    # No rotation is applied to the actual switch, threaded bore or oil gallery.
    v,f=describe(tools['special'])
    obj=build({'socket':(v,f)})[0]
    study=[]
    for tilt in range(-15,16):
        hits=pose(rot(Y,np.deg2rad(tilt)),ORIGIN)
        study.append(dict(value=tilt,hits=hits))
    results['tilt']=study
    assert [len(results[k]['samples'][0]['hits']) for k in ('special','deep','foot')]==[0,0,1]
    assert study[15]['hits']==results['special']['samples'][0]['hits']
    assert [len(r['hits']) for r in results['foot']['samples']]==[1,0,5,5,2,0]
    assert not study[15]['hits']
    # Vary only the tool's radial offset from the cooler. Omit the original
    # switch seat, which would have to move too. Test the entire approach.
    away=np.array([0.,11.,57.])
    nominal=np.linalg.norm(away)
    results['spacing']=[]
    for spacing in (55.,56.,57.,57.5,nominal,58.5,59.,60.,61.):
        center=ORIGIN+(spacing/nominal-1)*away
        tests=[set(pose(np.eye(3),center-dx*X))-{'ez.centre.pressure.boss','ez.centre.pressure.port'}
               for dx in range(161)]
        worst=max(range(len(tests)),key=lambda i:len(tests[i]))
        results['spacing'].append(dict(value=round(spacing,2),hits=sorted(tests[worst]),offset=(center-ORIGIN-X*worst).tolist(),dx=worst,blocked=sum(map(bool,tests))))
        print('spacing',round(spacing,2),'blocked',sum(map(bool,tests)), 'seated',len(tests[0]),
              'other',sorted(k for k in set.union(*tests) if 'cooler' not in k and 'filter' not in k),flush=True)
    assert not results['spacing'][4]['blocked'] and results['spacing'][0]['blocked']>0
    # Approach plus rotation and withdrawal with the sleeve parked.
    access=json.loads(Path('dist/access06.json').read_text())['switch']
    assert np.array_equal(access['pivot'],ORIGIN)
    assert set(access['ids'])==set(sender)
    rest=build({k:(v,f) for k,(v,f,d) in parts.items() if k not in sender
                and not k.startswith(('p06.e11.','structure.ub.apron'))
                and (v.min(0)<[-128,-76,-55]).all() and (v.max(0)>[-450,-210,-535]).all()})
    coupled=[]
    for x,z,degrees,_,_ in access['poses']:
        obj.setTransform(fcl.Transform(rot(X,np.deg2rad(degrees)),ORIGIN-X*x+Z*z))
        gap,key=closest(obj,rest)
        assert gap>0,(x,z,degrees,gap,key)
        coupled.append([gap,key])
    print('coupled tool',len(coupled),min(coupled),flush=True)
    results['coupled']=coupled
    print('tilt',[(r['value'],len(r['hits'])) for r in study[::3]])
    Path('dist/switch-tools.json').write_text(json.dumps(results,separators=(',',':'))+'\n',newline='\n')

if __name__=='__main__':inspect()
