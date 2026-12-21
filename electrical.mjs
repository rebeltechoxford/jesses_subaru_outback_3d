// WI-15 through WI-23. Slot numbers are distinct from MB/FB circuit references.
import ratings from "./electrical-ratings.json" with { type: "json" };
export const circuits = {},
  devices = {},
  points = {};
const key = (s) => "p11.electrical." + s;
function device(code, id, label, section, page) {
  devices[key(id)] = code;
  circuits[code] = { id: key(id), label, section, page, paths: [] };
}
for (const [letter, amps] of Object.entries(ratings))
  amps.forEach((amps, i) => {
    const n = i + 1,
      cabin = letter === "F";
    const id = cabin
      ? "cabin.fuse." + n
      : letter === "M"
        ? "main.box.fuse." + n
        : n === 1
          ? "main.fusible.link"
          : "slow.blow.link." + n;
    const code = letter + n;
    device(
      code,
      id,
      (letter === "S"
        ? n === 1
          ? "Main link"
          : "SBF " + n
        : (cabin ? "Cabin" : "Engine") + " fuse " + n) +
        (amps ? " · " + amps + " A" : ""),
      cabin ? "Cabin fuses" : "Engine fuses",
      cabin ? 16 : 15,
    );
    circuits[code].amps = amps;
  });
const groups = [
  "Engine fuses",
  "Fan & DRL",
  "Cabin relays",
  "ECU relays",
  "Start & reverse",
  "Comfort relays",
];
const relays = [
  ["horn", "horn", "Horn", 0, 19],
  ["lo", "low.beam", "Low beam", 0, 154],
  ["hi", "high.beam", "High beam", 0, 154],
  ["tail", "tail.illumination", "Tail & illumination", 0, 18],
  ["window", "power.window", "Power windows", 0, 18],
  ["defog", "rear.defogger", "Rear defogger", 0, 192],
  ["wipe", "wiper", "Wipers", 0, 17],
  ["fog", "front.fog", "Front fog lights", 0, 18],
  ["fan", "lh.main.fan", "Main fan · B497", 1, 190],
  ["drl", "lh.daytime.running.light", "Daytime lights · B497", 1, 156],
  ["ig2", "cabin.ignition.two", "Ignition 2", 2, 21],
  ["acc", "cabin.accessory", "Accessory", 2, 21],
  ["main", "cabin.main", "Main · B220", 3, 137],
  ["ig", "cabin.ignition", "Ignition · B220", 3, 137],
  ["af", "cabin.air.fuel.sensor", "A/F & O₂ · B220", 3, 137],
  ["etc", "cabin.throttle", "Throttle · B220", 3, 137],
  ["pump", "cabin.fuel.pump", "Fuel pump · B220", 3, 134],
  ["start", "starter", "Starter · B493", 4, 136],
  ["inhibit", "inhibitor", "Inhibitor · B498", 4, 136],
  ["reverse", "back.up.light", "Reverse · B499", 4, 66],
  ["blower", "blower.motor", "Blower · i184", 5, 46],
  ["seat", "seat.heater", "Seat heat · i160", 5, 208],
  ["mirror", "mirror.heater", "Mirror heat · i161", 5, 198],
  ["ice", "wiper.deicer", "Deicer · i161", 5, 226],
];
for (const [code, id, label, g, page] of relays)
  device(
    code,
    id + ".relay",
    label.replace(" · ", " relay · ") + (label.includes(" · ") ? "" : " relay"),
    groups[g],
    page,
  );
