"""S&P 500 langfristig: Monatsmittel der offenen Shiller-Reihe (data/shiller.csv, PDDL) -> site/spx_long.json (nur Anzeige).
Ende 06/2023: Spätere Zeilen der Datei stammen aus einer Quelle ohne offene Lizenz und werden nicht gezeigt."""
import csv, json
VON, BIS = "1927-12", "2023-06"
TIEFS = (("1929-01", "1932-12"), ("1972-06", "1974-12"), ("2000-01", "2003-06"), ("2007-06", "2009-12"), ("2020-01", "2020-06"))


def monate(pfad="data/shiller.csv"):
    """[(JJJJ-MM, Kurs, Dividende pro Jahr)] im offenen Zeitraum."""
    with open(pfad) as f:
        return [(r["Date"][:7], float(r["SP500"]), float(r["Dividend"])) for r in csv.DictReader(f) if VON <= r["Date"][:7] <= BIS]


def tief(m, von, bis):
    """Größter Rückgang vom bis dahin höchsten Monatsmittel, dessen Tief zwischen von und bis liegt, dazu der Monat der Erholung."""
    hoch, best = 0, None
    for k, p, _ in m:
        hoch = max(hoch, p)
        if von <= k <= bis and (best is None or p / hoch < best[1]): best = (k, p / hoch, hoch)
    return dict(m=best[0], r=round(1 - best[1], 3), auf=next((k for k, p, _ in m if k > best[0] and p >= best[2]), None))


def jahresrendite(m):
    """Rendite pro Jahr ohne und mit wieder angelegten Dividenden."""
    ertrag = 1.0
    for (_, p0, _), (_, p1, d) in zip(m, m[1:], strict=False): ertrag *= (p1 + d / 12) / p0
    jahre = (len(m) - 1) / 12
    return round((m[-1][1] / m[0][1]) ** (1 / jahre) - 1, 4), round(ertrag ** (1 / jahre) - 1, 4)


if __name__ == "__main__":
    m = monate(); ohne, mit = jahresrendite(m)
    out = dict(since=m[0][0], until=m[-1][0], cagr=ohne, cagr_div=mit, tiefs=[tief(m, *t) for t in TIEFS], rows=[[k, p] for k, p, _ in m])
    with open("site/spx_long.json", "w") as f: json.dump(out, f, separators=(",", ":"))
    print(f"spx_long.json: {len(m)} Monate {m[0][0]}..{m[-1][0]}, {ohne*100:.1f} %/J ohne, {mit*100:.1f} %/J mit Dividenden", out["tiefs"])
