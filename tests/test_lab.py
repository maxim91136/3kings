"""Rechenlogik des Labors (core/lab.py): Bausteine gegen einfache Nachrechnungen, Kosten, Kausalität.

Läuft ohne Netz und ohne Dateien aus data/, nur mit künstlichen Kursen (fester Zufallsstart).
Ohne numpy wird das Modul übersprungen (die Rechenlogik braucht numpy).
"""
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError as e:  # pragma: no cover
    raise unittest.SkipTest("numpy fehlt, Rechenlogik nicht prüfbar") from e

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core"))
import lab  # noqa: E402

NAMES = ["BTC", "SPY", "GLD", "SLV"]


def kurse(T=760, seed=7, n=4):
    """Künstliche Kurse: geometrische Zufallsbewegung mit leichtem Aufwärtstrend und einem Einbruch."""
    rng = np.random.default_rng(seed)
    vol = np.array([0.04, 0.01, 0.008, 0.015])[:n]
    r = rng.normal(0.0004, 1.0, (T, n)) * vol
    r[400:430] -= 0.01                                   # gemeinsamer Einbruch (Stress)
    return 100 * np.cumprod(1 + r, axis=0)


class Daten(unittest.TestCase):
    def test_load_prices_liest_kopf_und_zeilen(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.csv")
            with open(p, "w") as f:
                f.write("date,BTC,SPY\n2020-01-01,10,100\n2020-01-02,11,99.5\n")
            dates, names, P = lab.load_prices(p)
        self.assertEqual(dates, ["2020-01-01", "2020-01-02"])
        self.assertEqual(names, ["BTC", "SPY"])
        self.assertEqual(P.tolist(), [[10.0, 100.0], [11.0, 99.5]])

    def test_returns_erster_tag_null(self):
        R = lab.returns(np.array([[100.0], [110.0], [99.0]]))
        self.assertEqual(R[0, 0], 0.0)
        self.assertAlmostEqual(R[1, 0], 0.10)
        self.assertAlmostEqual(R[2, 0], -0.10)


class Bausteine(unittest.TestCase):
    def setUp(self):
        self.x = kurse()[:, 1]
        self.y = kurse(seed=8)[:, 1]

    def test_sma_gleich_einfachem_mittel(self):
        m = lab.sma(self.x, 50)
        self.assertTrue(np.isnan(m[:49]).all())
        for i in (49, 300, len(self.x) - 1):
            self.assertAlmostEqual(m[i], self.x[i - 49: i + 1].mean(), places=8)

    def test_rolling_std_gleich_stichprobenstreuung(self):
        s = lab.rolling_std(self.x, 20)
        self.assertTrue(np.isnan(s[:19]).all())
        for i in (19, 250, len(self.x) - 1):
            self.assertAlmostEqual(s[i], self.x[i - 19: i + 1].std(ddof=1), places=6)

    def test_rolling_corr_gleich_numpy(self):
        c = lab.rolling_corr(self.x, self.y, 60)
        for i in (59, 400, len(self.x) - 1):
            self.assertAlmostEqual(c[i], np.corrcoef(self.x[i - 59: i + 1], self.y[i - 59: i + 1])[0, 1], places=6)
        self.assertAlmostEqual(lab.rolling_corr(self.x, self.x, 60)[-1], 1.0, places=6)

    def test_expanding_z_nutzt_nur_vergangenheit(self):
        x = np.arange(1.0, 301.0)
        x[5] = np.nan                                       # Lücken zählen nicht mit
        z = lab.expanding_z(x, min_n=250)
        hist = x[:260][np.isfinite(x[:260])]
        self.assertTrue(np.isnan(z[:251]).all())
        self.assertAlmostEqual(z[260], (x[260] - hist.mean()) / hist.std(), places=8)
        x2 = x.copy()
        x2[280:] = 1e6                                      # Zukunft ändern darf z[260] nicht ändern
        self.assertEqual(lab.expanding_z(x2, min_n=250)[260], z[260])

    def test_expanding_below_quantile(self):
        x = np.concatenate([np.arange(1.0, 251.0), [10.0, 249.0, np.nan, 1000.0]])
        out = lab.expanding_below_quantile(x, q=0.7, min_n=250)
        self.assertFalse(out[:250].any())                   # erst nach min_n Werten
        self.assertTrue(out[250])                           # 10 liegt klar im unteren Teil
        self.assertFalse(out[251])                          # 249 liegt über dem 70-%-Wert
        self.assertFalse(out[252])                          # Lücke
        self.assertFalse(out[253])

    def test_stress_score_begrenzt_und_steigt_im_einbruch(self):
        P = kurse()
        S = lab.stress_score(P, NAMES)
        self.assertEqual(S.shape, (len(P),))
        ok = S[np.isfinite(S)]
        self.assertTrue(len(ok) > 300)
        self.assertTrue((ok >= -3).all() and (ok <= 3).all())
        self.assertGreater(np.nanmean(S[410:440]), np.nanmean(S[330:400]))

    def test_stress_score_mit_nur_einem_markt(self):
        P = kurse()
        S = lab.stress_score(P[:, 1:2], ["SPY"])
        self.assertTrue(np.isfinite(S[-1]))


class Backtest(unittest.TestCase):
    def test_gewicht_wirkt_erst_am_folgetag_und_kostet(self):
        w = np.array([1.0, 1.0, 0.0, 0.0])
        r = np.array([0.5, 0.10, -0.20, 0.30])
        net = lab.backtest(w, r, 0.01)
        self.assertEqual(net[0], 0.0)                         # Rendite des ersten Tags zählt nie
        self.assertAlmostEqual(net[1], 1.0 * 0.10 - 0.01 * 1.0)   # Einstieg kostet
        self.assertAlmostEqual(net[2], 1.0 * -0.20)           # kein Umsatz am Vortag
        self.assertAlmostEqual(net[3], 0.0 - 0.01 * 1.0)      # Ausstieg kostet, danach nicht investiert

    def test_metrics_bekannte_reihe(self):
        net = np.array([0.0, 0.10, -0.50, 0.20])
        m = lab.metrics(net, np.array([1.0, 1.0, 1.0, 0.0]))
        self.assertAlmostEqual(m["final"], 1.1 * 0.5 * 1.2)
        self.assertAlmostEqual(m["mdd"], 0.5)
        self.assertAlmostEqual(m["worst"], -0.5)
        self.assertAlmostEqual(m["tail"], -0.5)
        self.assertAlmostEqual(m["pos"], 2 / 3)
        self.assertAlmostEqual(m["invested"], 1.0)
        self.assertAlmostEqual(m["calmar"], m["cagr"] / 0.5)

    def test_metrics_ohne_schwankung_und_ohne_investition(self):
        m = lab.metrics(np.zeros(10), np.zeros(10))
        self.assertEqual((m["sharpe"], m["mdd"], m["calmar"], m["pos"], m["invested"]), (0.0, 0.0, 0.0, 0.0, 0.0))
        self.assertAlmostEqual(m["final"], 1.0)

    def test_bootstrap_erkennt_klaren_vorteil_und_keinen(self):
        rng = np.random.default_rng(3)
        b = rng.normal(0.0, 0.01, 1500)
        obs, p, (lo, hi) = lab.sharpe_diff_bootstrap(b + 0.002, b, n_boot=300)
        self.assertGreater(obs, 0)
        self.assertLess(p, 0.05)
        self.assertLessEqual(lo, hi)
        self.assertGreater(lo, 0)
        obs0, p0, _ = lab.sharpe_diff_bootstrap(b, b, n_boot=300)
        self.assertEqual(obs0, 0.0)
        self.assertEqual(p0, 1.0)                             # gleich ist nicht besser
        self.assertEqual(lab.sharpe_diff_bootstrap(b + 0.002, b, n_boot=300), (obs, p, (lo, hi)))   # fester Zufallsstart

    def test_tresor_sichert_gewinne_gestaffelt(self):
        tot, vault, killed = lab.vault_path(np.array([0.10, 0.10, -0.05]))
        self.assertFalse(killed)
        self.assertAlmostEqual(vault, 0.3 * 0.10 + 0.3 * (1.07 * 1.10 - 1.07))   # je 30 % des neuen Gewinns
        eq = (1.07 * 1.10 - 0.3 * (1.07 * 1.10 - 1.07)) * 0.95
        self.assertAlmostEqual(tot[-1], eq + vault)

    def test_tresor_notaus_friert_ein(self):
        tot, vault, killed = lab.vault_path(np.array([-0.5, 0.9, 0.9]))
        self.assertTrue(killed)
        self.assertEqual(vault, 0.0)
        self.assertEqual(tot.tolist(), [0.5, 0.5, 0.5])       # nach dem Not-Aus wird nicht mehr gehandelt


class Strategien(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = kurse()
        cls.S = lab.build_strategies(NAMES, 0.0005)
        cls.W = {n: f(cls.P, 1) for n, f in cls.S.items()}

    def test_alle_zwoelf_vorhanden_und_im_rahmen(self):
        self.assertEqual(len(self.S), 12)
        for n, w in self.W.items():
            self.assertEqual(w.shape, (len(self.P),), n)
            self.assertTrue(np.isfinite(w).all(), n)
            self.assertTrue((w >= 0).all() and (w <= 1).all(), n)

    def test_halten_ist_immer_voll_investiert(self):
        self.assertTrue((self.W["Halten (Baseline)"] == 1).all())

    def test_trend_folgt_der_linie(self):
        w, x = self.W["Trend SMA200 (Std.)"], self.P[:, 1]
        self.assertTrue((w[:199] == 0).all())                 # ohne Linie nicht investiert
        m = lab.sma(x, 200)
        self.assertTrue(np.array_equal(w[199:], (x[199:] > m[199:]).astype(float)))
        steigend = np.linspace(100, 200, 300)[:, None]
        self.assertTrue((lab.build_strategies(["A"], 0)["Trend 50 (Std.)"](steigend, 0)[49:] == 1).all())
        self.assertTrue((lab.build_strategies(["A"], 0)["Trend 50 (Std.)"](steigend[::-1], 0) == 0).all())

    def test_trendmix_ist_mittel_der_vier_linien(self):
        erwartet = np.mean([self.W[k] for k in ("Trend 50 (Std.)", "Trend SMA100 (Std.)", "Trend SMA200 (Std.)", "Trend 300 (Std.)")], axis=0)
        self.assertTrue(np.allclose(self.W["Trend-Mix 50/100/200/300 (Std.)"], erwartet))
        self.assertTrue(set(np.unique(self.W["Trend-Mix 50/100/200/300 (Std.)"])) <= {0.0, 0.25, 0.5, 0.75, 1.0})

    def test_momentum_vergleicht_mit_vor_einem_jahr(self):
        w, x = self.W["Momentum 12M (Std.)"], self.P[:, 1]
        self.assertTrue((w[:252] == 0).all())
        self.assertTrue(np.array_equal(w[252:], (x[252:] > x[:-252]).astype(float)))

    def test_voltarget_senkt_bei_hoher_schwankung(self):
        ruhig = self.S["Vol-Target 15% (Std.)"](self.P, 2)     # Gold, ruhig
        wild = self.S["Vol-Target 15% (Std.)"](self.P, 0)      # Bitcoin, schwankt stark
        self.assertTrue((ruhig[:19] == 0).all())
        self.assertGreater(ruhig[100:].mean(), wild[100:].mean())
        sd = lab.rolling_std(lab.returns(self.P)[:, 0], 20)[-1] * math.sqrt(lab.ANN)
        self.assertAlmostEqual(wild[-1], min(1.0, 0.15 / sd), places=8)

    def test_dipaufbau_stufen(self):
        f = lab.build_strategies(["A"], 0)["Dip-Aufbau (Std.)"]
        x = np.array([100, 100, 89, 79, 69, 80, 94, 96, 100.0])[:, None]
        w = f(x, 0)
        self.assertTrue(np.allclose(w, [0.7, 0.7, 0.8, 0.9, 1.0, 1.0, 1.0, 0.7, 0.7]))   # Stufen bleiben, bis 95 % des Hochs erreicht sind

    def test_raupe_nur_in_ruhigem_aufwaertstrend(self):
        w, x = self.W["RAUPE (ruhiger Aufwaertstrend)"], self.P[:, 1]
        self.assertTrue(set(np.unique(w)) <= {0.0, 1.0})
        self.assertTrue((w[:250] == 0).all())                 # erst nach genug Historie
        m = lab.sma(x, 100)
        self.assertTrue((x[w == 1] > m[w == 1]).all())
        self.assertGreater(w.sum(), 0)

    def test_stress_senkt_im_einbruch(self):
        w = self.W["STRESS-Thermometer (cross-asset)"]
        self.assertLess(w[410:440].mean(), w[330:400].mean())

    def test_ege_erst_nach_anlaufzeit(self):
        w = self.W["EGE (evidenz-gesteuert)"]
        self.assertTrue((w[:lab.WARM] == 0).all())

    def test_ege_investiert_bei_klarem_nachweis(self):
        rng = np.random.default_rng(1)
        stark = (100 * np.cumprod(1 + rng.normal(0.003, 0.004, 700)))[:, None]   # fast nur aufwärts
        w = lab.build_strategies(["SPY"], 0.0005)["EGE (evidenz-gesteuert)"](stark, 0)
        self.assertGreater(w[lab.WARM:].mean(), 0.8)


class Kausalitaet(unittest.TestCase):
    def test_keine_strategie_schaut_in_die_zukunft(self):
        P = kurse()
        self.assertEqual(lab.causality_test(lab.build_strategies(NAMES, 0.0005), P, n_cuts=2), [])

    def test_selbsttest_findet_blick_in_die_zukunft(self):
        P = kurse()

        def schummler(P, a):                                  # kennt den Schlusskurs des letzten Tags
            return (P[:, a] < P[-1, a]).astype(float)
        bad = lab.causality_test({"ehrlich": lambda P, a: np.ones(len(P)), "schummler": schummler}, P, n_cuts=6)
        self.assertTrue(bad)
        self.assertEqual({b[0] for b in bad}, {"schummler"})


if __name__ == "__main__":
    unittest.main()
