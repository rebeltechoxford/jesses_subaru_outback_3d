const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8393, "127.0.0.1");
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
        number = panel.getByLabel("Piston number"),
        detail = panel.getByLabel("Piston detail"),
        spread = panel.locator("#ring-spread");
      const open = async (params) => {
        await p.goto(
          "http://127.0.0.1:8393/?case=piston&" + params + "#engine-crank",
        );
        await number.waitFor();
        assert.equal(await mode.inputValue(), "piston");
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.equal(
          await panel.locator("[data-review]").getAttribute("href"),
          "./pistons.json",
        );
      };
      const count = async (n) =>
        assert.equal(await panel.getAttribute("data-piston-count"), String(n));
      const snap = async (name) => {
        if (!process.env.JOURNAL_SHOTS) return;
        await p.waitForTimeout(250);
        await p.screenshot({
          path:
            process.env.JOURNAL_SHOTS +
            "/piston-" +
            name +
            "-" +
            width +
            ".png",
        });
      };
      await open("cylinder=2&surface=full");
      assert.equal(await number.inputValue(), "2");
      await count(14);
      await snap("full");
      for (let n = 1; n <= 6; n++) {
        await number.selectOption(String(n));
        assert.match(
          await panel.locator(".frame-info strong").textContent(),
          new RegExp("^#" + n + " "),
        );
      }
      for (const [v, n] of Object.entries({
        crown: 1,
        front: 3,
        rear: 3,
        drains: 1,
        rings: 5,
        top: 1,
        second: 1,
        "oil.upper": 1,
        oil: 1,
        "oil.lower": 1,
      })) {
        await detail.selectOption(v);
        await count(n);
        if (width === 390 || width === 1350) await snap(v);
        if (v === "crown" && width === 390) {
          await p.mouse.click(195, 286);
          assert.match(
            await panel.locator(".frame-info strong").textContent(),
            /two front marks/,
          );
        }
        if (v === "rings") {
          assert.ok(await spread.isVisible());
          await spread.fill("0");
          assert.equal(
            await panel.locator("[data-spread-value]").textContent(),
            "0%",
          );
          await count(5);
          await spread.fill("100");
        } else assert.ok(await spread.isHidden());
      }
      await mode.selectOption("open");
      assert.ok(await panel.locator("[data-turn]").isVisible());
      assert.ok(await number.isHidden());
      await mode.selectOption("piston");
      await count(1);
      await mode.selectOption("none");
      const fires = panel.locator("[data-fire]");
      assert.deepEqual(await fires.allTextContents(), [
        "1",
        "6",
        "3",
        "2",
        "5",
        "4",
      ]);
      for (const [i, n] of [1, 6, 3, 2, 5, 4].entries()) {
        await fires.nth(i).click();
        assert.equal(await panel.getAttribute("data-cycle"), String(i * 120));
        assert.equal(await panel.getAttribute("data-traced"), String(n));
        assert.equal(Number(await panel.getAttribute("data-travel")), 0);
        assert.match(
          await panel.locator(".frame-info strong").textContent(),
          /compression TDC/,
        );
        if (i === 1) await snap("firing");
      }
      await panel.getByLabel("Trace cylinder").selectOption("3");
      assert.match(
        await panel.locator(".frame-info strong").textContent(),
        /overlap TDC/,
      );
      await open("cylinder=4&surface=oil.upper");
      assert.equal(await detail.inputValue(), "oil.upper");
      assert.match(
        await panel.locator(".frame-info span").textContent(),
        /0.35 mm/,
      );
      await open("cylinder=9&surface=bad");
      assert.equal(await number.inputValue(), "1");
      await count(14);
      await p.goto("http://127.0.0.1:8393/?case=none&cylinder=6&cycle=120#engine-crank");
      await fires.first().waitFor();
      assert.match(await panel.getByText("Firing order",{exact:true}).getAttribute("href"), /#page=110$/);
      assert.equal(await panel.locator("[data-firing-order] [download]").getAttribute("href"), "./crown-clearance.json");
      assert.equal(await fires.nth(1).getAttribute("aria-pressed"), "true");
      assert.match(await panel.locator(".frame-info span").textContent(), /Next #3/);
      await snap("deep");
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed six cylinders, eleven views, spread, navigation and invalid URLs",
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
