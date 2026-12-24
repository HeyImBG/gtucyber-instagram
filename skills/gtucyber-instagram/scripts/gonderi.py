#!/usr/bin/env python3
"""Onaylı GTUCYBER tasarımıyla Instagram kareleri üretir. İnternet gerekmez, yalnızca Pillow kullanır.

Kullanım: python3 scripts/gonderi.py is.json cikti-klasoru
"""

import base64
import io
import json
import sys
import unicodedata
import zipfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / "assets"
W, H = 1080, 1350
SOL, SAG = 80, 1000
BEYAZ, GOVDE = (246, 248, 250), (214, 216, 220)
MAVI_SOL, MAVI_SAG = (137, 185, 240), (159, 197, 242)
KAT = 2  # yazı ve simgeler iki kat büyük çizilip küçültülür

ALANLAR = {
    "kapak": {"etiket", "simge", "ust", "baslik", "metin", "kisi_etiketi", "kisi", "foto", "foto_olcek",
              "foto_x", "foto_y", "gun", "ay", "hafta_gunu", "saat", "yer"},
    "liste": {"etiket", "simge", "baslik", "maddeler"},
    "foto": {"etiket", "simge", "ust", "baslik", "foto", "odak", "sigdir"},
}


class Hata(Exception):
    """Üyeye gösterilecek, düzeltilebilir hata."""


FONTLAR = json.loads((ASSETS / "geist.json").read_text(encoding="utf-8"))
_onbellek = {}


def font(boy, kalinlik):
    anahtar = (boy, kalinlik)
    if anahtar not in _onbellek:
        veri = io.BytesIO(base64.b64decode(FONTLAR[str(kalinlik)]["ttf"]))
        _onbellek[anahtar] = ImageFont.truetype(veri, boy, layout_engine=ImageFont.Layout.BASIC)
    return _onbellek[anahtar]


def konumlar(yazi, boy, kalinlik, aralik):
    """Harflerin x konumlarını ve toplam genişliği verir. Çift aralıkları dosyadan gelir."""
    olcu, kern = font(1000, kalinlik), FONTLAR[str(kalinlik)]["kern"]
    x, sonuc = 0.0, []
    for i, harf in enumerate(yazi):
        sonuc.append(x)
        x += (olcu.getlength(harf) + kern.get(yazi[i:i + 2], 0)) * boy / 1000 + aralik * boy
    return sonuc, x - aralik * boy if yazi else 0


def genislik(yazi, boy, kalinlik=400, aralik=-0.02):
    return konumlar(yazi, boy, kalinlik, aralik)[1]


def temizle(yazi):
    yazi = " ".join(unicodedata.normalize("NFC", str(yazi)).split())
    f = font(1000, 400)
    bos = f.getmask("\uffff").getbbox(), f.getlength("\uffff")
    for harf in yazi:
        if harf != " " and (f.getmask(harf).getbbox(), f.getlength(harf)) == bos:
            raise Hata(f"Yazı tipinde “{harf}” karakteri yok: “{yazi}”. Emoji ve özel simge kullanma.")
    return yazi


def yaz(kare, x, taban, yazi, boy, kalinlik=400, renk=GOVDE, aralik=-0.02):
    """Yazıyı taban çizgisine göre çizer. renk="mavi" soldan sağa marka geçişidir."""
    xs, en = konumlar(yazi, boy, kalinlik, aralik)
    if x + en > SAG + 2:
        raise Hata(f"“{yazi}” kareye sığmıyor. Kısalt.")
    maske = Image.new("L", (W * KAT, int(boy * 1.7) * KAT))
    ciz, f, ust = ImageDraw.Draw(maske), font(boy * KAT, kalinlik), int(boy * 1.2)
    for harf, hx in zip(yazi, xs):
        katman = (round((x + hx) * KAT), ust * KAT)
        ciz.text(katman, harf, font=f, fill=255, anchor="ls")
    maske = maske.resize((W, int(boy * 1.7)), Image.LANCZOS)
    dolgu = mavi_dolgu(maske.size) if renk == "mavi" else Image.new("RGB", maske.size, renk)
    kare.paste(dolgu, (0, round(taban) - ust), maske)
    return x + en


