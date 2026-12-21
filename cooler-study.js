import {
  BufferGeometry, CircleGeometry, DoubleSide, Float32BufferAttribute, Group, Mesh, MeshBasicMaterial,
} from "three";
import { valveMotion } from "./thermostat.mjs";
import cuts from "./dist/cooler-cuts.json";

// Caps are sampled from the installed GLBs at the three inspection planes.
// Arbitrary slider positions continue to use the usual live clipping plane.
const colors = {
  wax: 0xe07732, valve: 0x186e93, pin: 0xffc65e,
  pad: 0x306da0, casting: 0x637480, land: 0x45505f, runner: 0x23817d,
  oil: 0xffaf32, coolant: 0x66dafa, body: 0x9baabe, union: 0x48515f, seal: 0xbc4828,
};
export function coolerStudy(root, panel, choose) {
  const row = document.createElement("div");
  row.className = "ref-row frame-actions";
  row.dataset.cooler = "";
  const group = new Group();
  group.visible = false;
  root.add(group);
  const styles = Object.fromEntries(Object.entries(colors).map(([key,color]) =>
    [key,new MeshBasicMaterial({ color, side:DoubleSide, toneMapped:false })]));
  const ink = new MeshBasicMaterial({color:0x32220e,side:DoubleSide,toneMapped:false});
  const white = new MeshBasicMaterial({color:0xffffff,side:DoubleSide,toneMapped:false});
  for (const [plane,list] of Object.entries(cuts)) {
    const layer = new Group();
    layer.name = plane;
    group.add(layer);
    for (const cap of list) {
      const geometry = new BufferGeometry();
      const positions = [];
      for (let i=0; i<cap.xy.length; i+=2)
        positions.push(cap.xy[i]*1e-6,cap.xy[i+1]*1e-6,Number(plane)*.001+.000025);
      geometry.setAttribute("position", new Float32BufferAttribute(positions,3));
      geometry.setIndex(cap.triangles);
      const mesh = new Mesh(geometry,styles[cap.tag]);
      mesh.raycast = () => {};
      mesh.name = cap.id;
      layer.add(mesh);
    }
    // Match the actual direction of flow through the two distinct passages.
    if (plane === "152") {
      for (const [z,d] of [[-150,-1],[-171,1]]) {
        const arrow = new BufferGeometry();
        arrow.setAttribute("position",new Float32BufferAttribute(
          [[3,0],[-2,-1.8],[-1,0],[-2,1.8]].flatMap(([u,v])=>[
            (-145+u*d)*.001, (z+v)*.001, .15212]),3));
        arrow.setIndex([0,1,2,0,2,3]);
        const mesh = new Mesh(arrow,ink);
        mesh.raycast = () => {};
        layer.add(mesh);
      }
    } else if (plane === "159") {
      for (const z of [-188,-184,-181]) {
        for (const [radius,mat,offset] of [[1.27,ink,.00011],[.82,white,.00016]]) {
          const dot = new Mesh(new CircleGeometry(radius*.001,24),mat);
          dot.position.set(-.129,z*.001,.159+offset);
          dot.raycast = () => {};
          layer.add(dot);
        }
      }
    }
  }
  for (const [label,value,stage] of [["Oil ports",50,"saddle"],["Backing",45,"saddle"],["Hoses",0,"hoses"],["Valve",50,"thermostat"]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.dataset.plane = String(value);
    button.dataset.stage = stage;
    button.onclick = () => choose(stage,value);
    row.append(button);
  }
  return function show(section, mode, at, lift) {
    const active = ["saddle","hoses","thermostat"].includes(section);
    if (active && !row.parentNode) panel.querySelector("[data-oil]").after(row);
    if (!active) row.remove();
    const plane = mode !== "slice" ? null
      : section === "thermostat" && at === 50 ? "145"
      : section === "saddle" ? ({50:"152",45:"159"})[at] : null;
    group.visible = !!plane;
    for (const layer of group.children) layer.visible = layer.name === plane;
    if (plane === "145")
      for (const mesh of group.getObjectByName(plane).children)
        valveMotion(mesh,mesh.name,lift,true);
    for (const b of row.children) {
      const value = Number(b.dataset.plane);
      b.setAttribute("aria-pressed",section === b.dataset.stage && (section !== "saddle" || (!!plane && value===at)));
    }
  };
}
