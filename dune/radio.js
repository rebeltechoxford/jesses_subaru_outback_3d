import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

// Vehicle axes in metres. The two case sizes exclude knobs and connectors.
export function icom({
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
  block([0, 0.785, 0.953], 0.15, 0.151, 0.04, 0.004)
  for (let i = -8; i <= 8; i++)
    block([i * 0.008, 0.715, 0.976], 0.004, 0.028, 0.011, 0.001, graphite)
  block([0, 0.874, 0.953], 0.15, 0.0272, 0.05, 0.006)
  block([0, 0.888, 0.957], 0.099, 0.004, 0.031, 0.002, black)
  const lcd = face([0, 0.8902, 0.957], 0.093, 0.026, 950, 260)
  function display(tx) {
    const c = lcd.ctx
    c.fillStyle = tx ? '#ffae6e' : '#d4e6cf'
    c.fillRect(0, 0, 950, 260)
    c.fillStyle = '#1a2924'
    c.textAlign = 'left'
    for (const i of [0, 1]) {
      const x = 16 + i * 475
      c.font = 'bold 37px monospace'
      c.fillText(
        i ? 'FM   DUP  TONE' : tx ? 'TX    MAIN    FM' : 'RX    MAIN    FM',
        x,
        48,
      )
      c.font = 'bold 110px monospace'
      c.fillText(i ? '446.000' : '146.520', x, 170)
      for (let j = 0; j < 20; j++) c.fillRect(x + j * 19, 202, 14, 16 + j)
    }
    lcd.tex.needsUpdate = true
  }
  display(false)
  const label = (p, w, h, text) => {
    const { ctx: c, tex } = face(p, w, h, 176, 80)
    c.fillStyle = '#eee'
    c.textAlign = 'center'
    c.font = 'bold 57px Arial'
    c.fillText(text, 88, 60, 165)
    tex.needsUpdate = true
  }
  for (const s of [-1, 1]) {
    for (const [x, z, r, d] of [
      [0.052, 0.935, 0.008, 0.016],
      [0.054, 0.96, 0.005, 0.012],
      [0.03, 0.935, 0.004, 0.008],
    ]) {
      rod([s * x, 0.886, z], [s * x, 0.89 + d, z], r, black)
      rod([s * x, 0.89 + d, z], [s * x, 0.891 + d, z], r * 0.79, key)
      for (let j = 0; j < 16; j++) {
        const a = (j * Math.PI) / 8
        rod(
          [s * x + Math.cos(a) * r, 0.891, z + Math.sin(a) * r],
          [s * x + Math.cos(a) * r, 0.889 + d, z + Math.sin(a) * r],
          0.00051,
          graphite,
        )
      }
    }
    for (let i = 0; i < 3; i++) {
      const z = 0.969 - 0.009 * i
      block([s * 0.066, 0.889, z], 0.011, 0.004, 0.0065, 0.001, key)
      label([s * 0.066, 0.8911, z], 0.009, 0.004, ['MAIN', 'V/M', 'CALL'][i])
    }
  }
  for (let j = -2; j <= 2; j++) {
    block([j * 0.011, 0.889, 0.935], 0.0095, 0.004, 0.0065, 0.001, key)
    label(
      [j * 0.011, 0.8911, 0.935],
      0.009,
      0.004,
      ['LOW', 'MONI', 'MENU', 'MW', 'SCAN'][j + 2],
    )
  }
  label([0.066, 0.888, 0.937], 0.014, 0.006, 'ICOM')
  // HM-207, hanger and strain reliefs
  const x = -0.16
  block([x, 0.853, 0.939], 0.044, 0.053, 0.042, 0.004, alloy)
  block([x, 0.889, 0.939], 0.059, 0.029, 0.094, 0.012, black)
  block([x, 0.903, 0.941], 0.055, 0.009, 0.086, 0.007, shell)
  block([x, 0.893, 0.895], 0.041, 0.023, 0.023, 0.006, black)
  const ptt = block([x + 0.03, 0.891, 0.957], 0.007, 0.017, 0.032, 0.003, key)
  for (const [row, names] of [
    'VFO MR CALL',
    '▲ F-1 F-2',
    '▼ CLR ENT',
    '1 2 3 A',
    '4 5 6 B',
    '7 8 9 C',
    '* 0 # D',
  ].entries()) {
    const keys = names.split(' ')
    keys.forEach((text, j) => {
      const u = x + (0.5 - (j + 0.5) / keys.length) * 0.046,
        z = 0.974 - row * 0.0103 - (row >= 3 ? 0.004 : 0),
        w = 0.041 / keys.length
      block([u, 0.908, z], w, 0.004, 0.0074, 0.0015, key)
      label([u, 0.9103, z], w * 0.87, 0.005, text)
    })
  }
  label([x, 0.9079, 0.899], 0.029, 0.006, 'ICOM  HM-207')
  for (let i = 0; i < 6; i++)
    rod(
      [x, 0.893, 0.887 - i * 0.003],
      [x, 0.893, 0.884 - i * 0.003],
      0.009 - 0.0006 * i,
      black,
    )
  const plug = [-0.066, 0.859, 0.928]
  block(plug, 0.014, 0.017, 0.018, 0.002, black)
  const curve = new T.CatmullRomCurve3(
    [
      [-0.066, 0.859, 0.92],
      [-0.084, 0.881, 0.9],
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
