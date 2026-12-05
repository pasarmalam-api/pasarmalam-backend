const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve('landing-site-v2');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  for(const width of [360,768])for(const mode of ['retail','bulk','factory']){
   const minimum={retail:1,bulk:10,factory:500}[mode];
   const product={id:101,seller_id:17,name:'Hardware pack',shop:'Audit Shop',category:'Hardware',condition:'New',price_mode:'Fixed',price:2,stock:1000,weight_kg:.1,selling_mode:mode,minimum_order:minimum,variants:[],images:[]};
   const context=await browser.newContext({viewport:{width,height:900}});
   await context.addInitScript(()=>{localStorage.setItem('pm_token','mock-buyer-only');localStorage.setItem('pm_user',JSON.stringify({id:88,role:'buyer',name:'Audit Buyer',phone:'01123456789',email:'buyer@example.test',address:'Office, 63000 Cyberjaya, Selangor, Malaysia'}));localStorage.setItem('pasarmalam-lang','en');localStorage.setItem('pasarmalam-buyer-lang-version','20260903-ms-default');});
   const writes=[];
   await context.route('**/*',route=>{
    const req=route.request(),url=new URL(req.url());
    if(url.hostname==='checkout.test'){
     const file=path.resolve(root,'.'+url.pathname);
     if(!file.startsWith(root+path.sep)||!fs.existsSync(file))return route.fulfill({status:404,body:''});
     return route.fulfill({body:fs.readFileSync(file),contentType:file.endsWith('.js')?'text/javascript':file.endsWith('.css')?'text/css':file.endsWith('.png')?'image/png':'text/html'});
    }
    if(url.hostname!=='pasarmalam-backend.onrender.com')return route.abort();
    const endpoint=url.pathname;
    if(req.method()==='POST')writes.push({path:endpoint,body:req.postDataJSON()});
    if(endpoint==='/api/products')return route.fulfill({json:{products:[product]}});
    if(endpoint==='/api/payments/options')return route.fulfill({json:{online:{available:true,card:true}}});
    if(endpoint==='/api/profile')return route.fulfill({json:{user:{address:'Office, 63000 Cyberjaya, Selangor, Malaysia'}}});
    if(endpoint==='/api/product/branches')return route.fulfill({json:{branches:[{id:'',name:'Main shop',price:product.price,is_open:true,address:'Seller pickup address'}]}});
    if(endpoint==='/api/delivery/quotation')return route.fulfill({json:{offers:[{quote_id:'audit-quote',fee:6.99,service_name:'Audit Courier',expires_at:Math.floor(Date.now()/1000)+300}]}});
    if(endpoint==='/api/payments/billplz/create')return route.fulfill({json:{message:'Mock gateway reached; no payment created'}});
    if(endpoint==='/api/checkout')return route.fulfill({json:{id:999,total:minimum*2+6.99,payment_reference:'AUDIT-NOT-FOR-PAYMENT'}});
    if(endpoint==='/api/payments/bank-transfer')return route.fulfill({json:{order:{id:999,total:minimum*2+6.99,payment_status:'unpaid',payment_reference:'AUDIT-NOT-FOR-PAYMENT'},bank:{name:'Public Bank Berhad',account_name:'TANITOOLUWA VENTURES',account_number:'TEST-ONLY'}}});
    return route.fulfill({json:{cart:[],notifications:[],campaigns:[],messages:[]}});
   });
   const page=await context.newPage();page.setDefaultTimeout(9000);
   await page.goto('http://checkout.test/buyer/checkout.html?product_id=101&quantity='+minimum);
   await page.locator('#parcelService').waitFor().catch(async e=>{console.log(JSON.stringify({writes,state:await page.evaluate(()=>({summary:document.querySelector('#summary').innerText,status:document.querySelector('#deliveryStatus').innerText,result:document.querySelector('#result').innerText,address:document.querySelector('#address').value,phone:document.querySelector('#buyerPhone').value,shipping:document.querySelector('#shipping').value}))}));throw e;});
   await page.waitForFunction(()=>!document.getElementById('pay').disabled);
   assert.equal(await page.evaluate(()=>pmDeliveryFee()),6.99);
   assert.equal(await page.locator('#addressEditor').isVisible(),false);
   assert.match(await page.locator('#summary').innerText(),new RegExp((minimum*2+6.99).toFixed(2).replace('.','\\.')));
   assert.equal(await page.locator('#payment').inputValue(),mode==='retail'?'Billplz':'Bank Transfer');
   if(mode==='retail')assert.match(await page.locator('#payment option[value="Billplz"]').textContent(),/FPX.*Visa.*Mastercard/);
   else assert.equal(await page.locator('#payment option[value="Billplz"]').evaluate(o=>o.disabled),true,JSON.stringify(await page.locator('#payment option').evaluateAll(options=>options.map(o=>({value:o.value,disabled:o.disabled})))));
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
   await page.locator('#pay').click();
   if(mode==='retail')await page.getByText('Mock gateway reached; no payment created',{exact:true}).waitFor();
   else await page.waitForURL('**/bank-transfer.html?id=999');
   const payment=writes.filter(r=>['/api/checkout','/api/payments/billplz/create'].includes(r.path));
   assert.equal(payment.length,1);
   assert.equal(payment[0].body.quantity,minimum);
   assert.equal(payment[0].body.quote_id,'audit-quote');
   assert.equal(payment[0].body.buyer_phone,'01123456789');
   assert.equal(payment[0].body.payment_method,mode==='retail'?'Billplz':'Bank Transfer');
   assert.equal('logistics_fee' in payment[0].body,false,'Server quote controls delivery price');
   if(mode!=='retail')assert(!writes.some(r=>r.path==='/api/payments/billplz/create'));
   console.log('PASS '+width+'px '+mode+': delivery included, MOQ, phone/address, payment routing and safe gateway handoff; mock services only');
   await context.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
