# Regelbuch

## Grundsätze
- Prüfkriterien werden festgelegt, bevor gerechnet wird. Ergebnisse werden gezeigt, auch wenn sie nicht gefallen. (seit 18.11.2026)
- Regeln ändern sich nur per ausdrücklicher Entscheidung oder zum Saisonende, nie nach Bauchgefühl. Jede Änderung wird mit Datum im Protokoll festgehalten. (seit 18.11.2026)
- Zahlen gehen vor Prinzip: Widerlegt ein Test eine Regel, wird sie geändert. (seit 18.11.2026)
- Gerechnet wird in Euro, mit Dividenden, wo verfügbar. (seit 18.11.2026)
- Nur Information: Es werden keine Aufträge ausgelöst, keine Anlageberatung. Die Seite nennt keine persönlichen Bestände. (seit 19.11.2026)

## Testregel
- **Erholung nach Abstürzen** (Test vom 22.11.2026, Regeln vorab): Phasen mit mindestens 20 % Rückgang vom Allzeithoch (S&P 500, Monatsschluss 1927 bis Okt 2026, Kursindex in Dollar). Verglichen: Einmalanlage im Hochmonat gegen Sparplan ohne Pause ab dem Hochmonat, jeweils Monate bis wieder im Plus. Hypothese: Sparplan früher in mindestens zwei Dritteln der Phasen. Blick zurück, keine Empfehlung. (seit 22.11.2026)
- **Warten war nicht klar besser.** Getestet für S&P 500 (ab 1928), Gold (ab 1975), Bitcoin (ab 2013) und 138 Einzelaktien (ab 2006): Warten auf Rücksetzer, Abstand zum Hoch, günstigere Bewertung, Angst-Signale, Einstieg in Stufen oder eine Crash-Reserve brachten in keinem Test klar mehr. (seit 18.11.2026)
- **Maßstab ist der S&P 500** (König der Könige), gemeint sind die rund 500 größten US-Firmen. Kein getesteter Herausforderer schlug ihn dauerhaft: FTSE All-World, Welt inklusive Schwellenländer, nur die Größten, Faktor-ETFs, Trendfilter, Regel-Auswahl der Kronjuwelen. (seit 21.11.2026)
- Bitcoin und Gold laufen als Prüflinge neben dem S&P 500. Gerechnet wird Bitcoin direkt und ohne Hebel.
- Eine Aufteilung schlägt die Seite nicht vor. Der frühere Rechner dafür ist seit 11.12.2026 entfernt; die Rückblick-Tests zur Mischung stehen unter „Fragen und Antworten“.

