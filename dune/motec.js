import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

export async function loadCAD() {
  const res = await fetch('./motec.bin')
  if (!res.ok) throw new Error('MoTeC mounting meshes unavailable')
  const buf = await res.arrayBuffer()
  let off = 0
  const read = (n, type = Uint32Array) => {
    const v = new type(buf, off, n)
    off += 4 * n
    return v
  }
  return [0, 1].map(() =>
    Array.from({ length: read(1)[0] }, () => {
      const [lp, ln, li] = read(3),
        g = new T.BufferGeometry()
      g.setAttribute(
        'position',
        new T.BufferAttribute(read(lp, Float32Array), 3),
      )
      if (ln)
        g.setAttribute(
          'normal',
          new T.BufferAttribute(read(ln, Float32Array), 3),
        )
      g.setIndex(new T.BufferAttribute(read(li), 1))
      if (!ln) g.computeVertexNormals()
      return g
    }),
  )
}
export function motec({ cad, gear, mesh, mat, face, draw, camera, canvas }) {
  const dark = mat(0x191d21, 0.29, 0.5),
    rubber = mat(0x101214, 0.05, 0.68),
    leds = [],
    targets = [],
    caps = []
  const labels = [
    'IGNITION',
    'ACC',
    'LIGHTS',
    'RAIN',
    'START',
    'PREV',
    'NEXT',
    'FAN',
    'WATER',
    'WIPERS',
    'LEFT',
    'RIGHT',
    'MAIN',
    'LIFT',
    'TRANS',
  ]
  const active = [
    true,
    true,
    false,
    false,
    true,
    false,
    false,
    false,
    false,
    false,
    false,
    false,
    true,
    true,
    false,
  ]
  const lights = document.querySelector('#modes button:last-child')
  let page = 0,
    notice = '',
    timer
  const state = { rpm: 850, mph: 0, gear: 'P', running: true }
  // CAD coordinates are millimetres. Rotate the two manufacturer datums independently.
  cad[0].forEach((g, i) => {
    const m = mesh(
      gear,
      g,
      i > 0 && i < 17 ? new T.MeshBasicMaterial() : dark,
      [0.4981, 0.844, 0.92],
    )
    m.userData.part = 'C127 ' + i
    m.scale.setScalar(0.001)
    m.rotation.y = Math.PI
    if (i > 0 && i < 17) leds.push(m.material)
  })
  for (const g of cad[1]) {
    const m = mesh(gear, g, dark, [0.208, 0.849, 0.98])
    m.userData.part = '41400'
    m.rotation.x = -Math.PI / 2
    m.scale.setScalar(0.001)
  }
  const display = face([0.4, 0.8676, 0.9777], 0.1494, 0.0914, 960, 588)
  for (const [x, name] of [
    [0.4, 'MoTeC'],
    [0.326, 'C127'],
  ]) {
    const { ctx: c } = face([x, 0.869, 0.926], 0.022, 0.007, 256, 80)
    c.fillStyle = '#eee'
    c.font = 'italic bold 64px Arial'
    c.textAlign = 'center'
    c.fillText(name, 128, 62)
  }
  const keyShape = new RoundedBoxGeometry(0.021, 0.022, 0.006, 3, 0.002)
  for (let i = 0; i < 15; i++) {
    const x = 0.208 + 0.0248 * (2 - (i % 5)),
      z = 0.979 + 0.026 * (1 - Math.floor(i / 5))
    const cap = mesh(gear, keyShape, rubber, [x, 0.865, z])
    const label = face([x, 0.8682, z], 0.0204, 0.0216, 216, 228)
    label.obj.userData.id = i
    cap.userData.id = i
    targets.push(label.obj, cap)
    caps.push(label)
  }
  function key(i) {
    const { ctx: c, tex } = caps[i]
    c.clearRect(0, 0, 216, 228)
    c.fillStyle = i === 0 || i === 4 ? '#cd241e' : '#21242b'
    c.beginPath()
    c.roundRect(4, 29, 208, 196, 14)
    c.fill()
    for (let j = 0; j < 3; j++) {
      c.fillStyle =
        j === 0 && active[i]
          ? '#6ff5ab'
          : j === 2 && i === 4 && !active[4]
            ? '#ff4c22'
            : '#454c59'
      c.fillRect(22 + j * 61, 4, 44, 15)
    }
    c.fillStyle = c.strokeStyle = '#fff'
    c.font = 'bold 31px Arial'
    c.textAlign = 'center'
    c.lineWidth = 7
    c.lineCap = 'round'
    c.fillText(labels[i], 108, 206, 192)
    c.save()
    c.translate(108, 103)
    const path = (d, fill = false) => {
      const p = new Path2D(d)
      if (fill) c.fill(p)
      else c.stroke(p)
    }
    if (i < 2) path('M-11 -53H25L6 -9H30L-21 54L-7 7H-31Z', true)
    else if (i === 2 || i === 3) {
      if (i === 3) c.scale(-1, 1)
      path(
        'M-10 -38Q52 -40 52 0Q52 40 -10 38Z M-25 -26H-61 M-25 0H-61 M-25 26H-61',
      )
    } else if (i === 4) path('M0 -49V-7 M-20 -33A43 43 0 1 0 20 -33')
    else if (i === 5 || i === 6) {
      c.strokeRect(-56, -40, 112, 80)
      if (i === 6) c.scale(1, -1)
      path('M0 -28L33 2H14V27H-14V2H-33Z', true)
    } else if (i === 7) {
      for (let j = 0; j < 5; j++) {
        path('M0 -7C-22 -14 -35 -52 -7 -51Q14 -49 0 -7')
        c.rotate(Math.PI * 0.4)
      }
    } else if (i === 8)
      path('M0 -52C-9 -24 -35 -9 -35 14A35 35 0 0 0 35 14C35 -9 9 -24 0 -52Z')
    else if (i === 9)
      path('M-60 -28Q0 -59 60 -28L37 22Q0 6 -37 22Z M0 38L39 -23')
    else if (i < 12) {
      if (i === 11) c.scale(-1, 1)
      path('M-63 0L-13 -44V-15H56V15H-13V44Z', true)
    } else if (i < 14) {
      path(
        'M-37 42V-43H16V42Z M-26 -32H6V-7H-26Z M18 -4Q36 -6 32 21Q46 51 53 12V-23L39 -37',
      )
      c.font = 'bold 28px Arial'
      c.fillText(i === 12 ? 'M' : 'L', -10, 28)
    } else path('M-42 -38V38 M0 -38V38 M42 -38V0H-42')
    c.restore()
    tex.needsUpdate = true
  }
  function paint() {
    const { rpm, mph, gear: g, running } = state,
      { ctx: c, tex } = display
    const rev = running ? rpm : 0
    const txt = (
      str,
      x,
      y,
      size,
      color = '#fff',
      align = 'center',
      font = 'Arial',
    ) => {
      c.fillStyle = color
      c.textAlign = align
      c.font = 'bold ' + size + 'px ' + font
      c.fillText(str, x, y)
    }
    c.fillStyle = '#0a0f16'
    c.fillRect(0, 0, 960, 588)
    const amber = '#ffa32e',
      cyan = '#68d7fc',
      accent = active[3] ? cyan : amber
    if (active[0]) {
      const offset = -1.13 * Math.PI,
        arc = 1.26 * Math.PI
      c.lineWidth = 78
      for (const [n, col] of [
        [8000, '#e7e8ed'],
        [rev, accent],
      ]) {
        c.strokeStyle = col
        c.beginPath()
        c.arc(480, 303, 217, offset, offset + (arc * n) / 8000)
        c.stroke()
      }
      for (let j = 0; j <= 80; j++) {
        c.save()
        c.translate(480, 303)
        c.rotate(offset + (arc * j) / 80)
        c.fillStyle = '#171a1c'
        c.fillRect(211 + (j % 10 ? 13 : 0), -2, j % 10 ? 10 : 25, 4)
        c.restore()
        if (j % 10 === 0)
          txt(
            j / 10,
            480 + 197 * Math.cos(offset + (arc * j) / 80),
            313 + 197 * Math.sin(offset + (arc * j) / 80),
            34,
            '#111',
          )
      }
      txt(['RACE', 'ENGINE', 'TOUR'][page], 480, 195, 37, accent)
      txt(g, 480, 342, 173)
      txt(Math.round(rev) + ' RPM', 480, 387, 34)
      const items = [
        [
          ['OIL °F', running ? 202 : 0],
          ['TRANS °F', running ? 174 : 0],
          ['VOLTS', running ? '14.1' : '12.6'],
          ['WATER °F', running ? 186 : 0],
          ['OIL PSI', running ? Math.round(24 + rev * 0.008) : 0],
          ['FUEL %', 71],
        ],
        [
          ['BATTERY', running ? '14.1' : '12.6'],
          ['FAN', active[7] ? 'ON' : 'OFF'],
          ['ACC', active[1] ? 'ON' : 'OFF'],
          ['MAIN', active[12] ? 'ON' : 'OFF'],
          ['LIFT', active[13] ? 'ON' : 'OFF'],
          ['GEARBOX', active[14] ? 'ON' : 'OFF'],
        ],
        [
          ['LIGHTS', active[2] ? 'ON' : 'OFF'],
          ['RAIN', active[3] ? 'ON' : 'OFF'],
          ['WIPERS', active[9] ? 'ON' : 'OFF'],
          ['WATER', active[8] ? 'ON' : 'OFF'],
          ['FUEL %', 71],
          ['DRIVE', 'AWD'],
        ],
      ][page]
      items.forEach(([name, value], i) => {
        const x = i < 3 ? 26 : 934,
          a = i < 3 ? 'left' : 'right',
          y = 53 + (i % 3) * 116
        txt(name, x, y, 27, accent, a)
        txt(value, x, y + 68, 68, '#f2f5f6', a)
      })
      c.fillStyle = '#1c2430'
      c.fillRect(0, 416, 960, 172)
      txt(
        active[10] ? '◀' : 'EZ36',
        137,
        526,
        63,
        active[10] ? '#71ff9b' : accent,
      )
      txt(Math.round(mph) + ' MPH', 480, 537, 98)
      txt(
        active[11] ? '▶' : active[3] ? 'WET' : 'DRY',
        826,
        526,
        66,
        active[11] ? '#71ff9b' : accent,
      )
    }
    if (notice || !active[0]) {
      c.fillStyle = '#b72519'
      c.fillRect(0, 431, 960, 157)
      txt(notice || 'IGNITION OFF', 480, 534, 68)
    }
    leds.forEach((m, j) => {
      const k = j - 3
      m.color.setHex(
        k >= 0 && k < 10
          ? rev > 1400 + k * 550
            ? k < 5
              ? 0x64ff66
              : k < 8
                ? 0xffc426
                : 0xff3127
            : 0x353740
          : active[j < 3 ? 10 : 11]
            ? 0xffaa14
            : 0x323538,
      )
    })
    tex.needsUpdate = true
  }

  function press(i) {
    let msg = ''
    if (i === 2) lights.click()
    else if (i === 5 || i === 6) page = (page + (i === 6 ? 1 : 2)) % 3
    else if (i === 4) {
      if (!active[0]) msg = 'IGNITION OFF'
      else if (!['P', 'N'].includes(state.gear)) msg = 'SELECT P OR N'
      else active[4] = true
    } else {
      active[i] = !active[i]
      if (i === 0 && !active[0]) active[4] = false
      if (i === 10 || i === 11) active[21 - i] = false
    }
    state.running = active[0] && active[4]
    notice =
      msg ||
      (i === 5 || i === 6 ? '' : labels[i] + (active[i] ? ' ON' : ' OFF'))
    document.getElementById('feedback').textContent =
      notice || ['RACE', 'ENGINE', 'TOUR'][page]
    clearTimeout(timer)
    timer = setTimeout(() => {
      notice = ''
      paint()
      draw()
    }, 950)
    active.forEach((_, k) => key(k))
    paint()
    draw()
  }
  lights.addEventListener('click', () => {
    active[2] = document.body.classList.contains('lit')
    key(2)
    paint()
    draw()
  })
  active[2] = document.body.classList.contains('lit')
  active.forEach((_, i) => key(i))
  const ray = new T.Raycaster()
  let down = null
  canvas.addEventListener('pointerdown', (e) => {
    down = [e.clientX, e.clientY]
  })
  canvas.addEventListener('pointerup', (e) => {
    if (
      !gear.visible ||
      !down ||
      Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6
    )
      return
    down = null
    const b = canvas.getBoundingClientRect()
    ray.setFromCamera(
      {
        x: (2 * (e.clientX - b.left)) / b.width - 1,
        y: 1 - (2 * (e.clientY - b.top)) / b.height,
      },
      camera,
    )
    const hit = ray.intersectObjects(targets, false)[0]
    if (hit && hit.distance < 1) press(hit.object.userData.id)
  })
  return { state, paint }
}
