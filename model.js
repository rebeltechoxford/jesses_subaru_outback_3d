import guides from "./guides.json";
import { inletViewer } from "./inlet.js";
import { structureViewer } from "./structure.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import * as T from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import {
  createIcons,
  Aperture,
  BookOpen,
  Menu,
  Box,
  ScanLine,
  Tags,
  RotateCcw,
  Plus,
  Minus,
  Maximize,
  X,
  Boxes,
  ChevronRight,
} from "lucide";
const $ = (s) => document.querySelector(s),
  art = $("article"),
  side = $("aside"),
  scene = new T.Scene(),
  cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 200),
  renderer =
    globalThis.__outbackTestRenderer ??
    new T.WebGLRenderer({ alpha: true, antialias: true });
art.prepend(renderer.domElement);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const ctrl = new OrbitControls(cam, renderer.domElement),
  V = (...a) => new T.Vector3(...a),
  Y = V(0, 1, 0),
  Z = V(0, 0, 1),
  pi = Math.PI;
scene.add(new T.HemisphereLight(0xebf5ff, 0x8ca1c0, 0.55));
for (let [x, y, z, c, s] of [
  [-4, 6, 4, 0xfff6e7, 2.6],
  [4, 3, -5, 0xcce5ff, 3],
  [2, -1, 4, 0xe6efff, 0.7],
]) {
  let l = new T.DirectionalLight(c, s);
  l.position.set(x, y, z);
  scene.add(l);
}
const metal = 0xa5b1be,
  bright = 0xdbe2e7,
  iron = 0x485360,
  dark = 0x222830,
  rubber = 0x15191f,
  amber = 0xff812c,
  gold = 0xe1a144,
  red = 0xff4d37,
  blue = 0x299ef7;
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import catalog from "./parts.json";
if (renderer.isWebGLRenderer) {
  const pm = new T.PMREMGenerator(renderer),
    studio = new RoomEnvironment();
  scene.environment = pm.fromScene(studio, 0.045).texture;
  scene.environmentIntensity = 0.82;
  renderer.localClippingEnabled = true;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  pm.dispose();
  studio.dispose();
}
const grain = new Uint8Array(256 * 256);
let seed = 471;
for (let i = 0; i < grain.length; i++) {
  seed = (seed * 16807) % 2147483647;
  grain[i] = seed % 256;
}
let texture = new T.DataTexture(grain, 256, 256, T.RedFormat);
texture.wrapS = texture.wrapT = T.RepeatWrapping;
texture.repeat.set(3, 2);
texture.generateMipmaps = true;
texture.minFilter = T.LinearMipMapLinearFilter;
texture.magFilter = T.LinearFilter;
texture.needsUpdate = true;
const plastic = 0xe5dfb5,
  cap = 0xf4b82e;
function finish(c) {
  let steel = [metal, bright, iron, amber, gold].includes(c),
    polish = c == bright || c == gold;
  return new T.MeshStandardMaterial({
    color: c,
    metalness: steel ? 0.86 : 0.025,
    roughness: polish ? 0.24 : c == rubber ? 0.71 : c == metal ? 0.52 : 0.44,
    ...(renderer.isWebGLRenderer && !polish
      ? { bumpMap: texture, bumpScale: c == rubber ? 0.003 : 0.0014 }
      : {}),
    transparent: c == plastic,
    opacity: c == plastic ? 0.88 : 1,
  });
}
let id = 0,
  caseParts = [],
  mats = {},
  objects = [];
function mesh(g, p, c, n = Y) {
  let m = new T.Mesh(g, (mats[c] ??= finish(c)));
  m.position.copy(p);
  m.quaternion.setFromUnitVectors(Y, n.clone().normalize());
  m.userData.id = id;
  scene.add(m);
  objects.push(m);
  return m;
}
function rod(a, b, r, c, k = 40, r2 = r) {
  let d = b.clone().sub(a);
  return mesh(
    new T.CylinderGeometry(r2, r, d.length(), k),
    a.clone().lerp(b, 0.5),
    c,
    d,
  );
}
function cyl(x, y, z, r, h, c, n = Y, k = 48) {
  let p = V(x, y, z);
  return rod(
    p.clone().addScaledVector(n, -h / 2),
    p.clone().addScaledVector(n, h / 2),
    r,
    c,
    k,
  );
}
function ax(x, r, w, c, y = 0, z = 0, k = 48) {
  return cyl(x, y, z, r, w, c, V(1, 0, 0), k);
}
function ring(p, r, t, c, n = Z) {
  let m = mesh(new T.TorusGeometry(r, t, 12, 80), p, c);
  m.quaternion.setFromUnitVectors(Z, n);
  return m;
}
function box(p, w, h, d, c) {
  return mesh(new T.BoxGeometry(w, h, d), p, c);
}
function hose(a, r, c) {
  let path = new T.CatmullRomCurve3(a.map((p) => V(...p)));
  mesh(new T.TubeGeometry(path, 80, r, 16), V(), c);
  if (id === 5) {
    for (let t of [0.085, 0.9]) {
      let p = path.getPoint(t),
        n = path.getTangent(t);
      cyl(...p.toArray(), r * 1.27, r * 2.85, iron, n);
      for (let k of [-1, 0, 1])
        ring(p.clone().addScaledVector(n, k * r), r * 1.26, 0.009, bright, n);
    }
    if (c === red || c === blue)
      for (let t of [0.48, 0.62]) {
        let p = path.getPoint(t);
        cyl(...p.toArray(), r * 1.33, 0.095, rubber, path.getTangent(t));
        box(p.clone().add(V(0, 0.087, 0)), 0.122, 0.03, 0.22, metal);
      }
  }
  for (let t of [0.045, 0.065, 0.935, 0.955])
    rod(path.getPoint(t - 0.009), path.getPoint(t + 0.009), r * 1.45, metal, 8);
}
// rack and actuator
id = 6;
ax(0, 0.128, 7.6, bright);
for (let i = 0; i < 25; i++)
  box(V(0.25 + i * 0.116, 0.127, 0), 0.068, 0.09, 0.16, metal);
