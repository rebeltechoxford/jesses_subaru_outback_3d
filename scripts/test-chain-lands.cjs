const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8338, "127.0.0.1");
(async () => {
  const b = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const [width, height] of [
      [1350, 900],
      [390, 844],
      [1024, 768],
    ]) {
      const p = await b.newPage({ viewport: { width, height } }),
        errors = [];
      p.on("pageerror", (e) => errors.push(e.message));
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      for (const bank of ["LH", "RH"]) {
        await p.goto("http://127.0.0.1:8338/?return=" + bank + "#engine");
        const panel = p.locator(".engine-panel");
        await panel.waitFor();
        await p.waitForTimeout(650);
        assert.equal(
          await panel.locator('[aria-label="Engine detail"]').inputValue(),
          "all",
        );
        if (process.env.JOURNAL_SHOTS)
          await p.screenshot({
            path:
              process.env.JOURNAL_SHOTS +
              "/return-" +
              bank +
              "-" +
              width +
              ".png",
          });
      }
      await p.goto(
        "http://127.0.0.1:8338/?case=install&scope=cap&sample=221#engine-crank",
      );
      const panel = p.locator(".engine-panel"),
        view = panel.getByLabel("Install view"),
        range = panel.getByLabel("Install sample"),
        select = panel.getByLabel("Install cylinder");
      await range.waitFor();
      assert.equal(await range.inputValue(), "221");
      assert.equal(await view.inputValue(), "cap");
      const results = require("../dist/cap-travel.json");
      for (const station of results.stations) {
        await select.selectOption(String(station.cylinder));
        for (const i of [0, 221, 360, 379, 460, 500]) {
          await range.fill(String(i));
          assert.equal(
            Number(await panel.getAttribute("data-install-count")),
            21,
          );
          assert.equal(
            Number(await panel.getAttribute("data-cycle")),
            station.crankDeg,
          );
          const gaps = await Promise.all(
            ["land", "web", "pin"].map(async (k) =>
              Number(await panel.getAttribute("data-cap-" + k)),
            ),
          );
          assert.deepEqual(gaps, station.gaps[i]);
          if (
            process.env.JOURNAL_SHOTS &&
            station.cylinder === 1 &&
            [221, 379, 500].includes(i)
          ) {
            await p.waitForTimeout(150);
            await p.screenshot({
              path:
                process.env.JOURNAL_SHOTS + "/cap-" + i + "-" + width + ".png",
            });
          }
        }
      }
      await view.selectOption("seat");
      await range.fill("375");
      if (process.env.JOURNAL_SHOTS)
        await p.screenshot({
          path: process.env.JOURNAL_SHOTS + "/seat-" + width + ".png",
        });
      const play = panel.locator("[data-play-install]");
      await play.click();
      await p.waitForTimeout(900);
      await play.click();
      assert.ok(+(await range.inputValue()) > 375);
      await view.selectOption("pin");
      assert.equal(await range.inputValue(), "716");
      assert.equal(Number(await panel.getAttribute("data-install-count")), 19);
      assert.deepEqual(errors, []);
      console.log(width, "Both underside views and 36 cap samples passed.");
      await p.close();
    }
  } finally {
    await b.close();
  }
})()
  .catch((e) => {
    console.error(e);
    process.exitCode = 1;
  })
  .finally(() => server.close());
