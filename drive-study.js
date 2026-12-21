import {
  Shape,
  Path,
  ExtrudeGeometry,
  BufferGeometry,
  Float32BufferAttribute,
  Group,
  Mesh,
  CylinderGeometry,
  MeshStandardMaterial,
  Vector3,
  DynamicDrawUsage,
} from "three";
import { beltPose, pivot } from "./belt-motion.mjs";

const prefix = "ez.centre.";
const axis = new Vector3(0, 0, 1);
const hinge = new Vector3(pivot[0], pivot[1], 0).multiplyScalar(0.001);
const generator = new Vector3(-0.025069, 0.189156, 0);
const smooth = (x) => ((x = Math.min(1, Math.max(0, x))), x * x * (3 - 2 * x));

function flexibleBelt(material) {
  // Same 6PK profile, backing and five UV repeats as accessory_drive.py.
  const profile = [[-10.6, -1.1]];
  for (let i = 0; i < 6; i++) {
    const x = (i - 2.5) * 3.5;
    profile.push(
      [x - 1.3, -1.1],
      [x - 0.38, -2.9],
      [x + 0.38, -2.9],
      [x + 1.3, -1.1],
    );
  }
  profile.push(
    [10.6, -1.1],
    [10.6, 1.82],
    [10.27, 2.15],
    [-10.27, 2.15],
    [-10.6, 1.82],
  );
  const n = beltPose(0).points.length,
    w = profile.length;
  const geo = new BufferGeometry(),
    indices = [],
    uv = [];
  const pos = new Float32BufferAttribute(new Float32Array((n + 1) * w * 3), 3);
  pos.setUsage(DynamicDrawUsage);
  for (let i = 0; i <= n; i++)
    for (let j = 0; j < w; j++) {
      const a = i * w + j,
        b = i * w + ((j + 1) % w);
      uv.push((i * 5) / n, (profile[j][0] + 10.6) / 21.2);
      if (i < n) indices.push(a, a + w, b, b, a + w, b + w);
    }
  geo.setIndex(indices);
  geo.setAttribute("position", pos);
  geo.setAttribute("uv", new Float32BufferAttribute(uv, 2));
  const mesh = new Mesh(geo, material);
  mesh.frustumCulled = false;
  function place({ points, frames }) {
    for (let i = 0; i <= n; i++) {
      const p = points[i % n],
        { width: d, radial: r } = frames[i % n];
      for (let j = 0; j < w; j++) {
        const [y, h] = profile[j];
        pos.setXYZ(
          i * w + j,
          (p[0] + d[0] * y + r[0] * h) * 0.001,
          (p[2] + d[2] * y + r[2] * h) * 0.001,
          -(p[1] + d[1] * y + r[1] * h) * 0.001,
        );
      }
    }
    pos.needsUpdate = true;
    geo.computeVertexNormals();
  }
  return { mesh, place };
}

function ratchet() {
  const tool = new Group();
  const metal = new MeshStandardMaterial({
    color: 0xb3bac5,
    metalness: 0.82,
    roughness: 0.28,
  });
  const rubber = new MeshStandardMaterial({ color: 0x19314a, roughness: 0.7 });
  const band = new MeshStandardMaterial({ color: 0xf6a23c, roughness: 0.45 });
  function part(r, length, y, z, mat, axial = false, sides = 32) {
    const o = new Mesh(new CylinderGeometry(r, r, length, sides), mat);
    if (axial) o.rotation.x = Math.PI / 2;
    o.position.set(0, y, z);
    tool.add(o);
  }
  // Blind hex socket around the modeled fastener, with a shoulder for the extension.
  const outer = new Shape(),
    hex = new Path();
  outer.absarc(0, 0, 14, 0, Math.PI * 2, false);
  for (let i = 0; i <= 6; i++) {
    const a = (-i * Math.PI) / 3;
    hex[i ? "lineTo" : "moveTo"](10.5 * Math.cos(a), 10.5 * Math.sin(a));
  }
  outer.holes.push(hex);
  tool.add(
    new Mesh(
      new ExtrudeGeometry(outer, { depth: 21, bevelEnabled: false }),
      metal,
    ),
  );
  part(14, 7, 0, 24.5, metal, true);
  part(8, 35, 0, 45, metal, true);
  part(20, 18, 0, 70, metal, true);
  part(10, 4, 0, 81, rubber, true);
  part(6, 143, 83, 70, metal);
  part(11, 92, 199, 70, rubber);
  part(11.5, 7, 157, 70, band);
  part(11.5, 6, 241, 70, band);
  tool.scale.setScalar(0.001);
  return tool;
}

