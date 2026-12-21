import * as T from 'three'
import { MeshBVH } from 'three-mesh-bvh'
export function audit(scene, cage, orange) {
  scene.updateMatrixWorld(true)
  const parts = [],
    tubes = [],
    tree = new Map()
  scene.traverse((m) => {
    if (!m.isMesh || m.parent === scene) return
    m.box = new T.Box3().setFromObject(m, true)
    if (m.material === orange || m.userData.weld) tubes.push(m)
    else parts.push(m)
  })
  let narrow = 0,
    hits = 0
  for (const t of tubes)
    for (const p of parts) {
      if (!t.box.intersectsBox(p.box)) continue
      narrow++
      if (!tree.has(p.geometry))
        tree.set(p.geometry, new MeshBVH(p.geometry.clone()))
      const transform = p.matrixWorld.clone().invert().multiply(t.matrixWorld)
      if (tree.get(p.geometry).intersectsGeometry(t.geometry, transform)) {
        console.log(
          'CAGE ' +
            (t.name || t.position.toArray()) +
            ' vs ' +
            (p.userData.occurrence ||
              p.userData.part ||
              p.name ||
              p.box
                .getCenter(new T.Vector3())
                .toArray()
                .map((v) => v.toFixed(3))),
        )
        hits++
      }
    }
  console.log(
    'CAGE SUMMARY ' +
      JSON.stringify({
        tubes: tubes.length,
        parts: parts.length,
        narrow,
        hits,
      }),
  )
}
