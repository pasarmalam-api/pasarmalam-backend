(function(){
  const API="https://pasarmalam-backend.onrender.com";
  const LANG_KEY="pasarmalam-lang";
  const BUYER_LANG_VERSION_KEY="pasarmalam-buyer-lang-version";
  const BUYER_LANG_VERSION="20260903-ms-default";
  const labels={ms:"Bahasa: Melayu",en:"Language: English",zh:"\u8bed\u8a00\uff1a\u4e2d\u6587"};
  const dictionary={
    ms:{
      "Home":"Laman Utama","Sell":"Jual","Seller":"Penjual","Buyer":"Pembeli","Categories":"Kategori","Vouchers":"Voucher","Photo Search":"Carian Foto","AI Assistant":"Pembantu AI","Cart":"Troli","Checkout":"Bayar","Orders":"Pesanan","Shipping":"Penghantaran","Payment":"Bayaran","Return / Refund":"Pulangan / Bayaran Balik","Wishlist":"Senarai Hajat","Chat":"Chat","Privacy & Terms":"Privasi & Terma","Policies":"Polisi","Me":"Saya","Support":"Sokongan","Profile":"Profil","Buyer App":"Aplikasi Pembeli","Buyer Sign In":"Log Masuk Pembeli","Buyer Profile":"Profil Pembeli","Create Account":"Daftar Akaun","Reset Password":"Tetap Semula Kata Laluan","Login":"Log Masuk","Logout":"Log Keluar","Save Profile":"Simpan Profil","Open Policies":"Buka Polisi","Contact Support":"Hubungi Sokongan","Switch to Seller":"Tukar ke Penjual","Switch to Seller Centre":"Tukar ke Pusat Penjual","Open App":"Buka Aplikasi","SELLER":"PENJUAL","Get PasarMalam":"Muat Turun PasarMalam","Install the marketplace app from Google Play.":"Pasang aplikasi marketplace daripada Google Play.","Quick Actions":"Tindakan Pantas","Open each buyer flow on its own page":"Buka setiap aliran pembeli di halaman berasingan","Browse":"Cari Produk","Returns":"Pulangan","Buyer Account":"Akaun Pembeli","Sign in with email":"Log masuk dengan emel","Sign up with email OTP":"Daftar dengan OTP emel","Open Sign In":"Buka Log Masuk","Search Filters":"Penapis Carian","Location":"Lokasi","Min RM":"Min RM","Max RM":"Maks RM","All":"Semua","New":"Baharu","Used":"Terpakai","Any rating":"Sebarang rating","4 star up":"4 bintang ke atas","5 star":"5 bintang","In-Store Pickup":"Ambil Sendiri","Lalamove Regular":"Lalamove Biasa","Lalamove Instant":"Lalamove Segera","Search by Photo":"Cari dengan Foto","Search by photo":"Cari dengan foto","Open search and filters":"Buka carian dan penapis","Daily Discover":"Cadangan Harian","Product detail, variants, warranty, reviews":"Butiran produk, variasi, waranti, ulasan","Add to cart":"Tambah troli","Fixed price":"Harga tetap","Negotiable price":"Harga boleh nego","sold":"terjual","No orders yet":"Belum ada pesanan","No return request":"Belum ada permintaan pulangan","No messages":"Belum ada mesej","Added to wishlist":"Ditambah ke senarai hajat","Send":"Hantar","Submit Review":"Hantar Ulasan","Review title":"Tajuk ulasan","Write review":"Tulis ulasan","Cart is empty":"Troli kosong","Delivery address":"Alamat penghantaran","Confirm Payment":"Sahkan Bayaran","Order Tracking":"Penjejakan Pesanan","Placed":"Dibuat","Paid":"Dibayar","Packed":"Dibungkus","Shipped":"Dihantar","Delivered":"Diterima","Completed":"Selesai"
    },
    en:{},
    zh:{
      "Home":"\u9996\u9875","Sell":"\u5356","Seller":"\u5356\u5bb6","Buyer":"\u4e70\u5bb6","Categories":"\u5206\u7c7b","Vouchers":"\u4f18\u60e0\u5238","Photo Search":"\u7167\u7247\u641c\u7d22","AI Assistant":"AI \u52a9\u624b","Cart":"\u8d2d\u7269\u8f66","Checkout":"\u7ed3\u8d26","Orders":"\u8ba2\u5355","Shipping":"\u914d\u9001","Payment":"\u4ed8\u6b3e","Return / Refund":"\u9000\u8d27 / \u9000\u6b3e","Wishlist":"\u6536\u85cf","Chat":"\u804a\u5929","Privacy & Terms":"\u9690\u79c1\u4e0e\u6761\u6b3e","Policies":"\u653f\u7b56","Me":"\u6211","Support":"\u652f\u6301","Profile":"\u4e2a\u4eba\u8d44\u6599","Buyer App":"\u4e70\u5bb6\u5e94\u7528","Buyer Sign In":"\u4e70\u5bb6\u767b\u5f55","Buyer Profile":"\u4e70\u5bb6\u8d44\u6599","Create Account":"\u521b\u5efa\u8d26\u6237","Reset Password":"\u91cd\u7f6e\u5bc6\u7801","Login":"\u767b\u5f55","Logout":"\u9000\u51fa","Save Profile":"\u4fdd\u5b58\u8d44\u6599","Open Policies":"\u6253\u5f00\u653f\u7b56","Contact Support":"\u8054\u7cfb\u652f\u6301","Switch to Seller":"\u5207\u6362\u5230\u5356\u5bb6","Switch to Seller Centre":"\u5207\u6362\u5230\u5356\u5bb6\u4e2d\u5fc3","Open App":"\u6253\u5f00\u5e94\u7528","SELLER":"\u5356\u5bb6","Get PasarMalam":"\u4e0b\u8f7d PasarMalam","Install the marketplace app from Google Play.":"\u4ece Google Play \u5b89\u88c5\u5e02\u96c6\u5e94\u7528\u3002","Quick Actions":"\u5feb\u6377\u64cd\u4f5c","Open each buyer flow on its own page":"\u5728\u72ec\u7acb\u9875\u9762\u6253\u5f00\u6bcf\u4e2a\u4e70\u5bb6\u6d41\u7a0b","Browse":"\u6d4f\u89c8","Returns":"\u9000\u8d27","Buyer Account":"\u4e70\u5bb6\u8d26\u6237","Sign in with email":"\u7528\u7535\u90ae\u767b\u5f55","Sign up with email OTP":"\u7528\u7535\u90ae OTP \u6ce8\u518c","Open Sign In":"\u6253\u5f00\u767b\u5f55","Search Filters":"\u641c\u7d22\u7b5b\u9009","Location":"\u4f4d\u7f6e","Min RM":"\u6700\u4f4e RM","Max RM":"\u6700\u9ad8 RM","All":"\u5168\u90e8","New":"\u65b0\u54c1","Used":"\u4e8c\u624b","Any rating":"\u4efb\u4f55\u8bc4\u5206","4 star up":"4 \u661f\u4ee5\u4e0a","5 star":"5 \u661f","In-Store Pickup":"\u81ea\u53d6","Lalamove Regular":"Lalamove \u666e\u901a","Lalamove Instant":"Lalamove \u5373\u65f6","Search by Photo":"\u7528\u7167\u7247\u641c\u7d22","Search by photo":"\u7528\u7167\u7247\u641c\u7d22","Open search and filters":"\u6253\u5f00\u641c\u7d22\u548c\u7b5b\u9009","Daily Discover":"\u6bcf\u65e5\u53d1\u73b0","Product detail, variants, warranty, reviews":"\u5546\u54c1\u8be6\u60c5\u3001\u89c4\u683c\u3001\u4fdd\u4fee\u3001\u8bc4\u4ef7","Add to cart":"\u52a0\u5165\u8d2d\u7269\u8f66","Fixed price":"\u56fa\u5b9a\u4ef7","Negotiable price":"\u53ef\u8bae\u4ef7","sold":"\u5df2\u552e","No orders yet":"\u6682\u65e0\u8ba2\u5355","No return request":"\u6682\u65e0\u9000\u8d27\u7533\u8bf7","No messages":"\u6682\u65e0\u6d88\u606f","Added to wishlist":"\u5df2\u52a0\u5165\u6536\u85cf","Send":"\u53d1\u9001","Submit Review":"\u63d0\u4ea4\u8bc4\u4ef7","Review title":"\u8bc4\u4ef7\u6807\u9898","Write review":"\u5199\u8bc4\u4ef7","Cart is empty":"\u8d2d\u7269\u8f66\u4e3a\u7a7a","Delivery address":"\u914d\u9001\u5730\u5740","Confirm Payment":"\u786e\u8ba4\u4ed8\u6b3e","Order Tracking":"\u8ba2\u5355\u8ddf\u8e2a","Placed":"\u5df2\u4e0b\u5355","Paid":"\u5df2\u4ed8\u6b3e","Packed":"\u5df2\u6253\u5305","Shipped":"\u5df2\u53d1\u8d27","Delivered":"\u5df2\u9001\u8fbe","Completed":"\u5df2\u5b8c\u6210"
    }
  };
  Object.assign(dictionary.ms,{
    'Select one item to check out. Other items stay in your cart.':'Pilih satu item untuk dibayar. Item lain kekal dalam troli.',
    'Checkout selected item':'Bayar item dipilih','Selected item:':'Item dipilih:',
    'Continue shopping':'Teruskan membeli-belah','Your cart is empty.':'Troli anda kosong.',
    'Sort by':'Susun mengikut','Relevance':'Relevan','Price: low to high':'Harga: rendah ke tinggi','Price: high to low':'Harga: tinggi ke rendah','Latest':'Terbaharu','Reset':'Tetapkan semula',
    'Search':'Cari','Product or shop':'Produk atau kedai','No matching products. Try another search or reset your filters.':'Tiada produk sepadan. Cuba carian lain atau tetapkan semula penapis.',
    'To Pay':'Belum bayar','To Ship':'Untuk dihantar','To Receive':'Untuk diterima','Cancelled / Refunded':'Dibatalkan / Dibayar balik',
    'No orders in this section.':'Tiada pesanan dalam bahagian ini.','View details':'Lihat butiran','Receipt':'Resit','Remove':'Buang','No reviews yet.':'Belum ada ulasan.',
    'Use the code at checkout for the issuing shop. Eligibility is checked before payment.':'Gunakan kod semasa bayaran untuk kedai berkenaan. Kelayakan disemak sebelum bayaran.',
    'No active vouchers.':'Tiada voucher aktif.','Shop':'Kedai'
  });
  Object.keys(dictionary.ms).forEach(key=>{dictionary.en[key]=key});
  Object.assign(dictionary.zh,{
    "phones":"\u7535\u8bdd","hardware":"\u4e94\u91d1","stationery":"\u6587\u5177","street food":"\u8857\u5934\u7f8e\u98df","free shipping":"\u514d\u8fd0\u8d39",
    "Phone":"\u7535\u8bdd","Phones":"\u7535\u8bdd","Chargers":"\u624b\u673a\u914d\u4ef6","Electronics":"\u7535\u5b50\u4ea7\u54c1","Car Parts":"\u6c7d\u8f66\u914d\u4ef6","Hardware":"\u4e94\u91d1","Stationery":"\u6587\u5177","Toys":"\u73a9\u5177","Shoes":"\u978b","Clothes":"\u670d\u88c5","Meals":"\u9910\u98df","Street Food":"\u8857\u5934\u7f8e\u98df","Food":"\u98df\u54c1","Drinks":"\u996e\u6599","Groceries":"\u6742\u8d27","Cosmetics":"\u5316\u5986\u54c1",
    "Your Cart":"\u6211\u7684\u8d2d\u7269\u8f66","Platform Voucher":"\u5e73\u53f0\u4f18\u60e0\u5238","Use Voucher":"\u4f7f\u7528\u4f18\u60e0\u5238","PM Coins":"PM \u91d1\u5e01","Delivery Address":"\u914d\u9001\u5730\u5740","Full delivery address":"\u5b8c\u6574\u914d\u9001\u5730\u5740","Contact":"\u8054\u7cfb","Email for receipt":"\u6536\u636e\u7535\u90ae","Phone number":"\u7535\u8bdd\u53f7\u7801","Shipping & Payment":"\u914d\u9001\u4e0e\u4ed8\u6b3e","Select payment method":"\u9009\u62e9\u4ed8\u6b3e\u65b9\u5f0f","Cash Pickup":"\u53d6\u8d27\u4ed8\u73b0","Apply Voucher":"\u4f7f\u7528\u4f18\u60e0\u5238","Buyer Protection":"\u4e70\u5bb6\u4fdd\u969c","Order Summary":"\u8ba2\u5355\u6458\u8981","Pay Now":"\u7acb\u5373\u4ed8\u6b3e",
    "Product Detail":"\u5546\u54c1\u8be6\u60c5","Preferred Seller":"\u4f18\u9009\u5356\u5bb6","Stock":"\u5e93\u5b58","Protection":"\u4fdd\u969c","Escrow until complete":"\u5b8c\u6210\u524d\u6258\u7ba1","Seller:":"\u5356\u5bb6\uff1a","Warranty:":"\u4fdd\u4fee\uff1a","Return rule:":"\u9000\u8d27\u89c4\u5219\uff1a","Buy Now":"\u7acb\u5373\u8d2d\u4e70","Chat Seller":"\u8054\u7cfb\u5356\u5bb6",
    "Request Return, Refund or Change Goods":"\u7533\u8bf7\u9000\u8d27\u3001\u9000\u6b3e\u6216\u6362\u8d27","Refund Only":"\u4ec5\u9000\u6b3e","Change Goods":"\u6362\u8d27","Reason, damaged/wrong item, evidence note":"\u539f\u56e0\u3001\u635f\u574f/\u9519\u8bef\u5546\u54c1\u3001\u8bc1\u636e\u8bf4\u660e","Upload Evidence Photo":"\u4e0a\u4f20\u8bc1\u636e\u7167\u7247","Requests":"\u7533\u8bf7","Loading...":"\u52a0\u8f7d\u4e2d...","Submit":"\u63d0\u4ea4","Order Detail":"\u8ba2\u5355\u8be6\u60c5","Tracking Flow":"\u8ddf\u8e2a\u6d41\u7a0b","Escrow release countdown":"\u6258\u7ba1\u91ca\u653e\u5012\u8ba1\u65f6","Request Return / Refund":"\u7533\u8bf7\u9000\u8d27 / \u9000\u6b3e",
    "Seller Store":"\u5356\u5bb6\u5e97\u94fa","View Store Products":"\u67e5\u770b\u5e97\u94fa\u5546\u54c1","Search Goods by Photo":"\u7528\u7167\u7247\u641c\u7d22\u5546\u54c1","Matches":"\u5339\u914d\u7ed3\u679c","Choose from device":"\u4ece\u8bbe\u5907\u9009\u62e9","Take a photo":"\u62cd\u7167","Search":"\u641c\u7d22","Optional keyword: phone, toy, meal, hardware":"\u53ef\u9009\u5173\u952e\u8bcd\uff1a\u7535\u8bdd\u3001\u73a9\u5177\u3001\u9910\u98df\u3001\u4e94\u91d1"
  });
  Object.assign(dictionary.ms,{
    "phones":"telefon","hardware":"perkakasan","stationery":"alat tulis","street food":"makanan jalanan","free shipping":"penghantaran percuma",
    "Phone":"Telefon","Phones":"Telefon","Chargers":"Aksesori Telefon","Electronics":"Elektronik","Car Parts":"Alat Ganti Kereta","Hardware":"Perkakasan","Stationery":"Alat Tulis","Toys":"Mainan","Shoes":"Kasut","Clothes":"Pakaian","Meals":"Hidangan","Street Food":"Makanan Jalanan","Food":"Makanan","Drinks":"Minuman","Groceries":"Barangan Runcit","Cosmetics":"Kosmetik",
    "Your Cart":"Troli Anda","Platform Voucher":"Voucher Platform","Use Voucher":"Guna Voucher","PM Coins":"Syiling PM","Checkout":"Bayar","Delivery Address":"Alamat Penghantaran","Full delivery address":"Alamat penghantaran penuh","Contact":"Hubungi","Email for receipt":"Emel untuk resit","Phone number":"Nombor telefon","Shipping & Payment":"Penghantaran & Bayaran","Select payment method":"Pilih kaedah bayaran","Cash Pickup":"Tunai Semasa Ambil","Apply Voucher":"Guna Voucher","Buyer Protection":"Perlindungan Pembeli","Order Summary":"Ringkasan Pesanan","Pay Now":"Bayar Sekarang",
    "Product Detail":"Butiran Produk","Preferred Seller":"Penjual Pilihan","Stock":"Stok","Voucher":"Voucher","Protection":"Perlindungan","Escrow until complete":"Escrow sehingga selesai","Seller:":"Penjual:","Warranty:":"Waranti:","Return rule:":"Peraturan pulangan:","Add to cart":"Tambah troli","Buy Now":"Beli Sekarang","Chat Seller":"Chat Penjual",
    "Request Return, Refund or Change Goods":"Mohon Pulangan, Bayaran Balik atau Tukar Barang","Refund Only":"Bayaran Balik Sahaja","Change Goods":"Tukar Barang","Reason, damaged/wrong item, evidence note":"Sebab, barang rosak/salah, nota bukti","Upload Evidence Photo":"Muat Naik Foto Bukti","Requests":"Permintaan","Loading...":"Memuatkan...","Submit":"Hantar","Order Detail":"Butiran Pesanan","Tracking Flow":"Aliran Penjejakan","Escrow release countdown":"Kiraan pelepasan escrow","Request Return / Refund":"Mohon Pulangan / Bayaran Balik",
    "Seller Store":"Kedai Penjual","View Store Products":"Lihat Produk Kedai","Search Goods by Photo":"Cari Barang Dengan Foto","Matches":"Padanan","Choose from device":"Pilih dari peranti","Take a photo":"Ambil foto","Search":"Cari","Optional keyword: phone, toy, meal, hardware":"Kata kunci pilihan: telefon, mainan, makanan, perkakasan"
  });
  Object.assign(dictionary.ms,{
    "Wishlist / Favorites":"Senarai Hajat","My Vouchers":"Voucher Saya","Vouchers & Free Shipping":"Voucher & Penghantaran Percuma","RM5 off above RM50, applied when eligible.":"RM5 diskaun untuk belian melebihi RM50, digunakan jika layak.","Earn coins after order is completed.":"Dapat syiling selepas pesanan selesai.","coins":"syiling","Remove":"Buang","Total:":"Jumlah:","Unit":"Unit","Subtotal":"Subtotal","Stock":"Stok","Notifications":"Notifikasi","Product":"Produk","product":"produk","Buyer-Seller Chat":"Chat Pembeli-Penjual","You":"Anda","Seller notification reply":"Balasan penjual","Buyer message about product":"Mesej pembeli tentang produk","message":"mesej","reply product is available":"balasan: produk tersedia","Product is available":"Produk tersedia","Shipping Options":"Pilihan Penghantaran","Logistics Rate":"Kadar Logistik","From":"Dari","pending_payment":"bayaran belum selesai","pending":"belum selesai","paid":"dibayar","unpaid":"belum dibayar","placed":"dibuat","completed":"selesai","released":"dilepaskan","Released":"Dilepaskan","Holding":"Ditahan","Pending":"Belum Selesai","Escrow Pending":"Escrow Belum Selesai","Escrow Released":"Escrow Dilepaskan","Escrow Holding":"Escrow Ditahan","Tracking":"Penjejakan","Return deadline":"Tarikh akhir pulangan","Escrow release":"Pelepasan escrow","View Detail":"Lihat Butiran","Confirmation":"Pengesahan","Receipt":"Resit","Return/Refund":"Pulangan / Bayaran Balik","View evidence photo":"Lihat foto bukti","Refund completed. This case is closed.":"Bayaran balik selesai. Kes ini ditutup.","Requested":"Diminta","Refunded":"Dibayar balik","closed":"ditutup","open":"dibuka","wrong item":"barang salah","refund":"bayaran balik","return request":"permintaan pulangan","evidence":"bukti","Expired":"Tamat tempoh","Buyer protection":"Perlindungan pembeli","buyer protection":"perlindungan pembeli","Shop by type":"Pilih kategori","Malaysia Marketplace":"Pasaran Malaysia","Access cart, checkout, chat, orders, returns and profile.":"Akses troli, bayaran, chat, pesanan, pulangan dan profil.","Phone number is compulsory and email must be verified before account creation.":"Nombor telefon wajib dan emel mesti disahkan sebelum akaun dibuat.","Create Buyer Account":"Daftar Akaun Pembeli","Email sign in and verified email OTP signup are split into dedicated pages":"Log masuk emel dan pendaftaran OTP emel disediakan pada halaman berasingan","Produk akan muncul di sini selepas penjual memuat naik item.":"Produk akan muncul di sini selepas penjual memuat naik item.","Blue":"Biru","Gateway orders stay pending until Billplz confirms payment. Paid orders are held in escrow until delivered/completed.":"Pesanan gateway kekal belum selesai sehingga Billplz mengesahkan bayaran. Pesanan berbayar disimpan dalam escrow sehingga diterima/selesai.","Please sign in as buyer before checkout.":"Sila log masuk sebagai pembeli sebelum bayar.","Sign In":"Log Masuk","Standard Rider":"Lalamove Biasa","Express Rider":"Lalamove Segera","Bulky Item":"Barang Besar","Seller Own Fleet":"Penghantaran Penjual","Total":"Jumlah","Qty":"Kuantiti","Quantity":"Kuantiti","Stock 0":"Stok habis","Out of stock":"Stok habis","Not available":"Tidak tersedia","Refund completed.":"Bayaran balik selesai.","Seller payout remains blocked for this order.":"Bayaran penjual kekal ditahan untuk pesanan ini.","Order":"Pesanan","Status":"Status","Fulfillment":"Pemenuhan","Address":"Alamat","No order found.":"Tiada pesanan ditemui.","No receipt found.":"Tiada resit ditemui.","Print / Save PDF":"Cetak / Simpan PDF","Track Order":"Jejak Pesanan","Continue Shopping":"Terus Membeli","Only":"Hanya","item(s) available.":"item tersedia.","Item removed.":"Item dibuang.","Cart updated.":"Troli dikemas kini.","Checking order...":"Menyemak pesanan...","Creating secure payment...":"Mencipta bayaran selamat...","Return request submitted. Escrow is now on dispute hold.":"Permintaan pulangan dihantar. Escrow kini ditahan untuk semakan.","Payment expired/cancelled.":"Bayaran tamat tempoh/dibatalkan.","Cancelled":"Dibatalkan","cancelled":"dibatalkan","Dispute hold":"Ditahan untuk pertikaian","Refund approved":"Bayaran balik diluluskan","Refund rejected":"Bayaran balik ditolak"
  });
  Object.assign(dictionary.zh,{
    "phones":"手机","hardware":"五金","stationery":"文具","street food":"街头美食","free shipping":"免运费",
    "Phone":"手机","Phones":"手机","Chargers":"手机配件","Electronics":"电子产品","Car Parts":"汽车零件","Hardware":"五金","Stationery":"文具","Toys":"玩具","Shoes":"鞋","Clothes":"服装","Meals":"餐食","Street Food":"街头美食","Food":"食品","Drinks":"饮料","Groceries":"杂货","Cosmetics":"化妆品",
    "Your Cart":"我的购物车","Platform Voucher":"平台优惠券","Use Voucher":"使用优惠券","PM Coins":"PM 积分","Delivery Address":"配送地址","Full delivery address":"完整配送地址","Contact":"联系","Email for receipt":"收据电邮","Phone number":"电话号码","Shipping & Payment":"配送与付款","Select payment method":"选择付款方式","Cash Pickup":"自取现金","Apply Voucher":"使用优惠券","Buyer Protection":"买家保障","Order Summary":"订单摘要","Pay Now":"立即付款",
    "Product Detail":"商品详情","Preferred Seller":"优选卖家","Stock":"库存","Protection":"保障","Escrow until complete":"完成前托管","Seller:":"卖家：","Warranty:":"保修：","Return rule:":"退货规则：","Buy Now":"立即购买","Chat Seller":"联系卖家",
    "Request Return, Refund or Change Goods":"申请退货、退款或换货","Refund Only":"仅退款","Change Goods":"换货","Reason, damaged/wrong item, evidence note":"原因、损坏/错误商品、证据说明","Upload Evidence Photo":"上传证据照片","Requests":"申请","Loading...":"加载中...","Submit":"提交","Order Detail":"订单详情","Tracking Flow":"物流流程","Escrow release countdown":"托管释放倒计时","Request Return / Refund":"申请退货 / 退款",
    "Seller Store":"卖家店铺","View Store Products":"查看店铺商品","Search Goods by Photo":"用照片搜索商品","Matches":"匹配结果","Choose from device":"从设备选择","Take a photo":"拍照","Search":"搜索","Optional keyword: phone, toy, meal, hardware":"可选关键词：手机、玩具、餐食、五金"
  });
  Object.keys(dictionary.ms).forEach(key=>{dictionary.en[key]=key});
  Object.assign(dictionary.zh,{
    "phones":"\u7535\u8bdd","hardware":"\u4e94\u91d1","stationery":"\u6587\u5177","street food":"\u8857\u5934\u7f8e\u98df","free shipping":"\u514d\u8fd0\u8d39","Malaysia Marketplace":"\u9a6c\u6765\u897f\u4e9a\u5e02\u96c6","Shop by type":"\u6309\u7c7b\u522b\u9009\u8d2d","Access cart, checkout, chat, orders, returns and profile.":"\u8bbf\u95ee\u8d2d\u7269\u8f66\u3001\u7ed3\u8d26\u3001\u804a\u5929\u3001\u8ba2\u5355\u3001\u9000\u8d27\u548c\u4e2a\u4eba\u8d44\u6599\u3002","Phone number is compulsory and email must be verified before account creation.":"\u521b\u5efa\u8d26\u6237\u524d\u5fc5\u987b\u586b\u5199\u7535\u8bdd\u53f7\u7801\u5e76\u9a8c\u8bc1\u7535\u90ae\u3002","Create Buyer Account":"\u521b\u5efa\u4e70\u5bb6\u8d26\u6237","Email sign in and verified email OTP signup are split into dedicated pages":"\u7535\u90ae\u767b\u5f55\u548c\u7535\u90ae OTP \u6ce8\u518c\u5df2\u5206\u5230\u72ec\u7acb\u9875\u9762","Produk akan muncul di sini selepas penjual memuat naik item.":"\u5356\u5bb6\u4e0a\u4f20\u5546\u54c1\u540e\uff0c\u5546\u54c1\u5c06\u663e\u793a\u5728\u8fd9\u91cc\u3002",
    "Phone":"\u7535\u8bdd","Phones":"\u7535\u8bdd","Chargers":"\u624b\u673a\u914d\u4ef6","Electronics":"\u7535\u5b50\u4ea7\u54c1","Car Parts":"\u6c7d\u8f66\u914d\u4ef6","Hardware":"\u4e94\u91d1","Stationery":"\u6587\u5177","Toys":"\u73a9\u5177","Shoes":"\u978b","Clothes":"\u670d\u88c5","Meals":"\u9910\u98df","Street Food":"\u8857\u5934\u7f8e\u98df","Food":"\u98df\u54c1","Drinks":"\u996e\u6599","Groceries":"\u6742\u8d27","Cosmetics":"\u5316\u5986\u54c1",
    "Your Cart":"\u6211\u7684\u8d2d\u7269\u8f66","Platform Voucher":"\u5e73\u53f0\u4f18\u60e0\u5238","Use Voucher":"\u4f7f\u7528\u4f18\u60e0\u5238","PM Coins":"PM \u91d1\u5e01","Delivery Address":"\u914d\u9001\u5730\u5740","Full delivery address":"\u5b8c\u6574\u914d\u9001\u5730\u5740","Contact":"\u8054\u7cfb","Email for receipt":"\u6536\u636e\u7535\u90ae","Phone number":"\u7535\u8bdd\u53f7\u7801","Shipping & Payment":"\u914d\u9001\u4e0e\u4ed8\u6b3e","Select payment method":"\u9009\u62e9\u4ed8\u6b3e\u65b9\u5f0f","Cash Pickup":"\u53d6\u8d27\u4ed8\u73b0","Apply Voucher":"\u4f7f\u7528\u4f18\u60e0\u5238","Buyer Protection":"\u4e70\u5bb6\u4fdd\u969c","Order Summary":"\u8ba2\u5355\u6458\u8981","Pay Now":"\u7acb\u5373\u4ed8\u6b3e",
    "Product Detail":"\u5546\u54c1\u8be6\u60c5","Preferred Seller":"\u4f18\u9009\u5356\u5bb6","Stock":"\u5e93\u5b58","Protection":"\u4fdd\u969c","Escrow until complete":"\u5b8c\u6210\u524d\u6258\u7ba1","Seller:":"\u5356\u5bb6\uff1a","Warranty:":"\u4fdd\u4fee\uff1a","Return rule:":"\u9000\u8d27\u89c4\u5219\uff1a","Buy Now":"\u7acb\u5373\u8d2d\u4e70","Chat Seller":"\u8054\u7cfb\u5356\u5bb6",
    "Request Return, Refund or Change Goods":"\u7533\u8bf7\u9000\u8d27\u3001\u9000\u6b3e\u6216\u6362\u8d27","Refund Only":"\u4ec5\u9000\u6b3e","Change Goods":"\u6362\u8d27","Reason, damaged/wrong item, evidence note":"\u539f\u56e0\u3001\u635f\u574f/\u9519\u8bef\u5546\u54c1\u3001\u8bc1\u636e\u8bf4\u660e","Upload Evidence Photo":"\u4e0a\u4f20\u8bc1\u636e\u7167\u7247","Requests":"\u7533\u8bf7","Loading...":"\u52a0\u8f7d\u4e2d...","Submit":"\u63d0\u4ea4","Order Detail":"\u8ba2\u5355\u8be6\u60c5","Tracking Flow":"\u8ddf\u8e2a\u6d41\u7a0b","Escrow release countdown":"\u6258\u7ba1\u91ca\u653e\u5012\u8ba1\u65f6","Request Return / Refund":"\u7533\u8bf7\u9000\u8d27 / \u9000\u6b3e",
    "Seller Store":"\u5356\u5bb6\u5e97\u94fa","View Store Products":"\u67e5\u770b\u5e97\u94fa\u5546\u54c1","Search Goods by Photo":"\u7528\u7167\u7247\u641c\u7d22\u5546\u54c1","Matches":"\u5339\u914d\u7ed3\u679c","Choose from device":"\u4ece\u8bbe\u5907\u9009\u62e9","Take a photo":"\u62cd\u7167","Search":"\u641c\u7d22","Optional keyword: phone, toy, meal, hardware":"\u53ef\u9009\u5173\u952e\u8bcd\uff1a\u7535\u8bdd\u3001\u73a9\u5177\u3001\u9910\u98df\u3001\u4e94\u91d1"
  });
  Object.assign(dictionary.ms,{
    "Back":"Kembali","Sign Up":"Daftar","Full name":"Nama penuh","Email":"Emel","Email verification code":"Kod pengesahan emel","Password":"Kata laluan","Send OTP":"Hantar OTP","Verify":"Sahkan","View":"Lihat","Hide":"Sembunyikan","Your full name":"Nama penuh anda","6-digit code":"Kod 6 digit","Minimum 8 characters":"Minimum 8 aksara","House, street, city, postcode":"Rumah, jalan, bandar, poskod","No account?":"Belum ada akaun?","Create one":"Daftar akaun","Forgot password?":"Lupa kata laluan?","Not signed in.":"Belum log masuk.","I agree to PasarMalam":"Saya bersetuju dengan PasarMalam","Terms, Privacy Policy, Buyer Protection, Return/Refund Policy, and Marketplace Rules":"Terma, Dasar Privasi, Perlindungan Pembeli, Polisi Pulangan/Bayaran Balik dan Peraturan Pasaran","Password Reset":"Tetap Semula Kata Laluan","Send Reset Link":"Hantar Pautan Tetap Semula"
  });
  Object.assign(dictionary.zh,{
    "Back":"\u8fd4\u56de","Sign Up":"\u6ce8\u518c","Full name":"\u59d3\u540d","Email":"\u7535\u90ae","Email verification code":"\u7535\u90ae\u9a8c\u8bc1\u7801","Password":"\u5bc6\u7801","Send OTP":"\u53d1\u9001\u9a8c\u8bc1\u7801","Verify":"\u9a8c\u8bc1","View":"\u663e\u793a","Hide":"\u9690\u85cf","Your full name":"\u60a8\u7684\u59d3\u540d","6-digit code":"6 \u4f4d\u9a8c\u8bc1\u7801","Minimum 8 characters":"\u81f3\u5c11 8 \u4e2a\u5b57\u7b26","House, street, city, postcode":"\u95e8\u724c\u3001\u8857\u9053\u3001\u57ce\u5e02\u3001\u90ae\u7f16","No account?":"\u8fd8\u6ca1\u6709\u8d26\u6237\uff1f","Create one":"\u6ce8\u518c\u8d26\u6237","Forgot password?":"\u5fd8\u8bb0\u5bc6\u7801\uff1f","Not signed in.":"\u5c1a\u672a\u767b\u5f55\u3002","I agree to PasarMalam":"\u6211\u540c\u610f PasarMalam","Terms, Privacy Policy, Buyer Protection, Return/Refund Policy, and Marketplace Rules":"\u6761\u6b3e\u3001\u9690\u79c1\u653f\u7b56\u3001\u4e70\u5bb6\u4fdd\u969c\u3001\u9000\u8d27\u9000\u6b3e\u653f\u7b56\u53ca\u5e02\u573a\u89c4\u5219","Password Reset":"\u91cd\u7f6e\u5bc6\u7801","Send Reset Link":"\u53d1\u9001\u91cd\u7f6e\u94fe\u63a5"
  });
  Object.keys(dictionary.ms).forEach(key=>{if(!dictionary.en[key])dictionary.en[key]=key});
  dictionary.en.Chargers="Phone Accessories";
  const css=".pm-badge{display:inline-grid;place-items:center;min-width:20px;height:20px;border-radius:999px;background:#f6c85f;color:#182236;padding:0 6px;font-size:12px;font-weight:900;margin-left:5px}.pm-badge.hide{display:none}.pm-seller-switch{position:fixed;right:22px;bottom:22px;z-index:30;border:0;border-radius:999px;background:linear-gradient(135deg,#0f9f8f,#6d5dfc);color:#fff;box-shadow:0 10px 26px #0003;min-height:44px;padding:0 15px;font-weight:900;font-size:13px}.pm-policy-link{position:fixed;left:22px;bottom:22px;z-index:30;border:1px solid #dbe4ea;border-radius:999px;background:#fff;color:#0f9f8f;box-shadow:0 10px 26px #0002;min-height:38px;padding:0 13px;font-weight:900;font-size:12px;display:inline-flex;align-items:center;text-decoration:none}.buyer-lang-toggle{border:1px solid #dbe4ea;border-radius:999px;background:#fff;color:#0f9f8f;font-weight:900;font-size:12px;min-height:34px;padding:0 10px}.pm-seller-switch:hover,.pm-policy-link:hover{filter:brightness(.98)}@media(max-width:760px){.pm-mobile-links{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 8px 0}.pm-mobile-links .pm-seller-switch,.pm-mobile-links .pm-policy-link{position:static;left:auto;right:auto;bottom:auto;z-index:1;box-shadow:none;width:100%;justify-content:center;min-height:42px;border-radius:8px}.pm-mobile-links .pm-policy-link{border:1px solid #dbe4ea}.pm-mobile-links .pm-seller-switch{border:0}}";
  const style=document.createElement("style");style.textContent=css;document.head.appendChild(style);
  const switchStyle=document.createElement('style');
  switchStyle.textContent=`
    body .pm-seller-switch,.buyer-home .bottom-nav .seller-entry{
      display:inline-flex!important;align-items:center;justify-content:center;gap:8px;
      background:#087f72!important;color:#fff!important;border:1px solid #06675d!important;
      border-radius:8px!important;min-height:44px!important;font-weight:700!important;
      line-height:1.3;letter-spacing:0;box-shadow:inset 0 1px 0 #ffffff26,0 3px 7px #063d351a;
      cursor:pointer;transition:background-color .15s,box-shadow .15s;
    }
    body .pm-seller-switch::before,.buyer-home .seller-entry::before{
      content:'\\21c4';font-size:20px;line-height:1;width:22px;flex:0 0 22px;
    }
    body .pm-seller-switch:hover,.buyer-home .bottom-nav .seller-entry:hover{background:#06675d!important;filter:none}
    body .pm-seller-switch:active,.buyer-home .bottom-nav .seller-entry:active{box-shadow:inset 0 2px 4px #003d3540}
    body .pm-seller-switch:focus-visible,.buyer-home .bottom-nav .seller-entry:focus-visible{outline:3px solid #d49e28;outline-offset:3px}
    .buyer-home .pm-seller-switch{display:none!important}
    @media(max-width:760px){.buyer-home .bottom-nav .seller-entry{flex-direction:column;gap:3px}.buyer-home .seller-entry::before{flex-basis:auto}}
  `;
  document.head.appendChild(switchStyle);
  Object.assign(dictionary.ms,{"Change address":"Tukar alamat","Use default address":"Guna alamat lalai","Unit / floor (optional)":"Unit / tingkat (pilihan)","Save as default address":"Simpan sebagai alamat lalai","Use this address":"Gunakan alamat ini","Google search is not configured. Enter your address manually.":"Carian Google belum tersedia. Masukkan alamat secara manual.","Select a precise Malaysian address using search.":"Pilih alamat Malaysia yang tepat melalui carian.","Several addresses matched. Please choose using search.":"Beberapa alamat ditemui. Pilih melalui carian.","Loading Google search...":"Memuatkan carian Google...","Search Malaysian addresses":"Cari alamat di Malaysia","Choose an address suggestion or confirm the full address.":"Pilih alamat daripada cadangan atau sahkan alamat penuh.","Search failed. Try again or enter an address manually.":"Carian gagal. Cuba lagi atau masukkan alamat secara manual.","Confirming address...":"Mengesahkan alamat...","Enter your address and phone number.":"Lengkapkan alamat dan nombor telefon.","Enter an address first.":"Masukkan alamat dahulu.","Default address saved.":"Alamat lalai disimpan.","Finding your location...":"Mencari lokasi...","Location denied. Search or enter an address.":"Lokasi tidak dibenarkan. Cari atau masukkan alamat.","Online banking (Billplz FPX)":"Perbankan dalam talian (Billplz FPX)","Cash on self pickup":"Tunai semasa ambil sendiri","Pay on Arrival (PM Express)":"Bayar semasa tiba (PM Express)","Self pickup":"Ambil sendiri","EasyParcel - standard courier":"EasyParcel - kurier standard","Express delivery - Lalamove":"Penghantaran segera - Lalamove","Delivery option":"Pilihan penghantaran","Recipient location":"Lokasi penerima","Use current location":"Gunakan lokasi semasa","Set another location":"Tetapkan lokasi lain","Latitude":"Latitud","Longitude":"Longitud","This location matches the recipient address.":"Lokasi ini ialah alamat penerima.","Area & vehicle":"Kawasan & kenderaan","Area":"Kawasan","Vehicle":"Kenderaan","Package fits the vehicle":"Bungkusan muat dalam kenderaan","Pickup time":"Masa pengambilan","Get delivery charge":"Dapatkan caj penghantaran","Choose courier":"Pilih kurier","Place order - pay on arrival":"Buat pesanan - bayar semasa tiba","Pay Now":"Bayar Sekarang","Confirm the recipient location again.":"Sahkan semula lokasi penerima.","Location is unavailable.":"Lokasi tidak tersedia.","Locating...":"Mencari lokasi...","Current location selected. Confirm it matches the recipient address below.":"Lokasi semasa dipilih. Sahkan alamat penerima di bawah.","Location denied. Set the recipient location manually.":"Lokasi tidak dibenarkan. Tetapkan lokasi penerima secara manual.","Retry":"Cuba lagi","Select a product first.":"Pilih produk dahulu.","Change your address and select a precise search result.":"Tukar alamat dan pilih alamat tepat melalui carian.","Getting quotation...":"Mendapatkan sebut harga...","Courier":"Kurier","Get a fresh delivery quotation.":"Dapatkan sebut harga penghantaran baharu.","Store branch":"Cawangan kedai","Pickup branch":"Cawangan pengambilan","Wait for branch details or retry.":"Tunggu maklumat cawangan atau cuba lagi.","This branch is closed.":"Cawangan ini ditutup.","Pickup address not configured.":"Alamat pengambilan belum disediakan.","unit":"unit","Loading branches...":"Memuatkan cawangan...","This store is unavailable.":"Kedai ini tidak tersedia."," (Closed)":" (Ditutup)"});
  Object.assign(dictionary.ms,{'Sign Out':'Log Keluar','Please sign in to view your profile.':'Sila log masuk untuk melihat profil anda.','Full address':'Alamat penuh','Payment method':'Kaedah bayaran','Item:':'Item:','Shipping:':'Penghantaran:','Total:':'Jumlah:','Get a quote':'Dapatkan sebut harga','PasarMalam logistics admin fee:':'Fi pentadbiran logistik PasarMalam:','Voucher discount:':'Diskaun voucher:'});
  Object.assign(dictionary.ms,{'Voucher / promo code':'Voucher / kod promosi'});
  Object.assign(dictionary.zh,{'Voucher / promo code':'优惠券 / 优惠码'});
  Object.assign(dictionary.ms,{'Postcode':'Poskod','City':'Bandar','State':'Negeri','Select state':'Pilih negeri','House number, street or building':'Nombor rumah, jalan atau bangunan','Complete your delivery address before continuing.':'Lengkapkan alamat penghantaran sebelum meneruskan.','Enter a five-digit postcode.':'Masukkan poskod 5 digit.','Enter the city.':'Masukkan bandar.','Select the state.':'Pilih negeri.','Enter the street or building and house number where applicable.':'Masukkan nama jalan atau bangunan dan nombor rumah jika berkenaan.'});
  Object.assign(dictionary.zh,{'Postcode':'邮政编码','City':'城市','State':'州属','Select state':'选择州属','House number, street or building':'门牌号、街道或建筑物','Complete your delivery address before continuing.':'请先填写完整的收货地址。','Enter a five-digit postcode.':'请输入五位数邮政编码。','Enter the city.':'请输入城市。','Select the state.':'请选择州属。','Enter the street or building and house number where applicable.':'请输入街道或建筑物名称及门牌号。','Unit / floor (optional)':'单元 / 楼层（选填）'});
  Object.assign(dictionary.ms,{'Confirm delivery location':'Sahkan lokasi penghantaran','Delivery location confirmed.':'Lokasi penghantaran disahkan.','Confirm location for Lalamove and PM Express delivery.':'Sahkan lokasi untuk penghantaran Lalamove dan PM Express.'});
  Object.assign(dictionary.zh,{'Confirm delivery location':'确认配送位置','Delivery location confirmed.':'配送位置已确认。','Confirm location for Lalamove and PM Express delivery.':'请确认位置以使用 Lalamove 和 PM Express 配送。'});
  Object.keys(dictionary.ms).forEach(key=>{dictionary.en[key]=key;});
  Object.assign(dictionary.ms,{
    'Product option':'Pilihan produk','Default option':'Pilihan asal','Not specified':'Tidak dinyatakan',
    'Request a return or exchange from the Orders page':'Mohon pulangan atau tukar barang dari halaman Pesanan',
    'Reviews':'Ulasan','Not rated yet':'Belum dinilai','Search products':'Cari produk'
  });
  Object.assign(dictionary.zh,{
    'Product option':'商品选项','Default option':'默认选项','Not specified':'未注明',
    'Request a return or exchange from the Orders page':'在订单页面申请退货或换货',
    'Not rated yet':'暂无评分','Search products':'搜索商品'
  });
  Object.keys(dictionary.ms).forEach(key=>{dictionary.en[key]=key;});
  let translationCache=null,languageObserver=null;
  const languageObserverOptions={childList:true,subtree:true};
  window.pmBuyerText=(ms,en)=>{if(dictionary.ms[en]!==ms||dictionary.en[en]!==en)translationCache=null;dictionary.ms[en]=ms;dictionary.en[en]=en;return dictionary[currentLang()][en]||en;};
  function token(){return localStorage.getItem("pm_token")||""}
  function currentLang(){try{const stored=localStorage.getItem(LANG_KEY);localStorage.setItem(BUYER_LANG_VERSION_KEY,BUYER_LANG_VERSION);if(stored==="ms"||stored==="en"||stored==="zh")return stored;localStorage.setItem(LANG_KEY,"ms");return"ms"}catch(e){return"ms"}}
  const pageCopy={
    'Order type':['Jenis pesanan','订单类型'], 'All products':['Semua produk','全部商品'], 'All order types':['Semua jenis pesanan','全部订单类型'],
    'Retail':['Runcit','零售'], 'Bulk / Wholesale':['Borong','批发'], 'Factory Direct':['Kilang Terus','工厂直销'],
    'Phone Accessories':['Aksesori Telefon','手机配件'], 'Conversations':['Perbualan','会话'], 'Select a conversation':['Pilih perbualan','选择会话'],
    'Message':['Mesej','消息'], 'Refresh':['Muat Semula','刷新'], 'Please sign in to use messages.':['Sila log masuk untuk menggunakan mesej.','请登录以使用消息功能。'],
    'Please sign in to view your wishlist.':['Sila log masuk untuk melihat senarai hajat anda.','请登录以查看收藏夹。'],
    'Mark all read':['Tandakan semua telah dibaca','全部标为已读'], 'Open an order from your order list.':['Buka pesanan daripada senarai pesanan anda.','请从订单列表打开订单。'],
    'Choose a product from the catalogue.':['Pilih produk daripada katalog.','请从商品目录选择商品。'],
    'View Orders':['Lihat Pesanan','查看订单'], 'Browse Products':['Lihat Produk','浏览商品'],
    'No order found.':['Pesanan tidak dijumpai.','未找到订单。'], 'No receipt found.':['Resit tidak dijumpai.','未找到收据。'],
    'Bank Transfer':['Pindahan Bank','银行转账'], 'Bulk Bank Transfer':['Pindahan Bank Pesanan Borong','批发订单银行转账'],
    'View Order':['Lihat Pesanan','查看订单'], 'Refresh Status':['Muat Semula Status','刷新状态'],
    'Transfer Details':['Maklumat Pindahan','转账详情'], 'Payment Confirmation':['Pengesahan Bayaran','付款确认'],
    'Submit for Review':['Hantar untuk Semakan','提交审核'], 'Your bank transaction reference':['Rujukan transaksi bank anda','您的银行交易参考号'],
    'Sign in to view notifications.':['Log masuk untuk melihat notifikasi.','请登录以查看通知。'],
    'What Happens Next':['Langkah Seterusnya','后续流程'], 'Seller prepares order':['Penjual menyediakan pesanan','卖家准备订单'],
    'After payment is confirmed, the seller packs and ships or prepares pickup.':['Selepas bayaran disahkan, penjual membungkus pesanan untuk penghantaran atau pengambilan.','付款确认后，卖家将打包发货或准备自提。'],
    'Escrow protects buyer':['Perlindungan Bayaran Pembeli','买家付款保障'],
    'Paid funds stay held until delivery/completion rules are met.':['Bayaran ditahan sehingga syarat penghantaran dan penyelesaian dipenuhi.','款项将保留至满足配送及完成条件。'],
    'Return window':['Tempoh Pulangan','退货期限'],
    'If the item has an issue, submit return/refund before the deadline.':['Jika terdapat masalah dengan barang, hantar permohonan pulangan atau bayaran balik sebelum tarikh akhir.','如商品有问题，请在期限内申请退货或退款。']
  };
  Object.entries(pageCopy).forEach(([key,values])=>{dictionary.en[key]=key;dictionary.ms[key]=values[0];dictionary.zh[key]=values[1];});
  const productCopy={
    'Fixed':['Tetap','\u56fa\u5b9a\u4ef7'],'Negotiable':['Boleh nego','\u53ef\u8bae\u4ef7'],
    'Shop open':['Kedai dibuka','\u8425\u4e1a\u4e2d'],'Shop closed':['Kedai ditutup','\u5df2\u6253\u70ca'],
    'Product photos':['Foto produk','\u5546\u54c1\u7167\u7247'],
    'Default option':['Pilihan asal','\u9ed8\u8ba4\u9009\u9879'],
    'Price per unit':['Harga seunit','\u5355\u4ef7'],
    'Factory Sales':['Jualan Kilang','\u5de5\u5382\u76f4\u9500'],
    'Factory Direct':['Kilang Terus','\u5de5\u5382\u76f4\u4f9b'],
    'Bulk / Wholesale':['Borong','\u6279\u53d1'],
    'Place Factory Order':['Buat Pesanan Kilang','\u63d0\u4ea4\u5de5\u5382\u8ba2\u5355'],
    'Quantity must be a whole number.':['Kuantiti mestilah nombor bulat.','\u6570\u91cf\u5fc5\u987b\u4e3a\u6574\u6570\u3002']
  };
  Object.entries(productCopy).forEach(([key,values])=>{dictionary.en[key]=key;dictionary.ms[key]=values[0];dictionary.zh[key]=values[1];});
  function sourceMap(){
    if(!translationCache){
      const map={Pengecas:"Chargers","\u5145\u7535\u5668":"Chargers"};
      [dictionary.ms,dictionary.en,dictionary.zh].forEach(group=>Object.entries(group).forEach(([key,value])=>{map[value]=key}));
      translationCache={lookup:map,canonical:Object.entries(map).filter(([value,source])=>(value.length>=5||source==='Stock')&&value!==source).sort((a,b)=>b[0].length-a[0].length),phrases:Object.keys(dictionary.ms).filter(phrase=>phrase.length>=5).sort((a,b)=>b.length-a.length)};
    }
    return translationCache.lookup;
  }
  function cleanVisibleText(value){
    return String(value||"")
      .replace(/\s{2,}/g," ")
      .trim();
  }
  function translateString(value){
    const raw=cleanVisibleText(value);
    if(!raw)return raw;
    const lookup=sourceMap(),lang=currentLang(),key=lookup[raw]||raw;
    return (dictionary[lang]&&dictionary[lang][key])||raw;
  }
  function replacePhrase(text,phrase,replacement){
    const escaped=phrase.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
    return text.replace(new RegExp(escaped,'g'),(match,offset)=>{
      // UI words must not match inside product brands such as iPhone.
      const before=text[offset-1]||'',after=text[offset+match.length]||'';
      if((/^[A-Za-z0-9_]/.test(phrase)&&/[A-Za-z0-9_]/.test(before))||
         (/[A-Za-z0-9_]$/.test(phrase)&&/[A-Za-z0-9_]/.test(after)))return match;
      return replacement;
    });
  }
  function translateText(value,lang,lookup){
    let text=cleanVisibleText(value);
    const key=lookup[text]||text;
    if(lookup[text]||dictionary.en[text])return dictionary[lang][key]||key;
    const counted=text.match(/^(.*?)\s+(\d+(?:\.\d+)?)$/);
    if(counted){const label=lookup[counted[1]]||counted[1];if(dictionary[lang][label])return dictionary[lang][label]+' '+counted[2];}
    // Canonicalise translated phrases before switching languages again.
    sourceMap();
    translationCache.canonical.forEach(([value,source])=>{
      if(text.includes(value))text=replacePhrase(text,value,source);
    });
    translationCache.phrases.forEach(phrase=>{
      const translated=(dictionary[lang]&&dictionary[lang][phrase])||phrase;
      if(translated!==phrase&&text.includes(phrase))text=replacePhrase(text,phrase,translated);
    });
    if(lang==="ms"){
      text=text
        .replace(/\bpaid\b/g,"dibayar")
        .replace(/\bopen\b/g,"dibuka")
        .replace(/\bBlue\b/g,"Biru")
        .replace(/\bRefund\b/g,"Bayaran Balik")
        .replace(/\bOrder\b/g,"Pesanan")
        .replace(/\bExpired\b/g,"Tamat tempoh");
    }
    return cleanVisibleText(text).replace(/Ambil Hantariri/g,"Ambil Sendiri");
  }
  function applyLanguage(){
    languageObserver?.disconnect();
    try{
    const lang=currentLang(),lookup=sourceMap();
    if(document.documentElement.lang!==lang)document.documentElement.lang=lang;
    document.querySelectorAll('select option:not([value])').forEach(option=>{
      const value=option.value;
      option.setAttribute('value',lookup[value]||value);
    });
    document.querySelectorAll("#langToggle,.buyer-lang-toggle").forEach(button=>{if(button.textContent!==labels[lang])button.textContent=labels[lang]});
    const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode(node){if(!node.nodeValue.trim())return NodeFilter.FILTER_REJECT;if(node.parentElement&&["SCRIPT","STYLE","TEXTAREA"].includes(node.parentElement.tagName))return NodeFilter.FILTER_REJECT;return NodeFilter.FILTER_ACCEPT;}});
    const nodes=[];while(walker.nextNode())if(!walker.currentNode.parentElement?.closest('.name,.shop,[data-home-localized],[translate="no"],[data-no-translate]'))nodes.push(walker.currentNode);
    nodes.forEach(node=>{const raw=node.nodeValue.trim(),next=translateText(raw,lang,lookup);if(next!==raw)node.nodeValue=node.nodeValue.replace(raw,next)});
    document.querySelectorAll("input[placeholder],textarea[placeholder]").forEach(el=>{const raw=el.getAttribute("placeholder"),key=lookup[raw]||raw,next=(dictionary[lang]&&dictionary[lang][key])||raw;if(next!==raw)el.setAttribute("placeholder",next)});
    }finally{languageObserver?.observe(document.documentElement,languageObserverOptions)}
  }
  function ensureLanguageButton(){
    const existing=document.querySelector("#langToggle,.buyer-lang-toggle");
    if(existing){existing.onclick=cycleLanguage;return}
    const button=document.createElement("button");
    button.type="button";button.className="buyer-lang-toggle";button.onclick=cycleLanguage;
    const brand=document.querySelector(".brand");
    if(brand&&brand.parentElement)brand.parentElement.appendChild(button);else document.body.prepend(button);
  }
  function cycleLanguage(){
    const lang=currentLang(),next=lang==="ms"?"en":lang==="en"?"zh":"ms";
    localStorage.setItem(LANG_KEY,next);
    localStorage.setItem(BUYER_LANG_VERSION_KEY,BUYER_LANG_VERSION);
    if(window.currentLang!==undefined)window.currentLang=next;
    window.dispatchEvent(new CustomEvent('pm-language-change',{detail:{language:next}}));
    if(typeof window.pmRefreshBuyerLanguage==="function")window.pmRefreshBuyerLanguage(next);
    applyLanguage();
  }
  function addSellerSwitch(){
    if(document.querySelector(".pm-seller-switch"))return;
    const holder=mobileHolder();
    const btn=document.createElement("button");
    btn.type="button";btn.className="pm-seller-switch";btn.textContent=translateString("Switch to Seller");
    btn.onclick=()=>{location.href='become-seller.html'};
    holder.appendChild(btn);
  }
  function addPolicyLink(){
    if(document.querySelector(".pm-policy-link"))return;
    const holder=mobileHolder();
    const link=document.createElement("a");
    link.className="pm-policy-link";link.href="policies.html";link.textContent=translateString("Policies");
    holder.appendChild(link);
  }
  function mobileHolder(){
    if(!document.body.classList.contains("buyer-home")||window.matchMedia("(max-width:760px)").matches){
      let holder=document.querySelector(".pm-mobile-links");
      if(!holder){
        holder=document.createElement("div");
        holder.className="pm-mobile-links";
        const nav=document.querySelector(".bottom-nav");
        if(nav&&nav.parentNode)nav.parentNode.insertBefore(holder,nav);
        else document.body.appendChild(holder);
      }
      return holder;
    }
    return document.body;
  }
  function add(target,count){
    document.querySelectorAll(target).forEach(el=>{
      let b=el.querySelector(".pm-badge");if(!b){b=document.createElement("span");b.className="pm-badge";el.appendChild(b)}
      b.textContent=count>99?"99+":count;b.classList.toggle("hide",!count);
    });
  }
  async function load(){
    try{
      if(!token())return;
      const r=await fetch(API+"/api/notifications",{headers:{Authorization:"Bearer "+token()}});
      const d=await r.json();const rows=(d.notifications||[]).filter(n=>!Number(n.read_at||0));
      const count=fn=>rows.filter(fn).length;
      add('a[href="notifications.html"],button[onclick*="notifications.html"]',rows.length);
      add('button[onclick*="orders.html"],a[href="orders.html"]',count(n=>["order","payment"].includes(n.type)||String(n.target_url||"").includes("orders")));
      add('button[onclick*="returns.html"],a[href="returns.html"]',count(n=>n.type==="return"||String(n.target_url||"").includes("returns")));
      add('button[onclick*="chat.html"],a[href="chat.html"]',count(n=>n.type==="message"||String(n.target_url||"").includes("chat")));
      add('button[onclick*="support.html"],a[href="support.html"]',count(n=>n.type==="support"||String(n.target_url||"").includes("support")));
    }catch(e){}
  }
  function setupLiveNotifications(){
    window.addEventListener('pm-chat-read',load);
    const start=()=>window.PMNotify&&window.PMNotify.start({role:"buyer",api:API,token:token});
    if(window.PMNotify){start();return}
    if(document.querySelector('script[data-pm-notify]'))return;
    const script=document.createElement("script");
    script.src="../pm-notify.js?v=20260904t";
    script.dataset.pmNotify="1";
    script.onload=start;
    document.head.appendChild(script);
  }
  function init(){ensureLanguageButton();addSellerSwitch();addPolicyLink();applyLanguage();setupLiveNotifications();setTimeout(()=>{load();applyLanguage()},300)}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
  let languageTimer=0;
  languageObserver=new MutationObserver(()=>{clearTimeout(languageTimer);languageTimer=setTimeout(applyLanguage,120)});
  languageObserver.observe(document.documentElement,languageObserverOptions);
})();

