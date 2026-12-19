"""Geometry and kinematic regression for the EZ36D valvetrain, mm and degrees."""
import csv,json,math
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import fcl,trimesh,numpy as np
from linked_sweep import load,build,rot,Y
from check_abs import hits

root=Path('dist')
d=json.loads((root/'valvetrain.json').read_text())
ref=json.loads(Path('crank-reference.json').read_text())['values']
v=load(root/'assets',['ez36-valves'])
ext=load(root/'assets',['ez36','ez36-timing','ez36-internals'])
target=build({n:a[:2] for n,a in ext.items()})
by=defaultdict(dict)
assert len(v)==422 and len(d['valves'])==24 and d['firing']==ref['firingOrder']['value']
for name,(p,f,m) in v.items():
    by[m['channel'],m['kind'],m['motion']][name]=(p,f)
    mesh=trimesh.Trimesh(p,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    assert mesh.is_volume and mesh.nondegenerate_faces(height=1.e-7).all(),name
built={k:build(z) for k,z in by.items()}
pairs={}
for a,sub in built.items():hits(sub,target,pairs,0)
for a,b in combinations(by,2):
    if a[0]==b[0]:hits(built[a],built[b],pairs,0)
print('initial contacts',len(pairs),list(pairs)[:7],flush=True)
assert not pairs
# Sweep each independent degree of freedom. The lobe support test below
# checks moving tappets rather than freezing them under a rotating nose.
# Static piston crowns are invalid targets at arbitrary lifts. Test their
# synchronized planes separately below. Keep all other nearby surfaces.
liftTarget=build({n:a[:2] for n,a in ext.items() if '.piston' not in n})
empty=np.zeros(3)
def shift(body,theta,c,offset=empty):
    R=rot(Y,math.radians(theta))
    body[0].setTransform(fcl.Transform(R,c-R@c+offset))

for bank,b in d['banks'].items():
    for kind,g in d['events'].items():
        q=bank,kind
        C=np.array([b['k']*d['camX'],0,(1 if kind=='intake' else -1)*d['camZ']])
        def subset(motion,match=lambda n:True):
            return build({n:a for n,a in by[q+(motion,)].items() if match(n)})
        cam=subset('cam',lambda n:'.avcs.' not in n)
        fixed=built[q+('fixed',)]
        lobes=subset('cam',lambda n:n.endswith('.lobe'))
        for angle in range(360):
            shift(cam,angle,C)
            hits(cam,target,pairs,angle)
            # Journals are concentric with the caps. Only the lobe envelope varies here.
            shift(lobes,angle,C)
            hits(lobes,fixed,pairs,angle)
        print(bank,kind,'cam',len(pairs),list(pairs)[:5],flush=True)
        vane=subset('cam',lambda n:'.avcs.' in n)
        pin=subset('pin')
        shell=subset('stator')
        for step in range(abs(g['range'])+1):
            phase=math.copysign(step/2,g['range'])
            shift(vane,phase,C)
            shift(pin,phase,C,-1.32*Y if step else empty)
            for a in (vane,pin):
                hits(a,shell,pairs,phase)
                hits(a,target,pairs,phase)
        # Valve faces, tips, collets, retainers and tappets translate as a set.
        axis=np.array(next(x['axis'] for x in d['valves'] if x['bank']==bank and x['kind']==kind))
        moving=build({n:(p+axis*v[n][2]['initial'],f) for n,(p,f) in by[q+('lift',)].items()})
        for lift in np.linspace(0,g['lift'],41):
            shift(moving,0,empty,-axis*lift)
            hits(moving,fixed,pairs,lift)
            hits(moving,liftTarget,pairs,lift)
        print(bank,kind,'lift and phaser',len(pairs),list(pairs)[:6],flush=True)
assert not pairs,pairs.keys()
# Valve/piston tests use the most outboard point of a flat piston plane,
# so they also bound intermediate phasing independently on both banks.
r=ref['throwMM']['value'];length=ref['rodLengthMM']['value']
deg=np.arange(721)
report={'meshes':len(v),'angles':721,'cams':4,'valves':24,'camSteps':360,'liftSteps':41,
        'phaserSteps':{'intake':51,'exhaust':41},'crossGroupPairs':len(pairs),
        'methods':['Triangle checks at initial pose, then shaft rotation, relative vane travel and axial valve strokes separately.',
        'Each lobe measured against its own bucket plane at half-degree cam increments. Spring travel and coil gaps are geometric estimates.',
        'Piston and opposing valve bounds checked for each whole crank degree and every whole degree of independent AVCS travel.',
        'No thermal, oil-pressure, inertial, tolerance-stack or engine control model.'], 'results':[]}
rows={'base':[],'mid':[],'extreme':[]}
def lift_curve(theta,g):
    x=((theta-g['mid']+360)%720-360)/(2*g['half'])
    return np.maximum(0,g['rise']*np.maximum(0,1-x*x)**g['exponent']-g['lash'])
for i,val in enumerate(d['valves']):
    n=val['n'];kind=val['kind'];g=d['events'][kind]
    b=d['banks'][val['bank']]['k'];s=1 if kind=='intake' else -1
    tag=f"vt.{val['bank']}.{kind}.{n}{val['slot']}."
    P,A=np.array(val['origin']),np.array(val['axis'])
    C=P+g['distance']*A
    theta=deg-120*d['firing'].index(n)
    lift=lift_curve(theta,g)
    init=v[tag+'valve'][2]['initial']
    assert abs(init-lift[0])<1.e-4 and abs(lift.max()-g['lift'])<1.e-7
    valve=v[tag+'valve'][0]+init*A
    assert abs(np.ptp(valve@A)-g['length'])<.001
    lobe=np.unique((v[tag+'lobe'][0]-C)[:,[0,2]],axis=0)
    # Rotate the follower normal into the cam's local frame.
    ang=np.deg2rad(deg/2)
    directions=np.array([-A[0]*np.cos(ang)+A[2]*np.sin(ang),-A[0]*np.sin(ang)-A[2]*np.cos(ang)])
    h=(lobe@directions).max(0)
    plane=-((v[tag+'bucket'][0]+init*A-C)@A).max()
    gap=plane+lift-h
    assert abs(h.min()-18)<.001 and abs(h.max()+18-g['height'])<.001
    assert gap.min()>0 and gap[lift>0].max()<.022,(tag,gap.min(),gap[lift>0].max())
    assert np.ptp((v[tag+'bucket'][0]-P)[:,1])>32.9
    a=np.deg2rad(theta)
    piston=r*np.cos(a)+np.sqrt(length**2-(r*np.sin(a))**2)+ref['compressionHeightMM']['value']
    phases=np.linspace(0,g['range'],abs(g['range'])+1)
    advanced=lift_curve(theta[:,None]+phases[None,:],g)
    pistonGap=(b*valve[:,0]).min()-b*A[0]*advanced-piston[:,None]
    centerGap=(s*valve[:,2]).min()-s*A[2]*advanced
    # Opposed valves checked in pairs below. Their peaks cannot coincide.
    springPitch=(27.76-advanced.max())/5.25
    assert springPitch>3.2 and pistonGap.min()>0,(tag,pistonGap.min())
    report['results'].append(dict(id=tag[:-1],peakMM=g['lift'],pistonPlaneMinMM=round(float(pistonGap.min()),4),
         followerMinMM=round(float(gap.min()),5),springHeightMinMM=round(31-g['lift'],3),
         springPitchMinMM=round(float(springPitch),4)))
    if kind=='intake':
        if val['slot']=='A':opposing={}
        opposing[val['slot']]=centerGap.min(1)
    else:
        between=opposing[val['slot']]+centerGap.min(1)
        assert between.min()>0
        report['results'][-1]['opposingPlaneMinMM']=round(float(between.min()),4)
    if val['slot']=='A':
        for label,j in [('base',0),('mid',len(phases)//2),('extreme',-1)]:
            rows[label].append(advanced[:,j])
with (root/'valve-sweep.csv').open('w',newline='') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['phase','crank_deg']+[str(val['n'])+'_'+val['kind']+'_mm' for val in d['valves'] if val['slot']=='A'])
    for key,series in rows.items():
        for degree in deg:w.writerow([key,degree]+[round(float(v[degree]),6) for v in series])
(root/'valve-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
print('valvetrain passed',min(v['pistonPlaneMinMM'] for v in report['results']))