def mavi_dolgu(boyut):
    gecis = Image.linear_gradient("L").rotate(90).resize((SAG - SOL, 1))
    serit = Image.new("L", (W, 1), 255)
    serit.paste(0, (0, 0, SOL, 1))
    serit.paste(gecis, (SOL, 0))
    return Image.composite(Image.new("RGB", boyut, MAVI_SAG), Image.new("RGB", boyut, MAVI_SOL), serit.resize(boyut))


def satirlar(yazi, boy, en, en_cok, ad):
    """Satırlara böler. Son satırda tek kelime kalıyorsa satır sayısını artırmadan daha dar böler."""
    ilk = satirlara_bol(yazi, boy, en, en_cok, ad)
    if len(ilk) > 1 and " " not in ilk[-1]:
        for dar in range(en - 10, en * 2 // 3, -10):
            try:
                aday = satirlara_bol(yazi, boy, dar, len(ilk), ad)
            except Hata:
                break
            if " " in aday[-1]:
                return aday
    return ilk


def satirlara_bol(yazi, boy, en, en_cok, ad):
    sonuc, satir = [], ""
    for kelime in temizle(yazi).split():
        aday = f"{satir} {kelime}".strip()
        if satir and genislik(aday, boy) > en:
            sonuc.append(satir)
            satir = kelime
        else:
            satir = aday
        if genislik(satir, boy) > en:
            raise Hata(f"{ad}: “{kelime}” satıra sığmıyor.")
    sonuc += [satir] if satir else []
    if len(sonuc) > en_cok:
        raise Hata(f"{ad} {len(sonuc)} satır tuttu, en çok {en_cok} olabilir. Kısalt: “{yazi}”")
    return sonuc


def simge_ciz(kare, ad, x, y):
    """38 px'lik çizgi simge. (x, y) sol üst köşe."""
    k = 8
    maske = Image.new("L", (40 * k, 40 * k))
    d = ImageDraw.Draw(maske)
    kalem = round(3.4 * k)

    def cizgi(*noktalar):
        noktalar = [(a * k, b * k) for a, b in noktalar]
        d.line(noktalar, fill=255, width=kalem, joint="curve")
        for a, b in noktalar:
            d.ellipse((a - kalem / 2, b - kalem / 2, a + kalem / 2, b + kalem / 2), fill=255)

    def kutu(x0, y0, x1, y1, r):
        d.rounded_rectangle([v * k for v in (x0, y0, x1, y1)], r * k, outline=255, width=kalem)

    if ad == "atolye":
        kutu(0, 0, 38, 32, 6)
        cizgi((2, 11.5), (36, 11.5))
        d.rectangle((17.5 * k, 14 * k, 40 * k, 40 * k), fill=0)
        cizgi((36.3, 11.5), (36.3, 17))
        d.polygon([(a * k, b * k) for a, b in
                   ((19, 16), (39.6, 24), (32.6, 27.2), (38, 33), (34, 37), (28.5, 31.5), (25.3, 38.6))], fill=255)
    elif ad == "program":
        kutu(1, 4, 37, 37, 6)
        cizgi((3, 15), (35, 15))
        cizgi((11, 2), (11, 7))
        cizgi((27, 2), (27, 7))
    elif ad == "konusma":
        kutu(1, 3, 37, 30, 7)
        d.polygon([(a * k, b * k) for a, b in ((9, 28), (20, 28), (9, 38))], fill=255)
        cizgi((11, 13), (27, 13))
        cizgi((11, 20), (21, 20))
    elif ad == "etkinlik":
        kutu(1, 8, 37, 35, 6)
        cizgi((13, 8), (16, 3), (22, 3), (25, 8))
        d.ellipse([v * k for v in (12.5, 15, 25.5, 28)], outline=255, width=kalem)
    else:
        raise Hata(f"simge “{ad}” yok. Seçenekler: atolye, program, konusma, etkinlik.")
    maske = maske.resize((40, 40), Image.LANCZOS)
    kare.paste(Image.new("RGB", (40, 40), MAVI_SOL), (round(x), y), maske)


def ust_serit(kare, bilgi):
    logo = Image.open(ASSETS / "logo.png").convert("RGBA")
    logo = logo.resize((92, round(92 * logo.height / logo.width)), Image.LANCZOS)
    kare.paste(logo, (SOL, 72), logo)
    etiket = temizle(bilgi.get("etiket", ""))
    if etiket:
        en = genislik(etiket, 36, 600)
        if en > 500:
            raise Hata("etiket çok uzun. Bir iki kelime kullan.")
        yaz(kare, SAG - en, 123, etiket, 36, 600, "mavi")
        if bilgi.get("simge"):
            simge_ciz(kare, bilgi["simge"], SAG - en - 60, 95)


def baslik_satirlari(bilgi, zorunlu=True):
    b = bilgi.get("baslik") or []
    b = [temizle(s) for s in ([b] if isinstance(b, str) else b) if str(s).strip()]
    if zorunlu and not b or len(b) > 2:
        raise Hata("baslik bir ya da iki satır olmalı. Örnek: [\"Web Sitesi\", \"Atölyesi\"]")
    return b


def sigan_boy(yazi, buyuk, kucuk, en=SAG - SOL, aralik=-0.035):
    for boy in range(buyuk, kucuk - 1, -1):
        if genislik(yazi, boy, 600, aralik) <= en:
            return boy
    raise Hata(f"Başlık satırı çok uzun: “{yazi}”. İki satıra böl veya kısalt.")


def hizali(yazi, boy, kalinlik=600):
    """İlk harfin görünen kenarını sol çizgiye getiren x."""
    return SOL - 2 - font(1000, kalinlik).getbbox(yazi[0], anchor="ls")[0] * boy / 1000


def buyuk_baslik(kare, satir, ilk_taban, buyuk=(196, 172)):
    """İlk satır beyaz, ikinci satır mavi. Son taban çizgisini, boyu ve bitiş x'ini verir."""
    if len(satir) == 1:
        boy = sigan_boy(satir[0], buyuk[0], 84)
        x = yaz(kare, hizali(satir[0], boy), ilk_taban, satir[0], boy, 600, BEYAZ, -0.035)
        return ilk_taban, boy, x
    b1 = sigan_boy(satir[0], buyuk[0], 84)
    b2 = sigan_boy(satir[1], min(buyuk[1], round(b1 * 1.15)), 84)
    b1 = min(b1, round(b2 * 1.35))
    ilk_taban -= round((buyuk[0] - b1) * 0.5)
    yaz(kare, hizali(satir[0], b1), ilk_taban, satir[0], b1, 600, BEYAZ, -0.035)
    kuyruk = set(satir[0]) & set("çşgğjpqyÇŞ")
    taban = ilk_taban + round(b2 * 0.96) + (round(b1 * 0.08) if kuyruk else 0)
    x = yaz(kare, hizali(satir[1], b2), taban, satir[1], b2, 600, "mavi", -0.035)
    return taban, b2, x


def foto_ac(yol, klasor):
    if not yol:
        raise Hata("foto alanı boş.")
    yol = Path(yol) if Path(yol).is_absolute() else klasor / yol
    try:
        with Image.open(yol) as im:
            return ImageOps.exif_transpose(im).convert("RGBA")
    except FileNotFoundError:
        raise Hata(f"Fotoğraf bulunamadı: {yol}") from None
    except OSError:
        raise Hata(f"Fotoğraf açılamadı: {yol}. JPG veya PNG olarak ver.") from None


def dikey_gecis(boyut, y0, y1, ters=False):
    """y0'da 0, y1'de 255 olan maske. ters=True ise 255'ten 0'a iner."""
    en, boy = boyut
    y0, y1 = round(y0), max(round(y1), round(y0) + 1)
    serit = Image.new("L", (1, boy))
    serit.putdata([round(255 * (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (y - y0) / (y1 - y0))))) for y in range(boy)])
    maske = serit.resize((en, boy))
    return ImageChops.invert(maske) if ters else maske


