const fs = require("node:fs"),
  zlib = require("node:zlib"),
  assert = require("node:assert/strict");
const raw = "dist/assets/ez36.glb",
  target = "dist/assets/ez36.bin";
const tail = "dist/assets/ez36-tail.bin";
const read = () =>
  zlib.gunzipSync(Buffer.concat([target, tail].map((p) => fs.readFileSync(p))));
if (fs.existsSync(raw)) {
  const glb = fs.readFileSync(raw);
  const packed = zlib.gzipSync(glb, { level: 9 });
  const split = Math.ceil(packed.length / 2);
  assert.ok(split <= 25 * 1024 * 1024);
  assert.ok(glb.equals(zlib.gunzipSync(packed)));
  fs.writeFileSync(target, packed.subarray(0, split));
  fs.writeFileSync(tail, packed.subarray(split));
  assert.ok(glb.equals(read()));
} else {
  // A Sites checkout ships only the lossless distribution file.
  assert.equal(read().toString("ascii", 0, 4), "glTF");
}

// Keep the exact Blender export for offline analysis. Only the compressed
// versions ship in the Sites checkout. A build in that checkout verifies them.
for (const [source,target] of [["assets/release06.glb","assets/release06.bin"],["release-context.json","release-context.bin"]]) {
  const path="dist/"+source, packedPath="dist/"+target;
  if(fs.existsSync(path)){
    const bytes=fs.readFileSync(path);
    fs.writeFileSync(packedPath,zlib.gzipSync(bytes,{level:9}));
    assert.ok(zlib.gunzipSync(fs.readFileSync(packedPath)).equals(bytes));
  }else{
    const bytes=zlib.gunzipSync(fs.readFileSync(packedPath));
    if(source.endsWith(".json")) JSON.parse(bytes);
    else assert.equal(bytes.toString("ascii",0,4),"glTF");
  }
}
