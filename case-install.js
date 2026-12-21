import {
  BufferGeometry,
  CylinderGeometry,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshStandardMaterial,
  MeshBasicMaterial,
  DoubleSide,
  Vector3,
} from "three";
import report from "./dist/case-install.json";
import cuts from "./dist/case-install-sections.json";
import { casePose, fastenerOffset } from "./case-install.mjs";

const finish = (color, metalness = 0.52) =>
  new MeshStandardMaterial({
    color,
    roughness: 0.49,
    metalness,
    flatShading: true,
    envMapIntensity: 0.39,
  });
const materials = {
  case: finish(0x697f91),
  washer: finish(0xad9161, 0.6),
  inlay: finish(0x16191a, 0.05),
  iron: finish(0x435266),
  deck: finish(0xbecad6),
};
function section(row) {
  const group = new Group();
  group.userData.halves = new Map();
  for (const face of cuts[row.site]) {
    const geo = new BufferGeometry();
    const coords = [];
    for (let i = 0; i < face.xyz.length; i += 3) {
      coords.push(
        face.xyz[i] * 1e-6,
        row.zMM * 0.001 + face.xyz[i + 2] * 1e-6,
        -row.yMM * 0.001 - face.xyz[i + 1] * 1e-6,
      );
    }
    geo.setAttribute("position", new Float32BufferAttribute(coords, 3));
    geo.setIndex(face.indices);
    geo.computeVertexNormals();
    if (face.id.endsWith(".washer") || face.id.endsWith(".inlay")) {
      group.userData.halves.set(face.id, geo);
      continue;
    }
    const mat = face.id.endsWith("insert")
      ? materials.iron
      : face.id.endsWith("deck")
        ? materials.deck
        : materials.case;
    const obj = new Mesh(geo, mat);
    obj.raycast = () => {};
    group.add(obj);
  }
  return group;
}

export function caseInstall(panel, root, el, refresh, change) {
  const cache = new Map(),
    originals = new Map();
  const ids = new Map(
    report.positions.flatMap((row) => row.ids.map((id) => [id, row])),
  );
  const layers = new Group();
  layers.visible = false;
  root.add(layers);
  // Transparent OD, not a solid socket model. Leave the working stack visible.
  const r = report.toolODmm / 2000;
  const socket = new Mesh(
    new CylinderGeometry(r, r, 1, 96, 1, true),
    new MeshBasicMaterial({
      color: 0x00bbff,
      transparent: true,
      opacity: 0.33,
      depthWrite: false,
      side: DoubleSide,
    }),
  );
  socket.rotation.z = Math.PI / 2;
  socket.raycast = () => {};
  socket.renderOrder = 45;
  layers.add(socket);
  const tools = el.querySelector("[data-fasteners]");
  const station = tools.querySelector("[data-fit-site]");
  const view = tools.querySelector("[data-fit-view]");
  const toggle = tools.querySelector("button");
  const names = {
    inlay: "Washer with inlay",
    plain: "Plain washer",
    flange: "Flanged bolt",
  };
  let pose;
  station.onchange = () =>
    change(pose.stage, pose.travel, station.value, pose.probe, true);
  view.onchange = () => refresh(true);
  toggle.onclick = () =>
    change(pose.stage, pose.max, pose.row.site, !pose.probe, true);
  function set(stage, value, seat, probe) {
    const p = casePose(report, stage, seat, value, probe);
    if (stage !== pose?.stage) {
      station.replaceChildren();
      for (const row of report.positions) {
        if ((stage === "main") !== (row.figure !== null)) continue;
        const label = row.figure
          ? "#" + row.figure + " · " + row.site.replace(".", " ")
          : row.site;
        station.add(new Option(label, row.site));
      }
    }
    pose = p;
    station.value = p.row.site;
    toggle.textContent = p.probe ? "Hide OD" : "Socket OD";
    toggle.setAttribute("aria-pressed", String(p.probe));
    return p;
  }
  function controls(enabled, p) {
    // The assembly cutaway is local to this view. Restore original mesh
    // references before any other inspection or vehicle view sees them.
    for (const [object, geometry] of originals) object.geometry = geometry;
    originals.clear();
    tools.hidden = !enabled || !p.row;
    layers.visible = !tools.hidden;
    if (!layers.visible) {
      delete panel.dataset.fitSite;
      delete panel.dataset.fitProbe;
      return;
    }
    const row = p.row;
    panel.dataset.fitSite = row.site;
    panel.dataset.fitProbe = String(p.probe);
    if (view.value !== "block" && !cache.has(row.site)) {
      const part = section(row);
      cache.set(row.site, part);
      layers.add(part);
    }
    for (const [key, part] of cache)
      part.visible = view.value !== "block" && row.site === key;
    socket.visible = p.probe;
    if (p.probe) {
      socket.scale.y = (row.stopMM - report.startMM) * 0.001;
      socket.position.set(
        (row.stopMM + report.startMM) * 0.0005,
        row.zMM * 0.001,
        -row.yMM * 0.001,
      );
    }
  }
  function place(o, id, tint, p) {
    const row = ids.get(id);
    const cut = !!p.row && view.value !== "block";
    if (!row) return cut;
    const offset = fastenerOffset(row, p, cut);
    o.visible = offset !== null;
    if (o.visible) {
      o.position.x -= offset * 0.001;
      if (cut && !id.endsWith(".bolt")) {
        originals.set(o, o.geometry);
        o.geometry = cache.get(row.site).userData.halves.get(id);
        o.material = id.endsWith(".washer")
          ? materials.washer
          : materials.inlay;
      }
      if (p.row === row && id.endsWith(".bolt")) o.material = tint(o.material);
    }
    return true;
  }
  function bounds(box, root) {
    const { row } = pose;
    if (view.value === "block") {
      box.expandByPoint(
        root.localToWorld(
          new Vector3(-0.357, row.zMM * 0.001, -row.yMM * 0.001),
        ),
      );
      return;
    }
    box.makeEmpty();
    const detail = view.value === "head";
    const center = detail
      ? row.seatMM - pose.remaining - 4
      : (row.seatMM + 28) * 0.5 - pose.remaining;
    const radius = detail ? 14 : row.figure ? 98 : 69;
    for (const sign of [-1, 1]) {
      box.expandByPoint(
        root.localToWorld(
          new Vector3(
            center + sign * radius,
            row.zMM + sign * (detail ? 13 : 42),
            -row.yMM + sign * 10,
          ).multiplyScalar(0.001),
        ),
      );
    }
  }
  function direction() {
    return view.value === "block" ? [0.44, 1, -0.2] : [0.24, 0.13, 1];
  }
  function caption() {
    const { row, probe, remaining } = pose;
    const title =
      (row.figure
        ? "#" + row.figure + " · " + row.site.replace(".", " ")
        : row.site) +
      " · " +
      (remaining ? remaining + " mm left" : "Seated");
    const text = probe
      ? "Blue 18.5 mm OD · " +
        row.toolGapMM.toFixed(3) +
        " mm modeled gap. Drive fit unverified."
      : names[row.washer] +
        (row.figure
          ? ". ME-03432 position."
          : ". U numbers run front to rear.") +
        " No torque simulated.";
    return [title, text];
  }
  return {
    controls,
    place,
    set,
    bounds,
    direction,
    caption,
    reset(params) {
      view.value = ["block", "head"].includes(params.get("view"))
        ? params.get("view")
        : "section";
    },
    next() {
      return report.positions[report.positions.indexOf(pose.row) + 1];
    },
  };
}
