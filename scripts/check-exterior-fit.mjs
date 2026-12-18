// Fixed-camera projection check. See documentation/exterior-reference.md.
// The two cameras are estimates. All coordinates here are pixels in 900 x 600
// images of the silver reference, not physical measurements or tolerances.
import fs from "node:fs";
import { PerspectiveCamera, Vector3, Box2, Vector2 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
const file = process.argv[2] || "dist/assets/structure.glb";
const bytes = fs.readFileSync(file);
globalThis.self = globalThis;
globalThis.createImageBitmap = async () => ({ width: 1, height: 1 });
const { scene } = await new GLTFLoader().parseAsync(
  bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length),
  "",
);
scene.updateMatrixWorld();
const fits = [
  [
    6220.617019592625, -4448.150626893001, 841.8838845916724,
    0.8384406346945072, -0.002770503632282395, 1495.3741590862921,
  ],
  [
    15.103356886846168, -2657.1212416458197, 881.7511560376278,
    0.007241567840230307, -0.10219416141885543, 959.8984894664629,
  ],
];
for (const [i, [x, y, z, yaw, tilt, f]] of fits.entries()) {
  const camera = new PerspectiveCamera(
    (Math.atan(300 / f) * 360) / Math.PI,
    1.5,
    0.01,
    50,
  );
  camera.position.set(x / 1000, z / 1000, -y / 1000);
  camera.rotation.set(tilt, yaw, 0, "YXZ");
  camera.updateMatrixWorld();
  function box(name) {
    const mesh = scene.children.find(
      (m) => m.userData.occurrence === "ref." + name,
    );
    const pos = mesh.geometry.attributes.position;
    const b = new Box2();
    for (let j = 0; j < pos.count; j++) {
      const p = new Vector3()
        .fromBufferAttribute(pos, j)
        .applyMatrix4(mesh.matrixWorld)
        .project(camera);
      b.expandByPoint(new Vector2((p.x + 1) * 450, (1 - p.y) * 300));
    }
    return b;
  }
  const marks = [
    [
      "projector",
      box("LH.low.ring").getCenter(new Vector2()),
      [
        [260, 305],
        [772, 239],
      ],
    ],
    [
      "high beam",
      box("LH.high.ring").getCenter(new Vector2()),
      [
        [230, 308],
        [713, 252],
      ],
    ],
    [
      "fog lamp",
      box("LH.fog.ring").getCenter(new Vector2()),
      [
        [241, 389],
        [794, 420],
      ],
    ],
    ["grille right edge", box("grille.recess.rim").max.x, [187, 648]],
    ["lamp inner edge", box("LH.lamp").min.x, [183, 668]],
    ["grille lower edge", box("grille.recess.rim").max.y, [333, 331]],
    ["skid trim bottom", box("valance").max.y, [416, 513]],
    ["lamp top", box("LH.lamp").min.y, [267, 161]],
  ];
  console.log("Image", i ? 512 : 510);
  for (const [name, mark, refs] of marks) {
    const value = mark.isVector2 ? mark.toArray() : [mark],
      target = [refs[i]].flat();
    const delta = Math.hypot(...value.map((x, j) => x - target[j]));
    console.log(
      name,
      value.map(Math.round).join(","),
      "target",
      target.join(","),
      "error",
      delta.toFixed(1),
    );
  }
}
