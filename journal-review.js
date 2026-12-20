import { maxBytes } from "./journal-file.mjs";

const css = `
.ez-review {width:min(540px,94vw);max-width:94vw;max-height:90dvh;box-sizing:border-box;border:1px solid #42586e;background:#101a26;color:#e9eef3;border-radius:16px;padding:0;font:14px/1.45 system-ui;color-scheme:dark}
.ez-review::backdrop{background:#030910b8}
.ez-review[open]{display:flex;flex-direction:column}
.ez-review h2{margin:0;font-size:20px}
.ez-review p{margin:6px 0;color:#bccdde}
.ez-review .top,.ez-review .actions{padding:12px 16px;background:#162436}
.ez-review .changes{overflow:auto;overscroll-behavior:contain;padding:0 16px}
.ez-review .entry{padding:14px 0;border-bottom:1px solid #354b61}
.ez-review .entry:last-child{border:0}
.ez-review .pair{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:7px}
.ez-review .actions{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.ez-review .actions span{flex:1 1 92px;font-size:13px}
.ez-review button,.ez-review label{font:inherit;border-radius:8px;background:#203348;color:inherit;border:1px solid #45586d;cursor:pointer;padding:9px;min-height:40px;box-sizing:border-box}
.ez-review label{display:block;font-variant-numeric:tabular-nums}
.ez-review label:has(:checked){background:#2d3f50;border-color:#ffb56e}
.ez-review input{accent-color:#ffad62;vertical-align:middle;margin:0 6px 2px 0}
.ez-review label span{display:block;margin-top:2px;font-weight:600}
.ez-review strong{color:#ffbf80}
.ez-review button[data-apply]{color:#131f2a;background:#ffb56e;border-color:#ffb56e;font-weight:700}
.ez-review button:disabled{opacity:.48;cursor:default}
@media(max-height:480px){.ez-review .top,.ez-review .actions{padding:6px 12px}.ez-review .top p{font-size:12px;margin:2px 0}}
`;

function showReview({ changes, kept, same }, apply) {
  const dialog = document.createElement("dialog");
  dialog.className = "ez-review";
  dialog.setAttribute("aria-labelledby", "review-heading");
  const conflicts = changes.filter((c) => c.before !== null).length;
  dialog.innerHTML = `<style>${css}</style>
  <div class="top">
  <h2 id="review-heading">Review journal readings</h2>
  <p>${changes.length - conflicts} new · ${conflicts} conflicting · ${same} same · ${kept} kept where the file is blank</p>
  <p>Check the engine and session. Choose a value for every conflict. Practice tags stay separate.</p>
  </div>
  <div class="changes"></div>
  <div class="actions"><span role="status"></span><button data-cancel>Cancel</button><button data-apply>Apply</button></div>`;
  const q = (selector) => dialog.querySelector(selector);
  const selected = new Map();
  function update() {
    const remaining = changes.length - selected.size;
    const count = [...selected.values()].filter(Boolean).length;
    q("[role=status]").textContent = remaining
      ? remaining + " to resolve"
      : count + " selected";
    q("[data-apply]").disabled = !!remaining || !count;
  }
  for (const { code, label, unit, incoming, before } of changes) {
    const row = document.createElement("div");
    row.className = "entry";
    row.dataset.change = code;
    row.setAttribute("role", "group");
    row.setAttribute("aria-label", label);
    const name = document.createElement("b");
    name.textContent = label;
    row.append(name);
    if (before !== null) {
      const pair = document.createElement("div");
      pair.className = "pair";
      for (const [which, value] of [
        ["Local", before],
        ["File", incoming],
      ]) {
        const option = document.createElement("label");
        const input = document.createElement("input");
        input.type = "radio";
        input.name = code;
        input.value = which;
        input.onchange = () => {
          selected.set(code, which === "File");
          update();
        };
        const reading = document.createElement("span");
        reading.textContent = value + unit;
        option.append(input, which, reading);
        pair.append(option);
      }
      row.append(pair);
    } else {
      const option = document.createElement("label");
      option.style.marginTop = "7px";
      const input = document.createElement("input");
      input.type = "checkbox";
      input.checked = true;
      selected.set(code, true);
      input.onchange = () => {
        selected.set(code, input.checked);
        update();
      };
      option.append(input, "Add " + incoming + unit);
      row.append(option);
    }
    q(".changes").append(row);
  }
  update();
  q("[data-cancel]").onclick = () => dialog.close();
  q("[data-apply]").onclick = () => {
    const patch = Object.fromEntries(
      changes
        .filter((c) => selected.get(c.code))
        .map((c) => [c.code, String(c.incoming)]),
    );
    dialog.close();
    apply(patch);
  };
  dialog.addEventListener("close", () => dialog.remove(), { once: true });
  document.body.append(dialog);
  dialog.showModal();
}

export function connectImport(dialog, review, current, apply) {
  const button = dialog.querySelector("[data-import-journal]");
  const picker = dialog.querySelector("[data-journal-file]");
  const message = dialog.querySelector("[data-import-message]");
  button.onclick = () => {
    picker.value = "";
    picker.click();
  };
  picker.onchange = async () => {
    const file = picker.files[0];
    if (!file) return;
    const draft = current();
    const snapshot = JSON.stringify(draft);
    const ready = () =>
      dialog.open &&
      button.isConnected &&
      !button.disabled &&
      draft === current() &&
      JSON.stringify(current()) === snapshot;
    message.hidden = false;
    message.textContent = "Checking file…";
    try {
      if (file.size > maxBytes)
        throw Error("Choose a journal file up to 128 KiB.");
      const text = await file.text();
      if (!ready())
        throw Error("The draft changed. Reopen the file to review it.");
      const result = review(text, draft);
      if (!result.changes.length) {
        message.textContent =
          "No new readings. Blank fields keep your local values.";
        return;
      }
      message.hidden = true;
      showReview(result, (patch) => {
        if (!ready()) {
          message.hidden = false;
          message.textContent =
            "The draft changed. Reopen the file to review it.";
          return;
        }
        apply(patch);
      });
    } catch (e) {
      message.textContent = e.message || "The file could not be read.";
    }
  };
}
