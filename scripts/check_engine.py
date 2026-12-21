"""Inspect the engine GLB in its crank-centred millimetre frame."""
from check_abs import *
from collections import Counter
d=load('dist/assets',['ez36'])
h=load('dist/assets',['upstream'])
obj={n:build({n:(v,f)})[0] for n,(v,f,m) in d.items()}
adj={n:set() for n in obj}
bad=[]
for n,(v,f,m) in d.items():
    mesh=trimesh.Trimesh(v,f,process=False)
    mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    if not mesh.is_volume or not mesh.nondegenerate_faces().all():bad.append(n)
bounds={n:(v.min(0),v.max(0)) for n,(v,f,m) in d.items()}
for x,y in combinations(obj,2):
    if np.any(bounds[x][1]+.04<bounds[y][0]) or np.any(bounds[y][1]+.04<bounds[x][0]): continue
    if fcl.collide(obj[x],obj[y],fcl.CollisionRequest(),fcl.CollisionResult()) or fcl.distance(obj[x],obj[y])<0.03:
        adj[x].add(y);adj[y].add(x)
st=[next(iter(obj))]
seen=set()
while st:
    z=st.pop()
    if z not in seen:seen.add(z);st.extend(adj[z])
print('volume or face issues',len(bad),bad[:10])
print('detached',len(d)-len(seen),sorted(set(d)-seen)[:45])
print(Counter(m['groupID'] for v,f,m in d.values()))
contacts={}
hits(build({n:(v+np.array([0,-267,590]),f) for n,(v,f,m) in d.items()}),build({n:(v,f) for n,(v,f,m) in h.items()}),contacts,0)
print(len(contacts),sorted(contacts)[:17])

assert not bad and len(seen)==len(d)==1225
assert set(contacts)=={('ez.'+side+'.exhaust.mounting.face','h6.'+side+'.port.'+str(j)+'.fire.ring') for side in ['LH','RH'] for j in [1,2,3]}
for side in ['LH','RH']:
    for j in [1,2,3]:
        v,_,meta=d['ez.'+side+'.cylinder.liner.'+str(j)]
        yz=v[:,1:]
        r=np.linalg.norm(yz-(yz.max(0)+yz.min(0))/2,axis=1)
        # Bore is tangent to the 192 flats, not circumscribed around the vertices.
        assert abs(r.min()*2*np.cos(np.pi/192)-92)<.001 and meta['boreMM']==92
        assert abs((yz.max(0)[0]+yz.min(0)[0])/2-((j-2)*98.4+(24.6 if side=='LH' else -24.6)))<.001
print('Six liner IDs and six exhaust contacts verified')
def key(label):return 'ez.centre.'+label
def center(label):
    lo,hi=bounds[key(label)]
    return (lo+hi)/2
def radial(label):
    v=d[key(label)][0]
    return np.linalg.norm(v[:,:2]-center(label)[:2],axis=1)

# All dimensions in the exported local frame. Geometric constraints only.
assert d[key('oil.filler.cap')][2]['catalogue']=='15255AA100'
for label in ['filler.neck','filler.seat','filler.gasket','cap.legend','cap.spigot']:
    assert np.linalg.norm(center(label)[:2]-center('oil.filler.cap')[:2])<.01,label
