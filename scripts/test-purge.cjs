const { chromium }=require("playwright-core"),assert=require("node:assert/strict");
const server=require("http-server").createServer({root:"dist",cache:-1});
server.listen(8359,"127.0.0.1");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",args:["--enable-unsafe-swiftshader"]});
 try{
  for(const width of [390,1350,1024]){
   const page=await browser.newPage({viewport:{width,height:width===390?844:850}});
   const errors=[];
   page.on("pageerror",e=>{console.log(e.message);errors.push(e.message);});
   page.on("response",r=>{if(r.status()>=400)errors.push(r.url());});
   page.setDefaultTimeout(60000);
   const panel=page.locator(".engine-panel");
   const view=width===390?"gap":width===1350?"A":"plug";
   await page.goto("http://127.0.0.1:8359/?layer=purge&purge="+view+"#engine-timing");
   await page.waitForSelector('.engine-panel[data-throttle-pack="ready"][data-purge-pack="ready"]');
   const count=async()=>Number(await panel.getAttribute("data-visible-count"));
   const select=async(name,expected)=>{
     await panel.locator("[data-purge="+name+"]").click();
     const title=await panel.locator(".frame-info strong").innerText();
     console.log(width,name,await count(),title);
     assert.match(title,expected);
     assert.equal(await panel.getByText("Checks",{exact:true}).getAttribute("href"),"./purge-fit.json");
     assert.ok(await panel.evaluate(e=>e.scrollWidth<=e.clientWidth+2));
     await page.waitForTimeout(330);
     await page.screenshot({path:".work/purge06/"+name+width+"-"+(await count())+"-"+title.slice(0,2).trim()+".png"});
   };
   assert.equal(await panel.locator("[data-purge="+view+"]").getAttribute("aria-pressed"),"true");
   await select("fit",/Manifold purge/);
   assert.equal(await count(),56);
   await select("A",/Evaporation/);
   await select("A",/Bolt access/);
   await select("B",/Intake/);
   await select("gap",/Nipple/);
   await select("gap",/Hose · 9.16 mm/);
   await select("roll",/0.39 mm/);
   await panel.locator("[data-purge-attach]").click();
   assert.match(await panel.innerText(),/1.33 mm/);
   await panel.locator("[data-roll-axis]").click();
   await panel.locator("[data-purge-roll]").fill("-3");
   assert.match(await panel.innerText(),/Old B · -3° · 1.33 mm/);
   await panel.locator("[data-purge-attach]").click();
   assert.match(await panel.innerText(),/Old B · -3°/);
   await select("plug",/Two-way/);
   await select("plug",/Contacts/);
   await panel.locator("[data-plane]").selectOption("headsHot");
   await panel.locator("[data-hot-mode=throttle]").click();
   assert.equal(await count(),25);
   await panel.locator("[data-air=ports]").click();
   assert.equal(await count(),4);
   await panel.locator("[data-plane]").selectOption("purge");
   assert.equal(await count(),56);
   await panel.locator("[data-plane]").selectOption("installed");
   assert.equal(await count(),2825);
   assert.deepEqual(errors,[]);
   await page.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
