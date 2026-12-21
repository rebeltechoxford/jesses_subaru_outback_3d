import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";

// Preserve the narrow woven pattern when viewed at an oblique angle.
export function driveSurfaces(scene) {
  for (const mesh of scene.children) {
    if (mesh.userData.occurrence !== "ez.centre.serpentine.belt") continue;
    const m = mesh.material;
    m.normalScale.multiplyScalar(2.6);
    m.color.multiplyScalar(1.45);
    for (const map of [m.map, m.normalMap]) {
      map.anisotropy = 8;
      map.repeat.x = 2;
      map.needsUpdate = true;
    }
  }
  return scene;
}

export async function engineBytes() {
  const [first, second] = await Promise.all(
    ["ez36", "ez36-tail"].map(async (name) => {
      const r = await fetch("./assets/" + name + ".bin");
      if (!r.ok) throw Error("Engine file unavailable (" + r.status + ")");
      return new Uint8Array(await r.arrayBuffer());
    }),
  );
  const packed = new Uint8Array(first.length + second.length);
  packed.set(first);
  packed.set(second, first.length);
  return gunzipSync(packed);
}
