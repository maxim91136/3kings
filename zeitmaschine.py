"""Zeitmaschine (REGELN 2026-12-23): sofort einsteigen oder auf X % unter dem Hoch warten, Monatsschlüsse S&P 500 seit 12/1927.
Die Seite rechnet selbst (site/js/zeitmaschine.js); dieses Skript ist die unabhängige Gegenrechnung samt Gegenprobe mit Dividenden und Zins.
Aufruf: python3 zeitmaschine.py   (schreibt nichts)"""
import csv
import json


def kurse():
    return [(m, float(p)) for m, p in json.load(open("site/spx_long.json"))["rows"]]


def mit_dividenden(reihe):
    """Zwei Reihen auf derselben Monatsachse: Kurs mit wieder angelegten Dividenden und Bargeld zum langen US-Zins (Shiller)."""
    sh = {r["Date"][:7]: r for r in csv.DictReader(open("data/shiller.csv"))}
    ertrag, bar = [1.0], [1.0]
    for (_, p0), (m, p1) in zip(reihe, reihe[1:], strict=False):
        r = sh.get(m)
        if not r or float(r["Dividend"] or 0) <= 0 or float(r["Long Interest Rate"] or 0) <= 0:
            break
        ertrag.append(ertrag[-1] * (p1 / p0 + float(r["Dividend"]) / 12 / float(r["SP500"])))
        bar.append(bar[-1] * (1 + float(r["Long Interest Rate"]) / 1200))
    return ertrag, bar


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
    for i in range(len(ertrag) - n):
        e, k = i + n, kauf[i]
        da = k is not None and k <= e
        aus.append((ertrag[e] / ertrag[i], (bar[k] / bar[i]) * ertrag[e] / ertrag[k] if da else bar[e] / bar[i], k - i if da else None))
    return aus


def zaehlung(aus):
    s = sum(a > b + 1e-12 and w != 0 for a, b, w in aus)
    g = sum(w == 0 for _, _, w in aus)
    return {"n": len(aus), "sofort": s, "gleich": g, "warten": len(aus) - s - g}


if __name__ == "__main__":
    R = kurse()
    P = [p for _, p in R]
    E, B = mit_dividenden(R)
    for x in (0.1, 0.2, 0.3):
        for j in (10, 20, 30):
            print(f"-{x:.0%} {j} J.", zaehlung(vergleich(P, x, j)), "| mit Dividenden und Zins:", zaehlung(vergleich(P, x, j, E, B)))