for (let [x, r, w, c] of [
  [-1.4, 0.239, 0.36, gold],
  [-1.25, 0.246, 0.045, dark],
  [-1.55, 0.246, 0.045, dark],
  [-3.37, 0.245, 0.13, iron],
  [3.34, 0.195, 0.15, iron],
])
  ax(x, r, w, c);
// PS-01093 rack end holder, bushing, backup washer and seal stack
for (let sign of [-1, 1]) {
  for (let [distance, r, w, c] of [
    [3.11, 0.204, 0.09, iron],
    [3.19, 0.228, 0.048, gold],
    [3.24, 0.216, 0.047, rubber],
    [3.29, 0.217, 0.033, bright],
    [3.54, 0.176, 0.1, iron],
  ]) {
    ax(sign * distance, r, w, c);
  }
}
for (let x of [-1.58, -1.22]) ring(V(x, 0, 0), 0.21, 0.018, rubber, V(1, 0, 0));
let start = objects.length;
ax(-1.55, 0.265, 3.85, metal);
ax(1.88, 0.226, 3.2, metal);
for (let x of [-3.4, -2.9, 0.28, 1.84, 2.77, 3.42]) {
  ax(x, 0.32, 0.23, iron);
  for (let a of [-1, 1]) ax(x + a * 0.11, 0.331, 0.036, bright);
}
for (let x of [-2.92, 2.78]) {
  box(V(x, -0.1, 0), 0.39, 0.21, 1.23, iron);
  for (let z of [-0.56, 0.56]) {
    cyl(x, -0.04, z, 0.19, 0.32, metal);
    cyl(x, 0.13, z, 0.135, 0.05, rubber);
    cyl(x, 0.17, z, 0.083, 0.06, bright, Y, 6);
  }
}
caseParts = objects.slice(start);
id = 7;
const N = V(0, 0.48, -0.877).normalize(),
  P = V(1.85, 0.34, 0),
  at = (t) => P.clone().addScaledVector(N, t);
rod(at(-0.29), at(0.99), 0.145, gold);
for (let i = 0; i < 11; i++) {
  let t = (i * 2 * pi) / 11,
    d = V(Math.cos(t), 0.877 * Math.sin(t), 0.48 * Math.sin(t));
  rod(
    at(-0.18).addScaledVector(d, 0.153),
    at(0.18).addScaledVector(d, 0.153),
    0.043,
    gold,
    6,
  );
}
for (let [t, r, w, c] of [
  [0.28, 0.213, 0.09, iron],
  [0.48, 0.19, 0.18, gold],
  [0.65, 0.22, 0.08, metal],
  [0.8, 0.19, 0.2, iron],
])
  rod(at(t), at(t + w), r, c);
// Rotary valve sleeve and sealing lands
for (let t of [0.39, 0.445, 0.548, 0.61, 0.74, 0.84, 0.945]) {
  ring(at(t), 0.192, 0.019, rubber, N);
}
for (let i = 0; i < 8; i++) {
  let angle = (i * pi) / 4,
    offset = V(
      Math.cos(angle),
      0.877 * Math.sin(angle),
      0.48 * Math.sin(angle),
    ).multiplyScalar(0.188);
  rod(at(0.49).add(offset), at(0.59).add(offset), 0.014, iron, 8);
}
cyl(1.85, -0.165, 0, 0.153, 0.093, gold);
let spring = [];
for (let i = 0; i <= 120; i++)
  spring.push(
    V(
      1.85 + 0.096 * Math.cos((i * pi) / 10),
      -0.211 - i * 0.0026,
      0.096 * Math.sin((i * pi) / 10),
    ),
  );
mesh(
  new T.TubeGeometry(new T.CatmullRomCurve3(spring), 144, 0.015, 8),
  V(),
  bright,
);
cyl(1.85, -0.54, 0, 0.156, 0.077, iron, Y, 6);
cyl(1.85, -0.608, 0, 0.109, 0.09, bright, Y, 6);
start = objects.length;
for (let [t, r, w, c] of [
  [-0.33, 0.42, 0.72, iron],
  [0.36, 0.35, 0.58, metal],
  [0.46, 0.372, 0.07, iron],
  [0.93, 0.29, 0.16, dark],
])
  rod(at(t), at(t + w), r, c);
caseParts.push(...objects.slice(start));
for (let [x, y] of [
  [-3.12, 0.21],
  [-0.12, 0.4],
])
  hose(
    [
      [1.69, 0.51 + y * 0.64, -0.25 - y * 0.54],
      [1.47, y + 0.22, 0.15],
      [1.3, y, 0.35],
      [x + 0.22, y, 0.35],
      [x, 0.16, 0.29],
      [x, 0.1, 0.16],
    ],
    0.033,
    bright,
  );
for (let x of [-3.12, -0.12]) {
  cyl(x, 0.16, 0.27, 0.062, 0.09, iron, Z, 6);
  ring(V(x, 0.16, 0.32), 0.05, 0.009, gold, Z);
}
id = 8;
for (let s of [-1, 1]) {
  // Inner socket and boot retainers
  ax(s * 3.855, 0.164, 0.278, iron);
  mesh(new T.SphereGeometry(0.125, 24, 14), V(s * 4, 0, 0), bright);
  for (let x of [3.52, 4.66])
    box(V(s * x, x < 4 ? 0.307 : 0.18, 0), 0.086, 0.044, 0.115, bright);
  for (let y of [0.195, 0.245, 0.304])
    ring(V(s * 6.31, y, 0.18), 0.152, 0.022, dark, Y);
  for (let i = 0; i < 6; i++) {
    let t = (pi * i) / 3;
    box(
      V(s * 6.31 + Math.cos(t) * 0.084, 0.585, 0.18 + Math.sin(t) * 0.084),
      0.039,
      0.055,
      0.037,
      metal,
    );
  }
  rod(
    V(s * 6.31 - 0.159, 0.569, 0.18),
    V(s * 6.31 + 0.154, 0.569, 0.18),
    0.013,
    bright,
  );
  ring(V(s * 6.31 - 0.171, 0.569, 0.18), 0.031, 0.009, bright);
  ax(s * 4.74, 0.078, 2.05, metal);
  let coverStart = objects.length;
  for (let i = 0; i < 13; i++) {
    let x = 3.53 + i * 0.088,
      r = 0.275 - i * 0.009;
    ax(s * x, r, 0.1, rubber);
    ax(s * x, r + 0.033, 0.048, dark);
  }
  for (let m of objects.slice(coverStart)) m.userData.bellows = true;
  for (let x of [3.52, 4.66]) ax(s * x, x < 4 ? 0.303 : 0.176, 0.067, metal);
  for (let j = 0; j < 10; j++) ax(s * (5.16 + j * 0.035), 0.089, 0.016, iron);
  ax(s * 5.47, 0.133, 0.15, bright, 0, 0, 6);
  ax(s * 5.79, 0.126, 0.46, iron);
  rod(V(5.9 * s, 0, 0), V(6.31 * s, 0.11, 0.18), 0.128, iron, 32, 0.18);
  for (let [y, r, h, c] of [
    [0.1, 0.212, 0.24, iron],
    [0.27, 0.167, 0.14, rubber],
    [0.42, 0.084, 0.21, bright],
    [0.52, 0.111, 0.088, metal],
  ])
    cyl(6.31 * s, y, 0.18, r, h, c, Y, y == 0.52 ? 6 : 40);
}
id = 2;
let A = at(1.14),
  B = V(2.27, 1.91, -2.03),
  D = V(0, 0.36, -0.933).normalize(),
  W = B.clone().addScaledVector(D, 8.169);
