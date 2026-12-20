const { chromium } = require("playwright-core");
const assert = require("node:assert/strict"),
  fs = require("node:fs");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8382, "127.0.0.1");
const url = "http://127.0.0.1:8382/?case=shells&tray=1#engine-crank";
const key = "ez36.main-shell-practice.v1",
  journal = "ez36.journal-observations.v1";
const rows = require("../dist/main-shells.json").stations;
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const ctx = await browser.newContext({
        viewport: { width, height: width === 390 ? 844 : 900 },
        hasTouch: width !== 1350,
      });
      const p = await ctx.newPage(),
        errors = [];
      p.on("pageerror", (e) => {
        errors.push(e.message);
        console.error(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      p.setDefaultTimeout(30000);
      const tray = p.locator(".ez-tray"),
        sheet = p.locator(".ez-sheet"),
        panel = p.locator(".engine-panel");
      const q = (s) => tray.locator(s),
        act = q("[data-step]"),
        open = panel.locator("[data-tray]");
      const slot = (id) => q('[data-id="' + id + '"]');
      const state = async () =>
        JSON.parse(await p.evaluate((k) => localStorage.getItem(k), key));
      const click = (el) => (width === 1350 ? el.click() : el.tap());
      const snap = async (name) => {
        if (await tray.isVisible())
          assert.ok(
            await tray.evaluate((e) => e.scrollWidth <= e.clientWidth + 1),
          );
        if (process.env.JOURNAL_SHOTS) {
          await p.waitForTimeout(220);
          await p.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + name + width + ".png",
          });
        }
      };
      await p.goto(url);
      await tray.waitFor();
      assert.equal(await q("[data-id]").count(), 14);
      await snap("start");
      const id = "ezi.main.7.RH";
      await click(slot(id));
      await click(act);
      assert.ok(await act.isDisabled());
      await click(q("[data-undo]"));
      assert.equal((await state()).shells[id].status, "Seated");
      await click(act);
      const parts = q("[data-parts] button");
      assert.equal(await parts.count(), 5);
      await click(parts.first());
      await click(parts.nth(1));
      await snap("out");
      await click(q("[data-view]"));
      assert.equal(await panel.getByLabel("Main shell").inputValue(), id);
      assert.equal(await panel.locator("#bearing-roll").inputValue(), "180");
      await snap("model");
      await click(open);
      await click(q("[data-record]"));
      await sheet.waitFor();
      assert.equal(await sheet.getByLabel("Record station").inputValue(), "m7");
      assert.equal(
        await p.evaluate(() => document.activeElement.dataset.field),
        "m7.shell1",
      );
      await sheet.locator('[data-field="m7.shell1"]').fill("2.002");
      await sheet
        .locator('[data-field="m7.surface1"]')
        .selectOption("Review needed");
      await snap("journal");
      await click(sheet.locator('[data-half="0"]'));
      assert.equal(
        await slot("ezi.main.7.LH").getAttribute("aria-pressed"),
        "true",
      );
      await click(slot(id));
      assert.equal(await q("[data-parts] [aria-pressed=true]").count(), 2);
      const original = await p.evaluate(
        (k) => localStorage.getItem(k),
        journal,
      );
      await p.reload();
      await tray.waitFor();
      assert.equal(await slot(id).getAttribute("aria-pressed"), "true");
      assert.equal(await q("[data-parts] [aria-pressed=true]").count(), 2);
      await ctx.setOffline(true);
      const viewed = panel.locator("[data-viewed]");
      const guided = async (mode, name) => {
        assert.equal(await panel.getByLabel("Shell detail").inputValue(), mode);
        assert.ok(
          (await panel.locator("[data-guided] strong").innerText()).includes(
            name,
          ),
        );
        assert.ok(
          await panel.evaluate((e) => e.scrollWidth <= e.clientWidth + 1),
        );
        assert.equal(
          (await state()).shells[(await state()).focus].status,
          "Out",
        );
        await snap("guide" + name.replaceAll(" ", ""));
        if (name === "Thrust faces") {
          const flip = panel.locator("[data-flip]");
          assert.match(
            await panel.locator(".frame-info").innerText(),
            /Front flange/,
          );
          await click(flip);
          assert.match(
            await panel.locator(".frame-info").innerText(),
            /Rear flange/,
          );
          await snap("flipped");
        }
        await click(viewed);
      };
      await click(q("[data-guide]"));
      await guided("feed", "Oil openings");
      await guided("only", "Groove");
      await guided("only", "Thrust faces");
      await tray.waitFor();
      assert.equal((await state()).shells[id].seen.length, 5);
      assert.ok(await act.isEnabled());
      await click(act);
      assert.equal((await state()).shells[id].status, "Returned");
      await click(q("[data-view]"));
      assert.equal(await panel.locator("#bearing-roll").inputValue(), "0");
      await click(open);
      await click(q("summary"));
      const [download] = await Promise.all([
        p.waitForEvent("download"),
        click(q("[data-export]")),
      ]);
      const file = JSON.parse(fs.readFileSync(await download.path(), "utf8"));
      assert.deepEqual(file, await state());
      assert.ok(!JSON.stringify(file).includes("2.002"));
      await click(act);
      await click(parts.first());
      assert.ok(await act.isDisabled());
      const altered = await state();
      const restore = async (data) =>
        q("input").setInputFiles({
          name: "practice.json",
          mimeType: "application/json",
          buffer: Buffer.from(JSON.stringify(data)),
        });
      const bad = structuredClone(file);
      bad.shells[id].seat = "ez.LH.journal.insert";
      await restore(bad);
      await q("[data-alert]").filter({ hasText: "Incompatible" }).waitFor();
      assert.deepEqual(await state(), altered);
      await restore(file);
      await click(q("[data-cancel]"));
      assert.deepEqual(await state(), altered);
      await restore(file);
      await click(q("[data-confirm]"));
      assert.deepEqual(await state(), file);
      await ctx.setOffline(false);
      await click(q("summary"));
      await snap("restored");
      await click(slot("ezi.main.1.LH"));
      await click(act);
      await click(q("[data-guide]"));
      await guided("only", "Lining");
      await guided("lip", "Locking lip");
      await panel.getByLabel("Shell detail").selectOption("seat");
      assert.ok(await viewed.isHidden());
      await click(open);
      await click(q("[data-guide]"));
      await guided("feed", "Oil openings");
      await guided("only", "Groove");
      await tray.waitFor();
      await click(act);
      if (width === 390) {
        for (const s of rows) {
          await click(slot(s.id));
          assert.equal(await panel.getByLabel("Main shell").inputValue(), s.id);
          assert.equal(
            await parts.count(),
            s.main === 7 ? 5 : s.main % 2 ? 4 : 3,
          );
          if (s.id === id || s.id === "ezi.main.1.LH") continue;
          await click(act);
          for (const b of await parts.all()) await click(b);
          await click(act);
        }
        assert.equal(
          await q("[data-progress]").innerText(),
          "14 returned · 0 out",
        );
        await snap("done");
      }
      assert.equal(
        await p.evaluate((k) => localStorage.getItem(k), journal),
        original,
      );
      const newer = await state();
      newer.focus = "ezi.main.2.LH";
      await p.evaluate(
        ([k, v]) => localStorage.setItem(k, JSON.stringify(v)),
        [key, newer],
      );
      await click(act);
      assert.match(await q("[data-save]").innerText(), /another tab/);
      assert.deepEqual(await state(), newer);
      await click(q("[data-reload]"));
      assert.equal(
        await slot(newer.focus).getAttribute("aria-pressed"),
        "true",
      );
      await click(q("[data-close]"));
      await panel.getByLabel("Case display").selectOption("lift");
      assert.ok(await open.isHidden());
      assert.deepEqual(errors, []);
      console.log(
        width,
        "tray, journal link, offline changes, reload, restore and stale writes passed",
      );
      await ctx.close();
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
