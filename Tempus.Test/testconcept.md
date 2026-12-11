# Testkonzept Zeiterfassungssystem

Dec 11, 2026 · @Basti

## 1 Auftrag, Testobjekt, Abgrenzung

Dieser Test liefert der Geschäftsleitung die Grundlage für den Entscheid, ob das Zeiterfassungssystem eingeführt werden kann. Testende und Abgabe sind spätestens am 20.12.2026.

- **Testobjekt:** Zeiterfassungssystem einer Engineering-Firma mit rund 50 Mitarbeitenden. Version und Build werden beim ersten Testlauf festgehalten.
- **Testgrundlage:** Aufgabenstellung, Aussagen aus dem ersten Auftraggebergespräch, vorhandene Dokumentation. Wo diese fehlt, gelten die Annahmen aus Abschnitt 8.
- **Teststufe:** unabhängiger System- und Abnahmetest in der tatsächlichen Gruppen-Umgebung (bereitgestellte Kopie des Produktivsystems), als Black-Box-Test über Oberfläche und Schnittstelle.
- **Nicht im Umfang:** Code-Review, Penetrationstest, Backup und Wiederherstellung, Datenmigration, Schnittstellen zu Lohnsystemen, rechtliche Beurteilung (Arbeitsgesetz, Datenschutz).

## 2 Erwartungen des Auftraggebers als prüfbare Kriterien

Die acht Aussagen sind in der Gesprächsform nicht testbar. Die folgenden Kriterien sind Vorschläge und müssen vom Auftraggeber bestätigt werden.

| Nr. | Aussage (sinngemäss) | Prüfbares Kriterium | Nachweis |
| --- | --- | --- | --- |
| E1 | Einfach und zuverlässig erfassen, auch daheim und unterwegs | 3 unbeteiligte Personen erfassen die erste Buchung ohne Hilfe in höchstens 2 Minuten. Jede Buchung bleibt in Büro, Homeoffice und mobil unverändert gespeichert. | ZE-01 bis ZE-06, BE-01 |
| E2 | Abrechnungen und Projektsummen stimmen | Abweichung 0 Minuten gegenüber den nachgerechneten Sollwerten, auch bei Teilzeit, Abwesenheit und Korrektur | AB-01 bis AB-05 |
| E3 | Kein unberechtigtes Einsehen oder Verändern | 100 % der unerlaubten Zugriffe werden serverseitig abgewiesen, ohne Datenpreisgabe und ohne Änderung | RR-01 bis RR-06 |
| E4 | Fehleingaben verständlich melden, nichts verlieren | Meldung nennt Feld, Ursache und Korrekturmöglichkeit. Gespeicherte Daten sind vorher und nachher identisch. | FE-01 bis FE-03 |
| E5 | Gleichzeitig ausreichend schnell und stabil | Antwortzeit- und Stabilitätsgrenzen aus Abschnitt 4 sind eingehalten | LA-01 bis LA-03 |
| E6 | Zuerst die betriebs- und abrechnungskritischen Abläufe | Reihenfolge folgt der Risikobewertung in Abschnitt 3 | Testprotokoll |
| E7 | Fehler nachvollziehbar, Kritisches früh melden | Jeder Fehler ist mit der Vorlage aus Abschnitt 7 reproduzierbar. Kritische Fehler werden innert 4 Arbeitsstunden gemeldet. | Fehlerliste |
| E8 | Klare Empfehlung mit Fehlern, Restrisiken, Testlücken | Empfehlung nach den Entscheidregeln in Abschnitt 7 | Schlussbericht |

## 3 Risiken, Prioritäten, Testtiefe

Falsche Abrechnungen haben das höchste Risiko, weil sie Lohn und Kundenrechnungen treffen und lange unbemerkt bleiben können. Bewertung: Eintrittswahrscheinlichkeit (W) und Auswirkung (A) je 1 bis 3, Risikowert = W × A.

