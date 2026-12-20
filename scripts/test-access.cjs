const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const data = require("../dist/access06.json");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
const base = "http://127.0.0.1:8395/";
server.listen(8395, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
  try {
    for (const width of [1350, 390]) {
      const page = await browser.newPage({
        viewport: { width, height: width > 500 ? 900 : 844 },
      });
      page.setDefaultTimeout(70000);
      const errors = [];
      page.on("pageerror", (e) => {
        errors.push(e.message);
        console.log(e.message);
      });
      page.on("response", (r) => {
        if (r.status() >= 400) errors.push(r.status() + " " + r.url());
      });
      const panel = page.locator(".anatomy-panel");
      const slider = panel.getByLabel("Extraction position");
      const select = panel.getByLabel("Access study");
      const click = (k) => panel.locator("[data-" + k + "]").click();
      const snap = async (label) => {
        await page.waitForTimeout(350);
        const folder = width > 500 ? "screenshots/" : ".work/access06/";
        fs.mkdirSync(folder, { recursive: true });
        await page.screenshot({ path: folder + "access-" + label + ".png" });
        assert.ok(
          await panel.evaluate(
            (e) =>
              e.scrollWidth <= e.clientWidth + 1 &&
              e.getBoundingClientRect().bottom <= innerHeight + 1,
          ),
        );
      };
      const key = width > 500 ? "saddle" : "brace";
      await page.goto(base + "?access=" + key + "#anatomy");
      await slider.waitFor();
      assert.equal(await select.inputValue(), key);
      await select.selectOption("mounts");
      const locations = panel.getByLabel("Study location");
      for (let i = 0; i < 4; i++) {
        await locations.selectOption(String(i));
        assert.match(await panel.innerText(), /First contact/);
        await snap("mounts-" + i);
        await click("prev");
        assert.match(await panel.innerText(), /modeled gap/);
        await click("near");
        await click("next");
        assert.match(await panel.innerText(), /Surfaces cross/);
      }
      await click("view");
      await snap("mounts-wide");
      await select.selectOption("brace");
      await snap("brace");
      await slider.fill("0");
      assert.match(await panel.innerText(), /crosses bow/);
      await snap("brace-seat");
      await locations.selectOption("1");
      assert.match(await panel.innerText(), /4.38 mm/);
      await snap("brace-short");
      await select.selectOption("saddle");
      const socket = panel.getByLabel("Mount socket");
      const motion = panel.getByLabel("Mount tool motion");
      assert.match(await panel.innerText(), /clevis hex/);
      await snap("saddle");
      await locations.selectOption("1");
      await motion.selectOption("connected");
      assert.match(await panel.innerText(), /16 mm · Connected 207/);
      await slider.fill("180");
      assert.match(await panel.innerText(), /Clear at this sample/);
      await click("view");
      await snap("saddle-16");
      await click("view");
      await locations.selectOption("6");
      assert.equal(await motion.inputValue(), "entry");
      await socket.selectOption("long");
      await snap("saddle-long");
      await locations.selectOption("9");
      await motion.selectOption("connected");
      await snap("saddle-connected");
      await motion.selectOption("swing");
      await slider.fill("95");
      assert.match(await panel.innerText(), /Clear at this sample/);
      await snap("saddle-swing");
      await locations.selectOption("0");
      await socket.selectOption("short");
      await motion.selectOption("connected");
      assert.match(await panel.innerText(), /ATF cooler return/);
      await snap("saddle-atf");
      await select.selectOption("joint");
      await snap("joint");
      for (let i = 0; i < 10; i++) {
        await locations.selectOption(String(i));
        await click("next");
        if (i === 0) await snap("joint-half");
        await click("next");
        const blocked = i === 3 || i === 6;
        assert.match(
          await panel.innerText(),
          blocked ? /Blocked by transverse/ : /Path clear/,
        );
        if ([2, 3, 6, 8, 9].includes(i)) await snap("joint-" + i);
      }
      await click("view");
      await snap("joint-wide");
      await select.selectOption("drive");
      const mode = panel.getByLabel("Tool motion", { exact: true }),
        setup = panel.getByLabel("Socket setup");
      assert.match(await panel.innerText(), /87\/241 blocked/);
      await snap("drive");
      await mode.selectOption("offset");
      assert.match(await panel.innerText(), /1.70 mm/);
      await snap("drive-offset");
      await locations.selectOption("7");
      assert.equal(await mode.inputValue(), "entry");
      assert.match(await panel.innerText(), /spin on filter/);
      await snap("drive-filter");
      await locations.selectOption("10");
      assert.match(await panel.innerText(), /Filter omitted/);
      await setup.selectOption("long");
      await mode.selectOption("swing");
      await snap("drive-swing");
      await locations.selectOption("3");
      assert.match(await panel.innerText(), /Socket blocked at seat/);
      await click("view");
      await snap("drive-bar");
      await select.selectOption("threads");
      const station = panel.getByLabel("Exhaust fastener");
      assert.equal(await station.locator("option").count(), 10);
      await snap("threads");
      await slider.fill("768");
      assert.match(await panel.innerText(), /Flange nut · 16 turns · 20.00 mm/);
      await snap("threads-nut");
      await click("next");
      assert.match(await panel.innerText(), /Stud · 4 turns · 5.00 mm/);
      await slider.fill("1536");
      await snap("threads-stud");
      await click("view");
      for (let n = 0; n < 10; n++) {
        await station.selectOption(String(n));
        assert.equal(await slider.inputValue(), "0");
        if (n === 2 || n === 5) await snap("threads-" + (n + 1));
        await click("next");
      }
      for (const name of ["filter", "switch"]) {
        await select.selectOption(name);
        assert.equal(await slider.inputValue(), "0");
        await snap(name);
        await click("near");
        const row = data[name].poses[+(await slider.inputValue())];
        assert.equal(row[3], Math.min(...data[name].poses.map((p) => p[3])));
        await click("view");
        await slider.fill("0");
        await click("next");
        await click("next");
        assert.equal(+(await slider.inputValue()), data[name].stops[2]);
        await click("next");
        assert.equal(+(await slider.inputValue()), data[name].stops[3]);
        await snap(name + "-clear");
        await click("prev");
        await slider.fill("38");
        await click("view");
        console.log(width, name, "passed");
      }
      await select.selectOption("socket");
      assert.ok(await slider.isHidden());
      assert.match(await panel.innerText(), /Seated envelope clear/);
      await snap("socket");
      await select.selectOption("e11");
      await slider.waitFor();
      assert.match(await panel.innerText(), /GOr/);
      await snap("e11");
      await click("next");
      await click("next");
      await click("next");
      assert.equal(await slider.inputValue(), "80");
      await snap("e11-open");
      await select.selectOption("coupled");
      assert.match(await panel.innerText(), /1.66 mm modeled gap/);
      await snap("coupled");
      await click("near");
      assert.match(await panel.innerText(), /0.50 mm modeled gap/);
      await snap("coupled-near");
      await slider.fill("793");
      assert.match(await panel.innerText(), /Lower/);
      for (const [key, match, end] of [
        ["flange", /Five studs/, 3],
        ["flangeLH", /Five studs/, 3],
        ["cover", /External hex/, 38],
        ["seal", /0.20 mm film/, 3],
        ["axis", /Photo 209/, 118],
        ["loom", /448 mm/, 3],
        ["special", /1.66 mm/, 160],
        ["small", /24 mm comparison/, 160],
        ["deep", /1.66 mm/, 160],
        ["foot", /1 contact · RH crankcase/, 5],
        ["tilt", /No surface contact/, 30],
        ["spacing", /0 of 161/, 8],
      ]) {
        await select.selectOption(key);
        assert.match(await panel.innerText(), match);
        await snap(key);
        await click("next");
        if (key.startsWith("flange")) {
          await snap(key + "-open");
          await click("next");
          await snap(key + "-gasket");
          await click("next");
          await snap(key + "-head");
        }
        if (key === "loom") await snap("terminal");
        if (key === "cover") {
          assert.match(await panel.innerText(), /Recessed hex/);
          await slider.fill("20");
          assert.match(await panel.innerText(), /M6 × 53/);
          await snap("cover-long");
          await click("view");
          await snap("cover-wide");
          const results = await slider.evaluate((el) =>
            Array.from({ length: 39 }, (_, i) => {
              el.value = i;
              el.dispatchEvent(new Event("input"));
              return el.closest(".anatomy-panel").querySelector("[data-gap]")
                .textContent;
            }),
          );
          assert.equal(
            results.filter((label) => label.includes("M6 × 21")).length,
            5,
          );
          assert.equal(
            results.filter((label) => label.includes("M6 × 53")).length,
            4,
          );
          assert.equal(
            results.filter((label) => label.includes("External hex")).length,
            1,
          );
          await click("view");
        }
        if (key === "seal") {
          await slider.fill("2");
          await snap("seal-open");
        }
        if (key === "axis") {
          await click("near");
          assert.equal(await slider.inputValue(), "0");
          await click("near");
          assert.equal(await slider.inputValue(), "17");
          assert.match(
            await panel.locator("[data-phase]").innerText(),
            /Photo 209/,
          );
        }
        if (key === "small") {
          await slider.fill("120");
          assert.match(await panel.innerText(), /mm modeled gap/);
        }
        await click("view");
        await click("prev");
        await slider.fill(String(end));
        assert.equal(await panel.locator("[data-next]").innerText(), "Reset");
        if (key === "spacing")
          assert.match(await panel.innerText(), /47 of 161/);
        await click("next");
        assert.equal(await slider.inputValue(), "0");
        console.log(width, key, "passed");
      }
      await click("exit");
      await panel.locator("[data-extract]").click();
      await slider.waitFor();
      await click("exit");
      await click("reset");
      assert.match(await panel.innerText(), /8,341/);
      assert.deepEqual(errors, []);
      await page.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
