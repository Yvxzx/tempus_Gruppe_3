# Testlauf Tempus 1.1.0 – Ausführungshinweise

Inhalt: `Testkonzept.md`, `Aufgabenstellung_und_Bewertungsraster.pdf`, `Testskripte/`, `Manuelle_Testfaelle.md`,
`Testprotokoll.csv`, `Fehlerliste.md`, `Schlussbericht_Entwurf.md`, `Nachweise/`.

## Voraussetzungen
.NET 10 SDK, Python 3.10+, (k6 für die Lasttests), Chrome/Edge. Nur Standardbibliothek in Python.

## 1 Instanz zurücksetzen und starten (vor jedem Fall mit Ausgangszustand, nach jedem Lastlauf)
1. App beenden. 2. Ordner `Daten` umbenennen (`Daten_alt_<Datum>`). 3. Neuen Ordner `Daten` anlegen, `Demodaten/tempus.sqlite3` hineinkopieren.
4. Start im Projektstamm: `dotnet run --project Tempus.Web -- --Port 5184 --DataDir (Resolve-Path ./Daten).Path`
5. Version/Build notieren (Anleitung, Startausgabe oder Datei `Tempus.Web.dll`) und in `konfig.json` unter `version` eintragen.

## 2 Konfiguration
`Testskripte/konfig.beispiel.json` nach `konfig.json` kopieren, Passwort eintragen (Demopasswort laut README), `tester` und `version` setzen.
`konfig.json` nicht einchecken (steht in `.gitignore`).

## 3 Reihenfolge (Konzept Abschnitt 3 und 7)
1. Unit-Tests (Nachweis für Tageswerte): `dotnet test > Testlauf/Nachweise/dotnet-test.log`
2. Befüllung und Referenzexport: `cd Testlauf/Testskripte && python befuellung.py`
   Kontrolle am Ende: nora 168:00, aylin 121:00, luca 104:00. Sonst Abbruch und melden.
3. Alle automatisierten Fälle: `python alle_tests.py`
   Schreibt `ergebnisse/<Zeitstempel>/` mit `ergebnisse.json`, `Testprotokoll_Lauf.csv`, `umgebung.txt`.
   Verändert Daten (AB-02, AB-07) -> danach zurücksetzen (Schritt 1 und 2).
4. Manuelle Fälle nach `Manuelle_Testfaelle.md` (ZE-03 bis ZE-06 brauchen die HTTPS-Freigabe: Start mit `--FreigabeIP`, PFX-Zertifikat, persönliches Passwort).
5. Bedienbarkeit BE-01 (vor den Lasttests).
6. Lasttests zuletzt, je Lauf zurücksetzen und `befuellung.py` ausführen. `PROJEKT_LAST` = Id von P-LAST (steht in `ids_generiert.json`):
   `k6 run -e PW=<Passwort> -e LAUF=LA-01 -e PROJEKT_LAST=<id> lastskript.js` (ebenso LA-02, LA-03)
   danach `python abgleich_last.py ergebnisse_LA-01.json LA-01`. CPU, RAM und Datenträger je Lauf notieren (Task-Manager-Screenshot).
7. Ergebnisse eintragen: `Testprotokoll.csv` (aus `Testprotokoll_Lauf.csv` übernehmen), Fehler in `Fehlerliste.md`, `Schlussbericht_Entwurf.md` mit echten Ergebnissen füllen. Kritische Fehler innert 4 Arbeitsstunden melden.
8. Nachweise (Screenshots, Logs, `ergebnisse/`, k6-JSON) in `Nachweise/` ablegen.

## Offene Punkte
- F13: Dieses Paket setzt Variante A um (Konten aus Anhang A werden in der Kopie angelegt). AB-06 (Stichprobe aus der Demodatenbank) ist deshalb manuell.
- Die Skripte wurden bisher nur auf Syntax und Importe geprüft, nicht gegen die laufende App. Beim ersten Lauf auftretende Skriptfehler zuerst korrigieren und als Skriptfehler (nicht als App-Fehler) protokollieren.
