"""2010 US 3.6R CO(H6DO) cooling study. Run Blender 4.5 -b --factory-startup -P blender/scripts/cooling07.py."""
import bpy,bmesh
from math import cos,sin,tau,pi
from mathutils import Vector as V
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='BR | Cooling system · Phase 07'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
mats={}
for name,c,metal,rough in [
 ('Polyamide',(.027,.033,.037),.04,.47),('Impeller',(.685,.66,.567),.03,.35),
 ('Nitrile',(.018,.02,.023),0,.74),('Anodized',(.086,.1,.12),.72,.41),
 ('Fin stock',(.21,.25,.27),.85,.4),('Aluminum',(.44,.46,.47),.87,.32),
 ('Zinc',(.49,.47,.4),.8,.33),('HDPE',(.72,.71,.6),0,.39),
 ('Yellow',(.97,.55,.015),.01,.43),('Connector',(.16,.17,.18),.08,.48),
 ('Safety orange',(.86,.24,.02),0,.5),('ATF brass',(.51,.26,.071),.68,.4)]:
 m=bpy.data.materials.new('CO / '+name)
 m.use_nodes=True;m.diffuse_color=(*c,1)
 bs=m.node_tree.nodes['Principled BSDF']
 for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough)]:bs.inputs[k].default_value=v
 mats[name]=m
section='radiator'
drawing='CO-02604'
def part(key,name,mat,vs,fs,bevel=0):
 if section in ('radiator','fans','reservoir'):
  vs=[V(p)+V((0,12,-26)) for p in vs]
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata([tuple(p) for p in vs],[],fs)
 mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bevel:
  bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=3,clamp_overlap=True)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='EAR_CLIP')
 assert all(e.is_manifold and e.is_contiguous for e in bm.edges),key
 assert bm.calc_volume(signed=True)>0,key
 for e in bm.edges:e.smooth=e.calc_face_angle(0)<.61
 for f in bm.faces:f.smooth=True
 for v in bm.verts:v.co*=.001
 bm.to_mesh(mesh);bm.free();mesh.update()
 o=bpy.data.objects.new('p07.'+key,mesh)
 scene.collection.objects.link(o)
 mesh.materials.append(mats[mat])
 side='LH' if '.LH.' in o.name else 'RH' if '.RH.' in o.name else 'centre'
 for k,v in dict(occurrence=o.name,part=name,channel=side,groupID='cooling',section=section,finish=mat,drawing=drawing,confidence='E',basis='CO(H6DO) H6 radiator core and fan diameters specified. Installation coordinates and detailed profiles estimated.').items():o[k]=v
 return o
def box(k,name,p,s,mat='Polyamide',b=1.2,axes=(X,Y,Z)):
 a,bx,c=[V(d)*w*.5 for d,w in zip(axes,s)]
 v=[V(p)+i*a+j*bx+t*c for t in [-1,1] for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
 return loft(k,name,[v[:4],v[4:]],mat,b=b)
def strip(rows,loop=False):
 n=len(rows[0]); count=len(rows)
 faces=[]
 for j in range(count if loop else count-1):
  a=j*n;b=((j+1)%count)*n
  for i in range(n):
   t=(i+1)%n;faces.append((a+i,a+t,b+t,b+i))
 if not loop:faces+=[tuple(range(n)),tuple(range((count-1)*n,count*n))]
 return [p for row in rows for p in row],faces
def loft(k,name,rows,mat,loop=False,b=0):return part(k,name,mat,*strip(rows,loop),b)
def circ(p,axis,R,n=36):
 a=axis.normalized();u=a.orthogonal().normalized();v=a.cross(u)
 return [V(p)+R*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)]
def cyl(k,name,p,a,r,l,mat='Polyamide',inner=0,n=36):
 a=a.normalized();rows=[circ(V(p)+a*x*l/2,a,r,n) for x in (-1,1)]
 if inner:rows.extend(circ(V(p)+a*x*l/2,a,inner,n) for x in (1,-1))
 return loft(k,name,rows,mat,bool(inner))
