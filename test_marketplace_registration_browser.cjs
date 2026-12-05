const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve('landing-site-v2');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  for(const lang of ['en','ms','zh'])for(const mode of ['retail','bulk','factory']){
   const context=await browser.newContext({viewport:{width:360,height:800}});
   await context.addInitScript(l=>localStorage.setItem('pasarmalam-lang',l),lang);
   let fail=true;const writes=[];
   await context.route('**/*',route=>{
    const req=route.request(),url=new URL(req.url());
    if(url.hostname==='registration.test'){
     const file=path.resolve(root,'.'+url.pathname);
     if(!file.startsWith(root+path.sep)||!fs.existsSync(file))return route.fulfill({status:404,body:''});
     return route.fulfill({body:fs.readFileSync(file),contentType:file.endsWith('.js')?'text/javascript':file.endsWith('.css')?'text/css':file.endsWith('.jpg')?'image/jpeg':'text/html'});
    }
    if(url.hostname!=='pasarmalam-backend.onrender.com')return route.abort();
    const body=req.method()==='POST'?req.postDataJSON():{};
    writes.push({path:url.pathname,body});
    if(url.pathname==='/api/otp/email/verify')return route.fulfill({json:{email_otp_token:'mock-verified-email'}});
    if(url.pathname==='/api/auth/signup')return route.fulfill({status:fail?503:201,json:fail?{error:'Temporary service failure'}:{ok:true}});
    return route.fulfill({json:{ok:true}});
   });
   const page=await context.newPage();page.setDefaultTimeout(7000);
   await page.goto('http://registration.test/seller/register.html');
   await page.locator('#storeType').waitFor();
   await page.locator('button[onclick="applySeller()"]').click();
   assert.equal(writes.filter(r=>r.path==='/api/auth/signup').length,0);
   assert.equal(await page.locator('#sellerName').getAttribute('aria-invalid'),'true');
   const fields={sellerName:'Audit Seller',sellerPhone:'01123456789',sellerEmail:'seller@example.test',sellerPassword:'Local-test-only-123',shopName:'Audit Shop',identityNumber:'LOCAL-TEST',sellerAddress:'Test office, 63000 Cyberjaya, Selangor',bankName:'Test Bank',bankAccountName:'Audit Seller',bankAccountNumber:'00000000'};
   for(const [id,value]of Object.entries(fields))await page.locator('#'+id).fill(value);
   await page.locator('#storeType').selectOption(mode);
   await page.locator('#shopCategory').selectOption('Hardware');
   await page.locator('#identityType').selectOption(mode==='retail'?'MyKad':'Passport');
   await page.locator('button[onclick="sendSellerOtp()"]').click();
   await page.waitForFunction(()=>!document.querySelector('button[onclick="verifySellerOtp()"]').disabled);
   await page.locator('#otp').fill('123456');
   await page.locator('button[onclick="verifySellerOtp()"]').click();
   await page.waitForFunction(()=>verifiedSellerEmail==='seller@example.test');
   await page.locator('button[onclick="applySeller()"]').click();
   await page.locator('#applyStatus').filter({hasText:'Temporary service failure'}).waitFor();
   assert.equal(await page.locator('#shopName').inputValue(),'Audit Shop');
   assert.equal(await page.locator('button[onclick="applySeller()"]').isEnabled(),true);
   fail=false;
   await page.locator('button[onclick="applySeller()"]').click();
   await page.waitForURL('**/thank-you.html');
   const submitted=writes.filter(r=>r.path==='/api/auth/signup');
   assert.equal(submitted.length,2);
   assert.equal(submitted[1].body.store_type,mode);
   assert.equal(submitted[1].body.identity_type,mode==='retail'?'MyKad':'Passport');
   assert.equal(submitted[1].body.shop_category,'Hardware');
   assert.equal(submitted[1].body.email_otp_token,'mock-verified-email');
   console.log('PASS '+lang+' '+mode+': required-field guidance, OTP, identity, failure retention, retry and confirmation; mocked requests only');
   await context.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
