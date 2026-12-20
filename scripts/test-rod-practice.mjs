import fs from "node:fs";
import assert from "node:assert/strict";
import { rodModel, rodKey, members } from "../rod-practice.mjs";
import { practiceStore, trayKey } from "../shell-practice.mjs";

export function checkRodPractice(inner) {
  const audit = JSON.parse(fs.readFileSync("dist/journals.json"));
  const fit = JSON.parse(fs.readFileSync("dist/rod-fit.json"));
  const model = rodModel(audit.stations, fit);
  const invalid = structuredClone(audit.stations);
  invalid.p1.halves.reverse();
  assert.throws(() => rodModel(invalid, fit));
  const memory = new Map([
    [trayKey, "main bearings"],
    ["ez36.journal-observations.v1", "journal"],
  ]);
  const storage = {
    getItem: (k) => memory.get(k) ?? null,
    setItem: (k, v) => memory.set(k, v),
  };
  const load = () => practiceStore(model, storage, rodKey);
  let db = load();
  const save = (pin, key, op) => {
    const before = db.data;
    const next = model.change(before, pin, key, op, pin, key);
    assert.ok(db.save(next));
    db = load();
    assert.deepEqual(db.data, next);
    assert.equal(db.data.focus, pin);
    for (const p of model.pins)
      for (const k of model.keys)
        if (p !== pin || k !== key)
          assert.deepEqual(db.data.sets[p].items[k], before.sets[p].items[k]);
  };
  const seen = new Set();
  let rejected = 0,
    hit = 0;
  for (const pin of model.pins) {
    const { n, shaft, hardware, paths } = model.index[pin];
    assert.equal(inner.get(shaft).userData.body, "crank");
    for (const path of Object.values(paths)) {
      assert.ok(path.seated);
      if (path.blockers.length) hit++;
    }
    for (const key of model.keys) {
      for (const id of members(key, hardware[key])) {
        assert.equal(inner.get(id).userData.body, "rod." + n);
        seen.add(id);
      }
      assert.throws(() => model.change(db.data, pin, key, "undo"));
      save(pin, key, "tag");
      if (key !== "B")
        assert.throws(() => model.change(db.data, pin, key, "match", pin, key));
    }
  }
  assert.equal(seen.size, 54);
  assert.equal(hit, 6);
  for (const pin of [...model.pins].reverse()) {
    for (const key of [...model.keys].reverse()) {
      for (const p of model.pins)
        for (const k of model.keys) {
          if (p === pin && k === key) continue;
          assert.throws(
            () => model.change(db.data, pin, key, "match", p, k),
            /Wrong position/,
          );
          rejected++;
        }
      save(pin, key, "match");
      if (key !== "rod")
        assert.throws(() => model.change(db.data, pin, "rod", "undo"));
    }
  }
  assert.equal(rejected, 1260);
  const full = structuredClone(db.data);
  for (const edit of [
    (s) => (s.bank = "LH"),
    (s) => (s.shaft = "ezi.crank.pin.4"),
    (s) => (s.items.rod.id = "ezi.cyl.3.rod"),
    (s) => (s.items.rodHalf.id = s.items.capHalf.id),
    (s) => (s.items.B.id = s.items.A.id),
    (s) => (s.items.A.state = "Open"),
    (s) => delete s.items.cap,
    (s) => (s.items.cap.state = "Safe"),
    (s) => (s.torque = 1),
  ]) {
    const bad = structuredClone(full);
    edit(bad.sets.p1);
    assert.throws(() => model.validate(bad));
  }
  const stale = load();
  for (const pin of model.pins) {
    for (const key of model.keys) save(pin, key, "undo");
    for (const key of model.keys) save(pin, key, "undo");
  }
  assert.equal(stale.save(full), false);
  assert.equal(stale.state, "stale");
  assert.equal(memory.get(trayKey), "main bearings");
  assert.equal(memory.get("ez36.journal-observations.v1"), "journal");
  memory.set(rodKey, "broken");
  assert.equal(load().save(full), false);
  assert.equal(memory.get(rodKey), "broken");
  console.log(
    "Rod tray · 54 meshes, 36 positions, 1,260 wrong matches rejected, all transitions restored.",
  );
}
