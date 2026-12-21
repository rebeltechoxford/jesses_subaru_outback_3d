const inventory = require("../dist/systems/index.json");
const count =
  3847 + 2825 +
  Object.values(inventory).reduce((t, s) => t + s.parts - s.retire.length, 0);
const { chromium } = require("playwright-core"),
  assert = require("node:assert/strict");
const server = require("http-server").createServer({ root: "dist", cache: -1 });
server.listen(8341, "127.0.0.1");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    args: ["--enable-unsafe-swiftshader"],
  });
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
        if (m.type() === "error") console.log(m.text().slice(0, 140));
      });
      p.setDefaultTimeout(50000);
      const snap = async (label) => {
        await p.waitForTimeout(300);
        await p.screenshot({
          path: (process.env.JOURNAL_SHOTS || "screenshots") + "/anatomy-" + label + "-" + width + ".png",
        });
      };
      await p.goto("http://127.0.0.1:8341/");
      const panel = p.locator(".anatomy-panel");
      await panel.waitFor();
      const click = (key) => panel.locator("[data-" + key + "]").click();
      const part = panel.locator("strong");
      console.log("Installed model", await panel.innerText());
      assert.ok(
        (await panel.innerText()).includes(count.toLocaleString("en-US")),
      );
      await snap("whole");
      await click("slice");
      await panel.getByLabel("Slice axis").selectOption("z");
      await snap("section");
      await click("clear");
      const canvas = p.locator("article canvas").first();
      const tap = async () => {
        const b = await canvas.boundingBox();
        await p.mouse.click(b.x + b.width * 0.5, b.y + b.height * 0.5);
      };
      await tap();
      console.log(width, await part.innerText());
      assert.ok(await panel.locator("[data-hide]").isEnabled());
      await click("slice");
      await panel.getByLabel("Slice depth").fill("35");
      await click("flip");
      await snap("slice");
      await click("clear");
      await click("hide");
      assert.match(await panel.innerText(), /Show hidden \(1\)/);
      await click("all");
      if (width < 800) await p.locator("#parts").click();
      await p
        .locator(".at-layers")
        .getByRole("button", { name: "Engine", exact: true })
        .click();
      // Engine assembly plus six pressure switch circuit and eight steering pump parts.
      assert.match(await panel.innerText(), /2,839/);
      await snap("engine");
      const section = panel.locator("[data-section]");
      await section.selectOption("Oil pressure switch");
      assert.match(await panel.innerText(), /6 of|6 parts|6 shown|6 visible/);
      assert.equal(
        await panel.locator("[data-evidence]").getAttribute("href"),
        "./systems/sender06.html",
      );
      await section.selectOption("");
      assert.equal(
        await panel.locator("[data-crank-link]").getAttribute("href"),
        "#engine-crank",
      );
      await click("all");
      if (width < 800) await p.locator("#parts").click();
      await p.getByRole("button", { name: "Hide Body", exact: true }).click();
      // The structural pans now replace the duplicate ref.floor body sheet.
      assert.match(await panel.innerText(), /Show hidden \(432\)/);
      if (width < 800) await p.locator("#parts").click();
      await click("all");
      if (width < 800) await p.locator("#parts").click();
      await p.locator(".anatomy-tree input").fill("loom clamp");
      await p.locator(".at-hits div button").first().click();
      await click("only");
      await snap("part");
      await click("reset");
      assert.ok(
        (await panel.innerText()).includes(count.toLocaleString("en-US")),
      );
      if (width < 800) await p.locator("#parts").click();
      await p
        .locator(".at-layers")
        .getByRole("button", { name: "Engine", exact: true })
        .click();
      await panel.locator("[data-crank-link]").click();
      await p.locator('.engine-panel [data-cycle="0"]').waitFor();
      assert.equal(
        await p.locator(".engine-panel").getAttribute("data-case-count"),
        "6",
      );
      assert.deepEqual(errors, []);
      console.log(width, "anatomy passed");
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
