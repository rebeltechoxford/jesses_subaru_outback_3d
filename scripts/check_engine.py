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

assert not bad and len(seen)==len(d)==625
assert set(contacts)=={('ez.'+side+'.exhaust.mounting.face','h6.'+side+'.port.'+str(j)+'.fire.ring') for side in ['LH','RH'] for j in [1,2,3]}
for side in ['LH','RH']:
    for j in [1,2,3]:
        v,_,meta=d['ez.'+side+'.cylinder.liner.'+str(j)]
        yz=v[:,1:]
        r=np.linalg.norm(yz-(yz.max(0)+yz.min(0))/2,axis=1)
        assert abs(r.min()*2-92)<.01 and meta['boreMM']==92
print('Six liner IDs and six exhaust contacts verified')