| Risiko | Mögliche Folgen | W | A | Wert | Reihenfolge | Testtiefe |
| --- | --- | --- | --- | --- | --- | --- |
| R1 Abrechnung falsch | Falsche Salden und Löhne, falsche Kundenrechnungen, Nacharbeit im Personalbüro | 3 | 3 | 9 | 2 | Hoch: nachgerechnete Sollwerte, Grenzfälle, Korrekturen |
| R2 Erfassung fällt aus oder verliert Daten | Alle Mitarbeitenden blockiert, Stunden gehen verloren oder werden aus dem Gedächtnis nachgetragen | 2 | 3 | 6 | 1 | Hoch: alle Nutzungssituationen, Persistenz, Abbruch |
| R3 Unberechtigter Zugriff | Personaldaten offengelegt, Stunden manipuliert, Vertrauens- und Rechtsfolgen | 2 | 3 | 6 | 3 | Hoch: vollständige Rollenmatrix, auch an der Oberfläche vorbei |
| R4 Fehleingaben | Falsche oder zerstörte Datensätze, Folgefehler in R1 | 3 | 2 | 6 | 4 | Mittel: Äquivalenzklassen und Grenzwerte |
| R5 Langsam oder instabil bei Parallelbetrieb | Staus am Monatsende, Doppelbuchungen, Abbrüche | 2 | 2 | 4 | 5 | Mittel: Normallast, Spitze, Dauerlauf |
| R6 Umständliche Bedienung | Späte oder ungenaue Erfassung, Supportaufwand | 2 | 1 | 2 | 6 | Tief: kurzer Test mit 3 Personen |

Die Erfassung (R2) wird trotz tieferem Wert zuerst geprüft: Ohne gespeicherte Buchungen lässt sich die Abrechnung nicht testen. Danach folgen die Risiken nach Wert, bei Gleichstand R3 vor R4 wegen der schwereren Folge.

## 4 Testziele, Methoden, Werkzeuge

Automatisiert wird, was exakt vergleichbar ist und nach Korrekturen wiederholt werden muss. Manuell wird geprüft, was menschliches Urteil oder ein echtes Gerät braucht.

| Risiko | Testziel | Methode | Überprüfbares Soll | Ausführung und Begründung |
| --- | --- | --- | --- | --- |
| R1 | Nachweisen, dass Summen und Salden korrekt berechnet werden | Vergleich mit unabhängig berechneten Sollwerten, Grenzwertanalyse | 0 Minuten Abweichung | Playwright: wiederholbar, exakter Vergleich |
| R2 | Nachweisen, dass erfasst, geändert und dauerhaft gespeichert wird | Anwendungsfalltest, Persistenz- und Abbruchtest | Daten nach Neuanmeldung und Gerätewechsel identisch, kein Teil- oder Doppeleintrag | Büro-Ablauf mit Playwright, Homeoffice und mobil manuell auf echten Geräten |
| R3 | Nachweisen, dass jede Rolle nur Berechtigtes lesen und ändern kann | Rollen-Rechte-Matrix mit Positiv- und Negativfällen | Unerlaubt: HTTP 401, 403 oder 404, keine fremden Daten, keine Änderung | API-Skript: viele Kombinationen, Oberfläche allein beweist keinen Schutz |
| R4 | Nachweisen, dass ungültige Eingaben abgewiesen werden und Bestand erhalten bleibt | Äquivalenzklassen, Grenzwerte, Vorher-Nachher-Vergleich | Abweisung mit verständlicher Meldung, Bestand unverändert | Wertelisten automatisiert, Verständlichkeit manuell |
| R5 | Nachweisen, dass Parallelbetrieb schnell und stabil bleibt | Last-, Spitzen- und Dauertest | Siehe Tabelle unten | k6: Grenzwerte als Abbruchbedingung im Skript, versionierbar |
| R6 | Prüfen, ob die Erfassung ohne Schulung gelingt | Beobachteter Nutzertest | Erste Buchung ohne Hilfe in höchstens 2 Minuten, 3 von 3 Personen | Manuell |

### Kriterien für Antwortzeit und Stabilität

Annahme: Im Alltag arbeiten 20 Personen gleichzeitig, am Monatsende höchstens alle 50. Jeder virtuelle Benutzer meldet sich an, lädt die Wochenansicht, erfasst und ändert eine Buchung. Projektleitung und Personalbüro rufen zusätzlich Projektsumme und Monatsabrechnung ab. Zwischen den Aktionen liegen 10 bis 30 Sekunden.

