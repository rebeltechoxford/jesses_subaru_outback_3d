const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8367, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [1050, 390]) {
      const p = await browser.newPage({
        viewport: { width, height: width === 390 ? 844 : 740 },
      });
      const errors = [];
      p.on("pageerror", (e) => {
        console.error(e);
        errors.push(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      await p.goto(
        "http://127.0.0.1:8367/?detail=drive&unit=alternator#engine",
      );
      const panel = p.locator(".engine-panel"),
        unit = panel.getByLabel("Accessory view"),
        range = panel.getByLabel("Belt service progress");
      await unit.waitFor({ timeout: 65000 });
      assert.equal(await unit.inputValue(), "alternator");
      const shot = async (name) => {
        await p.waitForTimeout(500);
        await p.screenshot({
          path:
            (process.env.JOURNAL_SHOTS || "screenshots") +
            "/" +
            name +
            width +
            ".png",
        });
        console.log(name, width);
        assert.match(await panel.innerText(), /Phase 06/);
        assert.ok(
          await panel.evaluate((e) => e.scrollWidth <= e.clientWidth + 2),
        );
      };
      await shot("alt");
      await panel.locator("[data-other]").click();
      await shot("winding");
      await panel.locator("[data-toggle]").click();
      await p.waitForTimeout(500);
      await panel.locator("[data-toggle]").click();
      await unit.selectOption("compressor");
      await shot("ac");
      await unit.selectOption("release");
      await panel.getByLabel("Next step").click();
      assert.equal(await range.inputValue(), "120");
      await panel.locator("[data-toggle]").click();
      await p.waitForTimeout(750);
      await panel.locator("[data-toggle]").click();
      assert.ok(Number(await range.inputValue()) > 120);
      await range.fill("340");
      await shot("release");
      await range.fill("710");
      await shot("loose");
      await range.fill("1000");
      await panel.locator("[data-other]").click();
      assert.equal(await unit.inputValue(), "reinstall");
      await range.fill("1000");
      assert.match(await panel.innerText(), /ME-00475/);
      await shot("back");
      await unit.selectOption("belt");
      await shot("ribs");
      await panel.locator("[data-toggle]").click();
      await shot("weave");
      for (const view of ["tensioner", "route"]) await unit.selectOption(view);
      await panel.getByLabel("Engine detail").selectOption("all");
      assert.ok(!(await unit.isVisible()));
      assert.deepEqual(errors, []);
      await p.close();
    }
  } finally {
    await browser.close();
  }
})()
  .catch((err) => {
    console.error(err);
    process.exitCode = 1;
  })
  .finally(() => server.close());
