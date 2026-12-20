const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8396, "127.0.0.1");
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
        number = panel.getByLabel("Removal cylinder"),
        view = panel.getByLabel("Removal view"),
        stage = panel.getByLabel("Removal stage"),
        travel = panel.getByLabel("Removal sample"),
        play = panel.locator("[data-play-path]");
      const report = require("../dist/extraction.json");
      const snap = async (label) => {
        if (!process.env.JOURNAL_SHOTS) return;
        await p.waitForTimeout(180);
        await p.screenshot({
          path:
            process.env.JOURNAL_SHOTS + "/path-" + label + "-" + width + ".png",
        });
      };
      const open = async (params) => {
        await p.goto(
          "http://127.0.0.1:8396/?case=extract&" + params + "#engine-crank",
        );
        await number.waitFor();
        assert.equal(await mode.inputValue(), "extract");
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.equal(
          await panel.locator("[data-review]").getAttribute("href"),
          "./extraction.json",
        );
      };
      const val = async (name) =>
        Number(await panel.getAttribute("data-" + name));
      const compare = async (s, i) => {
        const r = s.keys[i];
        assert.equal(await val("extracted"), 19);
        assert.equal(await val("removal-cylinder"), s.cylinder);
        assert.ok(Math.abs((await val("cycle")) - r.crankDeg) < 0.0001);
        assert.ok(Math.abs((await val("removal-wrist")) - r.wristMM) < 0.0001);
        assert.ok(
          Math.abs((await val("removal-pin")) - r.bigEndMM[0]) < 0.0001,
        );
      };
      await open("cylinder=1");
      await snap("start");
      if (width === 390) {
        await p.mouse.click(199, 291);
        assert.match(
          await panel.locator(".frame-info strong").textContent(),
          /Crown|Ring lands|skirt/,
        );
        await p.mouse.click(60, 167);
        const clip = { x: 92, y: 152, width: 271, height: 235 };
        const baseline = await p.screenshot({ clip });
        await mode.selectOption("lift");
        await panel.getByLabel("Lift stage").selectOption("shaft");
        await panel.locator("#lift-mm").fill("120");
        await mode.selectOption("extract");
        await p.waitForTimeout(280);
        assert.ok(
          baseline.equals(await p.screenshot({ clip })),
          "Shaft must return to its seated position after lift",
        );
      }
      await stage.selectOption("130");
      await snap("free");
      await stage.selectOption("170");
      await snap("straight");
      await travel.fill("361");
      await snap("through");
      await stage.selectOption("577");
      await snap("outside");
      await panel.getByRole("button", { name: "Next #4" }).click();
      assert.equal(await number.inputValue(), "4");
      assert.equal(await travel.inputValue(), "-180");
      assert.equal(await val("cycle"), 230);
      await number.selectOption("1");
      await view.selectOption("follow");
      await stage.selectOption("0");
      await snap("pivot");
      await travel.fill("227");
      await snap("liner");
      await view.selectOption("gap");
      assert.ok(await travel.isHidden());
      assert.equal(await val("rod-gap"), 2.7);
      assert.equal(await play.textContent(), "Track");
      await snap("gap");
      await play.click();
      assert.equal(await view.inputValue(), "follow");
      assert.equal(await travel.inputValue(), "227");
      await stage.selectOption("577");
      await view.selectOption("bore");
      assert.equal(await play.textContent(), "Replay");
      await stage.selectOption("0");
      await view.selectOption("pair");
      assert.equal(await val("removal-meshes"), 65);
      await snap("pair");
      await view.selectOption("block");
      assert.equal(await val("removal-meshes"), 183);
      await snap("block");
      await view.selectOption("end");
      assert.equal(await val("removal-meshes"), 22);
      await snap("bare");
      await view.selectOption("bore");
      for (let s of report.stations) {
        await number.selectOption(String(s.cylinder));
        assert.equal(
          +(await travel.getAttribute("min")),
          -s.preRoll.length || 0,
        );
        for (let i of [0, 130, 170, 577]) {
          await stage.selectOption(String(i));
          await compare(s, i);
        }
      }
      await number.selectOption("4");
      assert.equal(await travel.inputValue(), "-180");
      await snap("mate");
      await view.selectOption("pair");
      assert.equal(await val("removal-meshes"), 46);
      await play.click();
      await p.waitForFunction(
        () =>
          document.querySelector("[aria-label='Removal sample']")
            .valueAsNumber > -180,
      );
      await play.click();
      const at = await travel.inputValue();
      await p.waitForTimeout(180);
      assert.equal(await travel.inputValue(), at);
      await travel.fill("572");
      await play.click();
      await p.waitForFunction(
        () =>
          document.querySelector("[data-play-path]").textContent === "Replay",
      );
      assert.equal(await travel.inputValue(), "577");
      await play.click();
      await mode.selectOption("none");
      assert.ok(await number.isHidden());
      assert.equal(await play.textContent(), "Play");
      await panel.locator("[data-fire='1']").click();
      assert.equal(await val("cycle"), 0);
      await open("cylinder=5&scope=block&sample=170");
      assert.equal(await view.inputValue(), "block");
      await compare(report.stations[3], 170);
      await open("cylinder=4&scope=gap");
      for (let s of report.stations) {
        await number.selectOption(String(s.cylinder));
        assert.equal(Number(await travel.inputValue()), s.closestSample);
        assert.equal(await val("rod-gap"), Number(s.closestLinerMM.toFixed(2)));
        assert.ok(await travel.isHidden());
      }
      await snap("gapLH");
      await open("cylinder=8&scope=invalid&sample=999");
      assert.equal(await view.inputValue(), "bore");
      await compare(report.stations[0], 0);
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed 6 stations, 24 key poses, 6 views, playback and navigation",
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
