import assert from "node:assert/strict";
import fs from "node:fs";
import {
  trayModel,
  practiceStore,
  trayKey,
  features,
} from "../shell-practice.mjs";

const rows = JSON.parse(fs.readFileSync("dist/main-shells.json")).stations;
const journals = JSON.parse(fs.readFileSync("dist/journals.json")).stations;
const model = trayModel(rows, journals);
const swapped = structuredClone(journals);
swapped.m1.halves.reverse();
assert.throws(() => trayModel(rows, swapped));
const disk = new Map();
const storage = {
  getItem: (k) => disk.get(k) ?? null,
  setItem: (k, v) => disk.set(k, v),
};
const open = () => practiceStore(model, storage);
let db = open();
const journal = "ez36.journal-observations.v1";
disk.set(journal, '{"m1.surface1":"Review needed"}');
const step = (id, action) => {
  const before = db.data;
  assert.ok(db.save(model.change(db.data, id, action)));
  db = open();
  assert.equal(db.data.focus, id);
  for (const s of rows)
    if (s.id !== id)
      assert.deepEqual(db.data.shells[s.id], before.shells[s.id]);
};
let checks = 0;
for (const s of rows) {
  const id = s.id,
    list = features(s);
  assert.equal(list.length, s.main === 7 ? 5 : s.main % 2 ? 4 : 3);
  for (const action of ["undo", "return", "reopen", ...list])
    assert.throws(() => model.change(db.data, id, action));
  step(id, "take");
  step(id, "undo");
  step(id, "take");
  assert.throws(() => model.change(db.data, id, "take"));
  for (const name of list) {
    assert.throws(() => model.change(db.data, id, "return"));
    step(id, name);
    checks++;
    assert.throws(() => model.change(db.data, id, "undo"));
  }
  if (!s.groove) assert.throws(() => model.change(db.data, id, "Groove"));
  if (!s.flanges)
    assert.throws(() => model.change(db.data, id, "Thrust faces"));
}
for (const { id } of [...rows].reverse()) {
  step(id, "return");
  assert.throws(() => model.change(db.data, id, "Lining"));
  step(id, "reopen");
  step(id, "Lining");
  assert.throws(() => model.change(db.data, id, "return"));
  step(id, "Lining");
  step(id, "return");
}
assert.equal(checks, 52);
assert.equal(
  Object.values(db.data.shells).filter((r) => r.status === "Returned").length,
  14,
);
assert.equal(disk.get(journal), '{"m1.surface1":"Review needed"}');
const full = structuredClone(db.data),
  first = rows[0].id;
for (const change of [
  (o) => (o.focus = "ezi.main.8.RH"),
  (o) => delete o.shells[first],
  (o, r) => (r.seat = "ez.RH.crankcase"),
  (o, r) => (r.journal = "ezi.crank.journal.2"),
  (o, r) => r.seen.pop(),
  (o, r) => (r.seen[2] = "Lining"),
  (o, r) => (r.status = "Seated"),
  (o, r) => (r.status = "Cleared"),
  (o, r) => (r.wear = 0),
  (o) => (o.schema = "other"),
  (o) => (o.measurements = {}),
]) {
  const bad = structuredClone(full);
  change(bad, bad.shells[first]);
  assert.throws(() => model.validate(bad));
}
const second = open();
step(first, "reopen");
assert.equal(second.save(model.empty()), false);
assert.equal(second.state, "stale");
second.read();
assert.deepEqual(second.data, db.data);
disk.set(trayKey, "{");
const invalid = open();
assert.equal(invalid.state, "invalid");
assert.equal(invalid.save(full), false);
assert.equal(disk.get(trayKey), "{");
const fail = () => {
  throw new Error("Storage blocked");
};
for (const getItem of [fail, () => null]) {
  const temp = practiceStore(model, { getItem, setItem: fail });
  assert.ok(temp.save(full));
  assert.equal(temp.state, "memory");
  assert.deepEqual(temp.data, full);
}
console.log(
  "Tray · 14 original positions, 52 viewing checks, reversal, restore and write guards.",
);
