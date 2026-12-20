# Schlussbericht Tempus 1.1.0 – ENTWURF (nicht ausgeführt)

Status: Die Testfälle sind vorbereitet, aber **noch nicht ausgeführt**. Es liegen keine Ist-Ergebnisse vor (Konzept Abschnitt 7: Ist-Ergebnisse stammen aus echten Läufen).

## 1 Vorbereitete Arbeitsmittel

| Datei | Zweck | Stand |
| --- | --- | --- |
| `Testskripte/alle_tests.py` | Runner: führt alle automatisierten Fälle aus und schreibt `ergebnisse.json`, `Testprotokoll_Lauf.csv`, `umgebung.txt` | Geschrieben, nicht gegen die App gelaufen |
| `Testskripte/api_test.py` | ZE-01/02, RR-04/05/06/08 (Kern), FE-01 bis FE-03 (automatisierter Teil) | Geschrieben, nicht gegen die App gelaufen |
| `Testskripte/rollen_test.py` | RR-01 bis RR-08 erlaubt/unzulässig, V-01, V-02 | Geschrieben, nicht gegen die App gelaufen |
| `Testskripte/abrechnung_test.py` | AB-01 bis AB-04, AB-07 mit nachgerechneten Sollwerten (0 Minuten Abweichung) | Geschrieben, nicht gegen die App gelaufen |
| `Testskripte/lastskript.js`, `abgleich_last.py` | LA-01 bis LA-03 mit Abbruchgrenzen, Abgleich bestätigter und gespeicherter Buchungen | Syntax geprüft, nicht gelaufen (k6 fehlte in der Entwicklungsumgebung) |
| `Testskripte/befuellung.py` | Projekte, 50 Konten, Ausgangsbuchungen, Referenzexport, Kontrolle 168:00/121:00/104:00 | Geschrieben, nicht gegen die App gelaufen |
| `Manuelle_Testfaelle.md` | ZE-03 bis ZE-06, AB-05, FE-03, BE-01, KO-01 als ausfüllbare Checkliste | Vorlage, nicht ausgefüllt |
| `Testskripte/konten_anhang_a.csv`, `konten.json` | Kontenliste aus Anhang A (50 Konten, 20 für LA-01) | Aus dem Konzept erzeugt |
| `Testprotokoll.csv` | je Fall eine Zeile (Abschnitt 7) | Alle 29 Fälle «nicht ausgeführt» |
| `Fehlerliste.md` | Vorlage und Verdachtsfälle V-01 bis V-04 | Keine bestätigten Fehler |

## 2 Blocker vor dem ersten Lauf

1. **F13 offen (Konten):** Die Logins aus Anhang A fehlen in der Demodatenbank. Entscheid nötig: Konten anlegen oder Testfälle auf Demo-Logins abbilden. Ohne Entscheid sind KO-01, RR-01 bis RR-08, AB-01 bis AB-07, ZE-01 bis ZE-06 und LA-01 bis LA-03 nicht ausführbar.
2. **Befüllungsskript ungetestet:** Es setzt Variante A aus F13 um (Konten aus Anhang A anlegen). Läuft es nicht durch, sind die Abrechnungsfälle nicht prüfbar. Die Kontrolle der Sollwerte (168:00, 121:00, 104:00) gibt das Skript am Ende aus.
3. **Zeit:** Abgabe ist heute, 20.12.2026. Die Priorität liegt auf R1 bis R3 (Konzept Abschnitt 7). BE-01 und LA-03 fallen bei Zeitnot zuerst weg und werden als Lücke ausgewiesen.

## 3 Status je Risiko

| Risiko | Geprüfte Fälle | Ergebnisse | Offene Fehler | Nicht getestet | Restrisiko |
| --- | --- | --- | --- | --- | --- |
| R1 Abrechnung falsch | 0 von 7 (AB-01 bis AB-07) | – | – | alle | hoch |
| R2 Erfassung/Persistenz | 0 von 6 (ZE-01 bis ZE-06) | – | – | alle | hoch |
| R3 Unberechtigter Zugriff | 0 von 9 Gruppen (KO-01, RR-01 bis RR-08) | – | – | alle | hoch |
| R4 Fehleingaben | 0 von 3 (FE-01 bis FE-03) | – | – | alle | mittel |
| R5 Last | 0 von 3 (LA-01 bis LA-03) | – | – | alle | mittel |
| R6 Bedienbarkeit | 0 von 1 (BE-01) | – | – | alle | niedrig |

## 4 Auffälligkeiten aus der Code-Lesung (nur Hinweise, nicht bestätigt)

Diese Punkte stammen aus dem Lesen des Quellcodes. Sie sind **nicht** durch einen Lauf bestätigt. Sie werden in R3/R4 gezielt geprüft.

- **Eigene Ferien bewilligen (V-01, möglicherweise Hoch):** Die Prüfung `Manages()` blockiert nur HR beim eigenen Konto. Eine Person mit Rolle Administration kann vermutlich den eigenen Antrag bewilligen. RR-05 prüft das bisher nur für `aylin.yilmaz`, deshalb wird ein Fall für `andrea.schmid` ergänzt.
- **Pensum ändern (V-02):** Pensum und Konten sind im Code nur für Administration erlaubt. Die Rollenmatrix nennt auch HR (Annahme mit Stern). Das muss der Auftraggeber klären.
- **Anmeldesperre (Hinweis, Niedrig):** Die Sperre nach 10 Fehlversuchen gilt pro Login, nicht pro Quelle. Ein Angreifer kann ein Konto so für zwei Minuten sperren. Prüfen mit mehreren Fehlversuchen auf ein Testkonto.
- **Gerätezugriff (Hinweis):** Die Sperre des Demopassworts über HTTPS betrifft nur die beiden fest im Code stehenden Passwörter. Prüfen, ob ein anderes Demo-Login über HTTPS ohne eigenes Passwort anmeldbar ist (ZE-03/04).
- **Statuscodes:** Unberechtigte Schreibzugriffe ohne Anmeldung liefern 403 statt 401. Das ist nach Konzept (401 oder 403) zulässig.

## 5 Testlücken im Konzept

- KO-01 braucht einen lesenden Export aus der Datenbank. Die API hat keinen Endpunkt, der alle Konten listet.
- Playwright entfällt. Oberflächenfälle (Layout, Mobilgeräte) sind nur manuell (ZE-03 bis ZE-06) und brauchen echte Geräte.
- AB-05 (c) (Stempeluhr über Mitternacht) ist nur prüfbar, wenn der Lauf über Mitternacht geht. Sonst Testlücke.
- Das API-Skript deckt nur einen Teil der Fehlerwerte (FE-01) und der Rollenfälle ab. Die übrigen Fälle bleiben offen.
- Der Lastlauf misst nur auf dem Testrechner. Die Werte sind nicht auf einen Produktivserver übertragbar (Restrisiko).

## 6 Empfehlung

**Vorläufig: Nicht einführen.**

Begründung nach Entscheidregel (Konzept Abschnitt 7): R1 bis R3 sind nicht vollständig geprüft. Das ist die Bedingung für «Nicht einführen». Eine Empfehlung «Einführen» oder «Einführen mit Auflagen» ist erst möglich, wenn alle Fälle zu R1 bis R3 ausgeführt und bewertet sind.
