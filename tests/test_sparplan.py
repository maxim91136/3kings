"""Chronik Sparplan S&P 500 (sparplan.py) und ihre Anzeige: Regel, keine doppelten Tage, gleicher Wert in beiden Akten."""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("sparplan", ROOT / "sparplan.py")
sparplan = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sparplan)


class Chronik(unittest.TestCase):
    KURSE = [("2026-01-30", 100.0), ("2026-02-02", 99.0), ("2026-02-03", 96.0), ("2026-02-04", 98.0), ("2026-03-02", 102.0)]

    def test_regel_wartet_bis_drei_prozent_unter_dem_hoch(self):
        pl, z = sparplan.chronik(self.KURSE, start="2026-02-02")
        self.assertEqual([r["date"] for r in z], ["2026-02-02", "2026-02-03", "2026-02-04", "2026-03-02"])
        self.assertAlmostEqual(pl["sofort"]["units"], 100 / 99 + 100 / 102)
        self.assertAlmostEqual(pl["regel"]["units"], 100 / 96)       # Kauf erst am 3.2. (4 % unter dem Hoch)
        self.assertEqual(pl["regel"]["cash"], 100.0)                 # März-Rate wartet, Kurs steht am Hoch
        self.assertEqual(z[0]["regel"], 100.0)
        self.assertEqual(z[-1]["paid"], 200.0)

    def test_hoch_kennt_die_zukunft_nicht(self):
        _, kurz = sparplan.chronik(self.KURSE[:3], start="2026-02-02")
        _, lang = sparplan.chronik(self.KURSE + [("2026-03-03", 500.0)], start="2026-02-02")
        self.assertEqual(kurz, lang[:len(kurz)])

    def test_reihenfolge_und_doppelte_tage_egal(self):
        self.assertEqual(sparplan.chronik(self.KURSE), sparplan.chronik(self.KURSE[::-1] + self.KURSE[1:3]))

    def test_seite_hat_jeden_tag_einmal(self):
        tage = [r["date"] for r in json.loads((ROOT / "site/sparplan.json").read_text())["rows"]]
        self.assertEqual(tage, sorted(set(tage)))

    def test_gleicher_sparplan_gleicher_wert_in_beiden_akten(self):
        """Sofort-Sparplan S&P 500: in der Sparplan-Akte und als Vergleich der Kronjuwelen."""
        sp = json.loads((ROOT / "site/sparplan.json").read_text())
        kj = {r["date"]: r["spy"] for r in json.loads((ROOT / "site/watch.json").read_text())["elite"]["shadow"]["rows"]}
        gemeinsam = [r for r in sp["rows"] if r["date"] in kj]
        self.assertGreater(len(gemeinsam), 20)
        for r in gemeinsam:
            self.assertAlmostEqual(r["sofort"] / r["paid"], kj[r["date"]], delta=0.0002, msg=r["date"])


class Datenlauf(unittest.TestCase):
    def test_wechselkurs_vor_den_euro_chroniken(self):
        lauf = (ROOT / ".github/workflows/heartbeat.yml").read_text()
        ort = [lauf.index("python " + s) for s in ("fetch_prices.py", "fetch_indicators.py", "heartbeat.py", "trend16.py")]
        self.assertEqual(ort, sorted(ort))


class Seite(unittest.TestCase):
    def test_b3_ist_auf_oberster_ebene_definiert(self):
        """Fehlte diese Hilfsfunktion, blieb die Sparplan-Akte leer (Fehler wurde verschluckt)."""
        self.assertRegex((ROOT / "site/js/index-1.js").read_text(), re.compile(r"^const b3=", re.M))


if __name__ == "__main__":
    unittest.main()
