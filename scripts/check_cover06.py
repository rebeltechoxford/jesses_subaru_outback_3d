"""Check chain fastener head registration and switch position against exported packs."""
from pathlib import Path
import json
from collections import Counter
import numpy as np
import fcl
from check_installed_access import assembly
from check_switch_tools import SWITCH, ORIGIN, socket, describe, X
from linked_sweep import build

root=Path("dist")
p=assembly()
c='ez.centre.'
box={k:(v.min(0),v.max(0)) for k,(v,f,d) in p.items()}
cache={}
def body(k):
    if k not in cache:cache[k]=build({k:p[k][:2]})[0]
    return cache[k]

def contacts(probe,lower,upper,keys,pad=0):
    out=[]
    for k in keys:
        a,b=box[k]
        if (a>upper+pad).any() or (b<lower-pad).any():continue
        if fcl.collide(probe,body(k),fcl.CollisionRequest(),fcl.CollisionResult()) or (pad and fcl.distance(probe,body(k))<pad):out.append(k)
    return sorted(out)

def bolts():
    rows=json.loads((root/'chain-bolts.json').read_text())
    assert [r['number'] for r in rows]==list(range(1,40))
    assert sorted(r['id'] for r in rows)==list(range(39))
    assert Counter(r['length'] for r in rows)=={21:5,30:30,53:4}
    error=[]
    for r in rows:
        i=str(r['id'])
        seq=r['number']
        group='A' if seq in (1,9,10,11,24) else 'C' if seq in (21,22,23,33) else 'B'
        assert r['group']==group and r['length']==dict(A=21,B=30,C=53)[group]
        assert r['drive']==('external' if seq==1 else 'socket')
        lug=c+'chain.lug.'+i
        seat=c+'cover.screw.'+i+'.seat'
        head=c+'cover.screw.'+i+'.hex'
        for k in (lug,seat,head):
            lo,hi=box[k]
            assert np.allclose(((lo+hi)/2)[::2],[r['x'],r['z']],atol=.002)
            meta=p[k][2]
            assert meta['sequence']==seq and meta['lengthMM']==r['length'] and meta['driveType']==r['drive']
            adj=contacts(body(k),lo,hi,p,.002)
            allowed={lug,seat,head,c+'timing.cover'}
            if set(adj)-allowed:error.append((seq,k,sorted(set(adj)-allowed)))
        for a,b in [(lug,seat),(seat,head),(lug,c+'timing.cover')]:
            if fcl.distance(body(a),body(b))>.002:error.append((seq,'missing',a,b))
        v=p[head][0]
        depth=-237-v[:,1]
        assert abs(depth.max()-(6.6 if seq==1 else 7.3))<.001
        if seq!=1:assert np.count_nonzero(abs(depth-3.95)<.001)>=48
    print('39 seats and heads. Issues:',error,flush=True)
    seal=c+'chain.case.seal'
    assert abs(np.ptp(p[seal][0][:,1])-.2)<.001
    assert abs(box[c+'timing.cover'][1][1]+181.2)<.001
    assert fcl.distance(body(seal),body(c+'timing.cover'))<.001
    return error

def positions():
    # 104-H6 photo 209. Test the inferred side of the pad using our actual parts.
    send={k for k in p if k in SWITCH or k.startswith('oil.switch.')}
    assert len(send)==6
    cover={k for k in p if k.startswith('structure.ub.apron')}
    fixed=set(p)-cover-send-{c+'pressure.boss',c+'pressure.port'}
    fixed={k for k in fixed if not k.startswith('p06.e11.') and (box[k][0]<[0,-17,8]).all() and (box[k][1]>[-460,-240,-205]).all()}
    bodies=dict(switch=build({k:p[k][:2] for k in send})[0],
                plug=build({k:p[k][:2] for k in p if k in ['p06.e11.'+q for q in ('sleeve','terminal','copper')]})[0],
                boss=build({'boss':p[c+'pressure.boss'][:2]})[0])
    v,f=describe(socket(True))
    tool=build({'socket':(v,f)})[0]
    results=[]
    for outboard in (0.,5.,10.,15.):
        for aft,height in ([(11,57),(-14,52)] if not outboard else [])+[
            (a,h) for a in ([15,20,25] if outboard else [15,20,25,30,35,40,45,50])
            for h in ([56,60,62,65,70] if outboard else [40,45,50,52,55,60,62,65,70])
        ]:
            shift=np.array([-outboard,aft-11.,height-57.])
            center=ORIGIN+shift
            checks={}
            for key,obj in bodies.items():
                obj.setTranslation(shift)
                checks[key]=contacts(obj,center-50,center+45,fixed)
            trace=[]
            for dx in range(161):
                t=center-dx*X
                tool.setTranslation(t)
                trace.append(contacts(tool,t+v.min(0),t+v.max(0),fixed))
            result=dict(aft=aft,height=height,outboard=outboard,**checks,seated=trace[0],blocked=sum(map(bool,trace)),hits=sorted(set(k for row in trace for k in row)))
            results.append(result)
            if aft==20 and height==62:print(result,flush=True)
    assert len(results)==119 and not results[0]['switch'] and not results[0]['plug']
    assert not results[0]['blocked'] and results[1]['blocked']>0
    print('clear housing and terminal',sum(not r['switch'] and not r['plug'] for r in results),'of',len(results))
    print('blocked',sum(r['blocked'] for r in results),'of',161*len(results))
    (root/'switch-grid.json').write_text(json.dumps(results,separators=(',',':'))+'\n',newline='\n')

if __name__=='__main__':
    issues=bolts()
    positions()
    assert not issues,issues
