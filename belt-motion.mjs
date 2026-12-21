// ME(H6DO)-48, figures ME-03362 and ME-00474. Crank-local millimetres.
// Signed pitch radii in belt order. The two negative radii run on the back.
// Idler and arm offsets are reconstructed to fit the nominal 1,625 mm loop.
export const wheels = [
  [-164.087, 164.087, 58.114], // steering pump
  [41, 114, -38.743], // smooth idler
  [-25.069, 189.156, 29.65], // alternator
  [142.437, 165.226, 55], // compressor
  [0, 0, 71.5], // crank
  [-85, 72.928, -38.743], // automatic tensioner
];
export const pivot = [-92, 104];
const tau = 2 * Math.PI;
const beltY = -268,
  samples = 800,
  quad = 48;

function ease(t, start, end) {
  const s = Math.min(1, Math.max(0, (t - start) / (end - start)));
  return s * s * (3 - 2 * s);
}

function arm(angle) {
  const dx = wheels[5][0] - pivot[0],
    dz = wheels[5][1] - pivot[1];
  const c = Math.cos(angle),
    s = Math.sin(angle);
  return [pivot[0] + dx * c + dz * s, pivot[1] + dz * c - dx * s];
}

// Each consecutive pair of pitch circles shares a common tangent.
// Adjacent opposite signs select the internal tangent, as on the car.
function route(guides, axial) {
  const bearings = guides.map(([x, z, r], i) => {
    const [u, v, q] = guides[(i + 1) % 6];
    const d = Math.hypot(u - x, v - z);
    if (d < Math.abs(r - q)) throw Error("Incompatible belt guides");
    return Math.atan2(v - z, u - x) + Math.acos((r - q) / d);
  });
  const segments = [];
  guides.forEach(([x, z, r], i) => {
    const j = (i + 1) % 6;
    const [u, v, q] = guides[j],
      y = axial[i];
    const a = bearings[(i + 5) % 6],
      b = bearings[i];
    const wrap = ((a - b) * Math.sign(r) + tau * 2) % tau;
    segments.push({ arc: true, x, z, y, r, a, len: wrap * Math.abs(r) });
    const c = Math.cos(b),
      s = Math.sin(b);
    const run = Math.hypot(u - x + (q - r) * c, v - z + (q - r) * s);
    segments.push({
      x: x + r * c,
      z: z + r * s,
      y,
      c,
      s,
      run,
      dy: axial[j] - y,
      bow: i === 2 || i === 3,
      len: run,
    });
  });
  return segments;
}
const seatedLength = route(wheels, Array(6).fill(beltY)).reduce(
  (s, v) => s + v.len,
  0,
);
const sine = Array.from(
  { length: quad },
  (_, i) => Math.sin((tau * (i + 0.5)) / quad) ** 2,
);

// Two circular bends of opposite curvature give the belt room to slide
// forward. The 13 mm straight ends keep the ribs aligned while seated.
// Distribute the remaining slack over the two long unobstructed spans.
const pad = 13;
function fitBows(segments) {
  let fixed = 0,
    straight = 0;
  const free = [];
  for (const v of segments) {
    if (v.bow) {
      free.push(v);
      straight += v.run;
      continue;
    }
    if (v.dy) {
      const run = v.run - 2 * pad;
      v.radius = (run * run + v.dy * v.dy) / (4 * Math.abs(v.dy));
      v.len = 2 * pad + 4 * v.radius * Math.atan(Math.abs(v.dy) / run);
    }
    fixed += v.len;
  }
  const need = (seatedLength - fixed) / straight;
  if (need < 0.9999999) throw Error("Insufficient slack for this belt pose");
  let low = 0,
    high = 2;
  for (let i = 0; i < 24; i++) {
    const k = (low + high) / 2;
    let d = 0;
    for (const q of sine) d += Math.sqrt(1 + k * k * q);
    if (d < need * quad) low = k;
    else high = k;
  }
  const table = [0];
  for (const q of sine)
    table.push(table.at(-1) + Math.sqrt(1 + high * high * q) / quad);
  for (const v of free) {
    v.table = table.map((d) => d * v.run);
    v.len = v.table.at(-1);
    v.slope = high;
  }
  return fixed + straight * table.at(-1);
}