device("motor", "motor.b.stud", "Starter B stud", "Starter", 215);
device("ECU", "rh.ecm", "Engine ECU · ECM", "ECU", 242);
const poles = [34, 35, 35, 31];
poles.forEach((n, i) => {
  const b = "B" + (134 + i);
  device(
    b,
    b.toLowerCase() + "." + n + ".way.plug",
    b + " · " + n + " cavities · ECM " + "ABCD"[i],
    "ECU",
    241,
  );
  for (const s of ["lock", "contact.array"])
    devices[key(b.toLowerCase() + "." + s)] = b;
});
for (let i = 0; i < 6; i++) devices[key("rh.ecm.fin." + i)] = "ECU";
export function identify(id) {
  const code = devices[id];
  if (code) return circuits[code];
}
export function sectionFor(id) {
  if (identify(id)) return identify(id).section;
  if (id.includes("auxiliary.relay")) return "Fan & DRL";
  if (id.includes("b220")) return "ECU relays";
  if (id.includes("start.relay.carrier")) return "Start & reverse";
  if (id.includes("instrument.relay.carrier")) return "Comfort relays";
  if (id.includes("supply.stud")) return "Engine fuses";
}
// Named stops use the real mesh bounds. Arrays are indicative endpoints in vehicle mm.
// A leading minus reverses the recorded centerline. A colon selects a section of a loom.
Object.assign(points, {
  strap: "engine.earth.strap",
  signal: "b471.signal",
  link: "battery.link",
  earth: "battery.earth",
  trunk: "main.box.trunk",
  dash: "main.bulkhead.harness",
  dist: "cabin.distribution",
  ecu: "ecm.bulkhead.branch",
  rear: "rh.rear.harness",
  rearL: "lh.rear.harness",
  pumpLine: "pump.branch",
  alt: "charge.lead",
  eng: "engine.bulkhead.branch",
  left: "engine.loom.lh",
  right: "engine.loom.crossover",
  starter: "b14.start.lead",
  feed: "starter.feed",
  dlc: "dlc.branch",
  fans: "fan.power",
  cross: "fan.harness",
  egr: "e18.valve.lead",
  purge: "e4.valve.lead",
  maf: "maf.and.temperature.branch",
  lampL: "lh.combination.lamp.branch",
  lampR: "rh.combination.lamp.branch",
  dipL: "lh.dip.pigtail",
  dipR: "rh.dip.pigtail",
  beamL: "lh.main.pigtail",
  beamR: "rh.main.pigtail",
  a: "ecm.branch.3",
  b: "ecm.branch.2",
  c: "ecm.branch.1",
  d: "ecm.branch.0",
  tc: "tcm.branch.1",
  ign: [426, 647, 866],
  body: [539, 465, 714],
  gear: [405, 465, 700],
  glass: [0, 3480, 1260],
  hornR: [-360, -766, 686],
  hornL: [330, -766, 686],
  fogL: [648, -790, 476],
  fogR: [-648, -790, 476],
  fW: [-210, 55, 953],
  fWash: [530, -660, 622],
  rW: [0, 3640, 992],
  console: [0, 955, 761],
  audio: [0, 540, 928],
  cluster: [403, 525, 960],
  roof: [0, 1260, 1440],
  seatL: [405, 1120, 523],
  seatR: [-405, 1120, 523],
  door: [819, 899, 830],
  pass: [-819, 899, 830],
  windowL: [820, 2080, 805],
  windowR: [-820, 2080, 805],
  mirL: [887, 735, 993],
  mirR: [-887, 735, 993],
  hvac: [-430, 502, 658],
  stop: [428, 494, 580],
  epb: [0, 2470, 440],
  abs: [-501, -247, 865],
  bag: [0, 1010, 480],
  trailer: [0, 3660, 430],
  rearSocket: [0, 1510, 676],
  iceGrid: [0, 300, 1030],
  ctrl: [-603, 2040, 620],
  revL: [386, 3610, 1060],
  revR: [-386, 3610, 1060],
  o2: [-200, -70, 338],
  coil: [320, -230, 617],
  throttle: [0, -38, 835],
  injector: [272, -151, 724],
  drain: [408, 2615, 462],
  tps: [-20, -62, 820],
  srs: [-410, 1085, 581],
  steer: [405, 731, 838],
});
export const paths = [];
const BOX = "trunk dash:5:8 dist",
  RH = "trunk -dash:0:5 ecu",
  LH = "trunk dash:5:8";
function add(name, page, sequence, note = "", type = "Feed") {
  const steps = sequence.split(/ +/);
  const path = { name, page, steps, note, type };
  paths.push(path);
  for (const id of new Set(steps)) {
    if (circuits[id]) circuits[id].paths.push(path);
    else if (!Object.hasOwn(points, id.replace(/^-/, "").split(":")[0]))
      throw Error("Missing stop " + id);
  }
  if (steps.some((s) => /^B13[4-7]$/.test(s))) circuits.ECU.paths.push(path);
}
const coil = (name, page, path, note) => add(name, page, path, note, "Control");
// Battery side of the main link supplies WI-18 C and WI-19 K. The opposite
// side carries generator B515 and the downstream D, F, G and H branches.
add(
  "Generator B515",
  72,
  "S1 -alt",
  "B515 · W · charging connection",
  "Charge",
);
add("Voltage sense", 72, "S1 M2 trunk -dash:0:5 -signal", "B471 pin 2 · WR");
add("VDC module · MB-1", 17, "S1 S6 abs", "B310 · WR");
add("VDC module · MB-2", 17, "S1 M9 abs", "B310 · RY");
add(
  "Navigation & audio · MB-3",
  17,
  "S1 M6 " + LH + " audio",
  "RB · amplifier varies by equipment",
);
for (const f of ["M4", "M5"])
  add(
    "Cabin blower · MB-4",
    46,
    "S1 " + f + " " + RH + " blower hvac",
    "i184 1–5 → i185 → i183 power transistor",
  );
