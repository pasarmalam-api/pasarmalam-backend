const fs=require('node:fs'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  for(const kind of ['buyer','seller']){
   const context=await browser.newContext();
   await context.route('**/*',r=>r.fulfill({contentType:'text/html',body:'<html><head></head><body><aside><a class="brand">PasarMalam</a></aside><header></header><main><p id="reference">Reference 1234567890, postcode 63000</p><p id="stock">Stock 10000</p><h2 translate="no" id="productName">New Home Test 123456</h2><input id="address" value="Test Shop 63000"><select id="condition"><option>New</option><option>Used</option></select><select id="price"><option>Fixed</option><option>Negotiable</option></select><select id="explicit"><option value="">Choose</option><option value="Passport">Passport</option></select></main></body></html>'}));
   const page=await context.newPage();
   await page.goto('http://language-safety.test/'+kind+'/index.html');
   await page.evaluate(()=>{localStorage.setItem('pasarmalam-lang','en');localStorage.setItem('pasarmalam-buyer-lang-version','20260903-ms-default');});
   await page.addScriptTag({content:fs.readFileSync('landing-site-v2/'+kind+'/badges.js','utf8')});
   const toggle=page.locator(kind==='buyer'?'.buyer-lang-toggle':'.seller-lang-toggle');
   await toggle.waitFor();
   for(const lang of ['zh','ms','en','zh','ms','en']){
    await toggle.click();await page.waitForFunction(l=>document.documentElement.lang===l,lang);
    assert.equal(await page.locator('#condition').inputValue(),'New');
    assert.equal(await page.locator('#price').inputValue(),'Fixed');
    assert.equal(await page.locator('#explicit').inputValue(),'');
    assert.equal(await page.locator('#productName').innerText(),'New Home Test 123456');
    assert.equal(await page.locator('#reference').innerText(),'Reference 1234567890, postcode 63000');
    assert.match(await page.locator('#stock').innerText(),/10000/);
    assert.equal(await page.locator('#address').inputValue(),'Test Shop 63000');
   }
   await context.close();console.log('PASS '+kind+': six language switches preserve submitted values, stock, references, postcodes and seller-authored names');
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
