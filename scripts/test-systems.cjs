const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8377, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  const base = "http://127.0.0.1:8377/";
  try {
    for (const width of [1350, 390]) {
      const p = await browser.newPage({
        viewport: { width, height: width > 500 ? 900 : 844 },
      });
      const errors = [];
      p.on("pageerror", (e) => {
        console.log(e.message);
        errors.push(e.message);
      });
      p.on("console", (m) => {
        if (m.type() === "error") console.log(m.text().slice(0, 150));
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.status() + " " + r.url());
      });
      p.setDefaultTimeout(80000);
      for (const phase of process.argv.slice(2)) {
        const name = [
          "Power steering",
          "Cooling",
          "Fuel delivery",
          "Exhaust",
          "5-speed automatic",
          "Electrical",
          "HVAC",
        ][Number(phase) - 6];
        await p.goto(base + "?system=" + encodeURIComponent(name) + "#anatomy");
        const panel = p.locator(".anatomy-panel");
        await panel
          .locator("strong")
          .getByText(name, { exact: true })
          .or(panel.locator("strong").filter({ hasText: name }))
          .first()
          .waitFor();
        const link = panel.locator("[data-evidence]");
        assert.equal(
          await link.getAttribute("href"),
          "./systems/phase" + phase + ".html",
        );
        const sec = panel.locator("[data-section]");
        if (phase === "06" || phase === "11") {
          const capture = async (tag) => {
            await p.waitForTimeout(350);
            await p.screenshot({
              path:
                (width === 390 ? ".work/recheck12/" : "screenshots/") +
                tag +
                ".png",
            });
          };
          if (phase === "06") {
            for (const label of [
              "Pump",
              "Reservoir",
              "Lines",
              "Rack",
              "Tie rods",
              "Column",
            ]) {
              await panel.locator("[data-advance]").click();
              assert.equal(await sec.inputValue(), label);
              if (["Pump", "Reservoir", "Rack"].includes(label))
                await capture("steering-" + label);
            }
            await panel.locator("[data-advance]").click();
            assert.equal(await sec.inputValue(), "");
          } else {
            await sec.selectOption("Battery");
            await capture("battery-25");
            await sec.selectOption("");
          }
        } else if (phase === "07") {
          await sec.selectOption("fans");
          await panel.getByLabel("Fan angle").fill("51");
        } else if (await sec.isVisible()) {
          await sec.selectOption({ index: 1 });
          await sec.selectOption({ index: 0 });
        }
        await p.waitForTimeout(620);
        await p.screenshot({
          path:
            (width === 390 ? ".work/verify06/" : "screenshots/") +
            "system-" +
            phase +
            ".png",
        });
        const b = await link.boundingBox();
        assert.ok(
          b.x >= 0 &&
            b.x + b.width <= width + 1 &&
            b.y + b.height <= 844 + (width > 500 ? 56 : 0),
          JSON.stringify(b),
        );
        await panel.locator("[data-slice]").click();
        await panel.getByLabel("Slice depth").fill("41");
        await panel.locator("[data-clear]").click();
        await link.click();
        await p.locator("main h1").waitFor();
        assert.ok((await p.locator("main a").count()) > 0);
        assert.ok(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        if (phase === "06" || phase === "11") {
          const target = phase === "06" ? "Pump" : "Battery";
          await p.goto(
            base +
              "?system=" +
              encodeURIComponent(name) +
              "&section=" +
              target +
              "#anatomy",
          );
          await sec.waitFor();
          assert.equal(await sec.inputValue(), target);
        }
        if (phase === "06" || phase === "11") {
          const group = phase === "06" ? "Wiring" : "Electrical";
          await p.goto(
            base +
              "?system=" +
              group +
              "&section=Oil%20pressure%20switch#anatomy",
          );
          await sec.waitFor();
          assert.equal(await sec.inputValue(), "Oil pressure switch");
          assert.equal(
            await link.getAttribute("href"),
            "./systems/sender06.html",
          );
          assert.match(await panel.innerText(), /6 parts visible/);
          await link.click();
          await p.locator("main h1").first().waitFor();
          assert.match(await p.locator("main").innerText(), /4300H-26/);
          assert.ok(
            await p.evaluate(
              () => document.documentElement.scrollWidth <= innerWidth,
            ),
          );
          const mode = phase === "06" ? "loom" : "special";
          await p.goto(base + "?access=" + mode + "#anatomy");
          const menu = panel.getByLabel("Access study");
          await menu.waitFor();
          assert.equal(await menu.inputValue(), mode);
        }
        assert.deepEqual(errors, []);
        console.log(phase, width, "OK");
      }
      await p.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
