"""Die Rechen- und Abrufskripte im Hauptordner laufen offline auf dem festgeschriebenen Stand und ändern nichts, was nicht aus den Daten folgt.

Jedes Skript läuft mit gesperrtem Netz in einer Kopie von data/ und site/ (das echte Repo bleibt unberührt, das wird geprüft).
Danach gilt:
- Skripte, die ohne Netz auskommen, laufen ohne Fehler durch.
- Skripte, die Daten abrufen, scheitern ohne Netz sauber und lassen die alten Daten unverändert (das versprechen ihre Meldungen).
- Die Rohkurse liegen nicht im Repo, gerechnet wird mit künstlichen Kursen (testkurse.py). Dateien, die aus Kursen folgen (AUS_KURSEN),
  müssen dieselben Bestandteile haben wie der eingecheckte Stand; ihre Zahlen schreibt der Datenlauf.
- Alle übrigen Dateien, die aus den Daten folgen, stimmen nach dem Lauf mit dem eingecheckten Stand überein (Rechnung reproduzierbar).
  Ausgenommen sind Dateien, die von der Uhrzeit oder von Live-Quellen abhängen (VOLATIL).
Ohne numpy wird das Modul übersprungen (die Rechenskripte brauchen numpy).
"""
import contextlib
import copy
import datetime
import json
import hashlib
import io
import os
import random
import shutil
import socket
import sys
import tempfile
import time
import zlib
import unittest
from pathlib import Path

try:
    import numpy
except ImportError as e:  # pragma: no cover
    raise unittest.SkipTest("numpy fehlt, Rechenskripte nicht prüfbar") from e

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testkurse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SKRIPTE = sorted(p.name for p in ROOT.glob("*.py") if not p.name.startswith("test_"))

# Laufen ohne Netz durch. Alles andere ruft Daten ab und muss ohne Netz sauber scheitern.
OFFLINE = {
    "accumulate.py", "admit.py", "archive_news.py", "assets.py", "ath.py", "auswertung.py", "barometer.py", "btclines.py",
    "calendar_.py", "einmal.py", "elite_neustart.py", "eliteretro.py", "fetch_candidates.py", "elite_review.py", "elite_steady.py", "elitecheck.py", "elitescreen.py", "erholung.py",
    "eurtest.py", "feed.py", "fragen.py", "fragen10.py", "fragen2.py", "fragen3.py", "fragen4.py", "fragen5.py", "fragen6.py",
    "fragen7.py", "fragen8.py", "fragen9.py", "fragenbasis.py", "fragenbasis2.py", "fragenbasis8.py", "fragenbasis9.py",
    "fundamentals.py", "goldtest.py", "goldvs.py", "heartbeat.py", "horizon.py", "horizonlong.py", "indicators.py", "kronen.py",
    "longchart.py", "longtest.py", "macro.py", "marktlage.py", "monat.py", "netz.py", "powerlaw.py", "review.py", "run_dip.py",
    "run_sma100.py", "scout.py", "seiten.py", "sparplan.py", "staged.py", "strength.py", "thesen.py", "tilt.py",
    "totalreturn.py", "valuation.py", "watch.py", "watchdog.py", "zeitmaschine.py",
}
# Dateien, die von der Uhrzeit oder von Live-Quellen abhängen.
# calendar.json, thesen.json, news.json und das News-Archiv rechnen mit date.today() (Kalender, 30-Tage-Grenze des News-Archivs):
# der eingecheckte Stand ist der des letzten Datenlaufs, ein Test an einem anderen Tag liefert zwangsläufig andere Werte.
VOLATIL = {"site/calendar.json", "site/thesen.json", "site/news.json", "site/fragen.json", "site/heartbeat.json", "site/macro.json", "site/watch.json",
           "data/elite_neustart.json", "data/elite_retro.json"}
