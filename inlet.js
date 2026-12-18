import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Vector3, Box3 } from "three";
import catalog from "./parts.json";
import guides from "./guides.json";

// Offsets are illustrative exploded-view travel in meters, never service dimensions.
const items = {
  elbow: [
    "Inlet elbow",
    [0, 0.041, 0],
    "Joint 4 · The flange sits over the inlet bore.",
  ],
  seal: [
    "O-ring",
    [0, 0.02, 0],
    "Seal 3 · Fits around the elbow stem inside the bore.",
  ],
  bolt: [
    "Retaining bolt",
    [0, 0.097, 0],
    "T2 · Listed with the washer as one assembly.",
  ],
  washer: [
    "Washer",
    [0, 0.06, 0],
    "Sits beneath the bolt head. Sold with the bolt.",
  ],
  hose: [
    "Suction hose",
    [-0.046, 0, 0],
    "Feed from the reservoir. The route is approximate.",
  ],
  clamp: [
    "Inlet clamp",
    [-0.046, 0, 0],
    "Pump end · Clamp geometry is illustrative.",
  ],
  "tank-clamp": [
    "Reservoir clamp",
    [-0.046, 0, 0],
    "Tank end · Clamp geometry is illustrative.",
  ],
  seat: [
    "Inlet seat",
    [0, 0, 0],
    "Pump housing detail. Bore depth is unverified.",
  ],
};
const key = "outback:inlet:inspection:v1";
export function inletViewer({ scene, art, objects, tank, frame, draw, back }) {
  let root,
    loading,
    active = false,
    selected = "elbow",
    isolated = false,
    amount = 1;
  const parts = new Map(),
    removed = new Set();
  const panel = document.createElement("div");
  panel.id = "inlet";
  panel.hidden = true;
  panel.innerHTML = `
  <div class="in-head"><strong>Pump inlet</strong><span>Free inspection · Estimated</span><button data-back>Back to pump</button></div>
  <div class="in-row"><select aria-label="Inlet part"></select><button data-hide></button><button data-isolate></button><button data-reset>Reset</button></div>
  <label>Assembled<input type="range" aria-label="Exploded distance" min="0" max="100" value="100">Exploded</label>
  <div class="in-note" aria-live="polite"></div>
  <div class="in-links"><a data-sku target="_blank" rel="noopener"></a><a data-diagram target="_blank" rel="noopener">H6 diagram</a><span data-count></span></div>`;
  art.append(panel);
  const get = (s) => panel.querySelector(s),
    list = get("select"),
    slider = get("input");
  get("[data-diagram]").href = guides[3][6][0][1];
  for (const [id, [name]] of Object.entries(items)) {
    let opt = document.createElement("option");
    opt.value = id;
    opt.textContent = name;
    list.append(opt);
  }
  let persisted = true;
  try {
    const saved = JSON.parse(window.localStorage.getItem(key));
    if (
      saved &&
      Object.hasOwn(items, saved.selected) &&
      Array.isArray(saved.removed)
    ) {
      selected = saved.selected;
      for (const id of saved.removed)
        if (Object.hasOwn(items, id)) removed.add(id);
      if (Number.isFinite(saved.amount))
        amount = Math.max(0, Math.min(1, saved.amount));
    }
  } catch {
    persisted = false;
  }
  function update(reframe = false) {
    if (!active) return;
    for (const m of tank)
      m.visible =
        !isolated && amount === 0 && ["tank-clamp", "hose"].includes(selected);
    for (const [id, { mesh, origin }] of parts) {
      mesh.visible = !removed.has(id) && (!isolated || id === selected);
      mesh.position
        .copy(origin)
        .addScaledVector(new Vector3(...items[id][1]), amount);
      mesh.material.emissive.setHex(id === selected ? 0xb54c09 : 0);
    }
    for (const m of root.children)
      if (!m.userData.occurrence?.startsWith("ps.inlet."))
        m.visible = !isolated;
    list.value = selected;
    slider.value = amount * 100;
    const off = removed.has(selected);
    get("[data-hide]").textContent = off ? "Restore" : "Remove";
    get("[data-isolate]").textContent = isolated ? "Show all" : "Isolate";
    get("[data-isolate]").disabled = off;
    get(".in-note").textContent = items[selected][2];
    const sku = parts.get(selected).mesh.userData.sku;
    const row = catalog.find((r) => r[2] === sku);
    const link = get("[data-sku]");
    link.hidden = !row;
    if (row) {
      link.textContent = "Part " + sku;
      link.href = row[4];
    }
    try {
      window.localStorage.setItem(
        key,
        JSON.stringify({ selected, removed: [...removed], amount }),
      );
      persisted = true;
    } catch {
      persisted = false;
    }
    get("[data-count]").textContent =
      removed.size + " removed · " + (persisted ? "Saved locally" : "Unsaved");
    if (reframe) fit();
    draw();
  }
  function fit() {
    let center = new Vector3(-2.69, 3.01, 2.4),
      span = 2.87;
    if (["hose", "tank-clamp"].includes(selected)) {
      center.set(-3.55, 2.39, 1.88);
      span = 4.4;
    }
    if (isolated) {
      const bounds = new Box3().setFromObject(parts.get(selected).mesh);
      center = bounds.getCenter(new Vector3());
      span = Math.max(0.45, bounds.getSize(new Vector3()).length() * 1.45);
    }
    frame(center, span);
  }
  function choose(id) {
    selected = id;
    if (removed.has(id)) isolated = false;
    update(true);
  }
  list.onchange = () => choose(list.value);
  slider.oninput = () => {
    amount = slider.value / 100;
    update(isolated);
  };
  get("[data-hide]").onclick = () => {
    if (!removed.delete(selected)) removed.add(selected);
    isolated = false;
    update(true);
  };
  get("[data-isolate]").onclick = () => {
    isolated = !isolated;
    update(true);
  };
  get("[data-reset]").onclick = () => {
    removed.clear();
    isolated = false;
    amount = 0;
    selected = "elbow";
    update(true);
  };
  get("[data-back]").onclick = back;
  async function open(button) {
    button.disabled = true;
    button.textContent = "Loading inlet…";
    try {
      loading ??= new GLTFLoader().loadAsync("./assets/inlet.glb");
      const asset = await loading;
      if (!button.isConnected) return;
      if (!root) {
        for (const obj of asset.scene.children) {
          const id = obj.userData.occurrence?.split("ps.inlet.")[1];
          if (!Object.hasOwn(items, id)) continue;
          obj.material = obj.material.clone();
          parts.set(id, { mesh: obj, origin: obj.position.clone() });
        }
        if (parts.size !== Object.keys(items).length)
          throw Error("Missing inlet component");
        root = asset.scene;
        root.scale.setScalar(10);
        scene.add(root);
      }
      objects.forEach((m) => (m.visible = false));
      active = true;
      isolated = false;
      root.visible = true;
      art.classList.add("inspecting");
      panel.hidden = false;
      update(true);
    } catch (error) {
      console.error(error);
      loading = undefined;
      button.disabled = false;
      button.textContent = "Retry inlet";
    }
  }
  return {
    open,
    fit,
    get active() {
      return active;
    },
    close() {
      active = false;
      panel.hidden = true;
      art.classList.remove("inspecting");
      if (root) root.visible = false;
    },
    pick(ray) {
      const hit = ray.intersectObjects(
        root.children.filter((o) => o.visible),
      )[0];
      const id = hit?.object.userData.occurrence?.split("ps.inlet.")[1];
      if (Object.hasOwn(items, id)) {
        selected = id;
        update();
      }
    },
  };
}
