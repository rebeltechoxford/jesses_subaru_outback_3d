// EZ36D timing cutaway. Coordinates in the report are front-view X,Z millimetres.
import { Quaternion, Vector3 } from "three";
const front = new Vector3(0, 0, -1);
export function sampleChain(route, deg, j) {
  const a = route.samples,
    t = (j + route.offset / route.pitch + (deg * route.advance) / 360) * 12;
  const i = Math.floor(t),
    u = t - i,
    p = a[i % a.length],
    q = a[(i + 1) % a.length];
  return [p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])];
}
export function timingPose(layout) {
  const routes = new Map(layout.routes.map((r) => [r.key, r]));
  const spin = new Quaternion();
  const center = new Vector3();
  let last = -1;
  const points = {};
  return function place({ o, base, orientation }, cycle, mode) {
    const m = o.userData,
      bank = m.channel,
      route = routes.get(bank);
    const exploded = mode === "stack";
    const pump = mode === "pump";
    o.visible =
      mode === "all" ||
      mode === "crank" ||
      exploded ||
      mode === bank ||
      (mode === "closed" && bank === "pump");
    if (pump && (m.cover || /\.(pin|coupling)$/.test(m.occurrence)))
      o.visible = false;
    if (!o.visible) return;
    if (last !== cycle) {
      last = cycle;
      for (const r of routes.values())
        points[r.key] = Array.from({ length: r.count }, (_, i) =>
          sampleChain(r, cycle, i),
        );
    }
    if (m.link != null) {
      const row = points[bank],
        p = row[m.link],
        q = row[(m.link + 1) % route.count];
      o.position.set(p[0] / 1000, p[1] / 1000, 0);
      o.quaternion.setFromAxisAngle(
        front,
        -Math.atan2(q[1] - p[1], q[0] - p[0]),
      );
    } else {
      o.position.copy(base);
      o.quaternion.copy(orientation);
      if (m.orbit) {
        const gear = route?.gears.find((g) => g.key === m.orbit);
        center.set(
          (gear?.x ?? (m.orbit === "outer" ? -layout.pump.e : 0)) / 1000,
          (gear?.z ?? layout.idlerZ) / 1000,
          0,
        );
        spin.setFromAxisAngle(front, (cycle * m.rate * Math.PI) / 180);
        o.position.sub(center).applyQuaternion(spin).add(center);
        o.quaternion.premultiply(spin);
      }
    }
    if (exploded)
      o.position.z += { RH: 0.155, LH: 0.045, main: -0.065, pump: -0.195 }[
        bank
      ];
  };
}
