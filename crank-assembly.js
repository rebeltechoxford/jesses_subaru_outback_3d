import { panInstall } from "./pan-install.js";
import { sealTools } from "./seal-tools.js";
import { caseInstall } from "./case-install.js";
import { isFastenerStage } from "./case-install.mjs";
import { Vector3 } from "three";
import { liftGroups, placeLift } from "./crank-lift.mjs";
import { assemblyPose, assemblyVisible } from "./crank-assembly.mjs";
import layout from "./dist/crank-lift.json";
import report from "./dist/crank-assembly.json";

export function crankAssembly(panel, root, refresh) {
  const groups = liftGroups(layout);
  const bearings = new Map(report.shells.map((row) => [row.id, row]));
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.assemblyControls = "";
  el.innerHTML = `<style>
    .engine-panel[data-fit-site] .ref-row{margin-top:4px}
    .engine-panel[data-fit-site] .frame-info{min-height:44px;margin-top:5px;font-size:13px}
    .engine-panel[data-fit-site] [data-crank] select{max-width:100%;flex:1}
    .engine-panel[data-fit-site] [data-fasteners] select{padding-left:5px}
    .engine-panel[data-seal-tool] .ref-row{margin-top:4px}
    .engine-panel[data-seal-tool] .frame-info{min-height:44px;margin-top:5px;font-size:13px}
    .engine-panel[data-seal-tool] [data-crank] select{max-width:100%;flex:1}
    .engine-panel [data-seal-tools] button[aria-pressed=true]{border-color:#ffab58;color:#ffb977;background:#493222}
    .engine-panel[data-pan-view] .ref-row{margin-top:4px}
    .engine-panel[data-pan-view] .frame-info{min-height:44px;margin-top:5px;font-size:13px}
    .engine-panel[data-pan-view] [data-crank] select{max-width:100%;flex:1}
    .engine-panel [data-pan-views] select{flex:1;min-width:0}
    </style><div class="ref-row frame-actions">
    <select aria-label="Assembly stage" style="min-width:0;flex:1">
      <option value="shaft">1 · Crank into LH</option>
      <option value="case">2 · Join RH</option>
      <option value="main">3 · Main bolts</option>
      <option value="upper">4 · Upper bolts</option>
      <option value="seal">5 · Rear seal</option>
      <option value="pan">Oil pans</option>
    </select>
    <button type="button" data-assembly-approach>Near seat</button>
    <button type="button" data-assembly-advance>Seat</button>
  </div>
  <div class="ref-row frame-actions" data-pan-views hidden>
    <select data-pan-view aria-label="Pan view">
     <option value="joint">Approach</option>
     <option value="block">Block face</option>
     <option value="land">Gasket</option>
     <option value="section">Section</option>
     <option value="detail">Groove</option>
     <option value="bolts">Bolt map</option>
     <option value="seat">Bolt detail</option>
     <option value="sump">Lower pan fit</option>
     <option value="inside">Inside sump</option>
     <option value="lower">Lower bolt map</option>
     <option value="drain">Drain plug</option>
    </select>
    <select data-sump-site aria-label="Lower pan bolt" hidden></select>
    <select data-pan-ring aria-label="Transfer ring"></select>
    <select data-pan-site aria-label="Upper pan bolt" hidden></select>
  </div>
  <div class="ref-row frame-actions" data-fasteners hidden>
    <select aria-label="Bolt station" data-fit-site style="min-width:0;flex:1.35"></select>
    <select aria-label="Bolt view" data-fit-view style="min-width:0;flex:1">
      <option value="section">Section</option>
      <option value="head">Head</option>
      <option value="block">Case</option>
    </select>
    <button type="button" data-fit-socket>Socket OD</button>
  </div>
  <div class="ref-row frame-actions" data-seal-tools hidden>
    <button data-tool-view="bare">Seal</button>
    <button data-tool-view="guide">Guide</button>
    <button data-tool-view="driver">Driver</button>
    <button data-tool-view="section">Section</button>
    <button data-tool-view="lip">Lip</button>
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
  const pan = panInstall(root, panel, el, refresh, (value) =>
    set("pan", value),
  );
  const tools = sealTools(root, panel, el, refresh);
  const bolts = caseInstall(
    panel,
    root,
    el,
    refresh,
    (stage, value, seat, probe, reframe) => {
      set(stage, value, seat, probe);
      refresh(reframe);
    },
  );
  function set(stage, value, seat, probe = false) {
    pose =
      stage === "pan"
        ? pan.set(value)
        : isFastenerStage(stage)
          ? bolts.set(stage, value, seat, probe)
          : assemblyPose(report, stage, value);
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
    pan.reset(params);
    tools.reset(params);
    bolts.reset(params);
    set(
      params.get("stage"),
      params.get("travel"),
      params.get("seat"),
      params.get("socket") === "1",
    );
  }
  set("shaft", 0);
  select.onchange = () => {
    set(select.value, 0);
    refresh(true);
  };
  slider.oninput = () => {
    set(pose.stage, slider.value, pose.row?.site);
    refresh(!!pose.row || tools.lip || (pan.active && pan.follow));
  };
  near.onclick = () => {
    set(
      pose.stage,
      pose.travel ? 0 : pose.max - (pose.showSeal ? 9.5 : 2),
      pose.row?.site,
    );
    refresh(!!pose.row || tools.lip || (pan.active && pan.follow));
  };
  advance.onclick = () => {
    const next = !pose.remaining;
    if (!next) set(pose.stage, pose.max, pose.row?.site);
    else if (tools.setup) {
      tools.drive();
      set("seal", 0);
    } else if (pan.active) {
      pan.next();
      set("pan", 0);
    } else if (pose.row) {
      const row = bolts.next();
      if (row) set(row.figure ? "main" : "upper", 0, row.site);
      else set("seal", 0);
    } else set({ shaft: "case", case: "main", seal: "shaft" }[pose.stage], 0);
    refresh(next || !!pose.row || tools.lip || (pan.active && pan.follow));
  };
  function place(o, id, tint) {
    if (pan.active) return pan.place(o, id);
    if (tools.section || (tools.setup && id === layout.seal)) return;
    if (bolts.place(o, id, tint, pose)) return;
    const group = groups.get(id);
    o.visible = assemblyVisible(group, pose);
    if (!o.visible) return;
    placeLift(o.position, group, pose);
    if (group === "seal" || (!pose.showSeal && bearings.has(id)))
      o.material = tint(o.material);
  }
  function direction() {
    if (pan.active) return pan.direction();
    if (tools.active) return tools.direction();
    if (pose.row) return bolts.direction();
    return pose.showSeal
      ? [0.68, 0.24, -1]
      : pose.showRH
        ? [1, 0.2, -0.35]
        : [1, 0.55, -0.34];
  }
  function bounds(box, root) {
    if (pan.active) return pan.bounds(box);
    if (tools.active) return tools.bounds(box);
    if (pose.row) return bolts.bounds(box, root);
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
    if (pan.active) return pan.describe(selected, manual, review, link);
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
        "Crank seated. Seven RH shells move with the case. Sealant omitted.";
    } else if (pose.row) {
      [title, caption] = bolts.caption();
    } else if (tools.active) {
      [title, caption] = tools.caption();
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
        "New seal after case fastening. Rigid lip and estimated seating depth.";
    } else if (id) {
      title = data.feature || data.part || id;
      caption = id + " · " + offset;
    }
    info.querySelector("strong").textContent = title;
    info.querySelector("span").textContent = caption;
    panel.querySelector("[data-ref]").href =
      manual +
      "#page=" +
      { shaft: 209, case: 210, main: 210, upper: 212, seal: 212 }[stage];
    review.href = tools.active
      ? "./seal-tools.json"
      : pose.row
        ? "./case-install.json"
        : "./crank-assembly.json";
    review.textContent = "Fit checks";
    link.href = "./assets/ez36-internals.glb";
    link.download = "ez36-internals.glb";
  }
  function controls(enabled) {
    el.hidden = !enabled;
    bolts.controls(enabled, pose);
    tools.controls(enabled, pose);
    pan.show(enabled, pose);
    if (pan.active && !pose.remaining)
      advance.textContent = pan.canAdvance ? "Next bolt" : "Restart";
    if (pose.showSeal && !pose.remaining)
      advance.textContent = tools.setup ? "Driver" : "Restart";
  }
  return {
    el,
    controls,
    reset,
    place,
    direction,
    bounds,
    describe,
    get pan() {
      return pose.stage === "pan";
    },
  };
}
