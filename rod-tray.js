import { remember } from "./resume.mjs";
import { rodKey, rodModel, roles, members } from "./rod-practice.mjs";
import { practiceStore } from "./shell-practice.mjs";

const style = `
.ez-rods{font:14px/1.4 system-ui,sans-serif;box-sizing:border-box;color-scheme:dark;color:#edf4fb;padding:0;background:#111d2b;width:min(530px,96vw);max-width:96vw;max-height:93dvh;box-shadow:0 20px 80px #0009}
.ez-rods .top,.ez-rods .line{display:flex;align-items:center;justify-content:space-between;gap:7px}
.ez-rods .top{position:sticky;top:0;z-index:2;border-bottom:1px solid #3c536d;padding:11px 16px;background:#192b3e}
.ez-rods .inside{padding:12px 16px}
.ez-rods small{font-size:11px;color:#b2c9dd;font-weight:650;letter-spacing:.09em}
.ez-rods h2,.ez-rods h3{font-size:20px;margin:0;line-height:1.35}
.ez-rods h3{font-size:16px}
.ez-rods p{color:#bfcede;margin:6px 0;font-size:13px}
.ez-rods button{min-height:40px;font-weight:550;padding:7px 9px;background:#203348;border:1px solid #455e78;color:#eef6ff}
.ez-rods button:hover{background:#2b4663}
.ez-rods button:focus-visible{outline:2px solid white;outline-offset:1px}
.ez-rods [hidden],.engine-panel [data-rod-step] [hidden]{display:none!important}
.ez-rods .groups,.ez-rods .pieces{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:9px 0}
.ez-rods .groups>div{display:grid;grid-template-columns:1fr 1fr;gap:3px}
.ez-rods .groups button,.ez-rods .pieces button{display:grid;place-items:center;gap:2px;padding:6px 2px;background:#0c1723}
.ez-rods .groups span,.ez-rods .pieces span{font-size:11px;color:#b6cadd;font-weight:450}
.ez-rods button[aria-pressed=true]{border-color:#ffac5f;background:#432e20;box-shadow:inset 0 0 0 1px #ffac5f}
.ez-rods [data-status=Matched] span{color:#77e1cb}
.ez-rods [data-status=Tagged] span,.ez-rods [data-path],.ez-rods summary{color:#ffb56e}
.ez-rods .track{height:4px;border-radius:2px;background:#31475e;overflow:hidden;margin:7px 0 13px}
.ez-rods .track div{height:100%;background:#62d6b8}
.ez-rods .study{border:1px solid #3b536d;padding:11px;border-radius:10px;background:#142436;margin:12px 0}
.ez-rods [data-next]{flex:1;background:#ffab5c;color:#251607;border-color:#ffbe7d}
.ez-rods .line.links button{flex:1}
.ez-rods .paths{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px;color:#bfcede;font-size:13px}
.ez-rods .paths a{display:inline-flex;align-items:center;padding:0 6px;min-height:40px;color:#ffb56e}
.ez-rods button:disabled{opacity:.5}
.ez-rods details{border-top:1px solid #40546b;padding-top:9px;margin-top:10px}
.ez-rods summary{cursor:pointer}
.ez-rods [role=status]:not(:empty){padding-left:8px;border-left:3px solid #ffab61;color:#ffc992}
.ez-rods .files{display:flex;flex-wrap:wrap;gap:6px}
.engine-panel:has([data-rod-step]:not([hidden])) .frame-info span{min-height:2.8em}
.engine-panel [data-rod-step] select{min-width:0;flex:1.1;background:#202d3d;color:white;border-radius:6px;border:1px solid #516981;padding:8px 1px}
.engine-panel [data-rod-step] button{padding:9px 5px;flex:0 0 auto;min-width:46px}
.engine-panel [data-rod-step] select:first-of-type{max-width:65px}
.engine-panel [data-rod-step] button:last-child{flex:1}
.engine-panel [data-rod-step] select:not([hidden])~button:last-child{flex:0 0 auto}
@media(max-width:365px){.engine-panel [data-rod-step]{flex-wrap:wrap}.engine-panel [data-rod-step] select{min-width:58px}.engine-panel [data-rod-step] select:last-of-type{min-width:86px}}
.engine-panel [data-rod-step] [data-commit]{background:#ffad62;color:#21140a;border-color:#ffa44c}
@media(max-width:480px){.ez-rods .inside{padding:10px}.ez-rods .groups{gap:6px}.ez-rods button{font-size:13px;padding:6px}.ez-rods .line{gap:5px}}
`;
export function rodTray({ audit, fit, row, display, record, stop }) {
  const model = rodModel(audit.stations, fit);
  const store = practiceStore(
    model,
    {
      getItem: (k) => window.localStorage.getItem(k),
      setItem: (k, v) => window.localStorage.setItem(k, v),
    },
    rodKey,
  );
  const dialog = document.createElement("dialog");
  dialog.className = "ez-rods";
  dialog.setAttribute("aria-labelledby", "rod-title");
  document.body.append(dialog);
  const tag = (pin) => "P" + model.index[pin].n;
  const group = fit.stages
    .map(
      ({ pair }) =>
        "<div>" +
        pair
          .map(
            (n) =>
              '<button data-pin="p' + n + '">P' + n + "<span></span></button>",
          )
          .join("") +
        "</div>",
    )
    .join("");
  const pieces = model.keys
    .map(
      (key) =>
        '<button data-role="' +
        key +
        '">' +
        roles[key] +
        "<span></span></button>",
    )
    .join("");
  dialog.innerHTML = `<style>${style}</style>
 <div class="top"><div><small>EZ36D · PRACTICE</small><h2 id="rod-title">Connecting rod tray</h2></div><button data-close>Close</button></div>
 <div class="inside">
 <div class="line"><strong data-total></strong><small>36 POSITIONS</small></div>
 <div class="track"><div></div></div>
 <small>PIN PAIRS · 1 / 4 &nbsp; · &nbsp; 2 / 5 &nbsp; · &nbsp; 3 / 6</small>
 <div class="groups">${group}</div>
 <div class="study">
 <div class="line"><h3 data-title></h3><small data-stage></small></div>
 <div class="pieces">${pieces}</div>
 <p data-instructions></p>
 <div class="line"><button data-next></button></div>
 </div>
 <div class="paths"><span>Install preview ↗</span><a data-motion="cap" target="_blank" rel="noopener">Cap</a><a data-motion="boltA" target="_blank" rel="noopener">Bolt A</a><a data-motion="boltB" target="_blank" rel="noopener">Bolt B</a></div>
 <p data-path></p>
 <div class="line links"><button data-bays>Underside</button><button data-tools>E12 paths</button><button data-sheet>Pin record</button></div>
 <p>Practice only. Tags track model positions. Tool access and physical fit remain unverified.</p>
 <p data-saved></p><p role="status"></p>
 <button data-reload hidden>Load saved copy</button>
 <details><summary>Back up or restore practice</summary>
 <p>Only the six rod sets are included. Pin readings and main bearing practice stay separate.</p>
 <div class="files"><button data-export>Save JSON</button><button data-import>Choose file</button>
 <input type="file" hidden accept="application/json,.json">
 <button hidden data-replace>Replace all six sets</button><button hidden data-cancel>Cancel</button></div></details></div>`;
  const q = (s) => dialog.querySelector(s);
  const step = document.createElement("div");
  step.className = "ref-row";
  step.hidden = true;
  step.dataset.rodStep = "";
  row.after(step);
  const options = (list, label) =>
    list
      .map((k) => '<option value="' + k + '">' + label(k) + "</option>")
      .join("");
  step.innerHTML =
    '<button data-back>Tray</button><select aria-label="Original pin"><option value="">Pin</option>' +
    options(model.pins, tag) +
    '</select><select aria-label="Original position"><option value="">Position</option>' +
    options(model.keys, (k) => roles[k]) +
    "</select><button data-undo>Undo</button><button data-commit></button>";
  const [station, position] = step.querySelectorAll("select");
  const undo = step.querySelector("[data-undo]"),
    action = step.querySelector("[data-commit]");
  let pin,
    part,
    active = false,
    pending,
    version = 0;
  const current = () => store.data.sets[pin].items;
  const blocked = () => store.state === "invalid" || store.state === "stale";
  const text = (msg) => (q("[role=status]").textContent = msg);
  function cancel() {
    pending = null;
    version++;
    q("[data-replace]").hidden = q("[data-cancel]").hidden = true;
    text("");
  }
  function path(n) {
    const { paths } = model.index[n];
    return ["A", "B"]
      .map((letter) => {
        const p = paths[letter];
        if (!p.seated) return letter + " cannot seat";
        if (!p.blockers.length) return letter + " clears";
        const bank = /^case06\.(LH|RH)\./.exec(p.blockers[0])?.[1];
        return letter + " hits " + (bank ? bank + " case" : "model");
      })
      .join(" · ");
  }
  function next() {
    const parts = current();
    return (
      model.keys.find((k) => parts[k].state === "Open") ||
      model.keys.find((k) => parts[k].state === "Tagged")
    );
  }
  function render() {
    remember("rod",pin);
    const s = model.index[pin],
      items = current(),
      key = next();
    let total = 0;
    for (const b of dialog.querySelectorAll("[data-pin]")) {
      const k = b.dataset.pin,
        entries = Object.values(store.data.sets[k].items);
      const count = entries.filter((e) => e.state === "Matched").length;
      total += count;
      b.dataset.status = count === 6 ? "Matched" : "";
      b.setAttribute("aria-pressed", String(k === pin));
      b.setAttribute(
        "aria-label",
        tag(k) + " " + model.index[k].bank + " · " + count + " matched",
      );
      b.querySelector("span").textContent = count + "/6";
    }
    q("[data-total]").textContent = total + " matched";
    q(".track div").style.width = (100 * total) / 36 + "%";
    q("[data-title]").textContent =
      "Pin " + s.n + " · " + s.bank + " · Cylinder " + s.n;
    const tagging = key && items[key].state === "Open";
    q("[data-stage]").textContent = tagging ? "TAG" : key ? "MATCH" : "MATCHED";
    for (const link of dialog.querySelectorAll("[data-motion]")) {
      link.href = `?case=install&cylinder=${s.n}&scope=${link.dataset.motion}#engine-crank`;
      link.setAttribute("aria-label", `Pin ${s.n} · ${link.textContent} installation in new tab`);
    }
    q("[data-path]").textContent = "E12 at pair pose · " + path(pin) + ".";
    q("[data-instructions]").textContent = tagging
      ? "Tag each highlighted part. Keep the cap with its original rod."
      : key
        ? "Match each tag to its original pin and position."
        : "All six matched. Choose any part to review or undo.";
    for (const b of dialog.querySelectorAll("[data-role]")) {
      const k = b.dataset.role;
      b.querySelector("span").textContent = b.dataset.status = items[k].state;
      b.disabled = blocked();
    }
    const go = q("[data-next]");
    go.hidden = blocked() || !key;
    if (key) {
      go.textContent =
        (tagging ? "Tag in 3D · " : "Match in 3D · ") + roles[key] + " →";
      go.onclick = () => review(key);
    }
    q("[data-saved]").textContent = {
      local: "Saved in this browser only.",
      memory: "Memory only. Save JSON before leaving.",
      invalid:
        "Unreadable practice data. Changes locked to preserve the original.",
      stale: "Another tab changed the tray. Save this copy or load the latest.",
    }[store.state];
    q("[data-reload]").hidden = !blocked();
    q("[data-import]").disabled = blocked();
    q("[data-export]").disabled = store.state === "invalid";
  }
  function leave() {
    active = false;
    step.hidden = true;
  }
  function open(target) {
    leave();
    stop();
    if (store.state === "local") store.read();
    pin = model.pins.includes(target) ? target : store.data.focus;
    cancel();
    render();
    display(pin, "rod");
    dialog.showModal();
    dialog.scrollTop = 0;
    q('[data-pin="' + pin + '"]').focus({ preventScroll: true });
  }
  function finish(data) {
    const saved = store.save(data);
    open(pin);
    if (saved)
      text(
        tag(pin) +
          " · " +
          roles[part] +
          " · " +
          data.sets[pin].items[part].state,
      );
  }
  function review(key, preserveCamera = false) {
    cancel();
    part = key;
    const entries = current(),
      state = entries[key].state;
    const tagging = Object.values(entries).some((e) => e.state === "Open");
    const matching = state === "Tagged" && !tagging;
    active = true;
    station.value = position.value = "";
    station.hidden = position.hidden = !matching;
    const undoable =
      state === "Matched" ||
      (state === "Tagged" &&
        !Object.values(entries).some((e) => e.state === "Matched"));
    undo.hidden = !undoable;
    action.hidden = state === "Matched" || (state === "Tagged" && tagging);
    action.textContent = matching ? "Match" : "Tag " + roles[part];
    undo.onclick = () => finish(model.change(store.data, pin, part, "undo"));
    action.onclick = () => {
      if (!active || action.hidden) return;
      if (matching && (station.value !== pin || position.value !== part)) {
        const note = row
          .closest(".engine-panel")
          .querySelector(".frame-info span");
        note.textContent =
          !station.value || !position.value
            ? "Choose a pin and position first."
            : "That belongs to another position. The tag has not changed.";
        return;
      }
      finish(
        model.change(
          store.data,
          pin,
          part,
          matching ? "match" : "tag",
          station.value,
          position.value,
        ),
      );
    };
    if (dialog.open) dialog.close();
    if (!preserveCamera) display(pin, key.endsWith("Half") ? "split" : "cap");
  }
  function describe() {
    const s = model.index[pin],
      info = row.closest(".engine-panel").querySelector(".frame-info");
    info.querySelector("strong").textContent =
      tag(pin) +
      " " +
      s.bank +
      " · " +
      roles[part] +
      " · " +
      current()[part].state;
    info.querySelector("span").textContent = {
      rod: "Orange marks the rod. Tap the cap or a bolt to change the highlight.",
      cap: "This cap belongs to its original rod. The split angle and front marks are unverified.",
      rodHalf:
        "Orange marks the rod-side shell. The other half belongs to the cap.",
      capHalf:
        "Orange marks the cap-side shell. The other half belongs to the rod.",
      A: "Model seat A · " + path(pin) + " at pair pose.",
      B: "Model seat B · " + path(pin) + " at pair pose.",
    }[part];
  }
  for (const b of dialog.querySelectorAll("[data-pin]"))
    b.onclick = () => {
      cancel();
      pin = b.dataset.pin;
      render();
      display(pin, "rod");
    };
  for (const b of dialog.querySelectorAll("[data-role]"))
    b.onclick = () => review(b.dataset.role);
  for (const mode of ["bays", "tools"])
    q("[data-" + mode + "]").onclick = () => {
      dialog.close();
      display(pin, mode);
    };
  q("[data-sheet]").onclick = () => {
    dialog.close();
    record(pin);
  };
  q("[data-close]").onclick = () => dialog.close();
  dialog.onclose = cancel;
  step.querySelector("[data-back]").onclick = () => open(pin);
  q("[data-reload]").onclick = () => {
    cancel();
    store.read();
    pin = store.data.focus;
    render();
    display(pin, "rod");
  };
  q("[data-export]").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify(store.data, null, 2)], {
        type: "application/json",
      }),
    );
    a.download = "ez36-rod-practice.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  const file = q("input");
  q("[data-import]").onclick = () => {
    cancel();
    file.value = "";
    file.click();
  };
  file.onchange = async () => {
    cancel();
    const token = version,
      f = file.files[0];
    if (!f) return;
    try {
      if (f.size > 65536) throw Error("Too large");
      const data = model.validate(JSON.parse(await f.text()));
      if (token !== version) return;
      pending = data;
      const done = Object.values(data.sets)
        .flatMap((s) => Object.values(s.items))
        .filter((x) => x.state === "Matched").length;
      text("File has " + done + " matches. Replace all six practice sets?");
      q("[data-replace]").hidden = q("[data-cancel]").hidden = false;
    } catch {
      if (token === version)
        text("Incompatible rod practice file. No changes made.");
    }
  };
  q("[data-replace]").onclick = () => {
    if (!pending) return;
    if (store.save(pending)) pin = pending.focus;
    cancel();
    render();
    display(pin, "rod");
  };
  q("[data-cancel]").onclick = cancel;
  return {
    open,
    leave,
    describe,
    get active() {
      return active;
    },
    show(enabled) {
      if (!enabled) leave();
      step.hidden = !active;
    },
    pick(id) {
      if (!active || !id) return;
      const home = model.index[pin].hardware;
      const key = model.keys.find((k) => members(k, home[k]).includes(id));
      if (key && key !== part) review(key, key.endsWith("Half") === part.endsWith("Half"));
    },
    targets() {
      return active ? members(part, model.index[pin].hardware[part]) : [];
    },
  };
}
