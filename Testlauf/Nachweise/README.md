# Nachweis je Testlauf

Je Lauf eine Kopie dieser Tabelle zusammen mit den Belegen archivieren. Relative Pfade ab Testlauf im Protokoll erfassen. Für Nachtests die ursprüngliche Fehler-ID und beide Buildstände verlinken.

| Merkmal | Tatsächlicher Wert |
| --- | --- |
| Laufkennung, Datum, Uhrzeit, Zeitzone und Tester/in | |
| Testserver oder lokale Kopie, freigegebene Umgebung | |
| Version, Build und Datenstand | |
| Betriebssystem, CPU, RAM, Datenträger | |
| .NET SDK, Python und k6 | |
| Browser, Geräte und Netz | |
| Abweichungen vom Konzept | |
| Wiederholung durch zweite Person, Vergleich und Beleg | |

| Bereich | Ablage | Mindestbeleg |
| --- | --- | --- |
| Unit-Tests | UnitTests | TRX und Screenshot |
| KO, ZE, RR, FE, AB | API | Lauf-CSV, JSON, Umgebung und Referenzexport |
| Geräte und manuelle Prüfungen | Manuell | Ausgefüllte Checkliste und Bilder je Fall |
| LA-01 bis LA-03 | Last | Messdatei, Abgleich, Konsole und Ressourcenverlauf |
| Abweichungen | Fehler | Vorher, nachher, Meldedatum und Nachtest |

| Profil | p95 Laden / Speichern / HR / Projekte in ms | Fehlerquote | Abbrüche | Erstellt / geändert / gespeichert | CPU / RAM / Datenträger | Verlauf | Status und Pfad |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LA-01 | | | | | | | offen |
| LA-02 | | | | | | | offen |
| LA-03 | | | | | | | offen |

## Unabhängige Sollwerte für AB-06

Am 20.12.2026 wurde die mitgelieferte Datei `Demodaten/tempus.sqlite3` schreibgeschützt ausgewertet. SHA-256 des Ausgangsstands ist `02102128CBAA8FF66C06A6CCB0C6441907B4FBCB725721C9085C9F34C70415E0`. Grundlage sind alle Novemberzeilen aus entries. Pro Eintrag gilt Endminute minus Startminute minus Pause. Die [Kontensummen](Demo_November.csv) und die Projektwerte sind Referenzdaten. Die Gegenprüfung über die Anwendung steht aus.

| Projekt-ID | Projekt | Buchungen | Nettominuten |
| --- | --- | ---: | ---: |
| 1 | Kundenportal | 283 | 130150 |
| 2 | Betrieb & Support | 284 | 130600 |
| 3 | Interne Weiterbildung | 282 | 129670 |
| | Gesamt über 50 Personen | 849 | 390420 |
