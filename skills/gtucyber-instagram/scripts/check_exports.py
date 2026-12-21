#!/usr/bin/env python3
"""Instagram görsellerinin yerel dışa aktarım ayarlarını denetle."""

import argparse
from pathlib import Path
import re
import sys

try:
    from PIL import Image
except ImportError:
    Image = None


FORMATS = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG"}
OTHER_IMAGE_EXTENSIONS = {
    ".apng", ".avif", ".bmp", ".gif", ".heic", ".heif", ".ico",
    ".jfif", ".jp2", ".jxl", ".psd", ".svg", ".tif", ".tiff", ".webp",
}
PNG_END_CHUNK = b"\x00\x00\x00\x00IEND\xae\x42\x60\x82"


def parse_size(value):
    match = re.fullmatch(r"([1-9][0-9]*)[xX]([1-9][0-9]*)", value)
    if not match:
        raise argparse.ArgumentTypeError("Boyutu 1080x1350 biçiminde belirtin.")
    return tuple(map(int, match.groups()))


def check_image(path, size):
    problems = []
    expected_format = FORMATS[path.suffix.lower()]
    try:
        with Image.open(path) as image:
            if image.format != expected_format:
                return [f"Dosya içeriği uzantıyla eşleşmiyor (beklenen {expected_format})."]
            if getattr(image, "n_frames", 1) != 1 or image.get_format_mimetype() == "image/apng":
                return ["Görsel animasyon veya birden fazla kare içeriyor."]
            image.verify()

        # verify() dosya yapısını denetler. Piksel verisini okumak için yeniden aç.
        with path.open("rb") as data, Image.open(data) as image:
            image.load()
            if expected_format == "PNG":
                # Pillow, IEND sağlama toplamı eksik olsa da PNG'yi açabilir.
                data.seek(-len(PNG_END_CHUNK), 2)
                if data.read() != PNG_END_CHUNK:
                    return ["PNG sonlandırma verisi eksik veya bozuk. Dosyayı yeniden dışa aktarın."]
            if image.size != size:
                width, height = image.size
                expected_width, expected_height = size
                problems.append(
                    f"Boyut {width}x{height}, beklenen {expected_width}x{expected_height}."
                )
            if image.mode != "RGB" or "transparency" in image.info:
                problems.append(f"Görsel saydamlık içermeyen RGB olmalı (renk modu {image.mode}).")
            if "exif" in image.info or image.getexif():
                problems.append("Görsel EXIF verisi içeriyor. EXIF ve GPS verilerini kaldırın.")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return ["Görsel okunamadı. Dosyayı yeniden dışa aktarın."]
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", metavar="KLASÖR", type=Path, help="Görsellerin bulunduğu klasör")
    parser.add_argument(
        "--size", metavar="GENİŞLİKxYÜKSEKLİK", type=parse_size,
        default=(1080, 1350), help="Beklenen piksel boyutu (varsayılan 1080x1350)",
    )
    args = parser.parse_args()
    if Image is None:
        print(
            "Pillow bulunamadı. Bu Python ortamına `python -m pip install Pillow` ile kurun.",
            file=sys.stderr,
        )
        return 2

    try:
        paths = sorted(args.folder.iterdir())
    except OSError:
        print(f"Klasör açılamadı: {args.folder}", file=sys.stderr)
        return 2

    problems = []
    slides = {}
    for path in paths:
        if not path.is_file():
            continue
        extension = path.suffix.lower()
        if extension in OTHER_IMAGE_EXTENSIONS:
            problems.append(f"{path.name}: Desteklenmeyen görsel biçimi. JPEG veya PNG kullanın.")
            continue
        if extension not in FORMATS:
            continue
        if not re.fullmatch(r"0[1-9]|[1-9][0-9]+", path.stem):
            problems.append(f"{path.name}: Görselleri 01, 02, … şeklinde numaralandırın.")
            continue
        number = int(path.stem)
        if number in slides:
            problems.append(f"{path.name}: {slides[number].name} ile aynı numarayı kullanıyor.")
            continue
        slides[number] = path

    if not slides:
        problems.append("Klasörde 01.jpg, 01.jpeg veya 01.png gibi numaralı bir görsel bulunamadı.")
    for expected, number in enumerate(sorted(slides), start=1):
        if number != expected:
            problems.append(f"{expected:02d} numaralı görsel eksik. Sıra 01 ile başlayıp kesintisiz ilerlemeli.")
            break
    for number in sorted(slides):
        path = slides[number]
        problems.extend(f"{path.name}: {problem}" for problem in check_image(path, args.size))

    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"{len(slides)} görsel dosya denetiminden geçti.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
