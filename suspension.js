import grid from "./factory-grid.json";
import { Box3, Group, Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const groups = {
  mount: ["mount", "seat"],
  spring: ["spring", "damper", "mount", "seat"],
  arms: ["arm", "rearLinks", "joint", "knuckle"],
  bar: ["stabilizer"],
  hub: ["knuckle", "bearing", "hub"],
  sensor: ["sensor"],
};
const travel = { bearing: 0.085, hub: 0.19, sensor: 0.43, wheel: 0.43 };
const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf";
export function suspensionStudy({ scene, side, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>11</span>Suspension";
  side.append(nav);
  const panel = document.createElement("div");
  panel.className = "frame-panel gear-panel";
  panel.innerHTML = `
 <div class="ref-title"><strong>Suspension</strong><span>Phase 03 · Geometry preview</span></div>
 <div class="ref-row">
 <button data-axle="front">Front</button><button data-axle="rear">Rear</button>
 <button data-corner="LH" title="Vehicle left">Left</button>
 <button data-corner="pair">Both</button><button data-corner="RH" title="Vehicle right">Right</button>
 </div>
 <div class="ref-row frame-actions">
 <select aria-label="Suspension component">
 <option value="all">Full suspension</option><option value="spring">Spring and damper</option>
 <option value="mount">Upper mounts</option><option value="arms">Arms and knuckle</option><option value="bar">Stabilizer</option>
 <option value="hub">Hub and bearing</option><option value="sensor">Tire pressure sensor</option>
 </select>
 <button data-wheel>Show wheels</button><button data-reset>Reset</button>
 </div>
 <label class="ref-row ref-light" hidden>Spread<input type="range" aria-label="Spread hub assembly" min="0" max="100" value="0"><output>0%</output></label>
 <div class="frame-info"><div><strong></strong><a target="_blank" rel="noopener"></a></div><span></span></div>`;
  const get = (s) => panel.querySelector(s),
    select = get("select"),
    wheel = get("[data-wheel]"),
    slider = get("input");
  let axle = "front",
    corner = "pair",
    wheels = false,
    span = 12,
    request;
  const root = new Group();
  root.scale.setScalar(10);
  root.visible = false;
  scene.add(root);
  const rest = new Map();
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
        const copy = m.clone();
        const [, layer, side] = m.userData.occurrence.split(".");
        Object.assign(copy.userData, { layer, side, part: "wheel" });
        root.add(copy);
      }
      for (const m of root.children) rest.set(m, m.position.x);
    } catch (error) {
      request = undefined;
      throw error;
    }
  }
  function fit() {
    const box = new Box3();
    root.updateMatrixWorld(true);
    for (const m of root.children) if (m.visible) box.expandByObject(m);
    const size = box.getSize(new Vector3());
    const sign = corner === "RH" ? -1 : 1;
    const dir = new Vector3(
      ...(select.value === "mount"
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
    frame(
      box.getCenter(new Vector3()),
      extent(right) * 1.12 + 0.25,
      dir.multiplyScalar(55),
    );
    draw();
  }
  function refresh() {
    const group = select.value,
      hub = group === "hub",
      front = axle === "front";
    const supportsWheel = ["hub", "all", "sensor"].includes(group);
    get("label").hidden = !hub;
    get("output").textContent = slider.value + "%";
    wheel.hidden = !supportsWheel;
    wheel.textContent =
      (wheels ? "Hide" : "Show") + (corner === "pair" ? " wheels" : " wheel");
    for (const b of panel.querySelectorAll("[data-axle],[data-corner]")) {
      const on = b.dataset.axle === axle || b.dataset.corner === corner;
      b.classList.toggle("on", on);
      b.setAttribute("aria-pressed", String(on));
      b.disabled = group === "bar" && ["LH", "RH"].includes(b.dataset.corner);
    }
    for (const m of root.children) {
      const { layer, side, part } = m.userData;
      const rim = part === "wheel" || part === "sensor";
      m.visible =
        layer === axle &&
        (corner === "pair" || side === corner) &&
        (rim
          ? (supportsWheel && wheels) ||
            (part === "sensor" && group === "sensor")
          : group === "all" || groups[group].includes(part));
      m.position.x =
        rest.get(m) +
        (hub
          ? ((travel[part] || 0) *
              (side === "LH" ? 1 : -1) *
              Number(slider.value)) /
            100
          : 0);
    }
    const [title, note] = {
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
    const [sheet, page] = hub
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
    fit();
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
      refresh();
    };
  for (const b of panel.querySelectorAll("[data-corner]"))
    b.onclick = () => {
      corner = b.dataset.corner;
      refresh();
    };
  function inspect(key, which = corner) {
    select.value = key;
    corner =
      key === "bar" ? "pair" : which === "pair" && key !== "all" ? "LH" : which;
    wheels = false;
    slider.value = key === "hub" ? 65 : 0;
    refresh();
  }
  select.onchange = () => inspect(select.value);
  slider.oninput = refresh;
  wheel.onclick = () => {
    wheels = !wheels;
    refresh();
  };
  get("[data-reset]").onclick = reset;
  return {
    nav,
    panel,
    load,
    fit,
    start() {
      root.visible = true;
      axle = "front";
      reset();
    },
    close() {
      root.visible = false;
      nav.classList.remove("active");
    },
    pick(ray) {
      const hit = ray.intersectObjects(
        root.children.filter((m) => m.visible),
        false,
      )[0];
      if (!hit) return;
      const { side, part } = hit.object.userData;
      const key =
        part === "wheel" || part === "knuckle"
          ? "hub"
          : Object.keys(groups).find((key) => groups[key].includes(part));
      if (key && key !== select.value) inspect(key, side);
    },
    get verticalSpan() {
      return span;
    },
  };
}
