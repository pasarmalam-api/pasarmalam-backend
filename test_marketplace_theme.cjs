const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve('landing-site-v2'),out=path.resolve('../outputs/buyer-theme-20261209');
const user={id:88,role:'buyer',name:'Test Buyer',email:'buyer@example.test',phone:'01127263752',address:'Cyberjaya 63000'};
const products=[{id:196,seller_id:47,name:'iPhone XR 128GB - Changed Casing - Refurbished - A-07',shop:'PasarMalam Phone Shop',price:573,stock:20,category:'Phones',condition:'Used',price_mode:'Fixed',images:['/buyer/pasarmalam-logo.png'],description:'Refurbished phone with changed casing.',shop_open:true},{id:108,seller_id:45,name:'6# X 1" DRYWALL SCREW ZINC PLATED 6#*1" HW024',shop:'EVERWELL HARDWARE',price:.02,stock:10000,category:'Hardware',condition:'New',selling_mode:'bulk',minimum_order_qty:1700,moq:1700,price_mode:'Fixed',images:['/buyer/pasarmalam-logo.png'],description:'Wholesale screws.',shop_open:true}];
const sizes=[[320,568],[360,740],[393,852],[412,915],[430,932],[768,1024],[852,393],[1440,900]];
const mime={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg'};
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const server=http.createServer((req,res)=>{const p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://local').pathname));if(!p.startsWith(root+path.sep)||!fs.existsSync(p)||fs.statSync(p).isDirectory()){res.writeHead(404);return res.end();}res.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream'});res.end(fs.readFileSync(p));});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({channel:'msedge',headless:true});const failures=[],errors=[],checks=[];
 try{
 const context=await browser.newContext();
 await context.addInitScript(u=>{localStorage.setItem('pm_token','test-only');localStorage.setItem('pm_user',JSON.stringify(u));localStorage.setItem('pasarmalam-lang','en');},user);
 await context.route('https://**/*',async route=>{
   const req=route.request(),url=new URL(req.url());
   if(url.hostname==='pasarmalam-backend.onrender.com')return route.fulfill({json:{ok:true,user,products,product:products[0],cart:[{...products[0],id:7,product_id:196,quantity:1}],orders:[{id:1,product_id:196,product_name:products[0].name,order_status:'delivered',payment_status:'paid',total:573}],notifications:[],unread:0,reviews:[],rates:[],messages:[],returns:[],wishlist:[{product_id:196}],items:[],vouchers:[],payments:[],tickets:[],branches:[],shops:[],sellers:[],addresses:[]}});
   return route.abort();
 });
 const pages=fs.readdirSync(path.join(root,'buyer')).filter(f=>f.endsWith('.html')&&(!process.env.PAGES||process.env.PAGES.split(',').includes(f)));
 for(const [width,height] of sizes.filter(s=>!process.env.WIDTHS||process.env.WIDTHS.split(',').includes(String(s[0])))){
 const page=await context.newPage();await page.setViewportSize({width,height});page.on('pageerror',e=>errors.push({width,url:page.url(),error:e.message}));
 for(const file of pages){
  await page.goto(base+'/buyer/'+file+'?id=196&product_id=196&seller_id=47&order_id=1');await page.waitForLoadState('networkidle');
  const issues=await page.evaluate(()=>{
   const bad=[],body=document.body,nav=document.querySelector('.buyer-navigation'),main=document.querySelector('body>main'),header=document.querySelector('body>header');
   const rect=e=>e.getBoundingClientRect(),visible=e=>rect(e).width&&rect(e).height&&getComputedStyle(e).visibility!=='hidden';
   if(!body.classList.contains('pm-marketplace'))bad.push('shared theme not initialized');
   if(document.documentElement.scrollWidth>innerWidth+1)bad.push('horizontal page overflow');
   if(nav&&innerWidth<=1024){if(rect(nav).bottom>innerHeight+1)bad.push('navigation below viewport');if(main&&rect(main).bottom>rect(nav).top+1)bad.push('main overlaps navigation');if(header&&rect(main).top<rect(header).bottom-1)bad.push('main overlaps header');if(rect(main).height<40)bad.push('main has no usable viewport');}
   for(const e of document.querySelectorAll('header button,header input,header select,header a,main button,main input,main select,main textarea,.buyer-navigation a')){
    if(!visible(e)||e.closest('dialog:not([open])'))continue;const r=rect(e),scroll=e.closest('#cats,.cats,.product-thumbnails');
    if(!scroll&&(r.left< -1||r.right>innerWidth+1))bad.push('control outside viewport: '+(e.id||e.textContent).slice(0,50));
    if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('clipped button '+(e.id||e.textContent).slice(0,50));
   }
   if(body.classList.contains('buyer-home')){
    const brand=document.querySelector('header .brand'),tools=document.querySelector('.home-header-tools'),search=document.querySelector('.home-search-row');
    if(rect(brand).right>rect(tools).left+1)bad.push('brand overlaps tools');if(rect(search).top<rect(brand).bottom-1)bad.push('search overlaps brand');
    if(getComputedStyle(document.querySelector('#products .price')).color!=='rgb(217, 56, 30)')bad.push('wrong price color');
    if([...document.querySelectorAll('.buyer-navigation a img')].length!==5)bad.push('missing nav icons');
   }
   return bad;
  });
  checks.push({file,width,height});if(issues.length)failures.push({file,width,height,issues});
  if(['index.html','product.html','checkout.html','profile.html','signup.html'].includes(file)&&[320,393,430,852].includes(width))await page.screenshot({path:path.join(out,file.replace('.html','')+'-'+width+'x'+height+'.png')});
 }
 await page.close();
 }
 // Verify new controls and language changes without creating production data.
 const p=await context.newPage();await p.setViewportSize({width:393,height:852});await p.goto(base+'/buyer/index.html');await p.waitForLoadState('networkidle');
 assert.equal(await p.locator('.home-visual-search').getAttribute('href'),'photo-search.html');assert.equal(await p.locator('.home-message').getAttribute('href'),'chat.html');
 await p.locator('.home-account-toggle').click();assert(await p.locator('#homeAccountDialog').isVisible());await p.locator('.home-dialog-close').click();
 for(const locale of ['ms','zh','en']){await p.selectOption('#homeLanguage',locale);await p.waitForTimeout(100);assert.equal(await p.locator('#homeLanguage').inputValue(),locale);assert.equal(await p.locator('html').getAttribute('lang'),locale);}
 await p.locator('.home-explore').click();assert((await p.locator('#products').boundingBox()).y<400);
 await p.setViewportSize({width:360,height:780});await p.goto(base+'/buyer/index.html');await p.waitForLoadState('networkidle');await p.selectOption('#homeLanguage','ms');
 const shortPhone=await p.evaluate(()=>{const nav=document.querySelector('.buyer-navigation').getBoundingClientRect().top;return [...document.querySelectorAll('#products .card')].slice(0,2).every(card=>card.querySelector('.name').getBoundingClientRect().bottom<=nav&&card.querySelector('.price').getBoundingClientRect().bottom<=nav)});
 assert(shortPhone,'Huawei first-row names and prices must fit above navigation');
 await p.close();
 const result={pages:pages.length,checks:checks.length,failures,errors};fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));assert.deepEqual(failures,[]);assert.deepEqual(errors,[]);
 }finally{await browser.close();await new Promise(r=>server.close(r));}
})().catch(e=>{console.error(e);process.exitCode=1;});
