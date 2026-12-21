import {
  CylinderGeometry, Group, Mesh, MeshBasicMaterial, Quaternion, SphereGeometry, Vector3,
} from "three";
import gap from "./dist/atf-gap.json";

const xyz = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(.001);
const prefix = "p10.ATF.centre.";
const modes = { route:"Route", rail:"Mounts", case:"Gearbox", gap:"Clearance" };

// Work on the installed objects. Restore the cover before any other view.
export function coolerLines(panel, root, draw, select) {
  const bar = document.createElement("div");
  bar.dataset.atf = "";
  bar.hidden = true;
  bar.innerHTML = `<div class="ref-row frame-actions">${Object.entries(modes).map(([key,label]) =>
    '<button data-line-view="'+key+'">'+label+'</button>').join("")}</div>
    <div data-roll-row hidden><div class="ref-row frame-actions">
    <select aria-label="Roll axis" style="max-width:36%"><option value="support">Supports</option><option value="crank">Crank</option></select>
    <input type="range" min="0" max="24" value="24" aria-label="Engine roll" style="min-width:50px;flex:1">
    <output style="font-size:12px;color:#ffcd80;white-space:nowrap"></output></div></div>`;
  panel.append(bar);
  const rollRow = bar.querySelector("[data-roll-row]"),
    slider = bar.querySelector("input"), axis = bar.querySelector("select"),
    output = bar.querySelector("output"), markers = new Group(),
    ink = new MeshBasicMaterial({color:0xffac26,depthTest:false,depthWrite:false,toneMapped:false}),
    end = new SphereGeometry(.00067,16,12),
    left = new Mesh(end,ink), right = new Mesh(end,ink),
    line = new Mesh(new CylinderGeometry(.00031,.00031,1,12),ink);
  for (const m of [left,right,line]) {
    m.renderOrder=95;
    m.raycast=()=>{};
    markers.add(m);
  }
  markers.visible=false;
  root.add(markers);
  let mode="", cover, bracket, rest;
  function pose(){
    if (mode!=="gap") return;
    const {frames,origin,axis:direction}=gap.axes[axis.value];
    const {points,gap:mm,deg}=frames[slider.valueAsNumber];
    const center=xyz(origin);
    const rotation=new Quaternion().setFromAxisAngle(xyz(direction).normalize(),deg*Math.PI/180);
    cover.position.copy(rest.p).sub(center).applyQuaternion(rotation).add(center);
    cover.quaternion.copy(rotation).multiply(rest.q);
    cover.updateMatrixWorld();
    const [a,b]=points.map(xyz);
    left.position.copy(a);
    right.position.copy(b);
    line.position.copy(a).lerp(b,.5);
    line.scale.y=a.distanceTo(b);
    line.quaternion.setFromUnitVectors(new Vector3(0,1,0),b.clone().sub(a).normalize());
    output.textContent=(deg>0?"+":"")+deg+"° · "+mm.toFixed(2)+" mm";
    slider.setAttribute("aria-valuetext",output.textContent);
    draw();
  }
  axis.onchange=slider.oninput=pose;
  for (const b of bar.querySelectorAll("button")) b.onclick=()=>select(b.dataset.lineView);
  function reset(){
    if (rest) {
      cover.position.copy(rest.p);
      cover.quaternion.copy(rest.q);
      cover.updateMatrixWorld();
    }
    rest=null;
    mode="";
    bar.hidden=true;
    markers.visible=false;
  }
  function begin(parts,scene){
    reset();
    mode=Object.hasOwn(modes,scene)?scene:"route";
    bar.hidden=false;
    for (const b of bar.querySelectorAll("button")) {
      const active=b.dataset.lineView===mode;
      b.setAttribute("aria-pressed",String(active));
      b.classList.toggle("on",active);
    }
    rollRow.hidden=mode!=="gap";
    if(mode==="gap"){
      cover=parts.find(m=>m.userData.occurrence===gap.cover);
      bracket=parts.find(m=>m.userData.occurrence===gap.bracket);
      rest={p:cover.position.clone(),q:cover.quaternion.clone()};
      pose();
    }
    return parts.filter(({userData:d})=>{
      const id=d.occurrence;
      if(mode==="gap")return [gap.cover,gap.bracket,prefix+"Rail.bolt.1"].includes(id);
      if(mode==="rail")return d.atfRole==="Frame pipe";
      if(mode==="case")return ["Flex","Case elbow"].includes(d.atfRole);
      return id.startsWith(prefix)||/^p07\.(LH|RH)\.atf$/.test(id);
    });
  }
  return {begin,reset,
    get active(){return !!mode;},
    get direction(){
      if(mode==="route")return new Vector3(.43,1.4,1.05);
      if(mode==="rail")return new Vector3(1,.78,.67);
      if(mode==="case")return new Vector3(.76,.5,-.92);
    },
    get closeup(){return mode==="gap";},
    sync(sliced){
      if(!mode)return;
      markers.visible=mode==="gap" && cover.visible && bracket.visible && !sliced;
      slider.disabled=axis.disabled=mode==="gap"&&!markers.visible;
      if(mode==="gap")output.hidden=!markers.visible;
      return {
        route:"ATF cooler · Four hoses and two frame pipes · Estimated",
        rail:"Three mounts on the left rail · Estimated attachment points",
        case:"Gearbox elbows and flexible hoses · Estimated port positions",
        gap:markers.visible?"Bracket to timing cover · Estimated roll and clearance":"Restore both parts and clear the slice to measure",
      }[mode];
    }
  };
}
