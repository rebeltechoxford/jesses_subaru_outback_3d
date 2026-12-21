import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'
import {assemble} from '../anatomy-parts.js'

const status=document.getElementById('status'),renderer=new T.WebGLRenderer({antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(1.75,devicePixelRatio))
renderer.toneMapping=T.ACESFilmicToneMapping
renderer.toneMappingExposure=1.14
document.body.append(renderer.domElement)
const scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.025,45),orbit=new OrbitControls(camera,renderer.domElement)
scene.environment=new T.PMREMGenerator(renderer).fromScene(new RoomEnvironment(),.04).texture
scene.environmentIntensity=.72
scene.add(new T.HemisphereLight(0xfff6eb,0xc7a27b,.96))
const sun=new T.DirectionalLight(0xfff6e6,2.25);sun.position.set(4,7,3);scene.add(sun)
const cage=new T.Group(),gear=new T.Group(),chassis=new T.Group()
scene.add(cage,gear,chassis)
const V=(x,y,z)=>new T.Vector3(x,z,-y)
const mat=(color,metalness=.46,roughness=.45)=>new T.MeshStandardMaterial({color,metalness,roughness})
const orange=mat(0xfa4107,.32,.32),graphite=mat(0x272a27),alloy=mat(0x959a8d,.76),lens=mat(0xffefbd,.12,.21)
const unit=new T.Vector3(0,1,0)
function mesh(parent,geo,m,p){
 const obj=new T.Mesh(geo,m);obj.position.copy(V(...p));parent.add(obj);return obj
}
function bar(a,b,r=.028,m=orange,parent=cage){
 const p=V(...a),q=V(...b),axis=q.clone().sub(p)
 const tube=mesh(parent,new T.CylinderGeometry(r,r,axis.length(),18),m,a)
 tube.position.lerp(q,.5);tube.quaternion.setFromUnitVectors(unit,axis.normalize());return tube
}
function rail(pts,r,m,parent=cage){
 pts.forEach((p,i)=>{if(i)bar(pts[i-1],p,r,m,parent);if(i&&i<pts.length-1)mesh(parent,new T.SphereGeometry(r||.028,16,10),m||orange,p)})
}
const box=(p,w,d,h,m,parent=cage)=>mesh(parent,new T.BoxGeometry(w,h,d),m,p)
for(const s of [-1,1]){
 const P=(x,y,z)=>[x*s,y,z], A=P(.73,.51,.46),B=P(.71,.54,1.02),C=P(.56,1.04,1.57),D=P(.56,1.89,1.57),E=P(.755,2.02,.45),F=P(.69,1.98,1.05),G=P(.69,2.77,1.01)
 rail([A,B,C,D,F,E,A],.032)
 rail([P(.59,3.43,.62),P(.75,3.65,.69),P(.73,3.73,.53),P(.56,3.53,.45)])
 rail([D,G,P(.59,3.43,.62),P(.56,3.53,.45),P(.53,2.98,.36),P(.55,2.47,.4),E])
 rail([F,G,P(.56,2.48,.45)],.023)
 rail([A,P(.75,1.88,.86),F],.023)
 rail([B,P(.735,.96,.83),E],.023)
 rail([B,P(.64,.075,1.025),P(.58,-.59,.95),P(.53,-.82,.68),P(.61,-.93,.53),P(.61,-.8,.34),P(.52,-.46,.36),P(.58,-.59,.95)])
 rail([P(.61,-.93,.53),P(.67,-.52,.91),P(.69,.22,.925),A],.019)
 rail([C,[-s*.55,1.76,1.57]],.017)
 rail([D,[-s*.57,2.03,.51]],.02)
 rail([P(.62,.58,.41),P(.64,1.91,.41)],.026,graphite)
 bar(P(.56,-.82,.69),P(.56,-.9,.69),.097,graphite)
 bar(P(.56,-.91,.69),P(.56,-.9,.69),.081,lens)
 box(P(.54,3.65,.695),.18,.08,.08,mat(0xd51d0f))
 box(P(.38,1.46,.41),.46,.65,.055,graphite)
 bar(P(.42,1.07,1.58),P(.42,1.07,1.69),.016,graphite,gear)
}
for(const [w,y,z,r] of [[.73,3.73,.53,.033],[.75,3.65,.69,.024],[.61,-.93,.53,.033],[.61,-.8,.34,.028],[.53,-.82,.68,.022],[.71,.54,1.02,.028],[.56,1.04,1.57,.03],[.56,1.89,1.57,.03],[.69,1.98,1.05,.032],[.755,2.02,.45,.032],[.69,2.77,1.01,.03],[.59,3.43,.62,.03],[.56,3.53,.45,.027]])bar([-w,y,z],[w,y,z],r)
box([0,1.2,.362],1.39,1.43,.036,graphite)
box([0,2.56,.905],1.205,1.22,.04,graphite)
box([0,1.07,1.681],.95,.09,.086,graphite,gear)
for(let i=0;i<18;i++)box([-.425+i*.05,1.021,1.681],.043,.014,.051,lens,gear)
for(let i=-4;i<=4;i++)bar([i*.085,-.927,.53],[i*.085,-.8,.34],.011,alloy)

