import { idsFor } from "./rod-practice.mjs";

export const stationList = (source) =>
  Object.entries(source).map(([key, s]) => {
    const pin = key.startsWith("p"),
      n = Number(key.slice(1));
    return {
      ...s,
      key,
      pin,
      n,
      label: pin ? "Pin " + n + (n % 2 ? " RH" : " LH") : "Main " + n,
      sides: pin ? ["Rod", "Cap"] : ["LH", "RH"],
    };
  });
export const keyName = "ez36.journal-observations.v1";
export const shaftFields = [
  ["penetrant", "Liquid penetrant inspection", "condition"],
  ["bend", "Bend"],
  ["thrust", "Crank endplay"],
];
export function fieldsFor(s) {
  return [
    ["diameter", "Outside diameter"],
    ["round", "Out-of-roundness"],
    ["form", "Cylindricality"],
    ["oil", "Oil clearance"],
    ...(s.pin
      ? [
          ["side", "Rod side clearance"],
          ["capID", "Cap number and front mark", "identity"],
          ["boltA", "Bolt A position", "identity"],
          ["boltB", "Bolt B position", "identity"],
        ]
      : []),
    ...s.sides.flatMap((side, i) => [
      ["shell" + i, side + " shell thickness"],
      ["surface" + i, side + " shell condition", "condition"],
    ]),
  ];
}
export const marks = ["", "Identified", "Review needed"];
export const outcomes = ["", "No defect reported", "Review needed"];
export function acceptable(v, [name, , type]) {
  if (type) return (type === "identity" ? marks : outcomes).includes(v);
  return (
    /^\d{1,3}(?:[.,]\d{1,6})?$/.test(v) &&
    (!["diameter", "shell0", "shell1"].includes(name) ||
      Number(v.replace(",", ".")) > 0)
  );
}

export const maxBytes = 128 * 1024;

// Serialized journal files contain only decimal mm readings, strings and null.
// Inspect tokens after parsing so duplicate keys and numbers that round to zero
// can't slip through JSON.parse. Compare decoded keys even when escaped.
function decode(text) {
  if (text.length > maxBytes)
    throw Error("Choose a journal file under 128 KiB.");
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw Error("This file is not valid JSON.");
  }
  const objects = [];
  for (const token of text.matchAll(
    /"(?:\\.|[^"\\])*"|[{}]|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g,
  )) {
    const part = token[0];
    if (part === "{") objects.push(new Set());
    else if (part === "}") objects.pop();
    else if (part[0] === '"') {
      // For valid JSON, only a key is followed by a colon.
      if (!/^\s*:/.test(text.slice(token.index + part.length))) continue;
      const keys = objects.at(-1),
        key = JSON.parse(part);
      if (keys.has(key)) throw Error("The file repeats a journal key.");
      keys.add(key);
    } else if (!/^\d{1,3}(?:\.\d{1,6})?$/.test(part)) {
      throw Error("Use decimal readings with up to six decimal places.");
    }
  }
  return data;
}
const exactKeys = (value, keys) =>
  value !== null &&
  typeof value === "object" &&
  !Array.isArray(value) &&
  Object.keys(value).length === keys.length &&
  keys.every((k) => Object.hasOwn(value, k));
function matches(expected, value) {
  if (Array.isArray(expected))
    return (
      Array.isArray(value) &&
      expected.length === value.length &&
      expected.every((e, i) => matches(e, value[i]))
    );
  if (expected === null || typeof expected !== "object")
    return expected === value;
  const keys = Object.keys(expected);
  return (
    exactKeys(value, keys) && keys.every((k) => matches(expected[k], value[k]))
  );
}

export function journalFile(stations) {
  const schema = new Map(shaftFields.map((f) => ["shaft." + f[0], f]));
  for (const s of stations)
    for (const f of fieldsFor(s)) schema.set(s.key + "." + f[0], f);

  function exportRecord(draft) {
    const record = {
      schema: keyName,
      units: "mm",
      purpose: "Unverified observations only. No fit decision.",
      stations: Object.fromEntries(
        stations.map(({ key, shaft, halves, sides }) => [
          key,
          { shaft, halves, sides },
        ]),
      ),
      fields: Object.fromEntries([...schema].map(([k, [, name]]) => [k, name])),
      rodHardware: Object.fromEntries(
        stations.filter((s) => s.pin).map((s) => [s.key, idsFor(s.n)]),
      ),
      readings: {},
    };
    for (const [code, [, , type]] of schema) {
      const v = draft[code];
      record.readings[code] = !v
        ? null
        : type
          ? v
          : Number(v.replace(",", "."));
    }
    return record;
  }
  function review(text, draft) {
    const file = decode(text);
    const local = exportRecord(draft);
    if (file?.schema === keyName && !Object.hasOwn(file, "rodHardware"))
      throw Error("This export lacks rod hardware IDs. Choose a current 131-field journal export.");
    if (
      !exactKeys(file, Object.keys(local)) ||
      file.schema !== keyName ||
      file.units !== "mm" ||
      file.purpose !== local.purpose
    )
      throw Error("Choose an EZ36 inspection v1 export in millimetres.");
    if (
      !matches(local.stations, file.stations) ||
      !matches(local.rodHardware, file.rodHardware)
    )
      throw Error(
        "The shaft, bearing halves or rod hardware do not match this model.",
      );
    if (
      !matches(local.fields, file.fields) ||
      !exactKeys(file.readings, [...schema.keys()])
    )
      throw Error("The journal fields do not match this version.");
    const changes = [];
    let kept = 0,
      same = 0;
    for (const [code, field] of schema) {
      if (draft[code] && !acceptable(draft[code], field))
        throw Error("Correct the current draft before importing.");
      const incoming = file.readings[code],
        before = local.readings[code];
      if (incoming === null) {
        if (before !== null) kept++;
        continue;
      }
      if (
        typeof incoming !== (field[2] ? "string" : "number") ||
        incoming === "" ||
        !acceptable(String(incoming), field)
      )
        throw Error("Invalid reading for " + code + ".");
      if (incoming === before) {
        same++;
        continue;
      }
      const station = stations.find((s) => code.startsWith(s.key + "."));
      changes.push({
        code,
        label: (station?.label || "Crankshaft") + " · " + field[1],
        unit: field[2] ? "" : " mm",
        before,
        incoming,
      });
    }
    changes.sort(
      (a, b) => Number(a.before === null) - Number(b.before === null),
    );
    return { changes, kept, same };
  }
  return { schema, exportRecord, review };
}
