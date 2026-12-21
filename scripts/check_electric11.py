"""Check exported Phase 11 meshes and preserve the unresolved static contact register."""
from pathlib import Path
import json
from linked_sweep import *
import fcl
import trimesh
d=load('dist/assets',['structure','frames','epb','abs','motion','suspension','upstream','ez36','front-mount'])
d={k:(v+([0,-267,590] if k.startswith('ez.') else [0,0,0]),f) for k,(v,f,m) in d.items() if not k.startswith(('ref.apron','ref.shield','structure.pitch.')) and k!='epb.Fuel.saddle.tank.envelope'}
for name in ['fuel08','drive10','cooling07']:
 p=Path('.work')/name
 path=p if (p/(name+'.glb')).exists() else Path('dist/assets')
 assert (path/(name+'.glb')).exists(),name
 d.update({k:(v,f) for k,(v,f,m) in load(path,[name]).items()})
for n in ('drive10','fuel08','exhaust09'):
 for key in json.loads(Path('dist/systems/index.json').read_text())[n]['retire']:d.pop(key,None)
for key in ('ref.floor','structure.ub.heelPan','ref.wiper0','ref.wiper1','ref.rear.wiper','ref.hatch.pivot'):d.pop(key,None)
bounds={k:np.stack([v.min(0),v.max(0)]) for k,(v,f) in d.items()}
keys=list(d)
a,b=np.array(list(bounds.values())).transpose(1,0,2)
cache={}
def collisions(v,f):
 obj=build(dict(x=(v,f)))[0]
 out=[]
 for i in np.where(np.all((a<v.max(0)-.03)&(b>v.min(0)+.03),axis=1))[0]:
  k=keys[i]
  if k not in cache:cache[k]=build({k:d[k]})[0]
  if fcl.collide(obj,cache[k],fcl.CollisionRequest(),fcl.CollisionResult()):out.append(k)
 return out

def getAsset(name):
 path=Path('.work')/name
 if not (path/(name+'.glb')).exists():path=Path('dist/assets')
 return load(path,[name])
parts=getAsset('electric11')
assert len(parts)==515
from passages import solid
def battery(key):
 return parts['p11.electrical.'+key][0]
# 26-DL dimensions include both posts, excluding shield, clamps and hold-down.
shell=np.vstack([battery(key) for key in ('battery.case','battery.lid','positive.post','negative.post')])
assert np.allclose(np.ptp(shell,axis=0),np.array([6.8125,8.6875,7.6875])*25.4,atol=.001)
for sign,dia,y in [('positive',19.5,-394),('negative',17.9,-566)]:
 post=battery(sign+'.post')
 assert np.allclose(np.ptp(post,axis=0)[:2],dia,atol=.002)
 assert np.allclose((post.max(0)+post.min(0))[:2]/2,[426,y],atol=.002)
assert abs(shell[:,2].min()-battery('lh.battery.cradle')[:,2].max())<.001
print('Group 26 registered top-post envelope',np.round(np.ptp(shell,axis=0),4))
# Screen battery, clamps, hardware and all three cable exits as closed
# volumes. Intentional copper lug engagements are the only accepted overlaps.
battery_solids={k:solid(v,f) for k,(v,f,m) in parts.items()
 if (' · Battery' in m['drawing'] and 'box' not in k) or
 k in {'p11.wiring.battery.link','p11.wiring.battery.earth','p11.wiring.starter.feed'}}
assert len(battery_solids)==33
accepted={('p11.wiring.'+line,'p11.electrical.'+sign+'.cable.lug') for line,sign in
 [('battery.link','positive'),('starter.feed','positive'),('battery.earth','negative')]}
overlaps={(k,j) for k,x in battery_solids.items() for j,y in battery_solids.items()
          if k>j and (x^y).volume()>.01}
assert overlaps==accepted,overlaps^accepted
# Check the closed, assembled boxes, including their covers, in the final GLB.
panel={k:solid(v,f) for k,(v,f,m) in parts.items()
 if m["drawing"]=="WI-15 · WI-25393" or k.endswith(("lh.main.fuse.box","main.box.cover"))}
assert len(panel)==68,len(panel)
hits={(k,j) for k,x in panel.items() for j,y in panel.items() if k>j and (x^y).volume()>.01}
assert not hits,hits
print("Box solids",len(panel),"including covers, checked pairwise")
from scipy.spatial import cKDTree
base=load('dist/assets',['structure','frames'])
panels=np.vstack([base['structure.ub.'+k][0] for k in ['frontPan','heelPan','cargo']])
assert cKDTree(panels).query(base['ref.floor'][0])[0].max()<.001
lead=solid(*parts['p11.wiring.pump.branch'][:2])
for k,(v,f,m) in parts.items():
 if m['groupID']=='Structure':
  assert (lead^solid(v,f)).volume()<.001,k
assert {m['groupID'] for v,f,m in parts.values()}=={'electrical','wiring','lighting','Structure'}
for group,first,last in [('main.box.fuse',1,39),('cabin.fuse',1,33),('slow.blow.link',2,13)]:
 prefix='p11.electrical.'+group+'.'
 assert {key for key in parts if key.startswith(prefix) and key.removeprefix(prefix).isdigit()}=={prefix+str(i) for i in range(first,last+1)}
def check_contacts(code,expected):
 found=[trimesh.Trimesh(v,f,process=False) for k,(v,f,m) in parts.items() if m['part'].startswith(code+' ') and m['part'].endswith(('terminals','contact array'))]
 assert len(found)==1,code
 g=found[0]
 g.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
 assert len(g.split(only_watertight=True))==expected,code
for code,count in {'B134':34,'B135':35,'B136':35,'B137':31,'B54':35,'B55':35,'B280':34,'B281':35,'B21':54,'B22':16,'RH B3':5,'B471':3,'LH B477':8,'RH B487':8,'LH R28':4,'RH R26':4}.items():
 check_contacts(code,count)
register={}
for k,(v,f,m) in parts.items():
 assert k.startswith('p11.') and m['confidence']=='E'
 assert m['part'] and m['drawing']
 g=trimesh.Trimesh(v,f,process=False)
 g.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
 assert g.is_volume,k
 hits=collisions(v,f)
 if hits:register[k]=hits
pack=Path('.work/electric11')
pack.mkdir(exist_ok=True,parents=True)
(pack/'contacts.json').write_text(json.dumps(register,indent=2))
print(len(parts),'meshes',sum(len(l) for l in register.values()),'external surface candidates')
for k,hits in register.items():print(k,hits)
