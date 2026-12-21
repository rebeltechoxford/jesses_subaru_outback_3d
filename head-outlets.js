import { Group, Mesh, MeshStandardMaterial, CurvePath, LineCurve3, TubeGeometry } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";
import { connector } from "./ect-study.js";
import { throttleStudy } from "./throttle-study.js";
import report from "./dist/head-outlets.json";

// Attach only the installed cooling parts needed by this study. Keep the
// engine usable offline even if the radiator pack hasn't been downloaded.
export function headOutlets(panel, root, parts, point, crank, redraw) {
  const row = document.createElement("div");
  row.className = "ref-row frame-actions";
  row.hidden = true;
  panel.querySelector("[data-timing]").after(row);
  const e8=connector(panel,row,point,(reframe)=>redraw(reframe,true));
  const throttle=throttleStudy(panel,row,root,parts,point,redraw);
  const modes = {
    throttle:["Throttle"],
    both: ["Both", "Two front outlets", "Each head feeds a separate upper radiator hose. The short stubs mark the radiator end."],
    LH: ["LH", "LH · compressor side", "The closest belt gap is 6.82 mm. The hose passes 6.01 mm from the fan wiring in the roll study."],
    RH: ["RH", "RH · steering pump side", "The clamp clears the belt by 6.51 mm in the model. The narrow passage behind the intake needs measurement."],
    sender: ["Sensor", "Coolant temperature sensor", "The sender seats on a sealing washer above the LH passage. Tap the connector or hex to identify it."],
    heater: ["Heat", "Heater supply", "The rear branch now feeds the heater. Select Return below for the separate pipe back to the pump."],
    probe: ["Bore", "Head passages · estimated", "Blue follows a 1.6 mm radius probe from each head to its radiator neck. Flow and pressure remain unverified."],
  };
  let mode="both", active=false, state="idle";
  for(const [name,[label]] of Object.entries(modes)) {
    const b=document.createElement("button");
    b.textContent=label;
    b.dataset.hotMode=name;
    b.style.minWidth="0";
    b.style.paddingInline="3px";
    b.onclick=()=>{mode=name;redraw(true);};
    row.append(b);
  }
  const traces = new Group();
  root.add(traces);
  for(const s of ["RH","LH"]) {
    const pts=report.probes[s].points.map(point);
    const path=new CurvePath();
    pts.slice(1).forEach((q,i)=>path.add(new LineCurve3(pts[i],q)));
    traces.add(new Mesh(new TubeGeometry(path,440,.0016,12,false),
      new MeshStandardMaterial({color:0x00a6d9,roughness:.31})));
  }
  const cooling=/^p07\.(LH|RH)\.(upper|in\.mouth|tankClamp|engineClamp)(\.|$)/;
  async function load() {
    state="loading";
    try {
      const r=await fetch("./systems/cooling07.bin");
      if(!r.ok)throw Error("Cooling download");
      const bytes=gunzipSync(new Uint8Array(await r.arrayBuffer()));
      const {scene}=await new GLTFLoader().parseAsync(bytes.buffer,"./assets/");
      const targets=scene.children.filter(o=>cooling.test(o.userData.occurrence));
      if(targets.length!==16)throw Error("Upper connections");
      for(const o of targets) {
        o.position.sub(point(crank));
        o.visible=false;
        parts.push({o,key:"hoseStudy",base:o.position.clone(),orientation:o.quaternion.clone()});
        root.add(o);
      }
      state="ready";
    } catch {state="offline";}
    if(active)redraw(false);
  }
  return {
    set(v,view,air,plate){e8.set(view);throttle.set(air,plate);mode=Object.hasOwn(modes,v)?v:"both";},
    show(on,withPurge=false) {
      if(on&&!active&&["idle","offline"].includes(state))load();
      active=on;
      row.hidden=!on;
      e8.show(on&&mode==="sender");
      throttle.show(withPurge||(on&&mode==="throttle"),withPurge);
      traces.visible=on&&mode==="probe";
      panel.dataset.hotPack=state;
      for(const b of row.children) {
        const chosen=mode===b.dataset.hotMode;
        b.classList.toggle("on",chosen);
        b.setAttribute("aria-pressed",String(chosen));
      }
    },
    direction(){return ({throttle:throttle.direction(),sender:e8.direction(),heater:"returnPipe",RH:"hotR",LH:"hotL"})[mode]||"hotFront";},
    bounds(box) {
      const lim={
        LH:[[174,-310,99],[252,-124,201]], RH:[[-288,-310,72],[-190,-133,181]],
        sender:e8.limits(), throttle:throttle.limits(),
        heater:[[73,77,84],[123,337,167]],
        both:[[-413,-485,-183],[413,-109,295]],
        probe:[[-285,-485,50],[255,-109,264]]
      }[mode];
      box.makeEmpty();
      for(const q of lim)box.expandByPoint(root.localToWorld(point(q)));
    },
    place({o,key,base,orientation,material},selected,tint,ghost) {
      if(mode==="throttle")return throttle.place({o,key,base,orientation,material},selected,tint,ghost);
      if(key==="throttleStudy"||key==="purgeStudy"||key==="purgeContext"){o.visible=false;return;}
      const id=o.userData.occurrence||"";
      const bank=mode==="sender"?"LH":mode;
      const either=mode==="both"||mode==="probe";
      const host=id.endsWith(".cylinder.head")&&(either||id.includes("."+bank+"."));
      const neck=id.startsWith("ez.centre.head.outlet.")&&(either||id.endsWith(bank));
      const sensor=((id.includes("sender")&&id.startsWith("ez.centre."))||(o.userData.ectRole&&mode!=="probe"))&&(either||bank==="LH");
      const trunk=id==="ez.LH.harness.trunk"&&["LH","both","sender"].includes(mode);
      const supply=["ez.centre.water.gallery","ez.centre.water.outlet","ez.centre.hose.bead"].includes(id);
      const hose=key==="hoseStudy"&&(either||id.includes("."+bank+"."));
      const drive=(["drive","accessories"].includes(o.userData.groupID)&&id!=="ez.centre.pump.inlet") || (mode==="both"&&o.userData.engineStudy&&o.userData.groupID==="timing");
      const context=drive&&["both","LH","RH"].includes(mode);
      o.visible=Boolean(mode==="heater"?supply:host||neck||sensor||trunk||hose||context);
      o.material=material;
      if(!o.visible)return;
      o.position.copy(base);
      o.quaternion.copy(orientation);
      if(mode==="sender")e8.place(o,base,orientation);
      o.material=host||(mode==="sender"&&e8.ghost(id)&&o!==selected)||mode==="probe"||(context&&mode!=="both"&&id!=="ez.centre.serpentine.belt")?ghost(material):o===selected?tint(material):material;
    },
    caption(d) {
      const [,title,body]=mode==="throttle"?throttle.caption():mode==="sender"?e8.caption():modes[mode];
      panel.querySelector(".frame-info strong").textContent=d?.part||title;
      panel.querySelector(".frame-info span").textContent=state==="offline"&&mode!=="sender"&&mode!=="throttle"?"Engine only. Download Cooling and reopen this view to see the radiator hoses.":body;
      return mode;
    }
  };
}
