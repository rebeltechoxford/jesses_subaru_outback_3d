const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const server = require("http-server").createServer({root:"dist",cache:-1});
server.listen(8386,"127.0.0.1");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",args:["--enable-unsafe-swiftshader"]});
 try {
  for(const width of [390,1350]){
   const page=await browser.newPage({hasTouch:width===390,viewport:{width,height:width===390?844:900}});
   const errors=[];
   page.on("pageerror",e=>{errors.push(e.message);console.log(e.message)});
   page.on("response",r=>{if(r.status()>=400)errors.push(r.url())});
   page.setDefaultTimeout(60000);
   const panel=page.locator(".anatomy-panel"),bar=panel.locator("[data-atf]");
   const pick=async el=>{if(width===390)await el.tap();else await el.click()};
   async function view(key){
    const b=bar.locator('[data-line-view="'+key+'"]');
    if(await b.getAttribute("aria-pressed")!=="true")await pick(b);
    assert.equal(await b.getAttribute("aria-pressed"),"true");
    await page.waitForTimeout(350);
    console.log(width,key,(await panel.innerText()).slice(0,113),errors);
    assert.ok((await panel.innerText()).includes("Show hidden ("+({route:8368,rail:8394,case:8390,gap:8401})[key]+")"));
    if(process.env.JOURNAL_SHOTS)await page.screenshot({path:process.env.JOURNAL_SHOTS+"/"+key+(key==="gap" && (await bar.getByLabel("Roll axis").inputValue())==="crank"?"Open":"")+width+".png"});
    assert.ok(await panel.evaluate(el=>el.scrollWidth<=el.clientWidth+2));
   }
   if(width===390){
    await page.goto("http://127.0.0.1:8386/?oil=hoses#engine-oil");
    const jump=page.getByRole("link",{name:"ATF gap",exact:true});
    await jump.waitFor();
    assert.equal(await jump.getAttribute("download"),null);
    await pick(jump);
   } else await page.goto("http://127.0.0.1:8386/?system=5-speed%20automatic&section=ATF&atf=gap#anatomy");
   await bar.waitFor();
   await view("gap");
   const val=bar.locator("output");
   assert.match(await val.innerText(),/2\.20 mm/);
   await bar.getByLabel("Roll axis").selectOption("crank");
   assert.match(await val.innerText(),/6\.61 mm/);
   await bar.getByLabel("Engine roll").press("Home");
   assert.match(await val.innerText(),/34\.92 mm/);
   await pick(panel.locator("[data-slice]"));
   assert.ok(await bar.getByLabel("Engine roll").isDisabled());
   await pick(panel.locator("[data-clear]"));
   await view("route");
   await view("rail");
   await view("case");
   await view("gap");
   await pick(panel.locator("[data-reset]"));
   assert.ok(await bar.isHidden());
   console.log(width,"reset",(await panel.innerText()).slice(0,110));
   assert.deepEqual(errors,[]);
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close());
