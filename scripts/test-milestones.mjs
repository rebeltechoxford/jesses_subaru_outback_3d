import "./test-electrical.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
import { gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Box3, Vector3, Raycaster } from "three";

const checkedGeometries = new Set();
let texturedTriangles = 0;
function inspectFinish(m) {
  const { metalness, roughness } = m.material;
  assert.ok(
    m.material.name &&
      metalness >= 0 &&
      metalness <= 1 &&
      roughness >= 0 &&
      roughness <= 1,
    m.name,
  );
  if (
    m.material.map ||
    m.material.normalMap ||
    m.material.roughnessMap ||
    m.material.metalnessMap
  ) {
    const { uv } = m.geometry.attributes,
      ix = m.geometry.index;
    assert.ok(
      uv &&
        m.material.normalMap &&
        m.material.metalnessMap &&
        m.material.roughnessMap,
    );
    if (checkedGeometries.has(m.geometry)) return;
    checkedGeometries.add(m.geometry);
    texturedTriangles += ix.count / 3;
    for (let j = 0; j < ix.count; j += 3) {
      const a = ix.getX(j),
        b = ix.getX(j + 1),
        c = ix.getX(j + 2);
      const det =
        (uv.getX(b) - uv.getX(a)) * (uv.getY(c) - uv.getY(a)) -
        (uv.getX(c) - uv.getX(a)) * (uv.getY(b) - uv.getY(a));
      assert.ok(Math.abs(det) > 1e-11, m.name + " collapsed UV at " + j / 3);
    }
  }
}
import {restoreStudy} from "../shared-glb.mjs";
const baseGLB=gunzipSync(Buffer.concat(["ez36","ez36-tail"].map(n=>fs.readFileSync("dist/assets/"+n+".bin"))));
function packedStudy(path) {
  let bytes=gunzipSync(fs.readFileSync(path.replace(/\.(json|glb)$/, ".bin")));
  if(path.endsWith(".glb"))bytes=Buffer.from(restoreStudy(bytes,baseGLB));
  if(fs.existsSync(path))assert.ok(bytes.equals(fs.readFileSync(path)),path+" is stale");
  return bytes;
}
async function load(name, count) {
  const path = "dist/assets/" + name + ".glb";
  // The Site ships the engine as a lossless gzip bundle. Exercise exactly
  // those bytes and compare with the Blender export when it is present.
  const data = name === "ez36"
    ? baseGLB
    : ["release06","egr06"].includes(name)?packedStudy(path):fs.readFileSync(path);
  if (name === "ez36" && fs.existsSync(path))
    assert.ok(data.equals(fs.readFileSync(path)), "Engine bundle is stale");
  const { scene } = await new GLTFLoader().parseAsync(
    data.buffer.slice(data.byteOffset, data.byteOffset + data.length),
    "",
  );
  scene.updateMatrixWorld();
  const meshes = new Map();
  scene.traverse((m) => {
    if (!m.isMesh) return;
    inspectFinish(m);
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
// Node inspects the GLB and texture bindings. Chrome checks image decoding.
globalThis.self = globalThis;
globalThis.createImageBitmap = async (blob) => {
  assert.ok(blob.size > 512);
  const data = new DataView(await blob.arrayBuffer());
  assert.equal(data.getUint32(0), 0x89504e47);
  const width = data.getUint32(16),
    height = data.getUint32(20);
  assert.ok(
    (width === 256 || width === 512 || width === 1024) && width === height,
  );
  return { width, height };
};
const ref = await load("structure", 641);
const mapped = new Set();
for (const mesh of ref.values()) {
  if (mesh.material.normalMap) {
    assert.ok(mesh.material.roughnessMap && mesh.material.metalnessMap);
    assert.ok(mesh.geometry.getAttribute("uv"));
    mapped.add(mesh.material.name);
  }
}
assert.equal(mapped.size, 9);
for (const key of ["LH.skin", "LH.cladding", "front.LH.tire"]) {
  const material = ref.get("ref." + key).material;
  for (const map of [material.map, material.normalMap, material.roughnessMap])
    assert.equal(map.image.width, 512);
}
for (const side of ["LH", "RH"]) {
  const lamp = (name) => ref.get("ref." + side + "." + name);
  const cover = lamp("lamp.cover");
  assert.ok(
    cover.material.transparent &&
      cover.material.clearcoat > 0.5 &&
      cover.material.normalMap,
  );
  assert.ok(lamp("low.lens").material.transparent);
  const envelope = bounds(cover);
  for (const name of ["low.lens", "high.bulb", "signal.bulb", "indicator"]) {
    assert.ok(
      envelope.containsPoint(bounds(lamp(name)).getCenter(v())),
      side + " " + name,
    );
  }
}
for (const light of ["daylight", "studio"]) {
  const hdr = fs.readFileSync("dist/assets/" + light + ".hdr");
  assert.match(hdr.subarray(0, 256).toString(), /-Y 512 \+X 1024/);
}
assert.ok(ref.get("ref.LH.mirror.cap").userData.layer === "mirror");
assert.ok(ref.get("ref.windshield").material.transparent);
assert.ok(ref.get("ref.LH.skin").material.clearcoat > 0);
assert.equal(
  ref.get("ref.front.LH.tire").geometry,
  ref.get("ref.rear.RH.tire").geometry,
);
const box = new Box3();
for (const mesh of ref.values())
  if (!["datum", "mirror"].includes(mesh.userData.layer))
    box.union(bounds(mesh));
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

// Check the modeled coordinate system and references, not physical fit.
function finishCheck(obj, kind) {
  assert.equal(obj.material.userData.h6Surface, kind);
  assert.ok(obj.geometry.attributes.uv);
  for (const t of ["map", "roughnessMap", "metalnessMap", "normalMap"])
    assert.equal(obj.material[t].image.width, 512);
}
const structural = await load("frames", 906);
for (const part of ["tunnel", "muffler.LH", "muffler.RH"])
  finishCheck(structural.get("structure.ub." + part), "Press");
const register = JSON.parse(fs.readFileSync("frame-parts.json"));
const covered = new Set();
let anchorCount = 0;
for (const [key, mesh] of structural) {
  const { part, confidence, layer, anchorMM } = mesh.userData;
  assert.equal(confidence, "E", key);
  assert.equal(register.parts[part].zone, layer, key);
  assert.match(register.sources[register.parts[part].source], /^https:/);
  covered.add(part);
  if (!anchorMM) continue;
  anchorCount++;
  const [x, y, z] = anchorMM;
  const point = v(x, z, -y).multiplyScalar(0.001);
  assert.ok(bounds(mesh).expandByScalar(0.0001).containsPoint(point), key);
  if (key.includes(".LH.")) {
    const mate = structural.get(key.replace(".LH.", ".RH."));
    assert.deepEqual(mate.userData.anchorMM, [-x, y, z]);
  }
}
assert.equal(anchorCount, 103);
let paired = 0;
for (const mesh of structural.values()) {
  const { mate, anchorMM, part } = mesh.userData;
  if (mate) {
    const [x, y, z] = structural.get(mate).userData.anchorMM;
    assert.deepEqual(anchorMM.slice(0, 2), [x, y]);
    assert.ok(anchorMM[2] > z);
    paired++;
  }
  if (register.parts[part].photo)
    assert.ok(register.sources[register.parts[part].photo]);
}
assert.equal(paired, 10);
for (const [key, x, z] of [
  ["apron", 1.346, 0.785],
  ["center.LH", 0.606, 1.461],
  ["center.RH", 0.606, 1.461],
  ["tunnel", 0.45, 0.889],
]) {
  const box = bounds(structural.get("structure.ub." + key)).getSize(v());
  assert.ok(Math.abs(box.x - x) < 0.01 && Math.abs(box.z - z) < 0.01, key);
}
assert.deepEqual(covered, new Set(Object.keys(register.parts)));
assert.match(register.parts.rear.reference, /20152AJ00A or 20152AJ00B/);
console.log(
  "Phase 02 structure passed with 29 component groups and 103 reference points.",
);
const grid = JSON.parse(fs.readFileSync("factory-grid.json"));
const measures = new Map();
for (const m of structural.values()) {
  const { bsPoint, bsSide, anchorMM } = m.userData;
  if (!bsPoint) continue;
  const p = grid.pairs[bsPoint];
  const k = bsPoint + bsSide;
  assert(!measures.has(k));
  assert.deepEqual(anchorMM, [
    ((bsSide === "LH" ? 1 : -1) * p.width) / 2,
    p.station + grid.offset.rearward,
    p.height + grid.offset.up,
  ]);
  measures.set(k, v(...anchorMM));
}
assert.equal(measures.size, 30);
for (const [id, p] of Object.entries(grid.pairs))
  close(measures.get(id + "LH").distanceTo(measures.get(id + "RH")), p.width);
const errors = grid.diagonals.map(([a, b, d]) =>
  Math.abs(measures.get(a + "LH").distanceTo(measures.get(b + "RH")) - d),
);
assert(Math.max(...errors) < 0.6);
for (const group of ["heatL", "heatR"]) {
  const fasteners = [...structural.values()].filter(
    (m) => m.userData.part === group && m.userData.anchorMM,
  );
  assert.equal(fasteners.length, 4);
  assert.ok(
    fasteners.every(
      (m) => m.userData.mountType === "screw" && !m.userData.bsPoint,
    ),
  );
}
console.log(
  "15 factory spans and 9 diagonal cross-checks passed. Maximum discrepancy in mm",
  Math.max(...errors).toFixed(3),
);
const running = await load("suspension", 1350);
const brakeCounts = {};
for (const m of running.values()) {
  const finish = m.userData.brakeFinish;
  if (!finish) continue;
  assert.equal(m.material.userData.brakeSurface, finish);
  brakeCounts[finish] = (brakeCounts[finish] || 0) + 1;
  for (const k of ["map", "normalMap", "metalnessMap", "roughnessMap"])
    assert.equal(m.material[k]?.image.width, finish === "Disc" ? 1024 : 512);
}
assert.deepEqual(brakeCounts, {
  Disc: 8,
  Lining: 20,
  Casting: 86,
  Backing: 14,
});
for (const end of ["front", "rear"])
  for (const side of ["LH", "RH"]) {
    const wheel = (id) => running.get("running." + end + "." + side + "." + id);
    for (const key of ["friction0", "friction1"])
      assert.equal(wheel(key).userData.brakeFinish, "Disc");
    for (const key of ["backplate", "fold", "pressing"])
      assert.equal(wheel(key).userData.brakeFinish, "Backing");
    for (const key of ["pot0", "bridge0"])
      assert.equal(wheel(key).userData.brakeFinish, "Casting");
    for (const key of [
      "pad0.-1",
      "pad0.1",
      "pad1.-1",
      "pad1.1",
      ...(end === "rear" ? ["liner0", "liner1"] : []),
    ])
      assert.equal(wheel(key).userData.brakeFinish, "Lining");
    assert.ok(
      wheel("boot0").material.metalness < 0.1 &&
        wheel("piston0").material.metalness > 0.75,
    );
  }
for (const end of ["front", "rear"])
  for (const side of ["LH", "RH"]) {
    const id = end + "." + side + ".";
    const get = (part) => running.get("running." + id + part);
    const sign = side === "LH" ? 1 : -1;
    const { wheelCenterMM: center, offsetMM } = get("flange").userData;
    assert.equal(offsetMM, 48);
    close(center[0], 775 * sign);
    close(center[1], end === "front" ? 0 : 2740);
    for (let j = 0; j < 5; j++) {
      const stud = get("stud" + j);
      const [x, y, z] = stud.userData.faceMM;
      close(x, 823 * sign);
      close(Math.hypot(y - center[1], z - center[2]), 50);
      const lug = bounds(ref.get("ref." + id + "lug" + j)).getCenter(v());
      const axis = bounds(stud).getCenter(v());
      for (const disk of [get("flange"), ref.get("ref." + id + "hub")]) {
        const studLine = new Raycaster(
          v(sign, z * 0.001, -y * 0.001),
          v(-sign, 0, 0),
        );
        assert.equal(
          studLine.intersectObject(disk).length,
          0,
          id + "stud bore " + j,
        );
      }
      close(axis.y, z * 0.001);
      close(axis.z, -y * 0.001);
      close(lug.y, axis.y);
      close(lug.z, axis.z);
    }
    for (const name of ["knuckle", "innerRace", "carrier"])
      assert.ok(get(name));
  }
console.log(
  "Four hubs, 20 stud and wheel axes, 5 x 100 mm and +48 mm offset passed.",
);
for (const end of ["front", "rear"])
  for (const side of ["LH", "RH"]) {
    const names =
      end === "front"
        ? ["strutSeat0", "strutSeat1", "strutSeat2"]
        : ["rearDamper", "rearSeat"];
    names.forEach((name, i) => {
      const stem = running.get(
        "running." + end + "." + side + ".mount" + i + ".stem",
      );
      const seat = bounds(
        structural.get("structure.ub." + side + "." + name),
      ).getCenter(v());
      const [x, y, z] = stem.userData.seatMM;
      const rod = bounds(stem);
      close(seat.x, x / 1000);
      close(seat.y, z / 1000);
      close(seat.z, -y / 1000);
      close(rod.getCenter(v()).x, seat.x);
      close(rod.getCenter(v()).z, seat.z);
      assert.ok(rod.min.y < seat.y && seat.y < rod.max.y);
    });
  }
console.log("Ten upper fastener axes registered to the body model.");
const report = JSON.parse(fs.readFileSync("clearance-report.json"));
for (const [key, result] of Object.entries(report)) {
  const front = key.startsWith("front"),
    k = key.endsWith("LH") ? 1 : -1;
  const part = (name) => running.get("running." + key + "." + name);
  const [diameter, thickness, height] = front ? [316, 30, 57] : [290, 18, 63.5];
  const rotor = bounds(part("friction0")).union(bounds(part("friction1")));
  close(rotor.getSize(v()).y, diameter / 1000);
  close(rotor.getSize(v()).x, thickness / 1000);
  close(k === 1 ? rotor.min.x : -rotor.max.x, (823 - height) / 1000);
  const hat = bounds(part("hat"));
  close(k === 1 ? hat.max.x : -hat.min.x, 0.823);
  close(hat.getSize(v()).x, 0.007);
  assert.equal(part("flange").userData.faceOffsetMM, 41);
  assert.equal(part("hat").userData.sku, front ? "26300AG02A" : "26700AJ010");
  for (let n = 0; n < 5; n++) {
    const [, y, z] = part("stud" + n).userData.faceMM;
    assert.equal(
      new Raycaster(v(k, z / 1000, -y / 1000), v(-k, 0, 0)).intersectObject(
        part("hat"),
      ).length,
      0,
    );
  }
  const piston = bounds(part("piston0")).getSize(v());
  close(piston.y, front ? 0.0428 : 0.0404);
  assert.equal(!!part("piston1"), front);
  assert.equal(!!part("shoe0"), !front);
  assert.equal(result.samples.length, front ? 260 : 4);
  assert.equal(Object.values(result.spokes).length, 12);
  assert.equal(Object.keys(result.valveRotation).length, 120);
  assert.deepEqual(Object.values(result.valveRotation).flat(), []);
  assert.equal(
    [
      ...Object.values(result.static),
      ...Object.values(result.spokes),
      result.rotorHits,
      result.rotorOther,
    ].flat().length,
    0,
  );
  if (front) {
    const [x, y, z] = part("ball").userData.pivotMM;
    close(
      (Math.atan2(Math.abs(x) - 594, 944 - z) * 180) / Math.PI,
      12 + 20 / 60,
    );
    close((Math.atan2(76 - y, 944 - z) * 180) / Math.PI, 5 + 5 / 60);
    assert.equal(Math.max(...result.samples.map((s) => k * s.angle)), 38.4);
    assert.equal(Math.min(...result.samples.map((s) => k * s.angle)), -34.1);
  } else assert.ok(result.seatErrorMM.every((d) => d < 0.01));
  assert.deepEqual(result.installedBody, []);
  assert.deepEqual(result.rearSeatPanel, []);
  assert.deepEqual(result.springBody, []);
  assert.deepEqual(result.springFrame, []);
  const [axle, side] = key.split(".");
  const well = ref.get("ref." + side + "." + axle + ".well");
  // Test the sheet itself, with the wheel, floor and other side absent.
  const inner = ref.get("ref." + side + "." + axle + ".inner");
  for (let dy = -200; dy <= 200; dy += 10) {
    for (const z of [0.64, 0.68, 0.72, 0.76]) {
      if (Math.abs(dy) > 150 && z > 0.72) continue;
      const ray = new Raycaster(
        v(k, z, -((front ? 0 : 2740) + dy) / 1000),
        v(-k, 0, 0),
        0,
        0.75,
      );
      assert.ok(
        ray.intersectObjects([inner, well]).length,
        key + " daylight " + dy + " " + z,
      );
    }
  }
  const through = (mesh, x, y) =>
    new Raycaster(v((k * x) / 1000, 1, -y / 1000), v(0, -1, 0)).intersectObject(
      mesh,
    ).length === 0;
  if (front) {
    assert.ok(through(inner, 604, 68));
    assert.ok(!through(inner, 471, 68));
  } else {
    for (const panel of [
      ref.get("ref.floor"),
      structural.get("structure.ub.heelPan"),
      structural.get("structure.ub." + side + ".rearCrown"),
    ]) {
      for (const [x, y] of [
        [534.5, 2828],
        [535, 2934],
        [534.75, 2881],
      ])
        assert.ok(through(panel, x, y));
      assert.ok(!through(panel, 485, 2881));
    }
  }
  const rise = front ? 469 : 474;
  assert.equal(well.userData.archMM, rise);
  const lip = ref.get("ref." + side + "." + axle + ".hem");
  const points = lip.geometry.attributes.position;
  const crown = [];
  for (let j = 0; j < points.count; j++) {
    const p = v().fromBufferAttribute(points, j).applyMatrix4(lip.matrixWorld);
    if (Math.abs(p.z + (front ? 0 : 2.74)) < 0.0001) crown.push(p.y - 0.3509);
  }
  // Painted hem wraps across the flange bend. The first liner strip shares the bend.
  assert.ok(
    Math.min(...crown) < rise / 1000 && Math.max(...crown) > rise / 1000,
  );
  const strip = well.geometry.attributes.position;
  assert.ok(
    Array.from({ length: strip.count }, (_, idx) =>
      v().fromBufferAttribute(strip, idx).applyMatrix4(well.matrixWorld),
    ).some(
      (p) =>
        Math.abs(p.y - 0.3509 - rise / 1000) < 0.0001 &&
        Math.abs(p.z + (front ? 0 : 2.74)) < 0.0001,
    ),
  );
  for (const sample of result.samples) {
    assert.deepEqual(
      [...sample.body, ...sample.structure, ...sample.barrel],
      [],
    );
    const { ends, part, mm } = sample.nearest;
    assert.ok(ref.has(part) || structural.has(part));
    assert.ok(
      mm > 0 && Math.abs(v(...ends[0]).distanceTo(v(...ends[1])) - mm) < 0.03,
    );

    assert.equal(
      Boolean(sample.points.length),
      Boolean(sample.body.length + sample.structure.length),
    );
    if (!sample.lift)
      assert.equal(
        [...sample.arms, ...(sample.tie || []), ...(sample.tieFixed || [])]
          .length,
        0,
      );
  }
}
console.log(
  "Brake diameters, rotor and stud holes, piston bores, projected axes and sampled clearances checked.",
);
assert.equal(Object.values(report).flatMap((r) => r.samples).length, 528);
assert.equal(grid.pairs["13"].height, 653);
assert.equal(bounds(ref.get("ref.floor")).min.z < -3.7, true);
assert.ok(bounds(ref.get("ref.floor")).max.z < -0.52);
console.log(
  "528 tire and rim poses, four FS-9 wheel arches, BS-85 height and floor checks passed.",
);
for (const side of ["LH", "RH"]) {
  const k = side === "LH" ? 1 : -1;
  const crown = structural.get("structure.ub." + side + ".cupTop");
  for (let j = 0; j < 3; j++) {
    const [x, y] = running.get("running.front." + side + ".mount" + j + ".stem")
      .userData.seatMM;
    assert.equal(
      new Raycaster(v(x / 1000, 1.1, -y / 1000), v(0, -1, 0)).intersectObject(
        crown,
      ).length,
      0,
    );
  }
  for (const axle of ["front", "rear"]) {
    const angle = 0.41 + Math.PI / 5;
    const normal = v(0, Math.sin(angle), -k * Math.cos(angle));
    const dir = v(k * 0.71, 0, 0)
      .addScaledVector(normal, -0.7)
      .normalize();
    const start = v(
      0.829 * k,
      0.3509,
      axle === "front" ? 0 : -2.74,
    ).addScaledVector(normal, 0.223);
    const barrel = ref.get("ref." + axle + "." + side + ".barrel");
    const passage = (p) =>
      new Raycaster(p, dir, 0, 0.056).intersectObject(barrel).length;
    assert.equal(passage(start), 0);
    assert.ok(
      passage(
        start
          .clone()
          .addScaledVector(v().crossVectors(dir, normal).normalize(), 0.012),
      ) > 0,
    );
  }
}
console.log(
  "Wheel and hub bores, all four valve passages and front tower apertures passed.",
);

// Pair register must resolve against the assets delivered with the viewer.
{
  const { rows, reasons } = JSON.parse(
    fs.readFileSync("pair-review.json", "utf8"),
  );
  const seen = new Set();
  assert.equal(rows.length, 2207);
  for (const [i, [id, x, y, kind, before, after, index]] of rows.entries()) {
    assert.equal(id, i + 1);
    const key = [x, y].sort().join("|");
    assert.ok(!seen.has(key) && reasons[index], key);
    seen.add(key);
    for (const member of [x, y])
      assert.ok(
        running.has(member) || ref.has(member) || structural.has(member),
        member,
      );
    assert.equal(before === null, id > 2181);
    if (kind === "fit") assert.ok(before > 0 && after === 0, key);
  }
  assert.equal(rows.filter((r) => r[3] === "fit").length, 584);
  assert.equal(
    fs.readFileSync("dist/phase03-pairs.csv", "utf8").trim().split(/\r?\n/).length,
    rows.length + 1,
  );
  console.log(
    "All original pairs, added contacts and corrected volumes passed.",
  );
}

// Keep the motion audit separate from the immutable static contact baseline.
{
  const overlay = await load("motion", 121);
  const fitted = new Map([...running, ...ref, ...overlay]);
  const study = JSON.parse(fs.readFileSync("linked-report.json", "utf8"));
  const center = (id) =>
    bounds(overlay.get(id)).getCenter(v()).multiplyScalar(1000);
  const count = new Set();
  for (const side of ["LH", "RH"]) {
    for (const axle of ["front", "rear"]) {
      const front = axle === "front",
        p = "running." + axle + "." + side + ".";
      const { groups, samples } = study[side][axle];
      for (const name in groups) {
        assert.ok(fitted.has(name), name);
        count.add(name);
      }
      const link = center(p + "linkEye0").distanceTo(
        bounds(running.get(p + "linkEye1"))
          .getCenter(v())
          .multiplyScalar(1000),
      );
      assert.ok(Math.abs(link - (front ? 63 : 106.5)) < 0.01);
      if (!front) {
        const a = p + "control0.inner.";
        for (const end of ["", ".aft"]) {
          const bore =
            bounds(overlay.get(a + "bond" + end)).getSize(v()).x * 1000;
          assert.ok(Math.abs(bore - 34) < 0.01);
          const sleeve = overlay.get(a + "sleeve" + end);
          const middle = center(a + "sleeve" + end);
          const position = sleeve.geometry.attributes.position;
          let radius = Infinity;
          for (let i = 0; i < position.count; i++) {
            const q = v()
              .fromBufferAttribute(position, i)
              .applyMatrix4(sleeve.matrixWorld)
              .multiplyScalar(1000);
            radius = Math.min(
              radius,
              Math.hypot(q.x - middle.x, q.y - middle.y),
            );
          }
          assert.ok(Math.abs(radius - 6) < 0.01);
        }
      }
      assert.equal(samples.length, front ? 260 : 16);
      for (const s of samples) {
        assert.ok(s.error < 0.00001 && s.gap > 0 && s.points.length === 2);
        assert.ok(structural.has(s.obstacle) || ref.has(s.obstacle));
        if (front) close(s.transforms.rack[3], (-study.stroke * s.tick) / 32);
        if (s.z === 0 && front && Math.abs(s.tick) === 32)
          close(Math.abs(s.yaw), s.tick > 0 === (side === "LH") ? 38.4 : 34.1);
      }
    }
  }
  assert.equal(count.size, 1499);
  console.log(
    "Linked poses, sampled gaps, lock angles, link centers and upper bushings passed.",
  );
}
{
  const controls = await load("brake-control", 157);
  const groups = new Set();
  for (const [id, m] of controls) {
    const { part, groupID, spreadMM } = m.userData;
    groups.add(groupID);
    assert.ok(id.startsWith("brake." + groupID + ".") && part.length);
    assert.ok(spreadMM.length === 3 && spreadMM.every(Number.isFinite));
  }
  assert.deepEqual(
    groups,
    new Set(["pedal", "linkage", "booster", "master", "reservoir"]),
  );
  const face = bounds(controls.get("brake.booster.tandem.vacuum.shell")).min.z;
  const pin = bounds(controls.get("brake.linkage.clevis.pin")).getCenter(v());
  close((face - pin.z) * 1000, 136.5);
  const bore = controls.get("brake.master.tandem.cylinder").geometry.attributes
    .position;
  let r = Infinity;
  for (let i = 0; i < bore.count; i++)
    r = Math.min(r, Math.hypot(bore.getX(i), bore.getY(i)));
  close(r * 2000, 23.8);
  console.log("Brake controls, bore, clevis datum and spread vectors passed.");
}
{
  const meshes = await load("abs", 214),
    index = JSON.parse(fs.readFileSync("abs-index.json"));
  const log = JSON.parse(fs.readFileSync("abs-report.json")),
    motion = JSON.parse(fs.readFileSync("linked-report.json"));
  const bytes = fs.readFileSync("dist/assets/abs-travel.bin");
  const floats = new Float32Array(
    bytes.buffer,
    bytes.byteOffset,
    bytes.length / 4,
  );
  const csv = fs
    .readFileSync("dist/abs-sweep.csv", "utf8")
    .trim()
    .split(/\r?\n/);
  const count = (kind) =>
    [...meshes.values()].filter((m) => m.userData.part === kind).length;
  assert.equal(count("Brake pipe"), 6);
  assert.equal(count("Magnetic pickup"), 4);
  let cursor = 0,
    spins = 0,
    total = 0;
  for (const [id, segs] of Object.entries(index.corners)) {
    const { encoderProxyMM, rotations, samples, lengths } = log[id];
    close(encoderProxyMM, 1.1);
    spins += rotations;
    const poses = motion[id[1] + "H"][id[0] === "F" ? "front" : "rear"].samples;
    assert.equal(poses.length, samples.length);
    for (const [j, [z, t, h, w]] of samples.entries()) {
      assert.equal(z, poses[j].z);
      assert.equal(t, poses[j].tick);
      assert.ok(h > 0 && w > 0);
      assert.equal(
        csv[++total],
        [id, z, 18 * t, h.toFixed(3), w.toFixed(3)].join(","),
      );
    }
    for (const [part, [offset, n, radius]] of Object.entries(segs)) {
      const m = meshes.get("abs." + id + "." + part);
      close(m.userData.radius, radius);
      assert.equal(offset, cursor);
      for (const [j, s] of poses.entries()) {
        let length = 0;
        for (let i = 1; i < n; i++) {
          const a = cursor + i * 3;
          length += Math.hypot(
            floats[a] - floats[a - 3],
            floats[a + 1] - floats[a - 2],
            floats[a + 2] - floats[a - 1],
          );
        }
        assert.ok(Math.abs(length - lengths[part]) < 0.003);
        if (part === "hose.upper") {
          const a = cursor;
          const b =
            segs["hose.lower"][0] + (segs["hose.lower"][1] * (j + 1) - 1) * 3;
          for (let k = 0; k < 3; k++) close(floats[a + k], floats[b + k]);
        }
        cursor += n * 3;
      }
    }
  }
  assert.equal(cursor, floats.length);
  assert.equal(total, 552);
  assert.equal(spins, 72864);
  assert.equal(csv.length, total + 1);
  console.log(
    "Six ABS ports, four pickup gaps, constant span lengths, all 552 linked samples and sweep CSV passed.",
  );
}

{
  const meshes = await load("epb", 324);
  const exhaust = [...meshes.values()].filter(
    (o) => o.userData.groupID === "exhaust",
  );
  assert.equal(exhaust.length, 42);
  for (const obj of [...meshes.values(), ...structural.values()])
    assert.ok(!obj.material.userData.surface_sample);
  for (const obj of exhaust) {
    assert.ok(obj.userData.finish);
    const family = { Chamber: "Chamber", Silencer: "Case", Tube: "Pipe" }[
      obj.userData.finish
    ];
    if (family) finishCheck(obj, family);
  }
  finishCheck(meshes.get("epb.Fuel.tunnel.heat.shield"), "Press");
  console.log(
    "H6 · four installed heat shields and 42 exhaust occurrences passed.",
  );
  const evidence = JSON.parse(fs.readFileSync("epb-report.json"));
  const linked = JSON.parse(fs.readFileSync("linked-report.json"));
  const csv = fs
    .readFileSync("dist/epb-sweep.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1);
  assert.equal(csv.length, 32);
  function verifyGap(d) {
    assert.ok(
      d.mm > 0 &&
        Math.abs(v(...d.points[0]).distanceTo(v(...d.points[1])) - d.mm) <
          0.001,
    );
  }
  assert.equal(
    [...meshes.values()].filter((o) =>
      ["Tunnel clasp", "Band clasp", "Floor strap", "Rail strap"].includes(
        o.userData.part,
      ),
    ).length,
    6,
  );
  const installed = evidence.installation;
  const mounts = fs
    .readFileSync("dist/epb-mounts.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1);
  assert.equal(mounts.length, 15);
  for (const row of mounts) {
    const [name, x, y, z, support, diagram, confidence] = row.split(",");
    assert.equal(confidence, "estimated");
    assert.ok(support && diagram);
    const c = bounds(meshes.get(name)).getCenter(v()).multiplyScalar(1000);
    assert.ok(c.distanceTo(v(+x, +z, -y)) < 0.002);
  }
  const gaps = fs
    .readFileSync("dist/epb-fixed.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1);
  assert.equal(gaps.length, 20);
  const markers = JSON.parse(fs.readFileSync("epb-mounts.json"));
  assert.equal(markers.length, 15);
  for (const p of markers) {
    const row = mounts
      .find((line) => line.split(",")[0] === p.source)
      .split(",");
    assert.ok(meshes.has(p.source));
    assert.equal(row[4], p.target);
    assert.deepEqual(row.slice(7, 10).map(Number), p.point);
    assert.equal(row[10], p.axis);
    assert.equal(row[11], "contact");
  }
  assert.ok(installed.dimensions.thinWallLitres >= 70);
  assert.ok(installed.dimensions.scenarios.every((d) => d.contacts.length > 0));
  assert.ok(
    installed.fixed.exhaust.shield.mm > 0 &&
      installed.fixed.exhaust.structure.mm > 0,
  );
  for (const line of gaps) {
    const [group, a, b, mm] = line.split(",");
    assert.ok(
      Object.values(installed.fixed[group]).some(
        (d) => d.source === a && d.target === b && d.mm === Number(mm),
      ),
    );
  }
  assert.equal(installed.staticPairs.length, 24);
  assert.ok(installed.grossLitres >= 70);
  for (const row of Object.values(installed.fixed)) {
    for (const d of Object.values(row)) verifyGap(d);
  }
  assert.ok(
    installed.fixed.drive.vessel.mm > 9 && installed.fixed.LH.shield.mm > 9,
  );
  assert.equal(
    [...meshes.values()].filter((m) => m.userData.replaces).length,
    4,
  );
  for (const side of ["LH", "RH"]) {
    const sign = side === "LH" ? 1 : -1;
    const k = "epb." + side + ".";
    assert.equal(
      meshes.get(k + "cable.back.plate").userData.replaces,
      "running.rear." + side + ".shoePlate",
    );
    assert.equal(
      meshes.get(k + "secondary.web").userData.replaces,
      "running.rear." + side + ".web0",
    );
    for (const part of [
      "inner.wire",
      "cable.nipple",
      "operating.lever",
      "lever.pin",
      "plate.spigot",
    ])
      assert.equal(meshes.get(k + part).userData.role, "hub");
    const { samples, rotations, contacts } = evidence[side];
    assert.equal(rotations, 2112);
    assert.equal(samples.length, 16);
    assert.equal(
      contacts.filter(([a, b, n]) => a === "span" && n === 16).length,
      2,
    );
    for (const [
      i,
      { line, z, nearest, wheel, obstacle, points, zone, bend, exhaustMoving },
    ] of samples.entries()) {
      const s = linked[side].rear.samples[i];
      assert.equal(z, s.z);
      assert.equal(z, i * 5 - 25);
      assert.ok(
        Math.abs(v(...points[0]).distanceTo(v(...points[1])) - nearest) < 0.001,
      );
      assert.equal(Object.keys(zone).length, 5);
      verifyGap(exhaustMoving);
      assert.ok(bend.casing[0] > 70 && bend.combined[0] > 60);
      for (const d of Object.values(zone)) verifyGap(d);
      assert.ok(nearest > 7.5 && wheel > 23.6);
      assert.ok(
        csv.includes(
          [
            side,
            z,
            291,
            wheel,
            nearest,
            obstacle,
            ...Object.values(zone).map((a) => a.mm),
            bend.casing[0],
            bend.free[0],
            bend.combined[0],
            exhaustMoving.mm,
            exhaustMoving.target,
          ].join(","),
        ),
      );
      assert.deepEqual(line[0], [592 * sign, 2450, 366]);
      const r = s.transforms.hub;
      for (let j = 0; j < 12; j += 4)
        close(
          line.at(-1)[j / 4],
          r[j] * 736 * sign + r[j + 1] * 2667 + r[j + 2] * 379 + r[j + 3],
        );
      let mm = 0;
      for (let j = 1; j < line.length; j++)
        mm += v(...line[j]).distanceTo(v(...line[j - 1]));
      assert.ok(Math.abs(mm - 291) < 0.001);
    }
  }
  console.log(
    "EPB · 324 solids, 32 rear poses, 4,224 rotation checks and constant casing length",
  );
}

// Read embedded texture metadata without requiring WebGL or browser image APIs.
{
  const raw = fs.readFileSync("dist/assets/thermal.glb");
  const end = 20 + raw.readUInt32LE(12);
  const gltf = JSON.parse(raw.subarray(20, end));
  assert.deepEqual(gltf.nodes.map((n) => n.extras.thermalSample).sort(), [
    "foil",
    "shield",
    "wrap",
  ]);
  assert.equal(gltf.materials.length, 2);
  for (const mesh of gltf.meshes) {
    for (const { attributes } of mesh.primitives) {
      for (const name of ["TANGENT", "TEXCOORD_0", "NORMAL"])
        assert.ok(Number.isInteger(attributes[name]));
    }
  }
  const maps = new Set();
  for (const m of gltf.materials) {
    assert.equal(m.extras.tile_mm, 152.4);
    for (const tex of [
      m.normalTexture,
      m.pbrMetallicRoughness.baseColorTexture,
      m.pbrMetallicRoughness.metallicRoughnessTexture,
    ]) {
      const id = gltf.textures[tex.index].source;
      maps.add(id);
      const im = gltf.images[id];
      assert.equal(im.mimeType, "image/png");
      const start = end + 8 + (gltf.bufferViews[im.bufferView].byteOffset || 0);
      for (const delta of [16, 20])
        assert.equal(raw.readUInt32BE(start + delta), 1024);
    }
  }
  assert.equal(maps.size, 6);
  console.log(
    "Thermal materials · three UV samples and six embedded 1024 px maps passed.",
  );
}
{
  const csv = (name) =>
    fs
      .readFileSync("dist/" + name + ".csv", "utf8")
      .trim()
      .split(/\r?\n/)
      .slice(1)
      .map((s) => s.split(","));
  const fine = csv("phase03-refined"),
    rear = csv("rear-alignment");
  assert.equal(fine.length, 4190);
  assert.equal(rear.length, 558);
  const cases = JSON.parse(fs.readFileSync("rear-alignment.json"));
  assert.equal(Object.keys(cases).length, 124);
  for (const r of fine) {
    assert.ok(+r[5] < 0.002 && +r[6] > 0 && +r[8] > 0 && +r[9] > 0);
    if (r[1] === "rear") assert.ok(+r[10] > 0);
  }
  for (const [side, z, camber, toe, yaw, gap, obstacle] of rear) {
    assert.ok(+gap > 0);
    if (
      (camber === "-60" && toe === "10") ||
      (camber === "-105" && toe === "25")
    ) {
      const r = cases[[side, +z * 2, camber].join(".")];
      assert.equal(r.gap, +gap);
      assert.equal(r.obstacle, obstacle);
      assert.ok(
        Math.abs(
          Math.hypot(...r.points[0].map((v, i) => v - r.points[1][i])) - r.gap,
        ) < 0.001,
      );
    }
  }
  console.log(
    "Refined travel · 4190 corner poses and 558 FS-2 tire cases passed.",
  );
}
{
  const front = await load("upstream", 281);
  const study = JSON.parse(fs.readFileSync("upstream-report.json"));
  assert.equal(study.connected, front.size);
  const threaded = JSON.parse(fs.readFileSync("dist/exhaust-threads.json"));
  assert.equal(threaded.rows.length, 10);
  assert.equal(threaded.total, 16200);
  const drives = JSON.parse(fs.readFileSync("dist/exhaust-drive.json")).cases;
  const offsets = JSON.parse(fs.readFileSync("dist/drive-offsets.json"));
  const mounts = JSON.parse(fs.readFileSync("dist/mount-limits.json")).cases;
  assert.equal(drives.length, 33);
  assert.deepEqual(
    offsets.map((o) => [o.number, o.tool]),
    [
      [4, "short"],
      [5, "short"],
      [6, "short"],
      [7, "short"],
      [5, "deep"],
      [7, "deep"],
    ],
  );
  assert.ok(
    offsets.every(
      (o) => o.minimum[0] > 0.7 && o.checks === o.lateralSteps + 449,
    ),
  );
  for (const d of drives) {
    assert.equal(
      d.entryBlocks > 0,
      !d.filterOff && [4, 5, 6, 7, 8].includes(d.number),
    );
    for (const [mode, len] of [
      ["entry", 241],
      ["swing", 360],
    ]) {
      let end = -1,
        blocked = 0;
      for (const [a, b, id] of d[mode]) {
        assert.ok(a > end && b >= a && b < len && id);
        blocked += b - a + 1;
        end = b;
      }
      assert.equal(blocked, d[mode + "Blocks"]);
    }
    if (d.filterOff) assert.equal(d.number, 8);
  }
  assert.equal(mounts.length, 4);
  for (const [i, c] of mounts.entries()) {
    assert.equal(c.samples.length, 31);
    assert.ok(c.samples[0][1] > 0 && c.samples[30][1] === 0);
    assert.equal(Math.sign(c.degrees), i % 2 ? 1 : -1);
    assert.ok(Math.abs(c.degrees - c.clearDegrees) < 0.000101);
    assert.deepEqual(c.onsetPairs[0], [c.moving, c.fixed]);
  }
  assert.equal(threaded.stepDegrees, 7.5);
  assert.equal(new Set(threaded.rows.map((r) => r.stud)).size, 10);
  for (const [i, r] of threaded.rows.entries()) {
    assert.equal(r.number, i + 1);
    assert.equal(r.bank, i < 5 ? "LH" : "RH");
    assert.ok(
      front.has(r.stud) && front.has(r.nut) && front.has(r.nut + ".flange"),
    );
    const nut = front.get(r.nut).userData;
    assert.equal(nut.catalogue, "902370009");
    assert.equal(nut.widthAcrossFlatsMM, 14);
    assert.equal(r.nutSteps, 768);
    assert.equal(r.studSteps, 768);
    assert.equal(r.nutTested, 810);
    assert.equal(r.studTested, 810);
  }
  for (const side of ["LH", "RH"]) {
    const studs = [...front.values()].filter(
      (o) =>
        o.userData.occurrence.startsWith("h6." + side + ".port.") &&
        o.userData.occurrence.includes(".stud."),
    );
    assert.equal(studs.length, 5);
    for (const stud of studs) {
      assert.equal(stud.userData.catalogue, "800910680");
      assert.equal(stud.userData.lengthMM, 42.5);
      assert.equal(stud.userData.threadPitchMM, 1.25);
    }
    assert.equal(
      front.get("h6." + side + ".manifold.gasket").userData.catalogue,
      "44011AG040",
    );
    for (const [id, material] of [
      ["front.converter", "Converter"],
      ["rear.converter", "Converter"],
      ["front.pipe", "Pipe"],
      ["return.pipe", "Pipe"],
      ["converter.upper", "HotSheet"],
      ["converter.lower", "HotSheet"],
    ]) {
      finishCheck(front.get("h6." + side + "." + id), material);
    }
    for (const id of [
      "head.flange",
      "af.probe",
      "oxygen.probe",
      "port.1.runner",
      "port.2.runner",
      "port.3.runner",
    ])
      assert.ok(front.has("h6." + side + "." + id));
  }
  for (const m of front.values()) {
    assert.equal(m.userData.confidence, "E");
    assert.equal(m.userData.finish, m.material.name);
    assert.equal(
      m.userData.drawing,
      m.userData.groupID === "header" ? "EX-02573 / EX-02586" : "EX-02586",
    );
    assert.ok(!m.material.userData.surface_sample);
  }
  const entries = fs
    .readFileSync("dist/upstream-sweep.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1)
    .map((s) => s.split(","));
  assert.equal(new Set(entries.map((r) => r.slice(0, 3).join(","))).size, 520);
  for (const r of entries) {
    assert.ok(front.has(r[4]) && +r[3] > 0 && +r[6] > 0 && +r[7] > 0);
    assert.ok(
      Math.abs(
        Math.hypot(...r.slice(8, 11).map((x, i) => +x - Number(r[i + 11]))) -
          Number(r[3]),
      ) < 0.001,
    );
  }
  assert.equal(Math.min(...entries.map((r) => +r[3])), study.closest.mm);
  assert.ok(study.gaps.floorShield.mm > 0 && study.gaps.transmission.mm > 0);
  assert.ok(
    study.substituted.every(([a, b]) => front.has(a) && b === "ref.shield10"),
  );
  assert.equal(study.joint.length, 4);
  console.log(
    "Upstream H6 · 281 connected solids, two banks, four converter cases and 520 front poses passed.",
  );
}
for (const key of ["thermal", "pulley"]) {
  const raw = fs.readFileSync("dist/assets/" + key + ".glb");
  const { scene } = await new GLTFLoader().parseAsync(
    raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length),
    "",
  );
  scene.traverse((m) => {
    if (m.isMesh) inspectFinish(m);
  });
}
const engine = await load("ez36", 1250);
const finishes = new Set();
for (const [id, mesh] of engine) {
  const data = mesh.userData;
  assert.ok(
    data.engineStudy && id.startsWith("ez.") && data.confidence === "E",
  );
  assert.equal(data.finish, mesh.material.name);
  assert.ok(data.moveMM.length === 3 && data.moveMM.every(Number.isFinite));
  assert.ok(mesh.material.map);
  if (mesh.material.map) {
    assert.ok(mesh.material.userData.ezSurface);
    finishes.add(mesh.material.userData.ezSurface);
    for (const t of ["map", "normalMap", "roughnessMap", "metalnessMap"])
      assert.equal(mesh.material[t].image.width, 512);
  }
}
assert.deepEqual([...finishes].sort(), [
  "Alloy",
  "Cam",
  "Cut",
  "Enamel",
  "GoldPoly",
  "OilMark",
  "Plenum",
  "RTV",
  "copper",
  "ferrule",
  "gasket",
  "liner",
  "plate",
  "red",
  "rubber",
  "socket",
  "zinc",
]);
for (const name of [
  "oil.filler.cap",
  "cap.legend",
  "filler.gasket",
  "gauge.stem",
]) {
  const obj = engine.get("ez.centre." + name);
  assert.equal(obj.userData.drawing, "LU-02555");
  assert.ok(obj.userData.moveMM[2] > 0);
}
assert.equal(
  engine.get("ez.centre.oil.filler.cap").userData.catalogue,
  "15255AA100",
);
for (const side of ["LH", "RH"]) {
  const part = (key) => engine.get("ez." + side + "." + key);
  for (const name of [
    "crankcase",
    "deck",
    "head.gasket",
    "cylinder.head",
    "valve.cover",
    "cover.seal",
    "exhaust.mounting.face",
  ])
    assert.ok(part(name), side + " " + name);
  for (let j = 1; j <= 3; j++) {
    const m = part("cylinder.liner." + j);
    assert.equal(m.userData.boreMM, 92);
    const center = bounds(m).getCenter(new Vector3()),
      pos = m.geometry.attributes.position;
    let r = Infinity;
    for (let i = 0; i < pos.count; i++)
      r = Math.min(
        r,
        Math.hypot(pos.getY(i) - center.y, pos.getZ(i) - center.z),
      );
    close(2 * r * Math.cos(Math.PI / 192), 0.092);
    assert.ok(part("intake.runner." + (j - 1)));
  }
}
for (const name of [
  "timing.cover",
  "upper.oil.pan",
  "lower.oil.pan",
  "level.switch",
  "oil.pressure.switch",
  "throttle.body",
  "oil.filler.cap",
  "cap.legend",
  "cap.thread",
  "filler.gasket",
  "filler.neck",
  "dipstick.grip",
  "gauge.stem",
  "serpentine.belt",
  "drive.plate",
  "reinforcement",
  "water.outlet",
  "spin.on.filter",
])
  assert.ok(engine.has("ez.centre." + name), name);
console.log(
  `Phase 05 · ${engine.size} exterior parts, six 92 mm bores, ${new Set([...engine.values()].map(o=>o.material.name)).size} finishes.`,
);

const contacts = fs
  .readFileSync("dist/engine-contacts.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1)
  .map((r) => r.split(","));
assert.equal(contacts.length, 2062);
const fitDrive = JSON.parse(fs.readFileSync("dist/accessory-fit.json"));
assert.equal(fitDrive.parts,119);
assert.equal(fitDrive.arm.samples,61);
assert.ok(fitDrive.arm.minimumMM>.08);
assert.equal(fitDrive.pairs,1194);
assert.ok(fitDrive.worstMM3 < .001);
const {checkBeltMotion} = await import("../belt-motion.mjs");
assert.equal(checkBeltMotion(200).poses,201);
for (const pair of contacts) {
  const ids = pair.slice(0, 2);
  if (ids.includes("ez.RH.intake.runner.0"))
    assert.ok(
      !ids.some((id) =>
        /generator\.back|hydraulic\.pump|pump\.lug|\.hex$/.test(id),
      ),
      ids.join(),
    );
}
assert.ok(contacts.every(([a, b]) => engine.has(a) && engine.has(b)));
assert.equal(engine.get("ez.centre.spin.on.filter").userData.flats, 15);
const engineFit = JSON.parse(fs.readFileSync("engine-report.json"));
const engineRows = fs
  .readFileSync("dist/engine-sweep.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1)
  .map((x) => x.split(","));
assert.equal(engineRows.length, 520);
assert.equal(new Set(engineRows.map((x) => x.slice(0, 3).join(","))).size, 520);
for (const row of engineRows)
  assert.ok(engine.has(row[4]) && +row[3] > 0 && +row[6] > 0 && +row[7] > 0);
assert.equal(engineFit.closest.mm, Math.min(...engineRows.map((x) => +x[3])));
assert.ok(
  engineFit.abs.mm > 0 &&
    engineFit.structure.mm > 0 &&
    engineFit.controls.mm > 0,
);
assert.deepEqual(engineFit.proxyContacts, []);
for (const k of ["structure", "abs", "controls", "underCover"])
  assert.equal(engineFit[k].contacts, 0);
assert.equal(engineFit.underCover.checked, 60);
assert.equal(engineFit.filterToCover.samples, 85);
assert.ok(engineFit.filterToCover.minimumMM > 0);
for (const key of ["ref.apron0", "ref.shield00", "ref.shield01"])
  assert.ok(!ref.has(key));
assert.equal(engineFit.retiredSheet.reproduced, 25);
const coverRows = fs
  .readFileSync("dist/engine-apron.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1)
  .map((line) => line.split(","));
assert.equal(new Set(coverRows.map((row) => row[0])).size, 35);
assert.equal(coverRows.length, 35);
assert.equal(engineFit.installedMeshes, 2825);
for (const [n, old, part, gap, hits] of coverRows)
  assert.ok(
    engine.has(n) &&
      old === "ref.shield01" &&
      structural.has(part) &&
      Number(gap) >= engineFit.underCover.mm &&
      hits === "0",
  );
for (const side of ["LH", "RH"]) {
  const deck = bounds(engine.get("ez." + side + ".deck"));
  close(Math.max(Math.abs(deck.min.x), Math.abs(deck.max.x)), 0.202);
  close(
    bounds(engine.get("ez." + side + ".cylinder.head")).getSize(new Vector3())
      .x,
    0.124,
  );
}
assert.equal(
  JSON.parse(fs.readFileSync("abs-report.json")).interfaces.length,
  20,
);
const mountFit = await load("front-mount", 28);
{
  const trials = JSON.parse(fs.readFileSync("dist/saddle-brace.json"));
  assert.deepEqual(
    trials.map((t) => t.contacts),
    [["structure.bow"], []],
  );
  assert.deepEqual(
    trials.map((t) => t.projection),
    [8, -4.3846],
  );
  const { cases } = JSON.parse(fs.readFileSync("dist/saddle-tools.json"));
  assert.equal(cases.length, 30);
  assert.equal(new Set(cases.map((c) => c.slot + "/" + c.kind)).size, 30);
  assert.equal(cases.filter((c) => !c.entry.length).length, 14);
  assert.equal(cases.filter((c) => c.window).length, 9);
  assert.equal(cases.filter((c) => c.chosen !== null).length, 19);
  assert.equal(
    cases.reduce((n, c) => n + c.fixedAngles.length, 0),
    303,
  );
  for (const c of cases) {
    assert.ok(mountFit.has(c.head) || engine.has(c.head));
    const [x, y, z, w] = c.rotation;
    const out = new Vector3(0, -1, 0).applyQuaternion({ x, y, z, w });
    const [a, b, d] = c.direction;
    assert.ok(out.distanceTo(new Vector3(a, d, -b)) < 1e-7);
    const blocked = (rows, i) => rows.some(([lo, hi]) => lo <= i && i <= hi);
    if (c.chosen !== null)
      assert.ok(!blocked(c.swing, c.chosen) && !blocked(c.entry, 0));
    if (c.window) {
      assert.equal(c.entry.length + c.connected.length, 0);
      assert.ok(c.fixedAngles.includes(c.chosen));
      for (const a of c.fixedAngles) assert.ok(!blocked(c.swing, a));
    }
  }
  const joint = JSON.parse(fs.readFileSync("dist/mount-joint.json"));
  assert.equal(joint.parts, 33);
  assert.equal(joint.pairs, 528);
  assert.equal(joint.touches.length, 38);
  assert.ok(
    joint.maxSharedMM3 < 0.01 && joint.cradleGaps.every((r) => r[2] > 0.59),
  );
  const pin = mountFit.get("fit.centre.through.pin");
  assert.equal(pin.userData.catalogue, "901000353");
  close(bounds(pin).getSize(new Vector3()).x, 0.097);
  const paths = JSON.parse(fs.readFileSync("dist/mount-paths.json"));
  assert.equal(paths.length, 10);
  assert.deepEqual(
    paths.filter((p) => p.firstBlock).map((p) => p.label),
    ["LH long", "RH long"],
  );
  for (const path of paths) {
    assert.ok(path.ids.every((n) => mountFit.has(n) || engine.has(n)));
    const first = path.gaps.findIndex((r) => r[0] === 0);
    assert.equal(first < 0 ? null : (first + 1) / 2, path.firstBlock);
  }
  const coupled = JSON.parse(fs.readFileSync("dist/support-sweep.json"));
  const rows = fs
    .readFileSync("dist/support-sweep.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1)
    .map((r) => r.split(","));
  assert.equal(coupled.poses, 3640);
  assert.equal(new Set(rows.map((r) => r.slice(0, 4).join())).size, 3640);
  assert.equal(coupled.contactPoses, 0);
  assert.equal(coupled.closest.mm, Math.min(...rows.map((r) => +r[4])));
  assert.ok(rows.every((r) => +r[4] > 0 && +r[7] > 0 && +r[8] > 0 && !r[9]));
}
const section = await load("ez36-case", 12);
const seam = await load("ez36-seam", 32);
const seats = await load("ez36-seats", 21);
const inner = await load("ez36-internals", 179);
{
  const report = JSON.parse(fs.readFileSync("dist/crown-clearance.json"));
  assert.deepEqual(report.cycle.map((r) => r.cylinder), [1,6,3,2,5,4]);
  report.cycle.forEach((r,i) => {
    assert.equal(r.compressionTDC, i*120);
    assert.equal(r.overlapTDC, (i*120+360)%720);
  });
  assert.equal(report.combinations, 721*12*(51+41));
  assert.equal(new Set(report.valves.map((r) => r.id)).size, 24);
  for (const r of report.valves) {
    assert.ok(r.minimumMM >= r.planeMinMM-.0001 && r.planeMinMM > 0);
    assert.ok(r.exactTests > 0 && r.exactTests <= r.grid);
  }
}
{
  const { stations } = JSON.parse(fs.readFileSync("dist/pistons.json"));
  assert.deepEqual(stations.map((s) => s.cylinder), [1, 2, 3, 4, 5, 6]);
  for (const s of stations) {
    assert.equal(s.testedPairs, 91);
    assert.ok(s.worstOverlapMM3 < .001);
    assert.equal(s.front, "-Y");
    assert.equal(s.bank, s.cylinder % 2 ? "RH" : "LH");
    const gaps = {top:180, second:0, "oil.upper":155, oil:-25, "oil.lower":35};
    for (const [key, angle] of Object.entries(gaps)) {
      const r = s.rings[key];
      assert.equal(r.id, "ezi.cyl." + s.cylinder + ".ring." + key);
      const d = inner.get(r.id).userData;
      assert.equal(d.body, "piston." + s.cylinder);
      assert.equal(d.clockDeg, angle);
      assert.equal(r.deg, angle);
      assert.ok(r.gapMM > 0 && Math.abs(d.modelGapMM - r.gapMM) < .0001);
    }
    for (const side of ["front", "rear"]) {
      assert.ok(inner.has("ezi.cyl." + s.cylinder + ".clip." + side));
      assert.ok(s.clips[side].pinGapMM > 0 && s.clips[side].seatGapMM > 0);
    }
  }
}
{
  const fit = JSON.parse(fs.readFileSync("dist/seam-fit.json"));
  const { traces, partitions, owners, translation } = fit;
  assert.equal(Object.keys(fit.padToWeb6AxialMM).length, 4);
  assert.ok(Math.min(...Object.values(fit.padToWeb6AxialMM)) > 0.449);
  assert.equal(traces.length, 16);
  assert.equal(new Set(traces.map((t) => t.id)).size, 16);
  assert.equal(traces.filter((t) => t.closed).length, 14);
  for (const t of traces) {
    const track = seam.get("seam.trace." + t.id);
    assert.equal(track.userData.sealTrack, t.id);
    assert.ok(t.nominalMarginMM > 0.22 && t.upperMarginMM > 0.12, t.id);
  }
  assert.equal(partitions.length, 7);
  for (const p of partitions) {
    assert.ok(engine.has(p.part) && !Object.hasOwn(owners, p.part));
    assert.ok(p.differenceMM3 < 0.001 && p.overlapMM3 < 0.001);
    const children = [...seam.values()].filter(
      (o) => o.userData.parentPart === p.part,
    );
    assert.equal(children.length, p.pieces);
    for (const { userData: d } of children)
      assert.equal(owners[d.occurrence], d.channel);
  }
  for (const id of Object.keys(owners))
    assert.ok(engine.has(id) !== seam.has(id), id);
  assert.deepEqual(
    ["RH", "LH", "pan"].map(
      (k) => Object.values(owners).filter((v) => v === k).length,
    ),
    [14, 14, 8],
  );
  assert.equal(translation.samples, 281);
  assert.equal((translation.samples - 1) * translation.stepMM, 140);
  assert.equal(translation.endMM, 140);
  assert.equal(translation.shaftSurfaceHits, 0);
  assert.ok(translation.sealPeakMM3 < 0.001);
  assert.ok(translation.sealTouchingSamples > 0);
  for (let j = 1; j <= 7; j++) {
    assert.equal(translation.movingShells[j - 1], "ezi.main." + j + ".RH");
    assert.equal(translation.stationaryShells[j - 1], "ezi.main." + j + ".LH");
  }
}
import { timingPose } from "../timing.mjs";
const timingParts = await load("ez36-timing", 940);
{
  const fit = JSON.parse(fs.readFileSync("dist/timing-fit.json"));
  assert.equal(fit.movingFit.states, 721);
  assert.equal(fit.movingFit.crankMechanismToRigidDrivePairs, 0);
  for (const k of ["ez36-internals", "ez36", "ez36-case"])
    assert.equal(fit[k].count, 0);
  assert.equal(fit.installed.rigidAngles, 721);
  assert.equal(fit.installed.resolved, 527);
  assert.deepEqual(fit.installed.chainSteps, { main: 40, LH: 36, RH: 36 });
  assert.deepEqual(fit.installed.initialContainment, []);
  const corrected = fs
    .readFileSync("dist/timing-resolution.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1);
  assert.equal(
    new Set(corrected.map((line) => line.split(",").slice(0, 2).join(",")))
      .size,
    527,
  );
  for (const row of corrected) {
    // The change description may contain quoted commas. IDs and final flags are fixed.
    const fields = row.split(","),
      [drivePart, shell] = fields,
      status = fields.at(-2);
    assert.ok(engine.has(shell) && timingParts.has(drivePart));
    assert.equal(status, "clear");
  }
  const drive = JSON.parse(fs.readFileSync("dist/timing-layout.json"));
  const motion = timingPose(drive);
  const rows = fs
    .readFileSync("dist/timing-sweep.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1);
  assert.equal(rows.length, 721);
  const getPart = (name) => {
    const o = timingParts.get("tm." + name);
    return { o, base: o.position.clone(), orientation: o.quaternion.clone() };
  };
  const blade = engine.get("ez.centre.water.pump.impeller");
  const impeller = {o:blade,base:blade.position.clone(),orientation:blade.quaternion.clone()};
  const pins = ["main", "LH", "RH"].map((k) => getPart(k + ".pin.0"));
  const gears = [
    "main.crank.wheel",
    "RH.intake.wheel",
    "pump.rotor",
    "pump.annulus",
    "LH.water.wheel",
  ].map(getPart);
  rows.forEach((row, index) => {
    const values = row.split(",").map(Number);
    assert.equal(values[0], index);
    pins.forEach((p, j) => {
      motion(p, index, "all");
      close(p.o.position.x * 1000, values[4 + 2 * j]);
      close(p.o.position.y * 1000, values[5 + 2 * j]);
    });
    gears.forEach((p, j) => {
      motion(p, index, "crank");
      assert.ok(p.o.visible);
      const d = values[[0, 1, 1, 2, 3][j]];
      const q = p.o.quaternion.clone().multiply(p.orientation.clone().invert());
      close(q.z, -Math.sin((d * Math.PI) / 360));
      close(q.w, Math.cos((d * Math.PI) / 360));
    });
    motion(impeller,index,"all");
    const gear=gears.at(-1);
    close(blade.quaternion.angleTo(gear.o.quaternion),0);
    // The sprocket uses a local origin, while the blade is authored
    // in engine coordinates. Compare the transformed axis in world space.
    const center=gear.base.clone().applyQuaternion(blade.quaternion).add(blade.position);
    close(center.distanceTo(gear.o.position),0);
    assert.ok(values.slice(-3).every((x) => x > 0));
  });
  console.log(
    "Timing · 721 crank angles match three chain paths, five shaft rotations and fit report.",
  );
}
import { valvePose } from "../valvetrain.mjs";
{
  const assembly = await load("ez36-valves", 422);
  const config = JSON.parse(fs.readFileSync("dist/valvetrain.json"));
  const motion = valvePose(config);
  const checks = JSON.parse(fs.readFileSync("dist/valve-report.json"));
  assert.equal(checks.crossGroupPairs, 0);
  assert.equal(checks.results.length, 24);
  assert.ok(
    checks.results.every(
      (v) =>
        v.pistonPlaneMinMM > 0 &&
        v.followerMinMM > 0 &&
        v.springPitchMinMM > 3.2,
    ),
  );
  const springs = Array.from(assembly.values()).filter(
    (o) => o.userData.motion === "spring",
  );
  assert.equal(springs.length, 24);
  // Measure the exported morph deltas, including direction and fixed seat.
  for (const o of springs) {
    const m = o.userData,
      [x, y, z] = config.valves[m.valveId].axis;
    const a = new Vector3(x, z, -y),
      delta = new Vector3();
    const target = o.geometry.morphAttributes.position[0];
    assert.ok(o.geometry.morphTargetsRelative);
    let lo = Infinity,
      hi = -Infinity;
    for (let i = 0; i < target.count; i++) {
      delta
        .fromBufferAttribute(target, i)
        .applyQuaternion(o.quaternion)
        .multiplyScalar(1000);
      const h = -delta.dot(a);
      assert.ok(delta.addScaledVector(a, h).length() < 0.0001);
      lo = Math.min(lo, h);
      hi = Math.max(hi, h);
    }
    close(lo, 0);
    close(hi, config.events[m.kind].lift);
  }
  const moving = Array.from(assembly.values())
    .filter(
      (o) => o.userData.motion !== "fixed" && o.userData.motion !== "spring",
    )
    .map((o) => ({
      o,
      base: o.position.clone(),
      orientation: o.quaternion.clone(),
    }));
  const rows = fs
    .readFileSync("dist/valve-sweep.csv", "utf8")
    .trim()
    .split(/\r?\n/);
  const cols = rows.shift().split(",");
  assert.equal(rows.length, 2163);
  for (const line of rows) {
    const values = line.split(","),
      factor = { base: 0, mid: 0.5, extreme: 1 }[values[0]];
    motion.update(+values[1], 50 * factor, 40 * factor);
    for (const p of moving) {
      motion.place(p);
      const m = p.o.userData;
      if (m.motion === "lift") {
        const [x, y, z] = config.valves[m.valveId].axis;
        const d = p.o.position.clone().sub(p.base).multiplyScalar(1000);
        close(
          d.dot(new Vector3(x, z, -y)),
          m.initial - motion.lifts[m.valveId],
        );
      } else {
        const ph =
          m.motion === "stator" ? 0 : (m.kind === "intake" ? 50 : -40) * factor;
        const rot = p.o.quaternion
          .clone()
          .multiply(p.orientation.clone().invert());
        close(rot.z, -Math.sin(((+values[1] + ph) * Math.PI) / 720));
        close(rot.w, Math.cos(((+values[1] + ph) * Math.PI) / 720));
        close(
          (p.o.position.z - p.base.z) * 1000,
          m.motion === "pin" && ph !== 0 ? 1.32 : 0,
        );
      }
    }
    for (const o of springs) {
      const m = o.userData;
      motion.place({ o, base: o.position, orientation: o.quaternion });
      const expected = +values[cols.indexOf(m.cylinder + "_" + m.kind + "_mm")];
      assert.ok(Math.abs(motion.lifts[m.valveId] - expected) < 1e-6);
      assert.equal(o.geometry.morphAttributes.position.length, 1);
      assert.ok(
        Math.abs(
          m.initial +
            o.morphTargetInfluences[0] * config.events[m.kind].lift -
            expected,
        ) < 1e-6,
      );
    }
  }
  console.log("Valves · 24 springs across 2,163 crank and phase samples.");
}
{
  const cavities = await load("ez36-passages", 3);
  const audit = JSON.parse(fs.readFileSync("dist/passage-report.json"));
  assert.equal(Object.keys(audit.castings).length, 8);
  assert.equal(audit.installed.otherMeshes, 2815);
  assert.equal(audit.installed.otherSurfaceContacts, 0);
  for (const [name, info] of Object.entries(audit.castings)) {
    assert.ok(engine.has(name) && info.removedMM3 > 0);
    if (name.endsWith(".deck") || name.endsWith(".crankcase"))
      assert.ok(info.caseMatched);
  }
  for (const [channel, count] of [
    ["coolant", 5],
    ["pressure", 35],
    ["return", 4],
  ]) {
    const core = cavities.get("flow." + channel);
    const row = audit.cores[channel];
    assert.equal(core.userData.channel, channel);
    assert.equal(row.outletsAndInlets, count);
    assert.equal(
      row.connectedVolumes,
      channel === "return" ? 2 : channel === "pressure" ? 7 : 1,
    );
    assert.ok(row.numericalResidualMM3 < row.expectedCutMM3 * 0.0001);
  }
  assert.equal(
    fs.readFileSync("dist/passage-ports.csv", "utf8").trim().split(/\r?\n/).length,
    45,
  );
  assert.deepEqual(Object.values(audit.sharedMM3), [0, 0, 0]);
  console.log(
    "Passages · 8 ported assemblies, 44 openings and 3 isolated circuits.",
  );
}
{
  const oil = await load("ez36-oil", 34);
  {
    const fit = JSON.parse(fs.readFileSync("dist/pan-install.json"));
    const slices = JSON.parse(fs.readFileSync("dist/pan-sections.json"));
    const parts = new Map([...engine, ...inner, ...section, ...seam, ...oil]);
    const ids = [...fit.fixed, ...fit.pan, ...fit.seals.map(s=>s.id)];
    assert.equal(new Set(ids).size, 318);
    assert.ok(ids.every(k => parts.has(k)));
    assert.equal(fit.steps, 369);
    assert.equal(fit.angles, 1441);
    assert.ok(fit.lowest.aboveRailMM > 17);
    assert.equal(fit.seals.length, 10);
    assert.equal(slices.length, 10);
    assert.equal(fit.boltPattern.drawing, 12);
    const water = JSON.parse(fs.readFileSync("dist/water-fit.json"));
    assert.equal(water.installed,8442);
    const hot=JSON.parse(fs.readFileSync("dist/head-outlets.json"));
    assert.equal(hot.pairs,273);
    const ect=JSON.parse(fs.readFileSync("dist/ect-fit.json"));
    assert.equal(ect.installed,water.installed);
    assert.ok(ect.pairs===191 && ect.socketSeatResidualMM3<.002 && ect.blockedMM3>1);
    assert.ok(Object.keys(ect.seatsMM).length===19 && Math.max(...Object.values(ect.seatsMM))<.1);
    assert.ok(ect.roll.length===50 && ect.roll.every(r=>r.gap[0]>3.99));
    assert.ok(ect.samples.length===47 && ect.samples.every(s=>s.worstMM3<.001 &&
      Object.values(s.clearance).every(([d])=>d>4)));
    assert.ok(ect.samples[46].separationMM>2.7 && ect.samples[11].angle===-11);
    assert.ok(ect.flex.length===25 && ect.flex.every(q=>q.length===103));
    assert.ok(Math.max(...ect.lengthMM)-Math.min(...ect.lengthMM)<.03 && Math.min(...ect.bendMM)>8);
    assert.equal(Object.keys(ect.indices).length,5);
    for(const [k,indices] of Object.entries(ect.indices)){
      const part=engine.get(k);
      assert.equal(part.userData.ectRole,"flex");
      assert.equal(indices.length,part.geometry.attributes.position.count);
      assert.equal(new Set(indices).size,k.endsWith("wrap")?4032:k.includes(".wire.")?4944:2472);
    }
    for(const [pin,code] of [[1,"YG"],[2,"BrW"]]){
      const wire=engine.get("ez.centre.e8.wire."+pin);
      assert.equal(wire.material.name,"EZ36 / E8 "+code);
      assert.ok(wire.material.map && wire.material.normalMap);
    }
    assert.equal(Object.keys(hot.seatsMM).length,25);
    assert.ok(Math.max(...Object.values(hot.seatsMM))<.05 && Math.max(...Object.values(hot.residualMM3))<.001);
    for(const k of ["RH","LH","heater"]){
      const bore=hot.probes[k];
      assert.ok(bore.offsetOverlapMM3>20 && bore.jacketOverlapMM3>100);
      if(k==="heater")continue;
      assert.ok(engine.has("ez.centre.head.outlet."+k));
      const poses=hot.sides[k].poses;
      assert.equal(poses.length,50);
      assert.ok(poses.every(p=>p.fixed[0]>5 && p.engine[0]>6 && p.beltMM>6 && p.bendMM>30));
    }
    const heater=JSON.parse(fs.readFileSync("dist/heater-return.json"));
    assert.equal(heater.installed,water.installed);
    assert.equal(heater.parts.length,11);
    assert.ok(heater.parts.every(id=>engine.has(id)));
    assert.equal(heater.staticPairs,218);
    for(const [side,owner] of [["front","h6.LH."],["rear","p11.electrical.starter."]]){
      const tool=heater.tools[side];
      assert.deepEqual(tool.local7_4mm,[]);
      assert.ok(tool.local8_5mm.some(k=>k.includes(".pipe.tab.")));
      assert.ok(tool.straight7_4mm.some(k=>k.startsWith(owner)));
      assert.deepEqual(tool.fastenerTravelBlocked,[]);
    }
    assert.ok(heater.worstMM3<.001 && heater.offsetOverlapMM3>100);
    assert.ok(Object.keys(heater.seatsMM).length===14 && Math.max(...Object.values(heater.seatsMM))<.01);
    assert.ok(heater.bypassMM3.length===37 && heater.bypassMM3.every(v=>v<.001));
    assert.ok(heater.hoseAndPipeBendMM.every(r=>r>20));
    assert.equal(Object.keys(heater.clearance).length,14);
    assert.ok(Object.values(heater.clearance).every(q=>!q.contactDegrees.length && q.minimum[1]>1.5));
    assert.equal(new Set(water.checked).size,39);
    assert.equal(water.contacts.length,42);
    assert.ok(water.candidates===429 && water.jacketIntersectionMM3>100);
    assert.ok(Math.max(...Object.values(water.residualMM3))<.02);
    assert.equal(Object.keys(water.gauges).length,5);
    assert.ok(Object.values(water.gauges).every(g=>g.obstructionMM3<.001 && g.offsetMM3>1));
    const rolls=water.fixedATF.samples;
    assert.equal(rolls.length,50);
    assert.equal(rolls.filter(r=>r.hits.length).length,water.fixedATF.affectedPoses);
    for(const axis of ["crank","support"]) {
      const states=rolls.filter(r=>r.axis===axis);
      assert.deepEqual(states.map(r=>r.angle),Array.from({length:25},(_,i)=>i/4-3));
      assert.equal(states[12].hits.length,0);
      assert.ok(states[12].nearestClearPair.mm>3);
    }
    assert.equal(Object.keys(water.gapsMM).length,175);
    const lineFit=JSON.parse(fs.readFileSync("dist/atf-fit.json"));
    const lineGap=JSON.parse(fs.readFileSync("dist/atf-gap.json"));
    const lengths=JSON.parse(fs.readFileSync("dist/atf-flex.json"));
    assert.equal(lengths.poses.length,50);
    assert.ok(lengths.poses.every(p=>p.closest.mm>0 && Math.min(...p.radiiMM)>7.5));
    assert.equal(lineFit.installation,water.installed);
    assert.equal(lineFit.joints.length,44);
    assert.equal(lineFit.probes.length,8);
    assert.ok(lineFit.probes.every(p=>p.obstructionMM3<.001 && p.offsetMM3>1));
    assert.ok(lineFit.maxResidueMM3<.01 && lineFit.candidates===342);
    assert.equal(water.fixedATF.affectedPoses,0);
    assert.ok(rolls.every(r=>r.nearestClearPair.mm>2 && r.flexPair.mm>2));
    for (const label of ["crank","support"]) {
      const sweep=lineFit.wheels[label];
      assert.equal(sweep.poses,3640);
      assert.ok(sweep.contactPoses===0 && sweep.closest.mm>0 && sweep.flex>0 && sweep.spin>0);
      const poses=lineGap.axes[label].frames;
      assert.equal(poses.length,25);
      for (const [i,p] of poses.entries()) {
        assert.equal(p.deg,i/4-3);
        assert.ok(Math.abs(Math.hypot(...p.points[0].map((v,j)=>v-p.points[1][j]))-p.gap)<.001);
      }
    }
    const tight=rolls.reduce((a,b)=>a.flexPair.mm<b.flexPair.mm?a:b);
    assert.equal(tight.flexPair.tube,lineGap.bracket);
    assert.equal(tight.flexPair.part,lineGap.cover);
    assert.equal(tight.flexPair.mm,lineGap.axes.support.frames[24].gap);
    assert.ok(Math.min(...Object.values(water.gapsMM))>.05);
    const cooler = JSON.parse(fs.readFileSync("dist/cooler-fit.json"));
    assert.equal(cooler.sections.length, 26);
    assert.ok(cooler.sections.every(s => s.missingMM2 < .001));
    assert.equal(cooler.rays.length, 3);
    assert.ok(cooler.rays.every(r => Number.isFinite(r.splitMM) && Math.abs(r.splitMM)<.0001));
    assert.deepEqual(cooler.ringChecks.map(r=>r.bands), [2,1]);
    assert.ok(cooler.ringChecks.every(r=>r.unsupportedMM2<.001 && r.gapMM<.0001));
    assert.equal(cooler.ports.length, 2);
    assert.ok(cooler.ports.every(p => p.missingMM3<.001 && p.offsetOverlapMM3>30));
    assert.ok(cooler.pumpPort.offsetOverlapMM3>10);
    assert.ok(Math.min(...Object.values(cooler.coverGapsMM))>.05);
    const valve=JSON.parse(fs.readFileSync("dist/thermostat-fit.json"));
    assert.equal(valve.installed,water.installed);
    assert.equal(valve.pairs.length,33);
    assert.equal(valve.states.length,37);
    assert.ok(valve.oldWebMM3>120 && valve.offsetStemMM3>5);
    assert.ok(valve.throughValve.coldMM3["ez.centre.thermostat.poppet"]>10);
    assert.deepEqual(valve.throughValve.at9MM3,{});
    assert.deepEqual(valve.pumpStudy.blockedMM3,{});
    assert.deepEqual(valve.pumpStudy.at9MM3,{});
    assert.ok(valve.pumpStudy.coldMM3["ez.centre.thermostat.poppet"]>1);
    const pump=JSON.parse(fs.readFileSync("dist/water-pump.json"));
    assert.equal(pump.installed,water.installed);
    assert.equal(pump.parts.length,11);
    assert.ok(pump.parts.every(k=>engine.has(k)));
    assert.equal(pump.seats.length,18);
    assert.ok(pump.sealMM2>514 && pump.unsupportedMM2.every(n=>n<.001));
    const discharge=pump.discharge;
    assert.equal(discharge.cores,31);
    assert.ok(discharge.lobe.xzMM.length>60 && discharge.lobe.obstructionMM3<.001);
    assert.ok(discharge.lobe.probeOverlapMM3>90);
    assert.ok(discharge.bridgeMM3>350 && discharge.oilGapMM>10 && discharge.obstructionMM3<.001);
    assert.ok(discharge.routeMM.length===4 && discharge.probeRadiusMM<discharge.estimatedRadiusMM);
    for (const side of ["RH","LH"]) {
      const bank=discharge.banks[side];
      assert.ok(bank.probeOverlapMM3>50 && bank.jacketMM3>300 && bank.obstructionMM3<.001);
    }
    for(const part of ["ez.centre.upper.oil.pan","oil.gallery.0"])
      assert.ok(discharge.offsetOverlapMM3[part]>50);
    assert.ok(pump.guardMM3>1000 && pump.missingMM3<.001 && pump.withoutLandMM3>400);
    assert.ok(pump.shiftedSealMM3>50 && pump.offsetShaftMM3>1);
    assert.ok(pump.shaftJoinMM<.021 && pump.shaftJoinMM>.019);
    assert.equal(pump.sweep.length,721);
    assert.ok(pump.sweep.every(([d,a,b,c],i)=>d===i && a>.012 && b>1.59 && c>.75));
    const { valveMotion }=await import("../thermostat.mjs");
    const thermo=k=>engine.get("ez.centre.thermostat."+k);
    const coldMesh=["poppet","spring","capsule","stem","cage"].map(thermo);
    const original=coldMesh.map(m=>m.geometry.attributes.position.array.slice());
    // The two arms extend past the seating face. Sample the annular web.
    const cage=thermo("cage").geometry.attributes.position;
    const web=Math.max(...Array.from({length:cage.count},(_,i)=>
      Math.hypot(cage.getY(i)+.156,cage.getZ(i)-.145)<.014 ? cage.getX(i) : -Infinity));
    const stops=[...valve.states,...valve.states.slice().reverse()];
    for(const [i,r] of stops.entries()){
      assert.equal(r.liftMM,Math.min(i,73-i)/4);
      assert.ok(r.stemGapMM>.099 && r.stemGapMM<.101 && r.engagedMM>=5.999);
      assert.ok(r.chamberMM>5.99 && r.guideMM>.64 && r.axialTurnGapMM>.54);
      assert.ok(r.maxOverlapMM3<.001 && r.largestContactGapMM<.0001);
      for(const m of coldMesh)valveMotion(m,m.userData.occurrence,r.liftMM);
      const extent=k=>bounds(thermo(k));
      close(1000*(extent("flange").min.x-extent("poppet").max.x),r.liftMM);
      close(1000*(extent("spring").max.x-extent("poppet").min.x),0);
      close(1000*(extent("spring").min.x-web),0);
      close(1000*(extent("capsule").max.x-extent("stem").min.x),r.engagedMM);
    }
    coldMesh.forEach((m,i)=>assert.deepEqual(m.geometry.attributes.position.array,original[i]));
    const cuts=JSON.parse(fs.readFileSync("dist/cooler-cuts.json"));
    for (const tag of ["valve","wax","pin","seal","casting","union"])
      assert.ok(cuts[145].some(c=>c.tag===tag && c.triangles.length>0));
    for (const y of [152,159]) {
      assert.ok(cuts[y].some(c=>c.tag==="pad"));
      assert.ok(cuts[y].some(c=>c.tag==="casting"));
      for(const c of cuts[y]) {
        assert.ok(c.triangles.length>0 && c.triangles.length%3===0);
        assert.ok(c.triangles.every(i=>i>=0 && i<c.xy.length/2));
      }
    }
    const sump = JSON.parse(fs.readFileSync("dist/sump-fit.json"));
    assert.equal(sump.sites.length, 13);
    assert.equal(sump.installed, 8442);
    assert.equal(sump.positions, 369);
    assert.equal(sump.moving.length, 10);
    assert.equal(sump.fixed.length, 82);
    assert.ok(sump.pumpMinMM > 2 && sump.screenFloorMM > 7);
    assert.ok(sump.maxJoinResidueMM3 < .02);
    const lower = [...sump.moving, ...sump.sites.flatMap(s=>[s.id,s.washer])].map(k=>engine.get(k));
    for (const m of lower) m.updateMatrixWorld(true);
    for (const [i,s] of sump.sites.entries()) {
      assert.equal(s.site, i+1);
      assert.deepEqual(s.probeHits, []);
      assert.equal(engine.get(s.id).userData.sumpSite, s.site);
      assert.equal(engine.get(s.washer).userData.sumpSite, s.site);
      const [x,y]=s.centerMM;
      const ray=new Raycaster(new Vector3((x+.6)*.001,-.292,-(y+.5)*.001),new Vector3(0,1,0));
      assert.equal(ray.intersectObjects(lower,false)[0]?.object.userData.occurrence,s.id);
    }
    assert.equal(engine.get("ez.centre.sump.magnet").userData.catalogue, "31392AA030");
    const mounts=JSON.parse(fs.readFileSync("dist/pan-mounts.json"));
    assert.equal(mounts.positions,2172);
    const seven=mounts.sites.find(s=>s.site===7);
    for(const k of ["return","pipe.jumper","pipe.clamp.1"])
      assert.ok(seven.installedObstacles.includes("ez.centre.heater."+k));
    assert.equal(mounts.sites.length,12);
    assert.deepEqual(fit.boltPattern.bolts,mounts.sites.map(s=>s.id));
    assert.deepEqual(mounts.sites.filter(s=>s.installedObstacles.length).map(s=>s.site),[3,5,7,9,10,11,12]);
    const underside=[...fit.pan,...fit.boltPattern.bolts].map(k=>parts.get(k));
    for (const m of underside) m.updateMatrixWorld(true);
    for(const s of mounts.sites){
      // Look up through the rear counterbores from under the stripped pan.
      const [x,y]=s.centerMM;
      const ray=new Raycaster(new Vector3((x+1.1)*.001,-.275,-(y+.7)*.001),new Vector3(0,1,0));
      const [first]=ray.intersectObjects(underside,false);
      assert.equal(first?.object.userData.occurrence,s.id);
      assert.ok(s.offAxisMM3>1 && s.caseDepthMM>0);
      for (const k of [s.id,s.boss]) {
        const part=engine.get(k);
        assert.equal(part.userData.panSite,s.site);
        const p=bounds(part).getCenter(new Vector3()).multiplyScalar(1000);
        assert.ok(Math.abs(p.x-s.centerMM[0])<.001 && Math.abs(-p.z-s.centerMM[1])<.001);
      }
    }
    const walls = [engine.get("ez.centre.upper.pan.flange"), oil.get("oil.gallery.0")];
    for (const mesh of walls) mesh.updateMatrixWorld(true);
    for (const [i,s] of fit.seals.entries()) {
      const [x,y] = s.centerMM;
      const R = (s.diameterMM-s.depthMM)/2;
      assert.ok(s.gapMM<.0001 && s.peakBoundMM3<.001 && s.offAxisMM3>.01);
      for (let j=0;j<48;j++) {
        const a = j*Math.PI/24;
        const ray = new Raycaster(new Vector3((x+R*Math.cos(a))*.001,-.105,-(y+R*Math.sin(a))*.001),new Vector3(0,-1,0));
        const [hit] = ray.intersectObjects(walls,false);
        assert.ok(hit && Math.abs(hit.point.y*1000-fit.railMM+s.depthMM)<.001,s.id);
      }
      for (const [key,m] of Object.entries(slices[i])) {
        const heights=m.xyz.filter((_,j)=>j%3===1);
        assert.ok(key==="block"?Math.min(...heights)>=0:Math.max(...heights)<=0);
        assert.ok(m.indices.every(index=>index>=0 && index<m.xyz.length/3));
      }
    }
    console.log("Upper pan · 369 approach positions, 480 floor probes and 10 offset controls.");
  }
  const cores = await load("ez36-galleries", 28);
  const audit = JSON.parse(fs.readFileSync("dist/oil-report.json"));
  assert.equal(audit.transferRings, 10);
  assert.equal(audit.cooler.sharedMM3, 0);
  assert.equal(audit.hardOverlaps, 0);
  assert.equal(
    [...oil.values()].filter((o) => o.userData.section === "cartridge").length,
    9,
  );
  assert.equal(
    [...cores.values()].filter((o) => o.userData.section === "drill").length,
    10,
  );
  for (let i = 1; i <= 6; i++) {
    const branch = audit["throw" + i];
    assert.equal(branch.openings, 1);
    assert.equal(branch.main, i % 2 ? i : i + 1);
    assert.ok(branch.remainingMM3 < 0.005);
  }
  assert.equal(Object.keys(audit.sealSchedule).length, 13);
  assert.equal(Object.keys(audit.maxObstructionMM3).length, 18);
  assert.ok(Object.values(audit.maxObstructionMM3).every((v) => v < 0.01));
  assert.equal(audit.switch.removal.poses, 323);
  assert.ok(audit.switch.removal.minimumMM > 0);
  assert.deepEqual(audit.switch.removal.straightHits, []);
  assert.equal(audit.switch.poses, 27);
  assert.equal(
    audit.switch.oe,
    engine.get("ez.centre.oil.pressure.switch").userData.catalogue,
  );
  assert.equal(audit.switch.registered.length, 4);
  assert.equal(audit.switch.freeExits, 2);
  assert.ok(audit.switch.commonBlockCrossover);
  assert.equal(audit.switch.panPassages, 5);
  assert.equal(audit.switch.openReturns, 2);
  assert.equal(audit.filterAccess.samples, 310);
  assert.ok(audit.filterAccess.cup.mm > 0 && audit.filterAccess.filter.mm > 0);
  assert.equal(audit.filter.poses, 31);
  assert.equal(audit.filter.areaCM2, 1300);
  assert.equal(audit.filter.inletsChecked, 8);
  assert.equal(audit.mainFeeds.portSamples, 16 * 721);
  assert.ok(audit.mainFeeds.minimumGrooveSpaceMM > 0.55);
  assert.equal(audit.relief.poses, 71);
  assert.equal(audit.relief.liftMMAndExposedWidth.at(-1)[1], 1);
  assert.equal(oil.get("oil.valve.spring").userData.section, "relief");
}
assert.equal(checkedGeometries.size, 1949);
// Reconciled with audit_materials.py after boring both case exports.
assert.equal(texturedTriangles, 2265518);
const lands = [...engine.values()].filter(o=>o.userData.chainLand);
assert.equal(lands.length, 5);
for (const land of lands) {
  const parent = engine.get(land.userData.chainLand);
  assert.equal(land.userData.groupID, parent.userData.groupID);
  assert.deepEqual(land.userData.moveMM, parent.userData.moveMM);
  assert.equal(land.material.name, parent.material.name);
  const box = bounds(land);
  close(box.max.z, .181);
  close(box.min.z, .177);
}
{
  const rear = JSON.parse(fs.readFileSync("dist/rear-joint.json"));
  assert.ok(rear.testedPairs > 350 && rear.maxOverlapMM3 < 0.01);
  assert.equal(rear.seatAxes.length, 12);
  assert.ok(rear.seatAxes.every((p) => p.errorMM < 0.001));
  assert.equal(rear.driveHoles.length, 8);
  assert.deepEqual(rear.seal.nominalMM, [86, 103, 10]);
  assert.equal(rear.seal.part, engine.get("ez.centre.rear.crank.seal").userData.catalogue);
  assert.ok(rear.seal.toDiscMM >= 1.99);
  for (const side of ["RH", "LH"]) {
    assert.ok(rear.inserts[side].bearingGapMM > 0);
    assert.ok(rear.inserts[side].landToCaseMM > 0.75);
    assert.ok(rear.inserts[side].fullRotationBoundMM > 0.75);
    for (const part of [engine.get("ez." + side + ".journal.insert"),
                        section.get("case06." + side + ".journal.insert")]) {
      assert.equal(part.userData.drawing, "ME-04340");
      assert.equal(part.userData.channel, side);
      assert.ok(part.material.normalMap);
    }
  }
}
{
  const upper = JSON.parse(fs.readFileSync("dist/upper-joint.json"));
  assert.equal(upper.bolts.length, 5);
  assert.equal(upper.intakeInterfaces, 11);
  assert.ok(upper.clearanceMM["intake.plenum"] > 9);
  assert.ok(upper.clearanceMM["towerTo.bellhousing.flange"] > 4);
  for (const [i, seat] of upper.bolts.entries()) {
    const id = "U" + (i + 1);
    assert.equal(seat.id, id);
    const bolt = engine.get("ez.RH.upper.joint." + id.toLowerCase() + ".bolt");
    assert.equal(bolt.userData.upperSeat, id);
    assert.equal(bolt.userData.drawing, "ME-03433");
    assert.ok(seat.bareGapMM > 0.5);
    assert.equal(seat.installedBlockers.length > 0, i < 4);
  }
  assert.equal(
    [...engine.keys()].filter((k) =>
      /\.main\.(boss|cap)\.|\.crankcase\.joint$/.test(k),
    ).length,
    0,
  );
}
{
  const seats = JSON.parse(fs.readFileSync("dist/case-joint.json")).seats;
  {
    const {casePose,fastenerOffset}=await import("../case-install.mjs");
    const report=JSON.parse(fs.readFileSync("dist/case-install.json"));
    const cuts=JSON.parse(fs.readFileSync("dist/case-install-sections.json"));
    const rows=report.positions;
    const drawing=["M4.high","M4.low","M3.high","M5.low","M3.low","M5.high","M2.low","M6.high","M2.high","M6.low","M1.high","M7.low","M1.low","M7.high"];
    assert.deepEqual(rows.map(row=>row.site),[...drawing,"U1","U2","U3","U4","U5"]);
    assert.equal(new Set(rows.flatMap(row=>row.ids)).size,45);
    assert.equal(casePose(report,"main","U4",999).row.site,"M4.high");
    assert.equal(casePose(report,"upper","M7.low",-1).travel,0);
    assert.equal(casePose(report,"upper","U3",0,true).remaining,0);
    let count=0;
    for(const row of rows){
      const stage=row.site.startsWith("U")?"upper":"main";
      assert.equal(row.figure,stage==="upper"?null:drawing.indexOf(row.site)+1);
      assert.equal(row.washer,stage==="upper"?"flange":row.site.startsWith("M7.")?"plain":"inlay");
      assert.equal(row.ids.length,{flange:1,plain:2,inlay:3}[row.washer]);
      for (const id of row.ids) {
        const part=engine.get(id);
        assert.equal(part.userData.caseSeat||part.userData.upperSeat,row.site);
        if(!id.endsWith(".bolt"))assert.ok(cuts[row.site].some(face=>face.id===id));
      }
      for(const face of cuts[row.site]){
        assert.ok(face.xyz.length>0 && face.xyz.length%3===0);
        assert.ok(face.indices.length>0 && face.indices.length%3===0);
        assert.ok(face.indices.every(i=>i>=0 && i<face.xyz.length/3));
        assert.ok(face.xyz.every((v,i)=>Number.isInteger(v) && (i%3!==1 || v>=0)));
      }
      assert.ok(row.toolGapMM>.2 && row.installedGapMM>.2);
      assert.ok(row.peakMM3<.01 && row.negativeMM3>.001);
      assert.equal(row.travelMM,(row.samples-1)*report.stepMM);
      assert.equal(fastenerOffset(row,{stage:"shaft"},false),null);
      assert.equal(fastenerOffset(row,{stage:"case"},false),null);
      assert.equal(fastenerOffset(row,{stage:"seal"},false),0);
      for(let i=0;i<row.samples;i++){
        const pose=casePose(report,stage,row.site,i*report.stepMM);
        for(const target of rows){
          const expected=target===row?row.travelMM-i*.25:stage==="main" && !target.figure?null:0;
          assert.equal(fastenerOffset(target,pose,false),expected);
          assert.equal(fastenerOffset(target,pose,true),row===target?expected:null);
        }
        count++;
      }
    }
    assert.equal(count,18087);
    assert.equal(count,report.samples);
    console.log("Case installation · 19 sites, 45 parts, 18,087 positions and 19 off-axis controls.");
  }
  assert.equal(new Set(seats.map((s) => s.site)).size, 14);
  assert.equal(seats.filter((s) => s.inlay).length, 12);
  for (const s of seats) {
    const k = "ez.RH.case.joint." + s.site.toLowerCase() + ".";
    assert.equal(engine.get(k + "bolt").userData.catalogue, "10941AA020");
    assert.equal(
      engine.get(k + "washer").userData.catalogue,
      s.inlay ? "11034AA010" : "803010120",
    );
    assert.equal(engine.has(k + "inlay"), !s.site.startsWith("M7."));
    assert.ok(s.maxOverlapMM3 < 0.01 && s.socketGapMM > 0.22);
    assert.ok(Math.min(...Object.values(s.coreGapMM)) > 0);
  }
}
{
  const joint = JSON.parse(fs.readFileSync("dist/case-windows.json", "utf8"));
  assert.deepEqual(
    joint.bays.map((b) => b.cylinder),
    [1, 2, 3, 4, 5, 6],
  );
  assert.ok(
    joint.bays.every((b) => b.floorResidualMM3 === 0 && b.areaMM2 > 3300),
  );
  assert.equal(joint.seals.length, 10);
  assert.ok(joint.seals.every((s) => s.windowGapMM > 2 && !s.offBlockMM2));
  assert.equal(joint.bead.offBlockMM2, 0);
  assert.equal(joint.bead.offFlangeMM2, 0);
  assert.ok(Math.min(...Object.values(joint.windowToCoreMM)) > 4);
  const fit = JSON.parse(fs.readFileSync("dist/rod-fit.json", "utf8"));
  assert.equal(fit.audit.installedComparisons, 24);
  assert.equal(fit.audit.overlaps.length, 0);
  assert.equal(fit.audit.movingContacts, 0);
  const mid = Object.values(fit.midpoints);
  assert.equal(mid.length, 12);
  assert.ok(mid.every((m) => !m.seated.length));
  for (const stage of fit.stages) {
    for (const n of stage.pair) {
      const outcomes = stage.atMid[n];
      assert.equal(outcomes.filter((a) => a.length === 0).length, 1);
      assert.equal(
        outcomes.flat()[0],
        n % 2 ? "case06.LH.casting" : "case06.RH.casting",
      );
    }
  }
}
const switchTrial = JSON.parse(
  fs.readFileSync("dist/switch-grid.json", "utf8"),
);
assert.equal(switchTrial.length, 119);
assert.equal(
  new Set(switchTrial.map((p) => [p.aft, p.height, p.outboard].join("/"))).size,
  119,
);
assert.equal(switchTrial[0].blocked, 0);
assert.deepEqual([...switchTrial[0].switch, ...switchTrial[0].plug], []);
assert.equal(switchTrial[1].blocked, 161);
assert.ok(switchTrial.slice(1).every((p) => p.blocked > 0 && p.blocked <= 161));
assert.equal(
  switchTrial.reduce((sum, p) => sum + p.blocked, 0),
  15087,
);
const photograph = switchTrial.find(
  (p) => p.aft === 20 && p.height === 62 && p.outboard === 0,
);
assert.deepEqual(photograph.switch, ["ez.RH.crankcase", "ez.centre.upper.pan.flange"]);
assert.equal(photograph.blocked, 83);
const chainBolts = JSON.parse(fs.readFileSync("dist/chain-bolts.json", "utf8"));
assert.equal(chainBolts.length, 39);
for (const [i, row] of chainBolts.entries()) {
  const b = engine.get("ez.centre.cover.screw." + row.id + ".hex").userData;
  assert.equal(b.sequence, i + 1);
  assert.equal(b.driveType, i === 0 ? "external" : "socket");
  assert.equal(b.lengthMM, row.length);
}
assert.equal(
  engine.get("ez.centre.chain.case.seal").material.userData.ezSurface,
  "RTV",
);
const access = JSON.parse(fs.readFileSync("dist/access06.json", "utf8"));
for (const [name, count, minimum, cover] of [
  ["filter", 601, 2.55, 129],
  ["switch", 794, 2, 213],
]) {
  const run = access[name];
  assert.equal(run.poses.length, count);
  assert.equal(run.stops[3], count - 1);
  assert.equal(run.coverHitMM, cover);
  assert.ok(run.poses.every((p) => p[3] >= minimum && p[4]));
  assert.ok(run.poses.at(-1)[1] <= -300);
}

const fitTools = JSON.parse(fs.readFileSync("dist/switch-tools.json", "utf8"));
for (const key of ["special", "deep"]) {
  const samples = fitTools[key].samples;
  assert.equal(samples.length, 161);
  assert.ok(samples.every((p) => !p.hits.length && p.gap >= 0.5));
}
assert.equal(fitTools.coupled.length, access.switch.poses.length);
assert.equal(Math.min(...fitTools.coupled.map((p) => p[0])), 0.5);
const finishRows = fs
  .readFileSync("dist/materials.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1);
// Include the case, drive, crank and valvetrain finishes.
assert.equal(finishRows.length, 239);
assert.equal(
  finishRows.filter((r) => r.startsWith("ez36-internals,")).length,
  10,
);
assert.equal(new Set(finishRows.map((line) => line.split(",")[0])).size, 22);
console.log(
  "Materials ·",
  checkedGeometries.size,
  "mapped geometries,",
  texturedTriangles,
  "triangles with nonzero UV area.",
);
const roll = JSON.parse(fs.readFileSync("dist/engine-roll.json"));
for (const [name, records] of Object.entries(roll)) {
  assert.equal(records.length, 7);
  assert.equal(records[3].mm, engineFit[name].mm);
  for (const [i, row] of records.entries()) {
    assert.equal(row.degrees, i - 3);
    assert.ok(engine.has(row.engine) && row.mm > 0);
    const [a, b] = row.localMM.map((x) => new Vector3(...x));
    assert.ok(Math.abs(a.distanceTo(b) - row.mm) < 0.001);
  }
}
const moving = JSON.parse(fs.readFileSync("dist/engine-motion.json"));
const supports = JSON.parse(fs.readFileSync("dist/engine-mounts.json"));
const samples = fs
  .readFileSync("dist/engine-motion.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1)
  .map((x) => x.split(","));
assert.equal(samples.length, 3640);
assert.equal(new Set(samples.map((r) => r.slice(0, 4).join())).size, 3640);
assert.equal(moving.contactPoses, 0);
assert.equal(moving.closest.mm, Math.min(...samples.map((r) => +r[4])));
assert.deepEqual(moving.crankMM, supports.crankMM);
assert.deepEqual(
  supports.motion
    .filter((x) => x.armEars.contacts.length)
    .map((x) => x.degrees),
  [-3, 3],
);
for (const sample of samples) {
  assert.ok(
    engine.has(sample[5]) &&
      +sample[4] > 0 &&
      +sample[7] > 0 &&
      +sample[8] > 0 &&
      !sample[15],
  );
  const p = sample.slice(9, 15).map(Number);
  assert.ok(
    Math.abs(
      Math.hypot(...p.slice(0, 3).map((v, i) => v - p[i + 3])) - sample[4],
    ) < 0.001,
  );
}
for (const [i, r] of moving.rolls.entries()) {
  assert.equal(r.poses, 520);
  assert.equal(r.degrees, i - 3);
  assert.equal(r.shifts.length, 6);
  for (const s of r.shifts)
    assert.ok(s.abs.mm > 0 && s.abs.contacts.length === 0);
  assert.equal(r.clamp.engine, "ez.RH.loom.clamp.1");
  assert.equal(r.clamp.fixed, "abs.RR.brake.pipe");
  assert.equal(r.clamp.mm, supports.motion[i].clamp.mm);
  assert.equal(r.abs.mm, roll.abs[i].mm);
}
assert.equal(supports.checks.length, 10);
assert.ok(Math.abs(supports.checks.at(-1).differenceMM + 15.1385) < 0.01);
console.log(
  "Mount survey · 10 spans, 3,640 coupled states and two flagged crank-axis angles confirmed.",
);

// Phase 06 · crank, rods and pistons. Separate asset, never part of the 1,192 exterior.
const { crankKinematics } = await import("../crank.mjs");
const crankRef = JSON.parse(fs.readFileSync("crank-reference.json", "utf8"));
const kin = crankKinematics(crankRef);
{
  const { locationFor } = await import("../resume.mjs");
  const pose = { cylinder: 4, scope: "boltB", sample: 613 };
  assert.equal(locationFor("install", pose).href,
    "?case=install&cylinder=4&scope=boltB&sample=613#engine-crank");
  assert.equal(locationFor("main", "ezi.main.7.RH").href,
    "?case=shells&tray=1&main=7&bank=RH#engine-crank");
  assert.equal(locationFor("rod", "p6").href, "?journal=p6&rods=1#engine-crank");
  assert.equal(locationFor("sheet", "m7").href, "?journal=m7&sheet=1#engine-crank");
  for (const [kind, value] of [
    ["main", "ezi.main.0.LH"], ["rod", "m1"], ["sheet", "p7"],
    ["rod", "p1&case=install"], ["sheet", ["p1"]], ["unknown", "p4"],
  ]) assert.equal(locationFor(kind, value), null);
  for (const override of [
    { sample: -1 }, { sample: 761 }, { sample: 0.5 }, { sample: "3" },
    { cylinder: 0 }, { cylinder: 7 }, { scope: "constructor" },
    { scope: "seat", sample: 501 }, { scope: "guide", sample: 718 },
  ]) assert.equal(locationFor("install", { ...pose, ...override }), null);
}
{
  const caps = JSON.parse(fs.readFileSync("dist/cap-travel.json"));
  const bolts = JSON.parse(fs.readFileSync("dist/rod-bolts.json"));
  const { idsFor } = await import("../rod-practice.mjs");
  assert.equal(bolts.samples, 9132);
  assert.equal(bolts.faults, 36);
  assert.equal(bolts.path.length, 761);
  assert.equal(new Set(bolts.stations.map(s=>s.id)).size, 12);
  assert.deepEqual(bolts.path[bolts.turn], [40,0]);
  assert.deepEqual(bolts.path[478], [28.2,0]);
  assert.deepEqual(bolts.path[613], [14.7,0]);
  assert.deepEqual(bolts.path.at(-1), [0,0]);
  for (const [i,row] of bolts.stations.entries()) {
    const n=Math.floor(i/2)+1, ids=idsFor(n), cap=caps.stations[n-1];
    assert.equal(row.cylinder,n);
    assert.equal(row.id, i%2 ? ids.B : ids.A);
    assert.equal(row.id, ids[row.role]);
    assert.equal(row.peer,i%2 ? ids.A : ids.B);
    assert.equal(inner.get(row.id).userData.body, "rod."+n);
    assert.ok(row.axis.length===3 && row.axis.every((x,j)=>x===cap.axis[j]));
    assert.equal(row.crankDeg,cap.crankDeg);
    assert.equal(row.gaps.length,bolts.path.length);
    assert.ok(row.gaps.every(([c,w])=>c>6.54 && w>2.54));
    assert.deepEqual(row.radialMM,[.33,.06]);
    assert.equal(row.tipToBottomMM,.6);
    const v=row.seat.map((x,k)=>x-cap.origin[k]);
    assert.ok(Math.abs(v.reduce((sum,x,j)=>sum+x*row.axis[j],0)-13.5)<.00001);
    assert.ok(Math.abs(Math.hypot(...v)-Math.hypot(33.6,13.5))<.00001);
    assert.deepEqual(row.faults,[ids.cap,ids.rod,ids.cap]);
    if ((n%2===1)===(row.role==="A")) {
      assert.equal(row.straightHit.offset,n===2?80.75:92.25);
      assert.equal(row.straightHit.part,n%2?"ez.LH.crankcase":"ez.RH.crankcase");
    } else assert.equal(row.straightHit,null);
  }
  const inspection = JSON.parse(fs.readFileSync("dist/chain-lands.json"));
  assert.ok(inspection.baselineMissingMM2 > 7800 && inspection.missingMM2 < .001);
  assert.equal(inspection.openings.length, 6);
  assert.equal(inspection.waterPump.holesMM2.length,6);
  assert.ok(inspection.waterPump.portMM2>1100);
  assert.deepEqual(inspection.landChecks.map(s=>s.part).sort(),
    lands.map(o=>o.userData.occurrence).sort());
  assert.equal(caps.samples, 3006);
  assert.equal(caps.contacts, 0);
  assert.equal(caps.path.length, 501);
  assert.equal(caps.stations.length, 6);
  assert.deepEqual(caps.path[caps.turn], [35,0]);
  assert.deepEqual(caps.path.at(-1), [0,0]);
  for (const s of caps.stations) {
    assert.equal(s.gaps.length, caps.path.length);
    const k=kin.state(s.crankDeg)[s.cylinder-1];
    assert.ok(Math.hypot(...s.origin.map((x,j)=>x-k.pin[j]))<.0001);
    assert.ok(Math.abs(Math.hypot(...s.axis)-1)<.00001);
    assert.ok(s.axis[2]<0 && s.axis[1]===0);
    assert.equal(s.parts.length,2);
    for(const id of s.parts) {
      assert.ok(id.endsWith(".cap"));
      assert.equal(inner.get(id).userData.body, "rod."+s.cylinder);
    }
    for (const [j,min] of [4.09,.099,.017].entries()){
      const gap = Math.min(...s.gaps.map(row=>row[j]));
      assert.ok(gap>min && gap===s.gaps[s.minima[j]][j]);
    }
    assert.ok(s.blocker[1].endsWith(".crankcase"));
    assert.equal(s.earlyTurn[1],"ezi.crank.pin."+s.cylinder);
  }
}
{
  const { extractionPose } = await import("../extraction.mjs");
  const { openRing, neutralGap } = await import("../insertion.mjs");
  const a = JSON.parse(fs.readFileSync("dist/insertion.json"));
  const pack = JSON.parse(fs.readFileSync("dist/pistons.json"));
  assert.deepEqual(a.stations.map(s=>s.cylinder), [1,2,3,4,5,6]);
  assert.equal(a.samples, 4302);
  assert.equal(a.contacts, 0);
  assert.equal(a.hardware, 45);
  assert.ok(fs.statSync("dist/tools/398744300.glb").size > 100000);
  const distance = (p,q)=>Math.hypot(...p.map((x,j)=>x-q[j]));
  for (const s of a.stations) {
    const n = s.cylinder;
    assert.deepEqual(s.previous,Array.from({length:n-1},(_,j)=>j+1));
    assert.equal(s.faultHits.length,3);
    assert.equal(s.distancesMM.length,717);
    const min = j=>Math.min(...s.distancesMM.map(v=>v[j]));
    assert.equal(min(0),s.distancesMM[s.linerMin][0]);
    assert.ok(min(0)>2.69 && min(0)<2.71 && s.pinBeforeTurnMM>46.8);
    assert.ok(min(1)>.017 && min(1)<.018 && s.pinMin===716);
    let last;
    for (let i=0;i<717;i++) {
      const p=extractionPose(a,kin,s,i);
      if (last) {
        assert.ok(distance(p.wrist,last.wrist)<1 && distance(p.big,last.big)<1);
        if (i<=a.engage) assert.equal(p.crank,last.crank);
      }
      if (i===716) {
        const k=kin.state(p.crank)[n-1];
        assert.ok(distance(k.pin,p.big)<1e-5 && distance(k.wrist,p.wrist)<1e-5);
      }
      last=p;
    }
    for (const [j,key] of a.ringKeys.entries()) {
      const meta=pack.stations[n-1].rings[key], source=inner.get(meta.id).geometry;
      const [free,r]=a.ringParams[key], copy=source.clone();
      let before=free;
      for (const row of a.openingMM) {
        assert.ok(row[j]>=0 && row[j]<=before && before-row[j]<.016);
        before=row[j];
      }
      assert.equal(a.openingMM[0][j],free);
      assert.equal(a.openingMM[504][j],0);
      const pos=source.attributes.position;
      const original=pos.array.slice();
      for (const extra of [free,a.openingMM[420][j],0]) {
        openRing(source,copy,meta.deg,r,extra);
        const out=copy.attributes.position;
        for (let k=0;k<pos.count;k++) {
          const radius=p=>Math.hypot(p.getY(k),p.getZ(k))*1000;
          assert.ok(Math.abs(radius(out)-radius(pos)-extra)<1e-5);
          assert.equal(pos.getX(k),out.getX(k));
          if (extra===0) continue;
          const angle=Math.atan2(out.getY(k),-out.getZ(k))-meta.deg*Math.PI/180;
          assert.ok(Math.cos(angle)<=Math.cos(Math.PI*extra/(r+extra))+1e-6);
        }
        const gap=neutralGap(meta.gapMM,r,extra);
        assert.ok(extra?gap>meta.gapMM:Math.abs(gap-meta.gapMM)<1e-6);
      }
      assert.deepEqual(pos.array,original);
      assert.deepEqual(copy.attributes.position.array,original);
    }
  }
}
{
  const { extractionPose, leavesWithCap } = await import("../extraction.mjs");
  const audit = JSON.parse(fs.readFileSync("dist/extraction.json"));
  const cuts = JSON.parse(fs.readFileSync("dist/extraction-sections.json"));
  assert.deepEqual(
    audit.stations.map((s) => s.cylinder),
    [1, 4, 2, 5, 3, 6],
  );
  assert.equal(audit.contacts, 0);
  assert.equal(audit.jointHardware, 45);
  assert.equal(audit.caseMeshes, 12);
  assert.equal(audit.installedMeshes, 12);
  assert.equal(audit.samples, 4008);
  let samples = 0;
  const distance = (a, b) => Math.hypot(...a.map((x, i) => x - b[i]));
  for (const s of audit.stations) {
    const n = s.cylinder,
      c = kin.cylinders[n - 1];
    assert.equal(c.bank, s.bank);
    assert.equal(s.samples, s.preRoll.length + audit.path.length);
    assert.equal(s.controls[0], "ezi.crank.pin." + n);
    assert.equal(
      s.controls[1],
      "ez." + c.bank + ".cylinder.liner." + Math.ceil(n / 2),
    );
    assert.equal(s.preRoll.length, n > 3 ? 180 : 0);
    assert.equal(s.rodToLinerMM.length, s.samples);
    assert.equal(s.closestLinerMM, Math.min(...s.rodToLinerMM));
    assert.equal(
      s.rodToLinerMM[s.closestSample + s.preRoll.length],
      s.closestLinerMM,
    );
    assert.ok(
      Math.abs(distance(...s.witnessesMM) - s.closestLinerMM) < 0.00001,
    );
    assert.ok(s.closestLinerMM >= s.alignedRadialMM && s.alignedRadialMM > 0);
    assert.ok(s.deckExitMM > 0 && s.rodErrorMM < 0.0001);
    const keys = [...inner.keys()].filter((id) =>
      id.startsWith("ezi.cyl." + n + "."),
    );
    assert.equal(keys.filter(leavesWithCap).length, 4);
    assert.equal(keys.filter((k) => !leavesWithCap(k)).length, 19);
    assert.equal(cuts[n].length, 2);
    for (const [i, cut] of cuts[n].entries()) {
      assert.ok(Math.abs(cut.y - c.y - i * 16) < 0.0001);
      assert.equal(Object.keys(cut.faces).length, 3);
      for (const face of Object.values(cut.faces)) {
        assert.equal(face.indices.length % 3, 0);
        assert.ok(
          face.indices.length &&
            face.indices.every((i) => i >= 0 && i < face.points.length),
        );
      }
    }
    let prev;
    for (let i = -s.preRoll.length; i < audit.path.length; i++) {
      const p = extractionPose(audit, kin, s, i),
        a = (p.rodDeg * Math.PI) / 180,
        l = kin.values.rodLengthMM;
      const q = [
        p.big[0] + l * Math.cos(a),
        p.big[1],
        p.big[2] - l * Math.sin(a),
      ];
      assert.ok(distance(p.wrist, q) < 1e-6);
      assert.ok(Math.abs(p.wrist[1] - c.y) < 0.0001 && p.wrist[2] === 0);
      if (i <= 0) {
        const k = kin.state(p.crank)[n - 1];
        assert.ok(
          distance(k.pin, p.big) < 1e-5 && distance(k.wrist, p.wrist) < 1e-5,
        );
      }
      if (i >= audit.aligned) assert.ok(Math.abs(p.big[2]) < 0.0001);
      if (s.keys[i]) {
        assert.ok(distance(p.big, s.keys[i].bigEndMM) < 0.00001);
        assert.ok(Math.abs(p.crank - s.keys[i].crankDeg) < 0.00001);
      }
      if (prev) {
        assert.ok(
          distance(prev.big, p.big) < 1 && distance(prev.wrist, p.wrist) < 1,
        );
        assert.ok(Math.abs(((p.crank - prev.crank + 540) % 360) - 180) < 0.501);
      }
      prev = p;
      samples++;
    }
    if (n > 3) {
      const first = audit.stations.find((r) => r.cylinder === s.first);
      const at = extractionPose(audit, kin, s, -s.preRoll.length);
      assert.equal(first.keys[audit.path.length - 1].crankDeg, at.crank);
    }
  }
  assert.equal(samples, audit.samples);
  console.log(
    "Piston removal · 4,008 poses, six passage checks, 36 cut faces and twelve controls.",
  );
}
{
  // Independent ME(H6DO)-2 reference. Companion pistons also reach
  // TDC, so check compression, power and both sets of valves as well.
  const expected = [1, 6, 3, 2, 5, 4];
  const layout = JSON.parse(fs.readFileSync("dist/valvetrain.json"));
  assert.deepEqual(layout.firing, expected);
  assert.deepEqual(kin.values.firingOrder, expected);
  const cams = valvePose(layout);
  for (let i = 0; i <= 6; i++) {
    const t = i * 120,
      n = expected[i % 6],
      piston = kin.state(t)[n - 1];
    assert.equal(piston.bank, n % 2 ? "RH" : "LH");
    assert.ok(Math.abs(piston.travelMM) < 1e-6);
    assert.equal(kin.stroke(n, t - 1), "Compression");
    assert.equal(kin.stroke(n, t), "Power");
    cams.update(t, 0, 0);
    assert.deepEqual(
      cams.lifts.filter((_, j) => layout.valves[j].n === n),
      [0, 0, 0, 0],
    );
    const companion = expected[(i + 3) % 6];
    assert.equal(kin.stroke(companion, t), "Intake");
    assert.ok(Math.abs(kin.state(t)[companion - 1].travelMM) < 1e-6);
  }
}
{
  const test = JSON.parse(fs.readFileSync("dist/main-shells.json"));
  assert.equal(new Set(test.stations.map((s) => s.id)).size, 14);
  assert.equal(test.endDeg, 180);
  assert.equal(test.stepDeg, 0.5);
  let sampleCount = 0;
  for (const s of test.stations) {
    const part = inner.get(s.id);
    assert.equal(s.id, "ezi.main." + s.main + "." + s.bank);
    assert.equal(s.item, s.main === 7 ? 17 : s.main % 2 ? 15 : 16);
    assert.equal(part.userData.shellType, s.item);
    assert.equal(part.userData.station, s.main);
    assert.ok(part.material.map && part.material.normalMap);
    assert.equal(s.groove, s.main % 2 === 1);
    assert.equal(s.flanges, s.main === 7 ? 2 : 0);
    assert.equal(s.ports.length, 2);
    assert.equal(
      s.ports.filter((p) => p.pressureOverlapMM3 > 0).length,
      s.bank === "LH" ? 1 : 0,
    );
    const sector = seats.get("seat." + s.id);
    assert.equal(sector.userData.parentPart, s.installedSeat);
    assert.ok(section.has(s.seat) && engine.has(s.installedSeat));
    assert.equal(seats.has("feed." + s.id), s.bank === "LH");
    assert.ok(s.seatGapMM > 0 && s.seatGapMM < 0.05);
    assert.equal(s.contacts, 0);
    assert.ok(s.reverseOverlapMM3 > 6);
    assert.ok(s.liningRangeMM[0] >= 1.9997 && s.liningRangeMM[1] < 2.0001);
    if (s.bank === "LH") assert.ok(s.feedProbeGapMM > 0.7);
    else assert.equal(s.feedProbeGapMM, null);
    assert.equal(s.samples, 361);
    sampleCount += s.samples;
    // Both banks map their own lip to the right edge. The split faces
    // rotate upwards while the case stays below the split.
    assert.equal(s.lipZ, s.bank === "LH" ? 1 : -1);
    const axis = new Vector3(0, 0, 1);
    const lip = new Vector3(0, s.lipZ, 0).applyAxisAngle(
      axis, (-s.lipZ * Math.PI) / 2,
    );
    assert.ok(lip.x > 0.999);
    assert.ok(lip.applyAxisAngle(axis, Math.PI / 2).y > 0.999);
  }
  assert.equal(sampleCount, 5054);
  await import("./test-shell-practice.mjs");
  (await import("./test-rod-practice.mjs")).checkRodPractice(inner);
  (await import("./test-journal-file.mjs")).checkJournalFile(inner);
  console.log("Main bearings · 14 indexed shells and 5,054 roll positions.");
}
{
  const { liftGroups, liftPose, placeLift } = await import("../crank-lift.mjs");
  const report = JSON.parse(fs.readFileSync("dist/crank-lift.json"));
  const groups = liftGroups(report);
  assert.equal(groups.size, 84);
  {
    const { assemblyPose, assemblyVisible } = await import("../crank-assembly.mjs");
    const fit = JSON.parse(fs.readFileSync("dist/crank-assembly.json"));
    assert.equal(fit.shells.length, 14);
    for (const shell of fit.shells) {
      const src = report.shells.find(s => s.id === shell.id);
      assert.equal(src.journal, shell.journal);
      assert.equal(src.meshGapMM, shell.gapMM);
    }
    assert.equal(fit.controls.overlapMM3.length,14);
    assert.ok(fit.controls.overlapMM3.every(v => v > 0.001));
    assert.ok(fit.controls.sealOverlapMM3 > 0.001);
    const rear = fit.stages.seal;
    assert.ok(rear.peakPairOverlapMM3 < 0.001);
    for (const [name,bank] of [["shaft","LH"],["case","RH"]]) {
      const stage = fit.stages[name];
      assert.equal(stage.surfaceHits,0);
      assert.ok(stage.web.gapMM > 0);
      assert.equal(groups.get(stage.web.web), "shaft");
      assert.equal(groups.get(stage.web.target), name === "case" ? "case" : "fixed");
      assert.equal(rear.firstContactRemainingMM["seam."+bank+".rear.main.housing"],9.5);
    }
    assert.equal(rear.firstContactRemainingMM["ez.centre.crank.outlet"],9.25);
    assert.equal(assemblyPose(fit,"unknown",null).stage,"shaft");
    assert.equal(assemblyPose(fit,"case",-1).travel,0);
    assert.equal(assemblyPose(fit,"seal",90).remaining,0);
    const axis = new Vector3(0,0,1);
    let poses = 0;
    for (const [name,count] of [["shaft",56],["case",83],["seal",84]]) {
      const stage=fit.stages[name];
      assert.equal((stage.samples-1)*fit.stepMM,stage.endMM);
      for (let i=0;i<stage.samples;i++) {
        const pose=assemblyPose(fit,name,i*fit.stepMM);
        let visible=0;
        for(const group of groups.values()){
          if(!assemblyVisible(group,pose))continue;
          visible++;
          const p=new Vector3();
          placeLift(p,group,pose);
          p.applyAxisAngle(axis,-Math.PI/2).multiplyScalar(1000);
          const remaining=group===name?stage.endMM-i*fit.stepMM:0;
          const target=group==="seal"?new Vector3(0,0,-remaining):new Vector3(0,remaining,0);
          assert.ok(p.distanceTo(target)<1e-8);
        }
        assert.equal(visible,count);
        poses++;
      }
    }
    assert.equal(poses,1619);
    console.log("Crank installation · 1,619 positions, 14 shells, closed seal and 15 displaced controls.");
    {
      const { sealToolPose } = await import("../seal-tools.mjs");
      const tools = JSON.parse(fs.readFileSync("dist/seal-tools.json"));
      const model = JSON.parse(fs.readFileSync("dist/seal-tool-meshes.json"));
      const rear = JSON.parse(fs.readFileSync("dist/rear-joint.json"));
      assert.deepEqual(Object.keys(model.full).sort(), ["bolt0","bolt4","driver","guide"]);
      assert.equal(Object.keys(model.section).length, 10);
      for (const [i, index] of tools.driveHoles.entries()) {
        const ref = rear.driveHoles[index];
        const [x,z] = tools.seatAxes[i];
        assert.ok(Math.hypot(x-ref.xMM,z-ref.zMM)<.001);
        assert.ok(engine.has("ez.centre.drive.plate."+index+".hex"));
      }
      for (const data of [model.full,model.section]) {
        for (const {xyz,indices} of Object.values(data)) {
          assert.ok(xyz.length>0 && xyz.length%3===0 && xyz.every(Number.isInteger));
          assert.ok(indices.length>0 && indices.length%3===0);
          assert.ok(indices.every(i=>i>=0 && i<xyz.length/3));
        }
      }
      assert.equal(tools.guidePoses+tools.driverPoses,354);
      for (let i=0;i<177;i++) {
        const t=i*.25;
        const guide=sealToolPose("guide",t);
        assert.equal(guide.guide,Math.max(0,24-t));
        assert.equal(guide.bolt,44-t);
        assert.equal(guide.driver,null);
        assert.equal(guide.seal,null);
        const seat=assemblyPose(fit,"seal",t);
        for (const view of ["driver","section","lip"]) {
          const p=sealToolPose(view,t);
          assert.equal(p.guide,0);
          assert.equal(p.bolt,0);
          assert.equal(p.seal,seat.seal);
          assert.equal(p.driver,seat.seal);
          assert.equal(p.section,view!=="driver");
        }
      }
      assert.equal(sealToolPose("unknown",0).name,"bare");
      assert.equal(sealToolPose("driver",88).driver,0);
      assert.equal(sealToolPose("guide",-1).guide,24);
      assert.ok(tools.peakMM3<.001);
      assert.equal(Object.keys(tools.negativeMM3).length,4);
      assert.ok(Object.values(tools.negativeMM3).every(n=>n>.01));
      for(const k of ["driverToGuide","driverToCasting","driverToOutlet",
          "boltToOutlet","sealToGuide","driverToBolt","sealToBolt"])
        assert.ok(tools.minimaMM[k]>.005);
      assert.ok(tools.minimaMM.guideToOutlet<.001 && tools.minimaMM.boltToGuide<.001);
      console.log("Seal tools · 354 sample poses, 2 opposed locations, 4 displaced controls.");
    }
  }
  assert.equal(report.shells.length, 14);
  const meshes = new Map([...inner, ...engine, ...section, ...seam]);
  for (const [id, group] of groups) {
    const part = meshes.get(id);
    assert.ok(part, id);
    if (id.startsWith("case06.") || id.startsWith("ezi.main."))
      assert.equal(group, id.includes(".RH") ? "case" : "fixed");
    if (part.userData.body === "crank") assert.equal(group, "shaft");
  }
  for (const end of ["outlet", "snout"])
    assert.equal(groups.get("ez.centre.crank." + end), "shaft");
  for (const s of report.shells) {
    assert.equal(s.id, "ezi.main." + s.station + "." + s.bank);
    assert.equal(s.station, inner.get(s.journal).userData.station);
    assert.equal(groups.get(s.id), s.bank === "LH" ? "fixed" : "case");
    assert.ok(s.meshGapMM > 0 && s.meshGapMM < 0.1);
  }
  const { stages } = report;
  assert.ok(stages.case.sealOverlapMM3 < 0.001);
  assert.ok(stages.seal.peakOverlapMM3 < 0.001);
  assert.equal(stages.shaft.surfaceHits, 0);
  assert.equal(stages.seal.axialGapMM, 32);
  assert.equal(stages.shaft.splitPlaneBoundMM, 43.5);
  assert.ok(report.wrongOrder.sealInPlaceOverlapMM3 > 50);
  assert.equal(liftPose(report, "shaft", -1).distance, 0);
  assert.equal(liftPose(report, "seal", 999).distance, 44);
  assert.equal(liftPose(report, "case", 10.26).distance, 10.25);
  const bench = new Vector3(0, 0, 1);
  let samples = 0;
  for (const stage of ["case", "seal", "shaft"]) {
    const { endMM, samples: count } = stages[stage];
    assert.equal((count - 1) * report.stepMM, endMM);
    for (let i = 0; i < count; i++) {
      const d = i * report.stepMM;
      const pose = liftPose(report, stage, d);
      for (const [group, up, aft] of [
        ["fixed", 0, 0],
        ["case", stage === "case" ? d : 240, 0],
        ["seal", 0, stage === "case" ? 0 : stage === "seal" ? d : 44],
        ["shaft", stage === "shaft" ? d : 0, 0],
      ]) {
        const p = new Vector3();
        placeLift(p, group, pose);
        p.applyAxisAngle(bench, -Math.PI / 2).multiplyScalar(1000);
        assert.ok(p.distanceTo(new Vector3(0, up, -aft)) < 1e-8);
      }
      samples++;
    }
  }
  assert.equal(samples, 1619);
  console.log("Crank lift · 84 parts, 14 shells and 1,619 bench positions.");
}
for (const [id, m] of inner) {
  const d = m.userData;
  assert.ok(
    id.startsWith("ezi.") && d.phase06 && d.body && d.part && d.feature,
  );
  assert.ok(["A", "D", "S", "E"].includes(d.confidence) && d.basis, id);
  assert.ok(!engine.has(id));
}
const body = (n) => [...inner.values()].filter((m) => m.userData.body === n);
assert.equal(body("crank").length, 27);
assert.equal(body("mains").length, 14);
for (let n = 1; n <= 6; n++) {
  assert.equal(body("rod." + n).length, 9);
  assert.equal(body("piston." + n).length, 14);
}
// Factory diameters and stations measured from the exported geometry.
for (let j = 1; j <= 7; j++) {
  const b = bounds(inner.get("ezi.crank.journal." + j)),
    s = b.getSize(new Vector3());
  close(Math.round(s.x * 1e4) / 10, 64);
  close(Math.round(-b.getCenter(new Vector3()).z * 1e5) / 100, (j - 4) * 49.2);
}
const st0 = kin.state(0);
for (const c of kin.cylinders) {
  const pin = bounds(inner.get("ezi.crank.pin." + c.n)),
    centre = pin.getCenter(new Vector3()).multiplyScalar(1000),
    [x, y, z] = st0[c.n - 1].pin;
  assert.ok(Math.hypot(centre.x - x, centre.y - z, -centre.z - y) < 0.05, c.n);
  close(Math.round(pin.getSize(new Vector3()).y * 1e4) / 10, 52);
  // Piston at the kinematic wrist pin at cycle 0.
  const p = inner.get("ezi.cyl." + c.n + ".piston");
  const w = st0[c.n - 1].wrist;
  assert.ok(
    p.position.distanceTo(
      new Vector3(w[0], w[2], -w[1]).multiplyScalar(0.001),
    ) < 1e-6,
  );
}
// Python sweep and JavaScript kinematics agree row by row.
const sweep = fs
  .readFileSync("dist/crank-sweep.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1)
  .map((r) => r.split(","));
assert.equal(sweep.length, 721 * 6);
for (const r of sweep) {
  const s = kin.state(+r[0])[+r[1] - 1];
  assert.ok(Math.abs(s.travelMM - +r[3]) < 1e-3, r.join());
  assert.ok(
    Math.abs(s.wrist[0] - +r[4]) < 1e-3 && Math.abs(s.pin[2] - +r[9]) < 1e-3,
  );
  assert.ok(Math.abs(s.rodAngleDeg - +r[10]) < 1e-3, r.join());
  assert.ok(+r[11] < 1e-3 && +r[12] < 1e-3 && +r[13] >= 0.5 - 1e-6);
}
const crank = JSON.parse(fs.readFileSync("dist/crank-report.json"));
assert.equal(crank.meshes, 179);
assert.equal(crank.crankAxis.offAxisMM, 0);
assert.equal(crank.interference.pairsWithContact, 0);
assert.deepEqual(crank.kinematics.sharedTDCPairs, [
  [1, 2],
  [3, 4],
  [5, 6],
]);
assert.deepEqual(crank.kinematics.firingTDCDeg, {
  1: 0,
  6: 120,
  3: 240,
  2: 360,
  5: 480,
  4: 600,
});
for (const n of ["1", "2", "3", "4", "5", "6"]) {
  assert.equal(crank.deadCentres[n].strokeMM, 91);
  assert.ok(Math.abs(crank.installed.linerAxes[n].deltaMM) < 0.001);
  assert.equal(crank.linerWall.linerBottomMM[n], 78);
  assert.ok(crank.linerWall.needsBottomAtLeastMM[n] < 85);
  const c = kin.cylinders[n - 1],
    ext = engine.get("ez." + c.bank + ".cylinder.liner." + Math.ceil(n / 2));
  const ctr = bounds(ext).getCenter(new Vector3());
  assert.ok(
    Math.abs(-1000 * ctr.z - c.y) < 0.001 &&
      Math.abs(Math.abs(c.y - c.phase05Y) - 15.6) < 0.001,
  );
}
for (const f of crank.interference.history)
  assert.ok(fs.existsSync(f.split(":")[0]), f);
console.log(
  "Phase 06 · 179 internal meshes, 7 mains, 6 stations, 4,326 kinematic rows and 0 contacts in 180 frames.",
);
const caseFit = JSON.parse(fs.readFileSync("dist/case-fit.json"));
assert.equal(caseFit.installedMeshes, 1284);
assert.deepEqual(caseFit.installedContacts, []);
assert.deepEqual(
  caseFit.shaftJoints.map((j) => j.planeMM),
  [-214, 177],
);
assert.ok(
  Object.values(crank.installed.overlapsAtZero).every((v) => v.length === 0),
);
assert.equal(kin.values.thrust, 7);
for (let i = 1; i <= 7; i++)
  for (const bank of ["LH", "RH"]) {
    const shell = inner.get("ezi.main." + i + "." + bank);
    close(1000 * bounds(shell).getSize(new Vector3()).y, i === 7 ? 75.4 : 69.131071);
  }
assert.equal(caseFit.states, 360);
assert.deepEqual(caseFit.collisions, []);
for (const c of kin.cylinders) {
  const liner = section.get("case06." + c.bank + ".liner." + c.n);
  const b = bounds(liner),
    row = caseFit.liners.find((x) => x.cylinder === c.n);
  assert.ok(Math.abs(-1000 * b.getCenter(new Vector3()).z - c.y) < 0.001);
  assert.ok(
    Math.abs(1000 * (c.b > 0 ? b.min.x : -b.max.x) - kin.values.linerStartMM) <
      0.001,
  );
  assert.ok(
    row.errorMM < 0.001 &&
      row.boreMM === 92 &&
      Math.abs(row.newY - c.y) < 0.001,
  );
  assert.ok(b.getSize(new Vector3()).y * 1000 < 98.4);
  const pin = inner.get("ezi.crank.pin." + c.n);
  for (let cycle = 0; cycle <= 720; cycle += 3) {
    const state = kin.state(cycle)[c.n - 1],
      angle = ((cycle - kin.firing[c.n]) * Math.PI) / 180;
    const point = bounds(pin)
      .getCenter(new Vector3())
      .multiplyScalar(1000)
      .applyAxisAngle(new Vector3(0, 0, -1), (cycle * Math.PI) / 180);
    assert.ok(
      Math.hypot(
        point.x - state.pin[0],
        point.y - state.pin[2],
        -point.z - state.pin[1],
      ) < 0.001,
    );
    assert.ok(
      Math.abs(state.pin[0] - c.b * kin.values.throwMM * Math.cos(angle)) <
        0.001,
    );
  }
}
console.log(
  "Phase 06 case · six aligned axes, twelve mapped meshes, 360 crank poses.",
);

// The throttle is a separate candidate until its purge and coolant hoses fit.
{
  const t=JSON.parse(fs.readFileSync("dist/throttle-fit.json"));
  const trial=await load("throttle06",25);
  assert.ok(t.beforeIds.length===14 && t.beforeIds.every(k=>engine.has(k)&&trial.has(k)));
  assert.equal(Object.keys(t.beforeMM3).length,8);
  assert.deepEqual(t.afterMM3,{});
  assert.ok(t.installed===8442 && t.externalPairs===183);
  assert.ok(t.plateMM.length===91 && Math.min(...t.plateMM)>.13);
  assert.ok(t.probeMM3<.001 && t.offsetMM3>500 && t.boot[0]>2);
  assert.ok(t.roll.length===50 && Math.min(...t.roll.map(r=>r.gap[0]))>.38);
  for(const label of ["crank","support"]){
    const q=t.sweeps[label];
    assert.ok(q.poses===3640 && q.contactPoses===0 && q.closest.mm>0 && q.spin>0 && q.flex>0);
  }
  console.log("Throttle study · 25 parts, 91 angles, 50 rolls and 7,280 coupled poses.");
}

// Engine-side purge comparison. Keep the old hose as a fixed control.
{
  const p=await load("purge06",22);
  const t=JSON.parse(fs.readFileSync("dist/purge-fit.json"));
  const id="p08.emissions.purge.";
  assert.equal(p.get(id+"lead.0").material.name,"EZ36 / Purge YL");
  assert.equal(p.get(id+"lead.1").material.name,"EZ36 / Purge RG");
  assert.equal(Object.keys(t.beforeMM3).length,11);
  assert.ok(t.installed===8442 && t.pairs===184 && t.worstInternalMM3<.001);
  assert.ok(Object.keys(t.seatsMM).length===30 && Math.max(...Object.values(t.seatsMM))<.2);
  for(const k of ["A","B"]){
    const r=t.routes[k];
    assert.ok(r.bendMM>9 && r.overlapMM3<.001 && r.displacedMM3>5);
  }
  assert.equal(t.toolMM.length,2);
  assert.deepEqual(Object.keys(t.accessMM3.driver),[id+"vapor.hose"]);
  assert.deepEqual(t.accessMM3.withdrawal,{});
  for(const [q,name,mm] of [[t.candidate,"nipple",5.4233],[t.hose,"manifold.hose",9.1583]]){
    assert.equal(q.fixed,id+name);
    assert.equal(q.engine,"ez.centre.throttle.flange");
    assert.ok(Math.abs(q.mm-mm)<.001);
  }
  assert.ok(t.roll.length===50 && t.roll.every(r=>r.fixed[0]>11 && Math.abs(r.oldMounted-1.3322)<.001));
  assert.equal(t.roll.filter(r=>r.egrFixed[0]<=0).length,15);
  assert.ok(Math.abs(Math.min(...t.roll.map(r=>r.oldFixed[0]))-.38857)<.001);
  for(const label of ["crank","support"]){
    const w=t.wheels[label];
    assert.ok(w.poses===3640 && w.contactPoses===0 && w.closest.mm>0 && w.spin>0 && w.flex>0);
  }
  const {createHash}=await import("node:crypto");
  for(const name of ["throttle06","purge06"]){
    const hash=createHash("sha256").update(fs.readFileSync("dist/assets/"+name+".glb")).digest("hex");
    assert.equal(hash,t.wheels[name]);
  }
  console.log("Purge study · 22 parts, 30 joints, two passages, 50 rolls and 7,280 coupled poses.");
}

// Keep the two comparison takeoffs out of the installed engine until confirmed.
{
  const heatStart=texturedTriangles;
  const heat=await load("loop06",8);
  const fit=JSON.parse(fs.readFileSync("dist/preheat-fit.json"));
  const context=JSON.parse(fs.readFileSync("dist/preheat-context.json"));
  assert.ok(fit.installed===8442 && fit.parts===heat.size);
  assert.equal([...heat.keys()].filter(k=>engine.has(k)).length,2);
  assert.equal(Object.keys(fit.installedInterferencesMM3).length,2);
  assert.equal(Object.keys(fit.parentSeatsMM).length,8);
  assert.ok(Object.values(fit.parentSeatsMM).every(([a,b])=>Math.abs(a-b)<.001 && b<.01));
  assert.ok(fit.outerPairs===267 && fit.comparisonPairs===404 && fit.worstMM3<.001);
  assert.ok(Object.keys(fit.seatsMM).length===8 && Math.max(...Object.values(fit.seatsMM))<.06);
  for(const leg of ["A","C"]){
    const {branch,hose,minBendMM}=fit.routes[leg];
    assert.ok(engine.has(branch)&&heat.has(branch)&&!engine.has(hose));
    assert.equal(heat.get(hose).material.name,"EZ36 / Preheater EPDM");
    assert.ok(context["hit."+hose][1].length && fit.originalBlockageMM3[branch]>5 && minBendMM>10);
    for(const n of [1,2]){
      const j=fit.gauges[leg+n];
      assert.ok(heat.has(j.id)&&j.tipMM>.2&&j.tipMM<.3);
      assert.equal(Object.keys(j[85]).length>0,n===1);
      assert.equal(Object.keys(j[8]).length>0,leg==="C"&&n===1);
      for(const reach of [8,85])for(const k in j[reach]){
        assert.ok(k.startsWith("p08.intake.") && context[k]);
        assert.ok(context["tool."+leg+n+"."+reach+"."+k][1].length);
      }
    }
  }
  assert.ok(fit.passMM3<.001 && fit.offsetMM3>50 && fit.line.length>200);
  assert.ok(fit.local.mm>1.4 && fit.local.fixed==="p08.emissions.purge.manifold.hose");
  assert.ok(fit.roll.length===50 && fit.roll.every(r=>r.fixed[0]>2 && r.leadFixed[0]>2));
  for(const key of ["crank","support"]){
    const w=fit.wheels[key];
    assert.ok(w.poses===3640 && w.contactPoses===0 && w.closest.mm>0 && w.spin>0 && w.flex>0);
  }
  const {createHash}=await import("node:crypto");
  for(const name of ["loop06","throttle06","purge06"]){
    assert.equal(createHash("sha256").update(fs.readFileSync("dist/assets/"+name+".glb")).digest("hex"),fit.wheels[name]);
  }
  console.log("Preheater ·",texturedTriangles-heatStart,"mapped triangles, two branch bores, eight seats, four clamp gauges and 7,280 coupled poses.");
}

{
  const start=texturedTriangles, study=await load("release06",45);
  const fit=JSON.parse(fs.readFileSync("dist/release-fit.json"));
  const context=JSON.parse(packedStudy("dist/release-context.json"));
  assert.ok(fit.installed===8442 && fit.prototype===study.size && fit.staticPairs>=1120);
  for(const k of [...fit.boot,...fit.connector])assert.ok(study.has(k),k);
  assert.deepEqual(fit.colors,["BL","BW","YG","Or","LY","W"]);
  assert.deepEqual(fit.contactsMM3,{});
  const c=fit.collector;
  for(const k of [c.hose,...c.support,...c.retainer])assert.ok(study.has(k),k);
  assert.ok(c.support.length===5 && c.retainer.length===2);
  assert.equal(Object.keys(c.interfaces).length,14);
  assert.ok(Math.max(...Object.values(c.interfaces))<.10);
  assert.ok(Object.keys(c.oldMM3).length===8 && Object.values(c.oldMM3).every(t=>t>1));
  assert.ok(c.boreMM3<.001 && c.priorBoreMM3>150 && c.offsetMM3>1500 && c.rodMM3>100);
  assert.ok(c.wireMM.length===25 && Math.min(...c.wireMM)>18);
  assert.ok(c.controlMM.length===25 && c.controlMM.indexOf(0)===18 && c.overlapMM3>49);
  for(const k of ["prior.breather","clash.vent.e18","socket.B","bore.vent",c.lead])assert.ok(context[k][1].length,k);
  assert.equal(fit.paths.locked[0][3],0);
  assert.ok(c.retainer.includes(fit.paths.locked[0][4]));
  assert.ok(Object.keys(fit.seatsMM).length===40);
  for(const [pair,mm] of Object.entries(fit.seatsMM))assert.ok(mm<(pair.includes(c.hose)?.16:.09),pair);
  assert.ok(fit.clamps.A1[85][c.hose]>100);
  assert.equal(c.a1MM3.length,25);
  assert.deepEqual(c.remainingA1,{});
  assert.ok(c.a1MM3.every((v,i)=>i<12?v>1:v===0));
  for(const k of ["socket.A1","access.resonator",...c.ends])assert.ok(context[k][1].length);
  for(let i=0;i<25;i++)assert.equal(!!context["access.A1."+i],i<12);
  assert.ok(fit.plugBeforeMM3>240 && fit.sideBoreMM3<.001 && fit.originalBoreMM3>4200);
  assert.ok(fit.lockedMM3>7 && fit.tabGapMM.length===33 && Math.min(...fit.tabGapMM)>.05);
  assert.ok(fit.plateMM.length===91 && Math.min(...fit.plateMM)>.13);
  assert.ok(Object.values(fit.rigidBeadsMM3).every(v=>v>50));
  for(const [key,gauge] of Object.entries(fit.clamps)){
    assert.equal(Object.keys(gauge[8]).length,0);
    assert.equal(Object.keys(gauge[85]).length>0,key.endsWith("1"));
  }
  const blocked=mode=>fit.tools.map(t=>Object.keys(t[mode]).length>0);
  assert.deepEqual(blocked("bootOn"),[true,true,false,true]);
  assert.deepEqual(blocked("earlier"),[false,false,true,true]);
  assert.deepEqual(blocked("large"),[false,false,true,false]);
  for(const [k,n] of Object.entries({retainer:56,vent:25,plug:18,bolt0:65,bolt1:65,bolt2:65,bolt3:65,bootOffset:268,bodyOffset:278})){
    assert.ok(fit.paths[k].length===n && fit.paths[k].every(r=>r[3]>0),k);
  }
  for(const [k,n] of [["boot",29],["body",53]]){
    const last=fit.paths[k].at(-1);
    assert.ok(last[2]===n && last[3]===0 && last[4]==="p06.lines.return.hose");
    assert.ok(Object.keys(context).some(id=>id.startsWith("clash."+k+".")));
    assert.equal(fit.paths[k+"Offset"].at(-1)[2],180);
  }
  assert.ok(fit.roll.length===50 && fit.roll.every(r=>r.hood>37 && r.returnMM>11.9 && r.fixed[0]>5));
  for(const key of ["crank","support"]){
    const w=fit.wheels[key];
    assert.ok(w.poses===3640 && w.contactPoses===0 && w.closest.mm>84 && w.spin>40 && w.flex>128);
    for(const side of ["LH","RH"]){
      const p=w.partitions[side];
      assert.ok(p.poses===1820 && p.outboardFaces>0 && p.aboveMM>56.7 && p.inboardMM>40);
    }
  }
  const {createHash}=await import("node:crypto");
  for(const name of ["loop06","throttle06","purge06","release06"]){
    const path="dist/assets/"+name+".glb";
    assert.equal(createHash("sha256").update(name==="release06"?packedStudy(path):fs.readFileSync(path)).digest("hex"),fit.wheels[name]);
  }
  console.log("Throttle access ·",texturedTriangles-start,"mapped triangles, collector bolt, blow-by port, E18 clearance, E57 latch, four bolt pairs, two paths per lift and 7,280 coupled poses.");
}

{
  const {createHash}=await import("node:crypto");
  const start=texturedTriangles, unit=await load("egr06",40);
  const f=JSON.parse(fs.readFileSync("dist/egr-fit.json"));
  assert.equal(f.prototype,unit.size);
  assert.equal(f.plug.length,27);
  for(const k of f.plug)assert.ok(unit.has(k),k);
  assert.deepEqual(f.colors,["BL","YL","BOr","YR","YL","Y"]);
  assert.deepEqual(f.hits,{});
  assert.ok(f.pairs>=560 && Object.keys(f.seats).length===62 && Math.max(...Object.values(f.seats))<.16);
  assert.equal(f.clockSweep.length,91);
  assert.equal(f.clockSweep[0][0],0);
  assert.ok(f.clockSweep[f.clock][0]>4 && f.lockedAt2MM3>2);
  for(const [rows,count,min] of [[f.latch,41,.04],[f.pull,21,.08],[f.vent,25,6]])
    assert.ok(rows.length===count&&rows.every(([gap])=>gap>min));
  assert.ok(f.roll.length===50 && f.roll.every(row=>row[2]>6 && row[4]>13));
  assert.equal(f.fixedControl.filter(row=>row[2]<=0).length,11);
  for(const axis of ["crank","support"]){
    assert.equal(f.wheels[axis].poses,3640);
    assert.equal(f.wheels[axis].contactPoses,0);
  }
  for(const name of ["loop06","throttle06","purge06","release06","egr06"]){
    const p="dist/assets/"+name+".glb";
    const bytes=["release06","egr06"].includes(name)?packedStudy(p):fs.readFileSync(p);
    assert.equal(createHash("sha256").update(bytes).digest("hex"),f.wheels[name]);
  }
  console.log("E18 ·",texturedTriangles-start,"mapped triangles, 62 seats, 41 latch, 21 pull, 25 hose and 7,280 coupled poses. Fixed E4 control hits in 11/50 poses.");
}
