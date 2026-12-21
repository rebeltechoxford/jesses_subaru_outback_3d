const { chromium }=require("playwright-core"),assert=require("node:assert/strict");
const server=require("http-server").createServer({root:"dist",cache:-1});
server.listen(8361,"127.0.0.1");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",args:["--enable-unsafe-swiftshader"]});
 try{
  for(const width of [390,1350,1024]){
   const page=await browser.newPage({viewport:{width,height:width===390?844:850}});
   const errors=[];
   page.on("pageerror",e=>{console.error(e.message);errors.push(e.message);});
   page.on("response",r=>{if(r.status()>=400)errors.push(r.url());});
   page.setDefaultTimeout(60000);
   const panel=page.locator(".engine-panel");
   const view=width===390?"clips&clip=C1":width===1350?"core":"gap";
   await page.goto("http://127.0.0.1:8361/?layer=preheat&preheat="+view+"#engine-timing");
   await page.waitForSelector('.engine-panel[data-throttle-pack="ready"][data-purge-pack="ready"][data-preheat-pack="ready"]');
   const count=async()=>Number(await panel.getAttribute("data-visible-count"));
   const select=async(name,expected,shot=name)=>{
     await panel.locator("[data-preheat="+name+"]").click();
     const title=await panel.locator(".frame-info strong").innerText();
     console.log(width,name,await count(),title);
     assert.match(title,expected);
     assert.equal(await panel.getByText("Checks",{exact:true}).getAttribute("href"),"./preheat-fit.json");
     assert.ok(await panel.evaluate(e=>e.scrollWidth<=e.clientWidth+2));
     await page.waitForTimeout(320);
     await page.screenshot({path:".work/loop06/"+shot+width+".png"});
   };
   assert.equal(await panel.locator("[data-preheat="+view.split("&")[0]+"]").getAttribute("aria-pressed"),"true");
   if(width===390)assert.match(await panel.innerText(),/C1 · Approach blocked/);
   await select("fit",/Throttle coolant/);
   assert.equal(await count(),56);
   await select("fit",/Supply/,"pipes");
   await select("A",/99078AA280/);
   await select("C",/21204AB130/);
   await select("core",/Through/);
   await select("gap",/1.41 mm/);
   await select("gap",/Original valve/,"oldA");
   await select("gap",/Original vapor/,"oldC");
   await select("clips",/Approach blocked/);
   await select("A1",/A1 · Approach blocked/);
   await select("tool",/A1 · Gauge clears/,"A1seat");
   await select("tool",/A1 · Approach blocked/,"A1reach");
   await select("boot",/A1 · Gauge clears/,"A1off");
   await select("A2",/A2 · Gauge clears/);
   await select("C1",/C1 · Gauge clears/,"C1off");
   await select("boot",/C1 · Approach blocked/,"C1");
   await select("tool",/C1 · Approach blocked/,"C1seat");
   await select("tool",/C1 · Approach blocked/,"C1reach");
   await select("C2",/C2 · Gauge clears/);
   await panel.locator("[data-plane]").selectOption("purge");
   assert.equal(await count(),56);
   await panel.locator("[data-purge=roll]").click();
   assert.match(await panel.innerText(),/0.39 mm/);
   await panel.locator("[data-plane]").selectOption("preheat");
   assert.equal(await count(),56);
   await panel.locator("[data-plane]").selectOption("installed");
   assert.equal(await count(),2825);
   assert.deepEqual(errors,[]);
   await page.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
