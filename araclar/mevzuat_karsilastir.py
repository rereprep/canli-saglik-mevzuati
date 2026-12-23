#!/usr/bin/env python3
"""Yürürlükteki yönetmelik ve tebliğleri mevzuat.gov.tr'deki güncel metinle karşılaştırır.

Her kayıt için sitede bulunmayan satırları ve işlenmemiş Resmî Gazete değişikliklerini yazar; dosya değiştirmez.
Metinler sitede göründüğü hâliyle (birleştirilmiş kopyalarla) karşılaştırılır.
Kullanım: python3 araclar/mevzuat_karsilastir.py [--onbellek KLASÖR] [--id parça ...]
"""
import argparse, re, sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "araclar"))
import mevzuat_gov_aktar as M  # noqa: E402
import site_uret as S  # noqa: E402

RG = re.compile(r"RG\s*[-–]\s*(\d{1,2})/(\d{1,2})/(\d{4})")
NO = re.compile(r"MevzuatNo=(\d+)&MevzuatTur=(\d+)&MevzuatTertip=(\d+)")
GURULTU = re.compile(r"ayımlandığı R|tıklayınız|YÜRÜRLÜĞE G|Yürürlüğe K|^<small>|^\|\s*(?:\d+\.\s*\|\s*)?\d{1,2}/\d{1,2}/\d{4}\s*\|\s*[\d/]+")


def kelimeler(x):
    # Yalnız gerçek HTML etiketleri silinir: "PSA<20" gibi ifadeler metnin parçasıdır
    x = re.sub(r"</?[a-z][^<>\n]*>|\[([^\]\n]*)\]\([^)\n]*\)", r" \1 ", x)
    x = re.sub(r"\((?:[^()]{0,60}(?:Değişik|Ek|Mülga|İptal|Danıştay)[^()]*:[^()]*)\)|\(\d{1,3}\)|\[\d+\]", " ", x)
    return re.findall(r"[a-zçğıöşü0-9]+", x.replace("İ", "i").replace("I", "ı").lower())


def dortlu(w):
    return {tuple(w[i:i + 4]) for i in range(len(w) - 3)}


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--onbellek", default="/private/tmp/mevzuat-gov")
    a.add_argument("--id", nargs="*", default=[])
    a = a.parse_args()
    onb = Path(a.onbellek)
    onb.mkdir(parents=True, exist_ok=True)
    istemci, bakilan = None, 0
    for b in sorted(S.belgeleri_oku().values(), key=lambda b: (b["tur"], b["id"])):
        if b["tur"] not in ("yonetmelik", "teblig") or S.mulga(b) or not b.get("tam_metin"):
            continue
        no = NO.search(b.get("kaynak_url") or "")
        if not no or (a.id and not any(p in b["id"] for p in a.id)):
            continue
        yol = onb / ("-".join(no.groups()) + ".html")
        if not yol.exists():
            istemci = istemci or M.Istemci()
            yol.write_text(istemci.metin(int(no[2]), no[1], no[3]), encoding="utf-8")
        resmi = M.html_md(yol.read_text(encoding="utf-8"))
        govde, bakilan = b["govde"], bakilan + 1
        site = dortlu(kelimeler(govde))
        tarihler = sorted({f"{y}-{int(ay):02d}-{int(g):02d}" for g, ay, y in set(RG.findall(resmi)) - set(RG.findall(govde))})
        eksik = [s for s in resmi.split("\n") if (d := dortlu(kelimeler(s))) and len(d & site) / len(d) < .75 and not GURULTU.search(s)]
        if tarihler or eksik:
            print(f"## {b['tur']}/{b['id']}: {len(eksik)} satır" + (f", işlenmemiş RG: {', '.join(tarihler)}" if tarihler else ""))
            for s in eksik[:8]:
                print("   ", s[:180])
    print(f"{bakilan} kayıt karşılaştırıldı.")


if __name__ == "__main__":
    main()
