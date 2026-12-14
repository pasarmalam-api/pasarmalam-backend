const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

async function check(path, defaultCategory) {
  const events = {};
  const select = {
    value: '', disabled: true, options: [], attributes: {},
    replaceChildren(...options) { this.options = options; },
    setAttribute(key, value) { this.attributes[key] = value; }
  };
  const status = {textContent: ''}, retry = {hidden: true};
  const area = {querySelector: key => key === '[role=status]' ? status : key === '[data-category-retry]' ? retry : null};
  const context = {
    location: {pathname: path},
    localStorage: {getItem: key => key === 'pasarmalam-lang' ? 'en' : 'test-token'},
    document: {
      addEventListener: (name, fn) => { events[name] = fn; },
      getElementById: id => id === 'category' ? select : area,
      querySelectorAll: () => []
    },
    Option: function(text, value) { this.textContent = text; this.value = value; },
    AbortController, setTimeout, clearTimeout,
    fetch: async () => ({ok: true, json: async () => ({shop_category: defaultCategory})}),
    window: {addEventListener() {}}
  };
  vm.runInNewContext(fs.readFileSync('landing-site-v2/seller/shop-category.js', 'utf8'), context);
  events.DOMContentLoaded();
  await context.window.PMShopCategory.ready;
  assert.equal(select.disabled, false);
  assert.equal(select.options.length, 16);
  select.value = 'Electronics';
  assert.equal(await context.window.PMShopCategory.require(), 'Electronics');
  select.value = 'Phones';
  assert.equal(await context.window.PMShopCategory.require(), 'Phones');
  select.value = 'Invalid';
  await assert.rejects(context.window.PMShopCategory.require());
}

(async () => {
  for (const category of ['Phones', 'Groceries', 'Hardware', 'Food', 'Clothes']) {
    await check('/seller/add-product.html', category);
    await check('/seller/edit-product.html', category);
  }
  const editor = fs.readFileSync('landing-site-v2/seller/edit-product.html', 'utf8');
  assert.ok(editor.includes('await PMShopCategory.ready;category.value=p.category;'));
  console.log('PASS: all categories enabled across five shop defaults; add/edit selection and invalid-category validation.');
})().catch(error => { console.error(error); process.exitCode = 1; });