thread=np.linalg.norm(d[key('cap.thread')][0][:,:2]-center('filler.seat')[:2],axis=1)
assert radial('filler.seat').min()-thread.max()>.25
assert adj[key('filler.gasket')]=={key('filler.seat'),key('oil.filler.cap')}
assert adj[key('cap.legend')]=={key('oil.filler.cap')}
assert center('oil.filler.cap')[0]>center('dipstick.grip')[0]>0
# Test the common inclined axis in 3D, independent of the vertical filler axis.
a=center('guide.lip')-center('dipstick.guide')
a/=np.linalg.norm(a)
assert .24<a[0]<.4 and a[2]>.9
def from_guide(points):return np.linalg.norm(np.cross(points-center('dipstick.guide'),a),axis=-1)
assert from_guide(center('gauge.stem'))<.01
assert from_guide(d[key('dipstick.guide')][0]).min()>from_guide(d[key('gauge.stem')][0]).max()
assert adj[key('serpentine.belt')]=={key(x+'.rim') for x in ['idler','crank','steering.pump','alternator','ac.clutch','tensioner']}
assert center('spin.on.filter')[0]<center('heat.exchanger')[0]<0
assert sum(n.startswith(key('drive.plate.')) and n.endswith('.hex') for n in d)==8
for name in d:
    if name.endswith('.hex'):
        assert adj[name]=={name[:-3]+'seat'},(name,adj[name])

# LU-02562, ME-03440 and LU-02558. Prevent a return to a forward filter,
# a centred lower pan, a reversed drain or a misplaced filter with a valid mesh.
can=key('spin.on.filter')
lip=key('stamped.lip')
assert d[can][2]['catalogue']=='15208AA031' and d[can][2]['flats']==15
v=d[can][0]
axis=center('heat.exchanger')[1:]
for name in ['cooler.connector','filter.gasket','filter.base','filter.rolled.edge']:
    assert np.linalg.norm(center(name)[1:]-axis)<.02
band=v[abs(v[:,0]-v[:,0].min()-9.4)<.1,1:]
band=np.unique(band,axis=0)  # glTF splits vertices along UV seams
r=np.linalg.norm(band-axis,axis=1)
# The tool lands are bounded by rounded corners on the 80 mm shell.
assert abs(r.max()-40)<.001 and abs(v[:,0].min()+290)<.001
alpha=(np.arange(15)+.5)*2*np.pi/15
normals=np.stack([np.cos(alpha),np.sin(alpha)])
projection=(band-axis)@normals
flats=projection.max(axis=0)
assert np.allclose(flats,39.6,atol=.001)
assert np.all((abs(projection-flats)<.001).sum(axis=0)>=2)
assert 79<flats.min()*2<80
front,rear=(b[1] for b in bounds[lip])
# Registered to the new rounded ME-03441 lip, 24.65 mm aft of its nose.
assert abs(axis[0]+152)<.001 and abs(axis[0]-front-24.65)<.005 and rear>83
assert center('drain.plug.hex')[0]<0 and center('drain.plug.hex')[1]>0
assert sum(n.startswith(key('sump.')) and n.endswith('.hex') for n in d)==13
assert adj[key('filter.gasket')]=={key('filter.base'),key('heat.exchanger')}
d.update(load('dist/assets',['ez36-oil']))
# Check the displayed translation against the installed shell, engine and headers.
fixed={n:(v,f) for n,(v,f,m) in d.items() if m['groupID']!='filter' and m.get('section')!='cartridge'}
fixed.update({n:(v-[0,-267,590],f) for n,(v,f,m) in h.items()})
moving={n:(v,f) for n,(v,f,m) in d.items() if m['groupID']=='filter' or m.get('section')=='cartridge'}
nearby=build({n:(v,f) for n,(v,f) in fixed.items() if v[:,0].min()<-150 and v[:,1].min()<-80 and v[:,2].min()<-90})
for mm in range(1,85):
    obj=build({n:(v-[mm,0,0],f) for n,(v,f) in moving.items()})
    assert not fcl.collide(obj[0],nearby[0],fcl.CollisionRequest(),fcl.CollisionResult()),mm
print("Filter translation clear at 84 samples in engine and header study")

print('Filler, belt, rear plate and gauge passed')

