"""Zeitmaschine und Kronenwechsel: Die Rechnung im Browser stimmt mit der Gegenrechnung in Python überein, die Texte mit den Zahlen."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import kronen  # noqa: E402
import zeitmaschine as zm  # noqa: E402


class Zeitmaschine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alt = os.getcwd()
        os.chdir(ROOT)

    @classmethod
    def tearDownClass(cls):
        os.chdir(cls.alt)

    def test_warten_kauft_erst_an_der_marke(self):
        p = [100, 110, 99, 88, 100, 120]
        self.assertEqual([k for _, _, k in zm.vergleich(p * 3, 0.2, 1)][:4], [3, 2, 1, 0])

    def test_marke_nie_erreicht_bleibt_bar(self):
        self.assertEqual(zm.vergleich([100.0 + i for i in range(14)], 0.2, 1)[0][1:], (1.0, None))

    @unittest.skipUnless(shutil.which("node"), "ohne node nicht prüfbar")
    def test_browser_rechnet_wie_python(self):
        js = (ROOT / "site/js/zeitmaschine.js").read_text(encoding="utf-8")
        kern = js[js.index("function zeitmaschine"):js.index("(function(){")]
        p = [v for _, v in zm.kurse()]
        for x, j in ((0.1, 10), (0.2, 20), (0.3, 30)):
            code = kern + f"process.stdout.write(JSON.stringify(zeitmaschine({json.dumps(p)},{x},{j * 12}).filter(Boolean)))"
            browser = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
            soll = zm.vergleich(p, x, j)
            self.assertEqual(len(browser), len(soll))
            for i, (b, (s, w, k)) in enumerate(zip(browser, soll, strict=True)):
                self.assertAlmostEqual(b["s"], s)
                self.assertAlmostEqual(b["w"], w)
                self.assertEqual(b["k"], -1 if k is None else i + k)

    def test_gegenprobe_im_text_stimmt(self):
        p = [v for _, v in zm.kurse()]
        z = zm.vergleich(p, 0.2, 20, *zm.mit_dividenden(zm.kurse()))
        n = zm.zaehlung(z)
        js = (ROOT / "site/js/zeitmaschine.js").read_text(encoding="utf-8")
        self.assertIn(f"in {n['warten']} Monaten, sofort in {n['sofort']}, gleich {n['gleich']}", js)
        mittel = [f"{sum(r[i] for r in z) / len(z):.2f}" for i in (1, 0)]
        self.assertIn(f"{mittel[0]} versus {mittel[1]}", js)
        q = [w / s for s, w, _ in z]
        self.assertIn(f"brought {max(q) - 1:.0%}".replace("%", " %"), js)
        self.assertIn(f"the worst {1 - min(q):.0%}".replace("%", " %"), js)


class Kronen(unittest.TestCase):
    def test_hoechste_jahresveraenderung_traegt_die_krone(self):
        self.assertEqual(kronen.krone([2000, 0.1, 0.2, None]), "GLD")
        self.assertEqual(kronen.krone([2020, 0.1, 0.2, 0.3]), "BTC")
        self.assertEqual(kronen.krone([2022, -0.1, -0.2, -0.3]), "SPY")

    def test_kronen_zaehlen_nur_volle_jahre(self):
        d = json.loads((ROOT / "site/kronen.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(d["kronen"].values()), len(d["jahre"]) - d["vorlaeufig"])
        self.assertTrue(all(z[3] is None for z in d["jahre"] if z[0] < 2013))


if __name__ == "__main__":
    unittest.main()
