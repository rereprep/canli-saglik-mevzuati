#!/usr/bin/env python3
"""icerik/ ve kaynak-isleme/katalog/ altındaki verilerden statik siteyi üretir.

Çıktı: _site/ (GitHub Pages ile yayımlanır)
Her tam metinli belge için HTML sayfa, .docx ve .pdf dosyası oluşturulur.

Kullanım: python araclar/site_uret.py [--hizli]   (--hizli: Word/PDF üretme)
"""
import argparse, datetime as dt, html, json, re, shutil, sys, unicodedata
from pathlib import Path
from zoneinfo import ZoneInfo

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "_site"
import hashlib as _hl
import urllib.parse as _ub
STIL_SURUM = _hl.md5((KOK / "site" / "assets" / "stil.css").read_bytes()).hexdigest()[:8]
ARA_SURUM = _hl.md5((KOK / "site" / "assets" / "ara.js").read_bytes()).hexdigest()[:8]
import time as _time
SITE_SURUM = str(int(_time.time()))
SITE_ADI = "Canlı Sağlık Mevzuatı"
SITE_URL = "https://rereprep.github.io/canli-saglik-mevzuati/"
ILETISIM = "mithat.temizer@cbu.edu.tr"


def turkiye_bugun():
    """Resmî Gazete tarihleri Türkiye saatine göredir; derleyicinin saat dilimine bağlı kalma."""
    return dt.datetime.now(ZoneInfo("Europe/Istanbul")).date()


def _yz_yukle():
    """kaynak-isleme/yz-not.json: {kimlik: {"tur": "yeni"|"ozet"|"degisiklik", "tarih": "YYYY-MM-DD", "not": "..."}}
    Son eklenen/değişen mevzuat için yapay zekâ ile yazılmış kısa özet (değişiklikte özet ve amaç)."""
    import json as _j
    yol = Path(__file__).resolve().parent.parent / "kaynak-isleme" / "yz-not.json"
    return _j.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}


YZ_NOT = _yz_yukle()
YZ_UYARI = "Yapay zekâ ile hazırlanmıştır; hata ya da eksik içerebilir. Esas olan mevzuat metnidir."


def yz_kutu(b):
    n = YZ_NOT.get(b["id"])
    if not n:
        return ""
    etiket = (f"{tarih_tr(n.get('tarih'))} değişikliğinin özeti" if n.get("tur") == "degisiklik"
              else "Düzenlemenin özeti")
    return (f'<aside class="yz-not"><p class="yz-baslik"><span class="yz-rozet" title="Yapay zekâ notu">YZ</span> {e(etiket)}</p>'
            f'<p>{e(n["not"])}</p><p class="yz-uyari">{YZ_UYARI}</p></aside>\n')

TUR_ADLARI = {
    "kanun": "Kanunlar ve Kanun Hükmünde Kararnameler",
    "cbk": "Cumhurbaşkanlığı Kararnameleri",
    "khk": "Kanun Hükmünde Kararnameler",
    "bkk": "Bakanlar Kurulu ve Cumhurbaşkanı Kararları",
    "ck": "Cumhurbaşkanı Kararları",
    "tuzuk": "Tüzükler",
    "yonetmelik": "Yönetmelikler",
    "yonerge": "Yönergeler",
    "genelge": "Genelgeler",
    "teblig": "Tebliğler",
    "protokol": "Protokoller",
    "yazi": "Resmî Yazılar ve Talimatlar",
}
# Listede/menüde birlikte gösterilen türler: KHK'ler Kanunlar bölümünde listelenir
GRUP = {"khk": "kanun", "ck": "bkk"}


def grup(t):
    return GRUP.get(t, t)


TUR_TEKIL = {
    "kanun": "Kanun", "cbk": "Cumhurbaşkanlığı Kararnamesi", "khk": "Kanun Hükmünde Kararname", "bkk": "Bakanlar Kurulu Kararı", "ck": "Cumhurbaşkanı Kararı",
    "tuzuk": "Tüzük", "yonetmelik": "Yönetmelik", "yonerge": "Yönerge", "genelge": "Genelge",
    "teblig": "Tebliğ", "protokol": "Protokol", "yazi": "Resmî Yazı",
}


# ---------------------------------------------------------------- veri okuma
def on_bilgi_ayir(metin):
    metin = unicodedata.normalize("NFC", metin)
    if not metin.startswith("---\n"):
        return {}, metin
    son = metin.find("\n---\n", 4)
    if son < 0:  # bozuk künye (kapanış çizgisi yok): yayını durdurma, künyesiz işle
        print("UYARI: künye kapanışı yok", metin[4:120].splitlines()[:1], file=sys.stderr)
        return {}, metin[4:]
    veri = {}
    for satir in metin[4:son].splitlines():
        if ":" in satir:
            k, v = satir.split(":", 1)
            v = v.strip()
            try:
                veri[k.strip()] = json.loads(v)
            except json.JSONDecodeError:  # elle/ajanla yazılmış tırnaksız değerler
                if v in ("true", "false"):
                    veri[k.strip()] = v == "true"
                else:
                    veri[k.strip()] = v.strip('"').strip("'")
    return veri, metin[son + 5:]


def belgeleri_oku():
    global _ES_DIZIN
    tam = []
    ek = {}
    elle = {}  # elle-duzeltme.json: her alanı zorla değiştirir
    for js in sorted((KOK / "kaynak-isleme" / "zenginlestirme").glob("*.json")):
        hedef = elle if js.stem == "elle-duzeltme" else ek
        for i, v in json.loads(js.read_text(encoding="utf-8")).items():
            hedef.setdefault(i, {}).update(v)
    for md in sorted((KOK / "icerik").glob("*/*.md")):
        veri, govde = on_bilgi_ayir(md.read_text(encoding="utf-8"))
        # Bozuk künyelere dayanıklılık: kimlik ve tür dosya yolundan tamamlanır
        veri.setdefault("id", md.stem)
        veri.setdefault("tur", md.parent.name)
        veri.setdefault("baslik", md.stem.replace("-", " "))
        for alan, deger in ek.get(veri["id"], {}).items():
            if deger and (not veri.get(alan) or alan in ("baslik", "konu", "etiketler")):
                veri[alan] = deger
        veri.update({a: d for a, d in elle.get(veri["id"], {}).items() if a != "gizle"})
        if veri["id"] in _kararlar()["esas"]:  # elle: bu kopyanın metni daha yeni, esas alınır
            veri["tercih"] = True
        if _kararlar()["karar"].get(veri["id"]) == "ayri":  # elle: aynı adlı başka belge
            veri["ayri"] = True
        alanlari_duzelt(veri)
        veri["govde"] = govde_temizle(govde, veri)
        # Yalnız başlık satırı kalmış (metni aktarılamamış) kayıt künye olarak gösterilir
        veri["tam_metin"] = len(re.sub(r"[\W_]+", "", veri["govde"])) >= 150
        tam.append(veri)
    belgeler = tekillestir(tam)
    # Tam metni olan (ya da tam metne birleştirilmiş) kimlikler katalogda yeniden künye olarak görünmesin
    bilinen = set(belgeler)
    sahip = {i: b for b in belgeler.values() for _, i in b.get("eski_kimlikler", [])}
    sahip.update(belgeler)
    for b in belgeler.values():
        bilinen.update(i for _, i in b.get("eski_kimlikler", []))
    # Site sahibinin isteğiyle yedek/ klasörüne taşınan belgeler katalogdan künye olarak geri gelmesin
    yedek_id, yedek_anahtar, yedek_no = set(), set(), set()
    for md in sorted((KOK / "yedek").rglob("*.md")):
        y, _ = on_bilgi_ayir(md.read_text(encoding="utf-8"))
        if not y.get("baslik"):
            continue
        y.setdefault("id", md.stem)
        yedek_id.add(y["id"])
        yedek_anahtar.add(baslik_anahtari(y))
        if y.get("tur") in ("kanun", "khk") and y.get("sayi"):
            yedek_no.add((y["tur"], str(y["sayi"])))
    for js in sorted((KOK / "kaynak-isleme" / "katalog").glob("*.json")):
        for k in json.loads(js.read_text(encoding="utf-8")):
            if k.get("tur") not in TUR_ADLARI or not k.get("baslik"):
                continue
            k["baslik"] = unicodedata.normalize("NFC", " ".join(k["baslik"].split()))
            k["etiketler"] = [t.replace("-", " ") for t in k.get("etiketler", []) if t]
            if not k.get("id"):
                k["id"] = "k-" + sade(k["baslik"]).replace(" ", "-")[:90]
            if k["id"] in bilinen or elle.get(k["id"], {}).get("gizle"):
                continue
            esi = sahip.get(elle.get(k["id"], {}).get("esi", ""))
            if esi:  # elle belirlenmiş: bu künye, tam metni olan başka bir kaydın kopyası
                esi.setdefault("eski_kimlikler", []).append((k["tur"], k["id"]))
                for alan in ("tarih", "sayi", "rg_tarih", "rg_sayi", "birim", "konu"):
                    if k.get(alan) and not esi.get(alan):
                        esi[alan] = k[alan]
                continue
            for alan, deger in ek.get(k["id"], {}).items():
                if deger and (not k.get(alan) or alan in ("baslik", "konu", "etiketler")):
                    k[alan] = deger
            k.update({a: d for a, d in elle.get(k["id"], {}).items() if a != "gizle"})
            alanlari_duzelt(k)
            # Tam metni olan belgeyle aynıysa yalnızca eksik alanları tamamla
            es = None if k.get("ayri") else esini_bul(belgeler, k)  # ayri: aynı numaralı başka belge
            if es:
                for alan in ("kaynak_url", "rg_tarih", "rg_sayi", "degisiklikler", "tarih", "sayi", "birim", "konu"):
                    if k.get(alan) and not es.get(alan):
                        es[alan] = k[alan]
                if k.get("kaynak") and k["kaynak"] != es.get("kaynak") and k["kaynak"] not in es.get("diger_kaynaklar", []):
                    es.setdefault("diger_kaynaklar", []).append(k["kaynak"])
                if k.get("durum") and k["durum"] != "yürürlükte":
                    es["durum"] = k["durum"]
                continue
            if (k["id"] in yedek_id or baslik_anahtari(k) in yedek_anahtar
                    or (k.get("tur") in ("kanun", "khk") and (k["tur"], str(k.get("sayi", ""))) in yedek_no)):
                continue
            k["tam_metin"] = False
            k.setdefault("durum", "yürürlükte")
            belgeler.setdefault(k["id"], k)
            _ES_DIZIN = None
    sonuc = ciftleri_birlestir(belgeler)
    _YON_DEGISTIREN.clear()
    takma = {eski: b["id"] for b in sonuc.values() for _, eski in b.get("eski_kimlikler", [])}
    for b in sonuc.values():  # yönergeyi/genelgeyi değiştirenler: değişiklik tablosunda bağlantı için
        for d in b.get("degistirdigi") or []:
            if d.get("id"):
                _YON_DEGISTIREN.setdefault(takma.get(d["id"], d["id"]), []).append(b)
    for b in sonuc.values():
        b["baslik"] = ad_temizle(b)
        degisiklik_listesi_ekle(b)
        son_degisiklik_bul(b)
    yururluk_denetimi(sonuc)
    _KIMLIK.clear()
    _BELGE.clear()
    for b in sonuc.values():
        _KIMLIK[b["id"]] = (b["tur"], b["id"])
        _BELGE[b["id"]] = b
        for _, eski in b.get("eski_kimlikler", []):
            _KIMLIK.setdefault(eski, (b["tur"], b["id"]))
    mulga_son_degisiklik(sonuc)
    kitap = KOK / "kaynak-isleme" / "kitap-2026-ikinci-guncelleme.json"
    if kitap.exists():  # SB Yönergeler ve Genelgeler Kitabı 2026 İkinci Güncelleme: ek kaynak (PDF sayfası)
        for kimlik, sayfa in json.loads(kitap.read_text(encoding="utf-8")).items():
            h = _BELGE.get(_KIMLIK.get(kimlik, (0, kimlik))[1])
            ad = f"{KITAP_2026_2} (PDF s. {sayfa})"
            if h and not any(str(x).startswith(KITAP_2026_2) for x in [h.get("kaynak")] + h.get("diger_kaynaklar", [])):
                h.setdefault("diger_kaynaklar", []).append(ad)
    return sonuc


KITAP_2026_2 = "Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı 2026 (İkinci Güncelleme)"
KITAP_2026_2_URL = "https://dosyamerkez.saglik.gov.tr/Eklenti/55445/0/saglik-bakanligi-yonergeler-ve-genelgeler-kitabi---2026-ikinci-guncellemepdf.pdf"


def mulga_son_degisiklik(belgeler):
    """Yürürlükten kaldırılmış kaydın son değişikliği, onu kaldıran mevzuatın (yayım) tarihidir."""
    for b in belgeler.values():
        k = b.get("kaldiran") or b.get("yerine")
        if k and k in _KIMLIK:
            h = _BELGE.get(_KIMLIK[k][1]) or {}
            t = h.get("rg_tarih") or h.get("tarih") or ""
        elif mulga(b):  # kaldıran sitede yok: künye notundaki kaldırma tarihi (RG tarihi öncelikli)
            yazi = " ".join(str(b.get(a) or "") for a in ("konu_ek", "konu", "not"))
            if "yürürlükten kaldır" not in yazi:
                continue
            bul = (re.findall(r"(\d{1,2})/(\d{1,2})/(\d{4}) tarihli ve \d+ (?:mükerrer )?sayılı Resm[iî] Gazete", yazi)
                   or re.findall(r"(\d{1,2})[./](\d{1,2})[./](\d{4}) tarihli", yazi))
            if not bul:
                continue
            t = max(f"{y}-{int(a):02d}-{int(g):02d}" for g, a, y in bul)  # kendi yayım tarihi de geçebilir
        else:
            continue
        if re.fullmatch(r"\d{4}(-\d{2}-\d{2})?", t) and t > (b.get("rg_tarih") or b.get("tarih") or "0"):
            b["son_degisiklik"] = t


_KALDIRMA = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4}) tarihli ve (\d{4,5}) (?:mükerrer |\d\.? ?mükerrer )?sayılı Resm[iî] Gazete[’']?\s?[dt]e yayımlanan ([^.;]{5,400}?)(?=,? ?(?:\d{1,2}/\d{1,2}/\d{4} tarihli)|yürürlükten kaldırılmıştır)")


def ileri_yururluk(b, bugun=None):
    """Açıkça belirtilen, henüz gelmemiş yürürlük tarihi."""
    tarih = b.get("yururluk_tarihi")
    if not tarih:
        return False
    try:
        return dt.date.fromisoformat(tarih) > (bugun or turkiye_bugun())
    except (TypeError, ValueError):
        return False


def yururluk_denetimi(belgeler):
    """Bir düzenlemenin metnindeki "… tarihli ve … sayılı Resmî Gazete'de yayımlanan X yürürlükten kaldırılmıştır"
    hükmü sitedeki bir kaydı gösteriyorsa o kayıt kendiliğinden mülga sayılır ve kaldıran düzenlemeye bağlanır."""
    dizin = {}
    for b in belgeler.values():
        if b.get("rg_sayi") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", b.get("rg_tarih") or ""):
            dizin.setdefault((b["rg_tarih"], re.sub(r"\D.*", "", b["rg_sayi"])), []).append(b)
    bugun = turkiye_bugun()
    for b in belgeler.values():
        govde = b.get("govde") or ""
        if "yürürlükten kaldırılmıştır" not in govde or b.get("tur") not in ("yonetmelik", "teblig", "tuzuk", "kanun", "khk", "cbk", "bkk", "ck"):
            continue
        for m in re.finditer("yürürlükten kaldırılmıştır", govde):
            bas = max(govde.rfind("\n", 0, m.start()) + 1, m.start() - 1500)
            cumle = govde[bas:m.end()]
            if re.search(r"madde|fıkra|bent|ibare|cümle|hüküm", cumle[-260:].split("yayımlanan")[-1]):
                continue  # yalnız bir maddenin/ibarenin kaldırılması
            for g, a, y, sayi, ad in _KALDIRMA.findall(cumle):
                for hedef in dizin.get((f"{y}-{int(a):02d}-{int(g):02d}", sayi), []):
                    if hedef is b or hedef.get("kaldiran") or mulga(hedef):
                        continue
                    k1 = {w[:6] for w in sade(hedef["baslik"]).split() if len(w) > 3}
                    k2 = {w[:6] for w in sade(ad).split() if len(w) > 3}
                    tam_ad = re.search(r"(Yönetmeli[kğ]i?|Tebliğ[iî]?|Tüzü[kğ]ü?|Nizamname(si)?|Talimatname(si)?|Kararı?|Kanunu?|Esasları?|Yönerge(si)?)(\s*\([^)]*\))?\s*(ile|ve)?\s*$", ad)
                    if k1 and tam_ad and len(k1 & k2) / len(k1) >= 0.7:
                        if ileri_yururluk(b, bugun):
                            hedef["kaldiracak"] = b["id"]
                            continue
                        hedef.pop("kaldiracak", None)
                        hedef["durum"] = "yürürlükten kaldırıldı"
                        hedef["kaldiran"] = b["id"]
                        hedef.setdefault("konu_ek", f"{tarih_tr(b.get('rg_tarih'))} tarihli ve {b.get('rg_sayi')} sayılı Resmî Gazete’de yayımlanan {b['baslik']} ile yürürlükten kaldırılmıştır.")
                        print(f"  mülga: {hedef['baslik'][:60]} ({hedef['rg_tarih']}) <- {b['baslik'][:50]}")


_BELGE = {}
_KIMLIK = {}  # her (güncel ya da eski) kimlik -> sayfası olan (tür, kimlik)


# ---------------------------------------------------------------- dayanak
def _json_yukle(ad):
    yol = Path(__file__).resolve().parent.parent / "kaynak-isleme" / ad
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}


# Açıkça yürürlükten kaldırılmamış, ama dayandığı kanun ya da yönetmelik kaldırılmış düzenlemeler (elle doğrulanır)
DAYANAK_KALDIRILDI = _json_yukle("dayanak-kaldirildi.json")
_DAY_GERI = {}   # dayanak kaydı -> ona dayanan kayıtlar
_DAY_HTML = {}   # kayıt -> künyedeki "Dayanak" satırının HTML'i
_DAY_BASLIK = re.compile(r"^\W*Dayanak(?:lar)?\W*$", re.M)
_DAY_CUMLE = re.compile(r"[^.]{0,700}?(?:dayanılarak|dayanarak|istinaden)[^.]{0,400}?(?:hazırlanmıştır|çıkarılmıştır|düzenlenmiştir|yürürlüğe konulmuştur|hazırlanmış|belirlenmiştir)\.", re.S)
_DAY_RG = re.compile(r"(\d{1,2})\s*[./]\s*(\d{1,2})\s*[./]\s*(\d{4})\s*tarih(?:li)?\s*(?:ve|,)?\s*(\d{4,5})\s*sayılı\s*Resm[iî]\s*Gazete\S*\s*(?:yayımlan\w*\s*)?(?:yürürlüğe giren\s*)?")
_DAY_NO = re.compile(r"(?<![\d/.])(\d{1,4})\s*(?:sayılı|numaralı|nolu|No\.?lu)\s+((?:[^.;:()\d]{0,180}?)(?:Kanun Hükmünde Kararname|Cumhurbaşkanlığı Kararname|Kanun|KHK)\w*)", re.I)
_DAY_AD = re.compile(r"[^.;()]{3,200}?(?:Yönetmeli|Tebliğ|Tüzü|Kararname|Yönerge|Esaslar)\w*")


def _dayanak_metni(b):
    if b["tur"] not in ("yonetmelik", "teblig", "yonerge", "tuzuk", "cbk", "ck", "bkk"):
        return ""
    g = b.get("govde") or ""
    m = _DAY_BASLIK.search(g[:20000])
    if m:
        parca = g[m.end():m.end() + 1500]
        parca = re.split(r"\n\s*\n\s*(?:#+\s*|\*\*)?[A-ZÇĞİÖŞÜ][^\n.]{0,70}(?:\*\*)?\s*\n", parca)[0]
        parca = re.split(r"\n\s*(?:\*\*)?\s*(?:MADDE|Madde)\s*\d+", "\n" + parca.strip())
        parca = next((x for x in parca if x.strip()), "")
    else:
        m = _DAY_CUMLE.search(g[:8000])
        if not m:
            return ""
        parca = m.group(0)
    t = re.sub(r"<[^>]+>|\*\*|#+ ", " ", parca)
    t = re.sub(r"^\s*[-–—.:]?\s*(?:\(\d+\)\s*)?", "", t)
    t = re.sub(r"\[\d+\]", "", re.sub(r"\s+", " ", t)).strip()
    for _ in range(3):
        t = re.sub(r"^(?:Hukuk[iî]\s+|Yasal\s+)?Dayanak\w*\s*[:.]?\s*", "", t, flags=re.I)
        t = re.sub(r"^(?:MADDE|Madde)\s*\d+\s*[-–—.:]?\s*", "", t)
        t = re.sub(r"^(?:\([^()]{0,90}\)\s*)+", "", t).strip()
    if not re.search(r"sayılı|numaralı|Kanun|Kararname|Resm", t) or len(t) < 25:
        return ""
    if not re.search(r"dayan|istinaden|göre hazırlan|çerçevesinde hazırlan", t):
        return ""
    return t[:900]


def _dayanak_indeksi():
    no, rg, ad = {}, {}, {}
    for b in sorted(_BELGE.values(), key=lambda x: mulga(x)):  # yürürlükteki kayıt önce gelsin
        if b["tur"] in ("kanun", "khk", "cbk") and b.get("sayi"):
            no.setdefault((b["tur"], str(b["sayi"]).strip()), b["id"])
        if b.get("rg_tarih") and b.get("rg_sayi"):
            rg.setdefault((b["rg_tarih"], str(b["rg_sayi"]).strip()), []).append(b)
        if b["tur"] in ("yonetmelik", "tuzuk", "teblig", "yonerge", "bkk", "ck") and not degistiren_yonerge(b):
            ad.setdefault(sade(b["baslik"]), []).append(b)
    tek = {}
    for k, xs in ad.items():  # aynı adlı birden çok kayıt: yalnız tek yürürlükteki kayda bağla, belirsizse bağlama
        gecerli = [x for x in xs if not mulga(x)]
        if len(gecerli) == 1 or (not gecerli and len(xs) == 1):
            tek[k] = (gecerli or xs)[0]["id"]
    no["_ad"] = tek
    return no, rg


# "1/8/1998 tarihli ve 23420 sayılı Hasta Hakları Yönetmeliği" gibi (Resmî Gazete kelimesi geçmeyen) atıflar
_DAY_RG2 = re.compile(r"(\d{1,2})\s*[./]\s*(\d{1,2})\s*[./]\s*(\d{4})\s*tarih(?:li)?\s*(?:ve|,)?\s*(\d{4,5})\s*sayılı\s+(?!Resm)(?=[^.;()\d]{3,200}?(?:Yönetmeli|Tebliğ|Tüzü))")
_DAY_ADLI = re.compile(r"((?:(?:[A-ZÇĞİÖŞÜ0-9][\wçğıöşüâîû'’/()-]*|ve|ile|veya|için|ait|dair|ilişkin|olan|ilgili|hakkında)\s+){1,16})(Yönetmeli|Tüzü|Tebliğ|Yönerge|Esaslar)\w*")
_DAY_KOK = {"Yönetmeli": ("Yönetmelik", "Yönetmeliği"), "Tüzü": ("Tüzük", "Tüzüğü"), "Tebliğ": ("Tebliğ", "Tebliği"), "Yönerge": ("Yönerge", "Yönergesi"), "Esaslar": ("Esaslar", "Esasları")}


