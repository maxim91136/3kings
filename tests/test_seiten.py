"""Seiten aus seiten.py: im Gleichklang mit dem Code, zweisprachig verlinkt, ohne Skripte und Fremdes.

Die Rohkurse liegen nicht im Repo. Deshalb wird die Seite hier mit künstlichen Kursen gebaut und ohne Zahlen und Daten
verglichen; die echten Zahlen schreibt der Datenlauf. Ob sie zum Text passen, prüft der Test an den Tabellen der Seite.
"""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import seiten  # noqa: E402
import testkurse  # noqa: E402

DATEIEN = [SITE / "nachkaufen.html", SITE / "en" / "dip-buying.html", SITE / "en" / "index.html"]


def ohne_zahlen(html):
    monate = "Jan(?:uar|uary)?|Feb(?:ruar|ruary)?|März|Mar(?:ch)?|Apr(?:il)?|Mai|May|Jun[ie]?|Jul[iy]?|Aug(?:ust)?|Sep(?:tember)?|O[kc]t(?:ober)?|Nov(?:ember)?|De[zc](?:ember)?"
    return re.sub(r"[−+-]?#(?:[.,]#)*", "#", re.sub(rf"\d+|\b(?:{monate})\b", "#", html))


def tabellen(html):
    """{Spieler: {Variante: Endwert}} aus der deutschen Seite."""
    out = {}
    for nm, t in zip(("BTC", "SPY", "GLD"), re.findall(r"<tbody>(.*?)</tbody>", html, re.S), strict=True):
        werte = [float(re.findall(r"<td>(.*?)</td>", z)[1].replace(".", "").replace(",", ".")) for z in re.findall(r"<tr>(.*?)</tr>", t)]
        out[nm] = dict(zip("ABCD", werte, strict=True))
    return out


class Seiten(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "data").mkdir()
            testkurse.schreibe(tmp)
            cls.d = seiten.rechnen(Path(tmp) / "data" / "prices.csv")
        cls.werte = tabellen((SITE / "nachkaufen.html").read_text(encoding="utf-8"))

    def test_seiten_sind_aktuell(self):
        for datei, sp in (("nachkaufen.html", "de"), ("en/dip-buying.html", "en")):
            self.assertEqual(ohne_zahlen((SITE / datei).read_text(encoding="utf-8")), ohne_zahlen(seiten.seite_nachkaufen(sp, self.d)), "python3 seiten.py")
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
        a, b = (self.werte["BTC"][v] for v in "AB")
        self.assertLess(abs(b / a - 1), 0.05, "Text zu Bitcoin prüfen")
        for nm in ("SPY", "GLD"):
            r = self.werte[nm]
            self.assertTrue(all(r["A"] >= r[v] for v in "BCD"), f"{nm}: Text „Einmalanlage vorn“ prüfen")
        for nm, r in self.werte.items():
            self.assertTrue(r["C"] < r["A"] and r["D"] < r["A"], f"{nm}: Text zu Sparplan prüfen")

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
