import {BufferGeometry,Float32BufferAttribute,Vector3,Mesh,Group,MeshStandardMaterial,MeshBasicMaterial,CurvePath,LineCurve3,TubeGeometry,SphereGeometry,BoxGeometry} from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import fit from "./dist/preheat-fit.json";

// Trial 14070 and 14165 contain branch bores. Keep the original pipes visible
// everywhere outside this comparison and load the boot cutaway only on demand.
export function preheatStudy(panel,root,parts,point,redraw){
  const row=document.createElement("div"),tools=document.createElement("div");
  for(const bar of [row,tools]){bar.className="ref-row frame-actions";bar.hidden=true;}
  panel.querySelector("[data-timing]").after(row,tools);
  const views={
    fit:["Fit","loopRear",[[-33,177,92],[229,317,295]],"Throttle coolant hoses","Trial routing with the purge valve. Tap Fit again to follow both pipes down to the engine."],
    pipes:["Fit","loopWide",[[-62,-150,-186],[268,345,290]],"Supply and return","The small branches join the two larger heater pipes. The return drops toward the thermostat."],
    A:["Short","loopShort",[[28,205,126],[116,280,222]],"A · 99078AA280","Short hose from the straight throttle fitting to the heater supply branch. The pairing is estimated."],
    C:["Long","loopLong",[[-29,213,115],[210,315,227]],"C · 21204AB130","Molded hose between the angled fitting and return pipe. The estimated bend clears the E4 lead."],
    core:["Bore","loopRear",[[-30,194,111],[212,330,222]],"Through the throttle","A 1.75 mm radius probe fits between both pipe bores. The blue line shows continuity. Flow direction is unverified."],
    gap:["Gap","loopGap",[[58,204,168],[100,248,214]],"Hose gap · "+fit.local.mm.toFixed(2)+" mm","Orange marks the closest point to the trial purge hose. Tap Gap again to compare the original valve."],
    oldA:["Gap","loopGap",null,"Original valve · overlap","Red shows where the proposed short hose cuts into the original purge valve. Tap Gap for the long hose."],
    oldC:["Gap","loopRear",null,"Original vapor line · overlap","Red shows where the proposed long hose crosses the original vapor line. Tap Gap for the revised fit."],
    clips:["Clips","loopClip",null,"Clamp access",""]
  };
  const buttons=(container,dict,callback)=>Object.entries(dict).map(([key,label])=>{
    const b=document.createElement("button");
    b.textContent=label;b.style.paddingInline="3px";b.style.minWidth="0";b.dataset.preheat=key;
    b.onclick=()=>callback(key);container.append(b);return b;
  });
  let mode="fit",clamp="A1",reach=85,boot=true,active=false,state="idle";
  const modes=buttons(row,Object.fromEntries(["fit","A","C","core","gap","clips"].map(k=>[k,views[k][0]])),k=>{
    if(k==="fit"&&mode==="fit")mode="pipes";
    else if(k==="gap"&&mode==="gap")mode="oldA";
    else if(k==="gap"&&mode==="oldA")mode="oldC";
    else mode=k;
    redraw();
  });
  const clips=buttons(tools,{A1:"A1",A2:"A2",C1:"C1",C2:"C2",boot:"Boot on",tool:"85 mm"},k=>{
    if(k==="boot")boot=!boot;else if(k==="tool")reach=reach===85?8:85;else clamp=k;
    redraw(k!=="boot"&&k!=="tool");
  });
  function light(b,on){
    b.classList.toggle("on",on);b.setAttribute("aria-pressed",String(on));
  }
  const probe=new Group(),gap=new Group(),jaw=new Group();
  for(const group of [probe,gap,jaw]){group.visible=false;root.add(group);}
  const path=new CurvePath(),points=fit.line.map(point);
  points.slice(1).forEach((q,i)=>path.add(new LineCurve3(points[i],q)));
  probe.add(new Mesh(new TubeGeometry(path,points.length*5,.00175,12,false),new MeshBasicMaterial({color:0x0083e8})));
  const [p,q]=fit.local.localMM.map(point),hot=new MeshBasicMaterial({color:0xff5d00,depthTest:false});
  gap.add(new Mesh(new TubeGeometry(new LineCurve3(p,q),1,.00029,12,false),hot));
  for(const a of [p,q]){
    const tip=new Mesh(new SphereGeometry(.00052,14,10),hot);
    tip.position.copy(a);gap.add(tip);
  }
  for(const o of gap.children)o.renderOrder=999;
  const gaugeMat=new MeshStandardMaterial({color:0xf69a25,metalness:.34,roughness:.44,transparent:true,opacity:.73,depthWrite:false});
  function gaugeBox(x,y,z,w,d,h){
    const o=new Mesh(new BoxGeometry(w*.001,d*.001,h*.001),gaugeMat);
    o.position.set(x*.001,y*.001,z*.001);jaw.add(o);
  }
  gaugeBox(0,0,54.75,7.1,11,85);
  for(const j of [-1,1])gaugeBox(0,j*4.3,10.8,7.1,2.35,4.2);
  function position(){
    const stem=jaw.children[0];
    stem.scale.z=reach/85;stem.position.z=(12.25+reach/2)*.001;
    const {center,axis,direction}=fit.gauges[clamp],v=point(axis).normalize(),w=point(direction).normalize();
    const n=new Vector3().crossVectors(v,w);
    // Gauge is symmetric across its local y plane.
    jaw.position.copy(point(center));jaw.matrix.makeBasis(v,n.negate(),w);jaw.quaternion.setFromRotationMatrix(jaw.matrix);
  }
  async function load(){
    state="loading";
    try{
      const [{scene},ctx]=await Promise.all([new GLTFLoader().loadAsync("./assets/loop06.glb"),
        fetch("./preheat-context.json").then(r=>{if(!r.ok)throw Error("Context");return r.json();})]);
      if(scene.children.length!==fit.parts)throw Error("Incomplete hose study");
      const objects=scene.children.map(o=>[o,"loopStudy"]);
      for(const [id,[v,f]] of Object.entries(ctx)){
        const g=new BufferGeometry();
        g.setAttribute("position",new Float32BufferAttribute(v.flatMap(x=>point(x).toArray()),3));
        g.setIndex(f.flat());g.computeVertexNormals();
        const hit=id.startsWith("hit.")||id.startsWith("tool.");
        const o=new Mesh(g,hit?new MeshBasicMaterial({color:0xff1b09,depthTest:false,depthWrite:false,transparent:true,opacity:.98}):new MeshStandardMaterial({color:0x22252b,roughness:.68}));
        o.userData={occurrence:id,part:hit?"Shared volume":id.startsWith("p08.intake.")?"Installed intake boot assembly":"Original purge assembly"};
        if(hit)o.renderOrder=998;
        objects.push([o,"loopContext"]);
      }
      for(const [o,key] of objects){
        o.visible=false;
        parts.push({o,key,base:o.position.clone(),orientation:o.quaternion.clone()});root.add(o);
      }
      state="ready";
    }catch{state="offline";}
    if(active)redraw(false);
  }
  return {
    set(view,key,showBoot,depth){
      reach=depth==="8"?8:85;
      mode=Object.hasOwn(views,view)?view:"fit";
      clamp=Object.hasOwn(fit.gauges,key)?key:"A1";boot=showBoot!=="off";
    },
    show(on,passive=false){
      if((on||passive)&&!active&&(state==="idle"||state==="offline"))load();
      active=on||passive;row.hidden=!on;tools.hidden=!on||mode!=="clips";
      panel.dataset.preheatPack=state;
      const loaded=on&&state==="ready"&&panel.dataset.throttlePack==="ready";
      probe.visible=loaded&&mode==="core";
      gap.visible=loaded&&mode==="gap"&&panel.dataset.purgePack==="ready";
      jaw.visible=loaded&&mode==="clips";
      if(jaw.visible)position();
      for(const b of modes)light(b,views[b.dataset.preheat][0]===views[mode][0]);
      for(const b of clips)light(b,b.dataset.preheat==="boot"?boot:b.dataset.preheat==="tool"?reach===8:b.dataset.preheat===clamp);
      clips[4].textContent=boot?"Boot on":"Boot off";
      clips[5].textContent=reach+" mm";
      clips[5].setAttribute("aria-label",reach+" mm gauge. Toggle 8 or 85 mm.");
    },
    manual(){return mode==="clips"?"#page=18":mode==="C"||mode==="pipes"?"#page=247":"#page=248";},
    direction(){return mode==="clips"?({A1:"clipStraight",C1:"clipElbow",C2:"clipReturn",A2:"clipBranch"})[clamp]:views[mode][1];},
    bounds(box){
      box.makeEmpty();
      let bounds=views[mode][2];
      if(!bounds){
        const g=fit.gauges[clamp];
        const c=mode==="clips"?g.center.map((x,i)=>x+g.direction[i]*(clamp.endsWith("1")?28:12)):fit.routes[mode.at(-1)].interference;
        const half=mode==="clips"?(clamp.endsWith("1")?44:35):32;
        bounds=[-1,1].map(t=>c.map(x=>x+half*t));
      }
      for(const a of bounds)box.expandByPoint(root.localToWorld(point(a)));
    },
    place({o,key,base,orientation,material},selected,tint,ghost){
      const {occurrence:id,studyRole:role}=o.userData;
      const add=key==="loopStudy",ref=key==="loopContext",tb=key==="throttleStudy",valve=key==="purgeStudy";
      const metal=add&&["ez.centre.water.outlet","ez.centre.heater.return"].includes(id);
      const port=tb&&role==="port";
      let show=false,fade=false;
      if(mode==="fit"||mode==="pipes"){
        show=add||tb||(mode==="fit"&&(valve||key==="purgeContext"&&id.startsWith("p11.")))||
          (mode==="pipes"&&id?.startsWith("ez.centre.heater.pipe."));
        fade=valve||tb&&!port;
      }else if(mode==="A"||mode==="C"){
        show=add&&role===mode||port&&id===fit.routes[mode].port||tb&&role==="casting";
        fade=tb&&!port;
      }else if(mode==="core"){
        show=add||port||tb&&role==="casting";fade=true;
      }else if(mode==="gap"){
        show=add&&role==="A"||valve&&["valve","B"].includes(role)||tb&&(role==="casting"||id===fit.routes.A.port);
        fade=valve&&role==="valve"||tb&&!port;
      }else if(mode==="oldA"||mode==="oldC"){
        const station=mode.at(-1),hose=fit.routes[station].hose;
        show=(add&&id===hose)||(ref&&(id==="hit."+hose||id.endsWith(station==="A"?".control.solenoid.valve":".vapor.hose")));
        fade=show&&!id.startsWith("hit.");
      }else if(mode==="clips"){
        show=(add&&role===clamp[0])||tb&&(id===fit.routes[clamp[0]].port||role==="casting")||boot&&ref&&(id.startsWith("p08.intake.")||id.startsWith("tool."+clamp+"."+reach+"."));
        fade=tb&&!port||ref&&!id.startsWith("tool.")||add&&!metal&&id!==fit.gauges[clamp].id&&!id.includes(".clip.");
      }
      o.visible=!!show;o.material=material;
      if(!show)return;
      o.position.copy(base);o.quaternion.copy(orientation);
      o.material=o===selected&&material.isMeshStandardMaterial?tint(material):fade?ghost(material):material;
    },
    caption(d){
      let [,,,title,body]=views[mode];
      if(mode==="clips"){
        const blocked=boot&&Object.keys(fit.gauges[clamp][reach]).length;
        title=clamp+" · "+(blocked?"Approach blocked":"Gauge clears");
        body=blocked?"Red marks contact with the "+(clamp==="A1"?"resonator":"boot and band")+". Toggle the boot or tap the length to compare reach.":"The "+reach+" mm gauge fits this trial. Tap the length to switch reach. Hand clearance and release are unverified.";
      }
      const states=[state,panel.dataset.throttlePack];
      if(["fit","gap"].includes(mode))states.push(panel.dataset.purgePack);
      if(states.includes("offline"))body="Study unavailable. Reopen while connected.";
      else if(states.includes("loading"))body="Loading preheater…";
      panel.querySelector(".frame-info strong").textContent=d?.part||title;
      panel.querySelector(".frame-info span").textContent=body;
    }
  };
}
