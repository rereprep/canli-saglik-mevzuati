#!/usr/bin/env python3
"""Resmî Gazete'nin kendi arşiv aramasını (1920'den bugüne) komut satırından kullanır.

  python3 -I araclar/rg_arsiv_ara.py "Gemiadamları Yönetmeliği"            # başlık dizini
  python3 -I araclar/rg_arsiv_ara.py --metin "24125 sayılı"                # sayıların tam metni
  python3 -I araclar/rg_arsiv_ara.py --sayi 22893                          # bir sayının içindekileri
  python3 -I araclar/rg_arsiv_ara.py --bas 1983-01-01 --bit 2003-01-01 "nüfus planlaması"

Başlık dizini eski kayıtlarda çoğu kez "… yürürlükten kaldırılmıştır" notunu da verir.
Tam metin araması ifadeyi aynen arar; 2000 Haziran öncesi sayılar taranmış olduğundan okuma
hataları yüzünden eksik sonuç verebilir (sonuç çıkmaması, kaldırılmadığını kanıtlamaz).
"""
import argparse, http.cookiejar, json, urllib.request

TABAN = "https://www.resmigazete.gov.tr"


def oturum():
    o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    o.addheaders = [("User-Agent", "Mozilla/5.0 (CanliSaglikMevzuati)")]
    o.open(TABAN + "/arama", timeout=60).read()
    return o


def ara(o, ifade="", metin=False, bas="1920-10-07", bit="2099-12-31", sayi="", sinir=200):
    sonuc = []
    while len(sonuc) < sinir:
        p = {"searchtype": 4 if metin else 1, "genelaranacakkelime": ifade, "genelbaslangictarihi": bas,
             "genelbitistarihi": bit, "genelsayi": str(sayi), "genelmevzuatsayisi": "", "genelmukerrer": "",
             "genelmevzuatturu": "", "genelkurumkodu": ""}
        govde = {"draw": 1, "start": len(sonuc), "length": 100, "columns": [], "order": [],
                 "search": {"value": "", "regex": False}, "parameters": p}
        istek = urllib.request.Request(TABAN + "/Home/Filter", data=json.dumps(govde).encode(),
                                       headers={"Content-Type": "application/json; charset=utf-8",
                                                "X-Requested-With": "XMLHttpRequest"})
        d = json.loads(o.open(istek, timeout=60).read().decode("utf-8"))
        sonuc += d.get("data") or []
        if not d.get("data") or len(sonuc) >= d.get("recordsTotal", 0):
            break
    return sonuc[:sinir]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("ifade", nargs="?", default="")
    a.add_argument("--metin", action="store_true", help="başlık yerine sayıların tam metninde ara")
    a.add_argument("--sayi", default="")
    a.add_argument("--bas", default="1920-10-07")
    a.add_argument("--bit", default="2099-12-31")
    a.add_argument("--sinir", type=int, default=200)
    s = a.parse_args()
    for x in ara(oturum(), s.ifade, s.metin, s.bas, s.bit, s.sayi, s.sinir):
        print(x["resmiGazeteTarihi"][:10], x["resmiGazeteSayisi"] or "", " ".join(x["konu"].split()), x["url"], sep=" | ")

