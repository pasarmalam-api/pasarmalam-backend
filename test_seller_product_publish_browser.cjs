const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const {chromium}=require(require.resolve('playwright',{paths:['C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules']}));
const root=path.resolve('landing-site-v2');
const product={id:991,seller_id:990,name:'Sleeve anchor',category:'Hardware',price:0.175,stock:10000,condition:'New',price_mode:'Fixed',selling_mode:'bulk',minimum_order:200,weight_kg:0.0159,variants:[],images:[],description:'Minimum order: 1 box (200pcs).',storage_class:'unknown'};
const httpServer=http.createServer((req,res)=>{
  const file=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);return res.end();}
  res.setHeader('Content-Type',file.endsWith('.js')?'text/javascript':file.endsWith('.css')?'text/css':file.endsWith('.html')?'text/html':'image/jpeg');
  res.end(fs.readFileSync(file));
});
(async()=>{
  await new Promise(r=>httpServer.listen(0,'127.0.0.1',r));
  const origin='http://127.0.0.1:'+httpServer.address().port;
  const browser=await chromium.launch({channel:'msedge',headless:true});
  try{
    for(const lang of ['ms','zh','en'])for(const edit of [false,true]){
      const context=await browser.newContext();
      await context.addInitScript(lang=>{
        localStorage.setItem('pm_token','local-test-only');
        localStorage.setItem('pm_user',JSON.stringify({id:990,role:'seller',seller_status:'approved',store_type:'bulk',shop_category:'Hardware'}));
        localStorage.setItem('pasarmalam-lang',lang);
      },lang);
      const writes=[];
      await context.route('**/*',async route=>{
        const req=route.request(),url=new URL(req.url());
        if(url.origin===origin)return route.continue();
        if(url.origin!=='https://pasarmalam-backend.onrender.com')return route.abort();
        if(req.method()==='POST'||req.method()==='PUT'){
          assert.match(url.pathname,/^\/api\/products(?:\/991)?$/);
          const data=req.postDataJSON();writes.push(data);
          if(!['New','Used'].includes(data.condition)||!['Fixed','Negotiable'].includes(data.price_mode))return route.fulfill({status:400,json:{error:'Invalid condition'}});
          return route.fulfill({status:edit?200:201,json:{id:991,ok:true}});
        }
        let data={};
        if(url.pathname==='/api/seller/category')data={shop_category:'Hardware'};
        else if(url.pathname==='/api/seller/profile')data={user:{id:990,role:'seller',store_type:'bulk',seller_status:'approved'}};
        else if(url.pathname==='/api/products')data={products:[product]};
        else if(url.pathname==='/api/notifications')data={notifications:[]};
        else if(url.pathname.includes('shops'))data={active_shop_id:990,limit:10,shops:[{id:990,name:'Test shop',store_type:'bulk',shop_category:'Hardware',status:'active',seller_status:'approved'}]};
        return route.fulfill({json:data});
      });
      const page=await context.newPage();
      await page.goto(origin+'/seller/'+(edit?'edit-product.html?id=991':'add-product.html'));
      await page.evaluate(()=>PMShopCategory.ready);
      await page.waitForFunction(()=>document.documentElement.lang===localStorage.getItem('pasarmalam-lang'));
      if(edit)await page.waitForFunction(()=>document.querySelector('#name').value==='Sleeve anchor');
      else{
        await page.locator('#name').fill(product.name);
        await page.locator('#price').fill('0.175');
        await page.locator('#stock').fill('10000');
        await page.waitForFunction(()=>document.querySelector('#sellingMode').value==='bulk' && !document.querySelector('button[onclick="save()"]').disabled);
        await page.locator('#minimumOrder').fill('200');
        await page.locator('#weightUnit').selectOption('kg');
        await page.locator('#weight').fill('0.0159');
      }
      assert.equal(await page.locator('#condition').inputValue(),'New');
      assert.equal(await page.locator('#priceMode').inputValue(),'Fixed');
      await page.locator('button[onclick="save()"]').click();
      if(edit)await page.locator('#out').filter({hasText:'Product updated.'}).waitFor();
      else await page.waitForURL('**/product-published.html?selling_mode=bulk');
      assert.equal(writes.length,1);
      assert.equal(writes[0].condition,'New');assert.equal(writes[0].price_mode,'Fixed');
      assert.equal(writes[0].minimum_order,200);assert.equal(writes[0].weight_kg,0.0159);
      console.log(`PASS: ${lang} ${edit?'edit':'publish'} exact seller screenshot values, mocked API only`);
      await context.close();
    }
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>httpServer.close());
