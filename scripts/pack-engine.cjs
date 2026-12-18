const fs = require("node:fs"),
  zlib = require("node:zlib"),
  assert = require("node:assert/strict");
const raw = "dist/assets/ez36.glb",
  target = "dist/assets/ez36.bin";
if (fs.existsSync(raw)) {
  const glb = fs.readFileSync(raw);
  const packed = zlib.gzipSync(glb, { level: 9 });
  assert.ok(packed.length <= 25 * 1024 * 1024);
  assert.ok(glb.equals(zlib.gunzipSync(packed)));
  fs.writeFileSync(target, packed);
} else {
  // A Sites checkout ships only the lossless distribution file.
  assert.equal(
    zlib.gunzipSync(fs.readFileSync(target)).toString("ascii", 0, 4),
    "glTF",
  );
}
