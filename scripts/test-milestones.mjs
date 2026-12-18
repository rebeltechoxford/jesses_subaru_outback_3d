import assert from "node:assert/strict";
import fs from "node:fs";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Box3, Vector3, Raycaster } from "three";

async function load(name, count) {
  const data = fs.readFileSync("dist/assets/" + name + ".glb");
  const { scene } = await new GLTFLoader().parseAsync(
    data.buffer.slice(data.byteOffset, data.byteOffset + data.length),
    "",
  );
  scene.updateMatrixWorld();
  const meshes = new Map();
  scene.traverse((m) => {
    if (!m.isMesh) return;
    const key = m.userData.occurrence;
    assert.ok(key && !meshes.has(key), key);
    meshes.set(key, m);
  });
  assert.equal(meshes.size, count);
  return meshes;
}
const v = (...a) => new Vector3(...a);
const bounds = (o) => new Box3().setFromObject(o, true);
const close = (a, b) => assert.ok(Math.abs(a - b) < 0.0001, a + " != " + b);
const inlet = await load("inlet", 33);
const catalog = JSON.parse(fs.readFileSync("parts.json"));
for (const [key, sku] of Object.entries({
  elbow: "34431AE030",
  seal: "34439AE021",
  bolt: "800508310",
  washer: "800508310",
  hose: "34611AJ04A",
})) {
  const m = inlet.get("ps.inlet." + key);
  assert.equal(m.userData.sku, sku);
  assert.equal(m.userData.confidence, "E");
  assert.ok(catalog.some((r) => r[2] === sku));
}
const bore = inlet.get("ps.inlet.seat"),
  seal = inlet.get("ps.inlet.seal");
close(bore.position.x, seal.position.x);
close(bore.position.z, seal.position.z);
assert.ok(bounds(seal).max.y < bounds(bore).max.y);
const bolt = inlet.get("ps.inlet.bolt"),
  washer = inlet.get("ps.inlet.washer");
close(bolt.position.x, washer.position.x);
close(bolt.position.z, washer.position.z);
for (const [x, z] of [
  [bore.position.x, bore.position.z],
  [bolt.position.x, bolt.position.z],
]) {
  assert.equal(
    new Raycaster(v(x, 0.4, z), v(0, -1, 0)).intersectObject(bore).length,
    0,
  );
}
const ref = await load("structure", 118);
const box = new Box3();
for (const mesh of ref.values())
  if (mesh.userData.layer !== "datum") box.union(bounds(mesh));
close(box.max.y, 1.67);
close(box.getSize(v()).x, 1.82);
close(box.getSize(v()).z, 4.78);
for (const end of ["front", "rear"]) {
  const track = bounds(ref.get("ref." + end + ".track"));
  close(track.getSize(v()).x, 1.55);
  close(track.getCenter(v()).z, end === "front" ? 0 : -2.74);
  for (const side of ["LH", "RH"]) {
    const tire = bounds(ref.get("ref." + end + "." + side + ".tire"));
    close(tire.getCenter(v()).x, side === "LH" ? 0.775 : -0.775);
    close(tire.getCenter(v()).z, track.getCenter(v()).z);
    close(tire.min.y, 0);
  }
}
console.log(
  "Inlet catalog, seal alignment, bores, body envelope, wheel centers and tracks passed.",
);
