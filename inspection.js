import {
  BufferGeometry,
  Float32BufferAttribute,
  Matrix4,
  CylinderGeometry,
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
export function patch(source, center, material) {
  const heel = source.userData.occurrence === "structure.ub.heelPan";
  // Section the actual floor behind the rear damper, retaining its three bores.
  function clip(poly, distance) {
    const out = [];
    for (let j = 0; j < poly.length; j++) {
      const a = poly[j],
        b = poly[(j + 1) % poly.length],
        da = distance(a),
        db = distance(b);
      if (da >= 0) out.push(a);
      if (da >= 0 !== db >= 0) out.push(a.clone().lerp(b, da / (da - db)));
    }
    return out;
  }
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
      if (heel) row.push(p.clone());
      else row.push(...p.toArray());
    }
    if (!near) continue;
    if (!heel) coords.push(...row);
    else {
      const polygon = clip(
        clip(row, (p) => p.x * Math.sign(center.x) - 0.336),
        (p) => -p.z - 2.597,
      );
      for (let j = 1; j + 1 < polygon.length; j++) {
        for (const point of [polygon[0], polygon[j], polygon[j + 1]])
          coords.push(...point.toArray());
      }
    }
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
  const linerMat = new MeshStandardMaterial({
    color: 0x404953,
    side: DoubleSide,
    roughness: 0.68,
    metalness: 0.11,
  });
  const innerMat = new MeshStandardMaterial({
    color: 0x7d8997,
    side: DoubleSide,
    roughness: 0.48,
    metalness: 0.43,
  });
  const sectionMat = new MeshStandardMaterial({
    color: 0x546879,
    side: DoubleSide,
    transparent: true,
    opacity: 0.37,
    depthWrite: false,
  });
  const targetMat = new MeshStandardMaterial({
    color: 0xffac53,
    side: DoubleSide,
    roughness: 0.47,
    metalness: 0.22,
  });
  const gaugeMat = new MeshBasicMaterial({
    color: 0xff8629,
    depthTest: false,
    depthWrite: false,
    transparent: true,
  });
  const closest = get("[data-closest]"),
    gauge = new Mesh(new CylinderGeometry(0.0035, 0.0035, 1, 12), gaugeMat);
  let sources, parts, current, sampleKey;
  closest.onclick = () => {
    const list = report[sampleKey].samples;
    const idx = list.reduce(
      (best, x, j) => (x.nearest.mm < list[best].nearest.mm ? j : best),
      0,
    );
    steer.value = list.length === 4 ? 0 : Math.floor(idx / 4) - 32;
    lift.value = String(list[idx].lift);
    refresh();
  };
  function context(id, mat, center = null) {
    const tag = id + (center ? center.x + ":" + center.z : "");
    if (!patches.has(tag)) {
      const source = sources.get(id);
      const m = center
        ? patch(source, center, mat)
        : new Mesh(source.geometry, mat);
      m.userData.patch = true;
      patches.set(tag, m);
      root.add(m);
    }
    const m = patches.get(tag);
    m.material = mat;
    m.visible = true;
    return m;
  }
  function setup(ref, frames) {
    sources = new Map(
      [...ref.children, ...frames].map((m) => [m.userData.occurrence, m]),
    );
    parts = new Map(root.children.map((m) => [m.userData.occurrence, m]));
    gauge.userData.patch = true;
    gauge.renderOrder = 11;
    root.add(gauge);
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
    m.scale.setScalar(mat === gaugeMat ? 0.72 : 1);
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
  function update(group, axle, side, fitted) {
    const sweep = group === "clearance",
      pins = group === "pivots",
      front = axle === "front";
    steer.closest("label").hidden = !sweep || !front;
    lift.closest(".ref-row").hidden = !sweep;
    pivot.closest(".ref-row").hidden = !pins;
    closest.hidden = !sweep;
    const well = group === "wells";
    if (!sweep && !pins && !well) return;
    const key = axle + "." + side,
      sign = side === "LH" ? 1 : -1;
    sampleKey = key;
    const name = "ref." + side + "." + axle + ".";
    if (well) {
      for (const [id, mat] of [
        ["well", linerMat],
        ["inner", innerMat],
        ["hem", targetMat],
      ]) {
        const m = context(name + id, mat);
        m.userData.frameWell = true;
      }
      if (!front && fitted) {
        const web = "structure.ub." + side + ".rearWeb";
        for (const id of [web, web + ".end0", web + ".end-1"])
          context(id, innerMat);
        context(
          "structure.ub.heelPan",
          innerMat,
          toScene([sign * 534.75, 2881, 699]),
        );
      }
      return [
        front ? "Front arch · 469 mm" : "Rear arch · 474 mm",
        front
          ? "Hub to lip at rest. The strut passes through the top opening. Panel shapes are estimated."
          : "Hub to lip at rest. The lower opening leaves room for the suspension links. Panel shapes are estimated.",
        "FS-9",
        8,
      ];
    }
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
        (front ? Number(steer.value) + 32 : 0) * 4 + lift.selectedIndex
      ];
    get("[data-angle]").textContent = Number(row.angle.toFixed(2)) + "°";
    const cap = toScene([594 * sign, 76, 944]);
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
    context(name + "well", sectionMat);
    context(name + "inner", sectionMat);
    const { ends, mm, part } = row.nearest;
    const center = toScene([sign * 775, front ? 0 : 2740, 350.9]);
    if (part !== name + "well") context(part, targetMat, center);
    else context(part, targetMat);
    const [a, b] = ends.map(toScene);
    gauge.position.lerpVectors(a, b, 0.5);
    gauge.quaternion.setFromUnitVectors(
      new Vector3(0, 1, 0),
      b.clone().sub(a).normalize(),
    );
    gauge.scale.y = a.distanceTo(b);
    gauge.visible = true;
    marker(a, gaugeMat);
    marker(b, gaugeMat);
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
    const features = {
      longeron: "Front side frame",
      railPort: "Frame opening",
      sill: "Sill",
      back: "Cradle mount",
      rail: "Cradle rail",
      ear: "Cradle tab",
      web: "Tower brace",
      well: "Liner",
      cladding: "Fender edge",
    };
    const feature =
      Object.entries(features).find(([n]) =>
        part.split(".").some((v) => v.replace(/\d+$/, "") === n),
      )?.[1] || "Body";
    return [
      areas
        ? "Tire intersects " + areas
        : feature + " · " + mm.toFixed(1) + " mm",
      areas
        ? "Red marks show sampled tire contact."
        : (row.lift ? "Rigid height offset. " : "") +
          "Orange marks the sampled tire gap. Model estimate only.",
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
