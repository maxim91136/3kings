"""Baut die Seiten site/nachkaufen.html, site/en/dip-buying.html und site/en/index.html.

Die Zahlen kommen direkt aus accumulate.py (Kurse data/prices.csv, vorher holen: python3 kurse_holen.py), nichts ist von Hand eingetragen.
Aufruf: python3 seiten.py   (Test: tests/test_seiten.py prüft, dass die Dateien zum Rechenstand passen)
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
import accumulate as acc  # noqa: E402
import lab  # noqa: E402

HORIZON, STEP = 756, 21
NAMES = {"BTC": "Bitcoin", "SPY": "S&amp;P 500 (SPY)", "GLD": {"de": "Gold (GLD)", "en": "Gold (GLD)"}}
VAR = {"de": {"A": "Einmalanlage (Halten)", "B": "Gestaffelter Dip-Einstieg", "C": "Ratenplan 12 Monate", "D": "Kombination"},
       "en": {"A": "Lump sum (hold)", "B": "Staged dip entry", "C": "12-month instalments", "D": "Combination"}}


def rechnen(kurse=ROOT / "data" / "prices.csv"):
    dates, names, P = lab.load_prices(str(kurse))
    out = {}
    for i, nm in enumerate(names):
        p, cost = P[:, i], (0.0010 if nm == "BTC" else 0.0005)
        starts = list(range(0, len(p) - HORIZON - 1, STEP))
        res = {v: np.array([acc.simulate(p, s, HORIZON, v, cost) for s in starts]) for v in "ABCD"}
        rows = {}
        for v in "ABCD":
            r, a = res[v], res["A"]
            rows[v] = (float(np.median(r[:, 0])), float(((r[:, 0] / a[:, 0]) > 1).mean() * 100), float(r[:, 0].min()),
                       float(np.median(r[:, 1]) * 100), float(np.median(r[:, 2]) * 100), float(np.median(r[:, 3])))
        out[nm] = {"n": len(starts), "first": dates[starts[0]], "last": dates[starts[-1]], "rows": rows}
    return {"von": dates[0], "bis": dates[-1], "tage": len(dates), "spieler": out}


def zahl(x, d, sprache):
    s = f"{x:.{d}f}"
    return s.replace(".", ",") if sprache == "de" else s


def datum(s, sprache):
    """2026-12-21 -> 21.12.2026 oder Dec 21, 2026."""
    j, m, t = s.split("-")
    return f"{t}.{m}.{j}" if sprache == "de" else f"{'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(m) - 1]} {int(t)}, {j}"


T = {
 "de": {
  "html": "de", "titel": "Einmalanlage oder gestaffelter Einstieg? Rückblick-Test mit Bitcoin, S&P 500 und Gold · 3Kings",
  "desc": "Rückblick-Test über 3 Jahre: Einmalanlage gegen gestaffelten Dip-Einstieg, Ratenplan und Kombination bei Bitcoin, S&P 500 und Gold. Zahlen mit Stand, Grenzen und Nachrechnen. Keine Anlageberatung.",
  "h1": "Einmalanlage oder gestaffelter Einstieg?", "back": "← Zur Übersicht",
  "lead": "Rückblick-Test mit Bitcoin, S&amp;P 500 und Gold. Experiment, keine Anlageberatung.",
  "cols": ["Variante", "Endwert (Median)", "besser als Einmalanlage", "schlechtester Start", "größter Rückgang (Median)", "investiert (Mittel)", "Käufe (Median)"],
  "frage": "Frage", "fragetext": "Was zeigt der Rückblick: schneidet eine Variante, die nicht alles auf einmal anlegt, besser ab als die Einmalanlage? Jede Variante startet mit 1,0 Kapital und derselben Frist von 3 Jahren (756 Handelstage). Was bis zum Ende nicht investiert ist, bleibt Bargeld ohne Zins; dieser Nachteil wird mitgemessen.",
  "vh": "Die vier Varianten",
  "vl": ["<b>A, Einmalanlage:</b> alles am Start, dann halten.",
         "<b>B, gestaffelter Dip-Einstieg:</b> 70 % am Start; je weitere 10 % bei 10, 20 und 30 % Rückgang vom 252-Tage-Hoch.",
         "<b>C, Ratenplan:</b> ein Zwölftel pro Monat über 12 Monate.",
         "<b>D, Kombination:</b> 20 % am Start, 50 % als Ratenplan über 12 Monate, 30 % als Dip-Reserve wie bei B."],
  "vfuss": "In der Rechnung wird nie verkauft, nur aufgestockt. Kosten je Kauf: Bitcoin 0,10 %, ETFs 0,05 %. Alle Parameter wurden vorab festgelegt und nicht optimiert.",
  "rh": "Ergebnis (Stand {bis})",
  "cap": "{nm}: {n} Startpunkte, erster Start {first}, letzter Start {last}",
  "lesart_h": "Wie das zu lesen ist",
  "lesart": ["Bei Bitcoin liegt der gestaffelte Dip-Einstieg im Median bei {b} gegen {a} bei der Einmalanlage, also praktisch gleichauf; besser war er nur in {pb} % der Starts.",
             "Beim S&amp;P 500 und bei Gold liegt die Einmalanlage im Median vorn (S&amp;P 500: {sa} gegen {sb} beim gestaffelten Dip-Einstieg; Gold: {ga} gegen {gb}).",
             "Ratenplan und Kombination liegen bei allen drei Werten im Median unter der Einmalanlage, weil Geld länger als Bargeld liegt. Dafür ist der Rückgang bei S&amp;P 500 und Gold etwas kleiner.",
             "Einen klaren Sieger gibt es nicht. Die Unterschiede zwischen Einmalanlage und gestaffeltem Dip-Einstieg sind klein."],
  "gr_h": "Grenzen",
  "gr": ["Die Startfenster überlappen sich (Start alle 21 Handelstage, Frist 756). Die Zahl der Starts täuscht Sicherheit vor; unabhängige Fenster sind es deutlich weniger.",
         "Die Kursreihen beginnen am {von}; der letzte Start ist der {last}. Bei Bitcoin deckt die Reihe nur wenige Marktzyklen ab; längere Bitcoin-Reihen sind hier nicht ausgewertet.",
         "Kurse in US-Dollar. ETF-Kurse mit Dividenden bereinigt (Yahoo, adjclose), Bitcoin von Coinbase. Steuern, Spreads und Mindestorders sind nicht berücksichtigt.",
         "Ein Rückblick ist kein Beleg für die Zukunft. Keine Anlageberatung."],
  "nr_h": "Nachrechnen",
  "nr": "Im Repository zuerst <code>python3 kurse_holen.py</code> (holt die Kurse, sie liegen nicht im Repository), dann <code>python3 accumulate.py</code>. Diese Seite wird aus demselben Code gebaut (<code>seiten.py</code>).",
  "lang_label": "English", "lang_href": "/en/dip-buying", "self": "https://3kings.dev/nachkaufen", "alt_de": "https://3kings.dev/nachkaufen", "alt_en": "https://3kings.dev/en/dip-buying",
  "css": "/seite.css", "home": "/",
 },
 "en": {
  "html": "en", "titel": "Lump sum or staged entry? Backtest with Bitcoin, S&P 500 and gold · 3Kings",
  "desc": "Three-year backtest: lump sum against a staged dip entry, a 12-month instalment plan and a combination, for Bitcoin, the S&P 500 and gold. Figures with date, limits and how to recompute. Not investment advice.",
  "h1": "Lump sum or staged entry?", "back": "← Overview",
  "lead": "Backtest with Bitcoin, the S&amp;P 500 and gold. An experiment, not investment advice.",
  "cols": ["Variant", "End value (median)", "better than lump sum", "worst start", "largest drawdown (median)", "invested (mean)", "buys (median)"],
  "frage": "Question", "fragetext": "What does the look-back show: does a variant that does not invest everything at once do better than the lump sum? Every variant starts with 1.0 of capital and the same horizon of 3 years (756 trading days). Whatever is not invested by the end stays in cash at zero interest; that drawback is counted.",
  "vh": "The four variants",
  "vl": ["<b>A, lump sum:</b> everything at the start, then hold.",
         "<b>B, staged dip entry:</b> 70 % at the start; a further 10 % at 10, 20 and 30 % below the 252-day high.",
         "<b>C, instalments:</b> one twelfth per month over 12 months.",
         "<b>D, combination:</b> 20 % at the start, 50 % as 12-month instalments, 30 % as a dip reserve as in B."],
  "vfuss": "Nothing is ever sold, only added to. Cost per purchase: Bitcoin 0.10 %, ETFs 0.05 %. All parameters were fixed in advance and not optimised.",
  "rh": "Result (as of {bis})",
  "cap": "{nm}: {n} start points, first start {first}, last start {last}",
  "lesart_h": "How to read this",
  "lesart": ["For Bitcoin, the staged dip entry has a median end value of {b} against {a} for the lump sum, so practically level; it was better in only {pb} % of the starts.",
             "For the S&amp;P 500 and gold the lump sum leads in the median (S&amp;P 500: {sa} against {sb} for the staged dip entry; gold: {ga} against {gb}).",
             "The instalment plan and the combination are below the lump sum in the median for all three, because money sits in cash for longer. In return the drawdown is a little smaller for the S&amp;P 500 and gold.",
             "There is no clear winner. The differences between lump sum and the staged dip entry are small."],
  "gr_h": "Limits",
  "gr": ["The start windows overlap (a start every 21 trading days, horizon 756). The number of starts suggests more certainty than there is; the independent windows are far fewer.",
         "The price series begin on {von}; the last start is {last}. For Bitcoin the series covers only a few market cycles; longer Bitcoin series are not evaluated here.",
         "Prices in US dollars. ETF prices adjusted for dividends (Yahoo, adjclose), Bitcoin from Coinbase. Taxes, spreads and minimum orders are not included.",
         "A backtest is no evidence for the future. Not investment advice."],
  "nr_h": "Recompute",
  "nr": "In the repository run <code>python3 kurse_holen.py</code> first (it fetches the prices, which are not in the repository), then <code>python3 accumulate.py</code>. This page is built from the same code (<code>seiten.py</code>).",
  "lang_label": "Deutsch", "lang_href": "/nachkaufen", "self": "https://3kings.dev/en/dip-buying", "alt_de": "https://3kings.dev/nachkaufen", "alt_en": "https://3kings.dev/en/dip-buying",
  "css": "/seite.css", "home": "/en/",
 },
}
T["de"]["css"] = "/seite.css"
NM = {"de": {"BTC": "Bitcoin", "SPY": "S&amp;P 500 (SPY)", "GLD": "Gold (GLD)"},
      "en": {"BTC": "Bitcoin", "SPY": "S&amp;P 500 (SPY)", "GLD": "Gold (GLD)"}}
KOPF = ('<!DOCTYPE html>\n<html lang="{html}"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<meta name="robots" content="index,follow"><meta name="theme-color" content="#120D17">'
        '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.svg" type="image/svg+xml">'
        '<title>{titel}</title><meta name="description" content="{desc}">'
        '<link rel="canonical" href="{self}">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="3Kings">'
        '<meta property="og:title" content="{titel}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{self}">'
        '<meta property="og:image" content="https://3kings.dev/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<link rel="alternate" hreflang="de" href="{alt_de}"><link rel="alternate" hreflang="en" href="{alt_en}">'
        '<link rel="stylesheet" href="{css}"></head><body><main>\n')


def seite_nachkaufen(sp, d):
    t = T[sp]
    h = [KOPF.format(**t),
         f'<div class="top"><a href="{t["home"]}">{t["back"]}</a><span class="lang"><a href="{t["lang_href"]}" hreflang="{"en" if sp == "de" else "de"}">{t["lang_label"]}</a></span></div>',
         f'<h1>{t["h1"]}</h1><p class="lead">{t["lead"]}</p>',
         f'<h2>{t["frage"]}</h2><p>{t["fragetext"]}</p>',
         f'<h2>{t["vh"]}</h2><ul>' + "".join(f"<li>{x}</li>" for x in t["vl"]) + f'</ul><p class="note">{t["vfuss"]}</p>',
         f'<h2>{t["rh"].format(bis=datum(d["bis"], sp))}</h2>']
    for nm, s in d["spieler"].items():
        cap = t["cap"].format(nm=NM[sp][nm], n=s["n"], first=datum(s["first"], sp), last=datum(s["last"], sp))
        h.append(f'<h3>{cap}</h3><div class="tw" tabindex="0" role="region" aria-label="{cap}"><table><thead><tr>'
                 + "".join(f"<th>{c}</th>" for c in t["cols"]) + "</tr></thead><tbody>")
        for v in "ABCD":
            e, b, w, dd, inv, k = s["rows"][v]
            h.append(f'<tr><td>{VAR[sp][v]}</td><td>{zahl(e, 2, sp)}</td><td>{"–" if v == "A" else zahl(b, 0, sp) + " %"}</td><td>{zahl(w, 2, sp)}</td><td>{zahl(dd, 0, sp)} %</td><td>{zahl(inv, 0, sp)} %</td><td>{zahl(k, 1, sp)}</td></tr>')
        h.append("</tbody></table></div>")
    r = d["spieler"]
    f = lambda nm, v: zahl(r[nm]["rows"][v][0], 2, sp)
    h.append(f'<h2>{t["lesart_h"]}</h2><ul>' + "".join(
        f"<li>{x.format(a=f('BTC', 'A'), b=f('BTC', 'B'), pb=zahl(r['BTC']['rows']['B'][1], 0, sp), sa=f('SPY', 'A'), sb=f('SPY', 'B'), ga=f('GLD', 'A'), gb=f('GLD', 'B'))}</li>"
        for x in t["lesart"]) + "</ul>")
    h.append(f'<h2>{t["gr_h"]}</h2><ul>' + "".join(
        f"<li>{x.format(von=datum(d['von'], sp), last=datum(r['BTC']['last'], sp))}</li>" for x in t["gr"]) + "</ul>")
    h.append(f'<h2>{t["nr_h"]}</h2><p>{t["nr"]}</p></main></body></html>\n')
    return "\n".join(h)


EN_INDEX = KOPF.format(html="en", titel="3Kings: the long-term market monitor for Bitcoin, the S&P 500 and gold",
    desc="3Kings shows daily how the S&P 500, Bitcoin and gold are doing and tests investing rules against decades of past prices. An experiment, not investment advice.",
    self="https://3kings.dev/en/", alt_de="https://3kings.dev/", alt_en="https://3kings.dev/en/", css="/seite.css") + """
