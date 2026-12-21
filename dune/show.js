import { loadCAD } from './motec.js'
import { ids, outfit } from './extras.js'
import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { full } from './chassis.js'

import { compact } from './compact.js'
const status = document.getElementById('status')
const options = new URLSearchParams(location.search)
const safe = !__AUDIT__ && options.has('safe')
const hd = __AUDIT__ || (!safe && options.has('hd'))
if (safe) document.body.classList.add('safe')
const quality = document.getElementById('quality')
quality.textContent = safe
  ? 'Load cockpit & gear'
  : hd
    ? 'Use standard'
    : 'Full detail'
quality.href = (hd || safe ? './' : '?hd') + location.hash
function fail(message) {
  status.textContent = message + ' '
  const retry = document.createElement('a')
  retry.href = (hd ? './' : location.pathname) + location.hash
  retry.textContent = hd ? 'Retry in standard' : 'Retry'
  retry.onclick = (e) => {
    if (!hd) {
      e.preventDefault()
      location.reload()
    }
  }
  status.append(retry)
  if (!safe) {
    const low = document.createElement('a')
    low.textContent = 'Chassis only'
    low.href = '?safe'
    status.append(' · ', low)
  }
  if (!status.isConnected) document.body.append(status)
}
let renderer
try {
  renderer = new T.WebGLRenderer({
    antialias: !safe && (hd || devicePixelRatio < 1.5),
    powerPreference: hd ? 'default' : 'low-power',
    alpha: true,
  })
} catch (e) {
  fail('WebGL 2 unavailable. Open in a 3D-capable browser.')
  throw e
}
renderer.domElement.addEventListener('webglcontextlost', () =>
  fail('Graphics memory lost.'),
)
renderer.setPixelRatio(Math.min(safe ? 1 : hd ? 1.75 : 1.25, devicePixelRatio))
renderer.toneMapping = T.ACESFilmicToneMapping
renderer.toneMappingExposure = 1.14
document.body.append(renderer.domElement)
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(32, 1, 0.025, 45),
  orbit = new OrbitControls(camera, renderer.domElement)
if (!safe) {
  const environment = new RoomEnvironment()
  const pmrem = new T.PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(environment, 0.04).texture
  pmrem.dispose()
  environment.dispose()
}
scene.environmentIntensity = 0.72
scene.add(new T.HemisphereLight(0xfff6eb, 0xc7a27b, safe ? 2.1 : 0.96))
const sun = new T.DirectionalLight(0xfff6e6, 2.25)
sun.position.set(4, 7, 3)
scene.add(sun)
const cage = new T.Group(),
  gear = new T.Group(),
  chassis = new T.Group()
scene.add(cage, gear, chassis)
const V = (x, y, z) => new T.Vector3(x, z, -y)
const mat = (color, metalness = 0.46, roughness = 0.45) =>
  new T.MeshStandardMaterial({ color, metalness, roughness })
const orange = mat(0xfa4107, 0.32, 0.32),
  graphite = mat(0x272a27),
  alloy = mat(0x959a8d, 0.76),
  lens = mat(0xffefbd, 0.12, 0.21)
const unit = new T.Vector3(0, 1, 0)
function mesh(parent, geo, m, p) {
  const obj = new T.Mesh(geo, m)
  obj.position.copy(V(...p))
  parent.add(obj)
  return obj
}
function bar(a, b, r = 0.028, m = orange, parent = cage) {
  const p = V(...a),
    q = V(...b),
    axis = q.clone().sub(p)
  const tube = mesh(
    parent,
    new T.CylinderGeometry(r, r, axis.length(), 18),
    m,
    a,
  )
  tube.name = JSON.stringify([a, b])
  tube.position.lerp(q, 0.5)
  tube.quaternion.setFromUnitVectors(unit, axis.normalize())
  return tube
}
function rail(pts, r, m, parent = cage) {
  pts.forEach((p, i) => {
    if (i) bar(pts[i - 1], p, r, m, parent)
    if (i && i < pts.length - 1)
      mesh(parent, new T.SphereGeometry(r || 0.028, 16, 10), m || orange, p)
  })
}
const box = (p, w, d, h, m, parent = cage) =>
  mesh(parent, new T.BoxGeometry(w, h, d), m, p)