def _dayanak_bagla(t, no, rg, kendi):
    """Metindeki kanun / kararname / yönetmelik atıflarını sitedeki kayıtlara bağlar: [(metin, kimlik|None)]."""
    araliklar = []
    for m in _DAY_RG.finditer(t):
        iso = f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
        aday = rg.get((iso, m[4]), [])
        ad = _DAY_AD.match(t, m.end())
        son = ad.end() if ad else m.end()
        hedef = None
        if aday:
            adsade = sade(t[m.end():son])
            hedef = next((x["id"] for x in aday if sade(x["baslik"])[:40] and sade(x["baslik"])[:40] in adsade), None)
            if not hedef and len(aday) == 1:
                hedef = aday[0]["id"]
        if hedef:  # eşleşmezse ad ile bağlama denensin
            araliklar.append((m.start(), son, hedef))
    for m in _DAY_RG2.finditer(t):
        if any(a <= m.start() < s for a, s, _ in araliklar):
            continue
        iso = f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
        aday = rg.get((iso, m[4]), [])
        ad = _DAY_AD.match(t, m.end())
        son = ad.end() if ad else m.end()
        hedef = None
        if aday:
            adsade = sade(t[m.end():son])
            hedef = next((x["id"] for x in aday if sade(x["baslik"])[:40] and sade(x["baslik"])[:40] in adsade), None)
            if not hedef and len(aday) == 1:
                hedef = aday[0]["id"]
        if hedef:
            araliklar.append((m.start(), son, hedef))
    for m in _DAY_NO.finditer(t):
        if any(a <= m.start() < s for a, s, _ in araliklar):
            continue
        ad = m[2].lower()
        turler = ("cbk",) if "cumhurbaşkanlığı" in ad else ("khk", "kanun") if ("hükmünde" in ad or "khk" in ad) else ("kanun", "khk")
        hedef = next((no[(x, m[1])] for x in turler if (x, m[1]) in no), None)
        araliklar.append((m.start(), m.end(), hedef))
    adlar = no.get("_ad", {})
    for m in _DAY_ADLI.finditer(t):
        kelimeler = m[1].split()
        bulundu = None
        for i in range(len(kelimeler) - 1):  # en uzun eşleşmeden kısaya
            on = " ".join(kelimeler[i:])
            for kok in _DAY_KOK[m[2]]:
                h = adlar.get(sade(on + " " + kok))
                if h:
                    bulundu = (m.start(1) + len(" ".join(kelimeler[:i])) + (1 if i else 0), h)
                    break
            if bulundu:
                break
        if bulundu and not any(a < m.end() and bulundu[0] < s for a, s, _ in araliklar):
            araliklar.append((bulundu[0], m.end(), bulundu[1]))
    araliklar.sort()
    parcalar, i = [], 0
    for a, s, h in araliklar:
        if a < i:
            continue
        parcalar.append((t[i:a], None))
        parcalar.append((t[a:s], h if h != kendi else None))
        i = s
    parcalar.append((t[i:], None))
    return [p for p in parcalar if p[0]]


def dayanaklari_hazirla(belgeler):
    no, rg = _dayanak_indeksi()
    kok = "../../"

    def bag(metin, h):
        if not h or h not in _KIMLIK:
            return e(metin)
        tur_, k2 = _KIMLIK[h]
        ek = ' <span class="rozet mulga">mülga</span>' if mulga(_BELGE.get(k2, {})) else ""
        return f'<a href="{kok}mevzuat/{e(tur_)}/{e(k2)}.html">{e(metin)}</a>{ek}'

    for b in belgeler.values():
        elle = DAYANAK_KALDIRILDI.get(b["id"])
        if elle:
            h = elle.get("dayanak_id")
            rozet = elle.get("rozet", "mülga")
            html = bag(elle["dayanak"], h) + ("" if rozet == "mülga" and h and h in _KIMLIK and mulga(_BELGE.get(_KIMLIK[h][1], {})) else f' <span class="rozet mulga">{e(rozet)}</span>')
            hedefler = [h] if h else []
        else:
            t = _dayanak_metni(b)
            if not t:
                continue
            parcalar = _dayanak_bagla(t, no, rg, b["id"])
            html = "".join(bag(x, h) for x, h in parcalar)
            hedefler = [h for _, h in parcalar if h]
        _DAY_HTML[b["id"]] = html
        for h in dict.fromkeys(hedefler):
            if h in _KIMLIK:
                _DAY_GERI.setdefault(_KIMLIK[h][1], []).append(b["id"])


def dayanak_kaldirildi(b):
    return DAYANAK_KALDIRILDI.get(b["id"]) if not mulga(b) else None


_DEG_AD = re.compile(r"Değişiklik Yapılmas|Yönergede(?:ki)? Değişiklik|Değişikliği(?: Yönergesi)?$|Esaslarda Değişiklik", re.I)


def degistiren_yonerge(b):
    """Başka bir yönergeyi değiştiren yönerge: ana listede ayrı mevzuat olarak gösterilmez,
    değiştirdiği yönergenin değişiklik tablosundan erişilir."""
    return (b.get("tur") in ("yonerge", "genelge") and bool(_DEG_AD.search(b.get("baslik", "")))
            and any(d.get("id") in _KIMLIK for d in b.get("degistirdigi") or []))


def dizin_disinda(b):
    """Bağlantıyla erişilebilen ancak ana listelerde gösterilmeyen belge."""
    return bool(b.get("dizin_disi")) or degistiren_yonerge(b)


SD_TURLERI = {"kanun", "khk", "cbk", "bkk", "ck", "tuzuk", "yonetmelik", "teblig", "yonerge", "genelge"}

# Yönergelerdeki değişiklik notları Resmî Gazete'ye değil Bakan/Makam onayına dayanır; yazımları çok çeşitlidir:
# "(Değişik 18/11/2022 tarihli ve E-43252159-020-2915)", "(Değişiklik: 28.02.2020/1234)",
# "(Ek: Makam Onayı 31.07.2026 - E-11045126-010.04-323375018)", "(Mülga ibare 24/03/2023 tarihli ve E-…)".
_YON_NOT = re.compile(r"\((De[gğb][iı][sşș]i?k(?:lik)?|Ek|Mülga|İptal)\b([^()]{0,160}?)\)")
_YON_TARIH = re.compile(r"(?<![\d/.])(\d{1,2})\s*[./]\s*(\d{1,2})\s*[./]\s*((?:19|20)\d{2})(?![\d])")
_YON_DEGISTIREN = {}


def _yonerge_notu(n):
    """Bir değişiklik notundan (onay tarihi ISO, onay sayısı) çıkarır; tarih yoksa None."""
    ic = n[2].replace("€", "E")
    t = _YON_TARIH.search(ic)
    if not t:
        return None
    g, a, y = int(t[1]), int(t[2]), t[3]
    if not (1 <= a <= 12 and 1 <= g <= 31):
        return None
    kalan, once = ic[t.end():], ic[:t.start()]
    dk = re.search(r"E\.\s*\d{4}/\d+\s*[-–,;]?\s*K\.\s*\d{4}/\d+", ic)
    if "Danıştay" in ic and dk:  # yargı kararıyla iptal
        return f"{y}-{a:02d}-{g:02d}", "Danıştay " + re.sub(r"\s+", " ", dk[0])
    m = re.search(r"E\s*-\s*\d[\d.\-\s]*\d", kalan) or re.search(r"E\s*-\s*\d[\d.\-\s]*\d", once)
    if m:
        sayi = re.sub(r"\s+", "", m[0])
    else:
        m = (re.match(r"\s*[-/]\s*(\d[\d/]*)", kalan) or re.search(r"(?:ve|tarih)\s+(\d[\d/]*)\s+sayı", kalan)
             or re.search(r"(\d{3,})", kalan))
        sayi = m[1] if m else ""
    return f"{y}-{a:02d}-{g:02d}", sayi


def _yonerge_listesi(b):
    """Yönerge metnindeki değişiklik notlarından onay tarihi/sayısı ve değişen maddeler tablosu."""
    gruplar, madde = {}, ""
    bekleyen = []  # madde başlığındaki (#### …) notlar bir sonraki maddeye aittir
    sayac = {}  # (tarih, sayı) görülme sayısı: OCR'da yanlış okunmuş tarihleri birleştirmek için

    def ekle(tarih, sayi, md):
        sayac[(tarih, sayi)] = sayac.get((tarih, sayi), 0) + 1
        g = gruplar.setdefault(tarih, {"sayi": "", "maddeler": []})
        if len(sayi) > len(g["sayi"]):
            g["sayi"] = sayi
        if md and md not in g["maddeler"]:
            g["maddeler"].append(md)
    for satir in (b.get("govde") or "").split("\n"):
        # "(20/10/2020/4959 Yürürlük: 20/10/2020)" biçimindeki onay notları
        satir = re.sub(r"\((\d{1,2}/\d{1,2}/\d{4})/(\d+)\s+Yürürlük:[^)]*\)", r"(Değişik: \1 tarihli ve \2 sayılı)", satir)
        m = re.match(r"^\W*(GEÇİCİ MADDE|Geçici Madde|EK MADDE|Ek Madde|MADDE|Madde)\s*[-–]?\s*(\d+[/A-Za-z]*)", satir)
        if m:
            on = m[1].lower()
            madde = ("Geçici Madde " if on.startswith("geçici") else "Ek Madde " if on.startswith("ek") else "") + m[2]
            for tarih, sayi in bekleyen:
                ekle(tarih, sayi, madde)
            bekleyen = []
        ek_bas = re.match(r"^#{1,4}\s*(?:EK|Ek)\s*[-–]?\s*(\d+)", satir.strip())
        if ek_bas:
            madde = f"Ek-{ek_bas[1]}"
        baslik_satiri = satir.lstrip().startswith("#") and not m
        for n in _YON_NOT.finditer(satir):
            not_ = _yonerge_notu(n)
            if not not_:
                continue
            tarih, sayi = not_
            if tarih <= (b.get("tarih") or "0"):
                continue
            # Aynı onay farklı satırlarda sayı eksik/OCR'lı yazılmış olabilir: tarih anahtar, en uzun sayı korunur
            if baslik_satiri:
                bekleyen.append((tarih, sayi))
            else:
                ekle(tarih, sayi, madde)
    for tarih, sayi in bekleyen:
        ekle(tarih, sayi, "")
    degistirenler = _YON_DEGISTIREN.get(b["id"], [])
    if not gruplar and not degistirenler:
        return None
    for d in degistirenler:  # metinde notu olmayan, sitede kayıtlı değiştiren yönergeler
        if d.get("tarih") and d["tarih"] not in gruplar and d["tarih"] > (b.get("tarih") or "0"):
            ac = next((x.get("aciklama") for x in d.get("degistirdigi") or [] if x.get("aciklama")), "")
            gruplar[d["tarih"]] = {"sayi": d.get("sayi") or "", "maddeler": [ac] if ac else []}
    # Aynı uzun onay sayısı birden çok tarihle geçiyorsa (OCR hatası) en sık geçen tarihte topla
    tarihleri = {}
    for (t, s), n in sayac.items():
        if len(re.sub(r"\D", "", s)) >= 8:
            tarihleri.setdefault(re.sub(r"\D", "", s)[-9:], {}).setdefault(t, 0)
            tarihleri[re.sub(r"\D", "", s)[-9:]][t] += n
    for es in tarihleri.values():
        if len(es) > 1:
            asil = max(es, key=lambda t: (es[t], t))
            for t in es:
                if t != asil and t in gruplar:
                    g = gruplar.pop(t)
                    hedef = gruplar.setdefault(asil, {"sayi": g["sayi"], "maddeler": []})
                    hedef["maddeler"] += [m for m in g["maddeler"] if m not in hedef["maddeler"]]
    degistirenler = _YON_DEGISTIREN.get(b["id"], [])

    def sayi_hucre(tarih, sayi):
        for d in degistirenler:
            if d.get("tarih") == tarih or (sayi and no_sade(d.get("sayi")) == no_sade(sayi)):
                return f"[{_hucre(sayi or d.get('sayi') or 'değişiklik yönergesi')}](../{d['tur']}/{d['id']}.html)"
        return _hucre(sayi) or "–"
    satirlar = [["Onay tarihi", "Onay sayısı", "Değişen maddeler"]]
    if b.get("tarih"):
        satirlar.append([tarih_tr(b["tarih"]), _hucre(b.get("sayi") or "") or "–", "İlk onay"])
    for tarih, g in sorted(gruplar.items()):
        satirlar.append([tarih_tr(tarih), sayi_hucre(tarih, g["sayi"]), ", ".join(sorted(g["maddeler"], key=_madde_sirasi)) or "–"])
    return satirlar


def son_degisiklik_bul(b):
    """Kanun/KHK/CBK/BKK/tüzük/yönetmelik/tebliğ için son değişikliğin tarihi: sayfa sonundaki değişiklik listesindeki
    ve metindeki (Değişik/Ek/Mülga: … RG-g/a/yyyy) notlarındaki en yeni tarih; değişiklik yoksa mevzuatın tarihi."""
    if b.get("tur") not in SD_TURLERI:
        return
    elle_sd = b.get("son_degisiklik") or ""  # elle-duzeltme.json ile verilmiş olabilir
    taban = b.get("tarih") or b.get("rg_tarih") or ""
    bugun = turkiye_bugun().isoformat()
    tarihler = []
    govde = b.get("govde") or ""
    i = govde.find("## DEĞİŞİKLİK LİSTESİ")
    if i >= 0:
        for g, a, y in re.findall(r"(?<![\d/.])(\d{1,2})[./](\d{1,2})[./](\d{4})(?![\d/.])", govde[i:]):
            tarihler.append(f"{y}-{int(a):02d}-{int(g):02d}")
    # Metindeki "... Yayımlandığı Resmî Gazete" tablosu (özellikle tebliğlerde) da taranır
    for m in ([] if b["tur"] == "genelge" else re.finditer(r"Yayımlandığı\s+Resm[iî]\s+Gazete", govde)):
        for ln in govde[m.start():].split("\n")[:60]:
            if ln.strip().startswith("|"):
                for g, a, y in re.findall(r"(?<![\d/.])(\d{1,2})[./](\d{1,2})[./](\d{4})(?![\d/.])", ln):
                    tarihler.append(f"{y}-{int(a):02d}-{int(g):02d}")
    for n in ([] if b["tur"] == "genelge" else _NOT.finditer(govde)):
        if re.search(r"Değişik|Ek|Mülga|İptal|Yürürlükten|Kaldırıl", n[1]):
            tarihler.append(f"{n[5]}-{int(n[4]):02d}-{int(n[3]):02d}")
    tarihler += [d["tarih"] for d in _YON_DEGISTIREN.get(b.get("id"), []) if re.fullmatch(r"\d{4}(-\d{2}-\d{2})?", d.get("tarih") or "")]
    # Bakan Oluru ile yapılan değişiklik notları: "(Değişik: 4/11/2026 tarihli ve … sayılı Bakan Oluru)"
    for g, a, y in re.findall(r"\((?:Değişik|Ek|Mülga)[^():]{0,20}:\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*tarihli[^()]{0,120}Olur", govde):
        tarihler.append(f"{y}-{int(a):02d}-{int(g):02d}")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", elle_sd):
        tarihler.append(elle_sd)
    tarihler = [x for x in tarihler if "1900" <= x <= bugun and x > (b.get("rg_tarih") or taban or "0")]
    b["son_degisiklik"] = max(tarihler) if tarihler else taban


_EIMZA = re.compile(
    r"Bu belge,?\s*(?:5070 sayılı .{0,60}?)?güvenli elektronik imza ile imzalanmıştır\.?"
    r"(?:\s*(?:Evrakın )?[Ee]lektronik imzalı suretine [^\n]{0,260}?(?:erişebilirsiniz|ulaşabilirsiniz)\.?)?")
_EIMZA_SATIR = re.compile(r"(?m)^(?:Evrakın )?[Ee]lektronik imzalı suretine [^\n]{0,260}$|^Belge [Dd]oğrulama (?:[Kk]odu|[Aa]dresi)\s*:[^\n]{0,300}$")
_PUA = "[\ue000-\uf8ff]"


def govde_temizle(govde, veri):
    """Aktarım artıkları: görünmez tire, PDF madde imi karakterleri, e-imza altbilgileri, sayfa numaraları,
    paragrafa yapışmış başlıklar ve mevzuat.gov.tr'nin çalışmayan 'tıklayınız' bağlantıları."""
    g = govde.replace("\xad", "")
    g = re.sub(r"(?:\(cid:\d+\)\s*)+", "", g)
    g = re.sub(r"(?m)^(?!\|)(.*?)$", lambda m: re.sub(r"[-_]{10,}", " ", m[1]) if re.search(r"[-_]{10,}", m[1]) and not re.fullmatch(r"\s*[-_]+\s*", m[1]) else m[1], g)
    g = re.sub(_PUA + r"[ \t]*\n+[ \t]*(?=\S)", "• ", g)   # tek başına satıra düşmüş madde imi
    g = re.sub(r"(?m)^([ \t]*)" + _PUA + r"[ \t]*", r"\1• ", g)
    g = re.sub(_PUA, "•", g)
    if "resmi-yazismalar" not in veri.get("id", ""):  # o yönetmelikte bu ifadeler örnek belge içeriğidir
        g = _EIMZA_SATIR.sub("", _EIMZA.sub("", g))
    # "3 / 48" biçiminde tek başına kalmış sayfa numaraları (aynı toplamla en az üç kez geçiyorsa)
    sayfalar = re.findall(r"(?m)^[ \t]*\d{1,3}[ \t]*/[ \t]*(\d{1,3})[ \t]*$", g)
    for toplam in {s for s in sayfalar if sayfalar.count(s) >= 3}:
        g = re.sub(r"(?m)^[ \t]*\d{1,3}[ \t]*/[ \t]*" + toplam + r"[ \t]*$", "", g)
    # Başlık satırı kendi bloğunda olmalı
    g = re.sub(r"(?m)([^\n])\n(#{2,4} \S)", r"\1\n\n\2", g)
    g = re.sub(r"(?m)^(#{2,4} [^\n]+)\n(?=[^\n#])", r"\1\n\n", g)
    url = veri.get("kaynak_url") or ""
    if "mevzuat.gov.tr" in url:
        g = re.sub(r"(?<!\[)\btıklayınız\b(?!\])", f"[tıklayınız]({url})", g)
    g = re.sub(r"\n{3,}", "\n\n", g)
    # Altı boş kalan "Dipnotlar" başlığı
    g = re.sub(r"(?:\n---)?\n+\**Dipnotlar\**\s*$", "\n", g.rstrip() + "\n")
    return g


# ---------------------------------------------------------------- değişiklik listesi
# Kanun/KHK/CBK/tüzük/yönetmelik sayfalarının sonuna değişiklik listesi tablosu eklenir:
# mevzuat.gov.tr'deki resmî liste varsa o (kaynak-isleme/mevzuat-gov/degisiklik-listeleri.json),
# yoksa metindeki "(Değişik: …)", "(Ek: RG-…)" notlarından derlenen liste.
_DL = None
_LISTE_TURLER = ("kanun", "khk", "cbk", "bkk", "ck", "tuzuk", "yonetmelik", "teblig")
_NOT = re.compile(r"\(([^()]{0,70}?)\s*:\s*(RG\s*[-–]\s*)?(\d{1,2})\s*/\s*(\d{1,2})\s*/\s*(\d{4})\s*[-–]\s*([^()]{1,80}?)\)")
_GOVDE_LISTE = re.compile(r"(?im)^[^\n]*(?:GÖSTERİR\s+(?:LİSTE|TABLO|CETVEL)|YÜRÜRLÜĞE\s+GİRİŞ\s+TARİH(?:LERİNİ|İNİ))[^\n]*$")


def _hucre(s):
    return " ".join(str(s).replace("|", "/").split())


def _md_tablo(satirlar):
    n = max(len(r) for r in satirlar)
    return "\n".join("| " + " | ".join(_hucre(h) for h in (r + [""] * (n - len(r)))) + " |" for r in satirlar)


def _govdeden_liste(b):
    """Metindeki değişiklik notlarından (değiştiren, tarih) -> maddeler listesi."""
    yon = b["tur"] in ("yonetmelik", "tuzuk", "teblig")
    gruplar, madde = {}, ""
    # SUT gibi "2.4.4 - …" biçiminde bölümlenmiş tebliğlerde madde yerine bölüm numarası yazılır
    bolumlu = b["tur"] == "teblig" and len(re.findall(r"(?m)^\*\*\d+\.\d+", b["govde"])) > 50
    for satir in b["govde"].split("\n"):
        if bolumlu and (bm := re.match(r"^\*\*(\d+(?:\.\d+){1,2})(?![\d])", satir)):
            madde = bm[1]
        m = None if bolumlu else re.match(r"^\W*(GEÇİCİ MADDE|Geçici Madde|EK MADDE|Ek Madde|MADDE|Madde)\s*[-–]?\s*(\d+[/A-Za-z]*)", satir)
        if m:
            on = m[1].lower()
            madde = ("Geçici Madde " if on.startswith("geçici") else "Ek Madde " if on.startswith("ek") else "") + m[2]
        for n in _NOT.finditer(satir):
            if not re.search(r"Değişik|Ek|Mülga|İptal|Yürürlükten|Kaldırıl", n[1]):
                continue
            g, d, a, y = n[6], int(n[3]), int(n[4]), n[5]
            karar = re.search(r"\b(CK|CBK)\s*[-/]\s*(\d+)", g)
            if karar:
                kim = karar[1] + "/" + karar[2]
            elif re.search(r"KHK\s*[-/]\s*(\d+)", g):
                kim = "KHK/" + re.search(r"KHK\s*[-/]\s*(\d+)", g)[1]
            else:
                ilk = re.match(r"\s*(\d+)", g)
                if not ilk:
                    continue
                kim = ("RG " if (n[2] or yon) else "") + ilk[1]
            anahtar = (y, a, d, kim)
            gruplar.setdefault(anahtar, [])
            if madde and madde not in gruplar[anahtar]:
                gruplar[anahtar].append(madde)
    if not gruplar:
        return None
    if yon:
        bas = ["Resmî Gazete tarihi", "Resmî Gazete sayısı", "Değişen maddeler"]
        satirlar = [[f"{d}/{a}/{y}", kim.replace("RG ", ""), ", ".join(sorted(m, key=_madde_sirasi)) or "–"] for (y, a, d, kim), m in sorted(gruplar.items())]
        rt = re.match(r"(\d{4})-(\d{2})-(\d{2})", b.get("rg_tarih", "") or "")
        if rt:
            satirlar.insert(0, [f"{int(rt[3])}/{int(rt[2])}/{rt[1]}", b.get("rg_sayi", "") or "–", "İlk yayım"])
    else:
        bas = ["Değiştiren mevzuat", "Değişen veya eklenen maddeler", "Tarih"]
        satirlar = [[kim, ", ".join(sorted(m, key=_madde_sirasi)) or "–", f"{d}/{a}/{y}"] for (y, a, d, kim), m in sorted(gruplar.items())]
    return [bas] + satirlar


