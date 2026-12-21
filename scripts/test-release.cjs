const {chromium}=require("playwright-core"),assert=require("node:assert/strict");
const server=require("http-server").createServer({root:"dist",cache:-1});
server.listen(8365,"127.0.0.1");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",args:["--enable-unsafe-swiftshader"]});
 try{
  for(const width of [390,1350,1024]){
   const page=await browser.newPage({viewport:{width,height:width===390?844:850}});
   const errors=[];
   page.on("pageerror",e=>{console.error(e.message);errors.push(e.message);});
   page.on("response",r=>{if(r.status()>=400)errors.push(r.url());});
   page.setDefaultTimeout(90000);
   const panel=page.locator(".engine-panel");
   const view=width===390?"plug&pose=32":width===1350?"bolts&tool=old&bolt=3":"body&route=straight&pose=end";
   await page.goto("http://127.0.0.1:8365/?layer=release&inspect="+view+"#engine-timing");
   await page.waitForSelector('.engine-panel[data-throttle-pack="ready"][data-purge-pack="ready"][data-preheat-pack="ready"][data-release-pack="ready"]');
   const count=async()=>Number(await panel.getAttribute("data-visible-count"));
   const title=()=>panel.locator(".frame-info strong").innerText();
   const at=panel.getByLabel("Inspection position");
   const pick=async(name,expected,shot)=>{
     await panel.locator("[data-release="+name+"]").click();
     assert.match(await title(),expected);
     if(!shot)return;
     assert.equal(await panel.getByText("Checks",{exact:true}).getAttribute("href"),"./release-fit.json");
     assert.ok(await panel.evaluate(e=>e.scrollWidth<=e.clientWidth+2));
     await page.waitForTimeout(285);
     await page.screenshot({path:".work/release06/"+shot+width+".png"});
     console.log(width,shot,await count(),await title());
   };
   assert.match(await title(),width===390?/8°/:width===1350?/Blocked/:/53 mm/);
   await pick("boot",/Boot/,"boot");
   if(width===1024)await pick("switch",/180 mm/);
   else await pick("end",/180 mm/);
   await pick("switch",/29 mm/,"blocked");
   await pick("switch",/180 mm/,"raised");
   await pick("end",/0 mm/);
   await pick("plug",/Latch/,"plug");
   await pick("switch",/8°/);
   await pick("end",/18 mm/,"out");
   await pick("end",/0°/);
   await pick("pins",/BL/,"pins");
   await pick("switch",/BL/,"copper");
   for(const color of ["BW","YG","Or","LY","W","BL"])await pick("end",new RegExp(" · "+color+"$"));
   await pick("bolts",/LH|RH/);
   if(width===1350){await pick("gauge",/0 mm/);await pick("switch",/Lower LH/);await pick("switch",/Upper LH/);}
   await pick("gauge",/Blocked/,"boottool");
   await pick("gauge",/0 mm/);
   await pick("gauge",/0 mm/,"tool");
   for(let i=0;i<4;i++){
    await pick("end",/65 mm/,i===3?"bolt":null);
    await pick("switch",/0 mm/);
    if(i===1){
     await pick("gauge",/0 mm/);
     await pick("gauge",/Blocked/,"prior");
     assert.ok(await at.isDisabled());
     await pick("gauge",/0 mm/);
    }
   }
   await pick("body",/Throttle/,"body");
   await pick("end",/180 mm/,"lift");
   await pick("switch",/53 mm/,"contact");
   await at.fill("0");assert.match(await title(),/0 mm/);
   await panel.locator("[data-plane]").selectOption("preheat");
   assert.equal(await count(),56);
   await panel.locator("[data-plane]").selectOption("purge");
   assert.equal(await count(),56);
   await panel.locator("[data-plane]").selectOption("release");
   assert.match(await title(),/Boot/);
   await panel.locator("[data-plane]").selectOption("installed");
   assert.equal(await count(),2825);
   assert.deepEqual(errors,[]);
   await page.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
