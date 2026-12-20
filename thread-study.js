import { MeshStandardMaterial, Quaternion, Vector3 } from "three";
import path from "./dist/exhaust-threads.json";

const up = new Vector3(0, 1, 0);
const includes = (id) =>
  /^h6\.(LH|RH)\.(head\.flange|manifold\.gasket|port\.[123]\.(fire\.ring|stud\.|nut\.))/.test(
    id,
  ) || /^ez\.(LH|RH)\.exhaust\.mounting\.face$/.test(id);

// Use the same center, lead, angle increments and crank-local offsets as the
// installed sweep. Never mutate the source mesh or its shared material.
export function threadStudy({ mm, crank, frame, ui, cleanup }) {
  const station = ui.querySelector("[data-station] select");
  station.replaceChildren(
    ...path.rows.map(
      (row, i) =>
        new Option(
          "EX-02573 · " +
            row.number +
            " · " +
            row.bank +
            (row.center[0] ** 2 > 254 ** 2 ? " outboard" : " inboard"),
          String(i),
        ),
    ),
  );
  const objects = [];
  const amber = new MeshStandardMaterial({
    color: 0xf39731,
    metalness: 0.58,
    roughness: 0.35,
  });
  const zinc = new MeshStandardMaterial({
    color: 0xcddad5,
    metalness: 0.74,
    roughness: 0.33,
  });
  const supportMaterial = new MeshStandardMaterial({
    color: 0x52718a,
    transparent: true,
    opacity: 0.27,
    depthWrite: false,
    roughness: 0.65,
  });
  cleanup.push(amber, zinc, supportMaterial);
  const turn = 360 / path.stepDegrees;
  const { nutSteps, studSteps } = path.rows[0];
  const max = nutSteps + studSteps;
  let height;
  return {
    initial: 0,
    max,
    stops: [
      0,
      turn * 4,
      turn * 8,
      turn * 12,
      nutSteps,
      nutSteps + turn * 4,
      nutSteps + turn * 8,
      nutSteps + turn * 12,
      max,
    ],
    get height() {
      return height;
    },
    includes,
    omit: (id) => !includes(id),
    register(id, o, shell, original) {
      objects.push({
        id,
        o,
        shell,
        original,
        base: o.position.clone(),
        rot: o.quaternion.clone(),
      });
    },
    position(i, wide, refit) {
      const row = path.rows[+station.value],
        left = row.bank === "LH";
      const center = crank.clone().add(mm(row.center));
      const removingStud = i > nutSteps;
      const steps = removingStud ? i - nutSteps : i;
      const turns = steps / turn;
      const drop = turns * path.pitchMM;
      const q = new Quaternion().setFromAxisAngle(up, -turns * 2 * Math.PI);
      for (const { id, o, shell, original, base, rot } of objects) {
        const nut = id === row.nut || id === row.nut + ".flange";
        const stud = id === row.stud;
        const active = removingStud ? stud : nut;
        const support =
          /mounting\.face|manifold\.gasket|head\.flange|fire\.ring/.test(id);
        o.visible =
          id.includes("." + row.bank + ".") &&
          (wide || nut || stud || support) &&
          !(removingStud && nut);
        if (!o.visible) continue;
        o.material = active
          ? amber
          : stud
            ? zinc
            : !wide && support
              ? supportMaterial
              : original;
        o.position.copy(base);
        o.quaternion.copy(rot);
        if (active) {
          o.position
            .sub(center)
            .applyQuaternion(q)
            .add(center)
            .add(mm([0, 0, -drop]));
          o.quaternion.premultiply(q);
        }
      }
      ui.querySelector("[data-phase]").textContent =
        (removingStud ? "Stud" : "Flange nut") +
        " · " +
        Number(turns.toFixed(3)) +
        " turns · " +
        drop.toFixed(2) +
        " mm out";
      ui.querySelector("[data-gap]").textContent =
        "M10 × 1.25 · 42.5 mm stud · " +
        (wide ? "Selected in orange" : "800910680");
      ui.querySelector("[data-limit]").textContent =
        "Sampled fit only · Estimated thread profile · Tools omitted";
      height = wide ? 2.95 : 0.92;
      if (refit) {
        const target = wide
          ? crank.clone().add(mm([left ? 254 : -254, 0, -127]))
          : center.clone().add(mm([0, 0, -3 - drop * 0.5]));
        const dir = wide
          ? new Vector3(left ? 0.16 : -0.16, -1, 0.08)
          : new Vector3(left ? 0.6 : -0.6, -0.17, 1);
        frame(
          target.multiplyScalar(10),
          height,
          dir.normalize().multiplyScalar(78),
        );
      }
    },
  };
}
