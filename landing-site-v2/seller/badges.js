(function(){
  const LANG_KEY="pasarmalam-lang";
  const labels={ms:"Bahasa: Melayu",en:"Language: English",zh:"\u8bed\u8a00\uff1a\u4e2d\u6587"};
  const dictionary={
    ms:{"Seller Centre":"Pusat Penjual","Dashboard":"Papan Pemuka","Sign In":"Log Masuk","Register Seller":"Daftar Penjual","Business Verification":"Pengesahan Perniagaan","Products":"Produk","Add Product":"Tambah Produk","AI Listing Helper":"Pembantu AI Listing","Orders":"Pesanan","Returns":"Pulangan","Messages":"Mesej","Logistics":"Logistik","Wallet":"Dompet","Campaigns":"Promosi","Reviews":"Ulasan","Performance":"Prestasi","Notifications":"Notifikasi","Support":"Sokongan","Settings":"Tetapan","Policies":"Polisi","Menu":"Menu","Close":"Tutup","Merchant Dashboard":"Papan Pemuka Penjual","Manage listings, orders, returns, chat, logistics and payouts.":"Urus listing, pesanan, pulangan, chat, logistik dan bayaran penjual.","Search product, category or shop":"Cari produk, kategori atau kedai","Register":"Daftar","AI Helper":"Pembantu AI","PasarMalam mobile app":"Aplikasi mudah alih PasarMalam","Install PasarMalam from Google Play.":"Pasang PasarMalam daripada Google Play.","Professional seller workspace for PasarMalam merchants":"Ruang kerja penjual profesional untuk peniaga PasarMalam","Track sales, publish products with photos, manage shipping, reply to buyers and handle refunds from one dashboard.":"Jejaki jualan, terbitkan produk dengan foto, urus penghantaran, balas pembeli dan kendalikan bayaran balik dalam satu papan pemuka.","Live Products":"Produk Aktif","Gross Sales":"Jualan Kasar","Store Rating":"Rating Kedai","Product Management":"Pengurusan Produk","Order Processing":"Proses Pesanan","Logistics / AWB":"Logistik / AWB","Campaign Tools":"Alat Promosi","Product Listings":"Listing Produk","Open Products":"Buka Produk","Wallet / Settlement":"Dompet / Settlement","Refresh":"Segar Semula","Orders To Handle":"Pesanan Untuk Diurus","Open Orders":"Buka Pesanan","Returns / Disputes":"Pulangan / Pertikaian","Open Returns":"Buka Pulangan","Buyer Messages":"Mesej Pembeli","Reply":"Balas","Logistics Rate":"Kadar Logistik","View":"Lihat"},
    en:{},
    zh:{"Menu":"\u83dc\u5355","Close":"\u5173\u95ed","Register":"\u6ce8\u518c","AI Listing Helper":"AI \u5546\u54c1\u52a9\u624b","AI Helper":"AI \u52a9\u624b","PasarMalam mobile app":"PasarMalam \u624b\u673a\u5e94\u7528","Install PasarMalam from Google Play.":"\u4ece Google Play \u5b89\u88c5 PasarMalam\u3002","Professional seller workspace for PasarMalam merchants":"PasarMalam \u5546\u5bb6\u4e13\u7528\u5356\u5bb6\u5de5\u4f5c\u53f0","Track sales, publish products with photos, manage shipping, reply to buyers and handle refunds from one dashboard.":"\u5728\u4e00\u4e2a\u4eea\u8868\u677f\u8ddf\u8e2a\u9500\u552e\u3001\u53d1\u5e03\u5546\u54c1\u3001\u7ba1\u7406\u914d\u9001\u3001\u56de\u590d\u4e70\u5bb6\u548c\u5904\u7406\u9000\u6b3e\u3002","Live Products":"\u5728\u552e\u5546\u54c1","Gross Sales":"\u603b\u9500\u552e\u989d","Store Rating":"\u5e97\u94fa\u8bc4\u5206","Product Management":"\u5546\u54c1\u7ba1\u7406","Order Processing":"\u8ba2\u5355\u5904\u7406","Logistics / AWB":"\u7269\u6d41 / AWB","Campaign Tools":"\u4fc3\u9500\u5de5\u5177","Product Listings":"\u5546\u54c1\u5217\u8868","Open Products":"\u6253\u5f00\u5546\u54c1","Wallet / Settlement":"\u94b1\u5305 / \u7ed3\u7b97","Refresh":"\u5237\u65b0","Orders To Handle":"\u5f85\u5904\u7406\u8ba2\u5355","Open Orders":"\u6253\u5f00\u8ba2\u5355","Returns / Disputes":"\u9000\u8d27 / \u7ea0\u7eb7","Open Returns":"\u6253\u5f00\u9000\u8d27","Buyer Messages":"\u4e70\u5bb6\u6d88\u606f","Reply":"\u56de\u590d","Logistics Rate":"\u7269\u6d41\u8d39\u7387","View":"\u67e5\u770b"}
  };
  Object.assign(dictionary.ms,{'Pickup Location':'Lokasi Pengambilan','Back':'Kembali','Pickup address':'Alamat pengambilan','Use current location':'Gunakan lokasi semasa','Latitude':'Latitud','Longitude':'Longitud','Local delivery area':'Kawasan penghantaran tempatan','Select area':'Pilih kawasan','Vehicle for shop packages':'Kenderaan untuk bungkusan kedai','Select vehicle':'Pilih kenderaan','I confirm the coordinates match the pickup address.':'Saya sahkan koordinat sepadan dengan alamat pengambilan.','Save location':'Simpan lokasi','Location unavailable.':'Lokasi tidak tersedia.','Finding location...':'Mencari lokasi...','Location access denied. Enter the address coordinates.':'Lokasi tidak dibenarkan. Masukkan koordinat alamat.','Pickup location saved.':'Lokasi pengambilan disimpan.'});
  Object.assign(dictionary.zh,{'Pickup Location':'取货地点','Back':'返回','Pickup address':'取货地址','Use current location':'使用当前位置','Latitude':'纬度','Longitude':'经度','Local delivery area':'本地配送区域','Select area':'选择区域','Vehicle for shop packages':'店铺包裹配送车辆','Select vehicle':'选择车辆','I confirm the coordinates match the pickup address.':'我确认坐标与取货地址一致。','Save location':'保存地点','Location unavailable.':'无法获取位置。','Finding location...':'正在定位...','Location access denied. Enter the address coordinates.':'位置权限被拒绝。请输入地址坐标。','Pickup location saved.':'取货地点已保存。'});
  Object.assign(dictionary.ms,{'Unit / floor (optional)':'Unit / tingkat (pilihan)','Local delivery settings (optional)':'Tetapan penghantaran tempatan (pilihan)','Select an address from the suggestions.':'Pilih alamat daripada cadangan.','Confirming address...':'Mengesahkan alamat...','Select a matching Malaysian address from the suggestions.':'Pilih alamat Malaysia yang sepadan daripada cadangan.','Choose an address in Malaysia.':'Pilih alamat di Malaysia.','Location access denied. Search for your address instead.':'Lokasi tidak dibenarkan. Cari alamat anda.','Address search is unavailable. Please try again later.':'Carian alamat tidak tersedia. Sila cuba lagi nanti.'});
  Object.assign(dictionary.zh,{'Unit / floor (optional)':'单元 / 楼层（可选）','Local delivery settings (optional)':'本地配送设置（可选）','Select an address from the suggestions.':'请从建议中选择地址。','Confirming address...':'正在确认地址...','Select a matching Malaysian address from the suggestions.':'请从建议中选择匹配的马来西亚地址。','Choose an address in Malaysia.':'请选择马来西亚的地址。','Location access denied. Search for your address instead.':'位置权限被拒绝。请搜索您的地址。','Address search is unavailable. Please try again later.':'地址搜索暂不可用。请稍后重试。'});
  Object.keys(dictionary.ms).forEach(key=>{dictionary.en[key]=key});
  Object.assign(dictionary.ms,{"Launch Commission Structure":"Struktur Komisen Pelancaran","No RM0.50 order fee during launch":"Tiada yuran pesanan RM0.50 semasa pelancaran","Seller Type":"Jenis Penjual","Commission":"Komisen","New seller first 30 days":"Penjual baharu 30 hari pertama","Basic seller after 30 days":"Penjual asas selepas 30 hari","Verified SSM seller":"Penjual SSM disahkan","High-volume seller":"Penjual volume tinggi","Fixed platform/order fee":"Yuran tetap platform/pesanan","3% negotiated":"3% boleh dirunding","RM0.00 for launch":"RM0.00 semasa pelancaran","Product":"Produk","Price":"Harga","Stock":"Stok","Status":"Status","Action":"Tindakan","New":"Baharu","Used":"Terpakai","Edit":"Edit","Response Rate":"Kadar Respons","Late Shipment":"Penghantaran Lewat","Cancellation":"Pembatalan","Batallation":"Pembatalan","Wallet / Settlement":"Dompet / Penyelesaian","Settlement Records":"Rekod Penyelesaian Bayaran","Completed paid orders only":"Pesanan berbayar yang selesai sahaja","No orders yet.":"Belum ada pesanan.","No return requests.":"Belum ada permintaan pulangan.","No messages.":"Belum ada mesej.","No campaigns yet.":"Belum ada promosi.","No reviews yet.":"Belum ada ulasan.","Open":"Buka","Save":"Simpan","Send":"Hantar","Submit":"Hantar","Cancel":"Batal","Delete":"Padam"});
  Object.assign(dictionary.zh,{"Launch Commission Structure":"\u4e0a\u7ebf\u4f63\u91d1\u7ed3\u6784","No RM0.50 order fee during launch":"\u4e0a\u7ebf\u671f\u95f4\u65e0 RM0.50 \u8ba2\u5355\u8d39","Seller Type":"\u5356\u5bb6\u7c7b\u578b","Commission":"\u4f63\u91d1","New seller first 30 days":"\u65b0\u5356\u5bb6\u9996 30 \u5929","Basic seller after 30 days":"30 \u5929\u540e\u57fa\u672c\u5356\u5bb6","Verified SSM seller":"\u5df2\u9a8c\u8bc1 SSM \u5356\u5bb6","High-volume seller":"\u9ad8\u9500\u91cf\u5356\u5bb6","Fixed platform/order fee":"\u56fa\u5b9a\u5e73\u53f0/\u8ba2\u5355\u8d39","3% negotiated":"3% \u53ef\u534f\u5546","RM0.00 for launch":"\u4e0a\u7ebf\u671f\u95f4 RM0.00","Product":"\u5546\u54c1","Price":"\u4ef7\u683c","Stock":"\u5e93\u5b58","Status":"\u72b6\u6001","Action":"\u64cd\u4f5c","New":"\u65b0\u54c1","Used":"\u4e8c\u624b","Edit":"\u7f16\u8f91","Response Rate":"\u54cd\u5e94\u7387","Late Shipment":"\u5ef6\u8fdf\u53d1\u8d27","Cancellation":"\u53d6\u6d88","Batallation":"\u53d6\u6d88","Wallet / Settlement":"\u94b1\u5305 / \u7ed3\u7b97","Settlement Records":"\u7ed3\u7b97\u8bb0\u5f55","Completed paid orders only":"\u4ec5\u5df2\u5b8c\u6210\u4ed8\u6b3e\u7684\u8ba2\u5355","No orders yet.":"\u6682\u65e0\u8ba2\u5355\u3002","No return requests.":"\u6682\u65e0\u9000\u8d27\u7533\u8bf7\u3002","No messages.":"\u6682\u65e0\u6d88\u606f\u3002","No campaigns yet.":"\u6682\u65e0\u4fc3\u9500\u3002","No reviews yet.":"\u6682\u65e0\u8bc4\u4ef7\u3002","Open":"\u6253\u5f00","Save":"\u4fdd\u5b58","Send":"\u53d1\u9001","Submit":"\u63d0\u4ea4","Cancel":"\u53d6\u6d88","Delete":"\u5220\u9664"});
  Object.assign(dictionary.ms,{"Store Profile":"Profil Kedai","Seller Sign In":"Log Masuk Penjual","Login with your registered seller email.":"Log masuk dengan emel penjual berdaftar.","Approved sellers only":"Penjual diluluskan sahaja","Email":"Emel","Password":"Kata laluan","New Seller?":"Penjual baharu?","Admin approval required":"Kelulusan admin diperlukan","Seller Registration":"Pendaftaran Penjual","Email OTP, compulsory identity, and payout bank details. Business registration can be completed later.":"OTP emel, identiti wajib dan butiran bank payout. Pendaftaran perniagaan boleh dilengkapkan kemudian.","Account Verification":"Pengesahan Akaun","Step 1":"Langkah 1","Send Email OTP":"Hantar OTP Emel","Verify OTP":"Sahkan OTP","Identity Verification":"Pengesahan Identiti","Compulsory":"Wajib","Manage stock, variants, images, weight and pricing.":"Urus stok, variasi, imej, berat dan harga.","Listing Quality":"Kualiti Listing","Missing Dimensions":"Dimensi Tidak Lengkap","Low Stock":"Stok Rendah","Preferred Eligible":"Layak Preferred","Listing Tasks":"Tugas Listing","Unpaid":"Belum Dibayar","To Pack":"Perlu Dibungkus","Payment pending":"Bayaran belum selesai","Waiting for gateway confirmation.":"Menunggu pengesahan gateway.","Returns / Refund / Change Goods":"Pulangan / Refund / Tukar Barang","Refunded":"Telah Direfund","Dispute":"Pertikaian","Case closed.":"Kes ditutup.","Use Lalamove Instant or Lalamove Regular for now.":"Gunakan Lalamove Segera atau Lalamove Biasa buat masa ini.","Wallet / Payout":"Dompet / Payout","Seller earnings, settlement and launch commission policy.":"Pendapatan penjual, settlement dan polisi komisen pelancaran.","Gross Completed Sales":"Jualan Selesai Kasar","Platform Commission":"Komisen Platform","Seller Earnings":"Pendapatan Penjual","Pending Payout":"Payout Belum Selesai","Voucher Usage":"Penggunaan Voucher","Campaign Eligible":"Layak Promosi","Ads Conversion":"Penukaran Iklan","Free Shipping":"Penghantaran Percuma","Campaign Checklist":"Senarai Semak Promosi","Seller Performance":"Prestasi Penjual","Improvement Tasks":"Tugas Penambahbaikan","Keep response rate above 90%.":"Kekalkan kadar respons melebihi 90%.","Open Ticket":"Buka Tiket","Category":"Kategori","Payout":"Payout","Order":"Pesanan","Product Listing":"Listing Produk","Technical":"Teknikal","Priority":"Keutamaan","Store Settings":"Tetapan Kedai","Payout Profile":"Profil Payout","Blocked":"Disekat","Identity":"Identiti","Missing":"Tidak Lengkap","Bank Match":"Padanan Bank","Shop name":"Nama kedai","Phone":"Telefon","Pickup address":"Alamat pickup","Seller Agreement & Commission Policy":"Perjanjian Penjual & Polisi Komisen","Operational rules for PasarMalam merchants.":"Peraturan operasi untuk peniaga PasarMalam.","Seller Agreement":"Perjanjian Penjual"});
  Object.assign(dictionary.ms,{"Seller sign-in required":"Log masuk penjual diperlukan","Please sign in before opening seller orders, products, returns, wallet, messages, logistics or settings.":"Sila log masuk sebelum membuka pesanan, produk, pulangan, dompet, mesej, logistik atau tetapan penjual.","Please sign in as seller first.":"Sila log masuk sebagai penjual dahulu.","Sign in as a seller to continue.":"Log masuk sebagai penjual untuk teruskan.","Request failed":"Permintaan gagal","Product not found.":"Produk tidak dijumpai.","Seller response":"Respons penjual","Send Response":"Hantar Respons","Sending...":"Sedang dihantar...","Response sent.":"Respons dihantar.","Profile saved.":"Profil disimpan.","Payout profile saved. Admin can now review payout.":"Profil payout disimpan. Admin kini boleh menyemak payout.","Identity name is required.":"Nama identiti diperlukan.","Identity type is required.":"Jenis identiti diperlukan.","Identity number is required.":"Nombor identiti diperlukan.","Bank name is required.":"Nama bank diperlukan.","Bank account holder name is required.":"Nama pemegang akaun bank diperlukan.","Bank account number is required.":"Nombor akaun bank diperlukan.","Bank account holder name must match identity name.":"Nama pemegang akaun bank mesti sepadan dengan nama identiti.","Business type is required for SSM submission.":"Jenis perniagaan diperlukan untuk penghantaran SSM.","SSM number is required for business verification.":"Nombor SSM diperlukan untuk pengesahan perniagaan.","Please upload SSM certificate/photo.":"Sila muat naik sijil/foto SSM.","Submitting for admin review...":"Sedang dihantar untuk semakan admin...","Submitted. Admin will review your SSM.":"Telah dihantar. Admin akan menyemak SSM anda.","Upload failed":"Muat naik gagal","Product updated.":"Produk dikemas kini.","Product deleted.":"Produk dipadam.","Delete this product?":"Padam produk ini?","Campaign name and value are required.":"Nama promosi dan nilai diperlukan.","No return request.":"Tiada permintaan pulangan.","Dispute:":"Pertikaian:","Refund completed. Payout for this order remains blocked.":"Refund selesai. Payout untuk pesanan ini kekal disekat.","Case closed. Seller response is locked.":"Kes ditutup. Respons penjual dikunci."});
  Object.assign(dictionary.ms,{"Sign in with email":"Log masuk dengan emel","Seller registration requires email OTP, identity details and bank payout account. SSM can be uploaded later.":"Pendaftaran penjual memerlukan OTP emel, butiran identiti dan akaun bank payout. SSM boleh dimuat naik kemudian.","Apply as Seller":"Mohon Sebagai Penjual","Upload SSM Later":"Muat Naik SSM Kemudian","Change Password":"Tukar Kata Laluan","For logged-in sellers":"Untuk penjual yang telah log masuk","Current password":"Kata laluan semasa","New password, min 8 chars":"Kata laluan baharu, minimum 8 aksara"});
  Object.assign(dictionary.ms,{
    "Product List":"Senarai Produk","Product Information":"Maklumat Produk","Product name":"Nama produk","Price RM":"Harga RM","Phones":"Telefon","Chargers":"Pengecas","Electronics":"Elektronik","Car Parts":"Alat Ganti Kereta","Hardware":"Perkakasan","Stationery":"Alat Tulis","Toys":"Mainan","Shoes":"Kasut","Clothes":"Pakaian","Meals":"Hidangan","Street Food":"Makanan Jalanan","Food":"Makanan","Drinks":"Minuman","Fixed":"Tetap","Negotiable":"Boleh Nego","Variants: size,color,model":"Variasi: saiz, warna, model","Weight KG":"Berat KG","Standard Rider":"Lalamove Biasa","Express Rider":"Lalamove Segera","In-Store Pickup":"Ambil Sendiri","Bulky Item":"Barang Besar","Seller Own Fleet":"Penghantaran Penjual","Warranty / return rule":"Waranti / peraturan pulangan","Choose from device":"Pilih dari peranti","Take a photo":"Ambil foto","Description":"Penerangan","Publish Product":"Terbitkan Produk",
    "Delivered":"Diterima","Completed":"Selesai","Cancelled":"Dibatalkan","Save Update":"Simpan Kemas Kini","Detail":"Butiran","Tracking / rider note":"Nota tracking / rider","Payment pending. Do not pack yet.":"Bayaran belum selesai. Jangan bungkus lagi.","Mark Shipped":"Tanda Dihantar","Mark Delivered":"Tanda Diterima","Complete":"Selesaikan","No orders in this tab.":"Tiada pesanan dalam tab ini.",
    "Required":"Diperlukan","Not matched":"Tidak sepadan","not submitted":"Belum dihantar","Optional":"Pilihan","Current Status":"Status Semasa","Requirement":"Keperluan","Full Payout":"Payout Penuh","Official Badge":"Lencana Rasmi","After review":"Selepas semakan","After SSM":"Selepas SSM","Later":"Kemudian","Open SSM Verification":"Buka Pengesahan SSM","Default shipping: Standard Rider":"Penghantaran lalai: Lalamove Biasa","Return window: platform policy after delivery.":"Tempoh pulangan: polisi platform selepas penghantaran.","Price negotiation: controlled per listing.":"Rundingan harga: dikawal setiap listing.","Seller own fleet: available in logistics options.":"Penghantaran penjual: tersedia dalam pilihan logistik."
  });
  Object.assign(dictionary.zh,{"Seller Centre":"\u5356\u5bb6\u4e2d\u5fc3","Dashboard":"\u4eea\u8868\u677f","Sign In":"\u767b\u5f55","Register Seller":"\u6ce8\u518c\u5356\u5bb6","Business Verification":"\u5546\u5bb6\u9a8c\u8bc1","Products":"\u5546\u54c1","Add Product":"\u6dfb\u52a0\u5546\u54c1","Orders":"\u8ba2\u5355","Returns":"\u9000\u8d27","Messages":"\u6d88\u606f","Logistics":"\u7269\u6d41","Wallet":"\u94b1\u5305","Campaigns":"\u4fc3\u9500","Reviews":"\u8bc4\u4ef7","Performance":"\u8868\u73b0","Notifications":"\u901a\u77e5","Support":"\u652f\u6301","Settings":"\u8bbe\u7f6e","Policies":"\u653f\u7b56","Launch Commission Structure":"\u4e0a\u7ebf\u4f63\u91d1\u7ed3\u6784","Seller Type":"\u5356\u5bb6\u7c7b\u578b","Commission":"\u4f63\u91d1","Product":"\u5546\u54c1","Price":"\u4ef7\u683c","Stock":"\u5e93\u5b58","Status":"\u72b6\u6001","Action":"\u64cd\u4f5c","New":"\u65b0\u54c1","Used":"\u4e8c\u624b","Edit":"\u7f16\u8f91","Open":"\u6253\u5f00","Save":"\u4fdd\u5b58","Send":"\u53d1\u9001","Submit":"\u63d0\u4ea4","Cancel":"\u53d6\u6d88","Delete":"\u5220\u9664","Store Profile":"\u5e97\u94fa\u8d44\u6599","Seller Sign In":"\u5356\u5bb6\u767b\u5f55","Email":"\u7535\u90ae","Password":"\u5bc6\u7801","Seller Registration":"\u5356\u5bb6\u6ce8\u518c","Account Verification":"\u8d26\u6237\u9a8c\u8bc1","Send Email OTP":"\u53d1\u9001\u7535\u90ae OTP","Verify OTP":"\u9a8c\u8bc1 OTP","Store Settings":"\u5e97\u94fa\u8bbe\u7f6e","Wallet / Payout":"\u94b1\u5305 / \u63d0\u6b3e","Seller Performance":"\u5356\u5bb6\u8868\u73b0","Open Ticket":"\u521b\u5efa\u5de5\u5355","Category":"\u5206\u7c7b","Priority":"\u4f18\u5148\u7ea7"});
  Object.assign(dictionary.zh,{"Seller sign-in required":"\u9700\u8981\u5356\u5bb6\u767b\u5f55","Please sign in before opening seller orders, products, returns, wallet, messages, logistics or settings.":"\u8bf7\u5148\u767b\u5f55\uff0c\u7136\u540e\u518d\u6253\u5f00\u5356\u5bb6\u8ba2\u5355\u3001\u5546\u54c1\u3001\u9000\u8d27\u3001\u94b1\u5305\u3001\u6d88\u606f\u3001\u7269\u6d41\u6216\u8bbe\u7f6e\u3002","Please sign in as seller first.":"\u8bf7\u5148\u4ee5\u5356\u5bb6\u8eab\u4efd\u767b\u5f55\u3002","Sign in as a seller to continue.":"\u8bf7\u4ee5\u5356\u5bb6\u8eab\u4efd\u767b\u5f55\u4ee5\u7ee7\u7eed\u3002","Request failed":"\u8bf7\u6c42\u5931\u8d25","Product not found.":"\u672a\u627e\u5230\u5546\u54c1\u3002","Seller response":"\u5356\u5bb6\u56de\u590d","Send Response":"\u53d1\u9001\u56de\u590d","Sending...":"\u53d1\u9001\u4e2d...","Response sent.":"\u56de\u590d\u5df2\u53d1\u9001\u3002","Profile saved.":"\u8d44\u6599\u5df2\u4fdd\u5b58\u3002","Payout profile saved. Admin can now review payout.":"\u63d0\u6b3e\u8d44\u6599\u5df2\u4fdd\u5b58\u3002\u7ba1\u7406\u5458\u73b0\u5728\u53ef\u4ee5\u5ba1\u6838\u63d0\u6b3e\u3002","Identity name is required.":"\u9700\u8981\u8eab\u4efd\u59d3\u540d\u3002","Identity type is required.":"\u9700\u8981\u8eab\u4efd\u7c7b\u578b\u3002","Identity number is required.":"\u9700\u8981\u8eab\u4efd\u8bc1\u53f7\u7801\u3002","Bank name is required.":"\u9700\u8981\u94f6\u884c\u540d\u79f0\u3002","Bank account holder name is required.":"\u9700\u8981\u94f6\u884c\u8d26\u6237\u6301\u6709\u4eba\u59d3\u540d\u3002","Bank account number is required.":"\u9700\u8981\u94f6\u884c\u8d26\u53f7\u3002","Bank account holder name must match identity name.":"\u94f6\u884c\u8d26\u6237\u6301\u6709\u4eba\u59d3\u540d\u5fc5\u987b\u4e0e\u8eab\u4efd\u59d3\u540d\u4e00\u81f4\u3002","Business type is required for SSM submission.":"SSM \u63d0\u4ea4\u9700\u8981\u4e1a\u52a1\u7c7b\u578b\u3002","SSM number is required for business verification.":"\u5546\u4e1a\u9a8c\u8bc1\u9700\u8981 SSM \u53f7\u7801\u3002","Please upload SSM certificate/photo.":"\u8bf7\u4e0a\u4f20 SSM \u8bc1\u4e66/\u7167\u7247\u3002","Submitting for admin review...":"\u6b63\u5728\u63d0\u4ea4\u7ba1\u7406\u5458\u5ba1\u6838...","Submitted. Admin will review your SSM.":"\u5df2\u63d0\u4ea4\u3002\u7ba1\u7406\u5458\u5c06\u5ba1\u6838\u60a8\u7684 SSM\u3002","Upload failed":"\u4e0a\u4f20\u5931\u8d25","Product updated.":"\u5546\u54c1\u5df2\u66f4\u65b0\u3002","Product deleted.":"\u5546\u54c1\u5df2\u5220\u9664\u3002","Delete this product?":"\u5220\u9664\u6b64\u5546\u54c1\uff1f","Campaign name and value are required.":"\u9700\u8981\u4fc3\u9500\u540d\u79f0\u548c\u6570\u503c\u3002","No return request.":"\u6682\u65e0\u9000\u8d27\u7533\u8bf7\u3002","Dispute:":"\u7ea0\u7eb7\uff1a","Refund completed. Payout for this order remains blocked.":"\u9000\u6b3e\u5df2\u5b8c\u6210\u3002\u6b64\u8ba2\u5355\u7684\u63d0\u6b3e\u4ecd\u88ab\u9501\u5b9a\u3002","Case closed. Seller response is locked.":"\u6848\u4ef6\u5df2\u5173\u95ed\u3002\u5356\u5bb6\u56de\u590d\u5df2\u9501\u5b9a\u3002"});
  Object.assign(dictionary.zh,{"Login with your registered seller email.":"\u4f7f\u7528\u5df2\u6ce8\u518c\u7684\u5356\u5bb6\u7535\u90ae\u767b\u5f55\u3002","Sign in with email":"\u7528\u7535\u90ae\u767b\u5f55","Approved sellers only":"\u4ec5\u9650\u5df2\u6279\u51c6\u7684\u5356\u5bb6","New Seller?":"\u65b0\u5356\u5bb6\uff1f","Admin approval required":"\u9700\u8981\u7ba1\u7406\u5458\u6279\u51c6","Seller registration requires email OTP, identity details and bank payout account. SSM can be uploaded later.":"\u5356\u5bb6\u6ce8\u518c\u9700\u8981\u7535\u90ae OTP\u3001\u8eab\u4efd\u8d44\u6599\u548c\u94f6\u884c\u63d0\u6b3e\u8d26\u6237\u3002SSM \u53ef\u4ee5\u7a0d\u540e\u4e0a\u4f20\u3002","Apply as Seller":"\u7533\u8bf7\u6210\u4e3a\u5356\u5bb6","Upload SSM Later":"\u7a0d\u540e\u4e0a\u4f20 SSM","Change Password":"\u66f4\u6539\u5bc6\u7801","For logged-in sellers":"\u4f9b\u5df2\u767b\u5f55\u5356\u5bb6\u4f7f\u7528","Current password":"\u5f53\u524d\u5bc6\u7801","New password, min 8 chars":"\u65b0\u5bc6\u7801\uff0c\u81f3\u5c11 8 \u4e2a\u5b57\u7b26","Seller account required.":"\u9700\u8981\u5356\u5bb6\u8d26\u6237\u3002","Signing in...":"\u767b\u5f55\u4e2d..."});
  Object.assign(dictionary.zh,{
    "Product List":"商品列表","Product Information":"商品信息","Product name":"商品名称","Price RM":"价格 RM","Phones":"手机","Chargers":"充电器","Electronics":"电子产品","Car Parts":"汽车零件","Hardware":"五金","Stationery":"文具","Toys":"玩具","Shoes":"鞋","Clothes":"服装","Meals":"餐食","Street Food":"街头美食","Food":"食品","Drinks":"饮料","Fixed":"固定价","Negotiable":"可议价","Variants: size,color,model":"规格：尺码、颜色、型号","Weight KG":"重量 KG","Standard Rider":"Lalamove 普通","Express Rider":"Lalamove 即时","In-Store Pickup":"自取","Bulky Item":"大件商品","Seller Own Fleet":"卖家配送","Warranty / return rule":"保修 / 退货规则","Choose from device":"从设备选择","Take a photo":"拍照","Description":"描述","Publish Product":"发布商品",
    "Delivered":"已送达","Completed":"已完成","Cancelled":"已取消","Save Update":"保存更新","Detail":"详情","Tracking / rider note":"追踪 / 骑手备注","Payment pending. Do not pack yet.":"付款待确认。请勿打包。","Mark Shipped":"标记已发货","Mark Delivered":"标记已送达","Complete":"完成","No orders in this tab.":"此标签暂无订单。",
    "Required":"必填","Not matched":"不匹配","not submitted":"未提交","Optional":"可选","Current Status":"当前状态","Requirement":"要求","Full Payout":"完整提款","Official Badge":"官方徽章","After review":"审核后","After SSM":"SSM 后","Later":"稍后","Open SSM Verification":"打开 SSM 验证"
  });
  Object.keys(dictionary.ms).forEach(key=>{dictionary.en[key]=key});
  Object.assign(dictionary.zh,{
    "Product List":"\u5546\u54c1\u5217\u8868","Product Information":"\u5546\u54c1\u4fe1\u606f","Product name":"\u5546\u54c1\u540d\u79f0","Price RM":"RM \u4ef7\u683c","Phones":"\u7535\u8bdd","Chargers":"\u5145\u7535\u5668","Electronics":"\u7535\u5b50\u4ea7\u54c1","Car Parts":"\u6c7d\u8f66\u914d\u4ef6","Hardware":"\u4e94\u91d1","Stationery":"\u6587\u5177","Toys":"\u73a9\u5177","Shoes":"\u978b","Clothes":"\u670d\u88c5","Meals":"\u9910\u98df","Street Food":"\u8857\u5934\u7f8e\u98df","Food":"\u98df\u54c1","Drinks":"\u996e\u6599","Fixed":"\u56fa\u5b9a\u4ef7","Negotiable":"\u53ef\u8bae\u4ef7","Variants: size,color,model":"\u89c4\u683c\uff1a\u5c3a\u7801\u3001\u989c\u8272\u3001\u578b\u53f7","Weight KG":"KG \u91cd\u91cf","Standard Rider":"Lalamove \u666e\u901a","Express Rider":"Lalamove \u5373\u65f6","In-Store Pickup":"\u81ea\u53d6","Bulky Item":"\u5927\u4ef6\u5546\u54c1","Seller Own Fleet":"\u5356\u5bb6\u81ea\u9001","Warranty / return rule":"\u4fdd\u4fee / \u9000\u8d27\u89c4\u5219","Choose from device":"\u4ece\u8bbe\u5907\u9009\u62e9","Take a photo":"\u62cd\u7167","Description":"\u63cf\u8ff0","Publish Product":"\u53d1\u5e03\u5546\u54c1",
    "Delivered":"\u5df2\u9001\u8fbe","Completed":"\u5df2\u5b8c\u6210","Cancelled":"\u5df2\u53d6\u6d88","Save Update":"\u4fdd\u5b58\u66f4\u65b0","Detail":"\u8be6\u60c5","Tracking / rider note":"\u8ddf\u8e2a / \u9a91\u624b\u5907\u6ce8","Payment pending. Do not pack yet.":"\u4ed8\u6b3e\u5f85\u786e\u8ba4\u3002\u8bf7\u6682\u52ff\u6253\u5305\u3002","Mark Shipped":"\u6807\u8bb0\u5df2\u53d1\u8d27","Mark Delivered":"\u6807\u8bb0\u5df2\u9001\u8fbe","Complete":"\u5b8c\u6210","No orders in this tab.":"\u6b64\u6807\u7b7e\u6682\u65e0\u8ba2\u5355\u3002",
    "Required":"\u5fc5\u586b","Not matched":"\u4e0d\u5339\u914d","not submitted":"\u672a\u63d0\u4ea4","Optional":"\u53ef\u9009","Current Status":"\u5f53\u524d\u72b6\u6001","Requirement":"\u8981\u6c42","Full Payout":"\u5168\u989d\u63d0\u6b3e","Official Badge":"\u5b98\u65b9\u6807\u8bc6","After review":"\u5ba1\u6838\u540e","After SSM":"SSM \u540e","Later":"\u7a0d\u540e","Open SSM Verification":"\u6253\u5f00 SSM \u9a8c\u8bc1","Default shipping: Standard Rider":"\u9ed8\u8ba4\u914d\u9001\uff1aLalamove \u666e\u901a","Return window: platform policy after delivery.":"\u9000\u8d27\u671f\uff1a\u9001\u8fbe\u540e\u6309\u5e73\u53f0\u653f\u7b56\u3002","Price negotiation: controlled per listing.":"\u8bae\u4ef7\uff1a\u6bcf\u4e2a\u5546\u54c1\u5355\u72ec\u63a7\u5236\u3002","Seller own fleet: available in logistics options.":"\u5356\u5bb6\u81ea\u9001\uff1a\u53ef\u5728\u7269\u6d41\u9009\u9879\u4e2d\u9009\u62e9\u3002"
  });
  const formCopy={
  "My Shops": [
    "Kedai Saya",
    "\u6211\u7684\u5e97\u94fa"
  ],
  "Add Shop": [
    "Tambah Kedai",
    "\u6dfb\u52a0\u5e97\u94fa"
  ],
  "Branches": [
    "Cawangan",
    "\u5206\u5e97"
  ],
  "Switch to Buyer": [
    "Tukar ke Pembeli",
    "\u5207\u6362\u5230\u4e70\u5bb6"
  ],
  "Sign Out": [
    "Log Keluar",
    "\u9000\u51fa\u767b\u5f55"
  ],
  "Edit Product": [
    "Edit Produk",
    "\u7f16\u8f91\u5546\u54c1"
  ],
  "Listing Editor": [
    "Penyunting Produk",
    "\u5546\u54c1\u7f16\u8f91"
  ],
  "Save Changes": [
    "Simpan Perubahan",
    "\u4fdd\u5b58\u66f4\u6539"
  ],
  "Selling type": [
    "Jenis jualan",
    "\u9500\u552e\u7c7b\u578b"
  ],
  "Minimum order (units)": [
    "Pesanan minimum (unit)",
    "\u6700\u4f4e\u8ba2\u8d2d\u91cf\uff08\u4ef6\uff09"
  ],
  "Retail": [
    "Runcit",
    "\u96f6\u552e"
  ],
  "Bulk / Wholesale": [
    "Borong",
    "\u6279\u53d1"
  ],
  "Factory Direct": [
    "Kilang Terus",
    "\u5de5\u5382\u76f4\u4f9b"
  ],
  "Factory Sales": [
    "Jualan Kilang",
    "\u5de5\u5382\u76f4\u9500"
  ],
  "All listings": [
    "Semua produk",
    "\u5168\u90e8\u5546\u54c1"
  ],
  "Packed weight per item": [
    "Berat bungkusan seunit",
    "\u5355\u4ef6\u5305\u88c5\u91cd\u91cf"
  ],
  "Packed weight": [
    "Berat bungkusan",
    "\u5305\u88c5\u91cd\u91cf"
  ],
  "Weight unit": [
    "Unit berat",
    "\u91cd\u91cf\u5355\u4f4d"
  ],
  "Price per unit (RM)": [
    "Harga seunit (RM)",
    "\u5355\u4ef7\uff08RM\uff09"
  ],
  "Storage classification": [
    "Kategori penyimpanan",
    "\u50a8\u5b58\u7c7b\u522b"
  ],
  "Not specified": [
    "Tidak dinyatakan",
    "\u672a\u6307\u5b9a"
  ],
  "Shelf-stable groceries (no refrigeration)": [
    "Barangan runcit tahan simpan (tanpa penyejukan)",
    "\u5e38\u6e29\u98df\u54c1\uff08\u65e0\u9700\u51b7\u85cf\uff09"
  ],
  "Sealed canned drink (no refrigeration)": [
    "Minuman tin bertutup (tanpa penyejukan)",
    "\u5bc6\u5c01\u7f50\u88c5\u996e\u6599\uff08\u65e0\u9700\u51b7\u85cf\uff09"
  ],
  "Fresh / hot / chilled / frozen / perishable": [
    "Segar / panas / dingin / beku / mudah rosak",
    "\u751f\u9c9c\uff0f\u70ed\u98df\uff0f\u51b7\u85cf\uff0f\u51b7\u51bb\uff0f\u6613\u8150\u5546\u54c1"
  ],
  "Shop category": [
    "Kategori kedai",
    "\u5e97\u94fa\u7c7b\u522b"
  ],
  "Shop Settings": [
    "Tetapan Kedai",
    "\u5e97\u94fa\u8bbe\u7f6e"
  ],
  "Bulk orders: minimum 10 units.": [
    "Pesanan borong: minimum 10 unit.",
    "\u6279\u53d1\u8ba2\u5355\uff1a\u6700\u4f4e10\u4ef6\u3002"
  ],
  "Sellers may set a higher minimum.": [
    "Penjual boleh menetapkan minimum yang lebih tinggi.",
    "\u5356\u5bb6\u53ef\u8bbe\u7f6e\u66f4\u9ad8\u7684\u6700\u4f4e\u8ba2\u8d2d\u91cf\u3002"
  ],
  "Mandatory payment: direct bank transfer to TANITOOLUWA VENTURES at Public Bank.": [
    "Bayaran wajib: pindahan bank terus kepada TANITOOLUWA VENTURES di Public Bank.",
    "\u6307\u5b9a\u4ed8\u6b3e\u65b9\u5f0f\uff1a\u76f4\u63a5\u94f6\u884c\u8f6c\u8d26\u81f3TANITOOLUWA VENTURES\u7684Public Bank\u8d26\u6237\u3002"
  ],
  "Billplz, cash and pay on arrival are not available for bulk orders.": [
    "Billplz, tunai dan bayaran semasa ketibaan tidak tersedia untuk pesanan borong.",
    "\u6279\u53d1\u8ba2\u5355\u4e0d\u652f\u6301Billplz\u3001\u73b0\u91d1\u6216\u8d27\u5230\u4ed8\u6b3e\u3002"
  ],
  "Local bulk: 5% commission from the first sale. Factory Direct: minimum 500 units (or higher), 3% commission from the first sale. Factory orders also require the company Public Bank transfer.": [
    "Borong tempatan: komisen 5% daripada jualan pertama. Kilang Terus: minimum 500 unit (atau lebih), komisen 3% daripada jualan pertama. Pesanan kilang juga wajib menggunakan pindahan ke akaun Public Bank syarikat.",
    "\u672c\u5730\u6279\u53d1\uff1a\u9996\u7b14\u9500\u552e\u8d77\u6536\u53d65%\u4f63\u91d1\u3002\u5de5\u5382\u76f4\u4f9b\uff1a\u6700\u4f4e500\u4ef6\uff08\u6216\u66f4\u9ad8\uff09\uff0c\u9996\u7b14\u9500\u552e\u8d77\u6536\u53d63%\u4f63\u91d1\u3002\u5de5\u5382\u8ba2\u5355\u540c\u6837\u987b\u8f6c\u8d26\u81f3\u516c\u53f8Public Bank\u8d26\u6237\u3002"
  ]
};
  Object.entries(formCopy).forEach(([key,values])=>{dictionary.en[key]=key;dictionary.ms[key]=values[0];dictionary.zh[key]=values[1];});
  function currentLang(){const stored=localStorage.getItem(LANG_KEY);if(stored==="ms"||stored==="en"||stored==="zh")return stored;localStorage.setItem(LANG_KEY,"ms");return"ms"}
  function sourceMap(){const map={};[dictionary.ms,dictionary.en,dictionary.zh].forEach(group=>Object.entries(group).forEach(([key,value])=>{map[value]=key}));return map}
  function cleanVisibleText(value){
    return String(value||"")
      .replace(/\s{2,}/g," ")
      .trim();
  }
  function translateText(value,lang,lookup){
    let text=cleanVisibleText(value);
    const key=lookup[text]||text;
    if(lookup[text]||dictionary.en[text])return dictionary[lang][key]||key;
    Object.entries(lookup).sort((a,b)=>b[0].length-a[0].length).forEach(([value,source])=>{
      if(value.length>=5&&value!==source)text=text.split(value).join(source);
    });
    const phrases=Object.keys(dictionary.ms).sort((a,b)=>b.length-a.length);
    phrases.forEach(phrase=>{
      if(phrase.length<5)return;
      const translated=(dictionary[lang]&&dictionary[lang][phrase])||phrase;
      if(translated!==phrase)text=text.split(phrase).join(translated);
    });
    return cleanVisibleText(text);
  }
  Object.assign(dictionary.ms,{'Forgot password?':'Lupa kata laluan?'});
  Object.assign(dictionary.zh,{'Forgot password?':'忘记密码？'});
  dictionary.en['Forgot password?']='Forgot password?';
  function applyLanguage(){
    if(window.PMSellerEntryLanguage){window.PMSellerEntryLanguage.apply();return;}
    const lang=currentLang(),lookup=sourceMap();
    document.documentElement.lang=lang;
    // Translating an option without a value also changes its submitted value.
    document.querySelectorAll('select option:not([value])').forEach(option=>{
      const value=option.value;
      option.setAttribute('value',lookup[value]||value);
    });
    document.querySelectorAll(".seller-lang-toggle").forEach(button=>{if(button.textContent!==labels[lang])button.textContent=labels[lang]});
    const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode(node){if(!node.nodeValue.trim())return NodeFilter.FILTER_REJECT;if(node.parentElement&&["SCRIPT","STYLE","TEXTAREA"].includes(node.parentElement.tagName))return NodeFilter.FILTER_REJECT;return NodeFilter.FILTER_ACCEPT;}});
    const nodes=[];while(walker.nextNode())if(!walker.currentNode.parentElement?.closest('[translate="no"],[data-no-translate]'))nodes.push(walker.currentNode);
    nodes.forEach(node=>{const raw=node.nodeValue.trim(),next=translateText(raw,lang,lookup);if(next!==raw)node.nodeValue=node.nodeValue.replace(raw,next)});
    document.querySelectorAll("input[placeholder],textarea[placeholder]").forEach(el=>{const raw=el.getAttribute("placeholder"),key=lookup[raw]||raw,next=(dictionary[lang]&&dictionary[lang][key])||raw;if(next!==raw)el.setAttribute("placeholder",next)});
  }
  function setupLanguage(){
    if(!document.querySelector(".seller-lang-toggle")){
      const button=document.createElement("button");
      button.type="button";
      button.className="seller-lang-toggle";
      button.textContent=labels[currentLang()];
      button.addEventListener("click",()=>{const lang=currentLang(),next=lang==="ms"?"en":lang==="en"?"zh":"ms";localStorage.setItem(LANG_KEY,next);applyLanguage()});
      const brand=document.querySelector("aside .brand");
      if(brand)brand.insertAdjacentElement("afterend",button);else document.body.prepend(button);
    }
    applyLanguage();
  }
  function setupMobileMenu(){
    const aside=document.querySelector("aside");
    const nav=aside&&aside.querySelector("nav");
    const brand=aside&&aside.querySelector(".brand");
    if(!aside||!nav||!brand||aside.querySelector(".seller-menu-toggle"))return;
    const button=document.createElement("button");
    button.type="button";
    button.className="seller-menu-toggle";
    button.setAttribute("aria-expanded","false");
    button.textContent="Menu";
    brand.insertAdjacentElement("afterend",button);
    const backdrop=document.createElement("div");
    backdrop.className="seller-menu-backdrop";
    aside.insertAdjacentElement("afterend",backdrop);
    const close=()=>{aside.classList.remove("seller-menu-open");document.body.classList.remove("seller-menu-locked");button.setAttribute("aria-expanded","false");button.textContent=(dictionary[currentLang()]||dictionary.ms).Menu||"Menu"};
    const open=()=>{aside.classList.add("seller-menu-open");document.body.classList.add("seller-menu-locked");button.setAttribute("aria-expanded","true");button.textContent=(dictionary[currentLang()]||dictionary.ms).Close||"Tutup"};
    button.addEventListener("click",()=>aside.classList.contains("seller-menu-open")?close():open());
    backdrop.addEventListener("click",close);
    nav.querySelectorAll("a").forEach(a=>a.addEventListener("click",close));
    document.addEventListener("keydown",e=>{if(e.key==="Escape")close()});
    window.addEventListener("resize",()=>{if(window.innerWidth>980)close()});
  }
  Object.assign(dictionary.ms,{"Sign Out":"Log Keluar","Change Password":"Tukar Kata Laluan"});
  Object.assign(dictionary.zh,{"Sign Out":"退出登录","Change Password":"更改密码"});
  Object.assign(dictionary.ms,{"Phone Accessories":"Aksesori Telefon"});
  Object.assign(dictionary.zh,{"Phone Accessories":"\u624b\u673a\u914d\u4ef6"});
  function init(){setupLanguage();setupMobileMenu();setTimeout(applyLanguage,300)}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
  const API="https://pasarmalam-backend.onrender.com";
  function token(){return localStorage.getItem("pm_token")||""}
  function add(href,count){
    document.querySelectorAll(`nav a[href="${href}"]`).forEach(a=>{
      let b=a.querySelector(".badge-count");if(!b){b=document.createElement("span");b.className="badge-count";a.appendChild(b)}
      b.textContent=count>99?"99+":count;b.classList.toggle("show",count>0);
    });
  }
  async function load(){
    try{
      if(!token())return;
      const r=await fetch(API+"/api/notifications",{headers:{Authorization:"Bearer "+token()}});
      const d=await r.json();const rows=(d.notifications||[]).filter(n=>!Number(n.read_at||0));
      const count=fn=>rows.filter(fn).length;
      add("notifications.html",rows.length);
      add("orders.html",count(n=>["order","payment"].includes(n.type)||String(n.target_url||"").includes("orders")));
      add("returns.html",count(n=>n.type==="return"||String(n.target_url||"").includes("returns")));
      add("messages.html",count(n=>n.type==="message"||String(n.target_url||"").includes("messages")));
      add("wallet.html",count(n=>n.type==="wallet"||String(n.target_url||"").includes("wallet")));
      add("support.html",count(n=>n.type==="support"||String(n.target_url||"").includes("support")));
    }catch(e){}
  }
  window.addEventListener('seller-data-changed',load);
  function setupLiveNotifications(){
    const start=()=>window.PMNotify&&window.PMNotify.start({role:"seller",api:API,token:token});
    if(window.PMNotify){start();return}
    if(document.querySelector('script[data-pm-notify]'))return;
    const script=document.createElement("script");
    script.src="../pm-notify.js?v=20260904t";
    script.dataset.pmNotify="1";
    script.onload=start;
    document.head.appendChild(script);
  }
  setTimeout(()=>{load();applyLanguage();setupLiveNotifications()},300);
  let languageTimer=0;
  new MutationObserver(()=>{clearTimeout(languageTimer);languageTimer=setTimeout(applyLanguage,120)}).observe(document.documentElement,{childList:true,subtree:true});
})();





