"""Front mount tool envelopes in installed crank-local mm, after unloading.
No thread motion, fastener torque, hand space or service order is inferred.
"""
from pathlib import Path
import json
import fcl
import numpy as np
from scipy.spatial.transform import Rotation
from check_installed_access import assembly
from check_exhaust_drive import barrel, longest, ratchet_parts, Z, M, describe, rot, build

dist=Path("dist")
frame=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
data=json.loads((dist/'exhaust-drive.json').read_text())
profiles={k:(np.array(v),np.array(f)) for k,(v,f) in data['mesh'].items()}

def socket16(length):
    # 3400M-16 or 3300M-16. Same estimated drive, mouth and corner clearance as the 14.
    depth=12 if length==28 else 17
    shell=(barrel(-length,-length+.8,9.2,10)+barrel(-length+.8,-depth-4,10)
           +barrel(-depth-4,-depth-1,10,11)+barrel(-depth-1,-.5,11)+barrel(-.5,0,11,10.5))
    nose=barrel(-depth,1,8.12/np.cos(np.pi/6),n=6).rotate([0,0,45])
    return shell-nose-barrel(-length+10,-depth+.1,5.4)-M.cube([9.72,9.72,12],True).translate([0,0,-length+5])

def hit(mesh,axes,position,target):
    mesh.setTransform(fcl.Transform(axes,position))
    result=fcl.CollisionResult()
    if fcl.collide(mesh,target[0],fcl.CollisionRequest(enable_contact=True),result):
        return target[2][np.searchsorted(target[1],result.contacts[0].b2,side='right')]

def spans(samples):
    intervals=[]
    for i,item in enumerate(samples):
        if item and (i==0 or samples[i-1]!=item): intervals.append([i,i,item])
        elif item: intervals[-1][1]=i
    return intervals

def clock(v,direction):
    # Match the clocking of the actual installed hex from a corner, not a
    # world axis. Local -Z points out of the head, first hex corner is 45 deg.
    center=(v.min(0)+v.max(0))/2
    transverse=v-center-np.outer((v-center)@direction,direction)
    radius=np.linalg.norm(transverse,axis=1)
    u=transverse[radius.argmax()]/radius.max()
    basis=np.column_stack((u,np.cross(-direction,u),-direction))@rot(Z,-np.pi/4)
    flat=basis@np.array([np.cos(np.pi/12),np.sin(np.pi/12),0.])
    mouth=center+direction*(.4-.5*np.ptp(v@direction))
    return basis,mouth,np.ptp(v@flat)

def run():
    parts=assembly()
    paths=json.loads((dist/'mount-paths.json').read_text())
    profiles.update(short16=describe(socket16(28)),deep16=describe(socket16(55)))
    shapes={k:build({k:v})[0] for k,v in profiles.items()}
    # Sweep the three convex ratchet components independently. A hull of
    # the entire handle would fill the void under its neck.
    swept=build({str(i):describe(M.batch_hull([p,p.translate([0,0,-180])]))
                 for i,p in enumerate(ratchet_parts())})[0]
    keys=list(parts)
    low=np.array([parts[n][0].min(0) for n in keys])
    high=np.array([parts[n][0].max(0) for n in keys])
    results=[]
    for slot,p in enumerate(paths):
        head=next(n for n in p['ids'] if n.endswith(('.hex','.nut')))
        direction=np.array(p['direction'],float)
        axes,mouth,af=clock(parts[head][0],direction)
        assert abs(af-(9*np.sqrt(3) if slot==1 else 14))<.001
        # Keep both the transverse nut and bolt installed for engagement.
        removed=p['hide'] if slot>=8 else []
        def neighbors(lo,hi):
            indices=np.flatnonzero(((low<hi+.2)&(high>lo-.2)).all(1))
            return build({keys[j]:parts[keys[j]][:2] for j in indices if keys[j] not in removed})
        for kind in ('short','deep','long'):
            tip=('deep' if kind=='long' else kind)+('16' if slot==1 else '')
            length=195 if kind=='long' else -profiles[tip][0][:,2].min()
            stack=[tip]+(['bar'] if kind=='long' else [])
            end=mouth+direction*(length+180)
            obstacle=neighbors(np.minimum(mouth,end)-12,np.maximum(mouth,end)+12)
            assert head in obstacle[2]
            def axial(d):
                at=mouth+direction*d
                for k in stack:
                    h=hit(shapes[k],axes,at,obstacle)
                    if h:return h
            entry=[axial(d) for d in range(181)]
            pivot=mouth+direction*length
            reach=187*(1-abs(direction))+19*abs(direction)
            fixed=neighbors(pivot-reach,pivot+reach)
            tang=hit(shapes['tang'],axes,pivot,obstacle)
            def angle(a):return axes@rot(Z,np.deg2rad(a))
            swing=[tang or hit(shapes['handle'],angle(a),pivot,fixed) for a in range(360)]
            arc=longest([not x for x in swing])
            # At one angle in the widest clear arc, translate the complete tool
            # along the same line. Preserve every connection through the path.
            chosen=None
            connected=[]
            safe=[]
            if arc and not any(entry):
                end=pivot+180*direction
                corridor=neighbors(np.minimum(pivot,end)-reach,np.maximum(pivot,end)+reach)
                if not any(hit(shapes['tang'],axes,pivot+direction*d,corridor) for d in range(181)):
                    safe=[a for a in range(360) if not swing[a] and
                          not hit(swept,angle(a),pivot,corridor)]
            valid=set(safe)
            window=longest([a in valid for a in range(360)])
            if arc and not entry[0]:
                preferred=window or arc
                chosen=(preferred[0]+(preferred[2]-1)//2)%360
                att=angle(chosen)
                v=profiles['handle'][0]@att.T+pivot
                bounds=np.vstack([v,v+180*direction])
                allfixed=neighbors(bounds.min(0),bounds.max(0))
                for d in range(181):
                    at=pivot+direction*d
                    connected.append(entry[d] or hit(shapes['tang'],axes,at,obstacle)
                                     or hit(shapes['handle'],att,at,allfixed))
                assert not connected[0]
                if window:assert not any(connected),(slot,kind,chosen)
            assert head not in entry,(p['label'],tip,'hex mismatch')
            result=dict(slot=slot,label=p['label'],head=head,across=round(float(af),4),kind=kind,
                length=float(length),stack=stack,mouth=mouth.round(6).tolist(),direction=p['direction'],
                rotation=Rotation.from_matrix(frame@axes@frame.T).as_quat().tolist(),
                entry=spans(entry),swing=spans(swing),arc=arc,chosen=chosen,connected=spans(connected),
                fixedAngles=safe,window=window)
            print(slot,kind,spans(entry)[:1],arc,chosen,spans(connected)[:1],window,flush=True)
            results.append(result)
    out=dict(cases=results,mesh={k:[v.tolist(),f.tolist()] for k,(v,f) in profiles.items() if k.endswith('16')})
    (dist/'saddle-tools.json').write_text(json.dumps(out,separators=(',',':'))+'\n',newline='\n')

if __name__=='__main__':run()
