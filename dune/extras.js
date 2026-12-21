import { handheld } from './midland.js'
import { aerials } from './aerials.js'
import { icom } from './radio.js'
import { motec } from './motec.js'
import * as T from 'three'
export const ids = [
  'headlight',
  'spotlight',
  'tail-light',
  'automatic-gear-selector',
  'car-pedals',
  'handbrake-lever',
  'rearview-mirror',
  'side-mirror',
  'toolbox',
  'shovel',
  'work-lamp',
]

// Remove the tripods, third pedal from the prop meshes.
function trim(model, keep) {
  model.updateMatrixWorld(true)
  model.traverse((o) => {
    if (!o.isMesh) return
    const g = o.geometry,
      p = g.attributes.position,
      v = new T.Vector3(),
      idx = []
    for (let i = 0; i < (g.index?.count || p.count); i += 3) {
      const tri = [0, 1, 2].map((j) => (g.index ? g.index.getX(i + j) : i + j))
      const points = tri.map((k) =>
        v.fromBufferAttribute(p, k).applyMatrix4(o.matrixWorld).clone(),
      )
      if (keep(points)) idx.push(...tri)
    }
    g.setIndex(idx)
  })
}
export function outfit({
  radioMap,
  handheldMap,
  cad,
  camera,
  canvas: surface,
  models,
  gear,
  cage,
  bar,
  box,
  mat,
  mesh,
  V,
  graphite,
  alloy,
  orange,
  draw,
  wheel,
  hd,
}) {
  const stock = Object.fromEntries(ids.map((k, i) => [k, models[i]]))
  for (const [id, y] of [
    ['work-lamp', 1.012],
    ['spotlight', 1.13],
  ])
    trim(stock[id], (ps) => ps.every((p) => p.y >= y))
  trim(
    stock['car-pedals'],
    (ps) => !ps.every((p) => p.x < -0.065 && p.z > -0.09),
  )
  const place = (id, pos, scale = 1, yaw = 0, color = 0xeeeeee) => {
    const root = stock[id].clone()
    root.position.copy(V(...pos))
    root.rotation.y = yaw
    root.scale.set(...(Array.isArray(scale) ? scale : [scale, scale, scale]))
    root.traverse((m) => {
      if (m.isMesh) {
        m.userData.part = id
        m.material = m.material.clone()
        m.material.color.multiply(new T.Color(color))
      }
    })
    gear.add(root)
    return root
  }
  const rod = (a, b, r, m = graphite) => bar(a, b, r, m, gear)
  const slab = (p, w, d, h, m = graphite) => box(p, w, d, h, m, gear)
  const red = mat(0xd62c10, 0.38, 0.3),
    black = mat(0x101317, 0.12, 0.55),
    web = mat(0x181c20, 0.04, 0.84),
    thread = mat(0xf7a51c, 0.1, 0.65)
  web.side = T.DoubleSide
  // Rolled edge webbing with contrasting piping.
  function strap(pts, width, axis) {
    const c = new T.CatmullRomCurve3(pts.map((p) => V(...p))),
      v = [],
      ix = [],
      edges = [[], []]
    c.getPoints(36).forEach((p, i) => {
      const tangent = c.getTangent(i / 36),
        normal = new T.Vector3().crossVectors(tangent, axis).normalize()
      const across = new T.Vector3().crossVectors(normal, tangent).normalize()
      for (let k = 0; k < 5; k++) {
        const q = p
          .clone()
          .addScaledVector(across, (width * (k - 2)) / 4)
          .addScaledVector(normal, 0.0018 * (1 - Math.abs(k - 2) / 2))
        v.push(...q.toArray())
        if (k === 0 || k === 4) edges[k / 4].push(q)
        const a = i * 5 + k
        if (k && i) ix.push(a - 6, a - 5, a, a - 6, a, a - 1)
      }
    })
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(v, 3))
    g.setIndex(ix)
    g.computeVertexNormals()
    mesh(gear, g, web, [0, 0, 0])
    for (const e of edges)
      mesh(
        gear,
        new T.TubeGeometry(new T.CatmullRomCurve3(e), 36, 0.0012, 5),
        thread,
        [0, 0, 0],
      )
  }
  for (const x of [-0.38, 0.38]) {
    for (const s of [-1, 1]) {
      const p = (a, b, c) => [x + s * a, b, c]
      strap(
        [
          p(0.09, 1.863, 1.105),
          p(0.09, 1.845, 1.149),
          p(0.09, 1.72, 1.202),
          p(0.09, 1.611, 1.207),
          p(0.09, 1.58, 1.166),
          p(0.1, 1.557, 1.03),
          p(0.091, 1.508, 0.858),
          p(0.024, 1.353, 0.757),
        ],
        0.059,
        new T.Vector3(1, 0, 0),
      )
      strap(
        [
          p(0.014, 1.353, 0.748),
          p(0.127, 1.37, 0.78),
          p(0.202, 1.392, 0.806),
          p(0.256, 1.415, 0.74),
          p(0.261, 1.446, 0.47),
        ],
        0.05,
        new T.Vector3(0, 1, 0.3),
      )
      strap(
        [
          p(0.015, 1.35, 0.748),
          p(0.05, 1.28, 0.708),
          p(0.052, 1.081, 0.741),
          p(0.052, 1.068, 0.47),
        ],
        0.033,
        new T.Vector3(1, 0, 0),
      )
      for (const z of [1.024, 1.057, 1.076])
        slab(p(0.1, 1.545 + (z - 1.03) * 0.45, z), 0.073, 0.011, 0.008, alloy)
      for (const k of [-0.034, 0.034])
        slab(p(0.1 + k, 1.555, 1.05), 0.007, 0.012, 0.057, alloy).rotation.x =
          -0.42
      slab(p(0.056, 1.348, 0.76), 0.029, 0.016, 0.052, alloy)
      rod(p(0.26, 1.445, 0.47), p(0.26, 1.445, 0.425), 0.013)
    }
    rod([x, 1.365, 0.757], [x, 1.332, 0.757], 0.048, alloy)
    rod([x, 1.331, 0.757], [x, 1.32, 0.757], 0.04, black)
    slab([x, 1.314, 0.757], 0.058, 0.012, 0.014, red).rotation.z = 0.6
  }
  rod([-0.647, 1.845, 1.125], [0.647, 1.845, 1.125], 0.021)
  for (const s of [-1, 1])
    rod([s * 0.635, 1.845, 1.125], [s * 0.635, 1.929, 1.125], 0.014)
  // Cap the harness beam and connect the rack, mirror and lamp plinths.
  for (const s of [-1, 1]) {
    rod([s * 0.635, 1.93, 1.125], [s * 0.641, 1.937, 1.125], 0.016)
    slab([s * 0.4, 1.04, 1.61], 0.07, 0.04, 0.016)
    rod([s * 0.466, 3.49, 0.909], [s * 0.466, 3.49, 0.965], 0.013)
    slab([s * 0.466, 3.509, 0.923], 0.078, 0.102, 0.016)
    slab([s * 0.44, 3.91, 0.706], 0.128, 0.038, 0.004, alloy)
    // Two under-tray rails and risers.
    slab([s * 0.459, 2.614, 0.868], 0.056, 1.25, 0.034)
    for (const y of [2.2, 3.064]) slab([s * 0.459, y, 0.772], 0.05, 0.06, 0.164)
  }
  rod([0, 1.08, 1.518], [0, 1.063, 1.545], 0.01)
  const lights = []
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext('2d'),
    fade = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  for (const [t, c] of [
    [0, '#fff'],
    [0.17, '#ffffffb0'],
    [0.36, '#ffffff44'],
    [1, '#ffffff00'],
  ])
    fade.addColorStop(t, c)
  ctx.fillStyle = fade
  ctx.fillRect(0, 0, 128, 128)
  const glow = new T.CanvasTexture(canvas)
  function flare(p, size, color) {
    const o = new T.Sprite(
      new T.SpriteMaterial({
        map: glow,
        blending: T.AdditiveBlending,
        color,
        opacity: 0.85,
        transparent: true,
        depthWrite: false,
      }),
    )
    o.scale.setScalar(size)
    o.position.copy(V(...p))
    gear.add(o)
    o.visible = document.body.classList.contains('lit')
    lights.push(o)
  }
  slab([0, 1.04, 1.632], 1.065, 0.109, 0.029)
  for (const x of [-0.455, -0.273, -0.091, 0.091, 0.273, 0.455]) {
    place('work-lamp', [x, 1.08, 1.215], 0.425, 0, 0xb6b2a1)
    flare([x, 0.997, 1.71], 0.42, Math.abs(x) > 0.4 ? 0xffaa33 : 0xfff6dd)
  }
  for (const s of [-1, 1]) {
    place(
      'headlight',
      [s * 0.333, -0.947, 0.699],
      [s * 0.69, 0.72, 0.54],
      0,
      0xaaaaaa,
    )
    slab([s * 0.333, -0.916, 0.631], 0.22, 0.084, 0.135)
    for (const u of [-0.068, 0.017])
      flare([s * (0.333 + u), -1.042, 0.771], 0.41, 0xffe4b5)
    place(
      'tail-light',
      [s * 0.44, 3.906, 0.718],
      [s * 0.72, 0.75, 0.61],
      Math.PI,
      0xff8682,
    )
    slab([s * 0.44, 3.91, 0.711], 0.208, 0.08, 0.011)
    flare([s * 0.48, 4.019, 0.773], 0.44, 0xff1910)
    place(
      'side-mirror',
      [s * 0.835, 0.697, 1.081],
      [-s * 0.86, 0.86, 0.86],
      Math.PI + s * 0.25,
      0x8d8d8d,
    )
    rod([s * 0.708, 0.671, 1.12], [s * 0.75, 0.69, 1.12], 0.014)
    place(
      'spotlight',
      [s * 0.466, 3.49, 0.52],
      [0.369, 0.37, 0.19],
      Math.PI + s * 0.24,
      0x656361,
    )
    flare([s * 0.49, 3.598, 1.056], 0.28, 0xffb33c)
  }
  place('rearview-mirror', [0, 1.08, 1.41], 1, Math.PI, 0.0 + 0x989898)
  place('toolbox', [-0.36, 2.263, 0.926], 0.847, Math.PI, 0xbf7162)
  place('shovel', [0, 3.205, 0.932], 0.95, 0, 0xc6976a)
  slab([0, 3.205, 0.905], 1.202, 0.135, 0.04)
  for (const x of [-0.315, 0.234]) slab([x, 3.21, 0.982], 0.037, 0.142, 0.107)
  slab([0, 1.174, 0.535], 0.237, 0.686, 0.301)
  const selector = place(
    'automatic-gear-selector',
    [0.05, 1.055, 0.686],
    1,
    Math.PI,
    0xa9a9a9,
  )
  place('handbrake-lever', [-0.062, 1.245, 0.686], 0.92, 0, 0xafadaa)
  handheld({ gear, mat, mesh, tex: handheldMap })
  place('car-pedals', [0.457, 0.688, 0.437], 0.94, Math.PI, 0x888888)
  slab([0.095, 0.765, 0.948], 1.036, 0.123, 0.177, mat(0x393c3c, 0.19, 0.66))
  slab([0.095, 0.821, 1.038], 1.047, 0.084, 0.014, black)
  aerials({ mesh, gear, V, rod, slab, mat, alloy, black })
  slab([0, 0.849, 0.836], 0.157, 0.083, 0.018)
  slab([0, 0.845, 0.913], 0.15, 0.033, 0.018, black)
  for (const x of [-0.36, 0.52]) rod([x, 0.745, 0.863], [x, 0.694, 0.39], 0.018)
  function face(p, w, h, W, H, circle = false) {
    const c = document.createElement('canvas')
    c.width = W
    c.height = H
    const tex = new T.CanvasTexture(c)
    tex.colorSpace = T.SRGBColorSpace
    tex.anisotropy = 4
    const geo = circle
      ? new T.CircleGeometry(w / 2, 64)
      : new T.PlaneGeometry(w, h)
    const obj = mesh(
      gear,
      geo,
      new T.MeshBasicMaterial({
        map: tex,
        transparent: !circle,
        depthWrite: circle,
        toneMapped: false,
      }),
      p,
    )
    obj.rotation.y = Math.PI
    return { obj, tex, ctx: c.getContext('2d') }
  }
  const transmit = icom({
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
  })
  const dash = motec({
    cad,
    gear,
    mesh,
    mat,
    face,
    draw,
    camera,
    canvas: surface,
  })
  const buttons = [...document.querySelectorAll('#drive button')],
    out = document.querySelector('output')
  let mode = 0,
    mph = 0,
    gas = false,
    brake = false,
    running = false
  selector.updateMatrixWorld(true)
  const lever = []
  selector.traverse((m) => {
    if (!m.isMesh) return
    const p = m.geometry.attributes.position,
      v = new T.Vector3()
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld)
      if (v.y > 0.744)
        lever.push([p, i, v.clone(), m.matrixWorld.clone().invert()])
    }
  })
  function render() {
    const rev = gas
      ? mode === 3
        ? 1.8 + (mph % 22) / 5
        : 4.5
      : 0.85 + mph * 0.018
    Object.assign(dash.state, { rpm: rev * 1000, mph, gear: 'PRND'[mode] })
    dash.paint()
    out.value = Math.round(mph) + ' mph'
    draw()
  }
  function shift(i) {
    if (mph > 0.5) return
    mode = i
    for (const [p, k, v, inv] of lever) {
      const t = v.clone()
      t.z += (1.5 - mode) * 0.021
      t.applyMatrix4(inv)
      p.setXYZ(k, t.x, t.y, t.z)
      p.needsUpdate = true
    }
    buttons
      .slice(0, 4)
      .forEach((b, j) => b.setAttribute('aria-pressed', j === mode))
    render()
  }
  function tick() {
    const max = mode === 3 ? 96 : mode === 1 ? 16 : 0
    mph = T.MathUtils.clamp(
      mph + (brake ? -5 : gas && dash.state.running ? 1.8 : -0.65),
      0,
      max,
    )
    render()
    running = gas || mph > 0
    if (running) setTimeout(tick, 70)
  }
  buttons.forEach((b, i) => {
    if (i < 4) {
      b.onclick = () => shift(i)
      return
    }
    function hold(on) {
      b.setAttribute('aria-pressed', on)
      if (i === 6) {
        transmit(on)
        draw()
        return
      }
      if (i === 4) gas = on
      else brake = on
      if (!running) tick()
    }
    b.onpointerdown = (e) => {
      b.setPointerCapture(e.pointerId)
      hold(true)
    }
    b.onlostpointercapture = () => hold(false)
    b.onkeydown = (e) => {
      if (e.key === ' ' || e.key === 'Enter') hold(true)
    }
    b.onkeyup = b.onblur = () => hold(false)
  })
  shift(0)
  welds(cage, orange, hd)
}

