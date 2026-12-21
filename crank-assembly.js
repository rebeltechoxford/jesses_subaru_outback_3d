import { Vector3 } from "three";
import { liftGroups, placeLift } from "./crank-lift.mjs";
import { assemblyPose, assemblyVisible } from "./crank-assembly.mjs";
import layout from "./dist/crank-lift.json";
import report from "./dist/crank-assembly.json";

export function crankAssembly(panel, refresh) {
  const groups = liftGroups(layout);
  const bearings = new Map(report.shells.map((row) => [row.id, row]));
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.assemblyControls = "";
  el.innerHTML = `<div class="ref-row frame-actions">
    <select aria-label="Assembly stage" style="min-width:0;flex:1">
      <option value="shaft">1 · Crank into LH</option>
      <option value="case">2 · Join RH</option>
      <option value="seal">3 · New rear seal</option>
    </select>
    <button type="button" data-assembly-approach>Near seat</button>
    <button type="button" data-assembly-advance>Seat</button>
  </div>
  <div class="ref-row">
    <label for="assembly-mm">Travel</label>
    <input id="assembly-mm" type="range" min="0" step="${report.stepMM}" style="min-width:32px;flex:1;accent-color:#ffa44c">
    <span style="min-width:68px;text-align:right;font-variant-numeric:tabular-nums"></span>
  </div>`;
  panel.querySelector("[data-crank]").after(el);
  const select = el.querySelector("select"),
    slider = el.querySelector("input");
  const near = el.querySelector("[data-assembly-approach]"),
    advance = el.querySelector("[data-assembly-advance]");
  let pose;
  function set(stage, value) {
    pose = assemblyPose(report, stage, value);
    select.value = pose.stage;
    slider.max = pose.max;
    slider.value = pose.travel;
    slider.setAttribute("aria-valuetext", pose.remaining + " mm to seat");
    el.querySelector("span").textContent = pose.travel + " mm";
    advance.textContent = pose.remaining
      ? "Seat"
      : pose.showSeal
        ? "Restart"
        : "Next";
    near.textContent = pose.travel ? "Start" : "Near seat";
  }
  function reset(params) {
    set(params.get("stage"), params.get("travel"));
  }
  set("shaft", 0);
  select.onchange = () => {
    set(select.value, 0);
    refresh(true);
  };
  slider.oninput = () => {
    set(pose.stage, slider.value);
    refresh(false);
  };
  near.onclick = () => {
    set(pose.stage, pose.travel ? 0 : pose.max - (pose.showSeal ? 9.5 : 2));
    refresh(false);
  };
  advance.onclick = () => {
    const next = !pose.remaining;
    if (next)
      set({ shaft: "case", case: "seal", seal: "shaft" }[pose.stage], 0);
    else set(pose.stage, pose.max);
    refresh(next);
  };
  function place(o, id, tint) {
    const group = groups.get(id);
    o.visible = assemblyVisible(group, pose);
    if (!o.visible) return;
    placeLift(o.position, group, pose);
    if (group === "seal" || (!pose.showSeal && bearings.has(id)))
      o.material = tint(o.material);
  }
  function direction() {
    return pose.showSeal
      ? [0.68, 0.24, -1]
      : pose.showRH
        ? [1, 0.2, -0.35]
        : [1, 0.55, -0.34];
  }
  function bounds(box, root) {
    const point = (x, y, z) =>
      root.localToWorld(new Vector3(x, y, z).multiplyScalar(0.001));
    if (pose.showSeal) {
      box.makeEmpty();
      box.expandByPoint(point(-90, -90, -244));
      box.expandByPoint(point(90, 90, -118));
    } else if (pose.showRH) box.expandByPoint(point(-520, 0, 0));
    else box.expandByPoint(point(-197, 0, 0));
  }
  function describe(selected, manual, review, link) {
    const { stage, remaining } = pose;
    const data = selected?.userData,
      id = data?.occurrence;
    const info = panel.querySelector(".frame-info");
    const offset = remaining ? remaining + " mm to seat" : "Seated in model";
    const hit = report.stages.seal.firstContactRemainingMM;
    let title, caption;
    if (stage === "shaft") {
      title = "Crank · " + offset;
      caption =
        "Seven LH shells in orange. Stand and crank support assumed. Rear seal absent.";
    } else if (stage === "case") {
      title = "RH case · " + offset;
      caption =
        "Crank seated. Seven RH shells move with the case. Sealant and fastening omitted.";
    } else {
      title = "Rear seal · " + offset;
      const state =
        remaining > Math.max(...Object.values(hit))
          ? "Approach"
          : remaining > hit["ez.centre.crank.outlet"]
            ? "Housing contact"
            : "Housing and shaft contact";
      caption =
        state + ". Fastening assumed. Seal fit estimated. Tools omitted.";
    }
    if (bearings.has(id)) {
      const row = bearings.get(id);
      title = "M" + id.split(".")[2] + " · " + id.split(".")[3] + " shell";
      caption =
        "Seated mesh gap " +
        row.gapMM.toFixed(4) +
        " mm. Illustrative only. Thrust location unverified.";
    } else if (id === layout.seal) {
      title = "Rear oil seal · 806786050";
      caption =
        "New seal after case fastening. Rigid model. Guide and installer omitted.";
    } else if (id) {
      title = data.feature || data.part || id;
      caption = id + " · " + offset;
    }
    info.querySelector("strong").textContent = title;
    info.querySelector("span").textContent = caption;
    panel.querySelector("[data-ref]").href =
      manual + "#page=" + { shaft: 209, case: 210, seal: 212 }[stage];
    review.href = "./crank-assembly.json";
    review.textContent = "Fit checks";
    link.href = "./assets/ez36-internals.glb";
    link.download = "ez36-internals.glb";
  }
  return { el, reset, place, direction, bounds, describe };
}
