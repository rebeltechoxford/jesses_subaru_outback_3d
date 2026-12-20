import { remember } from "./resume.mjs";
import { features, trayModel, practiceStore } from "./shell-practice.mjs";
import journals from "./dist/journals.json";

const css = `
.ez-tray{color-scheme:dark;box-sizing:border-box;width: min(530px,96vw);max-width:96vw;max-height:92dvh;background:#111d2b;padding:0;font:14px/1.4 system-ui;color:#f0f5fa;box-shadow:0 18px 80px #0009}
.ez-tray .bar,.ez-tray .pair{display:flex;align-items:center;justify-content:space-between;gap:8px}
.ez-tray .bar {background:#192b3e;padding:12px 16px;border-bottom:1px solid #3e5268;position:sticky;top:0;z-index:1}
.ez-tray h2,.ez-tray h3{font-size:20px;line-height:1.3;margin:0;color:#f5f9ff}
.ez-tray h3{font-size:17px}
.ez-tray small{font-size:11px;color:#a5c0d8;letter-spacing:.09em;font-weight:650}
.ez-tray p{margin:6px 0;color:#bdcddc;font-size:13px}
.ez-tray .body{padding:14px 16px}
.ez-tray button{background:#203348;color:#e3effd;border:1px solid #475f78;min-height:39px;padding:7px 11px;font-weight:550}
.ez-tray button:hover{background:#294763}
.ez-tray button:focus-visible{outline:2px solid white;outline-offset:1px}
.ez-tray button:disabled{opacity:.48;cursor:default}
.ez-tray .slots{display:grid;grid-template-columns:22px repeat(7,minmax(0,1fr));gap:5px;margin:7px 0;align-items:center}
.ez-tray .slots b{font-size:12px;color:#bbcedd}
.ez-tray .slots button{padding:6px 0;display:grid;gap:3px;place-items:center;font-size:13px;font-variant-numeric:tabular-nums;background:#0c1723}
.ez-tray .slots span{font-size:10px;color:#aec3d8}
.ez-tray .slots [data-place=Out] span,.ez-tray [data-tag]{color:#ffb370}
.ez-tray .slots [data-place=Returned] span{color:#71dfc7}
.ez-tray .slots [aria-pressed=true]{border-color:#ffac5f;background:#432e20;box-shadow:inset 0 0 0 1px #ffac5f}
.ez-tray .track{height:4px;border-radius:4px;background:#31475e;margin:7px 0 14px;overflow:hidden}
.ez-tray .track div{height:100%;background:#62d6b8}
.ez-tray .card{border:1px solid #374c61;background:#142436;border-radius:11px;padding:12px;margin:14px 0 10px}
.ez-tray [data-parts]{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.ez-tray [data-parts] button{font-size:13px;padding:6px 9px}
.ez-tray [data-parts] button[aria-pressed=true]{color:#9ef3d6;background:#103d3a;border-color:#478e7e}
.ez-tray [data-step],.ez-tray [data-guide]{background:#ffae61;color:#23180c;border-color:#ffbf81;flex:1}
.ez-tray [data-links] button{flex:1}
.ez-tray details{margin-top:10px;border-top:1px solid #354a60;padding-top:10px}
.ez-tray summary{color:#ffb675;cursor:pointer}
.ez-tray [data-alert]:not(:empty){border-left:3px solid #f09850;padding-left:9px;color:#ffc58f}
.ez-tray .files{display:flex;gap:7px;flex-wrap:wrap;margin-top:9px}
.ez-tray [hidden]{display:none!important}
@media(max-width:460px){.ez-tray .body{padding:12px 10px}.ez-tray .slots{gap:3px}.ez-tray button{padding:6px;font-size:13px}.ez-tray .card{padding:10px}.ez-tray .pair{gap:5px}.ez-tray h3{font-size:16px}}
`;

