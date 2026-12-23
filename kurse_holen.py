"""Holt die Rohkurse für einen Lauf. Sie liegen nicht im Repo (.gitignore), weil sie Dritten gehören.

Aufruf: python3 kurse_holen.py                       alle Reihen für den Datenlauf
        python3 kurse_holen.py ind_EURUSD            nur, was ein Skript braucht
        python3 kurse_holen.py candidates            Kandidatenkurse, nur für die Tests von Hand
Eine Reihe zählt nur als geholt, wenn ihre Datei in diesem Aufruf neu geschrieben wurde. Fehlt nach drei Runden
eine Pflichtreihe, bricht der Lauf ab: Die Seite behält den alten Stand, statt mit Lücken zu rechnen."""
import os
import runpy
import sys
import time
import traceback

ORT = os.path.dirname(os.path.abspath(__file__))
QUELLE = {"prices": "fetch_prices.py", "ind_EURUSD": "fetch_indicators.py", "ind_W5000": "fetch_indicators.py",
          "elite": "fetch_elite.py", "elite_home": "fetch_elite.py", "spx_long": "fetch_spx.py", "gold_spot": "fetch_spot.py",
          "candidates": "fetch_candidates.py"}
TAEGLICH = [n for n in QUELLE if n != "candidates"]
ENTBEHRLICH = {"ind_W5000", "gold_spot"}   # ohne sie fehlt nur eine Anzeige, keine Rechnung wird falsch
RUNDEN, PAUSE = 3, 60


def stand(name):
    pfad = f"data/{name}.csv"
    return os.stat(pfad).st_mtime_ns if os.path.exists(pfad) else None


def starte(skript):
    alt = sys.argv
    sys.argv = [skript]
    try:
        runpy.run_path(os.path.join(ORT, skript), run_name="__main__")
    except SystemExit as e:
        if e.code not in (None, 0):
            print(f"{skript}: {e.code}")
    except Exception:
        traceback.print_exc()
    finally:
        sys.argv = alt


def hole(namen):
    """Führt die nötigen Abrufskripte aus, gibt die Reihen zurück, die nicht neu geschrieben wurden."""
    vorher = {n: stand(n) for n in namen}
    offen = list(namen)
    for runde in range(RUNDEN):
        if runde:
            print(f"Es fehlen noch: {', '.join(offen)}. Neuer Versuch in {PAUSE} Sekunden.")
            time.sleep(PAUSE)
        for skript in dict.fromkeys(QUELLE[n] for n in offen):
            starte(skript)
        offen = [n for n in offen if stand(n) in (None, vorher[n])]
        if not offen:
            break
    return offen


def main(namen):
    unbekannt = [n for n in namen if n not in QUELLE]
    if unbekannt:
        sys.exit(f"unbekannte Reihe: {', '.join(unbekannt)}. Möglich: {', '.join(QUELLE)}")
    offen = hole(namen or TAEGLICH)
    pflicht = [n for n in offen if namen or n not in ENTBEHRLICH]
    if pflicht:
        sys.exit(f"Rohkurse fehlen: {', '.join(pflicht)}. Lauf abgebrochen, der alte Stand bleibt.")
    print("Rohkurse geholt." + (f" Ohne: {', '.join(offen)}." if offen else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
