import { Box3, Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import register from "./frame-parts.json";

const zones = {
  all: "Overview",
  front: "Front",
  transmission: "5EAT",
  rear: "Rear",
};
const parts = register.parts;

export function frameStudy({ scene, art, cam, draw, frame, side }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>10</span>Subframes";
  side.append(nav);
  const refs = document.createElement("details");
  refs.innerHTML =
    "<summary>Phase 02 · Structure catalogs</summary><p>Geometry and mounting positions are estimates. Both rear revisions cover February 2010. Installed parts remain unverified.</p>";
  for (const [key, label] of Object.entries({
    front: "Front cradle",
    rear: "Rear suspension",
    engine: "Engine and transmission mounts",
    rack: "Rack and clamps",
  })) {
    const a = document.createElement("a");
    a.href = register.sources[key];
    a.textContent = label + " ↗";
    a.target = "_blank";
    a.rel = "noopener";
    refs.append(a);
  }
  document.querySelector("#detail details").before(refs);
  const panel = document.createElement("div");
  panel.className = "frame-panel";
  panel.innerHTML = `
 <div class="ref-title"><strong>02 · Structure</strong><span>Estimated geometry · E</span></div>
 <div class="ref-row" data-zones></div>
 <div class="ref-row frame-actions">
 <select aria-label="Structural component"><option value="">Select a component</option></select>
 <button data-isolate>Isolate</button><button data-flip>Underside</button>
 </div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a target="_blank" rel="noopener">Catalog ↗</a></div><span></span></div>`;
  const select = panel.querySelector("select"),
    flip = panel.querySelector("[data-flip]"),
    isolate = panel.querySelector("[data-isolate]"),
    info = panel.querySelector(".frame-info");
  let frames,
    request,
    zone = "all",
    id = "",
    isolated = false,
    under = false,
    span = 30;
  const materials = new Map();
  const buttons = [],
    labels = [];
  for (const [key, title] of Object.entries(zones)) {
    const b = document.createElement("button");
    b.textContent = title;
    b.onclick = () => show(key);
    buttons.push([b, key]);
    panel.querySelector("[data-zones]").append(b);
    if (key === "all") continue;
    const tag = document.createElement("button");
    tag.className = "frame-tag";
    tag.textContent = title + " ↗";
    tag.hidden = true;
    tag.onclick = () => show(key);
    art.append(tag);
    labels.push([tag, key, new Box3()]);
  }
  for (const [key, part] of Object.entries(parts))
    select.add(new window.Option(part.name, key));
  select.onchange = () => show(parts[select.value]?.zone || zone, select.value);
  flip.onclick = () => {
    under = !under;
    update();
  };
  isolate.onclick = () => {
    isolated = !isolated;
    update();
  };
  function show(next, key = "") {
    zone = next;
    id = key;
    isolated = false;
    update();
  }
  function highlight(mat) {
    if (!materials.has(mat)) {
      const lit = mat.clone();
      lit.emissive.setHex(0xff781d);
      lit.emissiveIntensity = 0.29;
      materials.set(mat, lit);
    }
    return materials.get(mat);
  }
  function update() {
    for (const [b, key] of buttons) b.classList.toggle("on", key === zone);
    flip.classList.toggle("on", under);
    flip.setAttribute("aria-pressed", String(under));
    flip.textContent = under ? "Top side" : "Underside";
    isolate.disabled = !id;
    isolate.textContent = isolated ? "Restore" : "Isolate";
    isolate.classList.toggle("on", isolated);
    select.value = id;
    const part = parts[id];
    const guide = {
      all: [
        "Front cradle to rear subframe",
        "Pick a zone or tap a part to inspect its catalog reference.",
      ],
      front: [
        "Front cradle · EZ36D",
        "The steering rack is separate until its position is measured.",
      ],
      rear: ["Rear subframe · Revision open", parts.rear.note],
      transmission: [
        "5EAT support",
        "Select the crossmember or rubber mount to inspect it.",
      ],
    }[zone];
    info.querySelector("strong").textContent = part?.reference || guide[0];
    info.querySelector("span").textContent = part?.note || guide[1];
    const link = info.querySelector("a");
    link.hidden = !part;
    if (part) link.href = register.sources[part.source];
    for (const m of frames.children) {
      const picked = m.userData.part === id;
      m.visible = isolated
        ? picked
        : zone === "all" || m.userData.layer === zone;
      const base = original.get(m);
      m.material = picked && !isolated ? highlight(base) : base;
    }
    fit();
  }
  const original = new Map();
  function fit() {
    const box = new Box3();
    frames.updateMatrixWorld();
    for (const m of frames.children) if (m.visible) box.expandByObject(m);
    const center = box.getCenter(new Vector3());
    const size = box.getSize(new Vector3());
    const overview = zone === "all";
    const wide = art.clientWidth > art.clientHeight * 0.86;
    const sign = under ? -1 : 1;
    const axis = overview
      ? wide
        ? [44, sign * 65, 11]
        : [7, sign * 76, 44]
      : [23, sign * 46, 50];
    // Fit the projected bounds, allowing space for orbiting and the zone shortcuts.
    const dir = new Vector3(...axis).normalize();
    const right = new Vector3().crossVectors(cam.up, dir).normalize();
    const up = new Vector3().crossVectors(dir, right);
    const extent = (a) =>
      size.x * Math.abs(a.x) + size.y * Math.abs(a.y) + size.z * Math.abs(a.z);
    span = extent(up) * (overview ? 1.26 : 1.18) + 0.6;
    frame(center, extent(right) * 1.16 + 0.7, new Vector3(...axis));
    draw();
  }
  return {
    nav,
    panel,
    fit,
    get verticalSpan() {
      return span;
    },
    async load() {
      if (frames) return;
      request ??= new GLTFLoader()
        .loadAsync("./assets/frames.glb")
        .catch((error) => {
          request = null;
          throw error;
        });
      const glb = await request;
      if (frames) return;
      frames = glb.scene;
      frames.visible = false;
      frames.scale.setScalar(10);
      scene.add(frames);
      frames.updateMatrixWorld();
      for (const m of frames.children) {
        original.set(m, m.material);
        labels.find(([, key]) => key === m.userData.layer)[2].expandByObject(m);
      }
    },
    start() {
      frames.visible = true;
      under = false;
      show("all");
    },
    close() {
      if (frames) frames.visible = false;
      nav.classList.remove("active");
      for (const [tag] of labels) tag.hidden = true;
    },
    labels() {
      const canvas = art.querySelector("canvas");
      const placed = [];
      for (const [tag, , box] of labels) {
        tag.hidden = true;
        if (zone !== "all") continue;
        const screen = new Box3();
        for (const x of [box.min.x, box.max.x])
          for (const y of [box.min.y, box.max.y])
            for (const z of [box.min.z, box.max.z]) {
              const point = new Vector3(x, y, z).project(cam);
              screen.expandByPoint(
                new Vector3(
                  ((point.x + 1) * canvas.clientWidth) / 2,
                  ((1 - point.y) * canvas.clientHeight) / 2,
                  0,
                ),
              );
            }
        const center = screen.getCenter(new Vector3());
        const wide = canvas.clientWidth > canvas.clientHeight;
        const x = wide ? center.x : screen.max.x + 36;
        const y = wide ? screen.max.y + 20 : center.y;
        if (
          x < 33 ||
          x > canvas.clientWidth - 33 ||
          y < 56 ||
          y > canvas.clientHeight - 15 ||
          placed.some(([a, b]) => Math.abs(a - x) < 69 && Math.abs(b - y) < 32)
        )
          continue;
        placed.push([x, y]);
        tag.hidden = false;
        tag.style.left = x + "px";
        tag.style.top = y + "px";
      }
    },
    pick(ray) {
      const hit = ray.intersectObjects(
        frames.children.filter((m) => m.visible),
        false,
      )[0];
      if (hit) show(hit.object.userData.layer, hit.object.userData.part);
    },
  };
}
