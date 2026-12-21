const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8356, "127.0.0.1");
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
      const base = "http://127.0.0.1:8356/?case=assemble";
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
      await page.goto(base + "&cycle=360#engine-crank");
      await stage.waitFor();
      assert.equal(await stage.inputValue(), "shaft");
      await snap("lower", 56);
      for (const [name, count, limit, pg] of [
        ["shaft", 56, 120, 209],
        ["case", 83, 240, 210],
        ["seal", 84, 44, 212],
      ]) {
        assert.equal(await stage.inputValue(), name);
        assert.equal(await range.inputValue(), "0");
        assert.equal(await range.getAttribute("max"), String(limit));
        assert.ok(
          (await panel.locator("[data-ref]").getAttribute("href")).endsWith(
            "page=" + pg,
          ),
        );
        await snap(name + "Start", count);
        await click(near);
        assert.equal(
          await range.inputValue(),
          String(limit - (name === "seal" ? 9.5 : 2)),
        );
        await snap(name + "Close", count);
        if (name === "seal") {
          assert.match(
            await panel.locator(".frame-info span").innerText(),
            /Housing contact/,
          );
          await range.fill("34.75");
          assert.match(
            await panel.locator(".frame-info span").innerText(),
            /shaft contact/,
          );
        }
        await click(next);
        assert.equal(await range.inputValue(), String(limit));
        assert.match(await title.innerText(), /Seated in model/);
        await snap(name + "Seated", count);
        await click(next);
      }
      assert.equal(await stage.inputValue(), "shaft");
      await mode.selectOption("lift");
      await snap("liftAfter", 57);
      await mode.selectOption("open");
      assert.ok(await stage.isHidden());
      assert.ok(await panel.locator("[data-turn]").isVisible());
      await mode.selectOption("assemble");
      await stage.selectOption("seal");
      await snap("sealFromMenu", 84);
      await page.goto(base + "&stage=case&travel=186.5#engine-crank");
      await stage.waitFor();
      assert.equal(await stage.inputValue(), "case");
      assert.equal(await range.inputValue(), "186.5");
      await snap("caseMin", 83);
      await page.goto(base + "&stage=seal&travel=34.5#engine-crank");
      await stage.waitFor();
      assert.equal(
        await range.getAttribute("aria-valuetext"),
        "9.5 mm to seat",
      );
      await snap("sealLink", 84);
      assert.deepEqual(errors, []);
      await page.close();
      console.log(
        width,
        "three assembly views, seating, contact transitions, reset, lift and direct links passed",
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