// Invert the integrated arclength along curved spans. The local basis
// follows the bend so the belt retains its width while crossing a rim.
function point(v, d) {
  let x,
    y,
    z,
    c,
    s,
    dy = 0;
  if (v.arc) {
    const a = v.a - d / v.r;
    c = Math.cos(a);
    s = Math.sin(a);
    x = v.x + v.r * c;
    z = v.z + v.r * s;
    y = v.y;
  } else {
    let u = d / v.run;
    if (v.table) {
      let i = 0,
        j = quad;
      while (j - i > 1) {
        const m = (i + j) >> 1;
        if (v.table[m] <= d) i = m;
        else j = m;
      }
      u = (i + (d - v.table[i]) / (v.table[j] - v.table[i])) / quad;
    }
    let a = 0,
      s1 = v.run * u,
      y1 = 0;
    if (v.dy) {
      const reverse = d > v.len / 2;
      const dist = reverse ? v.len - d : d;
      a = Math.max(0, dist - pad) / v.radius;
      s1 = Math.min(pad, dist) + v.radius * Math.sin(a);
      a *= Math.sign(v.dy);
      y1 = Math.sign(v.dy) * v.radius * (1 - Math.cos(a));
      if (reverse) {
        s1 = v.run - s1;
        y1 = v.dy - y1;
      }
    }
    const bow = v.bow ? ((v.run * v.slope) / tau) * (1 - Math.cos(tau * u)) : 0;
    x = v.x + s1 * v.s + bow * v.c;
    z = v.z - s1 * v.c + bow * v.s;
    y = v.y + y1;
    const slope = v.bow ? v.slope * Math.sin(tau * u) : 0;
    const planar = Math.sqrt(1 + slope * slope);
    c = (v.c - v.s * slope) / planar;
    s = (v.s + v.c * slope) / planar;
    dy = Math.tan(a);
  }
  const inv = 1 / Math.sqrt(1 + dy * dy);
  return [
    [x, y, z],
    { width: [-s * dy * inv, inv, c * dy * inv], radial: [c, 0, s] },
  ];
}

// Estimated inspection choreography only. Reinstall by reversing t.
// 0–.12 seat tool, .12–.34 turn clockwise, .34–.52 slip the idler,
// .52–.72 lift the ribbed runs, .72–.86 return the arm, .86–.93
// withdraw the tool, .93–1 carry the freed loop away from the engine.
export function beltPose(t) {
  t = Math.max(0, Math.min(1, t));
  const turn = ease(t, 0.12, 0.34);
  const angle = (Math.PI / 6) * (turn - ease(t, 0.72, 0.86));
  const tension = arm(angle);
  const physical = wheels.slice();
  physical[5] = [...tension, wheels[5][2]];
  const guide = physical.map((w) => w.slice());
  // After slipping off, the relaxed belt does not chase the returning arm.
  guide[5] = [...arm((Math.PI / 6) * turn), wheels[5][2]];
  // The loop first slides clear of the idler, then draws inward by 12 mm.
  // That slack lets the ribs rise over the outer flanges on the four
  // grooved pulleys. These guide radii affect the belt only.
  const free = ease(t, 0.45, 0.52) - ease(t, 0.72, 0.81);
  const lift = ease(t, 0.52, 0.59) - ease(t, 0.72, 0.81);
  const idler = ease(t, 0.34, 0.45);
  const rest = ease(t, 0.59, 0.72);
  const carry = ease(t, 0.93, 1);
  guide[1][2] += 12 * free;
  guide[1][2] -= 0.15 * (ease(t, 0.32, 0.34) - ease(t, 0.45, 0.47));
  guide[5][2] -= 0.15 * lift;
  for (const i of [0, 2, 3, 4]) guide[i][2] += 3.85 * lift;
  const axial = guide.map(
    (_, i) => beltY - 33 * (i === 1 ? idler : rest) - 70 * carry,
  );
  const segments = route(guide, axial);
  const length = fitBows(segments);
  const points = [],
    frames = [];
  let k = 0,
    offset = 0;
  for (let i = 0; i < samples; i++) {
    const d = (i * length) / samples;
    while (d - offset > segments[k].len) {
      offset += segments[k++].len;
    }
    const [p, frame] = point(segments[k], d - offset);
    points.push(p);
    frames.push(frame);
  }
  return { points, frames, tension, angle, length, wheels: physical };
}

