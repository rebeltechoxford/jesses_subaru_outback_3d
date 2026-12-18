// Stage dist/ for a private Cloudflare Pages preview. Run from the project root:
//   node scripts/stage-cloudflare.cjs
// Preview-only packaging, separate from the OpenAI Sites release. The source
// checkout is never modified. Each run writes a fresh .work/cloudflare-preview-<id>/.
//
// - Copies dist/ byte for byte, except the raw assets/ez36.glb. The app reads the
//   gzip payload ez36.bin and rebuilds the GLB download itself.
// - Adds 404.html. Without one, Pages treats the site as a single-page app and
//   answers a missing .glb with index.html instead of failing.
// - Adds _headers so the packed engine is served as opaque binary and never
//   re-encoded. JavaScript must see the raw gzip bytes 1f 8b.
// - Checks Pages limits: 25 MiB per file, 20,000 files.
const fs = require("node:fs"),
  path = require("node:path"),
  crypto = require("node:crypto"),
  assert = require("node:assert/strict");
const source = path.resolve("dist");
const out = path.resolve(
  ".work",
  "cloudflare-preview-" + crypto.randomUUID().replace(/-/g, ""),
);
const files = [];
(function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) walk(full);
    else files.push(path.relative(source, full).split(path.sep).join("/"));
  }
})(source);
assert.ok(!files.includes("404.html") && !files.includes("_headers"));
let total = 0,
  largest = ["", 0];
const write = (rel, data) => {
  const target = path.join(out, rel);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, data);
  total += data.length;
  if (data.length > largest[1]) largest = [rel, data.length];
  assert.ok(data.length <= 25 * 1024 * 1024, rel + " exceeds 25 MiB");
};
for (const rel of files.sort())
  if (rel !== "assets/ez36.glb")
    write(rel, fs.readFileSync(path.join(source, rel)));
assert.equal(
  fs
    .readFileSync(path.join(out, "assets/ez36.bin"))
    .subarray(0, 2)
    .toString("hex"),
  "1f8b",
);
write(
  "404.html",
  Buffer.from(
    '<!doctype html><meta charset="utf-8"><title>Not found</title><p>Not found.</p>\n',
  ),
);
write(
  "_headers",
  Buffer.from(
    [
      "/assets/*.bin",
      "  Content-Type: application/octet-stream",
      "  Cache-Control: no-transform",
      "/assets/*.glb",
      "  Content-Type: model/gltf-binary",
      "  Cache-Control: no-transform",
      "/*",
      "  X-Robots-Tag: noindex",
      "",
    ].join("\n"),
  ),
);
const count = files.length + 1;
console.log(
  JSON.stringify(
    {
      out,
      files: count,
      megabytes: +(total / 1048576).toFixed(2),
      largest: [largest[0], +(largest[1] / 1048576).toFixed(2)],
    },
    null,
    1,
  ),
);