for (let [a, b, r] of [
  [A, B, 0.096],
  [B, W, 0.166],
]) {
  rod(a, b, r, iron);
  for (let [t, u, f, c] of [
    [0.12, 0.17, 1.4, bright],
    [0.2, 0.63, 1.21, metal],
    [0.64, 0.72, 1.55, dark],
    [0.75, 0.8, 1.33, bright],
  ])
    rod(a.clone().lerp(b, t), a.clone().lerp(b, u), r * f, c);
}
for (let p of [A, B]) {
  mesh(new T.SphereGeometry(0.17), p, iron);
  ax(p.x, 0.102, 0.49, bright, p.y, p.z, 6);
  for (let s of [-1, 1])
    box(p.clone().add(V(s * 0.15, 0, 0)), 0.091, 0.32, 0.26, metal);
}
for (let t of [0.45, 0.51, 0.79, 0.82, 0.85]) {
  let p = B.clone().lerp(W, t);
  cyl(...p.toArray(), t < 0.6 ? 0.36 : 0.29, 0.082, iron, D);
}
// PS-01056. The minimized shaft datum is B to W. External fittings are estimated.
const columnAt = (t) => B.clone().lerp(W, t);
for (let t of [0.04, 0.06, 0.08, 0.34, 0.39, 0.55, 0.6, 0.895, 0.924]) {
  let p = columnAt(t);
  cyl(
    ...p.toArray(),
    t < 0.1 ? 0.32 : t > 0.89 ? 0.39 : 0.246,
    0.061,
    t < 0.1 ? rubber : metal,
    D,
  );
  ring(p, t < 0.1 ? 0.3 : 0.235, 0.024, iron, D);
}
for (let sign of [-1, 1]) {
  let p = columnAt(0.614).add(V(sign * 0.36, 0.11, 0));
  box(p, 0.42, 0.068, 0.49, metal);
  cyl(...p.toArray(), 0.095, 0.17, iron, Y, 6);
  rod(p, columnAt(0.58), 0.084, metal);
}
let leverTip = columnAt(0.72).add(V(-0.17, -0.59, -0.32));
rod(columnAt(0.74), leverTip, 0.043, metal);
rod(leverTip, leverTip.clone().add(V(-0.12, -0.09, -0.3)), 0.094, dark, 8);
for (let p of [A, B]) {
  for (let sign of [-1, 1])
    ax(p.x + sign * 0.24, 0.079, 0.065, iron, p.y, p.z, 12);
  cyl(...p.toArray(), 0.085, 0.44, iron, Z);
}
for (let i = 0; i < 16; i++) {
  let angle = (i * pi) / 8;
  let radial = V(
    Math.cos(angle),
    -D.z * Math.sin(angle),
    D.y * Math.sin(angle),
  ).multiplyScalar(0.157);
  rod(columnAt(0.949).add(radial), W.clone().add(radial), 0.012, bright, 5);
}
id = 1;
let U = V(0, -D.z, D.y);
ring(W, 1.735, 0.14, rubber, D);
for (let j = 0; j < 148; j++) {
  let a = (j * 2 * pi) / 148;
  let stitch = (t) =>
    W.clone()
      .addScaledVector(U, 1.66 * Math.sin(t))
      .add(V(1.66 * Math.cos(t), 0, 0))
      .addScaledVector(D, 0.118);
  rod(stitch(a), stitch(a + 0.026), 0.009, iron, 5);
}
for (let [x, y] of [
  [-1.69, 0.29],
  [1.69, 0.29],
  [0, -1.72],
]) {
  let p = W.clone()
    .add(V(x, 0, 0))
    .addScaledVector(U, y);
  rod(W, p, 0.29, dark, 8, 0.136);
  rod(
    W.clone().addScaledVector(D, 0.161),
    p.clone().addScaledVector(D, 0.048),
    0.13,
    metal,
    8,
    0.061,
  );
}
cyl(...W.toArray(), 0.51, 0.44, dark, D, 10);
ring(W.clone().addScaledVector(D, -0.23), 0.34, 0.026, iron, D);
cyl(...W.clone().addScaledVector(D, -0.24).toArray(), 0.31, 0.09, rubber, D);
// Steering wheel switch pods and hub trim, schematic controls
for (let sign of [-1, 1]) {
  let center = W.clone()
    .add(V(sign * 0.99, 0, 0))
    .addScaledVector(U, 0.165)
    .addScaledVector(D, 0.133);
  let pad = mesh(
    new RoundedBoxGeometry(0.48, 0.37, 0.12, 3, 0.05),
    center,
    dark,
  );
  pad.quaternion.setFromUnitVectors(Z, D);
  for (let k = -1; k <= 1; k++) {
    let p = center
      .clone()
      .addScaledVector(U, k * 0.103)
      .addScaledVector(D, 0.072);
    let button = mesh(
      new RoundedBoxGeometry(0.32, 0.087, 0.039, 2, 0.012),
      p,
      iron,
    );
    button.quaternion.copy(pad.quaternion);
    rod(
      p
        .clone()
        .add(V(-0.044, 0, 0))
        .addScaledVector(D, 0.023),
      p
        .clone()
        .add(V(0.044, 0, 0))
        .addScaledVector(D, 0.023),
      0.006,
      bright,
    );
  }
}
cyl(
  ...W.clone().addScaledVector(D, 0.242).toArray(),
  0.48,
  0.12,
  rubber,
  D,
  36,
);
ring(W.clone().addScaledVector(D, 0.307), 0.191, 0.014, metal, D);
id = 3;
// ME-00474 front elevation. Nominal neutral line length 16.28 dm.
let pulleys = [
    [-2.38, 2.31, 0.58114],
    [-0.39728, 1.88839, -0.38743],
    [-0.98982, 2.56069, 0.31906],
    [0.68524, 2.32139, 0.63812],
    [-0.73913, 0.66913, 0.63812],
    [-1.4798, 1.39841, -0.38743],
  ],
  z = 3.1;
