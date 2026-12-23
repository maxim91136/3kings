"""Zeitmaschine (REGELN 2026-12-23, Fassung 1.1): sofort einsteigen oder auf X % unter dem Hoch warten, S&P 500 mit Dividenden seit 12/1927.
Daten: Shiller (data/shiller.csv, gemeinfrei als PDDL über datasets/s-and-p-500), Monatsmittel, Bargeld zum langen US-Zins.
Schreibt site/zeitmaschine.json; die Seite rechnet damit selbst (site/js/zeitmaschine.js). Der Aufruf druckt auch die Gegenproben.
Aufruf: python3 zeitmaschine.py"""
import csv
import json

START = "1927-12"


def tabelle(pfad):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def shiller():
    """[(Monat, Kurs, Dividende je Jahr, langer Zins in %)], nur Monate mit allen drei Werten."""
    z = [(r["Date"][:7], float(r["SP500"]), float(r["Dividend"] or 0), float(r["Long Interest Rate"] or 0)) for r in tabelle("data/shiller.csv")]
    return [r for r in z if r[0] >= START and r[2] > 0 and r[3] > 0]


def monatsschluesse():
    m = {}
    for r in tabelle("data/spx_long.csv"):
        m[r["date"][:7]] = float(r["SPX"])
    return m


def reihen(daten, kurs=None, zins=None):
    """Kurs, Wertentwicklung mit wieder angelegten Dividenden und verzinstes Bargeld (beide ab 1,0)."""
    p = [kurs[m] if kurs else k for m, k, _, _ in daten]
    ertrag, bar = [1.0], [1.0]
    for i, (m, k, d, z) in enumerate(daten[1:], 1):
        ertrag.append(ertrag[-1] * (p[i] + p[i] * d / 12 / k) / p[i - 1])
        bar.append(bar[-1] * (1 + (zins[m] if zins else z) / 1200))
    return p, ertrag, bar


def vergleich(p, x, jahre, ertrag=None, bar=None):
    """Je Einstiegsmonat (sofort, warten, Wartemonate oder None) als Vielfaches des Einsatzes."""
    ertrag = ertrag or p
    bar = bar or [1.0] * len(p)
    hoch, kauf, aus, n = [], [], [], jahre * 12
    for k in p:
        hoch.append(max(k, hoch[-1] if hoch else 0))
    naechster = None
    for i in range(len(p) - 1, -1, -1):
        if p[i] <= hoch[i] * (1 - x):
            naechster = i
        kauf.append(naechster)
    kauf.reverse()
    for i in range(len(p) - n):
        e, k = i + n, kauf[i]
        da = k is not None and k <= e
        aus.append((ertrag[e] / ertrag[i], (bar[k] / bar[i]) * ertrag[e] / ertrag[k] if da else bar[e] / bar[i], k - i if da else None))
    return aus


def zaehlung(aus):
    s = sum(a > b + 1e-12 and w != 0 for a, b, w in aus)
    g = sum(w == 0 for _, _, w in aus)
    q = [b / a for a, b, _ in aus]
    return {"n": len(aus), "sofort": s, "gleich": g, "warten": len(aus) - s - g, "mittel_sofort": round(sum(a for a, _, _ in aus) / len(aus), 2),
            "mittel_warten": round(sum(b for _, b, _ in aus) / len(aus), 2), "bester": round(max(q) - 1, 2), "schlechtester": round(min(q) - 1, 2)}


def gegenproben(x=0.2, jahre=20):
    d, m = shiller(), monatsschluesse()
    kurz = {r["month"]: float(r["value"]) for r in tabelle("data/zins_kurz.csv")}
    schluss = [m[k] for k in sorted(m)]
    return {"haupt": zaehlung(vergleich(*mische(reihen(d), x, jahre))),
            "kurzer Zins": zaehlung(vergleich(*mische(reihen(d, zins=kurz), x, jahre))),
            "Monatsschluss": zaehlung(vergleich(*mische(reihen(d, kurs=m), x, jahre))),
            "Monatsschluss ohne Dividenden und Zins": zaehlung(vergleich(schluss, x, jahre))}


def mische(r, x, jahre):
    return r[0], x, jahre, r[1], r[2]


if __name__ == "__main__":
    D = shiller()
    P, E, B = reihen(D)
    with open("site/zeitmaschine.json", "w", encoding="utf-8") as f:
        json.dump({"von": D[0][0], "bis": D[-1][0], "kurs": P, "ertrag": [round(v, 5) for v in E], "bar": [round(v, 5) for v in B]}, f, separators=(",", ":"))
    for X in (0.1, 0.2, 0.3):
        for J in (10, 20, 30):
            print(f"-{X:.0%} {J} J.", zaehlung(vergleich(P, X, J, E, B)))
    for name, z in gegenproben().items():
        print(name, z)
