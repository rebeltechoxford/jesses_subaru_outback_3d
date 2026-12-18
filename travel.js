import alignment from "./rear-alignment.json";
import { patch } from "./inspection.js";
import {
  MeshBasicMaterial,
  SphereGeometry,
  Mesh,
  CylinderGeometry,
  Matrix4,
  Vector3,
  MeshStandardMaterial,
  DoubleSide,
} from "three";
import motion from "./linked-report.json";
const convert = new Matrix4().set(
  0.001,
  0,
  0,
  0,
  0,
  0,
  0.001,
  0,
  0,
  -0.001,
  0,
  0,
  0,
  0,
  0,
  1,
);
const inverse = convert.clone().invert();
export function pose(row) {
  const m = new Matrix4().set(...row, 0, 0, 0, 1);
  return m.premultiply(convert).multiply(inverse);
}
const mm = (value) => value.toFixed(1) + " mm";
const deg = (value) => value.toFixed(1) + "°";
export const linkedControls = `
<label data-linked hidden class="ref-row ref-light">Steering wheel<input aria-label="Steering wheel angle" type="range" data-turn min="-32" max="32" step="1" value="0"><span data-turn-value></span></label>
<div data-linked hidden class="ref-row frame-actions">
<select aria-label="Left wheel travel" data-left></select><select aria-label="Right wheel travel" data-right></select>
<button data-tight title="Show the smallest modeled tire gap">Closest</button></div>
<div data-linked hidden class="ref-row frame-actions"><select aria-label="Rear tire alignment" data-alignment><option value="">Linked model</option><option value="-60">FS-2 nominal tire</option><option value="-105">FS-2 tight case</option></select><a href="./phase03-refined.csv" download>Fine sweep ↓</a><a href="./rear-alignment.csv" data-camber download>Alignment ↓</a></div>`;
export function createTravel(root, panel, refresh, sectionBar) {
  const get = (s) => panel.querySelector(s);
  const turn = get("[data-turn]"),
    left = get("[data-left]"),
    right = get("[data-right]");
  const members = [],
    height = [left, right];
  const ghost = new MeshStandardMaterial({
    metalness: 0.3,
    color: 0x546375,
    roughness: 0.65,
    transparent: true,
    opacity: 0.38,
    depthWrite: false,
    side: DoubleSide,
  });
  let active, which;
  const targets = new Map(),
    fixed = [],
    sources = new Map();
  const frameMat = ghost.clone();
  frameMat.color.set(0x647889);
  frameMat.opacity = 0.48;
  const markMat = new MeshBasicMaterial({
    color: 0xff881c,
    depthTest: false,
    depthWrite: false,
    transparent: true,
  });
  const mark = new Mesh(new CylinderGeometry(0.003, 0.003, 1, 12), markMat);
  const dot = new Mesh(new SphereGeometry(0.009, 16, 12), markMat);
  const guide = frameMat.clone();
  guide.color.set(0xfa9947);
  guide.opacity = 0.52;
  function overlay(m) {
    m.userData.patch = true;
    m.visible = false;
    root.add(m);
    return m;
  }
  function setup(variant, frames, shell) {
    for (const m of [mark, dot]) {
      overlay(m);
      m.renderOrder = 25;
    }
    for (const src of [...frames, ...shell.children])
      sources.set(src.userData.occurrence, src);
    for (const src of frames) {
      const id = src.userData.occurrence;
      const rear = id.startsWith("structure.rear.");
      if (
        !/\.(bridge|rail|bow|rack\.(saddle|liner)|leading|trailing|arch|clevis-?1|pivot-?1|toe-?1|link-?1|turret|strutSeat[012]|rearCrown|rearSeat|rearDamper)$/.test(
          id,
        )
      )
        continue;
      const copy = overlay(src.clone());
      copy.material = frameMat;
      fixed.push({
        copy,
        id,
        axle:
          rear || /rearCrown|rearSeat|rearDamper/.test(id) ? "rear" : "front",
      });
    }
    const all = new Map(
      root.children
        .filter((m) => !m.userData.patch)
        .map((m) => [m.userData.occurrence, m]),
    );
    for (const m of variant.children) all.set(m.userData.occurrence, m);
    for (const axle of ["front", "rear"])
      for (const side of ["LH", "RH"]) {
        const row = motion[side][axle];
        for (const [id, role] of Object.entries(row.groups)) {
          const original = all.get(id);
          if (!original) throw Error("Missing motion mesh " + id);
          if (role === "rack" && id.endsWith(".rack") && side === "RH")
            continue;
          const copy = original.clone();
          copy.userData.patch = true;
          copy.userData.travel = true;
          copy.updateMatrix();
          const base = copy.matrix.clone();
          copy.matrixAutoUpdate = false;
          if (role === "bar")
            copy.geometry = sectionBar(
              original.geometry,
              side === "LH" ? 1 : -1,
            );
          copy.visible = false;
          root.add(copy);
          members.push({
            copy,
            base,
            role,
            axle,
            side,
            rim: ["wheel", "sensor"].includes(copy.userData.part),
            shared: id.endsWith(".rack"),
          });
        }
      }
  }
  const offset = get("[data-alignment]");
  offset.onchange = () => {
    if (offset.value && get("[data-wheel]").textContent.startsWith("Show"))
      get("[data-wheel]").click();
    refresh();
  };
  function reset() {
    offset.value = "";
    active = null;
    turn.value = "0";
  }
  function show(enabled, axle, corner, wheels) {
    const front = axle === "front";
    for (const row of panel.querySelectorAll("[data-linked]"))
      row.hidden = !enabled;
    turn.closest("label").hidden = !enabled || !front;
    if (!enabled) return;
    offset.hidden = get("[data-camber]").hidden = front;
    const scenario = front ? "" : offset.value;
    which = corner;
    if (active !== axle) {
      active = axle;
      const heights = [...new Set(motion.LH[axle].samples.map((x) => x.z))];
      height.forEach((sel, i) => {
        sel.replaceChildren(
          ...heights.map(
            (h) =>
              new window.Option(
                (i ? "R " : "L ") + (h > 0 ? "+" : "") + h + " mm",
                h,
              ),
          ),
        );
        sel.value = "0";
      });
    }
    left.disabled = corner === "RH";
    right.disabled = corner === "LH";
    const t = front ? Number(turn.value) : 0;
    const pair = {};
    for (const [i, side] of ["LH", "RH"].entries()) {
      const sample = motion[side][axle].samples.find(
        (s) => s.z === Number(height[i].value) && s.tick === t,
      );
      const transforms = { fixed: new Matrix4() };
      for (const [key, r] of Object.entries(sample.transforms))
        transforms[key] = pose(r);
      const ab =
        scenario && alignment[side + "." + sample.z * 2 + "." + scenario];
      if (ab) transforms.tire = pose(ab.tire);
      pair[side] = { sample: ab ? { ...sample, ...ab } : sample, transforms };
    }
    for (const {
      copy,
      base,
      role,
      side,
      axle: layer,
      rim,
      shared,
    } of members) {
      copy.visible =
        axle === layer &&
        (corner === "pair" || side === corner || shared) &&
        (!rim || wheels);
      if (!copy.visible) continue;
      if (
        scenario &&
        rim &&
        !/tire|sidewall|sipes|ribs/.test(copy.userData.occurrence)
      ) {
        copy.visible = false;
        continue;
      }
      copy.matrix.multiplyMatrices(
        pair[side].transforms[scenario && rim ? "tire" : role],
        base,
      );
      copy.matrixWorldNeedsUpdate = true;
      if (
        rim &&
        copy.userData.part === "wheel" &&
        /tire|sidewall|sipes|ribs/.test(copy.userData.occurrence)
      )
        copy.material = ghost;
    }
    const l = pair.LH.sample,
      r = pair.RH.sample;
    get("[data-turn-value]").textContent = t
      ? Math.abs(t * 18) + "° " + (t > 0 ? "L" : "R")
      : "0°";
    const selected = corner === "pair" ? [l, r] : [corner === "LH" ? l : r];
    const gap = Math.min(...selected.map((s) => s.gap));
    for (const f of fixed)
      f.copy.visible =
        f.axle === axle &&
        (corner === "pair" || f.id.includes("." + corner + "."));
    const best = selected.find((s) => s.gap === gap);
    if (wheels) {
      const n = best.obstacle;
      const [a, b] = best.points.map((p) =>
        new Vector3(...p).applyMatrix4(convert),
      );
      if (!targets.has(n))
        targets.set(n, overlay(patch(sources.get(n), b, guide)));
      targets.get(n).visible = true;
      mark.position.lerpVectors(a, b, 0.5);
      mark.quaternion.setFromUnitVectors(
        new Vector3(0, 1, 0),
        b.clone().sub(a).normalize(),
      );
      mark.scale.y = a.distanceTo(b);
      dot.position.copy(b);
      dot.visible = mark.visible = true;
    }
    if (scenario)
      return [
        "Rear tire gap · " + gap.toFixed(2) + " mm",
        (scenario === "-60" ? "−1° camber · 10′" : "−1°45′ camber · 25′") +
          " total toe-in at rest. Tire envelope only. Estimated.",
        "FS-2",
        1,
      ];
    const info = front
      ? "Rack " + mm((-motion.stroke * t) / 32)
      : "Damper travel " + selected.map((s) => mm(-s.extension)).join(" / ");
    return [
      "L " + deg(l.yaw) + " · R " + deg(r.yaw),
      info +
        " · Tire gap " +
        mm(gap) +
        (gap < 10
          ? ". Tight estimate at the " + (front ? "side frame." : "sill.")
          : " · Estimated linkage. Positive angles turn left."),
      front ? "PS-2" : "RS-3",
      front ? 451 : 29,
    ];
  }
  get("[data-tight]").onclick = () => {
    let best;
    for (const side of ["LH", "RH"]) {
      if (which !== "pair" && side !== which) continue;
      for (const sample of motion[side][active].samples) {
        const a =
          active === "rear" && offset.value
            ? alignment[side + "." + sample.z * 2 + "." + offset.value]
            : sample;
        if (!best || best.gap > a.gap) best = { ...sample, gap: a.gap };
      }
    }
    turn.value = best.tick;
    left.value = right.value = best.z;
    if (get("[data-wheel]").textContent.startsWith("Show"))
      get("[data-wheel]").click();
    refresh();
  };
  for (const c of [turn, left, right]) c.oninput = () => refresh(true);
  return { setup, reset, show };
}
