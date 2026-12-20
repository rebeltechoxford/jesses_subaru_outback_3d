const { chromium } = require("playwright-core");
const assert = require("node:assert/strict"),
  fs = require("node:fs");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8372, "127.0.0.1");
const base = "http://127.0.0.1:8372/";
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [1350, 390]) {
      const p = await browser.newPage({
        viewport: { width, height: width === 390 ? 844 : 900 },
      });
      p.setDefaultTimeout(45000);
      const errors = [];
      p.on("pageerror", (e) => errors.push(e.message));
      const panel = p.locator(".engine-panel");
      const select = panel.getByLabel("Journal station");
      const mode = panel.getByLabel("Journal view");
      const dialog = p.locator(".ez-sheet");
      const snap = async (n) => {
        await p.waitForTimeout(300);
        if (process.env.JOURNAL_SHOTS)
          await p.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + n + width + ".png",
          });
      };
      const record = () => panel.getByText("Record", { exact: true }).click();
      await p.goto(base + "?journal=m7&bearing=split#engine-crank");
      await select.waitFor();
      assert.equal(await select.inputValue(), "m7");
      assert.equal(await mode.inputValue(), "split");
      await snap("split");
      await record();
      await snap("form");
      const input = (code) => dialog.locator('[data-field="' + code + '"]');
      assert.equal(await input("m7.oil").inputValue(), "");
      await input("m7.oil").fill("bad");
      const exp = dialog.locator("[data-export]");
      assert.ok(await exp.isDisabled());
      await input("m7.oil").fill("0,023");
      await input("m7.shell0").fill("0");
      assert.ok(await exp.isDisabled());
      await input("m7.shell0").fill("2.001");
      await input("shaft.bend").fill("0");
      await input("m7.surface0").selectOption("Review needed");
      await dialog.getByLabel("Previous station").click();
      assert.equal(await select.inputValue(), "p6");
      assert.equal(await input("p6.oil").inputValue(), "");
      assert.equal(await input("shaft.bend").inputValue(), "0");
      await input("p6.oil").fill("0.019");
      await input("p6.boltA").selectOption("Identified");
      await dialog.getByText("Close", { exact: true }).click();
      await p.reload();
      await select.waitFor();
      await record();
      assert.equal(await input("m7.surface0").inputValue(), "Review needed");
      const [download] = await Promise.all([
        p.waitForEvent("download"),
        exp.click(),
      ]);
      const report = JSON.parse(fs.readFileSync(await download.path(), "utf8"));
      assert.equal(report.readings["p6.oil"], 0.019);
      assert.equal(report.readings["m7.oil"], 0.023);
      assert.equal(report.readings["shaft.bend"], 0);
      assert.equal(report.readings["m1.oil"], null);
      assert.equal(Object.keys(report.readings).length, 131);
      assert.equal(report.rodHardware.p6.A, "ezi.cyl.6.rod.bolt.0");
      assert.equal(report.readings["p6.boltA"], "Identified");
      assert.equal(report.readings["p6.boltB"], null);
      assert.equal(report.stations.p6.halves[1], "ezi.cyl.6.rod.bearing.cap");
      assert.equal(report.fields["m7.shell0"], "LH shell thickness");
      assert.equal(report.fields["p6.shell0"], "Rod shell thickness");
      assert.ok(
        await dialog.evaluate((el) => el.scrollWidth <= el.clientWidth + 1),
      );
      await dialog.getByText("Close", { exact: true }).click();
      const keys = Object.keys(require("../dist/journals.json").stations);
      for (const [i, key] of keys.entries()) {
        await select.selectOption(key);
        assert.equal(await panel.getAttribute("data-journal"), key);
        assert.equal(await panel.getAttribute("data-journal-count"), "3");
        await panel.locator("#eng-split").fill(String(i * 59));
      }
      for (const [m, count] of [
        ["pair", "3"],
        ["bare", "1"],
        ["shaft", "27"],
      ]) {
        await mode.selectOption(m);
        assert.equal(await panel.getAttribute("data-journal-count"), count);
      }
      await select.selectOption("p3");
      await snap("shaft");
      if (width === 1350) {
        await select.selectOption("m1");
        await p.mouse.click(823, 210);
        assert.equal(await select.inputValue(), "p3");
      }
      await mode.selectOption("split");
      await snap("pin");
      for (const n of [1, 4, 2, 5, 3, 6]) {
        await select.selectOption("p" + n);
        for (const [v, count] of [
          ["rod", "10"],
          ["cap", "9"],
          ["bays", "179"],
          ["tools", "10"],
        ]) {
          await mode.selectOption(v);
          assert.equal(await panel.getAttribute("data-journal-count"), count);
          assert.equal(
            await panel.locator("#eng-split").isDisabled(),
            v === "tools",
          );
          if (v === "bays") {
            assert.equal(await panel.getAttribute("data-seals"), "11");
            assert.equal(await panel.getAttribute("data-case-count"), "4");
            assert.match(
              await panel.locator(".frame-info strong").innerText(),
              new RegExp("Bay " + n),
            );
          }
          if (v === "tools") {
            assert.match(
              await panel.locator(".frame-info").innerText(),
              n % 2
                ? /B clears\. A hits LH case\. Both sockets seat/
                : /A clears\. B hits RH case\. Both sockets seat/,
            );
            assert.equal(await panel.getAttribute("data-case-count"), "4");
          }
          if (n === 1 || n === 4) await snap(v + n);
          if (width === 1350 && n === 1 && v === "cap") {
            for (const [x, y, letter] of [
              [1105, 300, "A"],
              [1040, 453, "B"],
            ]) {
              await p.mouse.click(x, y);
              assert.match(
                await panel.locator(".frame-info strong").innerText(),
                new RegExp("E12 cap bolt " + letter),
              );
            }
          }
        }
      }
      await select.selectOption("m1");
      assert.equal(await mode.inputValue(), "shaft");
      assert.equal(await panel.locator("#eng-split").isDisabled(), false);
      await panel.locator("[data-shell]").selectOption("open");
      assert.ok(await select.isHidden());
      assert.equal(await panel.getAttribute("data-case-count"), "6");
      await p.goto(base + "?journal=p1&bearing=cap#engine-crank");
      await mode.waitFor();
      assert.equal(await mode.inputValue(), "cap");
      await snap("link");
      await p.goto(base + "?journal=p4&bearing=tools#engine-crank");
      await mode.waitFor();
      assert.equal(await mode.inputValue(), "tools");
      assert.equal(await panel.getAttribute("data-case-count"), "4");
      await snap("access");
      await p.goto(base + "?journal=p2&bearing=bays&cycle=80#engine-crank");
      await mode.waitFor();
      assert.equal(await mode.inputValue(), "bays");
      assert.match(
        await panel.locator(".frame-info").innerText(),
        /coolant ports/,
      );
      await snap("bottom");
      await p.goto(base + "?case=seats#engine-crank");
      const shell = panel.locator("[data-shell]"),
        joint = panel.locator("[data-joint]");
      await shell.waitFor();
      assert.equal(await shell.inputValue(), "seats");
      assert.equal(await panel.getAttribute("data-joint-parts"), "0");
      await snap("bores");
      await shell.selectOption("fastened");
      assert.equal(await panel.getAttribute("data-joint-parts"), "40");
      await snap("fitted");
      assert.equal(await panel.getAttribute("data-upper-parts"), "5");
      await p.goto(base + "?case=upper#engine-crank");
      const roof = panel.locator("[data-upper]");
      await roof.waitFor();
      assert.equal(await panel.getAttribute("data-upper-parts"), "5");
      await snap("roof");
      for (let i = 1; i <= 5; i++) {
        await roof.selectOption("U" + i);
        assert.equal(await panel.getAttribute("data-upper-parts"), "1");
        assert.match(
          await panel.locator(".frame-info").innerText(),
          i === 5 ? /Raised rear/ : /Intake seats/,
        );
      }
      await snap("last");
      await p.goto(base + "?case=tower#engine-crank");
      await shell.waitFor();
      assert.equal(await panel.getAttribute("data-upper-parts"), "5");
      assert.ok(await roof.isHidden());
      assert.match(await panel.locator(".frame-info").innerText(), /9.9 mm/);
      await snap("tower");
      for (const [view, count, label] of [
        ["insert", 4, /Cast-in iron/],
        ["journalfit", 7, /Shaft fitted/],
        ["rearface", 33, /Rear web/],
        ["rearseal", 4, /86 × 103 × 10/],
      ]) {
        await p.goto(base + "?case=" + view + "#engine-crank");
        await shell.waitFor();
        assert.equal(await shell.inputValue(), view);
        assert.equal(await panel.getAttribute("data-rear-parts"), String(count));
        assert.match(await panel.locator(".frame-info").innerText(), label);
        assert.ok(await panel.locator("[data-turn]").isHidden());
        await snap(view);
      }
      await p.goto(base + "?case=upper&seat=U5#engine-crank");
      await roof.waitFor();
      assert.equal(await roof.inputValue(), "U5");
      await shell.selectOption("bolts");
      await snap("bolts");
      for (let i = 1; i <= 7; i++)
        for (const level of ["high", "low"]) {
          await joint.selectOption("M" + i + "." + level);
          assert.equal(
            await panel.getAttribute("data-joint-parts"),
            i === 7 ? "2" : "3",
          );
          assert.match(
            await panel.locator(".frame-info").innerText(),
            i === 7 ? /Plain washer/ : /Sealing washer/,
          );
        }
      await snap("rearbolt");
      await p.goto(base + "?case=bolts&seat=M1.high#engine-crank");
      await joint.waitFor();
      assert.equal(await joint.inputValue(), "M1.high");
      await snap("frontbolt");
      await shell.selectOption("open");
      assert.ok(await panel.locator("#eng-split").isVisible());
      assert.ok(await joint.isHidden());
      assert.deepEqual(errors, []);
      await p.close();
      console.log(
        width,
        "passed 13 stations, 8 views, persistence, export and return to case",
      );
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
