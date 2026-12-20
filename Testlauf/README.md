# Testlauf Tempus 1.1.0 – Ausführungshinweise

[Konzept](Testkonzept.md) · [Protokoll](Testprotokoll.csv) · [Manuelle Fälle](Manuelle_Testfaelle.md) · [Fehler](Fehlerliste.md) · [Entscheid](Schlussbericht.md)

## Voraussetzungen

Nur eine freigegebene, isolierte Kopie mit fiktiven Daten verwenden. Die Daten und Sollwerte beziehen sich auf November und Dezember 2026. Die festen Buchungen setzen einen Serverstand nach dem 11.12.2026 voraus. Lokalen Systemtest und bereitgestellten Testserver im Bericht unterscheiden. Abweichende Umgebung als Lücke ausweisen.

Benötigt werden ein vorhandenes .NET 10 SDK mit lokalen Build-Abhängigkeiten, Python ab 3.10 mit Standardbibliothek, k6 für Lastläufe und die Geräte aus der manuellen Checkliste. OS, Prozessor, RAM, Datenträger, Browser, Geräte, Netz, Toolversionen und tatsächlichen Build pro Lauf in [Nachweise](Nachweise/README.md) festhalten. Keine Passwörter, Cookies oder Zertifikate abgeben.

## Ausgangszustand

1. App beenden und bisherigen Datenordner sichern. In einem neuen Ordner `Daten` die unveränderte Kopie von `Demodaten/tempus.sqlite3` ablegen. Im Projektstamm mit lokal wiederhergestellten Abhängigkeiten starten.
   ```powershell
   dotnet run --no-restore --project Tempus.Web -- --Port 5184 --DataDir (Resolve-Path ./Daten).Path
   ```
2. Unter `Testskripte` die Datei `konfig.beispiel.json` als private `konfig.json` kopieren. Tester, Version mit Build und Demopasswort eintragen. Die API-Skripte verwenden ausschliesslich http://127.0.0.1:5184.
3. Im Skriptordner `python befuellung.py` einmal pro frischer Kopie. Die 50 ursprünglichen Konten bleiben für AB-06 erhalten. 50 weitere Konten aus Anhang A dienen als Testgruppe. Nora, Aylin und Luca müssen 168, 121 bzw. 104 Stunden aufweisen. Bei Abbruch Ursache dokumentieren und vor Wiederholung die Kopie erneuern. Referenzexport und IDs je Lauf separat sichern.

## Reihenfolge und Nachweise

1. Im Projektstamm `dotnet test Tempus.Test --no-restore --logger trx --results-directory Testlauf/Nachweise/UnitTests`. TRX und Test-Explorer mit Build archivieren. Der bisherige Screenshot betrifft den alten Stand.
2. Im Skriptordner `python alle_tests.py`. KO-01, ZE-01/02, Rollen- und Fehlerprüfungen sowie Abrechnung einschliesslich AB-06 laufen zusammen. RR-07 legt ein zusätzliches Konto an. AB-07 schliesst Aylins November. JSON, Metadaten und CSV liegen unter `Nachweise/API/<Zeitstempel>`. Bei Abbruch bleiben spätere Fälle offen.
3. **Kein Reset vor ZE-06.** Auf derselben Kopie nach der [Checkliste](Manuelle_Testfaelle.md) ZE-03 bis ZE-06, FE-01 M, FE-03, AB-05 und BE-01 dokumentieren. HTTPS nach [Anleitung](../Verteilung/LIESMICH.md) im privaten Netz mit demselben Datenordner. Darios Passwort erst nach den API-Prüfungen lokal ändern. Gerätezugriff ohne geeignetes Zertifikat als blockiert kennzeichnen.
4. Je Lastprofil den Ausgangszustand inklusive Befüllung erneuern. Im Skriptordner die Umgebungsvariable PW lokal mit dem Testpasswort belegen. Pro Lauf LA-01 durch die jeweilige Kennung ersetzen.
   ```powershell
   k6 run -e LAUF=LA-01 lastskript.js
   python abgleich_last.py ergebnisse_LA-01.json
   ```
   Auch nach einer Grenzwertverletzung auswerten. Vor jedem Reset Rohdaten, Konsolenprotokoll, Abgleich, CPU-, RAM- und Datenträgerverlauf unter `Nachweise/Last/<Lauf>/<Zeitstempel>` sichern. Ohne vollständigen Abgleich bleibt der Lauf offen.
5. Teilprüfungen je Hauptfall zusammenführen. Ein Fehlschlag hat Vorrang, danach blockiert oder offen. Nur bei vollständiger Abdeckung bestanden. Belegpfade und Fehler-IDs im Protokoll verknüpfen. Kritische Abweichungen innert vier Arbeitsstunden melden. Korrekturen auf frischer Kopie nachprüfen und beide Läufe erhalten. Zweite Person wiederholt KO-01, ZE-01/02 und AB-02 mit identischem Build und vergleicht die Werte.
