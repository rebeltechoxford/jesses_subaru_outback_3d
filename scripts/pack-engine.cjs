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

const {restoreStudy}=require("../shared-glb.mjs");
const engine=read();
function images(bytes) {
  const n=bytes.readUInt32LE(12), gltf=JSON.parse(bytes.toString("utf8",20,20+n));
  return gltf.images.map(img=>{
    const v=gltf.bufferViews[img.bufferView];
    return [28+n+(v.byteOffset||0),v.byteLength];
  });
}
const originals=images(engine);
function shareImages(bytes){
  const cleared=Buffer.from(bytes), table=[];
  for(const [to,n] of images(bytes)){
    const match=originals.find(([from,len])=>len===n && bytes.subarray(to,to+n).equals(engine.subarray(from,from+n)));
    if(!match)continue;
    table.push([to,match[0],n]);
    cleared.fill(0,to,to+n);
  }
  return Buffer.concat([Buffer.from(JSON.stringify(table)+"\n"),cleared]);
}

// Keep the exact Blender export for offline analysis. Only the compressed
// versions ship in the Sites checkout. A build in that checkout verifies them.
for (const [source,target] of [["assets/egr06.glb","assets/egr06.bin"],["assets/release06.glb","assets/release06.bin"],["release-context.json","release-context.bin"]]) {
  const path="dist/"+source, packedPath="dist/"+target;
  const isGLB=path.endsWith(".glb");
  const unpack=()=>{
    const raw=zlib.gunzipSync(fs.readFileSync(packedPath));
    return isGLB?Buffer.from(restoreStudy(raw,engine)):raw;
  };
  if(fs.existsSync(path)){
    const bytes=fs.readFileSync(path);
    fs.writeFileSync(packedPath,zlib.gzipSync(isGLB?shareImages(bytes):bytes,{level:9}));
    assert.ok(unpack().equals(bytes));
  }else{
    const bytes=unpack();
    if(source.endsWith(".json")) JSON.parse(bytes);
    else assert.equal(bytes.toString("ascii",0,4),"glTF");
  }
}
