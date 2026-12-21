"""Kulübün yeni şablon eklerken ve marka güncellerken çalıştıracağı kontroller."""

from pathlib import Path
import re
import subprocess
import sys
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/gtucyber-instagram"


class PackageTests(unittest.TestCase):
    def test_chat_copy_matches_sources(self):
        subprocess.run([sys.executable, str(ROOT / "scripts/bundle.py"), "--check"], check=True)

    def test_local_links(self):
        for path in [*ROOT.glob("*.md"), *SKILL.rglob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not link.startswith(("https://", "#")):
                    with self.subTest(path=path, link=link):
                        self.assertTrue((path.parent / link.split("#")[0]).exists())

    def test_gallery_and_routing(self):
        templates = SKILL / "Şablonlar"
        briefs = {p.stem for p in templates.glob("*.md")}
        self.assertTrue(briefs)
        self.assertEqual(briefs, {p.stem for p in templates.glob("*.svg")})
        instructions = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        gallery = (ROOT / "README.md").read_text(encoding="utf-8")
        for stem in briefs:
            with self.subTest(stem=stem):
                self.assertIn(f"Şablonlar/{stem}.md", instructions)
                self.assertIn(f"Şablonlar/{stem}.svg", gallery)
                svg = ElementTree.parse(templates / f"{stem}.svg").getroot()
                self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                self.assertIn("viewBox", svg.attrib)
