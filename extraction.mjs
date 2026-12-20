// Pose from a tested extraction sample. Coordinates use engine-local mm.
// +X toward the LH bank, +Y aft, +Z up, rotation about +Y.
export function extractionPose(audit, kin, station, index) {
  const n = station.cylinder;
  const [down, wristOut, incline] =
    index < 0
      ? station.preRoll[index + station.preRoll.length]
      : audit.path[index];
  const c = kin.cylinders[n - 1];
  const crank = (kin.firing[n] + c.b * down + 720) % 360;
  const phi = (incline * Math.PI) / 180;
  const length = kin.values.rodLengthMM;
  return {
    crank,
    wristOut,
    wrist: [c.b * wristOut, c.y, 0],
    big: [
      c.b * (wristOut - length * Math.cos(phi)),
      c.y,
      -length * Math.sin(phi),
    ],
    rodDeg: c.b === 1 ? -incline : incline - 180,
  };
}

// The cap, both fasteners and cap-side bearing leave together. The
// rod-side shell, pin and clips stay with the assembly for inspection.
export function leavesWithCap(id) {
  return /\.rod\.(cap|bearing\.cap|bolt\.[01])$/.test(id);
}
