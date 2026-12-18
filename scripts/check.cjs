// Exercise the same Three.js geometry and DOM as the browser. No GPU is emulated.
const fs = require("node:fs");
const { JSDOM } = require("jsdom");
const { window } = new JSDOM(fs.readFileSync("dist/index.html", "utf8"));
const { document } = window;
Object.assign(globalThis, {
  window,
  document,
  devicePixelRatio: 1,
  Element: window.Element,
  Node: window.Node,
  ResizeObserver: class {
    observe() {}
  },
  requestAnimationFrame: (fn) => fn(),
  FileReader: class {
    async readAsArrayBuffer(blob) {
      this.result = await blob.arrayBuffer();
      this.onloadend();
    }
  },
  __outbackTestRenderer: {
    domElement: document.createElement("canvas"),
    setPixelRatio() {},
    setSize() {},
    render(scene, camera) {
      scene.updateMatrixWorld();
      camera.updateMatrixWorld();
    },
  },
});
Object.defineProperties(document.querySelector("article"), {
  clientWidth: { value: 1050 },
  clientHeight: { value: 700 },
});
window.HTMLDialogElement.prototype.showModal = function () {
  this.open = true;
};
window.HTMLDialogElement.prototype.close = function () {
  this.open = false;
};
const dir = fs.mkdtempSync(
  require("node:path").join(require("node:os").tmpdir(), "outback-"),
);
const outfile = require("node:path").join(dir, "check.cjs");
try {
  require("esbuild").buildSync({
    entryPoints: ["scripts/verify.js"],
    platform: "node",
    bundle: true,
    outfile,
  });
  require(outfile)
    .run()
    .catch((err) => {
      console.error(err);
      process.exitCode = 1;
    });
} finally {
  fs.rmSync(dir, { recursive: true, force: true });
}
