"""Tool envelope studies on the exported 36D installation in crank-local mm.
See documentation/phase06-drive.md. This does not prescribe service steps."""
import json
from pathlib import Path
import numpy as np
import fcl
from passages import M, bore
from linked_sweep import build, rot
from check_installed_access import assembly
from check_switch_tools import describe

Z = np.array([0.,0.,1.])
def barrel(a,b,r,s=None,n=48):
    return M.cylinder(b-a,r,s if s is not None else r,n).translate((0,0,a))

def socket(length):
    # 3400M-14 and 3300M-14. Mouth at local zero. The clocking of the
    # six flats follows the Blender export. Drive recess and taper estimated.
    r,base,depth=(9.75,9.25,11) if length==27 else (10,9,16)
    shell=(barrel(-length,-length+.8,base-.8,base)+barrel(-length+.8,-depth-4,base)
           +barrel(-depth-4,-depth-1,base,r)+barrel(-depth-1,-.5,r)+barrel(-.5,0,r,r-.5))
    nose=barrel(-depth,1,7.12/np.cos(np.pi/6),n=6).rotate([0,0,45])
    through=barrel(-length+10,-depth+.1,5.4)
    drive=M.cube([9.72,9.72,12],True).translate([0,0,-length+5])
    return shell-nose-through-drive

def extension():
    # 3760-150. Male end enters the socket by 10 mm. 150 mm overall.
    body=barrel(-195,-177,9)+barrel(-177,-171,9,5.8)+barrel(-171,-55.15,5.8)
    body+=M.cube([9.5,9.5,11],True).translate([0,0,-50.5])
    return body-M.cube([9.72,9.72,12],True).translate([0,0,-190])

def ratchet_parts():
    # 3753N. The 9.5 square stays keyed. The handle and round head
    # rotate around it. No socket, hand or joint articulation here.
    head=barrel(-16,-15,14.25,15.25)+barrel(-15,-1.3,15.25)+barrel(-1.3,-.3,15.25,14.25)
    shaft=bore([10,0,-8.15],[102,0,-8.15],6.6,32)
    grip=bore([95,0,-8.15],[184.75,0,-8.15],9.75,36)
    return head,shaft,grip

def ratchet():
    head,shaft,grip=ratchet_parts()
    return head+shaft+grip

def longest(clear):
    if all(clear):return [0,359,360]
    windows=[]
    for a in range(360):
        if clear[a] and not clear[a-1]:
            n=1
            while clear[(a+n)%360]:n+=1
            windows.append([a,(a+n-1)%360,n])
    return max(windows,key=lambda r:r[-1],default=None)

def run():
    parts=assembly()
    studs=json.loads(Path('dist/exhaust-threads.json').read_text())['rows']
    # LU and EX show different access operations. Remove the front under
    # cover for EX-02538, and retain the oil filter except in the countertest.
    bounds={k:(v.min(0),v.max(0)) for k,(v,_,_) in parts.items() if not k.startswith('structure.ub.apron')}
    cartridge={k for k,(_,_,m) in parts.items() if m.get('groupID')=='filter' or m.get('section')=='cartridge'}
    assert len(cartridge)==14
    tools=dict(short=socket(27),deep=socket(55),bar=extension(),handle=ratchet(),
               tang=M.cube([9.5,9.5,10.6],True).translate([0,0,4.7]))
    mesh={k:describe(m) for k,m in tools.items()}
    cases=[]
    # The study tests surfaces only. Validate the internal stack separately.
    assert (tools['deep']^tools['bar']).volume()<.0001
    for key,length in [('short',27),('deep',55),('long',195)]:
        stack=['deep','bar'] if key=='long' else [key]
        stem=tools[stack[-1]]
        assert (stem^tools['tang'].translate((0,0,-length))).volume()<.0001
        approach=build({k:mesh[k] for k in stack})[0]
        driver=build({'handle':mesh['handle']})[0]
        for row in studs:
            n=row['number']
            mouth=np.array(row['center'],float)
            v=parts[row['nut']][0]
            mouth[2]=v[:,2].max()-.40
            # Verify the actual nut flats rather than a nominal label.
            xy=v[:,:2]-mouth[:2]
            assert abs(np.ptp(xy@np.array([np.cos(np.pi/12),np.sin(np.pi/12)]))-14)<.001
            def box(center,reach,omit):
                return {k:parts[k][:2] for k,(a,b) in bounds.items()
                        if k not in omit and np.all(a<=center+reach) and np.all(b>=center-reach)}
            for removed in ([False,True] if n==8 else [False]):
                omit=cartridge if removed else set()
                hardware={row['nut'],row['nut']+'.flange',row['stud']}
                nearby=box(mouth-Z*(length+240)/2,np.array([11.,11.,(length+240)/2+.5]),omit)
                assert hardware<=nearby.keys()
                mating=build({k:nearby.pop(k) for k in hardware})[0]
                fixed=build(nearby)
                def hit(obj,target):
                    res=fcl.CollisionResult()
                    if fcl.collide(obj,target[0],fcl.CollisionRequest(enable_contact=True),res):
                        return target[2][np.searchsorted(target[1],res.contacts[0].b2,side='right')]
                trace=[]
                for dz in range(241):
                    approach.setTranslation(mouth-Z*dz)
                    if dz<16:assert not fcl.collide(approach,mating,fcl.CollisionRequest(),fcl.CollisionResult()),(n,key,dz)
                    trace.append(hit(approach,fixed))
                center=mouth-Z*length
                # Full-circle handle envelope independent of socket entry.
                sweep=build(box(center-Z*8,np.array([186,186,11]),omit))
                angles=[]
                for degree in range(360):
                    driver.setTransform(fcl.Transform(rot(Z,np.deg2rad(degree)),center))
                    angles.append(hit(driver,sweep))
                def spans(hits):
                    result=[]
                    for i,k in enumerate(hits):
                        if k and (not i or hits[i-1]!=k):result.append([i,i,k])
                        elif k:result[-1][1]=i
                    return result
                case=dict(number=n,tool=key,filterOff=removed,mouth=mouth.round(5).tolist(),
                          length=length,entry=spans(trace),swing=spans(angles),
                          arc=longest([not h for h in angles]),entryBlocks=sum(map(bool,trace)),
                          swingBlocks=sum(map(bool,angles)))
                cases.append(case)
                print(key,n,removed,case['entryBlocks'],case['swingBlocks'],case['arc'],case['entry'][:1],flush=True)
    out=dict(cases=cases,mesh={k:[v.round(6).tolist(),f.tolist()] for k,(v,f) in mesh.items()})
    Path('dist/exhaust-drive.json').write_text(json.dumps(out,separators=(',',':'))+'\n',newline='\n')
if __name__=='__main__':run()
