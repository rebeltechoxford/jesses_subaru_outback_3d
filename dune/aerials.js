import * as T from 'three'

// Display-only aerials. Each cable ends at its own deck feed-through.
export function aerials({ mesh, gear, V, rod, slab, mat, alloy, black }) {
  const rubber = mat(0x161719, 0.13, 0.63),
    steel = mat(0x6d7074, 0.68, 0.32),
    signal = mat(0xff5a0c)
  function cable(pts, r, m, res = 44) {
    const curve = new T.CatmullRomCurve3(pts.map((p) => V(...p)))
    return mesh(gear, new T.TubeGeometry(curve, res, r, 10), m, [0, 0, 0])
  }
  for (const [x, y, stub] of [
    [-0.55, 3.064, false],
    [0.55, 3.064, false],
    [0.548, 2.29, true],
  ]) {
    const s = Math.sign(x),
      p = (z) => [x, y, z]
    slab(p(0.93), 0.089, 0.092, 0.01, steel)
    for (const dx of [-0.034, 0.034])
      for (const dy of [-0.035, 0.035])
        mesh(gear, new T.CylinderGeometry(0.005, 0.005, 0.007, 6), alloy, [
          x + dx,
          y + dy,
          0.938,
        ])
    for (const [z, z2, r, m] of [
      [0.935, 0.951, 0.033, black],
      [0.951, 0.958, 0.03, alloy],
      [0.958, 0.982, 0.024, rubber],
      [0.982, 0.988, 0.022, steel],
      [0.988, 0.993, 0.02, signal],
    ])
      rod(p(z), p(z2), r, m)
    if (stub) {
      mesh(
        gear,
        new T.CylinderGeometry(0.008, 0.018, 0.132, 32),
        rubber,
        p(1.059),
      )
      for (let i = 0; i < 6; i++)
        rod(
          p(0.995 + i * 0.006),
          p(0.998 + i * 0.006),
          0.019 - i * 0.0004,
          black,
        )
      mesh(gear, new T.SphereGeometry(0.008, 22, 14), rubber, p(1.125))
    } else {
      rod(p(0.993), p(1.089), 0.009, steel)
      cable(
        Array.from({ length: 193 }, (_, i) => [
          x + 0.011 * Math.sin((i * Math.PI) / 8),
          y + 0.011 * Math.cos((i * Math.PI) / 8),
          0.997 + i * 0.00046,
        ]),
        0.0028,
        alloy,
        240,
      )
      rod(p(1.085), p(1.136), 0.011, rubber)
      const tip = [x + s * 0.062, y + 0.108, 2.025]
      cable(
        [
          p(1.134),
          [x + s * 0.012, y + 0.021, 1.425],
          [x + s * 0.033, y + 0.066, 1.786],
          tip,
        ],
        0.0032,
        black,
      )
      mesh(gear, new T.SphereGeometry(0.007, 16, 12), signal, tip)
    }
    const end = [x - s * 0.025, y - 0.172, 0.936]
    cable(
      [
        [x, y - 0.027, 0.944],
        [x, y - 0.054, 0.946],
        [x - s * 0.031, y - 0.109, 0.932],
        end,
      ],
      0.003,
      rubber,
    )
    rod([end[0], end[1], 0.926], end, 0.011, black)
  }
}
