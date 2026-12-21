import {
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  CylinderGeometry,
  SphereGeometry,
  Shape,
  ExtrudeGeometry,
  Vector2,
  Vector3,
  CurvePath,
  LineCurve3,
} from "three";
import report from "./dist/water-pump.json";

// Thin section of the pocket and the checked route. Markers indicate direction and
// carry no physical time, flow-rate or pressure scale.
export function outletStudy(root, toThree) {
  const { routeMM, probeRadiusMM } = report.discharge;
  const hub = routeMM.at(-1),
    radius = probeRadiusMM / 1000;
  const group = new Group();
  root.add(group);
  group.visible = false;
  const { xzMM, frontMM, backMM } = report.discharge.lobe;
  const outline = new Shape(
    xzMM.map(([x, z]) => new Vector2(x / 1000, z / 1000)),
  );
  const pocket = new Mesh(
    new ExtrudeGeometry(outline, {
      bevelEnabled: false,
      depth: (backMM - frontMM) / 1000,
    }),
    new MeshStandardMaterial({
      color: 0x009ac0,
      opacity: 0.56,
      transparent: true,
      depthWrite: false,
    }),
  );
  pocket.position.z = -backMM / 1000;
  group.add(pocket);
  const paint = new MeshStandardMaterial({ color: 0x00728f, roughness: 0.39 });
  const bead = new MeshBasicMaterial({ color: 0xff830d });
  const sphere = new SphereGeometry(radius, 24, 16);
  function point(p, mat) {
    const mesh = new Mesh(sphere, mat);
    mesh.position.copy(p);
    group.add(mesh);
    return mesh;
  }
  function trace(route) {
    const path = new CurvePath();
    const pts = route.map(toThree);
    for (const [i, p] of pts.entries()) {
      if (i === 0) continue;
      const a = pts[i - 1],
        line = new LineCurve3(a, p);
      path.add(line);
      const m = new Mesh(
        new CylinderGeometry(radius, radius, line.getLength(), 24),
        paint,
      );
      m.position.lerpVectors(a, p, 0.5);
      m.quaternion.setFromUnitVectors(
        new Vector3(0, 1, 0),
        p.clone().sub(a).normalize(),
      );
      group.add(m);
      if (i < pts.length - 1) point(p, paint);
    }
    const marker = point(pts[0], bead);
    marker.scale.setScalar(1.52);
    return (t) => {
      marker.visible = t >= 0 && t <= 1;
      if (marker.visible) marker.position.copy(path.getPoint(t));
    };
  }
  const stem = trace(routeMM);
  point(toThree(hub), paint);
  const arms = [-87, 87].map((x) =>
    trace([hub, [x, -73, -142], [x, -73, -100]]),
  );
  return (visible, angle) => {
    group.visible = visible;
    if (!visible) return;
    const t = (angle % 360) / 360;
    stem(t / 0.41);
    arms.forEach((run) => run((t - 0.41) / 0.59));
  };
}
