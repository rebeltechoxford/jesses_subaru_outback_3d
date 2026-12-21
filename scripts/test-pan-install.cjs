const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8361, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const page = await browser.newPage({
        hasTouch: width !== 1350,
        viewport: {
          width,
          height: width === 390 ? 844 : width === 1350 ? 900 : 768,
        },
      });
      const errors = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      page.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      page.setDefaultTimeout(45000);
      const panel = page.locator(".engine-panel"),
        mode = panel.getByLabel("Case display");
      const stage = panel.getByLabel("Assembly stage"),
        range = panel.locator("#assembly-mm");
      const next = panel.locator("[data-assembly-advance]"),
        near = panel.locator("[data-assembly-approach]"),
        title = panel.locator(".frame-info strong");
      const base = "http://127.0.0.1:8361/?case=assemble";
      const snap = async (name, count) => {
        await page.waitForTimeout(245);
        assert.equal(
          await panel.getAttribute("data-seam-count"),
          String(count),
        );
        assert.equal(await panel.getAttribute("data-cycle"), "0");
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.ok(
          await panel.evaluate((x) => x.clientWidth + 2 >= x.scrollWidth),
        );
        if (process.env.JOURNAL_SHOTS)
          await page.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + name + width + ".png",
          });
      };
      const click = (el) => (width === 1350 ? el.click() : el.tap());
      const view = panel.getByLabel("Pan view"),
        ring = panel.getByLabel("Transfer ring");
      const load = async (params) => {
        await page.goto(base + "&stage=pan&" + params + "#engine-crank");
        await stage.waitFor();
        assert.equal(await stage.inputValue(), "pan");
      };
      await load("pan=joint&travel=0");
      await snap("approach", 320);
      await click(near);
      assert.equal(await range.inputValue(), "90");
      await snap("approachNear", 320);
      await view.selectOption("block");
      await ring.selectOption("10");
      await snap("block", 277);
      await view.selectOption("land");
      await snap("gasket", 43);
      await view.selectOption("section");
      await snap("section", 0);
      await click(next);
      assert.equal(await range.inputValue(), "92");
      await snap("seat", 0);
      await view.selectOption("detail");
      await snap("detail", 0);
      for (let n = 1; n <= 10; n++) {
        await ring.selectOption(String(n));
        assert.ok((await title.innerText()).includes("Seated"));
      }
      await click(next);
      assert.equal(await range.inputValue(), "0");
      await snap("apart", 0);
      await stage.selectOption("seal");
      await snap("sealAfter", 129);
      assert.ok(await view.isHidden());
      await load("pan=section&ring=8&travel=90.75");
      await snap("front", 0);
      await view.selectOption("detail");
      await snap("close", 0);
      assert.equal(await ring.inputValue(), "8");
      assert.equal(await range.inputValue(), "90.75");
      await mode.selectOption("open");
      assert.equal(await panel.getAttribute("data-pan-view"), null);
      await load("pan=block&ring=7&travel=0");
      await snap("ringsLink", 277);
      assert.deepEqual(errors, []);
      await page.close();
      console.log(
        width,
        "upper pan, land, 10 ring sections, travel and direct links passed",
      );
    }
  } finally {
    await browser.close();
  }
})()
  .catch((e) => {
    console.error(e);
    process.exitCode = 1;
  })
  .finally(() => server.close());
