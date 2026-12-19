// Engine-local Y becomes -Z in Three. AVCS inputs are crank degrees.
import { Vector3, Quaternion } from "three";
const front = new Vector3(0, 0, -1);
export function valveLift(g, cycle, firing, advance) {
  const t =
    (((cycle + advance - firing - g.mid + 1080) % 720) - 360) / (2 * g.half);
  return Math.max(0, g.rise * Math.max(0, 1 - t * t) ** g.exponent - g.lash);
}
export function valvePose(layout) {
  const spin = new Quaternion(),
    c = new Vector3();
  const lifts = Array(24).fill(0);
  const axes = layout.valves.map(
    ({ axis: [x, y, z] }) => new Vector3(x, z, -y),
  );
  const phases = { intake: 0, exhaust: 0 };
  let angle = 0;
  function update(theta, intake, retard) {
    angle = theta;
    phases.intake = intake;
    phases.exhaust = -retard;
    layout.valves.forEach(({ kind, n }, i) => {
      lifts[i] = valveLift(
        layout.events[kind],
        theta,
        layout.firing.indexOf(n) * 120,
        phases[kind],
      );
    });
  }
  function place({ o, base, orientation }) {
    const m = o.userData,
      i = m.valveId,
      g = layout.events[m.kind];
    const phase = phases[m.kind];
    o.position.copy(base);
    o.quaternion.copy(orientation);
    switch (m.motion) {
      case "lift":
        o.position.addScaledVector(axes[i], (m.initial - lifts[i]) * 0.001);
        break;
      case "spring":
        o.morphTargetInfluences[0] = (lifts[i] - m.initial) / g.lift;
        o.frustumCulled = false;
        break;
      case "pin":
      case "stator":
      case "cam": {
        c.set(
          layout.banks[m.channel].k * layout.camX * 0.001,
          (m.kind === "intake" ? 1 : -1) * layout.camZ * 0.001,
          0,
        );
        spin.setFromAxisAngle(
          front,
          ((angle + (m.motion === "stator" ? 0 : phase)) * Math.PI) / 360,
        );
        o.position.sub(c).applyQuaternion(spin).add(c);
        o.quaternion.premultiply(spin);
        if (m.motion === "pin" && phase !== 0) o.position.z += 0.00132;
        break;
      }
    }
  }
  return { update, place, lifts };
}
