"""Registration of the H6 cradle support. Vehicle coordinates in mm."""
from engine_motion import ASSETS, ANGLES, CLAMP, PIPE, nearest, build, load, hits, norm, rot, np, fcl, radians, Path, json
import trimesh

body=load(ASSETS)
front=load(ASSETS,['front-mount'])
engine=load(ASSETS,['ez36','ez36-internals','ez36-timing','ez36-valves','ez36-oil'])
pipes=load(ASSETS,['abs'])
origin=np.array(json.loads(Path('engine-report.json').read_text())['crankMM'])
def center(data,key):
    v=data[key][0]
    return (v.min(0)+v.max(0))/2
def surface(data, offset=0, choose=lambda n,m: True):
    return build({n:(v+offset,f) for n,(v,f,m) in data.items() if choose(n,m)})
def overlap(a,b):
    pairs={}
    hits(a,b,pairs,0)
    return sorted(pairs)
for n,(v,f,m) in front.items():
    t=trimesh.Trimesh(v,f,process=False)
    t.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
    assert t.is_volume and t.nondegenerate_faces().all(),n
# The bolt extends farther on the nut side. Locate rotation at the sleeve.
pin=center(front,'fit.centre.inner.sleeve')
pad=center(engine,'ez.centre.front.mount')+origin
pad[1]=engine['ez.centre.front.mount'][0][:,1].min()+origin[1]
assert norm((pin-center(front,'fit.centre.through.pin'))[1:])<.01
assert norm(pin-center(front,'fit.centre.isolator.shell'))<.01
tail=center(body,'structure.gear.cap')
tail[0]=0
checks=[]
def check(name,actual,target):
    checks.append(dict(span=name,measuredMM=round(float(actual),4),referenceMM=target,
                       differenceMM=round(float(actual-target),4)))
for side,across,diagonal in [('RH',422,1391),('LH',420,1406)]:
    p,q=[np.array(body['structure.ub.'+side+'.'+k+'.flange'][2]['anchorMM']) for k in ['front','at']]
    key='fit.'+side+'.saddle.boss.0'
    seat=np.array(front[key][2]['anchorMM'])
    assert norm(center(front,key)[:2]-seat[:2])<.01
    check(side+' sill to 93',seat[2]-310,45)
    check(side+' 72 to 93 projected',p[1]-seat[1],49)
    check(side+' 72 to 93 diagonal',norm(p-seat),across)
    check(side+' 93 to 78 projected',q[1]-seat[1],1375)
    check(side+' 93 to 78 diagonal',norm(q-seat),diagonal)
arm=surface(front,choose=lambda n,m:m['groupID']=='isolator')
fixed=surface(front,choose=lambda n,m:m['groupID']=='bracket')
eng=surface(engine,origin)
base=surface(body,choose=lambda n,m:not n.startswith('structure.pitch.'))
# The preview substitutes the new mount for the provisional pitch assembly.
# Record the excluded meshes separately along with what literal superposition
# would produce. The remaining registered structure is checked without exclusions.
old={n:v for n,v in body.items() if n.startswith('structure.pitch.')}
assembly=surface(front)
legacy=overlap(assembly,surface(old)) if old else []
exhaust=load(ASSETS,['upstream'])
header=surface(exhaust)
static={
    'armEngine':overlap(arm,eng),
    'armStructure':overlap(arm,base),
    'bracketStructure':overlap(fixed,base),
    'bracketEngine':overlap(fixed,eng),
    'armBracket':overlap(arm,fixed),
    'mountExhaust':overlap(assembly,header),
    'mountABS':overlap(assembly,surface(pipes)),
    'engineExhaust':overlap(eng,header)
}
# GLB coordinates come from two local origins. Allow sub-micron plane
# roundoff and require all three bearing faces below in the joint audit.
joint=json.loads(Path('dist/mount-joint.json').read_text())
for item in ['ez.centre.front.mount','ez.centre.front.mount.-32.5.seat','ez.centre.front.mount.32.5.seat']:
    assert ['fit.centre.tapered.arm',item] in joint['touches']
assert all(a=='fit.centre.tapered.arm' and b in {
    'ez.centre.front.mount','ez.centre.front.mount.-32.5.seat',
    'ez.centre.front.mount.32.5.seat'} for a,b in static['armEngine'])
assert static['bracketStructure']==[('fit.centre.cradle.flange','structure.bow'+s) for s in ('','.rib0','.rib1')]
assert static['armBracket']==[('fit.centre.bonded.cushion','fit.centre.inner.sleeve')]
for key in ('armStructure','bracketEngine','mountExhaust','mountABS'):
    assert not static[key], (key,static[key])

# Recover translation from exported header rings and drilled seats instead
# of assuming the nominal 82 mm pitch. Fit circles to the machined walls.
ports=[]
pairs=[]
def xyz(v):
    return np.round(v,4).tolist()

