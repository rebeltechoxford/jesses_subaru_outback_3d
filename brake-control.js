import { Box3, Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf";
const base = "https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/";
const cylinders =
  base + "suspension_axle_brake/brake_system_master_cylinder.html";
const pedals = base + "steering_system_cable/pedal_system.html";
const views = {
  all: [
    "Brake controls",
    332,
    "Select a part to identify it. The booster mounting face is the local origin. Installed position is unverified.",
  ],
  pedal: [
    "Automatic brake pedal",
    340,
    "The stop switch faces the arm above the clevis. Bracket shape and pivot spacing are estimated.",
  ],
  linkage: [
    "Operating rod",
    359,
    "The clevis pin is 136.5 mm from the booster mounting face. Pin size and boot folds are estimates.",
  ],
  booster: [
    "Vacuum booster",
    339,
    "208 and 229 mm are effective diameters. The pressed outer shell and stud pattern are estimated.",
  ],
  master: [
    "Tandem master cylinder",
    336,
    "23.8 mm effective bore. The casting and port spacing are estimated. Internal seals and fluid paths are omitted.",
  ],
  reservoir: [
    "Sealed reservoir",
    336,
    "205 mL nominal capacity. The shell is a shape study. Separate the cap, filter, tank and seals to inspect them.",
  ],
};
export function brakeStudy({ scene, side, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>12</span>Brake controls";
  side.append(nav);
  const references = document.createElement("details");
  references.innerHTML =
    "<summary>Brake controls · Phase 04</summary><p>Automatic pedal and hydraulic controls. Open ABS for pipe routing and Parking brake for the rear cables. Mounts and finishes are estimated.</p>";
  for (const [name, href] of [
    ["Specifications · BR-2", manual + "#page=332"],
    ["Master cylinder · BR-6", manual + "#page=336"],
    ["Vacuum booster · BR-9", manual + "#page=339"],
    ["Automatic pedal · BR-10", manual + "#page=340"],
    ["Clevis datum · BR-29", manual + "#page=359"],
    ["Master cylinder and booster catalog", cylinders],
    ["Pedal catalog", pedals],
  ]) {
    references.append(
      Object.assign(document.createElement("a"), {
        textContent: name,
        href,
        target: "_blank",
        rel: "noopener",
      }),
    );
  }
  document.querySelector("#detail details").before(references);
  const panel = document.createElement("div");
  panel.className = "frame-panel brake-panel";
  panel.innerHTML = `<div class="ref-title"><strong>Brake controls</strong><span>Phase 04 · Model</span></div>
 <div class="ref-row"><button data-show="all">All</button><button data-show="pedal">Pedal</button><button data-show="linkage">Rod</button><button data-show="booster">Booster</button><button data-show="master">Cylinder</button><button data-show="reservoir">Tank</button></div>
 <div class="ref-row"><label for="brake-spread">Spread</label><input style="min-width:40px;flex:2;accent-color:#ffa44c" id="brake-spread" type="range" min="0" max="100" value="0"><button data-flip>Reverse</button><button data-zero>Reset</button></div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-drawing target="_blank" rel="noopener"></a><a data-parts target="_blank" rel="noopener">Parts ↗</a></div><span></span></div>
 <div class="ref-row" style="font-size:13px"><a href="#brakes">Wheel brakes</a><a href="#linked">Linked travel</a><a href="./assets/brake-control.glb" download>GLB ↓</a><a href="./materials.csv" download>All finishes</a></div>`;
  const get = (s) => panel.querySelector(s),
    spread = get("input");
  const items = [];
  let pending,
    root,
    key = "all",
    reverse = false,
    height = 5,
    selected;
  async function load() {
    if (root) return;
    try {
      pending ??= new GLTFLoader().loadAsync("./assets/brake-control.glb");
      const glb = await pending;
      if (root) return;
      root = glb.scene;
      root.visible = false;
      root.scale.setScalar(10);
      root.traverse((o) => {
        if (o.isMesh) {
          items.push(o);
          o.material = o.material.clone();
        }
      });
      scene.add(root);
    } catch (e) {
      pending = undefined;
      throw e;
    }
  }
  function describe(mesh) {
    if (selected) selected.material.emissive.setHex(0);
    selected = mesh;
    if (mesh) mesh.material.emissive.setHex(0xa84809);
    const type = mesh?.userData.groupID || key;
    const [label, page, copy] = views[type];
    get(".frame-info strong").textContent = mesh?.userData.part || label;
    get(".frame-info span").textContent = copy;
    get("[data-drawing]").href = manual + "#page=" + page;
    get("[data-drawing]").textContent = "BR-" + (page - 330) + " ↗";
    get("[data-parts]").href = type === "pedal" ? pedals : cylinders;
  }
  function fit() {
    const direction = new Vector3(
      1,
      0.33,
      key === "pedal" || key === "linkage" ? -0.58 : 0.49,
    );
    if (reverse) {
      direction.x *= -1;
      direction.z *= -1;
    }
    direction.normalize();
    const right = new Vector3()
      .crossVectors(new Vector3(0, 1, 0), direction)
      .normalize();
    const up = new Vector3().crossVectors(direction, right);
    const extent = new Box3(),
      w = new Vector3(),
      p = new Vector3();
    root.updateMatrixWorld(true);
    for (const o of items)
      if (o.visible) {
        const pos = o.geometry.attributes.position;
        for (let i = 0; i < pos.count; i++) {
          w.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
          extent.expandByPoint(
            p.set(w.dot(right), w.dot(up), w.dot(direction)),
          );
        }
      }
    const center = extent.getCenter(new Vector3()),
      size = extent.getSize(new Vector3());
    height = size.y * 1.29;
    frame(
      right
        .multiplyScalar(center.x)
        .addScaledVector(up, center.y + 0.018 * size.y)
        .addScaledVector(direction, center.z),
      size.x * 1.17,
      direction.multiplyScalar(35),
    );
    draw();
  }
  function pose() {
    for (const o of items) {
      const {
        groupID,
        part,
        spreadMM: [x, y, z],
      } = o.userData;
      o.visible =
        key === "all" ||
        key === groupID ||
        (key === "reservoir" &&
          /^(Feed neck|Reservoir seal|Tank roll pin)/.test(part)) ||
        (key === "master" && /^(Master stud|Master nut)/.test(part)) ||
        (key === "pedal" && groupID === "linkage");
      o.position.set(x, z, -y).multiplyScalar(spread.valueAsNumber / 100000);
    }
    fit();
  }
  function show(k) {
    key = k;
    for (const b of panel.querySelectorAll("[data-show]")) {
      b.classList.toggle("on", b.dataset.show === k);
      b.setAttribute("aria-pressed", String(b.dataset.show === k));
    }
    describe();
    pose();
  }
  function start() {
    side.scrollTop = side.scrollHeight;
    root.visible = true;
    reverse = false;
    spread.value = 0;
    show("all");
  }
  spread.oninput = pose;
  get("[data-zero]").onclick = start;
  get("[data-flip]").onclick = () => {
    reverse = !reverse;
    fit();
  };
  for (const b of panel.querySelectorAll("[data-show]"))
    b.onclick = () => show(b.dataset.show);
  return {
    nav,
    panel,
    load,
    start,
    fit,
    get verticalSpan() {
      return height;
    },
    pick(ray) {
      describe(
        ray.intersectObjects(
          items.filter((o) => o.visible),
          false,
        )[0]?.object,
      );
      draw();
    },
    close() {
      if (root) root.visible = false;
    },
  };
}
