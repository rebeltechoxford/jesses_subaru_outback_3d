// Identity exercise. No torque, wear or physical installation states.
export const rodKey = "ez36.rod-practice.v1";
export const roles = {
  rod: "Rod",
  cap: "Cap",
  rodHalf: "Rod shell",
  capHalf: "Cap shell",
  A: "Bolt A",
  B: "Bolt B",
};
export function idsFor(n) {
  const rod = "ezi.cyl." + n + ".rod";
  return { rod, cap: rod + ".cap", A: rod + ".bolt.0", B: rod + ".bolt.1" };
}
export const members = (key, id) =>
  key === "rod" ? [id, id + ".eye", id + ".shank", id + ".bush"] : [id];
const exact = (o, keys) =>
  !!o &&
  typeof o === "object" &&
  !Array.isArray(o) &&
  Object.keys(o).length === keys.length &&
  keys.every((k) => Object.hasOwn(o, k));
export function rodModel(stations, fit) {
  const keys = Object.keys(roles);
  const pins = Array.from({ length: 6 }, (_, i) => "p" + (i + 1));
  const index = {};
  for (const [i, pin] of pins.entries()) {
    const n = i + 1,
      s = stations[pin],
      ids = idsFor(n),
      stage = fit.stages[i % 3];
    if (
      s.shaft !== "ezi.crank.pin." + n ||
      s.halves.length !== 2 ||
      s.halves[0] !== ids.rod + ".bearing.rod" ||
      s.halves[1] !== ids.rod + ".bearing.cap" ||
      stage.pair.join() !== [(i % 3) + 1, (i % 3) + 4].join() ||
      stage.atMid[n].length !== 2
    )
      throw Error("Unverified pin identity");
    const hardware = { ...ids, rodHalf: s.halves[0], capHalf: s.halves[1] };
    const paths = Object.fromEntries(
      ["A", "B"].map((role, k) => {
        const spot = fit.midpoints[ids[role]];
        if (
          !spot ||
          !Array.isArray(spot.seated) ||
          !Array.isArray(stage.atMid[n][k])
        )
          throw Error("Missing E12 check");
        return [
          role,
          { seated: spot.seated.length === 0, blockers: stage.atMid[n][k] },
        ];
      }),
    );
    index[pin] = {
      pin,
      n,
      bank: n % 2 ? "RH" : "LH",
      shaft: s.shaft,
      hardware,
      paths,
      pair: stage.pair,
    };
  }
  function empty() {
    return {
      schema: rodKey,
      focus: "p1",
      sets: Object.fromEntries(
        pins.map((pin) => {
          const { shaft, bank, hardware } = index[pin];
          return [
            pin,
            {
              shaft,
              bank,
              items: Object.fromEntries(
                keys.map((key) => [key, { id: hardware[key], state: "Open" }]),
              ),
            },
          ];
        }),
      ),
    };
  }
  function validate(data) {
    if (
      !exact(data, ["schema", "focus", "sets"]) ||
      data.schema !== rodKey ||
      !pins.includes(data.focus) ||
      !exact(data.sets, pins)
    )
      throw Error("Invalid practice file");
    for (const pin of pins) {
      const s = data.sets[pin],
        orig = index[pin];
      if (
        !exact(s, ["shaft", "bank", "items"]) ||
        s.shaft !== orig.shaft ||
        s.bank !== orig.bank ||
        !exact(s.items, keys)
      )
        throw Error("Invalid pin set");
      const states = new Set();
      for (const key of keys) {
        const part = s.items[key];
        if (
          !exact(part, ["id", "state"]) ||
          part.id !== orig.hardware[key] ||
          !["Open", "Tagged", "Matched"].includes(part.state)
        )
          throw Error("Wrong identity");
        states.add(part.state);
      }
      if (states.has("Matched") && states.has("Open"))
        throw Error("Incomplete set");
    }
    return data;
  }
  function change(data, pin, key, action, targetPin, targetRole) {
    if (!pins.includes(pin) || !keys.includes(key))
      throw Error("Unknown position");
    const s = data.sets[pin],
      item = s.items[key],
      before = item.state;
    let state;
    if (before === "Open" && action === "tag") state = "Tagged";
    else if (before === "Tagged" && action === "match") {
      if (targetPin !== pin || targetRole !== key)
        throw Error("Wrong position");
      state = "Matched";
    } else if (before !== "Open" && action === "undo")
      state = before === "Matched" ? "Tagged" : "Open";
    else throw Error("Invalid transition");
    const items = { ...s.items, [key]: { ...item, state } };
    return validate({
      ...data,
      focus: pin,
      sets: { ...data.sets, [pin]: { ...s, items } },
    });
  }
  return { empty, validate, change, index, pins, keys };
}
