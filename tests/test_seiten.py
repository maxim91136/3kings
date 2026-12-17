"""Seiten aus seiten.py: im Gleichklang mit der Rechnung, zweisprachig verlinkt, ohne Skripte und Fremdes."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT))
import seiten  # noqa: E402

DATEIEN = [SITE / "nachkaufen.html", SITE / "en" / "dip-buying.html", SITE / "en" / "index.html"]


class Seiten(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = seiten.rechnen()

    def test_seiten_sind_aktuell(self):
        self.assertEqual((SITE / "nachkaufen.html").read_text(encoding="utf-8"), seiten.seite_nachkaufen("de", self.d), "python3 seiten.py")
        self.assertEqual((SITE / "en" / "dip-buying.html").read_text(encoding="utf-8"), seiten.seite_nachkaufen("en", self.d), "python3 seiten.py")
        self.assertEqual((SITE / "en" / "index.html").read_text(encoding="utf-8"), seiten.EN_INDEX)

    def test_ohne_skripte_und_fremde_adressen(self):
        for f in DATEIEN:
            html = f.read_text(encoding="utf-8")
            self.assertNotIn("<script", html, f.name)
            for u in re.findall(r'(?:href|src)="(https?://[^"]+)"', html):
                self.assertTrue(u.startswith("https://3kings.dev/"), f"{f.name}: {u}")

    def test_sprachverweise_paarweise(self):
        for f in DATEIEN:
            html = f.read_text(encoding="utf-8")
            self.assertIn('hreflang="de"', html)
            self.assertIn('hreflang="en"', html)
            self.assertIn('rel="canonical"', html)

    def test_ergebnis_ohne_siegerbehauptung_gegen_die_zahlen(self):
        # Die Lesart sagt: Bitcoin Dip-Nachkauf praktisch gleichauf. Das gilt nur, solange der Abstand klein bleibt.
        a, b = (self.d["spieler"]["BTC"]["rows"][v][0] for v in "AB")
        self.assertLess(abs(b / a - 1), 0.05, "Text zu Bitcoin prüfen")
        for nm in ("SPY", "GLD"):
            r = self.d["spieler"][nm]["rows"]
            self.assertTrue(all(r["A"][0] >= r[v][0] for v in "BCD"), f"{nm}: Text „Einmalanlage vorn“ prüfen")
        for nm in self.d["spieler"]:
            r = self.d["spieler"][nm]["rows"]
            self.assertTrue(r["C"][0] < r["A"][0] and r["D"][0] < r["A"][0], f"{nm}: Text zu Sparplan prüfen")

    def test_offen_fuer_ki_und_lizenz(self):
        robots = (SITE / "robots.txt").read_text(encoding="utf-8")
        self.assertNotIn("Disallow: /", robots)
        self.assertTrue((SITE / "llms.txt").exists())
        heads = (SITE / "_headers").read_text(encoding="utf-8")
        self.assertNotIn("noai", heads)
        self.assertNotIn("tdm-reservation", heads)
        for f in SITE.glob("**/*.html"):
            self.assertNotIn("tdm-reservation", f.read_text(encoding="utf-8"), f.name)
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT", lic)
        self.assertIn("CC BY 4.0", lic)
        self.assertNotIn("dreierlabs", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_sitemap_nennt_die_seiten(self):
        sm = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        for u in ("nachkaufen<", "en/", "en/dip-buying<"):
            self.assertIn("https://3kings.dev/" + u, sm)


if __name__ == "__main__":
    unittest.main()


class Kanonisch(unittest.TestCase):
    """Search Console: jede HTML-Seite nennt ihre saubere URL (ohne .html), Feed und Sitemap ebenso."""

    def test_canonical_auf_jeder_seite(self):
        for f in sorted(SITE.rglob("*.html")):
            if f.name == "404.html":
                continue
            html = f.read_text(encoding="utf-8")
            m = re.search(r'<link rel="canonical" href="([^"]+)">', html)
            self.assertIsNotNone(m, f"{f.name}: canonical fehlt")
            self.assertNotIn(".html", m.group(1), f.name)

    def test_keine_html_links_in_feed_und_sitemap(self):
        for name in ("feed.xml", "sitemap.xml", "neu.json"):
            self.assertNotRegex((SITE / name).read_text(encoding="utf-8"), r"3kings\.dev/[^\"<]*\.html", name)
