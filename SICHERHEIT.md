# Sicherheit 3Kings

Stand: 30.11.2026. Die Seite ist seit 26.11.2026 öffentlich.

## Prüfung

- **Art:** Code- und Konfigurationsprüfung (statisch), Browser-Test mit erzwungener Content-Security-Policy, Prüfung der Workflows.
- **Nicht geprüft:** die Live-Adressen. Aus der Prüfumgebung sind sie nicht erreichbar. Die Seite ist öffentlich.
- **Tests:** `python3 -m unittest discover -s tests` (Kopfzeilen, CSP ohne Inline-Skripte, keine Inline-Handler, Escaping, https-Quellenlinks, kein eval).

## Befunde und Maßnahmen

| # | Befund | Maßnahme |
|---|---|---|
| 1 | Keine Sicherheits-Kopfzeilen | `site/_headers`: CSP, HSTS (ein Jahr, ohne Unterdomains, ohne Preload), nosniff, Framing verboten, Referrer- und Permissions-Policy, COOP/CORP |
| 2 | Inline-Skripte ohne Schutz | Alle Inline-Skripte (22, auch auf Archiv, Protokoll, Regelbuch) liegen jetzt in `site/js/`; CSP `script-src 'self'` ohne Hashes. Hash-Variante hatte die drei Unterseiten blockiert. Der Test verbietet neue Inline-Skripte |
| 3 | Ein Inline-Klick-Handler im Markup | in `site/lacht.js` ausgelagert (delegierter Listener) |
| 4 | Escaping ließ Anführungszeichen durch; Quellenlinks ohne Schema-Prüfung | `e()` escaped jetzt auch `"` und `'`; Quellenlinks nur mit `https://`, sonst `#` |
| 5 | Workflow-Eingaben (`symbol`, `mode`, `script`) direkt in die Shell interpoliert | Übergabe über Umgebungsvariablen (`lookup.yml`, `telegram.yml`, `adhoc.yml`) |

Geprüft und unauffällig: keine Geheimnisse im Repo (Telegram-Token nur als Secret), keine externen Skript- oder Bild-Quellen, kein `eval`, keine `javascript:`-Links, `robots.txt` und `X-Robots-Tag` mit `noindex`.

## Pflege

- Keine Inline-Skripte und keine `on…=`-Handler in den HTML-Dateien. Neuer Code kommt nach `site/js/` (der Test schlägt sonst an).
- Neue externe Quellen (Schriften, Bilder, Skripte) brauchen eine Erweiterung der CSP, sonst werden sie blockiert.
