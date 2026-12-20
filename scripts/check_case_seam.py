"""Audit shipped joint geometry, land widths and a reversible inspection translation.
No seal compression, gravity, retention or tool validation. Units are mm.
"""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json
import fcl
import numpy as np
from shapely import LineString, MultiLineString
from case_seam import work,assets,surface
from passages import load,solid,merge
from check_abs import hits
from linked_sweep import build

ref=json.loads((work/'seam.json').read_text())
engine=load(assets,['ez36','ez36-internals','ez36-case','ez36-seam'])
result=dict(scope='Estimated RH joint trace and stripped-case translation. No mechanical support, clamping or leak test.',
            registration=ref['registration'],traces=[],partitions=[],owners={})
data={}
def shape(k):
    if k not in data:data[k]=solid(*engine[k][:2])
    return data[k]

# Compare both lands at nominal size and at the upper drawing band.
land=surface(engine,'RH').intersection(surface(engine,'LH'))
paths=[]
for key,d in ref['traces'].items():
    label='seam.trace.'+key
    xyz,tri,m=engine[label]
    assert m['sealTrack']==key and m['drawing']=='ME-03431'
    assert abs(xyz[:,0].min())<.0001 and abs(xyz[:,0].max()-1)<.0001
    line=LineString(d['points']+([d['points'][0]] if d['closed'] else []))
    assert line.is_simple and land.covers(line)
    edge=land.boundary.distance(line)
    assert abs(edge-d['edgeMM'])<.0001
    # Independently check all exported triangles in the YZ projection.
    edges=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0)
    footprint=MultiLineString(xyz[edges,1:].tolist())
    assert land.covers(footprint),label
    assert shape(label).volume()>0 and abs(shape(label).volume()/line.length-.7654)<.002
    paths.append(line)
    result['traces'].append(dict(id=key,closed=d['closed'],lengthMM=round(line.length,3),
        nominalMarginMM=round(edge-.5,4),upperMarginMM=round(edge-.6,4),
        projectedOffFaceMM=d['projectedOffFaceMM'],maxDeviationMM=d['maxDeviationMM']))
assert len(paths)==16 and sum(p.is_ring for p in paths)==14
assert min(a.distance(b) for a,b in combinations(paths,2))>1.2
assert min(r['nominalMarginMM'] for r in result['traces'])>.22
flagged=[r['id'] for r in result['traces'] if r['upperMarginMM']<=0]
assert not flagged,flagged
print('Land width flags',flagged,flush=True)

# Compare the actual M7 pad leading edges with web 6 in both exports.
# Rotation about Y preserves axial separation. This bound applies only
# to the revised pads and this particular web, with zero crank end float.
web_end=engine['ezi.crank.web.6.rear'][0][:,1].max()
result['padToWeb6AxialMM']={}
for side in ('LH','RH'):
    for k in ('ez.'+side+'.crankcase','case06.'+side+'.casting'):
        xyz=engine[k][0]
        front=xyz[np.abs(xyz[:,1]-140.05)<.001]
        for sign in (-1,1):
            corners=front[front[:,2]*sign>40.99]
            assert len(corners)>=4 and np.ptp(corners[:,0])>10.79 and np.ptp(corners[:,2])>49
        clearance=float(front[:,1].min()-web_end)
        assert clearance>.449, (k,clearance)
        result['padToWeb6AxialMM'][k]=round(clearance,5)
print('M7 to web 6 axial bound',result['padToWeb6AxialMM'],flush=True)

# Substitute only the parts that actually cross the X=0 and Z=-106 cuts.
pieces=defaultdict(list)
for k,(_,_,m) in engine.items():
    if k.startswith('seam.') and 'parentPart' in m:
        pieces[m['parentPart']].append(k)
        result['owners'][k]=m['channel']
for item in ref['web']:
    if not item['mesh']:result['owners'][item['source']]=item['owner']
