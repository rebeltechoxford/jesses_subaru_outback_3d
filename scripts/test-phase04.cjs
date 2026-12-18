const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8288, "127.0.0.1");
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
      const p = await browser.newPage({ viewport: { width, height } });
      p.setDefaultTimeout(30000);
      const errs = [];
      p.on("pageerror", (e) => errs.push(e.message));
      p.on("console", (m) => {
        if (m.type() === "error") console.log(m.text());
      });
      const click = (name) =>
        p.getByRole("button", { name, exact: true }).click();

      await p.goto("http://127.0.0.1:8288/#brake-control");
      const panel = p.locator(".brake-panel");
      const press = (s) =>
        panel.getByRole("button", { name: s, exact: true }).click();
      await panel.waitFor();
      await p.waitForTimeout(400);
      const snap = async (name) => {
        await p.waitForTimeout(240);
        await p.screenshot({
          path: "screenshots/phase04-" + name + "-" + width + ".png",
        });
        assert.ok(
          await p
            .locator("#structure")
            .evaluate((el) => el.scrollWidth <= el.clientWidth + 2),
        );
      };

      await snap("controls");
      const dl = p.waitForEvent("download");
      await panel.getByText("All finishes").click();
      assert.equal((await dl).suggestedFilename(), "materials.csv");
      await panel.getByText("Wheel brakes").click();
      const gear = p.locator(".gear-panel");
      await gear.waitFor();
      const sel = p.getByRole("combobox", { name: "Suspension component" });
      await p.getByRole("slider", { name: "Spread brakes" }).waitFor();
      assert.match(await gear.innerText(), /Phase 04 · Model/);
      await snap("wheel");
      for (let axle of ["Front", "Rear"]) {
        await gear.getByRole("button", { name: axle, exact: true }).click();
        for (let key of [
          "rotor",
          "caliper",
          ...(axle === "Rear" ? ["parking"] : []),
        ]) {
          await sel.selectOption(key);
          await snap(axle + key);
        }
      }
      for (let [id, cls] of [
        ["abs", ".abs-panel"],
        ["epb", ".epb-panel"],
        ["front-exhaust", ".upstream-panel"],
      ]) {
        await p.goto("http://127.0.0.1:8288/#" + id);
        const tab = p.locator(cls).last();
        await tab.waitFor();
        await p.waitForTimeout(450);
        assert.match(await tab.innerText(), /Phase 04 · Model/);
        await snap(id);
      }
      assert.deepEqual(errs, []);
      console.log(width, "Phase 04 passed");
      await p.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