const removal = [
  [
    0,
    "Prepare the drive",
    "Engine cold and off. Prevent starting. Remove the collector cover and intake duct first.",
  ],
  [
    0.12,
    "Seat the tool",
    "Use the automatic tensioner pulley bolt. Keep fingers clear of the belt and pulleys.",
  ],
  [
    0.34,
    "Release tension",
    "Facing the engine, turn clockwise and hold against spring force. Do not loosen the bolt.",
  ],
  [
    0.52,
    "Lift the belt clear",
    "Hold the tensioner. Here the smooth idler comes free first. Keep hands clear of pinch points.",
  ],
  [
    0.72,
    "Clear the pulleys",
    "Keep control of the tool as the belt comes off all six pulleys.",
  ],
  [
    0.86,
    "Ease the arm back",
    "Return the unloaded tensioner slowly. Never let it snap back.",
  ],
  [
    1,
    "Belt removed",
    "Inspect the belt and pulleys. Choose Reinstall to practise the return path.",
  ],
];
const installation = [
  [
    0,
    "Check the route",
    "Engine off and secured. Start with the covers clear and check the routing against ME-00474.",
  ],
  [
    0.14,
    "Engage the tool",
    "Seat the tool on the automatic tensioner pulley bolt. Keep clear of pinch points.",
  ],
  [
    0.28,
    "Hold clockwise",
    "Facing the engine, turn clockwise and maintain control against spring force.",
  ],
  [
    0.48,
    "Route the six ribs",
    "Ribs face the grooves. The smooth backing runs on the tensioner and idler.",
  ],
  [
    0.66,
    "Seat the last span",
    "Check every groove before releasing tension. The smooth idler is last in this example.",
  ],
  [
    0.88,
    "Restore tension",
    "Let the arm return under control. Keep fingers out of the belt path.",
  ],
  [
    1,
    "Inspect before starting",
    "Check all six ribs and the indicator against range D in ME-00475. Refit the duct and cover.",
  ],
];
const views = {
  route: [
    "Full drive",
    "Six pulleys · 6PK",
    "Trace the ribbed side around the crank, A/C, alternator and steering pump.",
  ],
  release: ["Release belt"],
  reinstall: ["Reinstall belt"],
  alternator: [
    "Alternator",
    "Alternator · 130 A",
    "Look through the vents for enamelled copper. Turn spins the rotor inside the fixed stator.",
  ],
  windings: [
    "Windings",
    "Alternator · open",
    "Covers and pulley hidden. The copper stator windings stay fixed as the claw poles rotate.",
  ],
  compressor: [
    "Compressor",
    "Denso TSE14C",
    "Six grooves · 110 mm effective diameter. Port recesses are blind. Internal geometry unverified.",
  ],
  tensioner: [
    "Tensioner + idler",
    "Smooth pulleys",
    "The automatic tensioner pivots on its short arm. The other smooth pulley is fixed.",
  ],
  belt: [
    "Belt profile",
    "Six ribs · woven backing",
    "Estimated cross-section and finish. Orbit to see the working face and smooth back.",
  ],
};
export function driveStudy(panel, root, refresh) {
  const $ = (s) => panel.querySelector(s),
    row = document.createElement("div");
  row.className = "ref-row frame-actions";
  row.hidden = true;
  row.innerHTML =
    '<select aria-label="Accessory view" style="min-width:0;flex:1"></select><button data-toggle></button><button data-other></button>';
  const slider = document.createElement("div");
  slider.className = "ref-row";
  slider.hidden = true;
  slider.innerHTML =
    '<button aria-label="Previous step">‹</button><input type="range" aria-label="Belt service progress" min="0" max="1000" style="min-width:0;flex:3;accent-color:#ffa44c"><button aria-label="Next step">›</button>';
  $(".frame-info").after(row, slider);
  const unit = row.firstChild,
    toggle = row.children[1],
    other = row.lastChild;
  for (const [v, [label]] of Object.entries(views))
    unit.add(new window.Option(label, v));
  const [prev, range, next] = slider.children;
  const tool = ratchet();
  root.add(tool);
  tool.visible = false;
  let backing = false,
    belt,
    moving = [],
    t = 0,
    spin = 0,
    request = 0,
    last = 0,
    step = 0;
  const demo = () => ["release", "reinstall"].includes(unit.value);
  const alt = () => ["alternator", "windings"].includes(unit.value);
  const steps = () => (unit.value === "release" ? removal : installation);
  function pause() {
    cancelAnimationFrame(request);
    request = 0;
    toggle.textContent = alt()
      ? "Turn"
      : demo()
        ? t === 1
          ? "Replay"
          : "Play"
        : "Release";
  }
  function choose(v) {
    unit.value = Object.hasOwn(views, v) ? v : "route";
    t = spin = 0;
    backing = false;
    pause();
    if (unit.value === "belt") {
      toggle.textContent = "Backing";
      other.textContent = "Full drive";
      return;
    }
    other.textContent = alt()
      ? unit.value === "alternator"
        ? "Open"
        : "Close"
      : unit.value === "reinstall"
        ? "Release"
        : "Reinstall";
  }
  unit.onchange = () => {
    choose(unit.value);
    refresh(true);
  };
  other.onclick = () => {
    choose(
      unit.value === "belt"
        ? "route"
        : alt()
          ? unit.value === "windings"
            ? "alternator"
            : "windings"
          : unit.value === "reinstall"
            ? "release"
            : "reinstall",
    );
    refresh(true);
  };
  function label(selected) {
    const [, title, caption] = views[unit.value];
    const [_, headline, note] = demo() ? steps()[step] : [0, title, caption];
    const name = selected?.userData.part;
    const strong = $(".frame-info strong"),
      detail = $(".frame-info span");
    const titleText = (demo() ? step + 1 + "/7 · " : "") + (name || headline);
    const body = note + (demo() ? " · Illustrative motion" : "");
    if (strong.textContent !== titleText) strong.textContent = titleText;
    if (detail.textContent !== body) detail.textContent = body;
  }
  function pose() {
    const a = unit.value === "release" ? t : 1 - t;
    const path = demo() ? beltPose(a) : null;
    if (path) {
      range.value = Math.round(t * 1000);
      step = steps().findLastIndex(([x]) => x <= t + 0.00001);
      prev.disabled = t === 0;
      next.disabled = t === 1;
      belt.place(path);
      tool.visible = a > 0.001 && a < 0.93;
      tool.position.set(
        path.tension[0] * 0.001,
        path.tension[1] * 0.001,
        0.2841 + 0.08 * (1 - smooth(a / 0.12) + smooth((a - 0.86) / 0.07)),
      );
      tool.rotation.z = -0.44 - path.angle;
    }
    for (const { o, base, orientation } of moving) {
      const angle = path ? -path.angle : -spin,
        center = path ? hinge : generator;
      o.position.copy(base).sub(center).applyAxisAngle(axis, angle).add(center);
      o.quaternion.copy(orientation);
      o.rotateOnWorldAxis(axis, angle);
    }
  }
  function change(value) {
    t = Math.min(1, Math.max(0, value));
    pause();
    pose();
    label();
    refresh(false);
  }
  range.oninput = () => change(+range.value / 1000);
  prev.onclick = () =>
    change(steps().findLast(([x]) => x < t - 0.00001)?.[0] ?? 0);
  next.onclick = () => change(steps().find(([x]) => x > t + 0.00001)?.[0] ?? 1);
  function tick(now) {
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (alt()) spin += dt * 1.3;
    else t = Math.min(1, t + dt / 18);
    pose();
    label();
    refresh(false);
    if (demo() && t === 1) pause();
    else request = requestAnimationFrame(tick);
  }
  toggle.onclick = () => {
    if (unit.value === "belt") {
      backing = !backing;
      toggle.textContent = backing ? "Ribs" : "Backing";
      refresh(true);
      return;
    }
    if (!demo() && !alt()) {
      choose("release");
      refresh(true);
      return;
    }
    if (request) {
      pause();
      return;
    }
    if (t === 1) t = 0;
    last = performance.now();
    toggle.textContent = "Pause";
    request = requestAnimationFrame(tick);
  };
  return {
    pause,
    choose,
    direction: () =>
      unit.value === "belt"
        ? backing
          ? "weave"
          : "ribs"
        : alt()
          ? "generator"
          : unit.value === "compressor"
            ? "compressor"
            : demo()
              ? "beltService"
              : "front",
    controls(active) {
      row.hidden = !active;
      slider.hidden = !active || !demo();
      tool.visible = false;
      if (belt) belt.mesh.visible = false;
      for (const { o, orientation, base } of moving) {
        o.quaternion.copy(orientation);
        o.position.copy(base);
      }
      moving = [];
      if (!active) pause();
    },
    place(p, material) {
      const { o, key, base, orientation } = p;
      const id = (o.userData.occurrence || "").slice(prefix.length);
      const isBelt = id === "serpentine.belt";
      const tension = /^tension(er)?\./.test(id);
      const pulley = id.startsWith("alternator.");
      const isAlt =
        /^upper\.ear\./.test(id) ||
        pulley ||
        o.userData.accessory === "alternator";
      const isAC =
        id.startsWith("ac.") || o.userData.accessory === "compressor";
      o.visible = false;
      if (
        !["drive", "accessories", "hardware"].includes(key) ||
        id.startsWith("front.mount")
      )
        return;
      o.position.copy(base);
      o.quaternion.copy(orientation);
      o.material = material;
      if (demo() && isBelt) {
        if (!belt) {
          belt = flexibleBelt(p.material);
          root.add(belt.mesh);
        }
        belt.mesh.visible = true;
        return;
      }
      o.visible = alt()
        ? isAlt &&
          (unit.value === "alternator" ||
            (!pulley &&
              !id.startsWith("upper.ear.") &&
              !/^generator\.(cover|tie)\./.test(id)))
        : unit.value === "compressor"
          ? isAC
          : unit.value === "tensioner"
            ? tension || /^(idler|lever\.pivot|pivot\.fixing)\./.test(id)
            : unit.value === "belt"
              ? isBelt
              : true;
      if (
        o.visible &&
        ((demo() && tension) || (alt() && (pulley || o.userData.rotorSpin)))
      )
        moving.push(p);
    },
    finish(selected, manual) {
      pose();
      label(selected);
      $(".ref-title span").textContent = "Phase 06 · Preview";
      $("[data-ref]").href = manual + "#page=156";
      const photo = $(".frame-info a:not([data-ref])");
      if (alt()) photo.href = "https://as-pl.com/en/p/A5141";
      if (unit.value === "compressor")
        photo.href =
          "https://www.usacparts.com/product/new-denso-oem-a-c-compressor-tse14c-outback-legacy-73111aj000-73111aj00a-73111aj040-73111aj04a/";
      $("[data-travel-file]").href = "./accessory-fit.json";
      $("[data-travel-file]").textContent = "Checks";
    },
  };
}