for side in ('LH','RH'):
    face='ez.'+side+'.exhaust.mounting.face'
    seat=engine[face][0]
    for i in (1,2,3):
        name='h6.'+side+'.port.'+str(i)+'.fire.ring'
        pairs.append((face,name))
        ring=center(exhaust,name)
        ring[2]=exhaust[name][0][:,2].max()
        offsets=seat[:,:2]-(ring-origin)[:2]
        wall=seat[np.abs(norm(offsets,axis=1)-18)<.1,:2]
        assert len(wall)>=12, name
        a,b,c=np.linalg.lstsq(np.column_stack([2*wall,np.ones(len(wall))]),
                             np.sum(wall**2,axis=1),rcond=None)[0]
        assert abs(np.sqrt(a*a+b*b+c)-18)<.01
        port=np.array([a,b,seat[:,2].min()])
        inferred=ring-port
        residual=norm(inferred-origin)
        ports.append(dict(ring=name,ringMM=xyz(ring),portMM=xyz(port+origin),
                          inferredCrankMM=xyz(inferred),errorMM=round(float(residual),4)))
        assert residual<.01,(name,ring,port,origin)
assert static['engineExhaust']==pairs
# Verify that the engine coordinate origin is on the modeled crank axis.
assert norm(center(engine,'ez.centre.crank.snout')[[0,2]])<.01
assert norm(center(engine,'ez.centre.machined.bell.face')[[0,2]])<.01

# No soft-cushion stiffness assumption. The alloy shell, cast ribs and arm
# follow the engine while both ears, the pin and the inner sleeve stay fixed.
rigid=surface(front,choose=lambda n,m:m['groupID']=='isolator' and n!='fit.centre.bonded.cushion')
ears=surface(front,choose=lambda n,m:n.endswith('.clevis.ear'))
hard=surface(pipes,choose=lambda n,m:m['role']=='fixed')
line=surface(pipes,choose=lambda n,m:n==PIPE)
clamp=surface(engine,origin,choose=lambda n,m:n==CLAMP)
structure=surface(body,choose=lambda n,m:n not in old and not n.startswith('running.') and m.get('layer')!='wheel')

def measure(a,b):
    result=nearest(a,b)
    if result['localMM']:
        result['localMM']=xyz(np.array(result['localMM'])-origin)
    return result

def sweep(pivot,axis):
    rows=[]
    for angle in ANGLES:
        R=rot(axis,radians(angle))
        delta=pivot-R@pivot
        T=fcl.Transform(R,delta)
        for obj in (rigid,eng,clamp,header):
            obj[0].setTransform(T)
        rows.append(dict(
            degrees=angle,crankShiftMM=xyz(R@origin+delta-origin),pinShiftMM=xyz(R@pin+delta-pin),
            armBracket=measure(rigid,fixed), armEars=measure(rigid,ears),
            armStructure=measure(rigid,base), armABS=measure(rigid,hard),
            engineBracket=measure(eng,fixed), exhaustBracket=measure(header,fixed),
            structure=measure(eng,structure), abs=measure(eng,hard), clamp=measure(clamp,line)
        ))
    return rows

motion=sweep(origin,np.array([0.,1.,0.]))
alternate=sweep(pin,tail-pin)
assert motion[3]==alternate[3]
for row in alternate:
    assert norm(row['pinShiftMM'])<.001
# The independent coupled sweep must have used this version of the engine.
coupled=json.loads(Path('dist/engine-motion.json').read_text())
assert norm(origin-coupled['crankMM'])<.001
for row,ref in zip(motion,coupled['rolls'],strict=True):
    assert row['degrees']==ref['degrees']
    for label in ['structure','abs','clamp']:
        assert abs(row[label]['mm']-ref[label]['mm'])<.001,(label,row,ref)

notes=[
    'Vehicle mm with +X left, +Y aft and +Z up. Projected and diagonal checks use provisional readings and model anchors.',
    'Six port centers and crank alignment check registration between modeled assets. They do not establish real installed coordinates.',
    'Front mount replaces the provisional structure.pitch group. Static contacts identify mating surfaces, not penetration depths.',
    'Motion rotates the power unit around the crank axis. Alternate rotates around the assumed front pin to rear cap line at neutral suspension. Neither axis or range is measured.',
    'pinShiftMM tracks the center of the rotating outer shell relative to the stationary through pin. The bonded cushion is omitted from rigid motion checks.',
    'Nearest points localMM are relative to the original crank. Zero with named contacts indicates touching or crossing triangles. Header clearance against the bracket assumes a rigid header.',
    'See support-sweep.json for the separate alternate wheel sweep. Mount compliance, rear transmission fit, loads, heat and tool access remain unverified.'
]
result=dict(crankMM=xyz(origin),pinMM=xyz(pin),tailMM=xyz(tail),padMM=xyz(pad),
            checks=checks,parts=len(front),static=static,ports=ports,
            superseded=dict(meshes=len(old),pairsIfOverlaid=len(legacy)),
            motion=motion,alternate=alternate,notes=notes)
Path('dist/engine-mounts.json').write_text(json.dumps(result,indent=2)+'\n',newline='\n')
print('mount parts',len(front),'registered ports',len(ports),'retired',result['superseded'])
for label,rows in [('motion',motion),('alternate',alternate)]:
    print(label,[(r['degrees'],k,item['contacts']) for r in rows for k,item in r.items()
                 if isinstance(item,dict) and item['contacts']])
