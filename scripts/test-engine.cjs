const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8325, "127.0.0.1");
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
      p.setDefaultTimeout(45000);
      const errs = [];
      p.on("pageerror", (e) => errs.push(e.message));
      p.on("console", (m) => {
        if (m.type() === "error") console.log(m.text());
      });
      const click = (name) =>
        p.getByRole("button", { name, exact: true }).click();

      await p.goto("http://127.0.0.1:8325/#engine");
      const panel = p.locator(".engine-panel"),
        sel = panel.locator('select[aria-label="Engine detail"]');
      await panel.waitFor();
      const snap = async (name) => {
        await p.waitForTimeout(360);
        await p.screenshot({
          path: "screenshots/engine-" + name + "-" + width + ".png",
        });
        assert.ok(
          await p
            .locator("#structure")
            .evaluate((el) => el.scrollWidth <= el.clientWidth + 2),
        );
      };
      await snap("all");
      for (const [name, file] of [
        ["Contacts", "engine-contacts.csv"],
        ["Travel", "engine-sweep.csv"],
        ["Finishes", "materials.csv"],
        ["GLB", "ez36.glb"],
      ]) {
        const [download] = await Promise.all([
          p.waitForEvent("download"),
          panel.getByText(name, { exact: true }).click(),
        ]);
        assert.equal(download.suggestedFilename(), file);
        if (file === "ez36.glb") {
          const fs = require("node:fs");
          assert.ok(
            fs
              .readFileSync(await download.path())
              .equals(fs.readFileSync("dist/assets/ez36.glb")),
          );
        }
      }
      if (width === 1350) {
        await p.mouse.click(781, 338);
        await p.waitForTimeout(180);
        assert.match(await panel.locator(".frame-info").innerText(), /PBR/);
        await snap("part");
      }
      const press = (name) =>
        panel.getByRole("button", { name, exact: true }).click();
      for (const angle of ["Front", "Rear", "Left", "Below", "Top"]) {
        await press(angle);
        if (width === 1350) await snap(angle);
      }
      for (const key of [
        "mount",
        "mounts",
        "clamp",
        "rail",
        "pipe",
        "apron",
        "dimensions",
        "case",
        "deck",
        "head",
        "valve",
        "loom",
        "timing",
        "filter",
        "can",
        "underside",
        "rear",
        "drive",
        "filler",
        "cap",
        "intake",
        "oil",
        "service",
        "exhaust",
        "fit",
      ]) {
        await sel.selectOption(key);
        if (["rail", "pipe", "clamp"].includes(key)) {
          const input = panel.locator("#eng-split");
          assert.match(
            await panel.innerText(),
            /(clearance|RR pipe) · [0-9.]+ mm/,
          );
          for (let d = -3; d <= 3; d++) {
            await input.fill(String(d));
            assert.equal(await panel.locator("output").innerText(), d + "°");
          }
          if (width === 1350) await snap(key + "-roll");
          await input.fill("0");
        }
        if (key === "fit")
          assert.match(await panel.innerText(), /\d+\.\d{2} mm/);
        if (key === "deck") {
          await panel.locator("#eng-split").fill("80");
          await press("Front");
        }
        if (
          width === 1350 ||
          [
            "apron",
            "dimensions",
            "filter",
            "can",
            "underside",
            "cap",
            "filler",
            "drive",
            "case",
            "intake",
            "exhaust",
            "fit",
          ].includes(key)
        )
          await snap(key);
        if (
          ["apron", "dimensions", "pipe", "rail", "mount", "clamp"].includes(
            key,
          )
        ) {
          const dl = p.waitForEvent("download");
          await panel.locator("[data-review]").click();
          const file =
            key === "mount"
              ? "engine-mounts.json"
              : key === "clamp"
                ? "engine-motion.json"
                : ["pipe", "rail"].includes(key)
                  ? "engine-roll.json"
                  : "engine-" + key + ".csv";
          const download = await dl,
            fs = require("node:fs");
          assert.equal(download.suggestedFilename(), file);
          assert.ok(
            fs
              .readFileSync(await download.path())
              .equals(fs.readFileSync("dist/" + file)),
          );
          if (key === "apron") {
            assert.match(
              await panel.locator("[data-ref]").getAttribute("href"),
              /#page=290$/,
            );
            await press("Left");
            await panel.locator("#eng-split").fill("85");
            await snap("apron-lowered");
          }
        }
        if (key === "filter") {
          await panel.locator("#eng-split").fill("100");
          await snap("filter-out");
        }
        if (["filler", "cap"].includes(key)) {
          assert.match(
            await panel.locator("[data-ref]").getAttribute("href"),
            /#page=281$/,
          );
          await panel.locator("#eng-split").fill("100");
          await press("Front");
          await snap(key + "-lift");
        }
      }
      // Phase 06 crank and pistons
      await sel.selectOption("crank");
      await p.waitForFunction(
        () => document.querySelector(".engine-panel").dataset.cycle === "0",
      );
      assert.match(await panel.innerText(), /Phase 06 · Preview/);
      assert.match(await panel.locator(".frame-info").innerText(), /#1 power/);
      assert.equal(
        await panel.locator("label[for=eng-split]").innerText(),
        "Crank",
      );
      await snap("crank-open");
      const cyc = panel.locator("#eng-split");
      for (const [deg, travel] of [
        ["180", "91.000"],
        ["90", "54.075"],
        ["720", "0.000"],
      ]) {
        await cyc.fill(deg);
        assert.equal(await panel.getAttribute("data-travel1"), travel);
        assert.equal(await panel.locator("output").innerText(), deg + "°");
      }
      await press("#1 BDC");
      assert.equal(await panel.getAttribute("data-travel1"), "91.000");
      await press("#1 TDC");
      assert.equal(await panel.getAttribute("data-travel1"), "0.000");
      await press("Turn");
      await p.waitForFunction(
        () => document.querySelector(".engine-panel").dataset.cycle !== "0",
      );
      await press("Turn");
      await cyc.fill("90");
      for (const mode of [
        "ghost",
        "other",
        "compare",
        "none",
        "solid",
        "open",
      ]) {
        await panel.locator("[data-shell]").selectOption(mode);
        assert.equal(
          await panel.getAttribute("data-case-count"),
          String(
            { open: 6, other: 6, compare: 0, solid: 12, ghost: 12, none: 0 }[
              mode
            ],
          ),
        );
        if (width === 1350 || mode === "ghost") await snap("crank-" + mode);
      }
      const tracer = panel.locator("[data-cylinder]");
      for (const [index, n] of [1, 6, 3, 2, 5, 4].entries()) {
        await tracer.selectOption(String(n));
        assert.equal(
          await panel.locator("[data-shell]").inputValue(),
          n % 2 ? "open" : "other",
        );
        await press("#" + n + " TDC");
        assert.equal(
          await panel.getAttribute("data-cycle"),
          String(index * 120),
        );
        assert.equal(await panel.getAttribute("data-travel"), "0.000");
        assert.match(await panel.innerText(), new RegExp("#" + n + " power"));
        await press("#" + n + " BDC");
        assert.equal(await panel.getAttribute("data-travel"), "91.000");
      }
      await snap("crank-trace");
      await tracer.selectOption("1");
      await press("Trace");
      await cyc.fill("90");
      await panel.locator("[data-shell]").selectOption("none");
      await press("Top");
      if (width === 1350) {
        await snap("crank-top");
        await press("Front");
        await snap("crank-front");
        await p.mouse.click(815, 280);
        await p.waitForTimeout(180);
        assert.match(
          await panel.locator(".frame-info").innerText(),
          /Crankshaft · .*Confidence [ADSE]/s,
        );
        await cyc.fill("200");
        assert.match(
          await panel.locator(".frame-info").innerText(),
          /Crankshaft/,
        );
        await snap("crank-pick");
      }
      for (const [name, file] of [
        ["Case checks", "case-fit.json"],
        ["Case GLB", "ez36-case.glb"],
        ["Checks", "crank-report.json"],
        ["Sweep", "crank-sweep.csv"],
        ["Sources", "crank-reference.csv"],
        ["GLB", "ez36-internals.glb"],
      ]) {
        const [download] = await Promise.all([
            p.waitForEvent("download"),
            panel.getByText(name, { exact: true }).click(),
          ]),
          fs = require("node:fs");
        assert.equal(download.suggestedFilename(), file);
        assert.ok(
          fs
            .readFileSync(await download.path())
            .equals(
              fs.readFileSync(
                "dist/" + (file.endsWith(".glb") ? "assets/" : "") + file,
              ),
            ),
        );
      }
      assert.match(
        await panel.locator("[data-ref]").getAttribute("href"),
        /#page=123$/,
      );
      const evidence = panel.getByRole("link", {
        name: "Evidence",
        exact: true,
      });
      assert.match(await evidence.getAttribute("href"), /registration\.html$/);
      await p.goto("http://127.0.0.1:8325/registration.html");
      assert.equal(await p.locator("section").count(), 4);
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await p.screenshot({
        path: "screenshots/engine-crank-evidence-" + width + ".png",
        fullPage: true,
      });
      await p.getByText("Compare axes in 3D").click();
      await p.waitForFunction(
        () => document.querySelector("[data-shell]")?.value === "compare",
      );
      assert.match(await panel.innerText(), /retired 18 mm/);
      await p.goto("http://127.0.0.1:8325/?detail=crank&cycle=180#engine");
      await panel.waitFor();
      await p.waitForFunction(
        () =>
          document.querySelector(".engine-panel").dataset.travel1 === "91.000",
      );
      assert.equal(await sel.inputValue(), "crank");
      await p.goto("http://127.0.0.1:8325/?cycle=240&cylinder=3#engine-crank");
      await panel.waitFor();
      await p.waitForFunction(
        () => document.querySelector(".engine-panel").dataset.cycle === "240",
      );
      assert.equal(await panel.getAttribute("data-traced"), "3");
      assert.equal(await sel.inputValue(), "crank");
      await press("Reset");
      await panel.locator("#eng-split").fill("90");
      await snap("spread");
      await panel.locator('a[href="#structure"]').click();
      const choice = p.getByRole("combobox", { name: "Vehicle finish" });
      await choice.waitFor();
      await snap("vehicle");
      await choice.selectOption("reference");
      await p.waitForTimeout(200);
      await p.goto("http://127.0.0.1:8325/?detail=filter#engine");
      await panel.waitFor();
      assert.equal(await sel.inputValue(), "filter");
      assert.deepEqual(errs, []);
      console.log(width, "engine passed");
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
