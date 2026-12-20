import audit from "./dist/journals.json";
import { Vector3 } from "three";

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
    ...(s.pin ? [["side", "Rod side clearance"]] : []),
    ...s.sides.flatMap((side, i) => [
      ["shell" + i, side + " shell thickness"],
      ["surface" + i, side + " shell condition", "condition"],
    ]),
  ];
}
const outcomes = ["", "No defect reported", "Review needed"];
function acceptable(v, [name, , type]) {
  if (type) return outcomes.includes(v);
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
.ez-sheet .ez-footer{border-top:1px solid #334659;margin-top:14px;padding:10px 0;font-size:13px;background:#101a26;position:sticky;bottom:0}
.ez-sheet input,.ez-sheet select{scroll-margin-block:90px}
.ez-sheet button{cursor:pointer;white-space:nowrap}
.ez-sheet button:hover{background:#295074}
.ez-sheet summary{cursor:pointer;color:#ffc283}
.ez-sheet details{margin-top:12px}
.ez-sheet .ez-care{border-left:3px solid #eb9948;padding-left:10px}
@media(max-width:620px){.ez-sheet input,.ez-sheet select{font-size:16px}.ez-sheet label:has(select){grid-template-columns:1fr}.ez-sheet .ez-section{padding:6px 12px 15px}}
`;

export function journalStudy({ panel, manual, refresh, stop, tint, kin }) {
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
    '</select><select aria-label="Journal view"><option value="shaft">Shaft</option><option value="bare">Isolate</option><option value="pair">Fitted</option><option value="split">Split</option></select><button>Record</button>';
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
  picker.onchange = view.onchange = () => refresh(true);
  let draft = {},
    persisted = true;
  function sheet() {
    const s = current(),
      id = s.key;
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
              outcomes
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
  <div class="ez-footer"><span aria-live="polite" data-status></span><button data-export>Export JSON</button></div>
  </div>`;

    const q = (selector) => dialog.querySelector(selector);
    const nav = q("nav select");
    nav.value = id;
    function navigate(index) {
      choose(stations[index].key);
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
      q("[data-export]").disabled = !!bad.length;
      q("[data-status]").textContent =
        (bad.length
          ? "Check decimal entries · " + bad.join(", ")
          : done + " / " + fields.length + " recorded here") +
        (persisted
          ? " · Saved only in this browser"
          : " · Memory only. Export before closing.");
    }
    for (const el of controls) {
      const code = el.dataset.field;
      el.value = draft[code] || "";
      el.oninput = () => {
        if (el.value) draft[code] = el.value;
        else delete draft[code];
        try {
          localStorage.setItem(keyName, JSON.stringify(draft));
          persisted = true;
        } catch {
          persisted = false;
        }
        status();
      };
    }
    status();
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
    try {
      if (persisted) {
        const stored = JSON.parse(localStorage.getItem(keyName) || "{}");
        draft = Object.fromEntries(
          Object.entries(stored).filter(
            ([k, v]) => schema.has(k) && typeof v === "string",
          ),
        );
      }
    } catch {
      persisted = false;
    }
    sheet();
    dialog.showModal();
    dialog.scrollTop = 0;
  };
  const centre = new Vector3();
  return {
    reset(params) {
      choose(params.get("journal"));
      view.value = ["split", "pair", "bare"].includes(params.get("bearing"))
        ? params.get("bearing")
        : "shaft";
      if (params.has("journal")) shell.value = "inspect";
    },
    angle: () => (view.value === "shaft" ? "shaft" : "bearing"),
    active: () => shell.value === "inspect",
    show(enabled) {
      row.hidden = !enabled;
    },
    select(o) {
      const id = o?.userData.occurrence;
      const item = stations.find(
        (s) => s.shaft === id || s.halves.includes(id),
      );
      if (item) choose(item.key);
    },
    display(internals, st, selected) {
      const s = current(),
        mode = view.value,
        state = st[s.n - 1];
      const [x, y, z] = s.pin
        ? state.pin
        : [0, (s.n - 4) * kin.values.pinPitchMM, 0];
      centre.set(x, z, -y).multiplyScalar(0.001);
      let count = 0,
        label = "";
      for (const p of internals) {
        const { o } = p,
          id = o.userData.occurrence;
        const half = s.halves.indexOf(id);
        o.visible =
          mode === "shaft"
            ? id.startsWith("ezi.crank.")
            : id === s.shaft || (half >= 0 && mode !== "bare");
        o.material = p.material;
        if (!o.visible) continue;
        count++;
        if (o === selected)
          label = half >= 0 ? s.sides[half] + " shell" : o.userData.feature;
        if ((mode === "shaft" && id === s.shaft) || selected === o)
          o.material = tint(p.material);
        if (mode !== "shaft") o.position.sub(centre);
        if (mode === "split" && half >= 0)
          o.translateX((half === 0 ? 1 : -1) * 0.055);
      }
      panel.dataset.journalCount = count;
      panel.dataset.journal = s.key;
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