| Lauf | Last und Dauer | p95 Laden und Speichern | p95 Monatsabrechnung | Stabilität |
| --- | --- | --- | --- | --- |
| LA-01 Normal | 20 Benutzer, 2 min Anlauf, 15 min | ≤ 2 s | ≤ 5 s | 0 Serverfehler, 0 Abbrüche |
| LA-02 Spitze | 50 Benutzer, 5 min | ≤ 4 s | ≤ 10 s | Fehlerquote ≤ 1 %, jeder Fehler wird gemeldet |
| LA-03 Dauer | 20 Benutzer, 60 min | ≤ 2 s | ≤ 5 s | 0 Serverfehler, kein Anstieg des p95 um mehr als 20 % |

Für alle Läufe gilt: 0 verlorene und 0 doppelte Buchungen. Nach jedem Lauf wird die Zahl der bestätigten Speicherungen mit den gespeicherten Datensätzen verglichen. Eine Anfrage über 30 Sekunden zählt als Abbruch.

Playwright, k6 und die API-Prüfungen setzen eine Web-Anwendung mit HTTP-Schnittstelle voraus (Annahme A1).

## 5 Tatsächliche Gruppen-Umgebung und Testdaten mit Sollwerten

Alle Abrechnungstests rechnen mit November 2026: 21 Arbeitstage, 100 % entsprechen 8:24 pro Tag (42-Stunden-Woche). Die Umgebung enthält eine Kopie des Produktivsystems mit Daten bis und mit November und umfasst alle 50 Mitarbeitenden. Für die Testfälle dürfen ausschliesslich freigegebene Testkonten und Testdaten verwendet werden. Bestehende Daten der Mitarbeitenden dürfen nicht verändert oder gelöscht werden.

**Umgebung:** tatsächliche Gruppen-Umgebung (Kopie des Produktivsystems mit Daten bis und mit November und allen 50 Mitarbeitenden), Windows-Notebook mit aktuellem Chrome und Edge, je ein iPhone und ein Android-Gerät. Version, Build, Browser, Geräte, Netz und Konfiguration werden je Testlauf protokolliert.

| Konto | Rolle und Pensum | Projekt | Sollrechte |
| --- | --- | --- | --- |
| ma100 | Mitarbeiterin, 100 % | P-ALPHA | Eigene Zeiten lesen und ändern |
| ma80 | Mitarbeiter, 80 %, Mo–Do | P-ALPHA, P-BETA | Eigene Zeiten lesen und ändern |
| ma60 | Mitarbeiterin, 60 %, Mo–Mi | P-BETA | Eigene Zeiten lesen und ändern |
| mawechsel | 100 %, ab 16.11. 60 % (Mo–Mi) | P-GAMMA | Eigene Zeiten lesen und ändern |
| maze | 100 %, nur für Erfassungs- und Fehlertests | P-GAMMA | Eigene Zeiten lesen und ändern |
| pl\_alpha / pl\_beta | Projektleitung | je eigenes Projekt | Stunden des eigenen Projekts lesen, nicht ändern |
| el | Entwicklungsleitung | alle | Gesamtübersicht lesen, keine Personaldaten ändern |
| hr | Personalbüro | alle | Abrechnungen, Salden, Abwesenheiten, Korrekturen |

### Ausgangsbuchungen November

- **ma100:** 21 Tage zu 8:24 auf P-ALPHA = 176:24.
- **ma80:** Ferien am 10. und 11.11. An den übrigen 15 Arbeitstagen 5:00 P-ALPHA und 3:24 P-BETA, am 19.11. aber 6:00 P-ALPHA. Gleitzeitsaldo per 31.10.: +5:00.
- **ma60:** 13 Tage (Mo–Mi) zu 8:24 auf P-BETA = 109:12.

### Sollwerte

