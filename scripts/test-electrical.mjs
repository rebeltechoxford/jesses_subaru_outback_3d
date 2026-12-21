import assert from "node:assert/strict";
import fs from "node:fs";
import { createHash } from "node:crypto";
import { gunzipSync } from "node:zlib";
import { JSDOM } from "jsdom";
import { Group, Mesh, BoxGeometry } from "three";
import { tracer } from "../electrical-trace.mjs";
import { devices, circuits, paths, sectionFor } from "../electrical.mjs";

const glb = gunzipSync(fs.readFileSync("dist/systems/electric11.bin"));
const fit = JSON.parse(fs.readFileSync("dist/electrical-fit.json"));
assert.equal(fit.sha256, createHash("sha256").update(glb).digest("hex"));
for (const key of ["support", "crank"]) {
  const result = fit[key];
  assert.equal(result.poses, 3640);
  assert.equal(result.contactPoses, 0);
  assert.ok(result.closest.mm > 0 && result.flex > 0);
  assert.equal(result.roll.length, 25);
  assert.ok(result.roll.every(([, distance]) => distance > 0));
}
function meta(buf) {
  return JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)));
}
const pack = meta(glb);
assert.equal(pack.nodes.length, 322);
const printed = pack.nodes.filter((n) => n.extras.finish === "Print");
assert.equal(printed.length, 48);
assert.equal(printed.filter((n) => n.extras.part.endsWith(" relay")).length, 7);
for (const n of printed) {
  const primitive = pack.meshes[n.mesh].primitives[0];
  assert.ok(Number.isInteger(primitive.attributes.TEXCOORD_0));
  assert.ok(
    pack.materials[primitive.material].pbrMetallicRoughness.baseColorTexture,
  );
}
assert.ok(circuits.S13.label.includes("puller") && !circuits.S13.paths.length);
const fuel = meta(gunzipSync(fs.readFileSync("dist/systems/fuel08.bin")));
const all = [...pack.nodes, ...fuel.nodes].map((n) => n.extras);
const ids = new Map(all.map((n) => [n.occurrence, n]));
for (const id of Object.keys(devices)) assert.ok(ids.has(id), id);
const relays = all.filter((n) => n.occurrence.endsWith(".relay"));
assert.equal(relays.length, 24);
assert.ok(relays.every((n) => circuits[devices[n.occurrence]]?.paths.length));
const fuses = Object.values(circuits).filter((c) => Object.hasOwn(c, "amps"));
assert.equal(fuses.length, 85);
assert.equal(fuses.filter((c) => c.amps).length, 64);
assert.ok(fuses.every((c) => (c.amps ? c.paths.length : c.status)));
assert.deepEqual(
  circuits.pump.paths.map((p) => p.type),
  ["Feed", "Control"],
);
assert.ok(circuits.M20.paths.some((p) => p.steps.includes("pumpLine")));
assert.ok(circuits.F12.paths.some((p) => p.steps.includes("pump")));
assert.ok(circuits.M12.paths.some((p) => p.note.includes("ECM C2 ")));
assert.ok(circuits.F12.paths.some((p) => p.note.includes("ECM C30")));
assert.ok(circuits.fan.paths.some((p) => p.steps.includes("B135")));
assert.ok(circuits.M36.paths.every((p) => p.type === "Signal"));
assert.ok(
  circuits.ECU.paths.every((p) => p.steps.some((s) => /^B13[4-7]$/.test(s))),
);

// Run every selectable branch against the exported wire centerlines and IDs.
// Geometry, transformed bounds and ray hits are checked separately in the viewer.
const dom = new JSDOM("<section></section>");
const old = [globalThis.document, globalThis.window];
globalThis.window = dom.window;
globalThis.document = dom.window.document;
try {
  const panel = document.querySelector("section"),
    root = new Group(),
    box = new BoxGeometry(0.01, 0.01, 0.01);
  const ms = all.map((n) => {
    const m = new Mesh(box);
    m.userData = { ...n, section: sectionFor(n.occurrence) };
    root.add(m);
    return m;
  });
  const seen = new Set();
  const view = tracer(
    panel,
    root,
    (m) => view.sync(m, "Electrical", ""),
    () => {},
    () => {},
  );
  view.attach(ms);
  for (const [id, c] of Object.entries(circuits)) {
    if (!c.paths.length) {
      view.choose(id);
      assert.equal(view.active, false);
      continue;
    }
    c.paths.forEach((p, i) => {
      view.choose(id, i);
      assert.equal(panel.querySelector("[data-branch]").value, String(i));
      assert.equal(view.active, true);
      assert.ok(
        panel.querySelector("[data-chain]").textContent.includes(p.name),
      );
      for (const obj of view.group.children) {
        if (obj.isLine2) {
          const a = obj.geometry.getAttribute("instanceStart");
          assert.ok(
            a.count > 0 && Array.from(a.data.array).every(Number.isFinite),
            p.name,
          );
        }
      }
      seen.add(p);
    });
  }
  assert.equal(seen.size, paths.length);
  console.log(
    "Electrical preview ·",
    paths.length,
    "branches, 24 relays, 85 positions, 4 ECU plugs and 7280 battery poses",
  );
} finally {
  [globalThis.document, globalThis.window] = old;
  dom.window.close();
}