const shade=document.createElement("canvas");shade.width=shade.height=256
const ctx=shade.getContext('2d'),g=ctx.createRadialGradient(128,128,0,128,128,128)
g.addColorStop(0,'#241f16da');g.addColorStop(.56,'#312c2385');g.addColorStop(1,'#51423100')
ctx.fillStyle=g;ctx.fillRect(0,0,256,256)
const tex=new T.CanvasTexture(shade)
function shadow(x,y,w,d,opacity){
 const m=mesh(scene,new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:tex,opacity,transparent:true,depthWrite:false}),[x,y,-.004]);m.rotation.x=-Math.PI/2
}
shadow(0,1.28,3.6,6.35,.78)
for(const y of [0,2.74])for(const x of [-.775,.775])shadow(x,y,.74,1.08,1)
let current=0,spin=false,ready=false
function draw(){if(ready)renderer.render(scene,camera)}
const buttons=[...document.querySelectorAll('#cameras button')]
function view(i){
 current=i
 const target=[V(0,1.3,.77),V(.21,1.23,.91),V(0,1.3,.8),V(0,1.42,.8)][i]
 const dir=[V(.94,-1,.49),V(.87,.22,.61),V(1,0,.06),V(-.78,1,.58)][i].normalize()
 const distance=Math.max([8.1,3.35,8,8.1][i]*Math.min(1.27,1+.23*Math.max(0,camera.aspect-1.45)),[8,3.7,9.4,8.3][i]/camera.aspect)
 camera.position.copy(target).addScaledVector(dir,distance);orbit.target.copy(target);orbit.update()
 buttons.forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
 draw()
}
function resize(){
 renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();view(current)
}
orbit.maxPolarAngle=1.64;orbit.minDistance=.55;orbit.maxDistance=35;orbit.addEventListener('change',draw)
onresize=resize;resize()
buttons.forEach((b,i)=>b.onclick=()=>view(i))
function step(){if(spin){orbit.update();requestAnimationFrame(step)}}
document.querySelectorAll('#modes button').forEach((b,i)=>b.onclick=()=>{
 const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on)
 if(i<2)[cage,gear][i].visible=on
 else {orbit.autoRotate=spin=on;orbit.autoRotateSpeed=1.35;step()}
 draw()
})
async function build(){
 const loader=new GLTFLoader()
 const [ms,seat,wheel,can]=await Promise.all([assemble(['structure','frames','suspension','motion','front-mount','ez36','drive10','fuel08','cooling07','steering06','exhaust09','electric11']),...['seat','sports-steering-wheel','jerry-can'].map(s=>loader.loadAsync('./'+s+'.glb').then(g=>g.scene))])
 for(const m of ms){
   const {occurrence:id,system,section}=m.userData
   if(['Body','Cabin'].includes(system))continue
   if(id.startsWith("p11.") && !(/^(Battery|Engine fuses|Fan & DRL|Starter)$/.test(section)||id.startsWith("p11.Structure.")||/p11.wiring.(charge|battery|starter|engine)/.test(id)))continue
   if(id.startsWith('structure.ub.apron')||id.includes('quarter.trim'))continue
   if(id.startsWith("p06.column.") && /steering.wheel.rim|airbag|badge|spoke|controls|switch\.|paddle/.test(id))continue
   if(id.startsWith("structure.ub.") && m.material.color){m.material=m.material.clone();m.material.color.multiplyScalar(.31)}
   if(id.startsWith("ref.front.LH.")&&m.userData.system==="Wheels"){
     const spare=m.clone()
     spare.rotation.z=Math.PI/2
     spare.position.set(.18,.27,-2.68)
     gear.add(spare)
   }
   chassis.add(m)
 }
 for(const s of [-1,1]){
   const chair=seat.clone();chair.position.copy(V(s*.38,1.46,.436));chair.scale.set(.99,.895,.89)
   chair.traverse(m=>{if(m.isMesh){m.material=m.material.clone();m.material.color.set(0x4e5259)}});gear.add(chair)
 }
 wheel.position.copy(V(.41,1.254,.835));wheel.rotation.y=Math.PI;wheel.rotation.x=.54;gear.add(wheel)
 can.traverse(m=>{if(m.isMesh)m.material.color.set(0x6e803e)});can.position.copy(V(.355,2.323,.932));can.rotation.y=Math.PI/2;gear.add(can)
 for(const y of [2.225,2.416])rail([[.252,y,.933],[.252,y,1.312],[.451,y,1.312],[.451,y,.933]],.011,graphite,gear)
 status.remove();ready=true;draw()
}
build().catch(e=>{console.error(e);status.textContent="Model unavailable · Reload to retry"})
