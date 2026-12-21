import {BufferGeometry, Float32BufferAttribute, Vector3, MeshStandardMaterial, Group, Mesh, MeshBasicMaterial, CurvePath, LineCurve3, TubeGeometry, SphereGeometry} from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import context from "./dist/purge-context.json";
import report from "./dist/purge-fit.json";

// The throttle study supplies its already loaded comparison meshes. Keep the comparison
// meshes out of all stock counts, picking and exports when the view closes.
export function purgeStudy(panel,root,parts,point,redraw) {
  const bar=document.createElement("div");
  bar.className="ref-row frame-actions";
  bar.hidden=true;
  panel.querySelector("[data-timing]").after(bar);
  const compare=document.createElement("div");
  compare.className="ref-row frame-actions";
  compare.hidden=true;
  compare.innerHTML=`<button data-roll-axis>Crank</button>
    <input type="range" min="-3" max="3" step=".25" value="3" aria-label="Engine roll degrees" data-purge-roll style="flex:1;width:0;min-width:50px">
    <button data-purge-attach>Fixed</button>`;
  bar.after(compare);
  const slider=compare.querySelector("input"),axisButton=compare.querySelector("[data-roll-axis]");
  const attachment=compare.querySelector("[data-purge-attach]");
  let rollAxis="crank",mounted=false;
  const sample=()=>report.roll.find(r=>r.axis===rollAxis&&r.deg===slider.valueAsNumber);
  axisButton.onclick=()=>{rollAxis=rollAxis==="crank"?"support":"crank";redraw(false);};
  attachment.onclick=()=>{mounted=!mounted;redraw(false);};
  slider.oninput=()=>redraw(false);
  const modes={
    fit:["Fit","purgeFit",[[6,121,134],[216,260,276]],"Manifold purge valve","Trial bends differ from the drawing. Both hoses follow the manifold. The pipe ends at a stub."],
    A:["A · Pipe","purgePipe",[[64,158,181],[215,252,263]],"A · Evaporation pipe","The amber probe follows the estimated bend to the pipe stub. Tap A again to check bolt access."],
    driver:["A · Pipe","purgeAccess",[[60,148,196],[130,296,254]],"A · Bolt access","Hose A crosses the orange tool envelope in this trial. The bend and tool size are estimates. Tap A for the bore."],
    B:["B · Inlet","purgeHose",[[25,139,154],[120,242,239]],"B · Intake manifold","The blue probe follows hose B to the nipple. Both hose ends are engine mounted. Bends are estimates."],
    gap:["Gap","purgeGap",[[22,143,161],[85,232,211]],"Nipple · "+report.candidate.mm.toFixed(2)+" mm","The orange line marks the shortest modeled clearance to the flange. Tap Gap again for the hose."],
    hose:["Gap","purgeLine",[[23,151,163],[81,218,216]],"Hose · "+report.hose.mm.toFixed(2)+" mm","The orange line spans the gap to the throttle flange. Tap Gap again for the manifold nipple."],
    roll:["Roll","purgeOld",[[20,125,150],[85,237,231]],"Original hose",""],
    plug:["E4","purgePlug",[[86,180,190],[129,246,233]],"E4 · Two-way connector","Pin 1 is yellow with blue. Pin 2 is red with green. Tap E4 again for the terminals and copper."],
    copper:["E4","purgePlug",[[94,192,199],[122,240,230]],"E4 · Contacts","The two blades enter separate receptacles. Tap E4 again to restore the insulation and blue housing."],
  };
  const traces=new Group();
  traces.visible=false;
  root.add(traces);
  function trace(key,points,radius,color){
    const line=new CurvePath();
    const p=points.map(point);
    p.slice(1).forEach((v,i)=>line.add(new LineCurve3(p[i],v)));
    const mat=new MeshBasicMaterial({color,depthTest:!["gap","hose"].includes(key)});
    const m=new Mesh(new TubeGeometry(line,Math.max(1,p.length*5),radius,12,false),mat);
    m.name=key;
    if(["gap","hose"].includes(key)){
      m.renderOrder=900;
      for(const v of p){
        const end=new Mesh(new SphereGeometry(.00122,16,12),mat);
        end.position.copy(v);
        end.renderOrder=900;
        m.add(end);
      }
    }
    traces.add(m);
  }
  for(const [a,b,r] of report.toolMM){
    trace("driver",[a,b],r/1000,0xff7600);
    const tool=traces.children.at(-1);
    tool.material.transparent=true;
    tool.material.opacity=.58;
    tool.material.depthWrite=false;
  }
  trace("A",report.routes.A.points,.00138,0xff9028);
  trace("B",report.routes.B.points,.00138,0x008ee5);
  trace("gap",report.candidate.localMM,.00043,0xff6300);
  trace("hose",report.hose.localMM,.00043,0xff6300);
  // Witness points for the old hose. Its body-fixed control is transformed
  // into the engine frame, keeping the flange stationary while inspecting.
  const witness=new Group(),orange=new MeshBasicMaterial({color:0xff5900,depthTest:false});
  const ends=[0,1].map(()=>new Mesh(new SphereGeometry(.00083,18,12),orange));
  const line=new Mesh(new TubeGeometry(new LineCurve3(new Vector3(),new Vector3(0,1,0)),1,.00038,12,false),orange);
  witness.add(...ends,line);
  for(const o of witness.children)o.renderOrder=910;
  witness.visible=false;
  root.add(witness);
  function positionGap(){
    const pair=mounted?report.originalHose.localMM:sample().witness;
    const [p,q]=pair.map(point);
    ends[0].position.copy(p);
    ends[1].position.copy(q);
    line.position.copy(p);
    line.scale.y=p.distanceTo(q);
    line.quaternion.setFromUnitVectors(new Vector3(0,1,0),q.sub(p).normalize());
  }
  function addContext(){
    for(const [id,[v,f]] of Object.entries(context)){
      const g=new BufferGeometry();
      g.setAttribute("position",new Float32BufferAttribute(v.flatMap(p=>point(p).toArray()),3));
      g.setIndex(f.flat());
      g.computeVertexNormals();
      const isHose=id===report.originalHose.fixed;
      const wire=id.startsWith("p11.");
      const o=new Mesh(g,new MeshStandardMaterial({color:isHose?0x343538:wire?0x24252b:0x787d84,roughness:.64,metalness:isHose||wire?0:.56}));
      o.userData={occurrence:id,part:isHose?"Original manifold hose":wire?"E4 branch":"EGR · installed reference"};
      o.visible=false;
      parts.push({o,key:"purgeContext",base:o.position.clone(),orientation:o.quaternion.clone()});
      root.add(o);
    }
  }
  let mode="fit",active=false,state="idle";
  for(const [k,[title]] of Object.entries(modes)){
    if(k==="driver"||k==="copper"||k==="hose")continue;
    const b=document.createElement("button");
    b.dataset.purge=k;
    b.textContent=title;
    b.style.minWidth="0";
    b.style.paddingInline="3px";
    b.onclick=()=>{mode=k==="A"&&mode==="A"?"driver":k==="plug"&&mode==="plug"?"copper":k==="gap"&&mode==="gap"?"hose":k;redraw();};
    bar.append(b);
  }
  async function fetchPurge(){
    state="loading";
    try{
      const {scene}=await new GLTFLoader().loadAsync("./assets/purge06.glb");
      const objects=[...scene.children];
      if(objects.length!==report.parts)throw Error("Incomplete purge study");
      for(const o of objects){
        o.visible=false;
        parts.push({o,key:"purgeStudy",base:o.position.clone(),orientation:o.quaternion.clone()});
        root.add(o);
      }
      addContext();
      state="ready";
    } catch{state="offline";}
    if(active)redraw();
  }
  return {
    set(k){mode=Object.hasOwn(modes,k)?k:"fit";rollAxis="crank";mounted=false;slider.value=3;},
    show(on,passive=false){
      if((on||passive)&&!active&&["idle","offline"].includes(state))fetchPurge();
      active=on||passive;
      panel.dataset.purgePack=state;
      bar.hidden=!on;
      compare.hidden=!on||mode!=="roll";
      axisButton.textContent=rollAxis==="crank"?"Crank":"Supports";
      attachment.textContent=mounted?"Mounted":"Fixed";
      attachment.classList.toggle("on",mounted);
      attachment.setAttribute("aria-pressed",String(mounted));
      witness.visible=!compare.hidden&&state==="ready"&&panel.dataset.throttlePack==="ready";
      if(witness.visible)positionGap();
      traces.visible=on&&state==="ready"&&(!["gap","hose","roll"].includes(mode)||panel.dataset.throttlePack==="ready");
      for(const m of traces.children)m.visible=m.name===mode;
      for(const b of bar.children){
        const pressed=b.dataset.purge===(mode==="driver"?"A":mode==="copper"?"plug":mode==="hose"?"gap":mode);
        b.classList.toggle("on",pressed);
        b.setAttribute("aria-pressed",String(pressed));
      }
    },
    direction(){return modes[mode][1];},
    bounds(box){
      box.makeEmpty();
      for(const q of modes[mode][2])box.expandByPoint(root.localToWorld(point(q)));
    },
    place({o,key,base,orientation,material},selected,tint,ghost){
      const {occurrence:id,studyRole:role}=o.userData;
      const trial=key==="purgeStudy",throttle=key==="throttleStudy";
      const casting=["ez.centre.intake.plenum","ez.LH.intake.runner.2","ez.centre.throttle.stay","ez.centre.plenum.tab.1"].includes(id);
      let see=false,fade=false;
      const reference=key==="purgeContext",old=reference&&id===report.originalHose.fixed;
      if(mode==="roll"){
        see=old||throttle&&["flange","mount","casting"].includes(role);
      }else if(mode==="fit"){
        see=trial||throttle||casting||(reference&&!old);
        fade=casting||throttle||(reference&&!id.startsWith("p11."));
      }else if(mode==="gap"||mode==="hose"){
        see=trial&&(role==="B"||role==="valve")||throttle&&["casting","port","flange","mount"].includes(role);
      }else if(mode==="driver"){
        see=trial&&["mount","A","valve"].includes(role);
      }else if(mode==="plug"||mode==="copper"){
        see=trial&&["E4","valve"].includes(role)||reference&&id.startsWith("p11.");
        if(mode==="copper"&&id.includes(".lead."))see=false;
        fade=mode==="copper"&&(id.endsWith(".terminal")||id.endsWith(".plug")||id.endsWith(".valve"));
      }else{
        see=trial&&(role===mode||role==="valve"||role==="mount");
        fade=role===mode||role==="mount";
      }
      o.visible=Boolean(see);
      o.material=material;
      if(!see)return;
      o.position.copy(base);
      o.quaternion.copy(orientation);
      if(old&&!mounted){
        const {center,unit}=report.axes[rollAxis];
        const angle=-slider.valueAsNumber*Math.PI/180;
        o.quaternion.setFromAxisAngle(point(unit).normalize(),angle);
        const c=point(center);
        o.position.copy(c).sub(c.clone().applyQuaternion(o.quaternion));
      }
      o.material=o===selected?tint(material):fade?ghost(material):material;
    },
    caption(d){
      let [,,,title,body]=modes[mode];
      if(mode==="roll"){
        const {deg,oldFixed,oldMounted}=sample();
        title="Old B · "+deg+"° · "+(mounted?oldMounted:oldFixed[0]).toFixed(2)+" mm";
        body=mounted?"Both ends follow the engine. The gap stays constant. Tap Mounted to test a fixed hose.":"Fixed hose control. Tap Fixed to attach both ends to the engine. Drag to vary roll.";
      }
      panel.querySelector(".frame-info strong").textContent=d?.part||title;
      panel.querySelector(".frame-info span").textContent=["gap","hose","fit","roll"].includes(mode)&&panel.dataset.throttlePack==="offline"?"Throttle unavailable. Reopen while connected.":state==="ready"?body:state==="loading"?"Loading purge study…":"Study unavailable. Reopen while connected.";
    }
  };
}
