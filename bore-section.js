import {
  BufferGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshStandardMaterial,
  Plane,
  Vector3,
} from "three";
import cuts from "./dist/extraction-sections.json";

// Both directions use identical sections cut from the installed geometry.
export function boreSection(root) {
  const sections = new Group(),
    cache = new Map(),
    slice = new Map();
  root.add(sections);
  const axis = new Vector3(0, 0, -1);
  const marker = new MeshStandardMaterial({
    color: 0xdf681e,
    metalness: 0.42,
    roughness: 0.44,
    envMapIntensity: 0.33,
    emissive: 0xc85105,
    emissiveIntensity: 0.53,
  });
  const near = new Plane(),
    far = new Plane();
  const steel = new MeshStandardMaterial({
    color: 0x40566c,
    roughness: 0.57,
    metalness: 0.45,
    side: DoubleSide,
  });
  const liner = new MeshStandardMaterial({
    color: 0x264252,
    roughness: 0.45,
    metalness: 0.58,
    side: DoubleSide,
  });
  const toWorld = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
  // Reduce glare at near-normal incidence in the section camera only.
  const finishes = new Map();
  function contrast(material) {
    if (!finishes.has(material)) {
      const m = material.clone();
      m.envMapIntensity *= 0.45;
      if (!m.roughnessMap) m.roughness = Math.max(0.42, m.roughness);
      finishes.set(material, m);
    }
    return finishes.get(material);
  }
  function cutFaces(n, centerOnly = false) {
    if (!cache.has(n)) {
      const group = new Group();
      for (const { y, faces } of cuts[n])
        for (const [id, face] of Object.entries(faces)) {
          const geo = new BufferGeometry();
          geo.setAttribute(
            "position",
            new Float32BufferAttribute(
              face.points.flatMap(([x, z]) => [
                x * 0.001,
                z * 0.001,
                -y * 0.001,
              ]),
              3,
            ),
          );
          geo.setIndex(face.indices);
          geo.computeVertexNormals();
          const m = new Mesh(geo, id.includes("liner") ? liner : steel);
          m.userData.atBoreAxis = y === cuts[n][0].y;
          group.add(m);
        }
      cache.set(n, group);
      sections.add(group);
    }
    for (const [id, group] of cache) group.visible = id === n;
    // In the gap close-up the back of the bore would project into the
    // measured space. Keep the section through the centre of the rod.
    for (const face of cache.get(n).children)
      face.visible = !centerOnly || face.userData.atBoreAxis;
    root.updateWorldMatrix(true, false);
    near.set(axis, -cuts[n][0].y * 0.001).applyMatrix4(root.matrixWorld);
    far
      .set(new Vector3(0, 0, 1), cuts[n][1].y * 0.001)
      .applyMatrix4(root.matrixWorld);
  }
  function sliced(mat) {
    if (!slice.has(mat)) {
      const m = mat.clone();
      m.clippingPlanes = [near, far];
      m.side = DoubleSide;
      slice.set(mat, m);
    }
    return slice.get(mat);
  }

  return { sections, near, axis, cutFaces, sliced, contrast, marker, toWorld };
}
