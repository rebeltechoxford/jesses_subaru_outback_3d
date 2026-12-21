import {Vector3} from "three";
import fit from "./dist/ect-fit.json";

// Frames and vertex indices come from the installed mesh fit check. The
// insulating sleeve, conductors and tape all share the same transported axes.
function bend(o, lift, original) {
  const id=o.userData.occurrence;
  const indices=fit.indices[id];
  const wrap=id.endsWith(".wrap"), core=id.includes(".core.");
  const offset=wrap?0:id.endsWith(".1")?-1:1;
  const rows=wrap?84:103;
  const radii=wrap?[3.22,2.18]:core?[.415]:[.94,.425];
  const section=fit.flex[2*lift];
  if(o.geometry===original)o.geometry=original.clone();
  const positions=o.geometry.getAttribute("position");
  const p=new Vector3();
  o.updateMatrix();
  const local=o.matrix.clone().invert();
  for(let i=0;i<positions.count;i++) {
    const n=indices[i], row=Math.floor(n/24), theta=2*Math.PI*(n%24)/24;
    const [x,y,z,ux,uy,uz,vx,vy,vz,half]=section[row%rows+(wrap?19:0)];
    const r=radii[Math.floor(row/rows)];
    const u=offset*half+r*Math.cos(theta), v=r*Math.sin(theta);
    p.set(x+ux*u+vx*v,z+uz*u+vz*v,-y-uy*u-vy*v).multiplyScalar(.001).applyMatrix4(local);
    positions.setXYZ(i,p.x,p.y,p.z);
  }
  positions.needsUpdate=true;
  o.geometry.computeVertexNormals();
  o.geometry.computeBoundingBox();
  o.geometry.computeBoundingSphere();
}

export function connector(panel,row,point,redraw) {
  const controls=document.createElement("div");
  controls.className="ref-row frame-actions";
  controls.hidden=true;
  controls.innerHTML=`<button data-e8-play>Release</button>
    <input aria-label="E8 connector release" data-e8-step type="range" min="0" max="46" value="0" style="min-width:48px;width:0;flex:1">
    <button data-e8-view="pins">Pins</button><button data-e8-view="loom">Loom</button>`;
  row.after(controls);
  const slider=controls.querySelector("input"), play=controls.querySelector("button");
  const buttons=controls.querySelectorAll("[data-e8-view]");
  const hinge=point(fit.hinge), axis=new Vector3(1,0,0);
  const changed=new Map();
  let mode="shell",timer=0,step=0,direction=1;
  function stop(){clearInterval(timer);timer=0;}
  function scrub(i) {
    step=i;
    if(!step||step===46){stop();direction=step?-1:1;}
    redraw(false);
  }
  slider.oninput=()=>{stop();scrub(slider.valueAsNumber);};
  play.onclick=()=>{
    if(timer){stop();redraw(false);return;}
    timer=setInterval(()=>scrub(step+direction),75);
    scrub(step+direction);
  };
  for(const b of buttons)b.onclick=()=>{
    mode=mode===b.dataset.e8View?"shell":b.dataset.e8View;
    redraw(true);
  };
  function restore(o,entry) {
    if(entry.original!==o.geometry){o.geometry.dispose();o.geometry=entry.original;}
    o.position.copy(entry.base);
    o.quaternion.copy(entry.orientation);
    changed.delete(o);
  }
  return {
    set(view) {
      stop();
      mode=["pins","loom"].includes(view)?view:"shell";
      step=view==="off"?46:0;
      direction=step?-1:1;
    },
    show(on) {
      controls.hidden=!on;
      if(!on||step===0)for(const [o,entry] of changed)restore(o,entry);
      if(!on){stop();return;}
      slider.value=step;
      panel.dataset.e8Step=String(step);
      play.textContent=timer?"Pause":direction>0?"Release":"Refit";
      for(const b of buttons){
        const chosen=b.dataset.e8View===mode;
        b.classList.toggle("on",chosen);
        b.setAttribute("aria-pressed",String(chosen));
      }
    },
    direction(){return mode==="loom"?"e8Rear":"senderClose";},
    ghost(id){return mode==="pins"&&(id.endsWith(".socket")||id.endsWith("sender.plug"));},
    limits(){
      if(mode==="loom")return [[198,-190,135],[291,-132,229]];
      if(mode==="pins")return [[195,-190,161],[226,-164,207]];
      return [[190,-198,147],[231,-153,218]];
    },
    place(o,base,orientation) {
      const {occurrence:id,ectRole:role}=o.userData;
      if(mode==="pins"&&(role==="latch"||id.includes(".wire.")||id.endsWith(".wrap")))o.visible=false;
      if(mode==="loom"&&id.endsWith(".wrap"))o.visible=false;
      if(!step||!role||role==="fixed")return;
      const pose=fit.samples[step];
      if(!changed.has(o))changed.set(o,{base,orientation,original:o.geometry});
      const entry=changed.get(o);
      if(role==="flex") {
        if(entry.lift!==pose.lift)bend(o,pose.lift,entry.original);
        entry.lift=pose.lift;
        return;
      }
      if(role==="latch"){
        const r=pose.angle*Math.PI/180;
        o.position.sub(hinge).applyAxisAngle(axis,r).add(hinge);
        o.quaternion.premultiply(o.quaternion.clone().setFromAxisAngle(axis,r));
      }
      o.position.y+=pose.lift*.001;
    },
    caption() {
      const {lift,angle}=fit.samples[step];
      const stage=step===0?"Seated":step===46?"Off":step<=11?"Latch":step<=35?"Travel":"Return";
      const text=mode==="pins"?"Cutaway · blades, receptacles and copper cores. Contact fit is estimated.":
        mode==="loom"?"Tape hidden · pin 1 yellow/green return, pin 2 brown/white signal. Branch routing estimated.":
        "Brown two-pin coolant plug on the LH outlet. Tab travel and wire flex are estimates.";
      return [null,`E8 · ${stage} · ${lift>0 && step<=35 ? lift+" mm" : step===46?"12 mm":Math.abs(angle)+"°"}`,text];
    }
  };
}
