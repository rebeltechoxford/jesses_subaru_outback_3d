import { MeshBasicMaterial, Vector3 } from "three";
import { mainShells } from "./main-shells.js";
import { crankAssembly } from "./crank-assembly.js";
import { crankLift } from "./crank-lift.js";
import fit from "./dist/seam-fit.json";

// The inspection layer replaces crossing solids in this view only.
export function caseSeam(panel, root, shell, refresh, record) {
  const get = (s) => panel.querySelector(s);
  get("[data-crank]").insertAdjacentHTML(
    "afterend",
    `
    <div class="ref-row frame-actions" hidden data-land>
      <select aria-label="Seal track" style="flex:1;min-width:0" data-track>
        <option value="">All 16 tracks</option>
        ${fit.traces
          .map(
            ({ id }) =>
              '<option value="' +
              id +
              '">' +
              (id === "crown"
                ? "Upper run"
                : id === "return"
                  ? "Rear return"
                  : id.replace(".", " · ") +
                    (id.startsWith("M7.") ? " · rear" : "")) +
              "</option>",
          )
          .join("")}
      </select><button data-stock aria-pressed="false">Show finish</button>
    </div>
    <div class="ref-row frame-actions" hidden data-division>
      <select data-owner aria-label="Rear web owner" style="flex:1;min-width:0">
        <option value="">All three sections</option><option value="RH">Right bank</option>
        <option value="LH">Left bank</option><option value="pan">Upper oil pan</option>
      </select><button data-bare aria-pressed="false">Show finish</button>
    </div>
    <div class="ref-row" hidden data-open-bank>
      <label for="rh-travel">RH gap</label>
      <input id="rh-travel" style="flex:1;min-width:44px;accent-color:#ffa44c" type="range"
        min="0" max="${fit.translation.endMM}" step="${fit.translation.stepMM}" value="110">
      <span data-mm></span>
    </div>`,
  );
  const assembly = crankAssembly(panel, root, refresh);
  const lift = crankLift(panel, refresh);
  const bearings = mainShells(panel, refresh, record);
  const track = get("[data-track]"),
    owner = get("[data-owner]"),
    slider = get("#rh-travel");
  const active = () =>
    ["seam", "parting", "web", "lift", "assemble", "shells"].includes(shell.value);
  const pigment = new MeshBasicMaterial({ color: 0xff710b });
  const narrow = new MeshBasicMaterial({ color: 0xe21e50 });
  const tone = new Map();
  // The shells and seal already use the orange group marker. Keep the
  // selected surface distinct while preserving its mapped finish.
  const picked = new Map();
  function focus(material) {
    if (!picked.has(material)) {
      const mat = material.clone();
      mat.emissive.setHex(0x009ed6);
      mat.emissiveIntensity = 1.3;
      picked.set(material, mat);
    }
    return picked.get(material);
  }
  function shade(original, tag) {
    if (!tone.has(original)) tone.set(original, {});
    const palette = tone.get(original);
    if (!palette[tag]) {
      const mat = original.clone();
      mat.color.setHex({ RH: 0xed792e, LH: 0x399fcb, pan: 0x737985 }[tag]);
      palette[tag] = mat;
    }
    return palette[tag];
  }
  function setFinish(b, on) {
    b.setAttribute("aria-pressed", String(on));
    b.textContent = on ? "Show colors" : "Show finish";
  }
  const stock = get("[data-stock]"),
    bare = get("[data-bare]");
  for (const btn of [stock, bare])
    btn.onclick = () => {
      setFinish(btn, btn.getAttribute("aria-pressed") !== "true");
      refresh(false);
    };
  track.onchange = owner.onchange = () => refresh(true);
  slider.oninput = () => refresh(false);
  const printed = (b) => b.getAttribute("aria-pressed") === "true";
  function reset(params) {
    assembly.reset(params);
    lift.reset(params);
    bearings.reset(params);
    for (const [control, param] of [
      [track, "seat"],
      [owner, "owner"],
    ]) {
      control.value = params.get(param) || "";
      if (control.selectedIndex < 0) control.selectedIndex = 0;
    }
    const t = Number(params.get("gap"));
    slider.value = params.has("gap") && Number.isFinite(t) ? String(t) : "110";
    for (const btn of [stock, bare]) setFinish(btn, false);
  }
  function place(p, selected, tint) {
    const { o, base, orientation, key, material } = p,
      d = o.userData,
      id = d.occurrence;
    o.position.copy(base);
    if (orientation) o.quaternion.copy(orientation);
    o.visible = false;
    o.material = material;
    if (shell.value === "assemble") {
      assembly.place(o, id, tint);
      if(o === selected) o.material = focus(material);
      return;
    }
    if (shell.value === "lift" || shell.value === "shells") {
      if (shell.value === "lift") lift.place(o, id, tint);
      else bearings.place(o, id);
      if (o === selected) o.material = focus(material);
      return;
    }
    const tag = fit.owners[id];
    if (shell.value === "seam") {
      const label = d.sealTrack;
      o.visible = !!label || (key === "section" && d.channel === "RH");
      if (label && !printed(stock) && (!track.value || track.value === label))
        o.material = label.startsWith("M7.") ? narrow : pigment;
    } else if (shell.value === "web") {
      o.visible = !!tag && (!owner.value || tag === owner.value);
      if (o.visible && !printed(bare)) o.material = shade(material, tag);
    } else {
      const side =
        tag ||
        (key === "section"
          ? d.channel
          : id?.startsWith("ezi.main.")
            ? id.split(".").at(-1)
            : null);
      o.visible =
        side === "RH" ||
        side === "LH" ||
        (key === "internal" && d.body === "crank") ||
        [
          "ez.centre.crank.outlet",
          "ez.centre.crank.snout",
          fit.translation.seal,
        ].includes(id);
      if (side === "RH") o.position.x -= slider.valueAsNumber / 1000;
      if (o.visible && (d.body === "mains" || id === fit.translation.seal))
        o.material = tint(material);
    }
    if (o === selected) o.material = tint(material);
  }
  function bounds(box, parts, root) {
    if (shell.value === "assemble") assembly.bounds(box, root);
    if (shell.value === "lift") lift.bounds(box, root);
    if (shell.value === "shells") bearings.bounds(box, root);
    if (shell.value === "seam" && track.value) {
      const focus = parts.find((p) => p.o.userData.sealTrack === track.value).o;
      box.setFromObject(focus, true);
      box.expandByScalar(track.value === "crown" ? 0.018 : 0.008);
    }
    if (shell.value === "parting") {
      // Framing stays fixed when scrubbing, including after a resize.
      box.expandByPoint(root.localToWorld(new Vector3(-0.342, 0, 0)));
    }
  }
  function controls(enabled) {
    bearings.el.hidden = !enabled || shell.value !== "shells";
    assembly.controls(enabled && shell.value === "assemble");
    lift.el.hidden = !enabled || shell.value !== "lift";
    get("[data-land]").hidden = !enabled || shell.value !== "seam";
    get("[data-division]").hidden = !enabled || shell.value !== "web";
    get("[data-open-bank]").hidden = !enabled || shell.value !== "parting";
  }
  function describe(parts, selected, manual, review, link) {
    const d = selected?.userData;
    const id = d?.occurrence;
    const visible = parts.filter((p) => p.o.visible);
    panel.dataset.seamCount = visible.length;
    if (shell.value === "shells")
      return bearings.describe(selected, manual, review, link);
    if (shell.value === "assemble")
      return assembly.describe(selected, manual, review, link);
    if (shell.value === "lift")
      return lift.describe(selected, manual, review, link);
    let title, caption;
    if (shell.value === "seam") {
      const row = fit.traces.find(
        (r) => r.id === (d?.sealTrack || track.value),
      );
      title = row
        ? visible.find((p) => p.o.userData.sealTrack === row.id).o.userData.part
        : "RH face · Front to left";
      caption = row
        ? row.id.startsWith("M7.")
          ? `M7 land · ${row.nominalMarginMM.toFixed(3)} mm modeled margin at 1 mm width, ${row.upperMarginMM.toFixed(3)} mm at 1.2 mm. Fit estimated.`
          : "Modeled edge margin " +
            row.nominalMarginMM.toFixed(3) +
            " mm. Path estimated from ME-03431."
        : printed(stock)
          ? "Uncompressed liquid gasket shown on the open face. Finish and route estimated."
          : "Two runs and fourteen bolt rings. Pink marks the revised M7 lands. Select a track to zoom.";
    } else if (shell.value === "web") {
      const tag = fit.owners[id] || owner.value;
      title = tag
        ? { pan: "Upper pan", RH: "Right bank", LH: "Left bank" }[tag] +
          " · Rear web"
        : "Rear web · 36 features";
      caption =
        tag || printed(bare)
          ? "The three sections reproduce the installed web. Parting planes and pad ownership estimated."
          : "Orange · Right bank. Blue · Left bank. Gray · Upper pan. Select a section to inspect it.";
    } else {
      get("[data-mm]").textContent = slider.value + " mm";
      panel.dataset.rhTravel = String(slider.valueAsNumber);
      title = "RH half · Inspection only";
      caption =
        "The crank stays with the LH bank. Seven shells move with RH. External support and retention are unverified.";
      if (d?.body === "mains")
        caption =
          (id.endsWith(".RH")
            ? "Moves with the RH bank. "
            : "Remains with the LH bank. ") + d.basis;
      if (id === fit.translation.seal)
        caption =
          "Seal held with the shaft for inspection. Contact at the front shoulder is intentional.";
    }
    get(".frame-info strong").textContent = d?.part || d?.feature || title;
    get(".frame-info span").textContent = caption;
    get("[data-ref]").href =
      manual + "#page=" + (shell.value === "seam" ? 210 : 209);
    review.textContent = "Joint checks";
    review.href = "./seam-fit.json";
    link.href = "./assets/ez36-seam.glb";
    link.download = "ez36-seam.glb";
  }
  const bench = () =>
    shell.value === "shells"
      ? bearings.bench()
      : shell.value === "assemble" && assembly.pan ? 0
      : ["lift","assemble"].includes(shell.value)
        ? -Math.PI / 2
        : 0;
  return { assemblyAngle: assembly.direction, openTray: bearings.openTray, active, place, reset, bounds, controls, describe, bench, shellAngle: bearings.direction };
}
