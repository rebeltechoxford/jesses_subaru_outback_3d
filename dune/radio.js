import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

// Vehicle axes in metres. The two case sizes exclude knobs and connectors.
export function icom({
  radioMap,
  gear,
  mesh,
  mat,
  rod,
  V,
  face,
  black,
  graphite,
  alloy,
}) {
  const shell = mat(0x222428, 0.16, 0.53),
    key = mat(0x36393d, 0.25, 0.38)
  const block = (p, w, d, h, r, m = shell) =>
    mesh(gear, new RoundedBoxGeometry(w, h, d, 3, r), m, p)
  for (const sign of [-1, 1]) {
    block([0.077 * sign, 0.85, 0.868], 0.004, 0.063, 0.057, 0.001, graphite)
    block([0.056 * sign, 0.853, 0.8465], 0.022, 0.04, 0.003, 0.001, black)
  }
  // ID-5200A chassis and remote control head.
  block([0, 0.806, 0.868], 0.15, 0.1715, 0.04, 0.004)
  for (let i = -8; i <= 8; i++)
    block([i * 0.008, 0.728, 0.891], 0.004, 0.028, 0.011, 0.001, graphite)
  block([0, 0.874, 0.953], 0.163, 0.0241, 0.0835, 0.006)
  const s = 0.163 / 956,
    h = 0.0835 / 490
  const photo = new T.MeshBasicMaterial({ map: radioMap, toneMapped: false })
  radioMap.colorSpace = T.SRGBColorSpace
  radioMap.anisotropy = 8
  function relief(outline, d, depth) {
    const path = new T.Shape(
      outline.map(([x, y]) => new T.Vector2((x - 601) * s, (619 - y) * h)),
    )
    const g = new T.ExtrudeGeometry(path, { bevelEnabled: false, depth })
    const { position: p, uv } = g.attributes
    for (let j = 0; j < p.count; j++)
      uv.setXY(j, (601 + p.getX(j) / s) / 1200, (581 + p.getY(j) / h) / 1200)
    mesh(gear, g, [photo, shell], [0, 0.8861 + d, 0.953]).rotation.y = Math.PI
  }
  relief(
    [
      [128, 465],
      [146, 420],
      [175, 399],
      [295, 379],
      [910, 379],
      [1030, 400],
      [1061, 426],
      [1075, 465],
      [1075, 795],
      [1057, 824],
      [1012, 853],
      [928, 863],
      [251, 863],
      [162, 839],
      [126, 803],
    ],
    -0.002,
    0.0022,
  )
  for (const [u, v, r] of [
    [201, 504, 53],
    [998, 504, 53],
    [202, 796, 58],
    [1000, 796, 58],
  ]) {
    const circle = (radius) =>
      Array.from({ length: 64 }, (_, j) => {
        const a = (j * Math.PI) / 32
        return [u + radius * Math.sin(a), v + radius * Math.cos(a)]
      })
    relief(circle(r), 0, 0.009)
    for (let j = 0; j < 48; j++) {
      const a = (j * Math.PI) / 24,
        x = (601 - u + r * Math.sin(a)) * s,
        z = 0.953 + (619 - v + r * Math.cos(a)) * h
      rod([x, 0.887, z], [x, 0.894, z], 0.00037, key)
    }
    if (v === 504) relief(circle(33), 0.009, 0.005)
  }
  for (const [u, v, w, b] of [
    [201, 606, 91, 39],
    [997, 606, 89, 37],
    [997, 669, 88, 39],
    ...[372, 485, 600, 715, 828].map((u) => [u, 816, 96, 60]),
  ])
    relief(
      [
        [-1, -1],
        [1, -1],
        [1, 1],
        [-1, 1],
      ].map(([i, j]) => [u + (w * i) / 2, v + (b * j) / 2]),
      0,
      0.002,
    )
  const info = face([0, 0.8866, 0.9649], 0.098, 0.04, 580, 238)
  const display = (tx) => {
    const c = info.ctx
    c.clearRect(0, 0, 580, 238)
    c.fillStyle = '#050608'
    c.fillRect(5, 112, 269, 95)
    c.fillRect(297, 144, 279, 82)
    c.fillStyle = '#eee'
    c.font = '26px Arial'
    c.fillText('Kirkland B', 45, 144)
    c.fillText('445.550', 45, 190)
    c.font = '38px Arial'
    c.fillText('146.010', 302, 191)
    if (tx) {
      c.fillStyle = '#cb281e'
      c.fillRect(3, 0, 72, 34)
      c.fillStyle = 'white'
      c.font = 'bold 26px Arial'
      c.fillText('TX', 18, 27)
      c.fillStyle = '#ff512c'
      for (let j = 0; j < 16; j++) c.fillRect(300 + j * 13, 214, 9, 14)
    }
    info.tex.needsUpdate = true
  }
  display(false)
  const x = -0.16
  // HM-232 hand mic on a separate clip.
  block([x, 0.853, 0.94], 0.044, 0.053, 0.043, 0.004, alloy)
  block([x, 0.889, 0.943], 0.062, 0.036, 0.079, 0.014, black)
  block([x, 0.893, 0.918], 0.051, 0.033, 0.054, 0.011, shell)
  block([x, 0.905, 0.953], 0.054, 0.011, 0.053, 0.005, key)
  for (let i = 0; i < 5; i++)
    block(
      [x, 0.911, 0.963 - 0.0067 * i],
      0.038 - 0.0012 * i,
      0.0026,
      0.003,
      0.001,
      black,
    )
  block([x, 0.893, 0.894], 0.025, 0.025, 0.021, 0.006, black)
  const ptt = block([x + 0.03, 0.891, 0.95], 0.007, 0.018, 0.037, 0.003, key)
  const logo = face([x, 0.9113, 0.974], 0.032, 0.009, 256, 72)
  logo.ctx.fillStyle = '#eee'
  logo.ctx.font = 'bold 55px Arial'
  logo.ctx.textAlign = 'center'
  logo.ctx.fillText('ICOM', 128, 57)
  for (let i = 0; i < 6; i++)
    rod(
      [x, 0.893, 0.887 - i * 0.003],
      [x, 0.893, 0.884 - i * 0.003],
      0.009 - 0.0006 * i,
      black,
    )
  const plug = [-0.061, 0.895, 0.868]
  block(plug, 0.014, 0.017, 0.018, 0.002, black)
  const curve = new T.CatmullRomCurve3(
    [
      [-0.061, 0.903, 0.868],
      [-0.088, 0.919, 0.867],
      [-0.119, 0.91, 0.823],
      [-0.148, 0.941, 0.72],
      [-0.194, 0.948, 0.649],
      [-0.225, 0.946, 0.684],
      [-0.215, 0.936, 0.756],
      [-0.17, 0.902, 0.835],
      [x, 0.893, 0.87],
    ].map((p) => V(...p)),
  )
  const frames = curve.computeFrenetFrames(900, false),
    points = []
  for (let i = 0; i <= 900; i++) {
    const t = i / 900,
      u = T.MathUtils.clamp((t - 0.14) / 0.7, 0, 1),
      a = 2 * Math.PI * 34 * u
    const r = 0.008 * Math.min(1, u * 24, (1 - u) * 24)
    points.push(
      curve
        .getPointAt(t)
        .addScaledVector(frames.normals[i], Math.cos(a) * r)
        .addScaledVector(frames.binormals[i], Math.sin(a) * r),
    )
  }
  class Cord extends T.Curve {
    getPoint(t, target = new T.Vector3()) {
      return target.copy(points[Math.round(900 * t)])
    }
    getPointAt(t, target) {
      return this.getPoint(t, target)
    }
    getTangentAt(t, target = new T.Vector3()) {
      const i = Math.round(t * 900)
      return target
        .subVectors(points[Math.min(900, i + 1)], points[Math.max(i - 1, 0)])
        .normalize()
    }
  }
  mesh(gear, new T.TubeGeometry(new Cord(), 900, 0.00215, 9), black, [0, 0, 0])
  return (on) => {
    ptt.position.x = x + (on ? 0.028 : 0.03)
    display(on)
  }
}
