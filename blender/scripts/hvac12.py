"""2010 US 3.6R AC HVAC study. Run Blender 4.5 -b --factory-startup -P blender/scripts/hvac12.py."""
import bpy,bmesh
from math import cos,sin,tau,pi
from mathutils import Vector as V
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='BR | HVAC · Phase 12'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
import numpy as np
def surface(m,name,c,metal,rough):
 # Periodic tile. Metals get light rolling streaks and polymers a pebbled grain.
 rng=np.random.default_rng(928+sum(map(ord,name)))
 n=256
 grain=rng.standard_normal((n,n))
 smooth=(grain+np.roll(grain,1,0)+np.roll(grain,1,1))/3
 if metal>.5:
  z=.28*grain+.72*sum(np.roll(grain,i,0) for i in range(12))/3.46
 elif name=='Filter paper':
  z=.55*grain+.45*sum(np.roll(grain,i,1) for i in range(6))/2.45
 else:z=.45*grain+smooth
 z=np.clip(z,-2.8,2.8)
 bump=.026 if metal>.5 else (.088 if name in ['Filter paper','Nitrile'] else .044)
 dx=(np.roll(z,1,1)-np.roll(z,-1,1))*bump
 dy=(np.roll(z,1,0)-np.roll(z,-1,0))*bump
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 def texture(label,data,y):
  im=bpy.data.images.new('AC '+name+' '+label,n,n,alpha=False)
  im.colorspace_settings.name='sRGB' if label=='Albedo' else 'Non-Color'
  if label=='Albedo':data=np.where(data<.0031308,data*12.92,1.055*data**(1/2.4)-.055)
  im.pixels.foreach_set(np.dstack((data,np.ones_like(z))).astype('f').ravel())
  im.pack()
  t=nodes.new('ShaderNodeTexImage');t.image=im;t.location=(-1030,y)
  return t.outputs[0]
 p=nodes.get('Principled BSDF')
 albedo=np.clip(np.array(c)*(1+.045*z[...,None]),0,1)
 normal=np.dstack((dx,dy,np.ones_like(z)))
 normal=.5+.5*normal/np.linalg.norm(normal,axis=2,keepdims=True)
 orm=np.dstack((np.ones_like(z),rough+.034*z,np.full_like(z,metal)))
 link(texture('Albedo',albedo,420),p.inputs['Base Color'])
 split=nodes.new('ShaderNodeSeparateColor');split.location=(-560,80)
 link(texture('ORM',orm,90),split.inputs[0])
 link(split.outputs[1],p.inputs['Roughness']);link(split.outputs[2],p.inputs['Metallic'])
 normal_map=nodes.new('ShaderNodeNormalMap');normal_map.location=(-560,-260)
 link(texture('Normal',normal,-260),normal_map.inputs['Color']);link(normal_map.outputs[0],p.inputs['Normal'])
mats={}
for name,c,metal,rough in [
 ('Polyamide',(.027,.033,.037),.04,.47),('Impeller',(.685,.66,.567),.03,.35),
 ('Nitrile',(.018,.02,.023),0,.74),('Anodized',(.086,.1,.12),.72,.41),
 ('Fin stock',(.21,.25,.27),.85,.4),('Aluminum',(.44,.46,.47),.87,.32),
 ('Zinc',(.49,.47,.4),.8,.33),('HDPE',(.72,.71,.6),0,.39),
 ('Filter paper',(.73,.725,.617),0,.8),('Connector',(.16,.17,.18),.08,.48),
 ('Safety orange',(.86,.24,.02),0,.5)]:
 m=bpy.data.materials.new('AC / '+name)
 m.use_nodes=True;m.diffuse_color=(*c,1)
 bs=m.node_tree.nodes['Principled BSDF']
 for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough)]:bs.inputs[k].default_value=v
 surface(m,name,c,metal,rough)
 mats[name]=m
def part(key,name,mat,vs,fs,bevel=0):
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
 uv=mesh.uv_layers.new(name='AC micrograin')
 for poly in mesh.polygons:
  axis=max(range(3),key=lambda j:abs(poly.normal[j]))
  for i in poly.loop_indices:
   q=mesh.vertices[mesh.loops[i].vertex_index].co
   uv.data[i].uv=(q[(axis+1)%3]/.114,q[(axis+2)%3]/.114)
 o=bpy.data.objects.new('p12.'+key,mesh)
 scene.collection.objects.link(o)
 mesh.materials.append(mats[mat])
 side='LH' if '.LH.' in o.name else 'RH' if '.RH.' in o.name else 'centre'
 for k,v in dict(occurrence=o.name,part=name,channel=side,groupID='hvac',section=section,finish=mat,drawing=drawing,confidence='E',basis='AC-2/3 blower and exchanger dimensions anchored. Installation coordinates and detailed profiles estimated.').items():o[k]=v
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
  part(k+('.fins' if kind else '.tubes'),'Corrugated fins' if kind else 'Flattened refrigerant tubes','Fin stock' if kind else 'Anodized',vs,fs)


