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
      const stage = panel.locator("[data-oil-stage]"),
        mode = panel.locator("[data-oil-view]");
      await p.goto("http://127.0.0.1:8357/#engine-oil");
      await stage.waitFor();
      const shot = async (key, n) => {
        await p.waitForTimeout(280);
        const count = +(await panel.getAttribute("data-oil-count"));
        console.log(width, key, count);
        assert.ok(n ? count === n : count > 0);
        assert.ok(
          await panel.evaluate((e) => e.scrollWidth <= e.clientWidth + 2),
        );
        await p.screenshot({
          path:
            (width === 1350 && ["cartridge", "cooler", "drill"].includes(key)
              ? "screenshots/"
              : ".work/oil06/") +
            "oil-" +
            key +
            "-" +
            width +
            ".png",
        });
      };
      await shot("cartridge", 15);
      await panel.locator("[data-intact]").click();
      assert.equal(await panel.locator("input").inputValue(), "0");
      for (const key of ["cooler", "pump", "pan", "drill", "seals", "system"]) {
        await stage.selectOption(key);
        await shot(key);
        if (key === "seals") continue;
        await mode.selectOption("paths");
        await shot(
          key + "-paths",
          { cooler: 4, pump: 3, pan: 5, drill: 6, system: 18 }[key],
        );
      }
      await mode.selectOption("slice");
      await panel.locator("input").fill("42");
      await panel.locator("[data-reset]").click();
      assert.ok(await stage.isHidden());
      await p.goto("http://127.0.0.1:8357/?oil=drill&display=paths#engine-oil");
      await stage.waitFor();
      assert.equal(await stage.inputValue(), "drill");
      await shot("direct", 6);
      await panel.locator("[data-finishes]").click();
      await p.locator("footer").waitFor();
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      assert.deepEqual(errors, []);
      console.log(width, "oil system passed");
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
