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
      p.setDefaultTimeout(30000);
      const errs = [];
      p.on("pageerror", (e) => errs.push(e.message));
      p.on("console", (m) => {
        if (m.type() === "error") console.log(m.text());
      });
      const click = (name) =>
        p.getByRole("button", { name, exact: true }).click();

      await p.goto("http://127.0.0.1:8325/#engine");
      const panel = p.locator(".engine-panel"),
        sel = panel.locator("select");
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
        const dl = p.waitForEvent("download");
        await panel.getByText(name, { exact: true }).click();
        const download = await dl;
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
        if (key === "fit")
          assert.match(await panel.innerText(), /\d+\.\d{2} mm/);
        if (key === "deck") {
          await panel.locator("input").fill("80");
          await press("Front");
        }
        if (
          width === 1350 ||
          [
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
        if (key === "filter") {
          await panel.locator("input").fill("100");
          await snap("filter-out");
        }
        if (["filler", "cap"].includes(key)) {
          assert.match(
            await panel.locator("[data-ref]").getAttribute("href"),
            /#page=281$/,
          );
          await panel.locator("input").fill("100");
          await press("Front");
          await snap(key + "-lift");
        }
      }
      await press("Reset");
      await panel.locator("input").fill("90");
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
