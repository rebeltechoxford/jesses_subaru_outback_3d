const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const data = require("../dist/access06.json");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
const base = "http://127.0.0.1:8395/";
server.listen(8395, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [1350, 390]) {
      const page = await browser.newPage({
        viewport: { width, height: width > 500 ? 900 : 844 },
      });
      page.setDefaultTimeout(70000);
      const errors = [];
      page.on("pageerror", (e) => {
        errors.push(e.message);
        console.log(e.message);
      });
      page.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.status() + " " + r.url());
      });
      const panel = page.locator(".anatomy-panel");
      const slider = panel.getByLabel("Extraction position");
      const select = panel.getByLabel("Access study");
      const click = (k) => panel.locator("[data-" + k + "]").click();
      const snap = async (label) => {
        await page.waitForTimeout(350);
        const folder = width > 500 ? "screenshots/" : ".work/access06/";
        fs.mkdirSync(folder, { recursive: true });
        await page.screenshot({ path: folder + "access-" + label + ".png" });
        assert.ok(
          await panel.evaluate(
            (e) =>
              e.scrollWidth <= e.clientWidth + 1 &&
              e.getBoundingClientRect().bottom <= innerHeight + 1,
          ),
        );
      };
      const key = width > 500 ? "filter" : "switch";
      await page.goto(base + "?access=" + key + "#anatomy");
      await slider.waitFor();
      assert.equal(await select.inputValue(), key);
      for (const name of ["filter", "switch"]) {
        await select.selectOption(name);
        assert.equal(await slider.inputValue(), "0");
        await snap(name);
        await click("near");
        const row = data[name].poses[+(await slider.inputValue())];
        assert.equal(row[3], Math.min(...data[name].poses.map((p) => p[3])));
        await click("view");
        await click("next");
        await click("next");
        assert.equal(+(await slider.inputValue()), data[name].stops[2]);
        await click("next");
        assert.equal(+(await slider.inputValue()), data[name].stops[3]);
        await snap(name + "-clear");
        await click("prev");
        await slider.fill("38");
        await click("view");
        console.log(width, name, "passed");
      }
      await select.selectOption("socket");
      assert.ok(await slider.isHidden());
      assert.match(await panel.innerText(), /Blocked by the filter/);
      await snap("socket");
      await select.selectOption("e11");
      await slider.waitFor();
      assert.match(await panel.innerText(), /GOr/);
      await snap("e11");
      await click("next");
      await click("next");
      await click("next");
      assert.equal(await slider.inputValue(), "80");
      await snap("e11-open");
      await click("exit");
      await panel.locator("[data-extract]").click();
      await slider.waitFor();
      await click("exit");
      await click("reset");
      assert.match(await panel.innerText(), /8,339/);
      assert.deepEqual(errors, []);
      await page.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
