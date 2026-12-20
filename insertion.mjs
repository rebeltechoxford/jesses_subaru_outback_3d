// Preserve the neutral arc of each split ring. Work in local glTF
// coordinates before the piston rotates onto its bank. Inputs in mm.
export function openRing(source, copy, degrees, neutral, extra) {
  const a = (degrees * Math.PI) / 180,
    tau = 2 * Math.PI;
  const pos = source.attributes.position,
    norm = source.attributes.normal;
  const out = copy.attributes.position,
    normal = copy.attributes.normal;
  for (let j = 0; j < pos.count; j++) {
    const y = pos.getY(j),
      z = pos.getZ(j);
    const t = (Math.atan2(y, -z) - a + tau) % tau;
    const turn = ((Math.PI - t) * extra) / (neutral + extra);
    const c = Math.cos(turn),
      s = Math.sin(turn);
    const scale = 1 + extra / (Math.hypot(y, z) * 1000);
    out.setY(j, (c * y - s * z) * scale);
    out.setZ(j, (s * y + c * z) * scale);
    normal.setY(j, c * norm.getY(j) - s * norm.getZ(j));
    normal.setZ(j, s * norm.getY(j) + c * norm.getZ(j));
  }
  out.needsUpdate = normal.needsUpdate = true;
  copy.computeBoundingSphere();
  copy.computeBoundingBox();
}

export function neutralGap(gap, neutral, extra) {
  const halfArc = (Math.PI - Math.asin(gap / (2 * neutral))) * neutral;
  return (
    2 * (neutral + extra) * Math.sin(Math.PI - halfArc / (neutral + extra))
  );
}