add(
  "Rear defogger · MB-8",
  192,
  "S1 defog M22 " + LH + " -rearL glass",
  "RL · rear window grid",
);
add(
  "Mirror heater control",
  198,
  "S1 defog M22 " + BOX + " mirror",
  "i161 7–9 · B",
  "Control",
);
for (const [f, t, name] of [
  ["M29", "fW", "Front wiper · MB-10"],
  ["M28", "fWash", "Front washer · MB-11"],
  ["M27", "fWash", "Rear washer · MB-12"],
])
  add(name, 17, "S1 wipe " + f + " " + t);
for (const [f, t, n] of [
  ["M31", "fogR", "RH fog · B488"],
  ["M30", "fogL", "LH fog · B474"],
])
  add(n, 18, "S1 fog " + f + " " + t);
for (const [f, t, n] of [
  ["M32", "hornR", "RH horn · B481"],
  ["M33", "hornL", "LH horn · B489"],
])
  add(n, 19, "horn " + f + " " + t, "Two horn feeds · MB-32 and MB-33");
for (const [r, f, l, t, n] of [
  ["hi", "M26", "R", "beam", "RH high · B487"],
  ["hi", "M25", "L", "beam", "LH high · B477"],
  ["lo", "M24", "R", "dip", "RH low · B487"],
  ["lo", "M23", "L", "dip", "LH low · B477"],
])
  add(
    n,
    154,
    r + " " + f + " -lamp" + l + " -" + t + l + (r === "hi" ? " drl" : ""),
    r === "hi"
      ? "Daytime return via B497 and B5 or bypass"
      : "Low beam return via body junction",
  );
for (const [r, pin] of [
  ["lo", "MB-31"],
  ["hi", "MB-28"],
  ["fog", "MB-15"],
  ["tail", "MB-24"],
  ["horn", "MB-34"],
  ["defog", "MB-9"],
])
  coil(
    pin + " · body control",
    r === "horn" ? 19 : r === "defog" ? 17 : 18,
    (["fog", "defog"].includes(r) ? "S1 " : "") + r + " " + LH + " body",
    "Body integrated unit · switching path",
  );
coil("DRL switching", 156, "tail " + LH + " body drl", "B497 9–7 · BIU D19");
add(
  "Tail & clearance · MB-22",
  18,
  "tail M35 " + LH + " -rearL",
  "Includes clearance light and cabin panel branches",
);
add(
  "Navigation illumination · MB-23",
  18,
  "tail M34 " + LH + " audio",
  "Switches, console and navigation illumination",
);
for (const [f, n, dest] of [
  ["M10", "Interior lamps & navigation · MB-16", "audio"],
  ["M19", "Body controller · MB-17", "body"],
  ["M11", "Sunroof · MB-18", "roof"],
  ["S9", "Parking brake · MB-19", "epb"],
  ["S11", "Power seat · MB-20", "seatL"],
  ["M18", "Key warning & hazards · MB-36", "body"],
  ["M17", "Transmission · MB-43", "gear"],
])
  add(n, ["M18", "M17"].includes(f) ? 19 : 18, f + " " + LH + " " + dest);