## Kronjuwelen (eigener Index)
- **Universum:** aktuelle Mitglieder des S&P 500 und eine feste Europa-Liste, jede Saison neu. (seit 21.11.2026)
- **Ausschluss vorab:** nur die Sektoren Energie, Rohstoffe und Immobilien. Ob eine Firma zu stark mit der Konjunktur schwankt, entscheidet bei allen anderen das Beta, nicht das Branchenetikett. (seit 21.11.2026, vorher Liste von Unterbranchen wie Hardware, Halbleiter, Banken, Industrie)
- **Aufnahme, alle sechs Regeln:** Beta höchstens 1,15 (5 Jahre, Wochenkurse, in Euro gegen den S&P 500); mindestens 17 % Rendite pro Jahr über zehn Jahre (Heimatwährung, mit Dividenden); Bruttomarge mindestens 45 %; Nettoverschuldung unter dem Zweifachen des operativen Gewinns (EBITDA); **Dauerläufer:** höchstens 20 % der Wochen mehr als 20 % unter dem bisherigen Hoch (Zeit unter Wasser) und eigene Schwankung höchstens 30 % pro Jahr (beides 10 Jahre, Wochenkurse, Heimatwährung). Zwei Saisonprüfungen in Folge bestanden = automatisch aufgenommen. (seit 21.11.2026, Marge vorher 49 %, Dauerläufer-Regeln neu)
- **Rauswurf nur bei klarer Verfehlung (Puffer):** Beta über 1,30, Rendite unter 12 %, Marge unter 40 %, Nettoverschuldung ab dem 2,5-Fachen, mehr als 30 % Zeit unter Wasser oder Schwankung über 35 %. Einmal = Verwarnung, zwei Saisonprüfungen in Folge = raus. (seit 21.11.2026)
- **Umsetzung:** Aufnahmen und Ausscheiden gelten in den Chroniken erst ab dem Schlusskurs des nächsten Handelstags nach der Saisonprüfung. (seit 21.11.2026)
- **Gewichtung:** gleich. Die Rangfolge nach 10-Jahres-Rendite wird nur angezeigt. (seit 21.11.2026) Daneben steht die 5-Jahres-Rendite, nur als Information, kein Kriterium (zu kurz, zu abhängig vom Startpunkt). (seit 21.11.2026)
- **Nachbildung als Sparplan:** neues Geld gleich verteilt auf die aktuellen Mitglieder; Ausgeschiedene werden nicht verkauft, bekommen aber kein neues Geld. (seit 21.11.2026)
- **Größe des Index:** keine Obergrenze, jeder, der die Regeln erfüllt, ist dabei. Steht unter Beobachtung. (seit 21.11.2026)
- These E, vorab festgelegt (beide Richtungen): Kronjuwelen werden am 20.11.2026 in schwach (5-Jahres-Rendite unter der Hälfte der 10-Jahres-Rendite) und stark geteilt (Liste in data/these_e.json). Verglichen wird die Rendite beider Gruppen in den 12 Monaten danach, gleich gewichtet in Euro, jeweils auch gegen den S&P 500. Umkehr bestätigt, wenn Schwach mindestens 3 Punkte vor Stark liegt; Momentum bestätigt, wenn Stark mindestens 3 Punkte vor Schwach liegt; sonst kein Unterschied. Bewertung 20.11.2027. Nur 11 Aktien und ein Jahr: schwacher Beleg, Wiederholung jedes Jahr. (seit 21.11.2026)
- These F, Frühwarnung 200-Tage-Linie (vorab festgelegt): Jeden Monat wird festgehalten, welche Kronjuwelen unter ihrer 200-Tage-Linie liegen (data/these_f.json). Nach 12 Monaten wird die Rendite der Gruppe „unter“ mit „über“ verglichen, gleich gewichtet. Frühwarnung bestätigt, wenn „unter“ im Schnitt aller Schnappschüsse mindestens 3 Punkte schlechter läuft. Erste Bewertung November 2027. Nur Information, keine Regel; die Linie wird in der Kronjuwelen-Liste angezeigt. (seit 21.11.2026)
- **Talent Scouting** (nur Information): Talent ist, wer noch kein Kronjuwel ist und über 5 Jahre (Wochenkurse) mindestens 15 % Rendite pro Jahr bringt, höchstens 15 % der Zeit mehr als 20 % unter dem Hoch lag, höchstens 30 % schwankt und ein Beta von höchstens 1,15 hat; dazu Bruttomarge ab 45 %, Schulden unter dem 2-Fachen des EBITDA und Umsatzwachstum von mindestens 10 % pro Jahr über 3 Jahre (seit 22.11.2026). Aktualisiert zu jeder Saisonprüfung; jede Liste wird festgehalten (Vorwärtstest: wer wird später Kronjuwel?). (seit 22.11.2026)
- **Prüfkalender** auf der Seite: alle vorab festgelegten Prüftermine mit Countdown (Monatsschluss Power Law, Monatsbericht, Saisonprüfung, Bewertungen November 2027 und 2031). **Verlauf der Ampel:** täglich rote, gelbe und grüne Kacheln, 7/30/90 Tage. **Erklärungen** („i“) an jeder Kachel. **S&P 500 gegen Gold** unter „König der Könige“. Alles nur Information. (seit 22.11.2026)
- **Saisonprüfung:** automatisch an jedem Saisonende (63 Handelstage, nächste ca. Ende Januar 2027). Ergebnis privat per Telegram mit konkreten Sparplan-Schritten, im Monatsbericht und im Protokoll. (seit 21.11.2026)
- **Status:** Experiment. Im Regeltest 2016 bis 2026 (nur Kursregeln) lag die Auswahl hinter dem S&P 500 (Einmalanlage 14,0 % gegen 14,3 %, Sparplan 11,3 % gegen 13,9 % pro Jahr). (seit 21.11.2026)