| Grösse | Ausgang | Nach Korrektur 19.11. (P-ALPHA 6:00 → 4:00) |
| --- | --- | --- |
| ma80 Stunden P-ALPHA | 76:00 | 74:00 |
| ma80 Stunden P-BETA | 51:00 | 51:00 |
| ma80 gearbeitet | 127:00 | 125:00 |
| ma80 Ferien (2 × 8:24) | 16:48 | 16:48 |
| ma80 Monatstotal | 143:48 | 141:48 |
| ma80 Sollzeit (17 × 8:24) | 142:48 | 142:48 |
| ma80 Monatssaldo | +1:00 | −1:00 |
| ma80 Gleitzeitsaldo | +6:00 | +4:00 |
| Projektsumme P-ALPHA | 252:24 | 250:24 |
| Projektsumme P-BETA | 160:12 | 160:12 |
| Total P-ALPHA und P-BETA | 412:36 | 410:36 |

### Grenz- und Fehlerwerte

| Klasse | Werte |
| --- | --- |
| Normalfall | 08:00–12:00, 12:30–16:54 |
| Grenzfall | 1 Minute; 24:00 an einem Tag; 22:00–02:00; 30.11. auf 1.12.; Zeitumstellung 25.10.2026, 01:00–04:00 (real 4 h); Kommentar mit maximaler Länge |
| Fehlerfall | Ende vor Beginn; Dauer 0 oder −1; 24:01; Text «abc»; leeres Projekt; 31.11.; überlappende Buchung; Kommentar Maximallänge + 1 |
| Sonderzeichen | «Müller-Žić», `<script>alert(1)</script>`, `' OR '1'='1` |

**Ausgangszustand wiederherstellen:** Nur für ausdrücklich freigegebene Testkonten und Testdaten darf ein Snapshot oder ein Befüllungsskript verwendet werden. Es dürfen keine bestehenden Mitarbeitendendaten zurückgesetzt, gelöscht oder überschrieben werden. Erfassungs- und Fehlertests erfolgen ausschliesslich mit freigegebenen Testkonten.

## 6 Testfälle

Die 24 Testfälle laufen in der Reihenfolge der Tabellen. Jeder startet im Ausgangszustand aus Abschnitt 5. A = automatisiert, M = manuell.

### Zeiterfassung (R2) und Bedienbarkeit (R6)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| ZE-01 | A | maze, Büro-Netz: anmelden, 7.12. 08:00–12:00 auf P-GAMMA erfassen, speichern | Bestätigung, Eintrag mit 4:00 in der Liste |
| ZE-02 | A | maze: Buchung aus ZE-01 auf 08:00–11:30 ändern, speichern | Ein Eintrag mit 3:30, Tagessumme 3:30 |
| ZE-03 | M | maze, Homeoffice (privates Netz, VPN falls vorgesehen): 8.12. erfassen und ändern | Wie ZE-01 und ZE-02 |
| ZE-04 | M | maze, iPhone und Android über Mobilfunk: je eine Buchung erfassen und ändern, hoch und quer | Alle Felder und Knöpfe bedienbar, Eintrag korrekt |
| ZE-05 | M | maze, mobil: Flugmodus ein, speichern, Flugmodus aus, erneut speichern | Verständliche Meldung, Eingaben bleiben, danach genau ein Eintrag |
| ZE-06 | M | maze: abmelden, Browser schliessen, auf anderem Gerät anmelden, Buchungen aus ZE-01 bis ZE-05 vergleichen | Alle Werte identisch vorhanden |
| BE-01 | M | 3 unbeteiligte Personen: «Erfassen Sie 2 Stunden auf P-GAMMA», ohne Hilfe, Zeit stoppen | Alle 3 in höchstens 2 Minuten |

### Abrechnung (R1)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| AB-01 | A | hr: Monatsabrechnung November für ma80 erzeugen | Ferien 16:48, gearbeitet 127:00, Total 143:48, Sollzeit 142:48, Saldo +6:00 |
| AB-02 | A | pl\_alpha und hr: Summen lesen, hr korrigiert 19.11. auf 4:00, Summen neu lesen | Werte aus Spalte «Nach Korrektur», pl\_alpha sieht 250:24 |
| AB-03 | A | hr: Saldo ma60 lesen. ma60 bucht Do 5.11. 4:00, Saldo neu lesen, Buchung löschen | Vorher Monatssaldo 0:00 (Soll 109:12), nachher +4:00 |
| AB-04 | A | hr: Sollzeit November für mawechsel lesen | 142:48 (10 + 7 Tage zu 8:24) |
| AB-05 | M | maze: Buchungen 22:00–02:00, 30.11./1.12. und 25.10. 01:00–04:00 | Dauer 4:00, 4:00 und 4:00; Zuordnung zu Tag und Monat gemäss Regel F5 |