# Inventory includes tangencies and the 0.03 mm tolerance. These are candidate
# relations, not a certificate that overlap depth or design intent is correct.
import csv
def relation(x,y):
    groups=sorted([d[x][2]['groupID'],d[y][2]['groupID']])
    names=x+' '+y
    if 'serpentine.belt' in names:return 'pulley wrap'
    if 'oring' in groups:return 'filler seal'
    if 'gasket' in groups or any(s in names for s in ['seal','gasket','o.ring']):return 'sealing interface'
    if '.hex' in names or '.seat' in names:return 'fastener or seat'
    if 'drive' in groups:return 'pulley assembly' if groups[0]==groups[1] else 'shaft interface'
    if 'rear' in groups or 'plate' in groups:return 'rear assembly'
    if 'cooling' in groups or 'service' in groups:return 'plumbing or switch'
    if 'accessories' in groups or 'hardware' in groups:return 'accessory or mount'
    if 'loom' in groups:return 'wiring or clip'
    if 'intake' in groups:return 'air or fuel system'
    if 'filler' in groups or 'cap' in groups or 'gauge' in groups:return 'oil controls'
    return 'casting or fitted detail'
rows=[(x,y,d[x][2]['groupID'],d[y][2]['groupID'],relation(x,y)) for x in sorted(adj) for y in sorted(adj[x]) if x<y]
with Path('dist/engine-contacts.csv').open('w',newline='',encoding='utf8') as fh:
    writer=csv.writer(fh,lineterminator='\n')
    writer.writerow(['part_a','part_b','assembly_a','assembly_b','review_family'])
    writer.writerows(rows)
print(len(rows),'contact candidates')
# Measure exported corners and bore paths, independent of Blender metadata.
import csv
rows=[]
def record(term,measured,target,basis,tolerance=.01):
    if target is not None:assert abs(measured-target)<=tolerance,(term,measured,target)
    rows.append((term,round(float(measured),4),target,basis))
for side,k in [('LH',1),('RH',-1)]:
    def part(name):return d['ez.'+side+'.'+name][0]
    deck=k*part('deck')[:,0]
    head=k*part('cylinder.head')[:,0]
    record(side+' block to deck',deck.max(),202,'ME-110 standard')
    record(side+' head thickness',np.ptp(head),124,'ME-92 standard',.05)
    record(side+' gasket stack',head.min()-deck.max(),1.2,'estimated')
    # The upper pan ears project beyond the lower casting below the deck.
    case=part('crankcase')
    face=case[case[:,2]>=part('deck')[:,2].min()-.001]
    assert abs(deck.min()-(k*face[:,0]).max())<.01
    centers=[]
    for j in range(1,4):
        v=part('cylinder.liner.'+str(j))
        yz=(v[:,1:].max(0)+v[:,1:].min(0))/2
        centers.append(yz[0])
        record(side+' station '+str(j),yz[0],(j-2)*98.4+k*24.6,'ME-03430 and photos 219-221, inferred')
        record(side+' liner '+str(j)+' max depth',202-min(k*v[:,0]),124,'ME-00586 scaled estimate')
        record(side+' bore '+str(j),2*norm(v[:,1:]-yz,axis=1).min()*np.cos(np.pi/192),92,'ME-2 nominal')
        assert abs((k*v[:,0]).max()-deck.max())<.01 and abs(yz[1])<.01
        for label in ['fire.ring.'+str(j),'coil.boot.'+str(j-1)]:
            w=part(label)[:,1:]
            assert norm((w.min(0)+w.max(0))/2-yz)<.01,label
    for j,pitch in enumerate(np.diff(centers)):
        record(side+' pitch '+str(j+1),pitch,98.4,'secondary EZ36D reference')
for i,label in enumerate(['overall width','overall length','overall height']):
    lo=min((a[i],n) for n,(a,b) in bounds.items())
    hi=max((b[i],n) for n,(a,b) in bounds.items())
    record(label,hi[0]-lo[0],None,'model only / '+lo[1]+' to '+hi[1])
assert sum(n.startswith('ez.centre.cover.screw.') and n.endswith('.hex') for n in d)==39
with Path('dist/engine-dimensions.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['feature','measured_mm','target_mm','basis'])
    w.writerows(rows)
