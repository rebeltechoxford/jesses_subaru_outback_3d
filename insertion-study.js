import {
  Group,
  Shape,
  ShapeGeometry,
  Vector2,
  Vector3,
  Mesh,
  MeshStandardMaterial,
  DoubleSide,
} from "three";
import { boreSection } from "./bore-section.js";
import { remember } from "./resume.mjs";
import audit from "./dist/insertion.json";
import caps from "./dist/cap-travel.json";
import bolts from "./dist/rod-bolts.json";
import { idsFor } from "./rod-practice.mjs";
import detail from "./dist/pistons.json";
import cuts from "./dist/extraction-sections.json";
import { extractionPose, leavesWithCap } from "./extraction.mjs";
import { neutralGap, openRing } from "./insertion.mjs";

const end = audit.path.length - 1;
const boltEnd = bolts.path.length - 1;
const boltSteps = [
  [0, "Below pan"],
  [260, "Lift"],
  [bolts.turn, "Align"],
  [478, "Cap entry"],
  [613, "Rod entry"],
  [710, "Near seat"],
  [boltEnd, "Seated"],
];
const capEnd = caps.path.length - 1;
const capSteps = [
  [0, "Below pan"],
  [221, "At case"],
  [caps.turn, "Align"],
  [379, "At web"],
  [460, "Seat shell"],
  [capEnd, "On pin"],
];
const steps = [
  [0, "Start"],
  [308, "Guide"],
  [420, "Compress"],
  [504, "Throat"],
  [525, "Transfer"],
  [audit.approach, "Align rod"],
  [audit.engage, "Turn shaft"],
  [end, "On pin"],
  [end + 1, "Cap fitted"],
];
export function insertionStudy(panel, root, kin, refresh) {
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.install = "";
  el.innerHTML = `<div class="ref-row frame-actions">
 <select aria-label="Install cylinder" style="min-width:0;flex:1">${audit.stations.map((s) => `<option value="${s.cylinder}">#${s.cylinder} · ${s.bank}</option>`).join("")}</select>
 <select aria-label="Install view" style="min-width:0;flex:1.25">
 <option value="bore">Bore section</option><option value="rings">Ring pack</option><option value="gap">Top gap</option><option value="guide">Piston guide</option><option value="pin">Crankpin</option><option value="cap">Cap travel</option><option value="seat">Follow cap</option><option value="boltA">Bolt A</option><option value="boltB">Bolt B</option><option value="block">Whole block</option></select>
 <button type="button" data-play-install style="flex:0 0 60px">Play</button></div>
 <div class="ref-row">
 <select aria-label="Install stage" style="min-width:0;width:110px">${steps.map(([i, name]) => `<option value="${i}">${name}</option>`).join("")}</select>
 <input aria-label="Install sample" type="range" min="0" max="${end + 1}" value="0" step="1" style="accent-color:#ffa44c;min-width:36px;flex:1">
 <span data-progress style="font-variant-numeric:tabular-nums;min-width:37px"></span>
 <button type="button" data-next-install hidden style="flex:0 0 68px">Next</button></div>`;
  const $ = (q) => panel.querySelector(q);
  $("[data-crank]").after(el);
  const [cylinder, view, stage] = el.querySelectorAll("select"),
    range = el.querySelector("input"),
    [play, next] = el.querySelectorAll("button");
  const current = () => audit.stations[cylinder.selectedIndex];
  const capMode = () => ["cap", "seat"].includes(view.value);
  const boltMode = () => view.value === "boltA" || view.value === "boltB";
  const boltStation = () =>
    bolts.stations[cylinder.selectedIndex * 2 + Number(view.value === "boltB")];
  const total = () => (boltMode() ? boltEnd : capMode() ? capEnd : end + 1);
  const stages = () => (boltMode() ? boltSteps : capMode() ? capSteps : steps);
  const index = () =>
    capMode() || boltMode() ? end : Math.min(end, range.valueAsNumber);
  function configure() {
    range.max = total();
    stage.innerHTML = stages()
      .map(([i, name]) => `<option value="${i}">${name}</option>`)
      .join("");
  }
  function offset() {
    const [along, drop] = (boltMode() ? bolts : caps).path[range.valueAsNumber];
    const delta = caps.stations[cylinder.selectedIndex].axis.map(
      (x) => x * along,
    );
    delta[2] -= drop;
    return delta;
  }
  const point = () => extractionPose(audit, kin, current(), index());
  const bank = () => (current().bank === "LH" ? 1 : -1);
  const { sections, near, axis, cutFaces, sliced, contrast, marker, toWorld } =
    boreSection(root);
  const guide = new Group(),
    edges = new Group(),
    tools = [];
  guide.visible = false;
  guide.add(edges);
  root.add(guide);
  const frontOnly = near.clone();
  const gapMaterials = new Map();
  const steel = new MeshStandardMaterial({
    color: 0x6494ae,
    side: DoubleSide,
    roughness: 0.48,
    metalness: 0.42,
  });
  for (const side of [-1, 1]) {
    const profile = audit.profile.map(
      ([x, r]) =>
        new Vector2(
          x * 0.001,
          (side * r * 0.001) / Math.cos(Math.PI / audit.sides),
        ),
    );
    edges.add(new Mesh(new ShapeGeometry(new Shape(profile)), steel));
  }
  const cache = new Map();
  function expand(o, key, extra) {
    let item = cache.get(o);
    if (!item) {
      const source = o.geometry;
      item = { source, copy: source.clone(), last: null };
      cache.set(o, item);
    }
    if (item.last !== extra) {
      const meta = detail.stations[cylinder.selectedIndex].rings[key];
      openRing(
        item.source,
        item.copy,
        meta.deg,
        audit.ringParams[key][1],
        extra,
      );
      item.last = extra;
    }
    o.geometry = item.copy;
  }
  let frame = 0, pendingPose = null, lastWrite = 0;
  function savePose() {
    if (!pendingPose) return;
    remember("install",pendingPose);
    pendingPose = null;
    lastWrite = performance.now();
  }
  window.addEventListener("pagehide",savePose);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)savePose()});
  function pause() {
    savePose();
    cancelAnimationFrame(frame);
    frame = 0;
    play.textContent = range.value === range.max ? "Replay" : "Play";
  }
  const follows = () =>
    boltMode() || ["rings", "gap", "seat"].includes(view.value);
  cylinder.onchange = () => {
    range.value = 0;
    pause();
    refresh(true);
  };
  next.onclick = () => {
    if (current().cylinder < 6) {
      cylinder.selectedIndex++;
      cylinder.onchange();
    }
  };
  view.onchange = () => {
    if (total() !== +range.max) {
      configure();
      range.value = boltMode() ? bolts.turn : capMode() ? 0 : end;
    }
    pause();
    refresh(true);
  };
  range.oninput = () => {
    pause();
    refresh(follows());
  };
  stage.onchange = () => {
    range.value = stage.value;
    range.oninput();
  };
  play.onclick = () => {
    if (frame) return pause();
    if (range.value === range.max) range.value = 0;
    let cursor = range.valueAsNumber,
      prev = performance.now();
    play.textContent = "Pause";
    function advance(time) {
      const speed = boltMode()
        ? cursor < bolts.turn
          ? 100
          : 61
        : capMode()
          ? cursor < caps.turn
            ? 89
            : 37
          : cursor < 308
            ? 117
            : cursor < 395
              ? 67
              : cursor < 540
                ? 29
                : cursor < end
                  ? 48
                  : 1;
      cursor += Math.max(0, Math.min(100, time - prev)) * 0.001 * speed;
      prev = time;
      if (range.valueAsNumber !== Math.floor(cursor)) {
        range.value = Math.floor(cursor);
        refresh(follows());
      }
      if (cursor >= +range.max || el.hidden) return pause();
      frame = requestAnimationFrame(advance);
    }
    frame = requestAnimationFrame(advance);
  };
  return {
    el,
    pause,
    attach(scene) {
      scene.traverse((o) => {
        if (o.isMesh) {
          const full = o.material;
          const cut = full.clone();
          cut.side = DoubleSide;
          cut.clippingPlanes = [near];
          tools.push({ o, full, cut });
        }
      });
      guide.add(scene);
    },
    reset(params) {
      cylinder.value = /^[1-6]$/.test(params.get("cylinder"))
        ? params.get("cylinder")
        : "1";
      view.value = params.get("scope") || "bore";
      if (!view.value) view.value = "bore";
      configure();
      const sample = params.get("sample");
      range.value =
        /^\d+$/.test(sample) && +sample <= +range.max
          ? sample
          : boltMode()
            ? bolts.turn
            : capMode()
              ? view.value === "seat"
                ? caps.turn
                : 0
              : follows()
                ? 420
                : view.value === "pin"
                  ? 650
                  : 0;
      pause();
    },
    controls(open) {
      el.hidden = !open;
      for (const [o, item] of cache) o.geometry = item.source;
      if (!open) {
        guide.visible = sections.visible = false;
        if (frame) pause();
      }
    },
    cycle: () => point().crank,
    direction() {
      const b = bank();
      return (
        {
          rings: [b * 0.045, 0.12, 1],
          gap: [0, 0, 1],
          guide: [b, 0.65, 0.85],
          boltA: [-b * 0.1, -0.12, 1],
          boltB: [-b * 0.1, -0.12, 1],
          cap: [b * 0.12, -0.12, 1],
          seat: [-b * 0.23, -0.19, 1],
          pin: [b * 0.15, 0.22, 1],
          block: [b * 0.32, 0.94, 0.55],
        }[view.value] || [b * 0.23, 0.35, 1]
      );
    },
    bounds(box) {
      const b = bank(),
        y = kin.cylinders[cylinder.selectedIndex].y,
        p = point();
      if (boltMode()) {
        const { seat, axis } = boltStation(),
          d = offset();
        const center = seat.map((x, j) => x + d[j] - axis[j] * 9);
        box.setFromCenterAndSize(
          root.localToWorld(toWorld(center)),
          new Vector3(0.086, 0.071, 0.025).multiplyScalar(root.scale.x),
        );
        return;
      }
      const delta = capMode() ? offset() : [0, 0, 0];
      const [center, size] = {
        cap: [
          [0, y, -123],
          [263, 325, 54],
        ],
        seat: [p.big.map((x, j) => x + delta[j]), [140, 119, 42]],
        rings: [
          [b * (p.wristOut + 23), y, 44],
          [64, 46, 16],
        ],
        gap: [
          [b * (p.wristOut + 27.5), y - 46, 0],
          [20, 16, 14],
        ],
        guide: [
          [b * 222, y, 0],
          [145, 129, 104],
        ],
        pin: [
          [b * 32, y, -18],
          [168, 138, 40],
        ],
        block: [
          [b * 107, 0, 12],
          [670, 320, 460],
        ],
      }[view.value] || [
        [b * 203, y, 26],
        [518, 272, 100],
      ];
      box.setFromCenterAndSize(
        root.localToWorld(toWorld(center)),
        new Vector3(...size).multiplyScalar(root.scale.x * 0.001),
      );
    },
    display(parts, selected, manual, review, download, photo, tint, ghost) {
      const s = current(),
        n = s.cylinder,
        b = bank(),
        i = index(),
        p = point(),
        mode = view.value;
      const bolt = boltMode() ? boltStation() : null;
      pendingPose={cylinder:n,scope:mode,sample:range.valueAsNumber};
      if(!frame || performance.now()-lastWrite>750)savePose();
      const cap = capMode(),
        travel = range.valueAsNumber,
        delta = cap || bolt ? toWorld(offset()) : null;
      const capped = bolt
          ? travel === boltEnd
          : cap
            ? travel === capEnd
            : range.valueAsNumber > end,
        block = mode === "block",
        gap = mode === "gap",
        rings = mode === "rings",
        solo = mode === "guide";
      const openings = audit.openingMM[i];
      sections.visible =
        !!bolt || ["bore", "rings", "pin", "cap", "seat"].includes(mode);
      if (sections.visible || gap) cutFaces(n, rings);
      // Expose the split without seeing the far side through it.
      if (gap) frontOnly.copy(near).negate();
      guide.visible =
        solo || (!capped && ["rings", "bore", "block"].includes(mode));
      guide.position.copy(toWorld([b * audit.deck, p.wrist[1], 0]));
      guide.rotation.y = b < 0 ? Math.PI : 0;
      edges.visible = sections.visible;
      for (const { o, full, cut } of tools)
        o.material = sections.visible ? cut : full;
      let count = 0;
      for (const { o, key, material, base, orientation } of parts) {
        if (solo || !["internal", "section"].includes(key)) continue;
        const d = o.userData,
          id = d.occurrence;
        if (key === "section") {
          if (!block && (!sections.visible || !cuts[n][0].faces[id])) continue;
          o.position.copy(base);
          o.quaternion.copy(orientation);
          o.material = block ? ghost(material) : sliced(material);
          o.visible = true;
          continue;
        }
        const [kind, num] = d.body.split("."),
          j = Number(num);
        if (gap && id !== detail.stations[n - 1].rings.top.id) continue;
        if (kind === "crank") {
          if (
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
        } else if (j === n) {
          if (
            !bolt &&
            (cap ? id.includes(".rod.bolt.") : !capped && leavesWithCap(id))
          )
            continue;
          o.position.copy(toWorld(kind === "piston" ? p.wrist : p.big));
          if (id === bolt?.id || (cap && leavesWithCap(id)))
            o.position.add(delta);
          if (kind === "rod")
            o.quaternion.setFromAxisAngle(axis, (p.rodDeg * Math.PI) / 180);
          const k = id.split(".ring.")[1],
            off = openings[audit.ringKeys.indexOf(k)];
          if (off > 0) expand(o, k, off);
          count++;
        } else if (!block || !s.previous.includes(j)) continue;
        o.visible = true;
        let finish = block ? material : contrast(material);
        // Expose the moving shank along the centerline of its own bore.
        if (bolt && [idsFor(n).rod, idsFor(n).cap].includes(id))
          finish = sliced(finish);
        if (gap) {
          if (!gapMaterials.has(material)) {
            const front = finish.clone();
            front.clippingPlanes = [frontOnly];
            gapMaterials.set(material, front);
          }
          finish = gapMaterials.get(material);
        }
        o.material =
          selected === o
            ? tint(finish)
            : (bolt ? id === bolt.id : id === `ezi.crank.pin.${n}`)
              ? marker
              : finish;
      }
      const step = stages().findLast(([k]) => k <= range.valueAsNumber);
      stage.value = step[0];
      next.hidden = !capped || n === 6;
      next.textContent = "Next #" + (n + 1);
      const pct = Math.floor((range.valueAsNumber * 100) / +range.max);
      el.querySelector("[data-progress]").textContent = pct + "%";
      range.setAttribute("aria-valuetext", step[1] + " · " + pct + "%");
      const [liner, pin] = s.distancesMM[i],
        top = neutralGap(
          detail.stations[n - 1].rings.top.gapMM,
          audit.ringParams.top[1],
          openings[0],
        );
      Object.assign(panel.dataset, {
        installCylinder: n,
        installCount: count,
        installLiner: liner,
        installPin: pin,
        installTop: top,
        installWrist: p.wristOut,
      });
      if (bolt) {
        const [housing, web] = bolt.gaps[travel];
        const [h, drop] = bolts.path[travel];
        const straight = bolt.straightHit;
        Object.assign(panel.dataset, {
          rodBolt: bolt.id,
          boltCase: housing,
          boltWeb: web,
          boltOffset: JSON.stringify(offset()),
        });
        $(".frame-info strong").textContent = selected
          ? selected.userData.feature || selected.userData.part
          : `#${n} · Bolt ${bolt.role} · ${step[1]}`;
        const detail =
          drop > 0
            ? straight
              ? "Straight bolt hits case."
              : "Bare bolt clears straight."
            : h > 0
              ? `${h.toFixed(1)} mm to seat.`
              : "Seated · no torque test.";
        $(".frame-info span").textContent =
          `Est. mm · Case ${housing.toFixed(2)} · Web ${web.toFixed(2)}. ${detail}`;
        $("[data-ref]").href = manual + "#page=214";
        photo.href =
          "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72";
        photo.textContent = "Photos";
        review.href = "./rod-bolts.json";
        review.textContent = "Bolt paths";
        download.href = "./assets/ez36-internals.glb";
        download.download = "ez36-internals.glb";
        return;
      }
      if (cap) {
        const station = caps.stations[n - 1],
          [land, web, journal] = station.gaps[travel];
        Object.assign(panel.dataset, {
          capPin: journal,
          capWeb: web,
          capLand: land,
          capOffset: JSON.stringify(offset()),
        });
        $(".frame-info strong").textContent = selected
          ? selected.userData.feature || selected.userData.part
          : `#${n} · ${step[1]} · bolts off`;
        $(".frame-info span").textContent =
          `Est. mm · Case ${land.toFixed(1)} · Web ${web.toFixed(2)} · Pin ${journal.toFixed(3)}`;
        $("[data-ref]").href = manual + "#page=214";
        photo.href =
          "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72";
        photo.textContent = "Photos";
        review.href = "./cap-travel.json";
        review.textContent = "Path checks";
        download.href = "./assets/ez36-internals.glb";
        download.download = "ez36-internals.glb";
        return;
      }
      $(".frame-info strong").textContent = selected
        ? selected.userData.feature || selected.userData.part
        : solo
          ? "Piston guide · ST 398744300"
          : `#${n} ${s.bank} · ${step[1]}`;
      $(".frame-info span").textContent = solo
        ? "Estimated 40 mm sleeve · 92 mm throat. Taper inferred from a comparable tool."
        : gap || rings
          ? `Top gap ≈ ${top.toFixed(3)} mm · ${openings.filter((v) => !v).length}/5 at bore size. Estimated.`
          : capped
            ? "Matched cap shown in place. Fastener access and torque unverified."
            : `Rod to liner ${liner.toFixed(2)} mm · ${i === end ? "Shell" : "Rod"} to pin ${pin.toFixed(pin < 1 ? 3 : 2)} mm. Model estimate.`;
      $("[data-ref]").href =
        manual + "#page=" + (solo ? 128 : capped ? 214 : 213);
      photo.href = solo
        ? "https://www.prospeedracing.com.au/products/company23-piston-ring-compressor-subaru-wrx-sti-fxt-lgt-ej20-ez36-515"
        : "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=" +
          (i >= audit.engage ? 73 : 71);
      photo.textContent = solo ? "Similar tool" : "Photos";
      review.href = "./insertion.json";
      review.textContent = "Path checks";
      download.href = "./tools/398744300.glb";
      download.download = "398744300.glb";
    },
  };
}