_EK_BASI = re.compile(r"^\W*(?:EK|Ek)(?:LER|ler)?\s*(?:[-–—:]\s*)?(?:\d+|[IVX]+|[A-ZÇ])?\s*(?:$|[^\w\s]|\n|[A-ZÇĞİÖŞÜ]{3})|^\W*(?:Ekleri? |Dipnotlar)|^---")
_LISTE_SOZ = re.compile(
    r"\b(?:tarih\w*|sayı\w*|numara\w*|yönetmeli\w*|tüzü\w*|tebli\w*|kanun\w*|karar\w*|mevzuat\w*|değiş\w*|yapan|madde\w*|yayım\w*|"
    r"resm[iî]|gazete\w*|nin|nın|yürürlü\w*|koyan|konulan|giriş|ek|getiren|geçici|bakanlar|kurulu|cumhurbaşkan\w*|ile|ve|veya|yada|ya|da|"
    r"mükerrer|farklı|giren|geçerli|olmak|üzere|olan|olarak|itibaren|başlayarak|hüküm\w*|fıkra\w*|bent\w*|sıra|no|göster\w*|çizelge\w*|liste\w*|cetvel\w*|tablo\w*|iptal|eden|edilen|anayasa|mahkemesi\w*|rg|ck|bkk|khk|inci|ıncı|nci|ncı|üncü|uncu|[a-zçğıöşü])\b", re.I)


def _liste_parcasi(blok):
    """Blok, 'Yayımlandığı Resmî Gazete' listesinin parçası mı (yalnız liste sözcükleri, tarih ve sayılar)?"""
    if _EK_BASI.search(blok) or len(blok) > 6000:
        return False
    duz = blok.replace("İ", "i").replace("I", "ı").lower()
    if blok.startswith("|") and (re.search(r"\d{1,2}/\d{1,2}/\d{4}", blok) or "gazete" in duz):
        return True
    return not re.search(r"[^\W\d_]", _LISTE_SOZ.sub(" ", duz))


def _govde_listesini_sil(govde, tur=""):
    """Metnin içindeki eski değişiklik listesini (başlık + tablo/satırlar) çıkarır; öncesi ve sonrası korunur."""
    bloklar = re.split(r"\n{2,}", govde)
    for i, bl in enumerate(bloklar):
        duz = re.sub(r"[#*|]", " ", bl)
        yon = re.search(r"(?:Yönetmeliğin|Tüzüğün|Tebliğin|YÖNETMELİĞİN|TÜZÜĞÜN|TEBLİĞİN)\s+Yayımlandığı\s+Resm[iî]\s+Gazete|YAYIMLANDIĞI\s+RESM[İÎ]\s+GAZETE", duz)
        if len(duz) < (3000 if bl.lstrip().startswith("|") else 400) and (yon or re.search(r"GÖSTERİR\s+(?:LİSTE|TABLO|CETVEL)|YÜRÜRLÜĞE\s+GİRİŞ\s+TARİH", duz) and duz.upper() == duz):
            bas = i
            while bas > 0 and i - bas < 4 and bloklar[bas - 1].lstrip().startswith("#") and bloklar[bas - 1].upper() == bloklar[bas - 1] \
                    and re.search(r"SAYILI|MEVZUAT|DEĞİŞİKLİK|HÜKÜM|İPTAL|EDİLEN|YÜRÜRLÜĞE|ANAYASA|KARAR", bloklar[bas - 1]):
                bas -= 1
            son = i + 1
            kanun = tur in ("kanun", "khk") or re.search(r"SAYILI\s+(?:KANUN|KHK|KANUN HÜKMÜNDE)", " ".join(re.sub(r"[#*|]", " ", x) for x in bloklar[bas:i + 1]))
            while son < len(bloklar):
                b2 = bloklar[son].strip()
                if not kanun:  # listeden sonra gelen ekler ve formlar metnin parçasıdır, korunur
                    liste_adi = son - i < 4 and b2.upper() == b2 and re.search(r"YÖNETMELİ|TÜZÜ|TEBLİ", b2) and not _EK_BASI.search(b2)
                    if not (_liste_parcasi(b2) or liste_adi):
                        break
                    son += 1
                    continue
                if _EK_BASI.search(b2):
                    break
                if b2.startswith("|") or (b2.startswith("#") and b2.upper() == b2) or \
                        (len(b2) < 300 and not re.match(r"^(\**(MADDE|Madde|EK MADDE|GEÇİCİ)|<small>)", b2)):
                    son += 1
                else:
                    break
            return "\n\n".join(bloklar[:bas] + bloklar[son:])
    return None


def _tablo_korunur(govde, yeni):
    """Silinecek kısımda en az üç satırlık markdown tablo varsa metindeki liste düzgündür."""
    silinen = set(govde.split("\n")) - set(yeni.split("\n"))
    return sum(1 for x in silinen if x.strip().startswith("|")) >= 3


def _madde_sirasi(m):
    if re.fullmatch(r"\d+(?:\.\d+)+", m):
        return (0, int(m.split(".")[0]), ".".join(x.zfill(4) for x in m.split(".")))
    n = re.match(r"(?:(Ek|Geçici) Madde )?(\d+)", m)
    return ({None: 0, "Ek": 1, "Geçici": 2}[n[1]] if n else 3, int(n[2]) if n else 0, m)


def _yonetmelik_tablosu(b, govde, yeni):
    """Metindeki düzensiz 'Yönetmeliğin Yayımlandığı Resmî Gazete' tablosunu temiz satırlara çevirir."""
    kalan = set(yeni.split("\n"))
    rg = []
    kararlar = []
    karar_cizelgesi = False
    tarih_hucresi = re.compile(r"\d{1,2}/\d{1,2}/\d{4}")
    for ln in govde.split("\n"):
        if ln in kalan or not ln.strip().startswith("|"):
            continue
        h = [c.strip() for c in ln.strip().strip("|").split("|")]
        if h and "yururluge koyan" in sade(h[0]) and "yururluge giris tarihi" in sade(h[-1]):
            karar_cizelgesi = True
        if (len(h) == 4 and tarih_hucresi.fullmatch(h[0]) and tarih_hucresi.fullmatch(h[3])
                and re.fullmatch(r"(?:\d{4}/)?\d+", h[1]) and h[2]):
            kararlar.append(h)
        for j, c in enumerate(h):
            if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", c):
                rg.append((c, h[j + 1] if j + 1 < len(h) else ""))
                break
    # Karar tarihi ve sayısı, Resmî Gazete tarihi ve sayısı değildir.
    # Bu yapıda madde ve yürürlük bilgilerini özgün çizelgeden koru.
    if karar_cizelgesi and kararlar and len(kararlar) == len(rg):
        return [["Karar tarihi", "Karar numarası", "Değişen maddeler", "Yürürlüğe giriş tarihi"]] + kararlar
    if not rg:
        return None
    maddeler = {}
    tur = _govdeden_liste(dict(b, govde=govde)) or []
    for r in tur[1:]:
        if r[2] != "İlk yayım":
            maddeler[re.sub(r"\D.*", "", r[1])] = r[2]
    satirlar = [[rg[0][0], rg[0][1], "İlk yayım"]]
    gorulen = set()
    for t, n in rg[1:]:
        anahtar = re.sub(r"\D.*", "", n)
        gorulen.add(anahtar)
        satirlar.append([t, n, maddeler.get(anahtar, "–")])
    for r in tur[1:]:  # tabloda olmayan ama metinde notu bulunan değişiklikler
        anahtar = re.sub(r"\D.*", "", r[1])
        if r[2] != "İlk yayım" and anahtar not in gorulen and anahtar != re.sub(r"\D.*", "", rg[0][1]):
            satirlar.append(r)
    def tarih(r):
        g, a, y = (int(x) for x in r[0].split("/"))
        return (y, a, g)
    satirlar = [satirlar[0]] + sorted(satirlar[1:], key=tarih)
    return [["Resmî Gazete tarihi", "Resmî Gazete sayısı", "Değişen maddeler"]] + satirlar


def _genelge_listesi(b):
    """Genelgeyi değiştiren (sitede kayıtlı) genelgelerden tarih, sayı ve değişiklik tablosu."""
    degistirenler = _YON_DEGISTIREN.get(b["id"], [])
    if not degistirenler:
        return None
    satirlar = [["Tarih", "Sayı", "Değişiklik"]]
    if b.get("tarih") or b.get("sayi"):
        satirlar.append([tarih_tr(b.get("tarih")) or "–", _hucre(b.get("sayi") or "") or "–", "İlk yayım"])
    for d in sorted(degistirenler, key=lambda x: x.get("tarih") or "9"):
        ac = next((x.get("aciklama") for x in d.get("degistirdigi") or [] if x.get("aciklama")), "") or "Değişiklik"
        sayi = _hucre(d.get("sayi") or "") or "değiştiren genelge"
        satirlar.append([tarih_tr(d.get("tarih")) or "–", f"[{sayi}](../{d['tur']}/{d['id']}.html)", _hucre(ac)])
    return satirlar


def degisiklik_listesi_ekle(b):
    global _DL
    if b.get("tur") == "genelge" and b.get("tam_metin"):
        if "## DEĞİŞİKLİK LİSTESİ" in (b.get("govde") or ""):
            return
        liste = _genelge_listesi(b)
        if liste:
            b["govde"] = (b["govde"].rstrip() + "\n\n## DEĞİŞİKLİK LİSTESİ\n\n<small>Bu liste, bu genelgeyi değiştiren ve sitede "
                          "yer alan genelgelerden derlenmiştir.</small>\n\n" + _md_tablo(liste) + "\n")
        return
    if b.get("tur") == "yonerge" and b.get("tam_metin"):
        if "## DEĞİŞİKLİK LİSTESİ" in (b.get("govde") or ""):
            return
        liste = _yonerge_listesi(b)
        if liste:
            b["govde"] = (b["govde"].rstrip() + "\n\n## DEĞİŞİKLİK LİSTESİ\n\n<small>Bu liste metindeki değişiklik notlarından "
                          "derlenmiştir; yönergelerde tarih ve sayı Bakan/Makam onayına aittir.</small>\n\n" + _md_tablo(liste) + "\n")
        return
    if b.get("tur") not in _LISTE_TURLER or not b.get("tam_metin"):
        return
    if re.search(r"(?m)^## DEĞİŞİKLİK LİSTESİ[ \t]*$", b.get("govde") or ""):
        return  # Elle doğrulanan tablonun yanına ikinci, türetilmiş bir liste ekleme.
    if _DL is None:
        yol = KOK / "kaynak-isleme" / "mevzuat-gov" / "degisiklik-listeleri.json"
        _DL = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}
    resmi = None
    for i in [b["id"]] + [i for _, i in b.get("eski_kimlikler", [])]:
        if _DL.get(i, {}).get("satirlar"):
            resmi = _DL[i]
            break
    govde = b["govde"]
    yeni = _govde_listesini_sil(govde, b["tur"])
    if resmi:
        if yeni is not None:  # metindeki (çoğu zaman bozuk) listeyi kaldır, yerine resmî tabloyu koy
            govde = yeni
        ek = (f"\n\n## DEĞİŞİKLİK LİSTESİ\n\n<small>Kaynak: mevzuat.gov.tr</small>\n\n### {_hucre(resmi.get('baslik') or '')}\n\n"
              + _md_tablo(resmi["satirlar"]))
    else:
        if yeni is not None:
            if b["tur"] in ("yonetmelik", "tuzuk", "teblig"):
                liste = _yonetmelik_tablosu(b, govde, yeni)
                if liste:
                    aciklama = ("Karar, değişen maddeler ve yürürlük tarihleri yönetmelikteki çizelgeden aktarılmıştır."
                                if liste[0][0] == "Karar tarihi" else "Resmî Gazete bilgileri mevzuat.gov.tr metninden, "
                                "değişen maddeler metindeki değişiklik notlarından derlenmiştir.")
                    b["govde"] = yeni.rstrip() + f"\n\n## DEĞİŞİKLİK LİSTESİ\n\n<small>{aciklama}</small>\n\n" + _md_tablo(liste) + "\n"
                    return
            if _tablo_korunur(govde, yeni):
                return  # metinde düzgün tablo halinde liste var
            govde = yeni
        liste = _govdeden_liste(b)
        if not liste:
            return
        ek = ("\n\n## DEĞİŞİKLİK LİSTESİ\n\n<small>Bu liste metindeki değişiklik notlarından derlenmiştir.</small>\n\n"
              + _md_tablo(liste))
    b["govde"] = govde.rstrip() + ek + "\n"


def ad_temizle(b):
    """Görünen addan sondaki tarih/sayı eklerini siler; tarih ve sayı künye tablosunda ayrıca gösterilir.
    (Kayıt eşleştirmesi ham adla yapıldığı için bu yalnız gösterimde uygulanır.)"""
    ilk = t = b.get("baslik", "")
    # Yazım düzeltmeleri (her türde): yapışık parantez, sondaki nokta ve "Hk." kısaltması, çift boşluk
    t = re.sub(r"(?<=[^\s(])\((?=\S)", " (", t)
    t = re.sub(r"\s+[Hh]k\.?\s*$", "", t)
    t = re.sub(r"(?<![.A-ZÇĞİÖŞÜ])\.\s*$", "", t)
    t = re.sub(r"\s{2,}", " ", t).strip()
    if b.get("tur") == "genelge":
        return genelge_ad_temizle(t, b) or ilk
    onceki = None
    while onceki != t:  # "(Karar Sayısı: 477) (19.12.2018)" gibi üst üste ekler
        onceki = t
        m = re.search(r"\s*\((?:Karar Sayısı|Kararname Numarası|No)\s*:\s*([\d/]+)\)\s*$", t)
        if m:
            b.setdefault("sayi", "") or b.update(sayi=m[1])
            t = t[:m.start()]
        t = re.sub(r"\s*\((?:\d{1,2}[.\-/]\d{1,2}[.\-/]\d{4}[^)]*|\d{4}|[^)]*Makam Onayı[^)]*|\d{1,2} \w+ \d{4} tarih[^)]*Resm[iî] Gazete)\)\s*$", "", t)
        if b.get("tur") in ("teblig", "yonerge"):
            m = re.search(r"\s*\(?(\d{4}\s*/\s*\d+)(?:\s*-\s*\d+)?\)?\s*$", t)
            if m:
                if not b.get("sayi"):
                    b["sayi"] = re.sub(r"\s", "", m[1])
                t = t[:m.start()]
    return t.strip() or ilk


_GNO = r"(\d{4})\s*[/-]\s*0*(\d{1,3})"


def genelge_ad_temizle(t, b):
    """Genelge adındaki numara sayı sütunuyla aynıysa addan çıkarılır (başta "2004-66 …", sonda "(2014/26)",
    "… 2004 / 52"). "2006/79 Sayılı Genelgenin …" gibi adın parçası olan numaralar kalır."""
    sayi = no_sade(b.get("sayi"))
    def ayni(y, n):
        no = f"{y}/{int(n)}"
        if not sayi:
            b["sayi"] = no
            return True
        return sayi.split("-")[0] == no or sayi.startswith(no + "-") or sayi == no
    def esit(y, n):  # sayı alanı doluysa ve aynıysa (sayı alanı boşken yalnız kesin kalıplarda doldurulur)
        no = f"{y}/{int(n)}"
        return bool(sayi) and (sayi.split("-")[0] == no or sayi == no)
    m = re.search(r"\s*\(\s*Genelge\s*[-–:]?\s*" + _GNO + r"\s*\)\s*$", t)
    if m and esit(m[1], m[2]):
        t = t[:m.start()]
    m = re.search(r"\s*\(\s*" + _GNO + r"(?:\s*[-–]\s*\d+)?\s*\)\s*$", t)
    if m and ayni(m[1], m[2]):
        t = t[:m.start()]
    else:
        m = re.search(r"(?<!Sayılı)\s+" + _GNO + r"\s*$", t)
        if m and re.search(r"Genelge", t[:m.start()], re.I) and ayni(m[1], m[2]):
            t = t[:m.start()]
        else:
            m = re.search(r"[\s.\-–]+" + _GNO + r"\s*$", t)
            if m and esit(m[1], m[2]) and not re.search(r"(?:sayılı|Sayılı|No'?lu|nolu)\s*$", t[:m.start()]):
                t = t[:m.start()]
    m = re.match(r"^\s*" + _GNO + r"\s+(?!sayılı|Sayılı|SAYILI|No|nolu|Nolu|'?[lN]o)", t)
    if m and ayni(m[1], m[2]):
        t = t[m.end():]
    if t.count('"') % 2:
        t = t.strip('"')
    return re.sub(r"\s{2,}", " ", t).strip(" -–,")


def tarih_iso(t):
    t = str(t or "").strip()
    m = re.fullmatch(r"(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(\d{4})", t)
    if m and 1 <= int(m[2]) <= 12 and 1 <= int(m[1]) <= 31:
        return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    return t


def no_sade(s):
    """2023/03 ile 2023/3 aynı numaradır."""
    return re.sub(r"(?<=/)0+(?=\d)", "", re.sub(r"\s+", "", str(s or "")))


def alanlari_duzelt(b):
    # "Tarihi:07.06.1935 Sayısı:2767 R.G. Tarihi:… R.G. Sayısı:… Kanun Adı" -> yalnız ad (künye tabloda gösteriliyor)
    if b.get("baslik"):
        b["baslik"] = re.sub(r"^(?:\s*(?:Tarihi?|Sayısı|R\.\s*G\.\s*(?:Tarihi|Sayısı))\s*:\s*[\d./]+)+\s*", "", b["baslik"]) or b["baslik"]
    for alan in ("tarih", "rg_tarih"):
        if b.get(alan):
            b[alan] = tarih_iso(b[alan])
    if b.get("tarih", "").startswith("1905-"):  # hatalı dönüştürülmüş tablo değeri
        b["tarih"] = ""
    # Genelge numarası başlıkta yazılıysa sayı alanına taşı
    if b.get("tur") == "genelge" and not b.get("sayi"):
        m = re.search(r"\((\d{4})\s*/\s*(\d{1,3})\)", b.get("baslik", ""))
        if m:
            b["sayi"] = f"{m[1]}/{m[2]}"


def baslik_ozu(b):
    s = sade(re.sub(r"\(.*?\)", " ", b.get("baslik", "")))
    s = re.sub(r"\b(yonergesi|yonerge|yonetmeligi|yonetmelik|genelgesi|genelge|tebligi|teblig|hakkinda|dair|iliskin"
               r"|ile ilgili|uygulama|esaslari|usul ve esaslar)\b", " ", s)
    return " ".join(s.split())


def belge_yili(b):
    for kaynak in (b.get("tarih", ""), no_sade(b.get("sayi", ""))):
        m = re.match(r"((?:19|20)\d{2})(?:-|/|$)", kaynak)
        if m:
            return m[1]
    m = re.search(r"\(((?:19|20)\d{2})(?:\s*/\s*\d+)?\)", b.get("baslik", ""))
    return m[1] if m else ""


def celisir(a, b):
    """İki kayıt farklı belgeleri mi gösteriyor (tarih, sayı ya da yıl farklı)?"""
    iso = lambda t: re.fullmatch(r"\d{4}-\d{2}-\d{2}", t or "")
    if iso(a.get("tarih")) and iso(b.get("tarih")):
        return a["tarih"] != b["tarih"]
    sa, sb = no_sade(a.get("sayi")), no_sade(b.get("sayi"))
    if sa and sb and sa != sb:
        return True
    ya, yb = belge_yili(a), belge_yili(b)
    return bool(ya and yb and ya != yb)


def metin_benzer(a, b):
    import difflib
    x, y = sade(a.get("govde", ""))[:4000], sade(b.get("govde", ""))[:4000]
    if not x or not y:
        return False
    return difflib.SequenceMatcher(None, x, y).ratio() >= 0.8


_KARAR = None
_NOT_TARIH = re.compile(r"(?:Değişik|Ek|Mülga|İptal|Yürürlükten kaldır)[^()\n]{0,60}?(\d{1,2})\s*[./]\s*(\d{1,2})\s*[./]\s*((?:19|20)\d\d)", re.I)


def _kararlar():
    """kaynak-isleme/onceki-metin-kararlari.json: birleştirilen kopyalar için elle verilmiş kararlar (bkz. AGENTS.md)."""
    global _KARAR
    if _KARAR is None:
        yol = KOK / "kaynak-isleme" / "onceki-metin-kararlari.json"
        d = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}
        _KARAR = {"karar": d.get("karar", {}), "esas": set(d.get("esas", []))}
    return _KARAR


def _degisiklik_tarihleri(g):
    out = set()
    for d, a, y in _NOT_TARIH.findall(g or ""):
        try:
            out.add(f"{int(y)}-{int(a):02d}-{int(d):02d}")
        except ValueError:
            pass
    return out


def _onceki_ekle(ana, diger):
    """Birleştirilen kopyanın metni için karar: önceki hal ise ayrı sayfada "Önceki Metin" olarak korunur;
    aynı metnin başka aktarımıysa tek metin kalır (kopyanın adresi esas metne yönlenir)."""
    if not diger.get("tam_metin") or not diger.get("govde") or not ana.get("govde"):
        return
    karar = _kararlar()["karar"].get(diger["id"])
    if karar is None:  # incelenmemiş yeni birleşme: esas metinde kopyada olmayan daha yeni değişiklik notu varsa önceki hal
        ta, td = _degisiklik_tarihleri(ana["govde"]), _degisiklik_tarihleri(diger["govde"])
        yeni = ta - td
        karar = "onceki" if yeni and (not td or max(yeni) > max(td)) else "ayni"
    if karar == "onek":  # ör. üst yazı + ek: iki parça tek metinde birleşir
        ana["govde"] = diger["govde"].rstrip() + "\n\n" + ana["govde"]
        return
    if karar != "onceki":
        return
    ana.setdefault("onceki_metinler", []).append({
        "tur": diger["tur"], "id": diger["id"], "kaynak": diger.get("kaynak", ""), "govde": diger["govde"],
        "ocr": diger.get("ocr"), "duzeltildi": diger.get("duzeltildi"), "kaynak_url": diger.get("kaynak_url", "")})
    ana["onceki_metinler"] += diger.get("onceki_metinler", [])


def birlestir(ana, diger):
    # Daha eksiksiz başlığı koru (ör. kısaltma ve "Yönergesi" eki olan)
    if len(diger.get("baslik", "")) > len(ana.get("baslik", "")) and sade(ana.get("baslik", "")) in sade(diger["baslik"]) \
            and "degisik" not in sade(diger["baslik"]):
        ana["baslik"] = diger["baslik"]
    ana.setdefault("eski_kimlikler", []).append((diger["tur"], diger["id"]))
    ana["eski_kimlikler"] += diger.get("eski_kimlikler", [])
    _onceki_ekle(ana, diger)
    for alan in ("tarih", "sayi", "rg_tarih", "rg_sayi", "birim", "konu", "etiketler", "kaynak_url"):
        if diger.get(alan) and not ana.get(alan):
            ana[alan] = diger[alan]
    if diger.get("kaynak") and diger["kaynak"] != ana.get("kaynak") and diger["kaynak"] not in ana.get("diger_kaynaklar", []):
        ana.setdefault("diger_kaynaklar", []).append(diger["kaynak"])


