// ME-03432 labels identify the transverse locations. U numbers are viewer labels.
export const isFastenerStage = (stage) => stage === "main" || stage === "upper";

export function siteFor(report, stage, seat) {
  const rows = report.positions.filter((r) =>
    stage === "main" ? r.figure !== null : r.figure === null,
  );
  return rows.find((r) => r.site === seat) || rows[0];
}

export function casePose(report, stage, seat, value, probe = false) {
  const row = siteFor(report, stage, seat);
  const max = row.travelMM,
    step = report.stepMM;
  const travel = probe
    ? max
    : Number.isFinite(+value)
      ? Math.min(max, Math.max(0, Math.round(+value / step) * step))
      : 0;
  return {
    stage,
    row,
    max,
    travel,
    remaining: max - travel,
    probe,
    showRH: true,
    showSeal: false,
    shaft: 0,
    case: 0,
    seal: 0,
  };
}

// Independent approaches with the other fasteners of this group in place.
// The upper group is absent during transverse checks. All stay seated for the seal.
export function fastenerOffset(row, pose, section) {
  if (pose.stage === "seal") return 0;
  if (!pose.row) return null;
  if (row.site === pose.row.site) return pose.remaining;
  if (section || (pose.stage === "main" && row.figure === null)) return null;
  return 0;
}