add(
  "Fan module & motors",
  190,
  "S2 fan -fans cross",
  "B497 2–3 → B504/F135 → F106 → F16 and F17 · B478 ground",
);
add(
  "ECU supply · MB-42",
  138,
  "M12 " + RH + " -c B136",
  "ECM C2 · W · also feeds B40",
);
add(
  "Diagnostic port · B40",
  138,
  "M12 " + LH + " -dlc",
  "Unswitched diagnostic power",
);
add(
  "Fuel pump motor",
  134,
  "M20 " + RH + " pump -rear:5:9 ctrl pumpLine",
  "B220 21–20 → B38/14 → R122/8 → R58/5–6 · module ground R122/5",
);
add(
  "Pump controller · Lg",
  134,
  "B136 c -rear:5:9 ctrl",
  "ECM C33 → B38/10 → R122 pin 6",
  "Signal",
);
add(
  "Pump controller · Or",
  134,
  "B135 b -rear:5:9 ctrl",
  "ECM B10 → B38/4 → R122 pin 7",
  "Signal",
);
add(
  "Throttle drive",
  137,
  "M13 " + RH + " etc -b B135 B134 a -ecu -eng throttle",
  "B220 16–15 → ECM B7 → A1/A2 throttle motor",
);
add(
  "Ignition coils 1–6",
  146,
  "M14 " + RH + " ig -ecu -eng -left coil",
  "B220 8–7 · six ignition coils",
);
add(
  "A/F and oxygen heaters",
  139,
  "M15 " + RH + " af -ecu -eng o2",
  "B220 12–11 · front and rear sensor heaters",
);
for (const [r, f, pin] of [
  ["main", "M16", "1–2"],
  ["ig", "M14", "5–6"],
  ["af", "M15", "9–10"],
])
  coil(
    "ECU relay driver · B13",
    137,
    f + " " + RH + " " + r + " -b B135",
    "B220 " + pin + " → Lg → ECM B13",
  );
coil(
  "Throttle control · B17",
  137,
  "M16 " + RH + " main etc -b B135",
  "B220 13–14 → ECM B17",
);
add(
  "ECU switched supply",
  137,
  "M16 " + RH + " main -c B136",
  "B220 4–3 · YL → ECM C1",
);
add(
  "ECU switched supply",
  137,
  "M16 " + RH + " main -d B137",
  "B220 4–3 · YL → ECM D7",
);
for (const [dest, name, page] of [
  ["-left:4:7 -egr", "EGR valve · E18", 143],
  ["-left:5:7 -purge", "Purge valve · E4", 143],
  ["-left injector", "Injectors 1–6", 145],
  ["-maf", "MAF & intake temperature", 140],
])
  add(
    name,
    page,
    "M16 " + RH + " main -ecu " + (dest === "-maf" ? "" : "-eng ") + dest,
    "Main relay YL supply · ECM-controlled load",
  );
add(
  "E18 control · bank of four drivers",
  143,
  "M16 " + RH + " main -ecu -eng -left:4:7 -egr egr left:4:7 eng ecu -a B134",
  "E18 to ECM A8, A9, A20 and A30",
  "Control",
);
const fb = "S1 S8 " + BOX,
  pw = "S10 window " + BOX,
  ig = "S1 S5 " + LH + " ign dist",
  acc = "S1 S7 " + BOX + " acc",
  ig2 = "S1 S7 " + BOX + " ig2";
for (const [f, n, t] of [
  ["F1", "Trailer · FB-1", "-rearL trailer"],
  ["F8", "Stop switch · FB-2", "stop"],
  ["F9", "Heated seats · FB-3", "seat seatL"],
  ["F9", "Passenger heat · FB-3", "seat seatR"],
  ["F17", "Mirror heat · FB-10", "mirror mirL"],
  ["F17", "RH mirror heat · FB-10", "mirror mirR"],
  ["F17", "Wiper deicer · FB-9", "ice iceGrid"],
])
  add(
    n,
    f === "F9" ? 208 : t === "ice iceGrid" ? 226 : f === "F17" ? 198 : 20,
    fb + " " + f + " " + t,
  );
for (const [f, n, t] of [
  ["F3", "Driver window · FB-5", "door"],
  ["F29", "Passenger window · FB-8", "pass"],
  ["F2", "Left rear window · FB-13", "windowL"],
  ["F15", "Right rear window · FB-14", "windowR"],
])
  add(n, 20, pw + " " + f + " " + t);
for (const [f, n, t] of [
  ["F6", "Mirrors · FB-19", "mirL"],
  ["F13", "Rear accessory socket · FB-20", "rearSocket"],
  ["F20", "Front accessory socket · FB-21", "console"],
  ["F24", "Navigation · FB-22", "audio"],
])
  add(n, 21, (f === "F24" ? ig : acc) + " " + f + " " + t);