def ciftleri_birlestir(belgeler):
    """Aynı belgenin farklı adlarla girilmiş kopyalarını tek kayıtta toplar.
    Aynı tür + aynı tarih + aynı sayı ya da aynı başlık özü (tarih/sayı çelişmiyorsa;
    iki tam metin varsa metinler de benzer olmalı) aynı belge sayılır."""
    tercih = lambda b: (b["tam_metin"], oncelik(b) if b["tam_metin"] else 0, len(b.get("baslik", "")))
    gruplar = {}
    for b in belgeler.values():
        if b["tur"] == "yazi" or mulga(b) or b.get("ayri"):
            continue
        anahtarlar = [("oz", b["tur"], baslik_ozu(b))]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", b.get("tarih", "")) and len(no_sade(b.get("sayi"))) >= 3:
            anahtarlar.append(("ts", b["tur"], b["tarih"], no_sade(b["sayi"]).split("-")[0]))
        for k in anahtarlar:
            gruplar.setdefault(k, []).append(b)
    silinen = set()
    for k, grup in gruplar.items():
        grup = [b for b in grup if b["id"] not in silinen]
        if len(grup) < 2:
            continue
        grup.sort(key=tercih, reverse=True)
        kumeler = []
        for b in grup:
            for kume in kumeler:
                bas = kume[0]
                if k[0] == "ts":
                    import difflib
                    if b["tam_metin"] and bas["tam_metin"]:
                        k1 = {w[:6] for w in baslik_ozu(b).split() if len(w) > 2}
                        k2 = {w[:6] for w in baslik_ozu(bas).split() if len(w) > 2}
                        ortusme = len(k1 & k2) / max(1, min(len(k1), len(k2)))
                        uygun = metin_benzer(b, bas) or ortusme >= 0.9
                    else:
                        uygun = difflib.SequenceMatcher(None, baslik_ozu(b), baslik_ozu(bas)).ratio() >= 0.6
                else:
                    uygun = (not any(celisir(b, u) for u in kume)
                             and (not (b["tam_metin"] and bas["tam_metin"]) or metin_benzer(b, bas)))
                if uygun:
                    kume.append(b)
                    break
            else:
                kumeler.append([b])
        for kume in kumeler:
            for diger in kume[1:]:
                birlestir(kume[0], diger)
                silinen.add(diger["id"])
    # elle-duzeltme.json içindeki "ayni": "<kimlik>" alanı: metni aynı olan kopya, gösterilen kayda katılır
    for b in list(belgeler.values()):
        hedef = belgeler.get(b.get("ayni") or "")
        if hedef and hedef["id"] not in silinen and b["id"] not in silinen and hedef is not b:
            birlestir(hedef, b)
            silinen.add(b["id"])
    return {i: b for i, b in belgeler.items() if i not in silinen}


def baslik_anahtari(b):
    if b.get("ayri"):  # elle: aynı adlı/numaralı başka belge, birleştirilmez
        return ("ayri", b.get("id"))
    s = re.sub(r"^\s*(\d+\.)+\d*\s*", "", b.get("baslik", ""))
    if b.get("tur") == "genelge" and re.fullmatch(r"\d{4}/\d+", b.get("sayi", "")):
        return ("genelge", "no:" + b["sayi"])
    s = re.sub(r"\(\s*\d{4}\s*/\s*\d+\s*\)", "", s)
    if mulga(b):  # yürürlükten kalkmış eski metin, aynı adlı yeni metinle birleştirilmez
        return ("mulga", b.get("id"))
    return (b.get("tur"), sade(s))


def mulga(b):
    return bool(b.get("kaldiran") or b.get("yerine")) or str(b.get("durum", "")).startswith("yürürlükten kald")


def oncelik(b):
    """Aynı belgenin birden çok kopyası varsa en temiz metni seç."""
    puan = 0
    if b.get("tercih"):  # elle: bu kopyanın metni daha temiz
        puan += 100
    if b["id"].startswith("dx-"):
        puan += 40
    if not b.get("ocr") or b.get("duzeltildi"):
        puan += 20
    # Eşit temizlikteki kopyalardan daha eksiksiz (uzun) metni seç
    return puan + min(len(b.get("govde", "")) / 5000, 15)


def tekillestir(liste):
    gruplar = {}
    for b in liste:
        gruplar.setdefault(baslik_anahtari(b), []).append(b)
    sonuc = {}
    for anahtar, grup in gruplar.items():
        grup.sort(key=oncelik, reverse=True)
        kumeler = [[grup[0]]]
        for b in grup[1:]:
            if str(anahtar[1]).startswith("no:"):
                # Aynı genelge numarası: başlık ya da metin de benzemeli (yanlış numara birleştirmesin)
                import difflib
                for kume in kumeler:
                    if any(x.get(a) == y["id"] for x, y in ((b, kume[0]), (kume[0], b)) for a in ("yerine", "kaldiran")):
                        continue  # elle: biri ötekinin eski metni
                    if difflib.SequenceMatcher(None, baslik_ozu(b), baslik_ozu(kume[0])).ratio() >= 0.55 \
                            or metin_benzer(b, kume[0]):
                        kume.append(b)
                        break
                else:
                    kumeler.append([b])
            else:
                kumeler[0].append(b)
        for kume in kumeler:
            ana = kume[0]
            for diger in kume[1:]:
                ana.setdefault("eski_kimlikler", []).append((diger["tur"], diger["id"]))
                _onceki_ekle(ana, diger)
                for alan in ("tarih", "sayi", "rg_tarih", "rg_sayi", "birim", "konu", "etiketler", "kaynak_url"):
                    if diger.get(alan) and not ana.get(alan):
                        ana[alan] = diger[alan]
                if diger.get("kaynak") and diger["kaynak"] != ana.get("kaynak"):
                    ana.setdefault("diger_kaynaklar", []).append(diger["kaynak"])
            sonuc[ana["id"]] = ana
    return sonuc


def sade(s):
    s = unicodedata.normalize("NFC", s or "").casefold().replace("i̇", "i")
    tablo = str.maketrans("çğıöşüâîû", "cgiosuaiu")
    return re.sub(r"[^0-9a-z]+", " ", s.translate(tablo)).strip()


def esini_bul(belgeler, k):
    global _ES_DIZIN
    if _ES_DIZIN is None or _ES_DIZIN[0] != len(belgeler):
        dizin = {}
        for b in belgeler.values():
            dizin.setdefault(baslik_anahtari(b), b)
            if b.get("tur") in ("kanun", "cbk") and b.get("sayi"):
                dizin.setdefault((b["tur"], "no:" + b["sayi"]), b)
        _ES_DIZIN = (len(belgeler), dizin)
    dizin = _ES_DIZIN[1]
    es = dizin.get(baslik_anahtari(k))
    if not es and k.get("tur") in ("kanun", "cbk") and k.get("sayi"):
        es = dizin.get((k["tur"], "no:" + k["sayi"]))
    return es


_ES_DIZIN = None


# ---------------------------------------------------------------- yardımcılar
XML_DISI = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def e(s):
    return html.escape(XML_DISI.sub("", str(s or "")), quote=True)


def tarih_tr(iso):
    if not iso:
        return ""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", iso)
    return f"{m.group(3)}.{m.group(2)}.{m.group(1)}" if m else iso


# Dış bağlantılar ve sitedeki başka mevzuata göreli bağlantılar (../tur/kimlik.html)
_MD_BAG = re.compile(r"\[([^\]\[]{1,120})\]\((https?://[^)\s]+|\.\./[a-z]+/[\w.\-]+\.html)\)")


def satir_ici(s):
    s = e(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = s.replace("&lt;small&gt;", "<small>").replace("&lt;/small&gt;", "</small>")
    s = re.sub(r"&lt;sup&gt;(\[\d+\])&lt;/sup&gt;", r"<sup>\1</sup>", s)
    s = re.sub(r"&lt;i&gt;(.+?)&lt;/i&gt;", r"<em>\1</em>", s)
    s = s.replace("&lt;i&gt;", "").replace("&lt;/i&gt;", "")
    s = s.replace("&lt;br&gt;", "<br>")
    s = _MD_BAG.sub(lambda m: f'<a href="{m[2]}" target="_blank" rel="noopener">{m[1]}</a>' if m[2].startswith("http")
                    else f'<a href="{m[2]}">{m[1]}</a>', s)
    return s


def bicim_parcala(s):
    """'**koyu**' ve '<i>italik</i>' işaretli metni (metin, koyu, italik) parçalarına ayırır."""
    s = _MD_BAG.sub(r"\1", s).replace("<br>", " ")
    parcalar, koyu, italik = [], False, False
    for t in re.split(r"(\*\*|</?i>)", s):
        if t == "**":
            koyu = not koyu
        elif t == "<i>":
            italik = True
        elif t == "</i>":
            italik = False
        elif t:
            parcalar.append((t, koyu, italik))
    return parcalar


def word_ekle(p, s, koyu_hep=False):
    for t, k, i in bicim_parcala(s):
        r = p.add_run(t)
        r.bold = k or koyu_hep
        r.italic = i


def pdf_bicim(s):
    out = []
    for t, k, i in bicim_parcala(s):
        t = html.escape(t, quote=False)
        if i:
            t = f"<i>{t}</i>"
        if k:
            t = f"<b>{t}</b>"
        out.append(t)
    return "".join(out)


# ---------------------------------------------------------------- hizalama kuralı
# Resmî yazı düzeni: kurum başlığı ve büyük harfli başlıklar ortada; Sayı/Konu/İlgi/Ek/Dağıtım
# solda (Sayı satırındaki tarih sağda); kapanış cümlesinden sonraki imza bloğu sağda; gövde iki yana yaslı.
_TARIH = r"\d{1,2}[./]\d{1,2}[./]\d{4}"
_SOL = re.compile(r"^(Sayı|SAYI|Konu|KONU|İlgi|İLGİ|İlgi\s*\(?[a-zA-Z]\)?|Eki?|EKİ?|Ekler|EKLER|Ek\s*-?\s*\d+|EK\s*-?\s*\d+|Dağıtım|DAĞITIM|Gereği|GEREĞİ|Bilgi|BİLGİ)\s*[:：]")
_DAGITIM = re.compile(r"^(Dağıtım|DAĞITIM|Gereği|GEREĞİ|Bilgi|BİLGİ)\s*[:：]?\s*$|^(Dağıtım|DAĞITIM)\s*[:：]")
_KAPANIS = re.compile(r"((arz|rica|arz\s*/\s*rica|rica\s*/\s*arz|arz ve rica)\s+(ederim|ederiz)|(arz|rica) olunur|saygılarımla)", re.I)
_KURUM = re.compile(r"^(T\.\s?C\.?|.{0,70}(BAKANLIĞI|Bakanlığı|MÜDÜRLÜĞÜ|Müdürlüğü|BAŞKANLIĞI|Başkanlığı|VALİLİĞİ|Valiliği|KURUMU|Kurumu|Hastanesi|HASTANESİ|Rektörlüğü|REKTÖRLÜĞÜ))$")
_UNVAN = re.compile(r"^((Prof\.|Doç\.|Dr\.|Uzm\.|Op\.|Av\.|Ecz\.).{0,50}|Bakan( a\.?| V\.)?|Bakan Yard\w+|Vali( a\.?| V\.)?|.{0,45}(Genel Müdür|Başkan|Müdür|Müsteşar|Sekreter|Daire Başkanı)( V\.| a\.| Yardımcısı)?)$")


def _duz(s):
    return " ".join(re.sub(r"\*\*|</?small>|</?sup>|</?i>", "", s).split())


def _buyuk(s):
    harf = [c for c in s if c.isalpha()]
    return len(harf) >= 4 and sum(c.isupper() for c in harf) / len(harf) >= 0.85


def hizalar(bloklar):
    """Her blok için None (iki yana), 'orta', 'sol', 'sag', 'imza' döndürür."""
    sonuc, durum, uzun_goruldu = [], None, False
    for i, blok in enumerate(bloklar):
        if re.match(r"^(#{2,4} |\||---$|\*\*(GEÇİCİ |Geçici |EK |Ek )?(MADDE|Madde))", blok) or blok.startswith("<small>"):
            sonuc.append(None); durum = None if durum == "imza" else durum; continue
        satirlar = [_duz(s) for s in blok.split("\n") if _duz(s)]
        if not satirlar:
            sonuc.append(None); continue
        t = " ".join(satirlar)
        kisa = all(len(s) <= 75 for s in satirlar) and len(satirlar) <= 6
        h = None
        if kisa and re.match(r"(?i)^uygun görüşle (arz|arz ve teklif) ederim", satirlar[0]):
            h = "onay"
        elif kisa and any(re.fullmatch(r"O\s?L\s?U\s?R|Olur", x) for x in satirlar):
            h = "olur"
        elif durum in ("onay", "olur") and kisa and len(satirlar) <= 3 and len(t) <= 90 and not _SOL.match(t):
            h = durum
        elif durum == "dagitim" and all(len(x) <= 120 for x in satirlar):
            h = "sol"
        elif _SOL.match(t):
            h = "sol"
            if _DAGITIM.match(t) and i >= len(bloklar) * 0.4:
                durum = "dagitim"
        elif re.fullmatch(_TARIH, t):
            h = "sag"
        elif durum == "imza" and kisa and len(t) <= 160:
            h = "imza"
        elif kisa and (not uzun_goruldu and i < 8 or re.fullmatch(r"T\.\s?C\.?", satirlar[0])) and all(_KURUM.match(s) or _buyuk(s) for s in satirlar):
            # belge başındaki kurum başlığı; ekteki ayrı yazılarda "T.C." ile başlayan başlık da
            h = "orta"
        elif kisa and len(t) <= 110 and any(_buyuk(s) for s in satirlar) and all(_buyuk(s) or re.fullmatch(r"[\d/.\- ]+", s) for s in satirlar) and not t.endswith((":", ";", ",")):
            h = "orta"
        elif kisa and all(_UNVAN.match(s) for s in satirlar) and i >= len(bloklar) * 0.5:
            h = "imza"
            j = len(sonuc) - 1  # hemen önceki kısa ad satırı da imzaya dahil
            if j >= 0 and sonuc[j] is None and len(_duz(bloklar[j])) <= 50 and not _KAPANIS.search(_duz(bloklar[j])):
                sonuc[j] = "imza"
        if h != "sol" and durum == "dagitim":
            durum = None
        if h in ("onay", "olur"):
            durum = h; sonuc.append(h); continue
        if durum in ("onay", "olur"):
            durum = None
        if h is None:
            if len(t) > 120:
                uzun_goruldu = True
            if durum == "imza":
                durum = None
        if h is None and _KAPANIS.search(t[-45:]):
            durum = "imza"
        elif h == "imza" and durum == "imza":
            pass
        elif durum == "imza" and h not in ("imza",):
            durum = "dagitim" if durum == "dagitim" else None
        sonuc.append(h)
    return sonuc


def _sayi_satiri(s):
    """'Sayı: X 26.08.2026' -> (sol, tarih) ya da None."""
    m = re.match(r"^((?:Sayı|SAYI)\s*[:：].*?)[\s*•,-]+(" + _TARIH + r")\s*$", _duz(s))
    return (m.group(1), m.group(2)) if m else None




def satirlara_bol(blok, hz):
    """Hizalı bloklarda Sayı/Konu ve imza unvanlarını ayrı satırlara böler."""
    satirlar = [x for x in blok.split("\n") if x.strip()]
    if hz == "sol":
        yeni = []
        for x in satirlar:
            m = re.match(r"^((?:Sayı|SAYI)\s*[:：].*?)\s+((?:Konu|KONU)\s*[:：].*)$", _duz(x))
            if m:
                sayi, konu = m.group(1), m.group(2)
                t = re.search(r"[\s*•,-]+(" + _TARIH + r")\s*$", konu)
                if t:
                    konu, sayi = konu[:t.start()], sayi + " " + t.group(1)
                yeni += [sayi, konu]
            else:
                yeni.append(x)
        return yeni
    if hz == "imza":
        yeni = []
        for x in satirlar:
            yeni += [y for y in re.split(r"\s+(?=(?:Bakan a\.?|Bakan Yardımcısı|Bakan|Müsteşar|Vali a\.?|Vali V\.)(?:\s|$))", _duz(x)) if y]
        return yeni
    return satirlar


_SIRA = r"(?:BİRİNCİ|İKİNCİ|ÜÇÜNCÜ|DÖRDÜNCÜ|BEŞİNCİ|ALTINCI|YEDİNCİ|SEKİZİNCİ|DOKUZUNCU|ONUNCU|ON\s?BİRİNCİ|ON\s?İKİNCİ|ON\s?ÜÇÜNCÜ|ON\s?DÖRDÜNCÜ|ON\s?BEŞİNCİ|ON\s?ALTINCI|ON\s?YEDİNCİ|ON\s?SEKİZİNCİ|ON\s?DOKUZUNCU|YİRMİNCİ)"
BOLUM_TEK = re.compile(r"^(#{1,4} |\*\*)?\s*(" + _SIRA + r"\s+(?:BÖLÜM|KISIM|KİTAP|BAP|FASIL))\s*(?:\*\*)?\s*[-–:.]?\s*(\S.*?)(?:\*\*)?$")


BOLUM_GOMULU = re.compile(r"\*\*([^*]*?)\s*\b(" + _SIRA + r"\s+(?:BÖLÜM|KISIM))\s+([^*]+?)\s+((?:GEÇİCİ |EK )?(?:MADDE|Madde)\s*\d+[/A-Za-z]*\s*[-–—:]?)\*\*\s*(.*)$", re.S)
_BAG = {"ve", "ile", "veya", "ya", "da", "de", "için", "ilişkin", "dair", "ait", "hakkında", "göre", "olan", "bazı", "diğer", "çeşitli", "son"}


def _ad_baslik_bol(ad):
    """'Başlangıç Hükümleri Amaç' -> ('Başlangıç Hükümleri', 'Amaç'); madde başlığı son büyük harfli sözcükten başlar."""
    w = ad.split()
    for i in range(len(w) - 1, 0, -1):
        if (w[i][:1].isupper() and all(x[:1].islower() or x.lower() in _BAG or not x[:1].isalpha() for x in w[i + 1:])
                and w[i - 1].lower() not in ("ve", "ile", "veya")):
            return " ".join(w[:i]), " ".join(w[i:])
    return None

def bloklari_duzenle(govde):
    """Başlık satırına yapışık metni ayırır; MADDE'den hemen önceki kısa başlığı koyu madde başlığı yapar; '# ' -> '## '."""
    # tek paragrafa yığılmış maddeler: satır ortasındaki "**… MADDE n –**" ve "**… BÖLÜM …**" yeni paragraf başlatır
    govde = re.sub(r"(?<=\S) +\*\*(?=[^*\n]{0,160}?(?:\b(?:MADDE|Madde)\s*\d+[/A-Za-z]*\s*[-–—:]?|" + _SIRA + r"\s+(?:BÖLÜM|KISIM)\b[^*\n]*)\*\*)", "\n\n**", govde)
    out = []
    for blok in re.split(r"\n{2,}", govde.strip()):
        satirlar = blok.strip().split("\n")
        if len(satirlar) > 1 and re.match(r"^#{1,4} ", satirlar[0].strip()):
            out.extend(x.strip() for x in satirlar if x.strip())
        else:
            out.append(blok.strip())
    for j, b in enumerate(out):
        if re.match(r"^# ", b):
            out[j] = "#" + b
    # Belge başında iki satıra bölünmüş ad ("### … DÜZENLEMELER" + "### HAKKINDA KANUN") tek başlıkta birleşir
    ilk = next((j for j, b in enumerate(out) if b.startswith("#")), None)
    while (ilk is not None and ilk + 1 < len(out) and ilk <= 2
           and all(re.match(r"^### \S", x) and "\n" not in x and _buyuk(x) and not re.search(r"\b(BÖLÜM|KISIM|KİTAP)\b|^### (EK|TEBLİĞ|YÖNETMELİK|GENELGE|KANUN)\b", x)
                   for x in out[ilk:ilk + 2])
           and len(out[ilk]) + len(out[ilk + 1]) < 260
           and re.search(r"(KANUN[U]?|YÖNETMELİ[KĞ]İ?|TÜZÜ[KĞ]Ü?|TEBLİ[ĞG]İ?|YÖNERGE(Sİ)?|KARARNAME(Sİ)?|NİZAMNAME(Sİ)?|KARAR|\))(\s*\[\d+\])*\s*$|^### \(", out[ilk + 1])
           and not re.search(r"(KANUN[U]?|YÖNETMELİ[KĞ]İ?|TÜZÜ[KĞ]Ü?|TEBLİ[ĞG]İ?|YÖNERGESİ?|NİZAMNAMESİ?)(\s*\[\d+\])*\s*$", out[ilk])):
        out[ilk:ilk + 2] = [out[ilk] + " " + out[ilk + 1][4:]]
    # "BİRİNCİ BÖLÜM Başlangıç Hükümleri" -> bölüm numarası ve adı ayrı satırlarda (mevzuat.gov.tr düzeni)
    ayrik = []
    for b in out:
        m = BOLUM_TEK.match(b) if "\n" not in b else None
        if m and not re.search(r"\b(MADDE|Madde)\s*\d", m.group(3)) and len(m.group(3)) <= 250:
            ayrik += ["## " + m.group(2), "### " + m.group(3).strip().strip("*").strip()]
        else:
            ayrik.append(b)
    out = ayrik
    # "**ADI YÖNETMELİĞİ BİRİNCİ BÖLÜM Başlangıç Hükümleri Amaç MADDE 1-** metin" -> ayrı satırlar
    ayrik = []
    for b in out:
        kalan = b
        while True:
            m = BOLUM_GOMULU.search(kalan) if "\n" not in kalan else None
            if not m:
                ayrik.append(kalan); break
            once = kalan[:m.start()].strip()
            if once: ayrik.append(once)
            if m.group(1).strip(): ayrik.append("## " + m.group(1).strip())
            ayrik.append("## " + m.group(2))
            iki = _ad_baslik_bol(m.group(3))
            if iki:
                ayrik += ["### " + iki[0], "**" + iki[1] + "**"]
            else:
                ayrik.append("### " + m.group(3).strip())
            kalan = "**" + m.group(4).strip() + "** " + m.group(5).strip()
    out = ayrik
    # tek başına kalan "GEÇİCİ" / "EK" sözcüğü sonraki MADDE etiketine katılır
    ayrik = []
    for b in out:
        if ayrik and re.fullmatch(r"(?:\*\*)?(GEÇİCİ|Geçici|EK|Ek)(?:\*\*)?", ayrik[-1].strip()) and re.match(r"^\*\*(MADDE|Madde)\s*\d", b):
            ayrik[-1] = "**" + re.sub(r"\*", "", ayrik[-1]).strip() + " " + b[2:]
        else:
            ayrik.append(b)
    out = ayrik
    # "**Kapsam MADDE 2 –** metin" -> "**Kapsam**" + "**MADDE 2 –** metin"
    ayrik = []
    for b in out:
        m = re.match(r"^\*\*([A-ZÇĞİÖŞÜ][^*\n]{1,80}?)\s+((?:GEÇİCİ |Geçici |EK |Ek )?(?:MADDE|Madde)\s*\d+[/A-Za-z]*\s*[-–—:]?)\*\*(.*)$", b, re.S)
        if m and not re.search(r"(BÖLÜM|KISIM)", m.group(1)) and not re.fullmatch(r"(GEÇİCİ|Geçici|EK|Ek|MÜKERRER|Mükerrer)", m.group(1).strip()):
            ayrik += ["**" + m.group(1).strip() + "**", "**" + m.group(2) + "**" + m.group(3)]
        else:
            ayrik.append(b)
    out = ayrik
    # Konu'nun ayrı paragrafa düşmüş devam satırı ve İlgi'nin b), c) … maddeleri kendi bloğuna katılır
    birlesik = []
    for b in out:
        if birlesik:
            onc = birlesik[-1]; ilk = re.sub(r"\*\*", "", onc.split("\n")[0])
            sade = re.sub(r"\*\*", "", b)
            if (re.match(r"^(Konu|KONU)\s*[:：]", re.sub(r"\*\*", "", onc.split("\n")[-1])) and "\n" not in b
                    and len(sade) <= 60 and not re.search(r"[:：]", sade) and not _buyuk(sade) and not b.startswith("#")):
                birlesik[-1] = onc + "\n" + b; continue
            if (re.match(r"^(İlgi|İLGİ)\s*[:：]", ilk) and re.match(r"^[b-hçğ]\)\s", sade)
                    and len(sade) <= 300 and re.search(r"tarih|sayılı|yazı|dilekçe|Genelge|Yönetmelik|Kanun|tutanak", sade)):
                birlesik[-1] = onc + "\n" + b; continue
        birlesik.append(b)
    out = birlesik
    for j, b in enumerate(out[:-1]):
        # Madde başlığı; yönergelerde başına "(Değişik … onay)" notu eklenmiş başlıklar daha uzundur
        m = re.match(r"^#{3,4} (.{1,90}|\((?:Değişik|Ek|Mülga)[^)]{0,90}\) .{1,90})$", b)
        if m and re.match(r"^\*\*(?:GEÇİCİ |Geçici |EK |Ek )?(?:MADDE|Madde)", out[j + 1]) and not re.search(r"BÖLÜM|KISIM", m.group(1)):
            out[j] = "**" + m.group(1).strip().strip("*") + "**"
    return "\n\n".join(out)



KUNYE_ETIKET = re.compile(r"^(?:\*\*)?(Sayı|SAYI|Konu|KONU|İlgi|İLGİ|Tarih|TARİH)(?:\*\*)?\s*[:：]\s*(?:\*\*)?\s*(.*)$")


def kunye_html(satirlar):
    """Sayı/Konu/İlgi satırlarını etiket | : | değer düzeninde yazar; devam satırları değerin hizasından sürer (Yön. md. 13, 15)."""
    rows = []
    for s in satirlar:
        t = s.strip()
        m = KUNYE_ETIKET.match(t)
        if m:
            rows.append([m.group(1), [m.group(2)]])
        elif rows and rows[-1][0] and not re.match(r"^\S[^:]{0,15}:", _duz(t)):
            rows[-1][1].append(t)
        else:
            rows.append([None, [t]])
    if not any(r[0] for r in rows):
        return None
    out = []
    for et, vals in rows:
        if et is None:
            out.append(f'<span class="kunye-duz">{satir_ici(vals[0])}</span>')
            continue
        deger = "<br>".join(satir_ici(v) for v in vals)
        if et.lower().startswith("say") and len(vals) == 1:
            ss = _sayi_satiri(f"Sayı: {vals[0]}")
            if ss:
                no = re.sub(r"^Sayı\s*:\s*", "", ss[0])
                deger = f'<span class="sayi-satir"><span>{satir_ici(no)}</span><span>{satir_ici(ss[1])}</span></span>'
        out.append(f'<span class="kunye"><span class="et">{e(et)}</span><span>:</span><span class="dg">{deger}</span></span>')
    return "".join(out)


def sol_sinif(blok):
    t = _duz(blok.split("\n")[0])
    if re.match(r"^(İlgi|İLGİ)\b", t): return " ilgi"
    if re.match(r"^(Ekler|EKLER|Ek|EK)\b", t): return " ek"
    if re.match(r"^(Dağıtım|DAĞITIM)\b", t): return " dagitim"
    return ""

def md_html(govde):
    parcalar, sayac = [], 0
    bloklar = [b.strip() for b in re.split(r"\n{2,}", bloklari_duzenle(govde)) if b.strip()]
    hiza = hizalar(bloklar)
    for blok, hz in zip(bloklar, hiza):
        if blok == "---":
            parcalar.append("<hr>")
            continue
        satirlar = [s.strip() for s in blok.split("\n")]
        if len(satirlar) >= 1 and all(s.startswith("|") for s in satirlar):
            govde_satir = [s for s in satirlar if not re.fullmatch(r"\|[\s:|-]+\|?", s)]
            ham = [[h.strip() for h in s.strip("|").split("|")] for s in govde_satir]
            # "^^" içeren hücre üstteki hücreyle birleşir (rowspan)
            span = [[1] * len(r) for r in ham]
            for i, r in enumerate(ham):
                for j, h in enumerate(r):
                    if h == "^^":
                        k = i - 1
                        while k >= 0 and (j >= len(ham[k]) or ham[k][j] == "^^"):
                            k -= 1
                        if k >= 0:
                            span[k][j] += 1
            satir_html = []
            for i, r in enumerate(ham):
                hucre = "".join((f'<td rowspan="{span[i][j]}">' if span[i][j] > 1 else "<td>") + satir_ici(h) + "</td>"
                                for j, h in enumerate(r) if h != "^^")
                satir_html.append(f"<tr>{hucre}</tr>")
            parcalar.append('<div class="tablo-kap"><table class="metin-tablo">' + "".join(satir_html) + "</table></div>")
            continue
        m = re.match(r"^(#{2,4}) (.*)$", blok, re.S)
        if m:
            seviye = len(m.group(1))
            parcalar.append(f"<h{seviye}>" + "<br>".join(satir_ici(x) for x in re.split(r"\s+#{2,4}\s+", m.group(2))) + f"</h{seviye}>")
            continue
        if blok.startswith("**") and re.match(r"^\*\*(?:GEÇİCİ |Geçici |EK |Ek )?(?:MADDE|Madde)", blok):
            sayac += 1
            no = re.search(r"\d+[/A-Za-z]*", blok)
            kimlik = "madde-" + (no.group(0).lower().replace("/", "-") if no else str(sayac))
            if "geçici" in blok[:15].lower():
                kimlik = "gecici-" + kimlik
            parcalar.append(f'<p class="madde" id="{kimlik}">{satir_ici(blok)}</p>')
            continue
        satir_html = []
        for s in (satirlara_bol(blok, hz) if hz else blok.split("\n")):
            ss = _sayi_satiri(s)
            satir_html.append(f'<span class="sayi-satir"><span>{satir_ici(ss[0])}</span><span>{satir_ici(ss[1])}</span></span>' if ss else satir_ici(s))
        sinif = f' class="h-{hz}{sol_sinif(blok) if hz == "sol" else ""}"' if hz else ""
        kh = kunye_html(satirlara_bol(blok, hz)) if hz == "sol" else None
        parcalar.append(f"<p{sinif}>" + (kh if kh else "<br>".join(satir_html)) + "</p>")
    # ardışık imza paragraflarını tek blokta topla
    html_metin = "\n".join(parcalar)
    for sinif in ("imza", "onay", "olur"):
        html_metin = re.sub(r'((?:<p class="h-%s">.*?</p>\n?)+)' % sinif, lambda m, c=sinif: f'<div class="{c}">' + m.group(1).replace(f' class="h-{c}"', '') + '</div>\n', html_metin)
    # Gereği / Bilgi bloklarını PDF'teki gibi yan yana göster
    html_metin = re.sub(r'(<p class="h-sol">(?:<strong>)?(?:Gereği|GEREĞİ)\s*:.*?</p>)\n(<p class="h-sol">(?:<strong>)?(?:Bilgi|BİLGİ)\s*:.*?</p>)',
                        r'<div class="iki-sutun">\1\n\2</div>', html_metin)
    return html_metin


def duz_bloklar(govde):
    """Word/PDF üretimi için (tip, metin) listesi."""
    govde = XML_DISI.sub("", govde)
    bloklar = [b.strip() for b in re.split(r"\n{2,}", bloklari_duzenle(govde)) if b.strip()]
    for blok, hz in zip(bloklar, hizalar(bloklar)):
        if hz:
            for s in satirlara_bol(blok, hz):
                ss = _sayi_satiri(s)
                yield ("p-sayi", ss) if ss else ("p-" + hz, _duz(s))
            continue
        satirlar = [s.strip() for s in blok.split("\n")]
        if all(s.startswith("|") for s in satirlar):
            hucreler = [[re.sub(r"\s*<br>\s*", " ", _MD_BAG.sub(r"\1", h.strip())) for h in s.strip("|").split("|")]
                        for s in satirlar if not re.fullmatch(r"\|[\s:|-]+\|?", s)]
            if hucreler:
                yield ("tablo", hucreler)
            continue
        if blok == "---":
            yield ("hr", "")
        elif blok.startswith("**Dipnotlar**"):
            yield ("h4", "Dipnotlar")
        elif re.match(r"^#{2,4} ", blok):
            for x in re.split(r"\s+#{2,4}\s+", blok.split(" ", 1)[1]):
                yield ("h" + str(len(blok.split(" ")[0])), x)
        elif blok.startswith("<small>"):
            yield ("dipnot", re.sub(r"</?small>", "", blok))
        else:
            blok = re.sub(r"</?sup>", "", blok)
            m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", blok, re.S)
            if m:
                yield ("madde", (m.group(1), m.group(2)))
            else:
                yield ("p", blok)


# Kitap adlarının tek biçimi (künye ve Hakkında'da gösterilir; veri dosyalarındaki eski yazımlar burada çevrilir)
KAYNAK_ADLARI = [
    (r"(?:T\.C\. )?Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı 2026 \(İkinci Güncelleme\)", "Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (2026, İkinci Güncelleme)"),
    (r"(?:T\.C\. )?Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı \((20\d\d)\)", r"Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (\1)"),
    (r"Halk Sağlığı Hizmetleri Mevzuat Kitabı \((20\d\d)\)", r"Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (\1)"),
    (r"Mevzuat Kitabı: Halk Sağlığı Hizmetleri İzleme ve Değerlendirme Personeli İçin \(HSGM, (20\d\d)\)", r"Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (\1)"),
    (r"^Mevzuat Kitabı \((20\d\d)\)", r"Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (\1)"),
    (r"Sağlık Mevzuatında 2020 Yılından Sonra Yapılan Değişiklikler \(Cemil Özcan & Mithat Temizer\)", "Özcan C., Temizer M. Sağlık Mevzuatında 2020 Yılından Sonra Yapılan Değişiklikler"),
    (r"Özcan C\. Halk Sağlığı, 2\. baskı", "Özcan C. Halk Sağlığı, 2. baskı"),
]


def kaynak_ad(s):
    s = str(s or "")
    for desen, yeni in KAYNAK_ADLARI:
        s = re.sub(desen, yeni, s)
    return s


def kunye(b):
    satirlar = [("Mevzuat Türü", TUR_TEKIL[b["tur"]])]
    if b.get("tarih"):
        satirlar.append(("Tarih", tarih_tr(b["tarih"])))
    if b.get("sayi"):
        satirlar.append(("Sayı / Numara", b["sayi"]))
    if b.get("rg_tarih") or b.get("rg_sayi"):
        satirlar.append(("Resmî Gazete", " – ".join(x for x in [tarih_tr(b.get("rg_tarih")), b.get("rg_sayi") and "Sayı: " + b["rg_sayi"]] if x)))
    if b.get("birim"):
        satirlar.append(("Yayımlayan Birim", b["birim"]))
    if dayanak_kaldirildi(b):
        satirlar.append(("Durum", "Dayanağı kaldırılmış (açıkça yürürlükten kaldırılmamıştır)"))
    elif ileri_yururluk(b):
        satirlar.append(("Durum", "Henüz yürürlükte değil"))
    elif b.get("durum"):
        satirlar.append(("Durum", b["durum"].capitalize()))
    if b.get("yururluk_tarihi"):
        satirlar.append(("Yürürlük Tarihi", tarih_tr(b["yururluk_tarihi"])))
    if b.get("konu") or b.get("konu_ek"):
        satirlar.append(("Açıklama", b.get("konu_ek") or b["konu"]))
    if b.get("kaynak"):
        satirlar.append(("Kaynak", kaynak_ad(b["kaynak"])))
    _onc = {o.get("kaynak") for o in b.get("onceki_metinler", [])}
    for k in b.get("diger_kaynaklar", []):
        if k not in _onc:
            satirlar.append(("Diğer kaynak", kaynak_ad(k)))
    if b.get("not"):
        satirlar.append(("Not", b["not"]))
    if b.get("ocr"):
        satirlar.append(("Aktarım", "Taranmış sayfalardan OCR ile aktarılmıştır; yazım hataları içerebilir."))
    return satirlar


# ---------------------------------------------------------------- şablon
def sayfa(baslik, icerik, kok="", aciklama="", yol=None):
    aciklama = aciklama or "Sağlık mevzuatı: kanun, yönetmelik, yönerge, genelge ve Sağlık Bakanlığı yazışmaları"
    ust_bilgi = ""
    if yol is not None:
        adres = SITE_URL + yol
        ust_bilgi = (f'\n<link rel="canonical" href="{e(adres)}">\n<meta property="og:type" content="article">\n'
                     f'<meta property="og:site_name" content="{SITE_ADI}">\n<meta property="og:title" content="{e(baslik)}">\n'
                     f'<meta property="og:description" content="{e(aciklama)}">\n<meta property="og:url" content="{e(adres)}">\n<meta property="og:locale" content="tr_TR">')
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)} | {SITE_ADI}</title>
<meta name="description" content="{e(aciklama)}">{ust_bilgi}
<link rel="stylesheet" href="{kok}assets/stil.css?v={STIL_SURUM}">
<link rel="icon" href="{kok}assets/simge.svg" type="image/svg+xml">
</head>
<body>
<a class="atla" href="#icerik">İçeriğe geç</a>
<header class="ust">
  <div class="kap ust-ic">
    <a class="logo" href="{kok}index.html"><img src="{kok}assets/simge.svg" alt="" width="40" height="40"><span><strong>Canlı Sağlık Mevzuatı</strong><small>Sağlık mevzuatı bilgi sistemi</small></span></a>
    <nav class="menu">
      <a href="{kok}index.html">Ana Sayfa</a>
      <a href="{kok}ara.html">Detaylı Arama</a>
      <a href="{kok}hakkinda.html">Hakkında</a>
    </nav>
  </div>
