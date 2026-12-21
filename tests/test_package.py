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
    def test_shared_instructions_match_sources(self):
        subprocess.run([sys.executable, str(ROOT / "scripts/bundle.py"), "--check"], check=True)

    def test_single_file_contains_brand_and_templates(self):
        shared = (ROOT / "AJAN.md").read_bytes()
        self.assertEqual(shared, (SKILL / "SKILL.md").read_bytes())
        text = shared.decode("utf-8")
        brand = (SKILL / "references/brand.md").read_text(encoding="utf-8").strip()
        self.assertEqual(text.count(brand), 1)
        for template in (SKILL / "Şablonlar").glob("*.md"):
            with self.subTest(template=template):
                title, _, brief = template.read_text(encoding="utf-8").split("\n\n", 2)
                self.assertEqual(text.count(title + "\n\n" + brief.strip()), 1)
        self.assertNotRegex(text, r"\]\((?!https?://|#)")

    def test_local_links(self):
        for path in [*ROOT.glob("*.md"), *SKILL.rglob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not link.startswith(("https://", "#")):
                    with self.subTest(path=path, link=link):
                        self.assertTrue((path.parent / link.split("#")[0]).exists())

    def test_gallery_and_previews(self):
        templates = SKILL / "Şablonlar"
        briefs = {p.stem for p in templates.glob("*.md")}
        self.assertTrue(briefs)
        self.assertEqual(briefs, {p.stem for p in templates.glob("*.svg")})
        gallery = (ROOT / "README.md").read_text(encoding="utf-8")
        for stem in briefs:
            with self.subTest(stem=stem):
                self.assertIn(f"Şablonlar/{stem}.md", gallery)
                self.assertIn(f"Şablonlar/{stem}.svg", gallery)
                svg = ElementTree.parse(templates / f"{stem}.svg").getroot()
                self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                self.assertIn("viewBox", svg.attrib)
