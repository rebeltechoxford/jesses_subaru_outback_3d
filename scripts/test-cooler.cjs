const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({root:"dist",cache:-1});
server.listen(8382,"127.0.0.1");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",args:["--enable-unsafe-swiftshader"]});
 try {
  for (const width of [390,1350,1024]) {
   const page=await browser.newPage({hasTouch:width!==1350,viewport:{width,height:width===390?844:width===1350?900:768}});
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   page.on("response",r=>{if(r.status()>=400)errors.push(r.url());});
   page.setDefaultTimeout(45000);
   const panel=page.locator(".engine-panel");
   const stage=panel.getByLabel("Oil assembly"), display=panel.getByLabel("Oil display");
   const row=panel.locator("[data-cooler]");
   const watch=async(label,expected)=>{
    await page.waitForTimeout(240);
    const count=Number(await panel.getAttribute("data-oil-count"));
    console.log(width,label,count,errors);
    if(expected)assert.equal(count,expected);
    assert.ok(count>0);
    assert.ok(await panel.evaluate(el=>el.scrollWidth<=el.clientWidth+2));
    if(process.env.JOURNAL_SHOTS)await page.screenshot({path:process.env.JOURNAL_SHOTS+"/"+label+width+".png"});
   };
   const load=async(query)=>{
    await page.goto("http://127.0.0.1:8382/?oil="+query+"#engine-oil");
    await row.waitFor();
    await page.waitForFunction(()=>Number(document.querySelector(".engine-panel")?.dataset.oilCount)>0);
   };
   const click=async label=>{
    const el=row.getByRole("button",{name:label,exact:true});
    if(width===1350)await el.click();else await el.tap();
    assert.equal(await el.getAttribute("aria-pressed"),"true");
   };
   await load("saddle&display=slice&slice=50");
   await watch("ports",15);
   await click("Backing");
   await watch("back",15);
   await click("Hoses");
   await watch("hoses",49);
   await display.selectOption("ghost");
   await watch("hosesGhost",51);
   await click("Valve");
   await watch("therm",19);
   const lift=panel.getByLabel("Thermostat lift");
   assert.equal(await lift.inputValue(),"0");
   await lift.focus();
   await lift.press("ArrowRight");
   assert.equal(await lift.inputValue(),"0.25");
   await panel.getByRole("button",{name:"95 °C min"}).click();
   assert.equal(await lift.inputValue(),"9");
   await watch("lift",19);
   await panel.getByRole("button",{name:"Cold",exact:true}).click();
   assert.equal(await lift.inputValue(),"0");
   await lift.fill("4.5");
   await watch("halfLift",19);
   await display.selectOption("ghost");
   await watch("thermGhost",19);
   assert.equal(await lift.inputValue(),"4.5");
   await panel.locator("[data-intact]").click();
   await watch("intactValve",19);
   assert.equal(await stage.inputValue(),"thermostat");
   await click("Oil ports");
   assert.ok(await lift.isHidden());
   await display.selectOption("paths");
   await watch("paths",6);
   await display.selectOption("ghost");
   await watch("ghost",21);
   await panel.locator("[data-intact]").click();
   await watch("uncut",15);
   await stage.selectOption("cartridge");
   assert.ok(await row.isHidden());
   await watch("exit",15);
   await load("saddle&display=slice&slice=45");
   assert.equal(await row.locator('[data-plane="45"]').getAttribute("aria-pressed"),"true");
   await load("thermostat&display=slice&slice=50&lift=9");
   assert.equal(await lift.inputValue(),"9");
   assert.equal(await panel.locator('a[href="./thermostat-fit.json"]').count(),1);
   assert.equal(await stage.inputValue(),"thermostat");
   assert.equal(await panel.locator('a[href="./water-fit.json"]').count(),1);
   await load("hoses");
   assert.equal(await stage.inputValue(),"hoses");
   assert.deepEqual(errors,[]);
   await page.close();
  }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
