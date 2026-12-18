import grid from "./factory-grid.json";
import { Box3, Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import register from "./frame-parts.json";

const zones = {
  all: "Overview",
  front: "Front",
  transmission: "5EAT",
  floor: "Floor",
  rear: "Rear",
};
const parts = register.parts;

export function frameStudy({ scene, art, cam, draw, frame, side }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>10</span>Subframes";
  side.append(nav);
  const refs = document.createElement("details");
  refs.innerHTML =
    "<summary>Phase Underbody catalogs</summary><p>Geometry and mounting positions are estimates. Both rear revisions cover February 2010. Installed parts remain unverified.</p>";
  for (const [key, label] of Object.entries({
    covers: "Under covers and heat shields",
    repair: "Body reference points · BS-63–87",
    shield: "Rear shield installation · EI-165",
    body: "Floor panels, frames and brackets",
    photo: "Front cover photo",
    rearPhoto: "Rear cradle photo (2013)",
    front: "Front cradle",
    rear: "Rear suspension",
    engine: "Engine and transmission mounts",
    rack: "Rack and clamps",
  })) {
    const a = document.createElement("a");
    a.href = register.sources[key];
    a.textContent = label;
    a.target = "_blank";
    a.rel = "noopener";
    refs.append(a);
  }
  document.querySelector("#detail details").before(refs);
  const panel = document.createElement("div");
  panel.className = "frame-panel";
  panel.innerHTML = `
 <div class="ref-title"><strong>Structure</strong><select aria-label="Factory dimensions" data-bs><option value="">Factory dimensions</option></select></div>
 <div class="ref-row" data-zones></div>
 <div class="ref-row frame-actions">
 <select aria-label="Structural component"><option value="">Select a component</option></select>
 <button data-isolate>Isolate</button><button data-flip>Underside</button>
 </div>
 <div class="ref-row frame-actions">
 <select aria-label="Visible layers" data-layer><option value="all">All layers</option><option value="shields">Covers only</option><option value="core">Hide covers</option><option value="brackets">Brackets only</option><option value="frames">Subframes only</option></select>
 <button data-points>Mounts</button>
 <select aria-label="Mounting point" data-site hidden></select>
 </div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a target="_blank" rel="noopener" data-photo>Photo</a><a target="_blank" rel="noopener" data-catalog>Catalog</a></div><span></span></div>`;
  const select = panel.querySelector(".frame-actions select"),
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
  const layer = panel.querySelector("[data-layer]"),
    points = panel.querySelector("[data-points]"),
    site = panel.querySelector("[data-site]");
  const factory = panel.querySelector("[data-bs]");
  const ruler = document.createElement("div");
  ruler.className = "span-rule";
  ruler.hidden = true;
  art.append(ruler);
  const badge = document.createElement("span");
  badge.className = "span-value";
  badge.hidden = true;
  art.append(badge);
  for (const [number, pair] of Object.entries(grid.pairs).sort(
    (a, b) => a[1].station - b[1].station,
  ))
    factory.add(new window.Option("BS " + number + " · " + pair.label, number));
  factory.onchange = () => {
    marking = false;
    layer.value = "all";
    zone = "all";
    id = "";
    isolated = false;
    update();
  };
  function pairReadout() {
    const pair = grid.pairs[factory.value];
    if (!pair) return;
    const [a, b] = shown.map((p) => p.p);
    const width = Math.round(a.distanceTo(b) * 100);
    const title = info.querySelector("strong");
    title.textContent = width + " mm modeled · " + pair.width + " mm factory";
    const link = info.querySelector("[data-catalog]");
    link.hidden = false;
    link.textContent = "BS-" + pair.page;
    link.href = grid.source + "#page=" + pair.page;
    info.querySelector("[data-photo]").hidden = true;
    info.querySelector("span").textContent =
      pair.station +
      " mm aft of BS 72 · " +
      pair.height +
      " mm relative to sill. Ground and axle alignment estimated.";
    badge.textContent = "BS " + factory.value + " · " + pair.width + " mm";
  }
  const pins = [],
    shown = [];
  let marking = false;
  const layersMatch = (key, mode = layer.value) => {
    const kind = parts[key].layer || "frames";
    return (
      mode === "all" || kind === mode || (mode === "core" && kind !== "shields")
    );
  };
  function available(region, mode) {
    return Object.entries(parts).some(
      ([key, p]) =>
        (region === "all" || p.zone === region) && layersMatch(key, mode),
    );
  }
  layer.onchange = () => show(available(zone, layer.value) ? zone : "all");
  points.onclick = () => {
    factory.value = "";
    marking = !marking;
    update();
  };
  site.onchange = () => {
    describe();
    draw();
  };
  function addPin(m) {
    const { part, anchorMM, mountType } = m.userData;
    const [x, y, z] = anchorMM;
    const p = new Vector3(x, z, -y).multiplyScalar(0.01);
    const tag = document.createElement("button");
    tag.className = "mount-pin";
    tag.hidden = true;
    const label =
      parts[part].name +
      " · " +
      (mountType || "axis") +
      " " +
      (pins.filter(
        (t) =>
          t.m.userData.part === part && t.m.userData.mountType === mountType,
      ).length +
        1);
    tag.title = label;
    tag.setAttribute("aria-label", label);
    const key = m.userData.occurrence;
    tag.onclick = () => {
      if (factory.value) {
        factory.value = "";
        marking = true;
        update();
      }
      site.value = key;
      describe();
      draw();
    };
    art.append(tag);
    pins.push({ m, p, tag, label, key });
  }
  function describe() {
    if (!marking || !shown.length) return;
    const selected = shown.find((t) => t.key === site.value) || shown[0];
    const { part, anchorMM } = selected.m.userData;
    const [x, y, z] = anchorMM.map(Math.round);
    info.querySelector("strong").textContent = selected.label;
    info.querySelector("span").textContent =
      "Estimated mm · X " +
      x +
      " · Y " +
      y +
      " · Z " +
      z +
      " · Origin below front axle. +X left, +Y rear, +Z up.";
    links(parts[part]);
  }
  function links(part) {
    const link = info.querySelector("[data-catalog]"),
      photo = info.querySelector("[data-photo]");
    link.textContent = "Catalog";
    link.hidden = !part;
    photo.hidden = !part?.photo;
    if (part) link.href = register.sources[part.source];
    if (part?.photo) photo.href = register.sources[part.photo];
  }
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
    tag.textContent = title;
    tag.setAttribute("aria-label", "Focus " + title);
    tag.hidden = true;
    tag.onclick = () => show(key);
    art.append(tag);
    labels.push([tag, key, new Box3()]);
  }
  for (const [region, title] of Object.entries(zones)) {
    if (region === "all") continue;
    const group = document.createElement("optgroup");
    group.label = title;
    for (const [key, part] of Object.entries(parts))
      if (part.zone === region) group.append(new window.Option(part.name, key));
    select.append(group);
  }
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
    if ((key && !layersMatch(key)) || !available(next, layer.value))
      layer.value = "all";
    factory.value = "";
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
        "Underbody · Estimated geometry",
        "Pick a zone or tap a part to inspect its catalog reference.",
      ],
      floor: [
        "Floor and shields",
        "Inspect the side covers, rear rails and spare wheel well.",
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
    links(part);
    for (const [tag, , box] of labels) box.makeEmpty();
    for (const m of frames.children) {
      const picked = m.userData.part === id;
      m.visible = isolated
        ? picked
        : (zone === "all" || m.userData.layer === zone) &&
          layersMatch(m.userData.part);
      if (m.visible && zone === "all")
        labels.find(([, key]) => key === m.userData.layer)[2].expandByObject(m);
      const base = original.get(m);
      m.material = picked && !isolated ? highlight(base) : base;
    }
    shown.length = 0;
    for (const pin of pins) {
      pin.tag.hidden = true;
      if (
        factory.value
          ? String(pin.m.userData.bsPoint) === factory.value
          : pin.m.visible && (!id || pin.m.userData.part === id)
      )
        shown.push(pin);
    }
    points.disabled = !shown.length;
    points.classList.toggle("on", marking && !!shown.length);
    points.setAttribute("aria-pressed", String(marking && !!shown.length));
    points.textContent = factory.value
      ? "All mounts"
      : "Mounts (" + shown.length + ")";
    const old = site.value;
    site.hidden = !marking || !shown.length;
    site.replaceChildren(
      ...shown.map((p, i) => new window.Option(i + 1 + " · " + p.label, p.key)),
    );
    if (shown.some((p) => p.key === old)) site.value = old;
    describe();
    pairReadout();
    fit();
  }
  const original = new Map();
  function fit() {
    const box = new Box3();
    frames.updateMatrixWorld();
    for (const m of frames.children) if (m.visible) box.expandByObject(m);
    const center = box.getCenter(new Vector3());
    const size = box.getSize(new Vector3());
    const overview =
      zone === "all" ||
      (zone === "floor" && (!isolated || id === "aftRail" || id === "sill"));
    const wide = art.clientWidth > art.clientHeight * 0.86;
    const sign = under ? -1 : 1;
    const axis = overview
      ? wide
        ? [44, sign * 86, 6]
        : [5, sign * 94, 38]
      : [14, sign * 69, 40];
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
    get meshes() {
      return frames.children;
    },
    async engineSupports(ids) {
      await this.load();
      return frames.children
        .filter(
          (m) =>
            m.userData.occurrence.startsWith("structure.ub.apron") ||
            ids.has(m.userData.occurrence) ||
            ["mount", "h6", "cross"].includes(m.userData.part) ||
            m.userData.occurrence.startsWith("structure.bow") ||
            /structure\.(LH|RH)\.transmission/.test(m.userData.occurrence),
        )
        .map((m) => {
          const copy = m.clone();
          copy.material = original.get(m);
          return copy;
        });
    },
    async upperSeats() {
      await this.load();
      return frames.children
        .filter((m) =>
          /\.(cupTop|turret|strutSeat[012]|rearDamper|rearCrown|rearSeat)$/.test(
            m.userData.occurrence,
          ),
        )
        .map((m) => {
          const copy = m.clone();
          copy.material = original.get(m);
          return copy;
        });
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
        if (m.userData.anchorMM) addPin(m);
      }
    },
    start(underside = false, bs = false) {
      frames.visible = true;
      under = underside;
      marking = false;
      layer.value = "all";
      show("all");
      if (bs) {
        factory.value = "78";
        factory.onchange();
      }
    },
    close() {
      ruler.hidden = badge.hidden = true;
      factory.value = "";
      if (frames) frames.visible = false;
      for (const { tag } of pins) tag.hidden = true;
      nav.classList.remove("active");
      for (const [tag] of labels) tag.hidden = true;
    },
    labels() {
      const canvas = art.querySelector("canvas");
      const placed = [];
      ruler.hidden = badge.hidden = true;
      if (factory.value && shown.length === 2) {
        const ends = shown.map(({ p }) => {
          const v = p.clone().project(cam);
          return [
            ((1 + v.x) * canvas.clientWidth) / 2,
            ((1 - v.y) * canvas.clientHeight) / 2,
          ];
        });
        const [[x, y], [u, v]] = ends;
        ruler.hidden = badge.hidden = false;
        Object.assign(ruler.style, {
          left: x + "px",
          top: y + "px",
          width: Math.hypot(u - x, v - y) + "px",
          transform: "rotate(" + Math.atan2(v - y, u - x) + "rad)",
        });
        Object.assign(badge.style, {
          left: (u + x) / 2 + "px",
          top:
            (Math.abs(v - y) < 60
              ? Math.max(v, y) + 50 < canvas.clientHeight
                ? Math.max(v, y) + 31
                : Math.min(v, y) - 31
              : (v + y) / 2) + "px",
        });
      }
      if (marking || factory.value) {
        for (const pin of shown) {
          const { tag, p, key } = pin;
          const selected = !!factory.value || key === site.value;
          const v = p.clone().project(cam);
          const x = ((1 + v.x) * canvas.clientWidth) / 2,
            y = ((1 - v.y) * canvas.clientHeight) / 2;
          tag.hidden =
            x < 8 ||
            y < 8 ||
            x > canvas.clientWidth - 8 ||
            y > canvas.clientHeight - 8;
          tag.classList.toggle("current", selected);
          tag.style.left = x + "px";
          tag.style.top = y + "px";
        }
      }
      const projected = [];
      for (const [tag, , box] of labels) {
        tag.hidden = true;
        if (
          zone !== "all" ||
          factory.value ||
          (marking && shown.length) ||
          box.isEmpty()
        )
          continue;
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
        projected.push([tag, screen]);
      }
      const edge = projected.reduce((v, [, b]) => v.max(b.max), new Vector3());
      for (const [tag, screen] of projected) {
        const center = screen.getCenter(new Vector3());
        const wide = canvas.clientWidth > canvas.clientHeight;
        const x = wide ? center.x : edge.x + 36;
        const y = wide ? edge.y + 20 : center.y;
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
