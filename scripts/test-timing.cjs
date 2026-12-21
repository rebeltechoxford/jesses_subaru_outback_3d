const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict"),
  fs = require("node:fs");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8352, "127.0.0.1");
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
        console.error(e.message);
        errors.push(e.message);
      });
      p.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.url());
      });
      p.setDefaultTimeout(35000);
      const panel = p.locator(".engine-panel");
      const press = (name) =>
        panel.getByRole("button", { name, exact: true }).click();
      const shot = async (mode) => {
        await p.waitForTimeout(330);
        await p.screenshot({
          path: (process.env.JOURNAL_SHOTS || "screenshots") + "/timing-" + mode + "-" + width + ".png",
        });
        assert.ok(
          await panel.evaluate((e) => e.scrollWidth <= e.clientWidth + 2),
        );
      };
      await p.goto("http://127.0.0.1:8352/?layer=impeller&cycle=60#engine-timing");
      await panel.locator("[data-plane]").waitFor();
      for (const layer of ["impeller","pumpStack","pocket","outlet"]) {
        await panel.locator("[data-plane]").selectOption(layer);
        assert.equal(+(await panel.getAttribute("data-visible-count")),["pocket","outlet"].includes(layer) ? 4 : layer==="impeller" ? 9 : 15);
        assert.equal(await panel.getByText("Checks",{exact:true}).getAttribute("href"),"./water-pump.json");
        if(layer!=="pocket"){
          await panel.locator("#eng-split").fill("135");
          assert.match(await panel.innerText(),layer==="outlet"?/Split to both banks/:/-135°/);
          await press("Turn");
          await p.waitForFunction(()=>+document.querySelector(".engine-panel").dataset.cycle>146);
          await press("Turn");
        }
        await shot(layer);
      }
      await panel.locator("[data-plane]").selectOption("headsHot");
      await p.waitForSelector('.engine-panel[data-hot-pack="ready"]');
      for(const [view,count] of Object.entries({both:347,LH:202,RH:185,sender:27,heater:3,probe:23})){
        await panel.locator('[data-hot-mode="'+view+'"]').click();
        assert.equal(+(await panel.getAttribute("data-visible-count")),count);
        assert.equal(await panel.getByText("Checks",{exact:true}).getAttribute("href"),view==="sender"?"./ect-fit.json":"./head-outlets.json");
        await shot("hot-"+view);
        if(view==="sender"){
          const slider=panel.locator("[data-e8-step][type=range]");
          await slider.fill("11");
          assert.match(await panel.innerText(),/Latch · 11°/);
          await press("Pins");
          await slider.fill("35");
          await shot("e8-pins");
          await slider.fill("46");
          await press("Loom");
          assert.match(await panel.innerText(),/pin 2 brown\/white/);
          await shot("e8-loom");
          await press("Refit");
          await p.waitForSelector('.engine-panel[data-e8-step="0"]');
          await press("Loom");
          await press("Release");
          await p.waitForSelector('.engine-panel[data-e8-step="46"]');
          await shot("e8-off");
        }
      }
      await panel.locator("[data-plane]").selectOption("heater");
      assert.ok(!(await panel.locator("[data-spin]").isVisible()));
      for(const view of ["route","inlet","front","rear","probe"]){
        await panel.locator('[data-return-mode="'+view+'"]').click();
        assert.equal(+(await panel.getAttribute("data-visible-count")),["front","rear"].includes(view)?13:12);
        assert.equal(await panel.getByText("Checks",{exact:true}).getAttribute("href"),"./heater-return.json");
        await shot("return-"+view);
      }
      await p.goto("http://127.0.0.1:8352/?cycle=60#engine-timing");
      await panel.locator("[data-plane]").waitFor();
      assert.equal(await panel.getAttribute("data-timing-count"), "940");
      assert.match(await panel.innerText(), /cams 30°/);
      await press("Marks");
      await shot("all");
      if (width === 1350) {
        await p.mouse.click(795, 416);
        assert.match(await panel.innerText(), /Study geometry/);
        await panel.locator("[data-plane]").selectOption("crank");
        await panel.locator("#eng-split").fill("120");
        assert.match(await panel.innerText(), /cams 60°/);
        await press("Marks");
      }
      for (const mode of [
        "crank",
        "installed",
        "open",
        "cover",
        "well",
        "pan",
        "main",
        "RH",
        "LH",
        "stack",
        "closed",
        "pump",
      ]) {
        await panel.locator("[data-plane]").selectOption(mode);
        const total = +(await panel.getAttribute("data-visible-count"));
        // Exterior, crank, valvetrain, timing drive and oil assemblies.
        // Exclude the split case, section replacements and seal tracks.
        const installed = 1250 + 179 + 422 + 940 + 34;
        if (mode === "installed") assert.equal(total, installed);
        if (mode === "open" || mode === "well")
          assert.ok(total > 1107 && total < installed);
        if (mode === "pan" || mode === "cover")
          assert.equal(total, mode === "pan" ? 35 : 135);
        else assert.ok(+(await panel.getAttribute("data-timing-count")) > 10);
        if (width === 1350 || mode === "pump" || mode === "open")
          await shot(mode);
      }
      await panel.locator("#eng-split").fill("720");
      assert.match(await panel.innerText(), /outer 315°/);
      await press("Marks");
      await press("Turn");
      await p.waitForFunction(
        () => +document.querySelector(".engine-panel").dataset.cycle > 5,
      );
      await press("Turn");
      await panel.locator("#eng-split").fill("90");
      if (width === 1350) {
        for (const [text, path] of [
          ["GLB", "assets/ez36-timing.glb"],
          ["Sweep", "timing-sweep.csv"],
          ["Checks", "timing-report.json"],
        ]) {
          const [f] = await Promise.all([
            p.waitForEvent("download"),
            panel.getByText(text, { exact: true }).click(),
          ]);
          assert.ok(
            fs
              .readFileSync(await f.path())
              .equals(fs.readFileSync("dist/" + path)),
          );
        }
      }
      await press("Reset");
      assert.equal(await panel.locator("[data-plane]").isVisible(), false);
      await p.goto("http://127.0.0.1:8352/?layer=pump#engine-timing");
      await panel.locator("[data-plane]").waitFor();
      assert.equal(await panel.locator("[data-plane]").inputValue(), "pump");
      assert.equal(
        await panel.getByText("Evidence", { exact: true }).getAttribute("href"),
        "./timing.html",
      );
      await p.goto("http://127.0.0.1:8352/timing.html");
      assert.equal(await p.locator("figure path").count(), 3);
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      for (const path of await p
        .locator("footer a")
        .evaluateAll((as) => as.map((a) => a.href)))
        assert.ok((await p.request.get(path)).ok());
      await p.getByText("Drive + crankshaft", { exact: true }).click();
      await panel.locator("[data-plane]").waitFor();
      assert.equal(await panel.locator("[data-plane]").inputValue(), "crank");
      await p.goto("http://127.0.0.1:8352/?cycle=492#engine-valves");
      await panel.locator("[data-avcs]").waitFor();
      const mode = panel.locator("[data-plane]");
      assert.equal(await mode.inputValue(), "valves");
      assert.equal(await panel.getAttribute("data-intake-mm"), "9.75");
      await shot("valves");
      await mode.selectOption("single");
      await shot("single");
      await mode.selectOption("springs");
      await shot("springs");
      await mode.selectOption("piston");
      assert.ok(+(await panel.getAttribute("data-visible-count")) > 48);
      await shot("piston");
      await panel.locator("[data-advance]").selectOption("50");
      await panel.locator("#eng-split").fill("442");
      assert.equal(await panel.getAttribute("data-intake-mm"), "9.75");
      await panel.locator("[data-retard]").selectOption("40");
      await panel.locator("#eng-split").fill("290");
      assert.equal(await panel.getAttribute("data-exhaust-mm"), "8.35");
      await panel.locator("[data-bank-cylinder]").selectOption("2");
      assert.match(await panel.innerText(), /LH · #2/);
      for (const layer of ["head", "ports", "avcs"]) {
        await mode.selectOption(layer);
        assert.ok(+(await panel.getAttribute("data-visible-count")) > 12);
        if (width === 1350 || layer === "avcs") await shot(layer);
      }
      await press("Turn");
      await p.waitForFunction(
        () => +document.querySelector(".engine-panel").dataset.cycle > 295,
      );
      await press("Turn");
      await p.goto("http://127.0.0.1:8352/valves.html");
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      assert.deepEqual(errors, []);
      await p.close();
      console.log("Timing passed", width);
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
