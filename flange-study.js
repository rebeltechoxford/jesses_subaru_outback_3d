import { Vector3 } from "three";

const views = [
  [
    "Installed joint",
    "Five studs · Three outboard, two inboard",
    "View from below · Runners omitted",
    [-254, 0, -120],
    2.96,
    [-0.26, -1, 0.08],
  ],
  [
    "Separated joint",
    "Head, gasket, plate and five nuts",
    "Display offsets only · Studs stay in the head",
    [-254, 0, -170],
    3.68,
    [-1, -0.36, 0.32],
  ],
  [
    "Three-port gasket",
    "44011AG040 · Three sealing rings",
    "Outline inferred from the OE photo",
    [-254, 0, -114],
    2.74,
    [0, -1, 0.001],
  ],
  [
    "Front of RH head",
    "Switch beside the pan and cooler",
    "Casting relief and stud coordinates estimated",
    [-206, -108, -115],
    2.67,
    [-0.32, -0.65, 1],
  ],
];
export function flangeStudy({ mm, crank, frame, ui, bank }) {
  const left = bank === "LH";
  const objects = [];
  const includes = (id) => {
    if (left && id.startsWith("ez.centre."))
      return /upper\.oil\.pan|upper\.pan\.flange/.test(id);
    if (!id.startsWith("ez.centre.") && !id.includes("." + bank + "."))
      return false;
    id = id.replace(".LH.", ".RH.");
    return (
      /^h6\.RH\.(head\.flange|manifold\.gasket|port\.[123]\.(fire\.ring|stud\.|nut\.))/.test(
        id,
      ) ||
      /^ez\.RH\.(cylinder\.head|exhaust\.mounting\.face)$/.test(id) ||
      /^ez\.centre\.(oil\.pressure\.switch|pressure\.|cooler\.mount|heat\.exchanger|upper\.oil\.pan|upper\.pan\.flange)/.test(
        id,
      )
    );
  };
  let height;
  return {
    stops: [0, 1, 2, 3],
    max: 3,
    initial: 0,
    get height() {
      return height;
    },
    includes,
    omit: (id) => !includes(id),
    register(id, o, shell, original) {
      o.material = original;
      objects.push({ id, o, base: o.position.clone() });
    },
    position(i, wide, refit) {
      const [name, detail, note, at, size, dir] =
        left && i === 3
          ? [
              "Front of LH head",
              "Tapped mounting face · Studs 1 to 5",
              "Casting relief and stud coordinates estimated",
              [-254, -65, -113],
              2.51,
              [-0.45, -0.73, 1],
            ]
          : views[i];
      const bankVector = ([x, y, z]) => [left ? -x : x, y, z];
      for (const { id, o, base } of objects) {
        const gasket = /gasket|fire\.ring/.test(id);
        const pan = id.startsWith("ez.centre.");
        const nut = id.includes(".nut.");
        const plate = id === "h6." + bank + ".head.flange";
        o.visible =
          i === 2 ? gasket : i === 3 ? !nut && !plate && !gasket : !pan;
        const drop = i === 1 ? (gasket ? 40 : plate ? 78 : nut ? 115 : 0) : 0;
        o.position.copy(base).add(mm([0, 0, -drop]));
      }
      ui.querySelector("[data-phase]").textContent =
        i + 1 + " / 4 · " + bank + " · " + name;
      ui.querySelector("[data-gap]").textContent = detail;
      ui.querySelector("[data-limit]").textContent = note;
      height = wide ? 5.3 : size;
      if (refit)
        frame(
          crank
            .clone()
            .add(mm(bankVector(at)))
            .multiplyScalar(10),
          height,
          new Vector3(...bankVector(dir)).normalize().multiplyScalar(78),
        );
    },
  };
}