section='refrigeration';drawing='AC-02352'
corrugations('condenser',(0,-789,623),620,300,16,32,100)
for side,s in [('LH',1),('RH',-1)]:
 cyl(side+'.header','Condenser manifold',(318*s,-789,623),Z,8,300,'Aluminum',0,40)
 for j,z in enumerate((493,751)):
  box(side+'.lug'+str(j),'Condenser stay',(326*s,-789,z),(16,7,29),'Aluminum')
  cyl(side+'.stud'+str(j),'Isolator sleeve',(329*s,-782,z),Y,5.5,7,'Nitrile',2)
  cyl(side+'.bolt'+str(j),'Stay bolt',(329*s,-776.5,z),Y,4.8,4,'Zinc',0,6)
# 190 cc internal volume at 30 mm bore
cyl('dryer','Receiver shell',(-352,-792,623),Z,16.5,269,'Aluminum',15)
for s in [-1,1]:
 cyl('plug'+str(s),'Receiver closure',(-352,-792,623+137*s),Z,16.5,5,'Anodized')
 cyl('seat'+str(s),'Receiver connection',(-330,-790,623+92*s),X,5,13,'Aluminum')
cyl('bag','Desiccant cartridge',(-352,-792,623),Z,14.95,259,'Impeller')
for i,z in enumerate([565,704]):
 box('pad'+str(i),'Condenser connection block',(333,-789,z),(15,16,22),'Aluminum',2)
 cyl('ring'+str(i),'HNBR connection seal',(342,-789,z),X,8.9,3,'Connector',4)
tube('high.pipe','Discharge pipe',[(343.5,-789,704),(365,-789,704),(366,-708,704),(371,-705,882),(340,-696,882),(340,-603,882)],8.7,'Aluminum',1.2,30)
tube('liquid','Liquid line to expansion valve',[(343.5,-789,565),(389,-789,565),(393,-725,565),(397,-722,906),(337,-627,907),(330,-410,906),(331,15,897),(316,323,899),(223,331,911),(189,367,872),(189,386,854)],5,'Aluminum',1.2,29)
tube('high','Compressor discharge hose',[(220.44,-462,819.74),(247,-462,808),(271,-460,874),(325,-498,882),(340,-553,882),(340,-603,882)],10,'Nitrile',2.4,25)
tube('low','Compressor suction hose',[(248.44,-433,819.22),(276,-433,808),(298,-432,898),(292,-310,895),(285,-137,879),(285,-71,879)],12,'Nitrile',4.2,32)
tube('low.pipe','Suction pipe',[(285,-71,879),(285,96,879),(258,301,903),(246,337,874),(187,344,823),(187,386,823)],10,'Aluminum',1.4,31)
for i,(x,y,z,r) in enumerate([(340,-603,882,10),(285,-71,879,12)]):
 cyl('ferrule'+str(i),'Crimp ferrule',(x,y,z),Y,r+1.3,38,'Aluminum',r)
 for j in [-1,1]:cyl('swage'+str(i)+str(j),'Beaded crimp',(x,y+13*j,z),Y,r+2,3,'Anodized',r+1.3)
 cyl('valve'+str(i),'Service port',(x,y+42,z+17),Z,6,22,'Zinc',2)
 cyl('cap'+str(i),['High side valve cap','Low side valve cap'][i],(x,y+42,z+34),Z,8,12,['Safety orange','Connector'][i],0,12)
section='heater';drawing='AC-02280'
for j in range(7):
 x=20*(j-3)
 box('plenum.rib'+str(j),'Case stiffener rib',(x,429,826),(2.2,4,68),'Polyamide',.7)
section='heater';drawing='AC-02274'
corrugations('evap',(0,390,800),293.1,171,38,20,78)
for s,side in [(1,'LH'),(-1,'RH')]:
 box(side+'.tank','Evaporator header',(s*150.55,390,800),(8,38,171),'Aluminum',3)
 box(side+'.heater.seal','Heater matrix end seal',(s*148.275,340,790),(12.55,27,100),'Nitrile',2)
box('TXV','Thermostatic expansion valve',(180,398,838),(38,24,51),'Aluminum',4)
for i,z in enumerate((823,854)):
 cyl('TXV.line'+str(i),'Evaporator union',(157.775,391,z),X,6,6.45,'Aluminum')
 cyl('TXV.bolt'+str(i),'Block screw',(202,398,z),X,5,6,'Zinc',0,6)
