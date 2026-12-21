import assert from "node:assert/strict";
import fs from "node:fs";
import { createHash } from "node:crypto";
import { gunzipSync } from "node:zlib";
import { JSDOM } from "jsdom";
import { Group, Mesh, BoxGeometry } from "three";
import { linkage } from "../wipers.mjs";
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
assert.equal(pack.nodes.length, 578);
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
const lines=all.filter(n=>n.occurrence.startsWith("p11.")&&n.wireMM);
assert.equal(lines.length,70);
for(const {wireMM,wireStops,part} of lines){
  assert.equal(wireStops[0],0,part);
  assert.equal(wireStops.at(-1),wireMM.length-1,part);
  assert.ok(wireStops.every((v,i)=>!i||wireStops[i-1]<v),part);
  assert.ok(wireMM.every(p=>p.length===3&&p.every(Number.isFinite)),part);
}
for(const [branch,parent,stop] of [["b478.loom.branch","wiring.fan.power",4],["b479.loom.branch","lighting.lh.combination.lamp.branch",3],["b483.loom.branch","lighting.rh.combination.lamp.branch",3],["pump.branch","wiring.rh.rear.harness",5],["e18.valve.lead","wiring.engine.loom.lh",4],["e4.valve.lead","wiring.engine.loom.lh",5]]){
  const cable=ids.get("p11."+parent);
  assert.deepEqual(ids.get("p11.wiring."+branch).wireMM.at(branch==="pump.branch"?0:-1),cable.wireMM[cable.wireStops[stop]]);
}
for(let deg=0;deg<=360;deg++){
  const k=linkage(deg);
  assert.ok(Math.abs(Math.hypot(k.x-570-k.dx,k.y-k.dy)-169)<1e-7);
  assert.ok(Math.abs(Math.hypot(k.dx,k.dy)-65)<1e-7);
}
assert.deepEqual(all.filter(n=>n.bladeMM).map(n=>n.bladeMM).sort(),[350,475,650]);
for(const [name,count] of [["Driver",31],["Passenger",31],["Rear",19]]){
  const group=all.filter(n=>n.blade===name+" blade");
  assert.equal(group.length,count);
  assert.ok(group.every(n=>n.sweep===name.toLowerCase()));
  for(const [type,num] of [["flexor",2],["rubber edge",1],["claw",name==="Rear"?4:6],["spoiler",name==="Rear"?0:4]]){
    assert.equal(group.filter(n=>n.part.includes(type)).length,num);
  }
}
assert.equal(paths.filter(p=>p.ground).length,12);
assert.equal(circuits.pump.paths[0].ground,undefined);
assert.equal(circuits.pump.paths[1].ground.junction,"B479");
assert.equal(circuits.pump.paths[1].ground.pin,4);
assert.equal(circuits.M29.paths[0].ground.junction,"B483");
assert.ok(circuits.M28.paths.some(p=>p.steps.includes("B146")));
assert.ok(circuits.M27.paths.some(p=>p.steps.includes("B147")));
assert.ok(circuits.M27.paths.some(p=>p.steps.includes("D43")));
assert.equal(devices["p11.electrical.lh.body.eyelet"],undefined);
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
      if(p.ground) assert.ok(panel.querySelector("[data-chain]").textContent.includes(p.ground.junction+" / "+p.ground.pin));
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
