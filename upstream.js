import {
  Group,
  Vector3,
  Mesh,
  SphereGeometry,
  CylinderGeometry,
  MeshBasicMaterial,
  MeshStandardMaterial,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import evidence from "./upstream-report.json";

const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf";
const xyz = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
export function upstreamStudy({ scene, side, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>15</span>Front exhaust";
  side.append(nav);
  const panel = document.createElement("div");
  panel.className = "frame-panel brake-panel epb-panel upstream-panel";
  panel.innerHTML = `<div class="ref-title"><strong>H6 front exhaust</strong><span>Phase 04 · Preview</span></div>
 <div class="ref-row frame-actions"><button data-bank="pair">Both banks</button><button data-bank="LH">Left</button><button data-bank="RH">Right</button><button data-reverse>Reverse</button></div>
 <div class="ref-row frame-actions"><select aria-label="Exhaust detail"><option value="all">Front assembly</option><option value="ports">Cylinder head flanges</option><option value="cats">Catalytic converters</option><option value="sensors">Oxygen sensors</option><option value="merge">Crossover and hanger</option><option value="spring">Spring joint</option><option value="system">Full exhaust layout</option><option value="gap">Tunnel shield clearance</option></select><button data-hide>Lift shields</button></div>
 <label class="ref-row ref-light" data-separate>Split covers<input type="range" min="0" max="100" value="0" aria-label="Separate converter covers"><span>0%</span></label>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-sheet target="_blank" rel="noopener">EX-2 ↗</a><a href="https://bringatrailer.com/listing/2013-subaru-outback-3/" target="_blank" rel="noopener">Photos ↗</a></div><span></span></div>
 <div class="ref-row" style="font-size:13px"><a href="#epb-exhaust" aria-label="Rear exhaust">Rear</a><a href="#linked">Travel</a><a href="./assets/upstream.glb" download>GLB ↓</a><a href="./upstream-sweep.csv" download>Sweep ↓</a><a href="./upstream-materials.csv" download>Materials ↓</a></div>`;
  const $ = (s) => panel.querySelector(s),
    detail = $("select"),
    slide = $("input"),
    root = new Group(),
    items = [],
    surround = [],
    guide = new Group();
  root.visible = false;
  root.scale.setScalar(10);
  scene.add(root);
  root.add(guide);
  const ghost = new MeshStandardMaterial({
    color: 0x6f849b,
    transparent: true,
    opacity: 0.21,
    depthWrite: false,
    roughness: 0.6,
  });
  const gap = evidence.gaps.floorShield;
  const ink = new MeshBasicMaterial({
    color: 0xffda36,
    depthTest: false,
    depthWrite: false,
    transparent: true,
  });
  const [a, b] = gap.points.map(xyz);
  for (const p of [a, b]) {
    const m = new Mesh(new SphereGeometry(0.0018, 16, 12), ink);
    m.position.copy(p);
    m.renderOrder = 18;
    guide.add(m);
  }
  const line = new Mesh(
    new CylinderGeometry(0.00065, 0.00065, a.distanceTo(b), 12),
    ink,
  );
  line.position.lerpVectors(a, b, 0.5);
  line.quaternion.setFromUnitVectors(
    new Vector3(0, 1, 0),
    b.clone().sub(a).normalize(),
  );
  line.renderOrder = 18;
  guide.add(line);
  let ready,
    bank = "pair",
    rev = false,
    bare = false,
    pickName,
    picked,
    span = 8;
  const config = {
    all: [
      [0, 419, 381],
      1.91,
      1.12,
      "Front assembly",
      "Three ports per bank feed two converter sections each. Select a detail or split the covers. Dimensions estimated.",
    ],
    ports: [
      [0, -241, 407],
      0.64,
      0.84,
      "Cylinder head connections",
      "Six fasteners and three port openings per side. Head spacing and contours are estimated.",
    ],
    cats: [
      [0, 397, 392],
      0.55,
      0.73,
      "Four converter sections",
      "The front and rear cases sit under shared upper and lower shields. Split the covers to inspect the cases.",
    ],
    sensors: [
      [0, 402, 418],
      0.57,
      0.78,
      "Oxygen sensors",
      "Front air/fuel sensor and rear oxygen sensor on each bank. Clocking and lead paths estimated.",
    ],
    merge: [
      [0, 951, 356],
      0.61,
      0.54,
      "Right-to-left crossover",
      "The right pipe joins the left at the two-bolt flange. Hanger and transmission mount positions are estimated.",
    ],
    spring: [
      [0, 1216, 334],
      0.27,
      0.24,
      "Spring-loaded outlet",
      "The front assembly meets the rear pipe at a gasket and two spring bolts. Estimated hardware.",
    ],
    system: [
      [0, 1584, 390],
      4.56,
      1.73,
      "Complete exhaust route",
      "From the cylinder head flanges through the rear Y-pipe to both silencers. Estimated geometry.",
    ],
    gap: [
      gap.points[0],
      0.205,
      0.162,
      "Pipe to tunnel shield",
      gap.mm.toFixed(2) +
        " mm estimated cold gap. Yellow marks the closest surfaces. Heat and engine movement need verification.",
    ],
  };
  async function build() {
    const loader = new GLTFLoader();
    const [front, rear, frames] = await Promise.all(
      ["upstream", "epb", "frames"].map((n) =>
        loader.loadAsync("./assets/" + n + ".glb"),
      ),
    );
    for (const o of [...front.scene.children]) {
      const { groupID: g, channel, part } = o.userData;
      const sign =
        part.includes("upper") ||
        part.endsWith("lip 1") ||
        part.endsWith("seat")
          ? 1
          : -1;
      const lift =
        g === "shields" &&
        o.userData.typeID === "converter cover" &&
        !part.includes("support")
          ? sign
          : 0;
      items.push({
        o,
        g,
        channel,
        part,
        lift,
        material: o.material,
        origin: o.position.clone(),
      });
      root.add(o);
    }
    for (const o of [...rear.scene.children, ...frames.scene.children]) {
      if (
        o.userData.groupID !== "exhaust" &&
        !["heat", "heatL", "heatR"].includes(o.userData.part)
      )
        continue;
      surround.push(o);
      root.add(o);
    }
  }
  function load() {
    return (ready ??= build().catch((e) => {
      ready = null;
      throw e;
    }));
  }
  function fit() {
    const [orig, w, h] = config[detail.value],
      center = [...orig],
      single = bank !== "pair";
    if (single)
      center[0] =
        (bank === "LH" ? 1 : -1) *
        ({ all: 180, ports: 232, cats: 151, sensors: 179 }[detail.value] || 0);
    if (single && detail.value === "all")
      center[0] = bank === "LH" ? 130 : -130;
    const flip = rev ? -1 : 1,
      split = Number(slide.value) / 100;
    const dir =
      detail.value === "gap"
        ? [flip, -0.29, 0.21]
        : detail.value === "system"
          ? [0.57, -flip, 0.01]
          : detail.value === "ports"
            ? [0.28, flip, -0.1]
            : [
                0.42 + 0.9 * split,
                -flip,
                detail.value === "all" ? 0.035 : 0.062,
              ];
    span = (single ? h * 0.6 : h) * 10 + split * 2.8;
    frame(
      xyz(center).multiplyScalar(10),
      w * 10,
      new Vector3(...dir).normalize().multiplyScalar(48),
    );
    draw();
  }
  function update(reframe = true) {
    const view = detail.value,
      canSplit = ["cats", "all", "sensors"].includes(view),
      context = view === "system",
      tight = view === "gap";
    guide.visible = tight;
    for (const { o, g, channel, part, lift, material, origin } of items) {
      o.position.copy(origin);
      if (canSplit && !bare)
        o.position.y += lift * Number(slide.value) * 0.00128;
      o.visible = tight
        ? o.userData.occurrence === gap.source
        : !(bare && g === "shields") &&
          (bank === "pair" ||
            channel === bank ||
            (channel === "joint" &&
              (bank === "LH" || part.startsWith("Bank union"))));
      if (!o.visible) continue;
      if (
        view === "all" &&
        bank !== "pair" &&
        channel === "joint" &&
        (g === "hanger" || (bank === "RH" && !part.startsWith("Bank union")))
      )
        o.visible = false;
      if (
        (view === "cats" || view === "ports" || view === "sensors") &&
        channel === "joint"
      )
        o.visible = false;
      if (
        view === "ports" &&
        g !== "header" &&
        g !== "shields" &&
        part !== "Front pipe"
      )
        o.visible = false;
      if (
        view === "ports" &&
        g === "shields" &&
        (!["header cover", "pipe cover"].includes(o.userData.typeID) ||
          /^(Rear |Return )/.test(part))
      )
        o.visible = false;
      const faded =
        (view === "sensors" && g !== "sensors") ||
        (view === "ports" && g !== "header" && g !== "shields");
      o.material = faded ? ghost : material;
    }
    for (const o of surround)
      o.visible = tight
        ? [gap.target, "structure.ub.tunnel"].includes(o.userData.occurrence)
        : context
          ? o.userData.groupID === "exhaust" || !bare
          : view === "spring" && o.userData.groupID === "exhaust";
    $("label").hidden = bare || !canSplit;
    $("label span").textContent = slide.value + "%";
    $("[data-hide]").hidden = tight || view === "spring" || view === "merge";
    $("[data-hide]").textContent = bare ? "Fit shields" : "Lift shields";
    $("[data-reverse]").textContent = rev ? "Return" : "Reverse";
    for (const el of panel.querySelectorAll("[data-bank]")) {
      el.disabled = !["all", "ports", "cats", "sensors"].includes(view);
      el.classList.toggle("on", el.dataset.bank === bank);
      el.setAttribute("aria-pressed", String(el.dataset.bank === bank));
    }
    $(".frame-info strong").textContent = pickName || config[view][3];
    const finish = pickName ? picked.userData.finish.split(/ [|/] /).pop() : "";
    $(".frame-info span").textContent = pickName
      ? finish +
        " · " +
        (picked.material.map
          ? "PBR textures"
          : "Metallic " +
            Math.round(picked.material.metalness * 100) +
            "% · Roughness " +
            Math.round(picked.material.roughness * 100) +
            "%") +
        " · Estimated"
      : config[view][4];
    const page = ["spring", "merge", "ports"].includes(view)
      ? 240
      : context
        ? 238
        : 237;
    $("[data-sheet]").href = manual + "#page=" + page;
    $("[data-sheet]").textContent = "EX-" + (page - 235) + " ↗";
    if (reframe) fit();
    else draw();
  }
  for (const el of panel.querySelectorAll("[data-bank]"))
    el.onclick = () => {
      pickName = null;
      bank = el.dataset.bank;
      update();
    };
  detail.onchange = () => {
    rev = false;
    bare = false;
    bank = "pair";
    slide.value = 0;
    pickName = null;
    update();
  };
  $("[data-hide]").onclick = () => {
    pickName = null;
    bare = !bare;
    slide.value = 0;
    update();
  };
  $("[data-reverse]").onclick = () => {
    rev = !rev;
    update();
  };
  slide.oninput = () => {
    pickName = null;
    update();
  };
  return {
    nav,
    panel,
    fit,
    load,
    get verticalSpan() {
      return span;
    },
    start() {
      root.visible = true;
      side.scrollTop = side.scrollHeight;
      detail.value = "all";
      detail.onchange();
    },
    pick(ray) {
      const hit = ray.intersectObjects(
        items
          .filter(({ o }) => o.visible && o.material !== ghost)
          .map(({ o }) => o),
        false,
      )[0]?.object;
      picked = hit;
      pickName = hit ? hit.userData.part : null;
      update(false);
    },
    close() {
      root.visible = false;
    },
  };
}
