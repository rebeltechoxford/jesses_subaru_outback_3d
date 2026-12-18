import mounts from "./epb-mounts.json";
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
const fuel =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf";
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
 <div class="ref-row"><button data-view="drive">Actuator</button><button data-view="mount">Brackets</button><button data-view="tank">Tank</button><button data-view="route">Cables</button><button data-view="drum">Drum</button></div>
 <div class="ref-row frame-actions"><button data-trace>Trace</button><button data-parts>Hardware</button><button data-flip>Reverse</button></div>
 <div class="ref-row frame-actions" data-tank hidden><select aria-label="Tank clearance"><option value="">Tank and protectors</option><option value="pipes">Rear exhaust layout</option><optgroup label="Installed finishes"><option value="part.chamber">Ribbed chamber</option><option value="part.tube">Y-pipe and flanges</option><option value="part.silencer">Right muffler</option><option value="part.front">Front tunnel shield</option><option value="part.center">Tank heat shield</option><option value="part.LH">Left muffler shield</option><option value="part.RH">Right muffler shield</option></optgroup><optgroup label="Optional samples"><option value="surface.wrap">Woven exhaust wrap</option><option value="surface.foil">Embossed heat shield</option><option value="surface.shield">Tunnel shield sample</option></optgroup><optgroup label="Exhaust gaps"><option value="exhaust.vessel">Exhaust to tank</option><option value="exhaust.shield">Exhaust to heat shield</option><option value="exhaust.structure">Exhaust to structure</option><option value="LH.exhaust">Left cable to exhaust</option><option value="drive.exhaust">Actuator to exhaust</option></optgroup><option value="drive.vessel">Actuator to tank</option><option value="LH.shield">Left cable to heat shield</option><option value="LH.vessel">Left cable to tank</option><option value="RH.vessel">Right cable to tank</option><option value="drive.shield">Actuator to heat shield</option></select><button data-layer>Lift guards</button></div>
 <div class="ref-row frame-actions" data-motion hidden><select aria-label="Rear side"><option value="LH">Rear left</option><option value="RH">Rear right</option></select><select aria-label="Rear travel"></select><button data-min>Closest</button></div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-sheet target="_blank" rel="noopener"></a><a data-photo href="${catalog}" target="_blank" rel="noopener">Parts ↗</a></div><span></span></div>
 <div class="ref-row" style="font-size:13px"><a href="#abs">ABS</a><a href="#linked">Travel</a><a href="./assets/epb.glb" download>GLB ↓</a><a href="./epb-mounts.csv" download>Mounts ↓</a><a href="./epb-fixed.csv" download>Gaps ↓</a><a href="./epb-sweep.csv" download>Sweep ↓</a></div>`;
  const get = (s) => panel.querySelector(s),
    which = get("[aria-label='Rear side']"),
    travel = get("[aria-label='Rear travel']");
  const clearance = get('[aria-label="Tank clearance"]');
  const contacts = report.installation.fixed;
  const positions = document.createElement("optgroup");
  positions.label = "Mounting points";
  for (const [i, m] of mounts.entries())
    positions.append(
      Object.assign(document.createElement("option"), {
        value: "mount." + i,
        textContent: i + 1 + " · " + m.name,
      }),
    );
  clearance.append(positions);
  const bodyManual =
    "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/10.%20Body%20Section%20%28Book%202%29.pdf#page=280";
  const exhaustPhoto =
    "https://bringatrailer.com/listing/2013-subaru-outback-3/";
  const installed = {
    chamber: [
      [0, 1584, 334],
      0.64,
      0.32,
      "Ribbed chamber",
      "Pressed metal with heat tint. Rib relief is simulated on the existing chamber.",
      "https://bringatrailer.com/listing/2011-subaru-outback-4/",
    ],
    tube: [
      [0, 3010, 277],
      1.24,
      1.16,
      "Rear exhaust pipe",
      "Exposed metal with a darker finish at the welds and flanges. Surface age is estimated.",
      exhaustPhoto,
    ],
    silencer: [
      [-485, 3340, 358],
      0.56,
      0.38,
      "Right muffler",
      "Rolled metal shell, crimped edges and a brighter outlet collar. Both sides use this finish.",
      "https://www.ebay.com/itm/276816619612",
    ],
    front: [
      [0, 1045, 410],
      1.21,
      0.85,
      "Front tunnel shield",
      "Formed sheet above the exhaust. The photo shows a smooth pressing. Alloy is estimated.",
      exhaustPhoto,
    ],
    center: [
      [0, 2260, 331],
      0.58,
      0.44,
      "Tank heat shield",
      "Non-turbo cover between the tank protectors. Smooth sheet finish inferred from adjacent covers.",
      exhaustPhoto,
    ],
    LH: [
      [496, 3340, 492],
      0.51,
      0.43,
      "Left muffler shield",
      "Separate formed sheet above the muffler. Surface texture is inferred from the front cover.",
      null,
    ],
    RH: [
      [-496, 3340, 492],
      0.51,
      0.43,
      "Right muffler shield",
      "Separate formed sheet above the muffler. Surface texture is inferred from the front cover.",
      null,
    ],
  };
  const chosen = () =>
    view === "tank" && clearance.value.startsWith("part.")
      ? clearance.value.split(".")[1]
      : null;
  const finish = () =>
    view === "tank" && clearance.value.startsWith("surface.")
      ? clearance.value.split(".")[1]
      : null;
  const surfaces = new Map();
  let pending = false,
    failed = false;
  async function fetchSurfaces() {
    if (pending || surfaces.size) return;
    pending = true;
    try {
      const samples = await new GLTFLoader().loadAsync("./assets/thermal.glb");
      for (const o of [...samples.scene.children]) {
        const id = o.userData.thermalSample;
        for (const t of new Set([
          o.material.map,
          o.material.normalMap,
          o.material.roughnessMap,
          o.material.metalnessMap,
        ]))
          t.anisotropy = 8;
        o.position.copy(xyz(id === "shield" ? [0, 2260, 330] : [0, 1584, 334]));
        o.visible = false;
        root.add(o);
        surfaces.set(id, o);
      }
    } catch {
      failed = true;
    }
    pending = false;
    if (finish()) update(true);
  }
  function measured() {
    if (finish() || chosen()) return null;
    if (!clearance.value || clearance.value === "pipes" || view !== "tank")
      return null;
    const [k, name] = clearance.value.split(".");
    return k === "mount" ? mounts[Number(name)] : contacts[k][name];
  }
  const refs = document.createElement("details");
  refs.innerHTML =
    "<summary>Electronic parking brake</summary><p>Remote drive and integrated cables. Mounts, cable paths and lever dimensions are estimated. No motor force or parking hold simulation.</p>";
  for (const [title, url] of [
    [
      "SPC-9 · 70 L capacity",
      "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/1.%20General%20Information%20Section.pdf#page=16",
    ],
    ["H6 exhaust diagram", fuel + "#page=238"],
    ["Rear pipe reference", "https://www.ebay.com/itm/174440162612"],
    ["FU(H6DO)-11 · Tank and bands", fuel + "#page=10"],
    ["FU(H6DO)-58 · Shield placement", fuel + "#page=57"],
    ["FU(H6DO)-59 · Mounting points", fuel + "#page=58"],
    [
      "Tank reference photo",
      "https://www.gastankdepot.com/isu3a-gas-tank-subaru-legacy-outback.html",
    ],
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
  const seat = new MeshStandardMaterial({
    color: 0x476486,
    transparent: true,
    opacity: 0.54,
    depthWrite: false,
  });
  const ghost = new MeshStandardMaterial({
    color: 0x71859b,
    transparent: true,
    opacity: 0.18,
    depthWrite: false,
  });
  let lifted = false,
    ready,
    view,
    tip,
    height,
    reverse,
    trace,
    hardware;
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
      const color = ["exhaust", "tank"].includes(o.userData.groupID)
        ? o.material
        : typeID === "mount" || typeID === "linkage"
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
        ["heat", "heatL", "heatR"].includes(o.userData.part) ||
        mounts.some((m) => m.target === key) ||
        key === contacts.exhaust.structure.target ||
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
    const test = measured();
    const detail = installed[chosen()];
    const [center, w, h, angle] = detail
      ? [
          detail[0],
          detail[1],
          detail[2],
          chosen() === "tube" ? [0.44, -flip, 0.03] : [0.49, -flip, 0.085],
        ]
      : finish()
        ? [
            finish() === "shield" ? [0, 2260, 340] : [0, 1584, 334],
            hardware ? 0.76 : 0.245,
            hardware ? 0.38 : 0.169,
            [0.8 * flip, -0.5 * flip, 0.22],
          ]
        : test?.point
          ? [test.center, 0.195, 0.157, [-0.48, -flip, 0.6]]
          : view === "tank" && clearance.value === "pipes"
            ? [[0, 2060, 345], 3.49, 1.63, [0.95, -flip, 0.03]]
            : view === "tank" && test && clearance.value.includes("exhaust")
              ? clearance.value === "exhaust.structure"
                ? [test.points[0], 0.18, 0.145, [flip, 0, 0.03]]
                : [test.points[0], 0.42, 0.31, [flip, 0.17, 0.21]]
              : view === "tank"
                ? test
                  ? [
                      test.points[0],
                      0.225,
                      0.185,
                      clearance.value.endsWith("vessel")
                        ? clearance.value.startsWith("drive")
                          ? [0.59 * flip, 0.13, 1 * flip]
                          : [0.1, flip, 0.39]
                        : [0.06 * flip, 0.64 * flip, flip],
                    ]
                  : [[0, 2250, 375], 1.37, 0.92, [0.12, -flip, 0.33]]
                : view === "gap"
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
                        : [
                            [-242, 2054, 379],
                            0.412,
                            0.297,
                            [0.32, -flip, 0.74],
                          ];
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
    const tank = view === "tank",
      test = measured();
    gauge.visible = gap || !!test;
    if (gauge.visible) {
      markB.visible = rule.visible = !test?.point;
      markA.scale.setScalar(test?.point ? 2.3 : 1);
      const [a, b] = (
        test?.point ? [test.point, test.center] : (test || row).points
      ).map(xyz);
      markA.position.copy(a);
      markB.position.copy(b);
      rule.position.lerpVectors(a, b, 0.5);
      rule.scale.y = a.distanceTo(b);
      rule.quaternion.setFromUnitVectors(
        new Vector3(0, 1, 0),
        b.sub(a).normalize(),
      );
    }
    const sampleId = finish(),
      focus = chosen();
    if (sampleId && !failed) fetchSurfaces();
    for (const [key, o] of surfaces) o.visible = key === sampleId;
    const pipes = tank && clearance.value === "pipes";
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
      o.visible = tank
        ? (g === "exhaust" && (pipes || !!test)) ||
          (test?.point && g === "drum") ||
          g === "tank" ||
          g === "drive" ||
          (g === "route" && role === "fixed")
        : gap
          ? k === id && (role === "flex" || typeID === "anchor")
          : route ||
            (drum
              ? k === id && (g === "drum" || role === "flex")
              : g === "drive");
      if (
        (pipes && lifted && typeID === "shield") ||
        (tank && !pipes && lifted && typeID === "guard") ||
        (g === "exhaust" && route && !hardware)
      )
        o.visible = false;
      const neighbor =
        test &&
        ((test.source.endsWith("bracket.hex.0") &&
          ["Bracket washer 0", "Lower bracket", "Lower cover"].includes(
            part,
          )) ||
          (test.target.endsWith("front.attachment") &&
            part === "Tunnel heat shield") ||
          (test.source.endsWith("chafe.sleeve") &&
            k === test.source.split(".")[1] &&
            part === "Bowden casing"));
      if (focus) {
        const close =
          focus === "center"
            ? typeID === "shield"
            : focus === "chamber"
              ? ["Chamber", "Weld", "Rolled edge"].includes(
                  o.userData.finish,
                ) && !part.includes("roll")
              : focus === "tube"
                ? g === "exhaust" &&
                  (part === "Centre pipe" ||
                    part === "Collector" ||
                    /branch|flange|joint fastener|hex |tab /.test(part))
                : focus === "silencer"
                  ? g === "exhaust" &&
                    part.startsWith("Right") &&
                    !part.includes("lug") &&
                    !part.includes("stud") &&
                    !part.includes("head")
                  : false;
        o.visible =
          close ||
          (hardware &&
            (g === "exhaust" || (focus === "center" && g === "tank")));
      }
      if (sampleId)
        o.visible =
          hardware &&
          (sampleId === "shield"
            ? g === "tank" && part !== "Tunnel heat shield"
            : g === "exhaust" && part !== "Chamber");
      if (test && !hardware)
        o.visible =
          neighbor ||
          [test.source, test.target].includes(o.userData.occurrence);
      if (!o.visible) continue;
      o.material =
        test?.point && test.source === o.userData.occurrence
          ? gold
          : (pipes && g === "tank" && typeID !== "shield" && trace) ||
              (test &&
                !neighbor &&
                ![test.source, test.target].includes(o.userData.occurrence)) ||
              (route && g === "tank") ||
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
      const cover = ["heat", "heatL", "heatR"].includes(o.userData.part);
      if (cover && (pipes || focus || !test)) {
        o.visible = pipes
          ? !lifted
          : !!focus &&
            ({ front: "heat", LH: "heatL", RH: "heatR" }[focus] ===
              o.userData.part ||
              hardware);
        o.material = part;
        continue;
      }
      o.visible = test
        ? o.userData.occurrence === test.target
        : gap
          ? o.userData.occurrence === row.obstacle ||
            (hardware &&
              channel === id &&
              /\.(control1|toeBoss|knuckle)\b/.test(o.userData.occurrence))
          : hardware &&
            (route || (drum && channel === id && shoe) || (mount && fixed));
      if (!o.visible) continue;
      o.material = test?.point
        ? seat
        : (test && !test.point) ||
            shoe ||
            (gap && o.userData.occurrence === row.obstacle)
          ? part
          : ghost;
      if (!fixed) {
        o.matrix.multiplyMatrices(mat[channel][role], base);
        o.matrixWorldNeedsUpdate = true;
      }
    }
    get("[data-tank]").hidden = !tank;
    get("[data-layer]").hidden = !!test || !!focus || !!sampleId;
    get("[data-layer]").textContent = pipes
      ? lifted
        ? "Fit shields"
        : "Lift shields"
      : lifted
        ? "Fit guards"
        : "Lift guards";
    get("[data-motion]").hidden = !(drum || route || gap);
    get("[data-parts]").hidden =
      view === "drive" || (tank && !test && !sampleId && !focus);
    get("[data-parts]").textContent = focus
      ? hardware
        ? "Isolate"
        : "Show context"
      : sampleId
        ? hardware
          ? "Close-up"
          : "Installed view"
        : hardware
          ? "Isolate"
          : "Hardware";
    get("[data-trace]").textContent = trace ? "Real finish" : "Trace";
    get("[data-flip]").textContent = reverse ? "Return" : "Reverse";
    const page = drum ? 375 : route ? 378 : 376;
    get("[data-sheet]").href = tank
      ? fuel + "#page=57"
      : manual + "#page=" + page;
    get("[data-sheet]").textContent = tank
      ? "FU-58 ↗"
      : "PB-" + (page - 373) + " ↗";
    if (test?.point) {
      const pg = {
        "PB-00127": 375,
        "PB-00173": 378,
        "PB-00212": 376,
        "PB-00171": 378,
        "FU-05004": 58,
      }[test.diagram];
      get("[data-sheet]").href = (pg === 58 ? fuel : manual) + "#page=" + pg;
      get("[data-sheet]").textContent = test.diagram + " ↗";
    } else if (pipes || (tank && clearance.value.includes("exhaust"))) {
      get("[data-sheet]").href = fuel + "#page=238";
      get("[data-sheet]").textContent = "EX-3 ↗";
    }
    get(".frame-info strong").textContent =
      tip ||
      (test?.point ? test.name : pipes ? "H6 rear exhaust" : null) ||
      (tank
        ? test
          ? "Fixed clearance"
          : "Tank and heat shield"
        : gap
          ? "Free span clearance"
          : drum
            ? "Secondary shoe lever"
            : route
              ? "Two integrated cables"
              : mount
                ? "Isolated mounts"
                : "Remote drive");
    get(".frame-info span").textContent = test?.point
      ? "Est. XYZ · " +
        test.center.map((a) => Math.round(a)).join(" / ") +
        " mm. Yellow shows modeled contact."
      : pipes
        ? "Select an installed finish to inspect the chamber, pipes, mufflers or shields. Colors are estimated."
        : tank
          ? test
            ? clearance.selectedOptions[0].text +
              " · " +
              test.mm.toFixed(2) +
              " mm. Yellow marks the estimated gap."
            : "70 L specification · Estimated shell. Choose an exhaust gap or inspect any of the 15 mounts."
          : gap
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
                " mm gap · " +
                row.bend.combined[0].toFixed(1) +
                " mm min bend radius. Estimated."
              : mount
                ? "Upper saddle, rubber bushes and lower stay. Floor seats and tank bracket placement are estimates."
                : "The actuator pulls both rear shoe levers. Select a part or reverse the view to inspect it. Estimated housing.";
    const glb = get("a[download]");
    glb.href = sampleId ? "./assets/thermal.glb" : "./assets/epb.glb";
    get("[data-trace]").hidden = !!sampleId || !!focus;
    const secondary = get("[data-photo]");
    secondary.hidden = !!sampleId;
    if (focus || pipes) {
      const record = installed[focus];
      const isCover = ["front", "center", "LH", "RH"].includes(focus);
      get("[data-sheet]").href = isCover ? bodyManual : fuel + "#page=238";
      get("[data-sheet]").textContent = isCover ? "EI-25 ↗" : "EX-3 ↗";

      secondary.href = focus
        ? record[5] ||
          "https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/body_key_kit_bumper/under_cover_exhaust_cover.html"
        : exhaustPhoto;
      secondary.textContent = focus && !record[5] ? "Catalog ↗" : "Photos ↗";
      if (focus) {
        get(".frame-info strong").textContent = tip || record[3];
        get(".frame-info span").textContent = record[4];
      }
    } else {
      secondary.href = catalog;
      secondary.textContent = "Parts ↗";
    }
    if (sampleId) {
      const woven = sampleId === "wrap";
      get("[data-sheet]").href = woven
        ? "https://www.designengineering.com/content/sell/Wrap-Ti.pdf"
        : "https://www.tmraluminum.com/market/embossed-aluminium-heat-shield/";
      get("[data-sheet]").textContent = "Reference ↗";
      get(".frame-info strong").textContent = woven
        ? "Basalt twill"
        : "Embossed alloy";
      get(".frame-info span").textContent = failed
        ? "Could not load finishes. Select again to retry."
        : pending
          ? "Loading material samples…"
          : (woven
              ? "Spiral lap with woven fibers."
              : "Staggered dimples with a brushed finish.") +
            " Appearance study only. GLB includes both finishes.";
    }
    if (reframe) fit();
    else draw();
  }
  function choose(mode) {
    view = mode;
    tip = null;
    lifted = false;
    clearance.value = "";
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

  get("[data-layer]").onclick = () => {
    lifted = !lifted;
    tip = null;
    update();
  };
  clearance.onchange = () => {
    failed = false;
    tip = null;
    lifted = false;
    reverse = false;
    hardware = !clearance.value;
    update(true);
  };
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
    update(!!finish());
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
    start(gear) {
      root.visible = true;
      side.scrollTop = side.scrollHeight;
      travel.value = 0;
      which.value = "LH";
      choose(
        gear === "epb-tank" || gear === "epb-wrap" || gear === "epb-exhaust"
          ? "tank"
          : "drive",
      );
      if (gear === "epb-wrap") {
        clearance.value = "surface.wrap";
        clearance.onchange();
      }
      if (gear === "epb-exhaust") {
        clearance.value = "pipes";
        clearance.onchange();
      }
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