<div class="top"><a href="/?lang=en">Open the live page →</a><span class="lang"><a href="/" hreflang="de">Deutsch</a></span></div>
<h1>3Kings</h1><p class="lead">The long-term market monitor · An experiment, not investment advice.</p>
<p>3Kings shows daily how the S&amp;P 500, Bitcoin and gold are doing and tests investing rules against decades of past prices. Three players, one team: the rules are fixed in advance and change only at the end of a season, never in the middle of one.</p>
<ul>
<li>No automatic trades. The model only runs a daily simulation and keeps a log. It is not a recommendation.</li>
<li>Every figure has a source and a date. Where something is unknown, it says so.</li>
<li>No tracking, no cookies, no account.</li>
</ul>
<h2>Where to start</h2>
<ul>
<li><a href="/en/dip-buying">Lump sum or staged entry?</a> A three-year backtest with Bitcoin, the S&amp;P 500 and gold.</li>
<li><a href="/?lang=en">Today’s simulation, charts and daily market report</a> (live page).</li>
<li><a href="/regeln?lang=en">Rule book</a>: what applies today.</li>
<li><a href="/protokoll?lang=en">Log</a>: every decision, test and change with its date.</li>
<li><a href="/archiv?lang=en">Archive</a> of the daily reports.</li>
<li><a href="/feed.xml">Feed (Atom)</a>: what is new.</li>
</ul>
<p class="note">Some entries in the feed and the daily reports are in German.</p>
</main></body></html>
"""


def main():
    d = rechnen()
    (SITE / "nachkaufen.html").write_text(seite_nachkaufen("de", d), encoding="utf-8")
    (SITE / "en" / "dip-buying.html").write_text(seite_nachkaufen("en", d), encoding="utf-8")
    (SITE / "en" / "index.html").write_text(EN_INDEX, encoding="utf-8")


if __name__ == "__main__":
    main()
