import { resumeMenu } from "./resume.mjs";
import { insertionStudy } from "./insertion-study.js";
import { extractionStudy } from "./extraction-study.js";
import { pistonStudy } from "./piston-study.js";
import crownCheck from "./dist/crown-clearance.json";
import { caseSeam } from "./case-seam.js";
import { journalStudy } from "./journals.js";
import { releaseStudy } from "./release-study.js";
import { preheatStudy } from "./preheat-study.js";
import { purgeStudy } from "./purge-study.js";
import { headOutlets } from "./head-outlets.js";
import { returnStudy } from "./return-study.js";
import { outletStudy } from "./outlet-study.js";
import { driveStudy } from "./drive-study.js";
import { engineBytes, driveSurfaces } from "./engine-download.js";
import { valvePose } from "./valvetrain.mjs";
import { valveMotion } from "./thermostat.mjs";
import { coolerStudy } from "./cooler-study.js";
import oilAudit from "./dist/oil-report.json";
import valveConfig from "./dist/valvetrain.json";
import { timingPose } from "./timing.mjs";
import fitReport from "./engine-report.json";
import roll from "./dist/engine-roll.json";
import {
  Mesh,
  Float32BufferAttribute,
  MeshBasicMaterial,
  CurvePath,
  LineCurve3,
  TubeGeometry,
  Plane,
  SphereGeometry,
  CylinderGeometry,
  Quaternion,
  Group,
  Box3,
  Vector3,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import motion from "./dist/engine-motion.json";
import crankRef from "./crank-reference.json";
import { crankKinematics } from "./crank.mjs";
import { PlaneGeometry, TorusGeometry, DoubleSide } from "three";
const kin = crankKinematics(crankRef);
const REF_CONFIDENCE = {
  A: "factory value",
  D: "derived",
  S: "secondary source",
  E: "estimate",
};
const clampRows = motion.rolls.map((r) => ({ degrees: r.degrees, ...r.clamp }));
const manual =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf";
const views = {
  all: [
    "Engine exterior",
    "",
    115,
    "Exterior preview. Select a part for its finish or separate the assemblies. Dimensions estimated.",
  ],
  lube: [
    "Oil system · Phase 06",
    "oilDetail",
    274,
    "Inspect the lubrication system.",
  ],
  passages: [
    "Oil & coolant passages · Phase 06",
    "passages",
    247,
    "Blue coolant · amber pressure oil · red drains",
  ],
  chains: [
    "Timing, valves & oil pump · Phase 06",
    "timingStudy",
    116,
    "Three chains and the idler-driven oil pump.",
  ],
  crank: [
    "Crank and pistons · Phase 06",
    "internal",
    123,
    "Seven mains, 91 mm stroke, firing 1-6-3-2-5-4. Cyan shows both registered models. Pink shows the retired layout.",
  ],
  mounts: [
    "Mount layout",
    "bracket isolator supports case timing hardware",
    152,
    "Four supports · H6 front, two 5AT sides and rear. Crank position estimated. The transmission case is omitted.",
  ],
  mount: [
    "Front mount fit",
    "bracket isolator",
    152,
    "First shell contact near ±2.25° of assumed crank roll. Mount dimensions estimated.",
  ],
  clamp: ["RH clamp to RR pipe", "", 7, ""],
  apron: [
    "Front under cover",
    "",
    290,
    "Open-backed cover · " +
      fitReport.underCover.mm.toFixed(2) +
      " mm to cooler return. Separate to lower the cover. Estimated fit.",
  ],
  dimensions: [
    "Block and head dimensions",
    "case gasket head",
    218,
    "202 mm block · 124 mm heads · 92 mm bores. Estimated gasket 1.2 mm per bank.",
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
    "valve head loom intake",
    7,
    "Two clips on each fuel rail. Separate coil branches. Clip stations estimated from EZ36 photos.",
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
  rail: ["Frame rail clearance", "", 152, ""],
  pipe: ["ABS clearance", "", 121, ""],
  fit: [
    "ABS and engine fit",
    "",
    121,
    "Fixed engine · " +
      fitReport.abs.mm.toFixed(2) +
      " mm from " +
      fitReport.abs.source.slice(3).replaceAll(".", " ") +
      " to " +
      fitReport.abs.target.slice(4).replaceAll(".", " ") +
      ".",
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
  panel.innerHTML = `<div class="ref-title"><strong>EZ36D · 3.6 L</strong><span>Phase 05 · Estimated</span></div>
 <div class="ref-row frame-actions"><select aria-label="Engine detail">${Object.entries(
   views,
 )
   .map(([k, v]) => '<option value="' + k + '">' + v[0] + "</option>")
   .join("")}</select><button data-reset>Reset</button></div>
 <div class="ref-row frame-actions"><button data-angle="front">Front</button><button data-angle="rear">Rear</button><button data-angle="left">Left</button><button data-angle="top">Top</button><button data-angle="below">Below</button></div>
 <div class="ref-row"><label for="eng-split">Separate</label><input id="eng-split" style="min-width:40px;flex:2;accent-color:#ffa44c" type="range" min="0" max="100" value="0"><output>0%</output></div>
 <div class="frame-info" aria-live="polite"><div><strong></strong><a data-ref target="_blank" rel="noopener">Manual</a><a href="https://www.ebay.com/itm/316021369811" target="_blank" rel="noopener">Photo</a></div><span></span></div>
 <div class="ref-row frame-actions" data-timing hidden><select aria-label="Timing view" data-plane><option value="all">Complete drive</option><option value="valves">Cams &amp; valves</option><option value="single">One cylinder</option><option value="springs">Springs · cutaway</option><option value="piston">Piston + valves</option><option value="head">Head · cover off</option><option value="ports">Chamber side</option><option value="avcs">AVCS · open</option><option value="open">Engine · cover off</option><option value="installed">Engine · assembled</option><option value="well">Engine · sump off</option><option value="cover">Cover · inside face</option><option value="pan">Pan · inside face</option><option value="crank">Drive + crankshaft</option><option value="stack">Exploded layers</option><option value="main">Crank to idler</option><option value="LH">LH + water pump</option><option value="impeller">Water pump · wet side</option><option value="pumpStack">Water pump · exploded</option><option value="pocket">Water pump · pan recess</option><option value="outlet">Pump · both banks</option><option value="headsHot">Head outlets &amp; hoses</option><option value="purge">Purge valve &amp; hoses</option><option value="preheat">Throttle coolant hoses</option><option value="release">Throttle access</option><option value="heater">Heater return</option><option value="RH">RH chain</option><option value="pump">Oil pump · cutaway</option><option value="closed">Oil pump · closed</option></select><button data-spin>Turn</button><button data-home>Marks</button></div>
 <div class="ref-row frame-actions" data-oil hidden><select data-oil-stage aria-label="Oil assembly" style="flex:1.3;min-width:0"><option value="relief">Pump relief</option><option value="bypass">Filter bypass</option><option value="cartridge">Oil filter</option><option value="cooler">Cooler</option><option value="saddle">Cooler saddle</option><option value="hoses">Cooler hoses</option><option value="thermostat">Thermostat</option><option value="pump">Pump &amp; pickup</option><option value="switch">Pressure switch</option><option value="pan">Upper pan</option><option value="drill">Crank drillings</option><option value="seals">Seals</option><option value="system">Whole circuit</option></select><select data-oil-view aria-label="Oil display" style="flex:1;min-width:0"><option value="slice">Section</option><option value="ghost">See inside</option><option value="paths">Paths only</option></select><button data-intact>Uncut</button></div>
 <div class="ref-row frame-actions" data-fluid hidden><select style="flex:1;min-width:0" data-circuit aria-label="Circuit"><option value="all">All passages</option><option value="coolant">Coolant</option><option value="pressure">Pressure oil</option><option value="return">Oil drains</option></select><select style="flex:1;min-width:0" aria-label="Surrounding parts" data-walls><option value="bare">Passages only</option><option value="ghost">Ghost castings</option><option value="liners">Liners</option><option value="solid">Cut castings</option></select><button data-whole>Uncut</button></div>
 <div data-avcs hidden class="ref-row frame-actions"><select data-bank-cylinder aria-label="Cylinder" title="Cylinder" style="min-width:0;flex:1;padding:5px"><option value="1">#1 RH</option><option value="2">#2 LH</option><option value="3">#3 RH</option><option value="4">#4 LH</option><option value="5">#5 RH</option><option value="6">#6 LH</option></select><select data-advance aria-label="Intake advance in crank degrees" title="Intake advance in crank degrees" style="min-width:0;flex:1;padding:5px"><option value="0">IN +0°</option><option value="5">IN +5°</option><option value="10">IN +10°</option><option value="15">IN +15°</option><option value="20">IN +20°</option><option value="25">IN +25°</option><option value="30">IN +30°</option><option value="35">IN +35°</option><option value="40">IN +40°</option><option value="45">IN +45°</option><option value="50">IN +50°</option></select><select data-retard aria-label="Exhaust retard in crank degrees" title="Exhaust retard in crank degrees" style="min-width:0;flex:1;padding:5px"><option value="0">EX −0°</option><option value="5">EX −5°</option><option value="10">EX −10°</option><option value="15">EX −15°</option><option value="20">EX −20°</option><option value="25">EX −25°</option><option value="30">EX −30°</option><option value="35">EX −35°</option><option value="40">EX −40°</option></select></div>
 <div class="ref-row frame-actions" data-crank hidden><button data-cycle="0">#1 TDC</button><button data-cycle="180">#1 BDC</button><button data-turn>Turn</button><select aria-label="Case display" data-shell><option value="open">RH open</option><option value="other">LH open</option><option value="ghost">Ghost case</option><option value="solid">Both halves</option><option value="none">Mechanism</option><option value="seats">RH bores</option><option value="fastened">RH fitted</option><option value="bolts">Case bolts</option><option value="upper">Upper joint</option><option value="tower">Rear ear &amp; intake</option><option value="insert">M7 cast-in iron</option><option value="journalfit">M7 with shaft</option><option value="rearface">Rear web</option><option value="rearseal">Rear seal</option><option value="seam">RH seal tracks</option><option value="web">Rear web sections</option><option value="parting">Open the case</option><option value="lift">Seal &amp; crank lift</option><option value="assemble">Crank install</option><option value="piston">Pistons &amp; rings</option><option value="extract">Piston removal</option><option value="install">Piston install</option><option value="shells">Main shells</option><option value="compare">Compare axes</option><option value="inspect">Inspect journals</option></select></div>
 <div class="ref-row" data-upper-row hidden><select aria-label="Upper case bolt" data-upper style="flex:1;min-width:0"><option value="">All five fitted</option>${Array.from({ length: 5 }, (_, i) => '<option value="U' + (i + 1) + '">U' + (i + 1) + (i === 4 ? " · rear tower" : i === 0 ? " · front" : "") + "</option>").join("")}</select><a href="./upper-joint.json" download>Fit checks</a></div>
 <div class="ref-row" data-joint-row hidden><select aria-label="Block fastener" data-joint style="flex:1;min-width:0"><option value="">All 14 positions</option>${Array.from({ length: 7 }, (_, i) => ["high", "low"].map((level) => '<option value="M' + (i + 1) + "." + level + '">M' + (i + 1) + " · " + level + "</option>").join("")).join("")}</select><a href="./case-joint.json" download>Fit checks</a></div>
 <div class="ref-row" data-station hidden><select aria-label="Trace cylinder" data-cylinder>${kin.cylinders.map((c) => '<option value="' + c.n + '">#' + c.n + " · " + c.bank + "</option>").join("")}</select><button data-trace>Trace</button><a href="./case-fit.json" download>Case checks</a><a href="./assets/ez36-case.glb" download>Case GLB</a></div>
 <div class="ref-row" style="font-size:13px"><a href="#structure">Body</a><a href="#front-exhaust">Exhaust</a><a data-engine-download download="ez36.glb">GLB</a><a data-travel-file href="./engine-sweep.csv" download>Travel</a><a data-review href="./engine-contacts.csv" download>Contacts</a><a data-finishes href="./materials.csv" download>Finishes</a></div>`;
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
    selected,
    engineBlob, engineSource,
    turning = 0;
  let placeTiming,
    timerAngle = 0;
  const plane = $("[data-plane]"),
    valves = valvePose(valveConfig),
    station = $("[data-bank-cylinder]"),
    advance = $("[data-advance]"),
    retard = $("[data-retard]");
  const contactRow = document.createElement("div");
  contactRow.className = "ref-row frame-actions";
  contactRow.innerHTML =
    '<select data-contact aria-label="Switch state" style="flex:1;min-width:0"><option value="grounded">Low pressure</option><option value="open">Pressurized</option></select><output style="font-size:12px" data-lamp></output><button data-switch-feed>Trace feed</button>';
  const contact = contactRow.querySelector("select");
  contact.onchange = () => update(false);
  const railRow = document.createElement("div");
  railRow.className = "ref-row frame-actions";
  railRow.innerHTML =
    '<select data-rail aria-label="Pan passages" style="flex:1;min-width:0"><option value="all">All pan passages</option><option value="sense">Switch feed · proposed</option><option value="drains">Rear oil returns</option></select><button data-sensor>Switch detail</button>';
  const rail = railRow.querySelector("select");
  rail.onchange = () => {
    selected = null;
    update();
  };
  contactRow.querySelector("button").onclick = () => {
    oilStage.value = "pan";
    rail.value = "sense";
    selected = null;
    setOilView("ghost");
    update();
  };
  railRow.querySelector("button").onclick = () => {
    oilStage.value = "switch";
    selected = null;
    setOilView();
    update();
  };
  function switchPose(p, travel) {
    if (p.travel === travel) return;
    const o = p.o,
      id = o.userData.occurrence;
    if (id === "oil.switch.contact") {
      o.position.x = p.base.x - travel * 0.001;
      return;
    }
    const a = o.geometry.attributes.position;
    if (!p.flex) {
      p.rest = a.array.slice();
      p.flex = Array.from({ length: a.count }, (_, i) => {
        const y = 0.141 - a.getZ(i),
          z = a.getY(i) + 0.114;
        if (id === "oil.switch.diaphragm")
          return Math.max(0, Math.min(1, (0.0074 - Math.hypot(y, z)) / 0.0034));
        const phase = Math.atan2(z, y) / (2 * Math.PI);
        return (
          (phase + Math.round((1000 * a.getX(i) + 176.68) / 1.32 - phase)) / 3
        );
      });
    }
    for (let i = 0; i < a.count; i++)
      a.setX(i, p.rest[3 * i] - travel * 0.001 * p.flex[i]);
    a.needsUpdate = true;
    o.geometry.computeVertexNormals();
    o.geometry.computeBoundingBox();
    o.geometry.computeBoundingSphere();
    p.travel = travel;
  }
  const strokeRow = document.createElement("div");
  strokeRow.className = "ref-row";
  strokeRow.innerHTML =
    '<label for="eng-relief">Valve lift</label><input type="range" id="eng-relief" style="flex:1;min-width:42px;accent-color:#ffa44c" min="0" max="7" step=".1" value="0"><span style="font-size:13px;min-width:112px;text-align:right" data-window></span>';
  const stroke = strokeRow.querySelector("input");
  stroke.oninput = () => update(false);
  const valveRow = document.createElement("div");
  valveRow.className = "ref-row frame-actions";
  valveRow.innerHTML =
    '<button type="button">Cold</button><input type="range" aria-label="Thermostat lift" style="flex:1;min-width:40px;accent-color:#ffa44c" min="0" max="9" step=".25" value="0"><output style="font-size:13px;min-width:56px;text-align:center"></output><button type="button">95 °C min</button>';
  const liftControl = valveRow.querySelector("input");
  liftControl.oninput = () => update(false);
  for (const [i,b] of Array.from(valveRow.querySelectorAll("button")).entries())
    b.onclick = () => {
      liftControl.value = String(i * 9);
      update(false);
    };
  const feedRow = document.createElement("div");
  feedRow.className = "ref-row";
  feedRow.innerHTML =
    '<select data-feed aria-label="Crank feed" style="max-width:48%"><option value="">All crank feeds</option></select><input type="range" aria-label="Crank angle" data-feed-angle min="0" max="720" value="0" style="flex:1;min-width:42px;accent-color:#ffa44c"><output style="font-size:13px;min-width:35px;text-align:right"></output>';
  const feed = feedRow.querySelector("select"),
    feedAngle = feedRow.querySelector("input");
  for (let i = 1; i <= 6; i++)
    feed.add(
      new window.Option(
        "Main " + oilAudit["throw" + i].main + " → Pin " + i,
        String(i),
      ),
    );
  feed.onchange = () => {
    selected = null;
    update();
  };
  feedAngle.oninput = () => update(false);
  // Compress the pitch around the plug end. Keep each wire cross section rigid.
  function reliefPose(p, lift) {
    const o = p.o;
    const id = o.userData.occurrence,
      filter = id === "oil.spring";
    if (id === "oil.valve.piston" || id === "oil.bypass")
      o.position.x = p.base.x + lift * 0.001;
    if ((!filter && id !== "oil.valve.spring") || p.lift === lift) return;
    const attr = o.geometry.attributes.position;
    if (!p.turns) {
      p.rest = attr.array.slice();
      p.turns = Array.from({ length: attr.count }, (_, i) => {
        if (filter) {
          const phase =
            Math.atan2(attr.getY(i) + 0.171, 0.152 - attr.getZ(i)) /
            (2 * Math.PI);
          return (
            (phase +
              Math.round((attr.getX(i) * 1000 + 278.56) / 3.505 - phase)) /
            4
          );
        }
        const phase =
          Math.atan2(attr.getY(i) + 0.172, 0.104 - attr.getZ(i)) /
          (2 * Math.PI);
        return (
          (phase + Math.round((attr.getX(i) * 1000 + 36.36) / 4.372 - phase)) /
          10
        );
      });
    }
    for (let i = 0; i < attr.count; i++)
      attr.setX(i, p.rest[i * 3] + 0.001 * lift * (1 - p.turns[i]));
    attr.needsUpdate = true;
    o.geometry.computeBoundingBox();
    o.geometry.computeBoundingSphere();
    p.lift = lift;
  }
  const oilStage = $("[data-oil-stage]"),
    oilView = $("[data-oil-view]");
  // Local Z points toward the front bumper in the glTF frame.
  const showCooler = coolerStudy(root, panel, (stage, value) => {
    selected = null;
    if (stage !== oilStage.value) liftControl.value = "0";
    oilStage.value = stage;
    setOilView("slice",value);
    update();
  });
  const oilViews = {
    saddle: [0.222, 0.14, 287, 70, "Inspect the cast joint, pump feed and filtered return"],
    hoses: [0.27, 0.19, 274, 70, "Three hoses, six clips and a two-bolt water pipe"],
    thermostat: [0.24, 0.19, 259, 70, "Opens at 80–84 °C · Estimated geometry"],
    relief: [
      0.123,
      0.038,
      294,
      81,
      "Move the plunger to uncover the return port",
    ],
    bypass: [
      0.17,
      0.036,
      273,
      68,
      "160 kPa across filter · Illustrative travel",
    ],
    cartridge: [
      0.196,
      0.088,
      287,
      68,
      "80 × 75 mm · 1,300 cm² · 84 modeled folds",
    ],
    cooler: [0.197, 0.09, 287, 68, "Three oil layers and four coolant layers"],
    pump: [0.225, 0.171, 284, 81, "Pickup, inlet pocket and delivery pocket"],
    switch: [
      0.184,
      0.036,
      285,
      70,
      "25240KA040 · E11 pin 1 · Estimated internals",
    ],
    pan: [
      0.188,
      0.376,
      214,
      71,
      "Green switch feed · Red drains · Blue coolant",
    ],
    drill: [0.181, 0.362, 123, 73, "Mains 1, 3, 5 and 7 · branch angle 66.36°"],
    seals: [
      0.25,
      0.5,
      214,
      71,
      "Ten transfer rings, pump seals and perimeter beads",
    ],
    system: [0.25, 0.5, 274, 68, "Amber oil · red suction · blue coolant"],
  };
  function oilMember(p, section) {
    const m = p.o.userData,
      id = m.occurrence || "";
    const thermostat = /^ez\.centre\.(thermostat\.|lower\.water\.neck|radiator\.bead)/.test(id);
    if (section === "thermostat") return thermostat;
    if (section === "saddle" || section === "hoses") {
      const hose = section === "hoses";
      if (hose && id === "ez.centre.upper.oil.pan") return oilView.value === "ghost";
      if (hose && (thermostat || /^ez\.centre\.pipe\.(clamp|foot|mount)\./.test(id))) return true;
      if (p.key === "oilCore")
        return (hose ? ["Water stack"] : ["Bearing supply","Pump to cooler","Filtered return",
          "Supply to cooler","Oil stack","Water stack"]).includes(m.part);
      if (/^ez\.centre\.(heat\.exchanger|oil\.cooler\.plate\.|cooler\.(mount|connector|o\.ring))/.test(id))
        return true;
      return hose ? /^(oil\.nipple\.|ez\.centre\.cooler\.(supply|return|crossover|clip\.))/.test(id) :
        ["ez.centre.upper.oil.pan","ez.centre.lower.pan.land","oil.gallery.0"].includes(id);
    }
    const switchMetal =
      /^ez\.centre\.(oil\.pressure\.switch|pressure\.(terminal|connector|boss|port))$/.test(
        id,
      );
    const sensor = switchMetal || m.section === "switch";
    if (section === "switch") {
      if (id === "ez.centre.pressure.port" || m.part === "Switch port")
        return false;
      return sensor;
    }
    if (p.key === "guide") return section === "pan" && rail.value === "sense";
    if (p.key === "passage")
      return (
        section === "pan" && rail.value === "drains" && id === "flow.return"
      );
    if (section === "pan") {
      if (rail.value === "sense")
        return (
          sensor ||
          m.part === "Front sensing rail" ||
          ["oil.ring.7", "oil.ring.8"].includes(id)
        );
      if (rail.value === "drains")
        return /^(LH|RH) drain$/.test(m.part) || /^oil\.bed\.(LH|RH)$/.test(id);
      if (sensor) return true;
    }
    if (section === "system" && switchMetal) return true;
    if (section === "bypass")
      return [
        "oil.seat",
        "oil.bypass",
        "oil.retainer",
        "oil.spring",
        ...(oilView.value === "ghost" ? ["oil.domeCap", "oil.core"] : []),
      ].includes(id);
    if (section === "drill" && feed.value) {
      const n = feed.value,
        { main, web } = oilAudit["throw" + n];
      if (p.key === "oilCore")
        return m.part === "main" + main || m.part === "throw" + n;
      return (
        id === "ezi.crank.pin." + n ||
        id === "ezi.crank.web." + n + "." + web ||
        id === "ezi.crank.journal." + main ||
        id.startsWith("ezi.main." + main + ".")
      );
    }
    if (p.key === "oilCore" || p.key === "oilDetail")
      return (
        section === "system" ||
        m.section === section ||
        (section === "pump" && m.section === "relief")
      );
    const relevant = {
      relief: false,
      cartridge: p.key === "filter" || id === "ez.centre.cooler.connector",
      cooler:
        /^ez\.centre\.(heat\.exchanger|oil\.cooler\.plate|cooler\.(connector|mount|o\.ring))/.test(
          id,
        ),
      pump: id.startsWith("tm.pump."),
      pan: /^ez\.centre\.(upper\.pan|upper\.oil|lower\.pan\.land)/.test(id),
      drill: /^ezi\.(crank\.(web|journal|pin)|main)\./.test(id),
      seals:
        /^tm\.pump\.(oring|seal)|^ez\.centre\.(cooler\.o\.ring|filter\.gasket|sump\.seal|oil\.seal|rear\.crank\.seal|chain\.case\.seal)/.test(
          id,
        ),
    };
    return section === "system"
      ? Object.values(relevant).some(Boolean)
      : Boolean(relevant[section]);
  }
  const circuit = $("[data-circuit]"),
    walls = $("[data-walls]"),
    cutPlane = new Plane(),
    cutMaterials = new Map(),
    sideSection = new Plane(),
    cropped = new Map();
  function cropOil(material) {
    if (!cropped.has(material)) {
      const copy = material.clone();
      copy.clippingPlanes = [cutPlane,sideSection];
      cropped.set(material,copy);
    }
    return cropped.get(material);
  }
  function cutMaterial(source, transparent) {
    let set = cutMaterials.get(source);
    if (!set) {
      set = [source.clone(), source.clone()];
      for (const mat of set) {
        mat.clippingPlanes = [cutPlane];
        mat.side = DoubleSide;
      }
      Object.assign(set[1], {
        transparent: true,
        opacity: 0.075,
        depthWrite: false,
      });
      cutMaterials.set(source, set);
    }
    return set[transparent ? 1 : 0];
  }
  const valveModes = [
    "valves",
    "single",
    "springs",
    "piston",
    "head",
    "ports",
    "avcs",
  ];
  const internals = [],
    refs = new Group(),
    ghosts = new Map(),
    shell = $("[data-shell]"),
    joint = $("[data-joint]"),
    upper = $("[data-upper]"),
    crankRow = $("[data-crank]");
  refs.visible = false;
  root.add(refs);
  const cylinder = $("[data-cylinder]"),
    trace = $("[data-trace]"),
    tints = new Map();
  function tint(src) {
    if (!tints.has(src)) {
      const mat = src.clone();
      mat.emissive.setHex(0xe96810);
      mat.emissiveIntensity = 0.72;
      tints.set(src, mat);
    }
    return tints.get(src);
  }
  const ignition = document.createElement("div");
  ignition.dataset.firingOrder = "";
  ignition.className = "ref-row frame-actions";
  ignition.hidden = true;
  const orderLink = document.createElement("a");
  orderLink.href = manual + "#page=110";
  orderLink.target = "_blank";
  orderLink.rel = "noopener";
  orderLink.textContent = "Firing order";
  ignition.append(orderLink);
  const events = crownCheck.cycle.map(({ cylinder: n, compressionTDC }) => {
    const button = document.createElement("button");
    button.textContent = n;
    button.dataset.fire = n;
    button.style.cssText = "min-width:0;flex:1;padding-inline:4px";
    button.title = "#" + n + " compression TDC · " + compressionTDC + "°";
    button.setAttribute("aria-label", button.title);
    button.onclick = () => {
      stopTurn();
      selected = null;
      cylinder.value = String(n);
      trace.classList.add("on");
      split.value = String(compressionTDC);
      update(false);
    };
    ignition.append(button);
    return { button, compressionTDC, overlapTDC: (compressionTDC + 360) % 720, n };
  });
  const valveLink = document.createElement("a");
  valveLink.href = "./crown-clearance.json";
  valveLink.download = "crown-clearance.json";
  valveLink.textContent = "Valves";
  ignition.append(valveLink);
  $("[data-station]").after(ignition);
  const install = insertionStudy(panel, root, kin, (reframe) => {
    selected = null;
    if (reframe) angle = "install";
    update(reframe);
  });
  const resume = resumeMenu(crankRow, () => {
    stopTurn();
    install.pause();
  });
  const extraction = extractionStudy(panel, root, kin, (reframe) => {
    selected = null;
    if (reframe) angle = "extract";
    update(reframe);
  });
  const piston = pistonStudy(panel, (reframe) => {
    selected = null;
    if (reframe) angle = "piston";
    update(reframe);
  });
  const seam = caseSeam(panel, root, shell, (reframe) => {
    selected = null;
    if (reframe) angle = shell.value;
    update(reframe);
  }, (station) => journals.fromTray(station));
  const journals = journalStudy({
    openTray: (id) => {
      stopTurn();
      shell.value = "shells";
      seam.openTray(id);
    },
    root,
    panel,
    manual,
    stop: stopTurn,
    tint,
    kin,
    refresh: () => {
      selected = null;
      angle = journals.angle();
      update();
    },
  });
  const crankAxis = new Vector3(0, 0, -1),
    toThree = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
  const outlet = outletStudy(root, toThree);
  const release=releaseStudy(panel,root,parts,toThree,()=>engineSource,(reframe=true)=>{
    selected=null;
    if(reframe)angle=release.direction();
    update(reframe);
  });
  const preheat=preheatStudy(panel,root,parts,toThree,(reframe=true)=>{
    selected=null;
    if(reframe)angle=preheat.direction();
    update(reframe);
  });
  const purge=purgeStudy(panel,root,parts,toThree,(reframe=true)=>{
    selected=null;
    if(reframe)angle=plane.value==="release"?release.direction():plane.value==="preheat"?preheat.direction():purge.direction();
    update(reframe);
  });
  const hot = headOutlets(panel,root,parts,toThree,fitReport.crankMM,(reframe,clear)=>{
    if(clear||reframe)selected=null;
    if(reframe)angle=hot.direction();
    update(reframe);
  });
  const heater = returnStudy(panel, root, toThree, () => {
    selected = null;
    angle = heater.direction();
    update();
  });
  const toolCase = new MeshBasicMaterial({
    color: 0x233747,
    transparent: true,
    opacity: 0.038,
    depthWrite: false,
  });
  function ghost(material) {
    if (!ghosts.has(material)) {
      const g = material.clone();
      Object.assign(g, { transparent: true, opacity: 0.13, depthWrite: false });
      ghosts.set(material, g);
    }
    return ghosts.get(material);
  }
  // Thin solid line between two engine-mm points, readable on every device.
  function strut(a, b, radius, material) {
    const p = toThree(a),
      q = toThree(b),
      m = new Mesh(new CylinderGeometry(radius, radius, 1, 10), material);
    m.position.lerpVectors(p, q, 0.5);
    m.quaternion.setFromUnitVectors(
      new Vector3(0, 1, 0),
      q.clone().sub(p).normalize(),
    );
    m.scale.y = p.distanceTo(q);
    refs.add(m);
  }
  function buildRefs() {
    const flat = (color, opacity = 1) =>
      new MeshBasicMaterial({
        color,
        transparent: opacity < 1,
        opacity,
        depthWrite: opacity === 1,
        side: DoubleSide,
        toneMapped: false,
      });
    const cyan = flat(0x27c6da),
      pink = flat(0xe0409a),
      plane = new Mesh(new PlaneGeometry(0.44, 0.23), flat(0xffffff, 0.14));
    plane.rotation.y = Math.PI / 2;
    plane.position.set(0, 0, 0.012);
    refs.add(plane);
    const deck = kin.values.deckMM;
    for (const c of kin.cylinders) {
      strut([c.b * 30, c.y, 0], [c.b * (deck + 8), c.y, 0], 0.0007, cyan);
      const ring = new Mesh(new TorusGeometry(0.046, 0.0006, 8, 64), cyan);
      ring.rotation.y = Math.PI / 2;
      ring.position.copy(toThree([c.b * deck, c.y, 0]));
      refs.add(ring);
    }
    // Both exports now share the cyan axes. Preserve the old datum for comparison.
    for (const c of kin.cylinders)
      strut(
        [c.b * 36, c.phase05Y, 0],
        [c.b * deck, c.phase05Y, 0],
        0.0007,
        pink,
      );
  }
  function pose(cycle) {
    const st = kin.state(cycle);
    for (const { o } of internals) {
      const d = o.userData,
        [kind, n] = d.body.split(".");
      if (kind === "crank")
        o.quaternion.setFromAxisAngle(crankAxis, (cycle * Math.PI) / 180);
      else if (kind === "rod" || kind === "piston") {
        const s = st[n - 1];
        o.position.copy(toThree(kind === "rod" ? s.pin : s.wrist));
        o.quaternion.setFromAxisAngle(
          crankAxis,
          ((kind === "rod" ? s.rodDeg : s.pistonDeg) * Math.PI) / 180,
        );
      }
    }
    return st;
  }
  function stopTurn() {
    cancelAnimationFrame(turning);
    turning = 0;
    $("[data-turn]").classList.remove("on");
    $("[data-spin]").classList.remove("on");
  }
  function load(_, study) {
    return (ready ??= (async () => {
      const l = new GLTFLoader();
      // Sites caps file size. Decode once for both the parser and original GLB download.
      const [
        bytes,
        up,
        abs,
        apron,
        mount,
        inner,
        casting,
        seamAsset,
        seatAsset,
        timing,
        layout,
        valveAsset,
        cavities,
        hardware,
        cores,
        guideAsset,
      ] = await Promise.all([
        engineBytes(),
        l.loadAsync("./assets/upstream.glb"),
        l.loadAsync("./assets/abs.glb"),
        study.engineSupports(new Set(roll.structure.map((row) => row.fixed))),
        l.loadAsync("./assets/front-mount.glb"),
        l.loadAsync("./assets/ez36-internals.glb"),
        l.loadAsync("./assets/ez36-case.glb"),
        l.loadAsync("./assets/ez36-seam.glb"),
        l.loadAsync("./assets/ez36-seats.glb"),
        l.loadAsync("./assets/ez36-timing.glb"),
        fetch("./timing-layout.json").then((r) => r.json()),
        l.loadAsync("./assets/ez36-valves.glb"),
        l.loadAsync("./assets/ez36-passages.glb"),
        l.loadAsync("./assets/ez36-oil.glb"),
        l.loadAsync("./assets/ez36-galleries.glb"),
        l.loadAsync("./tools/398744300.glb"),
      ]);
      install.attach(guideAsset.scene);
      const engine = await l.parseAsync(bytes.buffer, "");
      driveSurfaces(engine.scene);
      engineSource=new Blob([bytes], { type: "model/gltf-binary" });
      engineBlob = $("[data-engine-download]").href = URL.createObjectURL(engineSource);
      for (const o of [...inner.scene.children]) {
        if (!o.userData.phase06) continue;
        const entry = {
          o,
          base: o.position.clone(),
          orientation: o.quaternion.clone(),
          move: new Vector3(),
          key: "internal",
        };
        internals.push(entry);
        parts.push(entry);
        root.add(o);
      }
      if (casting.scene.children.length !== 12) throw Error("Incomplete case");
      for (const o of [...casting.scene.children]) {
        parts.push({
          o,
          base: o.position.clone(),
          orientation: o.quaternion.clone(),
          move: new Vector3(),
          key: "section",
        });
        root.add(o);
      }
      if (internals.length !== 179)
        throw Error("Internal study incomplete: " + internals.length);
      for (const o of [
        ...engine.scene.children,
        ...up.scene.children,
        ...abs.scene.children,
        ...apron,
        ...mount.scene.children,
      ]) {
        const d = o.userData,
          support =
            ["mount", "h6", "cross"].includes(d.part) ||
            d.occurrence?.startsWith("structure.bow") ||
            /structure\.(LH|RH)\.transmission/.test(d.occurrence),
          mountFit = d.occurrence?.startsWith("fit."),
          rail = roll.structure.some((r) => r.fixed === d.occurrence),
          under = d.occurrence?.startsWith("structure.ub.apron"),
          header = d.groupID === "header",
          hydraulic =
            [...roll.abs, ...clampRows].some((r) => r.fixed === d.occurrence) ||
            d.groupID === "module" ||
            (d.groupID === "fixed" && !["RR", "RL"].includes(d.channel));
        if (
          !support &&
          !d.engineStudy &&
          !header &&
          !hydraulic &&
          !under &&
          !rail
        )
          continue;
        if (hydraulic) {
          d.finish = o.material.name;
          d.drawing = "VDC-5";
        }
        if (under) {
          d.part =
            d.occurrence === "structure.ub.apron"
              ? "Front under cover"
              : d.occurrence.replace("structure.ub.apron.", "Cover · ");
          d.finish = o.material.name;
          d.drawing = "EI-02699";
        }
        if (rail) {
          d.part = d.occurrence.split(".").slice(2).join(" ");
          d.drawing = "ME-04442";
          d.finish = o.material.name;
        }
        if (support) {
          d.part = d.occurrence.split(".").slice(1).join(" ");
          d.finish = o.material.name;
          d.drawing = "AT-05568";
        }
        if (under || rail || header || hydraulic || support || mountFit)
          o.position.set(0, -0.59, -0.267);
        const [x, y, z] =
          rail || support
            ? [0, 0, 0]
            : under
              ? [0, 0, -235]
              : hydraulic
                ? [0, 0, 0]
                : header
                  ? [0, 0, -114]
                  : d.moveMM;
        parts.push({
          o,
          base: o.position.clone(),
          orientation: o.quaternion.clone(),
          move: new Vector3(x, z, -y).multiplyScalar(0.001),
          key: support
            ? "supports"
            : rail
              ? "rail"
              : under
                ? "apron"
                : hydraulic
                  ? "abs"
                  : header
                    ? "exhaust"
                    : d.groupID,
        });
        root.add(o);
      }
      if (timing.scene.children.length !== 940)
        throw Error("Incomplete timing assembly");
      placeTiming = timingPose(layout);
      for (const o of [...timing.scene.children]) {
        parts.push({
          o,
          base: o.position.clone(),
          orientation: o.quaternion.clone(),
          key: "timingStudy",
        });
        root.add(o);
      }
      if (valveAsset.scene.children.length !== 422)
        throw Error("Incomplete valvetrain");
      for (const o of [...valveAsset.scene.children]) {
        parts.push({
          o,
          base: o.position.clone(),
          orientation: o.quaternion.clone(),
          key: "valvetrain",
        });
        root.add(o);
      }
      for (const [asset, key, count] of [
        [seamAsset, "seam", 32],
        [seatAsset, "seam", 21],
        [hardware, "oilDetail", 34],
        [cores, "oilCore", 28],
      ]) {
        if (asset.scene.children.length !== count)
          throw Error("Incomplete engine layer " + key);
        for (const o of [...asset.scene.children]) {
          parts.push({
            o,
            key,
            base: o.position.clone(),
            orientation: o.quaternion.clone(),
          });
          root.add(o);
        }
      }
      if (cavities.scene.children.length !== 3)
        throw Error("Missing passage geometry");
      for (const o of [...cavities.scene.children]) {
        parts.push({
          o,
          base: o.position.clone(),
          orientation: o.quaternion.clone(),
          key: "passage",
        });
        root.add(o);
      }
      // Highlight the checked path through the RH supply and block crossover.
      // The rest of the sender route uses the actual exported negative spaces.
      const guide = new CurvePath();
      const nodes = oilAudit.switch.guideMM.map(([x, y, z]) =>
        new Vector3(x, z, -y).multiplyScalar(0.001),
      );
      nodes.slice(1).forEach((v, i) => guide.add(new LineCurve3(nodes[i], v)));
      const trace = new Mesh(
        new TubeGeometry(guide, 420, 0.0018, 16, false),
        new MeshBasicMaterial({ color: 0xffac42 }),
      );
      trace.userData = {
        occurrence: "guide.pressure",
        part: "RH supply to LH transfer",
        drawing: "Proposed 3.6 mm guide",
      };
      root.add(trace);
      parts.push({
        o: trace,
        base: trace.position.clone(),
        orientation: trace.quaternion.clone(),
        key: "guide",
      });
      buildRefs();
    })().catch((err) => {
      ready = null;
      throw err;
    }));
  }
  const drive = driveStudy(panel, root, (reframe) => {
    selected = null;
    if (!reframe) return draw();
    angle = drive.direction();
    update();
  });
  const directions = {
    weave: [.21,.92,.48],
    ribs: [-.28,-.9,.55],
    generator: [.65, .35, 1],
    compressor: [.88, .62, 1],
    beltService: [.22,.11,1],
    firing: [0.08, 1, .25],
    returnLH: [0.73, -0.68, -1],
    returnRH: [-0.73, -0.68, -1],
    bays: [0, -1, 0.095],
    rodRH: [0.53, 0.23, 1],
    rodLH: [-0.53, 0.23, 1],
    tool: [0.22, -0.23, 1],
    shaft: [-1, 0.29, 0.21],
    bearing: [-0.48, 0.84, 0.85],
    flow: [0.36, 0.93, 1],
    bankR: [-1, 0.33, -0.58],
    bankL: [1, 0.33, -0.58],
    portR: [1, 0.08, 0.15],
    portL: [-1, 0.08, 0.15],
    liftR: [-0.42, 0.34, 1],
    liftL: [0.42, 0.34, 1],
    can: [1, -0.16, 0.5],
    underside: [0, -1, 0.001],
    filter: [-0.52, -0.54, 1],
    filler: [0.29, 1, 0.74],
    iso: [0.74, 0.49, 1],
    front: [0, 0.015, 1],
    coolingLines: [-0.44,-0.32,1],
    sprocket: [0.26, 0.24, 1],
    hotFront:[.04,.38,1],
    hotL:[.85,.46,.55],
    hotR:[-.86,.42,.65],
    releaseEgr:[-.68,.25,-1],
    releaseCatch:[.72,.49,-1],
    releaseWires:[-.48,.05,1.22],
    releaseBoot:[-.28,1,-.66],
    releaseBracket:[-.46,.65,.72],
    releaseVent:[.36,.84,.57],
    releaseBore:[.14,.59,.9],
    releaseA1:[.79,.13,.58],
    releasePlug:[-.93,.4,-.6],
    releasePins:[-.92,.1,-.3],
    releaseBolts:[-.3,.24,-1],
    releaseLift:[.47,.18,-1],
    loopRear:[-.22,.83,-1],
    loopWide:[-.8,.59,-1],
    loopShort:[-.58,.92,-1],
    loopLong:[-.19,1,-.74],
    loopGap:[.94,.35,-.7],
    loopClip:[-.6,.5,-1],
    clipStraight:[-.26,.57,-1],
    clipElbow:[.72,.38,-1],
    clipReturn:[-.53,.61,-1],
    clipBranch:[.65,.48,-1],
    purgeFit:[-.37,.54,-1],
    purgePipe:[-.42,.66,-1],
    purgeAccess:[-1,.42,-.44],
    purgeHose:[-1,-.66,-.6],
    purgePlug:[-.48,.85,-1],
    purgeOld:[-.82,-.37,-1],
    purgeGap:[-1,-.4,-.45],
    purgeLine:[-.6,-.61,-1],
    throttleRear:[-.33,-.28,-1],
    throttlePorts:[.31,-1,-.61],
    throttleShaft:[.31,.18,-1],
    senderClose:[.64,.27,1],
    e8Rear:[-.22,.22,-1],
    waterRear: [.32,.22,-1],
    returnPipe:[1,.39,.48],
    returnBack:[.35,.24,-1],
    returnElbow:[1,-.36,-.37],
    discharge: [.23,1,.62],
    waterPocket: [-.35,.23,1],
    waterStack: [.94,.38,-.48],
    rear: [0.1, 0.1, -1],
    left: [1, 0.09, 0.05],
    top: [0, 1, 0.001],
    below: [0, -1, 0.24],
    // From the RH side, ahead and above, looking into the opened bank.
    roof: [-1, 0.41, 0.09],
    ear: [-1, 0.15, -0.56],
    insert: [-0.65, 0.12, 1],
    journalfit: [-1, 0.14, 0.63],
    rearseal: [-0.6, 0.36, -1],
    rearface: [-0.15, 0.08, -1],
    seam: [1, 0, 0],
    web: [-0.18, 0.12, -1],
    parting: [-0.39, 1, 0.38],
    lift: [1, 0.38, -0.46],
    get assemble() { return seam.assemblyAngle(); },
    get install() { return install.direction(); },
    get extract() { return extraction.direction(); },
    get piston() { return piston.direction(); },
    get shells() { return seam.shellAngle(); },
    boreFace: [-1, 0, 0.0001],
    fasteners: [-0.62, 0.37, 1],
    fastener: [-0.33, 0.26, 1],
    crank: [-0.86, 0.42, 0.56],
  };
  const marker = new Group(),
    orange = new MeshBasicMaterial({
      color: 0xff8b19,
      depthTest: false,
      depthWrite: false,
      toneMapped: false,
    });
  const dots = [0, 1].map(
    () => new Mesh(new SphereGeometry(0.0006, 18, 12), orange),
  );
  const line = new Mesh(new CylinderGeometry(0.00022, 0.00022, 1, 12), orange);
  for (const o of [line, ...dots]) {
    o.renderOrder = 100;
    marker.add(o);
  }
  root.add(marker);
  let gap;
  const axis = new Vector3(0, 0, -1),
    rotation = new Quaternion();
  function fit() {
    if (gap) {
      const target = root.localToWorld(line.position.clone());
      span = Math.max(0.43, gap.mm * 0.023);
      frame(
        target,
        Math.max(0.68, gap.mm * 0.028),
        new Vector3(...directions[angle]).normalize().multiplyScalar(48),
      );
      draw();
      return;
    }
    const box = new Box3();
    root.updateMatrixWorld(true);
    const toolView =
      sel.value === "crank" && journals.active() && journals.toolPose() != null;
    for (const { o, key } of parts)
      if (o.visible && !(toolView && key === "section")) box.expandByObject(o);
    if (toolView) journals.frameTools(box);
    if (jointView() && shell.value === "piston") piston.bounds(box, root);
    if (jointView() && shell.value === "install") install.bounds(box);
    if (jointView() && shell.value === "extract") extraction.bounds(box);
    if (jointView() && seam.active()) seam.bounds(box, parts, root);
    if (sel.value === "crank" && !journals.active() && !jointView()) {
      // Fixed bounds keep the view centered across the stroke.
      box.expandByPoint(root.localToWorld(toThree([-202, -214, -106])));
      box.expandByPoint(root.localToWorld(toThree([202, 193, 106])));
    }
    if (sel.value === "chains" && plane.value === "piston") {
      const c = kin.cylinders.find((c) => c.n === +station.value);
      box.expandByPoint(root.localToWorld(toThree([c.b * 52, c.y, 0])));
    }
    if (sel.value === "lube" && oilStage.value === "saddle") {
      box.makeEmpty();
      box.expandByPoint(root.localToWorld(toThree([-229,-195,-214])));
      box.expandByPoint(root.localToWorld(toThree([-97,-112,-116])));
    }

    if (sel.value === "chains" && plane.value === "pocket") {
      box.makeEmpty();
      box.expandByPoint(root.localToWorld(toThree([48,-201,-201])));
      box.expandByPoint(root.localToWorld(toThree([158,-142,-115])));
    }
    if (sel.value === "drive" && ["weave","ribs"].includes(angle)) {
      box.makeEmpty();
      box.expandByPoint(root.localToWorld(toThree([15,-281,211])));
      box.expandByPoint(root.localToWorld(toThree([110,-255,227])));
    }
    if (sel.value === "chains" && plane.value === "outlet") {
      box.makeEmpty();
      box.expandByPoint(root.localToWorld(toThree([-105,-202,-189])));
      box.expandByPoint(root.localToWorld(toThree([136,-50,-92])));
    }
    if (sel.value === "chains" && plane.value === "headsHot") hot.bounds(box);
    if (sel.value === "chains" && plane.value === "purge") purge.bounds(box);
    if (sel.value === "chains" && plane.value === "preheat") preheat.bounds(box);
    if (sel.value === "chains" && plane.value === "release") release.bounds(box);
    if (sel.value === "chains" && plane.value === "heater") heater.bounds(box);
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
  // Depth tint on inspection views only. Retain the exported base color,
  // normal and roughness maps and leave installed engine materials untouched.
  function pumpRecess(p,plate=false) {
    if (p.depthTint) return p.depthTint;
    const geometry=p.o.geometry;
    const pos=geometry.attributes.position;
    const colors=[];
    for (let i=0;i<pos.count;i++) {
      const depth=(plate ? 1 : -1)*(pos.getZ(i)*1000-181);
      const band=plate ? 2.6 : 16;
      const light=1-.89*Math.min(1,Math.max(0,depth/band));
      colors.push(light,light,light);
    }
    geometry.setAttribute("color",new Float32BufferAttribute(colors,3));
    p.depthTint=p.material.clone();
    p.depthTint.vertexColors=true;
    return p.depthTint;
  }
  const mounted = ["installed", "open", "well"];
  function timingAngle(mode) {
    if (valveModes.includes(mode)) {
      if (mode === "avcs" || mode === "piston") return "front";
      return (
        (["single", "springs"].includes(mode)
          ? "lift"
          : mode === "ports"
            ? "port"
            : "bank") + (+station.value % 2 ? "R" : "L")
      );
    }
    return (
      {
        impeller: "waterRear",
        pumpStack: "waterStack",
        pocket: "waterPocket",
        outlet: "discharge",
        heater: heater.direction(),
        headsHot: hot.direction(),
        purge: purge.direction(),
        preheat: preheat.direction(),
        release: release.direction(),
        stack: "iso",
        crank: "iso",
        installed: "iso",
        open: "sprocket",
        well: "underside",
        cover: "rear",
        pan: "top",
      }[mode] || "sprocket"
    );
  }
  // Local positive X points inboard on this side of the car.
  const filterAxis = new Vector3(1, 0, 0),
    filterCenter = new Vector3(0, -0.171, 0.152);
  function releaseFilter(p, amount) {
    const angle = -2 * Math.PI * Math.min(10, (84 * amount) / 1.5);
    const o = p.o;
    o.position
      .copy(p.base)
      .sub(filterCenter)
      .applyAxisAngle(filterAxis, angle)
      .add(filterCenter);
    o.position.x -= 0.084 * amount;
    o.quaternion.setFromAxisAngle(filterAxis, angle).multiply(p.orientation);
  }
  const rearStudy = () => ["insert", "journalfit", "rearseal", "rearface"].includes(shell.value);
  const jointView = () =>
    sel.value === "crank" &&
    (["piston", "extract", "install"].includes(shell.value) || seam.active() || rearStudy() || ["seats", "fastened", "bolts", "upper", "tower"].includes(shell.value));
  const jointAngle = () =>
    ["piston", "extract", "install"].includes(shell.value) || rearStudy() || seam.active() ? shell.value : shell.value === "upper"
      ? upper.value
        ? "fastener"
        : "roof"
      : shell.value === "tower"
        ? "ear"
        : shell.value === "bolts"
          ? joint.value
            ? "fastener"
            : "fasteners"
          : "boreFace";
  function update(reframe = true) {
    const jointStudy = jointView(),
      isolated = jointStudy && shell.value === "bolts",
      seamView = jointStudy && seam.active();
    // In ME-03429 the RH side faces up. Return to vehicle axes on exit.
    const benchAngle = seamView ? seam.bench() : 0;
    if (root.rotation.z !== benchAngle) {
      root.rotation.z = benchAngle;
      root.updateMatrixWorld(true);
    }
    drive.controls(sel.value === "drive");
    seam.controls(seamView);
    piston.el.hidden = !(jointStudy && shell.value === "piston");
    install.controls(jointStudy && shell.value === "install");
    extraction.controls(jointStudy && shell.value === "extract");
    const [title, list, page, desc] = views[sel.value],
      crankView = sel.value === "crank",
      timingView = sel.value === "chains",
      amount = crankView || timingView ? 0 : split.valueAsNumber / 100;
    const bays = crankView && journals.active() && journals.bays();
    const locked = crankView && journals.active() ? journals.toolPose() : null;
    const flow = sel.value === "passages",
      lube = sel.value === "lube";
    $("[data-oil]").hidden = !lube;
    const thermal = lube && oilStage.value === "thermostat";
    const travelMM = thermal ? liftControl.valueAsNumber : 0;
    showCooler(lube && oilStage.value,oilView.value,split.valueAsNumber,travelMM);
    if (thermal) {
      if (!valveRow.parentNode) $("[data-oil]").after(valveRow);
      valveRow.querySelector("output").textContent = travelMM.toFixed(2) + " mm";
      valveRow.firstChild.setAttribute("aria-pressed",travelMM === 0);
      valveRow.lastChild.setAttribute("aria-pressed",travelMM === 9);
    } else valveRow.remove();
    const switchStudy =
      lube && oilStage.value === "switch" && oilView.value !== "paths";
    const pressurized = switchStudy && contact.value === "open";
    if (switchStudy) {
      if (!contactRow.parentNode) $("[data-oil]").after(contactRow);
      const lamp = contactRow.querySelector("output");
      lamp.textContent = pressurized ? "Open · Lamp off" : "Ground · Lamp on";
      lamp.style.color = pressurized ? "#a5e8cd" : "#ffb473";
    } else contactRow.remove();
    if (lube && oilStage.value === "pan") {
      if (!railRow.parentNode) $("[data-oil]").after(railRow);
    } else railRow.remove();
    const bypass = oilStage.value === "bypass";
    const valveStudy =
      lube &&
      (oilStage.value === "relief" || bypass) &&
      oilView.value !== "paths";
    if (lube && oilStage.value === "drill") {
      if (!feedRow.parentNode) $("[data-oil]").after(feedRow);
      feedRow.querySelector("output").textContent = feedAngle.value + "°";
    } else feedRow.remove();
    if (valveStudy) {
      if (!strokeRow.parentNode) $("[data-oil]").after(strokeRow);
      const lift = stroke.valueAsNumber;
      const fraction = bypass
        ? Number(lift > 0)
        : oilAudit.relief.liftMMAndExposedWidth[Math.round(lift * 10)][1];
      const readout =
        lift.toFixed(1) +
        " mm · " +
        (fraction === 0 ? "Closed" : fraction === 1 ? "Open" : "Opening");
      strokeRow.querySelector("[data-window]").textContent = readout;
      stroke.setAttribute("aria-valuetext", readout);
    } else strokeRow.remove();
    if (lube) {
      root.updateWorldMatrix(true, false);
      const [start, range] = oilViews[oilStage.value];
      sideSection.set(new Vector3(-1,0,0), -.091)
        .applyMatrix4(root.matrixWorld);
      cutPlane
        .set(new Vector3(0, 0, -1), start - range * amount)
        .applyMatrix4(root.matrixWorld);
    }
    $("[data-fluid]").hidden = !flow;
    if (flow) {
      root.updateWorldMatrix(true, false);
      cutPlane
        .set(new Vector3(0, 0, -1), 0.19 - 0.38 * amount)
        .applyMatrix4(root.matrixWorld);
    }
    const layer = plane.value,
      n = +station.value,
      bank = n % 2 ? "RH" : "LH",
      detail = timingView && valveModes.includes(layer);
    const discharge = timingView && layer === "outlet";
    outlet(discharge, timerAngle);
    const returnView=timingView && layer==="heater";
    heater.show(returnView);
    const headsHot=timingView && layer==="headsHot";
    const purgeView=timingView&&layer==="purge";
    const loopView=timingView&&layer==="preheat";
    const releaseView=timingView&&layer==="release";
    hot.show(headsHot,purgeView||loopView||releaseView);
    purge.show(purgeView,loopView||releaseView);
    preheat.show(loopView,releaseView);
    release.show(releaseView);
    $("[data-avcs]").hidden = !detail;
    valves.update(
      timingView ? timerAngle : 0,
      detail ? +advance.value : 0,
      detail ? +retard.value : 0,
    );
    const test =
      sel.value === "clamp"
        ? clampRows
        : sel.value === "rail"
          ? roll.structure
          : sel.value === "pipe"
            ? roll.abs
            : null;
    gap = test?.[split.valueAsNumber + 3];
    marker.visible = !!gap;
    if (gap) {
      rotation.setFromAxisAngle(axis, (gap.degrees * Math.PI) / 180);
      gap.localMM.forEach(([x, y, z], i) =>
        dots[i].position.set(x, z, -y).multiplyScalar(0.001),
      );
      const a = dots[0].position,
        b = dots[1].position;
      line.position.lerpVectors(a, b, 0.5);
      line.quaternion.setFromUnitVectors(
        new Vector3(0, 1, 0),
        b.clone().sub(a).normalize(),
      );
      line.scale.y = a.distanceTo(b);
    }
    for (const p of parts) {
      const { o, base, move, key, orientation } = p;
      p.material ??= o.material;
      if (releaseView) {
        release.place(p,selected,tint,ghost);
        continue;
      }
      if(key==="releaseContext"||key==="releaseStudy"){o.visible=false;continue;}
      if (loopView) {
        preheat.place(p,selected,tint,ghost);
        continue;
      }
      if(key==="loopContext"||key==="loopStudy"){o.visible=false;continue;}
      if (purgeView) {
        purge.place(p,selected,tint,ghost);
        continue;
      }
      if (headsHot) {
        hot.place(p,selected,tint,ghost);
        continue;
      }
      if (p.key==="purgeContext"||p.key==="purgeStudy"||p.key==="hoseStudy"||p.key==="throttleStudy") {o.visible=false;continue;}
      if (returnView) {
        heater.place(p,selected,tint,ghost);
        continue;
      }
      if (discharge) {
        const id=o.userData.occurrence;
        const rotor=id==="ez.centre.water.pump.impeller";
        o.visible=rotor||["ez.centre.upper.oil.pan","oil.gallery.0","ez.centre.water.pump.body"].includes(id);
        o.material=p.material;
        if(o.visible){
          o.position.copy(base);
          o.quaternion.copy(orientation);
          if(rotor)placeTiming(p,timerAngle,"all");
          o.material=o===selected?tint(p.material):rotor?p.material:ghost(p.material);
        }
        continue;
      }
      if (sel.value === "drive") {
        drive.place(p, selected === o ? tint(p.material) : p.material);
        continue;
      }
      if (o.userData.occurrence?.startsWith("ez.centre.thermostat."))
        valveMotion(o,o.userData.occurrence,travelMM);
      if (!piston.el.hidden || !extraction.el.hidden || !install.el.hidden) {
        // A previous crank lift can leave a translation on the shaft,
        // and a shell inspection can leave individual main halves rotated.
        // pose() only adjusts shaft rotation and the moving assemblies.
        if (key === "internal") {
          o.position.copy(base);
          o.quaternion.copy(orientation);
        }
        o.visible = false;
        o.material = p.material;
        continue;
      }
      if (seamView) {
        seam.place(p, selected, tint);
        continue;
      }
      if (key === "seam") {
        o.visible = false;
        continue;
      }
      if (key === "filter") o.quaternion.copy(orientation);
      if (
        key === "oilDetail" &&
        o.userData.section === "switch" &&
        !switchStudy
      )
        switchPose(p, 0);
      if (
        key === "oilDetail" &&
        p.lift &&
        (!valveStudy || (o.userData.section === "cartridge") !== bypass)
      )
        reliefPose(p, 0);
      if (lube) {
        const core = ["oilCore", "guide", "passage"].includes(key),
          section = oilStage.value;
        const surface =
          key === "oilDetail" ||
          (section === "pump" && /rotor|annulus/.test(o.userData.occurrence));
        const reveal = oilView.value === "ghost";
        const dim =
          reveal &&
          !core &&
          !(section === "thermostat" && /\.(spring|capsule|stem|flange|bridge|poppet|jiggle\.pin|cage|gasket)$/.test(o.userData.occurrence)) &&
          !(section === "hoses" && /^(oil\.nipple\.|ez\.centre\.(pipe\.|cooler\.(crossover|return|supply|clip\.)))/.test(o.userData.occurrence)) &&
          !(
            section === "pan" &&
            rail.value === "drains" &&
            o.userData.occurrence?.startsWith("oil.bed.")
          ) &&
          !(
            surface &&
            [
              "switch",
              "bypass",
              "cartridge",
              "seals",
              "pump",
              "relief",
            ].includes(section) &&
            !(
              bypass &&
              ["oil.domeCap", "oil.core"].includes(o.userData.occurrence)
            ) &&
            o.userData.occurrence !== "oil.valve.body"
          );
        p.oilGhost = dim;
        o.visible =
          oilMember(p, section) &&
          (core ? oilView.value !== "slice" : oilView.value !== "paths");
        if (o.visible) {
          o.position.copy(base);
          o.quaternion.copy(orientation);
          if (valveStudy) reliefPose(p, stroke.valueAsNumber);
          if (
            switchStudy &&
            key === "oilDetail" &&
            o.userData.section === "switch"
          )
            switchPose(p, pressurized ? oilAudit.switch.contactTravelMM : 0);
          if (
            section === "drill" &&
            (core || o.userData.occurrence.startsWith("ezi.crank."))
          )
            o.quaternion.setFromAxisAngle(
              crankAxis,
              (feedAngle.valueAsNumber * Math.PI) / 180,
            );
          let finish = p.material;
          if (
            section === "drill" &&
            core &&
            o.userData.part.startsWith("throw")
          ) {
            if (!p.feedMaterial) {
              p.feedMaterial = p.material.clone();
              p.feedMaterial.color.set(0x0094bd);
              p.feedMaterial.emissive?.set(0x00445e);
            }
            finish = p.feedMaterial;
          }
          o.material = cutMaterial(
            o === selected ? tint(p.material) : finish,
            dim,
          );
          if (section === "saddle") o.material=cropOil(o.material);
        }
        continue;
      }
      if (key === "oilCore" || key === "guide") {
        o.visible = false;
        continue;
      }
      if (key === "oilDetail") {
        const cartridge = o.userData.section === "cartridge";
        o.visible =
          (bays && /^oil\.(ring\.\d+|panSeal)$/.test(o.userData.occurrence)) ||
          sel.value === "all" ||
          (timingView && mounted.includes(layer)) ||
          (cartridge && ["filter", "can", "underside"].includes(sel.value)) ||
          sel.value === "oil";
        o.position.copy(base);
        if (cartridge)
          releaseFilter(
            p,
            ["filter", "underside"].includes(sel.value) ? amount : 0,
          );
        o.material = selected === o ? tint(p.material) : p.material;
        continue;
      }
      if (flow || key === "passage") {
        const m = o.userData,
          id = m.occurrence || "",
          fill = key === "passage";
        const liner = /^ez\.(LH|RH)\.cylinder\.liner\./.test(id);
        const body =
          liner ||
          /^ez\.(LH|RH)\.(crankcase|journal\.insert|deck|head\.gasket|cylinder\.head)$/.test(
            id,
          );
        o.visible =
          flow &&
          (fill
            ? circuit.value === "all" || circuit.value === m.channel
            : walls.value === "liners"
              ? liner
              : body && walls.value !== "bare");
        if (o.visible) {
          o.position.copy(base);
          o.quaternion.copy(orientation);
          o.material = cutMaterial(
            o === selected ? tint(p.material) : p.material,
            !fill && walls.value === "ghost",
          );
        }
        continue;
      }
      if (key === "valvetrain") {
        const m = o.userData;
        o.visible =
          sel.value === "all" ||
          (timingView &&
            (mounted.includes(layer) ||
              layer === "crank" ||
              (detail &&
                m.channel === bank &&
                (["single", "springs", "piston"].includes(layer)
                  ? m.cylinder === n
                  : layer === "avcs"
                    ? m.occurrence.includes(".avcs.")
                    : layer === "ports"
                      ? /\d[AB]\.(valve|seat)$/.test(m.occurrence)
                      : true))));
        if (o.visible) valves.place(p);
        o.material =
          selected === o
            ? tint(p.material)
            : detail && layer === "springs" && m.occurrence.endsWith(".bucket")
              ? ghost(p.material)
              : p.material;
        continue;
      }
      const waterID = o.userData.occurrence;
      if (timingView && waterID?.startsWith("ez.centre.water.pump.")) {
        const item = waterID.slice("ez.centre.water.pump.".length);
        o.visible = mounted.includes(layer) || ["pumpStack","LH"].includes(layer)
          || (layer === "impeller" && !item.startsWith("bolt."));
        if (o.visible) {
          o.position.copy(base);
          o.quaternion.copy(orientation);
          if (item === "impeller") placeTiming(p,timerAngle,"all");
          if (layer === "pumpStack") {
            const dz = item.startsWith("bolt.") ? 30
              : {body:0,bearing:13,seal:-17,gasket:-36,impeller:-74}[item];
            o.position.z += dz*.001;
          }
        }
        o.material = selected === o ? tint(p.material)
          : layer === "impeller" && item === "body" ? pumpRecess(p,true) : p.material;
        continue;
      }
      if (key === "timingStudy") {
        if (timingView && ["impeller","pumpStack"].includes(layer)) {
          o.visible = waterID.startsWith("tm.LH.water.");
          if (o.visible) {
            placeTiming(p,timerAngle,"all");
            if (layer === "pumpStack") o.position.z += .048;
          }
          o.material = selected === o ? tint(p.material) : p.material;
          continue;
        }
        if (detail) {
          const m = o.userData;
          o.visible =
            layer === "avcs" &&
            m.channel === bank &&
            ["intake", "exhaust"].includes(m.orbit) &&
            m.occurrence.endsWith(".drum");
          if (o.visible) placeTiming(p, timerAngle, "all");
          o.material = selected === o ? tint(p.material) : p.material;
          continue;
        }
        o.material = selected === o ? tint(p.material) : p.material;
        if (timingView)
          placeTiming(
            p,
            timerAngle,
            mounted.includes(plane.value) ? "all" : plane.value,
          );
        else if (sel.value === "all") placeTiming(p, 0, "all");
        else o.visible = false;
        continue;
      }
      if (timingView) {
        const mode = plane.value;
        const housing =
          o.userData.engineStudy && o.userData.occurrence.startsWith("ez.");
        const inside = key === "internal";
        // pose() rotates the crank but never translates its journals or
        // shells. Drop the previous inspection offsets before timing.
        if (inside) o.position.copy(base);
        o.visible =
          inside &&
          (mode === "crank" ||
            mounted.includes(mode) ||
            (mode === "piston" && o.userData.body === "piston." + n));
        if (housing) {
          o.position.copy(base);
          o.quaternion.copy(orientation);
          if (mode === "installed") o.visible = true;
          if (mode === "pocket") o.visible = [
            "ez.centre.upper.oil.pan","ez.centre.upper.oil.pan.chain.land",
            "ez.centre.thermostat.seat","ez.centre.lower.pan.land"
          ].includes(waterID);
          if (mode === "head" || mode === "ports")
            o.visible = key === "head" && o.userData.channel === bank;
          if (mode === "open")
            o.visible = ![
              "timing",
              "drive",
              "hardware",
              "accessories",
              "filler",
              "cap",
              "oring",
              "gauge",
              "service",
              "loom",
              "cooling",
            ].includes(key);
          if (mode === "well")
            o.visible = !["sump", "drive", "hardware"].includes(key);
          if (mode === "cover") o.visible = key === "timing";
          if (mode === "pan") o.visible = key === "sump";
        }
        o.material = selected === o ? tint(p.material)
          : mode === "pocket" && o.visible ? pumpRecess(p) : p.material;
        continue;
      }
      o.material =
        crankView &&
        (shell.value === "ghost" || locked !== null) &&
        key !== "internal"
          ? locked !== null
            ? toolCase
            : ghost(p.material)
          : p.material;
      if (
        crankView &&
        (selected === o ||
          (trace.classList.contains("on") &&
            o.userData.cylinder === +cylinder.value &&
            key === "internal"))
      )
        o.material = tint(p.material);
      o.quaternion.copy(orientation);
      if (gap) {
        o.visible = [gap.engine, gap.fixed].includes(o.userData.occurrence);
        o.position.copy(base);
        if (o.userData.occurrence === gap.engine) {
          o.position.applyQuaternion(rotation);
          o.quaternion.premultiply(rotation);
        }
        continue;
      }
      o.visible =
        key === "abs"
          ? sel.value === "fit" && !["RR", "RL"].includes(o.userData.channel)
          : list
            ? list.split(" ").includes(key)
            : ![
                "exhaust",
                "apron",
                "rail",
                "supports",
                "bracket",
                "isolator",
              ].includes(key);
      if (
        sel.value === "mount" &&
        o.userData.occurrence.startsWith("ez.centre.front.mount")
      )
        o.visible = true;
      if (sel.value === "apron")
        o.visible = ![
          "abs",
          "rail",
          "bracket",
          "isolator",
          "supports",
        ].includes(key);
      if (sel.value === "filter")
        o.visible =
          key === "filter" ||
          (key === "cooling" &&
            /^(Cooler (mount|O ring|connector)|Heat exchanger|Oil cooler plate)/.test(
              o.userData.part,
            ));
      if (jointStudy) {
        const d = o.userData;
        o.position.copy(base);
        if (rearStudy()) {
          const id = d.occurrence;
          const iron = key === "section" && id.endsWith(".journal.insert");
          const lip = id === "ez.centre.rear.crank.seal";
          if (shell.value === "insert") {
            o.visible = iron || /^ezi\.main\.7\./.test(id);
          } else if (shell.value === "journalfit") {
            o.visible = iron || /^ezi\.main\.7\./.test(id) ||
              id === "ezi.crank.journal.7" || id === "ezi.crank.tail" ||
              id === "ez.centre.crank.outlet";
          } else if (shell.value === "rearseal") {
            o.visible = lip || id === "ez.centre.crank.outlet" ||
              id === "ezi.crank.tail" || id === "ez.centre.rear.main.housing";
          } else {
            o.visible = key === "rear" || (key === "section" && (iron || id.endsWith(".casting")));
          }
          if (o.visible && !selected && (iron || lip)) o.material = tint(p.material);
          continue;
        }
        if (shell.value === "upper" || shell.value === "tower") {
          const tower = shell.value === "tower";
          o.visible = tower
            ? key === "section" ||
              !!d.upperSeat ||
              /^ez\.centre\.(intake\.(plenum|bell)|throttle\.|butterfly|stay\.fastener|bellhousing\.flange|machined\.bell\.face|bell\.seat|rear\.rib|plenum\.tab|resonator)/.test(
                d.occurrence,
              )
            : upper.value
              ? d.upperSeat === upper.value
              : key === "section" || !!d.upperSeat;
          if (
            o.visible &&
            d.upperSeat &&
            !selected &&
            (tower ? d.upperSeat === "U5" : !upper.value)
          )
            o.material = tint(p.material);
          continue;
        }
        o.visible = isolated
          ? !!d.caseSeat && (!joint.value || d.caseSeat === joint.value)
          : (key === "section" && d.channel === "RH") ||
            (shell.value === "fastened" && !!(d.caseSeat || d.upperSeat));
        // Exploded detail only. Keep the inlay concentric with its washer
        // in the installed and all-position views.
        if (isolated && joint.value && o.visible) {
          if (d.occurrence.endsWith(".washer")) o.position.x += 0.156;
          if (d.occurrence.endsWith(".inlay")) o.position.x += 0.176;
        }
        continue;
      }
      if (key === "section") {
        const mode = shell.value,
          bank = o.userData.channel;
        o.visible =
          crankView &&
          (mode === "ghost" ||
            ((bays || locked !== null) &&
              /\.(casting|journal\.insert)$/.test(o.userData.occurrence)) ||
            mode === "solid" ||
            (mode === "open" && bank === "LH") ||
            (mode === "other" && bank === "RH"));
      } else if (key === "internal") {
        o.visible = crankView || sel.value === "all";
      } else if (crankView) {
        o.visible =
          !!(o.userData.caseSeat || o.userData.upperSeat) &&
          ["solid", "ghost"].includes(shell.value);
      }
      o.position.copy(base);
      if (sel.value === "mount" || sel.value === "mounts") {
        if (["bracket", "isolator"].includes(key))
          o.position.addScaledVector(move, amount);
      } else if (sel.value === "apron") {
        if (key === "apron") o.position.addScaledVector(move, amount);
      } else if (["filter", "can", "underside"].includes(sel.value)) {
        if (key === "filter") {
          if (sel.value !== "can") releaseFilter(p, amount);
          else if (o.userData.part === "Filter gasket")
            o.position.x -= 0.032 * amount;
        }
      } else o.position.addScaledVector(move, amount);
    }
    if (sel.value === "all") pose(0);
    if (gap && parts.filter((p) => p.o.visible).length !== 2)
      throw Error("Measured pair is incomplete");
    split.disabled = sel.value === "fit" || locked !== null;
    $("[data-turn]").disabled = locked !== null;
    $("output").textContent = split.value + (gap ? "°" : "%");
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
    const under = sel.value === "apron";
    const dims = ["dimensions", "case", "deck", "head"].includes(sel.value);
    const review = $("[data-review]");
    review.setAttribute("download","");
    review.href = under
      ? "./engine-apron.csv"
      : dims
        ? "./engine-dimensions.csv"
        : "./engine-contacts.csv";
    review.textContent = under ? "26 checks" : dims ? "Sizes" : "Contacts";
    if (gap) {
      review.href = "./engine-roll.json";
      review.textContent = "Gaps";
    }
    if (under)
      $(".frame-info a:not([data-ref])").href =
        "https://www.ebay.com/itm/326787420887";
    const mountView = ["mount", "mounts"].includes(sel.value);
    if (mountView) {
      review.href = "./engine-mounts.json";
      review.textContent = "Fit";
    }
    if (sel.value === "clamp") {
      review.href = "./engine-motion.json";
      review.textContent = "Gaps";
    }
    if (mountView || ["clamp", "loom"].includes(sel.value))
      $(".frame-info a:not([data-ref])").href = mountView
        ? "https://www.subarupartsdeal.com/parts/subaru-bracket-complete-engine-mount-front~41032aj010.html"
        : "https://gmotors.net/p/1881";
    const travel = $("[data-travel-file]");
    travel.setAttribute("download","");
    travel.href =
      gap || mountView ? "./engine-motion.csv" : "./engine-sweep.csv";
    travel.textContent = gap || mountView ? "3,640 poses" : "Travel";
    const sheets = {
      "ME-03431": 210,
      "ME-03430": 209,
      "ME-04534": 7,
      "ME-04149": 9,
      "ME-04443": 153,
      "ME-04442": 152,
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
      "ME-03433": 212,
      "ME-03432": 210,
      "LU-02384": 287,
      "FU-04653": 2,
      "EX-02586": 237,
    };
    $("[data-ref]").href =
      drawing === "EI-02699" || (!drawing && under)
        ? manual.split("/4.%20Engine")[0] +
          "/10.%20Body%20Section%20%28Book%202%29.pdf#page=290"
        : drawing === "AT-05568"
          ? manual.split("/4.%20Engine")[0] +
            "/5.%20Transmission%20Section.pdf#page=517"
          : drawing === "VDC-5"
            ? manual.split("/4.%20Engine")[0] +
              "/6.%20Chassis%20Section.pdf#page=219"
            : manual + "#page=" + (sheets[drawing] || page);
    for (const b of panel.querySelectorAll("[data-angle]"))
      b.classList.toggle("on", b.dataset.angle === angle);
    const data = selected?.userData;
    $(".frame-info strong").textContent = data
      ? data.part +
        (!["LH", "RH"].includes(data.channel) ? "" : " · " + data.channel)
      : gap
        ? title + " · " + gap.mm.toFixed(2) + " mm"
        : title;
    $(".frame-info span").textContent = data
      ? (data.finish || "Steel").split(/ [|/] /).pop() +
        " · " +
        data.drawing +
        " · " +
        (selected.material.map ? "PBR maps" : "Uniform PBR") +
        " · Estimated"
      : gap
        ? sel.value === "clamp"
          ? "Rail clip and brake route estimated. Track the same pair at each angle."
          : gap.engine.split(".").slice(1).join(" ") +
            " to " +
            gap.fixed.split(".").slice(1).join(" ") +
            ". Hypothetical crank-axis roll."
        : desc;
    $("[data-timing]").hidden = !timingView;
    const staticRecess = releaseView || loopView || purgeView || headsHot || returnView || (timingView && layer === "pocket");
    $("[data-spin]").hidden = staticRecess;
    $("[data-home]").hidden = staticRecess;
    crankRow.hidden = !crankView || journals.practicing();
    const inspecting = crankView && journals.active();
    resume.trigger.hidden = !(inspecting || (crankView && ["install","shells"].includes(shell.value)));
    journals.show(inspecting);
    $("[data-station]").hidden = !crankView || inspecting || jointStudy;
    ignition.hidden = !crankView || shell.value !== "none";
    $("[data-joint-row]").hidden = !isolated;
    $("[data-upper-row]").hidden = !jointStudy || shell.value !== "upper";
    $("[data-turn]").hidden = jointStudy;
    split.parentElement.hidden = sel.value === "drive" || staticRecess || jointStudy || journals.practicing();
    for (const b of panel.querySelectorAll("[data-cycle]"))
      b.hidden = inspecting || jointStudy;
    refs.visible = crankView && shell.value === "compare";
    $(".ref-title span").textContent = crankView
      ? "Phase 06 · Preview"
      : "Phase 05 · Estimated";
    const engineLink = $("[data-engine-download]"),
      finishes = $("[data-finishes]"),
      photo = $(".frame-info a:not([data-ref])");
    engineLink.href = crankView ? "./assets/ez36-internals.glb" : engineBlob;
    engineLink.download = crankView ? "ez36-internals.glb" : "ez36.glb";
    finishes.href = crankView ? "./crank-reference.csv" : "./materials.csv";
    finishes.textContent = crankView ? "Sources" : "Finishes";
    photo.textContent = crankView ? "Evidence" : "Photo";
    if (crankView) {
      const cycle = !install.el.hidden ? install.cycle() : !extraction.el.hidden ? extraction.cycle() : seamView ? 0 : locked ?? split.valueAsNumber % 720,
        st = pose(cycle),
        one = st[0],
        n = +cylinder.value,
        active = st[n - 1];
      const moment = events.find((e) => e.n === n);
      if (!ignition.hidden) {
        for (const e of events) {
          const on = e.n === n && e.compressionTDC === cycle;
          e.button.classList.toggle("on", on);
          e.button.setAttribute("aria-pressed", String(on));
        }
      }
      panel.dataset.traced = String(n);
      panel.dataset.travel = active.travelMM.toFixed(3);
      panel.dataset.seals = parts.filter(
        (p) => p.key === "oilDetail" && p.o.visible,
      ).length;
      panel.dataset.caseCount = parts.filter(
        (p) => p.key === "section" && p.o.visible,
      ).length;
      for (const b of panel.querySelectorAll("[data-cycle]"))
        b.textContent = "#" + n + (b.dataset.cycle === "0" ? " TDC" : " BDC");
      if (locked !== null) split.value = String(Math.round(locked));
      $("output").textContent =
        (locked !== null ? locked.toFixed(1) : split.value) + "°";
      review.href = "./crank-report.json";
      review.textContent = "Checks";
      travel.href = "./crank-sweep.csv";
      travel.textContent = "Sweep";
      photo.href = "./registration.html";
      panel.dataset.cycle = cycle;
      panel.dataset.travel1 = one.travelMM.toFixed(3);
      const c = REF_CONFIDENCE;
      $(".frame-info strong").textContent = data
        ? data.part + " · " + data.feature
        : !ignition.hidden
          ? "#" + n + " · " + (cycle === moment.compressionTDC
            ? "compression TDC"
            : cycle === moment.overlapTDC ? "overlap TDC" : kin.stroke(n, cycle).toLowerCase())
          : title.split(" · ")[0] + " · " + cycle + "° · #" + n + " " + kin.stroke(n, cycle).toLowerCase();
      $(".frame-info span").textContent = data
        ? data.basis +
          " · Confidence " +
          data.confidence +
          " (" +
          c[data.confidence] +
          ")"
        : !ignition.hidden
          ? cycle + "° · " + active.travelMM.toFixed(1) + " mm from top · Next #" +
            (events.find((e) => e.compressionTDC > cycle) || events[0]).n
          : active.travelMM.toFixed(1) +
          " mm from top · " +
          Math.abs(active.rodAngleDeg).toFixed(1) +
          "° rod angle. " +
          (refs.visible
            ? "Cyan · installed 49.2 mm stagger (inferred). Pink · retired 18 mm layout. Each bank moved 15.6 mm."
            : "91 mm stroke. Rear thrust #7 inferred. Rod 125 mm and liner depth 117–124 mm estimated.");
    }
    if (jointStudy) {
      panel.dataset.jointParts = parts.filter(
        (p) => p.o.visible && p.o.userData.caseSeat,
      ).length;
      const station = isolated && joint.value;
      const caption = isolated
        ? station
          ? station.replace(".", " · ")
          : "14 transverse case bolts"
        : shell.value === "seats"
          ? "RH deck · 14 main bores"
          : "RH deck · bolts fitted";
      $(".frame-info strong").textContent = data?.part || caption;
      $(".frame-info span").textContent = data?.caseSeat
        ? (data.catalogue || "Rubber inlay") + " · " + data.basis
        : station
          ? (station.startsWith("M7.")
              ? "Plain washer"
              : "Sealing washer with rubber inlay") +
            " · Exploded view. Bolt length and thread estimated."
          : "Front to right · M1–M6 use sealing washers. The rear pair sits closer to the crank. Positions estimated.";
      $("[data-ref]").href = manual + "#page=209";
      photo.href =
        "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73";
      engineLink.href = engineBlob;
      engineLink.download = "ez36.glb";
      review.href = "./case-joint.json";
      review.textContent = "Bolt checks";
      panel.dataset.upperParts = parts.filter(
        (p) => p.o.visible && p.o.userData.upperSeat,
      ).length;
      if (seamView) {
        seam.describe(parts, selected, manual, review, engineLink);
      } else if (shell.value === "piston") {
        piston.display(internals, selected, manual, review, engineLink, photo, tint);
      } else if (shell.value === "install") {
        install.display(parts, selected, manual, review, engineLink, photo, tint, ghost);
      } else if (shell.value === "extract") {
        extraction.display(parts, selected, manual, review, engineLink, photo, tint, ghost);
      } else if (rearStudy()) {
        const mode = shell.value;
        const [label, note] = {
          insert: ["M7 · Cast-in iron", "Aluminium hidden. The iron stays in each case half. Bearing flanges at #7 are inferred. Insert outline estimated."],
          journalfit: ["M7 · Shaft fitted", "Orange marks the iron around the rear bearing. The 86 mm seal land faces the drive plate. Thrust position at #7 remains inferred."],
          rearface: ["Rear web · Plate hidden", "The ribs meet the seal housing and bell flange. Rib profiles and all twelve converter seat axes are estimates."],
          rearseal: ["Rear seal · 806786050", "86 × 103 × 10 mm nominal. The seal rides on the crank outlet. Lip profile, fit and depth are estimated."],
        }[mode];
        $(".frame-info strong").textContent = data?.part || label;
        $(".frame-info span").textContent = data?.basis || note;
        panel.dataset.rearParts = parts.filter((p) => p.o.visible).length;
        $("[data-ref]").href = mode === "rearseal" ? manual + "#page=212" : "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=62";
        photo.href = mode === "rearseal"
          ? "https://www.subarupartsdeal.com/parts/subaru-oil-seal~806786050.html"
          : photo.href;
        review.href = "./rear-joint.json";
        review.textContent = "Rear checks";
      } else if (shell.value === "upper" || shell.value === "tower") {
        const raised = shell.value === "tower";
        const site = raised ? "" : upper.value || data?.upperSeat;
        $(".frame-info strong").textContent =
          data?.part ||
          (raised
            ? "Rear ear · throttle clearance"
            : site
              ? site + " · Upper case bolt"
              : "Five upper case bolts");
        $(".frame-info span").textContent = raised
          ? "U5 above the bell flange · Estimated plenum gap 9.9 mm. Heads and runners hidden to expose the joint."
          : site
            ? (site === "U5"
                ? "Raised rear position."
                : "Intake seats obstruct the modeled tool approach with the heads on.") +
              " Estimated M8 × 65. Verify engagement and head size."
            : "U1 at front · U5 above the rear journal. Choose a bolt to inspect its profile. Positions estimated.";
        $("[data-ref]").href = manual + "#page=" + (raised ? 18 : 212);
        photo.href = raised
          ? "https://dmvjdmdepot.com/products/2010-2014-subaru-outback-engine-ez36-3-6l-h6-ez36r-jdm-motor"
          : photo.href.replace("page=73", "page=74");
        review.href = "./upper-joint.json";
      } else if (data?.upperSeat) {
        $(".frame-info span").textContent = data.basis;
        $("[data-ref]").href = manual + "#page=212";
      }
    }
    if (inspecting)
      journals.display(
        internals,
        kin.state(locked ?? split.valueAsNumber % 720),
        selected,
      );
    if (timingView) {
      const mode = plane.value,
        pump = mode === "pump" || mode === "closed",
        d = selected?.userData;
      if (mode === "crank" || mode === "piston" || mounted.includes(mode))
        pose(timerAngle);
      panel.dataset.visibleCount = String(
        parts.filter((p) => p.o.visible).length,
      );
      const s = timerAngle,
        angle = (t) => +(t % 360).toFixed(1);
      panel.dataset.cycle = String(s);
      panel.dataset.timingCount = String(
        parts.filter((p) => p.key === "timingStudy" && p.o.visible).length,
      );
      $("output").textContent = split.value + "°";
      $(".ref-title span").textContent = "Phase 06 · Preview";
      $("[data-ref]").href =
        manual +
        "#page=" +
        (["well", "pan"].includes(mode)
          ? 274
          : ["cover", "open", "installed"].includes(mode)
            ? 161
            : d?.channel === "pump"
              ? 276
              : pump
                ? 273
                : mode === "LH"
                  ? 179
                  : mode === "RH"
                    ? 181
                    : mode === "main"
                      ? 176
                      : 116);
      photo.textContent = "Photos";
      photo.href =
        "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=" +
        (["well", "pan"].includes(mode)
          ? 68
          : ["cover", "installed"].includes(mode)
            ? 49
            : pump
              ? 57
              : mode === "main"
                ? 56
                : mode === "LH"
                  ? 59
                  : mode === "RH"
                    ? 60
                    : 52);
      engineLink.href = "./assets/ez36-timing.glb";
      engineLink.download = "ez36-timing.glb";
      review.href = "./timing-report.json";
      review.textContent = "Checks";
      travel.href = "./timing-sweep.csv";
      travel.textContent = "Sweep";
      finishes.href = "./timing.html";
      finishes.textContent = "Evidence";
      finishes.removeAttribute("download");
      $(".frame-info strong").textContent = d
        ? d.phase06 && d.body
          ? d.part + " · " + d.feature
          : d.channel + " · " + d.part
        : pump
          ? "Trochoid pump · 7 / 8 lobes"
          : "Crank " + split.value + "° · cams " + angle(s / 2) + "°";
      $(".frame-info span").textContent = d
        ? d.phase06 && d.body
          ? d.basis
          : d.finish +
            " · " +
            d.drawing +
            (d.teeth
              ? " · " + d.teeth + (d.channel === "pump" ? " lobes" : " teeth")
              : "") +
            (d.marker ? " · " + d.marker + " index" : "") +
            " · Study geometry"
        : pump
          ? "Inner " +
            angle(s / 2) +
            "° · outer " +
            angle((s * 7) / 16) +
            "° · Ø76 × 30.2 mm outer rotor. Profile estimated."
          : {
              RH: "RH · 150 links modeled. Long guide above, tensioner below.",
              LH: "LH · 154 links modeled. Reverse water-pump wrap.",
              main: "60 links modeled. Compound idler drives the oil pump.",
              stack:
                "Front to rear · RH, LH, main and pump. Inspection spacing only.",
              crank: "Crank, pistons and valves · base cam timing.",
              all: "Three estimated chain paths. Choose Engine to inspect the fit.",
              installed:
                "Assembled engine · choose cover off to see the drive.",
              open: "Front accessories and cover hidden for inspection.",
              well: "Lower pan removed · pump and pickup in the upper pan.",
              cover: "Inner face · AVCS dome pockets and crank seal.",
              pan: "Stamped lower pan · estimated depth and return lip.",
            }[mode];
      if (headsHot) {
        const view=hot.caption(d);
        $("[data-ref]").href=manual+"#page="+(view==="sender"?27:view==="heater"?248:265);
        photo.href="https://jdmenginedirect.com/cdn/shop/files/IMG_9460_1024x1024.jpg?v=1709308250";
        engineLink.href=engineBlob;
        engineLink.download="ez36.glb";
        review.href="./head-outlets.json";
        if(view==="throttle"){
          $("[data-ref]").href=manual+"#page=18";
          photo.href="https://brillbuy.co.uk/product/subaru-legacy-tribeca-outback-mk4-10-14-36-petrol-throttle--TFBHQkEwMDAwMDAzODIzNDM1NjU";
          photo.textContent="Photo";
          review.href="./throttle-fit.json";
          engineLink.href="./assets/throttle06.glb";
          engineLink.download="throttle06.glb";
        }
        if(view==="sender"){
          $("[data-ref]").href="https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=139";
          photo.href="https://www.ebay.com/itm/225743310822";
          photo.textContent="Plug photo";
          review.href="./ect-fit.json";
        }
        travel.href="?layer=heater#engine-timing";
        travel.removeAttribute("download");
        travel.textContent="Return";
        finishes.href="?layer=outlet#engine-timing";
        finishes.removeAttribute("download");
        finishes.textContent="Pump";
      }
      if (releaseView) {
        release.caption(d);
        $("[data-ref]").href=manual+release.manual();
        photo.href=release.egr()?"https://baza.drom.ru/moskva/sell_spare_parts/klapan-egr-subaru-legacy-2010-14710aa710-brf-ez36d-g18385885954.html":release.photo()?"https://www.autoparts24.at/item/D_0122_2936184/?pos=24":"https://brillbuy.co.uk/product/subaru-legacy-tribeca-outback-mk4-10-14-36-petrol-throttle--TFBHQkEwMDAwMDAzODIzNDM1NjU";
        photo.textContent="Photo";
        if(release.download())engineLink.href=release.download();
        else engineLink.removeAttribute("href");
        engineLink.download=release.egr()?"egr06.glb":"release06.glb";
        review.href=release.egr()?"./egr-fit.json":"./release-fit.json";
        travel.href="?layer=preheat&preheat=clips#engine-timing";
        travel.removeAttribute("download");
        travel.textContent="Clips";
        finishes.href="https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page="+release.wiringPage();
        finishes.removeAttribute("download");
        finishes.textContent="Wiring";
      }
      if (loopView) {
        preheat.caption(d);
        $("[data-ref]").href=manual+preheat.manual();
        photo.href="https://e-subaru.pl/en/36l-ez36d/14503-21204ab130-throttle-body-coolant-return-hose-subaru-legacy-outback-tribeca-36l-h6-ez36d-2120486755787.html";
        photo.textContent="Photo";
        engineLink.href="./assets/loop06.glb";
        engineLink.download="loop06.glb";
        review.href="./preheat-fit.json";
        travel.href="?layer=purge#engine-timing";
        travel.removeAttribute("download");
        travel.textContent="Purge";
        finishes.href="?layer=headsHot&headView=throttle&air=ports#engine-timing";
        finishes.removeAttribute("download");
        finishes.textContent="Ports";
      }
      if (purgeView) {
        purge.caption(d);
        $("[data-ref]").href=manual+"#page=90";
        photo.href="https://store.shopping.yahoo.co.jp/zipapngauto-dc-shop/2657sb020-b1.html";
        photo.textContent="Photo";
        engineLink.href="./assets/purge06.glb";
        engineLink.download="purge06.glb";
        review.href="./purge-fit.json";
        travel.href="?layer=headsHot&headView=throttle#engine-timing";
        travel.removeAttribute("download");
        travel.textContent="Throttle";
        finishes.href="https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=141";
        finishes.removeAttribute("download");
        finishes.textContent="Wiring";
      }
      if (returnView) {
        heater.caption(d);
        $("[data-ref]").href=manual+"#page=247";
        photo.href="https://www.subarupartsdeal.com/parts/subaru-pipe-assembly-water-return~14165aa090.html";
        engineLink.href=engineBlob;
        engineLink.download="ez36.glb";
        review.href="./heater-return.json";
        travel.href="?layer=outlet#engine-timing";
        travel.removeAttribute("download");
        travel.textContent="Pump";
        finishes.href="?oil=thermostat&display=slice&slice=50&lift=9#engine-oil";
        finishes.removeAttribute("download");
        finishes.textContent="Valve";
      }
      if (["impeller","pumpStack","pocket","outlet"].includes(mode)) {
        const recess = mode === "pocket";
        if (!d) {
          $(".frame-info strong").textContent = recess ? "Pump recess · upper pan"
            : "Water pump · " + angle(-s) + "°";
          $(".frame-info span").textContent = recess
            ? "Depth shaded · Inlet and discharge open"
            : mode === "pumpStack" ? "Inspection spacing · Six bolts · Estimated fit"
              : "Reverse drive · Eight vanes · Estimated dimensions";
        }
        $("[data-ref]").href = manual + "#page=" + (recess ? 247 : 258);
        photo.href = "https://static.nhtsa.gov/odi/tsbs/2022/MC-10209924-0001.pdf#page=3";
        engineLink.href = engineBlob;
        engineLink.download = "ez36.glb";
        review.href = "./water-pump.json";
        travel.href = "./thermostat-fit.json";
        travel.textContent = "Inlet";
        finishes.href = "?oil=thermostat&display=slice&slice=50&lift=9#engine-oil";
        finishes.removeAttribute("download");
        finishes.textContent = "Valve";
        if(recess){
          finishes.href="?layer=outlet#engine-timing";
          finishes.textContent="Outlet";
        }
        if(discharge){
          if(!d) $(".frame-info strong").textContent="Water pump · Split to both banks";
          $(".frame-info span").textContent="Blue shows the clearance probe. Orange traces the route. Estimated passage, illustrative speed.";
          photo.href="https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74";
          $("[data-ref]").href="https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=80";
          finishes.href="?layer=pocket#engine-timing";
          finishes.textContent="Recess";
        }
      }
      if (detail) {
        const mm = (kind) =>
          valves.lifts[
            valveConfig.valves.findIndex((v) => v.n === n && v.kind === kind)
          ].toFixed(2);
        const intake = (panel.dataset.intakeMm = mm("intake")),
          exhaust = (panel.dataset.exhaustMm = mm("exhaust"));
        $(".frame-info strong").textContent = d
          ? d.part
          : bank + " · #" + n + " · " + split.value + "° crank";
        $(".frame-info span").textContent = d
          ? d.body
            ? d.feature + " · Estimated"
            : d.finish + " · " + d.drawing + " · Estimated"
          : layer === "avcs"
            ? "Cam shift · intake +" +
              advance.value / 2 +
              "° · exhaust −" +
              retard.value / 2 +
              "°"
            : "Lift · intake " + intake + " mm · exhaust " + exhaust + " mm";
        $("[data-ref]").href =
          manual +
          "#page=" +
          (layer === "avcs" ? 110 : layer === "head" ? 118 : 120);
        photo.href =
          photo.href.split("#")[0] +
          "#page=" +
          (layer === "avcs"
            ? 64
            : ["single", "springs", "piston"].includes(layer)
              ? 69
              : 63);
        engineLink.href = "./assets/ez36-valves.glb";
        engineLink.download = "ez36-valves.glb";
        review.href = "./valve-report.json";
        travel.href = "./valve-sweep.csv";
        finishes.href = "./valves.html";
      }
    } else finishes.setAttribute("download", "");
    if (flow) {
      panel.dataset.passageCount = String(
        parts.filter((p) => p.o.visible).length,
      );
      $(".ref-title span").textContent = "Phase 06 · Preview";
      $(".frame-info strong").textContent =
        data?.part ||
        {
          all: "Oil and coolant",
          coolant: "Parallel cooling",
          pressure: "Pressure oil",
          return: "Gravity return",
        }[circuit.value];
      $(".frame-info span").textContent = data
        ? data.drawing + " · Estimated geometry"
        : {
            all: "Blue coolant · amber pressure oil · red drains",
            coolant: "Parallel jacket and head feeds · estimated paths",
            pressure: "7 main saddles · 16 cam feeds · 4 control feeds",
            return: "Two lower cam recesses drain to the pan rail",
          }[circuit.value];
      const water = (data?.channel || circuit.value) === "coolant";
      $("[data-ref]").href = manual + "#page=" + (water ? 247 : 274);
      photo.textContent = "Reference";
      photo.href =
        "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=" +
        (water || circuit.value === "all"
          ? 80
          : circuit.value === "return"
            ? 71
            : 62);
      engineLink.href = "./assets/ez36-passages.glb";
      engineLink.download = "ez36-passages.glb";
      travel.href = "./passage-ports.csv";
      travel.textContent = "Ports";
      review.href = "./passage-report.json";
      review.textContent = "Checks";
      finishes.href = "./passages.html";
      finishes.textContent = "Evidence";
      finishes.removeAttribute("download");
    }
    if (lube) {
      const section = oilStage.value,
        [, , page, figure, caption] = oilViews[section];
      panel.dataset.oilCount = String(
        parts.filter((p) => p.o.visible !== false).length,
      );
      $(".ref-title span").textContent = "Phase 06 · Preview";
      $(".frame-info strong").textContent =
        data?.feature || data?.part || oilStage.selectedOptions[0].textContent;
      const seal = oilAudit.sealSchedule[data?.occurrence],
        branch = oilAudit[data?.part];
      $(".frame-info span").textContent = seal
        ? seal[0] +
          " · ID " +
          seal[1] +
          " / OD " +
          seal[2] +
          " × " +
          seal[3] +
          " mm · Nominal"
        : branch?.web
          ? "Main " +
            branch.main +
            " · " +
            branch.modelAxisDeg.toFixed(2) +
            "° to shaft · Estimated"
          : section === "switch" && !data
            ? caption
            : section === "pan" && !data && rail.value === "sense"
              ? "Amber crossover → green switch feed · Estimated"
              : section === "pan" && !data && rail.value === "drains"
                ? "Head to sump · 0.33° minimum fall · Estimated"
                : section === "drill" && !data && oilView.value !== "slice"
                  ? "Amber main · Blue pin feed · Estimated 66.36°"
                  : section === "bypass" && !data
                    ? caption
                    : (data?.drawing || caption) + " · Estimated";
      if (!data && section === "saddle" && oilView.value === "slice") {
        if (split.value === "50") $(".frame-info span").textContent =
          "Upper arrow feeds the cooler. Lower arrow returns filtered oil. Cyan marks coolant. Estimated section.";
        if (split.value === "45") $(".frame-info span").textContent =
          "White dots mark three checks where the blue pad meets the gray casting. All three close in the model.";
      }
      $("[data-ref]").href = manual + "#page=" + page;
      photo.textContent = "Photos";
      photo.href =
        section === "switch"
          ? "https://www.subarupartsdeal.com/parts/subaru-switch-assembly-oil-pressure~25240ka040.html"
          : ["bypass", "cartridge"].includes(section)
            ? "https://bobistheoilguy.com/forums/threads/cut-open-subaru-15208aa031.249717/"
            : "https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=" +
              figure;
      const filename =
        oilView.value === "paths" ? "ez36-galleries.glb" : "ez36-oil.glb";
      engineLink.href = "./assets/" + filename;
      engineLink.download = filename;
      engineLink.textContent =
        oilView.value === "paths" ? "Paths GLB" : "Parts GLB";
      const water = ["hoses","thermostat"].includes(section);
      if (water) {
        if (thermal) photo.href = "https://www.subarupartsdeal.com/parts/subaru-thermo-assembly~21200aa170.html";
        if (!data) $(".frame-info span").textContent = section === "hoses"
          ? "Estimated routing. The ATF lines clear all 50 modeled roll positions."
          : oilView.value === "slice" && split.value === "50"
            ? (travelMM === 0 ? "Valve seated · Opens at 80–84 °C" : travelMM === 9
                ? "Minimum full lift at 95 °C" : "Valve open · Spring compressed") + " · Estimated fit"
            : caption;
        engineLink.href = engineBlob;
        engineLink.download = "ez36.glb";
        engineLink.textContent = "Engine GLB";
      }
      const access = ["cartridge", "switch"].includes(section);
      travel.href = access
        ? "?access=" + (section === "switch" ? "switch" : "filter") + "#anatomy"
        : thermal ? "./thermostat-fit.json" : water ? "./water-fit.json" : section === "saddle" ? "./cooler-fit.json" : "./oil-report.json";
      travel.textContent = access ? "Access ↗" : "Checks";
      review.href = thermal ? "./water-fit.json" : water ? "?system=5-speed%20automatic&section=ATF&atf=gap#anatomy" : "./passage-ports.csv";
      if (water) review.removeAttribute("download");
      review.textContent = thermal ? "Hoses" : water ? "ATF gap" : "Ports";
      finishes.href = "./lubrication.html";
      finishes.textContent = "Evidence";
      finishes.removeAttribute("download");
    } else engineLink.textContent = "GLB";
    if (sel.value === "drive") drive.finish(selected, manual);
    if (reframe) fit();
    else draw();
  }
  function reset() {
    selected = null;
    stopTurn();
    angle =
      {
        apron: "below",
        mounts: "top",
        mount: "iso",
        dimensions: "front",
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
        lube: "sprocket",
        passages: "flow",
        chains: "sprocket",
        oil: "below",
        exhaust: "below",
        intake: "rear",
        fit: "top",
        crank: "crank",
      }[sel.value] || "iso";
    const measuring = ["rail", "pipe", "clamp"].includes(sel.value),
      crankView = sel.value === "crank",
      timingView = sel.value === "chains";
    if (measuring) angle = sel.value === "rail" ? "top" : "rear";
    split.min = measuring ? -3 : 0;
    split.max = measuring ? 3 : crankView || timingView ? 720 : 100;
    $("label[for=eng-split]").textContent = measuring
      ? "Roll"
      : crankView || timingView
        ? "Crank"
        : ["passages", "lube"].includes(sel.value)
          ? "Slice"
          : "Separate";
    const params = new URLSearchParams(location.search);
    if (sel.value === "drive") {
      drive.choose(params.get("unit"));
      angle = drive.direction();
    }
    if (sel.value === "all" && ["LH", "RH"].includes(params.get("return")))
      angle = "return" + params.get("return");
    if (crankView) {
      cylinder.value = /^[1-6]$/.test(params.get("cylinder"))
        ? params.get("cylinder")
        : "1";
      trace.classList.toggle("on", params.has("cylinder"));
      shell.value = Array.from(shell.options).some(
        (o) => o.value === params.get("case"),
      )
        ? params.get("case")
        : tracedBank();
      seam.reset(params);
      piston.reset(params);
      install.reset(params);
      extraction.reset(params);
      upper.value = params.get("seat") || "";
      if (upper.selectedIndex < 0) upper.value = "";
      joint.value = params.get("seat") || "";
      if (joint.selectedIndex < 0) joint.value = "";
      journals.reset(params);
      if (journals.active()) angle = journals.angle();
      else if (jointView()) angle = jointAngle();
      else if (shell.value === "none") angle = "firing";
      else if (shell.value === "compare") angle = "top";
      else if (shell.value === "other") angle = "iso";
    }
    const start = +params.get("cycle");
    split.value =
      (crankView || timingView) && start >= 0 && start <= 720 ? start : 0;
    timerAngle = split.valueAsNumber;
    if (sel.value === "lube") {
      oilStage.value = params.get("oil") || "cartridge";
      contact.value = params.get("contact") === "open" ? "open" : "grounded";
      rail.value = ["sense", "drains"].includes(params.get("rail"))
        ? params.get("rail")
        : "all";
      feed.value = params.get("pin") || "";
      if (feed.selectedIndex < 0) feed.selectedIndex = 0;
      feedAngle.value = String(Number(params.get("turn")) || 0);
      stroke.max = oilStage.value === "bypass" ? "3" : "7";
      const liftParam = String(Math.max(0, Number(params.get("lift")) || 0));
      liftControl.value = oilStage.value === "thermostat" ? liftParam : "0";
      stroke.value = oilStage.value === "thermostat" ? "0" : liftParam;
      if (oilStage.selectedIndex < 0) oilStage.selectedIndex = 0;
      setOilView(params.get("display"), params.get("slice"));
    }
    if (sel.value === "passages") {
      for (const [element, key] of [
        [circuit, "circuit"],
        [walls, "walls"],
      ]) {
        element.value = params.get(key) || "";
        if (element.selectedIndex < 0) element.selectedIndex = 0;
      }
      split.value = Math.max(
        0,
        Math.min(100, Number(params.get("slice")) || 0),
      );
    }
    if (timingView) {
      for (const [control, key] of [
        [station, "cylinder"],
        [advance, "advance"],
        [retard, "retard"],
      ]) {
        control.value = params.get(key) ?? "";
        if (control.selectedIndex < 0) control.selectedIndex = 0;
      }
      plane.value = Array.from(plane.options).some(
        (o) => o.value === params.get("layer"),
      )
        ? params.get("layer")
        : "all";
      heater.set(params.get("returnView"));
      purge.set(params.get("purge"));
      release.set(params);
      preheat.set(params.get("preheat"),params.get("clip"),params.get("boot"),params.get("reach"));
      hot.set(params.get("headView"),params.get("e8"),params.get("air"),params.get("plate"));
      angle = timingAngle(plane.value);
    }
    update();
    if (crankView && journals.active() && params.get("resume") === "1")
      resume.open();
    else if (crankView && journals.active() && params.get("sheet") === "1")
      journals.openRecord();
    else if (crankView && journals.active() && params.get("rods") === "1")
      journals.openRods(params.get("journal"));
    if (crankView && shell.value === "shells" && params.get("tray") === "1")
      seam.openTray(params.has("main") && params.has("bank")
        ? panel.querySelector('[aria-label="Main shell"]').value
        : undefined);
  }
  function setOilView(mode, value) {
    const k = oilStage.value;
    oilView.options[2].disabled = ["bypass", "cartridge", "seals", "thermostat", "hoses"].includes(k);
    oilView.value =
      mode ||
      (["switch", "relief", "bypass", "cartridge", "seals", "saddle", "hoses", "thermostat"].includes(k)
        ? "slice"
        : "ghost");
    if (oilView.selectedIndex < 0 || oilView.selectedOptions[0].disabled)
      oilView.value = "slice";
    split.value =
      value ?? (oilView.value === "slice" && !["seals", "hoses"].includes(k) ? 50 : 0);
    angle =
      {
        saddle: "front",
        hoses: "coolingLines",
        thermostat: "front",
        relief: "front",
        switch: "front",
        drill: "crank",
        pan: "flow",
        system: "flow",
        seals: "flow",
      }[k] || "sprocket";
  }
  oilStage.onchange = () => {
    selected = null;
    contact.value = "grounded";
    rail.value = "all";
    stroke.max = oilStage.value === "bypass" ? "3" : "7";
    stroke.value = "0";
    liftControl.value = "0";
    setOilView();
    update();
  };
  oilView.onchange = () => {
    selected = null;
    setOilView(oilView.value);
    update();
  };
  $("[data-intact]").onclick = () => {
    selected = null;
    split.value = 0;
    oilView.value = "slice";
    update();
  };
  circuit.onchange = walls.onchange = () => {
    selected = null;
    if (walls.value === "solid" && split.value === "0") split.value = 48;
    update();
  };
  $("[data-whole]").onclick = () => {
    selected = null;
    split.value = 0;
    walls.value = "bare";
    angle = "flow";
    update();
  };
  sel.onchange = reset;
  function tracedBank() {
    return kin.cylinders.find((c) => c.n === +cylinder.value).bank === "LH"
      ? "other"
      : "open";
  }
  cylinder.onchange = () => {
    selected = null;
    trace.classList.add("on");
    if (
      ["open", "other"].includes(shell.value) &&
      shell.value !== tracedBank()
    ) {
      shell.value = tracedBank();
      angle = shell.value === "other" ? "iso" : "crank";
      update();
    } else update(false);
  };
  trace.onclick = () => {
    selected = null;
    trace.classList.toggle("on");
    update(false);
  };
  upper.onchange = joint.onchange = () => {
    selected = null;
    angle = jointAngle();
    update();
  };
  shell.onchange = () => {
    stopTurn();
    selected = null;
    if (jointView()) {
      angle = jointAngle();
      update();
      return;
    }
    angle = journals.active()
      ? journals.angle()
      : shell.value === "none"
        ? "firing"
      : shell.value === "other"
        ? "iso"
        : shell.value === "compare"
          ? "top"
          : "crank";
    update();
  };
  for (const b of panel.querySelectorAll("[data-cycle]"))
    b.onclick = () => {
      stopTurn();
      selected = null;
      split.value =
        (kin.firing[+cylinder.value] + Number(b.dataset.cycle)) % 720;
      update(false);
    };
  advance.onchange = retard.onchange = () => {
    selected = null;
    update(false);
  };
  station.onchange = plane.onchange = () => {
    if (["pocket","heater","headsHot","purge","preheat","release"].includes(plane.value)) stopTurn();
    if (plane.value==="heater") heater.set("route");
    if (plane.value==="headsHot") hot.set("both");
    if (plane.value==="purge") purge.set("fit");
    if (plane.value==="preheat") preheat.set("fit");
    if (plane.value==="release") release.set();
    selected = null;
    angle = timingAngle(plane.value);
    update();
  };
  $("[data-home]").onclick = () => {
    stopTurn();
    split.value = 0;
    timerAngle = 0;
    selected = null;
    update(false);
  };
  $("[data-spin]").onclick = $("[data-turn]").onclick = () => {
    if (turning) return stopTurn();
    const timing = sel.value === "chains";
    $(timing ? "[data-spin]" : "[data-turn]").classList.add("on");
    let last = performance.now(),
      position = timing ? timerAngle : split.valueAsNumber;
    const step = (now) => {
      position += Math.min(100, now - last) * (timing ? 0.065 : 0.09);
      if (timing) timerAngle = Math.floor(position);
      last = now;
      split.value = Math.floor(position % 720);
      update(false);
      turning = requestAnimationFrame(step);
    };
    turning = requestAnimationFrame(step);
  };
  split.oninput = () => {
    if (["passages", "lube"].includes(sel.value)) {
      selected = null;
      return update(false);
    }
    // Scrubbing the crank keeps the selected part and the camera.
    if (sel.value === "crank" || sel.value === "chains") {
      stopTurn();
      timerAngle = split.valueAsNumber;
      return update(false);
    }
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
      // Ghosted castings stay visible but never catch the pick.
      if (sel.value==="chains" && ["outlet","heater","headsHot","purge","preheat","release"].includes(plane.value)) {
        selected=ray.intersectObjects(parts.filter(p=>p.o.visible&&!p.o.material.transparent).map(p=>p.o),false)[0]?.object;
        update(false);
        return;
      }
      if (["passages", "lube"].includes(sel.value)) {
        selected = ray
          .intersectObjects(
            parts
              .filter(
                (p) =>
                  p.o.visible &&
                  (sel.value === "lube"
                    ? !p.oilGhost
                    : p.key === "passage" || walls.value !== "ghost"),
              )
              .map((p) => p.o),
            false,
          )
          .find((h) => cutPlane.distanceToPoint(h.point) >= 0 &&
            (!h.object.material.clippingPlanes?.includes(sideSection) ||
              sideSection.distanceToPoint(h.point) >= 0))?.object;
        update(false);
        return;
      }
      const ghosted =
        sel.value === "crank" &&
        (shell.value === "install" || shell.value === "extract" ||
          shell.value === "ghost" ||
          (journals.active() && journals.toolPose() !== null));
      selected = ray.intersectObjects(
        parts
          .filter((p) => p.o.visible && !(ghosted && p.key !== "internal"))
          .map((p) => p.o),
        false,
      )[0]?.object;
      if (sel.value === "crank" && journals.active()) journals.select(selected);
      update(false);
    },
    close() {
      drive.pause();
      install.pause();
      extraction.pause();
      stopTurn();
      root.visible = false;
    },
  };
}