export function shellTray(rows, show, record) {
  const model = trayModel(rows, journals.stations);
  const store = practiceStore(model, {
    getItem: (k) => window.localStorage.getItem(k),
    setItem: (k, v) => window.localStorage.setItem(k, v),
  });
  const dialog = document.createElement("dialog");
  dialog.className = "ez-tray";
  dialog.setAttribute("aria-labelledby", "tray-title");
  document.body.append(dialog);
  const slots = ["LH", "RH"]
    .map(
      (bank) =>
        "<b>" +
        bank +
        "</b>" +
        Array.from(
          { length: 7 },
          (_, i) =>
            '<button data-id="ezi.main.' +
            (i + 1) +
            "." +
            bank +
            '">M' +
            (i + 1) +
            "<span></span></button>",
        ).join(""),
    )
    .join("");
  dialog.innerHTML = `<style>${css}</style>
   <div class="bar"><div><small>EZ36D · PRACTICE</small><h2 id="tray-title">Main bearing tray</h2></div><button data-close>Close</button></div>
   <div class="body">
   <div class="pair"><strong data-progress></strong><small>14 HALVES</small></div>
   <div class="track"><div></div></div>
   <div class="pair"><small>FRONT · TIMING</small><small>REAR · DRIVE PLATE</small></div>
   <div class="slots">${slots}</div>
   <div class="card">
     <div class="pair"><h3 data-title></h3><strong data-tag></strong></div>
     <p data-note></p>
     <div data-parts></div>
     <div class="pair"><button data-undo>Undo</button><button data-guide>Review in 3D →</button><button data-step></button></div>
   </div>
   <div class="pair" data-links><button data-view>Show position</button><button data-record>Journal record</button></div>
   <p>Practice only. Mark what you viewed on the model. Physical readings stay in the journal.</p>
   <p data-save></p><p role="status" data-alert></p>
   <button hidden data-reload>Load saved tray</button>
   <details><summary>Back up or restore practice</summary>
   <p>Includes all 14 positions and viewing checks. Journal readings are separate.</p>
   <div class="files"><button data-export>Save JSON</button><button data-import>Choose file</button>
   <input type="file" accept="application/json,.json" hidden><button hidden data-confirm>Replace practice</button><button hidden data-cancel>Cancel</button></div>
   </details></div>`;
  const q = (s) => dialog.querySelector(s),
    buttons = [...dialog.querySelectorAll("[data-id]")];
  let selected,
    pending,
    seq = 0;
  const label = (s) => "M" + s.main + " · " + s.bank;
  const get = (id) => rows.find((s) => s.id === id);
  const alert = (t) => (q("[data-alert]").textContent = t);
  function cancel() {
    seq++;
    pending = null;
    q("[data-confirm]").hidden = q("[data-cancel]").hidden = true;
    alert("");
  }
  function select(id) {
    cancel();
    selected = get(id);
    draw();
    pose();
  }
  function pose() {
    show(
      selected.id,
      store.data.shells[selected.id].status === "Out" ? 180 : 0,
    );
  }
  function commit(data) {
    cancel();
    const saved = store.save(data);
    if (saved) selected = get(data.focus);
    draw();
    if (saved) pose();
  }
  function draw() {
    remember("main",selected.id);
    const s = selected,
      r = store.data.shells[s.id],
      parts = features(s);
    const out = r.status === "Out",
      seated = r.status === "Seated",
      ready = r.seen.length === parts.length;
    const entries = Object.values(store.data.shells);
    const done = entries.filter((x) => x.status === "Returned").length;
    const locked = ["invalid", "stale"].includes(store.state);
    q("[data-progress]").textContent =
      done +
      " returned · " +
      entries.filter((x) => x.status === "Out").length +
      " out";
    q(".track div").style.width = (100 * done) / 14 + "%";
    for (const b of buttons) {
      const id = b.dataset.id,
        slot = store.data.shells[id];
      b.setAttribute("aria-pressed", String(id === s.id));
      b.setAttribute("aria-label", label(get(id)) + " · " + slot.status);
      b.dataset.place = slot.status;
      b.querySelector("span").textContent = {
        Seated: "Seat",
        Out: "Out",
        Returned: "Back",
      }[slot.status];
    }
    q("[data-title]").textContent =
      label(s) +
      " · " +
      (s.flanges ? "Flanged" : s.groove ? "Grooved" : "Plain");
    q("[data-tag]").textContent = r.status;
    q("[data-note]").textContent =
      (seated
        ? "Take this half out to review its surfaces."
        : out
          ? r.seen.length +
            " of " +
            parts.length +
            " viewed · Return to " +
            label(s) +
            " only."
          : "Back in its original seat. Reopen to review.") +
      (s.flanges ? " Thrust position disputed." : "");
    const list = q("[data-parts]");
    if (list.dataset.slot !== s.id) {
      list.dataset.slot = s.id;
      list.replaceChildren(
        ...parts.map((name) => {
          const b = document.createElement("button");
          b.setAttribute("aria-label", name);
          b.onclick = () => commit(model.change(store.data, s.id, name));
          return b;
        }),
      );
    }
    parts.forEach((name, i) => {
      const b = list.children[i],
        seen = r.seen.includes(name);
      b.setAttribute("aria-pressed", String(seen));
      b.disabled = !out || locked;
      b.textContent = (seen ? "✓ " : "○ ") + name;
    });
    const step = q("[data-step]");
    step.textContent = seated
      ? "Take out " + label(s)
      : out
        ? "Return to " + label(s)
        : "Reopen " + label(s);
    step.disabled = locked || (out && !ready);
    step.hidden = !locked && out && !ready;
    q("[data-guide]").hidden = !step.hidden;
    step.onclick = () =>
      commit(
        model.change(
          store.data,
          s.id,
          seated ? "take" : out ? "return" : "reopen",
        ),
      );
    q("[data-undo]").hidden = locked || !out || !!r.seen.length;
    q("[data-undo]").onclick = () =>
      commit(model.change(store.data, s.id, "undo"));
    q("[data-save]").textContent = {
      local: "Saved in this browser only.",
      memory: "Memory only. Save JSON before leaving or reloading.",
      invalid:
        "Unreadable storage. Practice editing is locked. Original data preserved.",
      stale:
        "Tray changed in another tab. Save this copy or load the saved tray.",
    }[store.state];
    q("[data-reload]").hidden = !locked;
    q("[data-import]").disabled = locked;
    q("[data-export]").disabled = store.state === "invalid";
  }
  buttons.forEach((b) => (b.onclick = () => select(b.dataset.id)));
  // The inspection cameras can show a seated lip or port while this
  // shell is out. Only a deliberate button press updates the practice.
  function guide() {
    const id = selected.id,
      r = store.data.shells[id];
    const list = features(selected);
    const name = list.find((n) => !r.seen.includes(n));
    if (
      !name ||
      r.status !== "Out" ||
      !["local", "memory"].includes(store.state)
    )
      return open(id);
    const [surface, roll] = {
      Lining: ["only", 0],
      "Locking lip": ["lip", 6],
      "Oil openings": ["feed", 0],
      Groove: ["only", 0],
      "Thrust faces": ["only", 0],
    }[name];
    show(id, roll, surface, {
      name,
      index: r.seen.length + 1,
      total: list.length,
      viewed() {
        if (selected.id !== id || store.data.shells[id] !== r) return;
        store.save(model.change(store.data, id, name));
        guide();
      },
    });
  }
  q("[data-guide]").onclick = () => {
    dialog.close();
    guide();
  };
  q("[data-reload]").onclick = () => {
    store.read();
    select(store.data.focus);
  };
  q("[data-view]").onclick = q("[data-close]").onclick = () => dialog.close();
  q("[data-record]").onclick = () => {
    dialog.close();
    record(selected);
  };
  q("[data-export]").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify(store.data, null, 2)], {
        type: "application/json",
      }),
    );
    a.download = "ez36-main-practice.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  const input = q("input");
  q("[data-import]").onclick = () => {
    cancel();
    input.value = "";
    input.click();
  };
  input.onchange = async () => {
    cancel();
    const ticket = seq,
      file = input.files[0];
    if (!file) return;
    try {
      if (file.size > 65536) throw Error("Too large");
      const data = model.validate(JSON.parse(await file.text()));
      if (seq !== ticket) return;
      pending = data;
      const n = Object.values(data.shells).filter(
        (x) => x.status !== "Seated",
      ).length;
      alert(
        "File has " +
          n +
          " started. Replace all 14 practice positions and checks?",
      );
      q("[data-confirm]").hidden = q("[data-cancel]").hidden = false;
    } catch {
      if (seq === ticket) alert("Incompatible practice file. No changes made.");
    }
  };
  q("[data-confirm]").onclick = () => {
    if (pending) commit(pending);
  };
  q("[data-cancel]").onclick = cancel;
  dialog.onclose = cancel;
  function open(id) {
    if (store.state === "local") store.read();
    select(id || store.data.focus);
    dialog.showModal();
    dialog.scrollTop = 0;
    q("[data-id][aria-pressed=true]").focus({ preventScroll: true });
  }
  return open;
}
