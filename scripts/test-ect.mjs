// Cross-check the viewer's local-to-world transform against the Python screen.
// Run after check_ect.py. Only temporary vertex data goes to .work.
import {buildSync} from "esbuild";
import fs from "node:fs";
import assert from "node:assert/strict";
import {gunzipSync} from "node:zlib";
import {JSDOM} from "jsdom";
import {Vector3} from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
const dir=".work/ect06/";
fs.mkdirSync(dir,{recursive:true});
buildSync({entryPoints:["ect-study.js"],bundle:true,format:"esm",external:["three"],outfile:dir+"viewer.mjs"});
const {connector}=await import("../"+dir+"viewer.mjs");
globalThis.self=globalThis;
globalThis.createImageBitmap=async()=>({width:1,height:1});
const data=gunzipSync(Buffer.concat(["ez36","ez36-tail"].map(n=>fs.readFileSync("dist/assets/"+n+".bin"))));
const {scene}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),"");
const nodes=scene.children.filter(o=>o.userData.ectRole).map(o=>({o,base:o.position.clone(),orientation:o.quaternion.clone(),geo:o.geometry}));
assert.equal(nodes.length,14);
const dom=new JSDOM("<section><div></div></section>");
globalThis.document=dom.window.document;
const study=connector(document.querySelector("section"),document.querySelector("div"),
  ([x,y,z])=>new Vector3(x,z,-y).multiplyScalar(.001),()=>study.show(true));
const slider=document.querySelector("input");
const order=nodes.map(({o,geo})=>[o.userData.occurrence,geo.attributes.position.count]);
fs.writeFileSync(dir+"order.json",JSON.stringify(order));
const fd=fs.openSync(dir+"positions.bin","w");
const v=new Vector3();
for(let i=0;i<47;i++){
  slider.value=i;
  slider.oninput();
  for(const {o,base,orientation} of nodes){
    o.position.copy(base);
    o.quaternion.copy(orientation);
    study.place(o,base,orientation);
    o.updateMatrixWorld(true);
    const p=o.geometry.attributes.position;
    const buffer=new Float64Array(p.count*3);
    for(let j=0;j<p.count;j++){
      v.fromBufferAttribute(p,j).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
      buffer.set([v.x,-v.z,v.y],3*j);
    }
    fs.writeSync(fd,buffer);
  }
}
fs.closeSync(fd);
study.show(false);
for(const {o,base,orientation,geo} of nodes){
  assert.ok(o.position.equals(base)&&o.quaternion.equals(orientation)&&o.geometry===geo);
}
console.log("47 connector frames written and rest pose restored");
