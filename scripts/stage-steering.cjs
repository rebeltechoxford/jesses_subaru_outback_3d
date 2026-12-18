const fs = require("node:fs");
const b = fs.readFileSync("dist/outback.glb");
const end = 20 + b.readUInt32LE(12);
const g = JSON.parse(b.toString("utf8", 20, end));
const root = g.nodes[g.scenes[0].nodes[0]];
const groups = [
  "wheel",
  "column",
  "drive",
  "pump",
  "lines",
  "rack",
  "pinion",
  "linkage",
];
const inventory = [];
root.name = "Steering reference";
for (const [i, index] of root.children.entries()) {
  const group = g.nodes[index];
  for (const [j, k] of group.children.entries()) {
    const n = g.nodes[k],
      p = g.meshes[n.mesh].primitives[0];
    const key = "ps." + groups[i] + "." + String(j + 1).padStart(3, "0");
    n.name = key;
    n.extras = { ...n.extras, occurrence: key, confidence: "E" };
    inventory.push({
      key,
      group: group.name,
      mesh: n.mesh,
      material: p.material,
      vertices: g.accessors[p.attributes.POSITION].count,
      originMM: (n.matrix
        ? n.matrix.slice(12, 15)
        : n.translation || [0, 0, 0]
      ).map((v) => Math.round(v * 1e5) / 1000),
    });
  }
}
if (inventory.length !== 753 || root.matrix[0] !== 0.1)
  throw Error("Reconcile baseline before importing");
fs.writeFileSync(
  "data/steering-baseline.json",
  JSON.stringify(inventory, null, 1),
);
let json = Buffer.from(JSON.stringify(g));
json = Buffer.concat([json, Buffer.alloc((4 - (json.length % 4)) % 4, 32)]);
const out = Buffer.concat([b.subarray(0, 20), json, b.subarray(end)]);
out.writeUInt32LE(out.length, 8);
out.writeUInt32LE(json.length, 12);
fs.mkdirSync(".work", { recursive: true });
fs.writeFileSync(".work/steering.glb", out);