def tube(k,name,ps,r,mat='Nitrile',thick=0,bend=22):
 vs=list(map(V,ps));pts=[vs[0]]
 for i,p in enumerate(vs[1:-1],1):
  a,b=vs[i-1]-p,vs[i+1]-p
  c=p+a.normalized()*min(bend,.47*a.length)
  d=p+b.normalized()*min(bend,.47*b.length)
  for j in range(8):
   f=j/7;pts.append(c*(1-f)**2+2*p*f*(1-f)+d*f*f)
 pts.append(vs[-1]);rows=[];axes=[];last=None
 for i,p in enumerate(pts):
  a=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  u=last.rotation_difference(a)@u if last else a.orthogonal().normalized()
  v=a.cross(u);last=a
  axes.append([u*cos(j*tau/20)+v*sin(j*tau/20) for j in range(20)])
 rows=[[p+r*d for d in ds] for p,ds in zip(pts,axes)]
 if thick:rows.extend([[p+(r-thick)*d for d in ds] for p,ds in reversed(list(zip(pts,axes)))])
 return loft(k,name,rows,mat,bool(thick))
def clamp(k,p,a,r):
 cyl(k,'Constant tension clamp',p,a,r+1.2,8,'Zinc',r)
 for i in [-1,1]:box(k+'.ear'+str(i),'Spring tab',V(p)+Z*(r+2.9)+X*i*2,(1.5,7,5.2),'Zinc',.45)
def corrugations(k,p,w,h,d,tubes,folds):
 # Stamped flattened tubes with a repeating full-depth zigzag folded ribbon between them.
 for kind in range(2):
  vs=[];fs=[]
  for j in range(tubes if not kind else tubes-1):
   dz=(h-1.4)/(tubes-1); z=-h/2+j*dz+.7
   if kind:
    line=[(w*(i/(folds*2)-.5),z+(.77 if i%2==0 else dz-.77)) for i in range(folds*2+1)]
    rows=[[V(p)+V((x,y*d*.47,f+u)) for y,u in [(-1,-.07),(-1,.07),(1,.07),(1,-.07)]] for x,f in line]
   else:
    rows=[[V(p)+V((x*w*.5,y*d*.5,z+u*.7)) for y,u in [(-1,-1),(-1,1),(1,1),(1,-1)]] for x in (-1,1)]
   v,f=strip(rows);off=len(vs);vs+=v;fs.extend([tuple(i+off for i in face) for face in f])
  if k=='core':vs=[V((x[2]-p[2],x[1],p[2]-x[0])) for x in vs]
  part(k+('.fins' if kind else '.tubes'),'Corrugated fins' if kind else 'Flattened coolant tubes','Fin stock' if kind else 'Anodized',vs,fs)

cy=-777;cz=662
corrugations('core',(0,cy,cz),349.2,689.8,16,81,74)
for s in [-1,1]:
 tag='upper' if s>0 else 'lower'
 z=cz+s*193.6
 box(tag+'.header','Crimped header plate',(0,cy,cz+s*176.6),(700,35,4),'Aluminum',1)
 box(tag+'.tank','Formed end tank',(0,cy,z),(698,37,30),'Polyamide',6)
 for i in range(30):
  box(f'{tag}.tab{i}','Header crimp',(-333.5+23*i,cy-19.5,cz+s*180),(12,2,9),'Zinc',.65)
 for side,x in [('LH',265),('RH',-265)]:
  key=tag+'.'+side
  h=cz+s*208.6
  cyl(key+'.pin','Locating pin',(x,cy,h+s*9),Z,6,18)
  cyl(key+'.bush','Rubber cushion',(x,cy,h+s*9),Z,14,18,'Nitrile',6)
  if s==1:
   box(key+'.stay','Upper radiator bracket',(x,cy+19,h+20),(32,35,4),'Anodized',1)
   cyl(key+'.bolt','Upper bracket bolt',(x,cy+29,h+25),Z,7,6,'Zinc',0,6)
  else:
   box(key+'.socket','Lower radiator isolator foot',(x,cy,h-20.5),(33,30,5),'Anodized',2)
 box(tag+'.reinforcement','Core edge rail',(s*347,cy,cz),(4,16,349.2),'Anodized',.85)
for k,x in [('LH',80),('RH',-245)]:
 cyl(k+'.atf','ATF cooler union',(x,-731.75,489.5),Y,6.4,53.5,'ATF brass',4.1)
 cyl(k+'.seat','ATF cooler seat',(x,-755.5,489.5),Y,10,6,'Zinc',6.4,6)
