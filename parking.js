import { pose } from "./travel.js";
import { span } from "./abs.js";
import {
  Group,
  Vector3,
  MeshStandardMaterial,
  Mesh,
  SphereGeometry,
  CylinderGeometry,
  MeshBasicMaterial,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import motion from "./linked-report.json";
import report from "./epb-report.json";
const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf";
const catalog =
  "https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/parking_brake_system.html";
const xyz = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
export function parkingStudy({ scene, side, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>14</span>Parking brake";
  side.append(nav);
  const panel = document.createElement("div");
  panel.className = "frame-panel brake-panel epb-panel";
  panel.innerHTML = `<div class="ref-title"><strong>Electronic parking brake</strong><span>Phase 04 · Preview</span></div>
 <div class="ref-row"><button data-view="drive">Actuator</button><button data-view="mount">Brackets</button><button data-view="route">Cables</button><button data-view="drum">Drum</button></div>
 <div class="ref-row frame-actions"><button data-trace>Trace</button><button data-parts>Hardware</button><button data-flip>Reverse</button></div>
 <div class="ref-row frame-actions" data-motion hidden><select aria-label="Rear side"><option value="LH">Rear left</option><option value="RH">Rear right</option></select><select aria-label="Rear travel"></select><button data-min>Closest</button></div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-sheet target="_blank" rel="noopener"></a><a href="${catalog}" target="_blank" rel="noopener">Parts ↗</a></div><span></span></div>
 <div class="ref-row" style="font-size:13px"><a href="#abs">ABS</a><a href="#linked">Travel</a><a href="./assets/epb.glb" download>GLB ↓</a><a href="./epb-sweep.csv" download>Sweep ↓</a></div>`;
  const get = (s) => panel.querySelector(s),
    which = get("select"),
    travel = get("[aria-label='Rear travel']");
  const refs = document.createElement("details");
  refs.innerHTML =
    "<summary>Electronic parking brake</summary><p>Remote drive and integrated cables. Mounts, cable paths and lever dimensions are estimated. No motor force or parking hold simulation.</p>";
  for (const [title, url] of [
    ["PB-2 · Drum hardware", manual + "#page=375"],
    ["PB-3 · Actuator and brackets", manual + "#page=376"],
    ["PB-5 · Cable retention", manual + "#page=378"],
    ["PB-7 · Lever", manual + "#page=380"],
    ["Parking brake catalog", catalog],
    ["Actuator photo", "https://www.ebay.com/itm/116557554898"],
    ["Bracket photo", "https://www.ebay.com/itm/387766077559"],
    [
      "Cable clamp photo",
      "https://www.subarupartsdeal.com/parts/subaru-clamp-hand-brake-cable~26042aa030.html",
    ],
  ])
    refs.append(
      Object.assign(document.createElement("a"), {
        textContent: title,
        href: url,
        target: "_blank",
        rel: "noopener",
      }),
    );
  document.querySelector("#detail details").before(refs);
  const root = new Group(),
    items = [],
    gear = [];
  root.scale.setScalar(10);
  root.visible = false;
  scene.add(root);
  const gauge = new Group();
  const ink = new MeshBasicMaterial({
    color: 0xffdf46,
    depthTest: false,
    depthWrite: false,
    transparent: true,
  });
  const markA = new Mesh(new SphereGeometry(0.00135, 16, 12), ink),
    markB = markA.clone();
  const rule = new Mesh(new CylinderGeometry(0.00046, 0.00046, 1, 12), ink);
  for (const m of [markA, markB, rule]) {
    m.renderOrder = 15;
    gauge.add(m);
  }
  root.add(gauge);
  const paint = (color) =>
    new MeshStandardMaterial({
      color,
      roughness: 0.42,
      metalness: 0.28,
      emissive: color,
      emissiveIntensity: 0.09,
    });
  const left = paint(0x009cba),
    right = paint(0xea5c1a),
    gold = paint(0xec9418);
  const ghost = new MeshStandardMaterial({
    color: 0x71859b,
    transparent: true,
    opacity: 0.18,
    depthWrite: false,
  });
  let ready, view, tip, height, reverse, trace, hardware;
  async function build() {
    for (const { z } of report.LH.samples)
      travel.append(new Option((z > 0 ? "+" : "") + z + " mm", z));
    const loader = new GLTFLoader();
    const [epb, stock, variant, frames] = await Promise.all(
      ["epb", "suspension", "motion", "frames"].map((n) =>
        loader.loadAsync("./assets/" + n + ".glb"),
      ),
    );
    const replaced = new Set();
    for (const o of [...epb.scene.children]) {
      const { replaces, typeID, channel } = o.userData;
      if (replaces) replaced.add(replaces);
      const color =
        typeID === "mount" || typeID === "linkage"
          ? gold
          : channel === "LH"
            ? left
            : channel === "RH"
              ? right
              : o.material;
      items.push({ o, base: o.material, color });
      root.add(o);
    }
    const all = new Map(
      [
        ...stock.scene.children,
        ...variant.scene.children,
        ...frames.scene.children,
      ].map((o) => [o.userData.occurrence, o]),
    );
    for (const [key, o] of all) {
      if (replaced.has(key)) continue;
      const fixed =
        key === "structure.ub.heelPan" ||
        /^structure\.rear\.(LH|RH)\.support/.test(key);
      if (!fixed && !/^running\.rear\.(LH|RH)\./.test(key)) continue;
      const channel = key.split(".")[2],
        role = fixed ? "fixed" : motion[channel].rear.groups[key];
      const shoe = o.userData.part === "parking";
      if (
        !fixed &&
        !shoe &&
        !["hub", "arm0", "arm1", "arm2", "arm3"].includes(role)
      )
        continue;
      o.updateMatrix();
      o.matrixAutoUpdate = false;
      gear.push({
        o,
        base: o.matrix.clone(),
        part: o.material,
        role,
        channel,
        shoe,
        fixed,
      });
      root.add(o);
    }
  }
  function load() {
    return (ready ??= build().catch((err) => {
      ready = null;
      throw err;
    }));
  }
  function fit() {
    const sign = which.value === "LH" ? 1 : -1,
      flip = reverse ? -1 : 1;
    const sample = report[which.value].samples.find(
      (s) => s.z === Number(travel.value),
    );
    const [center, w, h, angle] =
      view === "gap"
        ? [
            sample.points[0],
            0.155,
            0.135,
            sample.obstacle.endsWith("knuckle")
              ? [-sign * flip, 0.28, 0.13]
              : [sign * 0.38 * flip, flip, 0.84 * flip],
          ]
        : view === "route"
          ? [[0, 2405, 381], 1.97, 1.14, [0, flip, 0.19]]
          : view === "drum"
            ? [
                [776 * sign, 2740, 351 + Number(travel.value)],
                0.345,
                0.32,
                [-sign * flip, 0.13, 0.16],
              ]
            : view === "mount"
              ? [[-242, 2060, 404], 0.437, 0.345, [0.42, flip, 0.78]]
              : [[-242, 2054, 379], 0.412, 0.297, [0.32, -flip, 0.74]];
    height = h * 10;
    frame(
      xyz(center).multiplyScalar(10),
      w * 10,
      new Vector3(...angle).normalize().multiplyScalar(48),
    );
    draw();
  }
  function update(reframe = false) {
    const id = which.value,
      drum = view === "drum",
      route = view === "route",
      mount = view === "mount",
      gap = view === "gap";
    const index = report[id].samples.findIndex((s) => s.z === +travel.value),
      row = report[id].samples[index];
    gauge.visible = gap;
    if (gap) {
      const [a, b] = row.points.map(xyz);
      markA.position.copy(a);
      markB.position.copy(b);
      rule.position.lerpVectors(a, b, 0.5);
      rule.scale.y = a.distanceTo(b);
      rule.quaternion.setFromUnitVectors(
        new Vector3(0, 1, 0),
        b.sub(a).normalize(),
      );
    }
    const mat = {};
    for (const k of ["LH", "RH"]) {
      const s = motion[k].rear.samples.find(
        (s) => s.z === (k === id ? row.z : 0),
      );
      mat[k] = Object.fromEntries(
        Object.entries(s.transforms).map(([role, a]) => [role, pose(a)]),
      );
    }
    for (const { o, base, color } of items) {
      const {
        channel: k,
        groupID: g,
        typeID,
        role,
        replaces,
        part,
      } = o.userData;
      o.visible = gap
        ? k === id && (role === "flex" || typeID === "anchor")
        : route ||
          (drum
            ? k === id && (g === "drum" || role === "flex")
            : g === "drive");
      if (!o.visible) continue;
      o.material =
        (mount && typeID === "actuator") ||
        ((drum || route) &&
          replaces &&
          (!hardware || replaces.endsWith("Plate")))
          ? ghost
          : trace && !replaces
            ? color
            : base;
      if (role === "flex") {
        const line =
          report[k].samples[
            k === id ? index : report[k].samples.findIndex((s) => s.z === 0)
          ].line;
        span(
          o,
          new Float32Array(line.flat()),
          [0, line.length, report.radius],
          0,
        );
      } else if (role === "hub") {
        o.matrixAutoUpdate = false;
        o.matrix.copy(mat[k].hub);
        o.matrixWorldNeedsUpdate = true;
      }
    }
    for (const { o, base, part, role, channel, shoe, fixed } of gear) {
      o.visible = gap
        ? o.userData.occurrence === row.obstacle ||
          (hardware &&
            channel === id &&
            /\.(control1|toeBoss|knuckle)\b/.test(o.userData.occurrence))
        : hardware &&
          (route || (drum && channel === id && shoe) || (mount && fixed));
      if (!o.visible) continue;
      o.material =
        shoe || (gap && o.userData.occurrence === row.obstacle) ? part : ghost;
      if (!fixed) {
        o.matrix.multiplyMatrices(mat[channel][role], base);
        o.matrixWorldNeedsUpdate = true;
      }
    }
    get("[data-motion]").hidden = !(drum || route || gap);
    get("[data-parts]").hidden = view === "drive";
    get("[data-parts]").textContent = hardware ? "Isolate" : "Hardware";
    get("[data-trace]").textContent = trace ? "Real finish" : "Trace";
    get("[data-flip]").textContent = reverse ? "Return" : "Reverse";
    const page = drum ? 375 : route ? 378 : 376;
    get("[data-sheet]").href = manual + "#page=" + page;
    get("[data-sheet]").textContent = "PB-" + (page - 373) + " ↗";
    get(".frame-info strong").textContent =
      tip ||
      (gap
        ? "Free span clearance"
        : drum
          ? "Secondary shoe lever"
          : route
            ? "Two integrated cables"
            : mount
              ? "Isolated mounts"
              : "Remote drive");
    get(".frame-info span").textContent = gap
      ? (row.obstacle.endsWith("knuckle") ? "Knuckle" : "Link stud") +
        " · " +
        row.nearest.toFixed(2) +
        " mm at " +
        (row.z > 0 ? "+" : "") +
        row.z +
        " mm travel. Yellow marks the estimated gap."
      : drum || route
        ? (id === "LH" ? "Left" : "Right") +
          " free span · " +
          row.wheel.toFixed(1) +
          " mm to tire or rim · " +
          row.nearest.toFixed(1) +
          " mm to " +
          (row.obstacle.endsWith("knuckle") ? "knuckle" : "link stud") +
          ". Estimated."
        : mount
          ? "Upper saddle, rubber bushes and lower stay. Floor seats and tank bracket placement are estimates."
          : "The actuator pulls both rear shoe levers. Select a part or reverse the view to inspect it. Estimated housing.";
    if (reframe) fit();
    else draw();
  }
  function choose(mode) {
    view = mode;
    tip = null;
    reverse = false;
    trace = mode !== "drive";
    hardware = mode !== "route";
    for (const b of panel.querySelectorAll("[data-view]")) {
      const active = b.dataset.view === mode;
      b.classList.toggle("on", active);
      b.setAttribute("aria-pressed", String(active));
    }
    update(true);
  }
  for (const b of panel.querySelectorAll("[data-view]"))
    b.onclick = () => choose(b.dataset.view);

  which.onchange = () => {
    tip = null;
    update(true);
  };
  travel.onchange = () => {
    tip = null;
    update(view === "gap");
  };
  get("[data-parts]").onclick = () => {
    hardware = !hardware;
    update();
  };
  get("[data-flip]").onclick = () => {
    reverse = !reverse;
    fit();
    update();
  };
  get("[data-trace]").onclick = () => {
    trace = !trace;
    update();
  };
  get("[data-min]").onclick = () => {
    tip = null;
    travel.value = report[which.value].samples.reduce((a, b) =>
      a.nearest < b.nearest ? a : b,
    ).z;
    choose("gap");
  };
  return {
    nav,
    panel,
    load,
    fit,
    get verticalSpan() {
      return height;
    },
    start() {
      root.visible = true;
      side.scrollTop = side.scrollHeight;
      travel.value = 0;
      which.value = "LH";
      choose("drive");
    },
    pick(ray) {
      const obj = ray.intersectObjects(
        items.map((i) => i.o).filter((o) => o.visible && o.material !== ghost),
        false,
      )[0]?.object;
      tip = obj?.userData.part;
      update();
    },
    close() {
      root.visible = false;
    },
  };
}
