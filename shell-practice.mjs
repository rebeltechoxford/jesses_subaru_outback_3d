// Practice only. No measurements, approval state or user identifiers.
export const trayKey = "ez36.main-shell-practice.v1";
export function features(s) {
  return [
    "Lining",
    "Locking lip",
    "Oil openings",
    ...(s.groove ? ["Groove"] : []),
    ...(s.flanges ? ["Thrust faces"] : []),
  ];
}
const exact = (item, keys) =>
  item &&
  typeof item === "object" &&
  !Array.isArray(item) &&
  Object.keys(item).length === keys.length &&
  keys.every((k) => Object.hasOwn(item, k));
export function trayModel(stations, journals) {
  const slots = new Map(stations.map((s) => [s.id, s]));
  if (slots.size !== 14 || stations.length !== 14)
    throw Error("Incomplete shell set");
  for (let n = 1; n <= 7; n++)
    for (const [index, bank] of ["LH", "RH"].entries()) {
      const id = "ezi.main." + n + "." + bank,
        s = slots.get(id),
        j = journals["m" + n];
      if (
        !s ||
        s.main !== n ||
        s.bank !== bank ||
        j.halves[index] !== id ||
        s.journal !== j.shaft ||
        s.installedSeat !==
          "ez." + bank + (n === 7 ? ".journal.insert" : ".crankcase")
      )
        throw Error("Mismatched shell " + id);
    }
  const ids = [...slots.keys()];
  function empty() {
    return {
      schema: trayKey,
      focus: ids[0],
      shells: Object.fromEntries(
        stations.map((s) => [
          s.id,
          {
            journal: s.journal,
            seat: s.installedSeat,
            status: "Seated",
            seen: [],
          },
        ]),
      ),
    };
  }
  function validate(data) {
    if (
      !exact(data, ["schema", "focus", "shells"]) ||
      data.schema !== trayKey ||
      !slots.has(data.focus) ||
      !exact(data.shells, ids)
    )
      throw Error("Invalid tray");
    for (const s of stations) {
      const r = data.shells[s.id],
        list = features(s);
      if (
        !exact(r, ["journal", "seat", "status", "seen"]) ||
        r.journal !== s.journal ||
        r.seat !== s.installedSeat ||
        !["Seated", "Out", "Returned"].includes(r.status) ||
        !Array.isArray(r.seen) ||
        r.seen.some((f) => !list.includes(f)) ||
        new Set(r.seen).size !== r.seen.length ||
        (r.status === "Seated" && r.seen.length) ||
        (r.status === "Returned" && r.seen.length !== list.length)
      )
        throw Error("Invalid shell " + s.id);
    }
    return data;
  }
  function change(data, id, action) {
    const s = slots.get(id);
    if (!s) throw Error("Unknown station");
    const prev = data.shells[id],
      r = { ...prev },
      list = features(s);
    if (action === "take" && r.status === "Seated") r.status = "Out";
    else if (action === "reopen" && r.status === "Returned") r.status = "Out";
    else if (
      action === "return" &&
      r.status === "Out" &&
      r.seen.length === list.length
    )
      r.status = "Returned";
    else if (action === "undo" && r.status === "Out" && !r.seen.length)
      r.status = "Seated";
    else if (list.includes(action) && r.status === "Out")
      r.seen = list.filter((f) => r.seen.includes(f) !== (f === action));
    else throw Error("Action unavailable");
    return validate({
      ...data,
      focus: id,
      shells: { ...data.shells, [id]: r },
    });
  }
  return { empty, validate, change };
}

// Keep one complete snapshot per write. Never replace an unreadable or newer
// copy silently. A blocked write leaves the in-memory practice exportable.
export function practiceStore(model, storage, key = trayKey) {
  let data = model.empty(),
    raw = null,
    state = "local";
  function read() {
    let saved;
    try {
      saved = storage.getItem(key);
    } catch {
      state = "memory";
      return;
    }
    try {
      const parsed =
        saved === null ? model.empty() : model.validate(JSON.parse(saved));
      data = parsed;
      raw = saved;
      state = "local";
    } catch {
      state = "invalid";
    }
  }
  function save(next) {
    model.validate(next);
    if (state === "invalid" || state === "stale") return false;
    if (state === "local") {
      try {
        if (storage.getItem(key) !== raw) {
          state = "stale";
          return false;
        }
        const after = JSON.stringify(next);
        storage.setItem(key, after);
        raw = after;
      } catch {
        state = "memory";
      }
    }
    data = next;
    return true;
  }
  read();
  return {
    get data() {
      return data;
    },
    get state() {
      return state;
    },
    read,
    save,
  };
}
