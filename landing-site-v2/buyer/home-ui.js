(function () {
  function init() {
    if (!document.body.classList.contains('buyer-home') || document.body.classList.contains('home-clean')) return;
    const bar = document.querySelector('header .bar');
    const account = document.querySelector('.buyer-account-bar');
    const nav = document.querySelector('.buyer-navigation');
    const language = document.getElementById('langToggle');
    const cart = document.getElementById('cartButton');
    const search = document.getElementById('searchForm');
    if (!bar || !account || !nav || !language || !cart || !search) return;
    const strings = {
      ms: {account:'Akaun Saya', close:'Tutup', language:'Bahasa', search:'Cari produk', nav:['Laman Utama','Kategori','Chat','Pesanan','Saya'], bulk:'Borong', factory:'Kilang Terus', minimum:'Min.', units:'unit', perUnit:'Harga seunit', factoryPhoto:'Jualan Kilang'},
      en: {account:'My Account', close:'Close', language:'Language', search:'Search products', nav:['Home','Categories','Chat','Orders','Me'], bulk:'Wholesale', factory:'Factory Direct', minimum:'MOQ', units:'units', perUnit:'Price per unit', factoryPhoto:'Factory Sales'},
      zh: {account:'我的账户', close:'关闭', language:'语言', search:'搜索商品', nav:['首页','分类','聊天','订单','我'], bulk:'批发', factory:'工厂直供', minimum:'起订量', units:'件', perUnit:'单件价格', factoryPhoto:'工厂直销'}
    };
    const locale = () => localStorage.getItem('pasarmalam-lang') || 'ms';
    const labels = () => strings[locale()] || strings.ms;
    const marketplaceLabels = {
      ms: {heading:'Pilihan untuk anda', promo:'Beli terus dari penjual.', types:'Runcit \u00b7 Borong \u00b7 Kilang', save:'Simpan produk', add:'Tambah ke troli', sold:'terjual', filter:'Jenis pesanan'},
      en: {heading:'Discover for you', promo:'Shop your way.', types:'Retail \u00b7 Wholesale \u00b7 Factory', save:'Save product', add:'Add to cart', sold:'sold', filter:'Order type'},
      zh: {heading:'\u4e3a\u4f60\u7cbe\u9009', promo:'\u4ece\u5546\u5bb6\u5230\u60a8\u624b\u4e2d', types:'\u96f6\u552e\u3001\u6279\u53d1\u4e0e\u5de5\u5382\u76f4\u9500', save:'\u6536\u85cf\u5546\u54c1', add:'\u52a0\u5165\u8d2d\u7269\u8f66', sold:'\u5df2\u552e', filter:'\u8ba2\u5355\u7c7b\u578b'}
    };
    const marketplaceText = () => marketplaceLabels[locale()] || marketplaceLabels.ms;
    const icon = name => {
      const img = document.createElement('img');
      img.src = 'icons/' + name + '.svg'; img.alt = ''; img.width = 20; img.height = 20;
      return img;
    };
    const tools = document.createElement('div'); tools.className = 'home-header-tools';
    const select = document.createElement('select'); select.id = 'homeLanguage';
    for (const [value, text] of [['ms','BM'],['en','EN'],['zh','中文']]) select.add(new Option(text, value));
    select.onchange = () => {
      const next = select.value;
      for (let i = 0; i < 3 && locale() !== next; i++) language.click();
      syncLabels();
    };
    const toggle = document.createElement('button'); toggle.type = 'button'; toggle.className = 'home-account-toggle';
    toggle.setAttribute('aria-haspopup','dialog'); toggle.setAttribute('aria-controls','homeAccountDialog');
    toggle.setAttribute('aria-expanded','false'); toggle.append(icon('user-round'));
    tools.append(select, toggle, cart); bar.append(tools);

    const dialog = document.createElement('dialog'); dialog.id = 'homeAccountDialog'; dialog.className = 'home-account-dialog';
    dialog.setAttribute('aria-labelledby','homeAccountTitle');
    const dialogHead = document.createElement('div'); dialogHead.className = 'home-dialog-heading';
    const title = document.createElement('h2'); title.id = 'homeAccountTitle';
    const close = document.createElement('button'); close.type = 'button'; close.className = 'home-dialog-close'; close.append(icon('x'));
    close.onclick = () => dialog.close(); dialogHead.append(title, close);
    const legacyTools = language.parentElement;
    const searchRow = document.createElement('div'); searchRow.className = 'home-search-row';
    search.parentElement.before(searchRow); searchRow.append(search);
    const scan=document.createElement('a');scan.className='home-visual-search';scan.href='photo-search.html';scan.append(icon('scan-line'));search.append(scan);
    const message=document.createElement('a');message.className='home-message';message.href='chat.html';message.append(icon('message-circle'));searchRow.append(message);
    dialog.append(dialogHead, account, language);
    const orders = document.getElementById('ordersButton'); if (orders) dialog.append(orders);
    if (!legacyTools.children.length) legacyTools.remove();
    document.body.append(dialog);
    toggle.onclick = () => { dialog.showModal(); toggle.setAttribute('aria-expanded','true'); };
    dialog.addEventListener('close', () => { toggle.setAttribute('aria-expanded','false'); toggle.focus(); });
    dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });

    const filter = document.getElementById('sellingFilter');
    const filterRow = filter?.closest('.head'), headingRow = filterRow?.nextElementSibling;
    if (headingRow?.querySelector('h3')) {
      headingRow.classList.add('home-product-heading'); headingRow.append(filter.closest('label')); filterRow.remove();
    }
    const categorySection = document.getElementById('cats')?.closest('section');
    categorySection?.classList.add('home-category-strip');
    const categoryList=document.getElementById('cats');
    const categoryTrack=document.createElement('div');categoryTrack.className='home-category-track';
    const categoryPrevious=document.createElement('button'),categoryNext=document.createElement('button');
    categoryPrevious.type=categoryNext.type='button';
    categoryPrevious.className='home-category-step previous';categoryNext.className='home-category-step next';
    categoryPrevious.append(icon('arrow-right'));categoryNext.append(icon('arrow-right'));
    categoryList.before(categoryTrack);categoryTrack.append(categoryPrevious,categoryList,categoryNext);
    function updateCategoryScroll(){
      categoryPrevious.disabled=categoryList.scrollLeft<=1;
      categoryNext.disabled=categoryList.scrollLeft+categoryList.clientWidth>=categoryList.scrollWidth-1;
    }
    function slideCategories(direction){
      categoryList.scrollBy({left:direction*categoryList.clientWidth*.8,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
    }
    categoryPrevious.onclick=()=>slideCategories(-1);categoryNext.onclick=()=>slideCategories(1);
    categoryList.addEventListener('scroll',updateCategoryScroll,{passive:true});
    window.addEventListener('resize',updateCategoryScroll);
    const categoryIcons = {'All':'layout-grid','Phones':'smartphone','Chargers':'cable','Electronics':'headphones','Car Parts':'car','Hardware':'wrench','Stationery':'notebook-pen','Fashion':'shirt','Food':'shopping-basket','Street Food':'utensils'};
    function decorateCategories() {
      document.querySelectorAll('#cats .cat').forEach(button => {
        const name = categoryIcons[button.dataset.category] || 'package';
        button.dataset.icon = name;
        button.style.setProperty('--category-icon', `url("icons/${name}.svg")`);
        button.title = button.textContent;
      });
      requestAnimationFrame(updateCategoryScroll);
    }
    const hero = document.querySelector('main .hero');
    const promo = document.createElement('div'); promo.className = 'home-market-promo home-approved-banner';
    const promoCopy = document.createElement('div'); promoCopy.className = 'home-promo-copy';
    promoCopy.dataset.homeLocalized = 'true';
    const promoTitle = document.createElement('h2');
    const promoText = document.createElement('p');
    const promoPhotos = document.createElement('div'); promoPhotos.className = 'home-promo-products';
    const explore=document.createElement('a');explore.className='home-explore';explore.href='#products';explore.append(document.createElement('span'),icon('arrow-right'));
    explore.onclick=event=>{event.preventDefault();document.getElementById('products')?.scrollIntoView({block:'start'});};
    promoCopy.append(promoTitle, promoText, explore); promo.append(promoCopy, promoPhotos); hero?.append(promo);
    const shortcuts = document.createElement('nav'); shortcuts.className = 'home-shortcuts';
    const shortcutItems = [
      ['vouchers.html','receipt-text',['Voucher','Vouchers','\u4f18\u60e0\u5238']],
      ['shipping.html','package',['Penghantaran','Delivery','\u914d\u9001']],
      ['wishlist.html','heart',['Senarai hajat','Wishlist','\u5fc3\u613f\u5355']],
      ['chat.html','message-circle',['Chat penjual','Seller chat','\u8054\u7cfb\u5356\u5bb6']],
      ['returns.html','receipt-text',['Pulangan','Returns','\u9000\u8d27']]
    ];
    shortcutItems.forEach(([href,name]) => {
      const link=document.createElement('a');link.href=href;
      link.append(icon(name),document.createElement('span'));shortcuts.append(link);
    });
    hero?.after(shortcuts);
    function decoratePromo() {
      if (promoPhotos.children.length) return;
      const image=document.createElement('img');image.src='media/approved-marketplace-banner.png';
      image.alt='';image.width=2172;image.height=724;image.fetchPriority='high';
      promoPhotos.append(image);
    }
    const navIcons = ['house','layout-grid','message-circle','receipt-text','user-round'];
    function decorateNav() {
      [...nav.querySelectorAll('a')].forEach((link, index) => {
        if (!link.querySelector('img')) {
          const text = document.createElement('span'); text.textContent = link.textContent;
          const badges = [...link.querySelectorAll('.pm-badge')];
          link.replaceChildren(icon(navIcons[index] || 'house'), text, ...badges);
        }
        const label = labels().nav[index];
        if (label && link.querySelector('span').textContent !== label) link.querySelector('span').textContent = label;
      });
    }
    function decorateProducts() {
      const empty = document.querySelector('#products>.panel .muted');
      if (empty) {
        empty.dataset.homeLocalized = 'true';
        const emptyWords = {ms:'Tiada produk untuk pilihan ini.',en:'No products match this selection.',zh:'\u6682\u65e0\u7b26\u5408\u6b64\u7b5b\u9009\u6761\u4ef6\u7684\u5546\u54c1\u3002'};
        const nextEmpty = emptyWords[locale()] || emptyWords.ms;
        if (empty.textContent !== nextEmpty) empty.textContent = nextEmpty;
      }
      document.querySelectorAll('#products .card').forEach(card => {
        const photo = card.querySelector('.photo'), name = card.querySelector('.name');
        if (photo && name && !name.querySelector('a')) {
          const link = document.createElement('a'); link.href = photo.getAttribute('href'); link.textContent = name.textContent;
          name.replaceChildren(link);
        }
        for (const [selector, label] of [['.buy', marketplaceText().add],['.heart',marketplaceText().save]]) {
          const button = card.querySelector(selector);
          if (button) { button.title = label; button.setAttribute('aria-label', `${label}: ${name?.textContent || ''}`); }
        }
        const sold = card.querySelector('.price .muted');
        const status = card.querySelector('.pm-shop-status');
        if (status) {
          status.dataset.homeLocalized = 'true';
          const statusWords = {ms:['Kedai dibuka','Kedai ditutup'],en:['Shop open','Shop closed'],zh:['\u8425\u4e1a\u4e2d','\u5df2\u6253\u70ca']};
          const nextStatus = (statusWords[locale()] || statusWords.ms)[card.querySelector('.buy')?.disabled ? 1 : 0];
          if (status.textContent !== nextStatus) status.textContent = nextStatus;
        }
        if (sold) {
          sold.dataset.homeLocalized = 'true';
          const quantity = sold.textContent.match(/\d+/)?.[0];
          sold.dataset.homeSold = quantity || '0';
          const next = quantity == null ? '' : `${quantity} ${marketplaceText().sold}`;
          if (sold.textContent !== next) sold.textContent = next;
        }
      });
      document.querySelectorAll('#products .selling-type').forEach(badge => {
        const match = badge.textContent.match(/\bMOQ\s+(\d+)/i);
        if (!badge.dataset.homeMinimum && match) {
          badge.dataset.homeMinimum = match[1];
          badge.dataset.homeMode = /factory|kilang|工厂/i.test(badge.textContent) ? 'factory' : 'bulk';
        }
        if (!badge.dataset.homeMinimum) return;
        const text = `${labels()[badge.dataset.homeMode]} · ${labels().minimum} ${badge.dataset.homeMinimum} ${labels().units} · ${labels().perUnit}`;
        if (badge.textContent !== text) badge.textContent = text;
      });
      document.querySelectorAll('#products .factory-photo-label').forEach(badge => {
        if (badge.textContent !== labels().factoryPhoto) badge.textContent = labels().factoryPhoto;
      });
      decoratePromo();
    }
    function syncCart() {
      const text = cart.textContent.trim(); cart.dataset.count = (text.match(/\d+\s*$/) || ['0'])[0].trim();
      cart.setAttribute('aria-label', text); cart.title = text;
    }
    const searchButton = document.getElementById('searchButton');
    function syncSearch() { searchButton.setAttribute('aria-label', labels().search); searchButton.title = labels().search; }
    function syncLabels() {
      select.value = locale(); select.setAttribute('aria-label', labels().language); select.title = labels().language;
      toggle.setAttribute('aria-label', labels().account); toggle.title = labels().account;
      if (title.textContent !== labels().account) title.textContent = labels().account;
      close.setAttribute('aria-label', labels().close); close.title = labels().close;
      document.getElementById('search').placeholder = labels().search;
      const extras={ms:['Cari produk, jenama, borong...','Carian foto','Chat','Terokai'],en:['Search products, brands, wholesale...','Search by photo','Chat','Explore Now'],zh:['\u641c\u7d22\u5546\u54c1\u3001\u54c1\u724c\u3001\u6279\u53d1...','\u56fe\u7247\u641c\u7d22','\u804a\u5929','\u7acb\u5373\u9009\u8d2d']};
      const extra=extras[locale()]||extras.ms;
      document.getElementById('search').placeholder=extra[0];
      scan.title=extra[1];scan.setAttribute('aria-label',extra[1]);message.title=extra[2];message.setAttribute('aria-label',extra[2]);explore.querySelector('span').textContent=extra[3];
      promoTitle.textContent = marketplaceText().promo; promoText.textContent = marketplaceText().types;
      shortcuts.dataset.homeLocalized='true';
      const languageIndex={ms:0,en:1,zh:2}[locale()] ?? 0;
      [...shortcuts.children].forEach((link,index)=>{link.querySelector('span').textContent=shortcutItems[index][2][languageIndex];});
      const categoryWords=[['Kategori sebelumnya','Kategori seterusnya'],['Previous categories','Next categories'],['\u4e0a\u4e00\u7ec4\u5206\u7c7b','\u4e0b\u4e00\u7ec4\u5206\u7c7b']][languageIndex];
      [categoryPrevious,categoryNext].forEach((button,index)=>{button.title=categoryWords[index];button.setAttribute('aria-label',categoryWords[index]);});
      if (headingRow?.querySelector('h3')) headingRow.querySelector('h3').textContent = marketplaceText().heading;
      filter?.setAttribute('aria-label',marketplaceText().filter);
      syncSearch(); decorateNav(); decorateProducts();
    }
    new MutationObserver(decorateNav).observe(nav, {childList:true,subtree:true});
    new MutationObserver(syncCart).observe(cart, {childList:true,subtree:true,characterData:true});
    new MutationObserver(syncLabels).observe(document.documentElement, {attributes:true,attributeFilter:['lang']});
    new MutationObserver(syncSearch).observe(searchButton, {childList:true});
    new MutationObserver(decorateProducts).observe(document.getElementById('products'), {childList:true,subtree:true});
    new MutationObserver(decorateCategories).observe(document.getElementById('cats'), {childList:true,subtree:true});
    window.addEventListener('pm-language-change', () => queueMicrotask(syncLabels));
    document.body.classList.add('home-clean','photo-marketplace'); syncLabels(); syncCart(); decorateCategories();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
