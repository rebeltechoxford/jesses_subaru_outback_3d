"""Phase 07 cooling. Inspect solids, dimensions, swept blade envelopes and vehicle interfaces."""
import numpy as np, trimesh, fcl, json
from linked_sweep import load, build, rot, Y
from pathlib import Path
out=Path('.work/cooling07')
root=Path('dist/assets')
a=load(out if (out/'cooling07.glb').exists() else root,['cooling07'])
d=load(root,['structure','frames','ez36','ez36-valves','ez36-timing','ez36-oil','front-mount','abs','epb','upstream'])
for k,(v,f,meta) in list(d.items()):
 if k.startswith('structure.pitch.') or (k.startswith('ref.') and any(kw in k for kw in ['apron1','apron2','shield10','shield11','shield20','shield21'])):del d[k];continue
 if k.startswith(('ez.','tm.','oil.','vt.')):v=v+[0,-267,590]
 if (v.max(0)<[-456,-850,315]).any() or (v.min(0)>[456,410,1000]).any():del d[k]
 else:d[k]=(v,f,meta)
g={**a,**d}
boxes={k:(v.min(0),v.max(0)) for k,(v,f,_) in g.items()}
cache={}
def col(k):
 if k not in cache:cache[k]=build({k:g[k][:2]})[0]
 return cache[k]
def hit(a,b):
 return bool(fcl.collide(a,b,fcl.CollisionRequest(),fcl.CollisionResult()))
def near(k,j,gap=0):
 x,y=boxes[k];s,t=boxes[j]
 return np.all(y+gap>=s) and np.all(x-gap<=t)
pairs=[];touch=[];bad=[]
for k,(v,f,m) in a.items():
 mesh=trimesh.Trimesh(v,f,process=False);mesh.merge_vertices(merge_tex=True,merge_norm=True,digits_vertex=5)
 if not mesh.is_volume or not mesh.nondegenerate_faces(height=1e-6).all():bad.append(k)
 for j in g:
  if (j in a and j<=k) or not near(k,j,.06):continue
  if hit(col(k),col(j)):
   if j in d:pairs.append((k,j))
   else:touch.append((k,j))
print('Cooling',len(a),'invalid',bad,'external',pairs,len(touch),flush=True)
def get(k):return a['p07.'+k][0]
assert len(a)==220 and not bad
assert set(pairs).issubset({('p07.RH.heater','ez.centre.water.outlet'),('p07.LH.upper','ez.centre.head.outlet.LH'),('p07.RH.upper','ez.centre.head.outlet.RH'),('p07.LH.heater','ez.centre.heater.return'),('p07.return','ez.centre.lower.water.neck')})
assert np.allclose(np.ptp(get('core.tubes'),axis=0),[689.8,16,349.2],atol=.001)
assert np.allclose(np.ptp(get('heater.tubes'),axis=0),[264,27,100],atol=.001)
print('Core',np.ptp(get('core.tubes'),axis=0))
for side,num,x in [('LH',5,171),('RH',7,-171)]:
 group='p07.'+side+'.blade.'
 center=np.array([x,-736,636])
 blades=[k for k in a if k.startswith(group)]
 assert len(blades)==num
 radius=max(np.linalg.norm((a[k][0]-center)[:,[0,2]],axis=1).max() for k in blades)
 assert abs(radius-160)<.001
 disk=build({k:(a[k][0]-center,a[k][1]) for k in blades})[0]
 fixed=build({k:g[k][:2] for k,(lo,hi) in boxes.items() if (lo<center+[162,20,162]).all() and (hi>center-[162,20,162]).all() and k not in blades and k!='p07.'+side+'.hub'})
 hits=[]
 for j in range(360):
  disk.setTransform(fcl.Transform(rot(Y,j*np.pi/180),center))
  if hit(disk,fixed[0]):hits.append(j)
 print(side,num,radius,'blade collisions',len(hits));assert not hits
adj={k:set() for k in a}
for k in a:
 for j in a:
  if k<j and near(k,j,.27) and fcl.distance(col(k),col(j))<.27:
   adj[k].add(j);adj[j].add(k)
components=[]
seen=set()
for k in a:
 if k in seen:continue
 stack={k};comp=set()
 while stack:
  j=stack.pop();comp.add(j);stack.update(adj[j]-comp)
 seen.update(comp)
 print('component',len(comp),sorted(comp)[:8]);components.append(comp)
# Separate supply and return at the firewall. No shared radiator header.
assert len(components)==2
assert any({'p07.LH.upper','p07.RH.upper','p07.core.tubes'}<=g for g in components)
assert any({'p07.LH.heater','p07.RH.heater','p07.heater.tubes'}<=g for g in components)
