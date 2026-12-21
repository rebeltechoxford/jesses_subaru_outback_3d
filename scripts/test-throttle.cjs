const { chromium } = require("playwright-core"),assert=require("node:assert/strict");
const server=require("http-server").createServer({root:"dist",cache:-1});
server.listen(8358,"127.0.0.1");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",args:["--enable-unsafe-swiftshader"]});
 try {
  for(const width of [390,1350,1024]){
   const page=await browser.newPage({viewport:{width,height:width===390?844:840}});
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   page.on("response",r=>{if(r.status()>=400)errors.push(r.url())});
   page.setDefaultTimeout(60000);
   const panel=page.locator(".engine-panel");
   const view=width===390?"ports":width===1024?"shaft":"assembly";
   await page.goto("http://127.0.0.1:8358/?layer=headsHot&headView=throttle&air="+view+"&plate=35#engine-timing");
   await page.waitForSelector('.engine-panel[data-throttle-pack="ready"]');
   await page.waitForSelector('.engine-panel[data-hot-pack="ready"]');
   const count=async n=>assert.equal(Number(await panel.getAttribute("data-visible-count")),n);
   const check=async(name,n)=>{
     await count(n);
     assert.ok(await panel.evaluate(e=>e.scrollWidth<=e.clientWidth+2));
     await page.waitForTimeout(350);
     await page.screenshot({path:".work/preheat06/"+name+width+".png"});
   };
   const tap=n=>panel.locator('[data-air="'+n+'"]').click();
   if(view!=="assembly"){
     await count(view==="ports"?4:6);
     await tap(view);
   }
   await check("full",25);
   await tap("shaft");
   await panel.locator("[data-plate]").fill("80");
   assert.match(await panel.innerText(),/80°/);
   await check("shaft",6);
   await tap("ports");
   await check("ports",4);
   await tap("installed");
   await check("installed",14);
   await panel.locator("[data-hot-mode=sender]").click();
   await count(27);
   await panel.locator("[data-plane]").selectOption("installed");
   await count(2825);
   assert.deepEqual(errors,[]);
   console.log("Throttle passed",width);
   await page.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
