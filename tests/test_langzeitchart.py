"""S&P-500-Langzeitchart: nur offene Daten bis 06/2023, Rückgänge und Renditen gegen eine einfache Nachrechnung."""
import csv
import json
import sys
import unittest
from pathlib import Path

ORDNER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ORDNER))
import longchart  # noqa: E402


class Langzeitchart(unittest.TestCase):
    def setUp(self):
        self.m = longchart.monate(ORDNER / "data/shiller.csv")
        self.j = json.loads((ORDNER / "site/spx_long.json").read_text())

    def test_nur_offener_zeitraum_ohne_luecke(self):
        monate = [k for k, _ in self.j["rows"]]
        self.assertEqual((monate[0], monate[-1], len(monate)), ("1927-12", "2023-06", 1147))
        with open(ORDNER / "data/shiller.csv") as f:
            quelle = {z["Date"][:7]: float(z["SP500"]) for z in csv.DictReader(f)}
        self.assertTrue(all(quelle[k] == p for k, p in self.j["rows"]))

    def test_rueckgaenge(self):
        kurs = dict(map(tuple, self.j["rows"]))
        for t in self.j["tiefs"]:
            hoch = max(p for k, p in kurs.items() if k <= t["m"])
            self.assertAlmostEqual(t["r"], 1 - kurs[t["m"]] / hoch, 3)
            self.assertGreaterEqual(kurs[t["auf"]], hoch)
        self.assertEqual(self.j["tiefs"][0]["auf"][:4], "1954")

    def test_renditen(self):
        jahre = 1146 / 12
        self.assertAlmostEqual(self.j["cagr"], (self.m[-1][1] / self.m[0][1]) ** (1 / jahre) - 1, 4)
        self.assertEqual(longchart.jahresrendite([("a", 100, 0), ("b", 100, 12)] * 1), (0.0, round(1.01 ** 12 - 1, 4)))

    def test_ohne_erholung_bleibt_es_offen(self):
        self.assertIsNone(longchart.tief([("a", 10, 0), ("b", 5, 0)], "a", "b")["auf"])


if __name__ == "__main__":
    unittest.main()
