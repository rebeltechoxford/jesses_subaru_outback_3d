// Reject any previously unseen cross-group collision, even in a single pose.
import fs from "node:fs";
import assert from "node:assert/strict";
const read = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const report = {
  LH: read(".work/motion/LH.json"),
  RH: read(".work/motion/RH.json"),
};
const allowed = {
  "clevis0 damper.body": "Common strut bracket",
  "tieBoot end": "Dust lip on the housing",
  "tieBoot adjust": "Dust lip at the forged shoulder",
  "isolator0 coil": "Lower spring pad",
  "isolator1 coil": "Upper spring pad",
  "seat1 upperPad": "Swivel bearing cushion",
  "pistonNut.seat rubber": "Upper shock rubber",
  "piston rubber": "Rod through upper rubber",
  "trailing.sleeve trailing.bond": "Bonded front arm bush",
  "forward.sleeve forward.bond": "Bonded front arm bush",
  "trailingBolt trailing.bond": "Compliant rear bush on front arm",
  "trailingSeat trailing.bond": "Compliant rear bush on front arm",
  "bellows1 collar": "Bellows retaining land",
  "control2.outer.sleeve control2.outer.bond": "Lower outer bush",
  "control3.outer.sleeve control3.outer.bond": "Trailing arm bush",
  "eye.bond eye.sleeve": "Shock lower eye",
  "toeBoss control1.boot": "Toe link boot lip",
};
for (let i = 0; i < 4; i++) {
  const p = "control" + i;
  allowed[p + ".inner.sleeve " + p + ".inner.bond"] = "Inner bonded bush";
  if (i < 2) allowed[p + ".ball " + p + ".boot"] = "Ball stud dust lip";
}
allowed["control0.inner.sleeve.aft control0.inner.bond.aft"] =
  "Aft upper arm bush";
const keys = new Map(
  Object.entries(allowed).map(([s, v]) => [s.split(" ").sort().join(" "), v]),
);
report.stroke = Math.abs(report.LH.front.samples[0].transforms.rack[3]);
let count = 0,
  poses = 0;
const names = new Set();
for (const axle of ["front", "rear"]) {
  const front = axle === "front";
  for (const side of ["LH", "RH"]) {
    const { contacts, groups, samples } = report[side][axle];
    for (const name in groups) names.add(name);
    for (const [x, y, hits] of contacts) {
      const k = [x, y]
        .map((n) => n.split(".").slice(3).join("."))
        .sort()
        .join(" ");
      assert.ok(keys.has(k) && hits > 0, k);
    }
    for (const sample of samples) {
      assert.ok(sample.gap > 0 && sample.error < 1e-5);
      const opposite = report[side === "LH" ? "RH" : "LH"][axle].samples.find(
        (o) => o.z === sample.z && o.tick === -sample.tick,
      );
      assert.ok(Math.abs(opposite.yaw + sample.yaw) < 1e-4);
      if (front && sample.z === 0 && Math.abs(sample.tick) === 32) {
        const inner = (side === "LH") === sample.tick > 0;
        assert.ok(
          Math.abs(Math.abs(sample.yaw) - (inner ? 38.4 : 34.1)) < 0.001,
        );
      }
      count++;
    }
    console.log(
      axle,
      side,
      samples.length,
      Math.min(...samples.map((s) => s.gap)),
      Math.max(...samples.map((s) => s.error)),
    );
  }
  // Roll combinations use both independently solved ends of the torsion bar.
  for (const l of report.LH[axle].samples)
    for (const r of report.RH[axle].samples) {
      if (l.tick !== r.tick) continue;
      if (front) assert.deepEqual(l.transforms.rack, r.transforms.rack);
      for (const s of [l, r]) {
        const m = s.transforms.bar;
        const y = front ? 292 : 3130,
          z = front ? 252 : 318;
        assert.ok(
          Math.hypot(
            m[5] * y + m[6] * z + m[7] - y,
            m[9] * y + m[10] * z + m[11] - z,
          ) < 0.00001,
        );
      }
      poses++;
    }
}
assert.equal(count, 552);
assert.equal(poses, 1296);
assert.equal(names.size, 1499);
report.joints = allowed;
fs.writeFileSync("linked-report.json", JSON.stringify(report) + "\n");
console.log(
  count,
  "wheel poses",
  poses,
  "axle combinations",
  names.size,
  "occurrences",
);