coil("Accessory coil", 21, ig + " acc", "B72 pin 5 · Y");
coil("IG2 coil", 21, ig + " ig2", "B72 pin 1 · G");
coil(
  "Window enable",
  21,
  ig + " F26 -dist -dash:5:8 -trunk window",
  "F/B 26 · GB → B516/B517",
);
coil("Seat switch enable", 208, acc + " F6 seat", "i160 · 7–9");
coil("Deicer control", 226, ig2 + " F4 ice body", "i161 · 4–3 → BIU D9");
coil(
  "Wiper enable",
  17,
  ig + " F26 -dist -dash:5:8 -trunk wipe",
  "GB · B478 ground",
);
for (const [f, n, t] of [
  ["F7", "Meter & body · FB-17", "cluster"],
  ["F11", "Hazards · FB-28", "body"],
  ["F5", "Meter & clock · FB-30", "cluster"],
  ["F12", "Engine & transmission · FB-32", "gear"],
  ["F12", "Climate & body · FB-31", "hvac"],
  ["F19", "Hill hold & EPB · FB-33", "epb"],
  ["F25", "Occupant sensing · FB-40", "srs"],
  ["F25", "Airbag controller · FB-34", "bag"],
  ["F33", "Steering angle & VDC · FB-37", "steer"],
  ["F22", "Intake door · FB-38", "hvac"],
  ["F31", "Body & climate · FB-24", "body"],
  ["F4", "Navigation & roof · FB-26", "audio"],
  ["F21", "Inhibitor · ST-1", "inhibit gear"],
])
  add(
    n,
    f === "F21" ? 136 : 21,
    (["F11", "F4"].includes(f) ? ig2 : f === "F7" ? "S1 S7 " + BOX : ig) +
      " " +
      f +
      " " +
      t,
  );
const backup = ig2 + " F18 reverse ";
coil(
  "Reverse relay · FB-29",
  66,
  backup + "-tc gear",
  "B499 2–1 · BrR → B54 A13 · 5AT",
);
add(
  "Navigation reverse input",
  66,
  backup + "audio",
  "B499 4–3 → B36/i1 pin 7 → i145 B3 · BrY",
);
for (const [side, lamp] of [
  ["L", "D91"],
  ["R", "D87"],
])
  add(
    side + "H reverse · " + lamp,
    67,
    backup + "-rear rev" + side,
    "i154/R332 2 → R38/D34 11 → " + lamp + " 1–2 · GND-07",
  );
add(
  "Trailer reverse",
  67,
  backup + "-rearL trailer",
  "i54/R99 5 → R79 pin 7 · GND-08",
);
add(
  "Rear wiper · FB-16",
  20,
  "S1 wipe M27 " + BOX + " -rearL rW",
  "Rear washer branch also supplies the cabin panel",
);
coil(
  "Blower control · FB-38",
  46,
  ig + " F22 blower hvac",
  "i184 2–4 · HVAC B20",
);
coil(
  "Fan relay control · FB-35",
  190,
  ig + " F26 -dist -dash:5:8 -trunk fan trunk -dash:0:5 ecu -b B135",
  "B497 1–4 · WR → ECM B12",
);
add(
  "Fan speed command",
  190,
  "B135 b -ecu dash:0:5 -trunk -fans",
  "ECM B11 · LR → B504/1 → F106/2",
  "Signal",
);
add(
  "Delivery test · open",
  147,
  "B136 c -ecu dash:0:5 -trunk M36",
  "ECM C34 → empty test position → B138 junction. No permanent feed.",
  "Signal",
);
coil(
  "Pump relay · FB-32",
  134,
  ig + " F12 -dist -dash ecu pump",
  "B220 17–19 · GR → B479 pin 4",
);
add(
  "ECU ignition supply",
  134,
  ig + " F12 -dist -dash ecu -c B136",
  "GR · ECM C30",
);
add(
  "Start request · ST-2",
  136,
  ig + " start -starter",
  "B493 4–3 → B14 solenoid · ECM C16",
);
coil(
  "Start interlock · ST-1",
  136,
  ig + " F21 inhibit start ecu -b B135",
  "B498 4–3 → B493 2–1 → ECM B26",
);
coil(
  "Range permission · ST-1",
  136,
  ig + " F21 inhibit gear",
  "B498 2–1 → TCM B54/11 · ECM C35",
);
add(
  "Cranking current",
  136,
  "feed motor",
  "Direct battery cable · motor ground",
  "Motor",
);
for (const [key, text] of Object.entries({
  M7: "Other engines · fan feed",
  M8: "Other engines · fan feed",
  M36: "Delivery test position · WI-147",
  M38: "CVT branch · excluded on 5AT",
}))
  circuits[key].status = text;
for (const [id, c] of Object.entries(circuits)) {
  if (!c.paths.length) c.status ||= "No H6 feed identified · verify cavity";
  if (c.amps === null) c.label += " · position only";
}
// The white stored tool occupies the front spare area in the owner's photo.
circuits.S13.label="Stored fuse puller · SBF 13 area";
circuits.S13.status="Tool storage · approximate location · no powered circuit";
export const wiring =
  "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf";
