"""Ortak talimatlara marka rehberini ve şablonları ekle."""

import argparse
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "gtucyber-instagram"
ENTRY = SKILL / "SKILL.md"
OUTPUT = ROOT / "AJAN.md"
MARKER = "<!-- Otomatik bölüm · Kaynaklar: references/brand.md, Şablonlar/*.md -->"


def bundle():
    text = ENTRY.read_text(encoding="utf-8")
    if text.count(MARKER) != 1:
        sys.exit("SKILL.md içinde otomatik bölüm işareti eksik veya birden fazla.")
    instructions = text.partition(MARKER)[0].rstrip()
    sections = [instructions, MARKER, (SKILL / "references/brand.md").read_text(encoding="utf-8").strip()]
    templates = sorted((SKILL / "Şablonlar").glob("*.md"))
    if not templates:
        raise ValueError("Şablonlar klasörü bulunamadı veya boş.")
    for path in templates:
        source = path.read_text(encoding="utf-8")
        sections.append(re.sub(r"^\[.*?\]\(.*?\.svg\)\n\n", "", source, flags=re.M).strip())
    return unicodedata.normalize("NFC", "\n\n".join(sections)) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Dosyaları değiştirmeden karşılaştır.")
    args = parser.parse_args()
    content = bundle().encode("utf-8")
    for path in (ENTRY, OUTPUT):
        if args.check:
            if not path.exists() or path.read_bytes() != content:
                sys.exit(f"{path.name} güncel değil. python3 scripts/bundle.py çalıştırın.")
        else:
            path.write_bytes(content)
