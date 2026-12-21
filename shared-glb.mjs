// Packed studies replace identical embedded images with references to the
// already-loaded engine GLB. Offsets are absolute, in uncompressed bytes.
export function restoreStudy(bytes, engine) {
  const end = bytes.indexOf(10);
  if (end < 1) throw Error("Missing GLB image directory");
  const table = JSON.parse(new TextDecoder().decode(bytes.subarray(0,end)));
  const glb = new Uint8Array(bytes.subarray(end+1));
  for (const [to,from,n] of table) {
    if (from < 0 || n < 1 || from+n > engine.length) throw Error("Missing engine texture");
    glb.set(engine.subarray(from,from+n), to);
  }
  return glb;
}
