const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8359, "127.0.0.1");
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
      const base = "http://127.0.0.1:8359/?case=assemble";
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
      const modeButton = (name) =>
        panel.locator('[data-tool-view="' + name + '"]');
      const open = async (tool, travel) => {
        await page.goto(
          base +
            "&stage=seal&tool=" +
            tool +
            "&travel=" +
            travel +
            "#engine-crank",
        );
        await stage.waitFor();
        assert.equal(await stage.inputValue(), "seal");
        assert.equal(await panel.getAttribute("data-seal-tool"), tool);
        assert.equal(
          await modeButton(tool).getAttribute("aria-pressed"),
          "true",
        );
      };
      await open("guide", 0);
      await snap("guideStart", 128);
      assert.match(await title.innerText(), /499597100/);
      await range.fill("24");
      await snap("guideFace", 128);
      assert.match(
        await panel.locator(".frame-info span").innerText(),
        /20 mm/,
      );
      await click(next);
      await snap("guideBolts", 128);
      await click(next);
      assert.equal(await range.inputValue(), "0");
      assert.equal(await panel.getAttribute("data-seal-tool"), "driver");
      await click(next);
      assert.match(await title.innerText(), /499587200/);
      await snap("driverIn", 129);
      await click(near);
      assert.equal(await range.inputValue(), "0");
      await snap("driverOut", 129);
      await click(modeButton("section"));
      await snap("cutStart", 0);
      for (const n of [12, 24, 32.5, 34.5, 43.75, 44]) {
        await range.fill(String(n));
        await snap("cut" + n, 0);
      }
      assert.match(await title.innerText(), /Seated/);
      await click(modeButton("lip"));
      await snap("lipSeat", 0);
      await range.fill("33");
      await snap("lipGuide", 0);
      await click(next);
      await click(modeButton("bare"));
      await snap("backToSeal", 129);
      await click(modeButton("section"));
      await click(next);
      assert.equal(await stage.inputValue(), "shaft");
      assert.ok(await modeButton("driver").isHidden());
      await snap("clean", 56);
      await open("section", 34.5);
      await snap("cutLink", 0);
      assert.equal(await range.inputValue(), "34.5");
      await mode.selectOption("lift");
      await snap("oldLift", 57);
      assert.equal(await panel.getAttribute("data-seal-tool"), null);
      await mode.selectOption("open");
      assert.ok(await panel.locator("[data-turn]").isVisible());
      await open("driver", 15);
      await snap("driverLink", 129);
      await click(modeButton("guide"));
      await snap("guideLink", 128);
      assert.deepEqual(errors, []);
      await page.close();
      console.log(
        width,
        "guide, opposed bolts, driver, section, direct links and view reset passed",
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