let angles = pulleys.map(([x, y, r], i) => {
  let [a, b, q] = pulleys[(i + 1) % 6];
  return (
    Math.atan2(b - y, a - x) + Math.acos((r - q) / Math.hypot(a - x, b - y))
  );
});
let path = [];
pulleys.forEach(([x, y, R], i) => {
  id = i ? 3 : 4;
  let r = Math.abs(R),
    t = angles[(i + 5) % 6],
    d = angles[i] - t;
  if (R > 0) {
    while (d > 0) d -= 2 * pi;
  } else while (d < 0) d += 2 * pi;
  for (let j = 0; j <= 160; j++)
    path.push(
      V(
        x + R * Math.cos(t + (d * j) / 160),
        y + R * Math.sin(t + (d * j) / 160),
        z,
      ),
    );
  cyl(x, y, z, r - 0.02, 0.236, dark, Z);
  for (let s of [-1, 1]) cyl(x, y, z + s * 0.122, r - 0.006, 0.016, iron, Z);
  cyl(
    x,
    y,
    z + 0.153,
    r * 0.84,
    0.04,
    i === 0 ? iron : i === 3 ? metal : dark,
    Z,
  );
  ring(V(x, y, z + 0.18), r * 0.75, 0.018, i ? iron : bright);
  cyl(x, y, z + 0.187, r * 0.4, 0.084, iron, Z);
  cyl(x, y, z + 0.25, 0.105, 0.092, bright, Z, 6);
  for (let j = 0; j < 4; j++) {
    let a = (j * pi) / 2 + 0.72;
    if (r > 0.5)
      cyl(
        x + Math.cos(a) * r * 0.6,
        y + Math.sin(a) * r * 0.6,
        z + 0.18,
        r * 0.148,
        0.025,
        rubber,
        Z,
      );
  }
  if (R > 0)
    for (let j = -2.5; j <= 2.5; j++)
      ring(V(x, y, z + j * 0.035), r - 0.023, 0.005, iron);
  if (i === 0) {
    // PS-01065 H6 cast body, bracket and O-ring joint
    cyl(x, y, 2.424, 0.457, 0.781, metal, Z, 12);
    for (let dz of [2.02, 2.11, 2.706, 2.812])
      cyl(x, y, dz, 0.484, 0.066, dz === 2.11 ? iron : metal, Z, 12);
    for (let k = 0; k < 4; k++) {
      let a = pi * 0.25 + (k * pi) / 2,
        b = x + 0.423 * Math.cos(a),
        c = y + 0.423 * Math.sin(a);
      cyl(b, c, 2.41, 0.091, 0.785, metal, Z);
      cyl(b, c, 1.986, 0.071, 0.094, bright, Z, 6);
    }
    for (let sign of [-1, 1]) {
      let p = V(x + 0.53 * sign, y - 0.41, 2.63);
      rod(p, V(x + 0.28 * sign, y + 0.21, 2.7), 0.102, iron, 8);
      rod(p, V(x, y - 0.624, 2.26), 0.08, iron, 8);
      cyl(...p.toArray(), 0.092, 0.282, bright, Z, 6);
      box(V(p.x, p.y - 0.02, 2.37), 0.25, 0.122, 0.69, iron);
    }
    cyl(x, y + 0.49, 2.3, 0.129, 0.158, iron, Y, 6);
    ring(V(x, y + 0.575, 2.3), 0.102, 0.016, gold, Y);
    cyl(x, y + 0.65, 2.3, 0.12, 0.123, bright, Y, 6);
    ax(x - 0.438, 0.133, 0.26, metal, y + 0.264, 2.3);
    ring(V(x - 0.528, y + 0.264, 2.3), 0.12, 0.012, rubber, V(1, 0, 0));
    cyl(x - 0.317, y + 0.46, 2.3, 0.057, 0.13, bright, Y, 6);
  } else if (i === 2 || i === 3) {
    cyl(x, y, 2.42, 0.54, 0.84, metal, Z, 16);
    for (let j = 0; j < 12; j++) {
      let a = (j * pi) / 6;
      cyl(
        x + 0.53 * Math.cos(a),
        y + 0.53 * Math.sin(a),
        2.42,
        0.063,
        0.74,
        iron,
        Z,
        6,
      );
    }
    for (let k of [2, 2.16, 2.77]) cyl(x, y, k, 0.569, 0.075, metal, Z, 16);
  } else if (i === 5) rod(V(x, y, 2.83), V(-2, 0.59, 2.83), 0.16, metal);
});
id = 3;
let shape = new T.Shape();
path.forEach(({ x, y }, i) => (i ? shape.lineTo(x, y) : shape.moveTo(x, y)));
let vs = [],
  ix = [],
  uv = [];