// Check the motion against the nominal wheel envelopes. This only tests
// sampled geometry and the modeled tool path, not actual tension or access.
export function checkBeltMotion(steps = 200) {
  let minFlange = Infinity,
    minSocket = Infinity,
    minEdge = Infinity;
  let maxLengthError = 0,
    maxChordLoss = 0,
    minSeat = Infinity;
  for (let k = 0; k <= steps; k++) {
    const t = k / steps;
    const { points, frames, wheels: physical, length } = beltPose(t);
    maxLengthError = Math.max(maxLengthError, Math.abs(length - seatedLength));
    let polygon = 0;
    for (let i = 0; i < samples; i++) {
      const j = (i + 1) % samples;
      const [x, y, z] = points[i],
        { width: w, radial: r } = frames[i];
      const ds = points[j].map((a, b) => a - points[i][b]);
      const chord = Math.hypot(...ds);
      polygon += chord;
      // Neither edge of the strip can reverse through a tight bend.
      for (const h of [-2.9, 2.15])
        for (const b of [-10.6, 10.6]) {
          let along = 0;
          for (let q = 0; q < 3; q++)
            along +=
              ds[q] *
              (ds[q] +
                b * (frames[j].width[q] - w[q]) +
                h * (frames[j].radial[q] - r[q]));
          minEdge = Math.min(minEdge, along / chord);
        }
      for (let m = 0; m < 6; m++) {
        const [X, Z, R] = physical[m],
          d = Math.hypot(x - X, z - Z);
        if (m === 5 && t <= 0.93) minSocket = Math.min(minSocket, d);
        if (d > Math.abs(R) + 16) continue;
        // Bound all six ribs with a continuous 2.90 mm inner envelope.
        const inner = R > 0 ? -2.9 : 2.15;
        for (let a = 0; a <= 40; a++) {
          const b = -10.6 + 0.53 * a;
          const dy = Math.abs(y + b * w[1] - beltY);
          if (dy > 13.2) continue;
          const rho = Math.hypot(
            x + b * w[0] + inner * r[0] - X,
            z + b * w[2] + inner * r[2] - Z,
          );
          minSeat = Math.min(
            minSeat,
            rho - (Math.abs(R) + inner * Math.sign(R)),
          );
          if (R > 0 && dy >= 11.05 && dy <= 12.55)
            minFlange = Math.min(minFlange, rho - R - 0.5);
        }
      }
    }
    maxChordLoss = Math.max(maxChordLoss, length - polygon);
  }
  if (
    !(
      maxLengthError < 0.001 &&
      maxChordLoss < 0.12 &&
      minSeat > -0.0001 &&
      minFlange > 0.4 &&
      minSocket > 21 &&
      minEdge > 1
    )
  )
    throw Error("Belt motion outside reference envelopes");
  return {
    poses: steps + 1,
    samples,
    seatedLength,
    maxLengthError,
    maxChordLoss,
    minSeat,
    minFlange,
    minSocket,
    minEdge,
  };
}
