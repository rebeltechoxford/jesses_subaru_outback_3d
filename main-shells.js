import { MeshBasicMaterial, Vector3 } from "three";
import audit from "./dist/main-shells.json";

export function mainShells(panel, refresh) {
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
  </div>
  <div class="ref-row">
    <label for="bearing-roll">Roll</label>
    <input id="bearing-roll" type="range" min="0" step="${audit.stepDeg}" style="flex:1;min-width:34px;accent-color:#ffa44c">
    <span style="min-width:46px;text-align:right;font-variant-numeric:tabular-nums"></span>
  </div>`;
  panel.querySelector("[data-crank]").after(el);
  const [main, detail] = el.querySelectorAll("select"),
    slider = el.querySelector("input");
  const feed = new MeshBasicMaterial({ color: 0xff851b });
  let row, deg;
  function configure(value) {
    row = audit.stations[main.selectedIndex];
    const locked = detail.value === "feed";
    slider.parentElement.hidden = locked;
    slider.max = detail.value === "lip" ? 16 : audit.endDeg;
    slider.value = locked ? 0 : value;
    deg = slider.valueAsNumber;
    el.querySelector("span").textContent = deg + "°";
    slider.setAttribute("aria-valuetext", deg + " degrees");
  }
  function reset(params) {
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
    configure(deg);
    refresh(true);
  };
  detail.onchange = () => {
    configure(detail.value === "lip" ? 6 : detail.value === "only" ? 0 : 38);
    refresh(true);
  };
  slider.oninput = () => {
    configure(slider.value);
    refresh(false);
  };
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
    panel.querySelector("[data-ref]").href =
      manual + "#page=" + (detail.value === "lip" ? 209 : 123);
    review.href = "./main-shells.json";
    review.textContent = "Shell checks";
    link.href = "./assets/ez36-internals.glb";
    link.download = "ez36-internals.glb";
  }
  const direction = () =>
    detail.value === "lip"
      ? [0.91, 0.76, 0.59]
      : detail.value === "feed"
        ? [0.69, 0.71, 0.64]
        : [0.35, 0.62, 1];
  return { el, reset, place, bounds, describe, bench, direction };
}