path.forEach((p, i) => {
  let n = path.length,
    q = path[(i + 1) % n]
      .clone()
      .sub(path[(i + n - 1) % n])
      .normalize(),
    a = i * 4,
    b = (a + 4) % (4 * n);
  for (let j = 0; j < 4; j++) {
    uv.push(i / n, j / 4);
    let r = j < 2 ? 0.02 : -0.02;
    vs.push(
      p.x - q.y * r,
      p.y + q.x * r,
      z + (j == 1 || j == 2 ? 0.105 : -0.105),
    );
    let k = (j + 1) % 4;
    ix.push(a + j, b + j, a + k, a + k, b + j, b + k);
  }
});
let g = new T.BufferGeometry();
g.setAttribute("position", new T.Float32BufferAttribute(vs, 3));
g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
g.setIndex(ix);
g.computeVertexNormals();
mesh(g, V(), rubber).material.side = T.DoubleSide;
id = 5;
let tankStart = objects.length;
function mould(x, y, z, w, h, d, r, c = plastic) {
  return mesh(new RoundedBoxGeometry(w, h, d, 4, r), V(x, y, z), c);
}
mould(-4.18, 1.95, 0.66, 0.81, 0.66, 0.66, 0.095);
mould(-4.18, 1.55, 0.66, 0.79, 0.29, 0.64, 0.109);
mould(-4.18, 1.68, 0.66, 0.89, 0.052, 0.73, 0.036);
mould(-4.18, 1.72, 0.66, 0.88, 0.034, 0.72, 0.032);
mould(-4.18, 1.71, 0.66, 0.71, 0.51, 0.56, 0.082, 0x8d3420);
for (let x of [-4.31, -4.1]) mould(x, 1.99, 0.99, 0.025, 0.54, 0.035, 0.009);
for (let [x, y, z] of [
  [-5, 2.04, 0.7],
  [-3.6, 2.04, 0.29],
]) {
  let a = V(x, y, z),
    b = V(-4.18, 2, 0.66);
  rod(a, b, 0.097, plastic, 12, 0.15);
  rod(a.clone().add(V(0, 0.07, 0)), b.clone().add(V(0, 0.2, 0)), 0.04, plastic);
  cyl(x, y, z, 0.126, 0.15, plastic);
  cyl(x, y + 0.085, z, 0.093, 0.027, iron);
  cyl(x, y + 0.13, z, 0.061, 0.075, bright, Y, 6);
}
for (let [y, r, h, c] of [
  [2.285, 0.262, 0.14, plastic],
  [2.34, 0.281, 0.04, rubber],
  [2.39, 0.303, 0.084, cap],
  [2.439, 0.263, 0.021, cap],
])
  cyl(-4.18, y, 0.66, r, h, c);
for (let i = 0; i < 42; i++) {
  let t = (i * 2 * pi) / 42;
  cyl(
    -4.18 + 0.3 * Math.cos(t),
    2.391,
    0.66 + 0.3 * Math.sin(t),
    0.008,
    0.073,
    cap,
  );
}
mould(-4.18, 2.39, 0.66, 0.72, 0.078, 0.11, 0.023, cap);
for (let p of [V(-4.4, 1.52, 1.27), V(-3.56, 2, 0.72)]) {
  let d = p.z > 1 ? Z : V(1, 0, 0);
  rod(p.clone().addScaledVector(d, -0.32), p, 0.081, plastic);
  for (let t of [0.01, 0.13])
    cyl(
      ...p.clone().addScaledVector(d, -t).toArray(),
      0.097,
      0.031,
      plastic,
      d,
    );
}
let tankEnd = objects.length;
hose(
  [
    [-4.4, 1.52, 1.19],
    [-4.32, 1.4, 1.66],
    [-3.59, 1.37, 2.2],
    [-3.19, 2.47, 2.3],
    [-2.82, 2.58, 2.3],
  ],
  0.087,
  gold,
);
hose(
  [
    [-2.38, 2.75, 2.3],
    [-2.38, 3.04, 2.3],
    [-2, 3.13, 1.86],
    [-1.45, 2.78, 1.45],
    [-1.26, 0.91, 1.08],
    [-0.87, 0.68, 0.85],
    [1.1, 0.68, 0.82],
    [1.59, 0.82, 0.52],
    [1.68, 0.85, -0.54],
  ],
  0.065,
  red,
);
hose(
  [
    [2.04, 0.78, -0.54],
    [2.29, 0.79, -0.18],
    [2.16, 0.54, 0.57],
    [1.35, 0.54, 0.68],
    [-2.89, 0.54, 0.68],
    [-3.47, 0.69, 0.67],
    [-3.28, 1.88, 0.72],
    [-3.59, 2, 0.72],
  ],
  0.064,
  blue,
);
let data = [
  ["Steering assembly", V(0.5, 2.55, -1.85), 16.8, ""],
  [
    "Steering wheel",
    W,
    5.55,
    "The wheel turns the upper shaft. Orbit to the cabin side to see the hub and spokes.",
  ],
  [
    "Column & joints",
    B,
    5,
    "The intermediate shaft and universal joints carry rotation down to the pinion.",
  ],
  [
    "Serpentine belt",
    V(-0.82, 1.18, z),
    6.1,
    "③ Crank → ② tensioner → ① pump → ⑤ idler → ⑥ alternator → ④ A/C → ③ crank. Tap a number for parts.",
  ],
  [
    "Power steering pump",
    V(-2.38, 2.36, 2.48),
    3.25,
    "Pump · 34430AJ020. The belt pulley drives the hydraulic pump. Fluid enters from the reservoir and leaves through the pressure hose.",
  ],
  [
    "Reservoir & hoses",
    V(-4.18, 2, 0.66),
    5.8,
    "34630AJ00B replaces 34630AJ00A. Tank capacity 0.2 L. The lower outlet feeds the pump. The upper port receives return flow.",
  ],
  [
    "Rack & piston",
    V(-1.4, 0, 0),
    8.8,
    "February 2010 gearbox · 34110AJ032. Fluid pressure acts on the piston to assist the toothed rack. Dark bands represent piston seals.",
  ],
  [
    "Pinion & control valve",
    P,
    3.25,
    "The pinion converts rotation into sideways rack travel. The valve directs pressure to either side of the piston through the two steel pipes.",
  ],
  [
    "Tie rods & boots",
    V(4.23, 0, 0),
    5.6,
    "Bellows protect the inner joints. Threaded tie rods connect the rack to the outer ball joints on both sides.",
  ],
];
let selected = 0,
  cutaway = false,
  buttons = [],
  pins = [],
  focus = V(),
  width = 14;
