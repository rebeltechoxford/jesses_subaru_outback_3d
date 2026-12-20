"""Inspection only. Check the exported stripped assembly in crank-local mm.

Negative X (RH) becomes up in the viewer. +Y is aft. No gravity, tool or support model.
Inputs: installed engine and inspection GLBs, check_case_seam.py report.
"""
import fcl
from linked_sweep import build
from check_abs import hits
from passages import load,solid
from pathlib import Path
import json,numpy as np
fit=json.loads(Path('dist/seam-fit.json').read_text())
a=load(Path('dist/assets'),['ez36','ez36-internals','ez36-case','ez36-seam'])
def bank(side):
    return {k for k in a if k.startswith('case06.'+side+'.') or k in fit['translation']['stationaryShells' if side=='LH' else 'movingShells'] or fit['owners'].get(k)==side}
left,right=bank('LH'),bank('RH')
shaft={k for k,(_,_,m) in a.items() if m.get('body')=='crank'}|{'ez.centre.crank.outlet','ez.centre.crank.snout'}
seal=fit['translation']['seal']

assert len(left)==len(right)==27 and len(shaft)==29
assert not (left & right or (left|right)&shaft)
assert fit['translation']['crankDeg']==0
assert a[seal][2]['catalogue']=='806786050'
assert not any(k in left|right for k,v in fit['owners'].items() if v=='pan')

def group(keys):
    return build({k:a[k][:2] for k in sorted(keys)})

def move(g,d):
    g[0].setTransform(fcl.Transform(np.eye(3),np.array(d,dtype=float)))

def vertices(group):
    return np.vstack([a[k][0] for k in sorted(group)])

def shape(k):
    return solid(*a[k][:2])

def steps(end):
    return np.arange(4*end+1)/4

parking=240
offset=44
lift=120
fixed,upper,crank,ring=map(group,(left,right,shaft,{seal}))
web=vertices(shaft)
assert vertices(left)[:,0].min()>-.0001 and vertices(right)[:,0].max()<.0001
assert np.isclose(web[:,1].min(),-281) and np.isclose(web[:,1].max(),189)
assert fit['translation']['endMM']==140
shells=[]
for j in range(1,8):
    journal=f'ezi.crank.journal.{j}'
    for side,bankset in [('LH',left),('RH',right)]:
        k=f'ezi.main.{j}.{side}'
        v,f,m=a[k]
        assert k in bankset and m['station']==j and m['body']=='mains'
        assert abs((v[:,1].max()+v[:,1].min())/2-(j-4)*49.2)<.001
        gap=shape(k).min_gap(shape(journal),1)
        assert 0<gap<.1,(k,gap)
        shells.append(dict(id=k,station=j,bank=side,journal=journal,meshGapMM=round(gap,6)))

# The original 140 mm rail is a cutaway. Extend it until even the whole
# crank envelope can sit between both banks without entering either half.
errors={}
for d in steps(parking):
    move(upper,[-d,0,0])
    hits(upper,crank,errors,d)
    if d>52:
        hits(upper,ring,errors,d)
assert not errors,errors
# Face contact with the seal is allowed, positive volume is not.
s=shape(seal)
near=[shape(k) for k in sorted(right) if a[k][0][:,1].max()>=176.99
      and a[k][0][:,2].min()<51.51 and a[k][0][:,2].max()>-51.51]
peak=max(abs((q.translate([-d,0,0])^s).volume()) for d in steps(52) for q in near)
assert peak<.001
print('RH travel',len(steps(parking)),peak,flush=True)

# Evaluate every candidate whose Y extent reaches the seal seating plane.
# Fitted surfaces can stay tangent during this slide.
candidates={k:shape(k) for k in sorted(left|shaft)
            if a[k][0][:,1].max()>=176.999 and
            a[k][0][:,0].min()<=51.501 and
            a[k][0][:,2].min()<=51.501 and a[k][0][:,2].max()>=-51.501}
touch={}
max_volume=0
for d in steps(offset):
    translated=s.translate([0,d,0])
    for k,q in candidates.items():
        if a[k][0][:,1].max()<176.999+d:continue
        volume=abs((q^translated).volume())
        max_volume=max(max_volume,volume)
        assert volume<.001,(k,d,volume)
        if q.min_gap(translated,.01)<.001:touch[k]=float(d)
    move(ring,[0,d,0])
    hits(upper,ring,errors,d)
print('Seal',touch,max_volume,flush=True)
assert not errors, errors
# The relieved faces stop touching before their axial envelopes clear.
release={}
for k in ('ez.centre.crank.outlet','seam.LH.rear.main.housing'):
    low=touch[k]
    high=low+.25
    assert candidates[k].min_gap(s.translate([0,high,0]),.1)>=.001
    for _ in range(12):
        mid=(low+high)/2
        if candidates[k].min_gap(s.translate([0,mid,0]),.1)<.001:low=mid
        else:high=mid
    release[k]=round(high,4)
    assert 9<high<10
print('Seal release threshold',release,flush=True)
# Check sensitivity to a wrong state independently of the view logic.
bad=abs((shape('ez.centre.crank.outlet').translate([-.5,0,0])^s).volume())
assert bad>50
# The seal is beyond the entire rotating envelope for all lift positions.
seal_aft=a[seal][0][:,1].min()+offset-web[:,1].max()
assert seal_aft>31.99
for d in steps(lift):
    move(crank,[-d,0,0])
    for g in [fixed,upper,ring]:hits(crank,g,errors,d)
assert not errors,errors
# Bounds are sufficient for separation at the final pose. Distances are
# to split planes, not directly measured clearances to physical parts.
radius=float(np.linalg.norm(web[:,::2],axis=1).max())
to_upper=parking-lift-radius
to_lower=lift-radius
assert min(to_upper,to_lower)>43.49
result=dict(scope='Stripped-case inspection at 0 degrees. RH faces up. Support, tools and retention unverified.',
    stepMM=.25, shells=shells, shaft=sorted(shaft),seal=seal,upper=sorted(right),lower=sorted(left),
    stages=dict(case=dict(endMM=parking,samples=len(steps(parking)),sealOverlapMM3=round(peak,8)),
                seal=dict(endMM=offset,samples=len(steps(offset)),lastTouchMM=touch,clearAtOneMicronMM=release,
                          peakOverlapMM3=round(max_volume,8),axialGapMM=round(float(seal_aft),4)),
                shaft=dict(endMM=lift,samples=len(steps(lift)),surfaceHits=len(errors),
                           splitPlaneBoundMM=round(min(to_upper,to_lower),4))),
    wrongOrder=dict(liftMM=.5,sealInPlaceOverlapMM3=round(bad,4)))
print('Lift',len(steps(lift)),min(to_upper,to_lower),'negative control',bad)
Path('dist/crank-lift.json').write_text(json.dumps(result,indent=2)+'\n',newline='\n')