</header>
<main class="kap" id="icerik">
{icerik}
</main>
<button type="button" id="yukari" class="yukari" aria-label="Sayfa başına dön" title="Sayfa başına dön" hidden>↑</button>
<footer class="alt">
  <div class="kap">
    <p><strong>{SITE_ADI}</strong> — sağlıkla ilgili kanun, yönetmelik, yönerge, genelge ve Sağlık Bakanlığı yazışmalarını tek yerde toplar.</p>
    <p class="uyari">Bu site resmî bir kaynak değildir. Metinler derlenmiş kitaplardan ve resmî sitelerden aktarılmıştır; hukuki işlemlerde Resmî Gazete ve ilgili kurumun yayımladığı metin esas alınmalıdır.</p>
    <p class="ithaf"><em>Her zaman ufkumu açan Prof. Dr. Cemil Özcan'a en derin saygılarımla.</em></p>
  </div>
</footer>
<script src="{kok}assets/ara.js?v={ARA_SURUM}" defer></script>
</body>
</html>
"""


def _kaynak_etiketi(b, u):
    """Birden çok resmî kaynak varsa Resmî Gazete bağlantısının ne olduğunu söyleyen kısa not."""
    m = re.search(r"resmigazete\.gov\.tr/eskiler/\d{4}/\d{2}/(\d{4})(\d{2})(\d{2})", u)
    if not m:
        return ""
    t = "-".join(m.groups())
    kaldiran = _BELGE.get(_KIMLIK.get(b.get("kaldiran") or "", (0, 0))[1], {})
    if t == b.get("rg_tarih"):
        ad = "ilk yayım"
    elif t == kaldiran.get("rg_tarih") or (mulga(b) and t == b.get("son_degisiklik")):
        ad = "yürürlükten kaldıran düzenleme"
    elif re.search(rf"(?<!\d)0?{int(m[3])}[./]0?{int(m[2])}[./]{m[1]}", (b.get("govde") or "").rpartition("## DEĞİŞİKLİK LİSTESİ")[2]):
        ad = "değişiklik"
    else:
        ad = "Resmî Gazete"
    return f" ({ad}, {tarih_tr(t)})"


def belge_sayfasi(b):
    kok = "../../"
    k = "".join(f"<tr><th>{e(a)}</th><td>{e(v)}</td></tr>" for a, v in kunye(b))
    kaynaklar = [u for u in [b.get("kaynak_url")] + list(b.get("ek_kaynaklar") or []) if u]
    kaynaklar = list(dict.fromkeys(kaynaklar))
    if kaynaklar:
        # Değişiklik listesinde bağlantısı bulunan Resmî Gazete sayfaları künyede yinelenmez
        listede = (b.get("govde") or "").rpartition("## DEĞİŞİKLİK LİSTESİ")
        kaynaklar = kaynaklar[:1] + [u for u in kaynaklar[1:] if not (listede[1] and f"]({u})" in listede[2])]
        baglar = "<br>".join(f'<a href="{e(u)}" rel="noopener" target="_blank">{e(u)}</a>'
                             + (_kaynak_etiketi(b, u) if len(kaynaklar) > 1 else "") for u in kaynaklar)
        k += f'<tr><th>Resmî Kaynak</th><td>{baglar}</td></tr>'
    if b.get("onceki_metinler"):
        lis = "<br>".join(f'<a href="{kok}mevzuat/{e(o["tur"])}/{e(o["id"])}.html">{e(kaynak_ad(o.get("kaynak")) or "Önceki metin")}</a>'
                          for o in b["onceki_metinler"])
        k += f'<tr><th>Önceki Metin</th><td>{lis}</td></tr>'
    if b.get("guncel"):
        k += f'<tr><th>Güncel Metin</th><td><a href="{kok}mevzuat/{e(b["guncel"][0])}/{e(b["guncel"][1])}.html">{e(b["baslik"])}</a></td></tr>'
    def _bag(kimlik):
        if kimlik not in _KIMLIK:
            return ""
        tur_, k2 = _KIMLIK[kimlik]
        h = _BELGE.get(k2, {})
        ek = " / ".join(x for x in [tarih_tr(h.get("rg_tarih") or h.get("tarih")), h.get("rg_sayi")] if x)
        onek = "RG " if h.get("rg_tarih") or h.get("rg_sayi") else ""
        return f'<a href="{kok}mevzuat/{e(tur_)}/{e(k2)}.html">{e(h.get("baslik", k2))}</a>' + (f" ({onek}{e(ek)})" if ek else "")
    if b.get("kaldiran") and _bag(b["kaldiran"]):
        k += f'<tr><th>Yürürlükten Kaldıran</th><td>{_bag(b["kaldiran"])}</td></tr>'
    elif b.get("kaldiracak") and _bag(b["kaldiracak"]):
        k += f'<tr><th>Yürürlükten Kaldıracak</th><td>{_bag(b["kaldiracak"])}</td></tr>'
    if b["id"] in _DAY_HTML:
        k += f'<tr><th>Dayanak</th><td>{_DAY_HTML[b["id"]]}</td></tr>'
    geri = sorted((x for x in _DAY_GERI.get(b["id"], []) if x in _BELGE and x != b["id"]),
                  key=lambda x: (mulga(_BELGE[x]), sade(_BELGE[x]["baslik"])))
    if geri:
        lis = "".join(f"<li>{_bag(x)}{' <span class=\"rozet mulga\">mülga</span>' if mulga(_BELGE[x]) else ''}</li>" for x in geri)
        k += (f'<tr><th>Buna Dayanan Düzenlemeler</th><td><details><summary>{len(geri)} düzenleme</summary>'
              f'<ul class="dayanan">{lis}</ul></details></td></tr>')
    if b.get("yerine") and _bag(b["yerine"]):
        k += f'<tr><th>Yerine Geçen</th><td>{_bag(b["yerine"])}</td></tr>'
    onceki = [_bag(x["id"]) for x in _BELGE.values() if b["id"] in (_KIMLIK.get(x.get("yerine") or "", (0, 0))[1], _KIMLIK.get(x.get("kaldiran") or "", (0, 0))[1])]
    if ileri_yururluk(b):
        tarih = e(tarih_tr(b["yururluk_tarihi"]))
        onceki.extend(f'{_bag(x["id"])} (Yürürlükten kalkış: {tarih})'
                      for x in _BELGE.values() if x.get("kaldiracak") == b["id"] and not mulga(x))
    if onceki:
        k += ('<tr><th>Yürürlükten Kaldırdığı</th><td>' + "<br>".join(onceki) + '</td></tr>')
    if b.get("degistirdigi"):
        satir = []
        for d in b["degistirdigi"]:
            ad = e(d.get("ad", ""))
            if d.get("id") in _KIMLIK:
                tur_, kimlik = _KIMLIK[d["id"]]
                ad = f'<a href="{kok}mevzuat/{e(tur_)}/{e(kimlik)}.html">{ad}</a>'
            if d.get("url"):
                ad += f' — <a href="{e(d["url"])}" rel="noopener" target="_blank">mevzuat.gov.tr</a>'
            satir.append(f"<li>{ad}</li>")
        k += f'<tr><th>Değiştirdiği Mevzuat</th><td><ul>{"".join(satir)}</ul></td></tr>'
    if b.get("degisiklikler"):
        lis = "".join(f"<li>{e(tarih_tr(d.get('rg_tarih')))} {('RG ' + e(d.get('rg_sayi'))) if d.get('rg_sayi') else ''} {e(d.get('aciklama'))}</li>" for d in b["degisiklikler"])
        k += f"<tr><th>Değişiklikler</th><td><ul>{lis}</ul></td></tr>"
    if b.get("tur") in ("yonerge", "genelge") and _YON_DEGISTIREN.get(b["id"]):
        _turler = {d["tur"] for d in _YON_DEGISTIREN[b["id"]]}
        k += (f'<tr><th>Değiştiren {TUR_TEKIL[_turler.pop()] if len(_turler) == 1 else "Düzenleme"}</th><td>' + "<br>".join(_bag(d["id"]) for d in _YON_DEGISTIREN[b["id"]]) + '</td></tr>')
    birimler = b.get("birimler", [])
    etiket = "".join(
        (f'<a class="etiket birim" title="Bu birimin genelge ve yazıları" href="{kok}ara.html?birim={e(_ub.quote(t))}">{e(t)}</a>' if t in birimler
         else f'<a class="etiket" href="{kok}ara.html?q={e(_ub.quote(t))}">{e(t)}</a>') for t in b.get("etiketler", []))
    if b["tam_metin"]:
        indir = f"""<div class="indir">
  <a class="dugme word" href="{e(b['id'])}.docx" download>Word olarak indir</a>
  <a class="dugme pdf" href="{e(b['id'])}.pdf" download>PDF olarak indir</a>
  <button class="dugme yazdir" onclick="window.print()">Yazdır</button>