for (const s of [-1, 1]) {
  const P = (x, y, z) => [x * s, y, z],
    A = P(0.85, 0.51, 0.5),
    B = P(0.71, 0.54, 1.02),
    C = P(0.56, 1.04, 1.57),
    D = P(0.56, 1.89, 1.57),
    E = P(0.895, 2.02, 0.5),
    F = P(0.69, 1.98, 1.05),
    G = P(0.69, 2.77, 1.01),
    H = P(0.66, 3.53, 0.885),
    I = P(0.75, 3.91, 0.68),
    J = P(0.73, 3.96, 0.49)
  rail([A, B, C, D, F, E, A], 0.032)
  rail([D, G, H, I, J])
  rail([F, G, P(0.798, 2.23, 0.815), E], 0.023)
  rail([A, P(0.835, 1.84, 0.86), F], 0.023)
  rail([B, P(0.785, 0.96, 0.83), E], 0.023)
  rail([
    B,
    P(0.64, 0.075, 1.025),
    P(0.58, -0.59, 0.95),
    P(0.53, -0.82, 0.68),
    P(0.61, -0.93, 0.53),
    P(0.61, -0.885, 0.34),
    P(0.69, -0.74, 0.45),
    P(0.58, -0.59, 0.95),
  ])
  rail(
    [P(0.61, -0.93, 0.53), P(0.72, -0.52, 0.975), P(0.78, 0.22, 1.0), A],
    0.019,
  )
  bar(C, [-s * 0.56, 1.89, 1.57], 0.017)
  bar(D, [-s * 0.69, 1.98, 1.05], 0.02)
  rail([P(0.62, 0.58, 0.41), P(0.64, 1.91, 0.41)], 0.026, graphite)
  box(P(0.38, 1.46, 0.41), 0.46, 0.65, 0.055, graphite)
}
for (const [w, y, z, r] of [
  [0.73, 3.96, 0.49, 0.033],
  [0.75, 3.91, 0.68, 0.024],
  [0.61, -0.93, 0.53, 0.033],
  [0.61, -0.885, 0.34, 0.028],
  [0.53, -0.82, 0.68, 0.022],
  [0.71, 0.54, 1.02, 0.028],
  [0.56, 1.04, 1.57, 0.03],
  [0.56, 1.89, 1.57, 0.03],
  [0.69, 1.98, 1.05, 0.032],
  [0.66, 3.53, 0.885, 0.03],
])
  bar([-w, y, z], [w, y, z], r)
box([0, 1.2, 0.362], 1.39, 1.43, 0.036, graphite)
box([0, 2.56, 0.905], 1.205, 1.22, 0.04, graphite)
for (let i = -4; i <= 4; i++)
  bar([i * 0.085, -0.92, 0.495], [i * 0.085, -0.894, 0.372], 0.011, alloy)

const shade = document.createElement('canvas')
shade.width = shade.height = 256
const ctx = shade.getContext('2d'),
  g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128)
g.addColorStop(0, '#241f16da')
g.addColorStop(0.56, '#312c2385')
g.addColorStop(1, '#51423100')
ctx.fillStyle = g
ctx.fillRect(0, 0, 256, 256)
const tex = new T.CanvasTexture(shade)
function shadow(x, y, w, d, opacity) {
  const m = mesh(
    scene,
    new T.PlaneGeometry(w, d),
    new T.MeshBasicMaterial({
      map: tex,
      opacity,
      transparent: true,
      depthWrite: false,
    }),
    [x, y, -0.004],
  )
  m.rotation.x = -Math.PI / 2
}
shadow(0, 1.28, 3.6, 6.35, 0.78)
for (const y of [0, 2.74])
  for (const x of [-0.775, 0.775]) shadow(x, y, 0.74, 1.08, 1)
let current = 0,
  spin = false,
  ready = false
