"""Kaufsignal fuer neues Geld + Schattenbuch Sparplan (laeuft taeglich nach dem Heartbeat).
Regel "nicht am Hoch" (REGELN.md): kaufen, wenn der S&P mindestens 3 % unter seinem Allzeithoch liegt, sonst sammeln.
Schattenbuch: ab Start jeden Monat 100 EUR virtuell, einmal nach Regel, einmal sofort. Papierrechnung ohne Kosten/Steuern.
Jeder Lauf rechnet die Chronik ab dem Start neu aus den Kursen (REGELN.md, 2026-12-23), wie watch.py und einmal.py:
kein gespeicherter Bestand, also keine doppelten Tage und kein Festhalten an einem vorlaeufigen Kurs.
Ausgabe: data/sparplan.json (Bestand), site/sparplan.json (Seite)."""
import csv, json, os

USE_EUR = True          # Signal und Schattenbuch in Euro (Entscheidung siehe REGELN.md), sonst Dollar
THRESH, RATE = -0.03, 100.0
START = "2026-11-17"     # erster Tag der Chronik


def chronik(kurse, start=START, thresh=THRESH, rate=RATE):
    """[(datum, preis)] -> (Bestaende, Zeilen). Am ersten Handelstag jedes Monats kommt die Rate dazu: "sofort" kauft gleich,
    "regel" erst, wenn der Kurs mindestens `thresh` unter dem bis dahin hoechsten Schlusskurs liegt."""
    plaene = {k: dict(units=0.0, cash=0.0, paid=0.0) for k in ("regel", "sofort")}
    zeilen, hoch, monat = [], 0.0, None
    for d, p in sorted(dict(kurse).items()):
        hoch = max(hoch, p)
        if d < start: continue
        if d[:7] != monat:
            monat = d[:7]
            for pl in plaene.values(): pl["cash"] += rate; pl["paid"] += rate
        for k, pl in plaene.items():
            if pl["cash"] > 0 and (k == "sofort" or p / hoch - 1 <= thresh):
                pl["units"] += pl["cash"] / p; pl["cash"] = 0.0
        wert = {k: pl["units"] * p + pl["cash"] for k, pl in plaene.items()}
        zeilen.append(dict(date=d, regel=round(wert["regel"], 2), sofort=round(wert["sofort"], 2), paid=plaene["regel"]["paid"]))
    return plaene, zeilen


def main():
    rows = list(csv.DictReader(open("data/prices.csv")))
    spy = [(r["date"], float(r["SPY"])) for r in rows if r["SPY"]]
    cur = "USD"
    if USE_EUR and os.path.exists("data/ind_EURUSD.csv"):
        fx = {r["date"]: float(r["value"]) for r in csv.DictReader(open("data/ind_EURUSD.csv"))}
        out, last = [], None
        for d, p in spy:
            last = fx.get(d, last)
            if last: out.append((d, p / last))
        if len(out) > 200: spy, cur = out, "EUR"
    ath = max(p for _, p in spy); date, price = spy[-1]
    others = {}                                                # Abstand zum Allzeithoch fuer Bitcoin und Gold in derselben Waehrung
    for k in ("BTC", "GLD"):
        ser = [(r["date"], float(r[k])) for r in rows if r[k]]
        if cur == "EUR":
            ser = [(d, p / fx[d]) for d, p in ser if d in fx] or ser
        others[k] = round(ser[-1][1] / max(p for _, p in ser) - 1, 4)
    dd = price / ath - 1; buy = dd <= THRESH

    plans, chron = chronik(spy)
    json.dump(dict(start=START, last_date=date, plans=plans, rows=chron), open("data/sparplan.json", "w"), indent=1)
    pub = dict(date=date, currency=cur, dd_ath=round(dd, 4), others=others, signal="kaufen", regel_signal="kaufen" if buy else "sammeln", thresh=THRESH,
               start=START, plans={k: dict(value=round(pl["units"] * price + pl["cash"], 2), cash=round(pl["cash"], 2), paid=pl["paid"]) for k, pl in plans.items()},
               rows=chron)
    json.dump(pub, open("site/sparplan.json", "w"), indent=1)
    print(f"Sparplan {date}: S&P {dd*100:+.1f} % zum Allzeithoch ({cur}) -> {pub['signal']}; Regel {pub['plans']['regel']['value']:.2f} / sofort {pub['plans']['sofort']['value']:.2f} (eingezahlt {pub['plans']['regel']['paid']:.0f})")


if __name__ == "__main__":
    main()