assert len(result['owners'])==36 and len(pieces)==7
assert not pieces.keys() & result['owners'].keys()
for parent,children in pieces.items():
    combined=merge([shape(k) for k in children])
    difference=abs((shape(parent)-combined).volume())+abs((combined-shape(parent)).volume())
    overlap=sum(abs((shape(a)^shape(b)).volume()) for a,b in combinations(children,2))
    assert difference<.001 and overlap<.001,(parent,difference,overlap)
    result['partitions'].append(dict(part=parent,pieces=len(children),differenceMM3=round(difference,6),overlapMM3=round(overlap,6)))
for owner,anchor in [('LH','ez.LH.crankcase'),('RH','ez.RH.crankcase'),('pan','ez.centre.upper.pan.flange')]:
    group={k for k,v in result['owners'].items() if v==owner}
    for k in group:
        low,high=engine[k][0].min(0),engine[k][0].max(0)
        assert high[2]<-105.999 if owner=='pan' else low[2]>-106.001
        if owner=='RH':assert high[0]<.001
        if owner=='LH':assert low[0]>-.001
    seen={anchor}
    while group:
        linked={k for k in group if any(shape(s).min_gap(shape(k),.05)<.001 for s in seen)}
        assert linked,(owner,group)
        group-=linked
        seen.update(linked)
    print(owner,len(seen)-1,'features connected',flush=True)

# Fixed stripped pose, front and rear shaft ends retained. Positive displacement
# opens the RH half toward -X. All seven matching RH shells move with their bank.
def bank(side):
    return {k for k,(_,_,meta) in engine.items() if k.startswith('case06.'+side+'.') or
            (k.startswith('ezi.main.') and k.endswith('.'+side)) or result['owners'].get(k)==side}
moving=bank('RH')
left=bank('LH')
shaft={k for k,(_,_,meta) in engine.items() if meta.get('body')=='crank'}
shaft.update(['ez.centre.crank.outlet','ez.centre.crank.snout'])
seal='ez.centre.rear.crank.seal'
def group(keys):return build({k:engine[k][:2] for k in sorted(keys)})
assert len(shaft)==29
assert max(engine[k][0][:,0].max() for k in moving)<.00001
assert min(engine[k][0][:,0].min() for k in left)>-.00001
assert not any(k in moving|left for k,v in result['owners'].items() if v=='pan')
a,b=group(moving),group(shaft)
stationary={}
hits(group(left),b,stationary,0)
assert not stationary,stationary
# The rear shoulder slides on the seal face while departing. Test volume,
# including at the closed position, instead of rejecting face contact.
sealParts=[]
for k in moving:
    v=engine[k][0]
    if v[:,1].max()>=176.99 and v[:,2].min()<=51.51 and v[:,2].max()>=-51.51:
        sealParts.append(k)
intrusions={}
touches=0
peak=0
for i in range(281):
    d=i*.5
    a[0].setTransform(fcl.Transform(np.eye(3),np.array([-d,0.,0.])))
    hits(a,b,intrusions,d)
    if d<=52:
        current=max(abs((shape(k).translate([-d,0,0])^shape(seal)).volume()) for k in sealParts)
        peak=max(current,peak)
        if any(shape(k).translate([-d,0,0]).min_gap(shape(seal),.02)<.001 for k in sealParts):touches+=1
print('Shaft',intrusions,'rear seal peak',peak,'touching samples',touches,flush=True)
assert not intrusions and peak<.001
result['translation']=dict(samples=281,stepMM=.5,endMM=140,crankDeg=0,
    moving=len(moving),stationaryBank=len(left),shaft=len(shaft),seal=seal,
    stationaryShells=[f'ezi.main.{j}.LH' for j in range(1,8)],
    movingShells=[f'ezi.main.{j}.RH' for j in range(1,8)],
    sealPeakMM3=round(peak,6),sealTouchingSamples=touches,shaftSurfaceHits=len(intrusions))
Path('dist/seam-fit.json').write_text(json.dumps(result,indent=2)+'\n',newline='\n')
