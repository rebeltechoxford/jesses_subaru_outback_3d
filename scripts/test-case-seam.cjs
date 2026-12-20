const { chromium } = require("playwright-core");
const assert = require("node:assert/strict"),
  fs = require("node:fs");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8377, "127.0.0.1");
const base = "http://127.0.0.1:8377/";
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
      p.on("pageerror", (e) => {
        console.error(e.message);
        errors.push(e.message);
      });
      const panel = p.locator(".engine-panel");
      const snap = async (n) => {
        await p.waitForTimeout(300);
        if (process.env.JOURNAL_SHOTS)
          await p.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + n + width + ".png",
          });
      };
      const shell = panel.locator("[data-shell]");
      const track = panel.getByLabel("Seal track");
      const owner = panel.getByLabel("Rear web owner");
      const travel = panel.locator("#rh-travel");
      const info = panel.locator(".frame-info");
      const count = async (n) =>
        assert.equal(await panel.getAttribute("data-seam-count"), String(n));
      const open = async (value) => {
        await p.goto(base + "?case=" + value + "#engine-crank");
        await shell.waitFor();
        assert.equal(await shell.inputValue(), value.split("&")[0]);
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.ok(await panel.locator("#eng-split").isHidden());
        assert.equal(
          await panel.locator("[data-review]").getAttribute("href"),
          "./seam-fit.json",
        );
      };
      await open("seam");
      await count(22);
      await snap("seam");
      assert.equal(await track.locator("option").count(), 17);
      for (const key of ["crown", "return", "M2.high", "M7.low"]) {
        await track.selectOption(key);
        await snap(key);
      }
      assert.match(
        await info.innerText(),
        /0\.250 mm modeled margin at 1 mm width, 0\.150 mm at 1\.2 mm/,
      );
      await panel.locator("[data-stock]").click();
      assert.equal(
        await panel.locator("[data-stock]").getAttribute("aria-pressed"),
        "true",
      );
      await snap("grey");
      await open("seam&seat=M7.high");
      assert.equal(await track.inputValue(), "M7.high");
      await shell.selectOption("web");
      await count(36);
      await snap("web");
      for (const [side, n] of [
        ["RH", 14],
        ["LH", 14],
        ["pan", 8],
      ]) {
        await owner.selectOption(side);
        await count(n);
        await snap("owner" + side);
      }
      await open("web&owner=RH");
      await count(14);
      await open("parting&gap=140&cycle=360");
      await count(84);
      assert.equal(await panel.getAttribute("data-cycle"), "0");
      assert.equal(await travel.inputValue(), "140");
      await snap("parting");
      for (const t of ["0", "31.5", "100", "140", "0"]) {
        await travel.fill(t);
        assert.equal(await panel.getAttribute("data-rh-travel"), t);
        await count(84);
        if (t === "0") await snap("closed");
      }
      await shell.selectOption("open");
      assert.equal(await panel.getAttribute("data-case-count"), "6");
      assert.ok(
        (await travel.isHidden()) &&
          (await track.isHidden()) &&
          (await owner.isHidden()),
      );
      assert.ok(await panel.locator("[data-turn]").isVisible());
      assert.deepEqual(errors, []);
      await p.close();
      console.log(width, "passed seam paths, web ownership and RH translation");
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
