// Phase 06 slider-crank for the EZ36D. Pure math, shared by the viewer and tests.
// Engine-local millimetres: +X LH bank, +Y aft, +Z up, origin at the crank midpoint.
// Cycle angle θ is positive about +Y (clockwise from the front). A crankpin with
// phase φ points at atan2(z, x) = φ − θ. RH pistons are at TDC when their pin
// points −X, LH pistons when it points +X.
export function crankKinematics(ref) {
  const v = Object.fromEntries(
    Object.entries(ref.values).map(([k, x]) => [k, x.value]),
  );
  const r = v.throwMM,
    L = v.rodLengthMM,
    pitch = v.pinPitchMM;
  const pinY = (n) => (n - 3.5) * pitch;
  const cylinders = ref.cylinders.map((c) => ({
    ...c,
    y: pinY(c.n),
    b: c.bank === "LH" ? 1 : -1,
  }));
  const firing = Object.fromEntries(v.firingOrder.map((n, k) => [n, k * 120]));
  function station(c, cycleDeg) {
    const phi = ((c.phaseDeg - cycleDeg) * Math.PI) / 180;
    const pin = [r * Math.cos(phi), c.y, r * Math.sin(phi)];
    const s = c.b * pin[0] + Math.sqrt(L * L - pin[2] * pin[2]);
    const wrist = [c.b * s, c.y, 0];
    const dx = wrist[0] - pin[0],
      dz = wrist[2] - pin[2];
    return {
      n: c.n,
      bank: c.bank,
      pin,
      wrist,
      // Rotation of the rod body about +Y, degrees. Local +X runs big end to small end.
      rodDeg: (Math.atan2(-dz, dx) * 180) / Math.PI,
      rodAngleDeg: (Math.atan2(-pin[2], c.b * dx) * 180) / Math.PI,
      travelMM: r + L - s,
      pistonDeg: c.b > 0 ? 0 : 180,
    };
  }
  // Which stroke a cylinder is in, from its firing TDC on the 720° cycle.
  function stroke(n, cycleDeg) {
    const a = (((cycleDeg - firing[n]) % 720) + 720) % 720;
    return ["Power", "Exhaust", "Intake", "Compression"][Math.floor(a / 180)];
  }
  return {
    values: v,
    cylinders,
    pinY,
    firing,
    stroke,
    state: (cycleDeg) => cylinders.map((c) => station(c, cycleDeg)),
  };
}
