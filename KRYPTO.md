# Krypto-Inventar 3Kings

Stand: 06.12.2026. Anlass: RSA und elliptische Kurven werden ab 2030 abgekündigt und ab 2035 verboten (NIST IR 8547, nationale PQC-Leitlinie). Keine Schlüsselwerte, keine Konto-IDs in dieser Datei.

**Ergebnis:** Keine eigene Kryptografie im Code: keine eigenen Signaturen, Tokens, Hashes oder Verschlüsselung (geprüft per Suche nach `hashlib`, `hmac`, `md5`, `sha`, `crypto.subtle`, `ssl`, `jwt`, `openssl`, `ssh`, `gpg`: keine Treffer im Code). Es bleibt HTTPS über Cloudflare und GitHub sowie ein Telegram-Bot-Token als GitHub Secret.

| Stelle (Datei oder Dienst) | Verfahren | Zweck | quantenfest? | Plan bis 2030 |
|---|---|---|---|---|
| `site/` über Cloudflare (Workers Assets), `wrangler.jsonc` | TLS (Schlüsselaustausch und Zertifikate durch Cloudflare) | Auslieferung der Seite per HTTPS | nein (RSA/ECDSA/ECDH im Zertifikat und Handshake) | hängt vom Anbieter ab: Cloudflare führt hybride Post-Quanten-Schlüsselaustausche ein; übernommen wird, was Cloudflare anbietet |
| `site/_headers` (HSTS) | erzwingt HTTPS im Browser | Schutz vor Downgrade | hängt an TLS (siehe oben) | keine eigene Aktion |
| `netz.py`, alle `fetch_*.py` und weitere Skripte mit `netz.oeffne` | HTTPS-Abruf (Python `urllib`, System-TLS), nur `https://` erlaubt | Kursdaten und Quellen laden | nein (TLS der Gegenstellen) | hängt von Gegenstellen und Python/OpenSSL ab; Python aktuell halten |
| `tg.py`, `notify.py`, `watchdog.py`, `auswertung.py`, `marktlage.py`, `elite_bank.py`, Workflows `telegram.yml`, `heartbeat.yml`, `watchdog.yml`, `elitebank.yml` | Telegram-Bot-Token (Zufallswert, kein eigenes Verfahren) über HTTPS zu `api.telegram.org` | Benachrichtigungen | Token selbst: ja (kein Public-Key-Verfahren); Transport: nein (TLS) | hängt von Telegram ab; Token als GitHub Secret, nie im Repo |
| GitHub Actions (`.github/workflows/*.yml`) | HTTPS, `github.token` (kurzlebiges Token), `actions/checkout`, `actions/setup-python` fest auf Commit-Hash gepinnt (SHA-1-Commit-Hash als Git-Objekt-ID) | Datenläufe, Auslieferung der Daten per Commit | nein (Transport über GitHub-TLS); Git-Commit-Hashes dienen der Versionsfestlegung, nicht der Signatur | hängt von GitHub ab; Pinning bleibt, GitHub migriert Git auf SHA-256 selbst |
| GitHub Secrets (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) | von GitHub verschlüsselt gespeichert (libsodium Sealed Box, Curve25519) | Ablage der Zugangsdaten | nein (Curve25519) | hängt vom Anbieter ab; Werte bei Bedarf rotieren |
| `site/.well-known/security.txt` | unsigniert (kein PGP) | Kontakt für Sicherheitsmeldungen | nicht anwendbar | keine Signatur geplant |
| Browser-Code in `site/js/`, `site/*.js` | keine WebCrypto-Nutzung; `Math.random` und Datum nur für Optik (Feuerwerk, Spruch des Tages) | Darstellung | nicht anwendbar (keine Sicherheitsfunktion) | keine Aktion |
| Dritte Dienste zur Laufzeit im Browser | keine (CSP `default-src 'none'`, `connect-src 'self'`) | – | – | – |

## Sofort zu beheben

Nichts gefunden: kein MD5, SHA-1, DES oder RC4 für Sicherheitszwecke im Code. Der SHA-1 der Git-Commit-Hashes ist kein eigenes Sicherheitsmerkmal; GitHub stellt Git selbst um.

## Zählung

9 Stellen, davon 6 nicht quantenfest (alle durch TLS oder Curve25519 beim Anbieter, selbst umstellen lässt sich dort nichts); 0 sofort zu beheben.

## Pflege

Neue Kryptografie (Signaturen, Tokens, Hashes, WebCrypto) hier eintragen, bevor sie live geht.
