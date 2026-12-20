const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8379, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const page = await browser.newPage({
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
      const stage = panel.getByLabel("Lift stage"),
        range = panel.locator("#lift-mm");
      const toggle = panel.locator("[data-upper-bank]"),
        title = panel.locator(".frame-info strong");
      const base = "http://127.0.0.1:8379/?case=lift";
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
      await page.goto(base + "&cycle=360#engine-crank");
      await stage.waitFor();
      assert.equal(await mode.inputValue(), "lift");
      assert.equal(await stage.inputValue(), "shaft");
      assert.equal(await range.inputValue(), "120");
      assert.equal(
        await panel.locator("[data-review]").getAttribute("href"),
        "./crank-lift.json",
      );
      await snap("lift", 57);
      if (width === 390) {
        const clip = { x: 273, y: 276, width: 10, height: 10 };
        const original = await page.screenshot({ clip });
        await page.mouse.click(277, 280);
        await page.waitForTimeout(150);
        assert.equal(await title.innerText(), "M6 · LH shell");
        assert.ok(!original.equals(await page.screenshot({ clip })));
        await snap("picked", 57);
      }
      await toggle.click();
      await snap("both", 84);
      await stage.selectOption("case");
      assert.equal(await range.inputValue(), "240");
      assert.ok(await toggle.isHidden());
      await snap("park", 84);
      await range.fill("0");
      await snap("rest", 84);
      await stage.selectOption("seal");
      assert.equal(await range.inputValue(), "44");
      await snap("aft", 57);
      await range.fill("9.5");
      await snap("lip", 57);
      assert.match(await panel.innerText(), /still touches the housing/);
      await range.fill("10");
      assert.match(await panel.innerText(), /cleared both contact surfaces/);
      await range.fill("0");
      await snap("seated", 57);
      await stage.selectOption("shaft");
      for (const v of ["0", "0.25", "51.5", "120", "0"]) {
        await range.fill(v);
        assert.equal(await range.getAttribute("aria-valuetext"), v + " mm");
      }
      await snap("retained", 57);
      await mode.selectOption("parting");
      assert.ok(await stage.isHidden());
      await snap("normal", 84);
      await mode.selectOption("open");
      assert.ok(await panel.locator("[data-turn]").isVisible());
      await page.goto(base + "&stage=seal&travel=19.5#engine-crank");
      await stage.waitFor();
      assert.equal(await stage.inputValue(), "seal");
      assert.equal(await range.inputValue(), "19.5");
      assert.match(await title.innerText(), /Rear seal/);
      await snap("partial", 57);
      await page.goto(base + "&stage=shaft&travel=500&rh=1#engine-crank");
      await stage.waitFor();
      assert.equal(await range.inputValue(), "120");
      await snap("clamp", 84);
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed lift, seal, RH case, reversal, clamping and view reset",
      );
      await page.close();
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
