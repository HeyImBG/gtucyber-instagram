"""Ortak talimatlara marka rehberini ve şablonları ekle, Gemini için ZIP hazırla."""

import argparse
from pathlib import Path
import re
import sys
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "gtucyber-instagram"
ENTRY = SKILL / "SKILL.md"
OUTPUT = ROOT / "AJAN.md"
ZIP = ROOT / "paket" / "gtucyber-instagram.zip"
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


def package(entry):
    """ZIP içindeki dosyalar. Gemini, SKILL.md dosyasını ZIP'in ana klasöründe arar."""
    files = {"SKILL.md": entry}
    for folder in ("scripts", "assets"):
        for path in sorted((SKILL / folder).iterdir()):
            if path.is_file() and not path.name.startswith("."):
                files[f"{folder}/{path.name}"] = path.read_bytes()
    return files


def zip_contents():
    if not ZIP.exists():
        return None
    with zipfile.ZipFile(ZIP) as z:
        return {name: z.read(name) for name in z.namelist()}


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
    files = package(content)
    if args.check:
        if zip_contents() != files:
            sys.exit(f"{ZIP.name} güncel değil. python3 scripts/bundle.py çalıştırın.")
    elif zip_contents() != files:
        ZIP.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in files.items():
                z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