# Am Monatswechsel wandert ein neuer Monat ins Archiv: Monatsdateien und Verzeichnis hängen damit auch am Datum.
VOLATIL |= {"site/archive/index.json"} | {p.relative_to(ROOT).as_posix() for p in (ROOT / "site/archive").glob("news-*.json")}

# Folgen aus den Rohkursen: Zahlen weichen mit künstlichen Kursen ab, der Aufbau nicht.
AUS_KURSEN = {"data/barometer.csv", "data/monat.json", "data/sparplan.json", "data/state.json", "site/assets.json", "site/barometer_hist.json",
              "site/btclines.json", "site/elite_check.json", "site/en/dip-buying.html", "site/erholung.json", "site/indicators.json", "site/kronen.json",
              "site/nachkaufen.html", "site/powerlaw.json", "site/sparplan.json"}


ARGUMENTE = {"lookup.py": ["SPY"], "tg.py": ["test"]}
SCHREIBT_NEBEN_DATEI = {"feed.py", "seiten.py"}


def _hash_baum(wurzel):
    out = {}
    for ordner in ("data", "site"):
        for p in sorted((Path(wurzel) / ordner).rglob("*")):
            if p.is_file():
                out[p.relative_to(wurzel).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def _aufbau(pfad):
    """Feldnamen der obersten Ebene, bei Listen von Blöcken deren Kennungen (z. B. alle Kacheln der Marktlage)."""
    inhalt = json.loads(pfad.read_text(encoding="utf-8"))
    if isinstance(inhalt, list):
        return type(inhalt)
    return {k: [x["key"] for x in v if isinstance(x, dict) and "key" in x] if isinstance(v, list) else None for k, v in inhalt.items()}


def _kern_sichern():
    """Einige Skripte ändern Listen im Rechenkern (run_dip: team.STRATS). Das darf nicht in andere Tests durchschlagen."""
    return {n: {k: (copy.copy(v) if isinstance(v, (list, dict, set)) else v) for k, v in vars(sys.modules[n]).items()} for n in ("lab", "team") if n in sys.modules}


def _kern_zurueck(kern):
    for n, stand in kern.items():
        vars(sys.modules[n]).update(stand)


def _netz_gesperrt(*_a, **_k):
    raise OSError("netz gesperrt")


def _kurse_testdaten(sym):
    """Künstliche, aber feste Tagesreihe ab 2000 (ersetzt den Abruf bei Yahoo)."""
    rng = numpy.random.default_rng(zlib.crc32(sym.encode()))
    tage = numpy.arange(numpy.datetime64("2000-01-03"), numpy.datetime64("2026-11-20"))
    tage = [str(t) for t in tage if numpy.is_busday(t)]
    kurs = 100 * numpy.cumprod(1 + rng.normal(0.0003, 0.01, len(tage)))
    return {t: float(k) for t, k in zip(tage, kurs, strict=True)}


def _abruf_testdaten(adresse, *_a, **_k):
    """Ersetzt fetch_prices.get: Yahoo-Chart-Antworten aus den festen Testkursen, alles andere ist nicht erreichbar."""
    if "finance.yahoo.com/v8/finance/chart/" not in adresse:
        raise OSError("netz gesperrt")
    reihe = _kurse_testdaten(adresse.split("chart/")[1].split("?")[0])
    stempel = [int(datetime.datetime.fromisoformat(t + "T12:00:00+00:00").timestamp()) for t in reihe]
    preise = list(reihe.values())
    return json.dumps({"chart": {"result": [{"timestamp": stempel, "events": {"dividends": {}},
                                             "indicators": {"quote": [{"close": preise}], "adjclose": [{"adjclose": preise}]}}]}})


def _mitglieder_testdaten():
    """Kleine feste Liste statt der Wikipedia-Tabelle."""
    return [dict(sym=s, name=s + " Inc.", sector=sek, sub=sub) for s, sek, sub in (
        ("AAPL", "Information Technology", "Technology Hardware"), ("MSFT", "Information Technology", "Systems Software"),
        ("JNJ", "Health Care", "Pharmaceuticals"), ("KO", "Consumer Staples", "Soft Drinks"), ("V", "Financials", "Transaction Processing"),
        ("XOM", "Energy", "Integrated Oil"), ("CAT", "Industrials", "Construction Machinery"), ("MCD", "Consumer Discretionary", "Restaurants"))]


class _Basis(unittest.TestCase):
    mit_testdaten = False
    nur = None          # nur diese Skripte laufen lassen
    umgebung = {}       # Umgebungsvariablen für den Lauf
    netz_antwort = None  # feste Antwort für netz.oeffne (JSON-Text), sonst bleibt das Netz gesperrt

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="skripte-")
        for ordner in ("data", "site"):
            shutil.copytree(ROOT / ordner, Path(cls.tmp) / ordner)
        testkurse.schreibe(cls.tmp)
        cls.roh_vorher = {rel: (Path(cls.tmp) / rel).read_bytes() for rel in testkurse.ROHKURSE}
        cls.echt_vorher = _hash_baum(ROOT)
        cls.alt_cwd = os.getcwd()
        cls.ergebnis, cls.roh_geaendert = {}, set()
        sys.path[:0] = [str(ROOT), str(ROOT / "core")]
        for name in SKRIPTE:
            if (cls.mit_testdaten and name in OFFLINE) or (cls.nur and name not in cls.nur):
                continue
            cls.ergebnis[name] = cls._lauf(name)

    @classmethod
    def tearDownClass(cls):
        os.chdir(cls.alt_cwd)
        for p in (str(ROOT), str(ROOT / "core")):
            if p in sys.path:
                sys.path.remove(p)
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def _lauf(cls, name):
        """Führt das Skript als __main__ aus, mit dem Arbeitsordner in der Kopie der Daten."""
        quelle = (ROOT / name).read_text(encoding="utf-8")
        code = compile(quelle, str(ROOT / name), "exec")
        # Coverage ordnet Zeilen über __file__ zu. feed.py und seiten.py schreiben relativ zu __file__ und bekommen daher den Pfad in der Kopie.
        ort = Path(cls.tmp) / name if name in SCHREIBT_NEBEN_DATEI else ROOT / name
        glob = {"__name__": "__main__", "__file__": str(ort), "__builtins__": __builtins__}
        alt = (socket.socket.connect, socket.getaddrinfo, time.sleep, sys.argv)
        os.chdir(cls.tmp)
        socket.socket.connect, socket.getaddrinfo, time.sleep = _netz_gesperrt, _netz_gesperrt, lambda *_a, **_k: None
        sys.argv = [name] + ARGUMENTE.get(name, [])
        zufall = (random.getstate(), numpy.random.get_state())
        kern = _kern_sichern()
        fehler = None
        if cls.mit_testdaten:
            import fetch_prices
            import universe
            alt_netz = (fetch_prices.yahoo, universe.sp500, fetch_prices.get)
            fetch_prices.yahoo, universe.sp500, fetch_prices.get = _kurse_testdaten, _mitglieder_testdaten, _abruf_testdaten
        alt_env = {k: os.environ.get(k) for k in cls.umgebung}
        os.environ.update(cls.umgebung)
        if cls.netz_antwort is not None:
            import netz
            alt_oeffne = netz.oeffne
            netz.oeffne = lambda *_a, **_k: io.BytesIO(cls.netz_antwort.encode())
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exec(code, glob)  # nosec B102 - eigener Code des Repos, Netz gesperrt, Kopie der Daten
        except SystemExit as e:
            fehler = None if e.code in (None, 0) else e
        except Exception as e:  # noqa: BLE001 - jeder Fehler wird unten bewertet
            fehler = e
        finally:
            socket.socket.connect, socket.getaddrinfo, time.sleep, sys.argv = alt
            os.chdir(cls.alt_cwd)
            for k, v in alt_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
            if cls.netz_antwort is not None:
                netz.oeffne = alt_oeffne
            if cls.mit_testdaten:
                fetch_prices.yahoo, universe.sp500, fetch_prices.get = alt_netz
            _kern_zurueck(kern)
            for rel in VOLATIL:  # die nächsten Skripte rechnen wieder mit dem Stand aus dem Repo
                shutil.copyfile(ROOT / rel, Path(cls.tmp) / rel)
            for rel, inhalt in cls.roh_vorher.items():
                cls.roh_geaendert |= {(name, rel)} if (Path(cls.tmp) / rel).read_bytes() != inhalt else set()
                (Path(cls.tmp) / rel).write_bytes(inhalt)
            random.setstate(zufall[0])
            numpy.random.set_state(zufall[1])

        return fehler

    def test_echtes_repo_bleibt_unberuehrt(self):
        self.assertEqual(_hash_baum(ROOT), self.echt_vorher)