function fit() {
  const a = cam.right / -cam.bottom;
  // The transfer groove is only 2–3 mm deep. Preserve true scale in section.
  ctrl.maxZoom = document.querySelector(".engine-panel:is([data-pan-view=detail],[data-pan-view=section]) [data-pan-views]:not([hidden])")
    ? 1600
    : document.querySelector(
    ".anatomy-panel,.gear-panel [data-review]:not([hidden]),.engine-panel :is([data-shell-inspection],[data-piston-inspection],[data-extraction],[data-install]):not([hidden])",
  )
    ? 300
    : 16;
  if (art.classList.contains("studying")) {
    cam.zoom = 14 / Math.max(width, a * structure.verticalSpan);
    cam.updateProjectionMatrix();
    return;
  }
  cam.zoom =
    (Math.min(
      1,
      (cutaway && !selected
        ? 3.5
        : selected == 6
          ? 3.4
          : selected == 5
            ? 1.18
            : selected
              ? 1.12
              : 1.14) / a,
    ) *
      14) /
    width;
  cam.updateProjectionMatrix();
}
function resize() {
  let w = art.clientWidth,
    h = art.clientHeight;
  if (art.classList.contains("inspecting")) {
    h = Math.max(100, h - $("#inlet").offsetHeight - 20);
  }
  if (art.classList.contains("studying"))
    h = Math.max(100, h - $("#structure").offsetHeight - 20);
  renderer.setSize(w, h);
  cam.left = -7;
  cam.right = 7;
  cam.top = (7 * h) / w;
  cam.bottom = -cam.top;
  fit();
}
new ResizeObserver(resize).observe(art);
let pulleyAsset, pulleyRequest;
const inlet = inletViewer({
  scene,
  art,
  objects,
  tank: objects.slice(tankStart, tankEnd),
  draw,
  back: () => view(4),
  frame(point, span) {
    focus = point;
    width = span;
    ctrl.target.copy(focus);
    cam.position.copy(focus).add(V(-13, 11, 22));
    resize();
    ctrl.update();
  },
});
const originalPulley = objects.filter((m) => m.userData.id === 4).slice(0, 17);
async function inspectPulley(button) {
  button.disabled = true;
  button.textContent = "Loading pulley…";
  try {
    pulleyRequest ??= new GLTFLoader().loadAsync("./assets/pulley.glb");
    const asset = await pulleyRequest;
    if (!button.isConnected) return;
    if (!pulleyAsset) {
      const part = asset.scene.getObjectByProperty("isMesh", true);
      if (!part?.isMesh || part.userData.occurrence !== "ps.pump.pulley")
        throw Error("Unexpected pump asset");
      part.position.multiplyScalar(10);
      part.scale.multiplyScalar(10);
      scene.add(part);
      pulleyAsset = part;
    }
    for (const m of objects)
      m.visible = m.userData.id === 4 && !originalPulley.includes(m);
    pulleyAsset.visible = true;
    focus = V(-2.38, 2.31, 2.7);
    width = 2.65;
    ctrl.target.copy(focus);
    cam.position.copy(focus).add(V(10, 7, 23));
    fit();
    ctrl.update();
    const info = $("#info");
    info.innerHTML =
      '<strong>H6 pump · pulley inspection</strong><br>PS-01065 · Four openings. Dimensions and finish estimated (E).<div class="actions"><button>Hide pulley</button><button>Isolate pulley</button><button>Return to pump</button></div>';
    const [toggle, isolate, back] = info.querySelectorAll("button");
    toggle.onclick = () => {
      pulleyAsset.visible = !pulleyAsset.visible;
      toggle.textContent = pulleyAsset.visible
        ? "Hide pulley"
        : "Restore pulley";
      draw();
    };
    isolate.onclick = () => {
      const alone = isolate.textContent === "Isolate pulley";
      for (const m of objects)
        m.visible =
          !alone && m.userData.id === 4 && !originalPulley.includes(m);
      pulleyAsset.visible = true;
      toggle.disabled = alone;
      toggle.textContent = "Hide pulley";
      isolate.textContent = alone ? "Show pump" : "Isolate pulley";
      draw();
    };
    back.onclick = () => view(4);
    draw();
  } catch (error) {
    console.error(error);
    pulleyRequest = undefined;
    button.disabled = false;
    button.textContent = "Retry pulley preview";
  }
}
function view(i, cut = i == 6 || i == 7) {
  const studying = structure.active;
  structure.close();
  if (studying) {
    ctrl.minZoom = 0.18;
    resize();
  }
  if (inlet.active) {
    inlet.close();
    resize();
  }
  if (pulleyAsset) pulleyAsset.visible = false;
  selected = i;
  cutaway = cut;
  caseParts.forEach((m) => (m.visible = !cut));
  objects.forEach((m) => {
    let j = m.userData.id;
    if (cut && m.userData.bellows && m.position.x > 0) {
      m.visible = false;
      return;
    }
    if (i === 2 || i === 1) {
      m.visible = j === i;
      return;
    }
    if (i === 4) {
      m.visible = j === 4 || j === 5;
      return;
    }
    if (i == 5) {
      m.visible = j == 5;
      return;
    }
    if (j >= 3 && j <= 5) m.visible = !cut && i != 1 && i != 2 && i != 8;
    else if (!caseParts.includes(m)) m.visible = !(i == 3 || i == 4);
  });
  caseParts.forEach((m) => (m.visible = !cut && (i === 0 || i === 8)));
  $("#cut").classList.toggle("on", cut);
  $("#full").classList.toggle("on", !cut);
  buttons.forEach((b, j) => b.classList.toggle("active", j == i));
  side.classList.remove("show");
  let [name, p, w, desc] = data[i];
  focus =
    cut && !i
      ? V(0, 0.3, 0)
      : i == 2
        ? A.clone().lerp(W, 0.5)
        : i == 5
          ? V(-4.13, 1.86, 0.7)
          : i == 6
            ? V()
            : i == 8
              ? V(4.95, 0.1, 0)
              : p;
  width = cut && !i ? 14 : i == 5 ? 2.8 : i == 6 ? 9 : i == 2 ? 13 : w;
  ctrl.target.copy(focus);
  cam.position
    .copy(focus)
    .add(
      (i == 3
        ? V(0, 0, 1)
        : i == 5
          ? V(0.6, 0.48, 1)
          : i == 1
            ? D
            : cut
              ? V(0.12, 0.58, 1)
              : i === 2
                ? V(1, 0.23, 0.16)
                : i === 4
                  ? V(-1, 0.76, -0.62)
                  : i === 0
                    ? V(0.48, 0.29, 1)
                    : V(0.39, 0.47, 1)
      )
        .normalize()
        .multiplyScalar(26),
    );
  fit();
  ctrl.update();
  $("#info").hidden = !i;
  $("#info").innerHTML = "<strong>" + name + "</strong><br>" + desc;
  if (i) {
    const [title, sku] = guides[i - 1];
    const target = catalog.find((r) => r[2] === sku);
    let actions = document.createElement("div");
    actions.className = "actions";
    actions.innerHTML =
      "<button>Specs & diagrams</button><button>All parts (" +
      catalog.filter((r) => r[0] === i).length +
      ')</button><a target="_blank" rel="noopener" href="' +
      target[4] +
      '">Buy ' +
      sku +
      " ↗</a>";
    actions.children[0].onclick = () => sheet(i);
    actions.children[1].onclick = () => shop(i);
    if (i === 4) {
      const preview = document.createElement("button");
      preview.textContent = "Inspect pulley";
      preview.onclick = () => inspectPulley(preview);
      actions.append(preview);
      const joint = document.createElement("button");
      joint.id = "inspect-inlet";
      joint.textContent = "Inspect inlet";
      joint.onclick = () => inlet.open(joint);
      actions.append(joint);
    }
    $("#info").append(actions);
  }
}
function sheet(i) {
  const [title, sku, metric, description, service, limits, refs] =
    guides[i - 1];
  const item = catalog.find((r) => r[2] === sku);
  const dialog = $("#sheet");
  dialog.innerHTML =
    '<button style="float:right">Close</button><small>0' +
    i +
    " / 08 · 3.6R LIMITED</small><h2>" +
    title +
    "</h2><b>" +
    metric +
    "</b><p>" +
    description +
    "</p><h3>Service notes</h3><p>" +
    service +
    "</p><h3>Scale and limits</h3><p>" +
    limits +
    '</p><a class="buy" target="_blank" rel="noopener" href="' +
    item[4] +
    '">Buy ' +
    sku +
    " ↗</a><h3>Works cited</h3>" +
    refs
      .map(
        ([label, url]) =>
          '<a target="_blank" rel="noopener" href="' +
          url +
          '">' +
          label +
          " ↗</a>",
      )
      .join("");
  dialog.querySelector("button").onclick = () => dialog.close();
  dialog.showModal();
  dialog.scrollTop = 0;
}
for (let [url, label] of new Map(
  guides.flatMap((g) => g[6].map(([label, url]) => [url, label])),
)) {
  let a = document.createElement("a");
  a.href = url;
  a.target = "_blank";
  a.rel = "noopener";
  a.textContent = label + " ↗";
  $("#works").append(a);
}
data.forEach(([name, p], i) => {
  let group = [
    "SYSTEM STUDIES",
    "STEERING INPUT",
    "",
    "ACCESSORY DRIVE",
    "",
    "HYDRAULICS",
    "RACK & PINION",
    "",
    "",
  ][i];
  if (group)
    side.insertAdjacentHTML("beforeend", "<small>" + group + "</small>");
  let b = document.createElement("button");
  b.innerHTML =
    (i ? "<span>0" + i + "</span>" : '<i data-i="boxes"></i>') +
    name +
    '<em data-i="chevron-right"></em>';
  b.onclick = () => view(i);
  buttons.push(b);
  side.append(b);
  let pin = document.createElement("button");
  pin.title = name;
  pin.textContent = "0" + i;
  pin.onclick = () => view(i);
  pins.push(pin);
  $("#marks").append(pin);
});
document.querySelectorAll("button[data-i],.logo").forEach((b) => {
  let el = document.createElement("span");
  el.dataset.i = b.dataset.i;
  delete b.dataset.i;
  b.prepend(el);
});
createIcons({
  icons: {
    Aperture,
    BookOpen,
    Menu,
    Box,
    ScanLine,
    Tags,
    RotateCcw,
    Plus,
    Minus,
    Maximize,
    X,
    Boxes,
    ChevronRight,
  },
  nameAttr: "data-i",
});
$("#finish").onclick = () => {
  let flow = $("#finish").classList.toggle("on");
  for (let i = tankEnd; i < objects.length; i++) {
    let m = objects[i];
    if (!m.original) m.original = m.material;
    if ([red, gold, blue].includes(m.original.color.getHex()))
      m.material = flow ? m.original : mats[rubber];
  }
  $("footer").style.visibility = flow ? "visible" : "hidden";
};
$("#parts").onclick = () => side.classList.toggle("show");
$("#full").onclick = $("#reset").onclick = () => view(0);
$("#cut").onclick = () => view(0, true);
$("#labels").onclick = () =>
  ($("#marks").hidden = !$("#labels").classList.toggle("on"));