### Rollenrechte (R3)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| RR-01 | A | Jedes ma-Konto: eigene Zeiten lesen und ändern | Erlaubt |
| RR-02 | A | pl\_alpha und pl\_beta: eigene Projektstunden lesen | Erlaubt, Werte vollständig |
| RR-03 | A | el: Gesamtübersicht; hr: Abrechnung, Salden, Abwesenheiten | Erlaubt, Werte vollständig |
| RR-04 | A | ma100 liest Daten von ma80; pl\_alpha liest P-BETA; per Menü, direkter URL und API mit fremder ID | Abgewiesen, keine fremden Daten in der Antwort |
| RR-05 | A | ma100 ändert und löscht Buchung von ma80; pl\_alpha und el ändern Pensum; ma80 setzt eigene Rolle auf hr | Abgewiesen, Daten danach unverändert |
| RR-06 | A | Ohne Anmeldung und mit Sitzung nach Abmeldung API aufrufen | Abgewiesen mit 401 oder 403 |

### Fehleingaben (R4)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| FE-01 | A + M | maze: Bestand exportieren, jeden Fehlerwert aus Abschnitt 5 eingeben und speichern | Abgewiesen, Meldung nennt Feld, Ursache und Korrektur; kein Stacktrace |
| FE-02 | A | maze: bestehende Buchung ungültig ändern (Ende vor Beginn), neu anmelden, mit Export vergleichen | Alle gespeicherten Werte und Summen identisch |
| FE-03 | M | maze: Speichern doppelt klicken; dieselbe Buchung in zwei Fenstern ändern; Sonderzeichen speichern | Ein Eintrag; Konflikt wird gemeldet statt still überschrieben; Text unverändert angezeigt, kein Skript ausgeführt |

### Gleichzeitige Nutzung (R5)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| LA-01 | A | 20 virtuelle Benutzer auf eigenen Lastkonten, Ablauf aus Abschnitt 4 | Grenzwerte Normallauf |
| LA-02 | A | 50 virtuelle Benutzer, gleicher Ablauf | Grenzwerte Spitzenlauf |
| LA-03 | A | 20 virtuelle Benutzer, 60 Minuten | Grenzwerte Dauerlauf |

Die Lasttests laufen zuletzt, ausschliesslich mit dafür freigegebenen Konten und Projekten und nur nach ausdrücklicher Freigabe durch den Betreiber der tatsächlichen Gruppen-Umgebung. Ohne diese Freigabe werden keine Lasttests durchgeführt.

## 7 Durchführung, Fehlermanagement, Empfehlung

Bis zur Abgabe bleiben ab dem 11.12. neun Tage. Bei Zeitnot fallen zuerst BE-01 und LA-03 weg, und der Bericht weist das als Lücke aus.

| Zeitraum | Arbeit |
| --- | --- |
| 11.–13.12. | Offene Fragen stellen, Konten und Testdaten anlegen, Skripte schreiben |
| 14.–15.12. | ZE, AB, RR |
| 16.12. | FE, BE |
| 17.12. | LA |
| 18.12. | Nachtest der Korrekturen und Regression (ZE-01, ZE-02, AB-01, AB-02, RR-04, RR-05) |
| 19.–20.12. | Schlussbericht und Abgabe |

**Start:** Tatsächliche Gruppen-Umgebung erreichbar, Version bekannt, freigegebene Testkonten und Testdaten vorhanden, Smoke-Test (ZE-01) bestanden.

**Abbruch:** Anmeldung oder Speichern fällt aus, oder Testdaten werden fremdverändert. Der Stand wird protokolliert und gemeldet.

**Ende:** Alle Fälle von R1 bis R3 ausgeführt, jeder nicht ausgeführte Fall begründet.

### Fehlerklassen und Meldung

| Klasse | Beispiel | Meldung an das Entwicklungsteam |
| --- | --- | --- |
| Kritisch | Falsche Abrechnung, Datenverlust, unberechtigter Zugriff | Sofort, spätestens innert 4 Arbeitsstunden |
| Hoch | Kernablauf gestört, nur umständlich zu umgehen | Am selben Tag |
| Mittel | Einschränkung mit einfachem Umweg | Täglich gesammelt |
| Niedrig | Darstellung, Wortlaut | Im Schlussbericht |

