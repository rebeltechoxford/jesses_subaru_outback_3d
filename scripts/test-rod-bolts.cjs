const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8339, "127.0.0.1");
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
      await p.goto(
        "http://127.0.0.1:8339/?case=install&scope=boltA&sample=478#engine-crank",
      );
      const panel = p.locator(".engine-panel"),
        view = panel.getByLabel("Install view"),
        range = panel.getByLabel("Install sample"),
        select = panel.getByLabel("Install cylinder");
      await range.waitFor();
      assert.equal(await view.inputValue(), "boltA");
      assert.equal(await range.inputValue(), "478");
      const report = require("../dist/rod-bolts.json");
      for (const row of report.stations) {
        await select.selectOption(String(row.cylinder));
        await view.selectOption("bolt" + row.role);
        for (const i of [0, 260, 360, 478, 613, 710, 760]) {
          await range.fill(String(i));
          const d = await panel.evaluate((el) => ({ ...el.dataset }));
          assert.equal(d.rodBolt, row.id);
          assert.equal(+d.installCount, 23);
          assert.equal(+d.cycle, row.crankDeg);
          assert.deepEqual([+d.boltCase, +d.boltWeb], row.gaps[i]);
          const [along, drop] = report.path[i],
            offset = JSON.parse(d.boltOffset);
          row.axis.forEach((v, j) =>
            assert.ok(
              Math.abs(offset[j] - v * along + (j === 2 ? drop : 0)) < 1e-6,
            ),
          );
          if (
            process.env.JOURNAL_SHOTS &&
            row.cylinder === 1 &&
            [360, 613, 760].includes(i)
          ) {
            await p.waitForTimeout(180);
            await p.screenshot({
              path:
                process.env.JOURNAL_SHOTS +
                "/bolt" +
                row.role +
                "-" +
                i +
                "-" +
                width +
                ".png",
            });
          }
        }
      }
      await view.selectOption("cap");
      assert.equal(await range.inputValue(), "0");
      await view.selectOption("boltB");
      assert.equal(await range.inputValue(), "360");
      const play = panel.locator("[data-play-install]");
      await play.click();
      await p.waitForTimeout(900);
      await play.click();
      assert.ok(+(await range.inputValue()) > 360);
      await view.selectOption("pin");
      assert.equal(await range.inputValue(), "716");
      assert.equal(Number(await panel.getAttribute("data-install-count")), 19);
      await p.goto("http://127.0.0.1:8339/?journal=p4&rods=1#engine-crank");
      const tray = p.locator(".ez-rods");
      await tray.waitFor();
      for (const n of [4, 1, 6]) {
        await tray.locator('[data-pin="p' + n + '"]').click();
        for (const scope of ["boltA", "boltB", "cap"]) {
          const link = tray.locator('[data-motion="' + scope + '"]');
          assert.equal(
            await link.getAttribute("href"),
            "?case=install&cylinder=" + n + "&scope=" + scope + "#engine-crank",
          );
        }
      }
      const opened = p.waitForEvent("popup");
      await tray.locator('[data-motion="boltB"]').click();
      const child = await opened;
      await child.getByLabel("Install cylinder").waitFor();
      assert.equal(
        await child.locator(".engine-panel").getAttribute("data-rod-bolt"),
        "ezi.cyl.6.rod.bolt.1",
      );
      await child.close();
      assert.ok(await tray.isVisible());
      assert.deepEqual(errors, []);
      console.log(
        width,
        "12 bolt paths, 84 key poses, playback and return passed",
      );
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