</div>"""
        _gh, _zv = zaman_isle(b, md_html(b["govde"]))
        govde = zaman_paneli(_zv) + f'<article class="metin" id="metin">{_gh}</article>'
        madde_git = ('<label class="madde-git">Madde <input type="number" id="madde-git" min="1" placeholder="no" aria-label="Madde numarasına git"></label>'
                     if len(re.findall(r'id="madde-\d+"', govde)) >= 5 else "")
        ara = ('<div class="metin-ara"><input type="search" id="metinde-ara" placeholder="Metin içinde ara…" aria-label="Metin içinde ara">'
               f'<span id="metinde-sonuc"></span>{madde_git}'
               '<span class="yazi-boyu" role="group" aria-label="Yazı boyutu"><button type="button" id="yazi-kucult" title="Yazıyı küçült" aria-label="Yazıyı küçült">A−</button>'
               '<button type="button" id="yazi-buyut" title="Yazıyı büyüt" aria-label="Yazıyı büyüt">A+</button></span></div>')
    else:
        indir = ""
        if b.get("kaynak_url"):
            indir = f'<div class="indir"><a class="dugme" href="{e(b["kaynak_url"])}" target="_blank" rel="noopener">Resmî kaynakta görüntüle</a></div>'
        govde = '<p class="bilgi">Bu mevzuatın tam metni henüz sisteme eklenmedi. Künye bilgileri ve resmî kaynağa bağlantı aşağıdadır.</p>'
        ara = ""
    mulga_serit = ""
    if mulga(b):
        yeni = _bag(b.get("yerine") or "") or _bag(b.get("kaldiran") or "")
        mulga_serit = ('<p class="mulga-serit"><strong>Bu düzenleme yürürlükte değildir.</strong>'
                       + (f" Yerine geçen ya da yürürlükten kaldıran düzenleme: {yeni}" if yeni else "") + "</p>\n")
    dk = dayanak_kaldirildi(b)
    if dk:
        guncel = _bag(dk["guncel_id"]) if dk.get("guncel_id") and _bag(dk["guncel_id"]) else ""
        fiil = dk.get("fiil", "yürürlükten kaldırılmıştır")
        mulga_serit += (f'<p class="dayanak-serit"><strong>Dayanağı {e(fiil)}.</strong> '
                        f'Bu düzenlemenin dayandığı {e(dk["dayanak"])}, {e(dk["kaldiran"])} {e(fiil)}.'
                        + (f' Konu bugün {e(dk["guncel"])} ile düzenlenmektedir' + (f" ({guncel})" if guncel else "") + "." if dk.get("guncel") else "")
                        + " Düzenleme açıkça yürürlükten kaldırılmadığı için sitede tarihsel bilgi olarak yer almaktadır; uygulamada güncel mevzuat esas alınmalıdır.</p>\n")
    if degistiren_yonerge(b):
        analar = [_bag(d["id"]) for d in b.get("degistirdigi") or [] if d.get("id") in _KIMLIK and _bag(d["id"])]
        tad = "genelge" if b["tur"] == "genelge" else "yönerge"
        mulga_serit += (f'<p class="dayanak-serit"><strong>Bu bir değişiklik {tad}sidir.</strong> Getirdiği değişiklikler, değiştirdiği {tad}nin '
                        'sayfasındaki değişiklik tablosunda gösterilir: ' + "; ".join(analar) + "</p>\n")
    guven = metin_turu(b)
    if guven:
        k += f'<tr><th>Metin</th><td><span class="guven {guven[0]}">{e(guven[1])}</span> — {e(guven[2])}</td></tr>'
    hata_url = ("https://github.com/rereprep/canli-saglik-mevzuati/issues/new?title=" + _ub.quote("Hata bildirimi: " + b["baslik"][:120])
                + "&body=" + _ub.quote(f"Sayfa: {SITE_URL}mevzuat/{b['tur']}/{b['id']}.html\n\nHatanın yeri ve doğrusu:\n"))
    eposta_url = ("mailto:" + ILETISIM + "?subject=" + _ub.quote("Canlı Sağlık Mevzuatı – Hata/öneri: " + b["baslik"][:120])
                  + "&body=" + _ub.quote(f"Sayfa: {SITE_URL}mevzuat/{b['tur']}/{b['id']}.html\n\nHatanın yeri ve doğrusu / önerim:\n"))
    k += (f'<tr><th>Hata bildir</th><td><a href="{e(eposta_url)}">Hata bildir / öneri gönder (e-posta)</a>'
          f' <span class="kucuk">· <a href="{e(hata_url)}" target="_blank" rel="noopener">GitHub üzerinden</a></span></td></tr>')
    icerik = f"""<nav class="yol"><a href="{kok}index.html">Ana Sayfa</a> › <a href="{kok}tur/{grup(b['tur'])}.html">{e(TUR_ADLARI[grup(b['tur'])])}</a></nav>
<h1 class="belge-baslik">{e(b['baslik'])}</h1>
{mulga_serit}{yz_kutu(b)}{indir}
<table class="kunye">{k}</table>
<div class="etiketler">{etiket}</div>
{ara}
{govde}"""
    return sayfa(b["baslik"], icerik, kok, belge_aciklamasi(b), yol=f"mevzuat/{b['tur']}/{b['id']}.html")


# ---------------------------------------------------------------- tarihe göre görüntüleme
SURUM_CIKTI = {}
_Z_NOT = re.compile(r"\((Değişik(?:lik)?|Degişik|Ek|Mülga|İptal)\b([^():]{0,60}?)(?::|(?=\s*\d))\s*([^()]{0,260}?)\)")
_Z_PAR = re.compile(r"\(([^()]{3,400})\)")
_Z_TUR = re.compile(r"^\s*(Değişik(?:lik)?|Degişik|Ek|Mülga|İptal|Yeniden düzenleme)\b([^():]{0,60}?)(?::|(?=\s*\d))\s*(.{0,260})$", re.S)
_Z_YNOT = re.compile(r"\((\d{1,2}/\d{1,2}/\d{4})/\d+\s+Yürürlük\s*:\s*(\d{1,2}/\d{1,2}/\d{4})\s*\)\s*(Mülga)?")
_Z_TARIH = re.compile(r"(?<![\d/.])(\d{1,2})\s*[./]\s*(\d{1,2})\s*[./]\s*((?:18|19|20)\d{2})(?!\d)")
_Z_BLOK = re.compile(r'<(p|h[2-4])((?: [^>]*)?)>(.*?)</\1>', re.S)
_Z_MADDE = re.compile(r"^\s*(?:GEÇİCİ |Geçici |EK |Ek )?(?:MADDE|Madde)\s*\d+[/A-Za-z]*(?:\s*(?:ila|ve|-)\s*\d+)?\s*[-–—.:]?\s*")
_Z_FIIL = re.compile(r"değiştiril|eklenmiş|eklenerek|çıkarıl|kaldırıl|iptal edil|ilga edil|mülga", re.I)


def _z_tarih(metin):
    for g, a, y in _Z_TARIH.findall(metin or ""):
        if 1 <= int(a) <= 12 and 1 <= int(g) <= 31:
            return f"{y}-{int(a):02d}-{int(g):02d}"
    return ""


def _z_duz(ic):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", ic)).split())


def _z_hucre_tarih(h):
    """Yürürlük hücresindeki tarih: parantez içindeki tarih öncelikli; birden çok belirsiz tarih varsa None."""
    m = re.search(r"\(([^()]*)\)", h)
    if m and _z_tarih(m.group(1)):
        return _z_tarih(m.group(1))
    t = [x for x in (_z_tarih(" ".join(y)) for y in [[g + "/" + a + "/" + yy] for g, a, yy in _Z_TARIH.findall(h)]) if x]
    return t[0] if len(set(t)) == 1 else None


def _z_yururluk_haritasi(govde_html):
    """Değişiklik listesi tablosundan değiştiren kanun/KHK/AYM kararı → yürürlük tarihi."""
    har = {}
    for tb in re.finditer(r'<table class="metin-tablo">(.*?)</table>', govde_html, re.S):
        for r in re.findall(r"<tr>(.*?)</tr>", tb.group(1), re.S):
            h = [_z_duz(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
            if len(h) < 2 or not re.search(r"Yürürlü", " ".join(_z_duz(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tb.group(1)[:3000], re.S)[:4])):
                continue
            t = _z_hucre_tarih(h[-1])
            if not t:
                continue
            if "AYM" in h[0] or "Anayasa" in h[0]:
                k = re.search(r"K\.?\s*:?\s*(\d{4}/\d+)", h[0])
                anahtar = "AYM" + k.group(1) if k else None
            elif re.search(r"KHK|Kanun Hükmünde", h[0]):
                k = re.search(r"(\d{2,4})", h[0])
                anahtar = "KHK" + k.group(1) if k else None
            else:
                k = re.match(r"\s*(\d{2,4})\s*$", h[0])
                anahtar = "K" + k.group(1) if k else None
            if anahtar:
                har[anahtar] = t
    return har


def _z_yur(metin, t, har):
    """Değişiklik notundaki/dipnottaki tarih kabul ya da karar tarihidir; yürürlük tarihi biliniyorsa onu döndürür."""
    if "Anayasa Mahkemesi" in metin:
        k = re.search(r"K\.?\s*:?\s*(\d{4}/\d+)", metin)
        if k and "AYM" + k.group(1) in har:
            return har["AYM" + k.group(1)]
        rg = re.search(r"(\d{1,2}/\d{1,2}/\d{4})\s*tarihli\s*ve\s*\d+\s*sayılı\s*Resm[îi]\s*Gazete", metin)
        if rg and not re.search(r"ay\s+sonra|yürürlüğe\s+girmek\s+üzere", metin):
            return _z_tarih(rg.group(1)) or t
        return t
    m = re.search(r"\d{4}\s*[-–]\s*(KHK[-/–\s]*)?(\d{3,4})\s*/\s*\d+", metin)
    if m:
        anahtar = ("KHK" if m.group(1) else "K") + m.group(2)
    else:
        m = re.search(r"(\d{3,4})\s*sayılı\s*(.{0,40})", metin)
        if not m or re.match(r"\s*Resm", m.group(2)):
            return t
        anahtar = ("KHK" if re.search(r"KHK|Kanun Hükmünde", m.group(2)) else "K") + m.group(1)
    return har.get(anahtar, t)


def zaman_isle(b, govde_html):
    """Metindeki değişiklik notlarını (Değişik/Ek/Mülga/İptal …) ve dipnotlardaki değişiklik açıklamalarını
    bloklara data-z olarak yazar; sayfadaki zaman çizelgesi için belge düzeyindeki veriyi döndürür."""
    tur = b.get("tur")
    bugun = turkiye_bugun().isoformat()
    bas = b.get("tarih") or b.get("rg_tarih") or ""
    bloklar = list(_Z_BLOK.finditer(govde_html))
    har = _z_yururluk_haritasi(govde_html)
    # dipnotlar: <small>[n] … </small>
    dipnot = {}
    for m in bloklar:
        if not m.group(3).lstrip().startswith("<small>"):
            continue
        for n, metin in re.findall(r"\[(\d{1,3})\]\s*(.*?)(?=\[\d{1,3}\]\s|$)", _z_duz(m.group(3))):
            olaylar = []
            for cumle in re.split(r"(?<=[.)])\s+(?=[A-ZÇĞİÖŞÜ0-9“\"])", metin):
                t = _z_tarih(cumle)
                yt = re.search(r"(\d{1,2}\s*[./]\s*\d{1,2}\s*[./]\s*\d{4})\s*tarihin(?:de|den)\s*(?:itibaren\s*)?(?:geçerli|yürürlüğe)", cumle)
                if yt and _z_tarih(yt.group(1)):
                    t = _z_tarih(yt.group(1))
                if t and _Z_FIIL.search(cumle) and bas[:4] <= t <= bugun:
                    k = "e" if re.search(r"eklen", cumle) and not re.search(r"değiştiril", cumle) else (
                        "i" if re.search(r"iptal edil", cumle) else "m" if re.search(r"çıkarıl|yürürlükten kaldırıl|ilga edil", cumle) else "d")
                    olaylar.append([t, k, "ibare" if "ibare" in cumle else "", 0, cumle])
                elif olaylar:
                    olaylar[-1][4] += " " + cumle
            for o in olaylar:
                o[0] = _z_yur(o[4], o[0], har)
            olaylar = [o for o in olaylar if bas[:4] <= o[0] <= bugun]
            if olaylar:
                dipnot[n] = olaylar
    cikti, son, hepsi = [], 0, set()
    for m in bloklar:
        ic = m.group(3)
        duz = _z_duz(ic)
        if ic.lstrip().startswith("<small>"):
            continue
        olay = []
        if tur != "genelge":
            etiket = _Z_MADDE.match(duz) if 'class="madde"' in m.group(2) else None
            bent = re.match(r"^\s*(?:\(\d+\)|[a-zçğıöşü]{1,3}\)|\d+[.)-]|[IVX]+[.-])?\s*", duz)
            sinir_m = etiket.end() if etiket else -9
            sinir_p = bent.end() if bent else 0
            for n in _Z_PAR.finditer(duz):
                parcalar = [x for x in n.group(1).split(";") if _Z_TUR.match(x)]
                if not parcalar:
                    continue
                bas_m, bas_p = n.start() <= sinir_m + 2, n.start() <= sinir_p + 2
                eklendi = False
                for x in parcalar:
                    tm = _Z_TUR.match(x)
                    t = _z_tarih(tm.group(3)) or _z_tarih(tm.group(2))
                    t = t and _z_yur(n.group(1) if "Anayasa" in x else x, t, har)
                    if not t or not (bas[:4] <= t <= bugun):
                        continue
                    k = {"E": "e", "M": "m", "İ": "i"}.get(tm.group(1)[0], "d")
                    kap = tm.group(2).strip().lower()
                    tam = not kap or kap.startswith("madde") or "başlığı ile" in kap
                    w = 1 if (bas_m and tam) else (2 if bas_p and not re.search(r"ibare|cümle|kelime", kap) else 0)
                    olay.append([t, k, kap, w, "(" + x.strip() + ")"])
                    eklendi = True
                if eklendi:  # ardışık notlar da madde/paragraf başındadır
                    if bas_m:
                        sinir_m = n.end()
                    if bas_p:
                        sinir_p = n.end()
            for n in _Z_YNOT.finditer(duz):
                t = _z_tarih(n.group(2)) or _z_tarih(n.group(1))
                if t and bas[:4] <= t <= bugun:
                    olay.append([t, "m" if n.group(3) else "d", "", 2 if n.start() <= sinir_p + 2 else 0, n.group(0)])
        for n in dict.fromkeys(re.findall(r"\[(\d{1,3})\]", duz)):
            olay += dipnot.get(n, [])
        if not olay:
            continue
        hepsi.update(o[0] for o in olay)
        veri = e(json.dumps([o[:4] + [o[4][:1500]] for o in olay], ensure_ascii=False))
        cikti.append(govde_html[son:m.start()])
        cikti.append(f"<{m.group(1)}{m.group(2)} data-z=\"{veri}\">{ic}</{m.group(1)}>")
        son = m.end()
    cikti.append(govde_html[son:])
    govde_html = "".join(cikti)
    # değişiklik listesi tabloları (mevzuat.gov.tr listesi, onay tabloları)
    liste = []
    for tb in re.finditer(r'<table class="metin-tablo">(.*?)</table>', govde_html, re.S):
        satirlar = [[_z_duz(h) for h in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)] for r in re.findall(r"<tr>(.*?)</tr>", tb.group(1), re.S)]
        if not satirlar or not re.search(r"Yürürlüğe Giriş|Onay tarihi|Değişen|Değişiklik|Resmî Gazete|Yayımlandığı", " ".join(satirlar[0] + (satirlar[1] if len(satirlar) > 1 else [])), re.I):
            continue
        for r in satirlar:
            tarihler = [x for x in (_z_hucre_tarih(h) or _z_tarih(h) for h in r[::-1]) if x]
            if not tarihler or "İlk" in " ".join(r):
                continue
            t = tarihler[0]
            if bas[:4] <= t <= bugun and t != bas:
                liste.append([t, " – ".join(h for h in r if h and not _Z_TARIH.fullmatch(h.strip()) and not re.fullmatch(r"\d+\.", h))[:300]])
    hepsi.update(x[0] for x in liste)
    # önceki ve sonraki sürümler (sitede ayrı kayıt olarak)
    onceki = []
    for x in _BELGE.values():
        if b["id"] in (_KIMLIK.get(x.get("yerine") or "", (0, 0))[1], _KIMLIK.get(x.get("kaldiran") or "", (0, 0))[1]) and x["id"] != b["id"]:
            onceki.append({"a": x["baslik"], "u": f"../{x['tur']}/{x['id']}.html", "b": x.get("tarih") or x.get("rg_tarih") or ""})
    sonraki = None
    k = b.get("yerine") or b.get("kaldiran")
    if k and k in _KIMLIK and mulga(b):
        h = _BELGE.get(_KIMLIK[k][1]) or {}
        sonraki = {"a": h.get("baslik", ""), "u": f"../{_KIMLIK[k][0]}/{_KIMLIK[k][1]}.html", "t": b.get("son_degisiklik") or h.get("rg_tarih") or h.get("tarih") or ""}
    noktalar = sorted({t for t in hepsi if t > bas} | ({bas} if bas else set()) | {o["b"] for o in onceki if o["b"]}
                      | ({sonraki["t"]} if sonraki and sonraki["t"] else set()))
    sv = surumleri_yukle(b) if b.get("tam_metin") else None
    if sv:
        SURUM_CIKTI[b["id"]] = sv
        noktalar = sorted(set(noktalar) | {x["t"] for x in sv})
    if len(noktalar) < 2 and not onceki and not sonraki:
        return govde_html, None
    return govde_html, {"v": 1 if sv else 0, "b": bas, "n": noktalar[-250:], "l": sorted(liste)[-300:], "o": onceki, "s": sonraki, "tur": TUR_TEKIL[tur]}


# ---------------------------------------------------------------- tarihli sürümler (RG değişiklik metinlerinden)
def surumleri_yukle(b):
    """kaynak-isleme/surum/<kimlik>.json + varsa ajan düzeltmesi (calisma/surum-is/<kimlik>/duzeltme.json)."""
    for kimlik in [b["id"]] + [i for _, i in b.get("eski_kimlikler", [])]:
        yol = KOK / "kaynak-isleme" / "surum" / f"{kimlik}.json"
        if yol.exists():
            break
    else:
        return None
    s = json.loads(yol.read_text(encoding="utf-8"))
    if len(s.get("surumler") or []) < 2:
        return None
    sys.path.insert(0, str(KOK / "araclar"))
    import surum_olustur as so
    if len(so.Belge(s["surumler"][0]["md"]).maddeler()) < 2:
        return None  # ilk metin okunamadı (ör. yalnız PDF yayımlanmış)
    dog = dict(s.get("dogrulama") or {})
    if len(dog) >= 3 and sum(dog.values()) / len(dog) < 0.25:
        return None  # ilk metin güvenilir biçimde kurulamadı (doğrulama çok düşük): eski metin gösterilmez
    duz_yol = KOK / "kaynak-isleme" / "surum" / "duzeltme" / f"{kimlik}.json"
    duz = json.loads(duz_yol.read_text(encoding="utf-8")).get("maddeler", {}) if duz_yol.exists() else {}
    cikti = []
    for v in s["surumler"]:
        # Elle kaynak karşılaştırmasıyla hazırlanmış tam sürüm: biçimini koru,
        # otomatik düzeltmelerin eski tarihli metni yeniden bozmasına izin verme.
        if v.get("elle"):
            cikti.append({"t": v["t"], "sayi": v.get("sayi"), "url": v.get("url"),
                          "ad": v.get("ad") or "", "ilk": v.get("tur") == "ilk",
                          "eksik": not v.get("url"), "elle": True, "belirsiz": 0, "hata": len(v.get("basarisiz") or []),
                          "not": v.get("not") or "", "ek_url": v.get("ek_url") or "",
                          "h": md_html(v["md"])})
            continue
        belge = so.Belge(v["md"])
        for k, kayitlar in duz.items():
            gecerli = [x for x in kayitlar if x["t"] <= v["t"]]
            if not gecerli:
                continue
            yeni = [so.temiz_p(p) for p in so.paragraflar(gecerli[-1]["md"])] if gecerli[-1]["md"] else []
            r = belge.madde(k)
            if r:
                belge.p[r[0]:r[1]] = yeni
            elif yeni:
                yer = so._ek_yeri(belge, k)
                belge.p[yer:yer] = yeni
        sirali = [m[0] for m in belge.maddeler()]
        belirsiz = set() if v.get("tur") == "ilk" else {k for k in sirali if not dog.get(k) and k not in duz}
        govde = "\n\n".join(("#### " + p) if so._baslik_mi(p) and not p.startswith("#") and len(p) < 120 else p for p in belge.p)
        h = md_html(govde)
        parcalar, n = [], 0
        for m in re.finditer(r'<p class="madde"', h):
            parcalar.append(m.start())
        for idx in reversed(range(min(len(parcalar), len(sirali)))):
            if sirali[idx] in belirsiz:
                yer = parcalar[idx]
                h = (h[:yer] + '<div class="zn belirsiz"><strong>Bu maddenin bu tarihteki metni kesinleştirilemedi.</strong> '
                     'Değişiklik metinleri otomatik uygulandı ancak sonuç bugünkü resmî metinle doğrulanamadı; yanlış olabilir.</div>'
                     + h[yer:].replace('<p class="madde"', '<p class="madde z-belirsiz"', 1))
        cikti.append({"t": v["t"], "sayi": v.get("sayi"), "url": v.get("url"), "ad": v.get("ad") or "",
                      "ilk": v.get("tur") == "ilk", "eksik": not v.get("url"), "belirsiz": len(belirsiz),
                      "hata": len(v.get("basarisiz") or []), "not": v.get("not") or "", "h": h})
    return cikti



def zaman_paneli(zv):
    if not zv:
        return ""
    sayi = len([t for t in zv["n"] if t > zv["b"]])
    veri = json.dumps(zv, ensure_ascii=False).replace("</", "<\\/")
    return f"""<details class="zaman" id="zaman"><summary>Tarihe göre görüntüle <span class="zaman-say">{sayi} değişiklik tarihi</span></summary>
