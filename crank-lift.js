import { Vector3 } from "three";
import report from "./dist/crank-lift.json";
import { liftPose, liftGroups, placeLift } from "./crank-lift.mjs";

export function crankLift(panel, refresh) {
  const groups = liftGroups(report);
  const bearings = new Map(report.shells.map((row) => [row.id, row]));
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.liftControls = "";
  el.innerHTML = `<div class="ref-row frame-actions">
    <select aria-label="Lift stage" style="min-width:0;flex:1">
      <option value="case">1 · RH case</option>
      <option value="seal">2 · Rear seal</option>
      <option value="shaft">3 · Crank lift</option>
    </select>
    <button type="button" data-upper-bank aria-pressed="false">Show RH</button>
  </div>
  <div class="ref-row">
    <label for="lift-mm">Lift</label>
    <input id="lift-mm" type="range" min="0" step="${report.stepMM}" style="min-width:32px;flex:1;accent-color:#ffa44c">
    <span style="min-width:65px;text-align:right;font-variant-numeric:tabular-nums"></span>
  </div>`;
  panel.querySelector("[data-crank]").after(el);
  const select = el.querySelector("select"),
    toggle = el.querySelector("button"),
    slider = el.querySelector("input");
  let pose, showRH;
  function set(stage, value, both = false) {
    pose = liftPose(report, stage, value);
    showRH = pose.stage === "case" || both;
    select.value = pose.stage;
    slider.max = pose.max;
    slider.value = pose.distance;
    toggle.hidden = pose.stage === "case";
    toggle.textContent = showRH ? "Hide RH" : "Show RH";
    toggle.setAttribute("aria-pressed", String(showRH));
    el.querySelector("label").textContent = {
      case: "RH gap",
      seal: "Seal",
      shaft: "Lift",
    }[pose.stage];
    el.querySelector("span").textContent = pose.distance + " mm";
    slider.setAttribute("aria-valuetext", pose.distance + " mm");
  }
  function reset(params) {
    set(params.get("stage"), params.get("travel"), params.get("rh") === "1");
  }
  set("shaft");
  select.onchange = () => {
    set(select.value);
    refresh(true);
  };
  toggle.onclick = () => {
    set(pose.stage, pose.distance, !showRH);
    refresh(true);
  };
  slider.oninput = () => {
    set(pose.stage, slider.value, showRH);
    refresh(false);
  };
  function place(o, id, tint) {
    const group = groups.get(id);
    if (!group) return;
    o.visible = group !== "case" || showRH;
    placeLift(o.position, group, pose);
    if (group === "seal" || (pose.stage !== "seal" && bearings.has(id)))
      o.material = tint(o.material);
  }
  function bounds(box, root) {
    // Frame the whole checked range once, with a closer view of the outlet.
    const point = (x, y, z) =>
      root.localToWorld(new Vector3(x, y, z).multiplyScalar(0.001));
    if (pose.stage === "seal" && !showRH) {
      box.makeEmpty();
      box.expandByPoint(point(-83, -86, -244));
      box.expandByPoint(point(83, 79, -116));
    } else {
      if (showRH) box.expandByPoint(point(-442, 0, 0));
      if (pose.stage === "shaft") box.expandByPoint(point(-197, 0, 0));
      box.expandByPoint(point(0, 0, -231));
    }
  }
  function describe(selected, manual, review, link) {
    const data = selected?.userData;
    const id = data?.occurrence;
    const shell = bearings.get(id);
    const { stage, distance } = pose;
    const { seal, shaft } = report.stages;
    const info = panel.querySelector(".frame-info");
    let title, caption;
    if (stage === "case") {
      title = "RH up · Inspection only";
      caption =
        "Each bank keeps seven shells. The crank stays on the LH side. Support is assumed.";
    } else if (stage === "seal") {
      title = "Rear seal · Axial travel";
      const gap = distance - (seal.endMM - seal.axialGapMM);
      const lastTouch = Math.max(...Object.values(seal.lastTouchMM));
      caption =
        gap > 0
          ? `Seal is ${gap} mm beyond the shaft end. Lip shape and fit estimated.`
          : distance > lastTouch
            ? "The modeled seal has cleared both contact surfaces. Its axial span still reaches the end of the shaft."
            : distance > seal.lastTouchMM["ez.centre.crank.outlet"]
              ? "The lip has cleared the shaft. The seal still touches the housing in this model."
              : "Orange marks the seal. The lip and housing touch as it slides. No rubber deformation simulated.";
    } else {
      title = "Crank lift · Inspection only";
      const planeGap = distance - (shaft.endMM - shaft.splitPlaneBoundMM);
      caption =
        planeGap > 0
          ? `Modeled crank envelope clears the LH split plane by ${planeGap.toFixed(2)} mm. Support assumed.`
          : "Seal withdrawn. The crank and both ends move together. Seven orange shells stay on the LH side.";
    }
    if (shell) {
      title = "M" + shell.station + " · " + shell.bank + " shell";
      caption =
        (shell.bank === "RH"
          ? "Travels with the RH case. "
          : "Remains in the LH case. ") +
        (shell.station === 7
          ? "Thrust location disputed."
          : "Retention is assumed.");
    } else if (id === report.seal) {
      title = "Rear oil seal · 806786050";
      caption =
        "86 × 103 × 10 mm nominal. Lip profile and installed depth estimated.";
    } else if (id) {
      title = data.feature || data.part;
      caption =
        {
          case: "RH bank",
          fixed: "Stationary LH bank",
          shaft: "Crank assembly",
        }[groups.get(id)] +
        " · " +
        id;
    }
    info.querySelector("strong").textContent = title;
    info.querySelector("span").textContent = caption;
    panel.querySelector("[data-ref]").href =
      manual + "#page=" + (stage === "case" ? 208 : 209);
    review.href = "./crank-lift.json";
    review.textContent = "Lift checks";
    link.href = "./assets/ez36-internals.glb";
    link.download = "ez36-internals.glb";
  }
  return { el, reset, place, bounds, describe };
}
