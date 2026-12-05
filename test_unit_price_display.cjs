const assert=require('node:assert/strict');
const fs=require('node:fs');
const {unitPrice}=require('./landing-site-v2/selling-types.js');
for(const [value,expected]of [[.175,'RM0.175'],[.005,'RM0.005'],[90,'RM90.00'],[4.6,'RM4.60'],[12345.25,'RM12,345.25']])assert.equal(unitPrice(value),expected);
for(const file of ['buyer/index.html','buyer/product.html','buyer/seller-store.html','buyer/catalogue-search.js','seller/products.html'])assert.match(fs.readFileSync('landing-site-v2/'+file,'utf8'),/PMSelling\.unitPrice\(p\.price\)/);
assert.match(fs.readFileSync('landing-site-v2/buyer/checkout.html','utf8'),/toFixed\(2\)/,'Order totals still use two decimal places');
console.log('PASS unit prices preserve fractional-sen precision; checkout totals remain two decimals');
