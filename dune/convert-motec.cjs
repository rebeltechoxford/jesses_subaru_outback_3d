// Usage: node dune/convert-motec.cjs path/to/extracted/STP/files
const fs = require('node:fs'),
  path = require('node:path')
require('occt-import-js')().then((occt) => {
  const out = []
  const numbers = (arr, C = Uint32Array) =>
    out.push(Buffer.from(new C(arr).buffer))
  for (const f of ['C127 USB.stp', '41400 KEYPAD 15 Mounting Model.stp']) {
    const file = fs.readFileSync(path.join(process.argv[2], f))
    const r = occt.ReadStepFile(file, {
      linearUnit: 'millimeter',
      linearDeflectionType: 'absolute_value',
      linearDeflection: 0.085,
      angularDeflection: 0.38,
    })
    if (!r.success) throw new Error(f)
    numbers([r.meshes.length])
    for (const m of r.meshes) {
      const p = m.attributes.position.array,
        n = m.attributes.normal?.array || [],
        ix = m.index.array
      numbers([p.length, n.length, ix.length])
      numbers(p, Float32Array)
      numbers(n, Float32Array)
      numbers(ix)
    }
  }
  fs.writeFileSync('dune/motec.bin', Buffer.concat(out))
})
