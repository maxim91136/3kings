# 3Kings

Öffentliches Forschungs- und Testsystem für drei Spieler: **Bitcoin, S&P 500 (SPY), Gold (GLD)**.
Es gibt **keine Auto-Trades**; es erzeugt nur ein tägliches Modellsignal (keine Empfehlung, keine Anlageberatung) und führt eine Chronik.

- `core/lab.py`, `core/team.py` – Strategien und Mannschaftsregeln (Saison 63 Tage, Champion/Herausforderer, Inverse-Vol-Kapital, Bitcoin doppelt gewichtet)
- `kurse_holen.py` – holt zuerst die Rohkurse (Yahoo, Coinbase, Reserven Binance-Datenhost/Stooq) nach `data/`. Sie gehören Dritten und liegen deshalb nicht im Repo (`.gitignore`); ohne diesen Schritt laufen die Rechenskripte nicht
- `heartbeat.py` – Modellsignal + Chronik (`data/ledger.csv`, `data/state.json`) -> `site/heartbeat.json`
- `site/` – schlichte Seite (Auslieferung über Cloudflare Workers, Assets aus `site/`, siehe `wrangler.jsonc`; kein Build-Befehl)
- `.github/workflows/heartbeat.yml` – täglicher Lauf Di–Sa 00:30 UTC; Telegram optional. Daneben laufen weitere Workflows (u. a. btclive, dl360, spx, watchdog, silver, topx), siehe `.github/workflows/`.
- Tests: `python3 -m unittest discover -s tests`

## Einrichtung (einmalig, bei dir)
1. Das Repository ist öffentlich: keine Schlüssel, nichts Privates ablegen. Actions -> Workflow `heartbeat` einmal per *Run workflow* starten und das Log lesen.
2. Auslieferung: Cloudflare Workers mit Assets aus `site/` (`wrangler.jsonc`), Domain `3kings.dev`.
3. Die Seite ist öffentlich (seit 26.11.2026, ohne Cloudflare Access). Schutz: Kopfzeilen in `site/_headers`, siehe `SICHERHEIT.md`.
4. Optional Telegram: Secrets `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.

Regeln ändern sich nur am Saisonende, nie mitten in der Saison.

## Wo ist was (Überblick)
| Frage | Datei |
|---|---|
| Was läuft täglich? | `.github/workflows/heartbeat.yml` (Kurse holen, rechnen, committen) |
| Woher kommen die Kurse? | `kurse_holen.py` -> `data/*.csv` (nur lokal und im Datenlauf, nicht im Repo) |
| Welches Modellsignal liefert der Heartbeat? | `heartbeat.py` -> `site/heartbeat.json` |
| Welche Regeln gelten? | `core/lab.py` (Strategien), `core/team.py` (Saison, Champion) |
| Was wurde wann an den Regeln geändert? | `REGELN.md` |
| Was ist das Gedächtnis? | `data/ledger.csv` (Chronik), `data/state.json` |
| Wie sieht die Seite aus? | `site/index.html` |
| Testregel „nicht am Hoch“ (in Euro) und Chronik Sparplan | `sparplan.py` |
| Neue Spieler testen / Daten holen | `admit.py` (Aufnahmeregeln), `fetch_candidates.py` + Workflow `candidates` (einmalig starten) |
| Tests, die nichts verändern | `run_dip.py`, `run_sma100.py`, `horizon.py`, `accumulate.py`, `powerlaw.py` |
| Ideen, noch nicht gebaut | `IDEAS.md` |
