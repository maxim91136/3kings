"""Mannschaft (core/team.py): Champion-Wahl, Kapitalverteilung, Kosten, Saisontabelle.

Läuft ohne Netz und ohne Dateien aus data/, nur mit künstlichen Kursen (fester Zufallsstart).
Ohne numpy wird das Modul übersprungen.
"""
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError as e:  # pragma: no cover
    raise unittest.SkipTest("numpy fehlt, Rechenlogik nicht prüfbar") from e

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core"))
import lab  # noqa: E402
import team  # noqa: E402

NAMES = PLAYERS = ["BTC", "SPY", "GLD"]
TREND = "Trend SMA200 (Std.)"


def kurse(T=800, seed=11):
    rng = np.random.default_rng(seed)
    r = rng.normal(0.0004, 1.0, (T, 3)) * np.array([0.04, 0.01, 0.008])
    r[520:560, 0] -= 0.02                                   # Bitcoin bricht ein: Trend sollte Halten ablösen
    return 100 * np.cumprod(1 + r, axis=0)


class Mannschaft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = kurse()
        cls.T = len(cls.P)
        cls.res = team.run_team(cls.P, NAMES, PLAYERS)

    def test_form_des_ergebnisses(self):
        r = self.res
        self.assertEqual(r["bounds"], list(range(lab.WARM, self.T - 1, team.SEASON)))
        self.assertEqual(r["alloc"].shape, (self.T, 3))
        for tag in ("team", "halten"):
            net, expo = r[tag]
            self.assertEqual(len(net), self.T - lab.WARM)
            self.assertEqual(len(expo), self.T - lab.WARM)
        for p in PLAYERS:
            self.assertEqual(len(r["history"][p]), len(r["bounds"]))
            self.assertTrue(set(r["history"][p]) <= set(team.STRATS))

    def test_anteile_summe_eins_und_vor_anlauf_null(self):
        a = self.res["alloc"]
        self.assertTrue((a[:lab.WARM] == 0).all())
        self.assertTrue(np.allclose(a[lab.WARM:].sum(axis=1), 1.0))
        self.assertTrue((a >= 0).all())

    def test_inverse_volatilitaet_ruhige_bekommen_mehr(self):
        t = self.res["bounds"][0]
        btc, spy, gld = self.res["alloc"][t]
        self.assertLess(btc, spy)
        self.assertLess(spy, gld)
        vol = lab.returns(self.P)[t - 62: t + 1].std(axis=0, ddof=1)
        self.assertTrue(np.allclose(self.res["alloc"][t], (1 / vol) / (1 / vol).sum()))

    def test_vergleich_haelt_immer_voll(self):
        self.assertTrue(np.allclose(self.res["halten"][1], 1.0))
        team_expo = self.res["team"][1]
        self.assertTrue((team_expo >= -1e-12).all() and (team_expo <= 1 + 1e-12).all())

    def test_start_champion_ist_halten_und_wechsel_nur_an_saisongrenzen(self):
        for p in PLAYERS:
            self.assertIn(self.res["history"][p][0], team.STRATS)
        # Bitcoin bricht nach dem Start ein: der Trendfilter hält weniger als Halten
        self.assertLess(self.res["team"][1].mean(), 1.0)

    def test_feste_strategie_wird_immer_gespielt(self):
        r = team.run_team(self.P, NAMES, PLAYERS, strats={"SPY": [TREND]})
        self.assertEqual(set(r["history"]["SPY"]), {TREND})
        self.assertEqual(r["history"]["BTC"], self.res["history"]["BTC"])

    def test_tilt_gibt_mehr_gewicht(self):
        r = team.run_team(self.P, NAMES, PLAYERS, tilt={"BTC": 2.0})
        t = r["bounds"][0]
        a0, a1 = self.res["alloc"][t], r["alloc"][t]
        self.assertGreater(a1[0], a0[0])
        self.assertAlmostEqual(a1[0] / a1[1], 2 * a0[0] / a0[1])
        self.assertAlmostEqual(a1.sum(), 1.0)

    def test_deckel_wird_eingehalten_und_rest_verteilt(self):
        r = team.run_team(self.P, NAMES, PLAYERS, cap={"GLD": 0.3})
        a = r["alloc"][lab.WARM:]
        self.assertTrue((a[:, 2] <= 0.3 + 1e-9).all())
        self.assertTrue(np.allclose(a.sum(axis=1), 1.0))
        t = r["bounds"][0]
        self.assertAlmostEqual(r["alloc"][t][0] / r["alloc"][t][1], self.res["alloc"][t][0] / self.res["alloc"][t][1])   # Rest anteilig

    def test_kosten_druecken_das_ergebnis(self):
        fest = {p: [TREND] for p in PLAYERS}                    # feste Strategie, damit die Kosten nicht die Wahl ändern
        billig = team.run_team(self.P, NAMES, PLAYERS, strats=fest)
        teuer = team.run_team(self.P, NAMES, PLAYERS, strats=fest, cost_mult=20.0)
        self.assertTrue(np.array_equal(billig["team"][1], teuer["team"][1]))   # gleiche Positionen
        self.assertLess(teuer["team"][0].sum(), billig["team"][0].sum())
        self.assertTrue((teuer["team"][0] <= billig["team"][0] + 1e-15).all())

    def test_umschichtung_kostet_am_tag_nach_der_saisongrenze(self):
        r = self.res
        R, a = lab.returns(self.P), r["alloc"]
        roh = sum(a[:, k] * lab.backtest(np.ones(self.T), R[:, k], team.COST.get(p, 0.0005)) for k, p in enumerate(PLAYERS))
        t = r["bounds"][1]
        abzug = roh[t + 1] - r["halten"][0][t + 1 - lab.WARM]
        self.assertAlmostEqual(abzug, 0.0005 * np.abs(a[t] - a[r["bounds"][0]]).sum())
        self.assertAlmostEqual(roh[t + 2], r["halten"][0][t + 2 - lab.WARM])

    def test_kausal_spaetere_kurse_aendern_fruehere_saison_nicht(self):
        kurz = team.run_team(self.P[:700], NAMES, PLAYERS)
        n = len(kurz["bounds"]) - 1
        for p in PLAYERS:
            self.assertEqual(kurz["history"][p][:n], self.res["history"][p][:n])
        t = kurz["bounds"][n - 1]
        self.assertTrue(np.allclose(kurz["alloc"][lab.WARM:t], self.res["alloc"][lab.WARM:t]))

    def test_saisontabelle(self):
        tab = team.seasons_table(self.res)
        a, b = self.res["team"][0], self.res["halten"][0]
        self.assertEqual(tab.shape, (len(a) // team.SEASON, 2))
        self.assertAlmostEqual(tab[0, 0], np.prod(1 + a[:team.SEASON]) - 1)
        self.assertAlmostEqual(tab[1, 1], np.prod(1 + b[team.SEASON: 2 * team.SEASON]) - 1)


class ChampionWahl(unittest.TestCase):
    def netz(self, vorsprung):
        rng = np.random.default_rng(5)
        basis = rng.normal(0.0005, 0.01, 600)
        jahr = np.sqrt(lab.ANN)
        ziel = team._sharpe(basis[600 - team.LOOK:]) + vorsprung
        sd = basis[600 - team.LOOK:].std(ddof=1)
        return {("X", "alt"): basis, ("X", "neu"): basis + (ziel / jahr * sd - basis[600 - team.LOOK:].mean())}, 599

    def test_herausforderer_braucht_den_abstand(self):
        NET, t = self.netz(team.MARGIN - 0.05)
        self.assertEqual(team._champion(NET, "X", ["alt", "neu"], "alt", t), "alt")
        NET, t = self.netz(team.MARGIN + 0.05)
        self.assertEqual(team._champion(NET, "X", ["alt", "neu"], "alt", t), "neu")

    def test_amtsinhaber_bleibt_bei_gleichstand(self):
        NET, t = self.netz(0.0)
        self.assertEqual(team._champion(NET, "X", ["alt", "neu"], "neu", t), "neu")


class Deckel(unittest.TestCase):
    def test_ohne_deckel_unveraendert(self):
        a = np.array([0.5, 0.3, 0.2])
        self.assertTrue(np.array_equal(team._deckeln(a.copy(), PLAYERS, None), a))

    def test_mehrere_deckel_nacheinander(self):
        a = team._deckeln(np.array([0.6, 0.3, 0.1]), PLAYERS, {"BTC": 0.2, "SPY": 0.35})
        self.assertTrue(np.allclose(a, [0.2, 0.35, 0.45]))      # erst BTC, dann läuft SPY über, Rest zu Gold; Summe bleibt 1

    def test_unerfuellbarer_deckel_laesst_bargeld(self):
        a = team._deckeln(np.array([0.5, 0.3, 0.2]), PLAYERS, {"BTC": 0.1, "SPY": 0.1, "GLD": 0.1})
        self.assertTrue(np.allclose(a, [0.1, 0.1, 0.1]))


if __name__ == "__main__":
    unittest.main()
