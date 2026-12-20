import {
  Group,
  Mesh,
  Vector3,
  Quaternion,
  MeshStandardMaterial,
  LatheGeometry,
  Vector2,
  Line,
  BufferGeometry,
  LineDashedMaterial,
  DoubleSide,
} from "three";
import { crankMM } from "./engine-report.json";
import { reviewModes, createReview } from "./tool-review.js";
import tools from "./dist/switch-tools.json";
import paths from "./dist/access06.json";
import lead from "./dist/e11.json";
const terminalStudy = {
  ids: [],
  stops: [0, 20, 48, 80],
  pivot: [-199, -141, -117.1],
  poses: lead.gaps.map(([x, gap, id]) => [x, 0, 0, gap, id]),
};
function sampleLead(moving, cleanup) {
  const finishes = {
    "Natural sleeve": [0xded9c4, 0, 0.47],
    "Tin receptacle": [0xbfc8cd, 0.84, 0.32],
    Copper: [0xd98e57, 0.88, 0.32],
    "Green insulation": [0x147040, 0, 0.5],
    "Orange stripe": [0xff832c, 0, 0.5],
  };
  for (const [label, [v, f]] of Object.entries(lead.meshes)) {
    const [color, metalness, roughness] = finishes[label];
    const geo = new BufferGeometry().setFromPoints(v.map(mm));
    geo.setIndex(f.flat());
    geo.computeVertexNormals();
    const mat = new MeshStandardMaterial({
      color,
      metalness,
      roughness,
      flatShading: true,
    });
    const sample = new Mesh(geo, mat);
    sample.name = label;
    sample.position.copy(crank);
    moving.add(sample);
    cleanup.push(geo, mat);
  }
}

const mm = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
const crank = mm(crankMM),
  axis = new Vector3(1, 0, 0);