## Bitcoin: Power-Law-Check
- Mittellinie: 1,0117e-17 × Tage seit 3.1.2009 hoch 5,82 (Dollar). Untergrenze: 0,42 × Mittellinie (entspricht der roten Linie bei bitbo). (seit 21.11.2026)
- Geprüft wird nur der Monatsschluss. Schluss unter der Untergrenze = Untergrenze in diesem Monat gebrochen. Nur Information, die Testregel bleibt unberührt. (seit 21.11.2026)

## Marktbarometer (Ampel in „Lage auf einen Blick“)
- Grün ruhig, gelb mittel, rot angespannt. Nur Information, kein Kauf- oder Verkaufssignal, die Testregel bleibt unberührt. (seit 21.11.2026)
- Angst und Gier: grün ab 50, gelb 25–49, rot unter 25. VIX: grün unter 20, gelb 20–30, rot über 30. (seit 21.11.2026)
- Tagesänderung S&P 500 und Gold: grün im Plus, gelb bis −2 %, rot darunter; Bitcoin: gelb bis −5 %. Öl (Monat): grün bis +5 %, gelb bis +15 %, rot darüber. (seit 21.11.2026)
- US-Zins 10 Jahre: grün unter 4 %, gelb bis 4,75 %, rot darüber. EZB-Einlagenzins: grün bis 2,25 %, gelb bis 3 %, rot darüber. Inflation USA und Eurozone: grün bis 2,5 %, gelb bis 3,5 %, rot darüber. Euro in Dollar: ohne Farbe. (seit 21.11.2026)
- Zusätzlich Shiller-KGV: grün unter 20, gelb bis 30, rot darüber. Buffett-Indikator: grün unter 100 %, gelb bis 150 %, rot darüber. Zinskurve 10 J − 2 J: grün ab +0,5 Prozentpunkten, gelb 0 bis 0,5, rot negativ. (seit 21.11.2026)
- Ein Block „Marktlage“ oben auf der Seite: Kacheln, darunter Details zu allen Indikatoren als Text ohne eigene Farbe. Indikatoren ändern die Testregel nur, wenn sie einen Test gegen „sofort kaufen“ bestehen; bisher hat das keiner. (seit 21.11.2026)
- Bitcoin zur Power-Law-Mitte (Kurs geteilt durch Mittellinie): rot unter der Untergrenze (42 %), grün bis 100 %, gelb bis 200 %, rot darüber. Sechzehn Kacheln, damit das Raster aufgeht. (seit 21.11.2026)
- Farben und Werte werden täglich in data/barometer.csv festgehalten (Vorwärtstest der Thesen). (seit 21.11.2026)
- Thesen, vorab festgelegt (Rendite jeweils 12 Monate nach dem Tag, verglichen mit dem Durchschnitt aller Tage): A) Angst und Gier Aktien rot und VIX rot: S&P 500 danach besser als im Schnitt. B) US-Inflation rot und US-Zins rot: S&P 500 danach schwächer. C) Die Zahl roter Kacheln sagt nichts über den S&P 500 danach. D) Angst und Gier Krypto rot und Bitcoin unter der Power-Law-Mitte: Bitcoin danach besser als im Schnitt. Prüfung rückwirkend, soweit Daten reichen, und vorwärts ab 21.11.2026, erste Bewertung November 2027. Bestätigte Thesen werden nur als Einordnung gezeigt, die Testregel bleibt. (seit 21.11.2026)

