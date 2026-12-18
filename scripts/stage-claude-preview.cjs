// Stage dist/ for the private claude.ai Artifact preview. Run from the project root:
//   node scripts/stage-claude-preview.cjs
// Preview-only packaging, separate from the OpenAI Sites release. The source
// checkout is never modified. Each run writes a fresh .work/claude-preview-<id>/.
//
// Host limits handled here:
// - Raw assets/ez36.glb is omitted. The app reads the gzip payload ez36.bin.
// - Files over PART_BYTES are split into byte-exact parts. An inline fetch shim
//   rebuilds them, checks length and SHA-256, and returns the original bytes,
//   so ez36.bin still reaches JavaScript as raw gzip (1f 8b). Missing parts throw.
// - The host supplies <!doctype>, <html>, charset and viewport, so those are
//   removed from the staged index.html. Everything else is unchanged.
const fs = require("node:fs"),
  path = require("node:path"),
  crypto = require("node:crypto"),
  assert = require("node:assert/strict");
const PART_BYTES = 14_000_000;
const source = path.resolve("dist");
const out = path.resolve(
  ".work",
  "claude-preview-" + crypto.randomUUID().replace(/-/g, ""),
);
const files = [];
(function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) walk(full);
    else files.push(path.relative(source, full).split(path.sep).join("/"));
  }
})(source);
const manifest = {};
let total = 0,
  count = 0;
const write = (rel, data) => {
  const target = path.join(out, rel);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, data);
  total += data.length;
  count++;
};
for (const rel of files.sort()) {
  if (rel === "assets/ez36.glb" || rel === "index.html") continue;
  const data = fs.readFileSync(path.join(source, rel));
  if (data.length <= PART_BYTES) {
    write(rel, data);
    continue;
  }
  const parts = [];
  for (let i = 0, k = 0; i < data.length; i += PART_BYTES, k++) {
    parts.push(rel + ".part" + k);
    write(rel + ".part" + k, data.subarray(i, i + PART_BYTES));
  }
  manifest[rel] = {
    parts,
    bytes: data.length,
    sha256: crypto.createHash("sha256").update(data).digest("hex"),
  };
}
assert.equal(
  fs
    .readFileSync(path.join(source, "assets/ez36.bin"))
    .subarray(0, 2)
    .toString("hex"),
  "1f8b",
);
const shim = `<script>
// Preview host only: rebuild files that were split to fit the per-file limit.
(() => {
  const parts = ${JSON.stringify(manifest)};
  const fetchFile = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const url = new URL(typeof input === "string" ? input : input.url, document.baseURI);
    const key = Object.keys(parts).find((k) => url.pathname.endsWith("/" + k));
    if (!key) return fetchFile(input, init);
    const entry = parts[key];
    const chunks = await Promise.all(entry.parts.map(async (p) => {
      const r = await fetchFile(new URL(p, document.baseURI));
      if (!r.ok) throw Error("Preview part unavailable (" + r.status + "): " + p);
      return new Uint8Array(await r.arrayBuffer());
    }));
    const bytes = new Uint8Array(entry.bytes);
    let at = 0;
    for (const c of chunks) { bytes.set(c, at); at += c.length; }
    if (at !== entry.bytes) throw Error("Preview file length mismatch: " + key);
    const hash = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)), (b) => b.toString(16).padStart(2, "0")).join("");
    if (hash !== entry.sha256) throw Error("Preview file hash mismatch: " + key);
    return new Response(bytes, { status: 200, headers: { "Content-Type": "application/octet-stream", "Content-Length": String(bytes.length) } });
  };
})();
</script>
`;
let html = fs.readFileSync(path.join(source, "index.html"), "utf8");
const before = html.length;
html = html
  .replace(/^<!doctype html>\s*/i, "")
  .replace(/<html lang="en">\s*/, "")
  .replace(/<\/html>\s*$/, "")
  .replace(/<link rel="icon" href="data:," \/>\s*/, "")
  .replace(
    /<meta charset="utf-8" \/><meta\s+name="viewport"\s+content="width=device-width,initial-scale=1"\s*\/>/,
    "",
  );
assert.ok(
  !/<!doctype|<html|<\/html>|<meta charset/i.test(html),
  "wrapper left behind",
);
assert.ok(before - html.length < 250, "unexpected removal");
html = html.replace(
  '<script src="app.js"></script>',
  shim + '  <script src="app.js"></script>',
);
assert.ok(html.includes("Preview host only"));
write("index.html", Buffer.from(html));
// Self-check: rebuilding every split file reproduces the source bytes.
for (const [rel, e] of Object.entries(manifest)) {
  const joined = Buffer.concat(
    e.parts.map((p) => fs.readFileSync(path.join(out, p))),
  );
  assert.ok(joined.equals(fs.readFileSync(path.join(source, rel))), rel);
}
console.log(
  JSON.stringify(
    {
      out,
      files: count,
      megabytes: +(total / 1048576).toFixed(2),
      split: Object.fromEntries(
        Object.entries(manifest).map(([k, v]) => [k, v.parts.length]),
      ),
    },
    null,
    1,
  ),
);
