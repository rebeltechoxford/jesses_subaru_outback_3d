const { chromium } = require("playwright-core");
const fs = require("node:fs");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8348, "127.0.0.1");
const url = (q) => "http://127.0.0.1:8348/?" + q + "#engine-crank";
const key = "ez36.journal-observations.v1";
const trayKey = "ez36.main-shell-practice.v1",
  rodKey = "ez36.rod-practice.v1";
(async () => {
  const b = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const c = await b.newContext({
        viewport: { width, height: width === 390 ? 844 : 900 },
        hasTouch: width !== 1350,
      });
      c.setDefaultTimeout(45000);
      const errors = [];
      c.on("page", (page) =>
        page.on("pageerror", (e) => {
          console.error(e.message);
          errors.push(e.message);
        }),
      );
      const p = await c.newPage(),
        click = (locator) => (width === 1350 ? locator.click() : locator.tap());
      const snap = async (page, title) => {
        if (process.env.JOURNAL_SHOTS)
          await page.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + title + width + ".png",
          });
      };
      const get = async (k) => p.evaluate((k) => localStorage.getItem(k), k);
      const entry = (page, code) => page.locator('[data-field="' + code + '"]');
      const launch = async (element) => {
        const child = c.waitForEvent("page");
        await click(element);
        return await child;
      };
      await p.goto(url("case=inspect&resume=1"));
      const first = p.locator(".ez-resume a");
      await first.first().waitFor();
      assert.equal(await first.filter({ hasText: "Start ·" }).count(), 4);
      await snap(p, "start-recovery");
      await click(p.locator(".ez-resume button"));
      await click(p.locator("[data-recovery]"));
      await p.locator(".ez-resume").waitFor();
      await p.goto(url("case=shells&tray=1"));
      const tray = p.locator(".ez-tray"),
        slot = '[data-id="ezi.main.7.RH"]';
      await click(tray.locator(slot));
      await click(tray.locator("[data-step]"));
      await click(tray.locator("[data-parts] button").first());
      const main = await get(trayKey);
      assert.equal(JSON.parse(main).shells["ezi.main.7.RH"].seen.length, 1);
      await click(tray.locator("[data-record]"));
      await entry(p, "m7.shell1").fill("2,002");
      await entry(p, "shaft.bend").fill("0");
      await p.goto(url("case=inspect&rods=1"));
      const rods = p.locator(".ez-rods");
      await click(rods.locator('[data-pin="p4"]'));
      await click(rods.locator('[data-role="A"]'));
      await click(p.locator("[data-rod-step] [data-commit]"));
      const tags = await get(rodKey);
      assert.equal(JSON.parse(tags).sets.p4.items.A.state, "Tagged");
      await click(rods.locator("[data-sheet]"));
      await entry(p, "p4.boltA").selectOption("Review needed");
      await entry(p, "p4.oil").fill("0.024");
      const saved = await get(key);
      await click(p.locator(".ez-sheet [data-kit]"));
      const view = await launch(rods.locator('[data-motion="boltB"]'));
      const range = view.getByLabel("Install sample");
      await range.fill("613");
      await view.close();
      await p.goto(url("case=inspect&resume=1"));
      const menu = p.locator(".ez-resume");
      await menu.waitFor();
      await p.reload();
      await menu.waitFor();
      assert.equal(await menu.locator("a").count(), 4);
      assert.ok(await menu.evaluate((e) => e.scrollWidth <= e.clientWidth + 1));
      await snap(p, "resume");
      const resume = (kind) =>
        launch(menu.locator('[data-resume="' + kind + '"]'));
      const a = await resume("main");
      await a.locator(".ez-tray " + slot).waitFor();
      assert.equal(
        await a.locator(".ez-tray " + slot).getAttribute("aria-pressed"),
        "true",
      );
      assert.equal(
        await a.locator(".ez-tray [data-parts] [aria-pressed=true]").count(),
        1,
      );
      await a.close();
      const r = await resume("rod");
      await r.locator(".ez-rods").waitFor();
      assert.equal(
        await r
          .locator('.ez-rods [data-pin="p4"]')
          .getAttribute("aria-pressed"),
        "true",
      );
      assert.equal(
        await r.locator('.ez-rods [data-role="A"]').getAttribute("data-status"),
        "Tagged",
      );
      await r.close();
      const v = await resume("install");
      await v.getByLabel("Install sample").waitFor();
      assert.equal(await v.getByLabel("Install sample").inputValue(), "613");
      assert.equal(
        await v.locator(".engine-panel").getAttribute("data-rod-bolt"),
        "ezi.cyl.4.rod.bolt.1",
      );
      await snap(v, "install");
      await v.getByLabel("Install sample").fill("615");
      await menu
        .locator('[data-resume="install"]')
        .filter({ hasText: "615/760" })
        .waitFor();
      await v.close();
      const j = await resume("sheet");
      await entry(j, "p4.oil").waitFor();
      assert.equal(await entry(j, "p4.oil").inputValue(), "0.024");
      assert.equal(await entry(j, "p4.boltB").inputValue(), "");
      assert.equal(await entry(j, "p4.boltA").inputValue(), "Review needed");
      assert.equal(await get(key), saved);
      assert.equal(await get(trayKey), main);
      assert.equal(await get(rodKey), tags);
      const [file] = await Promise.all([
        j.waitForEvent("download"),
        click(j.locator(".ez-sheet [data-export]")),
      ]);
      const report = JSON.parse(fs.readFileSync(await file.path(), "utf8"));
      assert.equal(Object.keys(report.readings).length, 131);
      assert.equal(report.readings["m7.shell1"], 2.002);
      assert.equal(report.readings["p4.boltB"], null);
      assert.equal(report.readings["shaft.bend"], 0);
      assert.equal(report.rodHardware.p4.B, "ezi.cyl.4.rod.bolt.1");
      const j2 = await resume("sheet");
      await entry(j2, "p4.oil").waitFor();
      await entry(j, "p4.oil").fill("0.025");
      await entry(j2, "p4.oil").fill("0.026");
      assert.equal(JSON.parse(await get(key))["p4.oil"], "0.025");
      const refresh = j2.locator("[data-read-saved]");
      assert.ok(await refresh.isVisible());
      await snap(j2, "review");
      j2.once("dialog", (d) => d.accept());
      await click(refresh);
      assert.equal(await entry(j2, "p4.oil").inputValue(), "0.025");
      await j2.close();
      await c.setOffline(true);
      await entry(j, "p4.oil").fill("0.027");
      assert.equal(JSON.parse(await get(key))["p4.oil"], "0.027");
      await c.setOffline(false);
      await j.reload();
      assert.equal(await entry(j, "p4.oil").inputValue(), "0.027");
      await j.close();
      await p.evaluate((k) => localStorage.setItem(k, "{broken"), key);
      const bad = await resume("sheet");
      await entry(bad, "p4.oil").waitFor();
      assert.ok(await entry(bad, "p4.oil").isDisabled());
      assert.equal(await get(key), "{broken");
      await bad.close();
      assert.equal(await get(rodKey), tags);
      assert.equal(await get(trayKey), main);
      assert.deepEqual(errors, []);
      console.log(
        width,
        "resumed all 4 views, verified 131-field export, stale edits, damaged data and offline edits",
      );
      await c.close();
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
