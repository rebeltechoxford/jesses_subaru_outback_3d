import { remember } from "./resume.mjs";
import { practiceStore } from "./shell-practice.mjs";
import windowFit from "./dist/case-windows.json";
import audit from "./dist/journals.json";
import rodFit from "./dist/rod-fit.json";
import {
  Vector3,
  Mesh,
  Group,
  CylinderGeometry,
  SphereGeometry,
  MeshBasicMaterial,
  MeshStandardMaterial,
} from "three";

const rodModes = ["rod", "cap", "tools", "bays"];
import { idsFor } from "./rod-practice.mjs";
import { rodTray } from "./rod-tray.js";
const stageFor = (n) => rodFit.stages.find((s) => s.pair.includes(String(n)));
const blockedFor = (n) =>
  ["A", "B"].filter((key, i) => stageFor(n).atMid[n][i].length);
const pathLabel = (n) => {
  const blocked = blockedFor(n);
  if (blocked.length === 2) return "Both paths blocked.";
  if (!blocked.length) return "Both straight paths clear in this pose.";
  const letter = blocked[0],
    tag = rodFit.midpoints[idsFor(n)[letter]].blocker;
  return (
    (letter === "A" ? "B" : "A") +
    " clears. " +
    letter +
    " hits " +
    (tag ? tag.split(".")[1] + " case." : "the assembly.")
  );
};
const xyz = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
function socketPaths(root) {
  const layer = new Group();
  layer.visible = false;
  root.add(layer);
  const t = rodFit.tool;
  const steel = new MeshStandardMaterial({
    color: 0x98b5c8,
    metalness: 0.86,
    roughness: 0.3,
  });
  const red = new MeshBasicMaterial({
    color: 0xea251e,
    transparent: true,
    depthWrite: false,
    depthTest: false,
    toneMapped: false,
  });
  const amber = new MeshBasicMaterial({
    color: 0xff8119,
    transparent: true,
    opacity: 0.26,
    depthWrite: false,
  });
  const clear = amber.clone();
  clear.color.setHex(0x00a68c);
  clear.opacity = 0.54;
  const cylinder = (od, length) =>
    new CylinderGeometry(od * 0.0005, od * 0.0005, length * 0.001, 48);
  const face = cylinder(t.tipOD, t.transition),
    back = cylinder(t.backOD, t.length - t.transition),
    guide = cylinder(t.backOD, t.stroke);
  const point = new SphereGeometry(0.0046, 20, 14);
  const paths = Object.entries(rodFit.midpoints).map(([id, item]) => {
    const [, , n, , , index] = id.split(".");
    const guideMat = stageFor(n).atMid[n][index].length ? amber : clear;
    const g = new Group();
    const start = xyz(item.start),
      dir = xyz(item.tip).sub(start).normalize();
    g.position.copy(start);
    g.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), dir);
    for (const [geo, material, y] of [
      [face, steel, t.transition / 2],
      [back, steel, (t.length + t.transition) / 2],
      [guide, guideMat, t.length + t.stroke / 2],
    ]) {
      const o = new Mesh(geo, material);
      o.position.y = y * 0.001;
      g.add(o);
    }
    if (item.hit) {
      const dot = new Mesh(point, red);
      dot.position.y = item.depth * 0.001;
      dot.renderOrder = 60;
      g.add(dot);
    }
    layer.add(g);
    return { g, id };
  });
  const show = (n) => {
    layer.visible = !!n;
    if (n)
      for (const { g, id } of paths)
        g.visible = id.startsWith(idsFor(n).rod + ".");
  };
  show.frame = (box) => {
    for (const { g } of paths) if (g.visible) box.expandByObject(g, true);
  };
  return show;
}

