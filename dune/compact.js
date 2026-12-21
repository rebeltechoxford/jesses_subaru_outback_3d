import * as T from 'three'
import { gunzipSync } from 'three/examples/jsm/libs/fflate.module.js'
export async function compact(chassis, gear) {
  const res = await fetch('./chassis.bin')
  if (!res.ok) throw Error('HTTP ' + res.status)
  const bytes = gunzipSync(new Uint8Array(await res.arrayBuffer()))
  const b = bytes.buffer,
    groups = [new T.Group(), new T.Group()]
  let offset = 0
  while (offset < bytes.length) {
    const [spare, color, metal, rough, np, ni] = new Uint32Array(b, offset, 6)
    offset += 24
    const xyz = new Int16Array(b, offset, np)
    offset += 2 * (np + (np % 2))
    const indices = new Uint32Array(b, offset, ni)
    offset += 4 * ni
    const g = new T.BufferGeometry()
    g.setAttribute(
      'position',
      new T.BufferAttribute(
        Float32Array.from(xyz, (n) => n / 8000),
        3,
      ),
    )
    // A view into the inflation buffer would pin the entire file in RAM.
    g.setIndex(
      new T.BufferAttribute(
        np / 3 <= 65535 ? new Uint16Array(indices) : indices.slice(),
        1,
      ),
    )
    g.computeVertexNormals()
    groups[spare].add(
      new T.Mesh(
        g,
        new T.MeshStandardMaterial({
          color,
          metalness: metal / 255,
          roughness: rough / 255,
        }),
      ),
    )
  }
  if (!groups[0].children.length) throw Error('Empty chassis')
  chassis.add(groups[0])
  gear.add(groups[1])
}