cyl('drain','Drain cock',(-309,-752,468),Y,8,13)
box('drain.key','Drain key',(-309,-743,468),(21,5,5),'Polyamide',1)
for key,x,z,r in [('RH.in',-88,855.6,14),('LH.in',121,855.6,14),('LH.out',243,468.4,18)]:
 cyl(key+'.mouth','Hose socket',(x,-745.25,z),Y,r,26.5,'Polyamide',r-3)
for i,(r,l,z,mat) in enumerate([(16,13,877.1,'Polyamide'),(21,6,886.6,'Zinc'),(15,.8,890,'Safety orange')]):
 cyl('cap.'+str(i),'Radiator pressure cap' if i else 'Filler neck',(210,cy,z),Z,r,l,mat)
for i in [-1,1]:box('cap.lug'+str(i),'Cap tab',(210+23*i,cy,886.6),(7,10,5),'Zinc',1)

drawing='CO-02628';section='fans'
for key,x,count in [('LH',171,5),('RH',-171,7)]:
 side='Main' if x>0 else 'Sub'
 mid=V((x,-748,cz))
 cyl(key+'.shroud',side+' fan shroud',(x,-749,cz),Y,168.5,40,'Polyamide',164,112)
 # Corner closeouts from the molded mouth to the rectangular frame.
 rows=[]
 for p,square in [(-757,False),(-757,True),(-751,True),(-751,False)]:
  rows.append([V((x+cos(t)*r,p,cz+sin(t)*r)) for t in [tau*i/112 for i in range(112)]
               for r in [(168.3/max(abs(cos(t)),abs(sin(t))) if square else 168.25)]])
 loft(key+'.apron','Shroud corner baffle',rows,'Polyamide',True)
 cyl(key+'.hub',side+' fan hub',mid,Y,48,39,'Impeller',0,64)
 cyl(key+'.nut','Rotor nut',(x,-769.5,cz),Y,9,4,'Zinc',0,6)
 cyl(key+'.rotor','Rotor drive',(x,-723.25,cz),Y,9,10.5,'Zinc')
 cyl(key+'.motor',side+' motor · 200 W',(x,-696,cz),Y,47,44,'Anodized')
 cyl(key+'.housing','Motor carrier',(x,-709,cz),Y,53,14,'Polyamide',47)
 cyl(key+'.rear','Brush holder',(x,-670,cz),Y,36,8,'Polyamide')
 for i in range(count):
  rows=[]
  for j in range(15):
   t=j/14;r=47.9+112.1*t;row=[]
   for k in range(24):
    a=tau*k/24; u=cos(a)
    phi=(i+.1)*tau/count-.36*t**1.8+(.20+.085*t+.044*sin(pi*t))*u*5/count
    h=(9+2*t)*u+3.4*(1-u*u)+1.85*sin(a)
    row.append(mid+V((r*cos(phi),h,r*sin(phi))))
   rows.append(row)
  blade=loft(key+'.blade.'+str(i+1),side+' fan blade '+str(i+1),rows,'Impeller')
  blade['nominalDiameterMM']=320
 for i in range(8):
  a=tau*i/8;u=cos(a)*X+sin(a)*Z;v=cos(a)*Z-sin(a)*X
  rows=[]
  for r,y in [(52.9,-711),(127,-721),(165,-733)]:
   rows.append([mid+u*r+Y*(y+748+h)+v*j for j,h in [(-2,-4),(2,-4),(2,4),(-2,4)]])
  loft(key+'.rib'+str(i),'Shroud motor rib',rows,'Polyamide')
 for s in [-1,1]:
  box(key+'.tab.'+str(s),'Shroud ear',(x,-748,cz+s*171.4),(42,30,6),'Polyamide',1)
  cyl(key+'.bolt.'+str(s),'Fan retaining bolt',(x,-729.5,cz+s*171.4),Y,5,7,'Zinc',0,6)
  box(key+'.clip.'+str(s),'Fan clip',(x,-765,cz+s*173.4),(24,5,5),'Polyamide',1)
 box(key+'.motorPlug','Motor connector',(x,-660,cz),(21,12,15),'Connector')
 tube(key+'.lead','Fan lead',[(x,-654,cz),(x,-642,cz+4),(x-18,-648,cz+53),(x-58,-661,cz+108),(x-103,-665,cz+135),(x-120,-679,cz+135)],3.1,bend=10)
 box(key+'.socket','Fan plug',(x-120,-689,cz+135),(24,20,16),'Connector')