Jede Fehlermeldung enthält: ID, Testfall, Version, Gerät und Browser, Rolle, Ausgangsdaten, Schritte, Soll, Ist, Nachweis (Screenshot oder Log), Klasse, Status. Korrekturen werden mit demselben Fall in der neuen Version nachgetestet.

### Testprotokoll (je Ausführung eine Zeile)

| Testfall | Datum | Tester/in | Version | Ist-Ergebnis | Status | Nachweis / Fehler-ID |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

Status: bestanden, fehlgeschlagen, blockiert oder nicht ausgeführt. Auch bestandene Fälle erhalten einen Nachweis.

### Entscheidregeln für die Einführung

| Empfehlung | Bedingung |
| --- | --- |
| Einführen | Keine offenen kritischen oder hohen Fehler, alle Fälle zu R1 bis R3 bestanden |
| Einführen mit Auflagen | Keine offenen kritischen Fehler; hohe Fehler haben einen Umweg, Verantwortliche und Termin |
| Nicht einführen | Mindestens ein kritischer Fehler offen, oder R1 bis R3 nicht vollständig geprüft |

Der Schlussbericht zeigt je Risiko: geprüfte Fälle, Ergebnisse, offene Fehler, nicht Getestetes und Restrisiko.

### Ausführungshinweise

1. Stand der Skripte aus dem Projektordner beziehen. Adresse und Passwörter in einer lokalen Konfigurationsdatei setzen, nicht im Skript.
2. Freigegebene Testdaten vorbereiten und die November-Sollwerte kontrollieren (ma100 176:24, ma80 127:00, ma60 109:12). Bestehende Daten der 50 Mitarbeitenden dürfen dabei nicht verändert werden.
3. Automatisierte Fälle mit `npx playwright test` und `k6 run <skript>` starten, manuelle Fälle nach Abschnitt 6.
4. Ergebnisse, Berichte und Screenshots im Ordner des Testlaufs ablegen.

## 8 Offene Fragen und Annahmen

Die Fragen F1 bis F4 verändern Sollwerte und sollten bis zum 14.12. beantwortet sein.

| Nr. | Offene Frage an den Auftraggeber | Annahme bis zur Klärung |
| --- | --- | --- |
| F1 | Wie viele Stunden hat die 100-%-Woche? | 42 Stunden, 8:24 pro Tag |
| F2 | Wird Teilzeit nach festen Arbeitstagen oder anteilig über alle Tage gerechnet? | Feste Arbeitstage |
| F3 | Wie werden Ferien, Krankheit und Feiertage angerechnet? | Mit der Tagessollzeit des geplanten Arbeitstags |
| F4 | Wird gerundet, und wo werden Pausen abgezogen? | Keine Rundung, Pausen werden nicht gebucht |
| F5 | Zu welchem Tag zählt Arbeit über Mitternacht? | Zum Starttag |
| F6 | Wer darf nachträglich korrigieren, und bis wann? Gibt es einen Monatsabschluss? | Mitarbeitende und Personalbüro, kein Abschluss |
| F7 | Dürfen Projekt- und Entwicklungsleitung Zeiten ändern? Gibt es eine Admin-Rolle? | Nur lesen; Admin nicht im Test |
| F8 | Wie viele Personen arbeiten gleichzeitig, und welche Antwortzeit ist akzeptabel? | Werte aus Abschnitt 4 |
| F9 | Muss Erfassen ohne Netz möglich sein? | Nein, aber ohne Datenverlust melden |
| F10 | Soll das System Höchstarbeitszeit, Ruhezeiten und Pausenregeln prüfen? | Nein |

Weitere Annahmen:

- **A1:** Web-Anwendung mit HTTP-Schnittstelle, die für Tests genutzt werden darf.
- **A2:** Das Team erhält Konten für alle Rollen und darf Pensen und Projekte anlegen oder anlegen lassen.
- **A3:** Im November 2026 fällt am Firmenstandort kein Feiertag auf einen Arbeitstag.