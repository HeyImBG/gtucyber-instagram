"""Kareleri üreten betiğin kontrolleri. Pillow gerekir."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/gtucyber-instagram"
KAPAK = {"tip": "kapak", "etiket": "Atölye", "simge": "atolye", "ust": "Uygulamalı", "baslik": ["Örnek İğde", "Atölyesi"],
         "metin": "Kısa açıklama.", "kisi": "Ayşe Örnek", "foto": "kisi.png", "gun": "24", "ay": "Aralık",
         "hafta_gunu": "Perşembe", "saat": "17.15 – 19.15", "yer": "İşletme Binası"}
LISTE = {"tip": "liste", "baslik": ["Birinci", "gün"], "maddeler": [{"saat": "10.00", "baslik": "Açılış", "metin": "Salon"}]}
FOTO = {"tip": "foto", "foto": "genis.jpg", "baslik": ["Birlikte", "öğrendik"]}


class GonderiTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        # Pakette eksik dosya kalırsa burada görülsün diye betik ZIP'ten çalışır.
        with zipfile.ZipFile(ROOT / "paket/gtucyber-instagram.zip") as z:
            z.extractall(self.dir / "beceri")
        kisi = Image.new("RGBA", (600, 700))
        ImageDraw.Draw(kisi).ellipse((100, 20, 500, 690), fill=(180, 140, 120, 255))
        kisi.save(self.dir / "kisi.png")
        Image.new("RGB", (1600, 1000), (90, 120, 90)).save(self.dir / "genis.jpg")

    def calistir(self, *kareler):
        (self.dir / "is.json").write_text(json.dumps({"kareler": kareler}), encoding="utf-8")
        return subprocess.run([sys.executable, str(self.dir / "beceri/scripts/gonderi.py"),
                               str(self.dir / "is.json"), str(self.dir / "cikti")],
                              capture_output=True, text=True, timeout=60)

    def test_uc_kare_turu_ve_denetim(self):
        r = self.calistir(KAPAK, LISTE, FOTO, {**FOTO, "sigdir": True})
        self.assertEqual(r.returncode, 0, r.stderr)
        d = subprocess.run([sys.executable, str(SKILL / "scripts/check_exports.py"), str(self.dir / "cikti"),
                            "--size", "1080x1350"], capture_output=True, text=True, timeout=60)
        self.assertEqual(d.returncode, 0, d.stdout + d.stderr)
        with zipfile.ZipFile(self.dir / "cikti.zip") as z:
            self.assertEqual(z.namelist(), ["01.jpg", "02.jpg", "03.jpg", "04.jpg"])
            self.assertEqual(z.read("01.jpg"), (self.dir / "cikti/01.jpg").read_bytes())

    def test_arka_plan_maskesi(self):
        kisi = Image.new("RGBA", (600, 700))
        d = ImageDraw.Draw(kisi)
        d.ellipse((180, 60, 420, 360), fill=(200, 160, 140, 255))
        d.rectangle((100, 360, 500, 700), fill=(40, 60, 120, 255))
        def zeminde(renk, dx=0):
            im = Image.new("RGB", kisi.size, renk)
            im.paste(kisi, (dx, 0), kisi)
            return im
        zeminde((150, 130, 90)).save(self.dir / "asil.png")
        zeminde((0, 255, 0)).resize((900, 1050)).save(self.dir / "iyi.jpg", quality=85)
        zeminde((0, 255, 0), 90).save(self.dir / "kaymis.png")
        def kes(ad):
            return subprocess.run([sys.executable, str(self.dir / "beceri/scripts/kesim.py"), str(self.dir / "asil.png"),
                                   str(self.dir / ad), str(self.dir / "kesik.png")], capture_output=True, text=True, timeout=60)
        self.assertIn("örtüşmüyor", kes("kaymis.png").stderr)
        self.assertIn("düz yeşil", kes("asil.png").stderr)
        self.assertFalse((self.dir / "kesik.png").exists())
        self.assertEqual(kes("iyi.jpg").returncode, 0)
        with Image.open(self.dir / "kesik.png") as im:
            self.assertEqual(im.getpixel((300, 200)), (200, 160, 140, 255))
            self.assertEqual(im.getpixel((20, 20))[3], 0)

    def test_tek_kelime_satirda_kalmaz(self):
        sys.path.insert(0, str(self.dir / "beceri/scripts"))
        self.addCleanup(sys.path.pop, 0)
        import gonderi
        s = gonderi.satirlar("Kod inceleyen kendi ajanını kur ve dene.", 36, 540, 2, "metin")
        self.assertEqual(len(s), 2)
        self.assertIn(" ", s[-1])

    def test_hatalar_dosya_birakmaz(self):
        for ad, kare, beklenen in (
            ("emoji", {**KAPAK, "metin": "Selam 🎉"}, "karakteri yok"),
            ("arka planlı kişi", {**KAPAK, "foto": "genis.jpg"}, "saydam PNG"),
            ("uzun başlık", {**KAPAK, "baslik": ["Kareye asla sığmayacak kadar uzun bir başlık"]}, "çok uzun"),
            ("çok madde", {**LISTE, "maddeler": LISTE["maddeler"] * 9}, "yeni bir liste"),
            ("yanlış alan", {**KAPAK, "renk": "red"}, "bilinmeyen alan"),
            ("eksik dosya", {**FOTO, "foto": "yok.jpg"}, "bulunamadı"),
        ):
            with self.subTest(ad):
                r = self.calistir(kare)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(beklenen, r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertFalse((self.dir / "cikti").exists())


if __name__ == "__main__":
    unittest.main()
