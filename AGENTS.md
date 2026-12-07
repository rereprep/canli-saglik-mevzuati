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

## Kapsam kararları (kullanıcı)
- Kanun/KHK listesi Cemil Özcan kitabının ekleriyle sınırlı (657, 2547, 4924 ve 663 istisna). SUT, 1 ve 4 sayılı CBK'nin tarihli sürümleri kapsam dışı.
- Mülga ama metni olmayan düzenleme künye olarak eklenir (durum, kaldiran). Açıkça kaldırılmamış ama dayanağı kaldırılmış olanlar kaynak-isleme/dayanak-kaldirildi.json'a.

## Bitirirken
- `python3 -I araclar/site_uret.py --hizli` ve `python3 -I araclar/test_rg_takip.py` çalıştır; `git diff --cached --check` temiz olsun.
- handoff.md'nin sonuna kısa not ekle; yayından sonra canlı sayfayı kontrol et.
