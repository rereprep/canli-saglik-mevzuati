# Bu depoda çalışan ajanlar için kurallar (Canlı Sağlık Mevzuatı)
> **Bu dosyayı yalnız ana Codex oturumu günceller.** Diğer ajanlar (Dot dahil) bu dosyayı yalnız okur, değiştirmez; bir kuralın değişmesi gerektiğini düşünürsen handoff.md'ye not düş.

Bu dosyayı ve handoff.md'nin son bölümlerini işe başlamadan oku. Başka bir oturum da aynı depoda çalışıyor: işe başlamadan ve göndermeden önce `git fetch && git merge origin/main` yap; asla `reset --hard` ya da zorla gönderme (force push) yapma.

## Kaynak ve doğrulama
- Her yeni ya da değişen kaydı resmî kaynakla karşılaştır (Resmî Gazete, mevzuat.gov.tr, saglik.gov.tr/dosyamerkez PDF). Tarih ve sayıyı uydurma; kesin değilse yalnız yıl yaz.
- kaynak_url, metnin gerçekten alındığı adres olmalı. RG arşiv PDF'inin ilk sayfası başka düzenleme içerebilir; böyle bağlantıları ek_kaynaklar'a koy.
- Görüntüden okunan metinlerde (OCR) ocr: true kalsın.

- Kitap kaynaklarında yalnız şu adları kullan (sonuna ", s. X" eklenebilir): "Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (YYYY)", "Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (2026, İkinci Güncelleme)", "Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (YYYY)", "Özcan C. Halk Sağlığı, 2. baskı", "Özcan C., Temizer M. Sağlık Mevzuatında 2020 Yılından Sonra Yapılan Değişiklikler". Yeni kitap eklenirse site_uret.py'deki KAYNAK_ADLARI ve KAYNAK_GRUPLARI'na da ekle.

## Metni güncellerken (eski metnin üzerine yazma)
- Değişiklik yapan düzenleme ayrı kayıt olmaz: ana metne "(Değişik/Ek/Mülga …: tarih ve sayılı Olur)" notlarıyla işlenir, sondaki değişiklik tablosuna satır eklenir, son_degisiklik güncellenir.
- Konsolide metni PDF'ten alırken sayfa geçişlerinde bölünen paragrafları birleştir (cümle ortasında boş satır kalmasın); kaynakta olmayan başlık ekleme, kaynaktaki yazım hatalarını aynen bırak.
- Değişiklikten sonra kaynak-isleme/yz-not.json'a {tur: "degisiklik", tarih: değişikliğin tarihi, not} ekle (≤450 karakter, metinde amaç yoksa amaç uydurma).
- Aynı belgenin ikinci kaydını açma; varsa birleştir (tercih: true / elle-duzeltme "ayni"/"esi").
- Sondaki değişiklik tablosu bütün türlerde (tebliğler dahil) aynı: başlık "## DEĞİŞİKLİK LİSTESİ", sütunlar "Resmî Gazete tarihi | Resmî Gazete sayısı | Değişen maddeler", ilk satır "İlk yayım". Metinde RG notları varsa tablo kendiliğinden üretilir; elle yazarken de bu biçimi kullan, "Değişiklik çizelgesi" gibi başka başlık açma.
- Künyede tek ana kaynak olsun: mevzuat.gov.tr'de güncel metin varsa kaynak_url odur (kaynak: "Mevzuat Bilgi Sistemi (mevzuat.gov.tr), güncel metin"). İlk yayım ve değişiklik RG bağlantılarını tablodaki sayı hücresine koy, ek_kaynaklar'da yineleme.
- Değişikliği elle işlemeden önce metni mevzuat.gov.tr'deki güncel metinle karşılaştır; orada listelenen bütün değişikliklerin ve metin içindeki tabloların bizde de bulunduğunu doğrula.
- Bütün yönetmelik ve tebliğleri bir arada denetlemek için: python3 araclar/mevzuat_karsilastir.py (ayda bir; dosya değiştirmez, eksik satırları ve işlenmemiş değişiklikleri yazar). Kitaptan ya da eski Bakanlık sayfasından alınmış metinlerin asıl kaynağı mevzuat.gov.tr olarak bağlandı; ekler kitaptan geliyorsa kaynakta "; ekler: …" yazar.
- Yürürlüğü ileri tarihli değişikliklerde resmî metindeki "(5) Bu değişiklik 1/1/2027 tarihinde yürürlüğe girer." dipnotunu koru.

## Birleştirilen kopyalar: önceki metin mi, aynı metin mi?
Aynı belge birden çok kaynaktan (ör. saglik.gov.tr, yönerge-genelge kitapları, mevzuat.gov.tr) gelip birleştirildiğinde, esas alınmayan kopyanın metni için karar ver ve kaynak-isleme/onceki-metin-kararlari.json'a yaz (kullanıcı kuralı):
- **Belgenin eski hali ise "onceki":** tarih ve içerikten anlaşılır. Esas metinde kopyada olmayan daha sonraki değişiklik notları (Değişik/Ek/Mülga …, sonraki Olur/Onay) varsa, ya da kopya aynı konudaki daha eski tarihli metinse. Kopya kendi adresinde ayrı sayfa olarak kalır; esas sayfada "Önceki Metin", eski sayfada "Güncel Metin" bağlantısı görünür.
- **Aynı metnin farklı aktarımı ise "ayni":** OCR farkı, eksik/kısmi aktarım, yalnız üst yazı, biçim farkı. Tek metin kalır; kopyanın adresi esas metne yönlenir, kaynağı "Diğer kaynak" olarak künyede durur.
- **Kopya esas metinden daha yeniyse:** kopyanın kimliğini "esas" listesine koy (metni esas alınır) ve eski esasın kimliğine "onceki" yaz. Aynı metnin daha eksiksiz aktarımıysa yine "esas" listesine koy, eski esasa "ayni" yaz.
- **Aynı adlı ama farklı belge ise "ayri":** birleştirilmez, ayrı kayıt olur.
- **Üst yazı + ek gibi tamamlayıcı parçalar ise "onek":** kopya metni esas metnin başına eklenir.
Karar verilmemiş yeni birleşmelerde site_uret._onceki_ekle kendiliğinden karar verir: esas metinde daha yeni değişiklik notu varsa "onceki", yoksa "ayni". Bu kendiliğinden karar yerine metinleri okuyup elle karar yaz.

## Kapsam kararları (kullanıcı)
- Kanun/KHK listesi Cemil Özcan kitabının ekleriyle sınırlı (657, 2547, 4924 ve 663 istisna). SUT, 1 ve 4 sayılı CBK'nin tarihli sürümleri kapsam dışı.
- Mülga ama metni olmayan düzenleme künye olarak eklenir (durum, kaldiran). Açıkça kaldırılmamış ama dayanağı kaldırılmış olanlar kaynak-isleme/dayanak-kaldirildi.json'a.

## Bitirirken
- `python3 -I araclar/site_uret.py --hizli` ve `python3 -I araclar/test_rg_takip.py` çalıştır; `git diff --cached --check` temiz olsun.
- handoff.md'nin sonuna kısa not ekle; yayından sonra canlı sayfayı kontrol et.