box('bridge','Twin fan bridge',(0,-749,cz),(5.5,35,19))
box('controller','Fan control module',(-291,-710,817),(73,22,60),'Anodized',3)
for i in range(10):box('controller.fin'+str(i),'Driver cooling rib',(-322+i*6.8,-695,817),(2,8,51),'Aluminum',.6)
tube('jumper','Main fan control harness',[(-254.5,-710,805),(-200,-703,816),(-61,-704,817),(20,-708,804),(51,-699,797)],3.2)
section='reservoir';drawing='CO-02570'
profile=[(360,-673,550,22,19),(364,-673,569,29,21),(366,-673,771,34,23),(372,-673,803,40,24),(372,-673,826,38,21),(367,-673,838,15,15)]
def oval(x,y,z,r,s):return [V((x+r*cos(tau*i/48),y+s*sin(tau*i/48),z)) for i in range(48)]
loft('recovery','Coolant recovery reservoir · nominal 0.45 L',[oval(*p) for p in profile],'HDPE')
cyl('recovery.neck','Reservoir neck',(367,-673,845),Z,15,14,'HDPE',12)
cyl('recovery.cap','Recovery tank cap',(367,-673,856),Z,19,8,'Yellow',4.5)
for j in range(3):
 box('recovery.tick'+str(j),'Molded level mark',(366,-651.5+.56*j,623+58*j),(18,1.8,2),'HDPE',.5)
box('recovery.stay','Reservoir carrier',(333,-706,685),(12,48,25),'Polyamide',2)
tube('overflow','Overflow + recovery hose',[(226,-777,877),(241,-777,877),(264,-707,877),(317,-696,877),(367,-673,877),(367,-673,838)],4.5,thick=1.25,bend=15)
drawing='CO-02604';section='hoses'
# Independent cast head outlets connect to the two radiator sleeves.
# The fitted profiles are exported by scripts/hot_outlets.py.
import json
for key,(v,f) in json.loads((ROOT/'.work/hot06/cooling.json').read_text()).items():
 side,kind=key[4:].split('.',1)
 if kind=='in.mouth':
  bpy.data.objects.remove(bpy.data.objects[key],do_unlink=True)
  section='radiator'
  part(key[4:],side+' upper radiator neck','Polyamide',[V(p)-V((0,12,-26)) for p in v],f)
  section='hoses'
 elif kind=='upper':part(key[4:],side+' upper radiator hose','Nitrile',v,f)
 else:part(key[4:],side+(' clamp ear' if 'ear' in kind else ' upper hose clamp'),'Zinc',v,f)
tube('return','Lower radiator hose',[(243,-720,442.4),(243,-652,442.4),(226,-597,395),(219,-535,395),(219,-496,395)],21,thick=3,bend=38)
clamp('return.clamp',(243,-707,442.4),Y,21)
clamp('return.lower',(219,-510,395),Y,21)
section='heater';drawing='CO-02609'
corrugations('heater',(0,340,790),264,100,27,20,34)
for i,side in [(-1,'RH'),(1,'LH')]:
 x=60*i
 box(side+'.box','Heater end tank',(137*i,340,790),(10,27,100),'Polyamide',2)
 cyl(side+'.spout','Heater matrix pipe',(x,307.25,781),Y,8,38.5,'Aluminum',6)
 clamp(side+'.hose.clamp',(x,273,781),Y,10.5)
for side,x,y,z,dest in [('LH',147,-27,718,60),('RH',99,35,732,-60)]:
 tube(side+'.heater',side+' heater hose',[(x,y,z),(x,90,z),(dest,205,781),(dest,288,781)],10.5,thick=2.5,bend=38)
 clamp(side+'.outlet',(x,y+17,z),Y,10.5)
print('Cooling components',len(scene.objects))
bpy.ops.export_scene.gltf(filepath=str(ROOT/'.work/hot06/new/cooling07.glb'),export_format='GLB',export_extras=True,export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'.work/hot06/new/Cooling07.blend'),compress=True)