box('therm','Evaporator temperature sensor',(-55,414,807),(12,10,26),'Connector',2)
# Closed hollow plenum perimeter with a split face around the heater tubes.
for s,side in [(1,'LH'),(-1,'RH')]:
 for j,(yc,yw,zc,zh) in enumerate([(349,64,800,181),(404,46,763,107),(397,32,871,23)] if s==1 else [(372,110,740,61),(372,110,863,55)]):
  box(side+'.shell'+str(j),'Injection molded case half',(s*157,yc,zc),(4.9,yw,zh))
 for j,(xc,w) in enumerate([(112,85),(25,50)]):
  box(side+'.panel'+str(j),'Split heater cover',(s*xc,319,800),(w,4,181))
 for j,(z,h) in enumerate([(740,62),(841,99)]):box(side+'.web'+str(j),'Heater tube gland surround',(s*59.75,319,z),(19.5,4,h))
 cyl(side+'.gland','Heater tube grommet',(s*60,319,781),Y,10,4,'Nitrile',8)
box('sump','Drain tray',(0,372,712),(309.1,102,5),'Polyamide')
box('back','Removable evaporator cover',(0,423,786),(309.1,8,153),'Polyamide')
tube('drain','Condensate discharge hose',[(-130,367,709.5),(-139,360,641),(-170,300,605),(-180,265,546)],8,'Nitrile',2)
drawing='AC-02280'
box('septum','Central air divider',(0,362,802),(3,16,175))
for s,side in [(1,'LH'),(-1,'RH')]:
 box(side+'.blend','Air mix flap',(s*78,362,801),(150,3,114),'Impeller',1)
 cyl(side+'.shaft','Air mix axle',(s*88,362,801),X,3.1,169,'Anodized')
 box(side+'.servo','Air mix motor and gearbox',(s*172.5,338,766),(26,41,45),'Polyamide',5)
 cyl(side+'.cam','Mix door cam',(s*172,344,785),X,12,12,'Impeller')
 tube(side+'.rod','Air mix connecting link',[(s*173,344,785),(s*173,362,801)],3,'Impeller')
 box(side+'.socket','Actuator socket',(s*173,312,757),(18,11,14),'Connector')
box('mode.motor','Mode actuator',(173,407,771),(27,39,51),'Polyamide',6)
cyl('mode.gear','Mode lever quadrant',(187,406,775),X,19,6,'Impeller')
tube('mode.link','Selector link',[(191,406,775),(191,423,731),(156,423,731)],3,'Impeller')
box('mode.door','Footwell selector door',(0,414,731),(304,3,35))
cyl('mode.axle','Mode door shaft',(4,414,731),X,2.3,306,'Zinc')

drawing='AC-02281';section='blower'
c=V((-387,685,697))
for i in range(39):
 t=tau*i/39
 rows=[]
 for j in range(8):
  a=t+.11*(j/7)**2;u=V((cos(a),sin(a),0));v=Z.cross(u)
  rows.append([c+u*(57+j*18/7)+v*h+Z*z for h,z in [(-.75,-35.5),(.75,-35.5),(.75,35.5),(-.75,35.5)]])
 loft('blower.blade.'+str(i),'Sirocco fan vane',rows,'Impeller')
cyl('blower.lip','Intake reinforcing ring',c+Z*36.5,Z,75,2,'Impeller',56,96)
cyl('blower.wheel','Sirocco backplate',c-Z*36.5,Z,75,2,'Impeller',0,96)
cyl('blower.hub','Blower boss',c-Z*20,Z,14,31,'Impeller',5)
cyl('blower.spindle','Rotor shaft',c-Z*27,Z,5,54,'Zinc')
cyl('blower.pan','Volute base',c-Z*45,Z,103,5,'Polyamide',5.2,64)
cyl('blower.motor','Magnet motor',c-Z*79,Z,47,63,'Anodized')
cyl('blower.mount','Mount flange',c-Z*51,Z,74,7,'Polyamide',47)
box('blower.plug','Motor plug',c+Y*55-Z*88,(32,24,25),'Connector',3)
rows=[]
for i in range(76):
 a=.65+i*5.05/75;u=V((cos(a),sin(a),0))
 rows.append([c+u*(82+i*17/75+r)+Z*z for r,z in [(0,-42.5),(4,-42.5),(4,42.5),(0,42.5)]])
