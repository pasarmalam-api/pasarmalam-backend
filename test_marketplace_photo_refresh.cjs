const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve('landing-site-v2');
const output=path.resolve('../outputs/marketplace-photo-refresh-20261213');
const server=http.createServer((req,res)=>{
  const file=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://test').pathname));
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404).end();return;}
  res.setHeader('Content-Type',({'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg'})[path.extname(file)]||'application/octet-stream');
  res.end(fs.readFileSync(file));
});
(async()=>{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  fs.mkdirSync(output,{recursive:true});
  const context=await browser.newContext();
  await context.route('https://pasarmalam-backend.onrender.com/**',route=>{
   if(route.request().method()!=='GET')throw new Error('Unexpected write during presentation test');
   const products=[{id:1,name:'iPhone XR 128GB - Refurbished',shop:'PM Phone Shop',seller_id:47,price:573,stock:20,category:'Phones',condition:'Used',price_mode:'Fixed',selling_mode:'retail',shipping_type:'Standard Rider',image_url:origin+'/buyer/media/marketplace-electronics.jpg'},
    {id:2,name:'Hardware screw - price per unit',shop:'Hardware Store',seller_id:48,price:0.02,stock:10000,category:'Hardware',condition:'New',price_mode:'Fixed',selling_mode:'bulk',minimum_order:1700,shipping_type:'Standard Rider',image_url:origin+'/buyer/media/marketplace-electronics.jpg'}];
   return route.fulfill({contentType:'application/json',body:JSON.stringify({products,shops:[],messages:[],notifications:[],rates:[],orders:[],returns:[],reviews:[]})});
  });
  const sizes=[['small',320,740],['android',393,873],['huawei',360,780],['iphone',390,844],['tablet',768,1024],['desktop',1440,1000],['landscape',844,390]];
  for(const kind of ['buyer','seller']){
   const page=await context.newPage();
   for(const [name,width,height] of sizes){
    await page.setViewportSize({width,height});
    await page.goto(origin+'/'+kind+'/index.html');
    await page.locator(kind==='buyer'?'.home-clean':'.seller-dashboard').waitFor();
    if(kind==='buyer')await page.locator('#products .card').first().waitFor();
    await page.waitForFunction(()=>[...document.querySelectorAll('.home-promo-products img,.home-promo-food,.seller-photo-banner img')].every(img=>img.complete&&img.naturalWidth>0));
    const geometry=await page.evaluate(()=>{
     const nav=document.querySelector('.buyer-navigation'),main=document.querySelector('main');
     return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,main:main.getBoundingClientRect().toJSON(),nav:nav?.getBoundingClientRect().toJSON(),image:[...document.querySelectorAll('.home-promo-products img,.home-promo-food,.seller-photo-banner img')].map(i=>({loaded:i.naturalWidth>0,src:i.getAttribute('src')}))};
    });
    assert.ok(geometry.scrollWidth<=width+1,kind+' horizontal overflow '+name);
    if(kind==='buyer'&&width<=1024)assert.ok(geometry.main.bottom<=geometry.nav.top+1,'Bottom navigation overlaps scroll area '+name);
    assert.ok(geometry.image.every(i=>i.loaded),'Photo failed to load');
    if(kind==='buyer'){
     assert.ok(await page.locator('#cats').evaluate(el=>el.scrollWidth>el.clientWidth),'All categories must be reachable by horizontal sliding at '+name);
     await page.locator('.home-category-step.next').click();
     await page.waitForFunction(()=>document.getElementById('cats').scrollLeft>0);
     await page.locator('.home-category-step.previous').click();
     await page.waitForFunction(()=>document.getElementById('cats').scrollLeft<2);
     assert.equal(geometry.image.length,1,'One approved panoramic artwork fills the banner');
     assert.equal(geometry.image[0].src,'media/approved-marketplace-banner.png');
     if(await page.locator('.home-approved-banner').isVisible()){
      const banner=await page.locator('.home-approved-banner').boundingBox();
      const cta=await page.locator('.home-explore').boundingBox();
      assert.ok(cta.y+cta.height<=banner.y+banner.height+1,'CTA clipped at '+name);
     }
    }
    await page.screenshot({path:path.join(output,kind+'-'+name+'.png'),fullPage:false});
    console.log('PASS',kind,name,width+'x'+height,'photos loaded; no document overflow');
   }
   await page.setViewportSize({width:393,height:873});
   await page.goto(origin+'/'+kind+'/index.html');
   if(kind==='buyer'){
    await page.locator('#homeLanguage').selectOption('en');
    await page.getByRole('link',{name:'Seller chat',exact:true}).waitFor();
    await page.locator('#homeLanguage').selectOption('zh');
    await page.getByRole('link',{name:'\u8054\u7cfb\u5356\u5bb6',exact:true}).waitFor();
    await page.locator('#homeLanguage').selectOption('ms');
    await page.locator('.home-explore').click();
    assert.ok(await page.locator('#products .card').first().isVisible());
    await page.locator('.home-account-toggle').click();
    assert.equal(await page.locator('#homeAccountDialog').evaluate(d=>d.open),true);
    await page.locator('.home-dialog-close').click();
    await page.locator('.home-visual-search').click();
    assert.match(page.url(),/photo-search\.html/);
   }else{
    await page.locator('.seller-photo-banner a').click();
    assert.match(page.url(),/add-product\.html/);
   }
   await page.close();
  }
  await context.close();
 }finally{await browser.close();await new Promise(resolve=>server.close(resolve));}
})().catch(error=>{console.error(error);server.close();process.exitCode=1;});