## Taktikmodell 3 Könige (Prüfstand, ohne Handelsrelevanz)
- Die drei Könige S&P 500, Bitcoin und Gold, in Euro. S&P 500 und Gold spielen fest Trend (200-Tage-Linie); für Bitcoin wird zum Saisonstart aus den Kandidaten gewählt (Rückblick 504 Handelstage). (seit 18.11.2026)
- Kapitalverteilung nach Schwankung (inverse Volatilität), Bitcoin-Gewicht doppelt, nie mehr als 100 %, kein Hebel. Umgeschichtet wird erst ab 5 Punkten Abweichung. (seit 18.11.2026)
- Signal zum Schlusskurs; umgeschichtet wird in der Chronik erst zum Schlusskurs des nächsten Handelstags (wie real möglich). Jedes Signal wird bis dahin angezeigt und privat per Telegram gemeldet. (seit 21.11.2026)
- Bitcoin-Kandidaten ab der nächsten Saison (Saison 39, ca. Ende Januar 2027) zusätzlich: Trend-Mix aus 50-, 100-, 200- und 300-Tage-Linie, anteilig investiert (je Linie ein Viertel). Gewählt wird wie immer per Rückblick über 504 Handelstage. (seit 21.11.2026)
- Bitcoin-Linien im Vergleich (nur Information): Halten, Linie 50, 100, 200, 300 und Mix werden nebeneinander geführt, vorwärts ab 20.11.2026 und als Rückblick, alle Ergebnisse, nicht nur das beste. Kosten 0,1 % je Seite. (seit 21.11.2026)
- Eine Saison dauert 63 Handelstage; Regeln ändern sich nur am Saisonende. (seit 18.11.2026)
- Bewertung nach vier Saisons (ca. November 2027): bestätigt, wenn der Rückgang kleiner ist als beim Halten und die Rendite höchstens 2 Punkte darunter liegt. (seit 18.11.2026)

## Chroniken (Test nach vorn, kein echtes Geld)
- **Kronjuwelen** seit 17.11.2026, als Einmalanlage und als Sparplan (100 € pro Monat), jeweils gegen den S&P 500. Bewertung November 2031: bewährt bei mindestens 2 Punkten Mehrrendite pro Jahr, gescheitert unter dem S&P 500. (seit 21.11.2026)
- **Einmalanlage S&P 500** seit 20.11.2026 (Chronik, Start 1,000, in Euro): sofort, in 12 Monatsraten und Warten bis 20 % unter dem Allzeithoch (bis dahin Bargeld). Bewertung am 20.11.2027, alle drei Endwerte werden berichtet. Test nach vorn, nicht in Telegram. (seit 22.11.2026)
- **Sparplan S&P 500** seit 17.11.2026: „immer sofort“ gegen „nicht am Hoch“ (kaufen erst 3 % unter dem Allzeithoch), S&P 500 in Euro. Prüfung nach einem Jahr. (seit 18.11.2026)
- **Trendportfolio 16 Märkte** seit 20.11.2026, ohne Hebel, in Euro, gegen den S&P 500: je Markt sechs Trendsignale (Kurs über dem Kurs vor 50/100/200 Tagen; Ausbruch über das 50/100/200-Tage-Hoch, aktiv bis zum Bruch des Tiefs), Anteil = Signalanteil × 10 % Zielschwankung / 60-Tage-Schwankung / 16, nur long, Summe höchstens 100 %, Rest Cash, Umsetzung zum nächsten Schluss, Kosten 0,05 % je Seite. Märkte: SPY, QQQ, IWM, EFA, EEM, GLD, SLV, DBC, USO, TLT, IEF, HYG, VNQ, UUP, Bitcoin, Ethereum. Bewertung nach einem Jahr, ohne Zinsen und Steuern. (seit 22.11.2026)
- **Taktikmodell 3 Könige** gegen alle drei gehalten. (seit 18.11.2026)

