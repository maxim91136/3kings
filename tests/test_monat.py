"""Monatszahlen für den Monatsbericht: von Hand nachgerechnete kleine Reihe."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import monat  # noqa: E402

REIHE = {"2025-12-30": 90.0, "2025-12-31": 100.0, "2026-01-30": 150.0, "2026-02-02": 120.0, "2026-02-27": 135.0, "2026-03-02": 60.0}


class Monat(unittest.TestCase):
    def test_kennzahlen(self):
        z = monat.zahlen(REIHE, "2026-02")
        self.assertEqual((z["datum"], z["ende"], z["tief"], z["hoch"]), ("2026-02-27", 135, 120, 135))
        self.assertAlmostEqual(z["monat"], -0.1)
        self.assertAlmostEqual(z["jahr"], 0.35)
        self.assertEqual((z["abstand_hoch"], z["hoch_am"]), (0.1, "2026-01-30"))
        self.assertEqual((z["jahr_tief"], z["jahr_hoch"], z["jahr_rueckgang"]), (120, 150, 0.2))

    def test_ohne_vormonat_keine_zahl(self):
        self.assertIsNone(monat.zahlen(REIHE, "2025-12"))
        self.assertIsNone(monat.zahlen(REIHE, "2026-04"))
        self.assertIsNone(monat.zahlen({"2026-01-30": 1.0, "2026-02-27": 2.0}, "2026-02")["jahr"])

    def test_euro_nimmt_den_letzten_bekannten_kurs(self):
        self.assertEqual(monat.euro({"2026-01-01": 5, "2026-01-03": 10, "2026-01-05": 10}, {"2026-01-02": 2, "2026-01-05": 4}),
                         {"2026-01-03": 5, "2026-01-05": 2.5})


if __name__ == "__main__":
    unittest.main()
