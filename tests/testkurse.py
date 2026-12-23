"""Künstliche, feste Kursreihen für die Tests. Die echten Rohkurse liegen nicht im Repo (kurse_holen.py holt sie im Datenlauf).

Aufbau wie die echten Dateien, Enddatum = letzter Handelstag der Chronik. Die Werte sind Zufall mit festem Startwert, keine Kurse."""
import csv
import json
import zlib
from pathlib import Path

import numpy

ROOT = Path(__file__).resolve().parent.parent
ROHKURSE = tuple(f"data/{n}.csv" for n in ("prices", "spx_long", "elite", "elite_home", "candidates", "gold_spot", "ind_W5000", "ind_EURUSD"))


def reihe(name, start, ende, anfang, trend=0.0003, schwankung=0.01):
    """{Datum: Wert} für alle Werktage von start bis ende."""
    rng = numpy.random.default_rng(zlib.crc32(name.encode()))
    tage = numpy.arange(numpy.datetime64(start), numpy.datetime64(ende) + numpy.timedelta64(1, "D"))
    tage = tage[numpy.is_busday(tage)]
    werte = anfang * numpy.exp(numpy.cumsum(rng.normal(trend, schwankung, len(tage))))
    return {str(t): round(float(w), 4) for t, w in zip(tage, werte, strict=True)}


def _schreibe(pfad, spalten):
    with open(pfad, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", *spalten])
        for d in sorted({d for s in spalten.values() for d in s}):
            w.writerow([d, *(s.get(d, "") for s in spalten.values())])


def schreibe(ordner):
    """Legt alle Rohkurs-Dateien in ordner/data an."""
    data = Path(ordner) / "data"
    ende = json.loads((ROOT / "data" / "state.json").read_text())["last_date"]
    mitglieder = json.loads((ROOT / "data" / "elite_members.json").read_text())
    for e in json.loads((ROOT / "data" / "elite_hist.json").read_text()):
        mitglieder += [m for m in e["members"] if m not in mitglieder]
    _schreibe(data / "prices.csv", {"BTC": reihe("BTC", "2015-07-20", ende, 280, 0.0018, 0.035), "SPY": reihe("SPY", "2015-07-20", ende, 176), "GLD": reihe("GLD", "2015-07-20", ende, 105)})
    _schreibe(data / "spx_long.csv", {"SPX": reihe("SPX", "1927-12-30", ende, 17.66, 0.00024)})
    _schreibe(data / "elite.csv", {m: reihe(m, "2000-01-03", ende, 20, 0.0006, 0.013) for m in mitglieder})
    _schreibe(data / "elite_home.csv", {m: reihe(m + "-heim", "2000-01-03", ende, 20, 0.0006, 0.013) for m in mitglieder if "." in m} or {"X": {}})
    _schreibe(data / "candidates.csv", {n: reihe(n, "2014-01-02", ende, 50) for n in ("URTH", "VT", "QUAL", "MTUM", "USMV", "XLK", "TLT", "IEF", "EFA", "EEM", "ETH")})
    _schreibe(data / "gold_spot.csv", {"value": reihe("GC=F", "2000-08-30", ende, 274, 0.0004)})
    _schreibe(data / "ind_W5000.csv", {"value": reihe("W5000", "1989-01-03", ende, 2718)})
    _schreibe(data / "ind_EURUSD.csv", {"value": reihe("EURUSD", "2000-01-03", ende, 1.15, 0, 0.004)})