const stations = Object.entries(audit.stations).map(([key, s]) => {
  const pin = key.startsWith("p"),
    n = Number(key.slice(1));
  return {
    ...s,
    key,
    pin,
    n,
    label: pin ? "Pin " + n + (n % 2 ? " RH" : " LH") : "Main " + n,
    sides: pin ? ["Rod", "Cap"] : ["LH", "RH"],
  };
});
const keyName = "ez36.journal-observations.v1";
const shaftFields = [
  ["penetrant", "Liquid penetrant inspection", "condition"],
  ["bend", "Bend"],
  ["thrust", "Crank endplay"],
];
function fieldsFor(s) {
  return [
    ["diameter", "Outside diameter"],
    ["round", "Out-of-roundness"],
    ["form", "Cylindricality"],
    ["oil", "Oil clearance"],
    ...(s.pin
      ? [
          ["side", "Rod side clearance"],
          ["capID", "Cap number and front mark", "identity"],
          ["boltA", "Bolt A position", "identity"],
          ["boltB", "Bolt B position", "identity"],
        ]
      : []),
    ...s.sides.flatMap((side, i) => [
      ["shell" + i, side + " shell thickness"],
      ["surface" + i, side + " shell condition", "condition"],
    ]),
  ];
}
const marks = ["", "Identified", "Review needed"];
const outcomes = ["", "No defect reported", "Review needed"];
function acceptable(v, [name, , type]) {
  if (type) return (type === "identity" ? marks : outcomes).includes(v);
  return (
    /^\d{1,3}(?:[.,]\d{1,6})?$/.test(v) &&
    (!["diameter", "shell0", "shell1"].includes(name) ||
      Number(v.replace(",", ".")) > 0)
  );
}
const training =
  "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73";
const css = `
dialog.ez-sheet{font:14px/1.45 system-ui,sans-serif;box-sizing:border-box;max-width:min(610px,96vw);width:100%;max-height:91dvh;overflow:auto;color:#e9eef3;background:#101a26;border:1px solid #42586e;border-radius:16px;padding:0;box-shadow:0 20px 80px #02060999;color-scheme:dark}
.ez-sheet::backdrop{background:#030910ab}
.ez-sheet .ez-header,.ez-sheet .ez-footer,.ez-sheet nav{display:flex;align-items:center;justify-content:space-between;gap:8px}
.ez-sheet .ez-header{position:sticky;top:0;background:#162436;padding:14px 18px;border-bottom:1px solid #394e62}
.ez-sheet .ez-header small{color:#a7bacb;letter-spacing:.12em;font-weight:600}
.ez-sheet h2{font-size:20px;margin:0}
.ez-sheet h3{font-size:15px;margin:15px 0 6px}
.ez-sheet p{margin:8px 0;color:#b7c8d9}
.ez-sheet .ez-section{padding:6px 18px 18px}
.ez-sheet a,.ez-sheet strong{color:#ffb56b}
.ez-sheet a{display:inline;padding:0;text-decoration:underline}
.ez-sheet nav{margin:8px 0}
.ez-sheet button,.ez-sheet select,.ez-sheet input{border:1px solid #47617b;border-radius:7px;padding:8px;color:inherit;box-sizing:border-box;background:#1d3045;font:inherit}
.ez-sheet input,.ez-sheet select{width:100%;min-width:0;font-variant-numeric:tabular-nums;background:#0a1420}
.ez-sheet input[aria-invalid=true],.ez-sheet select[data-alert=true]{border-color:#ff926e}
.ez-sheet label{display:grid;align-items:center;grid-template-columns:1fr minmax(130px,42%);gap:8px;margin:5px 0}
.ez-sheet .ez-footer{flex-wrap:wrap}
.ez-sheet .ez-footer span{flex:1 1 185px}
.ez-sheet .ez-footer{border-top:1px solid #334659;margin-top:14px;padding:10px 0;font-size:13px;background:#101a26;position:sticky;bottom:0}
.ez-sheet input,.ez-sheet select{scroll-margin-block:90px}
.ez-sheet button{cursor:pointer;white-space:nowrap}
.ez-sheet button:hover{background:#295074}
.ez-sheet summary{cursor:pointer;color:#ffc283}
.ez-sheet details{margin-top:12px}
.ez-sheet .ez-care{border-left:3px solid #eb9948;padding-left:10px}
@media(max-width:620px){.ez-sheet input,.ez-sheet select{font-size:16px}.ez-sheet label:has(select){grid-template-columns:1fr}.ez-sheet .ez-section{padding:6px 12px 15px}}
`;

