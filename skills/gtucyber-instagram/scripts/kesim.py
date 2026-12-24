#!/usr/bin/env python3
"""Düz yeşil veya macenta arka planlı kopyayı yalnızca maske olarak kullanır; kişinin pikselleri orijinalden gelir.

Kullanım: python3 scripts/kesim.py orijinal.jpg duz-arka-plan.png kisi.png
"""

import sys

from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageStat


def kes(orijinal, kopya, cikti):
    with Image.open(orijinal) as im:
        asil = ImageOps.exif_transpose(im).convert("RGB")
    with Image.open(kopya) as im:
        duz = ImageOps.exif_transpose(im).convert("RGB")
    if abs(asil.width / asil.height - duz.width / duz.height) > 0.03:
        sys.exit("HATA Kopyanın en boy oranı orijinalden farklı. Kadrajı değiştirmeden yeniden üret.")
    duz = duz.resize(asil.size, Image.LANCZOS)
    r, g, b = duz.split()
    yesil = ImageChops.subtract(g, ImageChops.lighter(r, b))
    macenta = ImageChops.subtract(ImageChops.darker(r, b), g)
    serit = (0, 0, duz.width, max(1, duz.height // 40))
    fark = max((yesil, macenta), key=lambda k: ImageStat.Stat(k.crop(serit)).mean[0])
    if ImageStat.Stat(fark.crop(serit)).mean[0] < 90:
        sys.exit("HATA Kopyanın arka planı düz yeşil (#00FF00) veya macenta (#FF00FF) değil.")
    maske = fark.point(lambda v: 255 if v <= 30 else 0 if v >= 100 else round(255 * (100 - v) / 70))
    maske = maske.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    kati = maske.point(lambda v: 255 if v > 250 else 0)
    oran = ImageStat.Stat(kati).mean[0] / 255
    if not 0.05 < oran < 0.9:
        sys.exit("HATA Kişi ayrılamadı. Kopyayı yeniden üret.")
    # Kopyada kişi kaymış veya yeniden çizilmişse maske orijinale oturmaz.
    kucuk = (200, max(1, round(200 * asil.height / asil.width)))
    a, d, m = (x.convert("L").resize(kucuk, Image.BOX) for x in (asil, duz, kati))
    sapma = ImageStat.Stat(ImageChops.difference(ImageOps.autocontrast(a, mask=m), ImageOps.autocontrast(d, mask=m)), m).mean[0]
    if sapma > 14:
        sys.exit(f"HATA Kopyadaki kişi orijinalle örtüşmüyor (sapma {sapma:.0f}). Kişiyi oynatmadan yeniden üret.")
    asil.putalpha(maske)
    asil.save(cikti)
    print(f"{cikti} hazır (sapma {sapma:.0f})")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    try:
        kes(*sys.argv[1:])
    except OSError as e:
        sys.exit(f"HATA Dosya açılamadı: {e}")
