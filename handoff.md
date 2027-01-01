# Handoff — Canlı Sağlık Mevzuatı

Son güncelleme: 2026-11-05 (Codex). Her oturum başında bu dosyayı oku; her büyük işlemden sonra güncelle.

## Hedef
mevzuat.gov.tr benzeri sağlık mevzuatı sitesi: kanun, CBK, KHK, tüzük, yönetmelik, yönerge, genelge, tebliğ, protokol ve Sağlık Bakanlığı yazışmaları; her tam metin için Word ve PDF indirme.

- Depo: https://github.com/rereprep/canli-saglik-mevzuati (herkese açık)
- Site: https://rereprep.github.io/canli-saglik-mevzuati/ (GitHub Pages, .github/workflows/yayinla.yml her push'ta derler)
- Yerel kopya: /Users/mithattemizer/Documents/Canlı Sağlık Mevzuatı/canli-saglik-mevzuati
- Gönderim: deploy key /tmp/csm-key/id_ed25519 (yalnızca bu depo, yazma yetkili; /tmp temizlenirse yeni anahtar üretip depo Settings > Deploy keys'e eklemek gerekir)
  `GIT_SSH_COMMAND="ssh -i /tmp/csm-key/id_ed25519 -o IdentitiesOnly=yes" git push origin main`
- Python: /Users/mithattemizer/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 (her zaman -I ile çalıştır; /tmp'deki .py dosyaları modülleri bozabiliyor)

## Kullanıcı kararları
- Ajanlar veya arka plan işleri çalışırken turu KAPATMA (son yanıt verme); kapatınca işler yarım kalıyor. Her şey bitene kadar izlemeye devam et, ara durumu kısa notlarla bildir.
- AJAN MODELİ (kullanıcı kararı, 2026-11-05): Alt ajanları spawn_agent ile model "workbuddy-ai/hy3" (3 ajan) ve "workbuddy-ai/hy4free" (3 ajan) seçerek başlat. WorkBuddy entegrasyon aracını (mcp__workbuddy__run_workbuddy_task) KULLANMA. Bir hy ajanı herhangi bir nedenle durursa (hata, kota, bağlantı) kalan işini diğer hy modeline ver (hy3 ↔ hy4free). Hem hy3 hem hy4free çalışmaz hale gelince luna ↔ Gemini Flash döngüsüne geç.
- Siteyi düzenleyen: Mithat Temizer — yalnızca Hakkında sayfasında ve README'de.
- İthaf her sayfanın alt bilgisinde: "Her zaman ufkumu açan Prof. Dr. Cemil Özcan'a en derin saygılarımla."
- Ajanlar: Gemini 3.8 Flash (google-antigravity/gemini-3.8-flash) ve gpt-6-luna. Her zaman 6 ajan çalıştır. Kotaya (429) takılan ajanın kalan işini hemen diğer modelle yeni ajana ver (luna → Gemini Flash, Gemini Flash → luna). Bağlantı (502/ENOTFOUND) hatasında aynı modelle yeniden başlat. Biten/hata veren ajanı kapat ki sınır dolmasın.
- Kullanıcı: duran ajanın yerine önce "hy3" denenecek; spawn_agent hy3'ü tanımıyor (2026-11-05: "Unknown model hy3"), bu yüzden yukarıdaki eski usul geçerli. Yönetici döngüsü her yeni ajanda önce hy3'ü dener.
- Gönderim anahtarı kalıcı: /Users/mithattemizer/Documents/Canlı Sağlık Mevzuatı/.anahtar/id_ed25519 (git config core.sshCommand ayarlı; düz `git push origin main` yeterli).

## Kaynaklar ve işleme hattı
1. Kitaplar (kaynak klasörde, depoya girmez): mevzuat-kitabi.pdf (halk sağlığı, basılı s.+6=PDF), sbyonergevegenelge202520022025pdf.pdf (SB Yönergeler ve Genelgeler Kitabı 2025, basılı s.+14=PDF). Segmentler: kaynak-isleme/segmentler/*.json → araclar/kitaptan_cikar.py
2. Taranmış sayfalar: araclar/ocr_toplu.py (macOS Vision, ocr_vision.js; osascript için izin gerekir) → kaynak-isleme/ocr/
3. saglik.gov.tr: araclar/saglik_gov_tara.py (+ --ekleri-izle) → kaynak-isleme/indirilen (gitignore) → araclar/saglik_gov_aktar.py → segmentler/saglik-gov.json + katalog/saglik-gov.json
4. Word yönergeler: araclar/docx_aktar.py (Yönergeler klasörü)
5. Kataloglar (yalnızca künye): katalog.json (ajan), ozcan-halk-sagligi-ekleri.json (araclar/ozcan_ekleri.py, Özcan Halk Sağlığı 2. baskı Ek I–VII), saglik-gov.json, resmi-gazete-takip.json
6. Site: araclar/site_uret.py (--hizli: Word/PDF üretmez). Aynı belgenin kopyaları birleştirilir; eski adresler yönlendirilir.
   Birleştirme önceliği: Word kaynaklı > OCR'sız veya düzeltilmiş > daha uzun (eksiksiz) metin. Genelgeler sayı numarasıyla (ör. 2023/1) eşleşir.

## OCR düzeltme durumu
- OCR'lı belgeler künyede `ocr: true`; düzeltilenler `duzeltildi: true` (kitaptan_cikar bunları ezmez).
- Kalan düzeltilmemiş: `grep -l '^ocr: true' icerik/*/*.md | xargs grep -L '^duzeltildi: true'` — 2026-11-05 itibarıyla 0. Tüm OCR'lı belgeler ajanlarca kaynakla karşılaştırılıp düzeltildi (bazılarında okunamayan yerler [?] ile işaretli).
- Ajanlar künyeye bazen tırnaksız değer yazıyor: /tmp/csm-test/kunye_duzelt.py ile standartlaştır (yoksa yeniden yaz: değerleri json.dumps ile yaz, ocr/duzeltildi "true" → true).
- Etkili ajan talimatı: her turda listedeki düzeltilmemiş ilk 5 dosyayı düzelt ve kaydet; bitince yeniden görevlendir.

## Bilinen eksikler / sonraki adımlar

### 2026-11-08 — Bölüm başlıkları ve değişiklik mevzuatının ayıklanması
- site_uret.bloklari_duzenle: "BİRİNCİ BÖLÜM Başlangıç Hükümleri" → ## BİRİNCİ BÖLÜM + ### Başlangıç Hükümleri (BOLUM_TEK); "**ADI BİRİNCİ BÖLÜM … Amaç MADDE 1-**" yığınları ve satır ortasındaki "**… MADDE n –**" yeni paragrafa ayrılır (BOLUM_GOMULU, _ad_baslik_bol); "**Kapsam MADDE 2 –**" → başlık + etiket (GEÇİCİ/EK hariç). CSS: .metin h2 + h3 boşluksuz.
- Kullanıcı isteğiyle yalnız 657 DMK, TCK, CMK, 5216 ve 5393'ü değiştiren 88 kanun/KHK siteden çıkarıldı → yedek/cikarilan-degisiklikler/<tür>/ (BENIOKU.md, liste.md; sitede yayımlanmaz). Bu beş kanunun yanında sitedeki başka mevzuatı da değiştiren 63 belge bırakıldı. Ana kanunlar sitede. Geri eklemek: dosyayı icerik/<tür>/ altına taşı. Sınıflandırma: degisiklik-baglari.json (ada göre) + bağı olmayanlarda madde metnindeki "N sayılı" atıfları.

### 2026-11-07 — Satır sonlarından bölünmüş paragraflar
- araclar/paragraf_onar.py: aday = noktalama ile bitmeyen düz paragraf + ardından gelen düz paragraf (etiket, liste maddesi, büyük harfli/ad listesi, tablo/rakam satırları hariç). Karar: kaynağın paragraf yapısı (HTML/DOCX paragrafları; PDF metin katmanı ya da taranmış sayfada Vision satır konumları: girinti, kısa satır, dikey boşluk). Kaynakta bulunamazsa yalnız küçük harfle devam eden ve liste maddesi olmayanlar birleştirilir.
- Sonuç: 266 belge; kaynağa göre 818, kurala göre 1.851 birleştirme; kaynakta ayrı görülen 3.903 yer bırakıldı. "d-)", "ae)", "A5." gibi liste maddeleri sonradan yeniden ayrıldı (104). Metin değişmedi, yalnız satır sonları.

### 2026-11-07 — Resmî Yazışma Yönetmeliği ve Kılavuzu'na göre biçim
- Kaynak: Resmî Yazışmalarda Uygulanacak Usul ve Esaslar Hakkında Yönetmelik (sitede: resmi-yazismalarda-uygulanacak-usul-ve-esaslar-hakkinda-yonetmelik) md. 11-20 ve CB Resmî Yazışma Kılavuzu.
- stil.css: --satir=1.55em; başlık→Sayı 2 satır; Konu→muhatap 2; muhatap→metin/İlgi 2; İlgi→metin 1; metin→imza 3 (2-4); imza→Ek/Dağıtım 2; Ek/Dağıtım öncesi 1; Dağıtım→Gereği 0; paragraf arası 0, girinti 1,25 cm.
- Sayı/Konu/İlgi "etiket : değer" ızgarası (kunye_html), devam satırları değerin hizasında. bloklari_duzenle: ayrı paragrafa düşmüş Konu devamını ve İlgi b), c)… maddelerini birleştirir. sol bloklara ilgi/ek/dagitim sınıfı.
- PDF: aynı satır ölçüleri (SATIR=14 pt), paragraf arası 0, girinti 1,25 cm.
- Kalan veri kusuru: bazı taranmış yazılarda paragraflar satır sonlarında bölünmüş ("… Sevk" / "Ediniz” …"); genel birleştirme kuralı riskli olduğu için uygulanmadı.

### 2026-11-07 — Resmî yazı boşlukları ve numaralı bentler
- stil.css (PDF ölçüleri): kurum başlığı→Sayı 1,2em; Konu→hitap 2em, hitap→metin 1,5em (p.h-sol + p.h-orta); metin→imza 2,6em, imza→Dağıtım 2em; Dağıtım:→Gereği/Bilgi boşluksuz (:has). PDF üreticide karşılık gelen Spacer'lar.
- Tek paragrafa birleşmiş sıralı numaralı bentler ("1. …, 2. …, 3. …" / "1) …") ayrı paragraflara bölündü: 23 belge, 41 paragraf (yalnız satır sonu değişti).

### 2026-11-07 — Olur yazılarında imza blokları
- hizalar(): "Uygun görüşle arz (ve teklif) ederim" ile başlayan blok → onay (solda, kendi içinde ortalı); "OLUR/O L U R/Olur" satırı içeren blok → olur (ortada). Ardından gelen en çok 3 satırlık kısa bloklar (tarih, ad, unvan) aynı gruba katılır. Yazıyı yazanın imzası imza (sağda) olarak kalır. CSS .onay/.olur; Word ve PDF'te de ayrı hizalama.
- Stil dosyası bağlantısına içerik özetli sürüm eki (stil.css?v=...) eklendi; stil değişince tarayıcı önbelleği yenilenir.

### 2026-11-07 — Yapışık başlık düzeltmesi
- hsgm-1029 Sağlıklı Hayat Merkezleri Yönergesi PDF'e göre elle düzenlendi (bölüm başlıkları ##/###, madde başlıkları **koyu**, fıkra/bentler ayrı paragraf, "ifade eder." ayrıldı).
- site_uret.bloklari_duzenle(): başlık satırına yapışık metni ayırır (290 belge, 763 blok etkileniyordu), MADDE'den hemen önceki ###/#### başlığı koyu madde başlığına çevirir, "# " → "## ". md_html ve duz_bloklar (Word/PDF) kullanır.

### 2026-11-07 — Koyu/italik biçim aktarımı
- İşaretler: koyu **...**, italik <i>...</i> (tek * dipnotlarda kullanıldığı için italik etiketle). site_uret: satir_ici, bicim_parcala/word_ekle/pdf_bicim; PDF için Liberation Serif (normal/kalın/italik/kalın italik) — yayinla.yml fonts-liberation kurar.
- Taranmamış: araclar/bicim_aktar.py (--indir → ../arastirma/bicim-kaynak/, --uygula [--yaz]). Kaynak HTML (b/strong/i/em, satır içi stil ve <style> sınıfları), PDF (yazı tipi adı), DOCX. Metin yeniden aktarılmaz; biçimli parçalar boşluktan bağımsız, kelime sınırında, sırayla eşleşirse işaretlenir. 1.105 belge, ~30.000 işaret. Kaynağın %60'tan fazlası biçimliyse belge atlanır (35).
- Taranmış: araclar/bicim_tarama.py + goruntu_bicim.py (macOS Vision kelime kutuları /tmp/ocrkutu ← /tmp/ocrkutu.swift; koyu: inceltme sonrası kalan mürekkep oranı ≥1.4× sayfa medyanı; italik: eğim testi). Kitap ofsetleri: HSG 2025 +6, Mevzuat 2022 +6, SB Yönerge-Genelge 2025 ve 2026 +14. Önbellek ../arastirma/bicim-tarama/. Katı kural (uygula kati=True): koyu yalnız satır başında, ≤100 karakter, noktalı cümleyse ≤60, ardından küçük harf gelmiyorsa; italik satır başında ya da "(" ile başlıyorsa. 527 belge, 2.924 işaret. 42 belgenin kaynağı yok.

### 2026-11-07 — Gereği/Bilgi iki sütun düzeltmesi
- Kalan 26 belge kaynak PDF'lerden düzeltildi: ../.gbindir.py (PDF indirme → ../arastirma/gb-pdf/), ../.gbsutun.py (pdfplumber kelime konumlarıyla sütun ayırma, sayfa geçişli), ../.gbyaz.py (eski karışık blokları silip Gereği/Bilgi bloklarını yazar; EL sözlüğünde elle düzeltilen 9 belge). "Dağıtım:" ile "Gereği:" arasına boş satır eklendi. Artık karışık "Gereği: Bilgi:" satırı kalmadı; 163 sayfada iki sütun.
- Kaynak PDF'te yan yana duran "Gereği:" ve "Bilgi:" sütunları aktarımda tek satıra karışmıştı ("Gereği: Bilgi: 81 İl Valiliğine ... A PLANI ...").
- ../.gerbil.py (önizleme; --yaz ile uygular): 100 belgede ayrı "Gereği:" ve "Bilgi:" bloklarına ayrıldı, Bilgi kurumları satır satır. Kalıba uymayan 20 belge değiştirilmedi.
- site_uret.md_html ardışık Gereği/Bilgi bloklarını div.iki-sutun içinde yan yana gösterir (stil.css; dar ekranda alt alta). Paragraf başı girintisi: .metin > p:not([class]), p.madde.

### 2026-11-07 — Metin hizalama kuralı (commit b5f93f6)
- site_uret.py: hizalar() + satirlara_bol(); md_html, duz_bloklar (Word/PDF) aynı kuralı kullanır. CSS: site/assets/stil.css (.h-orta, .h-sol, .h-sag, .sayi-satir, .imza).
- Kural: kurum başlığı (T.C., ... Bakanlığı/Müdürlüğü) ve kısa büyük harfli satırlar ortada; Sayı/Konu/İlgi/Ek/Dağıtım/Gereği/Bilgi solda; Sayı satırındaki tarih sağda; tek başına tarih sağda; "arz/rica ederim" kapanışından sonraki kısa satırlar imza bloğu (sağda, kendi içinde ortalı); gövde iki yana yaslı. Sayı+Konu aynı satırdaysa ve imza ad+unvan tek satırdaysa bölünür.

### 2026-11-07 — 2000 öncesi değişiklik kanunları/KHK'lar (commit a26db9d)
- Yöntem: ../.eski1.py (plan: ../arastirma/rg-deg/eski-plan.json, 156 kayıt) → ../.eski2.py (RG arşiv PDF'leri ../arastirma/rg-arsiv-eski/, "Kanun No"/"KHK/N" araması; 80/156 bulundu) → ../.eski3.py (icerik/<tur>/degistiren-*.md, ocr: true) → ../.eskiduz.py (başlık/gövde temizliği, RG tarihi sayfa başlığından).
- khk-458 (yalnız içindekilerde geçiyordu), khk-574, kanun-3321 silindi. kanun-243 RG tarihi okunamadığı için boş.
- Ardından (depo klasöründen): ../.degduz.py → ../.degbaz.py (ağ) → ../.degelle.py → kunyeonar, idkontrol, site_uret --hizli.
- [?] düzeltmeleri (obezite 2017/17, göçmen sağlığı yazısı, 2021-10-26 SUT) ve 4629 sayılı kanun Vision OCR karşılaştırması yapıldı.
- SUT ekleri: OCR denendi, 90° dönük küçük ilaç tabloları okunamadı; not bırakıldı. SUT değişikliklerinin HEPSİ korunur (kullanıcı kararı).
- Kalan: arşivde bulunamayan 76 eski kanun/KHK (sonuc.json None), 2000 sonrası ~25 kanun, OHAL KHK'ları (638, 650, 674, 676, 678, 680, 684, 690, 694, 700), 3 CBK, 4810 ve 4736 (görüntü indirilemedi), Yeşil Kart değişikliği (2003).
- Durum: 2093 kayıt / 2080 tam metin.
- 2026-11-07: İkinci kademe değişiklik kanunları (değişikliklerin değişiklikleri; ../.eskiistek.py, .rgkanun1b.py, .rgkanun2b.py) 12 kanun daha. Sonuç 2022 kayıt / 2009 tam metin. Kullanıcı isteği: ajan iş tanımları kısa ve öz olmalı.
- 2026-11-07 öğle: DEĞİŞİKLİK YAPAN MEVZUAT (kullanıcı kararı: tüm türler eklenecek). Yöntem: sitedeki metinlerdeki "(Değişik: RG-gg/aa/yyyy-NNNNN)" ve "Değişiklik Yapan Yönetmeliklerin..." tablo atıfları (../.degtara.py) + kanun/KHK/CBK atıfları "(Değişik: tarih-NNNN/m md.)", "KHK-NNN/", "C.K.-NN/" (../.kanundeg.py). Resmî Gazete gün fihristleri (../arastirma/rg-deg/gun, M1/M2 mükerrer) taranarak bulundu (../.rgdeg1.py, .rgdeg2.py yönetmelik/tebliğ; ../.rgkanun1.py kanun/CBK; ../.rgkhk1.py KHK "KHK/NNN"). Metinler ../.rgdeg3.py (rg-<tarih>-*, önbellek md5 adlı ../arastirma/rg-deg/oge), ../.rgkanun2.py ve .rgkanun3.py (degistiren-<tur>-<no>; 2001-2004 gün sayfası içi çapalar), KHK'lar mevzuat.gov.tr'den (../.degkanun.py). Taranmış PDF/JPG olanlar luna ile okundu (../arastirma/rg-deg/gorsel.json, gorsel2.json → .kisabirles.py, .kisa2birles.py); büyük SUT eklerinde ilk 8 sayfa + not. ../.degduz.py MADDE satırlarını ve #çapa bağlantılarını düzeltir. Değiştirdiği mevzuat + mevzuat.gov.tr bağlantısı: ../.degbaz.py → kaynak-isleme/zenginlestirme/degisiklik-baglari.json (alanlar degistirdigi, ek_kaynaklar; site_uret belge_sayfasi "Resmî Kaynak" birden çok bağlantı ve "Değiştirdiği Mevzuat" satırı). ../.degelle.py elle bağlar. Kalan eksikler: 2000 öncesi değişiklik kanunları (~110) ve KHK'lar (~34) — RG'de gün fihristi yok, yalnız sayı numaralı arşiv PDF'i var (resmigazete.gov.tr/arsiv/<sayı>.pdf); 2016-2018 OHAL KHK'larının bir kısmı ve 21 RG sayısı (çoğu kanun/CBK ile yapılan değişiklik). Sonuç 2012 kayıt / 1999 tam metin.
- 2026-11-07: Kullanıcı kararı: değişiklik yapan yönetmelikler de ayrı kayıt olarak eklenecek. SHGM listesindeki 22 değişiklik yönetmeliği/tebliği + Yataklı Tedavi Kurumları İşletme Y. değişikliği (RG 24.10.2026/33410) + Obezite Merkezleri Y. (RG 6.5.2023/32182, yürürlükten kaldırıldı) eklendi (rg-<tarih>-* kimlikleri; başlığa "(gg.aa.yyyy)" RG tarihi eklendi ki aynı adlı değişiklikler birleşmesin; ../.degyaz.py, kaynak /tmp/shgm/deg.json). Karayolları Trafik Yönetmeliği (Sürücü Belgesi Alacakların Sağlık Muayenelerine Ait Esaslar Bölümü) mevzuat.gov.tr 8182 güncel metninden bölüm olarak eklendi. 1496 kayıt / 1483 tam metin.
- 2026-11-07: SHGM (shgm.saglik.gov.tr: TR-10002 Kanun ve Kararnameler, TR-10003 Yönetmelikler, TR-9981 Tebliğler, TR-45981 Usul ve Esaslar, TR-9982 Genelgeler, TR-10004 Yönergeler; sayfalı) ve ASHGM (TR-4226 Yönetmelikler, TR-78594 Tebliğler, TR-4375 Genelgeler, TR-90015 Yönergeler) tarandı (/tmp/shgm/liste.json, ../.shgmes.py). 48 eşleşmeyenden 13'ü "Değişiklik Yapılmasına Dair" yönetmelik (güncel metinlere işli, eklenmedi); Sünnet 2015/10 = sitedeki Sünnet İşlemi Genelgesi; Obezite Merkezleri Y. (2023) mevzuat.gov.tr'de yok (2025 Obezite Üniteleri Y. ile yerini almış), Sürücü Belgesi Alacakların Sağlık Muayenelerine Ait Esaslar Karayolları Trafik Y. bölümü (eklenmedi). Eklenenler (shgm-*, ashgm-*): mevzuat.gov.tr'den 2527 sayılı Kanun, 8 yönetmelik (GETAT Klinik Araştırmaları, Konaklamalı FTR, Obezite Üniteleri 2025, Başasistanlık Sınav, Sağlık Raporları Y. 2026, Sürücü Sağlık Şartları, Afetlerde ve Acil Durumlarda Sağlık Hizmetleri, Taşınabilir Otomatik Şok Cihazı Y. = OED), Enfeksiyon Kontrol Hemşireleri Tebliği; SHGM/ASHGM PDF/Word'lerinden 14 genelge, 6 yönerge/usul ve esas (taranmışlar luna ile, ../arastirma/shgm/parca-*.md; künyeler ../arastirma/shgm/yeni.json, ../.kitapyaz2.py kaynak_url destekli). Sağlık Raporlarına İlişkin Usul ve Esaslar (2017) yürürlükten kaldırıldı olarak eklendi. SHGM Daire Başkanlıkları Görev Yönergesi (TR-86508) de eklendi (s. 6-10 sayfa sayfa okutuldu). Sonuç 1471 kayıt / 1458 tam metin.
- 2026-11-07: KHGM mevzuat sayfaları (khgm.saglik.gov.tr TR-39968 Mevzuat 179 başlık, TR-44064 Genelgeler 36, TR-44065 Yönergeler 25; sayfalı, ?Sayfa=N) karşılaştırıldı (../.khgmes.py; /tmp/khgm/liste.json). 66 eşleşmeyenden genel idare mevzuatı (ihale, muhasebe, taşınmaz, imar, vakıflar, Anayasa, tasarruf genelgeleri vb.) kapsam dışı bırakıldı. Eklenen 23 (khgm-*): mevzuat.gov.tr'den 3 kanun (6428, 6569, 5378), 16 yönetmelik + 1 tebliğ (Bağımlılık Merkezleri, ÇÖZGER, Emniyet Sağlık Şartları, Evde Sağlık ve Palyatif Bakım 2026, Açıktan Kura, Nöromusküler, SB Döner Sermaye, KÖİ Uygulama, Uluslararası Sağlık İş Birliği, Adli Psikiyatri, SGK İlaç Geri Ödeme, 5 İSG yönetmeliği, Tehlike Sınıfları Tebliği) (../.khgmmg.py); Organ Nakli Merkezleri Yönergesi (KHGM PDF, ../.khgmorgan.py); Basamaklandırma Genelgesi 2019/18 (2022 kitabı s.469-471; ajan 2019/10 okumuştu, görüntüde 2019/18 — 2019/10'u kaldırır) ve Uzman Hekimlerin Hizmet İçi Eğitimi Genelgesi (TKHK 03.12.2012). KHGM sayfa adresleri doğrudan PDF dönebiliyor. Sonuç 1440 kayıt / 1427 tam metin.
- 2026-11-07: İmza Yetkileri Yönergesi tarihi 16.07.2024 olarak doğrulandı (her iki kopyada "OLUR 16/7/2024"); 17.07.2024 yanlıştı.
- 2026-11-07: Çift temizliği. Tüberküloz Aktif Sürveyansı 2014/31 iki kayıttı (sbg-103529 kısa, tuberkuloz-aktif-surveyansi-genelgesi ekli uzun) → uzun dosyaya sayi 2014/31 ve başlık verildi, tarih 31.10.2014 (belgedeki tarih; 20.11.2014 saglik.gov.tr liste tarihiydi). Ayrıca 6 çift elle-duzeltme.json'da başlık/tarih eşitlenerek birleştirildi (../.ciftbirles.py, .ciftbirles2.py): Gebe Okulları Y., Diş Protez Lab. Y., Mezarlık Yerleri Y., Trafik Hizmetleri Döner Sermaye Y., İmza Yetkileri Yönergesi, Merkez Döner Sermaye Yönergesi (3 kopya). Tarama aracı ../.ciftara.py (başlık benzerliği ≥0.9) ve ../.ciftbak.py (metin benzerliği). Aynı adlı farklı yıl genelgeleri (Kırım-Kongo, Yetki Devri vb.) ayrı belgedir. Sonuç 1417 kayıt / 1404 tam metin.
- 2026-11-07: Tarih düzeltmeleri (../.k26tarih.py): 2025/8 Tıbbi Cihazlar → 2025-09-04 (Lexpera yayım tarihi), 2005/167 Antineoplastik → 2005-11-09 (İstanbul İSM + PDF), Bağlı ve Ek Sağlık Tesisleri Yönergesi → 2026-01-06, Makam Onayı 300477995 (kitaptaki ../../2025 yanıltıcı). 2025/9 ve 2017/05 yalnız yıl kaldı.
- 2026-11-07 öğle: HSGM 2020 Mevzuat Kitabı (İzleme ve Değerlendirme Personeli İçin; PDF=s.+7) karşılaştırıldı (../.k20es.py; büyük harfli çok satırlı başlıklar bölünüyor, elle kontrol edildi). 2 belge eklendi: Hasta ve Çalışan Güvenliğinin Sağlanmasına Dair Yönetmelik (RG 06.04.2011/27897; mevzuat.gov.tr aramada çıkmadı, RG zaman aşımı → kitaptaki metin, ../.k20hcg.py) ve Aile Hekimliğinde Bedelli Askerlik yazısı (k20-*, luna ile görüntüden). Sonuç 1424 kayıt / 1411 tam metin. Bekleyen kitap yok.
- 2026-11-07 sabah: Kitap karşılaştırmaları. SB Yönergeler ve Genelgeler Kitabı 2026 (../sb-yonergevegenelge2026pdf.pdf, PDF=s.+14): 245 belgeden 234 sitede vardı, 11 eklendi (k26-*). 2024 kitabı (../sb-yonerge-ve-genelge-kitabi-2024.pdf, PDF=s.+14): 240 belgeden 239 vardı, Doku Tipleme Lab. Yönergesi eklendi (k24-*, yürürlükten kaldırıldı 24/10/2024). MEVZUAT_KITABI_2022.pdf (PDF=s.+6): 128 başlıktan 102 eşleşti, kalanların çoğu yönetmelik ekleri; 8 taranmış yazı eklendi (k22-*), E-Reçete 2018/2 zaten vardı. Künye tanımları ../arastirma/kitap-yeni.json, yazıcı ../.kitapyaz.py; görüntüler/parçalar ../arastirma/k26, k24, k22. İçindekiler ayrıştırıcı ../.tocparse.py (x.y.z numaralı), ../.k22es.py (noktalı satırlı). Sonuç 1422 kayıt / 1409 tam metin (564470a). Sırada: ../halk-sagligi-genel-mudurlugu-2020-mevzuat-kitabi-...pdf karşılaştırması.
- 2026-11-07 gece: HSGM mevzuat sayfası (hsgm.saglik.gov.tr/tr/mevzuat.html; sayfa içi 'publications' JSON dizisi, 486 kayıt) tarandı; sitede olmayan 347 belge eklendi (araclar/hsgm_aktar.py; liste ../arastirma/hsgm/liste.json, PDF'ler ../arastirma/hsgm/pdf/). Metin katmanlı PDF'ler pdfplumber x_tolerance=1.5 ile çıkarılıyor; yazı tipindeki sedil işaretleri boşluğa çevriliyor (harf_onar). 23 taranmış belge ajanlarca görüntüden yazıldı (../.hsgmbirles.py birleştirir). 308 otomatik metin ajanlarca düzenlendi (kontrol_edildi: true). Yeni tür: bkk (Bakanlar Kurulu Kararları). Eklenemeyen 3: Evde Sağlık Yönetmeliği ve İç Kontrol Usul ve Esasları (mevzuat.gov.tr'de 404), Polio AFP yazısı (HSGM PDF 404). Tarih: hsgm-tarih-1/2.json; 10 belgede tarih yok.
- Ajan dersleri: hy3/hy4free görüntü okuma işlerinde takılıyor (15+ dk, çıktı yok); metin düzenlemede kısa 'hemen kaydet' talimatıyla çalışıyorlar. Ajan bitince dosyaları gerçekten kontrol et (bazıları 'düzenledim' deyip yazmadı; bazıları künyeyi sildi → ../.hsgmkunye.py onarır). Biten/eski ajanların kimlikleri ~/.codex/sessions/2026/MM/DD/*.jsonl dosya adlarından bulunup close_agent ile kapatılabilir.
- 2026-11-06 akşam: Liste sayfalarına ve aramaya tarihe göre sıralama (site/assets/ara.js, tablo satırlarında data-ad/data-tarih). Kanunlara kabul tarihleri (kanun-kabul-tarihi.json; mevzuat.gov.tr 'Kabul Tarihi' satırından + TBMM); kalan 3: 927, 560 (KHK, kanun listesinde yanlış türde), 4128 değişiklik. Genelgeler: tam tarihler genelge-tarih-2.json + elle-duzeltme; kullanıcı kararı: gün/ay bulunamazsa genelge numarasındaki yıl tarih alanına yazılır (genelge-yil.json, ../.genelgeyil.py). Atıf aramaları ../arastirma/gtarih2. Yayın: Pages yüklemesi 10 dk'da zaman aşımına düşüyordu → yayinla.yml'de deploy-pages timeout 30 dk.
- 2026-11-06 akşamüstü: Künye olarak kalan 23 kayıt yeniden arandı → 9'u tam metin oldu (1065 kayıt / 1052 tam metin), 1'i gizlendi (7183 'Biyosidal/Halk Sağlığı Kanunu' künyesi hatalı; 7183 = Turizm Tanıtım Ajansı K.). Kalan 13'ün nedenleri ../arastirma/eksik23/sonuc-*.json'da. Ajanların kabuğunda ağ yok: adres bulurlar, indirmeyi ana oturum yapar. OCR (ocr_toplu/macOS Vision) bu ortamda boş çıkıyor; taranmış PDF'leri görüntüden ajanlara yazdır (../arastirma/eksik23/metin-*.md, ../.kunyeyaz.py <id> <kaynak> <url> 1 <metin...>). RG arşiv metin dosyalarında (arastirma/arsiv/<sayı>.txt) SAYFA n = PDF sayfa n-1 olabilir; görüntüyle doğrula. resmigazete.gov.tr erişimi aralıklı (bazen zaman aşımı). Künyedeki RG sayıları yanlış olabiliyor (7478 Köy İçmesuyu: 9631 değil 11306).
- 2026-11-06 öğleden sonra (Opus):
  - Yayın hatası 4685ff5'teki bozuk Kutanöz künyesindendi; d41bd14 onardı. site_uret.on_bilgi_ayir artık kapanışı olmayan künyede durmuyor, uyarı veriyor (3d9aa25).
  - Eczacılar Birliği Kanunu (6643) mevzuat.gov.tr güncel metin (../.mgdegistir.py <glob> <tur> <no> <tertip>). 5181 ve 3575 sayılı kanunların Türkçe harfleri luna ile düzeltildi (resmigazete.gov.tr buradan zaman aşımına düşüyor). 2004/73 ve 2005/88 verem genelgeleri görüntüden yeniden yazıldı.
  - 4 sayılı CBK (TÜSEB/TİTCK) kaydı RG PDF'inden yalnızca sayfa başlığı çıkmıştı; mevzuat.gov.tr güncel metninin 45. (TİTCK, 2020'de mülga) ve 47. (TÜSEB) bölümleriyle değiştirildi (../.cbk4.py).
  - Tarih/sayı: ../.tseksik.py (derlenmiş _site dizininden eksikleri türe göre sayar, /tmp/csm-tseksik.json). ../.tsek.py → zenginlestirme/otomatik-ts2.json (kanun başlık/metinlerinden; 38 kayıt). Ajan turu 1: ../arastirma/ts/girdi-NN → cikti-NN; ../.tsbirles.py denetleyip zenginlestirme/ajan-tarihsayi-2.json yazar (96 kayıt). Eksik 239 → 114. Tur 2 (yalnız web araması): ../arastirma/ts2/ (../.tsparti2.py), birleştirme için .tsbirles.py'deki D yolunu ts2 ve çıktı adını ajan-tarihsayi-3.json yap.
  - Verem Savaşı Hizmetleri Genelgesi (sbg-11112) TAMAM (4ea9cbe): 10 parça ayrı dosyalara yazıldı (../arastirma/verem/parca-N.md), 240 dpi görüntülerle (../arastirma/ocr-yeniden/verem-hd/) ikinci ajan turunda doğrulandı, ../.veremson.py ile birleştirildi; eski metin /tmp/verem-eski.md. Ders: ajanlar aynı dosyayı parça parça düzenleyince eski OCR arada kalıyor; uzun belgeleri ayrı parça dosyalarına yazdırıp birleştir. Tek geçişli luna okuması başlıkları yanlış okuyabiliyor; doğrulama turu şart.
  - 2. tur tarih/sayı TAMAM: ajan-tarihsayi-3.json (43 kayıt). Eksik 239 → 75. ../.tstutarli.py tutarlılık denetimi; düzeltmeler elle-duzeltme.json'da (Verem Savaşı Kanunu 5368/RG 7183 — eskiden 7183 sayılı Biyosidal/Halk Sağlığı Kanunu ile yanlış birleşiyordu; genelgelerde sayı = 'YYYY/N' genelge numarası olmalı, evrak numarası çiftleri ayırıyor).
  - Ajan döngüleri: wait_agent'ı uzun timeout ile çağırma (600 sn) — diğer araç çağrılarını ve bildirimleri tıkıyor. 20 sn bekle + 40 sn uyku kalıbını kullan; spawn 'thread limit' hatasında 60 sn bekleyip yeniden dene. Biten ajanı mutlaka close_agent ile kapat (kapanmayan biten ajanlar 6'lık sınırı dolduruyor).
  - hy3 reasoning_effort 'medium' desteklemiyor (low/high/max).
- 2026-11-06 öğle: Kontrolsüz kalan 8 eski RG belgesi (Nükleer, Maden ve Taş Ocakları, Gıda Plastikleri, Kombinalar, TSK Sağlık Yeteneği, Hayvan Sağlık Memurları, Süt Mamulleri, Sağlık Kurulları) luna ajanlarıyla beşer sayfalık parçalar halinde görüntüyle karşılaştırılıp düzeltildi; hepsinde kontrol_edildi: true. Görüntüler ../arastirma/ocr-kalan/ (../.kalan8.py; bozuk PDF sayfalarında gömülü görüntü çıkarılıyor). Artık RG arşiv belgelerinin tamamı (32) kontrol edildi.
- 2026-11-06 öğleden önce SONUÇ: 1085 kayıt, 1033 tam metin (başta 1117/972). Künye olarak kalan 52 kayıt: resmî kaynağı bulunamayan ya da kaynağı yalnızca liste sayfası/resim olan saglik.gov.tr kayıtları, mevzuat.gov.tr'den kaldırılmış birkaç yönetmelik (TİTCK Teşkilat, İnsan Doku ve Hücreleri, Acil Servis Tebliği), RG arşivinde bulunamayan 5 eski kayıt (408 sayılı Maden Suları K., Sivil Müdafaa Nizamnamesi, Parlayıcı Patlayıcı Tüzüğü, Köy Sağlık Memurları Y. vb.).
  - PR #1 GitHub'da merged (a5be4a9).
  - Eski RG arşiv metinlerinden 24'ü ajanlarca görüntüyle kontrol edildi. Kontrolsüz kalan 8 (künyede ocr: true, kontrol_edildi yok): Nükleer Tesisler Tüzüğü (13 s.), Maden ve Taş Ocakları Tüzüğü (49 s.), Gıda ile Temas Eden Plastikler Y. (36 s.), Özel ve Resmi Kombinalar Y. (14 s.), TSK Sağlık Yeteneği Y. (35 s.), Hayvan Sağlık Memurları Mektebi Nizamnamesi (sayfa görüntüleri hatalı üretildi), Süt ve Süt Mamulleri Nizamnamesi (ajan hatalı düzeltti, geri alındı), Sosyalleştirilmiş Sağlık Kurulları Y. (tek sayfada başka belgelerle iç içe). Görüntüler ../arastirma/ocr-arsiv/ (araclar/rg_arsiv_cikar.py sütunlu çıkarıcı; ../.arsivgorsel.py görüntü üretir).
  - Ajanlara çok belgeli iş verme: hız sınırında yarıda kalıyor. Tek belgelik görev + başlatmalar arası ~45 sn bekleme işe yaradı.
- 2026-11-06 öğle (yarım iş — buradan devam et):
  - Künye tamamlama: ../arastirma/grup1-6.json kayıtlarına ajanlar resmî adres buldu (../arastirma/sonuc*.json, sonuc-rg.json). araclar/kaynaktan_aktar.py bu adreslerden metni alır (PDF → segmentler/kunye-kaynak.json, Word/HTML → doğrudan icerik). Atlanacaklar ../arastirma/atla.json. Taranmış PDF: kaynak-isleme/indirilen içinde `ocr_toplu.py --kaynak-dizin . kunye/*.pdf`, sonra `kitaptan_cikar.py --kaynak-dizin kaynak-isleme/indirilen kaynak-isleme/segmentler/kunye-kaynak.json`.
  - Eski RG (1926–1999, fihrist yok): arşiv PDF'leri kaynak-isleme/indirilen/rg-arsiv/<sayı>.pdf, sayfa metinleri ../arastirma/arsiv/<sayı>.txt; ajanlar sınırları ../arastirma/arsiv/sinir1-3.json'a yazıyor. Sonra araclar/rg_arsiv_segment.py → segmentler/rg-arsiv.json → kitaptan_cikar.
  - OCR kontrolü: ../arastirma/ocr-kontrol/liste.json ve liste2.json (sayfa PNG'leri) — ajanlar düzeltip duzeltildi/kontrol_edildi ekliyor.
  - Resmî Gazete HTML'leri tek tablo hücresine sıkışıyordu ve harfler bölünüyordu: mevzuat_gov_aktar.html_md artık düzen tablolarını açıyor, satır içi etiketleri boşluksuz kaldırıyor. araclar/rg_yeniden.py bozuk olanları yeniden üretti (24 dosya).
  - Çiftler: site_uret.ciftleri_birlestir (aynı tür+tarih+sayı ya da aynı başlık özü; tarih/sayı/yıl çelişmiyorsa; iki tam metinse metin benzerliği ≥0.8). Genelge no 2023/03 = 2023/3. Tarihler ISO'ya çevriliyor.
  - Tarih/sayı: kaynak-isleme/zenginlestirme/otomatik-tarih-sayi.json (metinden düzenli ifadeyle; ../.tarihsayi.py) ve ajan-ts1-5.json (ajanlar; ../.tsdenetle.py ile denetlendi). elle-duzeltme.json elle başlık düzeltmeleri.
  - Ajan modelleri bugün sık 429 verdi (hy3, hy4free, Gemini Flash kotası doldu); luna en kararlısıydı.
- 2026-11-06 durumu: Sayfa kontrolü (323 belge) ve genel OCR kontrolü (540 belge) TAMAMLANDI; tüm OCR'lı belgelerde kontrol_edildi: true var. Ajanlar birçok belgede uydurma giriş/madde/sayı buldu ve kaynaktaki metinle değiştirdi; okunamayan yerler [?].
- Ajanlar zaman zaman künyedeki "id:" satırının ilk harfini siliyor ("d: ..."). Derleme öncesi ../.idkontrol.py ile kontrol et; site_uret.py artık id/tür yoksa dosya adından tamamlıyor.
- İki site_uret.py aynı anda çalıştırılmamalı (_site klasörünü siliyor).
- WorkBuddy (workbuddy-ai/hy3, hy4free) ajanları sık sık 429/502 verdi ve bazen "çalışıyor" görünüp takıldı; 20+ dk dosya değişmezse kapat ve işi luna/Gemini'ye ver.
- mevzuat.gov.tr aktarımı tamamlandı (son tur 13 yeni metin; 66 kayıt mevzuat.gov.tr'de bulunamadı — bunlar Resmî Gazete ya da yalnızca künye olarak kaldı). Künyesi kalan kayıt: ~145.
- ÖNEMLİ (2026-11-05): Bölüm başlığı yazılı olup gövdesi taranmış görüntü olan sayfalar (metin 80–600 karakter, büyük görüntü) OCR'dan kaçmıştı; bazı ajanlar bu kısımları UYDURMUŞTU (ör. 2025/6 Teftiş genelgesinde yanlış birim, sayı ve maddeler). 353 sayfa OCR'landı (ocr_toplu.py --sayfalar). Etkilenen 323 belgenin künyesinde `sayfa_kontrol` alanı var; ham OCR'ları kaynak-isleme/ocr-ek/<id>.txt. Ajanlar bu sayfaları görüntüyle karşılaştırıp düzeltiyor; bitince sayfa_kontrol silinip kontrol_edildi eklenir. kitaptan_cikar artık metni <600 karakter olan sayfalarda OCR varsa onu kullanıyor.
- Ajan talimatlarında "eksik kısmı tamamla" denirken mutlaka "yalnızca görüntüde gördüğünü yaz, tahmin etme" vurgulanmalı.
- 2026-11-05 akşam durumu:
  - Künye kayıtları tamamlanıyor: araclar/mevzuat_gov_aktar.py (güncel metin; kaynak-isleme/mevzuat-gov/eslesme.json) ve araclar/resmi_gazete_aktar.py (ilk yayımlanan metin; segmentler/resmi-gazete.json). Tam metin 661 → 967. mevzuat.gov.tr erişim kesintisinde aktarım ~221/325'te durdu; erişim gelince eslesme.json'daki boş kayıtları silip yeniden çalıştır.
  - saglik.gov.tr: tebliğ ve alt site sayfaları da izleniyor; sayfa içi genelge metinleri (pages_content) içeriğe alınıyor (saglik_gov_aktar.html_yaz).
  - Resmî Gazete takibinde Gemini kullanılmıyor (kullanıcı kararı); depo ayarında "Allow GitHub Actions to create and approve pull requests" açıldı.
  - OCR hızlı kontrolü sürüyor: künyede `kontrol_edildi: true` olanlar ikinci kez kontrol edildi (243/540; bu turda sonraki 5 genelge sayfası görüntüyle karşılaştırıldı). Kalan: `grep -l '^ocr: true' icerik/*/*.md | xargs grep -L '^kontrol_edildi: true'`.
  - 2026-11-05 (hızlı kontrol, 7 genelge): tütün 2015/6, üreme sağlığı 2010/83, verem 2011/65, yargı kararı 2015, yenidoğan işitme 2014/27, K vitamini 2021/11, yetki devri 2024/5 kaynak kitap sayfalarıyla karşılaştırılıp düzeltildi; 7 dosyaya da `kontrol_edildi: true` eklendi. En yoğun düzeltmeler işitme tarama, K vitamini ve yetki devrinde (bozuk Türkçe karakter, kopuk kelime, `###` başlık, sayfa üst bilgisi/e-imza kalıntısı); yetki devrinde onay makamı kaynağa göre "İl Sağlık Müdürü" olarak düzeltildi, imza bloğu eklendi. Okunamayan sayı/genelge no ve ek URL'si `[?]` ile bırakıldı.
- OCR düzeltmesi tamamlandı (2026-11-05). Yeni eklenen OCR'lı belgeler için aynı ajan akışını kullan.
- Ajan raporlarındaki notlar: bazı yönergelerde onay tarihi kaynakta boş ("…/…/2019"); bu künyeler bilerek boş bırakıldı. Birim adları künyede bugünkü adlarla, metinde eski adlarla geçebilir.
- Resmî Gazete takibi için depo Settings > Secrets'a GEMINI_API_KEY eklenebilir; otomatik PR için Actions > "Allow GitHub Actions to create pull requests" açılmalı.
- saglik.gov.tr'de 62 genelge kaydı alt liste sayfası (ör. devredilen birimlerin genelgeleri) olarak kaldı; ayrıca taranmadı.
- Künye tarih/sayı eksikleri için araclar/zenginlestirme_listesi.py + kaynak-isleme/zenginlestirme/*.json katmanı hazır, henüz kullanılmadı.


- 2026-11-08: Başka kanun/KHK değiştiren 28 KHK siteden çıkarıldı, yedek/cikarilan-khk/ altında (BENIOKU.md listeli). 443, 524, 560, 633, 663 sitede. Genel Tıbbi İşlemler 2023 PDF (E-42516296-030.02) metni sbg-103768 kaydına eklenecek; 2025 kaydı (TR-110034) ayrı belge.

- 2026-11-08: 253 değiştiren kanun + KHKyi değiştirerek kabul eden 2 kanun yedek/cikarilan-kanun/ altına; 443, 524, 560, 633, 663 KHKleri de yedek/cikarilan-khk/ altına taşındı. Sitede KHK olarak yalnız 383 kaldı. site_uret.py artık yedek/ altındaki belgeleri katalogdan künye olarak geri getirmiyor. 4924, 6428 ve TÜSEB kanunu (asıl kanunlar) sitede. Site: 1789 kayıt, 1776 tam metin.

- 2026-11-08: Kanun ve KHK bölümü Cemil Özcan Ek I + Ek III ile birebir (57 kanun + 3 KHK). Ek dışı 36 kanun yedek/ozcan-disi-kanun/, çiftler yedek/cift-kanun/ altında. KHK değiştirerek kabul eden 2 kanun ekte olduğu için icerik/khk/ altına geri alındı. Site: 1752 kayıt, 1739 tam metin.

- 2026-11-08: Detaylı arama düzeltildi: ara.js kök yolu stil.css?v= eki yüzünden bozuktu (dizin yanlış adresten isteniyordu). Tam metinler assets/metin/N.json parçalarına bölündü (parca.json), ara.js parçaları ilerleme bilgisiyle tarıyor, hata mesajı veriyor; ara.js?v= sürüm eki eklendi.

- 2026-11-08: Tüzükler bölümü Özcan Ek II + Ek IV ile birebir (30 tüzük). Belediye Mezarlıkları Nizamnamesi ve Tıbbi Deontoloji Tüzüğü kopyaları yedek/cift-tuzuk/ altında. Site: 1750 kayıt, 1737 tam metin.

- 2026-11-08: hsgm-1021 Tütün Bağımlılığı Tedavisi Eğitimi kaynak PDF (12 sf, taranmış) Vision OCR ile yeniden okunup düzenlendi: yazı + Ek-1 (2013 olur, usul-esaslar) + Ek-2 yönetmelik (2011 ilk metin) + Ek-3 bilgilendirme + 23.06.2025 koordinatör yazısı. hizalar(): belge içindeki "T.C." ile başlayan kurum başlıkları da ortalanıyor (34 sayfa etkilendi). Not: swiftc SDK uyumsuz; OCR için araclar/ocr_vision.js (osascript, escalated) kullan.

- 2026-11-08: Başlıklardaki "Tarihi:.. Sayısı:.. R.G. .." öneki site_uret.alanlari_duzelt ile siliniyor (5 kanun). 4 genelge + Çeltik talimatnamesi adları elle düzeltildi; sbg-10539 (uygulama talimatı) ve sbg-10540 (idari şartname) artık ayrı kayıt. Site: 1751 kayıt.

- 2026-11-08: site_uret.ad_temizle: genelge dışındaki türlerde görünen addan sondaki (gg.aa.yyyy), (yyyy), (Karar Sayısı: n), (No: x), Makam Onayı, "... tarih ve ... sayılı Resmi Gazete" ekleri ve tebliğ/yönergede sondaki yyyy/n siliniyor; sayı boşsa Sayı alanına taşınıyor. Yalnız gösterimde (eşleştirme ham adla). sbg-11288 ve sbg-11263 yönerge adları elle düzeltildi.

- 2026-11-08: CBK bölümündeki 477/483 yönetmelik kopyaları yedek/cift-cbk/ altına (yönetmelik kayıtları duruyor); Beşeri Tıbbi Ürünlerin Fiyatlandırılmasına Dair Karar icerik/bkk/ altına taşındı (tur bkk). ad_temizle "(Kararname Numarası: n)" ekini de siliyor. Site: 1748 kayıt.

- 2026-11-08: Değişiklik listesi: araclar/degisiklik_listesi.py mevzuat.gov.tr iframe sayfalarından "...YÜRÜRLÜĞE GİRİŞ TARİHLERİNİ GÖSTERİR LİSTE/TABLO" tablolarını (colspan/rowspan açarak) kaynak-isleme/mevzuat-gov/degisiklik-listeleri.json dosyasına toplar (52 tablo; yeni kayıtlar için yeniden çalıştır). site_uret.degisiklik_listesi_ekle kanun/khk/cbk/tüzük/yönetmelik sayfalarının sonuna "## DEĞİŞİKLİK LİSTESİ" tablosu ekler: resmî tablo varsa o (metindeki eski/bozuk liste silinir), yönetmelik/tüzükte metindeki RG tablosu temizlenip değişen maddelerle zenginleştirilir, hiçbiri yoksa metindeki (Değişik:/Ek:/Mülga:) notlarından derlenir. Şu an: 51 kanun, 116 yönetmelik, 6 tüzük, 2 CBK, 1 KHK.

- 2026-11-09: Logo (site/assets/simge.svg) artı/haç işaretinden belge + nabız çizgisi simgesine çevrildi (yeşil #0f766e zemin).

- 2026-11-10: Yönetmelik, tebliğ ve CBK bölümlerindeki "... Değişiklik Yapılmasına ..." başlıklı 328 kayıt (329 dosya) yedek/cikarilan-degistirici/ altına taşındı (BENIOKU.md listeli). Ana metinlerdeki değişiklik listeleri duruyor. Site: 1420 kayıt, 1408 tam metin. Not: paketli Python ortamı kayboldu; yerel üretim sistem python3 ile yapıldı.

- 2026-11-10: 5179 ve 3572 (KHKyi değiştirerek kabul eden kanunlar) icerik/kanun/ altına taşındı (eski_tur: khk ile eski adres yönlendirmesi; site_uret eski_tur alanını destekliyor). 5179 metni RG sayısının tamamını içeriyordu; yalnız 5179 bölümü bırakıldı, 32 bölünmüş sözcük birleştirildi. 3572 mevzuat.gov.tr ile karşılaştırıldı, farklar sonraki değişiklikler.

- 2026-11-10: KHK bölümü Kanunlar bölümüyle birleştirildi: site_uret GRUP={"khk":"kanun"}; tur/kanun.html "Kanunlar ve Kanun Hükmünde Kararnameler" (60 kayıt), tur/khk.html yönlendirme; KHK belgelerinin türü khk olarak kalır. ara.js khk kayıtlarını kanun kutusuyla süzer.

- 2026-11-10: PR #2 (RG takip ajanı) birleştirildi: Peynir Tebliği 2026/24 temizlendi ve künyesi tamamlandı; TÜSEB Bilim Kurulları değişiklik yönetmeliği yedeğe, ana yönetmelik mevzuat.gov.tr güncel metniyle eklendi (MevzuatNo 21287). 663 KHK ve 4924 Kanun yedekten geri alındı. Not: sistem python3 için SSL_CERT_FILE=/tmp/pylib/certifi/cacert.pem gerekiyor.

- 2026-11-11: HSGM yayın listesindeki 9 eksik belge eklendi: genelge cb-2019-2, cb-2019-12, bb-2015-1 (RG künyeli); yazı hsgm-liste-224/276/28/26; değiştirici yönerge hsgm-liste-104 (Madde 20/A, Ek-2 şema özeti) ve hsgm-liste-333 (OCR). 2015/1 tarihinde yalnız yıl (imza tarihi yok). Site: 1433 kayıt, 1421 tam metin.

- 2026-11-11: 5179 sayılı Kanun durumu "yürürlükten kaldırıldı" yapıldı; konu alanına 5996 sayılı Kanun md. 47/1 (RG 13.06.2010/27610, yürürlük 13.12.2010) notu eklendi (TBMM kanun metninden doğrulandı: kanunun tamamı kaldırılmış).

- 2026-11-11: Türk Gıda Kodeksi Peynir Tebliği 2026/24 sağlık dışı sayılarak yedek/saglik-disi/teblig/ altına taşındı. rg_takip.py: yedek/ altındaki rg-*.md kaynakları yeniden önerilmiyor; Türk Gıda Kodeksi ürün standartları (takviye, bebek, katkı, bulaşan, etiketleme vb. sağlık anahtarı yoksa) atlanıyor. Site: 1432 kayıt, 1420 tam metin.

- 2026-11-11: Kullanıcı isteğiyle Peynir Tebliği yedekten de silindi (yedek/saglik-disi kaldırıldı). Yeniden eklenmesini rg_takip.py içindeki Gıda Kodeksi ürün standardı süzgeci engelliyor.

- 2026-11-11: rg_takip.py artık hiçbir Türk Gıda Kodeksi düzenlemesini almıyor (kullanıcı kararı).

- 2026-11-11: Kullanıcı isteğiyle Peynir Tebliği 2026/24 geri eklendi (ac9fba6 hali) ve rg_takip.py Gıda Kodeksi süzgeci kaldırıldı; yalnız yedek/ altındaki kayıtları yeniden önermeme kuralı kaldı. Site: 1433 kayıt.

- 2026-11-11: Tek hücreli tabloya sıkışmış 4 metin (Bebek Formülleri ve Devam Formülleri Tebliği 2019/14 [künye düzeltildi], Bağlı Kuruluşlar Hizmet Birimleri Yönetmeliği, Kordon Kanı Bankacılığı Yönetmeliği, Tıbbi Kötü Uygulama Sigortası Tebliği) kaynaktan yeniden aktarıldı. mevzuat_gov_aktar.duzen_tablolarini_ac iç içe tablo hatası düzeltildi. Liste tablolarında RG sütunu yalnız RG türlerinde (kanun, khk, cbk, yönetmelik, tebliğ, tüzük, bkk) ve yalnız tarihle gösteriliyor.

- 2026-11-11: hsgm-1029 SHM Yönergesi künyesine PDF e-imza barkodundan tarih 13.03.2026 ve sayı E-11045126-010.04-308272123 eklendi.

- 2026-11-11: Liste tablolarında RG sütunu yeniden tarih / sayı gösteriyor; tüzük listesinde Sayı sütunu yok.

- 2026-11-11: hsgm-444 4207 İzleme Formu PDFden tablo olarak yeniden yazıldı. md tablolarında "^^" hücresi üstteki hücreyle birleşir (rowspan); hücre içinde <br> destekleniyor.

- 2026-11-11: Yönetmelik listesinde de Sayı sütunu kaldırıldı.

- 2026-11-11: Kanun/KHK/CBK/BKK/tüzük/yönetmelik için "Son Değişiklik" sütunu (site_uret.son_degisiklik_bul: değişiklik listesi + metin notlarındaki en yeni tarih ≤ bugün; yoksa Tarih). Liste sıralamasına "Son değişikliğe göre" seçenekleri ve sütun başlığı tıklaması eklendi (ara.js data-son). Ana sayfa Son düzenlemeler son değişiklik tarihine göre sıralanıyor.

- 2026-11-11: Çift kayıt hsgm-1190 (SHM UHDS yazısı) silindi; aynı metin hsgm-1211 olarak duruyor (başlık yazının Konu satırıyla aynı).

- 2026-11-11: ara.js son değişiklik sıralama hatası düzeltildi (karsilastir içinde tur değişkeni ilk karşılaştırmada değiştiriliyordu).

- 2026-11-11: Son Değişiklik sütunu tebliğlere de uygulandı; son_degisiklik_bul metindeki "Yayımlandığı Resmî Gazete" tablolarını da tarıyor (35 tebliğden 9u değişmiş).

- 2026-11-11: Yataklı Tedavi Kurumları İşletme Yönetmeliği adından "(Son Değişiklerle Beraber)" silindi (adres aynı).

- 2026-11-11: Site denetimi. İçerik: govde_temizle (görünmez tire, PDF madde imi karakterleri → •, e-imza altbilgileri, tekrarlayan sayfa numaraları, (cid:n), uzun çizgi dizileri, paragrafa yapışık başlıklar, mevzuat.gov.tr "tıklayınız" bağlantıları); tek satıra sıkışmış 18 mevzuat.gov.tr metni yeniden aktarıldı; RG sayısının tamamını içeren 2 maden yönetmeliği yalnız kendi metnine indirildi; hsgm-89 Biyosidal Ürünle İşlenmiş Eşyalar Tebliği (yalnız fihrist vardı) RG metniyle dolduruldu; sbg-10532, sbg-11343, aile hekimliği ödeme yön. tablo satırı bölündü. Çiftler: elle-duzeltme.json "ayni" alanı (5 kayıt birleştirildi, eski adresler yönleniyor). Metni 150 harften kısa kayıt künye sayılır (sbg-103722). Değiştirdiği Mevzuat bağlantıları _KIMLIK ile çözülüyor. Adlar: yapışık parantez, sondaki nokta/Hk. siliniyor. Geliştirmeler: sayfa başına açıklama + canonical + Open Graph, sitemap.xml, robots.txt, 404.html, sayfa başına dön düğmesi, yazı boyutu A−/A+, Madde no ile atlama, içeriğe geç bağlantısı, md bağlantı desteği; Word/PDF indirmelerinde gerçek tablo (birleşik hücre dahil). Yerel sınama: pip --target /private/tmp/pylib python-docx reportlab pypdfium2. Site: 1427 kayıt, 1414 tam metin.

- 2026-11-11: Belge başında iki satıra bölünmüş adlar tek başlıkta birleşiyor (58 sayfa); mobil listede Tür yerine Tarih sütunu görünüyor; metin başlıkları yazı boyutu ayarıyla ölçekleniyor.

- 2026-11-11: Adli Tıp Kurumu Kanunu güncel adıyla (… ile İlgili Bazı Düzenlemeler Hakkında Kanun) listeleniyor; ad değişikliği künyedeki Not alanında (KHK 703/61). Adres aynı.

- 2026-11-11: Özcan 2. baskı Ek V (2025-2026 yönetmelikleri) ile karşılaştırma: 7 yeni yönetmelik mevzuat.gov.tr metniyle eklendi (Kenevir, TÜGETAT Enstitüsü, SGK Klinik Araştırma Ödemeleri, Aromaterapötik Ürünler, Tıbbi Bitki Çayları, Esenlik Hizmetleri, Elektronik Bilgilendirilmiş Rıza); 4 kayıt yeni yönetmelik metniyle değiştirildi (Tanıtım ve Bilgilendirme 2025, Radyasyon Onkolojisi 2025, Disiplin Amirleri 2026, GETAT 2026), eski metinler yedek/eski-surum/ altında. sbg-10481 Fizyoterapi Nizamnamesi tüzük kaydına birleşti (ayni). Yeniden Kurulacak Köyler Talimatnamesi tarihi 1938 (elle-duzeltme). Not: mevzuat.gov.tr araması için SSL_CERT_FILE=/etc/ssl/cert.pem. Site: 1433 kayıt, 1420 tam metin.

- 2026-11-12: Evlendirme Yönetmeliği (hsgm-46) künyesine BKK 10.07.1985-85/9747 ve RG 07.11.1985/18921 eklendi. GitHub arızasında takılan yayın boş commit ile yeniden başlatıldı.

- 2026-11-12: "Kan ve Kan Bileşenleri Yönetmeliği" (k-…) kaydı yanlış adlı kopyaydı (RG 04.12.2008/27074 metninin başlığı Kan ve Kan Ürünleri Yönetmeliği); oz-kan-ve-kan-urunleri-yonetmeligi kaydına birleştirildi (ayni), eski adres yönleniyor. Site: 1432 kayıt.

- 2026-11-12: Mülga (yerine yenisi çıkan) yönetmelikler ayrı kayıt olarak gösteriliyor: kimlik eski-<ad>-<yıl>, durum "yürürlükten kaldırıldı", alanlar kaldiran (kaldıran kaydın kimliği) ve isteğe bağlı yerine. site_uret: mulga() kayıtlar birleştirmeye girmez, listede "mülga" rozeti, künyede Yürürlükten Kaldıran / Yerine Geçen / Yürürlükten Kaldırdığı bağlantıları, dizin.json x=1. Eklenenler: Kan ve Kan Ürünleri Yön. 1983 (RG 18232 taramasından OCR; s11-19 luna/hy3 ajan, s20-21 elle), Kan … Yürürlükten Kaldırılmasına Dair Yön. 2008, Aile Hekimliği Uygulama Yön. 2010, Diyaliz Merkezleri Yön. 2010 (güncel kaydın RG bilgisi 01.03.2019/30701 olarak düzeltildi), yedek/eski-surum içindeki 4 eski metin (GETAT 2014, Radyasyon Onk. 2023, Tanıtım 2023, Disiplin Amirleri 2012) geri alındı; Obezite 2023 kaydına kaldiran eklendi. Site: 1440 kayıt.

- 2026-11-13: Üç mülga kayıt (Tanıtım 2023, Radyasyon Onkolojisi 2023, GETAT 2014) yanlışlıkla yeni yönetmeliğin metnini taşıyordu (site eski künyeyle zaten yeni metni gösteriyormuş); Resmî Gazete ilk yayım metinleriyle değiştirildi. Kullanıcı kararı: mülga metinlere sonraki değişiklikler işlenmeyecek.

- 2026-11-13: Obezite Merkezleri Yön. 2023 (mülga) metni biçimsizdi; RG sayfasından yeniden aktarıldı. sbg-10499 RSHMB ek ödeme yönetmeliğine başlık/madde biçimi verildi.

- 2026-11-13: Genel denetim (yalnız rapor, değişiklik yok). Bağlantılar: 1361 kaynak adresinden 4ü hatalı (hsgm-962 PDF 404, mevzuat.wiki 403, khgmdegerlendirmegelistirmedb alan adı yok, ttb.org.tr sertifika), 25 saglik.gov.tr TR-1034xx/1035xx sayfası "Sayfa Bulunmadı", k-diyaliz mevzuat.gov.tr bağlantısı boş sayfa. mevzuat.gov.tr kaynaklı 252 metin kaynağıyla karşılaştırıldı: güncel. Künyesi eski RGyi gösterip metni yeni yönetmelik olan 9 kayıt: k-ayakta-teshis, k-ozel-hastaneler, oz-asbestle, oz-cevresel-etki, oz-tibbi-cihaz-2011, oz-yatakli-tedavi-kurumlari-enfeksiyon, oz-turk-gida-kodeksi-gida-katki, oz-biyolojik-etkenlere, oz-hayvan-deneyleri-etik. OCR: 129 belge düşük kalite puanlı, 86 belgede 241 [?]. 73 yönetmelik RG ilk metniyle yürürlükte görünüyor. Betikler /private/tmp altında (geçici).

- 2026-11-13: Denetim önerileri uygulandı. (1) Künyesi eski RGyi gösteren 9 yönetmeliğin künyesi yeni yönetmeliğe göre düzeltildi; 6sının eski metni RGden mülga kaydı olarak eklendi (Özel Hastaneler 2002, Asbest 2003, Biyolojik Etkenler 2004 eski metinleri alınamadı: RG sayfası tek dosya/bağlantı yok). (2) Diyaliz: 13.11.2026/33429 yeni yönetmelik eklendi, 2019 metni mülga. Acil Servis Tebliği: 2022 metni eklendi, 2009 mülga. (3) 15 yönetmelik/tebliğ/tüzük RG ilk metninden mevzuat.gov.tr güncel metnine geçirildi; 3 yönetmeliğin yenisi eklendi, eskisi mülga (Halk Sağlığı Lab. 2019, Beşeri Tıbbi Ürünler İmalathaneleri 2017, TİTCK Bilimsel Danışma 2019). 48 RG-ilk-metin kaydı mevzuat.gov.tr aramasında bulunamadı (dokunulmadı). (4) Yeni: Engelli Özel Bakım Merkezleri Yön., TOGB Yön., Onaylanmış Kuruluşlar Tebliği, Beşeri Tıbbi Ürün Fiyat Tebliği, Sporcu Sağlık Raporları Yön., TGK Distile Alkollü İçkiler/Et Ürünleri tebliğleri, TGK Aroma Vericiler Yön.; taranmış PDF olan 3 karar (2313/11684, SHFK 2026/4 ve 2026/5) künye olarak. (5) 29 ölü kaynak bağlantısı kaldırılıp kaynağa not düşüldü. (6) Site: mülga süzgeci (liste+arama), mülga üst şeridi, Metin güvenilirlik etiketi, Hata bildir bağlantısı, künyede Açıklama (konu) satırı, araclar/baglanti_denetle.py + aylık workflow. Site: 1460 kayıt.

- 2026-11-13: OCR: kaynak PDFi tek belge olan en kötü 15 kayıt (hsgm yazıları, Kronik Yara Bakım ve Okul Kantinleri genelgeleri) luna ajanlarla sayfa görüntüsünden yeniden yazıldı (hy3/hy4free takıldı ya da 429 verdi). Yöntem: /private/tmp/ocrw/<n>/ altında sNN.png + mevcut.md -> out.md. Kalan düşük puanlı ~115 belgenin kaynağı saglik.gov.tr sayfası, RG arşiv taraması ya da kitap; görüntü hazırlığı ayrı iş. Bağlantı denetimi iş akışındaki YAML hatası düzeltildi.

- 2026-11-13: site_uret.yururluk_denetimi: metinlerdeki "… tarihli ve … sayılı RGde yayımlanan X yürürlükten kaldırılmıştır" hükmü sitedeki bir kaydı (RG tarih+sayı ve ad eşleşmesiyle) gösteriyorsa o kayıt üretim sırasında kendiliğinden mülga olur ve kaldırana bağlanır (şu an 15 kayıt; md dosyaları değişmez, künyede Açıklama=konu_ek). Klinik Araştırmalar 2011 elle mülga (kaldıran 13.04.2013/28617 sitede yok). HAP Yönetmeliği ve 3572 sayılı Kanun mevzuat.gov.tr güncel metnine geçirildi.

- 2026-11-13: Kaldıran dört yönetmelik eklendi (Çevresel Gürültü Kontrol 2022, İn Vitro Tanı Amaçlı Tıbbi Cihaz 2021, Yüzme Suyu Kalitesinin Yönetimine Dair 2019, Maden İşyerlerinde İSG 2013); yürürlük denetimi bunlarla 6 kaydı daha mülga yaptı (toplam 21). Kordon Kanı Yön. RG sayısı 25866 olarak düzeltildi.

- 2026-11-13: Üç iş sağlığı tüzüğü (Parlayıcı-Patlayıcı 1973, Yapı İşleri 1974, Maden ve Taş Ocakları 1984) mülga olarak işaretlendi; kaldıran 2014/6574, 2014/6572, 2014/6573 sayılı tüzükler RGden doğrulandı (17, 26, 25 Temmuz 2014). Özcan ekinde oldukları için sitede kalıyorlar.

- 2026-11-13: Üç tüzük daha mülga (İş Teftişi 5433/2022, Radyasyon Güvenliği 7742/2023, Nükleer Tesislere Lisans 6973/2023; kararlar RG PDFlerinden doğrulandı). KÖİ Uygulama Yönetmeliği (2014) ve TSK-JGK-SGK Sağlık Yeteneği Yönetmeliği (2016) güncel metinle eklendi; 2006 Kiralama Yönetmeliği ve 1986 TSK Sağlık Yeteneği Yönetmeliği mülga.

- 2026-11-14: Yeni tür ck (Cumhurbaşkanı Kararı); bkk grubunda listelenir, bölüm adı "Bakanlar Kurulu ve Cumhurbaşkanı Kararları". 11684 sayılı karar icerik/ck/ altına taşındı (eski_tur: bkk ile eski adres yönleniyor). rg_takip.py: "(Karar Sayısı: n)" içeren başlıklar ck türüyle alınır.

## 2026-11-14 — 11684 sayılı CK metni
- 11684 sayılı Cumhurbaşkanı Kararı ve eki liste (14 madde) RG görüntüsünden yazıldı. 7 genelge OCR düzeltmesi, Doğum Öncesi Bakım rehberi eki ve araclar/kalite_tara.py aynı commitle gönderildi.
- Bekleyen: Verem Savaşı Genelgesi (calisma/sg/06, out_a.md eksik olabilir), künye tarihleri, kalan OCR.

## 2026-11-14 (2)
- Mülga 2015 Evde Sağlık Yönetmeliği (RG 29280) eski- kaydı olarak eklendi.
- Verem Savaşı Genelgesi (sbg-11112): luna çıktıları (calisma/sg/06/out_*.md) görüntüyle karşılaştırıldı, uydurma/yanlış okuma içeriyor → UYGULANMADI. Mevcut metin de güvenilmez; künyeye uyarı kondu, kontrol_edildi false. Tarama çok bozuk; güvenilir çözüm için daha iyi bir kaynak gerek.
- Sitede tarihsiz 27 kayıt kaldı; metinlerinden tarih çıkarılamıyor.
- UYARI: luna ajanlarının düşük kaliteli taramalardan yazdığı metinler uygulanmadan önce görüntüyle örnek karşılaştırma yapılmalı.

## 2026-11-14 (3)
- 7 genelgenin luna metni Apple Vision OCR ile kelime bazında karşılaştırıldı (calisma/sg/NN/j): farklar yalnız üst/alt bilgi → güvenilir.
- sbg-10714 (Döner Sermaye İhaleleri 2008/42): 48 sayfanın yinelenen üst bilgileri ve sayfa numaraları temizlendi, sayfa sonunda bölünen paragraflar birleştirildi, madde imleri düzeltildi. EK-2 listesi hâlâ düz metin (tablo değil).
- sbg-11137 (GBP 2009): mevcut metinde tablolar eksik; Bakanlık .doc eki (calisma/sg/11/e00.doc.txt) tabloları düz metin veriyor → henüz uygulanmadı.

## 2026-11-14 (4)
- GBP 2009/17: sitede kitap taraması (sb-…2009-17) gösteriliyordu; Bakanlık .doc kaynaklı temiz sürüm (sbg-11137) elle-duzeltme tercih:true ile ana kayıt yapıldı, boru paragrafları gerçek tabloya çevrildi (25 tablo). Aşı takvimi ızgarası hücre konumları kaybolduğu için çıkarıldı (liste hâli metinde var).
- ciftleri_birlestir: tarih+sayı eşleşmesinde başlık örtüşme eşiği 0.8→0.9; yanlış birleşen Organ ve Doku Nakli Koordinatörlüğü Eğitim Yönergesi ayrıldı. Kurum Hedef Katsayısı çifti elle ayni ile korundu.
- Denendi/geri alındı: taranmamış kopyaya genel öncelik (kısa/eksik kurum kopyaları öne geçiyordu). İleride: benzer uzunluktaki çiftlerde temiz kopya tercih edilebilir (liste: bu oturum kaydı).

## 2026-11-14 (5)
- 8 çiftte taranmamış kopya elle tercih:true ile öne alındı (sbg-103558, 103541, 11156, 103551, sb-…seker-ve-tuz-2014-4, sbg-11128, sbg-11015, k-egitim-planlama-kurulunun); kelime karşılaştırmasıyla eksiksiz oldukları doğrulandı, tarih/sayı korunuyor. Kimlik Paylaşımı Yönergesi değişmedi (taranmış kopyada onay yazısı var).
- Açık: temiz kopyası belirgin kısa olan 6 çift (hastane yatak 2008/65, lab biyolojik materyal, kontrol programı 2018/25, K vitamini 2021/11, su arıtma) — kısa kopya özet/eksik mi bakılmadı.

## 2026-11-14 (6)
- kalite_tara.py düzeltildi: şapkalı harfler (â, û, î vb.) hata sayılıyordu; gerçek liste 103 değil 18 belge (çoğu form kutucuğu □). Önceki \"106 belge kötü OCR\" tespiti yanlış alarmdı.
- ASHGM Afetlerde Sağlık Hizmetleri/UMKE Yönergesi: kelime ortasındaki 331 büyük Ş düzeltildi.
- Temiz kopyası kısa olan 5 çift incelendi: uzun (taranmış) kopya daha eksiksiz (ek/form içeriyor) → değişiklik yok.
- Kalan gerçek iş: [?] işaretleri (kalite.json soru alanı), Verem Savaşı Genelgesi için daha iyi kaynak.

## 2026-11-14 (7)
- [?] temizliği: 2025 kitabının ilgili 258 sayfası (pdf sayfa = kitap sayfa + 14) calisma/q altına çıkarılıp Vision ile okundu (calisma/q/j, aday.json). 10 gerçek eksik kaynak sayfadan dolduruldu; onay bloklarındaki boş tarih yerleri (…/…/yyyy) [?] yerine … ile yazıldı (~55 yer). Kalan [?] çoğunlukla el yazısı evrak sayıları, şema/ek görselleri ve Verem genelgesi.

## 2026-11-14 (8)
- [?] ikinci tur: saglik.gov.tr sayfa adresleri doğrudan PDF döndürüyor (calisma/q2/<id>/e0.pdf + png + j OCR). Her [?] için sayfa kesiti (calisma/q2/kes, calisma/q/kes) görüntüden okundu: kesik cümle sonları, evrak sayıları, tablo değerleri dolduruldu (sbg-103624 poliklinik oda sayıları 0/2/4/7/9; 201-400 değeri 9 yazılmıştı, 7 olarak düzeltildi). İmza/damga/barkod yerine konmuş [?] işaretleri kaldırıldı. hsgm-883: kaynak taramada ekran görüntüsü yazılarının sağ kenarı kesik; [?] yerine […] ve açıklama notu.
- Kalan görünen [?]: Verem genelgesi (49), sbg-10729 (2, okunamayan form), sbg-11131 (1), oz-gida plastik (1; PDF s.40 sonrası), sbg-103527/103632.. kalanlar listede.

## 2026-11-14 (9) — UYDURMA METİN DENETİMİ
- Yöntem: taranmış kaynaklı her belge, kaynak PDF sayfalarının Apple Vision okumasıyla sözcük dizisi olarak hizalandı (calisma/q3/<id>/ = saglik.gov.tr PDFleri, 252 belge; calisma/q/ = 2025 kitabı, pdf sayfa = kitap sayfa+14, 229 belge). Sonuçlar: calisma/q3/denetim.json, aday_uydurma.json, aday_degisim.json; calisma/q/denetim2025b.json.
- Doğrulanan uydurmalar (eski ajanlar yazmış, kontrol_edildi true idi), kaynak görüntüden düzeltildi; eski hâlleri yedek/guvenilmez-metin/: sbg-103600 Seyahat Sigortası 2013/9 (ilk sayfa tümüyle uydurma), sbg-103437 Aile Hekimliği Formları 2010/48 (son paragraflar, imza, dağıtım), sbg-103508 Mezotelyoma 2010/77 (bir cümle sonu).
- sbg-11112 Verem Savaşı Genelgesi: tarama makineyle de okunamıyor; metin yedeğe alındı, sayfa künye + kaynak bağlantısı.
- Polio İmportasyon 2002/67: sb- kopyası öne alındı, şemalar görüntüden yazıldı. Ticari Alanlar 2011/43: sbg-103525 öne alındı (sb- kopyası ham OCR).
- Denetim küçük değişiklikleri (tek cümle) her zaman yakalamaz; düşük çözünürlüklü taramalarda puan 0.5-0.7 olur ama metin doğru olabilir. HSH Mevzuat Kitabı 2025 (63 belge), hsgm pdf (40), RG arşiv (30) HENÜZ denetlenmedi.

## 2026-11-14 (10)
- Denetim tamamlananlar: saglik.gov.tr/hsgm PDFleri (252 belge, medyan 0.97), 2025 Yönerge-Genelge kitabı (229, 0.95), HSH Mevzuat Kitabı 2025 (80, 0.97; mevzuat-kitabi.pdf, pdf sayfa = kitap sayfa+6, calisma/q4), RG arşiv (31, 0.95; PDFlerin kendi metin katmanı, calisma/q5), 2026/2022/2024/2020 kitapları (22 belge, calisma/q6_*; kaynak_pdf_sayfa alanı doğrudan pdf sayfası). Bu gruplarda yeni uydurma bulunmadı.
- Denetlenmeyen: kaynak bağlantısı olmayan 9 sbg-1034xx/1035xx belgesi, cb-2019 (2), ilaç fiyat kararı, aifd kaynaklı yönerge, PDFi bulunamayan 13 saglik.gov.tr belgesi.
- Araç: araclar/denetle_kaynak.py (calisma/denetle.py kopyası; yollar calisma/ klasörüne göre).

## 2026-11-14 (11)
- SHFK Kararları 2026/4 (8 sayfa) ve 2026/5 (2 sayfa) RG görüntüsünden yazıldı; tüm sayılar Vision okumasıyla sayım olarak karşılaştırıldı (fark yok). Aile Hekimliği Tarama ve Takip Katsayısı değişiklik yönergesi (sbg-103722) kaynaktan yazıldı.
- TİTCK Teşkilat ve Görevleri Yönetmeliği: mevzuat.gov.tr No 31825 404 veriyor, RG 05.04.2019 fihristinde yok → künye doğrulanamadı notu kondu.
- Tam metni olmayan 12 kayıt kaldı (kaynak bağlantısı yok ya da RG arşivinde aranmadı: Köy Sağlık Memurları 1946, Vilayet Sıhhat Müdür 1958, Yeniden Kurulacak Köyler 1938, 6 genelge/yönerge künyesi, Verem genelgesi).

## 2026-11-14 (12) — ÖNEMLİ BULGU: eski ajan metinlerinde atlama/uydurma
- 2025 Yönerge-Genelge kitabından (sb-…) ve bazı saglik.gov.tr PDFlerinden eski ajanların aktardığı metinlerde cümle/paragraf ATLAMA, yeniden yazma ve yer yer UYDURMA var (kontrol_edildi true olsa da). Düzeltilenler: UHD Genelgesi 2024/8 (3,5 sayfa eksikti + uydurma bölüm + yanlış imza), Yoğun Bakım Ziyaret 2019/09 (iki paragraf uydurma).
- Araçlar (calisma/): denetle.py (sözcük hizalama puanı), paragraf_denetle.py (kaynakta karşılığı olmayan paragraflar; yanlış alarmı çok), eksik_denetle.py / eksik_denetle14.py (kaynakta olup metinde olmayan parçalar — GÜVENİLİR), bosluk.py → bosluklar.json (60 boşluk, bağlamıyla), goster.py, kes.py (sayfa kesiti).
- Yeniden yazım: calisma/yeniden.json listesindeki 11 belge luna ajanlarına sayfa görüntülerinden baştan yazdırılıyor (çıktı calisma/yeniden/*.md); kabul ölçütü: eksik_denetle ile boşluk kalmaması + paragraf denetimi.

## 2026-11-14 (13)
- Luna ajanlarıyla sayfa görüntüsünden baştan yazılıp kabul denetiminden (calisma/kabul.py, kabul2.py: aday ile mevcut metni kaynak OCRına göre kıyaslar) geçen ve uygulanan belgeler: Kızamık/KKS 2010/20, Ulusal Organ ve Doku Nakli Koordinasyon Sistemi Yön., Yanık Tedavi Birimleri Yön., Toplum Ruh Sağlığı Merkezleri Yön., SH ve YSH sınıfı harici personel atama yön., SHGM Daire Başkanlıkları görev yön., sbg-103549, sbg-103467, sbg-103616. Eski hâller yedek/guvenilmez-metin/.
- Elle yama: sbg-11275 (ç bendi), Tıbbi Cihaz 2022/2 (2.13), Konaklama Tesisleri 2013/18 (D.1).
- Kalan boşluklu belgeler (luna 429 verdi, yeniden denenecek): Tam Gün 2014/8 (q 205-207), Ticari Alanlar 2025/3 (q 902-906), sbg-25603 (tablo hücreleri), sbg-10730 (tablo), sb-tsm 2013/11 (kaynak sayfa aralığı fazladan belge içeriyor olabilir), Yiyecek Yardımı 2013/13 ve Geçici Koruma (tarama bozuk; OCR karşılaştırması sonuç vermiyor).
- Ajan notu: luna bazen görüntüyü açmadan \"yapamadım/yanlış sayfa\" diyor; parçayı ≤7 sayfa tut, view_image kullanmasını açıkça yaz.

## 2026-11-14 (14)
- 11971 sayılı CK (Üniversite Hastaneleri Koordinasyon Komitesi, RG 14.11.2026/33430) görüntüden yazılarak eklendi.
- TSM Genelgesi 2013/11 boşluğu yanlış alarm: kitap sayfası 516 sonraki belgeye (ASM Kiralama) ait.

## 2026-11-14 (15)
- sbg-103633 (İdari Hizmet Binası Kiralama 2022/5) görüntüden yeniden aktarıldı (kabul: eksik 0, fazla 0).
- Yeniden yazım denenip KULLANILMAYANLAR (aday mevcut metinden iyi çıkmadı; fark tablo/ekran görüntüsü/bozuk tarama kaynaklı): sbg-10730, sbg-34666, sb-saglik-yapilari.
- YARIM: sbg-103624 (26 s.; parça 04-05 hazır, 01-03 luna 429/takılma) ve sbg-25603 (28 s.; 01,02,04,05 hazır, 03 eksik). Parçalar calisma/yeniden/; iş listesi calisma/yeniden2.json. Eksik parçalar gelince calisma/kabul2.py ile kıyaslayıp uygula.
- Kalan bosluklar.json kayıtlarının çoğu şema, e-imza altbilgisi, form/tablo sıralaması kaynaklı yanlış alarm.

## 2026-11-14 (16)
- sbg-103624 (Asgari Teknik Standartlar 2012/…): 26 sayfa görüntüden yeniden aktarıldı (calisma/yeniden/sbg-103624_TUM.md); eski metinde iki sütunlu karşılaştırma sayfaları iç içe geçmişti, şimdi tablo. s.7 teknik çizim → not. 01a parçası sayfa aşımı yapmıştı, örtüşme kesildi.
- sbg-25603 (Klinik Kalite Rehberi): yeniden yazım mevcut metinle eşdeğer çıktı (şüpheli parçaların hepsi mevcut metinde var; fark tablo hücre sırası) → DEĞİŞTİRİLMEDİ.
- Kaynak denetimi işi tamam; açık kalan: Yiyecek Yardımı 2013/13 ve Geçici Koruma yönergesi (tarama bozuk, doğrulanamıyor).

## 2026-11-16 — Birim etiketleri
- Genelge ve resmî yazılara ilgili genel müdürlük / daire başkanlığı etiketi üretimde otomatik eklenir: araclar/birimler.py (antet + künye birim alanı; yazım farkları tek ada; HSGM daireleri → HSGM; kapatılan birim → halef, HALEF tablosu). site_uret.birim_etiketle → b[birimler], etiketlerin başına; dizin.json alanı u.
- Arayüz: belge sayfasında mavi birim etiketi → ara.html?birim=…; genelge ve yazı listelerinde Birim süzgeci (?birim= ile de açılır); detaylı aramada Birim seçimi.
- origin/resmi-gazete/otomatik dalındaki 15.11.2026 önerileri (iki üniversite merkezi yönetmeliğinin kaldırılması) sağlıkla ilgisiz → alınmadı.

## 2026-11-16 (2)
- birimler.py ES_AD: Aile Hekimliği İzleme ve Değerlendirme Dairesi → Aile Hekimliği Eğitim ve İzleme Dairesi; Aile Hekimliği Uygulama Şube Müdürlüğü → Aile Hekimliği Uygulama ve Geliştirme Dairesi. Künyedeki birim alanı değişmedi, yalnız etiket birleşti.

## 2026-11-17
- Tüzük adı düzeltildi: "Mezarlıklar hakkında Nizamname" → "Belediye Mezarlıkları Nizamnamesi" (md + elle-duzeltme.json; kimlik/adres aynı kaldı).


## 2026-11-17 — Kaynak güncellemesi
- HSGM 485 yayın ve RG 07–17.11.2026 fihristleri karşılaştırıldı; SHGM/ASHGM/Bakanlık/KHGM listeleri ayrıca incelendi. Kanıtlar: calisma/guncelleme-2026-11-17/.
- Yeni: Aile Danışma Merkezleri Yönetmeliği; Adli Tıp Kurumu personel yönetmeliği (17.11.2026 değişikliği işlenmiş); HSGM gruplandırma yazısı 01.09.2026 ve form ekleri. 2017 yazısına mülga bağı.
- Sözleşmeli Personel Esasları eski HSGM sürümü yerine mevzuat.gov.tr güncel metin ve ekler; ÇED eksik 07.11.2026 değişiklik satırı. TÜSEB güncel kaynakla zaten aynı, değiştirilmedi.
- Genel Tıbbi İşlemler Yönergesi 2024 onayı ve 30.07.2026 değişikliği işlenmiş resmî Word metniyle yenilendi. Onay tarihindeki Word/PDF çelişkisi not edildi; 2022 metni mülga.
- Eski sürümler yedek/guncelleme-2026-11-17/. Yayın henüz yapılmadı. HSGM yeni görev yönergesinin OCR son kontrolü devam ediyor.

- HSGM Görev Tanımımız bölümünde bulunan yeni 28 sayfalık Daire Başkanlıkları ve Görevleri Yönergesi eklendi; eski Hizmet Birimleri yönergesi 26 ncı maddeye göre mülga ve yeni kayda bağlı. Yeni PDF’de onay tarih/sayısı yok: uydurulmadı, erişim tarihi ayrı kaynak notunda. 5 luna parçası OCR sözcük hizalamasıyla denetlendi; ilk parçada atlanan Çocuk ve Ergen Sağlığı Dairesi ve değiştirilen cümleler görüntüden düzeltildi.

- Son kontroller: 1472 kayıt / 1459 tam metin. RG takip sayı biçimi + diyaliz/aile danışma taraması + başka URL ile kayıtlı ana metin kopyası önleme düzeltildi; 4 regresyon testi geçti. CK/CBK ayrımı düzeltildi; BKK/CK değişiklik tabloları açıldı. Dört değişen belgede Word/PDF üretimi başarılı (22/11/10/41 sayfa). Ayrıntılı kaynak raporu: kaynak-isleme/guncelleme-2026-11-17.md.

- Yayın c62a1a4 canlıda doğrulandı (1472/1459). Canlı son kontrolde ana sayfanın tarih sütunu mobilde ilk yayımı gösteriyordu: son değişiklik/yayım gösterecek şekilde düzeltildi; yeni test eklendi. Resmî Gazete dışı yürürlük bağına yanlış RG öneki kaldırıldı. Yeni yönergedeki h5 başlıkları ve bent harfi OCR pürüzleri görüntüden düzeltildi; s.7 damgası yüzünden OCR eşleştirmesinin yanlış alarm verdiği gerçek cümle korundu.

## 2026-11-17 — Yayın tamamlandı
- İçerik commitleri c62a1a4 ve f289920 yayımlandı. Actions 44147872541 ve 44150736606 success. Canlı tarayıcıda 1472 kayıt/1459 tam metin ve ana sayfada Son değişiklik/yayım 17.11.2026, 14.11.2026 vb. doğrulandı.
- Yeni HSGM yönergesi canlıda 28 madde, düzeltilmiş başlıklar/bentler; eski yönerge bağlantısı RG dışı doğru tarih gösteriyor. Canlı PDF 22 sayfa ve gruplandırma Word dosyası indirilip yapısal kontrol edildi. Güncellenen sayfalardaki 53 iç bağlantıda eksik yok; 5 regresyon testi geçti.
- Bu kaynak güncellemesi tamamlandı. Yeni görev yönergesinin resmî PDF’sinde onay tarihi/sayısı bulunmuyor; künye bilinçli boş ve notlu. Önceden kalan 13 tam metin eksiği bu turda bulunmuş kabul edilmedi. Kaynak kanıtları calisma/guncelleme-2026-11-17/; özet kaynak-isleme/guncelleme-2026-11-17.md.

## 2026-11-17 — HSGM yönerge tarihi kullanıcı teyidi
- Kullanıcı yeni HSGM Daire Başkanlıkları ve Görevleri Yönergesinin 17.11.2026 tarihli olduğunu teyit etti. `tarih: "2026-11-17"` eklendi; eski “tarih belirtilmemiştir” notu kullanıcı teyidi açıklamasıyla değiştirildi. Onay sayısı bildirilmedi, sayı boş. Kaynak güncelleme raporuna teyit kaydı eklendi.
- Yayın tamamlandı: a810dd3, Actions 44161981285 success. Canlı belge künyesinde Tarih 17.11.2026 ve kullanıcı teyidi notu doğrulandı; eski tarihsizlik notu yok.

## 2026-11-18 — HSGM yönerge ilişkileri ve yönerge değişiklik sistemi
- Kullanıcı kararı: Sözleşmeli Personel Çalıştırılmasına İlişkin Esaslar Bakanlar Kurulu Kararı olarak kalır (CK 11982 onu değiştiriyor).
- Eski HSGM Hizmet Birimleri Yönergesi: başındaki 2022 değişiklik üst yazısı (yanlış “…/…/2023”) çıkarıldı; metin HSGM’nin 17 sayfalık güncel PDF’siyle karşılaştırıldı (sözcük benzerliği %99,9; farklar PDF yazım hatası). Kaynak HSGM PDF’si, not: 4 değişiklik işlenmiş, yeni yönergenin 26. maddesiyle mülga. Bozuk yerleşmiş İdari İşler başlığı ayrıldı.
- 2022 değişiklik yönergesi (hsgm-liste-333): tarih 18.11.2022, sayı E-43252159-020-2915, mülga, degistirdigi=eski yönerge. Lexpera 23.11.2022 diyor; resmî HSGM notu esas.
- 16.04.2021, 24.03.2023, 19.07.2023 onaylarının ayrı metni bulunamadı; değişiklik tablosunda yalnız tarih/sayı.
- Yönergeler artık SD_TURLERI içinde: listede Son Değişiklik sütunu ve sıralama. site_uret._yonerge_listesi: (Değişik/Ek/Mülga … tarih … onay sayısı) notlarından “Onay tarihi | Onay sayısı | Değişen maddeler” tablosu; başlıktaki not izleyen maddeye, Ek-n başlıkları Ek-n olarak; aynı uzun onay sayısının OCR’lı farklı tarihleri birleşir; değiştiren yönerge sitede varsa sayıya bağlantı. Künyede “Değiştiren Yönerge” satırı. 13 yönergede tablo oluştu.
- Ani Gelişen HS Tehditleri EUCS Yönergesi (sbg-103725): 19.11.2025 değişikliği işlendi (20/A maddesi + Ek-2), sayı 44773052-010.04-106; değişiklik yönergesi (hsgm-liste-104) degistirdigi ile bağlandı.
- Yedekler: yedek/hsgm-yonerge-iliski-2026-11-18/. Kaynak PDF’ler calisma/hsgm-yonerge-iliski/. 6 regresyon testi geçti.
- Canlı kontrol (484c9ed): künye, değişiklik tablosu ve ilişki bağlantıları doğru. Ek düzeltme: değişiklik notuyla uzayan madde başlıkları (“(Değişik …) İdari İşler Dairesi Başkanlığı”) diğerleri gibi kalın başlık; metin içi markdown bağlantılar artık sitedeki göreli sayfaları da (../tur/kimlik.html) bağlantıya çeviriyor. Word/PDF üretimi 3 belgede denendi.
- Yayın 3d1d2aa success; canlıda değişiklik tablosu, 18.11.2022 bağlantısı, İdari İşler başlığı ve yönerge listesinde Son Değişiklik sıralaması doğrulandı.

## 2026-11-18 — AYM 1593/128 iptali; mülga son değişiklik; genelge değişiklik sistemi
- AYM 16/7/2026, E.2025/144, K.2026/164 (RG 17/11/2026, 33433; erteleme yok): Umumi Hıfzıssıhha Kanunu md.128 birinci fıkra 1. cümle Anayasa'ya aykırılıktan, 2. cümle 6216/43-4 gereği iptal. Madde yerinde "(İptal: …)" notu; eski metin [19] dipnotunda; değişiklik listesine (md + kaynak-isleme/mevzuat-gov/degisiklik-listeleri.json) "AYM E.2025/144, K.2026/164 (İptal) | 128 | 17/11/2026". Genel Kadınlar ve Genelevler Tüzüğü künye notuna dayanak iptali yazıldı; Tüzük için ayrı hüküm yok, durum yürürlükte. Yedek: yedek/aym-1593-128-2026-11-18/.
- Mülga kayıtlar: site_uret.mulga_son_degisiklik → son değişiklik = kaldıran/yerine geçen kaydın RG (yoksa) tarihi; kaldıran sitede yoksa künye notundaki kaldırma tarihi (RG tarihi öncelikli, en yeni). 74 mülganın hepsi kaldırma tarihini gösteriyor.
- Genelgeler SD_TURLERI içinde. Genelgede son değişiklik yalnız derlenen DEĞİŞİKLİK LİSTESİ ve değiştiren genelgelerin tarihinden (metindeki kanun alıntıları sayılmaz). _genelge_listesi: Tarih | Sayı | Değişiklik; künyede "Değiştiren Genelge".
- İlişkiler elle-duzeltme.json'da (kaynak cümleleri tek tek doğrulandı). Mülga yapılanlar: 2008/45, 2004/21, 2007/6, 2011/34, 2006/61 (iki kopya), 2009/31, 2009/10, 2008/66, 2007/38, 2009 ASİE (7943), 2008/14, 2021/1 Tıbbi Cihaz (2022/2 metni "2021/11" diyor, tarih 19.03.2021 ile 2021/1), 2012/31, 2010/73-80, 2016/22, 2017/10 (2024/11 ile). Değişiklik: 2020/5←2021/6, 2018/30←2020/2, 2017/17←2017/18, 2016/22←2017/10, 2008/42←2010/11 ve 2011/56, 2014/7←Değişiklik-1/-2, 2009/44←ek değişikliği.
- Bağlanmayanlar: 2010/17 K vitamini (sitede yok), 2011/67 (yeni yıl planlaması, değişiklik değil), metinde geçen ama sitede olmayan/konusu farklı hedefler (2006/23, 2010/6, 2013/04, 2007/18, 2014/6, 2013/6 vb.).
- Düzeltmeler: 2012/31 İkamet genelgesinin sayısı (otomatik eşleşme 2012/34 yazmıştı); 2021/6 Kamu Zararı tarihi metindeki 28/05/2021; 2014/7 Değişiklik-1/-2 tarihi kesin gün yok → 2022. 2022 HSGM değişiklik yönergesi kaldiran = yeni HSGM yönergesi.
- 7 regresyon testi geçti. Yedek: yedek/genelge-iliski-2026-11-18/.

- Yayın ab56a48 success; canlıda 128 iptal notu, AYM tablo satırı, genelge değişiklik listesi, Yürürlükten Kaldıran bağı ve genelge Son Değişiklik sütunu doğrulandı.

## 2026-11-18 — 2025/3 Ticari Alanlar ve Hakkında kaynak bağlantısı
- 2025/3 Ticari Alanların Kiraya Verilmesi Genelgesi: 2004/32 (sbg-10541), 2011/2 (sbg-11030), 2011/43 (iki kopya), 2012/49 mülga ve 2025/3e bağlı (elle-duzeltme.json). Yedek: yedek/ticari-alan-2025-3/.
- Hakkında sayfasında Yönergeler ve Genelgeler Kitabı (2026) kaynağına dosyamerkez.saglik.gov.tr PDF bağlantısı (site_uret.hakkinda_sayfasi kaynak_url).

## 2026-11-18 — Sitede olmayan mülga genelgeler (künye) ve ek kaldırma ilişkileri
- kaynak-isleme/katalog/mulga-genelgeler.json: başka genelgelerin tamamen kaldırdığı, sitede metni olmayan 36 genelge künye olarak; durum mülga, kaldiran=kaldıran genelge, kaynak "Kaldıran genelgedeki atıf: …". Ad numarasız "<Konu> Konulu Genelge"; tarih atıftaki tarih, yoksa yıl. "ayri": true → esini_bul ile aynı numaralı başka kayda birleşmez (2006/23, 2010/6 Başbakanlık; 2013/4 TKHK/THSK; 2014/6 sitedekinden farklı).
- Geniş tarama (iptal edildi/hükümsüz/yerine geçer dahil) ile eklenen mülgalar: 2021/4 Kronik Yara (2022/8), 2012/5 ÖBS (2021/7), 2003/15 Kontrole Tabi (2003/137), 2020/1 ve 2021/8 Muvafakat (2025/1; 2021/8 ayrıca 2020/1'i değiştirir), 2022/2 Tıbbi Cihaz (2025/8), 2007/18 Sürücü Davranışları (2010/9 Yetki Devri; metin SÜDGE). Yalnız madde/ek/bölüm kaldıranlar (2014/4, 2000/93, 1997/3, 2006/77, 2005/79, 2006/104 ekleri) ve yalnız atıflar bağlanmadı.
- sbg-11170 Mesai Saatleri Harici İşyeri Hekimliği sayısı 2014/1 (metin) → sbg-103507 ile birleşti (tam metin sayısı bu yüzden -1).
- site_uret: katalog künyesinde "ayri" alanı.


## 2026-11-18 — Erişilebilir saglik.gov.tr, üst yazı ve 2026 İkinci Güncelleme kitabı
- SGB üst yazısı (24.07.2026, E-39434888-612.01-322522901) icerik/yazi/sgb-2026-yonergeler-ve-genelgeler-kitabi-ikinci-guncelleme.md.
- erisilebilir.saglik.gov.tr/TR-53581 alt listeleri (217 kayıt) tarandı (calisma/ustyazi-2026/). Gerçek eksik 2: Yoğun Bakım Hizmetleri Tebliği (mevzuat.gov.tr 15146, 7 değişiklik işli güncel metin; RG 20.07.2011/28000) ve İl Sağlık Müdürlükleri Performans Değerlendirme Yönergesi (21.04.2017/149 Bakan Oluru; Ek-1 tablo, Ek-2..5 bağlantı; kaynakta md.13 yok). Diğerleri sitede başka adla var ya da çıkarılan değişiklik yapan mevzuat / Anayasa (Özcan dışı yedek).
- 2026 İkinci Güncelleme kitabı (../saglik-bakanligi-yonergeler-ve-genelgeler-kitabi---2026-ikinci-guncellemepdf.pdf, 1180 s.): 245 içindekiler girdisinin hepsi sitede eşleşti (calisma/ustyazi-2026/eslesme.json). kaynak-isleme/kitap-2026-ikinci-guncelleme.json → ilgili kayıtlara "… 2026 (İkinci Güncelleme) (PDF s. N)" ek kaynak; Hakkında'da URL (dosyamerkez 55445).


- Yayın d1df011 success; canlıda yeni 4 sayfa, mülga künye, 2025/3 ve Hakkında 2026 İkinci Güncelleme bağlantısı doğrulandı (1509 kayıt / 1461 tam metin).

## 2026-11-18 — Kısmi değişiklikler, Hakkında 2024 kitabı, 2026 kitap yazısı
- Hakkında: Yönergeler ve Genelgeler Kitabı (2024) → ohsad.org PDF bağlantısı.
- Yalnız bir kısmı kaldırılan, sitede metni olmayan 8 düzenleme "kısmen değiştirildi" künyesi (mulga-genelgeler.json, kismi-*): 2014/4 Geçici Koruma (2015/8), 2001 Sağlık Hizmetlerinin Yürütülmesi Yönergesi md.106 (2005/143), 1997/3 Sağlık Kabinleri (2015/7 Sünnet), 2006/77 (2009/11), 2006/113, 2003/123, 2005/79 (2010/73-80), 2006/104 Ek-2/3 (2009/42). Değiştirenlere degistirdigi bağı. Durum yürürlükte, geri kalanının durumu doğrulanmadı notlu.
- Tam kaldırılan künyeler: 2000/93 (2005/143), 2005/50 (Kaliteyi Geliştirme ve Performans Değerlendirme Yönergesi 2006). sbg-11239 (17.03.2005/1831 yönerge) aynı yönergeyle mülga.
- 2008/42'ye 2018/12'nin kaldırdığı VII. bölüm satırı. Künyede "Değiştiren …" etiketi değiştirenin türüne göre.
- 2026 kitap üst yazısı (17.02.2026) zaten vardı (hsgm-1023): birim Strateji Geliştirme Başkanlığı, adres artıkları silindi. Yedek: yedek/kitap-yazi-2026/.


## 2026-11-18 — 2026 İkinci Güncelleme kitabı sürüm karşılaştırması
- Klasördeki ../sb-yonergevegenelge2026pdf.pdf de İkinci Güncelleme (aynı 245 başlık, 1180 s.). 7 Kasım karşılaştırması yalnız adlara bakmıştı.
- Yöntem: her başlığın ilk/son sayfaları Vision OCR (calisma/kitap26-ocr), metin örtüşmesi + sitede geçmeyen yeni tarih/onay sayısı → 9 aday (calisma/kitap26-ocr/yeni-surum-aday.json). Tam sayfalar calisma/kitap26-surum{,-ocr}, ara çıktılar calisma/kitap26-surum-cikti; /private/tmp/bicimle26.py (konumdan paragraf/başlık) + duzelt26.py (site sözlüğüyle ı/i vb.) + luna ajan son okuması.
- Yeni sürüm kayıtları (k26b-*): MHRS Çalışma Usul ve Esasları Yön. (18.06.2026, E-11045126-010.04-318340972), İzin Yön. (27.03.2025, E-11045126-010.04-272592613), Özellikli Tıbbi İşlemler Yön. (07.08.2024, E-49022165-020-250744371) + değişikliği (14.07.2025, E-11045126-010.04-281994536; Ek-1 listesi kitapta yok), İSM ve Birimleri Kurum Hizmet ve Teşvik Ek Ödeme Yön. (2024, E-49635782-010.04-251348942; 08.01.2026 değişikliği işli). Eski sürümler (sbg-11289 ve kopyası, sbg-11252, sbg-103773, sbg-103807) kendi kaldırma maddelerine göre mülga.
- Güncellenen metinler: Sağlık Raporları Usul ve Esasları Yön. (Danıştay 10. D. 31.10.2024 E.2020/4936 K.2024/4404 iptalleri 17 yer + 10.03.2025/270855722 değişiklikleri 5 yer; sb- kopyası tercih), Sosyal Tesisler İşletme Yön. (14.01.2025/265512999 değişikliği; değişiklik kaydı bağlandı), Taşra Teşkilatı Kadro Standartları Yön. (2019/2020 değişiklikli metin + 2020-2025 değişiklik onayları), Sürveyans Görevlileri Yön. tarih 19.11.2025 ve duyuru yazısı notu. Yedek: yedek/kitap26-surum-2026-11-18/.
- site_uret: yönerge değişiklik tablosu "(gg/aa/yyyy/NNNN Yürürlük: …)" notlarını ve Danıştay iptallerini tanıyor; metinde notu olmayan ama sitede kayıtlı değiştiren yönergeleri tabloya ekliyor.


- Yayın 3c64b5f success; canlıda 4 yeni/güncel yönerge sayfası 200, Sağlık Raporları Danıştay notları görünüyor (1525 kayıt / 1467 tam metin).

## 2026-11-18 — HSGM Daire Başkanlıkları Yönergesi onayı
- Kullanıcı bildirdi: 16.11.2026 tarihli ve E-11045126-010.04-336286164 sayılı Bakan Oluru. tarih 2026-11-16, sayi eklendi; eski 17.11.2026 notu değiştirildi. Yedek: yedek/hsgm-yonerge-onay-2026-11-18/.

## 2026-11-19 — Tarihe göre görüntüleme (zaman çizelgesi)
- site_uret.zaman_isle: md_html çıktısındaki <p>/<h2-4> bloklarına data-z=[[tarih,tür(e/d/m/i),kapsam,w,not]] yazar. Kaynaklar: parantez içi notlar (Değişik/Ek/Mülga/İptal/Yeniden düzenleme; ";" ile birden çok olay), yönerge "(gg/aa/yyyy/NNN Yürürlük: …) [Mülga]" notları, değişiklik içeren [n] dipnot cümleleri (açık "… tarihinde yürürlüğe/geçerli" varsa o tarih; çıkarıldı/kaldırıldı=m). w=1 madde başı (ardışık notlar dahil) → tüm madde; w=2 paragraf/bent başı; 0 kısmi. Genelgelerde metin notları sayılmaz (alıntı).
- Belge verisi (script#zaman-veri): b başlangıç, n tarih noktaları, l değişiklik listesi tablo satırları, o önceki sürümler (kaldiran/yerine ile bu kayda bağlananlar), s sonraki sürüm. Panel: details#zaman (çizelge noktaları, kaydırıcı, tarih kutusu, Güncel metin, Yalnız işaretli hükümler). 382 sayfada.
- ara.js: seçilen tarihten sonraki ilk belirleyici olaya göre yok/farklı/kalktı işaret + açıklama (dipnot/eski ibare varsa gösterir, yoksa "metni sitede bulunmuyor"); tarih başlangıçtan önceyse önceki sürüme, kaldırmadan sonraysa yerine geçene bağlantı; ?tarih=YYYY-MM-DD paylaşılabilir; metin içi aramada yeniden uygulanır.
- terra denetimi (calisma/zaman-denetim.md): 6 bulgu düzeltildi; kalan: dipnotun alt bende değil madde girişine bağlanması, kapanmayan parantezli notların atlanması.
- MHRS 2018 yönergesi kopyalarına tarih 30.04.2018 / 67523305-045.02-2043 (2026 yönergesinin 12. maddesinden). Test: test_zaman_isle_notlari.


- Yayın 949cfa2 success; canlıda Umumi Hıfzıssıhha, Sağlık Raporları, Radyoloji, MHRS sayfalarında ?tarih= işaretleri ve uyarıları doğrulandı, JS hatası yok.

## 2026-11-19 — Tarihli sürümler (RG değişiklik metinlerinden)
- araclar/surum_indir.py: mevzuat.gov.tr metinlerinin sonundaki RG tablosundan (ilk yayım + değişiklikler) RG fihristinde eşleşen sayfaları indirir (mükerrer M1..M5, "Bazı Yönetmeliklerde Değişiklik" toplu metinleri, fihrist sayfası gelirse içinden eşleştirme). Önbellek kaynak-isleme/indirilen/rg-surum/ (git dışı), indeks kaynak-isleme/surum/indeks.json. 83 yönetmelik/tebliğ, 263 değişiklik metninden 261'i bulundu.
- araclar/surum_olustur.py: ilk metne değişiklik talimatlarını sırayla uygular (uygula2: Türkçe hal ekleriyle madde→fıkra→bent→alt bent yolu, çoklu yol/fiil, ibare/ifade değiştir-ekle-çıkar, cümle, madde/fıkra/bent ekleme, mülga, başlık, bölüm başlığı, başka yönetmeliğe ait talimatı atlama). Son hâl güncel metinle madde madde karşılaştırılır (dogrulama). Çıktı kaynak-isleme/surum/<kimlik>.json.
- Doğrulanamayan maddeler ajanlara (3 terra, 3 luna) verildi: calisma/surum-is/<kimlik>/ (git dışı), araclar/surum_kontrol.py ile denetim; araclar/surum_duzeltme_al.py yalnız son metni güncelle ≥%97 tutan maddeleri kaynak-isleme/surum/duzeltme/ altına alır (259/287 madde).
- Sonuç: 77 belgede 2.291 maddenin 2.082'si (%91) tarihli geçmişi doğrulanmış. Kalan maddeler sitede "kesinleştirilemedi" diye işaretli (mor).
- Site: site_uret.surumleri_yukle → _site/surum/<kimlik>.json (her sürüm için HTML); panelde "O tarihteki metni göster" (varsayılan açık) seçilen tarihteki metni gösterir, kaynak RG sayılarını bağlar. İlk metni okunamayan (yalnız PDF: Tıbbi Cihaz 2021) ve RG'de bulunamayan 6 belge (Hasta Hakları, Radyasyon Güvenliği 2000, Biyosidal, İVD, Harcama Belgeleri, İlaç Geri Ödeme) eski işaretleme görünümünde.
- Kalan: kanunlar (değişiklikler başka kanunların içinde), RG'de olmayan yönerge/genelge eski hâlleri (kitap baskıları vb.).


## 2026-11-19 — Zaman çizelgesinde yürürlük tarihleri
- site_uret: _z_yururluk_haritasi/_z_yur. Değişiklik notu ve dipnotlardaki tarih (kabul/KHK/AYM karar tarihi) yerine, sayfadaki "yürürlüğe giriş" tablosunda değiştiren numaranın tarihi kullanılıyor; AYM iptallerinde tablo yoksa kararın yayımlandığı RG tarihi (erteleme yoksa).
- Tablo hücresinde parantez içindeki tarih öncelikli (ör. KHK/700: 9/7/2018).
- 1593 sayılı Kanunda iki parçalı değişiklik tablosu birleştirildi; sayfa numarası artıkları (1100-1104, 2827-2871) silindi.
- Md. 127: 663 KHK → 2/11/2011, 7153 → 10/12/2018. Md. 128: 700 KHK → 9/7/2018, AYM iptali → 17/11/2026.
- surum_kanun.py arka planda (log /private/tmp/sk.log); yürürlük tablosundaki tarihten RG araması yapıyor.

## 2026-11-19 — Kopya çiftleri ve ana sayfa
- Ajan sınıflandırması (calisma/kopya-surum/sonuc-*.json) uygulandı (elle-duzeltme.json):
  - ayrı belge ("ayri": true; baslik_anahtari ayrı anahtar verir, ciftleri_birlestir atlar): 2008/64 bütçe çağrısı, mahalle sağlık evleri, anne ölümleri genelgesi (103445), Fiyatlandırma Komisyonu 2026/5.
  - eski metin ("yerine" + durum): Ön Mali Kontrol 2020, AŞİE eski (11107→11136), Stok 2013/9 (01.02.2013), TRSM 2011, AH tarama katsayısı 2021, Genel Tıbbi İşlemler (2025 kitap metni).
  - 2014/11 Hukuki İşlem Ehliyeti çifti yalnız tarih farkı; birleşik bırakıldı.
- tekillestir: aynı genelge numarasında biri ötekinin "yerine/kaldiran"ı ise birleştirilmez.
- Ana sayfa "Son düzenlemeler": mülga kayıtlar gösterilmiyor.

## 2026-11-19 — Kanunların tarihli sürümleri
- araclar/surum_kanun.py: 1997+ kanunlar; metindeki "(Değişik: g/a/yyyy-NNNN/M md.)" notlarından değiştiren kanunu RG fihristinde bulur (önce değişiklik tablosundaki yürürlük gününe bakar). indeks.json deg[].maddeler = değiştiren kanunun ilgili maddeleri.
- surum_olustur.py: "MADDE 1. —" biçimi, düz tırnaklı yük, "son fıkra", kanun künyeli govde_al düzeltildi; belge.no ile başka kanuna ait talimatlar atlanıyor.
- Sonuç (madde doğrulama): Optisyenlik 25/25, Kozmetik 11/11, CMK 247/349, Belediye 76/101, 5510 116/244, TCK 116/349, Büyükşehir 13/39. Toplam (tüm türler) 2522/3428. Doğrulanamayanlar sitede mor işaretli.
- Eksik: 5283 ve Biyogüvenlik için değişiklik metni bulunamadı; 1997 öncesi kanunlar kapsam dışı. Kanun talimat dilinin (uygula2/yollari_coz) daha iyi işlenmesi açık iş.
- RG mükerrer sayılarda bulunan ilk metinler: Harcama Belgeleri (20051231M3-2) 64/73, Biyosidal (20091231M4-11) 56/74, İlaç Geri Ödeme (20220825M1-1) 19/19.
- Hâlâ sürümsüz: İVD 2021 ve Tıbbi Cihaz 2021 (RG PDF'leri taranmış görüntü, 142 sayfa), Hasta Hakları 1998 ve Radyasyon Güvenliği 2000 (RG'de yalnız taranmış PDF). OCR ile yapılabilir.
- Canlı doğrulama: 193e67a yayında; kanun ve yeni yönetmelik sürüm dosyaları erişilebilir.

## 2026-11-19 — Taranmış RG ilk metinleri ve kanun iyileştirmeleri
- Vision OCR bu makinede (neural motor) takılıyor; hızlı/CPU modu Türkçede bozuk. Tesseract (brew, tur) kuruldu: tesseract <png> - -l tur --psm 1.
- araclar/ocr_ilk_metin.py: OCR sayfalarını paragraflara çevirir; değişiklik notu olmayan paragrafları güncel metinle eşler; kalanları <kimlik>.denetim.json'a yazar. Çıktı kaynak-isleme/surum/ocr/<kimlik>.md; indeks ilk.md alanı ile surum_olustur kullanır. Sayfa görüntüleri calisma/ocr-ilk/ (git dışı).
- Ajanlar denetim paragraflarını görüntüyle düzeltti. Sonuç: Hasta Hakları 48/54, Radyasyon Güvenliği 2000 43/79, İVD 2021 101/111 (denetim kısmen), Tıbbi Cihaz 2021 95/114.
- surum_kanun: KHK için 10 gün + mükerrer sayılar; eksik değiştiren metinler yeniden arandı (5510 74/80, CMK 34/40, TCK 26/28, Biyogüvenlik 1/1).
- Ajan (terra) surum_olustur kanun iyileştirmeleri: TCK 281/349, CMK 264/349, 5510 120/244, Büyükşehir 19/39. Toplam 3156/3838.
- Uyarı: surum_kanun.py indeks.json'u baştan yazar; aynı anda elle indeks düzenleme yapma.
- 7 dosyada satıra bölünmüş değişiklik notları birleştirildi (zaman çizelgesinde atlanıyordu).
- Canlı doğrulama: f57e6c9 yayında; dört yönetmeliğin sürüm dosyaları erişilebilir.

## 2026-11-19 — Genel denetim ve güncelleme taraması
- İç bağlantı denetimi: kırık hedef yok (Word/PDF --hizli üretimde yok, normal). Canlı tam metin arama "psikolog": 86 sonuç / 2,3 sn.
- Kalite: 3 genelgede PDF "(cid:…)" artıkları temizlendi (KKS sürveyansı, GBP). ISBT 2012/42 (sbg-103228) kaynak PDF'ten yeniden yazıldı (14.11.2012, 30187); ayrı görünen bozuk kopya artık temiz kopyayla birleşiyor.
- RG 17–19.11.2026: sağlıkla ilgili yeni düzenleme yok (Pilot Lisans SHY-1 değişikliği kapsam dışı). PR #3 (Adli Tıp görevde yükselme değişikliği; ana metne zaten işli) yorumla kapatıldı.
- HSGM mevzuat: 486 yayın; yeni olan Daire Başkanlıkları Yönergesi zaten sitede.
- Bakanlık birim sayfaları (76) tarandı. Eklenen: 2011/56 Sayılı Genelgenin Yürürlükten Kaldırılmasına Dair Genelge (2026/1, 19.01.2026; 2011/56 mülga bağlandı) ve Yurt Dışı Sağlık Tesislerinde Personel Görevlendirilmesine Dair Usul ve Esaslar Hakkında Yönerge (2018 Bakan Oluru, gün okunamadı → 2018).
- Eklenmeyen: Hazine ve Maliye Bakanlığı "Kamu İdarelerinin Taşınmaz Kiralamalarına İlişkin Genelge" (sağlık mevzuatı değil).
- Açık soru: genelge adlarındaki "(2014/26)" gibi numaralar ad_temizle'de bilerek bırakılıyor (304 genelge).

## 2026-11-20 — Eski hâller: kitap/Bakanlık kaynaklı metinler ve PDF değişiklik metinleri
- surum_indir.notlardan: değişiklik tablosu olmayan metinlerde (kitap, saglik.gov.tr) ilk metin künyedeki rg_tarih/rg_sayi, değişiklikler "(Değişik:RG-g/a/yyyy-sayı)" notlarından. --atla ile SUT dışarıda (çok büyük). İndeks 92 → 128 belge.
- surum_olustur.pdf_md: RG PDF'leri ve Cumhurbaşkanı Kararı ekli PDF'leri okur (araclar/pdf_sayfa_metin.py; metin katmanı yoksa Tesseract). Önbellek kaynak-isleme/indirilen/rg-surum-pdf/. PYTHONPATH=/private/tmp/pylib (pdfplumber, pypdfium2 pip --target). 89 değişiklik metni bu yolla okunuyor. HTML'de hiç "Madde n" yoksa ek PDF'e geçer.
- govde_al: "Yayımlandığı Resmî Gazete" yalnız ilk maddeden sonra aranıyor (künyedeki satır metni kesiyordu).
- PDF/OCR ilk metinler (ajan denetimli): Geçici Koruma 46/66, KÖİ Uygulama 66/73 (iki kayıt), AH Sözleşme ve Ödeme 19/32, TSK Sağlık Yeteneği 32/93.
- site_uret.surumleri_yukle: doğrulama oranı %25'in altındaysa eski metin gösterilmez.
- Toplam 3973/4901 (%81); 114 belgenin tarihli sürümü sitede. Kalan: SUT; 1 ve 4 sayılı CBK; 2000 öncesi RG'si taranmış belgeler (Acil Sağlık Hizmetleri, Yataklı Tedavi vb.).
- Canlı doğrulama: e95ac82 yayında; yeni sürüm dosyaları ve yeni iki belge erişilebilir.

## 2026-11-20 — Genelge adlarından numaralar
- site_uret.genelge_ad_temizle (yalnız gösterim): sayı sütunuyla aynı olan baştaki "2004-66 …", sondaki "(2014/26)", "… 2009 / 5", "(Genelge 2010/71)" kaldırılır; "2006/79 Sayılı Genelgenin…" gibi adın parçası olan numaralar kalır. 310 genelge adı değişti.
- Kullanıcı kararı: SUT, 1 ve 4 sayılı CBK ile 2000 öncesi RG'si taranmış eski yönetmeliklerin tarihli sürümleri yapılmayacak.

## 2026-11-22 — RG 20–22.11 ve kaynak taraması
- RG 21.11.2026/33437: Beşerî Tıbbi Ürünlerin Tanıtım Faaliyetleri Hakkında Yönetmelikte Değişiklik (md. 3, 5/2-b, 6/2-ç ek, 11/3 ikinci cümle) ana metne RG metninden işlendi (mevzuat.gov.tr henüz işlememişti); değişiklik tablosuna 2. satır, indeks.json'a sürüm eklendi (19/19). PR #4 yorumla kapatıldı; önerdiği Gaziantep Üniv./Suriye kararları sağlık mevzuatı değil.
- RG 20 ve 22.11: sağlıkla ilgili yok. HSGM (486 kayıt) ve Bakanlık birim sayfalarında yeni belge yok. TİTCK/SHGM listeleri JS ile yükleniyor, düz indirmede liste gelmiyor.
- Not: mevzuat.gov.tr 21.11 değişikliğini işleyince metin karşılaştırılmalı.
- Canlı doğrulama: 49e7112 yayında; 21.11 değişikliği ve numarasız genelge adları canlıda.

## 2026-11-22 — Gelişmiş arama (Boolean)
- site/assets/ara.js sorguCoz: "tam ifade", AND/VE, OR/VEYA, NOT/DEĞİL/-kelime, ayraç; operatörsüz kelimeler AND. Operatörler yalnız BÜYÜK harfle. Eşleşme artık kelime başından (önceden metin içi alt dizgi: "aşı" "kampanyası"nı buluyordu). Başlık+künye ile tam metin birlikte değerlendirilir. URL'de kapsam=metin korunuyor.
- ara.html'de "Gelişmiş arama operatörleri" açılır yardım kutusu. Test: /private/tmp/sorgu_test.js (birim), /private/tmp/zb.js (tarayıcı).
- İletişim önerisi kullanıcıya soruldu (mailto bağlantısı önerildi); karar bekleniyor.
- Hakkında: başlık 'Kaynaklar (her mevzuattaki kaynak kısmından derlenerek oluşturulmuştur)'.
- İletişim: ILETISIM=mithat.temizer@cbu.edu.tr; Hakkında'da adres, her belgede 'Hata bildir / öneri gönder (e-posta)' mailto (konu: belge adı, gövde: sayfa adresi) + GitHub bağlantısı. Arama yardımında 'işleç' yerine 'mantıksal operatör/operatör'.

## 2026-11-22 — YZ notları
- kaynak-isleme/yz-not.json {kimlik: {tur: yeni|degisiklik, tarih, not}}. site_uret.yz_kutu: belge sayfasında başlığın altında mor "YZ" kutusu ("<tarih> değişikliğinin özeti" / "Düzenlemenin özeti") + uyarı. Ana sayfa "Son düzenlemeler"de not, yalnız notun tarihi o kaydın son değişiklik tarihiyle aynıysa satır altında gösterilir.
- İlk 15 not (son düzenlemeler, 22.11.2026) terra ajanlarıyla metinden yazıldı (calisma/yz/sonuc-*.json). Değişiklikte özet + amaç; amaç metinde yoksa "amacı metinde belirtilmemiştir".
- KURAL: Bundan sonra her yeni eklenen ya da değişikliği işlenen mevzuat için yz-not.json'a not ekle (≤450 karakter, uydurma yok). RG takip iş akışı (Actions) not yazamaz; önerileri işlerken notu ekle.
- HSGM (486) ve saglik.gov.tr birim/mevzuat sayfaları 22.11 tarandı: yeni belge yok.
- 22.11 (devam): Tüm tam metinli mevzuata özet notu (tur: "ozet", tarih boş; kutuda "Düzenlemenin özeti"). İş partileri calisma/yz/is/p00–p29 (50'şer, metnin ilk 3200 karakteri), çıktılar calisma/yz/cikti/. 1193 not eklendi (toplam 1208 belge). p24–p29 (271 belge) terra ve luna 429 kota hatası nedeniyle bekliyor; kota açılınca aynı talimatla tamamla ve yz-not.json'a ekle.
- "Amacı metinde belirtilmemiştir" cümleleri kaldırıldı; Yataklı Tedavi notuna amaç (Sağlık Raporları Yönetmeliği ile örtüşme) eklendi.
- YZ notları tamamlandı: 1476 sayfada not (1479 tam metin). Notsuz 3: Bebek Ölümleri İzlemi Genelgesi (metnin başı yalnız form), Sözleşmeli Aile Çalışanı Bulunmayan AH Birimleri (metin yetersiz), Ulusal Tüberküloz Tanı Laboratuvarları Ağı Tebliği — DİKKAT: bu kaydın metni tebliğ değil bir sunum (TULSA slaytları); doğru metin bulunmalı.
- Canlı doğrulama: b72ba58 yayında; belge sayfalarında YZ kutusu, ana sayfada 15 YZ satırı.

## 2026-11-22 — Üç bozuk kaydın düzeltilmesi
- Bebek Ölümleri İzlemi Sistemi Genelgesi 2009/31: sitede yalnız Ek-1 formu vardı; genelge metni saglik.gov.tr sayfa gövdesinden alındı (04.05.2009, AÇSAP GM, B10.0.AÇS...-2473), form EK-1 olarak sonda. 2018/7 ile mülga bağlantısı zaten var.
- Sözleşmeli Aile Sağlığı Çalışanı Bulunmayan AH Birimleri (14.08.2025): 1. madde, 2. maddenin başı ve sayı/tarih eksikti; HSGM PDF'inden tam yazıldı.
- Ulusal Tüberküloz Tanı Laboratuvarları Ağı Tebliği: metin bir sempozyum sunumuydu (tmc-online.org). RG 22.02.2012/28212 metniyle değiştirildi; 25.10.2015/29513 Tüberküloz Laboratuvarlarının Çalışma Usul ve Esaslarına Dair Tebliğ (yeni kayıt, md.25 ile kaldırıyor) eklendi ve mülga bağlandı.
- Dört belgenin YZ notu yazıldı (toplam 1480).
- Canlı doğrulama: 9f1480a yayında; dört sayfa kontrol edildi.
- Doğrulama: 2015 Tüberküloz Laboratuvarları Tebliği mevzuat.gov.tr'de yürürlükteki tebliğler arasında (MevzuatNo 21199); güncel metinde değişiklik notu yok, 28 madde satırı RG metniyle aynı. Kaynak mevzuat.gov.tr'ye çevrildi.

## 2026-11-24 — "Günlük bak" ve yeni Bakanlık yönergeleri
- KULLANICI KURALI: "günlük bak" denince Resmî Gazete, saglik.gov.tr mevzuat + birim sayfaları ve HSGM mevzuat sayfası taranır: python3 -I araclar/gunluk_bak.py --gun 3 (ağ izni). Sitede olmayan ve daha önce incelenmemiş adayları "YENİ?" listeler; çıktı calisma/gunluk/<tarih>.json. İncelenip eklenmeyen/başka adla bulunan kayıtlar kaynak-isleme/gunluk/incelenen.json'da (katalog/ klasörüne KOYMA: site_uret oradaki her json'u katalog sanır). İnceleme bitince --kaydet ile listeye ekle. Eklenen her belgeye YZ notu yaz.
- Önerilen ek kaynak: TİTCK mevzuat listesi (ilaç, tıbbi cihaz, biyosidal). Kasım 2026'da TİTCK'nin Ürün Tipi-1 ve 19 biyosidal genelgesi (2026/1) ile usul ve esasları çıktı; sitede olup olmadığı bakılmadı.
- 24.11 taraması: RG 22–24.11 sağlıkla ilgili yok; HSGM yeni yok. saglik.gov.tr birim sayfalarından eklenen 9 belge (calisma/yeni-2026-11-24): Ön Mali Kontrol Yönergesi 2026 (15.04.2026; 2020 yönergesini kaldırıyor, sbg-103800 mülga bağlandı), Hukuk Hizmetleri Yönergesi (29.11.2024, 04.11.2026 değişiklikleri işli, konsolide), İç Kontrol ve Risk Yönetimine İlişkin Yönerge (13.08.2026; yalnız onay yazısı yayımlanmış), Teftiş Kurulu TADES Yönergesi ve Müfettiş Yardımcıları Eğitim Yönergesi (28.07.2026), Bireysel Hedef Katsayısı Usul ve Esasları (01.08.2026), İç Denetim Yönergesi (12.12.2023), ASHGM Hizmet Birimleri Yönergesi (09.10.2017/7627 — tarih/sayı lexpera'dan), Ambulans Dönüşüm Talimatı (16.05.2007).
- Eklenmeyenler: 2828 atama duyurusu, mali tablolar, eğitim duyuruları, AFAD afet yönetmelikleri, genel kamu mevzuatı (ihale, muhasebe, etik vb.), Taşınır Mal Genelgesi (eski .doc), Aşı Kararlılığı Eylem Planı taslağı.
- site_uret.son_degisiklik_bul: "(Değişik: g/a/yyyy tarihli … Bakan Oluru)" notları ve elle son_degisiklik da sayılıyor.
- Kalan: Müfettiş Yardımcılarının Yetiştirilmelerine İlişkin Yönerge (2023), ASHGM Teşkilat ve Görevlerine Dair Yönerge (2012) ve eski İç Denetim yönergesi sitede yok; yeni yönergeler bunları kaldırıyor.
- Mülga künyeler (kaynak-isleme/katalog/mulga-yonergeler.json): Müfettiş Yardımcılarının Yetiştirilmelerine İlişkin Yönerge (26.01.2023), ASHGM Teşkilat ve Görevlerine Dair Yönerge (09.07.2012/1985), İç Denetim Yönergesi (07.02.2017) ve İç Denetim Birimi Yönergesi (2009); kaldıran yönergelere bağlı. 2017 ve 2009 metinleri Bakanlık sayfasında PDF olarak duruyor (tam metin istenirse oradan).
- İç Denetim Yönergesi 2017 (76 madde) ve İç Denetim Birimi Yönergesi 2009 (63 madde) künyeden tam metne çevrildi (Bakanlık PDF'lerinin metin katmanı); mulga-yonergeler.json'dan çıkarıldı, YZ notu eklendi.

## 28.11.2026 — 657 ve 2547 eklendi
- icerik/kanun/k-devlet-memurlari-kanunu.md ve k-yuksekogretim-kanunu.md mevzuat.gov.tr güncel metninden eklendi; künyede özlük hakları notu var.
- 657 Ek Madde 33: AYM E.2026/129 K.2026/191 iptali metinde ve değişiklik listesinde; dipnot [300]'e RG 26.11.2026/33442 yayım bilgisi eklendi. elle-duzeltme: son_degisiklik 2026-11-26.
- YZ notları eklendi (657 değişiklik, 2547 özet).

## 28.11.2026 — Dayanak sistemi
- site_uret: künyede "Dayanak" satırı (yönetmelik/tebliğ/yönerge/tüzük/cbk/ck/bkk metnindeki Dayanak maddesinden ya da 'dayanılarak hazırlanmıştır' cümlesinden). Kanun/KHK/CBK numarası ya da RG tarih+sayısı ile sitedeki kayda bağlanır; hedef sayfada 'Buna Dayanan Düzenlemeler' listesi. ~422 kayıt, 340'ı bağlantılı.
- kaynak-isleme/dayanak-kaldirildi.json: açıkça kaldırılmamış ama dayanağı kaldırılmış 12 genelge/yazı (2514, 506, 832 sayılı kanunlar; 2010 AH Uygulama Yön., 2010 Diyaliz Yön., 2008 Ayakta Teşhis Yön.). Sayfada sarı şerit, listede 'dayanağı kaldırılmış' rozeti ve süzme kutusu, aramada etiket, Hakkında'da liste; ana sayfa son düzenlemelerde gösterilmez.
- 181 sayılı KHK'yi genel yetki maddesi olarak anan eski yönergeler bu etikete alınmadı (bilinçli karar).
- Künye Durum satırı bu 12 kayıtta "Dayanağı kaldırılmış (açıkça yürürlükten kaldırılmamıştır)". Canlıda doğrulandı (df797f3).

## 28.11.2026 — Günlük tarama
- RG 27-28.11: 7598 Türk Kızılay Kanunu 5510 md.105'e ek ibare getirdi; metne, tabloya (7598 | 105 | 28/11/2026), YZ notuna işlendi; son_degisiklik 2026-11-28. Dört AYM norm kararı (6362, 2 no CBK, 3194, 7542) sitedeki kanunlara dokunmuyor. HSGM ve saglik.gov.tr'de yeni yok.
- Genel Kadınlar Tüzüğü dayanağı (UHK md.128, AYM iptali) nedeniyle dayanak-kaldirildi.json'a eklendi; json'da 'rozet' ve 'fiil' alanları desteklenir.
- Detaylı aramada "Mülga olanlar dahil" kutusu yerine Durum seçimi (Tümü / Yürürlükte / Mülga / Dayanağı kaldırılmış; ?durum= adres parametresi).
- Kullanıcı kararı: mülga ve dayanağı kaldırılmış kayıtlar listelerde ve detaylı aramada TEK kutuyla gösterilir/gizlenir (Durum menüsü kaldırıldı); ayrım rozet ve künyede.

## 02.12.2026 — Değişiklik yönergeleri, mükerrer ve ad düzeltmeleri
- site_uret: degistiren_yonerge(b) (yönerge + adında değişiklik + degistirdigi sitede) listelerde, ana sayfa sayılarında ve aramada gösterilmez; sayfası durur, üstte ana yönergeye bağlantılı not var. 13 kayıt.
- degisiklik-baglari.json: 11242, döner sermaye 2024, bağlı hastaneler-2, 103768, GTİ+ÖTİ 2025 liste değişikliği ana yönergelere bağlandı.
- katalog/kunye-yonergeler.json: Yataklı Tedavi Kurumları Tıbbi Kayıt ve Arşiv Hizmetleri Yönergesi (06.11.2001, 10588) künye (durumu doğrulanmadı).
- 11242: tarih 2007-06-06, sayı 5228, ad 'Yönergesi'->'Yönerge'. 11255 adı tamamlandı. Poliklinik hekim seçme: 11253 (onay yazısı) + 11245 (yönerge metni) tek kayıtta birleşti.
- Genelgelere genişletildi: degistiren_yonerge yonerge+genelge. 2017/10 (mülga) ve 2020/06 değişiklik genelgeleri listeden çıktı. 2024/11 aslında 2010/73-80, 2016/22, 2017/10'u kaldıran yürürlükteki ana genelge; adı 'Poliklinik Hizmetlerinde Öncelik Sırası Genelgesi' yapıldı, listede kaldı.
- Dayanak bağlama genişletildi: 'g/a/yyyy tarihli ve NNNNN sayılı X Yönetmeliği' (Resmî Gazete kelimesi olmadan) RG künyesiyle; ayrıca adı sitede birebir olan yönetmelik/tüzük/tebliğ/yönerge adla bağlanır (aynı adlı birden çok yürürlükteki kayıt varsa bağlanmaz). 608 bağlantı.
- Dayanak taraması (02.12): eşleşmeyen RG atfı artık ad eşleştirmeyi engellemiyor; 'Esaslar' kökü ve bkk/ck türleri ad taramasında; çakışma yalnız eşleşen ad aralığıyla kontrol ediliyor. 621 bağlantı. Kalan bağlanmamış atıflar sitede olmayan mevzuat (181 KHK, 4703, 7223, 5018, 6698, 5996 vb.).
- 02.12: 'Bağlantı denetimi' iş akışı 01.12'de 407 yanlış sorun bulup konu açarken hata verdi (GitHub sunucuları saglik.gov.tr/mevzuat.gov.tr'ye erişemiyor). Yerelde 1382 bağlantının hepsi açık. Zamanlama kapatıldı (yalnız elle); rapor 60 KB ile sınırlandı, adım continue-on-error. Bağlantı denetimini ayda bir yerelde çalıştır: python3 araclar/baglanti_denetle.py (ağ izni).
- 02.12 (geri bildirim): Sağlık Koruma Bandı yönergesi iki kayıt -> sbg-103759'da birleşti (ad metindeki resmî ad, sayı 6359; onay yazısındaki 16359 OCR hatası sayıldı). sbg-11254 aslında 2007 kalite yönergesini değiştiren yönerge: ad tamamlandı, tarih yalnız yıl 2007; ana yönerge (23.03.2007, 2542) kunye-yonergeler.json'a künye eklendi.
- sbg-11237 genelgeye taşındı (2006/127, 11.12.2006, eski_tur yonerge); sbg-10949 (2006/124, 05.12.2006). İkisinin adı 'Kaliteyi Geliştirme ve Performans Değerlendirme Genelgesi'.

## 03.12.2026 — Disk temizliği (kullanıcı onayıyla)
- Silindi: ../arastirma içindeki JSON dışı ve 5 MB üstü dosyalar (8.9 GB -> 47 MB; sonuc*.json, atla.json, hsgm/*.json kaldı), ../calisma (tamamı, depo dışı), kaynak-isleme/indirilen (önbellek), calisma/ içindeki izlenmeyen dosyalar (surum-is korundu).
- Etkisi: surum_indir, resmi_gazete_aktar, saglik_gov_tara/aktar, kaynaktan_aktar, bicim_aktar/tarama, paragraf_onar, rg_arsiv_* yeniden çalıştırılırsa kaynakları baştan indirir. Site üretimi ve testler etkilenmedi. Proje klasörü 14 GB -> 1.3 GB; disk boş alanı 17 GB.
- 03.12: Engelli Hakları Eylem Planı genelgesi (2026/14) tam metin (OCR) + YZ notu; Atıkların Karayolunda Taşınması değişiklik tebliği kaldırıldı. rg_takip.py: DEGISIKLIK başlıkları ayrı kayıt önerilmiyor, ekrana "~ değişiklik" olarak yazılıyor.
- Kural (kullanıcı, 05.12): Başka oturumdan depoya gelen değişiklikler ve bulunan her yeni düzenleme, birleştirmeden/eklemeden sonra kaynağıyla (RG, mevzuat.gov.tr) karşılaştırılarak doğrulanır. 2915b98 doğrulandı: eczacı tüzüğü künyesi doğru; kaynak_url mevzuat.gov.trye döndü, RG arşiv PDF ek kaynak.
- 07.12: 6baa2f3 (4924 usul ve esaslar, 03.12.2026 değişikliği) KHGM PDF ile doğrulandı; iki sayfa geçişi birleştirildi, YZ değişiklik notu eklendi. Diğer oturumlar için AGENTS.md (püf noktaları) eklendi.

- 07.12: Aile Hekimliği Tarama ve Takip Katsayısı: 103722 değişiklik metni, 1. maddede açıkça belirtilen mülga 30.06.2021/1091 yönergesine bağlandı. 2021 metninin iki kopyası mülga kayda yönlendi; 2025/277723519 ayrı kaldı, katalog sayısı HSGM üst yazısıyla doğrulandı.
- Kullanıcı kararı (07.12): AGENTS.md'yi yalnız bu (ana) oturum günceller; her güncellemede yeni kuralları buraya işle. Dot yalnız okur.
- 07.12: Hakkında kaynakları KAYNAK_GRUPLARI ile 4 başlıkta toplandı (resmî siteler, kitaplar, ikincil, atıftan künye); her satırda bağlantı ve kayıt sayısı. Yeni kaynak türü eklenirse KAYNAK_GRUPLARI desenine ekle.
- 07.12: Kaynak adları KAYNAK_ADLARI ile künyede tek biçime çevriliyor (veri dosyaları değişmedi). HSGM Mevzuat Kitabı 2026 (klasörde mevzuat-kitabi2026.pdf) tarandı: 9 yeni resmî yazı (icerik/yazi/hsgm26-*, OCR, YZ notlu). Kitapta olup sitede bulunanlar (aspiratör, ilk defibrilatör, DEN-İZ, zorunlu ilaçlar) dokunulmadı. 2025 HSGM kitabı bağlantısı: hsgm.saglik.gov.tr/depo/MEVZUAT_KITABI_2025.pdf (Temmuz 2025 sürümü, 591 s.).
- 07.12: Hakkında bağlantıları: HSGM 2022 kitabı (boyut 38.467.382 bayt, klasördekiyle aynı); 2020 resmî adres 404, Scribd kopyası bağlandı. hsgm26 yazılarında barkoddan tarih/sayı okundu (ATS 08.10.2019, 15-49 27.02.2015, yedekleme 03.07.2019; soğuk zincir yalnız 2015), santrifüj tüp sayısı 8.
- SIRADA: tarihi eksik 109 kayıt (28 tarihsiz, 81 yalnız yıl; liste /private/tmp/eksik.json üretimi: eks2.py mantığı). Kaynak PDF'lerinde barkod/imza alanı büyütülerek okunacak.
- 07.12: Eksik tarih taraması (1. tur): 18 kayda barkod/imzadan tam tarih işlendi (liste /private/tmp/sel.json). Kitap taramalarında okunamayanlar (103423, 103597, 103615, 103768, 103633, merkez pay, ATS dışı bazıları) yıl olarak kaldı. Kalan: ekg/ altındaki ~25 görüntü ve tarihsiz saglik.gov.tr sayfaları (arşivde de 1930 yönlendirmesi). HASUDER Türkiye Sağlık Raporu 2025 için kalıcı adres: avesis.inonu.edu.tr kaydı (AVESİS PDF imzalı ve süresi doldu).
- 07.12 (2. tur): Organ Nakli 2011 planlaması 16.09.2010 (barkod); SHGM daire başk. yönergesi ve vakıf üniv. usul-esas, talasemi lab. yazısına sayı eklendi (barkod tarihi teklif tarihi olduğundan yıl korundu). ekg/ görüntülerinin tamamına bakıldı; kalanlarda okunabilir tarih yok.
- 07.12: Dotun AH Tarama ve Takip Katsayısı bağlantıları doğrulandı (103722 -> 2021/1091; 2021 yönergesi 2025/277723519 md.9 ile mülga, yerine ilişkisi kurulu). Ağaçlandırma (2008/6, lexpera) ve Analiz Raporu kaynakları doğru; tarih bulunamadı (Başbakanlık genelgesi 2007/28 ayrı, RG 01.11.2007/26687). Açık kalan: 18 kaldırılmış saglik.gov.tr sayfası, düşük çözünürlüklü kitap taramaları (112 ACM, ROP, ihale yasaklama, GTİ eki liste, merkez pay).
- 07.12: Türkiye Sağlık Raporu 2025 bağlantısı HASUDER PDF'i yapıldı (icerik.hasuder.org.tr/uploads/PublicationFiles/2026-01-05-18-05-29-960566.pdf; AVESİS kaydının citation_link meta etiketinden). Bu bilgisayardan sunucu bağlantıyı kesiyor (curl ve tarayıcı ERR_CONNECTION_RESET), içerik doğrulanamadı; AVESİS kaydı yedek: avesis.inonu.edu.tr/yayin/6848c068-...
- 07.12: Türkiye Sağlık Raporu 2025 bağlantısı kullanıcının verdiği İÜ AVESİS PDF'i (avesis.istanbul.edu.tr/yayin/2c86669f-.../document.pdf, 1180 s., bölüm PDF s. 148; #page=148). HASUDER icerik sunucusu erişilemiyor.

- 2026-12-08: Birleştirilen kopyaların metni esas metinden farklıysa (benzerlik <0,97) artık yönlendirme yerine kendi adresinde tam sayfa üretiliyor (site_uret._onceki_ekle, b["onceki_metinler"]). Esas sayfada "Diğer Kaynaktaki Metin" satırı, eski sayfada "Esas Alınan Metin" bağlantısı ve açıklama notu var; arama dizinine girmiyor. 186 metin / 151 kayıt. Adında usul ve esas geçen 6 resmî yazı incelendi: hepsi üst yazı, yazı olarak kaldı.

- 2026-12-08: Birleştirilen 186 kopya elle incelendi; kararlar kaynak-isleme/onceki-metin-kararlari.json (ayni 156, onceki 31, ayri 2, onek 1; 7 kopya esas yapıldı: Yenidoğan Tarama, İl Ambulans, Mesai Dışı, Kadro Standartları, Akkiz, Performans, Kızamık). Esas sayfada "Önceki Metin", eski sayfada "Güncel Metin". Kural AGENTS.md "Birleştirilen kopyalar" bölümünde.

- 2026-12-08: SAHU (hsgm-888) tarih 29.09.2025 / 288931079 Makam Oluru, ASM-AHB usul ve esasları (hsgm-866) tarih/sayı 31.12.2025 tarihli üst yazıdan; not alanında açıklandı. Göçmen Sağlığı Merkezleri usul ve esasları ayrı belge değil: hsgm-955 (2024) ve hsgm-1206 (2026) yazılarının kendi metni; ekleri (görev tanımları, izin prosedürü) yayımlanmamış.

- 2026-12-08: TİTCK Biyosidal Ürün Tipi-1 ve Tipi-19: 2020/1, 2020/3 ve 2026/1 genelge eklerinin resmî tam metinleri ve genelge PDF’leri, her genelge için tek ayrı kayıt olarak eklendi. İlga zinciri ekleri kapsar (2020/3 yürürlük hükmü; 2026/1 Ek md.6/2); Temmuz 2020 için kesin yürürlük günü belirtilmedi, PDF’deki çift madde 9 korundu. 2026/1 evrak tarihi 03.11.2026, yayımı ve ayrı Başkanlık Oluru 11.11.2026.

- 2026-12-09: ROP 2021/2 ve İdari Hizmet Binası Kiralama 2022/5, Bakanlığın imzalı nüshalarıyla karşılaştırıldı. İlk sayfadaki evrak kayıt şeritleri ROP için 22.04.2021 / E-54567092-010.06.02-2306, kiralama için 19.07.2022 / E-57955685-813.99-833 bilgisini doğruluyor. Mevcut kayıtlarda metinler ve ana kaynaklar düzeltildi; ROP Ek-1 ve Ek-2 PDF sayfalarına bağlantı verildi. Kiralama metninde 1 sayılı CBK md. 366 ve 19. bentte 2015/12'nin ilgası doğrulandı. Kitap kopyalarının aynı belge kararı ve 2015/12'nin ayrı mülga kaydı korundu.

- 2026-12-10: RG 33456, 09.12.2026 tarihli ve 12111 sayılı Karar: İşyeri Açma ve Çalışma Ruhsatlarına İlişkin Yönetmeliğin 8. maddesi, Ek-2 C/1.2.2 ile Örnek 9 ve 10 resmî PDF’den doğrulanarak mevcut metne işlendi. Yürürlük 10.12.2026; değişiklik çizelgesi, son_degisiklik, YZ notu ve resmî PDF bağlantısı güncellendi. Ayrı değişiklik kaydı açılmadı.

- 2026-12-10: 2018/12 İhalelere Katılmaktan Yasaklama Genelgesinin tarihi ve başlık sayısı KHGM’nin asıl PDF barkodundan 11.04.2018 / 93377465/869 olarak doğrulandı (03.07.2018 KHGM sayfa tarihi). 01.07.2020 tarihli 2020/06 değişikliği, Bakanlığın 2026 ikinci güncellemesindeki s. 1150 taramasından C/4 üçüncü fıkranın ilk cümlesine işlendi; EBYS hükmü, değişiklik tablosu ve kaynaklar güncellendi. Değişiklik metninin İlgi satırındaki 11/04/2020 yazımı aynen korundu; hükmün kendisi 11/04/2018 diyor.

- 2026-12-10: SGB’nin menüde 28.02.2023 diye gösterdiği Merkez Pay PDF’si, aynı 28.02.2013 tarihli ve 43553240/840/649 evrak kayıtlı imzalı sunuş ve dört sayfalık yönergedir. Kısa ve uzun başlıklı aynı kayıt birleştirildi, kısa adresler korundu. 08.05.2006 / 3276 tarihli önceki yönerge, 2013 metninin md. 6 atfıyla ayrı mülga künye olarak eklendi. 2021 tarihli tahsilat oranı kararı ayrı kaldı.
- 11.12 (geri bildirim): Ön Mali Kontrol İşlemleri Yönergesi (2020/356) künye ve 2025 kitap kopyası sbg-103800e "ayni" ile katıldı, ad sadeleşti, mülga (2026 yönergesi). Harici personel atama yönergesi (oz- ve sbg-103813) tek kayıt, sayı E-49635782-010.04-224106788. Taşıt Edinilmesine İlişkin Esas ve Usuller: ad sadeleşti, tarih 2020 (geçici maddeden), son değişiklik 22.06.2023, sb- kopyası birleşti.

- 2026-12-11: Önceki günün (10.12.2026 / RG 33456) 7599 sayılı Kanununun 9 ve 10. maddeleri, TBMM kabul metni ve Resmî Gazete künyesi doğrulanarak 5510 ana metnine Geçici 113 ve 114 olarak işlendi. Yürürlük 10.12.2026 (7599 md. 13/c), iki kaynak, değişiklik çizelgesi ve YZ notu güncellendi. Sitede üretilen tabloda eski 7598 satırı da tamamlandı; 7599 için ayrı kayıt açılmadı.

- 2026-12-11: Tıbbi Kayıt ve Arşiv Hizmetleri Yönergesi (06.11.2001 / 10588) Bakanlık envanteri PDF s. 50 ile doğrulandı. Van EAH ve Çatak DH asıl metin bağlantıları TTB aktarımına yönleniyor; Bakanlık nüshası bulunamadı. İki hastanenin değişiklik bağlantısı ve Bakanlık TR-11242 aynı Eklenti/1319 DOC dosyasına gidiyor: 06.06.2007 / 5228, Ek 1 ilk fıkra + iki yeni fıkra + Ek-5. Asıl kayıt künye kaldı; güncel yürürlük doğrulanmadı olarak gösterildi. 2004/7067 karşılaştırma kopyası ve md. 17’deki önceki yönerge için bağımsız resmî kaynak bulunmadan yeni kayıt açılmadı.

- 2026-12-12: RG 33458, 11.12.2026 tarihli 2026/15 Eğitim Süreçlerinin Güvenliği Genelgesi, üç sayfalık resmî nüshadan tam metin eklendi (OCR). 21.09.2026 güncellenen iş birliği protokolü MEB nüshasına bağlantı verildi; Sağlık Bakanlığının ruh sağlığına yönlendirme ve izlem görevleri nedeniyle okul sağlığı kapsamında. PR #6 (12116, raylı sistem ve kavşak için acele kamulaştırma) kapsam dışı, birleştirilmedi. SUT değişikliği ve SUT eklerinde işlem puanlarını düzenleyen Komisyon Kararı 2026/6 kapsam dışı.
- 2026-12-12: TİTCK’nin 11.12.2026 tarihli dört kenevir ürünleri duyurusunun bağlantıları mevcut yönetmelik künyesine eklendi (ruhsat, kullanım, ambalaj/KT/KÜB ve form); hüküm, son değişiklik tarihi ve kayıt sayısı değişmedi.

- 2026-12-12: Genel Tıbbi İşlemler Yönergesinin md. 5(8) uygulama tablosu (07.08.2026) ve KHGM duyurusu güncel kayda bağlandı; Makam Oluru ve PDF belge numarası ayrı belirtildi. 05.01.2023 tarihli KHGM imzalı yazısı, 520.020 için 26 puanı belirleyen 04.01.2023 tarihli E-42516296-030.02-206261258 sayılı Oluru doğruladı; künye ve ek kaynak 2022 mülga yönergesinin değişiklik geçmişine işlendi. Ayrı kayıt açılmadı.

- 2026-12-12: Ana sayfadaki Son düzenlemeler tablosu artık belge düzeyindeki YZ özetlerini (`ozet` ve `yeni`) imza/yayım tarihi farkından bağımsız gösteriyor. Değişiklik notu yalnız listelenen tarihle eşleşirse gösteriliyor; belge sayfaları değişmedi. 2026/15 örneği ve tarih eşleşmesi için test eklendi.

- 2026-12-12: Site ve resmî kaynak taraması. KHGM’nin 21.09.2026 duyurusundaki Sağlık Bakanlığına Bağlı Sağlık Tesislerinin İzlenmesi ve Değerlendirilmesine Dair Yönerge, 8 sayfalık resmî imzalı nüshadan tam metin eklendi. Makam Oluru tarihi/sayısı açık nüshada yok; md. 18 yürürlük 01.11.2026. Md. 17 ile kaldırılan 23.05.2025 / E-11045126-010.04-277164390 ve onun md. 16–17’siyle 01.06.2025’te kaldırılan 06.07.2018 / E-31057445-44.9-171 ayrı mülga kayıtlar olarak bağlandı. 2025/277164646 Kurum Hedef Katsayısı ayrı yönergedir.
- 2026-12-12: Altı yönetmeliğin tarih alanı dayanak metindeki Resmî Gazete yayımıyla düzeltildi (Asbest, Biyolojik Etkenler, Hayvan Deneyleri, Tıbbi Cihaz, Gıda Katkı Maddeleri, Yataklı Tedavi Kurumları Enfeksiyon Kontrol). Eski adresler ve ayrı tarihsel kayıtlar korundu. 2010/17 K Vitamini mülga künyesi 2021/11 bent 11'in imzalı nüshasıyla doğrulandı; mükerrer künye eski bağlantı korunarak tekilleştirildi. Frengi ilga ve KKS özetleri tam metin kimliklerine işlendi.
- 2026-12-12: İşyeri Açma ve Çalışma Ruhsatları değişiklik çizelgesinde karar tarihi/sayısı, değişen maddeler ve yürürlük tarihi ayrı sütunlarda korunuyor; 12111 ve RG 33456 çift satır olarak gösterilmiyor. Ana metin değişmedi.
- 2026-12-12: Kurum Hedef Katsayısı metinleri karşılaştırıldı. 01.04.2023’ten geçerli eski metin 02.02.2023 / E-32693113-010.04-208632646, 23.05.2025 / E-11045126-010.04-277164646 sayılı yeni yönergenin 6–7. maddeleri uyarınca 01.06.2025’te mülga. Eski adres, tam metin ve yeni yönerge ayrı kayıtlarda korundu; aynı belge kararı kaldırıldı.

- 2026-12-12: Tarihsel taramada KHGM’nin 04.06.2025 / E-11045126-010.99-278363075 sayılı KÖİ Nihai Tamamlama Süreçlerine İlişkin Usul ve Esasları bulundu. İmzalı Bakan Oluru ve 13 sayfalık resmî nüsha ile 26 madde ve 11 satırlık komisyon eki tam metin eklendi. Madde 24 önceki komisyonların görevlerini sonlandırır; başka bir düzenlemeyi adıyla kaldırmaz.

- 2026-12-12: 30.04.2018 / 67523305-045.02-2043 sayılı MHRS Yönergesinin aynı 15 maddeyi içeren iki aktarımı tek mülga kayıtta toplandı. EK-1 ve EK-2’li Bakanlık aktarımı esas; 2025 kitabı ek kaynak ve kopya adresi yönlendirme. 18.06.2026 / E-11045126-010.04-318340972 sayılı ilga eden yönerge ayrı güncel kayıttır (md. 12–13).

- 2026-12-12: Ev Hemodiyalizi Genelgesi (2022/7) sayfasına Bakanlığın dört sayfalık EK-1 usul ve esasları ile dört sayfalık EK-2 hasta onam formunun doğrudan PDF bağlantıları eklendi; üst yazı Bakanlık nüshasına bağlandı. EK-1 bölüm 6, 11.03.2013/8738 (2013/4) genelgesini açıkça kaldırdığı için 2013 kaydı ayrı mülga olarak bağlandı ve dayanak-kaldırıldı sınıfından çıkarıldı. Sağlık Evleri Genelgesi 19.10.2004 / 2004/127 / evrak 016043, Bakanlığın resmî PDF’iyle karşılaştırıldı; kısa başlıklı kayıt esas, uzun başlıklı aynı nüsha eski adresi korunarak yönlendirme.

- 2026-12-12: Sağlık Raporları Usul ve Esasları Hakkında 30.09.2019 / 23642684-010.04-1618 sayılı Yönerge, 26.06.2026 tarihli ve E-11045126-010.04-319284061 sayılı Bakan Oluru ve imzalı 3 maddelik ilga yönergesiyle (SHGM Eklenti/55233 ve 55234) mülga olarak doğrulandı. İlga yönergesi, müstakil tam metin ve YZ özetiyle eklendi; 2019 metni ve 19.05.2026 Sağlık Raporları Yönetmeliği ayrı kayıt olarak korundu.

- 2026-12-12: TÜSEB’in TÜHKE (22.12.2016/29926), TAÇESE (24.11.2017/30250) ve Türkiye Kanser Enstitüsü (17.12.2016/29921) ana yönetmelikleri, TÜSEB’in yayımladığı asıl metinler ve 17.10.2026/33403 ile 21.10.2026/33407 sayılı Resmî Gazete değişiklikleriyle karşılaştırılarak konsolide edildi. Değişiklikler maddelere ve çizelgelere işlendi; ayrı değişiklik kaydı açılmadı. TAÇESE md. 8/A eklendi; Kanser Enstitüsü md. 8/1-b ibaresi 33407’ye göre işlendi.
- 2026-12-12: Bakanlığın imzalı Sözleşmeli Personel İzin Yönergesi (29 madde) ve İşçilerin İzinlerine İlişkin Yönerge (36 madde) tam metin eklendi. 07.04.2026 ve 22.06.2026 evrak tarihleri olup imza bloğunda onay günü/ayı boş; doğrulanamayan Olur tarihi yerine künyede yıl, açıklamada evrak tarihi gösterildi. Sözleşmeli Personel metninin md. 23/4’ündeki 13.04.2026 / 311406369 Bakan Onayı metne ve çizelgeye işlendi.
- 2026-12-12: Beş kayda tarihli YZ notu eklendi. Eski tarihli olup dizine yeni eklenen kayıtlar için ana sayfada 30 günlük ayrı liste açıldı; hukukî yayım/değişiklik tarihleri ve Son düzenlemeler sıralaması korunuyor. Bu bölüm için yeni kayda `siteye_eklenme` (YYYY-MM-DD) alanı verilir.
- 2026-12-12: Sözleşmeli Personel İzin Yönergesinin İmamoğlu DH’de yayımlanan 10.04.2026 nüshası yalnız önceki metin sayfası olarak bağlandı; fark md. 23/4, ayrı dizin kaydı yok. Güncel nüshanın 4/B analık izniyle ilgili hükümlerine 08.05.2026 / 11307 sayılı Kararın resmî bağlantısı açıklamada verildi; imzalı metin değiştirilmedi.

- 2026-12-12: Kullanıcı “Dizine yeni eklenenler” ana sayfa bölümünü kaldırdı; mevcut Son düzenlemeler ve belge YZ notları korundu.
- 2026-12-12: Kullanıcının gösterdiği SUT md. 1.4 değişikliği mevcut SUT ana kaydına istisna olarak işlendi (RG 33458; değişiklik md. 1 ve yürürlük md. 35/a). 31.12.2026 sonuna kadarki ve 01.01.2027’den itibaren uygulanacak sürümler açık tarih başlıklarıyla korundu; YZ özeti, kaynak ve değişiklik tablosu güncellendi. Diğer SUT hükümleri, fiyat listeleri, ekleri ve Komisyon Kararı bu işleme dahil edilmedi; yeni kayıt açılmadı.

- 2026-12-13: 01.03.2011 / 9489 sayılı Sağlıkta Performans ve Kalite Yönergesi, 31.01.2012 / 4565 değişikliği işlenmiş 17 + 2 geçici maddelik metin olarak eklendi; ilk metin Of DH bağlantısında, eklerin yalnız başlıkları mevcut. Md. 15 ile 01.07.2011 itibarıyla ilga edilen 02.07.2008 / 2011 kaydı doğrudan iki Bakanlık aktarımına ve 9489 kaydına bağlandı. 2008’in ortak HTML nüshalarında bent/fıkra dizilimi bozuk; ayrıca denetlenmeden siteye tam metin olarak aktarılmadı. 2007 / 2542 künyesi korundu. 2013 tarihli TKHK Kalite Katsayısı Yönergesi 9489’a geçici maddede atıf yapıyor, açık ilga hükmü içermiyor; 9489’un güncel yürürlük durumu teyitsiz.

- 2026-12-14: TİTCK RD/2026/12/2 duyurusu ve üç kılavuzu içeren İRD-KLVZ-07 PDF’i, mevcut Beşeri Tıbbi Ürünlerin Ambalaj Bilgileri, Kullanma Talimatı ve Takibi Yönetmeliğine ek kaynak olarak bağlandı. Duyuru 14.12.2026, 19. revizyonun kapaktaki yürürlük tarihi 04.12.2026. Yönetmelik metni, son değişiklik tarihi ve dizin kayıt sayısı değişmedi.

- 2026-12-16: Soybağının Tespiti Testi 2024/2, 05.03.2024 / E-95966346-010.06-238542190 barkodlu Bakanlık nüshasıyla karşılaştırıldı. Bent 3.1 aynı; bent 3.5 ve Ek-5’te EDTA taramadan doğrulandı, birleşik bentler ayrıştırıldı ve iki sayfa altlığı gövdeden çıkarıldı. TR-103601’in dört sayfalık kitap aktarımı bent 3.1 ve 3.5’te asılla aynı; adresi esas kayda yönleniyor. 2025 kitap aktarımındaki farklı 3.1 metni korunuyor; farklılığın ayrı bir değişiklik işlemi olduğu doğrulanmadı. 2022/6 ayrı mülga künye. Poliklinik 2016/22’nin aynı PDF’ye ait iki aktarımına 04.12.2024 tarihli 2024/11 ilgası aynı şekilde uygulandı; eski adres ve gerçek 2010/73-80 kaydı korundu. 2024/11’e Bakanlığın barkodlu asıl PDF bağlantısı eklendi.

- 2026-12-17: Cemil Özcan’ın üç notu. Kan ve Kan Ürünleri ilga yönetmeliği (04.12.2008/27074; 2008/14319) dizin, arama, tür listesi ve site haritasından çıkarıldı; tam metin adresi ve 1983 mülga kaydındaki ilga bağlantısı korundu. Sağlık Meslekleri Kurulu Yönetmeliği 14.12.2012/28497 tarihi asıl RG nüshasıyla doğrulandı, künye ve katalog düzeltildi; eski adres korundu. Yapı İşlerinde İş Sağlığı ve Güvenliği Yönetmeliği 05.10.2013/28786 güncel MBS metninden 17 madde, geçici madde ve beş ekiyle eklendi; Ek-5 şekilleri resmî PDF’e bağlandı. 31.12.2018/30642 (4. Mükerrer) değişikliği, 2019’a bırakılan Ek-5 bentleri ve YZ özeti kaydedildi. 1974 mülga tüzüğü ayrı kaldı.

- 2026-12-17: 30.06.1928/6831 tarihli laboratuvar Talimatnamesi, 09.04.2011/27900 ve 2011/1569 sayılı ilga yönetmeliğiyle ek ve değişiklikleriyle birlikte mülga olarak işaretlendi; 992 sayılı Kanun değiştirilmedi. Üç maddelik ilga metni resmî sayfanın ekli görüntüsünden okunarak ayrı kayda işlendi. RSHMB Hizmet Yönetmeliği (19.10.1982/17843) 28.05.2013/28660, md. 1–2 uyarınca mülga olarak işaretlendi. Trafik Yönetmeliğinin sağlık muayenesi kesitinde 77–78'i 18.05.2007/26526 md. 43 ve 45/c kaldırır; 26.09.2006/26301 tarihli sürücü sağlığı yönetmeliği açık ilga içermez. 21.03.2020/31075 ile değişen 79. madde yürürlüktedir; bölümün tamamı mülga yapılmadı. İlk künye 23053 (Mükerrer) ve resmî değişiklik bağlantıları düzeltildi.

- 2026-12-17: Cemil Özcan'ın 17 Aralık ekran görüntülerindeki kalan sekiz kalem işlendi. Kan Ürünlerinin Ruhsatlandırılması (24760) md. 25, 09.10.2003/25254 md. 10/c ile; tüm metin, 2005/25705 md. 30 ve 2005/25859 ile ertelenen yürürlük nedeniyle 30.12.2005'te mülga. 27.03.2002/24708 Özel Hastaneler künye/arşiv kaydı, ilk yayımın 71 madde + 10 ek taraması ve fihristte atlanan s.90 ile ayrı eklendi; 30.01.2025/32798 md.52–53/1-c ilgası ve geçici 6 korunarak güncel metne bağlandı. Son konsolide 2002 metni doğrulanmadığından künye arşiv taramasına bağlanır. 23.08.2002/24855 nüfus planlaması değişikliği 1983/18161 ana metninin md.11/4 ve geçici md.1'ine bağlı; eski değişiklik URL'si açık, bağımsız dizin kartı kapalı. 2005/25709 Haşere Yönetmeliği ilk yayımı, 2011 ad değişikliği ve 2014 değişikliği bağlantılarıyla mülga; 2019/30821 md.30 ile ilga eden metin ayrı. 2004/25380 ve 25381 maden metinleri zaten ayrı mülga, resmî ilga md.14 bağlantısı açık işlendi. 2003/25328 Asbest (25 md., EK-I ve 17.02.2004/25376 md.24 değişikliği) ile 2004/25488 Biyolojik Etkenler (22 md. ve resmî ek DOC) ayrı mülga olarak eklendi; 2013 güncel kayıtları ve eski URL'leri korundu. Önceki ekran görüntüleri kapsamında HSGM belgesiyle Sağlık Koruma Bandı başlığı, 9648 imzalı üst yazısı ile Geçici Koruma ana onayı 25.03.2015/2875 doğrulandı ve künyeler düzeltildi. Sağlık Koruma Bandı üst yazı barkodu /6359 olarak, Geçici Koruma m.12/6-b’deki 6482 sayılı onayın tarihi de 09.07.2015 olarak asıl PDF’lerden düzeltildi.

- 2026-12-17: Güncel Özel Hastaneler Yönetmeliğine 29.08.2026/33355 md. 8 ile yenilenen altı ekin 59 sayfalık resmî PDF’i ve 30.01.2025/32798 ilk yayım eklerinin 51 sayfalık resmî PDF’i ayrı bağlandı. Değişiklik tablosu md. 1–9 uyarınca fıkra, ek ve yürürlük ayrımlarını gösterir; doğrulanmış elle yazılan tablonun yanına türetilmiş ikinci tablo eklenmez. YZ notu 29.08.2026 değişikliğini gösterir. 2002 mülga künye değişmedi.

- 2026-12-17: Madde Bağımlılığı Tedavi Merkezleri Yönetmeliği zinciri ilk Resmî Gazete metinlerinden doğrulandı. 16.02.2004/25375 kaydı 42 madde, iki geçici madde ve dört ekiyle ayrı mülga metin olarak eklendi; 29.12.2013/28866 md. 26–27 ilgasına bağlandı. 2013 tarihli ayrı kayıt da 10.03.2019/30710 md. 32–33 uyarınca mülga olarak açıkça işaretlendi; resmî ilga ve kendi ek dosyası bağlandı. 2019 yürürlükteki metin korunuyor.

- 2026-12-17: ÜYTE Bakanlık kopyasının başlığındaki “2005” metnin tarihi değil; gövde ve 2014/29135 değişiklik çizelgesi MBS esas kaydıyla aynı, farklar biçim/dipnot aktarımı. Mükerrer dizinden çıkarıldı, eski adres 30.09.2014/29135 esas kaydına yönlendirildi, kaynak bilgisi korundu. Lejyoner 13.05.2015/29354 ve Erişkin Engellilik 20.02.2019/30692 RG künyeleri ile resmî ilk yayım bağlantıları ana kayıtlara işlendi; Erişkin Engellilik ilk yayım eki doğrudan RG PDF’ine bağlandı.

- 2026-12-18: Saç Ekimi Birimleri Hakkında Yönetmeliğin ilk yayım künyesindeki 32171 hatası, [06.05.2023 tarihli Resmî Gazete asıl nüshasına](https://www.resmigazete.gov.tr/eskiler/2023/05/20230506-11.htm) göre ana metin ve iki katalogda 32182 olarak düzeltildi. Metin ve son değişiklik tarihi değişmedi.

- 2026-12-18: Frengi Savaş Yönetmeliği (12.04.1983 / 18016) mevcut mülga kaydına Resmî Gazete s. 11–17 taramasından ilk yayımın 10 bölümü, 38 maddesi ve üç çizelgesi eklendi. OCR taramayla karşılaştırıldı; sonradan yapılan düzeltmeler ilk yayım metnine karıştırılmadı. 06.07.2019 / 30823 tarihli ilga bağlantısı ve URL korundu; metin güncel tıbbi rehber değildir.

- 2026-12-18: Saç Ekimi Birimleri Yönetmeliğinde 2025/33015 ile yenilenen Ek-3 ayrı PDF olarak bağlandı, ilk yayım eklerindeki eski Ek-3 uyarıyla ayrıldı. Geçici maddeler ve mevzuatın değişiklik tarihi değişmedi. ÜYTE için 1987/19551 ve 2010/27513 ayrı mülga künyeler olarak ilk yayım kaynaklarına ve sırasıyla 2010 md.21, 2014 md.32 ilga hükümlerine bağlandı. 2014 kopyasının “2005” yönlendirmesi korundu; gerçek 2005 değişikliğinin asıl metni buraya aktarılmadı.

- 2026-12-19: 1987/19551 ÜYTE mülga künyesine doğrulanmış 11.01.1998/23227 (s. 77–82; değişiklik md. 15 eski md. 16’yı kaldırır) ve 31.03.2001/24359 (md. 5 değişikliği) Resmî Gazete bağlantıları eklendi. Liste kapsamlı değildir; doğrulanmamış 2005 metni, 2010 ilgası ve 2014’e yönlenen mükerrer adres değiştirilmedi.

- 2026-12-20: 4924 sayılı Kanunun mevcut sayfasına yıllık pozisyon dağılımına ilişkin 2026/339 (2027 yılı) ve 2025/404 (2026 yılı) Cumhurbaşkanı kararlarının Resmî Gazete ekleri, kanun metninden ayrı ilgili kaynaklar olarak bağlandı. 2027 ekindeki 31.054 pozisyon taramadan doğrulandı. Kanun metni, değişiklik tarihi ve ayrı Bakanlık yönergesi değişmedi; yeni kayıt açılmadı.

- 2026-12-21: 9489 sayılı Sağlıkta Performans ve Kalite Yönergesinin iki dayanağının kaldırıldığı Resmî Gazete bağlantılarıyla künyede açıklandı (663 sayılı KHK md. 58/14-a ve geçici md. 2; 2020/31058 md. 20–21, 01.04.2020). Yönergenin güncel yürürlük durumu teyitsiz; metin ve 2008 ilga bağlantısı korunuyor. 4924 sayılı Kanun sayfasında iki yıllık pozisyon kararının alım ilanı veya kanun değişikliği olmadığı görünür künye notuna taşındı; metin ve PDF bağlantıları değişmedi.

- 2026-12-21: TİTCK’nin 21.12.2026 duyurusu ve 18.12.2026 yürürlük tarihli üç klinik araştırma kılavuzu (KAD-KLVZ-02 rev. 11, 03 rev. 10, 07 rev. 14) 27.05.2023/32203 sayılı Beşeri Tıbbi Ürünlerin Klinik Araştırmaları Hakkında Yönetmeliğin mevcut künyesine bağlandı. İlk başvuru üst yazısı şablonunun güncellendiği belirtildi; yönetmelik metni, değişiklik tarihi ve dizin kayıt sayısı değişmedi.

- 2026-12-22 / RG 33468: İlaç fiyatlandırma değişikliği 29.08.2026/33355 ana Tebliğinin md. 5, 11 ve geçici md. 6’sına işlendi; değişiklik çizelgesi ile YZ notu eklendi. Engelli sınavı ve kontenjan sağlık şartları için eksik 08.03.2022/31772 ana yönetmelik, 2023 ve 2024 değişiklikleri ve 22.12.2026 md. 6/2, 14/1 değişiklikleriyle konsolide edildi; güncel Ek-1–3 ve değişmeyen Ek-4 resmî PDF’lere bağlı. İki değişiklik için ayrı kayıt açılmadı. Ulusal Gıda Referans Laboratuvar Müdürlüğünün personel nitelikleri değişikliği kapsam dışında bırakıldı.

- 2026-12-22: Ana sayfadaki YZ özetlerinin gece yayımında görünmemesinin nedeni GitHub Actions'ın UTC günü ile Resmî Gazete'nin Türkiye günü arasındaki farktı. `son_degisiklik_bul` gece yarısı yeni tarihi gelecekte sayıyordu. `turkiye_bugun()` Europe/Istanbul ile son değişiklik, zaman çizelgesi ve Hakkında son güncelleme tarihinin ortak hesabını sağlar; gerçekten gelecek tarihlerin süzülmesi korunur. UTC 21.12.2026 21:05 (TSİ 22.12.2026 00:05) testinde iki değişiklik satırı ve YZ özetleri doğrulandı. Metin/künye içerikleri değişmedi.

- 2026-12-22: Tebliğlere de değişiklik listesi eklendi (SUT'ta madde yerine bölüm numarası). 33355 sayılı fiyatlandırma tebliği ve 31772 sayılı engelli sınavı yönetmeliği mevzuat.gov.tr güncel metnine bağlandı; ilkine eksik iki başvuru takvimi, ikincisine eksik 13.10.2022/31982 ve 01.02.2024/32447 değişiklikleri eklendi. Künyede birden çok kaynak varsa RG bağlantıları etiketleniyor. Eski RG listesi temizlenirken ardından gelen eklerin de sayfadan silinmesi düzeltildi (_govde_listesini_sil; yaklaşık 20 yönetmelik/tebliğin ekleri geri geldi). Aile hekimliği sözleşme ve TSK sağlık yeteneği yönetmeliklerinin dağınık listeleri tabloya çevrildi. 28564 sayılı nargilelik tütün tebliğinin eksik tarihi girildi.

- 2026-12-23 / RG 33469: MEB Özel Eğitim Kurumları Yönetmeliği değişikliği md. 4 ile düzenlenen evde destek eğitimi raporu seçeneği (değişen md. 25/10-a), Sağlık Raporları Yönetmeliği md. 32 ile ilişkili uygulama kaynağı olarak bağlandı; yayımda yürürlük md. 8/b. 2026/33 sayılı Tebliğ, 01.01.2027’den itibaren uygulanacak satış ve süre uzatım bedelleri için 27808 sayılı satış/sunum yönetmeliğinin künyesine bağlandı. İki ana metne, hukukî değişiklik tarihlerine ve kayıt sayısına dokunulmadı. Diğer alkol ve metanol tebliğleri sektörel izin/hizmet bedelleri; yeni kayıt açılmadı.

- 2026-12-23: Yürürlükteki yönetmelik ve tebliğler mevzuat.gov.tr güncel metinleriyle karşılaştırıldı (araclar/mevzuat_karsilastir.py). İşlenen eksikler: aile hekimliği uygulama (09.04.2026/33219), aile hekimliği sözleşme (10.07.2025/32952 ve 06.09.2025/33009, Ek 5), geçici koruma (28.11.2025/33091), sağlık meslek mensupları görev tanımları (06.09.2025/33009), hayvansal gıda hijyeni (21.07.2026/33316, 01.01.2027'de yürürlükte), tıbbi cihaz satış (eksik bent), SUT 12.12.2026/33458'in bütün hükümleri, basamaklandırma geçici md. 1 Danıştay iptali. Mal bildirimi formu, kamu zararları formu, test-kalibrasyon Ek-1 ve TSK sağlık yeteneği çizelgeleri tablo olarak yenilendi. Metni aynı çıkan kitap/eski Bakanlık kaynaklı kayıtlar mevzuat.gov.tr'ye bağlandı. mevzuat.gov.tr'de karşılığı bulunamayan yaklaşık 70 eski kayıt karşılaştırılamadı.

- 2026-12-23: mevzuat.gov.tr'de karşılığı bulunmayan kayıtlardan 15'i, kaldırma maddeleri Resmî Gazete'den okunarak mülga işaretlendi (gıda kodeksi 2002/58, 2002/63, 2008/26, 2009/6; diyaliz resertifikasyonu; phthalat; eğitim ASM ödeme; aile hekimliği pilot ödeme; afet acil yardım; Başbakanlık kriz merkezi; CE işareti; iyi laboratuvar uygulamaları; zararlı kimyasallar; hasta ve çalışan güvenliği 2011; taşra ek ödeme 2012). 1997 gemiadamları yönetmeliğini 2002/24832 kaldırmıyor (o, 2001/24472'yi kaldırıyor); kaldıranı kesinleşmedi. AGENTS.md'ye düzenli tarama kuralı, gunluk_bak.py'ye sggm.saglik.gov.tr eklendi.

- 2026-12-23: sggm.saglik.gov.tr tarandı. Eklenen: SGGM hizmet birimleri yönergesi (06.12.2024, tam metin; 2018/1352 mülga künye), Sağlıklı Çocuk Sağlıklı Gelecek protokolü (18.04.2025) ve resmî yazısı (22.04.2025), üç ulusal eylem planının künyesi (okuryazarlık 2025-2028, antimikrobiyal direnç 2026-2030, normal doğum 2024). Alınmayan: il GÖREN kurul kararları, 2023 saha araştırması duyuru yazısı, iç kontrol uyum eylem planı, çalıştay raporları, broşür ve formlar. sggm adresi Bakanlığın ortak sayfalarını da sunduğu için gerçek içerik ana sayfa menüsündeki sayfalardır.

- 2026-12-23 (2): Resmî Gazete'nin 2003-2016 dizin başlıkları taranarak 12 kayıt daha mülga işaretlendi (iki oyuncak tebliği, yatak-kadro 1994, gözlükçülük kursu 2004, eğitim kurumları 1994, RSHMB ek ödeme 2006, uzlaşma 2012, aşı seri serbest 2022, görevde yükselme 1999, ölçü aletleri 2002, sicil amirleri 1995, AB uzman yardımcılığı 2006). AB kaydının künyesindeki 2013 tarihi ve ölçü aletlerinin RG sayısı düzeltildi. Altı tebliğ "dayanağı kaldırılmış" oldu. Sitede olmayan beş yürürlükteki düzenleme eklendi (ulusal seri serbest bırakma, özel tıbbi amaçlı gıda ruhsatlandırma ve üretim yerleri, piyasa kontrolü, SB görevde yükselme). 28599 sayılı atama yönetmeliğinin eski metni güncel kayda "önceki metin" olarak bağlandı.

- 2026-12-23 (3): KAYSİS'teki ÇSGB listesinin "Sağlık" etiketli 76 kaydı incelendi; 43'ü eklendi (23 yönetmelik, 17 tebliğ, 3 İŞKUR yazısı), ayrıca 2013 Konsey yönetmeliğini kaldıran 21.01.2026/33144 sayılı yönetmelik alındı. Alınmayan: 11 değişiklik kanunu/KHK, 35553 sayılı ek yapan tebliğ, mükerrer KAYSİS kayıtları ve sitede zaten bulunanlar. 2003/25311 İSG yönetmeliği "dayanağı kaldırılmış". Taşınır Mal Yönetmeliği (10.10.2024/32688) eklendi.

- 2026-12-23 (4): Kalan 14 kayıt için RG 2003-2026 dizinleri mükerrerlerle birlikte tarandı. 2003/25254 Bilimsel Danışmanlık Kurulu yönetmeliği mülga (19.03.2013/28592 md. 11). 1982/17896 kombinalar yönetmeliği dayanağı kaldırılmış (5272 md. 87/a). Diğer 12 düzenleme için kaldırma hükmü bulunamadı; altısının künyesine durum açıklaması yazıldı. 2001/24472 Gemiadamları Yönetmeliğinin metni resmigazete.gov.tr'de yok (o günün PDF'i yalnız ilan bölümü).

- 2026-12-23 (5): Kaldıranı bulunamayan 12 düzenleme için Resmî Gazete'nin 1920'ye inen başlık dizini ve tam metin araması kullanıldı (araclar/rg_arsiv_ara.py), aday 600 kadar sayı açıldı. Mülga: 2000/24125 Tanı ve Tedavi Protokolleri Etik Kurulu (23.12.2008/27089 md. 36), 1999/23783 yurt dışında tedavi (26.04.2013/28629 md. 1/b), 1997/22893 gemiadamları (resmî dizin notuna göre 24.07.2001/24472; metin yok). Kaldırma hükmü bulunmayan 9: plastikler 1980/17015, ecza dolapları 1955/8945, nüfus planlaması 1983/18183, insan cesedi 1982/17727, bulaşıcı hastalık ceza 1973/14563; ayrıca Bakanlık onayıyla çıkan aday memur, hizmet içi eğitim 2009, ön mali kontrol 2007 ve psiko-teknik derlemesi. Haziran 2000 öncesi sayılar OCR'lı tarama olduğundan bulunmaması kesin kanıt değildir.

## 23.12.2026 — Sağlık Bakanlığı KAYSİS listesi (24322010)
- 455 kaydın tamamı incelendi. Metinli yeni kayıtlar mg-* (mevzuat.gov.tr) ve kys-* (KAYSİS ya da Resmî Gazete ilk yayım metni); uzun klinik protokol, rehber ve sertifikalı eğitim programları künye olarak kaynak-isleme/katalog/kaysis-saglik-bakanligi.json'da.
- Yeni metinlerden okunan kaldırmalar işlendi: 2025/2 (4 genelge), 2026/3 (2018/15), 2024/9 (2013/15), 2010/61 (18 bilgi sistemi genelgesi), 2010/47, 2003/102, taşra yönergesi md. 28.
- 24608 numaralı KAYSİS belgesi listede 19.08.2011 görünür; içindeki metin onu kaldıran 26.01.2017 tarihli protokoldür. Beyaz Kod genelgesinin numarası 2016/3 olarak düzeltildi (2016/6 yanlıştı).
- Eklenmeyenler: dosyası olmayan 24780 ve 24261; kullanıcı kılavuzu 128131; fiyat tarifesi 129070; dönemi biten 24262 stratejik planı; 129093 (metni 24825 protokolünün ekinde); değişiklik yapan düzenlemeler (ana metne işlendi).

- 2026-12-23 (akşam): sggm.saglik.gov.tr site ağacındaki 577 sayfa ve bütün haber sayfaları tarandı. Eklenen: 2018/1352 yönergesinin tam metni (önce künyeydi), Sağlıklı Çocuk Sağlıklı Gelecek uygulama kılavuzu (2026), iki künye (Bağımlılık ile Mücadele Stratejik İletişim Belgesi 2019, Hukuki Sorumluluk Haritası rehberi 2026). Hakkında sayfasına SGGM satırı kondu. gunluk_bak.py artık site ağacını okur ve Türkçe harfsiz dosya adlarını da tanır. Alınmayan: GÖREN kurul kararları, iç kontrol eylem planları, çalıştay ve araştırma raporları, eylem planı hazırlama ve sağlık haberciliği kılavuzları, tanıtım malzemesi.

- 2026-12-23 (gece): shgm, khgm, ashgm, yhgm siteleri site ağacından, TİTCK mevzuat listesi (316 kayıt) baştan tarandı. Eklenen: 14 yönetmelik/tebliğ (mg-*, mevzuat.gov.tr metni), TİTCK genelge ve yönergeleri (titck-*), SHGM/KHGM/ASHGM/YHGM yönerge, protokol ve yazıları; 133 TİTCK kılavuzu künye (katalog/titck-kilavuzlar.json), klinik protokol, rehber ve mülga künyeleri (katalog/genel-mudurluk-siteleri.json). Tam metne çevrilen künyeler: 2015/3, 2015/12, Sağlıkta Performans ve Kalite Yönergesi 2008. Mülga işaretlenen: 2022/1 tıbbi cihaz genelgesi (2024/2 kaldırdı). 4924 hakkındaki 2023/1 sayılı Genelgeye 2024/1 ve 2025/11, il sağlık müdürlükleri ek ödeme yönergesine 26.03.2026/309355402 değişikliği işlendi (onay tarihi 14.08.2024 olarak kesinleşti; yenilenen Ek-4, 6, 7, 8, 9 metne alınmadı).
- gunluk_bak.py beş genel müdürlük sitesini ve TİTCK listesini de tarar (yaklaşık 4 dakika). TİTCK sunucusu arada boş yanıt verir; araç beş kez yeniden dener. Ağ erişimi olmadan çalıştırma. İncelenen adaylar incelenen.json'da.
- Alınmayan: kura, sınav ve atama duyuruları, SUT arşivi, sunum ve formlar, güncel sertifikalı eğitim standartları (GETAT künyelerine bağlantı eklendi), SKS setleri, götürü bedel protokolleri, kısa süreli yazılar, TİTCK'nin İngilizce, taslak ve kurum içi kılavuzları.

- 2026-12-24: Dört genel müdürlük ve TİTCK'den eklenen, taramadan ya da PDF'ten alınan 74 belge için ikinci okuma yapıldı: her sayfa görüntüsü metinle karşılaştırıldı. Taramadan okunanlarda hata azdı; asıl kusurlar PDF metin katmanından otomatik alınanlardaydı (araya giren "Bilgi için" adları, adres ve e-imza notu, sırası karışan ya da düşen satırlar). PDF'ten metin alırken sayfa görüntüsüyle karşılaştırmadan yayımlama; üstü çizili (kaldırılmış) metne ve sayfada görünmeyen gizli metne de bak. KHGM'nin 26.07.2019 tarihli Miat Yönetimi yazısı eklendi.


- 2026-12-24 / RG 33470: 12147 sayılı Yönetmelik RG taramasından doğrulandı; Yataklı Tedavi Kurumları İşletme Yönetmeliği md. 189 güncellendi, Ek Madde 1 ve kaldırılan kıyafet görselleri ile dört form belirtildi. MBS karşılaştırmasında 24 Aralık değişikliği henüz görünmüyordu; önceki metin depo geçmişinde korundu. 12142 (2002/3654 geçici md. 77 sağlık hizmetine erişim muafiyeti) ve 12145 (5510 geçici md. 108 imalat sektörü prim indirimi) kararları, 5510 sayfasına uygulama kaynağı olarak bağlandı; Kanun metni değişmedi. 12141 endüstri bölgesi ilanı ve Danıştay telekomünikasyon kararı kapsam dışı. Alt ajan kararları bağımsız karşılaştırdı.

- 2026-12-24: HSGM, KAYSİS ve SGGM kaynaklı 418 belgenin metni kaynak PDF'in sayfa görüntüleriyle karşılaştırıldı (yaklaşık 1.300 sayfa; 320 dosya değişti). Silinen: adres, telefon, "Bilgi için" ve e-imza kalıntıları, yinelenen sayfa başlıkları ve nüshalar (hsgm-884, kys-sel-felaketi, kys-aile-hekimligine-geciste-muvafakat 2013). Eklenen: düşmüş satırlar, bazı eksik onay yazıları ve tablolar (hsgm-973, 974, 1003, 1005, 1189, beslenme dostu okullar BKİ). Bozuk künye sayıları (EE--33…) düzeltildi, boş tarihler kaşeden dolduruldu; günü okunamayanlara yalnız yıl yazıldı. hsgm-901 mülga (hsgm-903 md. 7). Hâlâ okunamayan: hsgm-974 tablolarında 24 hücre, hsgm-942 tablosunun sol kenarı, hsgm-982 kaşesiz.
- Karşılaştırma kuralı: sitede doğru yazılmış sözcüğü belgedeki yazım hatasına döndürme. HSGM PDF'lerinin metin katmanı kaşe sayılarını çift harfli verir (EE--3322…); sayıyı görüntüden oku. KAYSİS dosyaları çerezli oturumla (Home/Goster/<no>) iner. HSGM 2026 kitabında PDF sayfası = basılı sayfa + 6.
- Aynı adlı yıllık yazılar (ör. hsgm-987 ve hsgm-1104) ad eşitlenince tek kayıtta birleşir; ad düzeltirken "ayri: true" ekle ve kayıt sayısını önce/sonra karşılaştır.

- 2026-12-24 (2): Ekleri sitede olmayan 250 kadar yazı, genelge, protokol ve yönergeye kaynağa giden bağlantı kondu (kural AGENTS.md'de). Yönetmelik ve tebliğlerdeki bağlantısız 87 "tıklayınız" satırı gerçek ek dosyasına bağlandı; adresi değiştiği için açılmayan 31 tebliğ eki bağlantısı düzeltildi. 1999/4 Sakız Tebliği RG 23765 s. 16-17 görüntüsüyle karşılaştırıldı.

- 2026-12-24 / SUT: 12.12.2026/33458 sayılı değişiklik tebliğinin md. 35’ine göre YZ özetindeki yürürlük tarihleri düzeltildi; 01.01.2027’ye bırakılan 1.4, 2.2 ve ek değişiklikleri ayrıştırıldı. Tebliğ metni ve iki tarihli 1.4 bloğu değişmedi. SGK’nın indirilebilir ekleri içeren duyurusu künyeye bağlandı.

- 2026-12-25 / RG 33470: Yataklı Tedavi Kurumları İşletme Yönetmeliğinin form dizininde yalnız 68, 69, 70 ve 111 numaralı formlar 24.12.2026’da mülga olarak işaretlendi. Ek Madde 1 yanına Hasta Hakları Yönetmeliği md. 42/B–42/C bağlantısı eklendi. Yönetmelik metni, tarih ve Form 109–110 değişmedi.

- 2026-12-26 / RG 33472: İçme Suyu Arıtma Tesislerini İşletecek Personelin Eğitimi ve Sertifikalandırılmasına İlişkin Tebliğ (11 madde ve Geçici Madde 1) resmî HTML’den eklendi. Ek-1 sertifika örneği ve Ek-2 eğitim modülleri resmî iki sayfalık PDF’ye ayrı ayrı bağlandı. YZ özeti ve ilk yayım künyesi eklendi; 25–26 Aralık mükerrer arşiv adresleri 404.

- 2026-12-26 / RG 33472: İçme suyu arıtma personeli tebliğine 2019 Yönetmeliği md. 8/2 için resmî MBS dayanak bağlantısı eklendi; YZ özetinde geçiş şartlarının tarihi, belgelendirme ve başvuru mercii netleştirildi. Tebliğ metni değişmedi.

- 2026-12-27 / Bakanlık taraması: SHGM’nin 24.12.2026 duyurusundaki uygulamalı eğitim ve gözlemcilik yönergesi (21.12.2026 Olur, E-11045126-010.04-340624684) resmî PDF ile karşılaştırılarak eklendi (17 madde). SHGM’nin TR-9269 duyuru dizini ile TR-10004 yönerge dizini ayrı kontrol edilmeli; duyuru birim alt alanına yönlenebilir. Resmî Gazete takvimi değişmedi.
- 2026-12-27 / SHGM: Erişkin Palyatif Bakım Klinik Rehberi (Aralık 2026, 4271) künye olarak eklendi; resmî PDF ve duyuru bağlantıları korundu. Rehber bir mevzuat değişikliği değildir.

- 2026-12-28 / RG 33474: 2026/17 sayılı IV. Ulusal İş Sağlığı ve Güvenliği Politika Belgesi (2027-2031) hakkındaki Cumhurbaşkanlığı Genelgesi (27.12.2026 imza) RG PDF görüntüsünden dört paragrafıyla aktarıldı; 28.12.2026 tarihli YZ özeti eklendi. Genelge, politika belgesinin ÇSGB sitesinde yayımlanacağını belirtir; politika belgesinin kendisi bu RG yayımında ek değildir. 27–28 Aralık mükerrer M1–M10 arşiv bağlantıları 00.05 kontrolünde 404.

- 2026-12-28 / Bakanlık taraması: KHGM’nin TR-129306 sayfasında aile hekimlerinin evde sağlık hizmetlerine 01.01.2027 itibarıyla dâhil olacağı duyurusu doğrulandı. Mevcut Evde Sağlık ve Palyatif Bakım Yönetmeliğinin künyesine uygulama notu ve duyuru bağlantısı eklendi (md. 15/2, yürürlük md. 32); yönetmelik metni ve tarihleri değişmedi.

- 2026-12-28 / 6331 sayılı Kanun: Ek Madde 1’in 7551 md. 19 ile 01.07.2025’te yeniden düzenlenmesi ve md. 38/1-a-1’deki “31/12/2024” ibaresinin AYM E.2024/54, K.2025/163 ile iptali güncel MBS üzerinden doğrulanarak mevcut kayda işlendi. Önceki iptal ve yürürlük bilgileri korundu; kaynaklar ve YZ özeti eklendi. Md. 6 ve 7 değiştirilmedi.

- 2026-12-28 / Arşiv: Cumhurbaşkanlığının 2025/11 sayılı Ulusal İş Sağlığı ve Güvenliği Konseyi Genelgesi (21.06.2025/32933) dizinde başka adla bulunmadı; asıl RG taramasından dört paragrafıyla ve YZ özetiyle eklendi. 2026/17 politika belgesi genelgesinden ayrı düzenlemedir.

- 2026-12-29 / RG 33475: Sağlık Hizmetlerinin Denetimine İlişkin Usul ve Esaslar Hakkında Yönetmelik resmî ilk yayım HTML’sinden 42 madde ve 2 geçici madde ile aktarıldı, resmî eki bağlandı. Yürürlük 01.01.2027 (md. 41); 17.11.2023/32372 tarihli önceki Yönetmeliğin ilgası da bu tarihte gerçekleşir (md. 40).

- 2026-12-29 / RG 33475: Sağlık turizmi değişikliği asıl 26.04.2025/32882 kaydına 29.12.2026 yürürlük, güncel ekler, geçiş hükümleri ve YZ özetiyle işlendi. Md. 15/1’in metni değişmedi; 01.01.2027’den itibaren denetim atfının yeni yönetmeliğe yapılmış sayıldığı (33475, md. 40/2 ve 41) uygulama notuyla belirtildi. Denetim yönetmeliğinin ileri yürürlük tarihi künyede gösterilir; eski kaydın otomatik mülga işareti Türkiye tarihi 01.01.2027’ye kadar ertelenir.

- 2026-12-29 / RG 33475: İki denetim yönetmeliği künye üzerinden karşılıklı bağlandı. 01.01.2027 öncesinde önceki kayıtta yürürlük durumu korunur, yeni kaydın “Yürürlükten Kaldırdığı” satırında ilga tarihi gösterilir. 01.01.2027 derlemesinde mülga durumu ve kalıcı bağlantılar uygulanır (md. 40–41).

- 2026-12-29 / Öğle taraması: TİTCK’nin 29.12.2026 tarihli duyurusu, Kozmetik Ürünler Yönetmeliği md. 21 için uygulama kaynağı olarak bağlandı. Duyuru eski Sürüm 1.0 alternatif test kılavuzunun 06.11.2019 itibarıyla geçersiz olduğunu teyit ediyor; yeni kılavuz ya da yönetmelik değişikliği değil. 28–29 Aralık mükerrer arşiv adresleri M1–M10 kontrolünde 404.

- 2026-12-29 / 2026/17: ÇSGB’nin 28.12.2026 duyurusu ve yayımladığı 2027–2031 İSG Politika Belgesi 2026/17 genelgesine ayrı resmî kaynaklar olarak bağlandı. 2031 hedefleri belge bölüm 3.3 ile doğrulandı; belge RG eki değildir, genelge metni ve YZ özeti değişmedi.

- 2026-12-29 / Akşam taraması: 28–29 Aralık M1–M10 resmî arşiv adresleri tekrarlarla 404, 33475 asıl daha önce işlendi. TİTCK’nin 29.12.2026 tarihli E-90751371-512.99-341617497 sayılı Olur duyurusu, TTS analizlerine özgü uygulama notu ve resmî kaynak olarak 2026/1 biyosidal ürünler kaydına bağlandı; genelge metni değişmedi.

- 2026-12-30 / RG 33476: Hasta Hakları Yönetmeliğinde 42/A, 43, yeni 42/Ç–42/G ve 43/A–43/C ile Geçici 2 RG HTML’den işlendi; 42/B, 42/C ve Geçici 1 mülga. 30.12.2026 yürürlük, 42/D–42/E için altı aylık uyum süresi ve YZ özeti eklendi. Yataklı Tedavi Yönetmeliğindeki 24 Aralık işlemine ilişkin yayın notuna tarih ayrımı ve yeni RG bağlantısı kondu; mevzuat metni değişmedi.

- 2026-12-30 / Tarihli sürümler: Hasta Hakları Yönetmeliğinin 2014, 2016, 2019 metinleri 2014/28994, 2016/29927, 2019/30657 RG değişiklikleri ve önceki birleştirilmiş metinle karşılaştırılarak yeniden kuruldu; 30.12.2026/33476 sürümü eklendi. Aile Hekimliği Uygulama Yönetmeliğinin 21.02.2025 sürümü HSGM 2025 Mevzuat Kitabı PDF s. 91–106'dan, 09.04.2026/33219 sürümü güncel metinden kuruldu (01.09.2026 uyum tarihi, yürürlük tarihi değil). Daha eski Aile Hekimliği sürümlerinin eksik değişiklikleri açıkça uyarıldı, 28.04.2023 ilga hükmü işlendi. Tarih seçici eksik sürümden yanlış önceki metni göstermeyecek; yükleme hatası ve eksik sürüm uyarısı var, Türkiye tarihi kullanılır. Ana metin/YZ özeti değişmedi.

- 2026-12-31 / RG 33477: İşyerlerinde Acil Durumlar Hakkında Yönetmelik değişikliği RG 16 numaralı HTML'den 4, 5, 8, 9, 10, 12, 13, 17 ve geçici maddeleri ile işlendi; yeni Ek-1 PDF'si bağlandı. OED geçiş tarihleri, tatbikatlar ve planların bir yıl içinde revizyonu YZ özetinde. 12185 sayılı tütün ÖTV kararı 4207 sayılı Kanuna ilgili mali kaynak olarak bağlandı, kanun metni değişmedi. SUT değişiklik tebliğinin 1–99 uncu maddelerindeki ana metin değişiklikleri dört alt ajan ve RG PDF s. 1–19 karşılaştırmasıyla işlendi; 100–109 uncu maddelerdeki ek hükümleri ve 22 ek (424 sayfalık resmî PDF, s. 20–424) bağlantılı. Md. 110 yürürlük ayrımları, 12 Aralık önceki düzenlemesi ve 3.3.19 eski metni korundu. MBS karşılaştırması zaman aşımı nedeniyle tekrar denenecek. 30 Aralık M1 GTİP kararı, 31 Aralık M1 bütçe ve M2 kesin hesap kanunları kapsam dışı. Bakanlık ve SGK/TİTCK resmî sayfalarında yeni kalıcı düzenleme bulunmadı; 30 Aralık M5 arşiv adresi 18.05'te yeniden denenecek.
- 2026-12-31 / RG 33477: Sağlık Hizmetleri Fiyatlandırma Komisyonu 2026/7 kararı (04.12.2026) 29 maddesi ve dört satırlık fiyat tablosuyla RG 24 numaralı PDF'nin ilk üç sayfasından doğrulanarak bağımsız kayda alındı; Ek-1 s. 4–7, Ek-2 s. 8–20 bağlantılı. Md. 29 farklı yürürlük tarihlerini belirtiyor, YZ özeti 31.12.2026 tarihli.
- 2026-12-31 / SHFK: Aynı başlık altında 2026/4, 2026/5 ve 2026/7 farklı toplantı kararları olduğundan üçü de ayrı kayıt olarak işaretlendi; yanlış yönlendirme/tekilleştirme giderildi.
- 2026-12-31 / Ana sayfa: Son düzenlemeler sıralamasında karar tarihi yerine, yayımlanma ve son değişiklik tarihlerinin en yenisi esas alınır; SHFK 04.12.2026 kararının 31.12.2026 RG yayımı ve YZ özeti ana sayfada görünür (regresyon testi eklendi).

- 2026-12-31 / OED: 2025/33102 Taşınabilir Otomatik Şok Cihazı Yönetmeliği Ek-1 tablosu MBS Word dosyasından alınarak iki sayfalık ilk yayım RG PDF görüntüsüyle karşılaştırıldı ve mevcut kayda eklendi. İki yönetmelik karşılıklı bağlandı; ASHGM 17.04.2026 duyurusu ve OED rehberi (s. 7) uygulama kaynağı olarak eklendi. İşyeri Geçici 4 süreleri ve 2025 Ek-1 kapsamı ayrı; öğrenci yoğunluğu yerleşim planlamasına ilişkin. İki Ek-1 farklı belge. Ana hükümler, hukukî değişiklik tarihleri ve YZ notları değişmedi.

- 2026-12-31 / 18.05 TSİ: RG 33477 3. ve 4. mükerrer yayımlandı. 2027/13 İSG maddeleri ithalat kontrol tebliği (7 md, 23 satır GTP tablosu) ve 2027/4, 2027/16, 2027/20 sağlık özel izni, tıbbi cihaz ve Sağlık Bakanlığı denetimli ürünlerin ithalat tebliğleri (13, 17, 14 md ve geçici hükümler; ek listelerine resmî PDF bağlantıları) kaynak PDF'lerden ayrı yeni kayıt olarak işlendi; yürürlük 01.01.2027, önceki yıllık tebliğlerin ilgası metinlerinde. 2027/3 radyoaktif maddeler ve 2027/4 tatlandırıcılar mevcut yönetmeliklere ilgili ithalat kaynakları olarak bağlandı; metin ve tarihleri değişmedi. Diğer genel gümrük, tarife, gözetim ve yıllık ürün ithalat denetim tebliğleri kapsam dışı. Üç alt ajan doğruladı. 30 Aralık M1, 31 Aralık M1/M2 daha önce raporlandı; 30 Aralık M2–M10 ve 31 Aralık M5–M10 yeniden kontrolünde 404.
- 2026-12-31 / MBS: SUT Word güncel metni elde edildi, 242 (162) RG işareti karşılaştırıldı; MBS’de bazı eski ibareler tekrarlanmış ve 4.2.70.A/B(3) bağlaçları asıl RG md.94’ten farklı, sitedeki RG'ye sadık ifadeler korundu; 3.3.19 ileri ilga (163) notu kaldı. Ek tabloların tümü bu karşılaştırmanın kapsamında değil. İşyerlerinde Acil Durumlar MBS PDF’de 33477 değişiklikleriyle eşleşir; md.13/3 teselsül dipnotu (2) eklendi. OED 2025 Ek-1 ve karşılıklı bağlantılar canlı sayfalarda doğrulandı.
- 2026-12-31 / Bakanlık ve SGK/TİTCK: SGK 31.12.2026 duyurusundaki 01.01.2027 yürürlük tarihli başvuru, aidat, işlem ve sözleşme ücretleri Usul ve Esasları 18 md, Ek-1 30 ücret satırı ve 4 banka koduyla eklendi; 2027 yıllık fiyat XLSX'i ayrı ek kaynak, 2017 tarihli önceki nüsha son konsolide olduğuna dair doğrulama olmadan tarihli kaynak. Md.16 eski 2016/457'yi 01.01.2027 ilga ediyor. TİTCK 3598 İRD-KLVZ-25 Rev.01 (yayım 31.12.2026, yürürlük 01.03.2027, ilk sürüm o tarihe kadar) ve 2414 AİK-KLVZ-04 Rev.02 (31.12.2026 yürürlük) mevcut künyeleri güncellendi, resmî PDF'ler ve ilk rehberin ayrı Ek-1'i bağlandı. SHGM Gastroenteroloji Klinik Karar Destek Algoritmaları-1 (Aralık 2026, 1431, 393 s.) künye ve resmî PDF olarak eklendi; mevzuat değildir. SGK ve TİTCK güncellemeleri iki ayrı alt ajanla doğrulandı.

- 2027-01-01 / 00.05 TSİ: Resmî Gazete resmî tarih sayfası bugün sayı yayımlanmayacağını bildiriyor. 31.12.2026/33477 5. ve 6. mükerrer gece yayımlandı; M7–M10 ve 1 Ocak M1–M10 adresleri 404. Beşinci mükerrer genel vergi, istatistik ve diğer idari düzenlemeler (7602 sivil koruma anlaşmasının onayına dair kanun) kapsam dışı. Altıncı mükerrerde Danıştay 8. Daire E.2026/5216, K.2026/6448, 04.11.2026 kararı RG PDF s.1,13–16 görüntülerinden doğrulandı: 2547 md.58/f yönetici payı alan üniversite ADSM başhekimi 58/c kapsamında ayrıca mesai içi taban ödeme alamaz; kanun yararına bozma kesinleşmiş kararın hukuki sonuçlarını kaldırmaz. 2547 sayfasında ilgili yargı kararı notu ve RG PDF bağlantısı; ana metin, değişiklik tarihi ve kayıt sayısı değiştirilmedi. İki mükerrer ve 1 Ocak yayımlanmama duyurusu kullanıcıya raporlandı.

- 2027-01-01 / 12.05 TSİ: 1 Ocak asıl RG yayımlanmama duyurusu devam ediyor; yeni mükerrer doğrulanmadı (31 Aralık M7/M9 ve 1 Ocak M3 tekrarlarında zaman aşımı, akşam yeniden kontrol edilecek). Bakanlık, HSGM, SHGM, KHGM, ASHGM, YHGM, SGGM program/plan ekleri, SGK ve TİTCK resmî sayfaları tarandı. HSGM mevzuat listesi 487 kayıt; 1218 numaralı 2027 İzleme Formu 31.12.2026’da eklenmiş. Resmî PDF’nin iki dolu sayfasındaki A–F soruları, birleştirilmiş hücreler, ceza tutarları ve merciler görsel olarak karşılaştırıldı; üçüncü sayfa boş. 2023–2026 yıllık formları ayrı korunarak 2027 formu eklendi, tarihli önceki form notları ve 4207 sayılı Kanunun uygulama kaynakları güncellendi; kanun metni değişmedi. SHGM eğitim/yenileme başvuruları kapsam dışı. TİTCK ve SGK son duyuruları önceki kontrolde işlenenlerle aynı.

- 2027-01-02 / RG 33478: Müdahaleli Olmayan Araştırmaların Kurumsal Değerlendirme Etik Kurulları Yönetmeliği (TİTCK) ilk yayım resmî HTML'sinden 18 madde ve Geçici Madde 1 ile eksiksiz aktarıldı; eki yoktur, yayımda yürürlük. KUDEK 5–15 üye, 30 iş günü karar süresi, çok merkezli araştırmada tek onay, md. 11 muafiyet kararı, geriye dönük onay yasağı ve 01.01.2028'e kadar mevcut kurulların uyumu YZ notunda. Mevcut dizinde aynı belge yok. Temerrüt faizi tebliği kapsam dışı; 1–2 Ocak M1–M10 arşiv adresleri 404. 1 Ocak 18.05 kontrolünde 31 Aralık M7–M10 ve 1 Ocak M1–M10 adreslerinin zaman aşımları çözüldü, tamamı 404; Bakanlık/SGK/TİTCK taramasında yeni düzenleme bulunmadı.