function draw() {
  if (ready) renderer.render(scene, camera)
}
const buttons = [...document.querySelectorAll('#cameras button')]
function view(i) {
  current = i
  document.body.classList.toggle('instruments', i === 6 || i === 7)
  const wide = camera.aspect > 1.18,
    dashX = wide ? 0.322 : 0.4
  camera.fov =
    i >= 6
      ? Math.max(
          i === 6 ? 38 : 35,
          (2 *
            Math.atan(
              (i === 6 ? (wide ? 0.798 : 0.441) : 0.35) / camera.aspect,
            ) *
            180) /
            Math.PI,
        )
      : i === 4
        ? camera.aspect < 0.85
          ? 98
          : 76
        : i === 5
          ? Math.max(55, (2 * Math.atan(0.39 / camera.aspect) * 180) / Math.PI)
          : 32
  if (i === 8) camera.fov = 56
  const radio = document.getElementById('hand')
  radio.hidden = ![3, 5, 8, 9].includes(i)
  if (i === 9)
    camera.fov = Math.max(
      46,
      (2 * Math.atan(0.34 / camera.aspect) * 180) / Math.PI,
    )
  radio.textContent =
    i === 3
      ? 'Antennas ↗'
      : i === 9
        ? 'Rear view ↗'
        : i === 5
          ? 'Midland ↗'
          : 'Icom ↗'
  radio.onclick = () => view(i === 3 ? 9 : i === 9 ? 3 : i === 5 ? 8 : 5)
  camera.updateProjectionMatrix()
  document.getElementById('drive').hidden = i < 4 || i === 9
  document.body.classList.toggle('inside', i > 3)
  if (i >= 4) {
    orbit.minDistance = 0.07
    orbit.target.copy(
      i === 6
        ? V(dashX, 0.866, 0.98)
        : i === 7
          ? V(0.208, 0.867, 0.98)
          : i === 4
            ? V(0.32, 0.77, 0.94)
            : V(-0.084, 0.894, 0.826),
    )
    camera.position.copy(
      i === 6
        ? V(dashX, 1.118, 0.98)
        : i === 7
          ? V(0.208, 1.101, 0.98)
          : i === 4
            ? V(0.408, 1.47, 1.336)
            : V(-0.066, 1.338, 0.987),
    )
    if (i === 8) {
      orbit.target.copy(V(-0.268, 0.87, 0.985))
      camera.position.copy(V(-0.259, 1.133, 1.009))
    }
    if (i === 9) {
      orbit.target.copy(V(0.06, 2.811, 1.322))
      camera.position.copy(V(1.44, 4.014, 1.967))
    }
    if (spin) document.querySelector('#spin').click()
    if (!gear.visible) document.querySelector('#equipment').click()
    orbit.update()
  } else {
    orbit.minDistance = 0.23
    const target = [
      V(0, 1.3, 0.77),
      V(0.21, 1.23, 0.91),
      V(0, 1.3, 0.934),
      V(0, 1.42, 0.967),
    ][i]
    const dir = [
      V(0.94, -1, 0.49),
      V(0.74, -0.52, 0.62),
      V(1, 0, 0.06),
      V(-0.78, 1, 0.58),
    ][i].normalize()
    const distance = Math.max(
      [8.1, 3.75, 8.2, 8.8][i] *
        Math.min(1.27, 1 + 0.23 * Math.max(0, camera.aspect - 1.45)),
      [8.25, 4.35, 10.65, 8.3][i] / camera.aspect,
    )
    camera.position.copy(target).addScaledVector(dir, distance)
    orbit.target.copy(target)
    orbit.update()
  }
  buttons.forEach((b, j) => b.setAttribute('aria-pressed', i === j))
  draw()
}
function resize() {
  renderer.setSize(innerWidth, innerHeight)
  camera.aspect = innerWidth / innerHeight
  camera.updateProjectionMatrix()
  view(current)
}
orbit.maxPolarAngle = 1.64
orbit.minDistance = 0.55
orbit.maxDistance = 35
orbit.addEventListener('change', draw)
onresize = resize
resize()
buttons.forEach((b, i) => (b.onclick = () => view(i)))
function step() {
  if (spin) {
    orbit.update()
    requestAnimationFrame(step)
  }
}
document.querySelectorAll('#modes button').forEach(
  (b, i) =>
    (b.onclick = () => {
      const on = b.getAttribute('aria-pressed') !== 'true'
      b.setAttribute('aria-pressed', on)
      if (i < 2) [cage, gear][i].visible = on
      else if (i === 3) {
        scene.environmentIntensity = on ? 0.23 : 0.72
        sun.intensity = on ? 0.25 : 2.25
        document.body.classList.toggle('lit', on)
        gear.traverse((m) => {
          if (m.isSprite) m.visible = on
        })
      } else {
        orbit.autoRotate = spin = on
        orbit.autoRotateSpeed = 1.35
        step()
      }
      draw()
    }),
)
async function build() {
  const loader = new GLTFLoader()

  const missing = []
  async function attempt(name, fn, fallback) {
    for (let n = 0; n < 2; n++) {
      try {
        return await fn()
      } catch (err) {
        if (n === 0) {
          await new Promise((resolve) => setTimeout(resolve, 500))
          continue
        }
        console.warn(name, err)
        if (fallback) {
          missing.push(name)
          return fallback()
        }
        throw Error(name + ' failed to load')
      }
    }
  }
  await attempt('Chassis', () =>
    hd ? full(chassis, gear) : compact(chassis, gear),
  )
  ready = true
  draw()
  if (safe) {
    status.remove()
    return
  }
  status.classList.add('progress')
  const tasks = [
    ['Icom', () => new T.TextureLoader().loadAsync('./id5200.png?v=4')],
    ['Midland', () => new T.TextureLoader().loadAsync('./midland.jpg?v=4')],
    ['MoTeC', loadCAD],
    ...['bucket', 'sports-steering-wheel', 'jerry-can', ...ids].map((name) => [
      name,
      () => loader.loadAsync('./' + name + '.glb?v=4').then((g) => g.scene),
      () => new T.Group(),
    ]),
  ]
  const parts = []
  let next = 0,
    done = 0
  const update = () =>
    (status.textContent = 'Loading gear · ' + done + ' / ' + tasks.length)
  update()
  async function worker() {
    while (next < tasks.length) {
      const i = next++
      parts[i] = await attempt(...tasks[i])
      done++
      update()
    }
  }
  const jobs = await Promise.allSettled([worker(), worker()])
  for (const job of jobs) if (job.status === 'rejected') throw job.reason
  const [radioMap, handheldMap, cad, seat, wheel, can, ...models] = parts
  for (const s of [-1, 1]) {
    const chair = seat.clone()
    chair.position.copy(V(s * 0.38, 1.43, 0.945))
    chair.scale.set(0.475, 0.525, 0.535)
    chair.traverse((m) => {
      if (m.isMesh) m.userData.part = 'bucket'
    })
    gear.add(chair)
  }
  wheel.position.copy(V(0.41, 1.254, 0.835))
  wheel.rotation.y = Math.PI
  wheel.rotation.x = 0.54
  gear.add(wheel)
  can.traverse((m) => {
    if (m.isMesh) m.material.color.set(0x6e803e)
  })
  can.position.copy(V(0.355, 2.323, 0.932))
  can.rotation.y = Math.PI / 2
  gear.add(can)
  for (const y of [2.225, 2.416])
    rail(
      [
        [0.252, y, 0.933],
        [0.252, y, 1.312],
        [0.451, y, 1.312],
        [0.451, y, 0.933],
      ],
      0.011,
      graphite,
      gear,
    )
  outfit({
    radioMap,
    handheldMap,
    cad,
    camera,
    canvas: renderer.domElement,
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
  })
  if (__AUDIT__) require('./audit.js').audit(scene, cage, orange)
  if (missing.length) fail('Missing ' + missing.join(', '))
  else status.remove()
  const start = [
    'orbit',
    'cockpit',
    'side',
    'rear',
    'driver',
    'radio',
    'dash',
    'keys',
    'midland',
    'aerials',
  ].indexOf(location.hash.slice(1))
  view(Math.max(0, start))
}
build().catch((e) => {
  console.error(e)
  fail(e.message || 'Model unavailable')
})