<div class="zaman-ic">
<p class="zaman-acik">{"Bir tarih seçin: Resmî Gazete'deki ilk metin ve değişiklik metinlerinden kurulan, o tarihte yürürlükte olan metin gösterilir. Kutu kaldırılırsa güncel metin üzerinde sonradan değişen hükümler işaretlenir." if zv.get("v") else ""}{"" if zv.get("v") else "Bir tarih seçin: metin o tarihteki durumuna göre işaretlenir. Sonradan eklenen hükümler soluk, değişenler sarı, sonradan kaldırılanlar kırmızı çizgiyle gösterilir. Sitede yalnız güncel metin bulunduğundan, seçilen tarihteki eski metin ancak dipnotta yazılıysa ya da eski sürüm sitede ayrı kayıt olarak varsa görülebilir."}</p>
<div class="zaman-cizgi" id="zaman-cizgi" aria-hidden="true"></div>
<div class="zaman-denetim"><input type="range" id="zaman-kaydir" aria-label="Değişiklik tarihleri arasında gez">
<label>Tarih <input type="date" id="zaman-tarih"></label>
<button type="button" class="dugme" id="zaman-guncel">Güncel metin</button>
<label class="zaman-yalniz"><input type="checkbox" id="zaman-yalniz"> Yalnız işaretli hükümler</label>
{'<label class="zaman-yalniz"><input type="checkbox" id="zaman-goster" checked> O tarihteki metni göster</label>' if zv.get("v") else ""}</div>
<div id="zaman-durum" class="zaman-durum" aria-live="polite"></div>
<p class="zaman-not">Tarihler değişiklik notlarındaki tarihlerdir; kanunlarda çoğu zaman değiştiren kanunun kabul tarihi yazar, yürürlük tarihi farklı olabilir. Hukuki işlemlerde resmî metne bakınız.</p>
</div></details>
<script type="application/json" id="zaman-veri">{veri}</script>
"""


def metin_turu(b):
    """Okuyucuya metnin ne kadar güvenilir olduğunu söyleyen etiket: (sınıf, etiket, açıklama)."""
    if not b.get("tam_metin"):
        return None
    kay = b.get("kaynak", "")
    if b.get("ocr"):
        return ("ocr", "Taranmış belgeden okundu", "yazım hataları içerebilir; kaynak belgeyle karşılaştırınız.")
    if "mevzuat.gov.tr" in kay and "güncel" in kay:
        return ("guncel", "Güncel resmî metin", "mevzuat.gov.tr'den alınmıştır; değişiklikler işlenmiştir.")
    if "ilk yayımlanan" in kay:
        return ("ilk", "İlk yayım metni", "Resmî Gazete'de yayımlandığı hâlidir; sonraki değişiklikler işlenmemiş olabilir.")
    if "Resmî Gazete" in kay or "resmigazete" in (b.get("kaynak_url") or ""):
        if "## DEĞİŞİKLİK LİSTESİ" in (b.get("govde") or ""):
            return ("guncel", "Resmî Gazete metni", "listedeki değişiklikler işlenmiştir.")
        return ("ilk", "Resmî Gazete metni", "yayımlandığı hâlidir.")
    return ("kurum", "Kurum yayını", "ilgili kurumun yayımladığı metinden aktarılmıştır.")


def belge_aciklamasi(b):
    """Arama motorları ve paylaşım önizlemeleri için kısa açıklama."""
    if b.get("konu"):
        return b["konu"][:300]
    parca = [TUR_TEKIL[b["tur"]]]
    if b.get("sayi"):
        parca.append(f"Sayı: {b['sayi']}")
    if b.get("tarih"):
        parca.append(f"Tarih: {tarih_tr(b['tarih'])}")
    if b.get("rg_tarih"):
        parca.append(f"Resmî Gazete: {tarih_tr(b['rg_tarih'])}" + (f"/{b['rg_sayi']}" if b.get("rg_sayi") else ""))
    son = "Tam metin, Word ve PDF." if b.get("tam_metin") else "Künye ve resmî kaynak bağlantısı."
    return f"{b['baslik']} — {' · '.join(parca)}. {son}"[:300]


def birim_etiketle(belgeler):
    """Genelge ve resmî yazılara ilgili genel müdürlük / daire başkanlığı etiketlerini ekler (bkz. birimler.py)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from birimler import Birimler
    bulucu = Birimler(belgeler)
    for b in belgeler.values():
        if b["tur"] not in ("genelge", "yazi"):
            continue
        b["birimler"] = bulucu.etiketler(b)
        var = {sade(x) for x in b["birimler"]}
        b["etiketler"] = b["birimler"] + [t for t in b.get("etiketler", []) if sade(t) not in var]


def sirala_anahtar(b):
    # Son düzenlemeler: kararın tarihi daha eski olsa da yeni RG yayımı görünmelidir.
    return max(b.get("son_degisiklik") or "0000", b.get("rg_tarih") or "0000",
               b.get("tarih") or "0000")


RG_TURLERI = {"kanun", "khk", "cbk", "yonetmelik", "teblig", "tuzuk", "bkk", "ck"}


def tablo(belgeler, kok, son_tarih=False):
    # Resmî Gazete sütunu yalnız Resmî Gazete'de yayımlanan türlerin listelerinde görünür (tarih / sayı);
    # tüzük ve yönetmelik listelerinde Sayı sütunu gösterilmez
    rg_sutun = any(b["tur"] in RG_TURLERI and b.get("rg_tarih") for b in belgeler)
    sayi_sutun = not belgeler or any(b["tur"] not in ("tuzuk", "yonetmelik") for b in belgeler)
    sd_sutun = not son_tarih and any(b["tur"] in SD_TURLERI for b in belgeler)
    satirlar = []
    for b in belgeler:
        isaret = "" if b["tam_metin"] else ' <span class="rozet">künye</span>'
        if mulga(b):
            isaret += ' <span class="rozet mulga">mülga</span>'
        elif dayanak_kaldirildi(b):
            isaret += ' <span class="rozet dayanak">dayanağı kaldırılmış</span>'
        siralama_tarihi = b.get("tarih") or b.get("rg_tarih") or ""
        rg_metin = " / ".join(x for x in [tarih_tr(b.get("rg_tarih")), b.get("rg_sayi")] if x)
        rg = f"<td>{e(rg_metin)}</td>" if rg_sutun else ""
        sayi = f'<td>{e(b.get("sayi"))}</td>' if sayi_sutun else ""
        sd = b.get("son_degisiklik", "")
        gorunen_tarih = sirala_anahtar(b) if son_tarih else b.get("tarih")
        sdh = f"<td>{e(tarih_tr(sd))}</td>" if sd_sutun else ""
        birim_oz = f' data-birim="{e("|".join(b["birimler"]))}"' if b.get("birimler") else ""
        yz = YZ_NOT.get(b["id"]) if son_tarih else None
        # Belge özeti imza/yayım veya değişiklik tarihine bağlı değildir.
        # Tarihli değişiklik notunu ise yalnız listelenen değişiklik için göster.
        if yz and yz.get("not") and (yz.get("tur") in ("yeni", "ozet")
                                    or (yz.get("tur") == "degisiklik" and yz.get("tarih") == gorunen_tarih)):
            isaret += f'<div class="yz-satir"><span class="yz-rozet" title="Yapay zekâ notu">YZ</span> {e(yz["not"])}</div>'
        satirlar.append(
            f'<tr data-ad="{e(sade(b["baslik"]))}" data-tarih="{e(siralama_tarihi)}" data-son="{e(sd)}"{" data-mulga" if mulga(b) else ""}{" data-dayanak" if dayanak_kaldirildi(b) else ""}{birim_oz}>'
            f'<td><a href="{kok}mevzuat/{b["tur"]}/{e(b["id"])}.html">{e(b["baslik"])}</a>{isaret}</td>'
            f'<td>{e(TUR_TEKIL[b["tur"]])}</td><td>{e(tarih_tr(gorunen_tarih))}</td>{sdh}{sayi}{rg}</tr>')
    tarih_baslik = "Son değişiklik / yayım" if son_tarih else "Tarih"
    bas = (f"<th>Mevzuat Adı</th><th>Tür</th><th>{tarih_baslik}</th>" + ('<th data-kolon="son">Son Değişiklik</th>' if sd_sutun else "")
           + ("<th>Sayı</th>" if sayi_sutun else "") + ("<th>Resmî Gazete</th>" if rg_sutun else ""))
    return (f'<table class="liste"><thead><tr>{bas}</tr></thead><tbody>'
            + "".join(satirlar) + "</tbody></table>")


def ana_sayfa(belgeler):
    sayac = {t: 0 for t in TUR_ADLARI}
    belgeler = {k: b for k, b in belgeler.items() if not dizin_disinda(b)}
    for b in belgeler.values():
        sayac[grup(b["tur"])] += 1
    kartlar = "".join(
        f'<a class="kart" href="tur/{t}.html"><span class="sayi">{sayac[t]}</span><span>{e(ad)}</span></a>'
        for t, ad in TUR_ADLARI.items() if sayac[t])
    son = sorted((b for b in belgeler.values() if (b.get("rg_tarih") or b.get("tarih")) and not mulga(b) and not dayanak_kaldirildi(b)), key=sirala_anahtar, reverse=True)[:15]
    tam = sum(1 for b in belgeler.values() if b["tam_metin"])
    icerik = f"""<section class="kahraman">
  <h1>Sağlık mevzuatına tek noktadan ulaşın</h1>
  <p>Kanun, Cumhurbaşkanlığı kararnamesi, yönetmelik, yönerge, genelge ve Sağlık Bakanlığı yazışmaları. Toplam <strong>{len(belgeler)}</strong> kayıt, <strong>{tam}</strong> tam metin.</p>
  <form class="ana-ara" action="ara.html" method="get">
    <input type="search" name="q" placeholder="Mevzuat adı, sayı veya metin içinde ara…" aria-label="Ara" autofocus>
    <button type="submit">Ara</button>
  </form>
</section>
<section><h2>Mevzuat türleri</h2><div class="kartlar">{kartlar}</div></section>
<section><h2>Son düzenlemeler</h2>{tablo(son, "", son_tarih=True)}</section>"""
    return sayfa("Ana Sayfa", icerik, "")


def tur_sayfasi(tur, belgeler):
    liste = sorted((b for b in belgeler.values() if grup(b["tur"]) == tur and not dizin_disinda(b)), key=lambda b: sade(b["baslik"]))
    var_m, var_d = any(mulga(b) for b in liste), any(dayanak_kaldirildi(b) for b in liste)
    kutu_ad = "Mülga ve dayanağı kaldırılmış olanları göster" if var_m and var_d else ("Mülga olanları göster" if var_m else "Dayanağı kaldırılmış olanları göster")
    mulga_kutu = (f' <label class="mulga-sec"><input type="checkbox" id="mulga-goster" checked> {kutu_ad}</label>'
                  if var_m or var_d else "")
    sd_secenek = ('<option value="son-yeni">Son değişikliğe göre (yeniden eskiye)</option><option value="son-eski">Son değişikliğe göre (eskiden yeniye)</option>'
                  if any(b["tur"] in SD_TURLERI for b in liste) else "")
    birim_say = {}
    for b in liste:
        for x in b.get("birimler", []):
            birim_say[x] = birim_say.get(x, 0) + 1
    birim_kutu = ""
    if birim_say:
        gm = sorted((x for x in birim_say if not x.endswith("Dairesi Başkanlığı")), key=sade)
        da = sorted((x for x in birim_say if x.endswith("Dairesi Başkanlığı")), key=sade)
        sec = lambda xs: "".join(f'<option value="{e(x)}">{e(x)} ({birim_say[x]})</option>' for x in xs)
        birim_kutu = ('<label class="sirala birim-sec">Birim <select id="liste-birim" aria-label="Birime göre süz"><option value="">Tümü</option>'
                      f'<optgroup label="Genel müdürlükler ve başkanlıklar">{sec(gm)}</optgroup>'
                      + (f'<optgroup label="Daire başkanlıkları">{sec(da)}</optgroup>' if da else "") + "</select></label>")
    icerik = f"""<nav class="yol"><a href="../index.html">Ana Sayfa</a> › {e(TUR_ADLARI[tur])}</nav>
<h1>{e(TUR_ADLARI[tur])} <small>({len(liste)})</small></h1>
<div class="metin-ara"><input type="search" id="liste-suz" placeholder="Bu listede süz…" aria-label="Listede süz">
<label class="sirala">Sırala <select id="liste-sirala" aria-label="Sıralama">
<option value="ad">Ada göre (A–Z)</option><option value="yeni">Tarihe göre (yeniden eskiye)</option><option value="eski">Tarihe göre (eskiden yeniye)</option>{sd_secenek}
</select></label>{birim_kutu}{mulga_kutu}</div>
<p id="liste-bilgi" aria-live="polite"></p>
{tablo(liste, "../")}"""
    return sayfa(TUR_ADLARI[tur], icerik, "../")


def ara_sayfasi():
    turler = "".join(f'<label><input type="checkbox" name="tur" value="{t}" checked> {e(ad)}</label>' for t, ad in TUR_ADLARI.items() if t not in GRUP)
    icerik = f"""<nav class="yol"><a href="index.html">Ana Sayfa</a> › Detaylı Arama</nav>
<h1>Detaylı Arama</h1>
<form id="arama-formu" class="detayli">
  <div class="satir"><input type="search" id="q" name="q" placeholder='Aranacak ifade, ör. "aile hekimi" AND (sözleşme OR ödeme) NOT mülga' aria-label="Aranacak ifade">
  <button type="submit">Ara</button></div>
  <details class="arama-yardim"><summary>Gelişmiş arama: mantıksal operatörler</summary>
  <ul>
    <li><code>"aile hekimi"</code> — tırnak içindeki ifade aynen ve bu sırayla aranır.</li>
    <li><code>aşı AND çocuk</code> (ya da <code>VE</code>) — iki kelime birlikte geçmeli. Kelimeler arasına operatör yazılmazsa da AND sayılır.</li>
    <li><code>aşı OR bağışıklama</code> (ya da <code>VEYA</code>) — kelimelerden biri geçmesi yeterli.</li>
    <li><code>psikolog NOT klinik</code> (ya da <code>DEĞİL</code>, <code>-klinik</code>) — ikinci kelime geçmeyenler.</li>
    <li><code>(aşı OR bağışıklama) AND takvim</code> — ayraçla gruplanır. Operatörler BÜYÜK harfle yazılır; küçük harfli “ve”, “veya” sıradan kelime sayılır. Kelimeler başından eşleşir: “hekim” araması “hekimliği”ni de bulur.</li>
  </ul></details>
  <div class="satir secenek">
    <label><input type="radio" name="kapsam" value="baslik" checked> Mevzuat adında</label>
    <label><input type="radio" name="kapsam" value="metin"> Tam metinde</label>
    <label>Sayı <input type="text" id="sayi" size="10"></label>
    <label><input type="checkbox" id="mulga-ara" checked> Mülga ve dayanağı kaldırılmış olanlar dahil</label>
    <label class="birim-sec">Birim <select id="birim-ara" aria-label="Birime göre süz"><option value="">Tümü</option></select></label>
    <label>Yıl <input type="number" id="yil1" min="1900" max="2100" placeholder="başlangıç"> – <input type="number" id="yil2" min="1900" max="2100" placeholder="bitiş"></label>
  </div>
  <fieldset class="turler"><legend>Mevzuat türü</legend>{turler}</fieldset>
  <div class="satir secenek"><label class="sirala">Sırala <select id="sonuc-sirala" aria-label="Sonuç sıralaması">
  <option value="yeni">Tarihe göre (yeniden eskiye)</option><option value="eski">Tarihe göre (eskiden yeniye)</option><option value="ad">Ada göre (A–Z)</option>
  </select></label></div>
</form>
<p id="sonuc-bilgi"></p>
<div id="sonuclar"></div>"""
    return sayfa("Detaylı Arama", icerik, "")


# Hakkında sayfasındaki kaynak listesi: her kaydın kaynak satırı bu gruplardan birine düşer
KAYNAK_GRUPLARI = [
    ("Resmî kaynaklar", [
        ("Mevzuat Bilgi Sistemi (mevzuat.gov.tr)", "https://www.mevzuat.gov.tr/", r"Mevzuat Bilgi Sistemi|mevzuat\.gov\.tr"),
        ("Resmî Gazete (resmigazete.gov.tr)", "https://www.resmigazete.gov.tr/", r"Resm[iî] Gazete"),
        ("Elektronik Kamu Bilgi Yönetim Sistemi (KAYSİS), Çalışma ve Sosyal Güvenlik Bakanlığı mevzuat listesinde “Sağlık” etiketli düzenlemeler (kms.kaysis.gov.tr)", "https://kms.kaysis.gov.tr/Home/kurum/24304011", r"KAYSİS(?!\), Sağlık Bakanlığı)"),
        ("Elektronik Kamu Bilgi Yönetim Sistemi (KAYSİS), Sağlık Bakanlığı mevzuat listesi (kms.kaysis.gov.tr)", "https://kms.kaysis.gov.tr/Home/Kurum/24322010", r"KAYSİS\), Sağlık Bakanlığı"),
        ("TBMM kanun metinleri", "https://www.tbmm.gov.tr/", r"TBMM"),
        ("T.C. Sağlık Bakanlığı Halk Sağlığı Genel Müdürlüğü (hsgm.saglik.gov.tr)", "https://hsgm.saglik.gov.tr/tr/mevzuat.html", r"Halk Sağlığı Genel Müdürlüğü|(?<!a)hsgm\.saglik"),
        ("T.C. Sağlık Bakanlığı Sağlığın Geliştirilmesi Genel Müdürlüğü (sggm.saglik.gov.tr)", "https://sggm.saglik.gov.tr/", r"Sağlığın Geliştirilmesi Genel Müdürlüğü|sggm\.saglik"),
        ("T.C. Sağlık Bakanlığı Sağlık Hizmetleri Genel Müdürlüğü (shgm.saglik.gov.tr)", "https://shgm.saglik.gov.tr/", r"(?<![Aa])(?:SHGM|shgm\.saglik)"),
        ("T.C. Sağlık Bakanlığı Acil Sağlık Hizmetleri Genel Müdürlüğü (ashgm.saglik.gov.tr)", "https://ashgm.saglik.gov.tr/", r"ASHGM|ashgm\.saglik"),
        ("T.C. Sağlık Bakanlığı Kamu Hastaneleri Genel Müdürlüğü (khgm.saglik.gov.tr)", "https://khgm.saglik.gov.tr/", r"Kamu Hastaneleri Genel Müdürlüğü|khgm"),
        ("T.C. Sağlık Bakanlığı Yönetim Hizmetleri Genel Müdürlüğü (yhgm.saglik.gov.tr)", "https://yhgm.saglik.gov.tr/", r"Yönetim Hizmetleri Genel Müdürlüğü|yhgm"),
        ("Türkiye İlaç ve Tıbbi Cihaz Kurumu mevzuat sayfası (titck.gov.tr)", "https://www.titck.gov.tr/mevzuat", r"Tıbbi Cihaz Kurumu \(titck|titck\.gov"),
        ("T.C. Sağlık Bakanlığı mevzuat sayfası ve dosya arşivi (saglik.gov.tr)", "https://www.saglik.gov.tr/TR-10357/saglik-mevzuati.html", r"Sağlık Bakanlığı|saglik\.gov\.tr|Resmî kurum sitesi"),
    ]),
    ("Kitaplar ve derlemeler", [
        ("Özcan C. Halk Sağlığı, 2. baskı (Ekler: sağlık mevzuatı listeleri)", "", r"Özcan C\. Halk Sağlığı"),
        ("Özcan C., Temizer M. Sağlık Mevzuatında 2020 Yılından Sonra Yapılan Değişiklikler. İçinde: Türkiye Sağlık Raporu 2025, HASUDER Yayın No 2025/3", "https://avesis.istanbul.edu.tr/yayin/2c86669f-9cc1-4b62-8264-f62cd3f3ee9a/turkiye-saglik-raporu-2025/document.pdf#page=148", r"2020 Yılından Sonra"),
        ("Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (2026, İkinci Güncelleme)", KITAP_2026_2_URL, r"2026 \(İkinci Güncelleme\)"),
        ("Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (2026)", "https://dosyamerkez.saglik.gov.tr/Eklenti/53936/0/sb-yonergevegenelge2026pdf.pdf", r"Genelgeler Kitabı \(2026\)|Genelgeler Kitabı, 7"),
        ("Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (2025)", "https://dosyamerkez.saglik.gov.tr/Eklenti/50380/0/sbyonergevegenelge202520022025pdf.pdf", r"Genelgeler Kitabı \(2025\)|2025 Yönergeler Listesi"),
        ("Sağlık Bakanlığı Yönergeler ve Genelgeler Kitabı (2024)", "https://ohsad.org/wp-content/uploads/2024/10/sb-yonerge-ve-genelge-kitabi-2024.pdf", r"Genelgeler Kitabı \(2024\)"),
        ("Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (2026)", "https://hsgm.saglik.gov.tr/depo/birimler/aile-hekimligi-egitim-ve-izleme-db/Dokumanlar/Mevzuat/mevzuat-kitabi.pdf", r"Mevzuat Kitabı \(2026\)"),
        ("Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (2025)", "https://hsgm.saglik.gov.tr/depo/MEVZUAT_KITABI_2025.pdf", r"Mevzuat Kitabı \(2025\)"),
        ("Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (2022)", "https://hsgm.saglik.gov.tr/depo/birimler/aile-hekimligi-egitim-ve-izleme-db/Dokumanlar/Rehberler/MEVZUAT_KITABI_2022.pdf", r"Mevzuat Kitabı \(2022\)"),
        ("Halk Sağlığı Genel Müdürlüğü Mevzuat Kitabı (2020) — resmî adreste artık bulunmadığı için Scribd kopyası", "https://www.scribd.com/document/674422104/Halk-Sa%C4%9Fl%C4%B1%C4%9F%C4%B1-Genel-M%C3%BCd%C3%BCrl%C3%BC%C4%9F%C3%BC-2020-Mevzuat-Kitab%C4%B1-Halk-Sa%C4%9Fl%C4%B1%C4%9F%C4%B1-Hizmetleri-%C4%B0zleme-ve-De%C4%9Ferlendirme-Personeli-icin", r"HSGM, 2020|Mevzuat Kitabı \(2020\)"),
    ]),
    ("İkincil kaynaklar (resmî metne ulaşılamayan birkaç kayıt için; resmî yayın değildir)", [
        ("lexpera.com.tr, memurlar.net, ttb.org.tr, mevzuat.wiki, saglikaktuel.com, portal.aifd.org.tr", "", r"lexpera|memurlar\.net|ttb\.org|mevzuat\.wiki|saglikaktuel|aifd|resmî yayın değildir"),
    ]),
    ("Başka düzenlemedeki atıftan oluşturulan künyeler", [
        ("Metni bulunamayan mülga ya da değiştirilmiş düzenlemeler; künye, onları kaldıran veya değiştiren düzenlemedeki atıftan alınmıştır", "", r"atıf"),
    ]),
]


def _kaynak_grubu(k):
    import re as _r
    for gi in (3, 2, 1, 0):  # özelden genele: atıf, ikincil, kitap, resmî site
        for oi, (_, _, desen) in enumerate(KAYNAK_GRUPLARI[gi][1]):
            if _r.search(desen, k):
                return gi, oi
    return None


