"""Testet die drei privaten Telegram-Meldungen (Taktikmodell, Kronjuwelen, Sparplan S&P 500).
Manuell per `python test_notify.py` (Workflow elitebank, Modus testall). Braucht TELEGRAM_BOT_TOKEN und TELEGRAM_CHAT_ID.
Beim Import passiert nichts (kein Senden, keine Datei), daher sammelt pytest/unittest das Modul ohne Daten.
Ändert keine Dateien in data/: die Texte werden direkt übergeben, data/elite_notify.json bleibt unberührt."""
import subprocess, sys

TEXTE = ["🧪 <b>TEST Taktikmodell 3 Könige (Simulation)</b>\nSignal zum Schlusskurs vom 20.11.2026:\nS&P 500: 49 % → 0 % (verkaufen)\nUmsetzung am nächsten Handelstag. Nur ein Test.",
         "🧪 <b>TEST Kronjuwelen: Saisonprüfung</b>\n➕ Neu: Beispiel AG → Sparplan starten\n➖ Raus: Muster Inc → Sparplan stoppen, NICHT verkaufen\nJetzt 11 Werte, Rate gleich verteilt (je 1/11). Nur ein Test."]


def main():
    import elite_bank
    elite_bank.notify(TEXTE)
    subprocess.run([sys.executable, "notify.py", "--test"], check=True)
    print("drei Testmeldungen gesendet")


if __name__ == "__main__":
    main()
