const { chromium } = require("playwright-core");
const fs = require("node:fs");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8352, "127.0.0.1");
const url = (q) => "http://127.0.0.1:8352/?" + q + "#engine-crank";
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
      const entry = (page, code) => page.locator('[data-field="' + code + '"]');
      const open = url("journal=p4&sheet=1");
      const exportRecord = async (page) => {
        const [download] = await Promise.all([
          page.waitForEvent("download"),
          click(page.locator(".ez-sheet [data-export]")),
        ]);
        return fs.readFileSync(await download.path(), "utf8");
      };
      await p.goto(open);
      await entry(p, "p4.oil").fill("0,024");
      await entry(p, "p4.boltA").selectOption("Review needed");
      await entry(p, "shaft.bend").fill("0");
      await p.getByLabel("Record station").selectOption("m7");
      await entry(p, "m7.shell1").fill("2.002");
      const backup = await exportRecord(p);
      const record = JSON.parse(backup);
      assert.equal(record.readings["shaft.bend"], 0);
      assert.equal(record.readings["m7.shell1"], 2.002);
      await c.close();
      const fresh = await b.newContext({
        viewport: { width, height: width === 390 ? 844 : 900 },
        hasTouch: width !== 1350,
      });
      fresh.setDefaultTimeout(45000);
      fresh.on("page", (page) =>
        page.on("pageerror", (e) => errors.push(e.message)),
      );
      const target = await fresh.newPage();
      await target.goto(open);
      const field = (code) => entry(target, code);
      const read = () => target.evaluate((k) => localStorage.getItem(k), key);
      const review = target.locator(".ez-review");
      const message = target.locator("[data-import-message]");
      const select = async (text) => {
        const [chooser] = await Promise.all([
          target.waitForEvent("filechooser"),
          click(target.locator("[data-import-journal]")),
        ]);
        await chooser.setFiles({
          name: "backup.json",
          mimeType: "application/json",
          buffer: Buffer.from(text),
        });
      };
      const checkLayout = async (el) => {
        assert.ok(
          await el.evaluate((node) => node.scrollWidth <= node.clientWidth + 1),
        );
      };
      const apply = review.locator("[data-apply]");
      await field("p4.oil").waitFor();
      await checkLayout(target.locator(".ez-sheet"));
      assert.equal(await read(), null);
      await snap(target, "new");
      await select(backup);
      await review.waitFor();
      assert.equal(await review.locator("[data-change]").count(), 4);
      await checkLayout(review);
      await snap(target, "fresh");
      await click(review.locator("[data-cancel]"));
      assert.equal(await read(), null);
      await select(backup);
      await click(review.locator('[data-change="p4.oil"] input'));
      await click(apply);
      assert.equal(await field("p4.oil").inputValue(), "");
      assert.equal(await field("shaft.bend").inputValue(), "0");
      await fresh.setOffline(true);
      await select(backup);
      await click(apply);
      assert.equal(await field("p4.oil").inputValue(), "0.024");
      await fresh.setOffline(false);
      await target.reload();
      await field("p4.oil").waitFor();
      assert.deepEqual(JSON.parse(await exportRecord(target)), record);
      const restored = await read();
      await select(backup);
      await message.filter({ hasText: "No new readings" }).waitFor();
      assert.equal(await read(), restored);
      for (const invalid of [
        "{broken",
        backup.replace('"mm"', '"inch"'),
        backup.replace("ezi.cyl.4.rod.bolt.1", "ezi.cyl.5.rod.bolt.1"),
        " ".repeat(131073),
      ]) {
        await select(invalid);
        await message
          .filter({ hasText: /valid JSON|millimetres|hardware|128 KiB/ })
          .waitFor();
        assert.equal(await review.count(), 0);
        assert.equal(await read(), restored);
      }
      await field("p4.oil").fill("0.030");
      await field("p4.boltA").selectOption("Identified");
      await field("p4.boltB").selectOption("Review needed");
      await field("shaft.bend").fill("");
      const before = await read();
      await select(backup);
      await review.waitFor();
      assert.equal(await review.locator("[data-change]").count(), 3);
      assert.ok(await apply.isDisabled());
      const choose = (code, side) =>
        click(
          review.locator(
            '[data-change="' + code + '"] input[value="' + side + '"]',
          ),
        );
      await choose("p4.oil", "File");
      assert.ok(await apply.isDisabled());
      await choose("p4.boltA", "Local");
      await checkLayout(review);
      await snap(target, "conflicts");
      assert.equal(await read(), before);
      await click(apply);
      const merged = JSON.parse(await read());
      assert.equal(merged["shaft.bend"], "0");
      assert.equal(merged["p4.boltA"], "Identified");
      assert.equal(merged["p4.boltB"], "Review needed");
      assert.equal(merged["p4.oil"], "0.024");
      await snap(target, "applied");
      const full = structuredClone(record);
      for (const key of Object.keys(full.readings)) {
        full.readings[key] = /\.(boltA|boltB|capID)$/.test(key)
          ? "Identified"
          : /\.(surface0|surface1|penetrant)$/.test(key)
            ? "Review needed"
            : 2.123456;
      }
      await select(JSON.stringify(full));
      await review.waitFor();
      assert.ok((await review.locator("[data-change]").count()) >= 129);
      if (width === 390) {
        await target.setViewportSize({ width: 844, height: 390 });
        await checkLayout(review);
        await snap(target, "landscape");
        await target.setViewportSize({ width: 390, height: 844 });
      }
      await review.locator("[data-change]").last().scrollIntoViewIfNeeded();
      await click(review.locator("[data-cancel]"));
      assert.deepEqual(JSON.parse(await read()), merged);
      const other = await fresh.newPage();
      await other.goto(open);
      await entry(other, "p4.oil").waitFor();
      await select(backup);
      await choose("p4.boltA", "File");
      await entry(other, "p4.oil").fill("0.046");
      await click(apply);
      await message.filter({ hasText: "Import stopped" }).waitFor();
      assert.deepEqual(JSON.parse(await read()), {
        ...merged,
        "p4.oil": "0.046",
      });
      assert.equal(await field("p4.boltA").inputValue(), "Identified");
      assert.ok(await target.locator("[data-import-journal]").isDisabled());
      await snap(target, "blocked");
      assert.deepEqual(
        await target.evaluate(
          (keys) => keys.map((k) => localStorage.getItem(k)),
          [trayKey, rodKey],
        ),
        [null, null],
      );
      await fresh.close();
      assert.deepEqual(errors, []);
      console.log(
        width,
        "new profile restore, cancel, offline merge, blank preservation, invalid files and competing edit passed",
      );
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
