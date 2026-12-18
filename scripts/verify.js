import assert from "node:assert/strict";
import fs from "node:fs";
import { Vector3, Group } from "three";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";
import {
  B,
  W,
  objects,
  cam,
  view,
  draw,
  caseParts,
  catalog,
  driveKeys,
  path,
  data,
  shop,
  results,
  query,
  pulleys,
  tankStart,
  tankEnd,
} from "../model.js";
export async function run() {
  const $ = (selector) => document.querySelector(selector);
  assert.ok(Math.abs(B.distanceTo(W) * 100 - 816.9) < 0.001);
  assert.equal(catalog.length, 55);
  assert.ok(catalog.some((r) => r[0] === 4 && r[2] === "800508310"));
  assert.equal(new Set(catalog.map((row) => row[2])).size, catalog.length);
  for (let [id, , sku, , url] of catalog) {
    assert.ok(data[id] && id > 0);
    assert.equal(new URL(url).protocol, "https:");
    assert.ok(url.toUpperCase().includes(sku), sku);
  }
  shop(0);
  assert.equal(document.querySelectorAll(".part").length, catalog.length);
  query.value = "34630AJ00A";
  results();
  assert.match($("#items").textContent, /34630AJ00B/);
  $("#items button").click();
  assert.match($("#info").textContent, /34630AJ00B/);
  assert.ok(objects.slice(tankStart, tankEnd).every((o) => o.visible));
  for (let key of driveKeys)
    assert.ok(
      catalog.some((a) => a[2] === key),
      key,
    );
  assert.deepEqual(
    pulleys.map((a) => Math.sign(a[2])),
    [1, -1, 1, 1, 1, -1],
  );
  const beltMM =
    path.reduce((a, p, i) => a + p.distanceTo(path[(i + 1) % path.length]), 0) *
    100;
  assert.ok(Math.abs(beltMM - 1628) < 0.1);
  const rim = objects.find(
    (o) => o.userData.id === 1 && o.geometry.type === "TorusGeometry",
  );
  const { radius, tube } = rim.geometry.parameters;
  assert.ok(Math.abs((radius + tube) * 200 - 375) < 0.01);
  for (let i = 0; i < data.length; i++) {
    view(i);
    if (i) {
      $("#info button").click();
      assert.ok($("#sheet").open);
      assert.ok($("#sheet").querySelectorAll("a").length >= 2);
      $("#sheet button").click();
    }
    draw();
    if (i <= 2) {
      const bounds = [1, 1, -1, -1];
      for (const obj of objects.filter((m) => m.visible)) {
        const attr = obj.geometry.attributes.position;
        const v = new Vector3();
        for (let k = 0; k < attr.count; k++) {
          v.fromBufferAttribute(attr, k)
            .applyMatrix4(obj.matrixWorld)
            .project(cam);
          bounds[0] = Math.min(bounds[0], v.x);
          bounds[1] = Math.min(bounds[1], v.y);
          bounds[2] = Math.max(bounds[2], v.x);
          bounds[3] = Math.max(bounds[3], v.y);
        }
      }
      assert.ok(
        bounds.every((v) => Math.abs(v) < 1),
        "preset clips geometry",
      );
    }
    assert.ok(Number.isFinite(cam.zoom) && cam.zoom > 0);
    assert.ok(objects.some((m) => m.visible && (!i || m.userData.id === i)));
  }
  $("#cut").click();
  assert.ok(caseParts.every((o) => !o.visible));
  $("#full").click();
  assert.ok(caseParts.every((o) => o.visible));
  $("#finish").click();
  $("#finish").click();
  const dest = "dist/outback.glb";
  if (process.argv.includes("--export")) {
    const model = new Group();
    model.scale.setScalar(0.1);
    data.slice(1).forEach(([name], j) => {
      const group = new Group();
      group.name = name;
      objects
        .filter((m) => m.userData.id === j + 1)
        .forEach((m) => group.add(m.clone()));
      model.add(group);
    });
    fs.writeFileSync(
      dest,
      Buffer.from(await new GLTFExporter().parseAsync(model, { binary: true })),
    );
  }
  const buf = fs.readFileSync(dest);
  assert.equal(buf.toString("ascii", 0, 4), "glTF");
  assert.equal(buf.readUInt32LE(4), 2);
  assert.equal(buf.readUInt32LE(8), buf.length);
  const gltf = JSON.parse(buf.toString("utf8", 20, 20 + buf.readUInt32LE(12)));
  assert.equal(gltf.meshes.length, objects.length);
  const root = gltf.nodes[gltf.scenes[0].nodes[0]];
  assert.deepEqual(
    root.children.map((i) => gltf.nodes[i].name),
    data.slice(1).map((row) => row[0]),
  );
  assert.equal(root.matrix[0], 0.1);
  console.log(
    catalog.length,
    "links,",
    objects.length,
    "meshes,",
    beltMM.toFixed(3),
    "mm belt. DOM, scale, groups and GLB checks passed.",
  );
}
