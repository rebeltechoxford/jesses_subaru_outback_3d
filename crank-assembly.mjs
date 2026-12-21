// Independent insertion paths. The seal is absent until both halves are joined.
// Travel increases toward the seat. Offsets are measured from installed geometry.
export function assemblyPose(report, name, value) {
  const stage = ["shaft", "case", "seal"].includes(name) ? name : "shaft";
  const max = report.stages[stage].endMM;
  const raw = Number(value);
  const travel = Number.isFinite(raw)
    ? Math.max(
        0,
        Math.min(max, Math.round(raw / report.stepMM) * report.stepMM),
      )
    : 0;
  const remaining = max - travel;
  return {
    stage,
    travel,
    max,
    remaining,
    shaft: stage === "shaft" ? remaining : 0,
    case: stage === "case" ? remaining : 0,
    seal: stage === "seal" ? remaining : 0,
    showRH: stage !== "shaft",
    showSeal: stage === "seal",
  };
}

export function assemblyVisible(group, pose) {
  return (
    group === "fixed" ||
    group === "shaft" ||
    (group === "case" && pose.showRH) ||
    (group === "seal" && pose.showSeal)
  );
}
