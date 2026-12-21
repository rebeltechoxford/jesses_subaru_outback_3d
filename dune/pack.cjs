// Bake the same filtered chassis as the full viewer, in vehicle coordinates.
const fs = require('node:fs'),
  T = require('three'),
  { MeshoptSimplifier: opt } = require('meshoptimizer')
global.self = globalThis
global.ProgressEvent = class {}
// Preserve the base colors of textured paint, tire rubber and metals.
global.createImageBitmap = async (blob) => {
  const data = await require('sharp')(Buffer.from(await blob.arrayBuffer()))
    .resize(1, 1, { fit: 'fill' })
    .removeAlpha()
    .toColourspace('srgb')
    .raw()
    .toBuffer()
  return {
    width: 1,
    height: 1,
    average: Array.from(data, (n) => n / 255),
    close() {},
  }
}
global.Request = class extends Request {
  constructor(url, options) {
    super(new URL(url, 'https://local.test'), options)
  }
}
const fetchBlob = global.fetch
global.fetch = async (arg, ...opts) => {
  const u = new URL(arg.url || arg, 'https://local.test')
  if (u.protocol === 'blob:') return fetchBlob(arg, ...opts)
  if (u.host !== 'local.test') throw Error('Expected local model')
  return new Response(fs.readFileSync('dist' + u.pathname))
}
const bundle = require('esbuild').buildSync({
  entryPoints: ['dune/chassis.js'],
  bundle: true,
  platform: 'node',
  format: 'cjs',
  external: ['three'],
  write: false,
})
const api = {}
new Function('require', 'module', bundle.outputFiles[0].text)(require, api)
async function bake() {
  const chassis = new T.Group(),
    spare = new T.Group()
  await opt.ready
  await api.exports.full(chassis, spare)
  let total = 0,
    retained = 0
  const batches = new Map()
  for (const parent of [chassis, spare]) {
    parent.updateMatrixWorld(true)
    for (const m of parent.children) {
      const g = m.geometry,
        mat = m.material
      const key = JSON.stringify([
        parent === spare,
        mat.color
          .clone()
          .multiply(
            new T.Color()
              .fromArray(mat.map?.image?.average || [1, 1, 1])
              .convertSRGBToLinear(),
          )
          .getHex(),
        mat.metalness * (mat.metalnessMap?.image?.average?.[2] ?? 1),
        mat.roughness * (mat.roughnessMap?.image?.average?.[1] ?? 1),
      ])
      if (!batches.has(key)) batches.set(key, { p: [], i: [] })
      const { p, i } = batches.get(key),
        pos = g.attributes.position
      const points = [],
        known = new Map(),
        remap = new Uint32Array(pos.count),
        v = new T.Vector3()
      for (let j = 0; j < pos.count; j++) {
        v.fromBufferAttribute(pos, j).applyMatrix4(m.matrixWorld)
        const x = Math.round(8000 * v.x),
          y = Math.round(8000 * v.y),
          z = Math.round(8000 * v.z)
        if (!(Math.max(Math.abs(x), Math.abs(y), Math.abs(z)) < 32768))
          throw Error(m.name + ' overflow ' + v.toArray())
        const hash = (x * 65536 + y) * 65536 + z
        if (!known.has(hash)) {
          known.set(hash, points.length / 3)
          points.push(x, y, z)
        }
        remap[j] = known.get(hash)
      }
      let idx = g.index
        ? Uint32Array.from(g.index.array, (k) => remap[k])
        : remap
      total += idx.length / 3
      if (idx.length > 90)
        idx = opt.simplify(
          idx,
          Float32Array.from(points),
          3,
          Math.max(36, 3 * Math.floor(idx.length / 36)),
          6,
          ['ErrorAbsolute'],
        )[0]
      retained += idx.length / 3
      const map = new Map()
      for (let j of idx) {
        if (!map.has(j)) {
          map.set(j, p.length / 3)
          p.push(points[j * 3], points[j * 3 + 1], points[j * 3 + 2])
        }
        i.push(map.get(j))
      }
    }
  }
  const pieces = []
  for (const [key, { p, i }] of batches) {
    const [spare, rgb, metal, rough] = JSON.parse(key)
    pieces.push(
      Buffer.from(
        new Uint32Array([
          +spare,
          rgb,
          Math.round(metal * 255),
          Math.round(rough * 255),
          p.length,
          i.length,
        ]).buffer,
      ),
    )
    if (p.length % 2) p.push(0)
    pieces.push(
      Buffer.from(Int16Array.from(p).buffer),
      Buffer.from(Uint32Array.from(i).buffer),
    )
  }
  const bytes = require('node:zlib').gzipSync(Buffer.concat(pieces), {
    level: 6,
  })
  console.log({ total, retained, batches: batches.size, bytes: bytes.length })
  fs.writeFileSync('dune/chassis.bin', bytes)
}
bake().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
