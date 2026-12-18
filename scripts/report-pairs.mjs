// Compare the immutable 136b89c baseline to all contacts in the reviewed export.
import fs from "node:fs";
import assert from "node:assert/strict";
const read = (name) => JSON.parse(fs.readFileSync(name, "utf8"));
const rules = read("scripts/interface-rules.json");
const original = read(".work/pairs/base.json");
const key = ([x, y]) => [x, y].sort().join("|");
const final = new Map(
  read(".work/pairs/compared.json").map((r) => [key(r), r]),
);
const current = new Set();
for (const [x, m] of Object.entries(read(".work/viewer-contacts.json")))
  for (const y of m.intersects) current.add(key([x, y]));
const old = new Set(original.map(key));
assert.equal(old.size, 2181);
assert.deepEqual(new Set(final.keys()), new Set([...current, ...old]));
const family = (id) =>
  id.startsWith("structure.")
    ? "frame." + id.split(".").pop()
    : id.split(".").slice(3).join(".").replace(/-?\d+/g, "").replace(/\.$/, "");
const reasons = [];
const rows = [];
const results = [];
const stats = {};
const round = (v) => Number(v.toFixed(4));
for (const [x, y, before, percent] of [
  ...original,
  ...[...final.values()].filter((r) => !old.has(key(r))),
]) {
  const id = key([x, y]);
  const extra = !old.has(id);
  const [, , v, pct, cap] = final.get(id);
  const interfaceName = [family(x), family(y)].sort().join("/");
  assert.ok(rules[interfaceName], interfaceName);
  let [kind, reason] = rules[interfaceName];
  if (kind === "fit" && before <= 0.01) {
    kind = "seat";
    reason = "Nominal bearing contact at the outer race.";
  }
  if (kind === "fit") {
    assert.ok(!extra && v <= 0.01 && !current.has(id), id + " residual " + v);
  }
  if (!current.has(id)) assert.ok(v <= 0.01, "Possible buried solid " + id);
  if (extra) assert.ok(["integral", "detail"].includes(kind));
  if (!reasons.includes(reason)) reasons.push(reason);
  const group = extra ? "added" : kind;
  stats[group] = (stats[group] || 0) + 1;
  const number = rows.length + 1;
  rows.push([
    number,
    x,
    y,
    kind,
    extra ? null : round(before),
    round(v),
    reasons.indexOf(reason),
    cap,
  ]);
  results.push([
    number,
    extra ? "additional" : "original",
    x,
    y,
    interfaceName,
    kind,
    reason,
    extra ? "" : before,
    v,
    extra ? "" : percent,
    pct,
    current.has(id),
    cap,
  ]);
}
const columns =
  "id,source,part_a,part_b,interface,category,reason,before_mm3,after_mm3,before_percent_smaller,after_percent_smaller,current_surface_contact,capped_frame_estimate";
fs.writeFileSync(
  "documentation/phase03-pairs.csv",
  columns +
    "\n" +
    results
      .map((r) =>
        r
          .map((x) =>
            typeof x === "string" ? '"' + x.replaceAll('"', '""') + '"' : x,
          )
          .join(","),
      )
      .join("\n") +
    "\n",
);
fs.copyFileSync("documentation/phase03-pairs.csv", "dist/phase03-pairs.csv");
fs.writeFileSync("pair-review.json", JSON.stringify({ reasons, rows }) + "\n");
console.log({
  stats,
  current: current.size,
  removed: original.filter((r) => !current.has(key(r))).length,
});
