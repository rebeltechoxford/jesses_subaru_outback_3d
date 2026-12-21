import {
  BufferGeometry,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshStandardMaterial,
  Vector3,
} from "three";
import { sealToolPose } from "./seal-tools.mjs";
import cut from "./dist/seal-tool-meshes.json";
import report from "./dist/seal-tools.json";

function material(color, metalness, roughness) {
  return new MeshStandardMaterial({
    color,
    metalness,
    roughness,
    flatShading: true,
    envMapIntensity: 0.33,
  });
}
const steel = material(0x46545f, 0.58, 0.33),
  alloy = material(0xa1adbc, 0.46, 0.47);
const surface = {
  guide: material(0xeab051, 0.63, 0.34),
  driver: material(0x4388c8, 0.61, 0.32),
  bolt0: steel,
  bolt4: steel,
  seal: material(0xf36c1c, 0.04, 0.63),
  LH: alloy,
  RH: alloy,
  LHCase: material(0x67778a, 0.41, 0.56),
  RHCase: material(0x67778a, 0.41, 0.56),
  outlet: material(0x596676, 0.65, 0.32),
};
function model(data) {
  const layer = new Group();
  for (const [key, { xyz, indices }] of Object.entries(data)) {
    const geometry = new BufferGeometry();
    const coords = [];
    for (let i = 0; i < xyz.length; i += 3)
      coords.push(xyz[i] * 1e-6, xyz[i + 2] * 1e-6, -xyz[i + 1] * 1e-6);
    geometry.setAttribute("position", new Float32BufferAttribute(coords, 3));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();
    const o = new Mesh(geometry, surface[key]);
    o.name = key;
    o.raycast = () => {};
    layer.add(o);
  }
  return layer;
}
export function sealTools(root, panel, el, refresh) {
  const group = new Group(),
    cache = {};
  group.visible = false;
  root.add(group);
  const buttons = el.querySelector("[data-seal-tools]");
  let mode = "bare",
    current = sealToolPose("bare", 0);
  function select(name) {
    mode = sealToolPose(name, 0).name;
    for (const button of buttons.querySelectorAll("button")) {
      const active = button.dataset.toolView === mode;
      button.setAttribute("aria-pressed", String(active));
      button.classList.toggle("on", active);
    }
  }
  for (const button of buttons.querySelectorAll("button"))
    button.onclick = () => {
      select(button.dataset.toolView);
      refresh(true);
    };
  function controls(enabled, pose) {
    buttons.hidden = !enabled || !pose.showSeal;
    current = sealToolPose(buttons.hidden ? "bare" : mode, pose.travel);
    group.visible = current.active;
    if (buttons.hidden) delete panel.dataset.sealTool;
    else panel.dataset.sealTool = current.name;
    if (!current.active) return;
    const name = current.section ? "section" : "full";
    if (!cache[name]) {
      cache[name] = model(cut[name]);
      group.add(cache[name]);
    }
    for (const [key, layer] of Object.entries(cache))
      layer.visible = name === key;
    for (const o of cache[name].children) {
      const k = o.name.startsWith("bolt") ? "bolt" : o.name;
      const offset = current[k];
      o.visible = offset !== null;
      o.position.z = -(offset || 0) * 0.001;
    }
  }
  function bounds(box) {
    if (current.lip) {
      box.makeEmpty();
      const axial = 182 + current.seal;
      for (const sign of [-1, 1])
        box.expandByPoint(
          root.localToWorld(
            new Vector3(
              -47 + sign * 15,
              -3.5 + sign * 8,
              -axial + sign * 18,
            ).multiplyScalar(0.001),
          ),
        );
      return;
    }
    const mid = current.setup ? 217 : 238,
      r = current.setup ? 84 : 78;
    box.makeEmpty();
    for (const sign of [-1, 1]) {
      box.expandByPoint(
        root.localToWorld(
          new Vector3(sign * r, sign * r, -mid + sign * r).multiplyScalar(
            0.001,
          ),
        ),
      );
    }
  }
  function caption() {
    if (current.setup)
      return [
        "ST1 · Guide 499597100",
        current.guide
          ? "Gold guide · " +
            current.guide +
            " mm to face. Opposed bolt positions estimated."
          : "Guide at crank face. Bolts " +
            current.bolt +
            " mm from seat. Centre fit unverified.",
      ];
    if (current.lip)
      return [
        "Seal lip · " + current.seal + " mm left",
        "Orange lip · gold guide · blue driver. No rubber deformation.",
      ];
    const hit =
      current.seal > 9.5
        ? "Approach"
        : current.seal === 0
          ? "Seated in model"
          : "Seal entry";
    return [
      current.section ? "Section · " + hit : "ST2 · Installer 499587200",
      current.section
        ? "Blue driver · gold guide · orange seal. Rigid fit preview."
        : current.seal +
          " mm left. Model gap to guide " +
          report.minimaMM.driverToGuide.toFixed(2) +
          " mm minimum.",
    ];
  }
  return {
    controls,
    bounds,
    caption,
    drive: () => select("driver"),
    get lip() {
      return current.lip;
    },
    reset: (params) => select(params.get("tool")),
    get active() {
      return current.active;
    },
    get section() {
      return current.section;
    },
    get setup() {
      return current.setup;
    },
    direction: () =>
      current.section
        ? [1, 0.045, -0.08]
        : current.setup
          ? [0.79, 0.36, -1]
          : [1, 0.35, -0.58],
  };
}