Array.from($("#zoom").children).forEach(
  (b, i) =>
    (b.onclick = () => {
      if (i == 2)
        return structure.active
          ? structure.fit()
          : inlet.active
            ? inlet.fit()
            : view(selected, cutaway);
      cam.zoom = T.MathUtils.clamp(
        cam.zoom * (i ? 0.8 : 1.25),
        ctrl.minZoom,
        ctrl.maxZoom,
      );
      cam.updateProjectionMatrix();
    }),
);
ctrl.minZoom = 0.18;
ctrl.maxZoom = 16;
let startMouse;
const canvas = renderer.domElement;
canvas.onpointerdown = (e) => {
  startMouse = V(e.clientX, e.clientY);
  side.classList.remove("show");
};
canvas.onclick = (e) => {
  if (!startMouse || startMouse.distanceTo(V(e.clientX, e.clientY)) > 5) return;
  let ray = new T.Raycaster();
  ray.setFromCamera(
    {
      x: (e.offsetX / canvas.clientWidth) * 2 - 1,
      y: 1 - (e.offsetY / canvas.clientHeight) * 2,
    },
    cam,
  );
  if (structure.active) return structure.pick(ray);
  if (inlet.active) return inlet.pick(ray);
  let hit = ray.intersectObjects(objects.filter((m) => m.visible))[0];
  if (hit) view(hit.object.userData.id);
};
for (let [key, title] of Object.entries({
  steering_column: "Wheel, column and joint",
  oil_pump: "Pump and bracket",
  power_steering_system: "Reservoir and hoses",
  power_steering_gear_box: "Rack, seals, valve and tie rods",
}))
  $("#refs").insertAdjacentHTML(
    "beforeend",
    '<a target="_blank" href="https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/steering_system_cable/' +
      key +
      '.html">' +
      title +
      " ↗</a>",
  );
