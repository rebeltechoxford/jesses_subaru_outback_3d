import { BufferAttribute, Vector3 } from "three";
import report from "./dist/pistons.json";

const pack = ["top", "second", "oil.upper", "oil", "oil.lower"];
const labels = {
  full: "Assembled",
  crown: "Crown",
  rings: "Ring pack",
  drains: "Oil drains",
  front: "Front clip",
  rear: "Rear clip",
  top: "Top gap",
  second: "Second gap",
  "oil.upper": "Upper rail gap",
  oil: "Expander gap",
  "oil.lower": "Lower rail gap",
};

export function pistonStudy(panel, refresh) {
  // Local depth shading for the bench. It leaves the installed PBR finish intact.
  const shaded = new WeakMap();
  function relief(o, original) {
    const g = o.geometry;
    if (!shaded.has(g)) {
      const pos = g.attributes.position;
      const tones = new Float32Array(pos.count * 3);
      for (let i = 0; i < pos.count; i++) {
        const height = pos.getX(i) * 1000;
        const radius = Math.hypot(pos.getY(i), pos.getZ(i)) * 1000;
        const cut =
          radius < 43 && height > 29 ? Math.min(1, (31 - height) / 0.67) : 0;
        tones.fill(0.85 - 0.32 * cut, i * 3, i * 3 + 3);
      }
      g.setAttribute("color", new BufferAttribute(tones, 3));
      const m = original.clone();
      m.vertexColors = true;
      shaded.set(g, m);
    }
    return shaded.get(g);
  }
  const el = document.createElement("div");
  el.hidden = true;
  el.dataset.pistonInspection = "";
  el.innerHTML = `<div class="ref-row frame-actions">
    <select aria-label="Piston number" style="flex:1;min-width:0">${report.stations.map((s) => `<option value="${s.cylinder}">#${s.cylinder} · ${s.bank}</option>`).join("")}</select>
    <select aria-label="Piston detail" style="flex:1.45;min-width:0">${Object.entries(
      labels,
    )
      .map(([v, t]) => `<option value="${v}">${t}</option>`)
      .join("")}</select>
  </div>
  <div class="ref-row" hidden><label for="ring-spread">Spread</label>
    <input id="ring-spread" type="range" min="0" max="100" value="85" style="min-width:36px;flex:1;accent-color:#ffa44c">
    <span data-spread-value style="min-width:40px;text-align:right"></span>
  </div>`;
  const $ = (s) => panel.querySelector(s);
  $("[data-crank]").after(el);
  const [number, detail] = el.querySelectorAll("select"),
    spread = el.querySelector("input"),
    current = () => report.stations[number.selectedIndex],
    ring = () => current().rings[detail.value],
    radial = () => {
      const theta = (ring().deg * Math.PI) / 180;
      return new Vector3(-Math.sin(theta), 0, -Math.cos(theta));
    };
  number.onchange = detail.onchange = () => refresh(true);
  spread.oninput = () => refresh(false);
  return {
    el,
    reset(params) {
      number.value = /^[1-6]$/.test(params.get("cylinder"))
        ? params.get("cylinder")
        : "1";
      const mode = params.get("surface");
      detail.value = Object.hasOwn(labels, mode) ? mode : "full";
      spread.value = 85;
    },
    direction() {
      if (ring()) return radial().setY(0.45).toArray();
      switch (detail.value) {
        case "crown":
          return [0, 0.42, 1];
        case "front":
          return [0, 0, 1];
        case "rear":
          return [0, 0, -1];
        case "drains":
          return [1, 0.12, 0.1];
        case "rings":
          return [0.24, 0.42, 1];
        default:
          return [0.67, 0.72, 1];
      }
    },
    bounds(box, root) {
      const r = ring();
      if (r) {
        // Center the cut ends in the same local frame as the displayed hoop.
        const center = radial()
          .multiplyScalar(detail.value === "oil" ? 44 : 45)
          .setY((r.axialMM[0] + r.axialMM[1]) / 2)
          .multiplyScalar(0.001);
        box.setFromCenterAndSize(
          root.localToWorld(center),
          new Vector3(0.1, 0.07, 0.1),
        );
      } else if (detail.value === "drains") {
        box.setFromCenterAndSize(
          root.localToWorld(new Vector3(0.042, 0.018, 0)),
          new Vector3(0.1, 0.18, 0.48),
        );
      } else if (current().clips[detail.value]) {
        box.setFromCenterAndSize(
          root.localToWorld(
            new Vector3(0, 0, detail.value === "front" ? 0.03 : -0.03),
          ),
          new Vector3(0.33, 0.33, 0.1),
        );
      } else if (detail.value === "rings") {
        box.setFromCenterAndSize(
          root.localToWorld(new Vector3(0, 0.022, 0)),
          new Vector3(0.92, 0.66, 0.92),
        );
      }
    },
    display(internals, selected, manual, review, download, photo, tint) {
      const mode = detail.value,
        s = current(),
        r = ring(),
        clip = s.clips[mode],
        crown = mode === "crown";
      spread.parentElement.hidden = mode !== "rings";
      el.querySelector("[data-spread-value]").textContent = spread.value + "%";
      let count = 0;
      for (const { o, material } of internals) {
        if (o.userData.body !== "piston." + s.cylinder) continue;
        const id = o.userData.occurrence,
          key = id.slice(("ezi.cyl." + s.cylinder + ".").length);
        const index = key.startsWith("ring.") ? pack.indexOf(key.slice(5)) : -1;
        if (
          r
            ? id !== r.id
            : clip
              ? !["pin", "clip." + mode, "piston.boss." + mode].includes(key)
              : mode === "rings"
                ? index < 0
                : mode === "drains"
                  ? key !== "piston"
                  : crown && key !== "piston.crown"
        )
          continue;
        o.visible = true;
        count++;
        o.rotation.set(0, crown ? -Math.PI / 2 : 0, crown ? 0 : Math.PI / 2);
        o.position.set(
          0,
          mode === "rings"
            ? ((2 - index) * 0.012 * spread.valueAsNumber) / 100
            : 0,
          0,
        );
        o.material =
          selected === o || (!selected && clip && key === "clip." + mode)
            ? tint(material)
            : key === "piston.crown"
              ? relief(o, material)
              : material;
      }
      panel.dataset.pistonCount = count;
      $(".frame-info strong").textContent =
        "#" + s.cylinder + " · " + (selected?.userData.feature || labels[mode]);
      $(".frame-info span").textContent = r
        ? `${r.gapMM} mm modeled gap · ${r.deg}° from rear in crown view. ` +
          (mode === "oil"
            ? "Expander profile and opening estimated."
            : "Cold illustration. Actual gap unmeasured.")
        : clip
          ? "Wire clip in its groove. Modeled pin clearance " +
            clip.pinGapMM.toFixed(3) +
            " mm. Clip dimensions estimated."
          : crown
            ? "Front to left · Shading shows two marks and four valve reliefs. Depths estimated."
            : mode === "rings"
              ? "Top and second rings above two oil rails and a corrugated expander. Set spread to zero to nest them."
              : mode === "drains"
                ? "Five return holes on each side of the oil groove. Count and spacing estimated from photos."
                : "Tap a part to identify it. Inspect the two front marks, ring gaps and wire clips. Profiles estimated.";
      $("[data-ref]").href = manual + "#page=" + (clip ? 219 : r ? 220 : 213);
      photo.href =
        "https://subarak.pl/en/engine-block/1969-std-a-piston-for-subaru-with-h6-36-legacy-outback-tribeca-12006ad651-engine.html";
      photo.textContent = "Photos";
      download.href = "./assets/ez36-internals.glb";
      download.download = "ez36-internals.glb";
      review.href = "./pistons.json";
      review.textContent = "Piston checks";
    },
  };
}
