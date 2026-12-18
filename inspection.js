import {
  BufferGeometry,
  Float32BufferAttribute,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  MeshBasicMaterial,
  SphereGeometry,
  Vector3,
  Quaternion,
  DoubleSide,
} from "three";
import report from "./clearance-report.json";

const toScene = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
const names = {
  "forward.sleeve": "Forward bushing",
  "trailing.sleeve": "Rear bushing",
  ball: "Front ball joint",
  tieHole: "Steering arm",
  collar: "Inner tie rod",
  "eye.sleeve": "Damper eye",
  "control0.inner.sleeve": "Upper arm · inner",
  "control0.ball": "Upper ball joint",
  "control1.inner.sleeve": "Front lateral · inner",
  "control1.ball": "Lateral ball joint",
  "control2.inner.sleeve": "Rear lateral · inner",
  "control2.outer.sleeve": "Rear lateral · outer",
  "control3.inner.sleeve": "Trailing link · inner",
  "control3.outer.sleeve": "Trailing link · outer",
};
// Limit highlighted geometry to the wheel opening. The intersection report uses the full meshes.
function patch(source, center, material) {
  const g = source.geometry,
    attr = g.attributes.position,
    p = new Vector3(),
    coords = [];
  source.updateMatrix();
  for (let i = 0; i < (g.index?.count ?? attr.count); i += 3) {
    const row = [];
    let near = false;
    for (let j = i; j < i + 3; j++) {
      p.fromBufferAttribute(attr, g.index ? g.index.getX(j) : j).applyMatrix4(
        source.matrix,
      );
      near ||= p.distanceToSquared(center) < 0.54 ** 2;
      row.push(...p.toArray());
    }
    if (near) coords.push(...row);
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new Float32BufferAttribute(coords, 3));
  geometry.computeVertexNormals();
  const m = new Mesh(geometry, material);
  m.userData.patch = true;
  return m;
}
export function inspection({ root, panel, refresh }) {
  const get = (s) => panel.querySelector(s),
    lift = get("[data-travel]"),
    steer = get("[data-steer]"),
    pivot = get("[data-pivot]");
  const contactMat = new MeshBasicMaterial({
    color: 0xff432d,
    depthTest: false,
    depthWrite: false,
  });
  const pivotMat = new MeshBasicMaterial({
    color: 0xffb23d,
    depthTest: false,
    depthWrite: false,
  });
  const ghost = new MeshStandardMaterial({
    color: 0x935239,
    transparent: true,
    opacity: 0.32,
    side: DoubleSide,
    depthWrite: false,
  });
  const tireMat = new MeshStandardMaterial({
    color: 0x1a3043,
    transparent: true,
    opacity: 0.34,
    depthWrite: false,
    roughness: 0.6,
  });
  const sphere = new SphereGeometry(0.011, 16, 12),
    dots = [],
    patches = new Map();
  let sources, parts, current;
  function setup(ref, frames) {
    sources = new Map(
      [...ref.children, ...frames].map((m) => [m.userData.occurrence, m]),
    );
    parts = new Map(root.children.map((m) => [m.userData.occurrence, m]));
  }
  function marker(pos, mat) {
    let m = dots.find((m) => !m.visible);
    if (!m) {
      m = new Mesh(sphere, mat);
      m.userData.patch = true;
      m.renderOrder = 10;
      dots.push(m);
      root.add(m);
    }
    m.material = mat;
    m.visible = true;
    m.position.copy(pos);
  }
  function pivotList(key) {
    const prefix = "running." + key + ".";
    return [...parts]
      .filter(([id, m]) => id.startsWith(prefix) && m.userData.pivotMM)
      .map(([id, m]) => ({
        id: id.slice(prefix.length),
        p: m.userData.pivotMM,
      }));
  }
  function update(group, axle, side) {
    const sweep = group === "clearance",
      pins = group === "pivots",
      front = axle === "front";
    steer.closest("label").hidden = !sweep || !front;
    lift.closest(".ref-row").hidden = !sweep;
    pivot.closest(".ref-row").hidden = !pins;
    if (!sweep && !pins) return;
    const key = axle + "." + side,
      sign = side === "LH" ? 1 : -1;
    if (pins) {
      const list = pivotList(key);
      if (current !== key) {
        pivot.replaceChildren(
          ...list.map(({ id }) => new window.Option(names[id] || id, id)),
        );
        current = key;
      }
      const { id, p } = list.find((item) => item.id === pivot.value);
      marker(toScene(p), pivotMat);
      const source = front
        ? "FS-2"
        : id === "control3.inner.sleeve"
          ? "RS-10"
          : "RS-3";
      return [
        p.map((x) => x.toFixed(1)).join(" / ") + " mm",
        "Estimated X left, Y aft, Z up. " +
          (front
            ? "Axis uses 5°05′ caster and 12°20′ inclination."
            : id === "control0.inner.sleeve" || id === "control1.inner.sleeve"
              ? "Centered on the modeled subframe ears."
              : "Link arrangement from Subaru’s rear suspension drawing."),
        source,
        front ? 1 : source === "RS-10" ? 36 : 29,
      ];
    }
    const row =
      report[key].samples[
        (front ? Number(steer.value) + 8 : 0) * 4 + lift.selectedIndex
      ];
    get("[data-angle]").textContent = Number(row.angle.toFixed(2)) + "°";
    const cap = toScene([594 * sign, 76, 926]);
    const ball = front
      ? toScene(parts.get("running." + key + ".ball").userData.pivotMM)
      : new Vector3();
    const rot = new Quaternion().setFromAxisAngle(
      cap.clone().sub(ball).normalize(),
      (row.angle * Math.PI) / 180,
    );
    const displacement = ball.clone().sub(ball.clone().applyQuaternion(rot));
    displacement.y += row.lift / 1000;
    const transform = new Matrix4().compose(
      displacement,
      rot,
      new Vector3(1, 1, 1),
    );
    for (const m of root.children) {
      if (!m.visible || m.userData.patch) continue;
      const { part, occurrence } = m.userData;
      if (part === "wheel") {
        if (!occurrence.endsWith(".tire") && !occurrence.endsWith(".barrel")) {
          m.visible = false;
          continue;
        }
        m.material = tireMat;
      }
      if (part === "tie") {
        if (row.lift) {
          m.visible = false;
          continue;
        }
        const a = toScene([340 * sign, 168, 377]),
          b = toScene([705 * sign, 155, 365]);
        const moved = a.clone();
        moved.x += row.rackMM / 1000;
        m.quaternion.setFromUnitVectors(
          b.clone().sub(a).normalize(),
          b.applyMatrix4(transform).sub(moved).normalize(),
        );
        m.position.copy(moved).sub(a.applyQuaternion(m.quaternion));
      } else if (!["arm", "rearLinks", "joint", "stabilizer"].includes(part)) {
        m.updateMatrix();
        m.applyMatrix4(transform);
      } else if (row.lift) m.visible = false;
    }
    for (const id of [...row.body, ...row.structure]) {
      const cache = key + "." + id;
      if (!patches.has(cache)) {
        const overlay = patch(
          sources.get(id),
          toScene([sign * 775, front ? 0 : 2740, 350.9]),
          ghost,
        );
        patches.set(cache, overlay);
        root.add(overlay);
      }
      patches.get(cache).visible = true;
    }
    for (const pt of row.points) marker(toScene(pt), contactMat);
    const areas = [
      row.body.length ? "body" : "",
      row.structure.length ? "structure" : "",
    ]
      .filter(Boolean)
      .join(" and ");
    return [
      areas ? "Tire intersects " + areas : "No sampled tire contact",
      (areas ? "Red dots mark model intersections. " : "") +
        (row.lift ? "Rigid height offset only. " : "") +
        (front
          ? "Steering uses an estimated tie rod. "
          : "Rear liner is approximate. ") +
        "Physical clearance unverified.",
      front ? "PS-2" : "RS-3",
      front ? 451 : 29,
    ];
  }
  for (const el of [lift, pivot, steer]) el.oninput = () => refresh(true);
  return {
    setup,
    update,
    reset() {
      lift.value = "0";
      steer.value = "0";
    },
  };
}