def zemin():
    return Image.open(ASSETS / "zemin.jpg").convert("RGB")


def dalgasiz():
    """Zeminin dalgasız sol yarısını sağa aynalar."""
    duz = zemin()
    duz.paste(ImageOps.mirror(duz.crop((0, 0, W // 2, H))), (W // 2, 0))
    return duz


def zemin_ve_baslik_yeri(satir, ilk_taban, buyuk):
    """Başlığı ölçer. Mavi satır dalgaya giriyorsa okunması için dalgayı başlığın altından başlatır."""
    kare = zemin()
    taban, boy, sag = buyuk_baslik(kare.copy(), satir, ilk_taban, buyuk)
    if len(satir) == 2 and sag > 850:
        kare.paste(dalgasiz(), (0, 0), dikey_gecis((W, H), taban - 20, taban + 190, ters=True))
    return kare, taban, boy, sag


def kisi_yerlestir(kare, bilgi, klasor, ust_sinir):
    kisi = foto_ac(bilgi["foto"], klasor)
    alfa = kisi.getchannel("A")
    kutu = alfa.point(lambda v: 255 if v > 40 else 0).getbbox()
    if alfa.getextrema()[0] > 20 or not kutu:
        raise Hata("Kapaktaki kişi için arka planı silinmiş, saydam PNG gerekli. iPhone: fotoğrafta kişiye basılı tut, "
                   "Paylaş ile kaydet. Yoksa foto alanını çıkarıp kapağı kişisiz üret.")
    kisi = kisi.crop(kutu)
    olcek = float(bilgi.get("foto_olcek", 1))
    en = round(570 * olcek)
    boy = round(en * kisi.height / kisi.width)
    kisi = kisi.resize((en, boy), Image.LANCZOS)
    x = round(825 - en / 2 + float(bilgi.get("foto_x", 0)))
    y = round(ust_sinir + float(bilgi.get("foto_y", 0)))
    alt = min(y + boy, 1090)
    if alt - y < 200:
        raise Hata("Fotoğrafa yer kalmadı. Başlığı kısalt.")
    # Yüz aynı kalır; yalnızca siyah beyaz ve hafif soğuk ton uygulanır.
    gri = ImageOps.autocontrast(kisi.convert("RGB").convert("L"), cutoff=(1, 0.5), mask=kisi.getchannel("A").point(lambda v: 255 if v > 200 else 0))
    ton = ImageOps.colorize(gri, (8, 12, 21), (238, 238, 246), mid=(128, 130, 142))
    maske = Image.new("L", (W, H))
    maske.paste(kisi.getchannel("A"), (x, y))
    # Alttan zemine karışır.
    maske = ImageChops.multiply(maske, dikey_gecis((W, H), alt - 230, alt - 10, ters=True))
    # Baş aydınlık kalır; kıyafet aşağı doğru koyulaşıp zemine yaklaşır. Böylece açık renk kıyafet yapıştırılmış durmaz.
    koyu = dikey_gecis(kisi.size, 330 * olcek, 520 * olcek).point(lambda v: round(v * 0.3))
    ton.paste((10, 15, 25), (0, 0), koyu)
    # Zeminle aynı gren.
    gren = Image.effect_noise(kisi.size, 3.5)
    ton = ImageChops.add(ton, Image.merge("RGB", (gren,) * 3), 1, -128)
    katman = Image.new("RGB", (W, H))
    katman.paste(ton, (x, y))
    # Dalga, karışan gövdenin arkasından görünmesin.
    duz = dalgasiz()
    siluet = Image.new("L", (W, H))
    siluet.paste(kisi.getchannel("A"), (x, y))
    kare.paste(duz, (0, 0), siluet)
    kare.paste(duz, (0, 0), dikey_gecis((W, H), alt - 210, alt - 40))
    kare.paste(katman, (0, 0), maske)


def kapak(bilgi, klasor, uyar):
    satir = baslik_satirlari(bilgi)
    kare, taban, boy, sag = zemin_ve_baslik_yeri(satir, 423, (196, 172))
    if bilgi.get("foto"):
        kisa = sag <= 700 and len(satir) == 2
        ust = taban - 133 if kisa else taban + round(boy * (0.12 if sag <= 560 else 0.3))
        kisi_yerlestir(kare, bilgi, klasor, ust)
    buyuk_baslik(kare, satir, 423)
    ust_serit(kare, bilgi)
    if bilgi.get("ust"):
        ust = temizle(bilgi["ust"])
        b1 = sigan_boy(satir[0], 196, 84)
        yaz(kare, SOL, 245 + (round((196 - b1) * 0.2) if b1 < 196 else 0), ust, 43, 400, "mavi", -0.01)
    sutun = 440 if bilgi.get("foto") else 640
    y = max(taban + 146, 734)
    if bilgi.get("metin"):
        for s in satirlar(bilgi["metin"], 36, sutun, 4, "metin"):
            yaz(kare, SOL, y, s, 36)
            y += 48
    if bilgi.get("kisi"):
        ad = temizle(bilgi["kisi"])
        y = max(y + 60, 957)
        if y > 1040:
            raise Hata("Metin ve kişi alanı sığmıyor. metin alanını kısalt.")
        yaz(kare, SOL, y, temizle(bilgi.get("kisi_etiketi", "Konuşmacı")), 36, 400, "mavi")
        adlar = [ad] if genislik(ad, 45, 600, -0.03) <= 470 or not bilgi.get("foto") else ad.rsplit(" ", 1)
        for i, s in enumerate(adlar):
            yaz(kare, SOL, y + 61 + i * 52, s, 45, 600, BEYAZ, -0.03)
    if bilgi.get("gun"):
        gun = temizle(bilgi["gun"])
        x = hizali(gun, 152 if len(gun) < 3 else 104)
        x = yaz(kare, x, 1261 if len(gun) < 3 else 1256, gun, 152 if len(gun) < 3 else 104, 600, "mavi", -0.02) + 40
    else:
        x = SOL
    son = x
    for alan, tb, by, kl, rk in (("ay", 1192, 54, 600, BEYAZ), ("hafta_gunu", 1254, 36, 400, GOVDE)):
        if bilgi.get(alan):
            son = max(son, yaz(kare, x, tb, temizle(bilgi[alan]), by, kl, rk, -0.03 if kl == 600 else -0.02))
    sag_alan = [(temizle(bilgi[a]), tb, by, kl, rk) for a, tb, by, kl, rk in
                (("saat", 1192, 54, 600, BEYAZ), ("yer", 1254, 36, 400, GOVDE)) if bilgi.get(a)]
    if sag_alan:
        en = max(genislik(s, by, kl, -0.03 if kl == 600 else -0.02) for s, _, by, kl, _ in sag_alan)
        bas = min(717, SAG - en)
        if bas < son + 40:
            raise Hata("Tarih ile saat veya yer çakışıyor. yer alanını kısalt.")
        for s, tb, by, kl, rk in sag_alan:
            yaz(kare, bas, tb, s, by, kl, rk, -0.03 if kl == 600 else -0.02)
    return kare


def liste(bilgi, klasor, uyar):
    maddeler = bilgi.get("maddeler") or []
    if not maddeler:
        raise Hata("liste için maddeler gerekli.")
    saatli = any(m.get("saat") for m in maddeler)
    satir, buyuk = baslik_satirlari(bilgi), (188, 162) if len(maddeler) < 5 else (150, 138)
    kare, taban, _, _ = zemin_ve_baslik_yeri(satir, 353, buyuk)
    buyuk_baslik(kare, satir, 353, buyuk)
    ust_serit(kare, bilgi)
    x = SOL
    if saatli:
        x += max(genislik(temizle(m.get("saat", "")), 40, 600) for m in maddeler) + 40
    bloklar = []
    for m in maddeler:
        fazla = set(m) - {"saat", "baslik", "metin"}
        if fazla or not m.get("baslik"):
            raise Hata(f"Madde alanları saat, baslik ve metin olabilir; baslik zorunlu. Sorun: {m}")
        # Dalganın üstüne gelen satırlar okunmaz; metin sütunu dar tutulur.
        metin = satirlar(m["metin"], 36, 540 if x == SOL else 700 - x, 2, "metin") if m.get("metin") else []
        bloklar.append((temizle(m.get("saat", "")), temizle(m["baslik"]), metin))
    boy = 51 if len(bloklar) <= 3 and not saatli else 44
    yuk = [boy + (28 + 48 * len(b[2]) - 6 if b[2] else 0) for b in bloklar]
    ilk = max(taban + 100, 600)
    bosluk = (1262 - ilk - sum(yuk)) / max(1, len(yuk) - 1)
    if bosluk < 32:
        raise Hata(f"{len(bloklar)} madde bu kareye sığmıyor. Bir kısmını yeni bir liste karesine taşı.")
    y, bosluk = ilk, min(bosluk, 70)
    for (saat, ad, metin), h in zip(bloklar, yuk):
        # Dalga kenarı bu yükseklikte nerede başlıyorsa başlık onun solunda kalmalı.
        sinir = SAG if y > 960 else 640 if y > 560 else 760
        if x + genislik(ad, boy, 600, -0.035) > sinir:
            raise Hata(f"“{ad}” dalganın üstüne taşıyor. Kısalt veya metin alanına böl.")
        if saat:
            yaz(kare, SOL, y + boy * 0.75, saat, 40, 600, "mavi")
        yaz(kare, x, y + boy * 0.75, ad, boy, 600, BEYAZ, -0.035)
        for i, s in enumerate(metin):
            yaz(kare, x, y + boy * 0.75 + 69 + i * 48, s, 36)
        y += h + bosluk
    return kare


def foto(bilgi, klasor, uyar):
    kaynak = foto_ac(bilgi.get("foto"), klasor).convert("RGB")
    satir = baslik_satirlari(bilgi, zorunlu=False)
    if min(kaynak.size) < 900:
        uyar(f"Fotoğraf küçük ({kaynak.width}×{kaynak.height}), bulanık çıkabilir.")
    if bilgi.get("sigdir"):
        kare = zemin()
        kucuk = ImageOps.contain(kaynak, (W, 780), Image.LANCZOS)
        kare.paste(kucuk, ((W - kucuk.width) // 2, 230 + (780 - kucuk.height) // 2))
    else:
        odak = bilgi.get("odak", [0.5, 0.5])
        kare = ImageOps.fit(kaynak, (W, H), Image.LANCZOS, centering=tuple(odak))
        lacivert = Image.new("RGB", (W, H), (11, 16, 27))
        ust = dikey_gecis((W, H), 0, 330, ters=True).point(lambda v: round(v * 0.78))
        kare.paste(lacivert, (0, 0), ust)
        if satir:
            kare.paste(lacivert, (0, 0), dikey_gecis((W, H), 720, 1240).point(lambda v: round(v * 0.94)))
    ust_serit(kare, bilgi)
    if satir:
        boylar = [sigan_boy(s, 104, 60) for s in satir]
        boy = min(boylar)
        ilk = 1254 - (len(satir) - 1) * round(boy * 1.02)
        for i, s in enumerate(satir):
            yaz(kare, hizali(s, boy), ilk + i * round(boy * 1.02), s, boy, 600, "mavi" if i else BEYAZ, -0.035)
        if bilgi.get("ust"):
            yaz(kare, SOL, ilk - round(boy * 0.98), temizle(bilgi["ust"]), 40, 400, "mavi", -0.01)
    return kare


def uret(is_dosyasi, cikti):
    is_dosyasi, cikti = Path(is_dosyasi), Path(cikti)
    try:
        kareler = json.loads(is_dosyasi.read_text(encoding="utf-8"))["kareler"]
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise Hata(f"{is_dosyasi.name} okunamadı. Biçim: {{\"kareler\": [...]}}. Ayrıntı: {e}") from None
    if not 1 <= len(kareler) <= 20:
        raise Hata("Bir gönderide 1 ile 20 arasında kare olmalı.")
    resimler = []
    for no, bilgi in enumerate(kareler, 1):
        tip = bilgi.get("tip")
        if tip not in ALANLAR:
            raise Hata(f"Kare {no}: tip kapak, liste veya foto olmalı.")
        fazla = set(bilgi) - ALANLAR[tip] - {"tip"}
        if fazla:
            raise Hata(f"Kare {no}: {tip} karesinde bilinmeyen alan: {', '.join(sorted(fazla))}")
        try:
            resimler.append({"kapak": kapak, "liste": liste, "foto": foto}[tip](
                bilgi, is_dosyasi.resolve().parent, lambda m, no=no: print(f"UYARI kare {no}: {m}")))
        except Hata as e:
            raise Hata(f"Kare {no}: {e}") from None
    # Hepsi hazır olmadan dosya yazılmaz; yarım set kalmaz.
    cikti.mkdir(parents=True, exist_ok=True)
    eski = [p for p in cikti.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    if eski:
        raise Hata(f"{cikti} içinde eski kareler var. Yeni sürüm için yeni bir klasör adı ver.")
    for no, kare in enumerate(resimler, 1):
        kare.convert("RGB").save(cikti / f"{no:02d}.jpg", quality=95, subsampling=0, optimize=True)
        print(cikti / f"{no:02d}.jpg")
    # Sohbet uygulamaları görseli küçültülmüş önizleme olarak indirebilir; ZIP tam boyutu korur.
    paket = cikti.parent / f"{cikti.name}.zip"
    with zipfile.ZipFile(paket, "w") as z:
        for no in range(1, len(resimler) + 1):
            z.write(cikti / f"{no:02d}.jpg", f"{no:02d}.jpg")
    print(paket)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        uret(sys.argv[1], sys.argv[2])
    except Hata as e:
        sys.exit(f"HATA {e}")
