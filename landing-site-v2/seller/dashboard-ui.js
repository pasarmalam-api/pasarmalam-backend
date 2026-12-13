(function(){
  function init(){
    const banner=document.querySelector('.seller-photo-banner');
    if(!banner)return;
    banner.setAttribute('data-no-translate','');
    const words={
      ms:['Ruang kerja penjual PasarMalam','Urus produk, pesanan dan penghantaran.','Tambah Produk'],
      en:['Your PasarMalam seller workspace','Manage products, orders and delivery.','Add Product'],
      zh:['PasarMalam \u5356\u5bb6\u5de5\u4f5c\u53f0','\u7ba1\u7406\u5546\u54c1\u3001\u8ba2\u5355\u548c\u914d\u9001\u3002','\u6dfb\u52a0\u5546\u54c1']
    };
    function sync(){
      const text=words[document.documentElement.lang]||words.ms;
      ['h2','p','a'].forEach((selector,index)=>{banner.querySelector(selector).textContent=text[index];});
    }
    new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
    sync();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
