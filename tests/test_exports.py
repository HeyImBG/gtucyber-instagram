from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills" / "gtucyber-instagram" / "scripts" / "check_exports.py"
)


class ExportChecks(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def save_image(self, name, size=(24, 30), mode="RGB", **options):
        path = self.folder / name
        Image.new(mode, size).save(path, **options)
        return path

    def run_check(self, *args, python_args=()):
        return subprocess.run(
            [sys.executable, *python_args, str(SCRIPT), str(self.folder), *args],
            capture_output=True,
            encoding="utf-8",
            check=False,
        )

    def test_accepts_default_dimensions_and_ignores_caption(self):
        first = self.save_image("01.jpg", size=(1080, 1350))
        second = self.save_image("02.png", size=(1080, 1350))
        caption = self.folder / "caption.txt"
        caption.write_text("Örnek açıklama", encoding="utf-8")
        originals = {path: path.read_bytes() for path in (first, second, caption)}
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 görsel", result.stdout)
        self.assertEqual({path: path.read_bytes() for path in self.folder.iterdir()}, originals)

    def test_accepts_custom_size_and_jpeg_extension(self):
        self.save_image("01.JPEG")
        result = self.run_check("--size", "24x30")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reports_invalid_size(self):
        result = self.run_check("--size", "0x30")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Boyutu 1080x1350 biçiminde belirtin", result.stderr)

    def test_reports_missing_pillow(self):
        result = self.run_check(python_args=("-S",))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Pillow bulunamadı", result.stderr)

    def test_reports_empty_folder(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("numaralı bir görsel bulunamadı", result.stderr)

    def test_reports_missing_folder(self):
        self.folder /= "missing"
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Klasör açılamadı", result.stderr)

    def test_reports_gap_duplicate_bad_name_and_unsupported_format(self):
        for name in ("01.jpg", "01.png", "03.png", "3.png"):
            self.save_image(name)
        for extension in ("gif", "webp", "heic", "tiff"):
            (self.folder / f"04.{extension}").touch()
        result = self.run_check("--size", "24x30")
        self.assertEqual(result.returncode, 1)
        self.assertIn("02 numaralı görsel eksik", result.stderr)
        self.assertIn("aynı numarayı kullanıyor", result.stderr)
        self.assertIn("3.png: Görselleri 01, 02", result.stderr)
        for extension in ("gif", "webp", "heic", "tiff"):
            self.assertIn(f"04.{extension}: Desteklenmeyen görsel biçimi", result.stderr)

    def test_reports_dimensions_transparency_and_exif(self):
        self.save_image("01.png", size=(10, 10), mode="RGBA")
        self.save_image("02.png", transparency=(0, 0, 0))
        exif = Image.Exif()
        exif[34853] = {1: "N", 3: "E"}  # GPS IFD
        self.save_image("03.jpg", exif=exif)
        self.save_image("04.png", exif=exif)
        result = self.run_check("--size", "24x30")
        self.assertEqual(result.returncode, 1)
        self.assertIn("01.png: Boyut 10x10", result.stderr)
        self.assertIn("01.png: Görsel saydamlık içermeyen RGB olmalı", result.stderr)
        self.assertIn("02.png: Görsel saydamlık içermeyen RGB olmalı", result.stderr)
        self.assertIn("03.jpg: Görsel EXIF verisi içeriyor", result.stderr)
        self.assertIn("04.png: Görsel EXIF verisi içeriyor", result.stderr)

    def test_reports_mismatched_truncated_and_animated_files(self):
        self.save_image("01.jpg", format="PNG")
        truncated = self.save_image("02.jpg")
        truncated.write_bytes(truncated.read_bytes()[:-20])
        self.save_image(
            "03.png", save_all=True, append_images=[Image.new("RGB", (24, 30), "red")]
        )
        truncated_png = self.save_image("04.png")
        truncated_png.write_bytes(truncated_png.read_bytes()[:-2])
        result = self.run_check("--size", "24x30")
        self.assertEqual(result.returncode, 1)
        self.assertIn("01.jpg: Dosya içeriği uzantıyla eşleşmiyor", result.stderr)
        self.assertIn("02.jpg: Görsel okunamadı", result.stderr)
        self.assertIn("03.png: Görsel animasyon veya birden fazla kare içeriyor", result.stderr)
        self.assertIn("04.png: PNG sonlandırma verisi eksik veya bozuk", result.stderr)


if __name__ == "__main__":
    unittest.main()
