import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

// Projection coordinates are on an 800-square reference grid. The original
// full resolution texture is sampled directly, including the raised details.
export function handheld({ gear, mat, mesh, tex }) {
  const rubber = mat(0x17181a, 0.14, 0.65),
    rim = mat(0x323437, 0.27, 0.48)
  const photo = new T.MeshBasicMaterial({ map: tex, toneMapped: false })
  tex.colorSpace = T.SRGBColorSpace
  tex.anisotropy = 8
  const s = 0.000235,
    loc = (x, y, d) => [
      -0.268 - (x - 400) * s,
      0.874 + d,
      0.953 - (y - 534) * s,
    ]
  function cut(points, d, height) {
    const shape = new T.Shape(
      points.map(([u, v]) => new T.Vector2((u - 400) * s, (534 - v) * s)),
    )
    const geo = new T.ExtrudeGeometry(shape, {
      bevelEnabled: false,
      depth: height,
    })
    const { position: p, uv } = geo.attributes
    for (let i = 0; i < p.count; i++)
      uv.setXY(i, (400 + p.getX(i) / s) / 800, (266 + p.getY(i) / s) / 800)
    const o = mesh(gear, geo, [photo, rubber], loc(400, 534, d))
    o.rotation.y = Math.PI
    o.userData.part = 'Midland GXT67 Pro'
  }
  function plate(l, t, r, b, d, h, k) {
    cut(
      [
        [l + k, t],
        [r - k, t],
        [r, t + k],
        [r, b - k],
        [r - k, b],
        [l + k, b],
        [l, b - k],
        [l, t + k],
      ],
      d,
      h,
    )
  }
  mesh(
    gear,
    new RoundedBoxGeometry(0.051, 0.108, 0.033, 4, 0.007),
    rubber,
    loc(400, 534, -0.023),
  )
  mesh(
    gear,
    new RoundedBoxGeometry(0.045, 0.084, 0.017, 3, 0.004),
    rim,
    loc(400, 553, -0.04),
  )
  mesh(
    gear,
    new RoundedBoxGeometry(0.06, 0.021, 0.04, 3, 0.004),
    rubber,
    loc(400, 741, -0.028),
  )
  for (const x of [284, 516])
    mesh(
      gear,
      new RoundedBoxGeometry(0.004, 0.03, 0.03, 3, 0.002),
      rim,
      loc(x, 715, -0.021),
    )
  cut(
    [
      [332, 309],
      [468, 309],
      [504, 335],
      [504, 728],
      [480, 759],
      [320, 759],
      [298, 730],
      [298, 334],
    ],
    -0.012,
    0.012,
  )
  plate(312, 362, 487, 498, 0, 0.0014, 10)
  for (const y of [383, 423, 464])
    plate(334, y - 10, 466, y + 10, 0.0014, 0.0024, 7)
  plate(316, 511, 485, 638, 0, 0.0012, 8)
  for (const [x, y] of [
    [343, 676],
    [400, 676],
    [457, 676],
    [343, 715],
    [457, 715],
  ])
    plate(x - 21, y - 13, x + 21, y + 13, 0, 0.0024, 5)
  for (const [x, top, bottom, r1, r2] of [
    [456, 31, 304, 22, 29],
    [349, 239, 295, 21, 29],
    [349, 294, 314, 25, 29],
    [456, 291, 314, 29, 33],
  ]) {
    mesh(
      gear,
      new T.CylinderGeometry(s * r1, s * r2, s * (bottom - top), 36),
      rubber,
      loc(x, (top + bottom) / 2, -0.017),
    )
  }
  for (let i = 0; i < 18; i++) {
    const a = (i * Math.PI) / 9
    mesh(
      gear,
      new T.CylinderGeometry(0.00034, 0.00034, 0.009, 6),
      rim,
      loc(349 + 24 * Math.cos(a), 267, -0.017 + 0.00565 * Math.sin(a)),
    )
  }
  mesh(
    gear,
    new RoundedBoxGeometry(0.004, 0.021, 0.014, 3, 0.002),
    rubber,
    loc(286, 429, -0.017),
  )
  for (let i = 0; i < 6; i++)
    mesh(
      gear,
      new T.BoxGeometry(0.002, 0.001, 0.013),
      rim,
      loc(279, 398 + i * 12, -0.017),
    )
}
