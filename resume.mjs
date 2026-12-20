// Track view coordinates only. Practice and journal stores are independent.
const prefix = "ez36.resume.v1.";
const views = {
  bore: "Bore section",
  rings: "Ring pack",
  gap: "Top gap",
  guide: "Piston guide",
  pin: "Crankpin",
  block: "Whole block",
  cap: "Cap travel",
  seat: "Follow cap",
  boltA: "Bolt A",
  boltB: "Bolt B",
};
const labels = {
  main: "Main shell tray",
  rod: "Connecting rod tray",
  sheet: "Inspection record",
  install: "Installation",
};
const starts = {
  main: "ezi.main.1.LH",
  rod: "p1",
  sheet: "m1",
  install: { cylinder: 1, scope: "bore", sample: 0 },
};
const unavailable = new Set();
export function locationFor(kind, value) {
  let params, detail;
  if (kind === "main" && typeof value === "string") {
    const hit = /^ezi\.main\.([1-7])\.(LH|RH)$/.exec(value);
    if (!hit) return null;
    params = { case: "shells", tray: "1", main: hit[1], bank: hit[2] };
    detail = "M" + hit[1] + " · " + hit[2];
  } else if (
    kind === "rod" &&
    typeof value === "string" &&
    /^p[1-6]$/.test(value)
  ) {
    params = { journal: value, rods: "1" };
    detail = "Pin " + value[1];
  } else if (
    kind === "sheet" &&
    typeof value === "string" &&
    /^(m[1-7]|p[1-6])$/.test(value)
  ) {
    params = { journal: value, sheet: "1" };
    detail = (value[0] === "p" ? "Pin " : "Main ") + value[1];
  } else if (kind === "install" && value) {
    const { cylinder, scope, sample } = value;
    if (
      !Number.isInteger(cylinder) ||
      cylinder < 1 ||
      cylinder > 6 ||
      typeof scope !== "string" ||
      !Object.hasOwn(views, scope)
    )
      return null;
    const max = scope.startsWith("bolt")
      ? 760
      : ["cap", "seat"].includes(scope)
        ? 500
        : 717;
    if (!Number.isInteger(sample) || sample < 0 || sample > max) return null;
    params = { case: "install", cylinder, scope, sample };
    detail = "#" + cylinder + " · " + views[scope] + " · " + sample + "/" + max;
  } else return null;
  return { href: "?" + new URLSearchParams(params) + "#engine-crank", detail };
}
export function remember(kind, value) {
  if (!locationFor(kind, value)) return;
  try {
    localStorage.setItem(prefix + kind, JSON.stringify(value));
    unavailable.delete(kind);
  } catch {
    unavailable.add(kind);
  }
}

export function resumeMenu(row, stop) {
  const trigger = document.createElement("button");
  trigger.type = "button";
  trigger.textContent = "Resume";
  trigger.dataset.recovery = "";
  row.append(trigger);
  const dialog = document.createElement("dialog");
  dialog.className = "ez-resume";
  dialog.setAttribute("aria-labelledby", "ez-resume-title");
  dialog.innerHTML = `<style>
 .ez-resume{box-sizing:border-box;color:#edf4fb;color-scheme:dark;background:#101d2c;border:1px solid #45586d;border-radius:16px;width:min(460px,94vw);max-width:94vw;max-height:90dvh;overflow:auto;padding:20px;font:14px/1.45 system-ui,sans-serif}
 .ez-resume::backdrop{background:#030910ad}
 .ez-resume header{display:flex;align-items:center;justify-content:space-between;gap:10px}
 .ez-resume h2{font-size:20px;margin:0}
 .ez-resume button{color:inherit;border:1px solid #45586d;border-radius:8px;background:#203348;padding:8px 12px;font-size:14px}
 .ez-resume p,.ez-resume small{color:#c0cedf;font-size:13px}
 .ez-resume nav{display:grid;gap:8px}
 .ez-resume nav>*{padding:11px 15px;display:grid;border:1px solid #354b61;border-radius:9px;background:#192b3e;text-decoration:none;color:inherit}
 .ez-resume nav a:hover,.ez-resume nav a:focus-visible{border-color:#ffa956}
 .ez-resume nav a strong{color:#ffb56e}
 .ez-resume nav a strong:after{content:"↗";float:right}
 .ez-resume nav div{background:#111f30;color:#9aaec1}
 </style><header><h2 id="ez-resume-title">Resume inspection</h2><button type="button">Close</button></header>
 <p>Start or resume in a new tab. Each view remembers its last position in this browser.</p>
 <nav aria-label="Saved inspection positions"></nav>
 <p>Practice tags and journal readings are saved separately. A position does not confirm a repair or a saved reading.</p>`;
  document.body.append(dialog);
  dialog.querySelector("button").onclick = () => dialog.close();
  function refresh() {
    const nav = dialog.querySelector("nav");

    for (const [kind, label] of Object.entries(labels)) {
      let target,
        first = false,
        reason = "No position saved";
      try {
        const raw = localStorage.getItem(prefix + kind);
        if (raw !== null) {
          reason = "Position unavailable";
          target = locationFor(kind, JSON.parse(raw));
        } else {
          target = locationFor(kind, starts[kind]);
          first = true;
        }
        if (unavailable.has(kind)) {
          target = null;
          reason = "Position could not be saved";
        }
      } catch {
        reason = "Position unavailable";
      }
      const old = nav.querySelector('[data-resume="' + kind + '"]');
      const detail = target
        ? (first ? "Start · " : "") + target.detail
        : reason;
      if (old && old.lastElementChild.textContent === detail) continue;
      const item = document.createElement(target ? "a" : "div");
      item.dataset.resume = kind;
      if (target) {
        item.href = target.href;
        item.target = "_blank";
        item.rel = "noopener";
      }
      const title = document.createElement("strong"),
        status = document.createElement("small");
      title.textContent = label;
      status.textContent = detail;
      item.append(title, status);
      const focused = old === document.activeElement;
      if (old) old.replaceWith(item);
      else nav.append(item);
      if (focused && target) item.focus({ preventScroll: true });
    }
  }
  window.addEventListener("storage", (event) => {
    if (dialog.open && (event.key === null || event.key.startsWith(prefix)))
      refresh();
  });
  function open() {
    stop();
    refresh();
    dialog.showModal();
  }
  trigger.onclick = open;
  return { open, trigger };
}
