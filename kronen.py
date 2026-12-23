"""Kronenwechsel (REGELN 2026-12-23): Welcher König hatte im Kalenderjahr die höchste Jahresveränderung? Dollar, Jahresschluss gegen Jahresschluss.
Schreibt site/kronen.json (nur Anzeige)."""
import csv
import json

AB, AB_BTC = 1975, 2013


def reihe(pfad, spalte=1):
    return [(r[0], float(r[spalte])) for r in list(csv.reader(open(pfad)))[1:] if r[spalte]]


def schluss(paare):
    """Letzter Wert je Jahr."""
    return {d[:4]: v for d, v in paare}


def jahre(spx, gold_monat, gold_tag, btc, div=None):
    """Eine Zeile je Jahr: [Jahr, S&P 500, Gold, Bitcoin oder None]."""
    aus = []
    for y in range(AB, int(max(spx)) + 1):
        a, b = str(y - 1), str(y)
        g = gold_tag if a in gold_tag else gold_monat
        s = spx[b] / spx[a] - 1 + (div or {}).get(b, 0)
        aus.append([y, round(s, 4), round(g[b] / g[a] - 1, 4), round(btc[b] / btc[a] - 1, 4) if y >= AB_BTC else None])
    return aus


def krone(zeile):
    return max((v, k) for k, v in zip(("SPY", "GLD", "BTC"), zeile[1:], strict=True) if v is not None)[1]


def rechnen():
    tag = reihe("data/prices.csv")
    spx = reihe("data/spx_long.csv")
    dez = {d[:4]: v for d, v in reihe("data/gold_long.csv") if d[5:7] == "12"}
    lang = schluss(reihe("data/btc_long.csv"))
    btc = {**schluss(tag), **{y: v for y, v in lang.items() if y < max(lang)}}  # btc_long endet mitten im Jahr, ab dann prices.csv
    quellen = (schluss(spx), dez, schluss(reihe("data/gold_spot.csv")), btc)
    return quellen, jahre(*quellen), spx[-1][0]


def dividenden():
    """Dividendenrendite je Jahr (Shiller, Mittel der Monatswerte); nur Jahre mit zwölf Werten."""
    j = {}
    for r in csv.DictReader(open("data/shiller.csv")):
        if float(r["Dividend"] or 0) > 0:
            j.setdefault(r["Date"][:4], []).append(float(r["Dividend"]) / float(r["SP500"]))
    return {y: sum(v) / 12 for y, v in j.items() if len(v) == 12}


def main():
    quellen, zeilen, stand = rechnen()
    fertig = zeilen if stand[5:] >= "12-31" else zeilen[:-1]
    n = {k: sum(krone(z) == k for z in fertig) for k in ("SPY", "GLD", "BTC")}
    mit = jahre(*quellen, div=dividenden())
    zusatz = [z[0] for z, w in zip(fertig, mit, strict=False) if krone(z) != krone(w)]
    json.dump({"stand": stand, "vorlaeufig": len(fertig) < len(zeilen), "kronen": n, "mit_dividenden": zusatz, "jahre": zeilen}, open("site/kronen.json", "w"), separators=(",", ":"))
    print("Kronen", n, "zusätzlich an den S&P 500 mit Dividenden:", zusatz)


if __name__ == "__main__":
    main()
