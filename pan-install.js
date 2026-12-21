import {
  BufferGeometry,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshStandardMaterial,
  Vector3,
} from "three";
import mounts from "./dist/pan-mounts.json";
import report from "./dist/pan-install.json";
import slices from "./dist/pan-sections.json";

const block = new Set(report.fixed),
  pan = new Set(report.pan);
const rings = new Map(report.seals.map((s, i) => [s.id, i + 1]));
const cast = (color, metalness = 0.35) =>
  new MeshStandardMaterial({
    color,
    metalness,
    roughness: 0.53,
    flatShading: true,
    envMapIntensity: 0.4,
  });
const colors = {
  block: cast(0x505e6e),
  gallery: cast(0x195678),
  flange: cast(0x216b97),
  ring: cast(0xee4c08, 0.02),
};
const bead = cast(0xffb329, 0.04);
function cut(parts) {
  const g = new Group();
  for (const [key, data] of Object.entries(parts)) {
    const geometry = new BufferGeometry();
    geometry.setAttribute(
      "position",
      new Float32BufferAttribute(
        data.xyz.map((x) => x * 1e-6),
        3,
      ),
    );
    geometry.setIndex(data.indices);
    geometry.computeVertexNormals();
    const m = new Mesh(geometry, colors[key]);
    m.name = key;
    m.raycast = () => {};
    g.add(m);
  }
  return g;
}
export function panInstall(root, panel, el, refresh, move) {
  const controls = el.querySelector("[data-pan-views]");
  const view = controls.querySelector("[data-pan-view]"),
    ring = controls.querySelector("[data-pan-ring]");
  for (const s of report.seals)
    ring.add(new window.Option(s.label, String(ring.length + 1)));
  const site = controls.querySelector("[data-pan-site]");
  const bolts = new Set(mounts.sites.map((s) => s.id));
  const fitting = () => view.value === "bolts" || view.value === "seat";
  const current = () => mounts.sites[site.selectedIndex];
  for (const s of mounts.sites)
    site.add(
      new window.Option(
        "Bolt " + s.site + " · " + (s.centerMM[0] > 0 ? "LH" : "RH"),
        String(s.site),
      ),
    );
  site.onchange = () => refresh(true);
  const layer = new Group(),
    cache = new Map();
  root.add(layer);
  layer.visible = false;
  let pose;
  const row = () => report.seals[ring.selectedIndex];
  const section = () => view.value === "section" || view.value === "detail";
  view.onchange = () => {
    if (fitting() !== pose.bolting)
      move(fitting() ? mounts.strokeMM : report.travelMM);
    refresh(true);
  };
  ring.onchange = () => refresh(true);
  function reset(params) {
    site.value = params.get("bolt") || "1";
    if (site.selectedIndex < 0) site.selectedIndex = 0;
    view.value = params.get("pan") || "joint";
    if (view.selectedIndex < 0) view.selectedIndex = 0;
    ring.value = params.get("ring") || "1";
    if (ring.selectedIndex < 0) ring.selectedIndex = 0;
  }
  function set(value) {
    const max = fitting() ? mounts.strokeMM : report.travelMM;
    const travel = Math.min(
      max,
      Math.max(
        0,
        Math.round((Number(value) || 0) / report.stepMM) * report.stepMM,
      ),
    );
    return {
      stage: "pan",
      bolting: fitting(),
      travel,
      max,
      remaining: max - travel,
    };
  }
  function show(enabled, state) {
    pose = state;
    controls.hidden = !enabled || pose.stage !== "pan";
    layer.visible = false;
    if (controls.hidden) {
      delete panel.dataset.panView;
      return;
    }
    panel.dataset.panView = view.value;
    site.hidden = !fitting();
    ring.hidden = !section() && view.value !== "block";
    if (!section()) return;
    if (!cache.has(ring.value)) {
      const g = cut(slices[ring.selectedIndex]);
      cache.set(ring.value, g);
      layer.add(g);
    }
    layer.visible = true;
    for (const [n, g] of cache) {
      g.visible = n === ring.value;
      if (g.visible)
        for (const m of g.children)
          m.position.y = ["flange", "gallery"].includes(m.name)
            ? -pose.remaining / 1000
            : 0;
    }
  }
  function place(o, id) {
    if (section()) return;
    if (fitting() && bolts.has(id)) {
      o.visible = true;
      if (id === current().id) {
        o.material = colors.ring;
        o.position.y -= pose.remaining / 1000;
      } else o.material = bead;
      return;
    }
    const moving = pan.has(id);
    const fixed = block.has(id) || rings.has(id);
    o.visible =
      (moving && view.value !== "block") || (fixed && view.value !== "land");
    if (!o.visible) return;
    if (moving && !fitting()) o.position.y -= pose.remaining / 1000;
    if (rings.has(id))
      o.material =
        view.value === "block" && id !== row().id
          ? colors.gallery
          : colors.ring;
    if (id === "oil.panSeal") o.material = bead;
  }
  function bounds(box) {
    box.makeEmpty();
    function point(x, y, z) {
      box.expandByPoint(
        root.localToWorld(new Vector3(x, y, z).multiplyScalar(0.001)),
      );
    }
    if (fitting()) {
      if (view.value === "bolts") {
        point(-211, -206, -211);
        point(211, -106, 224);
      } else {
        const [x, y] = current().centerMM;
        const h = current().seatMM;
        const r = pose.remaining ? 42 : 27;
        point(x - r, h - 9 - pose.remaining, -y - r);
        point(x + r, h + 12, -y + r);
      }
    } else if (section()) {
      const w = row().diameterMM / 2 + 5;
      if (view.value === "detail") {
        const x = (row().diameterMM - row().depthMM) / 2;
        point(x - 6, -5 - pose.remaining, 0);
        point(x + 6, 3, 1.5);
      } else {
        point(-w, -9 - pose.remaining, 0);
        point(w, 9, 1.5);
      }
    } else if (view.value === "land") {
      point(-204, -230 - pose.remaining, -194);
      point(204, -106 - pose.remaining, 181);
    } else {
      point(-205, view.value === "block" ? -106 : -322, -205);
      point(205, 113, 215);
    }
  }
  function direction() {
    return {
      bolts: [0, -1, 0.006],
      seat:
        current().seatMM === -135
          ? [0, -1, 0.006]
          : [Math.sign(current().centerMM[0]) * 0.42, -1, -0.16],
      joint: [0.95, 0.26, 0.76],
      land: [0.01, 1, 0.14],
      block: [0.01, -1, 0.12],
      section: [0.04, 0.07, 1],
      detail: [0.12, 0.15, 1],
    }[view.value];
  }
  function describe(selected, manual, review, link) {
    const gap = pose.remaining
      ? pose.remaining + " mm to rail"
      : "Seated in model";
    const s = row();
    const bolt = current();
    const note = bolt.installedObstacles.length
      ? "Installed access blocked by " +
        ({
          3: "the level switch",
          5: "RH exhaust",
          7: "LH exhaust",
          9: "cooler and ATF line",
          10: "LH exhaust",
          11: "water neck and ATF line",
          12: "RH exhaust",
        }[bolt.site] || "nearby parts") +
        "."
      : "Straight probe clears in the installed model.";
    const caption = [
      "Bolt " +
        bolt.site +
        " · " +
        (pose.remaining ? pose.remaining + " mm to seat" : "Seated"),
      "ME-03440 · " + note + " Estimated fit.",
    ];
    const [name, text] = {
      bolts: caption,
      seat: caption,
      joint: [
        "Upper pan · " + gap,
        "Pistons fitted. Choose Bolt map to inspect the twelve mounting points after seating.",
      ],
      block: [
        s.label + " · block",
        "Orange marks the selected O-ring. The other nine are blue. Rings stay on the case during travel.",
      ],
      land: [
        "Upper flange · " + gap,
        "Gold traces the liquid gasket. Its open ends face the timing cover. Width and depth are estimated.",
      ],
      section: [
        s.label + " · " + gap,
        "Orange ring on the block, blue groove below. Estimated " +
          s.depthMM +
          " mm depth. No squeeze modeled.",
      ],
    }[section() ? "section" : view.value];
    const info = panel.querySelector(".frame-info");
    const id = selected?.userData.occurrence;
    info.querySelector("strong").textContent =
      id && selected.visible ? selected.userData.part || id : name;
    info.querySelector("span").textContent = text;
    panel.querySelector("[data-ref]").href =
      manual + "#page=" + (view.value === "joint" || fitting() ? 215 : 214);
    review.href = fitting() ? "./pan-mounts.json" : "./pan-install.json";
    review.textContent = "Fit checks";
    link.href = "./assets/ez36-oil.glb";
    link.download = "ez36-oil.glb";
  }
  return {
    set,
    reset,
    show,
    place,
    bounds,
    direction,
    describe,
    get canAdvance() {
      return fitting() && site.selectedIndex < 11;
    },
    next() {
      if (fitting()) site.selectedIndex = (site.selectedIndex + 1) % 12;
    },
    get active() {
      return pose?.stage === "pan";
    },
    get follow() {
      return section() || view.value === "land" || view.value === "seat";
    },
  };
}
