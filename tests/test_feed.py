"""Feed „Was ist neu“ und strukturierte Daten: Datei, Feed und Seite bleiben im Gleichklang."""
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT))
import feed  # noqa: E402


class Feed(unittest.TestCase):
    def setUp(self):
        self.items = json.loads((SITE / "neu.json").read_text(encoding="utf-8"))["items"]

    def test_feed_ist_aktuell(self):
        self.assertEqual((SITE / "feed.xml").read_text(encoding="utf-8"), feed.baue(self.items),
                         "python3 feed.py ausführen")

    def test_feed_ist_gueltiges_atom(self):
        root = ET.fromstring((SITE / "feed.xml").read_bytes())
        ns = {"a": "http://www.w3.org/2005/Atom"}
        self.assertEqual(len(root.findall("a:entry", ns)), len(self.items))

    def test_eintraege_vollstaendig_und_nur_eigene_links(self):
        for i in self.items:
            self.assertRegex(i["date"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertTrue(i["title"] and i["text"])
            self.assertTrue(i["link"].startswith("https://3kings.dev/"), i["link"])

    def test_seite_verweist_auf_feed_und_skript(self):
        html = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn('type="application/atom+xml"', html)
        self.assertIn('src="js/neu.js"', html)
        self.assertTrue((SITE / "js" / "neu.js").exists())

    def test_json_ld_gueltig_ohne_fremde_adressen(self):
        html = (SITE / "index.html").read_text(encoding="utf-8")
        bloecke = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(bloecke), 1)
        d = json.loads(bloecke[0])
        self.assertEqual(d["@type"], "WebSite")
        for u in re.findall(r"https?://[^\s\"]+", bloecke[0]):
            if u != "https://schema.org":
                self.assertTrue(u.startswith("https://3kings.dev/"), u)


if __name__ == "__main__":
    unittest.main()
