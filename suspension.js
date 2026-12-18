import { createTravel, linkedControls } from "./travel.js";
import contacts from "./pair-review.json";
import { inspection } from "./inspection.js";
import grid from "./factory-grid.json";
import {
  Box3,
  MeshStandardMaterial,
  DoubleSide,
  Group,
  Vector3,
  BufferGeometry,
  Float32BufferAttribute,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

// The anti-roll bar belongs to both corners. Cap the section at its
// symmetric center ring when a single wheelhouse is on display.
function sectionBar(g, sign) {
  const pos = g.attributes.position,
    coords = [],
    rim = new Map();
  for (let i = 0; i < g.index.count; i += 3) {
    const tri = [0, 1, 2].map((j) =>
      new Vector3().fromBufferAttribute(pos, g.index.getX(i + j)),
    );
    if (tri.some((v) => sign * v.x < -1e-6)) continue;
    for (const v of tri) {
      if (Math.abs(v.x) < 1e-6)
        rim.set(v.y.toFixed(6) + "/" + v.z.toFixed(6), v);
      coords.push(...v.toArray());
    }
  }
  const ring = [...rim.values()];
  if (ring.length < 3) return g;
  const c = ring
    .reduce((sum, v) => sum.add(v), new Vector3())
    .divideScalar(ring.length);
  const angle = (p) => Math.atan2(p.z - c.z, p.y - c.y);
  ring.sort((a, b) => sign * (angle(b) - angle(a)));
  for (let i = 0; i < ring.length; i++)
    coords.push(
      ...c.toArray(),
      ...ring[i].toArray(),
      ...ring[(i + 1) % ring.length].toArray(),
    );
  const cut = new BufferGeometry();
  cut.setAttribute("position", new Float32BufferAttribute(coords, 3));
  cut.computeVertexNormals();
  return cut;
}
const groups = {
  wells: [],
  review: [],
  linked: [],
  contacts: [],
  rotor: ["rotor"],
  caliper: ["caliper", "pads"],
  parking: ["parking", "shield"],
  pivots: ["arm", "knuckle", "tie", "joint", "rearLinks", "damper", "mount"],
  clearance: [
    "rotor",
    "hub",
    "bearing",
    "caliper",
    "pads",
    "knuckle",
    "tie",
    "arm",
    "joint",
    "rearLinks",
    "stabilizer",
  ],
  mount: ["mount", "seat"],
  spring: ["spring", "damper", "mount", "seat"],
  arms: ["arm", "rearLinks", "joint", "knuckle"],
  bar: ["stabilizer"],
  hub: ["knuckle", "bearing", "hub"],
  sensor: ["sensor"],
  brakes: ["rotor", "caliper", "pads", "parking", "hub", "bearing", "shield"],
};
const travel = { bearing: 0.085, hub: 0.19, sensor: 0.43, wheel: 0.43 };
const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf";
export function suspensionStudy({ scene, side, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>11</span>Suspension";
  side.append(nav);
  const refs = document.createElement("details");
  refs.innerHTML =
    "<summary>Brakes and suspension</summary><p>Factory dimensions, exploded diagrams and reference photos. Individual vehicle fit remains unverified.</p>";
  for (const [label, url] of [
    ["Fender height · FS-9", manual + "#page=8"],
    ["Liners · EI-38", grid.trim + "#page=293"],
    ["Front apron · BS-43", grid.source + "#page=43"],
    ["Rear wheel apron · BS-173", grid.source + "#page=173"],
    ["Cradle · BS-86", grid.source + "#page=86"],
    [
      "Front liner photo",
      "https://www.subarupartsdeal.com/parts/subaru-mud-guard-front-left~59120aj03a.html",
    ],
    [
      "Rear liner photo",
      "https://www.subarupartsdeal.com/parts/subaru-mud-guard-rear-right~59122aj00a.html",
    ],
    [
      "Cradle photo",
      "https://www.subarupartsdeal.com/parts/subaru-cradle-frm-cp-obk~50527aj01b.html",
    ],
    ["Brake sizes · BR-2", manual + "#page=332"],
    ["Front and rear brakes · BR-4/5", manual + "#page=334"],
    ["Parking brake · PB-2", manual + "#page=375"],
    ["Front suspension · FS-2/3", manual + "#page=1"],
    ["Rear suspension · RS-3", manual + "#page=29"],
    ["Steering limits · PS-2", manual + "#page=451"],
    [
      "Front disc photo · 26300AG02A",
      "https://www.subarupartsdeal.com/parts/subaru-brake-disk-front~26300ag02a.html",
    ],
    [
      "Rear disc photo · 26700AJ010",
      "https://www.subarupartsdeal.com/parts/subaru-brake-disk-rear~26700aj010.html",
    ],
    [
      "Front caliper photo · 26292AG051",
      "https://www.subarupartsdeal.com/parts/subaru-disk-brake-kit-pad-less-front-left~26292ag051.html",
    ],
    [
      "Front arm photo · replacement pair",
      "https://www.ebay.com/itm/157406890881",
    ],
  ]) {
    const link = document.createElement("a");
    Object.assign(link, {
      textContent: label,
      href: url,
      target: "_blank",
      rel: "noopener",
    });
    refs.append(link);
  }
  document.querySelector("#detail details").before(refs);
  const panel = document.createElement("div");
  panel.className = "frame-panel gear-panel";
  panel.innerHTML = `
 <div class="ref-title"><strong>Suspension</strong><span>Phase 03 · Model review</span></div>
 <div class="ref-row">
 <button data-axle="front">Front</button><button data-axle="rear">Rear</button>
 <button data-corner="LH" title="Vehicle left">Left</button>
 <button data-corner="pair">Both</button><button data-corner="RH" title="Vehicle right">Right</button>
 </div>
 <div class="ref-row frame-actions">
 <select aria-label="Suspension component">
 <option value="all">Full suspension</option>
 <option value="brakes">Brake assembly</option><option value="rotor">Ventilated rotor</option>
 <option value="caliper">Caliper and pads</option><option value="parking">Parking brake</option>
 <option value="wells">Wheel well</option><option value="review">Part inspection</option><option value="contacts">Surface pairs</option><option value="pivots">Static pivots</option><option value="linked">Linked travel</option><option value="clearance">Rigid sweep</option><option value="spring">Spring and damper</option>
 <option value="mount">Upper mounts</option><option value="arms">Arms and knuckle</option><option value="bar">Stabilizer</option>
 <option value="hub">Hub and bearing</option><option value="sensor">Tire pressure sensor</option>
 </select>
 <select aria-label="Contact type" data-kind hidden><option value="">All types</option></select><button data-closest hidden>Closest</button><button data-wheel>Show wheels</button><button data-reset>Reset</button>
 </div>
 <label class="ref-row ref-light" hidden><span>Spread</span><input type="range" aria-label="Spread hub assembly" min="0" max="100" value="0"><output>0%</output></label>
 <div class="ref-row frame-actions" data-review hidden>
 <select aria-label="Inspected part" data-piece></select><button data-step="-1" aria-label="Previous part">‹</button><button data-step="1" aria-label="Next part">›</button></div>
 <div class="ref-row frame-actions" data-review hidden>
 <select aria-label="Viewing angle" data-view><option value="oblique">Three-quarter</option><option value="outside">Outboard</option><option value="inside">Inboard</option><option value="front">From front</option><option value="rear">From rear</option><option value="top">Above</option><option value="bottom">Below</option></select>
 <button data-installed>Show assembly</button></div>
 <label hidden class="ref-row frame-actions">Pivot<select aria-label="Pivot center" data-pivot></select></label>
 <label hidden class="ref-row ref-light">Steer<input type="range" min="-32" max="32" step="1" value="0" aria-label="Steering sample" data-steer><span data-angle></span></label>
 <label hidden class="ref-row frame-actions">Wheel height<select data-travel aria-label="Wheel height"><option value="-25">−25 mm</option><option value="0" selected>Static</option><option value="25">+25 mm</option><option value="50">+50 mm</option></select></label>
 ${linkedControls}
<div class="frame-info"><div><strong></strong><a target="_blank" rel="noopener"></a><a href="./joint-register.csv" download data-joints hidden>Joints ↓</a></div><span></span></div>`;
  const get = (s) => panel.querySelector(s),
    select = get("select"),
    wheel = get("[data-wheel]"),
    slider = get("input");
  let axle = "front",
    corner = "pair",
    fitted = true,
    wheels = false,
    span = 12,
    request;
  const root = new Group();
  root.scale.setScalar(10);
  root.visible = false;
  scene.add(root);
  const travelView = createTravel(root, panel, refresh, sectionBar);
  const rest = new Map();
  const inspectModel = inspection({ root, panel, refresh });
  async function load(body, study) {
    if (root.children.length) return;
    request ??= new GLTFLoader().loadAsync("./assets/suspension.glb");
    try {
      const [gear, ref, seats, variant] = await Promise.all([
        request,
        body,
        study.upperSeats(),
        new GLTFLoader().loadAsync("./assets/motion.glb"),
      ]);
      if (root.children.length) return;
      root.add(...gear.scene.children);
      for (const m of seats) {
        const [, , side, name] = m.userData.occurrence.split(".");
        Object.assign(m.userData, {
          layer: name.startsWith("rear") ? "rear" : "front",
          side,
          part: "seat",
        });
        root.add(m);
      }
      for (const m of ref.scene.children) {
        if (m.userData.layer !== "wheel") continue;
        if (
          /\.(rotor|disc\.shadow|wear\d+|caliper)$/.test(m.userData.occurrence)
        )
          continue;
        const copy = m.clone();
        const [, layer, side] = m.userData.occurrence.split(".");
        Object.assign(copy.userData, { layer, side, part: "wheel" });
        root.add(copy);
      }
      for (const m of root.children)
        rest.set(m, {
          position: m.position.clone(),
          q: m.quaternion.clone(),
          material: m.material,
          bar:
            m.userData.side === "pair"
              ? {
                  pair: m.geometry,
                  LH: sectionBar(m.geometry, 1),
                  RH: sectionBar(m.geometry, -1),
                }
              : null,
        });
      pairSetup(study.meshes);
      inspectModel.setup(ref.scene, study.meshes);
      travelView.setup(variant.scene, study.meshes, ref.scene);
    } catch (error) {
      request = undefined;
      throw error;
    }
  }
  const piece = get("[data-piece]"),
    view = get("[data-view]"),
    installed = get("[data-installed]");
  let contextOn = false,
    inventory = "",
    currentPart;
  const highlighted = new Map();
  const labels = {
    arm: "Front arm",
    rearLinks: "Rear links",
    wheel: "Wheel",
    joint: "Ball joint",
    knuckle: "Knuckle",
    sensor: "Pressure sensor",
    tie: "Tie rod",
    bearing: "Bearing",
    hub: "Hub",
    pads: "Pads",
    caliper: "Caliper",
    spring: "Spring",
    damper: "Damper",
    mount: "Upper mount",
    stabilizer: "Stabilizer",
    shield: "Shield",
    rotor: "Rotor",
    parking: "Parking brake",
  };
  const label = (id) =>
    id
      .split(".")
      .slice(3)
      .join(" ")
      .replace(/([a-z])([A-Z])/g, "$1 $2")
      .replace(/^./, (a) => a.toUpperCase());
  const categories = {
    fit: "Corrected fit",
    seat: "Mating faces",
    integral: "Joined sections",
    elastic: "Flexible contact",
    detail: "Surface detail",
    joint: "Retained joint",
  };
  const byId = new Map(),
    overlays = new Set();
  let pair;
  function pairSetup(frames) {
    for (const o of root.children) byId.set(o.userData.occurrence, o);
    const ids = new Set(contacts.rows.flatMap((r) => r.slice(1, 3)));
    for (const o of frames) {
      const id = o.userData.occurrence;
      if (!ids.has(id) || byId.has(id)) continue;
      const m = o.clone();
      m.visible = false;
      m.userData.patch = true;
      root.add(m);
      overlays.add(m);
      byId.set(id, m);
    }
    for (const id of ids)
      if (!byId.has(id)) throw new Error("Missing pair member " + id);
  }
  const orange = new MeshStandardMaterial({
    color: 0xff913e,
    emissive: 0x4d2003,
    metalness: 0.27,
    roughness: 0.41,
  });
  const blue = new MeshStandardMaterial({
    color: 0x57c4ff,
    emissive: 0x084270,
    transparent: true,
    opacity: 0.48,
    depthWrite: false,
    roughness: 0.48,
    side: DoubleSide,
  });
  const filter = get("[data-kind]");
  filter.onchange = () => refresh();
  function choosePair() {
    const key = "contacts" + axle + corner + filter.value;
    if (inventory !== key) {
      const groups = [];
      for (const [kind, name] of Object.entries(categories)) {
        const opt = document.createElement("optgroup");
        const rows = contacts.rows.filter(
          ([, a, b, k]) =>
            kind === k &&
            [a, b].some((id) => id.includes("." + axle + "." + corner + ".")),
        );
        let choice = [...filter.options].find((o) => o.value === kind);
        if (!choice) {
          choice = new window.Option(name, kind);
          filter.append(choice);
        }
        choice.disabled = !rows.length;
        if (!rows.length) continue;
        rows.sort((a, b) => b[4] - a[4]);
        opt.label = name + " · " + rows.length;
        for (const [number, x, y] of rows) {
          const part = (id) =>
            id.startsWith("structure.")
              ? "Frame " + id.split(".").pop()
              : { adjust: "Adjuster", rod: "Tie rod" }[id.split(".").at(-1)] ||
                label(id);
          opt.append(
            new window.Option(
              "#" + number + "  " + part(x) + " + " + part(y),
              number,
            ),
          );
        }
        groups.push(opt);
      }
      if (filter.selectedOptions[0]?.disabled) filter.value = "";
      piece.replaceChildren(
        ...groups.filter(
          (g) => !filter.value || g.label.startsWith(categories[filter.value]),
        ),
      );
      inventory = key;
    }
    pair = contacts.rows[Number(piece.value) - 1];
    currentPart = byId.get(pair[1]);
    installed.textContent = "Swap colors";
  }
  function showPair() {
    const [id, x, y, kind, before, after, index, cap] = pair;
    for (const [i, name] of [x, y].entries()) {
      const m = byId.get(name);
      m.visible = true;
      m.material = i !== Number(contextOn) ? orange : blue;
      const bar = rest.get(m)?.bar;
      if (bar) m.geometry = bar.pair;
    }
    const format = (v) =>
      v > 0 && v < 0.01
        ? "<0.01"
        : v.toLocaleString("en-US", { maximumFractionDigits: 2 });
    get(".frame-info strong").textContent =
      categories[kind] +
      " · " +
      (before === null ? "New " : format(before) + " → ") +
      format(after) +
      " mm³";
    get(".frame-info span").textContent =
      contacts.reasons[index] + (cap ? " Frame volume estimated." : "");
    get("a").textContent = "CSV ↓";
    get("a").title =
      "Download all pairs and overlap volumes before and after the changes";
    get("a").href = "./phase03-pairs.csv";
    get("a").download = "phase03-pairs.csv";
  }
  function choose() {
    const key = axle + corner;
    if (inventory !== key) {
      const keep = piece.value.split(".").slice(3).join(".");
      const byGroup = new Map();
      for (const m of root.children) {
        const { occurrence: id, side, layer, part, patch } = m.userData;
        if (
          patch ||
          part === "seat" ||
          layer !== axle ||
          !(side === corner || side === "pair")
        )
          continue;
        if (!byGroup.has(part)) {
          const opt = document.createElement("optgroup");
          opt.label = labels[part] || part;
          byGroup.set(part, opt);
        }
        byGroup.get(part).append(new window.Option(label(id), id));
      }
      piece.replaceChildren(...byGroup.values());
      const match = [...piece.options].find(
        (o) => o.value.split(".").slice(3).join(".") === (keep || "flange"),
      );
      if (match) piece.value = match.value;
      inventory = key;
    }
    currentPart = root.children.find(
      (m) => m.userData.occurrence === piece.value,
    );
    installed.textContent = contextOn ? "Isolate" : "Show assembly";
  }
  for (const b of panel.querySelectorAll("[data-step]"))
    b.onclick = () => {
      const n = piece.options.length;
      piece.selectedIndex =
        (piece.selectedIndex + Number(b.dataset.step) + n) % n;
      refresh();
    };
  installed.onclick = () => {
    contextOn = !contextOn;
    refresh();
  };
  piece.onchange = view.onchange = () => refresh();
  function fit() {
    const box = new Box3();
    root.updateMatrixWorld(true);
    for (const m of root.children)
      if (
        m.visible &&
        (!m.userData.patch ||
          m.userData.travel ||
          (select.value === "contacts" && overlays.has(m)) ||
          (select.value === "wells" && m.userData.frameWell))
      )
        box.expandByObject(m);
    if (select.value === "review" && contextOn) {
      // Keep the selected part legible, even next to a full-width anti-roll bar.
      box.setFromObject(currentPart);
      const diagonal = box.getSize(new Vector3()).length();
      box.expandByScalar(Math.min(1.5, Math.max(0.34, diagonal * 0.36)));
    }
    const size = box.getSize(new Vector3());
    const sign = corner === "RH" ? -1 : 1;
    const dir = new Vector3(
      ...(select.value === "linked"
        ? corner === "pair"
          ? [16, 19, 58]
          : [sign * 35, 12, 46]
        : select.value === "wells"
          ? [sign * 45, -23, 29]
          : select.value === "clearance"
            ? [sign * 48, -15, 24]
            : ["brakes", "rotor", "caliper", "parking"].includes(select.value)
              ? corner === "pair"
                ? [10, 14, 60]
                : [
                    sign *
                      (select.value === "caliper"
                        ? -47
                        : select.value === "brakes"
                          ? 41
                          : 54),
                    14,
                    axle === "front" ? 34 : -34,
                  ]
              : select.value === "mount"
                ? [sign * 16, 56, 38]
                : corner === "pair"
                  ? [17, 17, 56]
                  : select.value === "hub"
                    ? [sign * 27, 17, 46]
                    : [sign * 41, 16, 34]),
    ).normalize();
    if (select.value === "review" || select.value === "contacts") {
      const axes = {
        outside: [sign, 0, 0],
        inside: [-sign, 0, 0],
        front: [0, 0, 1],
        rear: [0, 0, -1],
        top: [0, 1, 0.0001],
        bottom: [0, -1, 0.0001],
      };
      if (axes[view.value]) dir.set(...axes[view.value]).normalize();
    }
    const right = new Vector3()
        .crossVectors(new Vector3(0, 1, 0), dir)
        .normalize(),
      up = dir.clone().cross(right);
    const extent = (a) =>
      size.x * Math.abs(a.x) + size.y * Math.abs(a.y) + size.z * Math.abs(a.z);
    span = extent(up) * 1.12 + 0.25;
    if (select.value === "review" || select.value === "contacts") {
      span = extent(up) * 1.28 + 0.025;
      frame(
        box.getCenter(new Vector3()),
        extent(right) * 1.28 + 0.025,
        dir.multiplyScalar(55),
      );
      draw();
      return;
    }
    if (select.value === "clearance") {
      span = 14.5;
      frame(
        new Vector3(sign * 7.1, 4.9, axle === "front" ? 1.1 : -27.4),
        15.4,
        dir.multiplyScalar(55),
      );
      draw();
      return;
    }
    frame(
      box.getCenter(new Vector3()),
      extent(right) * 1.12 + 0.25,
      dir.multiplyScalar(55),
    );
    draw();
  }
  function refresh(keep = false) {
    const group = select.value,
      hub = group === "hub",
      front = axle === "front";
    const wheelBrake = ["brakes", "rotor", "caliper", "parking"].includes(
      group,
    );
    get(".ref-title strong").textContent = wheelBrake
      ? "Wheel brakes"
      : "Suspension";
    get(".ref-title span").textContent = wheelBrake
      ? "Phase 04 · Model"
      : "Phase 03 · Model review";
    const linked = group === "linked";
    get("[data-joints]").hidden = !linked;
    const brakes = group === "brakes",
      sweep = group === "clearance",
      compare = group === "contacts",
      review = group === "review" || compare,
      detail = review || sweep || group === "pivots" || group === "wells";
    for (const row of panel.querySelectorAll("[data-review]"))
      row.hidden = !review;
    if (!linked) travelView.show(false);
    filter.hidden = !compare;
    get("a").removeAttribute("title");
    get("a").removeAttribute("download");
    piece.setAttribute(
      "aria-label",
      compare ? "Surface pair" : "Inspected part",
    );
    if (compare) choosePair();
    else if (review) choose();
    const supportsWheel = ["linked", "hub", "all", "sensor", "brakes"].includes(
      group,
    );
    slider.setAttribute(
      "aria-label",
      brakes ? "Spread brakes" : "Spread hub assembly",
    );
    get('[value="parking"]').disabled = front;
    get("label").hidden = !hub && !brakes;
    get("output").textContent = slider.value + "%";
    const well = group === "wells";
    wheel.hidden = !supportsWheel && !well;
    wheel.textContent =
      (wheels ? "Hide" : "Show") + (corner === "pair" ? " wheels" : " wheel");
    if (well) wheel.textContent = fitted ? "Bare well" : "Fit suspension";
    for (const b of panel.querySelectorAll("[data-axle],[data-corner]")) {
      const on = b.dataset.axle === axle || b.dataset.corner === corner;
      b.classList.toggle("on", on);
      b.setAttribute("aria-pressed", String(on));
      b.disabled =
        (detail && b.dataset.corner === "pair") ||
        (group === "bar" && ["LH", "RH"].includes(b.dataset.corner));
    }
    for (const m of root.children) {
      if (m.userData.patch) {
        m.visible = false;
        continue;
      }
      const init = rest.get(m);
      m.position.copy(init.position);
      m.quaternion.copy(init.q);
      m.material = init.material;
      m.scale.setScalar(1);
      const { layer, side, part } = m.userData;
      if (init.bar)
        m.geometry = init.bar[review && currentPart === m ? "pair" : corner];
      if (compare || linked) {
        m.visible = false;
        continue;
      }
      if (review) {
        m.visible =
          m === currentPart ||
          (contextOn &&
            layer === axle &&
            (side === corner || side === "pair") &&
            ((part !== "wheel" && part !== "sensor") ||
              currentPart.userData.part === "wheel" ||
              currentPart.userData.part === "sensor"));
        if (contextOn && m.visible) {
          if (!highlighted.has(init.material)) {
            const on = init.material.clone(),
              ghost = init.material.clone();
            on.color.set(0xff8e2d);
            on.metalness = 0.25;
            on.emissive.set(0x5e2504);
            on.depthWrite = true;
            ghost.transparent = true;
            ghost.opacity = 0.22;
            ghost.depthWrite = false;
            highlighted.set(init.material, { on, ghost });
          }
          m.material = highlighted.get(init.material)[
            m === currentPart ? "on" : "ghost"
          ];
        }
        continue;
      }
      const rim = part === "wheel" || part === "sensor";
      m.visible =
        layer === axle &&
        (corner === "pair" || side === corner || side === "pair") &&
        (rim
          ? (supportsWheel && wheels) ||
            (sweep && part === "wheel") ||
            (part === "sensor" && group === "sensor")
          : group === "all" ||
            (well && fitted) ||
            groups[group].includes(part));

      const ratio = Number(slider.value) / 100,
        sign = side === "LH" ? 1 : -1;
      if (hub) m.position.x += ratio * sign * (travel[part] || 0);
      if (brakes) {
        if (part === "rotor") m.position.x += ratio * sign * 0.32;
        if (rim) m.position.x += ratio * sign * 0.61;
        if (["pads", "caliper"].includes(part)) {
          m.position.z += ratio * (front ? 1 : -1) * 0.146;
          m.position.y += ratio * 0.022;
          if (part === "caliper") m.position.x += ratio * sign * 0.075;
        }
      }
    }
    if (compare) {
      showPair();
      fit();
      return;
    }
    if (review) {
      const part = currentPart.userData.part;
      const ds = ["wheel", "hub", "knuckle", "bearing", "sensor"].includes(
        part,
      );
      const br = ["caliper", "pads", "shield", "rotor"].includes(part);
      const [ref, num] =
        part === "parking"
          ? ["PB-2", 375]
          : ds
            ? front
              ? ["DS-5", 184]
              : ["DS-6", 185]
            : br
              ? front
                ? ["BR-4", 334]
                : ["BR-5", 335]
              : front
                ? ["FS-3", 2]
                : ["RS-3", 29];
      get(".frame-info strong").textContent =
        (labels[part] || part) +
        " · " +
        (piece.selectedIndex + 1) +
        " / " +
        piece.options.length;
      get(".frame-info span").textContent = contextOn
        ? "Orange marks the selected part. Surrounding parts are translucent."
        : "Drag to orbit the part. Shapes and mounting details are estimates.";
      get("a").textContent = ref + " ↗";
      get("a").href = manual + "#page=" + num;
      fit();
      return;
    }
    const baseInfo = inspectModel.update(group, axle, corner, fitted);
    const data = linked
      ? travelView.show(true, axle, corner, wheels)
      : baseInfo;
    const [title, note] =
      data ||
      {
        brakes: [
          front ? "316 × 30 mm · Front" : "290 × 18 mm · Rear",
          front
            ? "Ventilated disc and twin 42.8 mm pistons. Spread is illustrative. Hat depth and castings are estimates."
            : "Ventilated disc, 40.4 mm piston and internal parking brake. Hat depth and castings are estimates.",
        ],
        rotor: [
          front ? "26300AG02A · 316 × 30 mm" : "26700AJ010 · 290 × 18 mm",
          "Estimated overall height " +
            (front ? "57" : "63.5") +
            " mm. Five stud holes on a 100 mm circle. Vane profile is illustrative.",
        ],
        caliper: [
          front ? "Two 42.8 mm pistons" : "One 40.4 mm piston",
          (front ? "130 × 53.5 × 11" : "95.5 × 34.8 × 11") +
            " mm pad dimensions. Guide hardware and housing contours are estimated.",
        ],
        parking: [
          "190 mm drum",
          "Rear shoes with 165.8 × 30 × 2.8 mm linings. Return springs and adjuster placement are approximate.",
        ],
        all: [
          front ? "MacPherson strut" : "Double wishbone",
          "1,550 mm track. Select a part to inspect it. Shapes and pivot locations are estimated.",
        ],
        mount: [
          "Forward holes · BS " + (front ? 13 : 54),
          grid.pairs[front ? 13 : 54].width.toLocaleString("en-US") +
            " mm between left and right. Remaining hole positions and plate profiles are estimates.",
        ],
        spring: [
          front ? "Front strut" : "Rear damper",
          "Spring wire, seats and damper lengths are estimates. Static position only.",
        ],
        arms: [
          front ? "Lower arm and ball joint" : "Rear links and trailing arm",
          "Bushing axes and arm contours are estimated. Travel and alignment remain unchecked.",
        ],
        bar: [
          "Stabilizer and end links",
          "The bar joins both sides. Bends, diameters and clamp positions are estimated.",
        ],
        hub: [
          "5 × 100 mm · +48 mm offset",
          "Spread separates groups for viewing only. Internal bearing geometry is illustrative.",
        ],
        sensor: [
          "Tire pressure sensor",
          "The valve passes through the rim. Bore diameter, valve angle and sensor shape are estimates.",
        ],
      }[group];
    const [sheet, page] = data
      ? data.slice(2)
      : group === "parking"
        ? ["PB-2", 375]
        : group === "rotor"
          ? ["BR-2", 332]
          : brakes || group === "caliper"
            ? front
              ? ["BR-4", 334]
              : ["BR-5", 335]
            : hub
              ? front
                ? ["DS-5", 184]
                : ["DS-6", 185]
              : group === "sensor"
                ? ["WT-3", 48]
                : front
                  ? ["FS-3", 2]
                  : ["RS-3", 29];
    get(".frame-info strong").textContent = title;
    get(".frame-info span").textContent = note;
    get("a").textContent = (group === "mount" ? "BS-85" : sheet) + " ↗";
    get("a").href =
      group === "mount" ? grid.source + "#page=85" : manual + "#page=" + page;
    if (keep === true) draw();
    else fit();
  }
  function reset() {
    corner = "pair";
    wheels = false;
    slider.value = 0;
    select.value = "all";
    refresh();
  }
  for (const b of panel.querySelectorAll("[data-axle]"))
    b.onclick = () => {
      axle = b.dataset.axle;
      if (axle === "front" && select.value === "parking")
        select.value = "brakes";
      refresh();
    };
  for (const b of panel.querySelectorAll("[data-corner]"))
    b.onclick = () => {
      corner = b.dataset.corner;
      refresh();
    };
  function inspect(key, which = corner) {
    filter.value = "";
    contextOn = false;
    fitted = true;
    inspectModel.reset();
    travelView.reset();
    select.value = key;
    if (key === "linked") which = "pair";
    if (key === "all") which = "pair";
    corner =
      key === "bar" || key === "linked"
        ? "pair"
        : which === "pair" && key !== "all"
          ? "LH"
          : which;
    wheels = false;
    slider.value = key === "hub" ? 65 : 0;
    refresh();
  }
  select.onchange = () => inspect(select.value);
  slider.oninput = () => refresh();
  wheel.onclick = () => {
    if (select.value === "wells") fitted = !fitted;
    else wheels = !wheels;
    refresh();
  };
  get("[data-reset]").onclick = reset;
  return {
    nav,
    panel,
    load,
    fit,
    start(initial) {
      root.visible = true;
      axle = "front";
      reset();
      if (
        initial === "linked" ||
        initial === "contacts" ||
        initial === "review" ||
        initial === "brakes" ||
        initial === "clearance" ||
        initial === "wells"
      )
        inspect(initial, "LH");
    },
    close() {
      root.visible = false;
      nav.classList.remove("active");
    },
    pick(ray) {
      if (
        [
          "pivots",
          "clearance",
          "wells",
          "review",
          "contacts",
          "linked",
        ].includes(select.value)
      )
        return;
      const hit = ray.intersectObjects(
        root.children.filter((m) => m.visible),
        false,
      )[0];
      if (!hit) return;
      const { side, part } = hit.object.userData;
      const key =
        part === "tie"
          ? "pivots"
          : part === "shield"
            ? "brakes"
            : part === "hub" ||
                part === "bearing" ||
                part === "wheel" ||
                part === "knuckle"
              ? "hub"
              : Object.keys(groups).find((key) => groups[key].includes(part));
      if (
        select.value === "all" &&
        ["rotor", "pads", "caliper", "parking"].includes(part)
      )
        return inspect("brakes", side);
      if (part === "damper" || part === "spring")
        return inspect("spring", side);
      if (["arm", "joint", "rearLinks"].includes(part))
        return inspect("arms", side);
      if (part === "stabilizer") return inspect("bar", "pair");
      if (key && key !== select.value) inspect(key, side);
    },
    get verticalSpan() {
      return span;
    },
  };
}
