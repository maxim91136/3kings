"""Monatszahlen für den Monatsbericht -> data/monat.json: die beiden letzten Monate mit Kursen.

Nur abgeleitete Werte (Monatsende, Veränderung, Spanne, Abstand zum Hoch), keine Tagesreihen. In Euro, S&P 500 zusätzlich in Punkten.
monat: letzter Schluss des Monats gegen letzten Schluss des Vormonats. jahr: gegen letzten Schluss des Vorjahres.
jahr_tief, jahr_hoch, jahr_rueckgang: Spanne und größter Rückgang vom Zwischenhoch seit Jahresbeginn."""
import csv
import json
import os
from bisect import bisect_right


def lies(name, spalte):
    pfad = f"data/{name}.csv"
    if not os.path.exists(pfad):
        return {}
    with open(pfad) as f:
        return {r["date"]: float(r[spalte]) for r in csv.DictReader(f) if r.get(spalte)}


def euro(reihe, fx):
    tage = sorted(fx)
    return {d: v / fx[tage[bisect_right(tage, d) - 1]] for d, v in reihe.items() if d >= tage[0]}


def zahlen(reihe, monat, stellen=2):
    """Kennzahlen einer Reihe für einen Monat (JJJJ-MM), None ohne Kurs im Monat oder davor."""
    tage = sorted(d for d in reihe if d[:7] <= monat)
    im, davor = [d for d in tage if d[:7] == monat], [d for d in tage if d[:7] < monat]
    vorjahr = [d for d in davor if d[:4] < monat[:4]]
    if not im or not davor:
        return None
    ende, hoch = reihe[im[-1]], max(tage, key=reihe.get)
    spitze, rueckgang, im_jahr = 0, 0, [reihe[d] for d in tage if d[:4] == monat[:4]]
    for v in im_jahr:
        spitze = max(spitze, v)
        rueckgang = max(rueckgang, 1 - v / spitze)
    return dict(datum=im[-1], ende=round(ende, stellen), monat=round(ende / reihe[davor[-1]] - 1, 4),
                jahr=round(ende / reihe[vorjahr[-1]] - 1, 4) if vorjahr else None,
                tief=round(min(reihe[d] for d in im), stellen), hoch=round(max(reihe[d] for d in im), stellen),
                abstand_hoch=round(1 - ende / reihe[hoch], 4), hoch_am=hoch,
                jahr_tief=round(min(im_jahr), stellen), jahr_hoch=round(max(im_jahr), stellen), jahr_rueckgang=round(rueckgang, 4))


def main():
    fx = lies("ind_EURUSD", "value")
    btc, spx = lies("prices", "BTC"), lies("spx_long", "SPX")
    letzter = max(btc)
    reihen = {"sp500_punkte": spx, "sp500_euro": euro(spx, fx), "bitcoin_euro": euro(btc, fx),
              "gold_euro_je_unze": euro(lies("gold_spot", "value"), fx)}
    with open("data/elite_members.json") as f:
        mitglieder = json.load(f)
    werte = {m: euro(lies("elite", m), fx) for m in mitglieder}
    out = {"bis": letzter, "monate": {}}
    for monat in sorted({d[:7] for d in btc})[-2:]:
        teile = {m: z["monat"] for m, z in ((m, zahlen({d: v for d, v in w.items() if d <= letzter}, monat)) for m, w in werte.items()) if z}
        out["monate"][monat] = {
            **{n: zahlen({d: v for d, v in r.items() if d <= letzter}, monat) for n, r in reihen.items()},
            "kronjuwelen_gleich_gewichtet": {"werte": len(teile), "monat": round(sum(teile.values()) / len(teile), 4),
                                             **{n: {"symbol": m, "monat": teile[m]} for n, m in (("bester", max(teile, key=teile.get)), ("schwaechster", min(teile, key=teile.get)))}} if teile else None}
    with open("data/monat.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("monat.json:", ", ".join(out["monate"]), "bis", letzter)


if __name__ == "__main__":
    main()
