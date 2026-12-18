import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";
import fitReport from "./engine-report.json";
import { Group, Box3, Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf";
const views = {
  all: [
    "Engine exterior",
    "",
    115,
    "Exterior preview. Select a part for its finish or separate the assemblies. Dimensions estimated.",
  ],
  case: [
    "Split crankcase",
    "case",
    121,
    "92 mm nominal bores. The two case halves separate along the crank centreline. Bore spacing and offset estimated.",
  ],
  deck: [
    "Deck and gaskets",
    "case gasket",
    118,
    "Six cylinder liners, fire rings and gasket openings. Separate the layers to inspect both decks.",
  ],
  head: [
    "Cylinder heads",
    "head gasket",
    118,
    "Two castings with intake seats, exhaust ports and head gaskets. Chamber detail omitted.",
  ],
  loom: [
    "Ignition wiring",
    "valve head loom",
    118,
    "Six coil connectors and two branch looms. Schematic wiring ends at the rear connectors.",
  ],
  valve: [
    "Valve covers and coils",
    "head valve loom",
    118,
    "Three coils per side. Move the cover away from the head to see the seal.",
  ],
  timing: [
    "Timing case and mounts",
    "timing hardware filler cap oring gauge",
    115,
    "Front cover, cast filler neck and brackets. Mount positions estimated.",
  ],
  filler: [
    "Oil cap and dipstick",
    "filler cap oring gauge",
    281,
    "Vehicle left. Separate to lift the cap, seal and gauge handle. Dipstick blade omitted.",
  ],
  cap: [
    "Oil filler cap",
    "cap oring",
    281,
    "Based on 15255AA100. Separate to see the seal and skirt. Thread profile and dimensions estimated.",
  ],
  drive: [
    "Accessory drive",
    "drive accessories hardware",
    114,
    "Six pulleys, belt, steering pump, alternator and A/C compressor. Routing study with estimated offsets.",
  ],
  filter: [
    "Oil filter and cooler",
    "filter cooling",
    286,
    "Passenger side. Separate to slide the filter and seal off the cooler. See Oil filter and exhaust for placement.",
  ],
  underside: [
    "Oil filter and exhaust",
    "filter cooling oil sump service exhaust",
    287,
    "From below, front at the top. Filter points outboard toward the right exhaust header. Cold model only.",
  ],
  can: [
    "Filter base and seal",
    "filter",
    286,
    "15208AA031 study. View from the mounting side. 15 flats, rolled edge, base, insert and seal.",
  ],
  rear: [
    "Drive plate and rear flange",
    "rear plate case",
    123,
    "Separate the plate from the rear seal housing. Bolt locations, reliefs and signal disc estimated.",
  ],
  intake: [
    "Intake manifold",
    "intake",
    2,
    "Six curved runners, fuel rails and rear throttle body. Internal passages simplified.",
  ],
  oil: [
    "Oil pans and cooler",
    "oil sump cooling service filter filler cap oring gauge",
    274,
    "Upper casting, stamped sump, drain, filter, cooler and external lines.",
  ],
  service: [
    "Sensors and connections",
    "head timing cooling service oil filler cap oring gauge",
    121,
    "Cam pickups, oil and coolant connections and external sensor housings. Locations estimated.",
  ],
  fit: [
    "ABS and engine fit",
    "",
    121,
    "Revised ABS location. Closest pipe to intake gap " +
      fitReport.abs.mm.toFixed(2) +
      " mm. " +
      fitReport.proxyContacts.length +
      " contacts with the legacy closing sheet remain open.",
  ],
  exhaust: [
    "Exhaust fit",
    "head gasket exhaust",
    237,
    "Phase 04 headers registered to six fire rings. Check the mating faces from below.",
  ],
};
export function engineStudy({ scene, side, frame, draw }) {
  const nav = document.createElement("button");
  nav.innerHTML = "<span>16</span>EZ36D engine";
  side.insertAdjacentHTML("beforeend", "<small>ENGINE</small>");
  side.append(nav);
  const panel = document.createElement("div");
  panel.className = "frame-panel brake-panel epb-panel engine-panel";
  panel.innerHTML = `<div class="ref-title"><strong>EZ36D · 3.6 L</strong><span>Phase 05 · Preview</span></div>
 <div class="ref-row frame-actions"><select aria-label="Engine detail">${Object.entries(
   views,
 )
   .map(([k, v]) => '<option value="' + k + '">' + v[0] + "</option>")
   .join("")}</select><button data-reset>Reset</button></div>
 <div class="ref-row frame-actions"><button data-angle="front">Front</button><button data-angle="rear">Rear</button><button data-angle="left">Left</button><button data-angle="top">Top</button><button data-angle="below">Below</button></div>
 <div class="ref-row"><label for="eng-split">Separate</label><input id="eng-split" style="min-width:40px;flex:2;accent-color:#ffa44c" type="range" min="0" max="100" value="0"><output>0%</output></div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-ref target="_blank" rel="noopener">Manual</a><a href="https://www.ebay.com/itm/316021369811" target="_blank" rel="noopener">Photo</a></div><span></span></div>
 <div class="ref-row" style="font-size:13px"><a href="#structure">Body</a><a href="#front-exhaust">Exhaust</a><a data-engine-download download="ez36.glb">GLB</a><a href="./engine-sweep.csv" download>Travel</a><a href="./engine-contacts.csv" download>Contacts</a><a href="./materials.csv" download>Finishes</a></div>`;
  const $ = (s) => panel.querySelector(s),
    sel = $("select"),
    split = $("input"),
    root = new Group(),
    parts = [];
  root.scale.setScalar(10);
  root.visible = false;
  scene.add(root);
  let ready,
    span = 8,
    angle = "iso",
    selected;
  function load() {
    return (ready ??= (async () => {
      const l = new GLTFLoader();
      // Sites caps file size. Decode once for both the parser and original GLB download.
      const [bytes, up, abs] = await Promise.all([
        fetch("./assets/ez36.bin").then(async (response) => {
          if (!response.ok)
            throw Error("Engine file unavailable (" + response.status + ")");
          return gunzipSync(new Uint8Array(await response.arrayBuffer()));
        }),
        l.loadAsync("./assets/upstream.glb"),
        l.loadAsync("./assets/abs.glb"),
      ]);
      const engine = await l.parseAsync(bytes.buffer, "");
      $("[data-engine-download]").href = URL.createObjectURL(
        new Blob([bytes], { type: "model/gltf-binary" }),
      );
      for (const o of [
        ...engine.scene.children,
        ...up.scene.children,
        ...abs.scene.children,
      ]) {
        const d = o.userData,
          header = d.groupID === "header",
          hydraulic =
            d.groupID === "module" ||
            (d.groupID === "fixed" && !["RR", "RL"].includes(d.channel));
        if (!d.engineStudy && !header && !hydraulic) continue;
        if (hydraulic) {
          d.finish = o.material.name;
          d.drawing = "VDC-5";
        }
        if (header || hydraulic) o.position.set(0, -0.59, -0.267);
        const [x, y, z] = hydraulic
          ? [0, 0, 0]
          : header
            ? [0, 0, -114]
            : d.moveMM;
        parts.push({
          o,
          base: o.position.clone(),
          move: new Vector3(x, z, -y).multiplyScalar(0.001),
          key: hydraulic ? "abs" : header ? "exhaust" : d.groupID,
        });
        root.add(o);
      }
    })().catch((err) => {
      ready = null;
      throw err;
    }));
  }
  const directions = {
    can: [1, -0.16, 0.5],
    underside: [0, -1, 0.001],
    filter: [-0.52, -0.54, 1],
    filler: [0.29, 1, 0.74],
    iso: [0.74, 0.49, 1],
    front: [0, 0.015, 1],
    rear: [0.1, 0.1, -1],
    left: [1, 0.09, 0.05],
    top: [0, 1, 0.001],
    below: [0, -1, 0.24],
  };
  function fit() {
    const box = new Box3();
    root.updateMatrixWorld(true);
    for (const { o } of parts) if (o.visible) box.expandByObject(o);
    if (box.isEmpty()) return;
    const size = box.getSize(new Vector3()),
      dir = new Vector3(...directions[angle]).normalize();
    const right = new Vector3()
        .crossVectors(dir, new Vector3(0, 1, 0))
        .normalize(),
      up = new Vector3().crossVectors(right, dir);
    const extent = (v) =>
      Math.abs(v.x) * size.x + Math.abs(v.y) * size.y + Math.abs(v.z) * size.z;
    span = extent(up) * (angle === "iso" ? 0.96 : 1.09);
    frame(
      box.getCenter(new Vector3()),
      extent(right) * (angle === "iso" ? 1.02 : 1.1),
      dir.multiplyScalar(48),
    );
    draw();
  }
  function update(reframe = true) {
    const [title, list, page, desc] = views[sel.value],
      amount = split.valueAsNumber / 100;
    for (const { o, base, move, key } of parts) {
      o.visible =
        key === "abs"
          ? sel.value === "fit"
          : list
            ? list.split(" ").includes(key)
            : key !== "exhaust";
      if (sel.value === "filter")
        o.visible =
          key === "filter" ||
          (key === "cooling" &&
            /^(Cooler (mount|O ring|connector)|Heat exchanger|Oil cooler plate)/.test(
              o.userData.part,
            ));
      o.position.copy(base);
      if (["filter", "can", "underside"].includes(sel.value)) {
        if (key === "filter")
          o.position.x -=
            amount *
            (sel.value === "can"
              ? o.userData.part === "Filter gasket"
                ? 0.032
                : 0
              : 0.084);
      } else o.position.addScaledVector(move, amount);
    }
    split.disabled = sel.value === "fit";
    $("output").textContent = split.value + "%";
    const drawing = selected?.userData.drawing;
    const isFiller = ["filler", "cap", "oring", "gauge"].includes(
      selected?.userData.groupID || sel.value,
    );
    $(".frame-info a:not([data-ref])").href = isFiller
      ? "https://www.subarupartsdeal.com/parts/subaru-cap-complete-oil-filler~15255aa100.html"
      : ["filter", "can", "underside"].includes(sel.value)
        ? "https://www.carcarekiosk.com/video/2011_Subaru_Outback_3.6R_Limited_3.6L_6_Cyl./oil/change_oil_and_oil_filter"
        : sel.value === "rear"
          ? "https://jdmengineschicago.com/subaru/engines/subaru-outback-legacy-2010-2011-2012-2013-2014-2015-2016-2017-2018-2019-ez36-3-6l-engines/788/jdm-2009-2014-subaru-tribeca-outback-legacy-h6-ez36-3-6l-engine/"
          : sel.value === "drive"
            ? "https://dmvjdmdepot.com/products/2010-2011-2012-2013-2014-subaru-outback-engine-ez36-3-6l-h6-ez36r-jdm-motor"
            : "https://www.ebay.com/itm/316021369811";
    const sheets = {
      "ME-04264": 160,
      "ME-03958": 123,
      "LU-02560": 285,
      "LU-02561": 286,
      "LU-02593": 288,
      "CO-02659": 247,
      "CO-02609": 248,
      "LU-02555": 281,
      "ME-04494": 121,
      "ME-03338": 118,
      "ME-04256": 115,
      "ME-04411": 114,
      "LU-02508": 274,
      "LU-02384": 287,
      "FU-04653": 2,
      "EX-02586": 237,
    };
    $("[data-ref]").href =
      drawing === "VDC-5"
        ? manual.split("/4.%20Engine")[0] +
          "/6.%20Chassis%20Section.pdf#page=219"
        : manual + "#page=" + (sheets[drawing] || page);
    for (const b of panel.querySelectorAll("[data-angle]"))
      b.classList.toggle("on", b.dataset.angle === angle);
    const data = selected?.userData;
    $(".frame-info strong").textContent = data
      ? data.part +
        (!["LH", "RH"].includes(data.channel) ? "" : " · " + data.channel)
      : title;
    $(".frame-info span").textContent = data
      ? data.finish.split(/ [|/] /).pop() +
        " · " +
        data.drawing +
        " · " +
        (selected.material.map ? "PBR maps" : "Uniform PBR") +
        " · Estimated"
      : desc;
    if (reframe) fit();
    else draw();
  }
  function reset() {
    selected = null;
    angle =
      {
        cap: "top",
        filler: "filler",
        drive: "front",
        deck: "left",
        case: "left",
        loom: "left",
        rear: "rear",
        filter: "filter",
        can: "can",
        underside: "underside",
        valve: "left",
        timing: "front",
        oil: "below",
        exhaust: "below",
        intake: "rear",
        fit: "top",
      }[sel.value] || "iso";
    split.value = 0;
    update();
  }
  sel.onchange = reset;
  split.oninput = () => {
    selected = null;
    update();
  };
  $("[data-reset]").onclick = () => {
    sel.value = "all";
    reset();
  };
  for (const b of panel.querySelectorAll("[data-angle]"))
    b.onclick = () => {
      angle = b.dataset.angle;
      update();
    };
  return {
    nav,
    panel,
    fit,
    load,
    get verticalSpan() {
      return span;
    },
    start() {
      root.visible = true;
      const detail = new URLSearchParams(location.search).get("detail");
      sel.value = Object.hasOwn(views, detail) ? detail : "all";
      reset();
      side.scrollTop = side.scrollHeight;
    },
    pick(ray) {
      selected = ray.intersectObjects(
        parts.filter((p) => p.o.visible).map((p) => p.o),
        false,
      )[0]?.object;
      update(false);
    },
    close() {
      root.visible = false;
    },
  };
}