## Automatik und Seite
- **News-Monitor** täglich gegen 7 Uhr, sonntags und montags nur Bitcoin. Gründe werden gesucht ab: S&P 500 ±2 %, Gold ±2,5 %, Bitcoin ±5 %, jede Kronjuwelen-Aktie ±4 % (gerundeter Wert, Tagesveränderung in Euro); dann bekommen alle drei Hauptwerte eine Zeile. (seit 21.11.2026)
- **Berichte der Kronjuwelen:** je Saison (Saisonprüfung, 63 Handelstage), monatlich, jährlich, nach 5 Jahren (17.11.2031) und nach 10 Jahren (17.11.2036, gleiche Maßstäbe). Rückblicke, keine Empfehlung. (seit 22.11.2026)
- **Berichte aller Kron-Akten:** monatlich, jährlich und nach 3, 5 und 10 Jahren, gezählt ab dem Startdatum der Akte. Rückblicke, keine Empfehlung. (seit 22.11.2026)
- **Monatsbericht** am 1. jedes Monats, **Jahresbericht** am 1. Januar, jeweils mit Power-Law-Check und Kronjuwelen-Änderungen. (seit 21.11.2026)
- **Telegram:** Tagesmeldungen und Berichte an den Kanal (Kronjuwelen-Änderungen dort neutral im Monatsbericht); die Sparplan-Schritte zu Kronjuwelen-Änderungen nur privat. (seit 21.11.2026)
- **Marktlage im Kanal (Deutsch):** Ampel-Wechsel (langsame Kacheln erst nach zwei Datentagen in Folge, Tagesänderungen nur beim Wechsel auf Rot, höchstens eine Sammelmeldung am Tag) und der Monatsschluss beim Bitcoin Power Law (bei Wechsel über oder unter die Untergrenze). Nichts aus eigenen Tests oder Chroniken, jede Meldung: Nur Information, kein Kauf- oder Verkaufssignal. (seit 22.11.2026)
- **Auswertung der Vorwärtstests:** automatisch an den Terminen (Monatswechsel 08.11.2028, Dezember 05.01.2029, Bitcoin-Oktober 15.11.2029) nach den vorab festgelegten Regeln, Protokolleintrag und private Meldung. (seit 22.11.2026)
- **Wächter:** jeden Morgen gegen 9 Uhr Prüfung von Datenlauf, Kursen, News, (Monatsanfang) Monatsbericht, den Workflows heartbeat und btclive, den Dateien Kalender, Barometer, Kurse und Power Law sowie überfälliger Saisonprüfung; bei Ausfall private Telegram-Meldung, sonntags kurze Lebensmeldung. (seit 21.11.2026)
- **Archiv:** Startseite zeigt die letzten 7 Tage (News und Verläufe); alles Ältere steht nach Monaten im Archiv. Nichts wird gelöscht. (seit 21.11.2026)
- **Absturz-Annahme** (Test vom 22.11.2026, Regeln vorab): Einmalanlage gegen Sparplan bei Einstieg beim ersten Monatsschluss 30 % unter dem Hoch, 60 Einheiten, bewertet nach 60 Monaten. Hypothese: Einmalanlage in mindestens zwei Dritteln der Fälle vorn. Mitlaufende Akte, Fall offen, Auslöser ist der Markt. Blick zurück, keine Empfehlung. (seit 22.11.2026)
- **Stufenstrategien nach dem Absturz** (Test vom 22.11.2026, Regeln vorab): fünf feste Stufenpläne (Marken −20 bis −50 % vom Hoch, Rest in bar) gegen Einmalanlage und Sparplan, gleicher Betrag, bewertet 60 Monate nach dem ersten Monatsschluss bei −20 %. Hypothese: Viertel-Stufen vor dem Sparplan in mindestens zwei Dritteln der Phasen. Die beste Strategie wird nur benannt, nicht bestätigt. Blick zurück, keine Empfehlung. (seit 22.11.2026)
- **Gegenprobe mit Dividenden und Zins** (22.11.2026, Regeln vorab): Tests „nach dem Absturz“ und „Stufen“ zusätzlich mit Dividenden und verzinstem Bargeld (langer US-Zins als Ersatz), beide Fassungen nebeneinander. Blick zurück, keine Empfehlung. (seit 22.11.2026)
- **Unsicherheitsspannen, Inflation, Euro-Sicht** (22.11.2026, Regeln vorab): Zu den Trefferquoten der Absturz- und Stufen-Tests steht die 95-%-Spanne; Erholung, Absturz und Stufen zusätzlich mit Dividenden, nach Inflation und (ab 2003-12, nur beschreibend) in Euro. Blick zurück, keine Empfehlung. (seit 22.11.2026)
