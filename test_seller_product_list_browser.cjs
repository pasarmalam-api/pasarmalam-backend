const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve('landing-site-v2'),out=path.resolve('../outputs/website-audit-20261205');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  for(const width of [320,393,768,1440])for(const lang of ['ms','en','zh']){
   const context=await browser.newContext({viewport:{width,height:900}});
   await context.addInitScript(l=>{localStorage.setItem('pm_token','mock-only');localStorage.setItem('pm_user',JSON.stringify({id:17,role:'seller',shop_name:'Demo Test Shop 63000',store_type:'bulk'}));localStorage.setItem('pasarmalam-lang',l);},lang);
   await context.route('**/*',route=>{
    const url=new URL(route.request().url());
    if(url.hostname==='product-list.test'){
     const file=path.resolve(root,'.'+url.pathname);
     if(!file.startsWith(root+path.sep)||!fs.existsSync(file))return route.fulfill({status:404,body:''});
     return route.fulfill({body:fs.readFileSync(file),contentType:file.endsWith('.js')?'text/javascript':file.endsWith('.css')?'text/css':file.endsWith('.jpg')?'image/jpeg':'text/html'});
    }
    if(url.hostname!=='pasarmalam-backend.onrender.com')return route.abort();
    return route.fulfill({json:{products:[{id:101,seller_id:17,name:'New Home Test 123456 Hardware',category:'Hardware',price:0.175,stock:12345,condition:'New',price_mode:'Fixed',selling_mode:'bulk',minimum_order:200,shipping_type:'Standard Rider',variants:[],images:[]}],shops:[{id:17,name:'Demo Test Shop 63000',status:'active',store_type:'bulk'}],active_shop_id:17,categories:['Hardware'],notifications:[],user:{id:17,role:'seller',store_type:'bulk'},shop_category:'Hardware'}});
   });
   const page=await context.newPage();
   await page.goto('http://product-list.test/seller/products.html');
   await page.locator('#rows tr').waitFor();await page.waitForTimeout(200);
   const edit=page.locator('#rows button');const rect=await edit.boundingBox();
   assert(rect.x>=0&&rect.x+rect.width<=width+1,'Edit must fit screen at '+width+' '+lang);
   assert.match(await page.locator('#rows td').nth(2).innerText(),/12345/);
   assert.equal(await page.locator('#rows td').nth(1).innerText(),'RM0.175');
   assert.equal(await page.locator('#rows b').innerText(),'New Home Test 123456 Hardware');
   if(width===320&&lang==='en')await page.screenshot({path:path.join(out,'seller-products-fixed-320.png'),fullPage:true});
   await edit.click();await page.waitForURL('**/edit-product.html?id=101');
   await context.close();console.log('PASS product list '+width+'px '+lang+': edit reachable; product name and 12345 stock preserved');
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
