"""Rohkurse Dritter: bei jedem Lauf frisch geholt, nie im Repo. Fehlt eine Pflichtreihe, bricht der Lauf ab."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import kurse_holen  # noqa: E402

ROHKURSE = {f"data/{n}.csv" for n in kurse_holen.QUELLE}
WF = ROOT / ".github" / "workflows"


class NichtImRepo(unittest.TestCase):
    def test_gitignore_nennt_jede_reihe(self):
        self.assertLessEqual(ROHKURSE, set((ROOT / ".gitignore").read_text(encoding="utf-8").split("\n")))

    def test_keine_rohkurse_eingecheckt(self):
        git = shutil.which("git")
        if not git or not (ROOT / ".git").exists():
            self.skipTest("kein Git-Klon")
        liste = subprocess.run([git, "-C", str(ROOT), "ls-files", "data"], capture_output=True, text=True, check=True).stdout.split("\n")
        self.assertEqual(ROHKURSE & set(liste), set())


class Workflows(unittest.TestCase):
    def test_datenlauf_holt_zuerst_die_kurse(self):
        lauf = (WF / "heartbeat.yml").read_text(encoding="utf-8")
        schritte = [z.split("run: ", 1)[1] for z in lauf.split("\n") if "run: python" in z or "run: timeout" in z]
        self.assertTrue(schritte[0].startswith("python kurse_holen.py"))
        self.assertNotIn("||", schritte[0].split("#")[0], "ein Fehler muss den Lauf beenden")

    def test_jeder_workflow_mit_rechenskript_holt_kurse(self):
        for name in ("adhoc", "candidates", "elitebank", "ftse", "heartbeat", "lookup", "screen", "silver", "topx"):
            self.assertIn("python kurse_holen.py", (WF / f"{name}.yml").read_text(encoding="utf-8"), name)


class Holen(unittest.TestCase):
    def setUp(self):
        self.alt, self.tmp = os.getcwd(), tempfile.mkdtemp(prefix="kurse-")
        os.mkdir(os.path.join(self.tmp, "data"))
        os.chdir(self.tmp)
        self.laeufe = []

    def tearDown(self):
        os.chdir(self.alt)
        shutil.rmtree(self.tmp)

    def starte(self, namen, liefert):
        """liefert(skript, lauf) -> Reihen, die dieser Abruf schreibt."""
        def abruf(skript):
            self.laeufe.append(skript)
            for n in liefert(skript, self.laeufe.count(skript)):
                Path(f"data/{n}.csv").write_text(f"neu {len(self.laeufe)}")
        aus = io.StringIO()
        with mock.patch.object(kurse_holen, "starte", abruf), mock.patch.object(kurse_holen.time, "sleep"), contextlib.redirect_stdout(aus):
            kurse_holen.main(namen)
        return aus.getvalue()

    @staticmethod
    def alles(skript, _lauf):
        return [n for n, s in kurse_holen.QUELLE.items() if s == skript]

    def test_jedes_skript_laeuft_einmal(self):
        self.starte([], self.alles)
        self.assertEqual(sorted(self.laeufe), sorted({s for s in kurse_holen.QUELLE.values() if s != "fetch_candidates.py"}))

    def test_zweiter_versuch_nur_fuer_fehlende(self):
        self.starte([], lambda s, lauf: [] if s == "fetch_spx.py" and lauf == 1 else self.alles(s, lauf))
        self.assertEqual(self.laeufe.count("fetch_spx.py"), 2)
        self.assertEqual(self.laeufe.count("fetch_prices.py"), 1)

    def test_fehlende_pflichtreihe_bricht_ab(self):
        with self.assertRaises(SystemExit) as e:
            self.starte([], lambda s, lauf: [n for n in self.alles(s, lauf) if n != "ind_EURUSD"])
        self.assertIn("ind_EURUSD", str(e.exception))
        self.assertEqual(self.laeufe.count("fetch_indicators.py"), kurse_holen.RUNDEN)

    def test_alte_datei_zaehlt_nicht_als_geholt(self):
        Path("data/spx_long.csv").write_text("alt")
        with self.assertRaises(SystemExit):
            self.starte(["spx_long"], lambda *_: [])

    def test_ohne_entbehrliche_reihe_geht_es_weiter(self):
        aus = self.starte([], lambda s, lauf: [n for n in self.alles(s, lauf) if n != "ind_W5000"])
        self.assertIn("Ohne: ind_W5000", aus)

    def test_unbekannte_reihe(self):
        with self.assertRaises(SystemExit):
            self.starte(["dax"], self.alles)

    def test_fehler_im_abrufskript_beendet_den_lauf_nicht(self):
        with mock.patch.object(kurse_holen.runpy, "run_path", side_effect=[OSError("kein Netz"), SystemExit("keine Quelle"), SystemExit(0)]):
            with contextlib.redirect_stdout(io.StringIO()) as aus, contextlib.redirect_stderr(io.StringIO()):
                for _ in range(3):
                    kurse_holen.starte("fetch_spx.py")
        self.assertIn("keine Quelle", aus.getvalue())


if __name__ == "__main__":
    unittest.main()
