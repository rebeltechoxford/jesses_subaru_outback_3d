// One independent slider per inspection. Later stages assume the earlier
// ones have reached their checked endpoint. No physical support is implied.
export function liftPose(report, name, value) {
  const { stages, stepMM } = report;
  const names = ["case", "seal", "shaft"];
  const stage = names.includes(name) ? name : "shaft";
  const max = stages[stage].endMM;
  const distance =
    value == null || value === "" || !Number.isFinite(+value)
      ? max
      : Math.max(0, Math.min(max, Math.round(+value / stepMM) * stepMM));
  const pose = { stage, distance, max };
  for (const group of names) {
    pose[group] =
      group === stage
        ? distance
        : names.indexOf(group) < names.indexOf(stage)
          ? stages[group].endMM
          : 0;
  }
  return pose;
}

export function liftGroups(report) {
  const groups = new Map();
  for (const [name, ids] of Object.entries({
    case: report.upper,
    fixed: report.lower,
    shaft: report.shaft,
    seal: [report.seal],
  })) {
    for (const id of ids) {
      if (groups.has(id)) throw Error("Duplicate crank inspection part " + id);
      groups.set(id, name);
    }
  }
  return groups;
}

// glTF converts the crank frame to X,Z,-Y. The bench tips local -X up.
// The viewer resets each base position before every update.
export function placeLift(position, group, pose) {
  if (group === "case" || group === "shaft") position.x -= pose[group] / 1000;
  if (group === "seal") position.z -= pose.seal / 1000;
}
