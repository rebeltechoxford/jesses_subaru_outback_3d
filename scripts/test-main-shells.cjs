const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8381, "127.0.0.1");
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
        main = panel.getByLabel("Main shell"),
        detail = panel.getByLabel("Shell detail"),
        slider = panel.locator("#bearing-roll");
      const base = "http://127.0.0.1:8381/?case=shells";
      const open = async (params) => {
        await p.goto(base + params + "#engine-crank");
        await main.waitFor();
        assert.equal(await mode.inputValue(), "shells");
        assert.ok(await panel.locator("[data-turn]").isHidden());
        assert.equal(
          await panel.locator("[data-review]").getAttribute("href"),
          "./main-shells.json",
        );
      };
      const count = async (n) =>
        assert.equal(await panel.getAttribute("data-seam-count"), String(n));
      const snap = async (label) => {
        await p.waitForTimeout(280);
        assert.ok(
          await panel.evaluate((el) => el.scrollWidth <= el.clientWidth + 2),
        );
        if (process.env.JOURNAL_SHOTS)
          await p.screenshot({
            path: process.env.JOURNAL_SHOTS + "/" + label + width + ".png",
          });
      };
      await open("");
      assert.equal(await main.inputValue(), "ezi.main.7.LH");
      await count(2);
      await snap("M7");
      assert.equal(await main.locator("option").count(), 14);
      for (const bank of ["LH", "RH"])
        for (let n = 1; n <= 7; n++) {
          await main.selectOption("ezi.main." + n + "." + bank);
          const type = n === 7 ? "Flanged" : n % 2 ? "Grooved" : "Plain";
          assert.equal(
            await panel.locator(".frame-info strong").innerText(),
            "M" + n + " · " + bank + " · " + type,
          );
          for (const d of ["0", "36.5", "180", "0"]) {
            await slider.fill(d);
            await count(2);
            if (n === 2 && bank === "RH" && ["36.5", "180"].includes(d))
              await snap("plain" + d);
          }
        }
      await detail.selectOption("lip");
      await count(2);
      await snap("lip");
      await slider.fill("0");
      await snap("lip0");
      await detail.selectOption("only");
      await count(1);
      await snap("only");
      await detail.selectOption("feed");
      await count(1);
      assert.ok(await slider.isHidden());
      assert.match(await panel.innerText(), /Neither directly/);
      await main.selectOption("ezi.main.3.LH");
      await count(2);
      await snap("feed");
      // A correct mesh count can still accompany a camera aimed off the part.
      // Look for the actual warm pressure core away from the panel and header.
      for (const n of width === 390 ? [1, 2, 3, 4, 5, 6, 7] : [3]) {
        await main.selectOption("ezi.main." + n + ".LH");
        await p.waitForTimeout(250);
        const buffer = await p.screenshot({
          clip: {
            x: 25,
            y: 140,
            width: width - 50,
            height: Math.min(315, (await panel.boundingBox()).y - 145),
          },
        });
        const warm = await p.evaluate(async (bytes) => {
          const im = new Image();
          im.src = "data:image/png;base64," + bytes;
          await im.decode();
          const canvas = document.createElement("canvas");
          canvas.width = im.width;
          canvas.height = im.height;
          const ctx = canvas.getContext("2d");
          ctx.drawImage(im, 0, 0);
          const pixels = ctx.getImageData(0, 0, im.width, im.height).data;
          let count = 0;
          for (let j = 0; j < pixels.length; j += 4)
            if (
              pixels[j] > 180 &&
              pixels[j + 1] < 185 &&
              pixels[j + 1] > 60 &&
              pixels[j + 2] < 100
            )
              count++;
          return count;
        }, buffer.toString("base64"));
        assert.ok(
          warm > 8,
          "Missing feed highlight at " +
            width +
            " M" +
            n +
            " (" +
            warm +
            " pixels)",
        );
      }
      await mode.selectOption("lift");
      assert.ok(await main.isHidden());
      await count(57);
      await mode.selectOption("open");
      assert.ok(await panel.locator("[data-turn]").isVisible());
      await open("&main=2&bank=RH&roll=78.5&surface=seat");
      assert.equal(await main.inputValue(), "ezi.main.2.RH");
      assert.equal(await slider.inputValue(), "78.5");
      await snap("deep");
      await open("&main=99&bank=X&surface=bad&roll=-8");
      assert.equal(await main.inputValue(), "ezi.main.7.LH");
      assert.equal(await slider.inputValue(), "0");
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed 14 shells, four modes, reversible roll and view changes",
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
