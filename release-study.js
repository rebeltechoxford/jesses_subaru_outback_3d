import {CanvasTexture,PointsMaterial,Points,BufferGeometry,Float32BufferAttribute,Mesh,MeshStandardMaterial,MeshBasicMaterial} from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import fit from "./dist/release-fit.json";

// Inspection positions in crank millimeters. Separation offsets never enter
// the installed layer. Each operation has its own suppressed prerequisites.
export function releaseStudy(panel,root,parts,point,redraw){
  const bar=document.createElement("div"),slider=document.createElement("div");
  for(const el of [bar,slider]){el.className="ref-row frame-actions";el.hidden=true;}
  panel.querySelector("[data-timing]").after(bar,slider);
  const views={
    boot:["Boot","releaseBoot",[[-564,-48,146],[122,407,585]]],
    plug:["E57","releasePlug",[[-102,167,248],[-38,241,331]]],
    pins:["Pins","releasePins",[[-92,181,255],[-46,225,324]]],
    bolts:["Bolts","releaseBolts",[[-94,135,165],[95,344,318]]],
    body:["Lift","releaseLift",[[-156,130,172],[92,367,491]]]
  };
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
  }
  const option=button(slider,"switch",()=>{
    if(mode==="bolts"){bolt=(bolt+1)%4;seek(0,true);}
    else if(mode==="pins"){cut=!cut;redraw(false);}
    else if(mode==="plug"){seek(track.valueAsNumber===32?0:32,false);}
    else{offset=!offset;seek(limit(),true);}
  });
  const type=button(slider,"gauge",()=>{gauge=(gauge+1)%3;seek(0,true);});
  slider.append(track);
  const jump=button(slider,"end",()=>{
    if(mode==="pins"){pin=(pin+1)%6;seek(pin,false);}
    else seek(track.valueAsNumber===limit()?0:limit(),false);
  });
  track.oninput=()=>{if(mode==="pins")pin=track.valueAsNumber;redraw(false);};
  const key=()=>mode==="bolts"?"bolt"+bolt:mode+(offset?"Offset":"");
  const limit=()=>mode==="pins"?5:mode==="plug"?50:fit.paths[key()].length;
  function seek(v,reframe){
    track.max=String(limit());
    track.value=String(Math.max(0,Math.min(limit(),v)));
    if(mode==="pins")pin=track.valueAsNumber;
    redraw(reframe);
  }
  const moved=()=>mode==="pins"||mode==="plug"?[0,0,Math.max(0,track.valueAsNumber-32)]:fit.paths[key()][track.valueAsNumber-1]||[0,0,0];
  const selectedTool=()=>fit.tools[bolt];
  const compareIds=new Set();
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
      const [{scene},context]=await Promise.all([
        new GLTFLoader().loadAsync("./assets/release06.glb"),
        fetch("./release-context.json").then(r=>{if(!r.ok)throw Error("Access context");return r.json();})
      ]);
      if(scene.children.length!==fit.prototype)throw Error("Incomplete release study");
      const objects=scene.children.map(o=>[o,"releaseStudy"]);
      for(const [id,[v,f]] of Object.entries(context)){
        const g=new BufferGeometry();
        g.setAttribute("position",new Float32BufferAttribute(v.flatMap(a=>point(a).toArray()),3));
        g.setIndex(f.flat());g.computeVertexNormals();
        const hit=/^(clash|access|original)\./.test(id),gauge=id.startsWith("socket.");
        const metal=id.includes("meter.tube");
        const mat=hit?new MeshBasicMaterial({color:0xff1e0d,transparent:true,opacity:.96,depthTest:false,depthWrite:false})
          :new MeshStandardMaterial({color:gauge?0xf59525:metal?0x858a90:0x252832,
          roughness:gauge?.35:.65,metalness:gauge||metal?.4:.05,transparent:gauge,opacity:gauge?.72:1,depthWrite:!gauge});
        const o=new Mesh(g,mat);
        o.userData={occurrence:id,part:hit?"Intersection":gauge?"Tool envelope":id.startsWith("p06.")?"Steering return hose":id.includes("blow.")?"Blow-by hose":"Airflow meter"};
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
      option.textContent=leg?(offset?"Offset":"Straight"):mode==="pins"?(cut?"Copper":"Jackets"):mode==="plug"?"Latch":"Bolt "+(bolt+1);
      type.hidden=mode!=="bolts";type.textContent=["Clear","Boot on","Earlier"][gauge];
      const blocked=mode==="bolts"&&((gauge===1&&Object.keys(selectedTool().bootOn).length)||(gauge===2&&Object.keys(selectedTool().earlier).length));
      if(blocked)track.value="0";
      track.disabled=jump.disabled=!!blocked;
      jump.textContent=mode==="pins"?"Next":track.valueAsNumber===limit()?"Reset":"End";
      shift.copy(point(moved()));
    },
    manual(){return mode==="boot"?"#page=106":"#page=18";},
    direction(){return views[mode][1];},
    bounds(box){
      box.makeEmpty();
      for(const v of views[mode][2])box.expandByPoint(root.localToWorld(point(v)));
    },
    place({o,key:pack,base,orientation,material},selected,tint,ghost){
      const {occurrence:id,studyRole:role}=o.userData;
      const trial=pack==="releaseStudy",context=pack==="releaseContext";
      const prev=mode==="bolts"&&gauge===2;
      const casting=pack==="throttleStudy"&&(!compareIds.has(id)||prev)||trial&&["casting","motor"].includes(role)&&!prev;
      const port=pack==="loopStudy"&&id.includes(".preheat.")&&!compareIds.has(id)||trial&&role==="clamp";
      const valve=pack==="purgeStudy";
      const isBoot=trial&&role==="boot",plug=trial&&id.startsWith("trial.e57.");
      const hose=context&&id.startsWith("p06.");
      const pos=track.valueAsNumber;
      let show=false,fade=false,translate=false,highlight=false;
      if(mode==="boot"||mode==="body"){
        show=casting||hose||valve||id==="ez.centre.throttle.stay"||id==="ez.centre.intake.plenum";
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
      if(role==="brass"||id?.startsWith("ez.centre.throttle.pin."))o.renderOrder=0;
      o.visible=!!show;o.material=material;
      if(!show)return;
      o.position.copy(base);o.quaternion.copy(orientation);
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
      if(mode==="pins"){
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
        body=!offset?(value===limit()?"Red ring marks steering hose contact. Tap Straight to compare the offset path.":"Drag to the end to see first contact with the steering return hose."):mode==="boot"?"Open hood assumed. Cover off, bands loose and bracket and blow-by connection released. Trial only.":"Boot, E57, hoses and bolts assumed clear. Drag back to inspect refit. New seal and real tool access need verification.";
      }
      const packs=[state,panel.dataset.throttlePack,panel.dataset.purgePack,panel.dataset.preheatPack];
      if(packs.includes("offline"))body="Comparison unavailable. Reopen while connected.";
      else if(packs.includes("loading"))body="Loading comparison…";
      panel.querySelector(".frame-info strong").textContent=d?.part||title;
      panel.querySelector(".frame-info span").textContent=body;
    }
  };
}
