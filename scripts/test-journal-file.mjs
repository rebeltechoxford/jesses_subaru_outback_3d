import fs from "node:fs";
import assert from "node:assert/strict";
import { journalFile, stationList, maxBytes } from "../journal-file.mjs";

export function checkJournalFile(inner) {
  const stations = stationList(
    JSON.parse(fs.readFileSync("dist/journals.json")).stations,
  );
  const { schema, review, exportRecord } = journalFile(stations);
  const all = Object.fromEntries(
    [...schema].map(([code, [name, , kind]]) => [
      code,
      kind === "condition"
        ? "Review needed"
        : kind === "identity"
          ? "Identified"
          : name === "diameter"
            ? "51,999999"
            : name === "bend"
              ? "0"
              : "0.000001",
    ]),
  );
  const file = exportRecord(all);
  const ids = new Set();
  for (const [key, { shaft, halves }] of Object.entries(file.stations)) {
    for (const id of [
      shaft,
      ...halves,
      ...Object.values(file.rodHardware[key] || {}),
    ]) {
      assert.ok(inner.has(id), id);
      assert.ok(!ids.has(id));
      ids.add(id);
    }
  }
  assert.equal(ids.size, 63);
  const json = JSON.stringify(file, null, 2);
  assert.ok(Buffer.byteLength(json) < maxBytes);
  assert.equal(schema.size, 131);
  const fresh = review(json, {});
  assert.equal(fresh.changes.length, 131);
  const copy = Object.fromEntries(
    fresh.changes.map(({ code, incoming }) => [code, String(incoming)]),
  );
  assert.deepEqual(exportRecord(copy), file);
  assert.deepEqual(review(json, copy), { changes: [], same: 131, kept: 0 });
  const merged = review(
    JSON.stringify(exportRecord({ "p4.oil": "0,024", "shaft.bend": "0" })),
    { "p4.oil": "0.023", "p1.form": "0", "p6.round": "0" },
  );
  assert.equal(merged.kept, 2);
  assert.deepEqual(
    merged.changes.map((c) => [c.code, c.before, c.incoming]),
    [
      ["p4.oil", 0.023, 0.024],
      ["shaft.bend", null, 0],
    ],
  );
  assert.throws(() => review(json, { "p1.form": "1." }));
  const reversed = Object.fromEntries(Object.entries(file).reverse());
  assert.deepEqual(review(JSON.stringify(reversed), {}), fresh);
  let rejected = 0;
  const reject = (text) => {
    assert.throws(() => review(text, {}));
    rejected++;
  };
  for (const { key, pin } of stations) {
    for (const field of ["shaft", "halves", "sides"]) {
      const f = structuredClone(file);
      if (field === "shaft") f.stations[key].shaft += "x";
      else f.stations[key][field].reverse();
      reject(JSON.stringify(f));
    }
    if (pin)
      for (const role of ["rod", "cap", "A", "B"]) {
        const f = structuredClone(file);
        f.rodHardware[key][role] += "x";
        reject(JSON.stringify(f));
      }
  }
  for (const edit of [
    (o) => (o.schema += ".future"),
    (o) => (o.units = "inch"),
    (o) => (o.purpose = "passed"),
    (o) => (o.practice = {}),
    (o) => delete o.rodHardware,
    (o) => delete o.stations.p2,
    (o) => (o.rodHardware.p2 = null),
    (o) => (o.fields["m3.oil"] = "Bearing diameter"),
    (o) => delete o.readings["m7.oil"],
    (o) => (o.readings["m8.oil"] = 1),
    (o) => (o.readings["shaft.bend"] = "0"),
    (o) => (o.readings["p2.diameter"] = 0),
    (o) => (o.readings["m1.shell1"] = 0),
    (o) => (o.readings["p1.boltA"] = "No defect reported"),
    (o) => (o.readings["m6.surface0"] = "Identified"),
    (o) => (o.readings["p2.form"] = -1),
    (o) => (o.readings["p2.form"] = 1000),
    (o) => (o.readings["p2.oil"] = 0.0000001),
    (o) => (o.readings["p5.boltA"] = ""),
    (o) => (o.readings["p3.form"] = [1]),
    (o) => (o.readings["p6.shell0"] = false),
  ]) {
    const f = structuredClone(file);
    edit(f);
    reject(JSON.stringify(f));
  }
  for (const invalid of [
    "{",
    "[]",
    "null",
    json + " ".repeat(maxBytes),
    json.replace('"units":', '"uni\\u0074s":"mm","units":'),
    json.replace('"shaft.bend": 0', '"shaft.bend": 1e-999'),
    json.replace('"shaft.bend": 0', '"shaft.bend": 0.00000000000000001'),
  ])
    reject(invalid);
  console.log(
    "Journal ·",
    ids.size,
    "installed IDs, 131 readings,",
    rejected,
    "invalid exports rejected.",
  );
}
