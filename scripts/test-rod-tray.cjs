const { chromium } = require("playwright-core");
const assert = require("node:assert/strict"),
  fs = require("node:fs");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8383, "127.0.0.1");
const url = "http://127.0.0.1:8383/?case=inspect&rods=1#engine-crank";
const key = "ez36.rod-practice.v1",
  journal = "ez36.journal-observations.v1";
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const context = await browser.newContext({
        viewport: { width, height: width === 390 ? 844 : 900 },
        hasTouch: width !== 1350,
      });
      const p = await context.newPage(),
        errors = [];
      p.on("pageerror", (e) => {
        errors.push(e.message);
        console.error(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      p.setDefaultTimeout(32000);
      const tray = p.locator(".ez-rods"),
        sheet = p.locator(".ez-sheet"),
        panel = p.locator(".engine-panel"),
        step = panel.locator("[data-rod-step]");
      const q = (sel) => tray.locator(sel),
        role = (k) => q('[data-role="' + k + '"]'),
        pin = (k) => q('[data-pin="' + k + '"]');
      const click = (el) => (width === 1350 ? el.click() : el.tap());
      const state = () =>
        p.evaluate((k) => JSON.parse(localStorage.getItem(k)), key);
      const snap = async (label) => {
        for (const e of [tray, step, panel])
          if (await e.isVisible())
            assert.ok(
              await e.evaluate((el) => el.scrollWidth <= el.clientWidth + 1),
              label + " overflow",
            );
        if (process.env.JOURNAL_SHOTS) {
          await p.waitForTimeout(250);
          await p.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + label + width + ".png",
          });
        }
      };
      const confirm = step.locator("[data-commit]"),
        undo = step.locator("[data-undo]");
      const origin = step.getByLabel("Original pin"),
        seat = step.getByLabel("Original position");
      const names = ["rod", "cap", "rodHalf", "capHalf", "A", "B"];
      await p.goto(url);
      await tray.waitFor();
      assert.equal(await q("[data-pin]").count(), 6);
      assert.equal(await q("[data-role]").count(), 6);
      await snap("start");
      for (let n = 1; n <= 6; n++) {
        await click(pin("p" + n));
        assert.match(
          await q("[data-path]").innerText(),
          n % 2 ? /A hits LH case .* B clears/ : /A clears .* B hits RH case/,
        );
        assert.equal(await panel.getAttribute("data-journal"), "p" + n);
      }
      await click(pin("p4"));
      await click(q("[data-tools]"));
      assert.equal(
        await panel.getByLabel("Journal view").inputValue(),
        "tools",
      );
      await snap("tool");
      await click(panel.locator("[data-rod-tray]"));
      await click(q("[data-bays]"));
      assert.match(await panel.locator(".frame-info").innerText(), /Bay 4/);
      await click(panel.locator("[data-rod-tray]"));
      await click(q("[data-sheet]"));
      assert.equal(
        await p.evaluate(() => document.activeElement.dataset.field),
        "p4.capID",
      );
      await sheet
        .locator('[data-field="p4.boltA"]')
        .selectOption("Review needed");
      const original = await p.evaluate(
        (k) => localStorage.getItem(k),
        journal,
      );
      await click(sheet.locator("[data-kit]"));
      assert.equal(await pin("p4").getAttribute("aria-pressed"), "true");
      await click(q("[data-next]"));
      if (width === 390) {
        await p.waitForTimeout(400);
        await snap("tapStart");
        for (const [x, y, id] of [
          [49, 322, "bolt.1"],
          [97, 399, "bolt.0"],
          [85, 319, "cap"],
          [255, 254, "shank"],
        ]) {
          await p.touchscreen.tap(x, y);
          await p.waitForTimeout(230);
          await snap("tap"+id);
          const ids = (await panel.getAttribute("data-rod-focus")).split(",");
          assert.ok(
            ids.includes("ezi.cyl.4.rod." + id),
            id + " expected, got " + ids,
          );
        }
        assert.equal(await state(), null);
      }
      await click(confirm);
      await click(role("rod"));
      await click(undo);
      assert.equal((await state()).sets.p4.items.rod.state, "Open");
      for (const k of names) {
        await click(role(k));
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.equal(
          await panel.getAttribute("data-journal-count"),
          k.endsWith("Half") ? "3" : "9",
        );
        assert.equal(
          (await panel.getAttribute("data-rod-focus")).split(",").length,
          k === "rod" ? 4 : 1,
        );
        await snap("part" + k);
        await click(confirm);
        assert.equal((await state()).sets.p4.items[k].state, "Tagged");
        if (k === "rodHalf") {
          await p.reload();
          await tray.waitFor();
          assert.equal(await pin("p4").getAttribute("aria-pressed"), "true");
          await context.setOffline(true);
        }
      }
      await click(role("B"));
      await snap("matching");
      await origin.selectOption("p5");
      await seat.selectOption("B");
      await click(confirm);
      assert.match(
        await panel.locator(".frame-info").innerText(),
        /another position/,
      );
      await origin.selectOption("p4");
      await seat.selectOption("A");
      await click(confirm);
      assert.equal((await state()).sets.p4.items.B.state, "Tagged");
      await seat.selectOption("B");
      await click(confirm);
      await click(role("cap"));
      assert.ok(await undo.isHidden());
      await click(step.locator("[data-back]"));
      for (const k of names.slice(0, -1)) {
        await click(role(k));
        await origin.selectOption("p4");
        await seat.selectOption(k);
        if (k === "rodHalf") await snap("selectedHalf");
        await click(confirm);
      }
      await context.setOffline(false);
      assert.equal(await q("[data-total]").innerText(), "6 matched");
      await snap("matched");
      await click(q("summary"));
      const [download] = await Promise.all([
        p.waitForEvent("download"),
        click(q("[data-export]")),
      ]);
      const file = JSON.parse(fs.readFileSync(await download.path(), "utf8"));
      assert.deepEqual(file, await state());
      assert.ok(!JSON.stringify(file).includes("Review needed"));
      await click(role("cap"));
      await click(undo);
      const edited = await state();
      const restore = async (data) =>
        q("input").setInputFiles({
          name: "test.json",
          mimeType: "application/json",
          buffer: Buffer.from(JSON.stringify(data)),
        });
      const bad = structuredClone(file);
      bad.sets.p4.items.cap.id = bad.sets.p1.items.cap.id;
      await restore(bad);
      await q("[role=status]").filter({ hasText: "Incompatible" }).waitFor();
      assert.deepEqual(await state(), edited);
      await restore(file);
      await click(q("[data-cancel]"));
      assert.deepEqual(await state(), edited);
      await restore(file);
      await click(q("[data-replace]"));
      assert.deepEqual(await state(), file);
      assert.equal(
        await p.evaluate((k) => localStorage.getItem(k), journal),
        original,
      );
      await click(q("summary"));
      if (width === 390) {
        for (const n of [1, 2, 5, 3, 6]) {
          await click(pin("p" + n));
          for (const k of names) {
            await click(q("[data-next]"));
            await click(confirm);
          }
          for (const k of names) {
            await click(q("[data-next]"));
            await origin.selectOption("p" + n);
            await seat.selectOption(k);
            await click(confirm);
          }
        }
        assert.equal(await q("[data-total]").innerText(), "36 matched");
        await snap("done");
      }
      const changed = await state();
      changed.focus = "p2";
      await p.evaluate(
        ([k, data]) => localStorage.setItem(k, JSON.stringify(data)),
        [key, changed],
      );
      await click(role("cap"));
      await click(undo);
      assert.match(await q("[data-saved]").innerText(), /Another tab/);
      assert.deepEqual(await state(), changed);
      await click(q("[data-reload]"));
      assert.equal(await pin("p2").getAttribute("aria-pressed"), "true");
      await click(q("[data-close]"));
      await panel.getByLabel("Journal station").selectOption("m2");
      assert.ok(await panel.locator("[data-rod-tray]").isHidden());
      await p.goto(url.replace("case=inspect", "journal=p6"));
      await tray.waitFor();
      assert.equal(await pin("p6").getAttribute("aria-pressed"), "true");
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed pin positions, guided tagging and matching, tool links, stale writes and recovery",
      );
      await context.close();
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