loft('volute','Scroll housing',rows,'Polyamide')
cyl('intake','Intake bell flange',c+Z*45,Z,103,5,'Polyamide',69,64)
def duct(k,name,rows,wall=3):
 # Hollow loft. Vector axes u and v carry half-span.
 def profile(p,u,v,offset):
  x=u.normalized()*(u.length-offset);y=v.normalized()*(v.length-offset)
  return [V(p)+i*x+j*y for i,j in [(-.9,-1),(.9,-1),(1,-.9),(1,.9),(.9,1),(-.9,1),(-1,.9),(-1,-.9)]]
 loft(k,name,[profile(*r,0) for r in rows]+[profile(*r,wall) for r in rows[::-1]],'Polyamide',True)
duct('scroll.neck','Fan discharge duct',[((-313,685,697),Y*52,Z*42.5),((-281,683,697),Y*47,Z*37),((-248,592,750),Y*41,Z*29),((-206,497,782),Y*33,Z*22),((-182,402,803),Y*22,Z*28),((-159.45,398,803),Y*23,Z*33.2)])
duct('filter.box','Filter tray',[((c+Z*47.5),X*90,Y*86),((c+Z*54),X*100,Y*95),((c+Z*95),X*100,Y*95)])
rows=[]
for i in range(63):rows.append([c+V((x,(i/62-.5)*184,(57 if i%2 else 81)+z)) for x,z in [(-97,-.35),(-97,.35),(97,.35),(97,-.35)]])
loft('filter.media','Pleated cabin air filter',rows,'Filter paper')
box('filter.cover','Filter service cover',c+Y*98+Z*68,(205,6,44),'HDPE',2)
for j in range(-2,3):
 box('filter.rib'+str(j),'Molded reinforcing rib',c+Y*102+Z*(68+8*j),(156,2,1.6),'Impeller',.5)
for x in [-1,1]:
 box('filter.latch'+str(x),'Retaining clip',c+Y*104+Z*68+X*x*91,(12,6,18),'Connector')
box('recirc','Recirculation flap',c+Z*87,(185,175,3),'Impeller')
cyl('flap.pin','Inlet damper axle',c+Z*87,X,3,201,'Anodized')
box('flap.motor','Intake actuator',c-X*113+Z*78,(26,62,37),'Polyamide',4)
box('transistor','Power transistor',c-Y*93,(42,22,34),'Connector',4)
box('relay','Fan relay',c-Y*118,(23,28,31),'Polyamide',2)
drawing='AC-02170/171';section='distribution'
duct('screen','Windscreen demister',[((0,336,890.5),X*155,Y*18),((0,337,948),X*262,Y*22),((0,339,989),X*480,Y*13)])
duct('panel','Panel outlet plenum',[((0,371,890.5),X*155,Y*17),((0,372,936),X*161,Y*16)])
for s,side in [(1,'LH'),(-1,'RH')]:
 duct(side+'.demist','Side window demist duct',[((152*s,374,911),Y*17,Z*15),((395*s,378,917),Y*16,Z*19),((621*s,378,934),Y*16,Z*23)])
 duct(side+'.vent','Center register duct',[((74*s,385,912),X*65,Z*17),((74*s,389,912),X*67,Z*19),((74*s,397,912),X*68,Z*21)])
 duct(side+'.foot','Footwell outlet',[((105*s,427,742),X*43,Z*28),((188*s,493,706),X*46,Z*22),((246*s,523,637),X*55,Z*24)])
 duct(side+'.rear','Rear heater duct',[((188*s,493,706),X*27,Z*18),((278*s,533,628),X*34,Z*16),((311*s,680,542),X*37,Z*15),((322*s,1210,490),X*59,Z*16)])
section='refrigeration';drawing='AC-02352'
for side,x,y,z,r in [('low',285,0,879,10)]:
 cyl(side+'.holder','Rubber isolated pipe support',(x,y,z),Y,r+4,14,'Nitrile',r)
 box(side+'.bracket','Refrigerant line stay',(x+26,y,z),(25,14,3),'Zinc')
 cyl(side+'.bolt','Clamp fastener',(x+31,y,z+4.5),Z,5,6,'Zinc',0,6)
section='heater';drawing='AC-02280'
tube('aspirator','In-car temperature sensor aspirator tube',[(143,427,807),(151,461,807),(152,498,786),(90,558,763),(74,598,763)],8,'Impeller',1.3)
box('cabin.sensor','Cabin air thermistor',(74,605,763),(24,14,20),'Connector',2)
for i in range(3):box('cabin.vent'+str(i),'Sensor grille',(74,613,757+i*6),(22,2,2),'Polyamide',.4)
print('HVAC components',len(scene.objects))
bpy.ops.export_scene.gltf(filepath=str(ROOT/'.work/hvac12/hvac12.glb'),export_format='GLB',export_extras=True,export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/systems/Hvac12.blend'),compress=True)