class Skripte(_Basis):
    def test_offline_skripte_laufen_durch(self):
        for name in sorted(OFFLINE & set(self.ergebnis)):
            with self.subTest(skript=name):
                self.assertIsNone(self.ergebnis[name], repr(self.ergebnis[name]))

    def test_abrufskripte_scheitern_ohne_netz_sauber(self):
        for name in sorted(set(self.ergebnis) - OFFLINE):
            with self.subTest(skript=name):
                f = self.ergebnis[name]
                # Entweder sauber beendet, oder mit einem Fehler (Netz, fehlende Eingabe) — nie mit einem Programmierfehler.
                self.assertNotIsInstance(f, (NameError, SyntaxError, ImportError, AttributeError), repr(f))

    def test_rechnung_ist_reproduzierbar(self):
        nachher = _hash_baum(self.tmp)
        for rel, h in sorted(self.echt_vorher.items()):
            if rel in VOLATIL | AUS_KURSEN:
                continue
            with self.subTest(datei=rel):
                self.assertEqual(nachher.get(rel), h, "weicht vom eingecheckten Stand ab")

    def test_dateien_aus_kursen_behalten_ihren_aufbau(self):
        for rel in sorted(r for r in AUS_KURSEN if r.endswith(".json")):
            with self.subTest(datei=rel):
                self.assertEqual(_aufbau(Path(self.tmp) / rel), _aufbau(ROOT / rel))

    def test_alte_daten_bleiben_ohne_netz(self):
        # Die Abrufskripte melden „alte Daten bleiben unverändert“: Preisreihen müssen nach dem Lauf gleich sein.
        # Ausnahme: fetch_candidates.py überspringt fehlende Reihen und schreibt trotzdem (nur Workflow „candidates“).
        self.assertEqual({(n, r) for n, r in self.roh_geaendert if r != "data/candidates.csv"}, set())


class SkripteMitTestdaten(_Basis):
    """Die Abrufskripte rechnen mit festen künstlichen Kursen statt mit dem Netz (fetch_prices.yahoo und universe.sp500 ersetzt)."""
    mit_testdaten = True

    def test_rechenwege_der_abrufskripte_ohne_programmierfehler(self):
        for name in sorted(self.ergebnis):
            with self.subTest(skript=name):
                f = self.ergebnis[name]
                self.assertNotIsInstance(f, (SyntaxError, ImportError, AttributeError, TypeError, KeyError, IndexError), repr(f))


class Telegram(_Basis):
    """tg.py im Testmodus: Nachrichten werden gebaut und an eine feste Antwort statt an Telegram „gesendet“ (keine echten Zugangsdaten)."""
    nur = {"tg.py"}
    umgebung = {"TELEGRAM_BOT_TOKEN": "test", "TELEGRAM_CHAT_ID": "1", "TG_LANG": "both"}
    netz_antwort = '{"ok": true, "result": []}'

    def test_laeuft_im_testmodus_durch(self):
        self.assertIsNone(self.ergebnis["tg.py"], repr(self.ergebnis["tg.py"]))


if __name__ == "__main__":
    unittest.main()
