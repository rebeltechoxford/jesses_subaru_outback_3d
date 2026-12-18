import { inspection } from "./inspection.js";
import grid from "./factory-grid.json";
import { Box3, Group, Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const groups = {
  wells: [],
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
 <option value="wells">Wheel well</option><option value="pivots">Pivot centers</option><option value="clearance">Clearance check</option><option value="spring">Spring and damper</option>
 <option value="mount">Upper mounts</option><option value="arms">Arms and knuckle</option><option value="bar">Stabilizer</option>
 <option value="hub">Hub and bearing</option><option value="sensor">Tire pressure sensor</option>
 </select>
 <button data-closest hidden>Closest</button><button data-wheel>Show wheels</button><button data-reset>Reset</button>
 </div>
 <label class="ref-row ref-light" hidden><span>Spread</span><input type="range" aria-label="Spread hub assembly" min="0" max="100" value="0"><output>0%</output></label>
 <label hidden class="ref-row frame-actions">Pivot<select aria-label="Pivot center" data-pivot></select></label>
 <label hidden class="ref-row ref-light">Steer<input type="range" min="-32" max="32" step="1" value="0" aria-label="Steering sample" data-steer><span data-angle></span></label>
 <label hidden class="ref-row frame-actions">Wheel height<select data-travel aria-label="Wheel height"><option value="-25">−25 mm</option><option value="0" selected>Static</option><option value="25">+25 mm</option><option value="50">+50 mm</option></select></label>
 <div class="frame-info"><div><strong></strong><a target="_blank" rel="noopener"></a></div><span></span></div>`;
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
  const rest = new Map();
  const inspectModel = inspection({ root, panel, refresh });
  async function load(body, study) {
    if (root.children.length) return;
    request ??= new GLTFLoader().loadAsync("./assets/suspension.glb");
    try {
      const [gear, ref, seats] = await Promise.all([
        request,
        body,
        study.upperSeats(),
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
        });
      inspectModel.setup(ref.scene, study.meshes);
    } catch (error) {
      request = undefined;
      throw error;
    }
  }
  function fit() {
    const box = new Box3();
    root.updateMatrixWorld(true);
    for (const m of root.children)
      if (
        m.visible &&
        (!m.userData.patch ||
          (select.value === "wells" && m.userData.frameWell))
      )
        box.expandByObject(m);
    const size = box.getSize(new Vector3());
    const sign = corner === "RH" ? -1 : 1;
    const dir = new Vector3(
      ...(select.value === "wells"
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
    const right = new Vector3()
        .crossVectors(new Vector3(0, 1, 0), dir)
        .normalize(),
      up = dir.clone().cross(right);
    const extent = (a) =>
      size.x * Math.abs(a.x) + size.y * Math.abs(a.y) + size.z * Math.abs(a.z);
    span = extent(up) * 1.12 + 0.25;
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
    const brakes = group === "brakes",
      sweep = group === "clearance",
      detail = sweep || group === "pivots" || group === "wells";
    const supportsWheel = ["hub", "all", "sensor", "brakes"].includes(group);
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
      const rim = part === "wheel" || part === "sensor";
      m.visible =
        layer === axle &&
        (corner === "pair" || side === corner) &&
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
    const data = inspectModel.update(group, axle, corner, fitted);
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
          "The rim has no valve hole in this model. Valve angle, sensor shape and placement are estimates.",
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
    fitted = true;
    inspectModel.reset();
    select.value = key;
    if (key === "all") which = "pair";
    corner =
      key === "bar" ? "pair" : which === "pair" && key !== "all" ? "LH" : which;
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
      if (["pivots", "clearance", "wells"].includes(select.value)) return;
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