const joints = new Map();
for (const file of ["suspension", "motion"]) {
  const bytes = fs.readFileSync("dist/assets/" + file + ".glb");
  const nodes = JSON.parse(
    bytes.subarray(20, 20 + bytes.readInt32LE(12)),
  ).nodes;
  for (const { extras } of nodes)
    if (extras.pivotMM) joints.set(extras.occurrence, extras.pivotMM);
}
const refs = {
  "forward.sleeve": [
    "Front arm forward pivot",
    "FS-3",
    2,
    "Longitudinal sleeve. Center estimated.",
  ],
  "trailing.sleeve": [
    "Front arm rear pivot",
    "FS-3",
    2,
    "Vertical bushing. Center estimated.",
  ],
  ball: [
    "Front ball",
    "FS-2",
    1,
    "Projected with factory caster and inclination. Height estimated.",
  ],
  tieHole: [
    "Steering arm bore",
    "PS-2",
    451,
    "Lateral position fitted to both wheel lock angles. Ball center modeled 26 mm higher.",
  ],
  collar: [
    "Rack end",
    "PS-2",
    451,
    "Assumed 760 mm between inner joints. Half-stroke fitted to 75.00 mm.",
  ],
  "eye.sleeve": [
    "Damper eye",
    "RS-14",
    40,
    "Lower seat on rear lateral link. Center estimated.",
  ],
  "control0.inner.sleeve": [
    "Upper arm forward bushing",
    "RS-13",
    39,
    "Bore 12 mm and OD 34 mm from FEBEST. Center estimated.",
  ],
  "control0.inner.sleeve.aft": [
    "Upper arm aft bushing",
    "RS-13",
    39,
    "Second coaxial bushing. 38 mm spacing estimated.",
  ],
  "control0.ball": [
    "Upper ball",
    "RS-13",
    39,
    "Split upper arm. Socket and center estimated.",
  ],
  "control1.inner.sleeve": [
    "Front lateral inner",
    "RS-15",
    41,
    "Adjustment axis estimated.",
  ],
  "control1.ball": [
    "Front lateral ball",
    "RS-15",
    41,
    "Ball stud orientation from drawing. Center estimated.",
  ],
  "control2.inner.sleeve": [
    "Rear lateral inner",
    "RS-16",
    42,
    "Bushed end. Center estimated.",
  ],
  "control2.outer.sleeve": [
    "Rear lateral outer",
    "RS-16",
    42,
    "Pin center and lower fork section estimated.",
  ],
  "control3.inner.sleeve": [
    "Trailing link inner",
    "RS-3",
    29,
    "Body pivot estimated.",
  ],
  "control3.outer.sleeve": [
    "Trailing link outer",
    "RS-3",
    29,
    "Carrier attachment estimated.",
  ],
};
const lines = [
  "side,axle,occurrence,joint,x_left_mm,y_aft_mm,z_up_mm,sheet,evidence,manual",
];
for (const [id, pos] of [...joints].sort()) {
  const [, ax, side, ...parts] = id.split(".");
  const [label, sheet, page, why] = refs[parts.join(".")];
  lines.push(
    [
      side,
      ax,
      id,
      label,
      ...pos.map((x) => x.toFixed(3)),
      sheet,
      why,
      "https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=" +
        page,
    ]
      .map((x) => JSON.stringify(x))
      .join(","),
  );
}
assert.equal(lines.length, 31);
fs.writeFileSync("dist/joint-register.csv", lines.join("\n") + "\n");
