"""Zeitmaschine und Kronenwechsel: Die Rechnung im Browser stimmt mit der Gegenrechnung in Python überein, die Texte mit den Zahlen."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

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
        p, a, b = zm.reihen(zm.shiller())
        for x, j in ((0.1, 10), (0.2, 20), (0.3, 30)):
            code = kern + f"process.stdout.write(JSON.stringify(zeitmaschine({json.dumps(p)},{x},{j * 12},{json.dumps(a)},{json.dumps(b)}).filter(Boolean)))"
            browser = json.loads(subprocess.run(["node", "-"], input=code, capture_output=True, text=True, check=True).stdout)
            for i, (z, (s, w, k)) in enumerate(zip(browser, zm.vergleich(p, x, j, a, b), strict=True)):
                self.assertAlmostEqual(z["s"], s)
                self.assertAlmostEqual(z["w"], w)
                self.assertEqual(z["k"], -1 if k is None else i + k)

    def test_gegenproben_im_text_stimmen(self):
        js = (ROOT / "site/js/zeitmaschine.js").read_text(encoding="utf-8")
        namen = ["kurzer Zins", "Monatsschluss", "Monatsschluss ohne Dividenden und Zins"]
        if Path("data/spx_long.csv").exists():
            proben = zm.gegenproben()
        else:  # Rohkurse liegen nicht im Repo: Proben mit Monatsschlüssen nur prüfbar nach python3 kurse_holen.py spx_long
            namen = namen[:1]
            with mock.patch.object(zm, "monatsschluesse", return_value={z[0]: z[1] for z in zm.shiller()}):
                proben = {n: zm.gegenproben()[n] for n in namen}
        for name in namen:
            z = proben[name]
            self.assertIn(f"sofort {z['sofort']}, warten {z['warten']}", js)
            self.assertIn(f"at once {z['sofort']}, waiting {z['warten']}", js)
        self.assertTrue(all(z["mittel_warten"] <= z["mittel_sofort"] for z in proben.values()))

    def test_schritt_fuer_schritt_kommt_dasselbe_heraus(self):
        """Zweiter Rechenweg: zwei Konten, Monat für Monat."""
        d = zm.shiller()
        p, a, b = zm.reihen(d)
        soll = zm.vergleich(p, 0.2, 20, a, b)
        for i in range(0, len(soll), 37):
            anteile, konto, gekauft = 1 / p[i], 1.0, 0.0
            hoch = max(p[:i + 1])
            if p[i] <= hoch * 0.8:
                gekauft, konto = konto / p[i], 0.0
            for t in range(i + 1, i + 241):
                je_anteil = d[t][2] / 12
                anteile += anteile * je_anteil / p[t]
                gekauft += gekauft * je_anteil / p[t]
                konto *= 1 + d[t][3] / 1200
                hoch = max(hoch, p[t])
                if konto and p[t] <= hoch * 0.8:
                    gekauft, konto = konto / p[t], 0.0
            self.assertAlmostEqual(anteile * p[i + 240], soll[i][0], places=6)
            self.assertAlmostEqual(gekauft * p[i + 240] + konto, soll[i][1], places=6)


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
