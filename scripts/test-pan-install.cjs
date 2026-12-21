const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8361, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [390, 1350, 1024]) {
      const page = await browser.newPage({
        hasTouch: width !== 1350,
        viewport: {
          width,
          height: width === 390 ? 844 : width === 1350 ? 900 : 768,
        },
      });
      const errors = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      page.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      page.setDefaultTimeout(45000);
      const panel = page.locator(".engine-panel"),
        mode = panel.getByLabel("Case display");
      const stage = panel.getByLabel("Assembly stage"),
        range = panel.locator("#assembly-mm");
      const next = panel.locator("[data-assembly-advance]"),
        near = panel.locator("[data-assembly-approach]"),
        title = panel.locator(".frame-info strong");
      const base = "http://127.0.0.1:8361/?case=assemble";
      const snap = async (name, count) => {
        await page.waitForTimeout(245);
        assert.equal(
          await panel.getAttribute("data-seam-count"),
          String(count),
        );
        assert.equal(await panel.getAttribute("data-cycle"), "0");
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.ok(
          await panel.evaluate((x) => x.clientWidth + 2 >= x.scrollWidth),
        );
        if (process.env.JOURNAL_SHOTS)
          await page.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + name + width + ".png",
          });
      };
      const click = (el) => (width === 1350 ? el.click() : el.tap());
      const view = panel.getByLabel("Pan view"),
        ring = panel.getByLabel("Transfer ring");
      const load = async (params) => {
        await page.goto(base + "&stage=pan&" + params + "#engine-crank");
        await stage.waitFor();
        assert.equal(await stage.inputValue(), "pan");
      };
      await load("pan=joint&travel=0");
      await snap("approach", 318);
      await click(near);
      assert.equal(await range.inputValue(), "90");
      await snap("approachNear", 318);
      await view.selectOption("block");
      await ring.selectOption("10");
      await snap("block", 277);
      await view.selectOption("land");
      await snap("gasket", 41);
      await view.selectOption("section");
      await snap("section", 0);
      await click(next);
      assert.equal(await range.inputValue(), "92");
      await snap("seat", 0);
      await view.selectOption("detail");
      await snap("detail", 0);
      for (let n = 1; n <= 10; n++) {
        await ring.selectOption(String(n));
        assert.ok((await title.innerText()).includes("Seated"));
      }
      await click(next);
      assert.equal(await range.inputValue(), "0");
      await snap("apart", 0);
      await stage.selectOption("seal");
      await snap("sealAfter", 129);
      assert.ok(await view.isHidden());
      await load("pan=section&ring=8&travel=90.75");
      await snap("front", 0);
      await view.selectOption("detail");
      await snap("close", 0);
      assert.equal(await ring.inputValue(), "8");
      assert.equal(await range.inputValue(), "90.75");
      await mode.selectOption("open");
      assert.equal(await panel.getAttribute("data-pan-view"), null);
      await load("pan=block&ring=7&travel=0");
      await snap("ringsLink", 277);
      const bolt = panel.getByLabel("Upper pan bolt");
      await view.selectOption("bolts");
      await snap("boltMap", 330);
      assert.equal(await range.inputValue(), "45");
      await view.selectOption("seat");
      await snap("firstBolt", 330);
      for (let j = 1; j <= 12; j++) {
        assert.equal(await bolt.inputValue(), String(j));
        await range.fill("18.25");
        if ([1, 2, 9].includes(j)) await snap("travel" + j, 330);
        await click(next);
        assert.equal(await range.inputValue(), "45");
        if ([2, 3, 9, 12].includes(j)) await snap("bolt" + j, 330);
        assert.equal(
          (await panel.locator(".frame-info span").innerText()).includes(
            "blocked",
          ),
          [3, 5, 7, 9, 10, 11, 12].includes(j),
        );
        await click(next);
        assert.equal(await range.inputValue(), "0");
      }
      await view.selectOption("joint");
      assert.equal(await range.inputValue(), "92");
      await snap("seatedPan", 318);
      await load("pan=bolts&bolt=9&travel=45");
      await snap("mapLink", 330);
      assert.equal(await bolt.inputValue(), "9");
      await load("pan=seat&bolt=4&travel=24");
      await snap("rearLink", 330);
      assert.equal(await bolt.inputValue(), "4");
      assert.equal(await range.inputValue(), "24");
      await load("pan=sump&travel=0");
      await snap("sump", 92);
      await click(next);
      await snap("sumpOn", 92);
      await view.selectOption("inside");
      await snap("inside", 10);
      await click(next);
      assert.equal(await range.inputValue(), "0");
      await snap("insideOpen", 10);
      await click(next);
      await view.selectOption("lower");
      const lower = panel.getByLabel("Lower pan bolt");
      for (let j = 1; j <= 13; j++) {
        assert.equal(await lower.inputValue(), String(j));
        if (j > 1) await click(next);
        if (j === 1 || j === 8) await snap("lower" + j, 118);
        assert.ok((await title.innerText()).includes("Lower bolt " + j + " of 13"));
        await click(next);
      }
      await view.selectOption("drain");
      await snap("drain", 10);
      await click(next);
      await snap("plugged", 10);
      await load("pan=lower&bolt=9&travel=22");
      assert.equal(await lower.inputValue(), "9");
      await snap("lowerLink", 118);
      await view.selectOption("joint");
      await snap("return", 318);
      assert.deepEqual(errors, []);
      await page.close();
      console.log(
        width,
        "upper pan, land, 10 ring sections, 12 upper and 13 lower sites, sump and plug, travel and direct links passed",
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