def hakkinda_sayfasi(belgeler):
    say = {}
    for b in belgeler.values():
        bul = {_kaynak_grubu(str(k)) for k in [b.get("kaynak")] + list(b.get("diger_kaynaklar", [])) if k}
        for x in bul - {None}:
            say[x] = say.get(x, 0) + 1
    bolumler = []
    for gi, (gad, ogeler) in enumerate(KAYNAK_GRUPLARI):
        lis = ""
        for oi, (ad, url, _) in enumerate(ogeler):
            n = say.get((gi, oi), 0)
            if not n:
                continue
            adh = f'<a href="{e(url)}" rel="noopener" target="_blank">{e(ad)}</a>' if url else e(ad)
            lis += f'<li>{adh} <span class="kucuk">({n} kayıt)</span></li>'
        if lis:
            bolumler.append(f"<h3>{e(gad)}</h3><ul>{lis}</ul>")
    lis = "".join(bolumler)
    icerik = f"""<h1>Hakkında</h1>
<p class="ithaf-buyuk"><em>Her zaman ufkumu açan Prof. Dr. Cemil Özcan'a en derin saygılarımla.</em></p>
<p>Siteyi düzenleyen: <strong>Mithat Temizer</strong> — <a href="mailto:{ILETISIM}">{ILETISIM}</a></p>
<p>Canlı Sağlık Mevzuatı, mevzuat.gov.tr örneğinde olduğu gibi sağlık alanındaki düzenlemeleri tek yerde toplamayı amaçlar. Resmî Gazete'de yayımlanan kanun ve yönetmeliklerin yanında, Resmî Gazete'de yayımlanmadığı için ulaşılması güç olan yönerge, genelge ve Sağlık Bakanlığı yazışmalarını da içerir.</p>
<p>Her tam metinli belge Word (.docx) ve PDF olarak indirilebilir. Tam metni henüz eklenmemiş kayıtlarda künye ve resmî kaynağa bağlantı yer alır.</p>
<h2>Kaynaklar <span class="h2-not">(her mevzuattaki kaynak kısmından derlenerek oluşturulmuştur)</span></h2><p class="kucuk">Her mevzuatın sayfasındaki künyede, metnin alındığı kaynak ve bağlantısı ayrıca yazılıdır.</p>{lis}
<h2>Yapay zekâ kullanımı beyanı</h2><p>Bu sitenin hazırlanmasında ve güncellenmesinde yapay zekâ araçlarından yararlanılmıştır. Yapay zekâ; mevzuat metinlerinin kaynaklardan aktarılmasında, taranmış belgelerin görüntüden okunmasında (OCR) ve okuma hatalarının düzeltilmesinde, tarih, sayı ve dayanak gibi künye bilgilerinin çıkarılmasında, değişikliklerin ana metinlere ve değişiklik tablolarına işlenmesinde, sitenin yazılımında ve mevzuat sayfalarındaki “YZ” işaretli kısa özet notlarının yazılmasında kullanılmıştır.</p><p>Yapay zekâ çıktıları Resmî Gazete, mevzuat.gov.tr ve Bakanlık yayınları gibi kaynaklarla karşılaştırılarak denetlenmeye çalışılmıştır; yine de aktarım ve yorum hataları bulunabilir. “YZ” notları mevzuatın yerine geçmez. İçeriğin seçimi, düzenlenmesi ve yayımlanmasından siteyi düzenleyen sorumludur.</p>
<h2>Uyarı</h2><p>Metinler basılı derlemelerden otomatik olarak aktarılmıştır ve aktarım hataları içerebilir. Güncel ve bağlayıcı metin için Resmî Gazete ve ilgili kurumun yayını esas alınmalıdır. Gözden kaçan bir mevzuatı, hatayı ya da önerinizi <a href="mailto:{ILETISIM}?subject=Canl%C4%B1%20Sa%C4%9Fl%C4%B1k%20Mevzuat%C4%B1%20%E2%80%93%20Bildirim">{ILETISIM}</a> adresine yazabilirsiniz. Her mevzuat sayfasındaki “Hata bildir / öneri gönder” bağlantısı, e-postayı o sayfanın adıyla birlikte hazırlar. GitHub kullananlar depoda konu (issue) da açabilir.</p>
<p class="kucuk">Son güncelleme: {turkiye_bugun().strftime('%d.%m.%Y')}</p>"""
    return sayfa("Hakkında", icerik, "")


# ---------------------------------------------------------------- Word / PDF
def word_uret(b, hedef):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.shared import Pt, RGBColor

    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11)
    for s in d.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Pt(64)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(b["baslik"].upper())
    r.bold = True
    r.font.size = Pt(13)
    t = d.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    for a, v in kunye(b):
        h = t.add_row().cells
        h[0].text, h[1].text = a, v
        for c in h:
            for pp in c.paragraphs:
                for rr in pp.runs:
                    rr.font.size = Pt(9)
        h[0].paragraphs[0].runs[0].bold = True
    d.add_paragraph()
    for tip, metin in duz_bloklar(b["govde"]):
        if tip == "hr":
            continue
        if tip in ("h2", "h3"):
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(metin).bold = True
        elif tip == "h4":
            p = d.add_paragraph()
            p.add_run(metin).bold = True
            p.paragraph_format.space_after = Pt(0)
        elif tip == "madde":
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            word_ekle(p, metin[0] + " ", koyu_hep=True)
            word_ekle(p, metin[1])
            p.paragraph_format.first_line_indent = Pt(28)
        elif tip == "tablo":
            n = max(len(r) for r in metin)
            tb = d.add_table(rows=len(metin), cols=n)
            tb.style = "Table Grid"
            for i, satir in enumerate(metin):
                for j in range(n):
                    h = satir[j] if j < len(satir) else ""
                    if h == "^^" and i > 0:   # üstteki hücreyle birleşik
                        try:
                            tb.cell(i - 1, j).merge(tb.cell(i, j))
                        except Exception:
                            pass
                        continue
                    hp = tb.cell(i, j).paragraphs[0]
                    word_ekle(hp, "" if h == "^^" else h, koyu_hep=(i == 0))
                    for r in hp.runs:
                        r.font.size = Pt(8.5 if n <= 5 else 7)
            d.add_paragraph()
        elif tip == "dipnot":
            p = d.add_paragraph()
            r = p.add_run(metin)
            r.font.size = Pt(8)
            r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
        elif tip == "p-sayi":
            p = d.add_paragraph()
            p.paragraph_format.tab_stops.add_tab_stop(d.sections[0].page_width - d.sections[0].left_margin - d.sections[0].right_margin, WD_TAB_ALIGNMENT.RIGHT)
            p.add_run(metin[0] + "\t" + metin[1])
            p.paragraph_format.space_after = Pt(0)
        elif tip.startswith("p-"):
            p = d.add_paragraph(metin)
            p.alignment = {"p-orta": WD_ALIGN_PARAGRAPH.CENTER, "p-sag": WD_ALIGN_PARAGRAPH.RIGHT, "p-imza": WD_ALIGN_PARAGRAPH.RIGHT, "p-olur": WD_ALIGN_PARAGRAPH.CENTER}.get(tip, WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.space_after = Pt(0) if tip in ("p-sol", "p-imza", "p-orta", "p-onay", "p-olur") else p.paragraph_format.space_after
        else:
            p = d.add_paragraph()
            word_ekle(p, metin)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Pt(28)
    p = d.add_paragraph()
    r = p.add_run(f"Bu belge {SITE_ADI} sitesinden alınmıştır. Resmî metin için Resmî Gazete ve ilgili kurum yayını esas alınmalıdır.")
    r.italic = True
    r.font.size = Pt(8)
    d.core_properties.title = b["baslik"]
    d.save(hedef)


_FONT = None


def font_kaydet():
    global _FONT
    if _FONT:
        return _FONT
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.fonts import addMapping
    L = "/usr/share/fonts/truetype/liberation/LiberationSerif-"
    T = "/System/Library/Fonts/Supplemental/Times New Roman"
    J = "/usr/share/fonts/truetype/dejavu/DejaVuSerif"
    adaylar = [
        (L + "Regular.ttf", L + "Bold.ttf", L + "Italic.ttf", L + "BoldItalic.ttf"),
        (T + ".ttf", T + " Bold.ttf", T + " Italic.ttf", T + " Bold Italic.ttf"),
        (J + ".ttf", J + "-Bold.ttf", J + "-Italic.ttf", J + "-BoldItalic.ttf"),
        (J + ".ttf", J + "-Bold.ttf", J + ".ttf", J + "-Bold.ttf"),
    ]
    for normal, kalin, italik, kalin_italik in adaylar:
        if all(Path(x).exists() for x in (normal, kalin, italik, kalin_italik)):
            pdfmetrics.registerFont(TTFont("Govde", normal))
            pdfmetrics.registerFont(TTFont("Govde-Kalin", kalin))
            pdfmetrics.registerFont(TTFont("Govde-Italik", italik))
            pdfmetrics.registerFont(TTFont("Govde-KalinItalik", kalin_italik))
            addMapping("Govde", 0, 0, "Govde")
            addMapping("Govde", 1, 0, "Govde-Kalin")
            addMapping("Govde", 0, 1, "Govde-Italik")
            addMapping("Govde", 1, 1, "Govde-KalinItalik")
            _FONT = "Govde"
            return _FONT
    raise SystemExit("Türkçe karakter destekli bir TTF yazı tipi bulunamadı (Liberation veya DejaVu kurun).")


def pdf_uret(b, hedef):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, HRFlowable

    f = font_kaydet()
    duz = ParagraphStyle("g0", fontName=f, fontSize=10.5, leading=14, alignment=TA_JUSTIFY, spaceAfter=5)
    govde = ParagraphStyle("g", parent=duz, firstLineIndent=1.25 * cm, spaceAfter=0)
    baslik = ParagraphStyle("b", parent=duz, fontName=f + "-Kalin", fontSize=13, leading=17, alignment=TA_CENTER, spaceAfter=10)
    ara = ParagraphStyle("a", parent=duz, fontName=f + "-Kalin", alignment=TA_CENTER, spaceBefore=6)
    alt = ParagraphStyle("h4", parent=duz, fontName=f + "-Kalin", spaceAfter=1, spaceBefore=4)
    dip = ParagraphStyle("d", parent=duz, fontSize=8, leading=10, textColor=colors.HexColor("#444444"))
    kucuk = ParagraphStyle("k", parent=duz, fontSize=8.5, leading=11, alignment=0)
    solst = ParagraphStyle("sol", parent=duz, alignment=0, spaceAfter=1)
    ortast = ParagraphStyle("orta", parent=duz, alignment=TA_CENTER, spaceAfter=1)
    sagst = ParagraphStyle("sag", parent=duz, alignment=2, spaceAfter=1)
    imzast = ParagraphStyle("imza", parent=duz, alignment=TA_CENTER, leftIndent=9 * cm, spaceAfter=0)
    onayst = ParagraphStyle("onay", parent=duz, alignment=TA_CENTER, rightIndent=9 * cm, spaceAfter=0)
    olurst = ParagraphStyle("olur", parent=duz, alignment=TA_CENTER, spaceAfter=0)

    def x(s):
        return html.escape(s, quote=False)

    akis = [Paragraph(x(b["baslik"].upper()), baslik)]
    t = Table([[Paragraph("<b>" + x(a) + "</b>", kucuk), Paragraph(x(v), kucuk)] for a, v in kunye(b)], colWidths=[4 * cm, 12.5 * cm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                           ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef2f7")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    akis += [t, Spacer(1, 10)]
    onceki = None; hitap = False; ilgi_son = False
    for tip, metin in duz_bloklar(b["govde"]):
        SATIR = 14  # 1 satır (10,5 pt yazı, 14 pt satır aralığı)
        IMZALAR = ("p-imza", "p-onay", "p-olur")
        if onceki is not None and tip in IMZALAR and onceki not in IMZALAR:
            akis.append(Spacer(1, 3 * SATIR))
        elif onceki is not None and (tip in IMZALAR or onceki in IMZALAR) and tip != onceki:
            akis.append(Spacer(1, 2 * SATIR))
        elif tip == "p-orta" and onceki in ("p-sol", "p-sayi"):
            akis.append(Spacer(1, 2 * SATIR)); hitap = True
        elif tip in ("p-sol", "p-sayi") and onceki == "p-orta":
            akis.append(Spacer(1, 2 * SATIR))
        elif onceki == "p-orta" and tip != "p-orta" and hitap:
            akis.append(Spacer(1, 2 * SATIR)); hitap = False
        elif onceki == "p-sol" and tip not in ("p-sol", "p-sayi") and ilgi_son:
            akis.append(Spacer(1, SATIR))
        ilgi_son = tip == "p-sol" and bool(re.match(r"^(İlgi|İLGİ)\b", metin if isinstance(metin, str) else "")) or (ilgi_son and tip == "p-sol")
        onceki = tip
        if tip == "hr":
            akis.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey, spaceBefore=6, spaceAfter=6))
        elif tip in ("h2", "h3"):
            akis.append(Paragraph(x(metin), ara))
        elif tip == "h4":
            akis.append(Paragraph(x(metin), alt))
        elif tip == "madde":
            akis.append(Paragraph(f"<b>{pdf_bicim(metin[0])}</b> {pdf_bicim(metin[1])}", govde))
        elif tip == "tablo":
            n = max(len(r) for r in metin)
            hst = ParagraphStyle("th", parent=kucuk, fontSize=8.5 if n <= 5 else 6.5, leading=10.5 if n <= 5 else 8)
            veri, birlesim = [], []
            for i, satir in enumerate(metin):
                sira = []
                for j in range(n):
                    h = satir[j] if j < len(satir) else ""
                    if h == "^^":
                        k = i - 1
                        while k > 0 and (j < len(metin[k]) and metin[k][j] == "^^"):
                            k -= 1
                        birlesim.append(("SPAN", (j, k), (j, i)))
                        h = ""
                    sira.append(Paragraph(("<b>%s</b>" % pdf_bicim(h)) if i == 0 else pdf_bicim(h), hst))
                veri.append(sira)
            # sütun genişlikleri içerik uzunluğuna göre (en az 1,2 cm)
            uzunluk = [max(8, max(min(len(r[j]) if j < len(r) else 0, 60) for r in metin)) for j in range(n)]
            toplam = sum(uzunluk)
            gen = [max(1.2 * cm, 16.5 * cm * u / toplam) for u in uzunluk]
            olcek = 16.5 * cm / sum(gen)
            tb = Table(veri, colWidths=[g * olcek for g in gen], repeatRows=1 if len(veri) > 1 else 0, splitByRow=1)
            tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2f7")),
                                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                    ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)] + birlesim))
            akis += [tb, Spacer(1, 6)]
        elif tip == "dipnot":
            akis.append(Paragraph(x(metin), dip))
        elif tip == "p-sayi":
            st = Table([[Paragraph(x(metin[0]), solst), Paragraph(x(metin[1]), sagst)]], colWidths=[12.1 * cm, 4 * cm], hAlign="LEFT")
            st.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
            akis.append(st)
        elif tip.startswith("p-"):
            akis.append(Paragraph(x(metin), {"p-orta": ortast, "p-sag": sagst, "p-imza": imzast, "p-onay": onayst, "p-olur": olurst}.get(tip, solst)))
        else:
            akis.append(Paragraph(pdf_bicim(metin), govde))

    def altbilgi(c, d):
        c.saveState()
        c.setFont(f, 7.5)
        c.setFillColor(colors.grey)
        c.drawString(2 * cm, 1.2 * cm, f"{SITE_ADI} — resmî metin için Resmî Gazete ve ilgili kurum yayını esas alınmalıdır.")
        c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, str(d.page))
        c.restoreState()

    doc = SimpleDocTemplate(str(hedef), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2 * cm,
                            bottomMargin=2 * cm, title=b["baslik"], author=SITE_ADI)
    doc.build(akis, onFirstPage=altbilgi, onLaterPages=altbilgi)


# ---------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hizli", action="store_true", help="Word/PDF dosyalarını üretme")
    a = ap.parse_args()
    belgeler = belgeleri_oku()
    birim_etiketle(belgeler)
    dayanaklari_hazirla(belgeler)
    if CIKTI.exists():
        shutil.rmtree(CIKTI)
    (CIKTI / "tur").mkdir(parents=True)
    shutil.copytree(KOK / "site" / "assets", CIKTI / "assets")
    (CIKTI / ".nojekyll").write_text("")

    dizin, metin_dizin = [], []
    hatalar = []
    for i, b in enumerate(sorted(belgeler.values(), key=lambda b: sade(b["baslik"]))):
        klasor = CIKTI / "mevzuat" / b["tur"]
        klasor.mkdir(parents=True, exist_ok=True)
        (klasor / f"{b['id']}.html").write_text(belge_sayfasi(b), encoding="utf-8")
        if b["id"] in SURUM_CIKTI:
            (CIKTI / "surum").mkdir(exist_ok=True)
            (CIKTI / "surum" / f"{b['id']}.json").write_text(json.dumps(SURUM_CIKTI.pop(b["id"]), ensure_ascii=False), encoding="utf-8")
        eskiler = list(b.get("eski_kimlikler", []))
        if b.get("eski_tur") and b["eski_tur"] != b["tur"]:  # türü değiştirilen kaydın eski adresi
            eskiler.append((b["eski_tur"], b["id"]))
        onceki_idler = set()
        for o in b.get("onceki_metinler", []):
            onceki_idler.add(o["id"])
            ob = dict(b, id=o["id"], tur=o["tur"], govde=o["govde"], kaynak=o.get("kaynak", ""), kaynak_url=o.get("kaynak_url", ""),
                      ocr=o.get("ocr"), duzeltildi=o.get("duzeltildi"), diger_kaynaklar=[], ek_kaynaklar=[], onceki_metinler=[], eski_kimlikler=[],
                      degisiklikler=[], guncel=(b["tur"], b["id"]),
                      not_="")
            ob["not"] = ("Bu sayfa belgenin önceki metnidir; sonraki değişiklikler işlenmemiştir. "
                         "Güncel metin için aşağıdaki bağlantıya bakınız.")
            ok = CIKTI / "mevzuat" / o["tur"]
            ok.mkdir(parents=True, exist_ok=True)
            (ok / f"{o['id']}.html").write_text(belge_sayfasi(ob), encoding="utf-8")
            if not a.hizli:
                for ad, uretici in (("docx", word_uret), ("pdf", pdf_uret)):
                    try:
                        uretici(ob, ok / f"{o['id']}.{ad}")
                    except Exception as hata:
                        hatalar.append(f"{o['id']}.{ad}: {hata}")
        for eski_tur, eski_id in eskiler:
            if eski_id in onceki_idler:
                continue
            # Birleştirilen kopyaların adresleri çalışmaya devam etsin
            hedef_klasor = CIKTI / "mevzuat" / eski_tur
            hedef_klasor.mkdir(parents=True, exist_ok=True)
            yeni = f"../{b['tur']}/{b['id']}.html"
            (hedef_klasor / f"{eski_id}.html").write_text(
                f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={yeni}">'
                f'<link rel="canonical" href="{yeni}"><a href="{yeni}">{e(b["baslik"])}</a>', encoding="utf-8")
        if b["tam_metin"] and not a.hizli:
            for ad, uretici in (("docx", word_uret), ("pdf", pdf_uret)):
                try:
                    uretici(b, klasor / f"{b['id']}.{ad}")
                except Exception as hata:  # tek belge yüzünden yayın durmasın
                    hatalar.append(f"{b['id']}.{ad}: {hata}")
        if dizin_disinda(b):  # doğrudan belge adresi korunur, arama dizinine alınmaz
            continue
        dizin.append({"i": b["id"], "b": b["baslik"], "t": b["tur"], "d": b.get("tarih", ""), "s": b.get("sayi", ""),
                      "r": b.get("rg_tarih", ""), "rs": b.get("rg_sayi", ""), "k": b.get("konu", ""), "x": 1 if mulga(b) else 0,
                      **({"y": 1} if dayanak_kaldirildi(b) else {}),
                      "e": b.get("etiketler", []), "m": 1 if b["tam_metin"] else 0, **({"u": b["birimler"]} if b.get("birimler") else {})})
        if b["tam_metin"]:
            duz = re.sub(r"[*#<>/]|small", " ", re.sub(r"</?i>", "", b["govde"]))
            duz = re.sub(r"([.…_\-=])\1{3,}", r"\1\1\1", duz)  # nokta/çizgi dizilerini kısalt
            metin_dizin.append({"i": b["id"], "x": re.sub(r"\s+", " ", duz)})
        if (i + 1) % 50 == 0:
            print(f"  {i + 1} belge işlendi", flush=True)

    (CIKTI / "assets" / "dizin.json").write_text(json.dumps(dizin, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # Tam metin araması için metinler ~2 MB'lık parçalara bölünür; tarayıcı parçaları sırayla indirip tarar
    parca_klasor = CIKTI / "assets" / "metin"
    parca_klasor.mkdir(parents=True, exist_ok=True)
    parcalar, simdiki, boyut = [], [], 0
    for m in metin_dizin:
        simdiki.append(m)
        boyut += len(m["x"].encode("utf-8"))
        if boyut > 2_000_000:
            parcalar.append(simdiki)
            simdiki, boyut = [], 0
    if simdiki:
        parcalar.append(simdiki)
    for n, p in enumerate(parcalar):
        (parca_klasor / f"{n}.json").write_text(json.dumps(p, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (parca_klasor / "parca.json").write_text(json.dumps({"n": len(parcalar), "s": SITE_SURUM}), encoding="utf-8")
    (CIKTI / "index.html").write_text(ana_sayfa(belgeler), encoding="utf-8")
    (CIKTI / "ara.html").write_text(ara_sayfasi(), encoding="utf-8")
    (CIKTI / "hakkinda.html").write_text(hakkinda_sayfasi(belgeler), encoding="utf-8")
    # 404 sayfası, site haritası ve robots.txt
    kok404 = "/" + SITE_URL.rstrip("/").split("/")[-1] + "/"
    (CIKTI / "404.html").write_text(sayfa("Sayfa bulunamadı", f"""<h1>Sayfa bulunamadı</h1>
<p>Aradığınız sayfa taşınmış ya da kaldırılmış olabilir. Mevzuatı adına, sayısına ya da içeriğine göre arayabilirsiniz.</p>
<form class="ana-ara" action="{kok404}ara.html" method="get"><input type="search" name="q" placeholder="Mevzuat adı, sayısı veya konu…" aria-label="Mevzuat ara"><button type="submit">Ara</button></form>
<p><a href="{kok404}index.html">Ana sayfaya dön</a></p>""", kok404), encoding="utf-8")
    adresler = ["", "ara.html", "hakkinda.html"] + [f"tur/{t}.html" for t in TUR_ADLARI if t not in GRUP and any(grup(b["tur"]) == t for b in belgeler.values())]
    satirlar = [f"<url><loc>{e(SITE_URL + u)}</loc></url>" for u in adresler]
    for b in belgeler.values():
        if b.get("dizin_disi"):
            continue
        son = b.get("son_degisiklik") or b.get("tarih") or b.get("rg_tarih") or ""
        son = f"<lastmod>{son}</lastmod>" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", son) else ""
        satirlar.append(f"<url><loc>{e(SITE_URL)}mevzuat/{b['tur']}/{e(_ub.quote(b['id']))}.html</loc>{son}</url>")
    (CIKTI / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                       + "\n".join(satirlar) + "\n</urlset>\n", encoding="utf-8")
    (CIKTI / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    for t in TUR_ADLARI:
        if t in GRUP:  # eski liste adresi birleşik listeye yönlensin
            hedef = f"{GRUP[t]}.html"
            (CIKTI / "tur" / f"{t}.html").write_text(
                f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={hedef}"><a href="{hedef}">{e(TUR_ADLARI[GRUP[t]])}</a>', encoding="utf-8")
        elif any(grup(b["tur"]) == t for b in belgeler.values()):
            (CIKTI / "tur" / f"{t}.html").write_text(tur_sayfasi(t, belgeler), encoding="utf-8")
    print(f"{len(belgeler)} kayıt ({len(metin_dizin)} tam metin) -> {CIKTI}")
    for h in hatalar:
        print("UYARI: indirme dosyası üretilemedi:", h)
    if len(hatalar) > max(5, len(metin_dizin) // 20):
        sys.exit("Çok sayıda Word/PDF dosyası üretilemedi.")


if __name__ == "__main__":
    main()

