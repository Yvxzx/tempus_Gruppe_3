# Tempus 1.1.0 – Entscheid zur Einführung

**Vorläufig nicht einführen.** Für die vorliegende Fassung fehlen Laufbelege für Abrechnung, dauerhafte Erfassung und Zugriffsschutz. Ein fehlerhafter Saldo könnte Lohnabrechnungen verfälschen. Ungeprüfte Rollenrechte lassen den Schutz fremder Personaldaten offen. Die Ausschlussregel in [Abschnitt 7](Testkonzept.md) greift.

## Belegstand am 20.12.2026

Die Projektdatei nennt Version 1.1.0. Einen tatsächlich getesteten Build und eine bestätigte Serverumgebung gibt es für diese Fassung noch nicht. Der [frühere Screenshot](Screenshot_Testexplorer.png) zeigt 151 grüne Unit-Tests. Damals enthielt die Suite einen leeren Test und Monatsszenarien mit einer 42-Stunden-Woche. Der Screenshot belegt die geänderten Tests nicht.

| Geplant | Ausgeführt | Bestanden | Fehlgeschlagen | Blockiert | Nicht ausgeführt |
| --- | --- | --- | --- | --- | --- |
| 29 Systemfälle | 0 | 0 | 0 | 0 | 29 |

Die [schreibgeschützte Datenauswertung](Nachweise/README.md) ergab 849 Novemberbuchungen mit 390420 Nettominuten. AB-06 vergleicht diese Referenz mit den Berichten der Anwendung.

## Befunde und Testlücken

| Risiko | Offene Fälle | Erforderlicher Nachweis | Verbleibendes Risiko |
| --- | --- | --- | --- |
| R1 Abrechnung | AB-01 bis AB-07 | Monats- und Projektwerte vor und nach Korrektur, Ferien und Teilzeit | Hoch, falsche Abrechnungen |
| R2 Erfassung | ZE-01 bis ZE-06 | API und Gerätevergleich nach Neuanmeldung | Hoch, Zeitverlust und Doppelbuchungen |
| R3 Rechte | KO-01 und RR-01 bis RR-08 | Kontenabgleich, erlaubte Zugriffe, abgewiesene Änderungen mit Datenvergleich | Hoch, fremde Personaldaten |
| R4 Fehleingaben | FE-01 bis FE-03 | Meldungen und Vorher-Nachher-Vergleich | Mittel, unbemerkte Änderungen |
| R5 Last | LA-01 bis LA-03 | p95, Fehler, Abbrüche und Buchungsabgleich | Mittel, lokale Messungen nur eingeschränkt übertragbar |
| R6 Bedienbarkeit | BE-01 | Drei Zeitmessungen ohne Hilfe | Niedrig, Schulungsbedarf |

Die [Fehlerliste](Fehlerliste.md) enthält Verdachtsfälle aus der Quelltextprüfung. Insbesondere die mögliche Selbstbewilligung von Ferien durch die Administration muss geklärt werden. Keine bestätigten Laufbefunde liegen vor. Die 50 zusätzlichen Testkonten und die Lastgrenzen sind Arbeitsannahmen.

## Neubewertung

Nach dem Lauf die Zahlen aus dem [Protokoll](Testprotokoll.csv) aktualisieren, pro Risiko tatsächliche Ergebnisse, Fehler-IDs und [Belege](Nachweise/README.md) eintragen. Offene kritische Fehler oder ungeprüfte Kernrisiken verhindern die Freigabe. Auflagen brauchen eine verantwortliche Person, eine überprüfbare Massnahme und einen Termin.
