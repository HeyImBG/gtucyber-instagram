"""Tek dosyalık sohbet sürümünü kaynaklardan üret veya güncelliğini denetle."""

import argparse
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "gtucyber-instagram"
OUTPUT = ROOT / "AJAN.md"


def bundle():
    body = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2]
    sections = [
        "<!-- Kaynak: skills/gtucyber-instagram. Yenilemek için python3 scripts/bundle.py -->",
        "Bu belgeyi gönderi hazırlama talimatı olarak uygula. Marka ve şablonlar aşağıda. "
        "SVG, yazı tipi, logo ve denetim betiği bu metne gömülü değildir. Yalnızca tasarım için gereken eksik varlıkları üyeden iste. Betik yoksa elle kontrol et.",
        body.strip(),
        (SKILL / "references/brand.md").read_text(encoding="utf-8").strip(),
    ]
    templates = sorted((SKILL / "Şablonlar").glob("*.md"))
    if not templates:
        raise ValueError("Şablonlar klasörü bulunamadı veya boş.")
    for path in templates:
        source = path.read_text(encoding="utf-8")
        sections.append(re.sub(r"^\[.*?\]\(.*?\.svg\)\n\n", "", source, flags=re.M).strip())
    # Depo içi yollar yerine sohbet içinde okunabilen bölüm adlarını kullan.
    content = re.sub(r"\[([^\]]+)\]\([^)]+\.(?:md|py)\)", r"\1", "\n\n".join(sections))
    return unicodedata.normalize("NFC", content) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Dosyayı değiştirmeden karşılaştır.")
    args = parser.parse_args()
    content = bundle()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
            sys.exit("AJAN.md güncel değil. python3 scripts/bundle.py çalıştırın.")
    else:
        OUTPUT.write_text(content, encoding="utf-8")
