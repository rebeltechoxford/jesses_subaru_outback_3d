// Write an auditable list of contacts from the two independent geometry passes.
import fs from "node:fs";
import assert from "node:assert/strict";
const read = (p) => JSON.parse(fs.readFileSync(".work/" + p + "contacts.json"));
const source = read(""),
  viewer = read("viewer-");
const names = Object.keys(source).sort();
assert.deepEqual(names, Object.keys(viewer).sort());
const rows = [
  [
    "occurrence",
    "group",
    "directions",
    "source_backs",
    "viewer_backs",
    "surface_contacts",
    "within_2mm",
  ],
];
let count = 0,
  external = 0,
  cross = 0;
for (const name of names) {
  const a = source[name],
    b = viewer[name];
  for (const m of [a, b]) {
    assert.equal(
      m.boundary + m.nonmanifold + m.degenerate + m.selfPairs + m.winding,
      0,
    );
    assert.ok(
      m.volume > 0 &&
        m.projections.length === 26 &&
        Math.min(...m.projections) > 0,
    );
  }
  assert.deepEqual([...a.intersects].sort(), [...b.intersects].sort(), name);
  for (const id of b.intersects) {
    if (viewer[id] && id < name) continue;
    count++;
    if (!viewer[id]) external++;
    else if (viewer[id].group !== b.group) cross++;
  }
  rows.push([
    name,
    b.group,
    b.projections.length,
    a.reverseRays,
    b.reverseRays,
    b.intersects.sort().join(" | "),
    b.near.sort().join(" | "),
  ]);
}
assert.equal(names.length, 1490);
console.log({ count, external, cross });
fs.writeFileSync(
  "documentation/phase03-contacts.csv",
  rows
    .map((row) => row.map((item) => JSON.stringify(item)).join(","))
    .join("\n") + "\n",
);
