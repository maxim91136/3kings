"""Mannschaft Stufe 1 (bewusst einfach): drei Spieler (Bitcoin, S&P 500, Gold).

Regeln (vorab festgelegt, nicht optimiert):
  * Jeder Spieler hat drei Strategien zur Auswahl: Halten, Trend SMA200, Vol-Target 15 %.
  * SAISON = 63 Handelstage (~ ein Quartal). Am Saisonende wird der Champion je Spieler bestimmt:
    Wer in den letzten 504 Tagen den besten Sharpe hatte, spielt die naechste Saison. Ein
    Herausforderer muss den Amtsinhaber um 0,2 Sharpe schlagen (gegen staendiges Wechseln).
    Start-Champion: Halten.
  * Kapital: Inverse Volatilitaet (letzte 63 Tage) - ruhigere Spieler bekommen mehr.
  * Vergleich: gleiche Gewichtung, aber ALLE Spieler halten nur (= Stufe 0).
Alles kausal: Entscheidungen am Saisonende nutzen nur Daten bis dahin.
"""
import numpy as np
import lab

SEASON, LOOK, MARGIN = 63, 504, 0.2
STRATS = ["Halten (Baseline)", "Trend SMA200 (Std.)", "Vol-Target 15% (Std.)"]
COST = {"BTC": 0.0010}


def _sharpe(x):
    return x.mean() / max(x.std(ddof=1), 1e-12) * np.sqrt(lab.ANN)


def _strategien(P, names, players, SP, R, ix, cost):
    """Gewichte und Nettorenditen aller Kandidaten je Spieler; Halten wird immer mitgerechnet (Vergleich)."""
    W, NET = {}, {}
    for p in players:
        fns = lab.build_strategies(names, cost[p])
        for s in dict.fromkeys(SP[p] + [STRATS[0]]):
            w = fns[s](P, ix[p])
            W[p, s] = w
            NET[p, s] = lab.backtest(w, R[:, ix[p]], cost[p])
    return W, NET


def _champion(NET, p, kandidaten, amtsinhaber, t):
    """Champion-Wahl am Saisonende (nur Daten bis t): Herausforderer muss um MARGIN besser sein."""
    sc = {s: _sharpe(NET[p, s][t - LOOK + 1: t + 1]) for s in kandidaten}
    best = max(sc, key=sc.get)
    return best if sc[best] > sc[amtsinhaber] + MARGIN else amtsinhaber


def _deckeln(a, players, cap):
    """Obergrenzen je Spieler anwenden und den Rest anteilig verteilen (nur fuer Tests, Standard: aus)."""
    for _ in range(10):
        over = [k for k, p in enumerate(players) if cap and p in cap and a[k] > cap[p] + 1e-9]
        if not over:
            break
        for k in over:
            a[k] = cap[players[k]]
        free = [k for k in range(len(players)) if k not in over and not (cap and players[k] in cap and a[k] >= cap[players[k]] - 1e-9)]
        if not free:
            break
        fest = [k for k in range(len(players)) if k not in free]          # alle gedeckelten, auch aus frueheren Runden
        a[free] *= (1 - a[fest].sum()) / a[free].sum()
    return a


def _anteile(R, ix, players, t, tilt, cap):
    """Kapitalverteilung zum Saisonanfang t: inverse Volatilitaet der letzten 63 Tage, optional tilt/cap."""
    vol = np.array([R[t - 62: t + 1, ix[p]].std(ddof=1) for p in players])
    a = (1 / vol) * np.array([(tilt or {}).get(p, 1.0) for p in players])   # tilt/cap nur fuer Tests (Standard: aus)
    return _deckeln(a / a.sum(), players, cap)


def _ergebnis(wd, alloc, R, ix, players, cost, bounds):
    """Nettorendite und Investitionsgrad des Teams, inklusive Umschichtungskosten an den Saisongrenzen."""
    T = len(R)
    net = np.zeros(T)
    expo = np.zeros(T)
    prev = np.zeros(len(players))
    for k, p in enumerate(players):
        net += alloc[:, k] * lab.backtest(wd[p], R[:, ix[p]], cost[p])
        expo += alloc[:, k] * wd[p]
    for t in bounds:                                              # Umschichtungskosten des Teams
        net[t + 1 if t + 1 < T else t] -= 0.0005 * np.abs(alloc[t] - prev).sum()
        prev = alloc[t]
    return net[lab.WARM:], expo[lab.WARM:]


def run_team(P, names, players, cost_mult=1.0, strats=None, tilt=None, cap=None):
    SP = {p: (strats or {}).get(p, STRATS) for p in players}      # Kandidaten je Spieler (Standard: STRATS)
    R = lab.returns(P)
    T = len(P)
    ix = {n: i for i, n in enumerate(names)}
    cost = {p: COST.get(p, 0.0005) * cost_mult for p in players}
    W, NET = _strategien(P, names, players, SP, R, ix, cost)

    bounds = list(range(lab.WARM, T - 1, SEASON))                     # Saisonanfaenge
    champ = {p: SP[p][0] for p in players}
    w_real = {p: np.zeros(T) for p in players}
    w_hold = {p: W[p, STRATS[0]].copy() for p in players}
    alloc = np.zeros((T, len(players)))
    history = {p: [] for p in players}
    for t in bounds:
        end = min(t + SEASON, T - 1)
        for p in players:
            champ[p] = _champion(NET, p, SP[p], champ[p], t)
            history[p].append(champ[p])
            w_real[p][t: end + 1] = W[p, champ[p]][t: end + 1]
        alloc[t: end + 1] = _anteile(R, ix, players, t, tilt, cap)
    out = {tag: _ergebnis(wd, alloc, R, ix, players, cost, bounds) for tag, wd in (("team", w_real), ("halten", w_hold))}
    out["history"], out["bounds"], out["alloc"] = history, bounds, alloc
    return out


def seasons_table(res):
    a, b = res["team"][0], res["halten"][0]
    rows = []
    for k in range(0, len(a), SEASON):
        x, y = a[k: k + SEASON], b[k: k + SEASON]
        if len(x) == SEASON:
            rows.append((np.prod(1 + x) - 1, np.prod(1 + y) - 1))
    return np.array(rows)
