"""Trace access paths through the installed assembly. Engine-local axes in mm.
LU(H6DO)-14/15 both specify removing the front under cover. Reach, grip,
unplugging, fastener torque and rotation counts are outside this study.
"""
from pathlib import Path
import json
import fcl
import numpy as np
from check_installed_access import assembly, closest
from linked_sweep import build, rot
from passages import bore

def socket_contacts(neighbors):
    # Envelope of a hypothetical straight deep socket, not an OEM tool.
    # Round cavity clears the 26 mm AF proxy. No ratchet or drive included.
    socket = bore([-222,-166,-119],[-166,-166,-119],17,96)-bore([-218,-166,-119],[-165,-166,-119],15.05,96)
    mesh=socket.to_mesh64()
    probe=build({'socket':(mesh.vert_properties,mesh.tri_verts)})[0]
    hits=[]
    for k,(v,f) in neighbors.items():
        if (v.min(0)>[-166,-149,-102]).any() or (v.max(0)<[-222,-183,-136]).any():
            continue
        if fcl.collide(probe,build({k:(v,f)})[0],fcl.CollisionRequest(),fcl.CollisionResult()):
            hits.append(k)
    print('34 mm socket envelope contacts',hits)
    assert 'ez.centre.cooler.mount' in hits and 'ez.centre.spin.on.filter' in hits
    return sorted(hits)


def run():
    parts = assembly()
    cover = {k for k in parts if k.startswith('structure.ub.apron')}
    assert len(cover) == 60
    filt = {k for k,(_,_,m) in parts.items()
            if m.get('groupID')=='filter' or m.get('section')=='cartridge'}
    sender = {k for k in parts if k.startswith('oil.switch.') or k in {
        'ez.centre.oil.pressure.switch','ez.centre.pressure.terminal','ez.centre.pressure.connector'}}
    assert len(filt)==14 and len(sender)==6
    tool = bore([-300,-152,-171],[-269,-152,-171],43,96)-bore([-296,-152,-171],[-268,-152,-171],40.25,96)
    m = tool.to_mesh64()
    cup = build({'cup':(m.vert_properties, m.tri_verts)})[0]
    case = build({k:parts[k][:2] for k in sorted(cover)})
    output={}
    for key,group,pivot,turns,pitch,pull,lift,drop,seat in [
        ('filter',filt,[0,-152,-171],10,1.5,75,0,300,{'ez.centre.heat.exchanger','ez.centre.cooler.connector'}),
        ('switch',sender,[-164,-166,-119],12,25.4/28,155,5,360,{'ez.centre.pressure.boss'})]:
        # Axial rotation preserves radius. Entire swept cylinder, plus search margin.
        bounds=np.vstack([parts[k][0] for k in group])
        r=np.linalg.norm((bounds-pivot)[:,1:],axis=1).max()
        if key=='filter': r=max(r,43.)
        low=np.array([min(bounds[:,0].min(),-300 if key=='filter' else 0)-pull,pivot[1]-r,pivot[2]-r-drop])
        high=np.array([bounds[:,0].max(),pivot[1]+r,pivot[2]+r+lift])
        assert low[2]>-590 and high[2]-drop < -366
        neighbors={k:(v,f) for k,(v,f,_) in parts.items() if k not in group|cover and not (key=='switch' and k.startswith('p06.e11.'))
                   and (v.min(0)<high+80).all() and (v.max(0)>low-80).all()}
        assert seat.issubset(neighbors)
        fixed=build({k:d for k,d in neighbors.items() if k not in seat})
        mates=build({k:neighbors[k] for k in sorted(seat)})
        body=build({k:parts[k][:2] for k in sorted(group)})[0]
        stages=[(pitch*n/24,0,-15*n) for n in range(24*turns+1)]
        release=len(stages)-1
        stages.extend((x,0,-360*turns) for x in range(int(turns*pitch)+1,pull+1))
        corner=len(stages)-1
        stages.extend((pull,z,-360*turns) for z in range(1,drop+1))
        poses=[]
        blocked=None
        for i,(x,z,deg) in enumerate(stages):
            angle=rot([1,0,0],np.deg2rad(deg))
            rise=lift*np.clip((x-15)/15,0,1)
            trans=np.array(pivot)+[-x,0,rise-z]-angle@pivot
            tf=fcl.Transform(angle,trans)
            body.setTransform(tf)
            gap,part=closest(body,fixed)
            if i>release:
                fit=closest(body,mates)
                assert fit[0]>0,(key,i,fit)
                if fit[0]<gap:gap,part=fit
            if key=='filter':
                cup.setTransform(tf)
                gap2,name=closest(cup,fixed)
                if gap2<gap:gap,part=gap2,name
            if z>0 and blocked is None:
                if closest(body,case)[0]<=0 or (key=='filter' and closest(cup,case)[0]<=0):
                    blocked=z
            assert gap>0,(key,i,x,z,part)
            poses.append([round(float(x),6),round(float(rise-z),5),deg,round(gap,4),part])
        assert blocked is not None
        print(key,len(poses),min(poses,key=lambda p:p[3]),'descent',min(poses[corner:],key=lambda p:p[3]),'cover on',blocked,flush=True)
        output[key]=dict(ids=sorted(group),pivot=pivot,stops=[0,release,corner,len(poses)-1],
                         coverHitMM=blocked,poses=poses)
        if key=='switch':
            output[key]['socketContacts']=socket_contacts(neighbors)
    Path('dist/access06.json').write_text(json.dumps(output,separators=(',',':'))+'\n',newline='\n')

if __name__=='__main__':
    run()
