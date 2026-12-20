const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8357, "127.0.0.1");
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
      const p = await browser.newPage({ viewport: { width, height } }),
        errors = [];
      p.on("pageerror", (e) => {
        console.error(e);
        errors.push(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      p.setDefaultTimeout(40000);
      const panel = p.locator(".engine-panel");
      const stage = panel.locator("[data-oil-stage]"),
        mode = panel.locator("[data-oil-view]");
      await p.goto("http://127.0.0.1:8357/#engine-oil");
      await stage.waitFor();
      const shot = async (key, n) => {
        await p.waitForTimeout(280);
        const count = +(await panel.getAttribute("data-oil-count"));
        console.log(width, key, count);
        assert.ok(n ? count === n : count > 0);
        assert.ok(
          await panel.evaluate((e) => e.scrollWidth <= e.clientWidth + 2),
        );
        await p.screenshot({
          path:
            (width === 1350 &&
            [
              "relief",
              "relief-open",
              "bypass-open",
              "feed-3",
              "switch-open",
              "pan-feed",
              "pan-drains",
            ].includes(key)
              ? "screenshots/"
              : ".work/oil06/") +
            "oil-" +
            key +
            "-" +
            width +
            ".png",
        });
      };
      await shot("cartridge", 15);
      await stage.selectOption("switch");
      const contact = panel.locator("[data-contact]"),
        lamp = panel.locator("[data-lamp]"),
        rail = panel.locator("[data-rail]");
      await shot("switch", 7);
      assert.match(await lamp.innerText(), /Lamp on/);
      await contact.selectOption("open");
      assert.match(await lamp.innerText(), /Lamp off/);
      await shot("switch-open", 7);
      await panel.locator("[data-switch-feed]").click();
      assert.equal(await rail.inputValue(), "sense");
      await shot("pan-feed", 14);
      await mode.selectOption("paths");
      await shot("sense-paths", 4);
      await rail.selectOption("drains");
      await shot("return-paths", 3);
      await mode.selectOption("ghost");
      await shot("pan-drains", 5);
      await panel.locator("[data-sensor]").click();
      await mode.selectOption("paths");
      await shot("switch-paths", 1);
      await stage.selectOption("relief");
      const lift = panel.locator("#eng-relief"),
        label = panel.locator("[data-window]");
      assert.match(await label.innerText(), /Closed/);
      await shot("relief", 5);
      await lift.fill("3.5");
      assert.match(await label.innerText(), /Opening/);
      await lift.fill("7");
      assert.match(await label.innerText(), /Open$/);
      await shot("relief-open", 5);
      await mode.selectOption("ghost");
      await shot("relief-ghost", 7);
      await mode.selectOption("paths");
      await shot("relief-paths", 2);
      await stage.selectOption("bypass");
      assert.equal(await lift.inputValue(), "0");
      await shot("bypass", 4);
      await lift.fill("3");
      assert.match(await label.innerText(), /3.0 mm · Open/);
      await shot("bypass-open", 4);
      await mode.selectOption("ghost");
      await shot("bypass-ghost", 6);
      await stage.selectOption("cartridge");
      assert.ok((await lift.count()) === 0);
      await panel.locator("[data-intact]").click();
      assert.equal(await panel.locator("#eng-split").inputValue(), "0");
      for (const key of ["cooler", "pump", "pan", "drill", "seals", "system"]) {
        await stage.selectOption(key);
        await shot(key);
        if (key === "seals") continue;
        await mode.selectOption("paths");
        await shot(
          key + "-paths",
          { cooler: 4, pump: 5, pan: 9, drill: 10, system: 28 }[key],
        );
      }
      await mode.selectOption("slice");
      await panel.locator("#eng-split").fill("42");
      await panel.locator("[data-reset]").click();
      assert.ok(await stage.isHidden());
      await p.goto("http://127.0.0.1:8357/?oil=drill&display=paths#engine-oil");
      await stage.waitFor();
      assert.equal(await stage.inputValue(), "drill");
      await shot("direct", 10);
      const feed = panel.locator("[data-feed]"),
        turn = panel.locator("[data-feed-angle]");
      for (let i = 1; i <= 6; i++) {
        await feed.selectOption(String(i));
        await turn.fill(String(120 * i));
        assert.equal(await panel.getAttribute("data-oil-count"), "2");
      }
      await feed.selectOption("3");
      await mode.selectOption("ghost");
      await turn.fill("65");
      await shot("feed-3", 7);
      await stage.selectOption("system");
      assert.equal(await turn.count(), 0);
      await stage.selectOption("drill");
      if (width === 1350) {
        await p.goto("http://127.0.0.1:8357/?oil=bypass&lift=3#engine-oil");
        await lift.waitFor();
        assert.equal(await lift.inputValue(), "3");
        await shot("direct-bypass", 4);
        await p.goto(
          "http://127.0.0.1:8357/?oil=drill&pin=3&turn=65#engine-oil",
        );
        await feed.waitFor();
        assert.equal(await feed.inputValue(), "3");
        assert.equal(await turn.inputValue(), "65");
        await shot("direct-pin", 7);
        await p.goto(
          "http://127.0.0.1:8357/?oil=switch&contact=open#engine-oil",
        );
        await contact.waitFor();
        assert.equal(await contact.inputValue(), "open");
        await shot("direct-switch", 7);
        await p.goto("http://127.0.0.1:8357/?oil=pan&rail=sense#engine-oil");
        await rail.waitFor();
        assert.equal(await rail.inputValue(), "sense");
        await shot("direct-rail", 14);
      }
      await panel.locator("[data-finishes]").click();
      await p.locator("footer").waitFor();
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      assert.deepEqual(errors, []);
      console.log(width, "oil system passed");
      await p.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
  server.close();
});