export function journalStudy({
  openTray,
  panel,
  manual,
  refresh,
  stop,
  tint,
  kin,
  root,
}) {
  const showPaths = socketPaths(root);
  const row = document.createElement("div");
  row.className = "ref-row";
  row.hidden = true;
  row.dataset.journals = "";
  const opts = stations
    .map((s) => '<option value="' + s.key + '">' + s.label + "</option>")
    .join("");
  row.innerHTML =
    '<select aria-label="Journal station">' +
    opts +
    '</select><select aria-label="Journal view"><option value="shaft">Shaft</option><option value="bare">Isolate</option><option value="pair">Fitted</option><option value="split">Split</option><option value="rod">Rod</option><option value="cap">Cap split</option><option value="bays">Underside</option><option value="tools">E12 paths</option></select><button>Record</button><button data-rod-tray hidden aria-label="Connecting rod tray">Tray</button>';
  for (const el of row.querySelectorAll("select"))
    el.style.cssText =
      "background:#202d3d;border:1px solid #465769;padding:8px 2px;color:white;border-radius:6px;min-width:0;flex:1.28";
  const [picker, view] = row.querySelectorAll("select");
  const shell = panel.querySelector("[data-shell]");
  panel.querySelector("[data-station]").after(row);
  const dialog = document.createElement("dialog");
  dialog.className = "ez-sheet";
  dialog.setAttribute("aria-labelledby", "ez-sheet-name");
  document.body.append(dialog);
  const current = () => stations[picker.selectedIndex];
  function choose(key) {
    picker.value = stations.some((s) => s.key === key) ? key : "m1";
  }
  function normalize() {
    for (const opt of view.options)
      if (rodModes.includes(opt.value)) opt.disabled = !current().pin;
    if (!current().pin && rodModes.includes(view.value)) view.value = "shaft";
  }
  picker.onchange = view.onchange = () => {
    normalize();
    stop();
    refresh();
  };
  const kitButton = row.querySelector("[data-rod-tray]");
  function displayPin(key, mode) {
    stop();
    shell.value = "inspect";
    choose(key);
    view.value = mode;
    normalize();
    refresh();
  }
  const kit = rodTray({
    audit, fit: rodFit, row, stop,
    display: displayPin,
    record(key) {
      displayPin(key, "cap");
      row.querySelector("button").click();
      const input = dialog.querySelector('[data-field="' + key + '.capID"]');
      input.focus({ preventScroll: true });
      input.scrollIntoView({ block: "center" });
    },
  });
  kitButton.onclick = () => kit.open(current().key);
  let draft = {}, store;
  function sheet() {
    const s = current(),
      id = s.key;
    remember("sheet", id);
    const fields = [...shaftFields, ...fieldsFor(s)];
    const codes = fields.map((f) =>
      shaftFields.includes(f) ? "shaft." + f[0] : id + "." + f[0],
    );
    const inputs = (list) =>
      list
        .map((f) => {
          const code = codes[fields.indexOf(f)];
          const input = f[2]
            ? '<select data-field="' +
              code +
              '">' +
              (f[2] === "identity" ? marks : outcomes)
                .map(
                  (t) =>
                    '<option value="' +
                    t +
                    '">' +
                    (t || "Unknown") +
                    "</option>",
                )
                .join("") +
              "</select>"
            : '<input inputmode="decimal" autocomplete="off" maxlength="10" data-field="' +
              code +
              '" placeholder="Unknown">';
          return "<label>" + f[1] + input + "</label>";
        })
        .join("");
    const link = (pg, title) =>
      '<a target="_blank" rel="noopener" href="' +
      manual +
      "#page=" +
      pg +
      '">' +
      title +
      "</a>";
    dialog.innerHTML = `<style>${css}</style><div class="ez-header"><div><small>EZ36D · PHASE 06 PREVIEW</small><h2 id="ez-sheet-name">Crankshaft inspection</h2></div><button data-close>Close</button></div>
  <div class="ez-section">
  <nav><button data-back aria-label="Previous station">←</button><select aria-label="Record station">${opts}</select><button data-next aria-label="Next station">→</button></nav>
  <p><strong>${s.label}</strong> · Station ${picker.selectedIndex + 1} of 13 from the front. ${s.pin ? "Keep the rod and cap with cylinder " + s.n + "." : "LH and RH identify the two case halves."}</p>
  <p class="ez-care">Physical readings in mm only. Blanks stay unknown. No fit, machining or repair approval.</p>
  ${
    s.pin
      ? `<button data-kit>Practice · Pin ${s.n} rod tray</button><details><summary>Cap and bolt positions · #${s.n}</summary><p>Cap #${s.n} belongs with this rod. A and B are model labels for the two bolt seats, not factory markings. Select Cap split and tap each bolt to identify it.</p>
  <p>Study pair ${stageFor(s.n).pair.join(" + ")} · ${link(206, "ME-03423")} · ${link(207, "ME-03424–27")} · <a target="_blank" rel="noopener" href="${training.replace("page=73", "page=72")}">Photos 213–216</a>.</p>
  <p>${pathLabel(s.n)} These are simulated paths at the pair study angle. Verify opening dimensions, access and the fracture plane. <a href="./rod-fit.json" download>Tool checks</a></p></details>`
      : `<div class="ez-tray-links">Practice · M${s.n} <button data-half="0">LH tray</button> <button data-half="1">RH tray</button></div>`
  }
  <h3>Journal and bearing pair</h3>
  ${inputs(fields.slice(shaftFields.length))}
  <p>${link(222, "Wear · ME-114")} · ${s.pin ? link(221, "Rod bearings · ME-113") : link(223, "Main bearings · ME-115")}</p>
  <h3>Whole crankshaft · shared across stations</h3>
  ${inputs(shaftFields)}
  <p>${link(222, "Bend · ME-00598")} · ${link(223, "Endplay · ME-00600")}</p>
  <p>Thrust location unresolved. The model uses rear #7 from ${link(123, "ME-03958")}. ME-115 names the center. Confirm the actual bearing set.</p>
  <details><summary>Model dimensions and evidence</summary>
  <p>At 0° the modeled center is (${s.installedXYZ.join(", ")}) mm in vehicle coordinates. Estimated width ${s.width} mm. The digital surface spans Ø${s.envelopeOD} mm across corners and ${s.acrossFlats} mm across flats. This difference comes from the polygons.</p>
  <p>${link(228, "Crankshaft · ME-120")} · ${link(204, "Block · ME-96")} · <a target="_blank" rel="noopener" href="${training}">Subaru photos 219–220</a> · <a download href="./journals.json">Mesh audit</a></p></details>
  <div class="ez-footer"><span aria-live="polite" data-status></span><button data-read-saved hidden>Load saved copy</button><button data-export>Export JSON</button></div>
  </div>`;

    const q = (selector) => dialog.querySelector(selector);
    if (s.pin) q("[data-kit]").onclick = () => { dialog.close(); kit.open(id); };
    for (const b of dialog.querySelectorAll("[data-half]"))
      b.onclick = () => {
        dialog.close();
        openTray(s.halves[Number(b.dataset.half)]);
      };
    q("#ez-sheet-name").textContent = "Crankshaft · " + s.label;
    const nav = q("nav select");
    nav.value = id;
    function navigate(index) {
      choose(stations[index].key);
      normalize();
      refresh(true);
      sheet();
      dialog.scrollTop = 0;
      q("nav select").focus({ preventScroll: true });
    }
    nav.onchange = () => navigate(nav.selectedIndex);
    q("[data-back]").disabled = picker.selectedIndex === 0;
    q("[data-next]").disabled = picker.selectedIndex === stations.length - 1;
    q("[data-back]").onclick = () => navigate(picker.selectedIndex - 1);
    q("[data-next]").onclick = () => navigate(picker.selectedIndex + 1);
    q("[data-close]").onclick = () => dialog.close();
    const controls = [...dialog.querySelectorAll("[data-field]")];
    function status() {
      const done = codes.filter(
        (c) => draft[c] && acceptable(draft[c], fields[codes.indexOf(c)]),
      ).length;
      const bad = Object.keys(draft).filter(
        (k) => !acceptable(draft[k], schema.get(k)),
      );
      for (const el of controls) {
        el.setAttribute("aria-invalid", String(bad.includes(el.dataset.field)));
        el.dataset.alert = String(el.value === outcomes[2]);
      }
      const state=store.state;
      q("[data-export]").disabled = !!bad.length || state==="invalid";
      q("[data-read-saved]").hidden=!["invalid","stale"].includes(state);
      for(const el of controls)el.disabled=state==="invalid";
      if(state==="invalid"){
        q("[data-status]").textContent="Saved record unreadable. Editing paused to preserve it.";
        return;
      }
      q("[data-status]").textContent =
        (bad.length
          ? "Check decimal entries · " + bad.join(", ")
          : done + " / " + fields.length + " recorded here") +
        (state==="stale"
          ? " · Record changed elsewhere. Export your edits before loading the saved copy."
          :state==="local"?" · Saved only in this browser":" · Memory only. Export before closing.");
    }
    for (const el of controls) {
      const code = el.dataset.field;
      el.value = draft[code] || "";
      el.oninput = () => {
        if (el.value) draft[code] = el.value;
        else delete draft[code];
        store.save({ ...draft });
        status();
      };
    }
    status();
    q("[data-read-saved]").onclick = () => {
      if(store.state==="stale" && !confirm("Replace your unsaved edits with the saved record?"))return;
      store.read();
      if(store.state==="local"){
        draft={...store.data};
        sheet();
      }else status();
    };
    q("[data-export]").onclick = () => {
      const record = {
        schema: keyName,
        units: "mm",
        purpose: "Unverified observations only. No fit decision.",
        stations: Object.fromEntries(
          stations.map(({ key, shaft, halves, sides }) => [
            key,
            { shaft, halves, sides },
          ]),
        ),
        fields: Object.fromEntries(
          [...schema].map(([k, [, name]]) => [k, name]),
        ),
        rodHardware: Object.fromEntries(
          stations.filter((s) => s.pin).map((s) => [s.key, idsFor(s.n)]),
        ),
        readings: {},
      };
      for (const [code, [, , type]] of schema) {
        const v = draft[code];
        record.readings[code] = !v
          ? null
          : type
            ? v
            : Number(v.replace(",", "."));
      }
      const a = document.createElement("a");
      a.href = URL.createObjectURL(
        new Blob([JSON.stringify(record, null, 2)], {
          type: "application/json",
        }),
      );
      a.download = "ez36-inspection.json";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    };
  }
  const schema = new Map(shaftFields.map((f) => ["shaft." + f[0], f]));
  for (const s of stations)
    for (const f of fieldsFor(s)) schema.set(s.key + "." + f[0], f);
  row.querySelector("button").onclick = () => {
    stop();
    if(!store)store=practiceStore({
      empty:()=>({}),
      validate(value){
        // Decimal drafts can be incomplete during editing. Keep them
        // recoverable, but block export until every entry validates.
        if(!value||typeof value!=="object"||Array.isArray(value))throw Error("Unknown record format");
        for(const [k,v] of Object.entries(value)){
          const field=schema.get(k);
          if(!field||typeof v!=="string"||(field[2]&&!acceptable(v,field)))
            throw Error("Unknown record entry");
        }
        return value;
      }
    }, {
      getItem:(key)=>localStorage.getItem(key),
      setItem:(key,value)=>localStorage.setItem(key,value)
    },keyName);
    if(store.state==="local"){
      store.read();
      draft={...store.data};
    }
    sheet();
    dialog.showModal();
    dialog.scrollTop = 0;
  };
  const centre = new Vector3();
  return {
    fromTray(station) {
      shell.value = "inspect";
      choose("m" + station.main);
      view.value = "pair";
      normalize();
      refresh();
      row.querySelector("button").click();
      const index = current().halves.indexOf(station.id);
      dialog.querySelector("#ez-sheet-name").textContent += " · " + station.bank;
      const input = dialog.querySelector('[data-field="' + current().key + '.shell' + index + '"]');
      input.focus({ preventScroll: true });
      input.scrollIntoView({ block: "center" });
    },
    openRecord: () => row.querySelector("button").click(),
    openRods: kit.open,
    practicing: () => kit.active,
    reset(params) {
      kit.leave();
      choose(params.get("journal"));
      view.value = ["split", "pair", "bare", ...rodModes].includes(
        params.get("bearing"),
      )
        ? params.get("bearing")
        : "shaft";
      normalize();
      if (params.has("journal")) shell.value = "inspect";
    },
    angle: () =>
      view.value === "shaft"
        ? "shaft"
        : rodModes.includes(view.value)
          ? view.value === "tools"
            ? "tool"
            : view.value === "bays"
              ? "bays"
              : current().n % 2
                ? "rodRH"
                : "rodLH"
          : "bearing",
    frameTools: showPaths.frame,
    bays: () => view.value === "bays" && current().pin,
    toolPose: () =>
      view.value === "tools" && current().pin
        ? stageFor(current().n).midDeg
        : null,
    active: () => shell.value === "inspect",
    show(enabled) {
      kit.show(enabled);
      kitButton.hidden = !current().pin;
      row.hidden = !enabled || kit.active;
      showPaths(enabled && view.value === "tools" ? current().n : 0);
    },
    select(o) {
      const id = o?.userData.occurrence;
      if (kit.active) return kit.pick(id);
      if (view.value === "bays") {
        const n = o?.userData.cylinder;
        if (n >= 1 && n <= 6) choose("p" + n);
        return;
      }
      const item = stations.find(
        (s) => s.shaft === id || s.halves.includes(id),
      );
      if (item) choose(item.key);
    },
    display(internals, st, selected) {
      const s = current(),
        mode = view.value,
        state = st[s.n - 1],
        hardware = idsFor(s.n),
        rod = rodModes.includes(mode),
        tools = mode === "tools",
        bays = mode === "bays";
      const [x, y, z] = s.pin
        ? state.pin
        : [0, (s.n - 4) * kin.values.pinPitchMM, 0];
      centre.set(x, z, -y).multiplyScalar(0.001);
      const targets = kit.targets();
      let count = 0,
        label = "";
      for (const p of internals) {
        const { o } = p,
          id = o.userData.occurrence;
        const half = s.halves.indexOf(id);
        o.visible = bays
          ? true
          : rod
            ? id.startsWith(hardware.rod) || (mode !== "cap" && id === s.shaft)
            : mode === "shaft"
              ? id.startsWith("ezi.crank.")
              : id === s.shaft || (half >= 0 && mode !== "bare");
        o.material = p.material;
        if (!o.visible) continue;
        count++;
        if (o === selected)
          label = half >= 0 ? s.sides[half] + " shell" : o.userData.feature;
        if (
          (mode === "shaft" && id === s.shaft) ||
          (kit.active ? targets.includes(id) : selected === o) ||
          (bays && id.startsWith(hardware.rod))
        )
          o.material = tint(p.material);
        if (mode !== "shaft" && !tools && !bays) o.position.sub(centre);
        const slope = ((o.userData.splitDeg || 0) * Math.PI) / 180;
        const move =
          mode === "split" && half >= 0
            ? half === 0
              ? 0.055
              : -0.055
            : mode === "cap"
              ? id === hardware.cap || half === 1
                ? -0.047
                : id === hardware.A || id === hardware.B
                  ? -0.089
                  : 0
              : 0;
        if (move)
          o.translateOnAxis(
            new Vector3(Math.cos(slope), Math.sin(slope), 0),
            move,
          );
      }
      panel.dataset.journalCount = count;
      panel.dataset.journal = s.key;
      if (kit.active) {
        panel.dataset.rodFocus = targets.join(",");
        kit.describe();
        panel.querySelector("[data-ref]").href = manual + "#page=206";
        panel.querySelector(".frame-info a:not([data-ref])").href =
          training.replace("page=73", "page=72");
        panel.querySelector("[data-review]").href = "./rod-fit.json";
        return;
      }
      delete panel.dataset.rodFocus;
      if (bays) {
        const info = windowFit.bays[s.n - 1],
          d = selected?.userData;
        panel.querySelector(".frame-info strong").textContent =
          d?.occurrence.startsWith("oil.")
            ? d.part
            : "Bay " + s.n + " · " + s.label;
        panel.querySelector(".frame-info span").textContent =
          "Pan off · " +
          info.width +
          " mm estimated opening. " +
          (s.n === 2 ? "Shorter around the coolant ports. " : "") +
          "Orange rod · 10 transfer seals and perimeter bead.";
        panel.querySelector("[data-ref]").href = manual + "#page=206";
        panel.querySelector(".frame-info a:not([data-ref])").href =
          training.replace("page=73", "page=71");
        panel.querySelector("[data-review]").href = "./case-windows.json";
        return;
      }
      if (rod) {
        const pair = stageFor(s.n);
        const blocked = ["A", "B"].filter(
          (k) => rodFit.midpoints[hardware[k]].seated.length,
        );
        panel.querySelector(".frame-info strong").textContent =
          s.label +
          " · " +
          (label ||
            (tools
              ? "E12 access"
              : mode === "cap"
                ? "Cap split"
                : "Rod and cap"));
        panel.querySelector(".frame-info span").textContent = tools
          ? pathLabel(s.n) +
            (blocked.length
              ? " Socket " + blocked.join(" + ") + " also overlaps when seated."
              : " Both sockets seat. Green shows the clear path.")
          : mode === "cap"
            ? "Tap bolts A and B to identify them. Illustrative spacing."
            : "Pair " +
              pair.pair.join(" + ") +
              " · E12 bolts · Estimated 17.5° split. Record tracks original positions.";
        panel.querySelector("[data-ref]").href = manual + "#page=206";
        const evidence = panel.querySelector(".frame-info a:not([data-ref])");
        evidence.href = training.replace("page=73", "page=72");
        panel.querySelector("[data-review]").href = "./rod-fit.json";
        return;
      }
      panel.querySelector(".frame-info strong").textContent =
        s.label + " · " + (label || "Ø" + s.envelopeOD + " model");
      panel.querySelector(".frame-info span").textContent =
        (mode === "split"
          ? s.sides.join(" / ") + " · Illustrative separation. "
          : mode === "shaft"
            ? "Tap a journal or pin. "
            : "Fitted geometry is estimated. ") +
        (s.key === "m7"
          ? "Rear thrust inferred. ME-115 says center."
          : "Use Record for physical readings only.");
      panel.querySelector("[data-ref]").href =
        manual + "#page=" + (s.pin ? 221 : 223);
    },
  };
}
