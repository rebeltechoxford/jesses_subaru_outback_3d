"""Phase 12 hvac. Inspect solids, dimensions, swept blade envelopes and vehicle interfaces."""
import numpy as np, trimesh, fcl
from linked_sweep import load, build, rot, Z
from pathlib import Path
out=Path('.work/hvac12')
root=Path('dist/assets')
a=load(out if (out/'hvac12.glb').exists() else root,['hvac12'])
d=load(root,['structure','frames','ez36','ez36-valves','ez36-timing','ez36-oil','front-mount','abs','epb','upstream'])
for s in ['cooling07','fuel08','drive10','electric11','electrical11','steering09']:
 sub=Path('.work')/s
 base=sub if (sub/(s+'.glb')).exists() else root
 if (base/(s+'.glb')).exists():print('including',s);d.update(load(base,[s]))
for k,(v,f,meta) in list(d.items()):
 if k.startswith('structure.pitch.') or (k.startswith('ref.') and any(kw in k for kw in ['apron1','apron2','shield10','shield11','shield20','shield21'])):del d[k];continue
 if k.startswith(('ez.','tm.','oil.','vt.')):v=v+[0,-267,590]
 if (v.max(0)<[-730,-850,240]).any() or (v.min(0)>[730,1500,1130]).any():del d[k]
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
print('HVAC',len(a),'invalid',bad,'external',pairs,len(touch),flush=True)
def get(k):return a['p12.'+k][0]

assert len(a)==179 and not bad
assert np.allclose(np.ptp(get('evap.tubes'),axis=0),[293.1,38,171],atol=.001)
assert np.allclose(np.ptp(get('condenser.tubes'),axis=0),[620,16,300],atol=.001)
assert np.allclose(np.ptp(get('blower.lip'),axis=0),[150,150,2],atol=.001)
assert abs(get('blower.lip')[:,2].max()-get('blower.wheel')[:,2].min()-75)<.001
center=np.array([-387,685,697])
blades=[k for k in a if k.startswith("p12.blower.blade.")]
assert len(blades)==39
disk=build({k:(a[k][0]-center,a[k][1]) for k in blades})[0]
fixed=build({k:g[k][:2] for k,(lo,hi) in boxes.items() if (lo<center+[76,76,38]).all() and (hi>center-[76,76,38]).all() and k not in blades and k not in {'p12.blower.lip','p12.blower.wheel','p12.blower.hub','p12.blower.spindle'}})
hits=[]
for j in range(360):
 disk.setTransform(fcl.Transform(rot(Z,j*np.pi/180),center))
 if hit(disk,fixed[0]):hits.append(j)
assert not hits
print('blade collisions',len(hits))
adj={k:set() for k in a}
for k in a:
 for j in a:
  if k<j and near(k,j,.27) and fcl.distance(col(k),col(j))<.27:
   adj[k].add(j);adj[j].add(k)
seen=set()
for k in a:
 if k in seen:continue
 stack={k};comp=set()
 while stack:
  j=stack.pop();comp.add(j);stack.update(adj[j]-comp)
 seen.update(comp)
 print('component',len(comp),sorted(comp)[:8]);assert len(comp)==len(a)


allowed={('p12.high','ez.centre.ac.stub.0'),('p12.low','ez.centre.ac.stub.1')}
for side in ['RH','LH']:
 allowed.update({('p12.'+side+'.heater.seal','p07.'+side+'.box'),('p12.'+side+'.gland','p07.'+side+'.spout')})
assert set(pairs)==allowed, set(pairs)^allowed
for k,j in [('filter.media','scroll.neck'),('RH.rear','blower.motor'),('liquid','low.pipe'),('RH.servo','scroll.neck')]:
 assert not hit(col('p12.'+k),col('p12.'+j)),(k,j)
print('Verified two compressor and four heater interfaces. Internal surface contacts',len(touch))
