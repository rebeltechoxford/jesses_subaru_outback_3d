const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8397, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const p = await browser.newPage({
        viewport: {
          width,
          height: width === 390 ? 844 : width === 1350 ? 900 : 768,
        },
      });
      const errors = [];
      p.on("pageerror", (e) => {
        console.error(e.message);
        errors.push(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      p.setDefaultTimeout(40000);
      const panel = p.locator(".engine-panel"),
        mode = panel.getByLabel("Case display"),
        number = panel.getByLabel("Install cylinder"),
        view = panel.getByLabel("Install view"),
        stage = panel.getByLabel("Install stage"),
        travel = panel.getByLabel("Install sample"),
        play = panel.locator("[data-play-install]");
      const report = require("../dist/insertion.json");
      const snap = async (label) => {
        if (!process.env.JOURNAL_SHOTS) return;
        await p.waitForTimeout(180);
        await p.screenshot({
          path:
            process.env.JOURNAL_SHOTS + "/in-" + label + "-" + width + ".png",
        });
      };
      const open = async (params) => {
        await p.goto(
          "http://127.0.0.1:8397/?case=install&" + params + "#engine-crank",
        );
        await number.waitFor();
        assert.equal(await mode.inputValue(), "install");
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.equal(
          await panel.locator("[data-review]").getAttribute("href"),
          "./insertion.json",
        );
      };
      const val = async (name) =>
        Number(await panel.getAttribute("data-" + name));

      await open("cylinder=1&sample=420&scope=rings");
      assert.equal(await travel.inputValue(), "420");
      await snap("rings");
      for (const v of ["bore", "guide", "gap", "pin", "block"]) {
        if (v === "pin") await stage.selectOption("716");
        await view.selectOption(v);
        await snap(v);
      }
      await view.selectOption("bore");
      await stage.selectOption("0");
      await snap("start");
      for (const s of report.stations) {
        await number.selectOption(String(s.cylinder));
        for (const i of [0, 420, 504, 580, 716, 717]) {
          await travel.fill(String(i));
          const j = Math.min(i, 716);
          assert.equal(await val("install-cylinder"), s.cylinder);
          assert.equal(await val("install-count"), i === 717 ? 23 : 19);
          assert.deepEqual(
            [await val("install-liner"), await val("install-pin")],
            s.distancesMM[j],
          );
          assert.ok(
            Math.abs((await val("install-wrist")) - report.path[j][1]) < 1e-5,
          );
          const g = await val("install-top");
          assert.ok(i >= 504 ? Math.abs(g - 0.225) < 1e-5 : g > 1);
        }
        const next = panel.locator("[data-next-install]");
        if (s.cylinder < 6) {
          await next.click();
          assert.equal(await val("install-cylinder"), s.cylinder + 1);
        } else assert.ok(await next.isHidden());
      }
      await stage.selectOption("420");
      await view.selectOption("rings");
      await snap("lh");
      await play.click();
      await p.waitForTimeout(900);
      await play.click();
      assert.ok(Number(await travel.inputValue()) > 420);
      await mode.selectOption("extract");
      await panel.getByLabel("Removal cylinder").waitFor();
      await mode.selectOption("install");
      await stage.selectOption("504");
      assert.ok(Math.abs((await val("install-top")) - 0.225) < 1e-5);
      await open("scope=invalid&sample=888&cylinder=7");
      assert.equal(await view.inputValue(), "bore");
      assert.equal(await travel.inputValue(), "0");
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed 6 stations, 36 poses, 6 views, playback and navigation",
      );
      await p.close();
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
