import {
  BufferGeometry,
  CylinderGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  Plane,
  SphereGeometry,
  Vector3,
} from "three";
import audit from "./dist/extraction.json";
import cuts from "./dist/extraction-sections.json";
import { extractionPose, leavesWithCap } from "./extraction.mjs";

const photoBook =
  "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71";

export function extractionStudy(panel, root, kin, refresh) {
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.extraction = "";
  el.innerHTML = `<div class="ref-row frame-actions">
    <select aria-label="Removal cylinder" style="min-width:0;flex:1">
      ${audit.stations.map((s) => `<option value="${s.cylinder}">#${s.cylinder} · ${s.bank}</option>`).join("")}
    </select>
    <select aria-label="Removal view" style="min-width:0;flex:1.25">
      <option value="bore">Bore section</option>
      <option value="follow">Follow rod</option>
      <option value="gap">Liner gap</option>
      <option value="end">Bare assembly</option>
      <option value="pair">Pair &amp; shaft</option>
      <option value="block">Whole block</option>
    </select>
    <button type="button" data-play-path style="flex:0 0 60px">Play</button>
  </div>
  <div class="ref-row">
    <select aria-label="Removal stage" style="min-width:0;width:107px"></select>
    <input aria-label="Removal sample" type="range" step="1" min="0" max="${audit.path.length - 1}" value="0" style="accent-color:#ffa44c;min-width:38px;flex:1">
    <span data-sample style="text-align:right;min-width:37px;font-variant-numeric:tabular-nums"></span>
    <button data-next-piston hidden style="flex:0 0 66px">Next</button>
  </div>`;
  const $ = (sel) => panel.querySelector(sel);
  $("[data-crank]").after(el);
  const [cylinder, view, stage] = el.querySelectorAll("select");
  const range = el.querySelector("input"),
    play = el.querySelector("button");
  const next = el.querySelector("[data-next-piston]");
  next.onclick = () => {
    if (cylinder.selectedIndex + 1 >= audit.stations.length) return;
    cylinder.selectedIndex += 1;
    cylinder.onchange();
  };
  const current = () => audit.stations[cylinder.selectedIndex];
  const point = () =>
    extractionPose(audit, kin, current(), range.valueAsNumber);
  const sections = new Group(),
    cache = new Map(),
    slice = new Map();
  root.add(sections);
  const axis = new Vector3(0, 0, -1);
  const gauge = new Group();
  const ink = new MeshBasicMaterial({
    color: 0xff851b,
    toneMapped: false,
    depthTest: false,
    depthWrite: false,
  });
  const line = new Mesh(new CylinderGeometry(0.000055, 0.000055, 1, 12), ink);
  const dots = [0, 1].map(
    () => new Mesh(new SphereGeometry(0.00017, 20, 14), ink),
  );
  for (const m of [line, ...dots]) {
    m.renderOrder = 120;
    gauge.add(m);
  }
  root.add(gauge);
  gauge.visible = false;
  const marker = new MeshStandardMaterial({
    color: 0xdf681e,
    metalness: 0.42,
    roughness: 0.44,
    envMapIntensity: 0.33,
    emissive: 0xc85105,
    emissiveIntensity: 0.53,
  });
  const near = new Plane(),
    far = new Plane();
  const steel = new MeshStandardMaterial({
    color: 0x40566c,
    roughness: 0.57,
    metalness: 0.45,
    side: DoubleSide,
  });
  const liner = new MeshStandardMaterial({
    color: 0x264252,
    roughness: 0.45,
    metalness: 0.58,
    side: DoubleSide,
  });
  const toWorld = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
  // Reduce glare at near-normal incidence in the section camera only.
  const finishes = new Map();
  function contrast(material) {
    if (!finishes.has(material)) {
      const m = material.clone();
      m.envMapIntensity *= 0.45;
      if (!m.roughnessMap) m.roughness = Math.max(0.42, m.roughness);
      finishes.set(material, m);
    }
    return finishes.get(material);
  }
  function cutFaces(n) {
    if (!cache.has(n)) {
      const group = new Group();
      for (const { y, faces } of cuts[n])
        for (const [id, face] of Object.entries(faces)) {
          const geo = new BufferGeometry();
          geo.setAttribute(
            "position",
            new Float32BufferAttribute(
              face.points.flatMap(([x, z]) => [
                x * 0.001,
                z * 0.001,
                -y * 0.001,
              ]),
              3,
            ),
          );
          geo.setIndex(face.indices);
          geo.computeVertexNormals();
          const m = new Mesh(geo, id.includes("liner") ? liner : steel);
          m.userData.atBoreAxis = y === cuts[n][0].y;
          group.add(m);
        }
      cache.set(n, group);
      sections.add(group);
    }
    for (const [id, group] of cache) group.visible = id === n;
    // In the gap close-up the back of the bore would project into the
    // measured space. Keep the section through the centre of the rod.
    for (const face of cache.get(n).children)
      face.visible = !gauge.visible || face.userData.atBoreAxis;
    root.updateWorldMatrix(true, false);
    near.set(axis, -cuts[n][0].y * 0.001).applyMatrix4(root.matrixWorld);
    far
      .set(new Vector3(0, 0, 1), cuts[n][1].y * 0.001)
      .applyMatrix4(root.matrixWorld);
  }
  function sliced(mat) {
    if (!slice.has(mat)) {
      const m = mat.clone();
      m.clippingPlanes = [near, far];
      m.side = DoubleSide;
      slice.set(mat, m);
    }
    return slice.get(mat);
  }
  let frame = 0;
  function pause() {
    cancelAnimationFrame(frame);
    frame = 0;
    play.textContent =
      view.value === "gap"
        ? "Track"
        : range.value === range.max
          ? "Replay"
          : "Play";
  }
  function frameGap() {
    if (view.value === "gap") range.value = current().closestSample;
    range.parentElement.hidden = view.value === "gap";
    pause();
  }
  function setup(start) {
    const s = current();
    range.min = -s.preRoll.length;
    const steps = [
      ...(s.preRoll.length ? [[-s.preRoll.length, "Reposition"]] : []),
      [0, "Separate"],
      [audit.release, "Straighten"],
      [audit.aligned, "Withdraw"],
      [audit.path.length - 1, "Outside"],
    ];
    stage.innerHTML = steps
      .map(([v, t]) => `<option value="${v}">${t}</option>`)
      .join("");
    range.value =
      start != null &&
      /^-?\d+$/.test(start) &&
      Number(start) >= +range.min &&
      Number(start) <= +range.max
        ? start
        : range.min;
    frameGap();
  }
  cylinder.onchange = () => {
    setup();
    refresh(true);
  };
  view.onchange = () => {
    frameGap();
    refresh(true);
  };
  stage.onchange = () => {
    range.value = stage.value;
    pause();
    refresh(view.value === "follow");
  };
  range.oninput = () => {
    pause();
    refresh(view.value === "follow");
  };
  play.onclick = () => {
    if (view.value === "gap") {
      view.value = "follow";
      view.onchange();
      return;
    }
    if (frame) return pause();
    if (range.value === range.max) range.value = range.min;
    let i = range.valueAsNumber,
      prev = performance.now();
    play.textContent = "Pause";
    function advance(time) {
      const speed = i < 0 ? 74 : i < 130 ? 57 : i < 170 ? 40 : 90;
      i += Math.max(0, Math.min(80, time - prev)) * 0.001 * speed;
      prev = time;
      range.value = Math.floor(i);
      refresh(view.value === "follow");
      if (i >= +range.max || el.hidden) return pause();
      frame = requestAnimationFrame(advance);
    }
    frame = requestAnimationFrame(advance);
  };
  return {
    el,
    pause,
    reset(params) {
      const n = params.get("cylinder");
      cylinder.value = /^[1-6]$/.test(n) ? n : "1";
      const mode = params.get("scope");
      view.value = ["bore", "follow", "gap", "end", "pair", "block"].includes(
        mode,
      )
        ? mode
        : "bore";
      setup(params.get("sample"));
    },
    controls(open) {
      el.hidden = !open;
      if (!open) {
        sections.visible = false;
        gauge.visible = false;
        if (frame) pause();
      }
    },
    cycle: () => point().crank,
    direction: () =>
      view.value === "pair"
        ? [0, 1, 0.18]
        : view.value === "gap"
          ? [0, 0, 1]
          : view.value === "block"
            ? [0.28, 0.94, 0.55]
            : [current().bank === "LH" ? 0.23 : -0.23, 0.35, 1],
    bounds(box) {
      const s = current(),
        b = s.bank === "LH" ? 1 : -1,
        y = kin.cylinders[s.cylinder - 1].y;
      const wide = ["pair", "block"].includes(view.value);
      if (view.value === "gap") {
        const [a, b] = s.witnessesMM.map(toWorld);
        box.setFromCenterAndSize(
          root.localToWorld(a.lerp(b, 0.5)),
          new Vector3(0.013, 0.011, 0.011).multiplyScalar(root.scale.x),
        );
        return;
      }
      if (view.value === "follow") {
        box.setFromCenterAndSize(
          root.localToWorld(toWorld(point().big)),
          new Vector3(0.143, 0.12, 0.035).multiplyScalar(root.scale.x),
        );
        return;
      }
      const center = wide ? [b * 103, 0, 12] : [b * 160, y, 30];
      const size = wide ? [0.645, 0.31, 0.44] : [0.51, 0.303, 0.1];
      box.setFromCenterAndSize(
        root.localToWorld(toWorld(center)),
        new Vector3(...size).multiplyScalar(root.scale.x),
      );
    },
    display(parts, selected, manual, review, download, photo, tint, ghost) {
      const s = current(),
        n = s.cylinder,
        p = point(),
        i = range.valueAsNumber;
      const mode = view.value,
        pair = mode === "pair",
        block = mode === "block";
      gauge.visible = mode === "gap";
      if (gauge.visible) {
        const [a, b] = s.witnessesMM.map(toWorld);
        dots[0].position.copy(a);
        dots[1].position.copy(b);
        line.position.lerpVectors(a, b, 0.5);
        line.quaternion.setFromUnitVectors(
          new Vector3(0, 1, 0),
          b.clone().sub(a).normalize(),
        );
        line.scale.y = a.distanceTo(b);
      }
      sections.visible = mode === "bore" || mode === "follow" || gauge.visible;
      if (sections.visible) cutFaces(n);
      const mate = s.first + 3;
      let count = 0;
      for (const { o, key, material, base, orientation } of parts) {
        if (key !== "internal" && key !== "section") continue;
        const d = o.userData,
          id = d.occurrence;
        if (key === "section") {
          if (gauge.visible) continue;
          if (!block && (!sections.visible || !cuts[n][0].faces[id])) continue;
          o.position.copy(base);
          o.quaternion.copy(orientation);
          o.material = block ? ghost(material) : sliced(material);
          o.visible = true;
          continue;
        }
        const [kind, num] = d.body.split("."),
          j = Number(num);
        if (kind === "crank") {
          if (
            !pair &&
            !block &&
            ![
              `ezi.crank.pin.${n}`,
              `ezi.crank.web.${n}.rear`,
              `ezi.crank.journal.${n + 1}`,
            ].includes(id)
          )
            continue;
        } else if (kind === "mains") {
          if (!block) continue;
        } else {
          const active = j === n,
            partner = j === mate && n === s.first;
          if (
            !active &&
            !(pair && partner) &&
            !(block && s.neighbors.includes(j))
          )
            continue;
          if ((active || partner) && leavesWithCap(id)) continue;
          if (active) {
            count++;
            o.position.copy(toWorld(kind === "piston" ? p.wrist : p.big));
            if (kind === "rod")
              o.quaternion.setFromAxisAngle(axis, (p.rodDeg * Math.PI) / 180);
          }
        }
        o.visible = true;
        const finish = pair || block ? material : contrast(material);
        o.material =
          selected === o
            ? tint(finish)
            : id === `ezi.crank.pin.${n}`
              ? marker
              : finish;
      }
      const step = Array.from(stage.options)
        .reverse()
        .find((o) => Number(o.value) <= i);
      stage.value = step.value;
      const following = audit.stations[cylinder.selectedIndex + 1];
      next.hidden = !following || i !== +range.max;
      if (!next.hidden) next.textContent = "Next #" + following.cylinder;
      const pct = Math.floor((100 * (i - range.min)) / (range.max - range.min));
      el.querySelector("[data-sample]").textContent = pct + "%";
      range.setAttribute("aria-valuetext", step.text + " · " + pct + "%");
      panel.dataset.extracted = count;
      panel.dataset.removalCylinder = n;
      panel.dataset.removalWrist = p.wristOut.toFixed(4);
      panel.dataset.removalPin = p.big[0].toFixed(4);
      const distance = s.rodToLinerMM[i + s.preRoll.length].toFixed(2);
      panel.dataset.rodGap = distance;
      panel.dataset.removalMeshes = parts.filter(({ o }) => o.visible).length;
      $(".frame-info strong").textContent = selected
        ? selected.userData.feature || selected.userData.part
        : `Pair ${s.first}/${mate} · #${n} ${s.bank}`;
      const note =
        i < 0
          ? "Supported rod follows its pin."
          : i < audit.release
            ? "Pin highlighted in orange."
            : i < audit.aligned
              ? "Rod pivots about the wrist pin."
              : i < +range.max
                ? "Big end travels along bore."
                : `Rod clears deck by ${s.deckExitMM.toFixed(1)} mm.`;
      $(".frame-info span").textContent = gauge.visible
        ? `Minimum rod-to-liner gap · ${distance} mm. Model estimate. Track follows the rod.`
        : (mode === "follow" ? `Rod to liner · ${distance} mm.` : note) +
          " Both caps off · estimated path.";
      $("[data-ref]").href =
        manual + "#page=" + (i < 0 ? 206 : n === s.first ? 207 : 208);
      photo.href = photoBook;
      photo.textContent = "Photos";
      review.href = "./extraction.json";
      review.textContent = "Path checks";
      download.href = "./assets/ez36-internals.glb";
      download.download = "ez36-internals.glb";
    },
  };
}
