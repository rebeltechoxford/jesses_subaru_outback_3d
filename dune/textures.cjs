// Build small web textures *before* GLTFLoader decodes the accessory files.
// Preserve every non-image buffer view byte for byte, including UVs and indices.
const fs = require('node:fs')
const assert = require('node:assert/strict')
const sharp = require('sharp')
const align = (n) => (n + 3) & ~3
function parse(buf) {
  assert.equal(buf.readUInt32LE(0), 0x46546c67)
  assert.equal(buf.readUInt32LE(4), 2)
  assert.equal(buf.readUInt32LE(8), buf.length)
  const end = 20 + buf.readUInt32LE(12)
  const doc = JSON.parse(buf.subarray(20, end))
  assert.equal(doc.buffers.length, 1)
  const bytes = doc.bufferViews.map(({ byteOffset = 0, byteLength }) =>
    buf.subarray(end + 8 + byteOffset, end + 8 + byteOffset + byteLength),
  )
  return { doc, bytes }
}
function write(doc, bytes) {
  let n = 0
  bytes.forEach((v, i) => {
    Object.assign(doc.bufferViews[i], { byteOffset: n, byteLength: v.length })
    n += align(v.length)
  })
  doc.buffers[0].byteLength = n
  const json = Buffer.from(JSON.stringify(doc))
  const count = align(json.length),
    start = 28 + count
  const out = Buffer.alloc(start + n)
  ;[0x46546c67, 2, out.length, count, 0x4e4f534a].forEach((v, i) =>
    out.writeUInt32LE(v, i * 4),
  )
  json.copy(out, 20)
  out.fill(32, 20 + json.length, 20 + count)
  out.writeUInt32LE(n, start - 8)
  out.writeUInt32LE(0x004e4942, start - 4)
  bytes.forEach((v, i) => v.copy(out, start + doc.bufferViews[i].byteOffset))
  return out
}
async function optimize(target) {
  let before = 0,
    after = 0,
    count = 0
  for (const name of fs.readdirSync('dune').filter((n) => n.endsWith('.glb'))) {
    const { doc, bytes } = parse(fs.readFileSync('dune/' + name))
    const main = new Set(
      doc.materials.flatMap((m) => {
        const t = m.pbrMetallicRoughness?.baseColorTexture
        return t ? [doc.textures[t.index].source] : []
      }),
    )
    for (const [i, img] of doc.images.entries()) {
      const j = img.bufferView
      assert.equal(img.mimeType, 'image/jpeg')
      const { width, height } = await sharp(bytes[j]).metadata()
      before += width * height
      // Keep lettering and fabric grain for cockpit closeups.
      const size =
        /^(bucket|sports-steering-wheel|automatic-gear-selector|handbrake-lever)\./.test(
          name,
        )
          ? 512
          : 256
      const limit = main.has(i) ? size : size / 2
      const { data, info } = await sharp(bytes[j])
        .resize(limit, limit, { fit: 'inside', withoutEnlargement: true })
        .jpeg({ quality: 91, chromaSubsampling: '4:4:4' })
        .toBuffer({ resolveWithObject: true })
      bytes[j] = data
      after += info.width * info.height
      count++
    }
    const packed = write(doc, bytes)
    const roundtrip = parse(packed)
    roundtrip.bytes.forEach((v, i) => assert.ok(v.equals(bytes[i])))
    fs.writeFileSync(target + '/' + name, packed)
  }
  console.log('Embedded texture pixels', { count, before, after })
  assert.ok(after < 5000000, 'Accessory texture budget exceeded')
  await sharp('dune/midland.jpg')
    .resize(1024)
    .jpeg({ quality: 94 })
    .toFile(target + '/midland.jpg')
  await sharp('dune/id5200.png')
    .resize(1024)
    .png()
    .toFile(target + '/id5200.png')
}
module.exports = optimize
