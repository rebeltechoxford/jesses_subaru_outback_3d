// Axial offsets in crank-local millimetres. The retainer envelopes trail
// the guide face. The driver study starts from the fitted guide.
export function sealToolPose(mode, travel) {
  const name = ["guide", "driver", "section", "lip"].includes(mode)
    ? mode
    : "bare";
  const d = Math.min(
    44,
    Math.max(0, Number.isFinite(+travel) ? Math.round(+travel * 4) / 4 : 0),
  );
  const setup = name === "guide";
  const left = 44 - d;
  return {
    name,
    setup,
    section: name === "section" || name === "lip",
    lip: name === "lip",
    active: name !== "bare",
    guide: setup ? Math.max(0, left - 20) : 0,
    bolt: setup ? left : 0,
    driver: setup ? null : left,
    seal: setup ? null : left,
  };
}
