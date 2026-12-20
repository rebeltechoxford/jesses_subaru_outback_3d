import { MeshBasicMaterial, Vector3 } from "three";
import { shellTray } from "./shell-tray.js";
import audit from "./dist/main-shells.json";

export function mainShells(panel, refresh, record) {
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.shellInspection = "";
  el.innerHTML = `<div class="ref-row frame-actions">
    <select aria-label="Main shell" style="min-width:0;flex:1">${audit.stations.map((s) => '<option value="' + s.id + '">M' + s.main + " · " + s.bank + "</option>").join("")}</select>
    <select aria-label="Shell detail" style="min-width:0;flex:1.25">
      <option value="seat">In saddle</option>
      <option value="only">Shell only</option>
      <option value="lip">Locking lip</option>
      <option value="feed">Oil openings</option>
    </select>
    <button data-tray aria-label="Main bearing tray">Tray</button>
  </div>
  <div class="ref-row">
    <label for="bearing-roll">Roll</label>
    <input id="bearing-roll" type="range" min="0" step="${audit.stepDeg}" style="flex:1;min-width:34px;accent-color:#ffa44c">
    <span style="min-width:46px;text-align:right;font-variant-numeric:tabular-nums"></span>
  </div>
  <div class="ref-row" hidden data-guided>
    <strong aria-live="polite" style="flex:1;color:#ffba76"></strong>
    <button data-flip hidden>Flip</button>
    <button data-viewed>Viewed →</button>
  </div>`;
  panel.querySelector("[data-crank]").after(el);
  const [main, detail] = el.querySelectorAll("select"),
    slider = el.querySelector("input");
  const feed = new MeshBasicMaterial({ color: 0xff851b });
  const guide = el.querySelector("[data-guided]"),
    viewed = el.querySelector("[data-viewed]"),
    flip = el.querySelector("[data-flip]");
  let feature, back;
  flip.onclick = () => {
    back = !back;
    refresh(true);
  };
  function endGuide() {
    guide.hidden = true;
    feature = null;
    back = false;
    flip.hidden = true;
    viewed.onclick = null;
  }
  let row, deg;
  function configure(value) {
    row = audit.stations[main.selectedIndex];
    const locked = detail.value === "feed";
    slider.parentElement.hidden = locked || !guide.hidden;
    slider.max = detail.value === "lip" ? 16 : audit.endDeg;
    slider.value = locked ? 0 : value;
    deg = slider.valueAsNumber;
    el.querySelector("span").textContent = deg + "°";
    slider.setAttribute("aria-valuetext", deg + " degrees");
  }
  function reset(params) {
    endGuide();
    main.value = "ezi.main." + params.get("main") + "." + params.get("bank");
    if (main.selectedIndex < 0) main.value = "ezi.main.7.LH";
    detail.value = params.get("surface") || "seat";
    if (detail.selectedIndex < 0) detail.value = "seat";
    const val = params.get("roll");
    configure(
      val !== null && Number.isFinite(+val)
        ? +val
        : detail.value === "lip"
          ? 6
          : 38,
    );
  }
  reset(new URLSearchParams());
  main.onchange = () => {
    endGuide();
    configure(deg);
    refresh(true);
  };
  detail.onchange = () => {
    endGuide();
    configure(detail.value === "lip" ? 6 : detail.value === "only" ? 0 : 38);
    refresh(true);
  };
  slider.oninput = () => {
    configure(slider.value);
    refresh(false);
  };
  const openTray = shellTray(
    audit.stations,
    (id, value, surface = "seat", step) => {
      endGuide();
      main.value = id;
      detail.value = surface;
      if (step) {
        guide.hidden = false;
        feature = step.name;
        flip.hidden = feature !== "Thrust faces";
        guide.querySelector("strong").textContent =
          step.index + "/" + step.total + " · " + step.name;
        viewed.onclick = step.viewed;
      }
      configure(value);
      refresh(true);
    },
    record,
  );
  el.querySelector("[data-tray]").onclick = () => openTray(row.id);
  const bench = () => (-row.lipZ * Math.PI) / 2;
  function place(o, id) {
    if (id === row.id) {
      o.visible = true;
      // The crank-local Y axis points toward -Z in the glTF.
      o.rotateZ((deg * Math.PI) / 180);
    } else if (
      id === "seat." + row.id &&
      ["seat", "lip"].includes(detail.value)
    ) {
      o.visible = true;
    } else if (id === "feed." + row.id && detail.value === "feed") {
      o.visible = true;
      o.material = feed;
    }
  }
  function bounds(box, root) {
    // Bench rotation maps either lip to the right side of this view.
    // Center on the installed station and preserve the scale while rolling.
    const origin = root.localToWorld(new Vector3(0, 0, -row.yMM / 1000));
    const zoom = detail.value === "lip";
    if (zoom) origin.add(new Vector3(0.339, 0.032, 0.04));
    const size = zoom
      ? new Vector3(0.165, 0.176, 0.222)
      : detail.value === "feed"
        ? new Vector3(0.87, 0.53, 0.245)
        : new Vector3(0.9, 0.89, 0.25);
    if (detail.value === "feed") {
      if (row.bank === "LH") {
        origin.add(new Vector3(-0.327, -0.143, 0));
        size.set(0.29, 0.28, 0.225);
      } else origin.y -= 0.197;
    }
    if (feature === "Groove") {
      origin.y -= 0.305;
      size.set(0.42, 0.27, 0.29);
    } else if (feature === "Lining" || feature === "Thrust faces") {
      origin.y -= 0.16;
      size.set(0.96, 0.68, 0.285);
    }
    box.setFromCenterAndSize(origin, size);
  }
  function describe(selected, manual, review, link) {
    const info = panel.querySelector(".frame-info");
    const tag = "M" + row.main + " · " + row.bank;
    const kind = row.flanges ? "Flanged" : row.groove ? "Grooved" : "Plain";
    const onPart = selected?.userData;
    info.querySelector("strong").textContent =
      tag +
      " · " +
      (onPart?.part === "Main bearings" || !onPart ? kind : onPart.part);
    const captions = {
      seat: row.flanges
        ? "Iron seat and two thrust faces. M7 thrust location disputed. Inspection motion only."
        : "Cut from the installed case. Roll the shell to expose the seat. Lip position and motion estimated.",
      only:
        "ME-03958 item " +
        row.item +
        " · Two modeled ports. " +
        (row.groove ? "Center groove." : "No center groove.") +
        " Finish estimated.",
      lip: "Estimated locking lip and pocket. The reverse direction intersects this seat in the model.",
      feed:
        row.bank === "LH"
          ? "Orange marks the modeled LH pressure feed. Only one opening meets this passage."
          : "Two modeled openings. Neither directly meets a case feed on this bank.",
    };
    info.querySelector("span").textContent = captions[detail.value];
    if (!guide.hidden && ["feed", "lip"].includes(detail.value))
      info.querySelector("span").textContent =
        detail.value === "lip"
          ? "Lip close-up · Estimated shape. The practice shell stays out."
          : (row.bank === "LH"
              ? "Orange shows the feed."
              : "No direct feed modeled.") +
            " Seated view only. The practice shell stays out.";
    if (feature === "Lining")
      info.querySelector("span").textContent =
        "The curved inner surface faces the crank journal. Finish estimated.";
    if (feature === "Groove")
      info.querySelector("span").textContent =
        "Follow the oil groove along the center of the lining. Depth estimated.";
    if (feature === "Thrust faces")
      info.querySelector("span").textContent =
        (back ? "Rear" : "Front") +
        " flange face. Flip for the opposite side. M7 thrust location disputed.";
    panel.querySelector("[data-ref]").href =
      manual + "#page=" + (detail.value === "lip" ? 209 : 123);
    review.href = "./main-shells.json";
    review.textContent = "Shell checks";
    link.href = "./assets/ez36-internals.glb";
    link.download = "ez36-internals.glb";
  }
  const direction = () =>
    feature === "Thrust faces"
      ? [0.1, 0.16, back ? -1 : 1]
      : feature === "Groove"
        ? [0.23, 1, 0.37]
        : feature === "Lining"
          ? [0.2, 1, 0.62]
          : detail.value === "lip"
            ? [0.91, 0.76, 0.59]
            : detail.value === "feed"
              ? [0.69, 0.71, 0.64]
              : [0.35, 0.62, 1];
  return { el, openTray, reset, place, bounds, describe, bench, direction };
}
