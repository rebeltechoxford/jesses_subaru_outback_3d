import {Vector3,Mesh,MeshStandardMaterial,CurvePath,LineCurve3,TubeGeometry} from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import fit from "./dist/throttle-fit.json";

// A separate comparison assembly leaves the authored engine and crank tests intact.
export function throttleStudy(panel,row,root,parts,point,redraw){
  const controls=document.createElement("div");
  controls.className="ref-row frame-actions";
  controls.hidden=true;
  controls.innerHTML=`<button data-air="installed">Installed</button>
  <input type="range" min="0" max="90" value="0" data-plate aria-label="Throttle plate angle in degrees" style="flex:1;width:0;min-width:45px">
  <button data-air="shaft">Shaft</button><button data-air="ports">Ports</button>`;
  row.after(controls);
  const buttons=controls.querySelectorAll("button");
  const slide=controls.querySelector("input");
  const pivot=point(fit.pivot),axis=new Vector3(1,0,0);
  const path=new CurvePath(), pts=fit.line.map(point);
  pts.slice(1).forEach((p,i)=>path.add(new LineCurve3(pts[i],p)));
  const core=new Mesh(new TubeGeometry(path,210,.0019,16,false),
    new MeshStandardMaterial({color:0x008ec9,roughness:.32}));
  core.visible=false;
  root.add(core);
  let active=false,mode="assembly",state="idle";
  slide.oninput=()=>redraw(false,true);
  for(const b of buttons)b.onclick=()=>{
    mode=mode===b.dataset.air?"assembly":b.dataset.air;
    redraw(true,true);
  };
  async function load(){
    state="loading";
    try{
      const {scene}=await new GLTFLoader().loadAsync("./assets/throttle06.glb");
      const objects=[...scene.children];
      if(objects.length!==fit.prototype)throw Error("Incomplete throttle");
      for(const o of objects){
        o.visible=false;
        parts.push({o,key:"throttleStudy",base:o.position.clone(),orientation:o.quaternion.clone()});
        root.add(o);
      }
      state="ready";
    }catch{state="offline";}
    if(active)redraw(false,false);
  }
  return {
    set(view,angle){
      mode=["installed","shaft","ports"].includes(view)?view:"assembly";
      slide.value=String(Math.max(0,Math.min(90,Math.round(Number(angle)||0))));
    },
    show(on,passive=false){
      if(on&&!active&&["idle","offline"].includes(state))load();
      active=on;
      panel.dataset.throttlePack=state;
      controls.hidden=!on||passive;
      slide.disabled=mode==="installed"||mode==="ports"||state!=="ready";
      for(const b of buttons){
        b.classList.toggle("on",mode===b.dataset.air);
        b.setAttribute("aria-pressed",String(mode===b.dataset.air));
      }
      core.visible=on&&!passive&&mode==="ports"&&state==="ready";
    },
    direction(){return mode==="ports"?"throttlePorts":mode==="shaft"?"throttleShaft":"throttleRear";},
    limits(){
      if(mode==="ports")return [[-17,196,172],[78,257,215]];
      if(mode==="shaft")return [[-55,173,204],[55,242,280]];
      return [[-86,158,168],[74,253,301]];
    },
    place({o,key,base,orientation,material},selected,tint,ghost){
      const id=o.userData.occurrence||"",role=o.userData.studyRole;
      o.visible=mode==="installed" ? key!=="throttleStudy"&&fit.beforeIds.includes(id)
        : key==="throttleStudy"&&(mode==="ports"?["port","casting"].includes(role):mode==="shaft"?["moving","casting"].includes(role):true);
      o.material=material;
      if(!o.visible)return;
      o.position.copy(base);
      o.quaternion.copy(orientation);
      if(role==="moving"){
        const rad=slide.valueAsNumber*Math.PI/180;
        o.position.sub(pivot).applyAxisAngle(axis,rad).add(pivot);
        o.quaternion.premultiply(orientation.clone().setFromAxisAngle(axis,rad));
      }
      if(o===selected)o.material=tint(material);
      else if((mode==="ports"||mode==="shaft")&&role==="casting")o.material=ghost(material);
    },
    caption(){
      if(mode==="installed")return [null,"Installed · 8 overlaps","The original body intersects the motor and shaft. Tap Installed again to compare the proposed casting."];
      if(state!=="ready")return [null,"Throttle study",state==="offline"?"Study unavailable. Reopen while connected.":"Loading the comparison assembly…"];
      if(mode==="ports")return [null,"Preheat ports · study","Blue traces the proposed coolant bore between two steel fittings. Hose routes and flow direction remain open."];
      const a=slide.valueAsNumber;
      return [null,"Trial plate · "+a+"°",mode==="shaft"?"The plate sits in a slotted spindle with two screws. Estimated rigid gap "+fit.plateMM[a].toFixed(2)+" mm.":"Drag to open the plate. This 25-part fit study is separate from the installed engine. Travel is illustrative."];
    }
  };
}