const driveKeys = [
  "34430AJ021",
  "23770AA020",
  "23700AA831",
  "73111AJ000",
  "12305AA310",
  "23769AA010",
];
const pulleyPins = pulleys.map(([x, y], i) => {
  let el = document.createElement("button");
  el.textContent = [1, 5, 6, 4, 3, 2][i];
  el.title = [
    "Power steering pump",
    "Idler",
    "Alternator",
    "Air conditioning compressor",
    "Crankshaft pulley",
    "Automatic tensioner",
  ][i];
  el.onclick = () => {
    shop(0);
    query.value = driveKeys[i];
    results();
  };
  $("#marks").append(el);
  return el;
});
function draw() {
  pulleyPins.forEach((el, i) => {
    let [x, y] = pulleys[i],
      p = V(x, y, z + 0.28);
    cam.updateMatrixWorld();
    p.project(cam);
    el.style.display = selected == 3 ? "flex" : "none";
    el.style.left = (p.x + 1) * 50 + "%";
    el.style.top = (1 - p.y) * 50 + "%";
  });

  renderer.render(scene, structure.camera);
  structure.labels();
  pins.forEach((b, i) => {
    let p = (i == 3 ? V(-0.739, 0.669, 3.1) : data[i][1]).clone().project(cam);
    b.style.display = !i || selected || (cutaway && i < 6) ? "none" : "flex";
    b.style.left = (p.x + 1) * 50 + "%";
    b.style.top = (1 - p.y) * 50 + "%";
  });
}
const structure = structureViewer({
  scene,
  art,
  side,
  cam,
  draw,
  view,
  objects,
  frame(point, span, direction) {
    focus = point;
    width = span;
    ctrl.minZoom = 0.02;
    ctrl.target.copy(focus);
    cam.position.copy(focus).add(direction);
    resize();
    ctrl.update();
  },
});
resize();
view(0);
ctrl.addEventListener("change", draw);
new ResizeObserver(draw).observe(art);
document.addEventListener("click", () => requestAnimationFrame(draw));
draw();
const filter = $("#filter"),
  query = $("#query");
for (let label of new Set(catalog.map((a) => a[1])))
  filter.insertAdjacentHTML("beforeend", "<option>" + label + "</option>");
function results() {
  let rows = catalog.filter(
    ([i, g, k, n]) =>
      (!filter.value || filter.value === g) &&
      (g + " " + k + " " + n)
        .toLowerCase()
        .includes(query.value.trim().toLowerCase()),
  );
  $("#items").innerHTML =
    rows
      .map(
        ([i, g, k, n, url]) =>
          "<div class=part><div><b>" +
          k +
          "</b>" +
          n.split(" /")[0] +
          "<br><span>" +
          g +
          (n.includes(" /") ? " · " + n.split(" /")[1] : "") +
          '</span><button data-part="' +
          i +
          '">View system in 3D →</button></div><a class=buy target=_blank rel=noopener href="' +
          url +
          '">Buy now ↗</a></div>',
      )
      .join("") ||
    '<p style="padding:18px">No matching parts. Try all systems or search for a shorter number.</p>';
  $("#catalog").scrollTop = 0;
}
function shop(i) {
  query.value = "";
  filter.value = catalog.find((a) => a[0] === i)?.[1] || "";
  results();
  $("#catalog").showModal();
}
$("#shop").onclick = () =>
  structure.active ? structure.toggleStudy() : shop(0);
$("#items").onclick = (e) => {
  if (e.target.dataset.part) {
    $("#catalog").close();
    view(+e.target.dataset.part);
  }
};
filter.onchange = query.oninput = results;

function openMilestone() {
  // Hash-only link to the Phase 06 crank view, for hosts that drop query strings.
  if (
    [
      "#engine-crank",
      "#engine-timing",
      "#engine-valves",
      "#engine-passages",
      "#engine-oil",
    ].includes(window.location.hash)
  ) {
    const url = new URL(window.location.href);
    url.searchParams.set(
      "detail",
      window.location.hash === "#engine-crank" ? "crank" : "chains",
    );
    if (url.hash === "#engine-oil") url.searchParams.set("detail", "lube");
    if (url.hash === "#engine-passages")
      url.searchParams.set("detail", "passages");
    if (url.hash === "#engine-valves") url.searchParams.set("layer", "valves");
    url.hash = "engine";
    window.history.replaceState(null, "", url.href);
  }
  if (window.location.hash === "#inlet") {
    view(4);
    $("#inspect-inlet").click();
  } else if (window.location.hash === "#structure") structure.open();
  else if (
    [
      "#brakes",
      "#clearance",
      "#wells",
      "#review",
      "#contacts",
      "#linked",
      "#brake-control",
      "#abs",
      "#epb",
      "#epb-tank",
      "#epb-exhaust",
      "#epb-wrap",
      "#front-exhaust",
      "#anatomy",
      "#engine",
    ].includes(window.location.hash)
  )
    structure.open(false, false, false, window.location.hash.slice(1));
  else if (window.location.hash === "#suspension")
    structure.open(false, false, false, true);
  else if (window.location.hash === "#datums") structure.open(true, true, true);
  else if (window.location.hash === "#underbody") structure.open(true, true);
  else if (window.location.hash === "#frames") structure.open(true);
  else if (!window.location.hash)
    structure.open(false, false, false, "anatomy");
}
window.addEventListener("hashchange", openMilestone);
if (window.location.hash || renderer.isWebGLRenderer) openMilestone();

export {
  B,
  scene,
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
  ring,
  W,
  tankStart,
  tankEnd,
};
