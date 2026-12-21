import {CanvasTexture,PointsMaterial,Points,BufferGeometry,Float32BufferAttribute,Mesh,MeshStandardMaterial,MeshBasicMaterial} from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {gunzipSync} from "three/examples/jsm/libs/fflate.module.js";
import egr from "./dist/egr-fit.json";
import {restoreStudy} from "./shared-glb.mjs";
import fit from "./dist/release-fit.json";

// Inspection positions in crank millimeters. Separation offsets never enter
// the installed layer. Each operation has its own suppressed prerequisites.
export function releaseStudy(panel,root,parts,point,source,redraw){
  const bar=document.createElement("div"),slider=document.createElement("div");
  for(const el of [bar,slider]){el.className="ref-row frame-actions";el.hidden=true;}
  panel.querySelector("[data-timing]").after(bar,slider);
  const views={
    boot:["Boot","releaseBoot",[[-564,-48,146],[122,407,585]]],
    retainer:["Mount","releaseBracket",[[-180,119,211],[-61,244,330]]],
    vent:["Vent","releaseVent",[[16,216,175],[211,319,303]]],
    e18:["E18","releaseEgr",[[62,192,164],[213,328,305]]],
    plug:["E57","releasePlug",[[-102,167,248],[-38,241,331]]],
    pins:["Pins","releasePins",[[-92,181,255],[-46,225,324]]],
    bolts:["Bolts","releaseBolts",[[-94,135,165],[95,344,318]]],
    body:["Lift","releaseLift",[[-156,130,172],[92,367,491]]]
  };
  bar.style.gap="3px";
  const {collector}=fit;
  const duct="p08.intake.intake.boot";
  let eMode=0, prior=false, bare=false, egrDownload;
  const ePins=()=>mode==="e18"&&eMode===2;
  const eHinge=point(egr.hinge), right=point(egr.right).normalize(), outward=point(egr.axis);
  const eColors=["Black / blue","Yellow / blue","Black / orange","Yellow / red","Yellow / blue","Yellow"];
  let open=false,ventMode=0;
  const originals=new WeakMap();
  // The free end pulls off the spigot. Keep the cylinder head end stationary.
  // These are the same two displacement fields tested in check_release.py.
  function reach(o,mm,control){
    const p=o.geometry.attributes.position;
    if(!originals.has(p))originals.set(p,Float32Array.from({length:p.count},(_,i)=>p.getX(i)));
    const originalX=originals.get(p);
    for(let i=0;i<p.count;i++){
      const x=originalX[i],weight=control?(195-x*1000)/90:(170-x*1000)/126;
      p.setX(i,x+mm*.001*Math.max(0,Math.min(1,weight)));
    }
    p.needsUpdate=true;
    o.geometry.computeBoundingSphere();
    o.geometry.computeBoundingBox();
  }
  const leads=["Black / blue","Black / white","Yellow / green","Orange","Blue / yellow","White"];
  const names=["Upper LH","Upper RH","Lower RH","Lower LH"];
  let state="idle",active=false,mode="boot",offset=true,bolt=0,gauge=0,pin=0,cut=false;
  const track=document.createElement("input");
  track.type="range";track.min="0";track.step="1";track.setAttribute("aria-label","Inspection position");
  track.style.cssText="flex:1;width:0;min-width:50px";
  const button=(row,key,fn)=>{
    const b=document.createElement("button");
    b.style.cssText="min-width:0;padding-inline:5px";
    b.dataset.release=key;b.onclick=fn;row.append(b);return b;
  };
  const buttons={};
  for(const [k,[title]] of Object.entries(views)){
    buttons[k]=button(bar,k,()=>{mode=k;seek(0,true);});buttons[k].textContent=title;
    buttons[k].style.cssText="min-width:0;padding-inline:1px;font-size:12px;flex:1";
  }
  const option=button(slider,"switch",()=>{
    if(mode==="e18"){eMode=(eMode+1)%3;seek(0,true);}
    else if(mode==="bolts"){bolt=(bolt+1)%4;seek(0,true);}
    else if(mode==="retainer"){open=!open;redraw(true);}
    else if(mode==="vent"){ventMode=ventMode===3?0:(ventMode+1)%3;seek(ventMode===2?24:0,true);}
    else if(mode==="pins"){cut=!cut;redraw(false);}
    else if(mode==="plug"){seek(track.valueAsNumber===32?0:32,false);}
    else{offset=!offset;seek(limit(),true);}
  });
  const type=button(slider,"gauge",()=>{
    if(mode==="e18"){
      if(ePins())bare=!bare;
      else if(eMode===1){seek(track.valueAsNumber===40?0:40,false);return;}
      else prior=!prior;
      redraw(false);return;
    }
    if(mode==="vent")ventMode=ventMode===3?0:3;
    else gauge=(gauge+1)%3;
    seek(0,true);
  });
  slider.append(track);
  const jump=button(slider,"end",()=>{
    if(ePins())seek((track.valueAsNumber+1)%6,false);
    else if(mode==="pins"){pin=(pin+1)%6;seek(pin,false);}
    else if(mode==="vent"&&ventMode===3)seek(track.valueAsNumber<24?24:track.valueAsNumber===24?25:0,false);
    else seek(track.valueAsNumber===limit()?0:limit(),false);
  });
  track.oninput=()=>{if(mode==="pins")pin=track.valueAsNumber;redraw(false);};
  const key=()=>mode==="retainer"?mode:mode==="bolts"?"bolt"+bolt:mode+(offset?"Offset":"");
  const limit=()=>mode==="e18"?[24,60,5][eMode]:mode==="vent"?(ventMode===3?25:24):mode==="pins"?5:mode==="plug"?50:fit.paths[key()].length;
  function seek(v,reframe){
    track.max=String(limit());
    track.value=String(Math.max(0,Math.min(limit(),v)));
    if(mode==="pins")pin=track.valueAsNumber;
    redraw(reframe);
  }
  const moved=()=>mode==="e18"||mode==="vent"?[0,0,0]:mode==="pins"||mode==="plug"?[0,0,Math.max(0,track.valueAsNumber-32)]:fit.paths[key()][track.valueAsNumber-1]||[0,0,0];
  const selectedTool=()=>fit.tools[bolt];
  const compareIds=new Set();
  let download;
  async function unpack(url){
    const response=await fetch(url);
    if(!response.ok)throw Error("Throttle study unavailable");
    return gunzipSync(new Uint8Array(await response.arrayBuffer()));
  }
  const contactMark=new MeshBasicMaterial({color:0xff7200,transparent:true,opacity:.95,depthWrite:false,depthTest:false});
  const pinMark=new MeshBasicMaterial({color:0xffce66,transparent:true,opacity:.96,depthWrite:false,depthTest:false});
  async function load(){
    state="loading";
    try{
      // Actual overlap can be less than one pixel at the overview scale.
      // A fixed-screen ring identifies the center without inflating the clash solid.
      const canvas=document.createElement("canvas");
      canvas.width=canvas.height=80;
      const ctx=canvas.getContext("2d");
      for(const [radius,width,color] of [[28,15,"white"],[28,8,"#ee2009"],[4,6,"#ee2009"]]){
        ctx.beginPath();ctx.arc(40,40,radius,0,2*Math.PI);
        ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke();
      }
      const mark=new PointsMaterial({map:new CanvasTexture(canvas),size:28,sizeAttenuation:false,
        depthTest:false,depthWrite:false,transparent:true,toneMapped:false});
      const [base,releasePack,egrPack,raw]=await Promise.all([source().arrayBuffer(),unpack("./assets/release06.bin"),unpack("./assets/egr06.bin"),unpack("./release-context.bin")]);
      const bytes=restoreStudy(releasePack,new Uint8Array(base)), eBytes=restoreStudy(egrPack,new Uint8Array(base));
      const context=JSON.parse(new TextDecoder().decode(raw));
      const {scene}=await new GLTFLoader().parseAsync(bytes.buffer,"");
      if(scene.children.length!==fit.prototype)throw Error("Incomplete release study");
      const engineValve=await new GLTFLoader().parseAsync(eBytes.buffer,"");
      if(engineValve.scene.children.length!==egr.prototype)throw Error("Incomplete E18");
      const objects=scene.children.concat(engineValve.scene.children).map(o=>[o,"releaseStudy"]);
      for(const [id,[v,f]] of Object.entries(context)){
        const g=new BufferGeometry();
        g.setAttribute("position",new Float32BufferAttribute(v.flatMap(a=>point(a).toArray()),3));
        g.setIndex(f.flat());g.computeVertexNormals();
        const hit=/^(clash|access|original)\./.test(id),gauge=id.startsWith("socket.");
        const metal=id.includes("meter.tube"), runner=id.includes("intake.runner"),probe=id==="bore.vent";
        const mat=hit?new MeshBasicMaterial({color:0xff1e0d,transparent:true,opacity:.96,depthTest:false,depthWrite:false})
          :probe?new MeshBasicMaterial({color:0x19c9ed})
          :new MeshStandardMaterial({color:runner?0x757a81:gauge?0xf59525:metal?0x858a90:0x252832,
          roughness:gauge?.35:.65,metalness:gauge||metal?.4:.05,transparent:gauge,opacity:gauge?.72:1,depthWrite:!gauge});
        const o=new Mesh(g,mat);
        o.userData={occurrence:id,part:collector.ends.includes(id)?(id.includes("loom")?"LH loom":"EGR reference"):id==="prior.breather"?"Earlier vent hose":probe?"Vent bore gauge":runner?"Intake runner":id===collector.lead?"E18 wiring":hit?"Intersection":gauge?"Tool envelope":id.startsWith("p06.")?"Steering return hose":id.includes("blow.")?"Blow-by hose":"Airflow meter"};
        if(hit)o.renderOrder=990;
        if(id.startsWith("clash.")){
          g.computeBoundingBox();
          const dot=new Points(new BufferGeometry().setFromPoints([g.boundingBox.getCenter(point([0,0,0]))]),mark);
          dot.renderOrder=1000;dot.raycast=()=>{};o.add(dot);
        }
        objects.push([o,"releaseContext"]);
      }
      for(const [o,k] of objects){
        if(k==="releaseStudy")compareIds.add(o.userData.occurrence);
        o.visible=false;parts.push({o,key:k,base:o.position.clone(),orientation:o.quaternion.clone()});root.add(o);
      }
      egrDownload=URL.createObjectURL(new Blob([eBytes],{type:"model/gltf-binary"}));
      download=URL.createObjectURL(new Blob([bytes],{type:"model/gltf-binary"}));
      state="ready";
    }catch{state="offline";}
    if(active)redraw(false);
  }
  const shift=point([0,0,0]),hinge=point(fit.hinge),axis=point([0,1,0]).normalize();
  const clip=(v,min,max)=>Math.max(min,Math.min(max,Number(v)||0));
  return {
    set(params){
      mode=Object.hasOwn(views,params?.get("inspect"))?params.get("inspect"):"boot";
      bolt=clip(Math.round(Number(params?.get("bolt")))-1,0,3);
      offset=params?.get("route")!=="straight";
      gauge=params?.get("tool")==="boot"?1:params?.get("tool")==="old"?2:0;
      open=params?.get("section")==="1";
      ventMode=params?.get("vent")==="a1"?3:params?.get("vent")==="bore"?1:params?.get("vent")==="control"?2:0;
      eMode=params?.get("e18")==="pins"?2:params?.get("e18")==="pull"?1:0;
      prior=params?.get("e18")==="old";
      bare=params?.get("cut")==="1";
      cut=params?.get("cut")==="1";
      track.max=String(limit());
      track.value=String(params?.get("pose")==="end"?limit():clip(params?.get("pose"),0,limit()));
      pin=mode==="pins"?track.valueAsNumber:0;
    },
    show(on){
      if(on&&!active&&["idle","offline"].includes(state))load();
      active=on;bar.hidden=slider.hidden=!on;panel.dataset.releasePack=state;
      if(!on)return;
      for(const [k,b] of Object.entries(buttons)){b.classList.toggle("on",k===mode);b.setAttribute("aria-pressed",String(k===mode));}
      track.max=String(limit());
      const leg=mode==="boot"||mode==="body";
      option.textContent=mode==="e18"?["Unplug","Pins","Fitted"][eMode]:mode==="retainer"?(open?"Section":"Bracket"):mode==="vent"?["Hose","Bore","E18","Hose"][ventMode]:leg?(offset?"Offset":"Straight"):mode==="pins"?(cut?"Copper":"Jackets"):mode==="plug"?"Latch":"Bolt "+(bolt+1);
      type.hidden=mode!=="e18"&&mode!=="bolts"&&mode!=="vent";
      type.classList.toggle("on",mode==="vent"&&ventMode===3);
      type.textContent=mode==="e18"?[prior?"Revised":"Earlier","Latch",bare?"Jackets":"Copper"][eMode]:mode==="vent"?"A1":["Clear","Boot on","Earlier"][gauge];
      const blocked=mode==="bolts"&&((gauge===1&&Object.keys(selectedTool().bootOn).length)||(gauge===2&&Object.keys(selectedTool().earlier).length));
      if(blocked)track.value="0";
      track.disabled=jump.disabled=!!blocked;
      jump.textContent=mode==="vent"&&ventMode===3?(track.valueAsNumber<24?"Pull":track.valueAsNumber===24?"Boot off":"Reset"):ePins()||mode==="pins"?"Next":track.valueAsNumber===limit()?"Reset":"End";
      shift.copy(point(moved()));
    },
    egr(){return mode==="e18";},
    download(){return mode==="e18"?egrDownload:download;},
    wiringPage(){return mode==="vent"||mode==="e18"?141:140;},
    photo(){return ["boot","retainer","vent"].includes(mode);},
    manual(){return mode==="e18"?"#page=38":mode==="vent"?"#page=101":mode==="retainer"||mode==="boot"?"#page=106":"#page=18";},
    direction(){return mode==="e18"&&eMode===1?"releaseCatch":ePins()?"releaseWires":mode==="vent"&&ventMode===3?"releaseA1":mode==="vent"&&ventMode===1?"releaseBore":views[mode][1];},
    bounds(box){
      box.makeEmpty();
      const limits=ePins()?[[96,233,208],[145,263,257]]:mode==="e18"&&eMode===1?[[80,213,166],[168,278,282]]:mode==="vent"&&ventMode===3?[[14,186,155],[97,298,304]]:mode==="vent"&&ventMode===1?[[21,244,216],[109,292,273]]:views[mode][2];
      for(const v of limits)box.expandByPoint(root.localToWorld(point(v)));
    },
    place({o,key:pack,base,orientation,material},selected,tint,ghost){
      const {occurrence:id,studyRole:role}=o.userData;
      const trial=pack==="releaseStudy",context=pack==="releaseContext";
      const unit=trial&&(id.startsWith("trial.e18.")||id===collector.lead||id===collector.ends[0]);
      const prev=mode==="bolts"&&gauge===2;
      const casting=pack==="throttleStudy"&&(!compareIds.has(id)||prev)||trial&&!unit&&["casting","motor"].includes(role)&&!prev;
      const port=pack==="loopStudy"&&id.includes(".preheat.")&&!compareIds.has(id)||trial&&role==="clamp";
      const valve=pack==="purgeStudy";
      const isBoot=trial&&!unit&&role==="boot",plug=trial&&id.startsWith("trial.e57.");
      const hose=context&&id.startsWith("p06.");
      const pos=track.valueAsNumber;
      let show=false,fade=false,translate=false,highlight=false;
      const earlier=mode==="vent"&&ventMode===2;
      const line=earlier?context&&id==="prior.breather":trial&&role==="breather";
      const supports=trial&&role==="support",screw=trial&&role==="fastener";
      if(mode==="e18"){
        if(eMode===0){
          show=line||context&&collector.ends.slice(1).includes(id)||(prior?context&&(id===collector.lead||id===collector.ends[0]):unit);
          fade=line||context&&id===collector.ends[2];
          highlight=prior&&context&&id===collector.lead;
        }else if(eMode===1){
          show=unit&&id!==collector.lead;
          highlight=role==="lock";
        }else{
          show=unit&&["terminal","blade",bare?"copper":"jacket","seal"].includes(role);
          highlight=show&&id.endsWith("."+String(pos+1))&&["terminal","blade"].includes(role);
          fade=show&&!id.endsWith("."+String(pos+1))&&!["jacket","copper"].includes(role);
        }
      }else if(mode==="retainer"){
        const tool=context&&id==="socket.B"&&pos===0;
        show=supports||screw||isBoot||tool||context&&id.includes("intake.runner");
        highlight=screw;
        fade=!!(context&&!tool||isBoot&&id!==duct&&id!=="p08.intake.lug.sleeve"||open&&(id===duct||supports));
        translate=screw;
      }else if(mode==="vent"){
        if(ventMode===3){
          const host=pack==="loopStudy"&&id==="ez.centre.water.outlet";
          show=line||isBoot&&pos<25||port&&role==="A"||casting&&(id.endsWith(".straight")||role==="casting")||host||
            context&&(id==="socket.A1"||id==="access.A1."+pos||id==="access.resonator"&&pos<25);
          fade=isBoot||host||casting&&!id.endsWith(".straight");
        }else{
          const error=ventMode===2&&pos===24;
          show=isBoot||line||!earlier&&ventMode===0&&unit||context&&(earlier&&id===collector.lead||ventMode!==1&&collector.ends.includes(id)&&(earlier||id!==collector.ends[0])||ventMode===1&&pos===0&&id==="bore.vent"||error&&id==="clash.vent.e18");
          fade=context&&collector.ends.includes(id)||isBoot&&id!==duct||ventMode===1&&(line||isBoot&&pos===0);
          highlight=(earlier?context:unit)&&id===collector.lead;
        }
      }else if(mode==="boot"||mode==="body"){
        show=casting||hose||valve||supports||line||id==="ez.centre.intake.plenum";
        if(mode==="boot"){
          show=show||isBoot||plug||port||context&&id.includes("air.flow.meter");
          translate=isBoot;
        }else{
          if(casting&&role==="mount")show=false;
          translate=casting&&fit.casting.includes(id);
        }
        const hit=!offset&&pos===limit()&&context&&id.startsWith("clash."+mode+".");
        show=show||hit;
        highlight=hose&&!offset;
        fade=valve||port||mode==="boot"&&(casting||plug)||id==="ez.centre.intake.plenum";
      }else if(mode==="plug"||mode==="pins"){
        show=plug||casting&&role==="motor";
        if(mode==="plug")fade=casting&&!id.includes(".pin.");
        else{
          if(cut&&role==="wire")show=false;
          fade=role==="plug"||id==="ez.centre.throttle.actuator";
          highlight=id===("trial.e57.contact."+(pin+1))||id===("ez.centre.throttle.pin."+(5-pin));
        }
        translate=plug;
      }else{
        const fastener=casting&&id.startsWith("ez.centre.throttle."+bolt+".");
        show=casting||context&&id==="socket."+bolt&&pos===0||isBoot&&gauge===1;
        if(context&&pos===0&&gauge>0&&id.startsWith((gauge===1?"access.":"original.")+bolt+"."))show=true;
        fade=isBoot||casting&&!fastener&&role!=="mount";
        highlight=fastener;
        translate=fastener;
      }
      if(unit||role==="brass"||id?.startsWith("ez.centre.throttle.pin."))o.renderOrder=0;
      o.visible=!!show;o.material=material;
      if(!show)return;
      o.position.copy(base);o.quaternion.copy(orientation);
      if(unit&&mode==="e18"&&eMode===1&&egr.plug.includes(id)){
        if(role==="lock"){
          o.quaternion.setFromAxisAngle(right,Math.min(pos,40)*Math.PI/720);
          o.position.add(eHinge).sub(eHinge.clone().applyQuaternion(o.quaternion));
        }
        o.position.addScaledVector(outward,Math.max(0,pos-40));
      }
      if(ePins()&&highlight){
        o.renderOrder=role==="terminal"?880:881;
        o.material=role==="terminal"?contactMark:pinMark;
        return;
      }
      if(line)reach(o,mode==="vent"||mode==="e18"?Math.min(24,pos):24,earlier);
      if(translate){
        if(id==="trial.e57.tab"&&mode==="plug"){
          o.quaternion.setFromAxisAngle(axis,Math.min(pos,32)*Math.PI/720);
          o.position.add(hinge).sub(hinge.clone().applyQuaternion(o.quaternion));
        }
        o.position.add(shift);
      }
      if(mode==="pins"&&highlight){
        o.renderOrder=role==="brass"?880:881;
        o.material=role==="brass"?contactMark:pinMark;
        return;
      }
      o.material=(o===selected||highlight)&&!material.transparent?tint(material):fade?ghost(material):material;
    },
    caption(d){
      const value=track.valueAsNumber;
      let title,body;
      if(mode==="e18"){
        if(ePins()){
          title="E18 · "+(value+1)+" · "+egr.colors[value];
          body=eColors[value]+". Gold blade, orange receptacle. Valve face with latch up reads 3 2 1 above 6 5 4. End detail is estimated.";
        }else if(eMode===1){
          title=value<=40?"E18 latch · "+(value/4)+"°":"E18 · "+(value-40)+" mm";
          body="Valve off the engine, branch omitted. Drag to depress the catch and separate the plug. Travel is estimated.";
        }else{
          title=prior?"E18 · Earlier lead":"E18 · "+egr.vent[value][0].toFixed(2)+" mm gap";
          body=prior?"Orange lead cuts through the actuator and loom. Tap Revised to compare.":"Drag the translucent vent hose to check the gap. The E4 lead follows the engine. Socket angle is estimated.";
        }
      }else if(mode==="retainer"){
        title="Bolt B · "+value+" mm";
        body=open?"Sleeve and shank exposed. Slide to lift the bolt and washer together. Thread engagement is estimated.":"This bolt holds the boot ear to the bracket. Tap Bracket to see inside. Orange tool shows estimated clearance.";
      }else if(mode==="vent"){
        if(ventMode===3){
          const off=value===25;
          title="A1 · "+(off?"Gauge clear":value+" mm · "+(collector.a1MM3[value]>0?"Two hits":"Boot hit"));
          body=off?"Boot removed. The 85 mm gauge clears the model. Hand space and actual pliers remain unverified.":value<12?"Red marks the vent hose and resonator. Tap Pull to retract the hose. The orange gauge tests clamp reach.":"The hose is clear of the gauge. The resonator still blocks access. At 24 mm, tap Boot off.";
        }else{
          title=ventMode===1?"Vent bore · "+value+" mm":ventMode===2?"E18 · "+(collector.controlMM[value]<=0?"Contact":collector.controlMM[value].toFixed(2)+" mm gap"):"Vent hose · "+value+" mm";
          body=ventMode===1?(value?"Hose shown transparent. Drag back to see the seated bore gauge. Tap Bore to compare the wiring conflict.":"Cyan probe passes through the boot wall. Drag to uncover the lip. Tap Bore to compare the wiring conflict."):ventMode===2?"Earlier hose hits the orange lead at 18 mm. Red marks overlap at 24 mm. Tap E18 to reset.":"Drag the cuff off the port. Tap Hose to see inside. The bend is estimated and hose strain is unverified.";
        }
      }else if(mode==="pins"){
        title="E57 · "+(pin+1)+" · "+fit.colors[pin];
        body=leads[pin]+". Orange socket, gold pin. Tap "+(cut?"Copper":"Jackets")+" to toggle insulation. Wire ends are local.";
      }else if(mode==="plug"){
        title=value<=32?"Latch · "+(value/4)+"°":"E57 · "+(value-32)+" mm";
        body="Boot off. The first 8° free the estimated catch. Drag farther to lift the plug. Harness flex is unknown.";
      }else if(mode==="bolts"){
        const blocked=gauge===1&&Object.keys(selectedTool().bootOn).length||gauge===2&&Object.keys(selectedTool().earlier).length;
        title=names[bolt]+" · "+(blocked?"Blocked":value+" mm");
        body=blocked?"Red marks the obstruction. Cycle the setup beside the bolt number to compare access.":"Tap the bolt number to cycle positions. The orange socket is a gauge. Drag to withdraw the pair.";
      }else{
        title=(mode==="boot"?"Boot":"Throttle")+" · "+Math.round(shift.y*1000)+" mm lift";
        body=!offset?(value===limit()?"Red ring marks steering hose contact. Tap Straight to compare the offset path.":"Drag to the end to see first contact with the steering return hose."):mode==="boot"?"Open hood assumed. Bands loose, bolt B removed and hose pulled clear. Inspect Mount and Vent first.":"Boot, E57, hoses and bolts assumed clear. Drag back to inspect refit. New seal and real tool access need verification.";
      }
      const packs=[state,panel.dataset.throttlePack,panel.dataset.purgePack,panel.dataset.preheatPack];
      if(packs.includes("offline"))body="Comparison unavailable. Reopen while connected.";
      else if(packs.includes("loading"))body="Loading comparison…";
      panel.querySelector(".frame-info strong").textContent=d?.part||title;
      panel.querySelector(".frame-info span").textContent=body;
    }
  };
}
