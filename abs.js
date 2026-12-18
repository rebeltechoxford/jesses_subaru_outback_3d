import { pose as transform } from "./travel.js";
import {
  Group,
  Vector3,
  Matrix4,
  MeshStandardMaterial,
  BufferGeometry,
  Float32BufferAttribute,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import study from "./abs-index.json";
import report from "./abs-report.json";
import motion from "./linked-report.json";
const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf";
const catalog =
  "https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/";
const xyz = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
const channels = {
  primary: "Primary inlet",
  secondary: "Secondary inlet",
  FL: "Front left",
  FR: "Front right",
  RL: "Rear left",
  RR: "Rear right",
};
const colors = {
  primary: 0xffbe51,
  secondary: 0xbc8aff,
  FL: 0x0ca9ac,
  FR: 0xec662d,
  RL: 0x3d84ed,
  RR: 0xd93b61,
};
export function span(mesh, coords, desc, idx) {
  const [offset, count, radius] = desc;
  const path = [];
  for (let j = 0; j < count; j++) {
    const at = offset + 3 * (count * idx + j);
    path.push(xyz(coords.subarray(at, at + 3)));
  }
  const N = 12;
  if (!mesh.geometry.userData.flex) {
    const g = new BufferGeometry(),
      ids = [];
    for (let j = 0; j < count - 1; j++)
      for (let k = 0; k < N; k++) {
        const a = j * N + k,
          b = j * N + ((k + 1) % N);
        ids.push(a, b, a + N, b, b + N, a + N);
      }
    const q = (count - 1) * N;
    for (let i = 1; i < N - 1; i++) ids.push(0, i + 1, i, q, q + i, q + i + 1);
    g.setIndex(ids);
    g.setAttribute(
      "position",
      new Float32BufferAttribute(new Float32Array(3 * N * count), 3),
    );
    g.userData.flex = true;
    mesh.geometry = g;
  }
  const g = mesh.geometry,
    pos = g.attributes.position;
  const d = path.slice(1).map((p, i) => p.clone().sub(path[i]).normalize());
  let u, prev;
  for (let j = 0; j < count; j++) {
    const t =
      j === 0
        ? d[0]
        : j === count - 1
          ? d.at(-1)
          : d[j - 1].clone().add(d[j]).normalize();
    if (j === 0) {
      const axes = [
        new Vector3(1, 0, 0),
        new Vector3(0, 0, -1),
        new Vector3(0, 1, 0),
      ];
      const axis = axes.sort(
        (a, b) => Math.abs(a.dot(t)) - Math.abs(b.dot(t)),
      )[0];
      u = new Vector3().crossVectors(t, axis).normalize();
    } else
      u.addScaledVector(
        prev.clone().add(t),
        -u.dot(t) / (1 + prev.dot(t)),
      ).normalize();
    const v = new Vector3().crossVectors(t, u);
    for (let k = 0; k < N; k++) {
      const a = (k * 2 * Math.PI) / N;
      const p = path[j]
        .clone()
        .addScaledVector(u, radius * 0.001 * Math.cos(a))
        .addScaledVector(v, radius * 0.001 * Math.sin(a));
      pos.setXYZ(j * N + k, p.x, p.y, p.z);
    }
    prev = t;
  }
  pos.needsUpdate = true;
  g.computeVertexNormals();
  g.computeBoundingSphere();
}
export function absStudy({ side, scene, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>13</span>ABS &amp; brake lines";
  side.append(nav);
  const panel = document.createElement("div");
  panel.className = "frame-panel brake-panel abs-panel";
  panel.innerHTML = `<div class="ref-title"><strong>ABS &amp; brake lines</strong><span>Phase 04 · Preview</span></div>
 <div class="ref-row"><button data-view="unit">VDC unit</button><button data-view="all">All lines</button><button data-view="front">Front</button><button data-view="rear">Rear</button></div>
 <div class="ref-row frame-actions"><select aria-label="Brake circuit"></select><button data-color>Finish</button><button data-context>Hide hardware</button></div>
 <div class="ref-row frame-actions" data-motion hidden><label class="ref-light">Steer<input style="accent-color:#ffa14d;width:85px" type="range" min="-32" max="32" value="0" aria-label="Steering wheel angle"><output></output></label><select aria-label="Hub travel"></select><button data-min>Closest</button></div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-sheet target="_blank" rel="noopener"></a><a data-oe target="_blank" rel="noopener">Parts ↗</a></div><span></span></div>
 <div class="ref-row" style="font-size:13px"><a href="#brake-control">Pedal</a><a href="#epb">Parking</a><a href="#linked">Travel</a><a href="./assets/abs.glb" download>GLB ↓</a><a href="./abs-sweep.csv" download>Sweep ↓</a></div>`;
  const get = (s) => panel.querySelector(s),
    select = get("select"),
    turn = get("input"),
    travel = get("[aria-label='Hub travel']");
  const refs = document.createElement("details");
  refs.innerHTML =
    "<summary>ABS / VDC and hydraulic lines</summary><p>Approximate vehicle placement. The six VDC ports follow VDC-5. Sensor gaps and routing need physical verification.</p>";
  for (const [title, url] of [
    ...[
      [216, "VDC-2 · Sensor gaps"],
      [217, "VDC-3 · Encoders"],
      [219, "VDC-5 · Port assignments"],
      [234, "VDC-20 · Front lead"],
      [236, "VDC-22 · Rear lead"],
      [337, "BR-7 · Front pipes"],
      [338, "BR-8 · Rear pipes"],
      [366, "BR-36 · Flexible hoses"],
    ].map(([n, t]) => [t, manual + "#page=" + n]),
    ["Hydraulic unit photo", "https://www.ebay.com/itm/166478516677"],
    [
      "Front sensor photo",
      "https://www.subarupartsdeal.com/parts/subaru-sensor-assembly-abs-front~27540aj01a.html",
    ],
    [
      "Rear sensor photo",
      "https://www.subarupartsdeal.com/parts/subaru-sen-sub-ay-rr-lh~27540aj05a.html",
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
  const root = new Group();
  root.scale.setScalar(10);
  root.visible = false;
  scene.add(root);
  const items = [],
    gear = [];
  const contextMat = new MeshStandardMaterial({
    color: 0x74879c,
    roughness: 0.51,
    metalness: 0.3,
    transparent: true,
    opacity: 0.27,
    depthWrite: false,
  });
  const dim = contextMat.clone();
  dim.opacity = 0.14;
  let coords, ready, view, key, hardware, color, height, tip, channel;
  const loader = new GLTFLoader();
  async function build() {
    const [abs, controls, stock, variant, binary] = await Promise.all([
      ...["abs", "brake-control", "suspension", "motion"].map((n) =>
        loader.loadAsync("./assets/" + n + ".glb"),
      ),
      fetch("./assets/abs-travel.bin").then((r) => {
        if (!r.ok) throw Error("Routing data unavailable");
        return r.arrayBuffer();
      }),
    ]);
    coords = new Float32Array(binary);
    for (const o of [...abs.scene.children]) {
      const { typeID, channel } = o.userData;
      const c =
        typeID === "lead"
          ? 0x009fb9
          : typeID === "hose"
            ? 0xf06306
            : colors[channel];
      const bright = c
        ? new MeshStandardMaterial({
            color: c,
            emissive: c,
            emissiveIntensity: 0.12,
            roughness: 0.4,
            metalness: 0.22,
          })
        : null;
      items.push({ o, base: o.material, bright });
      if (o.userData.part === "Brake pipe") {
        // A capped detail segment keeps the full car's return bends out of the port close-up.
        const p = study.ports[channel],
          top = !["RR", "RL"].includes(channel);
        const points = [
          ...p,
          p[0],
          p[1] - (top ? 0 : 79),
          p[2] + (top ? 32 : 0),
        ];
        const detail = { geometry: new BufferGeometry() };
        span(detail, new Float32Array(points), [0, 2, 2.375], 0);
        items.at(-1).pipe = [o.geometry, detail.geometry];
      }
      root.add(o);
    }
    controls.scene.position.copy(xyz(study.master));
    root.add(controls.scene);
    controls.scene.traverse((o) => {
      if (o.isMesh) gear.push({ o, id: "master", base: o.material });
    });
    const all = new Map(
      [...stock.scene.children, ...variant.scene.children].map((o) => [
        o.userData.occurrence,
        o,
      ]),
    );
    for (const id of ["FL", "FR", "RL", "RR"]) {
      const data = motion[id[1] + "H"][id[0] === "F" ? "front" : "rear"];
      for (const [n, role] of Object.entries(data.groups)) {
        const o = all.get(n);
        if (
          !o ||
          !n.includes("." + id[1] + "H.") ||
          ![
            "caliper",
            "pads",
            "knuckle",
            "damper",
            "bearing",
            "rotor",
            "hub",
            "rearLinks",
          ].includes(o.userData.part)
        )
          continue;
        o.updateMatrix();
        o.matrixAutoUpdate = false;
        root.add(o);
        gear.push({ o, id, role, base: o.matrix.clone() });
      }
    }
  }
  function load() {
    return (ready ??= build().catch((e) => {
      ready = null;
      throw e;
    }));
  }
  function present(name, copy, page) {
    get(".frame-info strong").textContent = tip || name;
    get(".frame-info span").textContent = copy;
    get("[data-sheet]").href = manual + "#page=" + page;
    get("[data-sheet]").textContent =
      (page < 300 ? "VDC-" + (page - 214) : "BR-" + (page - 330)) + " ↗";
    get("[data-oe]").href =
      catalog +
      (page < 300 ? "antilock_brake_system" : "brake_piping") +
      ".html";
  }
  function fit() {
    const front = view === "front",
      s = channel?.endsWith("R") ? -1 : 1;
    const [center, width, h, angle] =
      view === "unit"
        ? [
            [study.block[0], study.block[1], study.block[2] - 28],
            0.38,
            0.35,
            [-0.47, 0.77, 1],
          ]
        : view === "all"
          ? [[0, 1320, 568], 4.27, 2.02, [0.62, 1, 0.16]]
          : front
            ? [[610 * s, 0, 478], 0.76, 0.76, [-1 * s, 0.28, 0.67]]
            : [[575 * s, 2760, 458], 0.85, 0.68, [-1 * s, 0.32, -0.6]];
    height = h * 10;
    frame(
      xyz(center).multiplyScalar(10),
      width * 10,
      new Vector3(...angle).normalize().multiplyScalar(48),
    );
    draw();
  }
  function update(reframe = false) {
    channel = select.value;
    const front = view === "front",
      corner = front || view === "rear";
    const side = channel[1] + "H",
      sample = corner ? motion[side][view].samples : null;
    const index = corner
      ? sample.findIndex((s) => s.z === +travel.value && s.tick === +turn.value)
      : 0;
    const chosen = sample?.[index];
    const mat = { fixed: new Matrix4() };
    for (const [k, row] of Object.entries(chosen?.transforms || {}))
      mat[k] = transform(row);
    for (const { o, base, bright, pipe } of items) {
      const { channel: k, typeID: type, role, part, groupID } = o.userData;
      o.visible = corner
        ? k === channel &&
          (groupID === "corner" ||
            ["Pipe union", "Spring clip", "Hose socket"].includes(part))
        : view === "unit"
          ? groupID !== "corner" &&
            (groupID === "module" ||
              ["Port seat", "Flare nut", "Nut collar", "Brake pipe"].includes(
                part,
              ))
          : true;
      if (!o.visible) continue;
      if (pipe) o.geometry = pipe[view === "unit" ? 1 : 0];
      const faded = !corner && channel !== "*" && channel !== k && k !== "VDC";
      o.material = faded ? dim : color && bright ? bright : base;
      if (role === "flex")
        span(
          o,
          coords,
          study.corners[k][part],
          corner ? index : report[k].samples.findIndex((s) => !s[0] && !s[1]),
        );
      else {
        o.matrixAutoUpdate = false;
        o.matrix.copy(mat[role] || mat.fixed);
        if (!o.matrix.elements.every(Number.isFinite))
          throw Error("Invalid route pose");
        o.matrixWorldNeedsUpdate = true;
      }
    }
    for (const { o, id, base, role } of gear) {
      o.visible = hardware && (corner ? id === channel : view === "all");
      if (!o.visible) continue;
      if (id === "master") o.material = base;
      else {
        o.material = corner ? contextMat : dim;
        o.matrix.multiplyMatrices(mat[role] || mat.fixed, base);
        o.matrixWorldNeedsUpdate = true;
      }
    }
    get("[data-context]").textContent = hardware ? "Isolate" : "Hardware";
    get("[data-context]").hidden = view === "unit";
    get("[data-color]").textContent = color ? "Real finish" : "Trace lines";
    get("output").textContent = turn.value * 18 + "°";
    if (corner) {
      const [, , hose, wire] = report[channel].samples[index];
      present(
        channels[channel],
        (color ? "To tire or rim · Orange hose " : "To tire or rim · Hose ") +
          hose.toFixed(1) +
          (color ? " mm · Blue lead " : " mm · Lead ") +
          wire.toFixed(1) +
          " mm. Estimated routing.",
        key === "lead" ? (front ? 234 : 236) : 366,
      );
    } else if (view === "unit")
      present(
        channels[channel] || "Six hydraulic ports",
        channel === "*"
          ? "Two master inlets and two front outlets on top. Both rear outlets face the motor. Select a line to trace it."
          : "VDC-5 callout " +
              { secondary: 2, FL: 3, FR: 4, primary: 5, RR: 6, RL: 7 }[
                channel
              ] +
              " · " +
              channels[channel] +
              ". Port positions are estimated.",
        219,
      );
    else
      present(
        channels[channel] || "Dual hydraulic circuits",
        "Select a pipe to trace it. Hose loops and panel openings are estimates. Wheel speed leads terminate at local plugs.",
        channel.startsWith("R") ? 338 : 337,
      );
    if (reframe) fit();
    else draw();
  }
  function choose(mode) {
    const active = mode === "front" || mode === "rear";
    view = mode;
    tip = key = null;
    turn.value = 0;
    for (const b of panel.querySelectorAll("[data-view]")) {
      b.classList.toggle("on", b.dataset.view === mode);
      b.setAttribute("aria-pressed", String(b.dataset.view === mode));
    }
    select.replaceChildren();
    if (!active) select.append(new Option("All six lines", "*"));
    for (const [k, title] of Object.entries(channels))
      if (!active || k[0] === mode[0].toUpperCase())
        select.append(new Option(title, k));
    get("[data-motion]").hidden = !active;
    get("label").hidden = mode !== "front";
    travel.replaceChildren();
    if (active)
      for (const z of new Set(report[select.value].samples.map((s) => s[0])))
        travel.append(new Option((z > 0 ? "+" : "") + z + " mm", z));
    travel.value = 0;
    update(true);
  }
  for (const b of panel.querySelectorAll("[data-view]"))
    b.onclick = () => choose(b.dataset.view);
  select.onchange = () => {
    tip = key = null;
    update(true);
  };
  turn.oninput = travel.oninput = () => {
    tip = null;
    update();
  };
  get("[data-context]").onclick = () => {
    hardware = !hardware;
    update();
  };
  get("[data-color]").onclick = () => {
    color = !color;
    update();
  };
  get("[data-min]").onclick = () => {
    const rows = report[channel].samples;
    const [z, t] = rows.reduce((a, b) =>
      Math.min(a[2], a[3]) < Math.min(b[2], b[3]) ? a : b,
    );
    turn.value = t;
    travel.value = z;
    tip = null;
    update();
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
      color = hardware = true;
      choose("unit");
    },
    pick(ray) {
      const o = ray.intersectObjects(
        items.map((i) => i.o).filter((o) => o.visible),
        false,
      )[0]?.object;
      tip =
        {
          "lead.lower": "Sensor lead",
          "lead.upper": "Harness loop",
          "lead.arm": "Harness at upper arm",
          "hose.upper": "Flexible hose",
          "hose.lower": "Caliper hose",
        }[o?.userData.part] || o?.userData.part;
      key = o?.userData.typeID;
      if (view === "unit" || view === "all")
        select.value = channels[o?.userData.channel] ? o.userData.channel : "*";
      update();
    },
    close() {
      root.visible = false;
    },
  };
}
