#!/usr/bin/env python3
"""kaynak.html + font + logo -> index.html (tek dosya, dış bağlantı yok)."""
from base64 import b64encode
from pathlib import Path

K = Path(__file__).resolve().parent
uri = lambda yol, tur: f"data:{tur};base64," + b64encode((K / yol).read_bytes()).decode()
sayfa = (K / "kaynak.html").read_text(encoding="utf-8")
sayfa = sayfa.replace("%%FONT%%", uri("fontlar/Geist-TR.woff2", "font/woff2"))
sayfa = sayfa.replace("%%LOGO%%", uri("logo.svg", "image/svg+xml"))
assert "%%" not in sayfa
(K / "index.html").write_text(sayfa, encoding="utf-8")
print(f"index.html {len(sayfa) // 1024} KB")