// Use the exact checked poses. A disposable group keeps inspection transforms
// off the installed objects, including when the user changes systems mid-step.
export function accessStudy({ cam, panel, root, draw, frame, finish }) {
  const ui = document.createElement("div");
  ui.hidden = true;
  ui.innerHTML = `<div class="ref-title"><b>Engine fit · Preview</b><a href="./systems/sender06.html" style="font-size:12px;color:#ffb473">Evidence</a><button data-exit>Back to engine</button></div>
  <div class="ref-row"><select aria-label="Access study" style="flex:1;min-width:0"><option value="drive">Exhaust · Tool fit</option><option value="saddle">Front mount · Tool fit</option><option value="brace">Front mount · Brace trial</option><option value="joint">Front mount · Hardware</option><option value="mounts">Engine roll · First contact</option><option value="coupled">Switch + socket · 26 mm</option><option value="threads">Exhaust · Stud threads</option><option value="flangeLH">LH head · Exhaust flange</option><option value="flange">RH head · Exhaust flange</option><option value="cover">Cover · 39 fasteners</option><option value="seal">Cover · Sealant</option><option value="axis">Switch · Photo fit</option><option value="filter">Filter + cup</option><option value="switch">Pressure switch</option><option value="socket">Socket fit · 34 mm</option><option value="e11">E11 · Wire sample</option><option value="loom">E11 · Installed branch</option><option value="special">Switch socket · 4300H</option><option value="small">24 mm comparison · 4300H</option><option value="deep">Deep socket · 4300M</option><option value="foot">Crowfoot · 540/26</option><option value="tilt">Socket pitch</option><option value="spacing">Axis spacing</option></select><button data-near>Closest</button><button data-view>Wide</button></div>
  <div data-compare hidden style="margin-bottom:6px"><select aria-label="Study location" style="width:100%;font-size:14px"></select>
  <div class="ref-row" data-saddle hidden><select aria-label="Mount socket" style="flex:1;min-width:0"><option value="short">27 mm short</option><option value="deep">55 mm deep</option><option value="long">Deep + 150 mm bar</option></select><select aria-label="Mount tool motion" style="flex:1;min-width:0"><option value="entry">Socket entry</option><option value="swing">Handle swing</option><option value="connected">Connected entry</option></select></div>
  <div class="ref-row" data-tools><select aria-label="Socket setup" style="flex:1;min-width:0"><option value="short">27 mm short</option><option value="deep">55 mm deep</option><option value="long">Deep + 150 mm bar</option></select><select aria-label="Tool motion" style="flex:1;min-width:0"><option value="entry">Straight entry</option><option value="offset">Offset entry</option><option value="swing">Ratchet swing</option></select></div></div>
  <div data-station hidden><select style="width:100%;font-size:14px" aria-label="Exhaust fastener"></select></div>
  <div class="at-note" style="line-height:1.4;height:auto;white-space:normal" data-phase></div>
  <div class="ref-row"><button data-prev aria-label="Previous position">‹</button><input style="flex:1;min-width:0;accent-color:#ffaf55" aria-label="Extraction position" type="range" min="0" value="0" step="1"><button data-next>Next ›</button></div>
  <div style="font-size:12px;color:#ffba80" data-gap></div>
  <div class="at-note" style="line-height:1.4;height:auto;white-space:normal" data-limit></div>`;
  panel.append(ui);
  const $ = (q) => ui.querySelector(q),
    slider = $("input"),
    select = $("select");
  let review,
    data,
    objects,
    stage,
    moving,
    center,
    wide,
    hidden,
    cleanup,
    visibility;
  const nearby = new Map();
  let nearest;
  function close() {
    if (!stage) return;
    root.remove(stage);
    nearby.clear();
    objects.forEach((m, i) => (m.visible = visibility[i]));
    for (const item of cleanup) item.dispose();
    for (const [node, value] of hidden) node.hidden = value;
    ui.hidden = true;
    review = stage = data = objects = moving = null;
  }
  function position(refit = true, initial = false) {
    if (review) {
      const i = +slider.value;
      review.position(i, wide, refit, initial);
      if (select.value === "axis")
        $("[data-near]").textContent = i === 0 ? "Photo 209" : "Installed";
      $("[data-prev]").disabled = i === 0;
      $("[data-next]").textContent = i === review.max ? "Reset" : "Next ›";
      slider.setAttribute("aria-valuetext", $("[data-phase]").textContent);
      draw();
      return;
    }
    const i = +slider.value,
      [x, z, degrees, bareGap, bareId] = data.poses[i];
    const [gap, id] =
      select.value === "coupled" && tools.coupled[i][0] <= bareGap
        ? tools.coupled[i]
        : [bareGap, bareId];
    const [_, release, corner, end] = data.stops;
    const q = new Quaternion().setFromAxisAngle(
      axis,
      (degrees * Math.PI) / 180,
    );
    moving.quaternion.copy(q);
    moving.position
      .copy(center)
      .sub(center.clone().applyQuaternion(q))
      .add(mm([-x, 0, z]));
    const leadView = data === terminalStudy;
    if (select.value === "coupled") {
      for (const [o, original] of nearby)
        o.material = o.userData.occurrence === id ? nearest : original;
    }
    const phase =
      i === 0
        ? "Seated"
        : i <= release
          ? "Thread travel"
          : i <= corner
            ? "Withdraw"
            : "Lower";
    $("[data-phase]").textContent =
      phase +
      " · " +
      x.toFixed(1) +
      " mm out · " +
      Math.abs(z).toFixed(1) +
      " mm " +
      (z > 0 ? "up" : "down");
    $("[data-gap]").textContent =
      gap.toFixed(2) +
      " mm modeled gap · " +
      (objects.find((o) => o.userData.occurrence === id)?.userData.label || id);
    if (leadView) {
      $("[data-phase]").textContent =
        "E11 · " + x.toFixed(1) + " mm withdrawal";
      $("[data-gap]").textContent = "GOr · Green / orange · Natural connector";
      $("[data-limit]").textContent =
        "2.06 mm OD estimated · Sample ends before the loom";
    }
    $("[data-prev]").disabled = i === 0;
    $("[data-next]").textContent = i === end ? "Reset" : "Next ›";
    slider.setAttribute("aria-valuetext", $("[data-phase]").textContent);
    if (refit) {
      const isSwitch = select.value !== "filter";
      const target = crank
        .clone()
        .add(
          mm(
            leadView
              ? [-211, -141, -117.1]
              : isSwitch
                ? [-180, -141, -114]
                : [-255, -152, -171],
          ),
        );
      target.add(
        mm(
          wide
            ? [-data.poses[corner][0] / 2, 0, data.poses[end][1] / 2]
            : [-x, 0, z],
        ),
      );
      const size = leadView
        ? wide
          ? 1.14
          : 0.67
        : wide
          ? 6.4
          : isSwitch
            ? 1.24
            : 2.34;
      frame(
        target.multiplyScalar(10),
        size,
        (initial
          ? new Vector3(
              leadView ? 0.2 : -0.66,
              isSwitch ? 0.12 : -0.38,
              1,
            ).normalize()
          : cam.getWorldDirection(new Vector3()).negate()
        ).multiplyScalar(78),
      );
    }
    draw();
  }
  function open(key, parts) {
    close();
    objects = parts;
    visibility = objects.map((m) => m.visible);
    for (const m of objects) m.visible = false;
    hidden = [...panel.children]
      .filter((n) => n !== ui)
      .map((n) => [n, n.hidden]);
    hidden.forEach(([n]) => (n.hidden = true));
    ui.hidden = false;
    const staticCup = key === "socket";
    const reviewing = reviewModes.includes(key);
    data =
      key === "e11"
        ? terminalStudy
        : staticCup || reviewing || key === "coupled"
          ? paths.switch
          : paths[key];
    slider.parentNode.hidden = staticCup;
    $("[data-near]").textContent = key === "mounts" ? "Contact" : "Closest";
    $("[data-near]").hidden =
      (reviewing && !["axis", "mounts"].includes(key)) ||
      staticCup ||
      data === terminalStudy;
    $("[data-view]").hidden = staticCup;
    select.value = key;
    $("[data-compare]").hidden = ![
      "mounts",
      "drive",
      "joint",
      "saddle",
      "brace",
    ].includes(key);
    $("[data-saddle]").hidden = key !== "saddle";
    $("[data-tools]").hidden = key !== "drive";
    $("[data-compare]").onchange = () => {
      review.configure();
      slider.max = review.max;
      slider.value = review.initial;
      position(true, true);
    };
    $("[data-station]").hidden = key !== "threads";
    $("[data-station] select").onchange = () => {
      slider.value = 0;
      position(true, true);
    };
    center = crank.clone().add(mm(data.pivot));
    slider.max = data.poses.length - 1;
    slider.value = 0;
    wide = false;
    $("[data-view]").textContent = "Wide";
    const filter = key === "filter";
    $("[data-limit]").textContent =
      "Under cover off · " +
      (filter ? "Cup envelope estimated" : "Bare switch · No wire") +
      " · Clearance study only";
    stage = new Group();
    moving = new Group();
    stage.add(moving);
    root.add(stage);
    const shell = new MeshStandardMaterial({
      color: 0xb8cad4,
      metalness: 0.36,
      roughness: 0.56,
      transparent: true,
      opacity: 0.18,
      depthWrite: false,
    });
    const highlight = new MeshStandardMaterial({
      color: 0xed9c38,
      metalness: 0.55,
      roughness: 0.34,
    });
    const tool = new MeshStandardMaterial({
      color: 0x41c9ed,
      metalness: 0.28,
      roughness: 0.33,
      transparent: true,
      opacity: 0.58,
      depthWrite: false,
      side: DoubleSide,
    });
    cleanup = [shell, highlight, tool];
    if (key === "coupled") {
      nearest = new MeshStandardMaterial({
        color: 0xe96b3f,
        metalness: 0.32,
        roughness: 0.44,
        emissive: 0x471305,
      });
      cleanup.push(nearest);
    }
    if (reviewing) {
      review = createReview(key, {
        stage,
        cleanup,
        tool,
        mm,
        center,
        crank,
        frame,
        cam,
        ui,
      });
      slider.max = review.max;
      slider.value = review.initial;
    }
    const context = new Set([
      ...paths.filter.ids,
      ...paths.switch.ids,
      ...(staticCup ? data.socketContacts : []),
      ...(key === "coupled" || staticCup
        ? tools.coupled.map((row) => row[1])
        : []),
      ...(key === "coupled" || staticCup || key === "switch"
        ? [
            "ez.RH.cover.flange",
            "ez.RH.cover.seal",
            "ez.RH.valve.cover",
            "ez.RH.cam.carrier.0.-1.hex",
            "ez.RH.cylinder.head",
            "ez.RH.exhaust.mounting.face",
            "h6.RH.head.flange",
            "h6.RH.manifold.gasket",
          ]
        : []),
      ...data.poses.map((p) => p[4]),
      "ez.centre.cooler.connector",
      "ez.centre.cooler.mount",
      "ez.centre.heat.exchanger",
      "ez.centre.pressure.boss",
      "ez.centre.pressure.port",
      "ez.centre.timing.cover",
      "ez.centre.upper.pan.flange",
      "ez.centre.upper.oil.pan",
      "ez.centre.lower.oil.pan",
      "ez.centre.chain.case.seal",
      "ref.RH.front.inner",
    ]);
    for (const src of parts) {
      const id = src.userData.occurrence;
      const branch = id.startsWith("p06.e11.");
      if (
        review?.omit(id) ||
        (!context.has(id) && !review?.includes(id) && !(filter && branch))
      )
        continue;
      const o = src.clone(false);
      o.visible = true;
      if (!review && data.ids.includes(id)) {
        if (
          id === "ez.centre.spin.on.filter" ||
          id === "ez.centre.oil.pressure.switch"
        )
          o.material = highlight;
        moving.add(o);
      } else {
        if (
          (!branch && !id.startsWith("ez.") && !id.startsWith("oil.")) ||
          /timing.cover|upper.pan|upper.oil|lower.oil/.test(id)
        )
          o.material = shell;
        review?.register(id, o, shell, src.material);
        if (key === "coupled") nearby.set(o, o.material);
        stage.add(o);
      }
    }
    if (review) {
      position(true, true);
      return;
    }
    if (moving.children.length !== data.ids.length)
      throw Error("Access selection incomplete");
    if (data === terminalStudy) sampleLead(moving, cleanup);
    if (key === "coupled") {
      const [v, f] = tools.special.mesh;
      const geo = new BufferGeometry().setFromPoints(v.map(mm));
      geo.setIndex(f.flat());
      geo.computeVertexNormals();
      tool.flatShading = true;
      const cup = new Mesh(geo, tool);
      cup.position.copy(center);
      moving.add(cup);
      cleanup.push(geo);
      $("[data-limit]").textContent =
        "Orange marks nearest part · 4300H-26 · E11 and under cover off · Driver omitted";
    }
    if (filter || staticCup) {
      if (staticCup && data.socketContacts.length) tool.color.setHex(0xe53d35);
      const profile = (
        staticCup
          ? [
              [0, -58],
              [17, -58],
              [17, -2],
              [15.05, -2],
              [15.05, -54],
              [0, -54],
            ]
          : [
              [0, -300],
              [43, -300],
              [43, -269],
              [40.25, -269],
              [40.25, -296],
              [0, -296],
            ]
      ).map(([r, x]) => new Vector2(r * 0.001, x * 0.001));
      const geo = new LatheGeometry(profile, 96);
      const cup = new Mesh(geo, tool);
      cup.rotation.z = -Math.PI / 2;
      cup.position.copy(center);
      moving.add(cup);
      cleanup.push(geo);
    }
    const trace = new BufferGeometry().setFromPoints(
      data.poses
        .filter((p, i) => i >= data.stops[1] || i === 0)
        .map(([x, z]) => {
          return crank
            .clone()
            .add(
              mm([
                -(filter ? 255 : 180) - x,
                filter ? -152 : -141,
                (filter ? -171 : -114) + z,
              ]),
            );
        }),
    );
    const mat = new LineDashedMaterial({
      color: 0xffb862,
      dashSize: 0.007,
      gapSize: 0.005,
    });
    const line = new Line(trace, mat);
    line.computeLineDistances();
    stage.add(line);
    cleanup.push(trace, mat);
    if (data === terminalStudy) line.visible = false;
    position(true, true);
    if (staticCup) {
      line.visible = false;
      $("[data-phase]").textContent = "Straight socket · Estimated 34 × 56 mm";
      $("[data-gap]").textContent = data.socketContacts.length
        ? "Seated envelope blocked"
        : "Seated envelope clear";
      $("[data-limit]").textContent =
        data.socketContacts.length +
        " modeled contacts · Verify tool and port position";
      draw();
    }
  }
  select.onchange = () => open(select.value, objects);
  slider.oninput = () => position(!wide);
  slider.onchange = () => position();
  $("[data-view]").onclick = () => {
    wide = !wide;
    $("[data-view]").textContent = wide ? "Close-up" : "Wide";
    position();
  };
  $("[data-exit]").onclick = () => finish();
  $("[data-next]").onclick = () => {
    slider.value = (review || data).stops.find((i) => i > +slider.value) ?? 0;
    position();
  };
  $("[data-prev]").onclick = () => {
    slider.value =
      (review || data).stops.findLast((i) => i < +slider.value) ?? 0;
    position();
  };
  $("[data-near]").onclick = () => {
    if (select.value === "mounts") {
      slider.value = review.initial;
      position();
      return;
    }
    if (select.value === "axis") {
      slider.value = +slider.value === 0 ? review.initial : 0;
      position();
      return;
    }
    if (select.value === "coupled") {
      const gap = (i) => Math.min(tools.coupled[i][0], data.poses[i][3]);
      slider.value = tools.coupled.reduce(
        (best, _, i) => (gap(i) < gap(best) ? i : best),
        0,
      );
      position();
      return;
    }
    slider.value = data.poses.reduce(
      (min, p, i) => (p[3] < data.poses[min][3] ? i : min),
      0,
    );
    position();
  };
  return {
    open,
    close,
    get active() {
      return !!stage;
    },
    get height() {
      if (review) return review.height;
      if (data === terminalStudy) return wide ? 1.14 : 0.67;
      return wide ? 6.4 : select.value !== "filter" ? 1.24 : 2.34;
    },
  };
}
