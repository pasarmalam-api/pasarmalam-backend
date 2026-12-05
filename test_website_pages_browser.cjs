const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve('landing-site-v2'),out=path.resolve('../outputs/website-audit-20261205');
fs.mkdirSync(out,{recursive:true});
const product={id:101,seller_id:17,name:'Test hardware product with a long title',shop:'Test Shop',category:'Hardware',condition:'New',price_mode:'Fixed',price:50,stock:1000,weight_kg:.5,selling_mode:'retail',minimum_order:1,variants:['Standard'],images:['/pasarmalam-banner.png'],shop_open:true};
const user={id:17,role:'seller',name:'Test Seller',shop_name:'Test Shop',email:'seller@example.test',phone:'01123456789',address:'Test address, 63000 Cyberjaya, Selangor, Malaysia',store_type:'retail',shop_category:'Hardware',seller_status:'approved'};
const fixture={user,profile:user,categories:['Hardware','Phones','Food'],products:[product],product,cart:[],orders:[],returns:[],reviews:[],messages:[],campaigns:[],notifications:[],tickets:[],rates:[],wallet:[],summary:{},unread:0,is_open:true,shop_category:'Hardware',active_shop_id:17,limit:5,shops:[{...user,status:'active'}],branches:[{id:'',name:'Main shop',price:product.price,is_open:true,address:user.address}],online:{available:true,card:true}};
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const results=[];
 try{
  const context=await browser.newContext();
  await context.addInitScript(u=>{localStorage.setItem('pm_token','audit-local-only');localStorage.setItem('pm_user',JSON.stringify(u));localStorage.setItem('pasarmalam-lang','en');localStorage.setItem('pasarmalam-buyer-lang-version','20260903-ms-default');},user);
  await context.route('**/*',route=>{
   const req=route.request(),url=new URL(req.url());
   if(url.hostname==='audit.test'){
    let file=path.resolve(root,'.'+decodeURIComponent(url.pathname));
    if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
    if(!file.startsWith(root+path.sep)||!fs.existsSync(file))return route.fulfill({status:404,body:'Missing local asset'});
    const ext=path.extname(file);return route.fulfill({body:fs.readFileSync(file),contentType:({'.js':'text/javascript','.css':'text/css','.html':'text/html','.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml'})[ext]||'application/octet-stream'});
   }
   if(url.hostname!=='pasarmalam-backend.onrender.com')return route.abort();
   // This page audit never sends anything to the production service.
   return route.fulfill({json:req.method()==='GET'?fixture:{ok:true}});
  });
  const page=await context.newPage();page.setDefaultTimeout(6000);
  const files=['buyer','seller'].flatMap(folder=>fs.readdirSync(path.join(root,folder)).filter(f=>f.endsWith('.html')).map(f=>folder+'/'+f)).filter(file=>!process.env.AUDIT_PAGES||process.env.AUDIT_PAGES.split(',').includes(file));
  for(const width of [320,393,768,1440]){
   await page.setViewportSize({width,height:900});
   for(const file of files){
    const errors=[],missing=[];
    const onError=e=>errors.push(e.message);
    const onResponse=r=>{if(r.status()===404&&r.url().startsWith('http://audit.test/'))missing.push(r.url());};
    page.on('pageerror',onError);page.on('response',onResponse);
    try{
     await page.goto('http://audit.test/'+file+'?id=101&product_id=101&seller_id=17&order_id=201');
     await page.waitForTimeout(220);
     const metrics=await page.evaluate(()=>({
      overflow:document.documentElement.scrollWidth>innerWidth+1,
      width:innerWidth,documentWidth:document.documentElement.scrollWidth,
      empty:!document.body.innerText.trim(),
      replacementCharacters:document.body.innerText.includes('\ufffd'),
      brokenImages:Array.from(document.images).filter(i=>i.complete&&!i.naturalWidth&&i.getAttribute('src')).map(i=>i.getAttribute('src')),
      offscreenControls:Array.from(document.querySelectorAll('main button,main input,main select,main textarea')).filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.left< -1||r.right>innerWidth+1)&&!e.closest('.table-wrap,.seller-table-wrap,[hidden]');}).map(e=>({id:e.id,text:e.innerText?.slice(0,40)}))
     }));
     results.push({file,width,errors,missing,...metrics});
     if(metrics.overflow||errors.length||missing.length||metrics.replacementCharacters)console.log('FINDING '+JSON.stringify(results.at(-1)));
     if([320,768].includes(width)&&['buyer/index.html','buyer/product.html','buyer/checkout.html','buyer/become-seller.html','seller/register.html','seller/add-product.html'].includes(file))await page.screenshot({path:path.join(out,file.replace('/','-')+'-'+width+'.png'),fullPage:true});
    }catch(e){results.push({file,width,error:e.message});console.log('ERROR '+file+' '+e.message.slice(0,200));}
    finally{page.off('pageerror',onError);page.off('response',onResponse);}
    fs.writeFileSync(path.join(out,'page-results.json'),JSON.stringify(results,null,2));
   }
  }
  const failures=results.filter(r=>r.error||r.overflow||r.errors?.length||r.missing?.length||r.replacementCharacters||r.empty);
  console.log(JSON.stringify({pages:files.length,viewports:[320,393,768,1440],checks:results.length,failures:failures.length},null,2));
  assert.equal(failures.length,0,'See page-results.json for page failures');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