// Scalloped mesh around each tube near its junctions.
function welds(cage, orange, hd) {
  const bead = new T.MeshStandardMaterial({
    color: 0xb09174,
    metalness: 0.8,
    roughness: 0.32,
  })
  for (const part of [...cage.children]) {
    if (part.material !== orange || part.geometry.type !== 'CylinderGeometry')
      continue
    const { height, radiusTop: r } = part.geometry.parameters
    for (const s of [-1, 1]) {
      const g = new T.TorusGeometry(
          r - 0.00035,
          0.0025,
          hd ? 9 : 5,
          hd ? 144 : 72,
        ),
        p = g.attributes.position
      for (let i = 0; i < p.count; i++) {
        const a = Math.atan2(p.getY(i), p.getX(i)),
          phase = 36 * a + 420 * p.getZ(i),
          k = 1 + 0.022 * Math.cos(phase)
        p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * 1.34)
      }
      g.computeVertexNormals()
      g.rotateX(Math.PI / 2)
      const ring = new T.Mesh(g, bead)
      ring.quaternion.copy(part.quaternion)
      ring.position
        .set(0, s * (height / 2 - 0.034), 0)
        .applyQuaternion(part.quaternion)
        .add(part.position)
      ring.userData.weld = true
      ring.name = 'bead ' + part.name
      cage.add(ring)
    }
  }
}
