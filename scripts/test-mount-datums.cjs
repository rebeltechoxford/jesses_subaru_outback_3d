const { chromium } = require("playwright-core");
const { createServer } = require("http-server");
const assert = require("node:assert/strict");
(async () => {
  const server = createServer({ root: "dist", cache: -1 });
  server.listen(8396, "127.0.0.1");
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    for (const width of [390, 1350]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      await page.goto("http://127.0.0.1:8396/systems/mount-datums.html");
      for (const [point, answer] of [
        [72, "96.81"],
        [78, "0.34"],
        [72, "96.81"],
      ]) {
        await page.getByRole("button", { name: "From point " + point }).click();
        assert.equal(
          await page.locator("output").innerText(),
          answer + " mm apart",
        );
        assert.equal(await page.locator("#dots circle").count(), 2);
        assert.ok(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        if (point === 78)
          await page.screenshot({
            path: ".work/pin06/spacing-" + width + ".png",
          });
      }
      assert.deepEqual(errors, []);
      await page.close();
      console.log(width, "verified both comparisons");
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
