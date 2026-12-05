const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const source = fs.readFileSync('landing-site-v2/seller/badges.js', 'utf8');
const start = source.indexOf('  function applyLanguage(){');
const end = source.indexOf('  function setupLanguage(){', start);
assert.ok(start > 0 && end > start);
const dictionaries = {en:{},ms:{New:'Baharu',Used:'Terpakai',Fixed:'Tetap',Negotiable:'Boleh runding','Standard Rider':'Lalamove Biasa'},zh:{New:'\u65b0\u54c1',Used:'\u4e8c\u624b',Fixed:'\u56fa\u5b9a\u4ef7'}};
const lookup = {};
for (const dict of Object.values(dictionaries)) for (const [key,value] of Object.entries(dict)) lookup[value] = key;
for (const key of Object.keys(dictionaries.ms)) lookup[key] = key;

function option(label, value) {
  let attribute = value;
  const node = {nodeValue:label, parentElement:{tagName:'OPTION',closest:()=>null}};
  return {node, get value(){return attribute === undefined ? node.nodeValue : attribute;},
    get explicit(){return attribute !== undefined;}, setAttribute(key,value){assert.equal(key,'value');attribute=value;}};
}

function scenario(options, languages) {
  let lang;
  const context = {
    window:{}, dictionary:dictionaries, currentLang:()=>lang, sourceMap:()=>lookup, labels:{},
    NodeFilter:{SHOW_TEXT:4,FILTER_ACCEPT:1,FILTER_REJECT:2},
    translateText:(text, language)=>(dictionaries[language][lookup[text]||text] || lookup[text] || text),
    document:{documentElement:{},body:{},querySelectorAll(selector){
      if(selector==='select option:not([value])')return options.filter(o=>!o.explicit);
      return [];
    },createTreeWalker(){let i=-1;return {nextNode(){i++;return i<options.length;},get currentNode(){return options[i].node;}};}},
  };
  vm.createContext(context);
  vm.runInContext(source.slice(start,end),context);
  for (lang of languages) context.applyLanguage();
}

for (const page of ['add-product.html','edit-product.html']) {
  const html=fs.readFileSync('landing-site-v2/seller/'+page,'utf8');
  for(const id of ['condition','priceMode']) {
    const select=html.match(new RegExp('<select[^>]*id="'+id+'"[^>]*>([\\s\\S]*?)</select>'));
    assert.ok(select,`${page}: ${id}`);
    const options=[...select[1].matchAll(/<option(?: value="([^"]*)")?>([^<]+)<\/option>/g)].map(m=>option(m[2],m[1]));
    const expected=options.map(o=>o.value);
    scenario(options,['ms']);
    assert.deepEqual(options.map(o=>o.value),expected,`${page}: translated POST/PUT values`);
    scenario(options,['zh','en','ms','en']);
    assert.deepEqual(options.map(o=>o.value),expected,`${page}: language switching`);
  }
}
const cached=[option('Baharu'),option('Tetap'),option('Lalamove Biasa'),option('Bulk / Wholesale','bulk'),option('Choose','')];
scenario(cached,['ms','en','zh']);
assert.deepEqual(cached.map(o=>o.value),['New','Fixed','Standard Rider','bulk','']);
const dynamic=option('Used');
scenario([dynamic],['ms']);
assert.equal(dynamic.node.nodeValue,'Terpakai');
assert.equal(dynamic.value,'Used');
new vm.Script(source);
console.log('PASS: add/edit condition and price values survive Malay/Chinese/English labels; cached translated, explicit, empty and dynamic values are preserved.');
