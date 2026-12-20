const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8357, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const [width, height] of [
      [1350, 900],
      [390, 844],
      [1024, 768],
    ]) {
      const p = await browser.newPage({ viewport: { width, height } }),
        errors = [];
      p.on("pageerror", (e) => {
        console.error(e);
        errors.push(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      p.setDefaultTimeout(40000);
      const panel = p.locator(".engine-panel");
      const circuit = panel.locator("[data-circuit]"),
        walls = panel.locator("[data-walls]");
      const shot = async (key, n) => {
        await p.waitForTimeout(230);
        assert.equal(+(await panel.getAttribute("data-passage-count")), n);
        assert.ok(
          await panel.evaluate((e) => e.scrollWidth <= e.clientWidth + 2),
        );
        await p.screenshot({
          path: "screenshots/passages-" + key + "-" + width + ".png",
        });
      };
      await p.goto("http://127.0.0.1:8357/#engine-passages");
      await circuit.waitFor();
      await shot("all", 3);
      await circuit.selectOption("coolant");
      await walls.selectOption("liners");
      await shot("coolant", 7);
      await walls.selectOption("ghost");
      await circuit.selectOption("pressure");
      // One flow mesh, six liners and five solids per bank including M7 iron.
      const surrounded = 1 + 6 + 2 * 5;
      await shot("pressure", surrounded);
      await walls.selectOption("solid");
      await panel.locator("#eng-split").fill("42");
      await shot("section", surrounded);
      await circuit.selectOption("return");
      await panel.locator("[data-whole]").click();
      assert.equal(await panel.locator("#eng-split").inputValue(), "0");
      assert.equal(await walls.inputValue(), "bare");
      await shot("return", 1);
      await panel.locator("[data-reset]").click();
      assert.ok(await circuit.isHidden());
      await p.goto(
        "http://127.0.0.1:8357/?circuit=pressure&walls=ghost#engine-passages",
      );
      await circuit.waitFor();
      assert.equal(await circuit.inputValue(), "pressure");
      assert.equal(await walls.inputValue(), "ghost");
      await panel.locator("[data-finishes]").click();
      await p.locator("footer").waitFor();
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      assert.deepEqual(errors, []);
      console.log(width, "passages passed");
      await p.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
  server.close();
});
