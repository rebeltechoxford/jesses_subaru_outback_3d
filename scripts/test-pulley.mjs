import assert from "node:assert/strict";
import fs from "node:fs";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Raycaster, Vector3, Box3 } from "three";

const bytes = fs.readFileSync("dist/assets/pulley.glb");
const { scene } = await new GLTFLoader().parseAsync(
  bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength),
  "",
);
const pulley = scene.getObjectByProperty("isMesh", true);
assert.equal(pulley.userData.occurrence, "ps.pump.pulley");
assert.equal(pulley.userData.confidence, "E");
scene.updateMatrixWorld();
const size = new Box3().setFromObject(pulley).getSize(new Vector3());
assert.ok(size.distanceTo(new Vector3(0.115, 0.115, 0.034)) < 1e-6);
const origin = new Vector3(-0.238, 0.231, 0.31);
assert.ok(pulley.position.distanceTo(origin) < 1e-6);
function hits(angle) {
  const at = origin
    .clone()
    .add(new Vector3(0.033 * Math.cos(angle), 0.033 * Math.sin(angle), 0.1));
  return new Raycaster(at, new Vector3(0, 0, -1)).intersectObject(pulley)
    .length;
}
for (let i = 0; i < 4; i++) {
  const angle = 0.72 + (i * Math.PI) / 2;
  assert.equal(hits(angle), 0);
  assert.ok(hits(angle + Math.PI / 4) > 0);
}
console.log(
  "Blender pulley passes ID, transfer scale, placement, four openings and webs.",
);
