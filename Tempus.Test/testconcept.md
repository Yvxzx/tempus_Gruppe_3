# Testkonzept Zeiterfassungssystem
 
## 1 Auftrag, Testobjekt, Abgrenzung
 
Dieser Test liefert der Geschäftsleitung die Grundlage für den Entscheid, ob das Zeiterfassungssystem eingeführt werden kann. Testende und Abgabe sind spätestens am 20.12.2026.
 
- **Testobjekt:** Zeiterfassungssystem einer Engineering-Firma mit rund 50 Mitarbeitenden (50 Konten, Anhang A). Version und Build werden beim ersten Testlauf festgehalten.
- **Testgrundlage:** Aufgabenstellung, Aussagen aus dem ersten Auftraggebergespräch, vorhandene Dokumentation, Kontenliste der tatsächlichen Gruppen-Umgebung (Anhang A). Wo diese fehlt, gelten die Annahmen aus Abschnitt 8.
- **Teststufe:** unabhängiger System- und Abnahmetest in der tatsächlichen Gruppen-Umgebung (bereitgestellte Kopie des Produktivsystems), als Black-Box-Test über Oberfläche und Schnittstelle.
- **Nicht im Umfang:** Code-Review, Penetrationstest, Backup und Wiederherstellung, Datenmigration, Schnittstellen zu Lohnsystemen, rechtliche Beurteilung (Arbeitsgesetz, Datenschutz).
 
## 2 Erwartungen des Auftraggebers als prüfbare Kriterien
 
Die acht Aussagen sind in der Gesprächsform nicht testbar. Die folgenden Kriterien sind Vorschläge und müssen vom Auftraggeber bestätigt werden.
 
| Nr. | Aussage (sinngemäss) | Prüfbares Kriterium | Nachweis |
| --- | --- | --- | --- |
| E1 | Einfach und zuverlässig erfassen, auch daheim und unterwegs | 3 unbeteiligte Personen erfassen die erste Buchung ohne Hilfe in höchstens 2 Minuten. Jede Buchung bleibt in Büro, Homeoffice und mobil unverändert gespeichert. | ZE-01 bis ZE-06, BE-01 |
| E2 | Abrechnungen und Projektsummen stimmen | Abweichung 0 Minuten gegenüber den nachgerechneten Sollwerten, auch bei Teilzeit, Abwesenheit und Korrektur, und gegenüber der Nachrechnung echter Novemberdaten in der Stichprobe | AB-01 bis AB-06 |
| E3 | Kein unberechtigtes Einsehen oder Verändern | 100 % der unerlaubten Zugriffe werden serverseitig abgewiesen, ohne Datenpreisgabe und ohne Änderung. Die Konten im System entsprechen der Kontenliste. | KO-01, RR-01 bis RR-08 |
| E4 | Fehleingaben verständlich melden, nichts verlieren | Meldung nennt Feld, Ursache und Korrekturmöglichkeit. Gespeicherte Daten sind vorher und nachher identisch. | FE-01 bis FE-03 |
| E5 | Gleichzeitig ausreichend schnell und stabil | Antwortzeit- und Stabilitätsgrenzen aus Abschnitt 4 sind eingehalten | LA-01 bis LA-03 |
| E6 | Zuerst die betriebs- und abrechnungskritischen Abläufe | Reihenfolge folgt der Risikobewertung in Abschnitt 3 | Testprotokoll |
| E7 | Fehler nachvollziehbar, Kritisches früh melden | Jeder Fehler ist mit der Vorlage aus Abschnitt 7 reproduzierbar. Kritische Fehler werden innert 4 Arbeitsstunden gemeldet. | Fehlerliste |
| E8 | Klare Empfehlung mit Fehlern, Restrisiken, Testlücken | Empfehlung nach den Entscheidregeln in Abschnitt 7 | Schlussbericht |
 
## 3 Risiken, Prioritäten, Testtiefe
 
Falsche Abrechnungen haben das höchste Risiko, weil sie Lohn und Kundenrechnungen treffen und lange unbemerkt bleiben können. Bewertung: Eintrittswahrscheinlichkeit (W) und Auswirkung (A) je 1 bis 3, Risikowert = W × A.
 
| Risiko | Mögliche Folgen | W | A | Wert | Reihenfolge | Testtiefe |
| --- | --- | --- | --- | --- | --- | --- |
| R1 Abrechnung falsch | Falsche Salden und Löhne, falsche Kundenrechnungen, Nacharbeit im Personalbüro | 3 | 3 | 9 | 2 | Hoch: nachgerechnete Sollwerte, Grenzfälle, Korrekturen, Stichprobe echter Novemberdaten |
| R2 Erfassung fällt aus oder verliert Daten | Alle Mitarbeitenden blockiert, Stunden gehen verloren oder werden aus dem Gedächtnis nachgetragen | 2 | 3 | 6 | 1 | Hoch: alle Nutzungssituationen, Persistenz, Abbruch |
| R3 Unberechtigter Zugriff | Personaldaten offengelegt, Stunden manipuliert, Vertrauens- und Rechtsfolgen | 2 | 3 | 6 | 3 | Hoch: vollständige Rollenmatrix (Abschnitt 5), auch an der Oberfläche vorbei, namensgleiche Konten |
| R4 Fehleingaben | Falsche oder zerstörte Datensätze, Folgefehler in R1 | 3 | 2 | 6 | 4 | Mittel: Äquivalenzklassen und Grenzwerte |
| R5 Langsam oder instabil bei Parallelbetrieb | Staus am Monatsende, Doppelbuchungen, Abbrüche | 2 | 2 | 4 | 6 | Mittel: Normallast, Spitze, Dauerlauf |
| R6 Umständliche Bedienung | Späte oder ungenaue Erfassung, Supportaufwand | 2 | 1 | 2 | 5 | Tief: kurzer Test mit 3 Personen |
 
Die Erfassung (R2) wird trotz tieferem Wert zuerst geprüft: Ohne gespeicherte Buchungen lässt sich die Abrechnung nicht testen. Danach folgen die Risiken nach Wert, bei Gleichstand R3 vor R4 wegen der schwereren Folge. Ausnahme: Die Lasttests (R5) laufen zuletzt, weil sie die Umgebung belasten und eine Freigabe des Betreibers brauchen. Der kurze Bedienbarkeitstest (R6) läuft deshalb vor ihnen.
 
## 4 Testziele, Methoden, Werkzeuge
 
Automatisiert wird, was exakt vergleichbar ist und nach Korrekturen wiederholt werden muss. Manuell wird geprüft, was menschliches Urteil oder ein echtes Gerät braucht.
 
| Risiko | Testziel | Methode | Überprüfbares Soll | Ausführung und Begründung |
| --- | --- | --- | --- | --- |
| R1 | Nachweisen, dass Summen und Salden korrekt berechnet werden | Vergleich mit unabhängig berechneten Sollwerten, Grenzwertanalyse, Nachrechnung einer Stichprobe echter Novemberdaten | 0 Minuten Abweichung | Playwright und Export-Skript: wiederholbar, exakter Vergleich |
| R2 | Nachweisen, dass erfasst, geändert und dauerhaft gespeichert wird | Anwendungsfalltest, Persistenz- und Abbruchtest | Daten nach Neuanmeldung und Gerätewechsel identisch, kein Teil- oder Doppeleintrag | Büro-Ablauf mit Playwright, Homeoffice und mobil manuell auf echten Geräten |
| R3 | Nachweisen, dass jede Rolle nur Berechtigtes lesen und ändern kann | Rollen-Rechte-Matrix mit Positiv- und Negativfällen, Kontenabgleich | Unerlaubt: HTTP 401, 403 oder 404, keine fremden Daten, keine Änderung | API-Skript: viele Kombinationen, Oberfläche allein beweist keinen Schutz |
| R4 | Nachweisen, dass ungültige Eingaben abgewiesen werden und Bestand erhalten bleibt | Äquivalenzklassen, Grenzwerte, Vorher-Nachher-Vergleich | Abweisung mit verständlicher Meldung, Bestand unverändert | Wertelisten automatisiert, Verständlichkeit manuell |
| R5 | Nachweisen, dass Parallelbetrieb schnell und stabil bleibt | Last-, Spitzen- und Dauertest | Siehe Tabelle unten | k6: Grenzwerte als Abbruchbedingung im Skript, versionierbar |
| R6 | Prüfen, ob die Erfassung ohne Schulung gelingt | Beobachteter Nutzertest | Erste Buchung ohne Hilfe in höchstens 2 Minuten, 3 von 3 Personen | Manuell |
 
### Kriterien für Antwortzeit und Stabilität
 
Annahme: Im Alltag arbeiten 20 Personen gleichzeitig, am Monatsende höchstens alle 50. Jeder virtuelle Benutzer meldet sich an, lädt die Wochenansicht, erfasst und ändert eine Buchung. Projektleitung und Personalbüro rufen zusätzlich Projektsumme und Monatsabrechnung ab. Zwischen den Aktionen liegen 10 bis 30 Sekunden. Die Konten der virtuellen Benutzer stehen in Abschnitt 6.
 
| Lauf | Last und Dauer | p95 Laden und Speichern | p95 Monatsabrechnung | Stabilität |
| --- | --- | --- | --- | --- |
| LA-01 Normal | 20 Benutzer, 2 min Anlauf, 15 min | ≤ 2 s | ≤ 5 s | 0 Serverfehler, 0 Abbrüche |
| LA-02 Spitze | 50 Benutzer, 5 min | ≤ 4 s | ≤ 10 s | Fehlerquote ≤ 1 %, jeder Fehler wird gemeldet |
| LA-03 Dauer | 20 Benutzer, 60 min | ≤ 2 s | ≤ 5 s | 0 Serverfehler, kein Anstieg des p95 um mehr als 20 % |
 
Für alle Läufe gilt: 0 verlorene und 0 doppelte Buchungen. Nach jedem Lauf wird die Zahl der bestätigten Speicherungen mit den gespeicherten Datensätzen verglichen. Eine Anfrage über 30 Sekunden zählt als Abbruch.
 
Playwright, k6 und die API-Prüfungen setzen eine Web-Anwendung mit HTTP-Schnittstelle voraus (Annahme A1).
 
## 5 Tatsächliche Gruppen-Umgebung, Konten, Rollenrechte und Testdaten mit Sollwerten
 
Alle Abrechnungstests rechnen mit November 2026: 21 Arbeitstage, 100 % entsprechen 8:24 pro Tag (42-Stunden-Woche). Die tatsächliche Gruppen-Umgebung ist eine Kopie des Produktivsystems mit Daten bis und mit November. Sie enthält 50 Konten (Anhang A). Davon sind 15 als Testkonten freigegeben (Tabelle unten). Nur diese 15 Konten und die Testprojekte dürfen verändert werden. Die übrigen 35 Konten werden ausschliesslich gelesen.
 
**Umgebung:** tatsächliche Gruppen-Umgebung (Kopie des Produktivsystems mit Daten bis und mit November und allen 50 Konten), Windows-Notebook mit aktuellem Chrome und Edge, je ein iPhone und ein Android-Gerät. Version, Build, Browser, Geräte, Netz und Konfiguration werden je Testlauf protokolliert.
 
**Konten in Protokoll und Fehlermeldungen:** Es wird immer der Login genannt, nie der Anzeigename. Zwei Anzeigenamen kommen je zweimal vor (Martina Müller, Stefan Meier).
 
### Testkonten
 
| Login | Rolle und Pensum | Projekt | Sollrechte |
| --- | --- | --- | --- |
| `nora.keller` | Mitarbeit, 100 % | P-ALPHA | Eigene Zeiten lesen und ändern |
| `aylin.yilmaz` | Mitarbeit, 80 %, Mo–Do | P-ALPHA, P-BETA | Eigene Zeiten lesen und ändern |
| `luca.meier` | Mitarbeit, 60 %, Mo–Mi | P-BETA | Eigene Zeiten lesen und ändern |
| `chiara.bernasconi` | Mitarbeit, 100 %, ab 16.11. 60 % (Mo–Mi) | P-GAMMA | Eigene Zeiten lesen und ändern |
| `dario.huber` | Mitarbeit, 100 %, nur für Erfassungs- und Fehlertests | P-GAMMA | Eigene Zeiten lesen und ändern |
| `samira.frei` | Projektleitung, 100 % | leitet P-ALPHA | Stunden des eigenen Projekts lesen, nicht ändern |
| `mara.vogel` | Projektleitung, 100 % | leitet P-BETA | Stunden des eigenen Projekts lesen, nicht ändern |
| `rafael.costa` | Projektleitung, 90 % | leitet P-GAMMA | Stunden des eigenen Projekts lesen, nicht ändern |
| `jonas.baumann` | Entwicklungsleitung, 100 % | alle | Gesamtübersicht lesen, keine Personaldaten ändern |
| `elena.rossi` | HR, 80 % | alle | Abrechnungen, Salden, Abwesenheiten, Korrekturen |
| `martina.mueller` | HR, 100 %, namensgleich mit `martina.mueller2` | alle | Abrechnungen, Salden, Abwesenheiten, Korrekturen |
| `martina.mueller2` | Mitarbeit, 80 %, namensgleich mit `martina.mueller` | P-GAMMA | Eigene Zeiten lesen und ändern |
| `stefan.meier` | Mitarbeit, 100 %, namensgleich mit `stefan.meier2` | P-GAMMA | Eigene Zeiten lesen und ändern |
| `stefan.meier2` | Mitarbeit, 70 %, namensgleich mit `stefan.meier` | P-GAMMA | Eigene Zeiten lesen und ändern |
| `andrea.schmid` | Administration, 100 % | – | Stammdaten verwalten, keine fremden Zeiten und Abrechnungen (Annahme zu F7) |
 
Die Projekte P-ALPHA, P-BETA und P-GAMMA sowie die Arbeitstage (Mo–Do, Mo–Mi), die Projektzuordnungen und der Pensumwechsel von `chiara.bernasconi` werden in der Kopie für die Testkonten hinterlegt (Annahmen A2 und A5).
 
### Rollenmatrix (Sollrechte je Rolle)
 
Alles, was die Matrix nicht erlaubt, muss abgewiesen werden. Mit * markierte Einträge sind Annahmen zu F7 und müssen vom Auftraggeber bestätigt werden.
 
| Rolle | Eigene Zeiten | Fremde Zeiten lesen | Fremde Zeiten ändern | Projektsummen | Abrechnungen und Salden | Pensen, Konten, Projekte |
| --- | --- | --- | --- | --- | --- | --- |
| Mitarbeit | lesen, ändern | – | – | – | eigene lesen* | – |
| Projektleitung | lesen, ändern* | – | – | eigenes Projekt lesen | eigene lesen* | – |
| Entwicklungsleitung | lesen, ändern* | Gesamtübersicht | – | alle lesen | eigene lesen* | – |
| HR | lesen, ändern* | alle (Abrechnungen, Salden, Abwesenheiten) | Korrekturen, Abwesenheiten | alle lesen | alle lesen | Pensen ändern* |
| Administration | lesen, ändern* | –* | – | –* | eigene lesen* | Konten, Projekte, Pensen verwalten* |
 
### Ausgangsbuchungen
 
**November:**
 
- **`nora.keller`:** 21 Tage zu 8:24 auf P-ALPHA = 176:24.
- **`aylin.yilmaz`:** Ferien am 10. und 11.11. An den übrigen 15 Arbeitstagen 5:00 P-ALPHA und 3:24 P-BETA, am 19.11. aber 6:00 P-ALPHA (P-BETA unverändert 3:24). Gleitzeitsaldo per 31.10.: +5:00.
- **`luca.meier`:** 13 Tage (Mo–Mi) zu 8:24 auf P-BETA = 109:12.
 
**Dezember (für RR-08):** am 7.12. auf P-GAMMA `stefan.meier` 3:00, `stefan.meier2` 5:00, `martina.mueller2` 2:00. `martina.mueller` hat keine Buchung.
 
### Sollwerte
 
| Grösse | Ausgang | Nach Korrektur 19.11. (P-ALPHA 6:00 → 4:00) |
| --- | --- | --- |
| `aylin.yilmaz` Stunden P-ALPHA | 76:00 | 74:00 |
| `aylin.yilmaz` Stunden P-BETA | 51:00 | 51:00 |
| `aylin.yilmaz` gearbeitet | 127:00 | 125:00 |
| `aylin.yilmaz` Ferien (2 × 8:24) | 16:48 | 16:48 |
| `aylin.yilmaz` Monatstotal | 143:48 | 141:48 |
| `aylin.yilmaz` Sollzeit (17 × 8:24) | 142:48 | 142:48 |
| `aylin.yilmaz` Monatssaldo | +1:00 | −1:00 |
| `aylin.yilmaz` Gleitzeitsaldo | +6:00 | +4:00 |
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
 
### Datenhaltung und Ausgangszustand
 
Die ursprünglichen Novemberdaten der 15 Testkonten werden vor der Befüllung vom Betreiber gesichert. Danach ersetzt ein freigegebenes Befüllungsskript oder ein Snapshot in der Kopie deren Buchungen durch die Ausgangsbuchungen und hinterlegt Arbeitstage, Projektzuordnungen und Pensumwechsel. Anschliessend wird ein lesender **Referenzexport** aller 50 Konten erstellt (Buchungen, Pensen, Salden, Rollen).
 
Daten der übrigen 35 Konten werden nicht verändert, zurückgesetzt oder gelöscht. Das Produktivsystem wird nicht berührt. Erfassungs- und Fehlertests erfolgen ausschliesslich mit `dario.huber`. Alle Ziele von Negativtests (fremde Buchungen, fremde Pensen) sind Testkonten.
 
## 6 Testfälle
 
Die 28 Testfälle laufen in der Reihenfolge der Tabellen. Jeder startet im Ausgangszustand aus Abschnitt 5. A = automatisiert, M = manuell.
 
### Kontenabgleich (Voraussetzung)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| KO-01 | A | Betreiber oder `elena.rossi` liefert die Kontenliste des Systems (Export oder Ansicht, nur lesen). Vergleich mit Anhang A | 50 Konten. Login, Anzeigename, Rolle und Pensum identisch. Sonderzeichen (z. B. Léa Morel, Ana Petrović, Tobias Fässler) korrekt dargestellt. Martina Müller und Stefan Meier kommen je zweimal vor und sind über Login oder Pensum unterscheidbar. Bei Abweichung wird Anhang A geklärt, bevor weitergetestet wird |
 
### Zeiterfassung (R2)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| ZE-01 | A | `dario.huber`, Büro-Netz: anmelden, 7.12. 08:00–12:00 auf P-GAMMA erfassen, speichern | Bestätigung, Eintrag mit 4:00 in der Liste |
| ZE-02 | A | `dario.huber`: Buchung aus ZE-01 auf 08:00–11:30 ändern, speichern | Ein Eintrag mit 3:30, Tagessumme 3:30 |
| ZE-03 | M | `dario.huber`, Homeoffice (privates Netz, VPN falls vorgesehen): 8.12. erfassen und ändern | Wie ZE-01 und ZE-02 |
| ZE-04 | M | `dario.huber`, iPhone und Android über Mobilfunk: je eine Buchung erfassen und ändern, hoch und quer | Alle Felder und Knöpfe bedienbar, Eintrag korrekt |
| ZE-05 | M | `dario.huber`, mobil: Flugmodus ein, speichern, Flugmodus aus, erneut speichern | Verständliche Meldung, Eingaben bleiben, danach genau ein Eintrag |
| ZE-06 | M | `dario.huber`: abmelden, Browser schliessen, auf anderem Gerät anmelden, Buchungen aus ZE-01 bis ZE-05 vergleichen | Alle Werte identisch vorhanden |
 
### Abrechnung (R1)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| AB-01 | A | `elena.rossi`: Monatsabrechnung November für `aylin.yilmaz` erzeugen | Ferien 16:48, gearbeitet 127:00, Total 143:48, Sollzeit 142:48, Monatssaldo +1:00, Gleitzeitsaldo +6:00 |
| AB-02 | A | `samira.frei` und `elena.rossi`: Summen lesen. `elena.rossi` korrigiert bei `aylin.yilmaz` den 19.11. auf 4:00 (P-ALPHA). Summen neu lesen. `mara.vogel` liest P-BETA | Werte aus Spalte «Nach Korrektur»: `samira.frei` sieht 250:24, Monatssaldo −1:00, Gleitzeitsaldo +4:00. `mara.vogel` sieht P-BETA unverändert 160:12 |
| AB-03 | A | `elena.rossi`: Saldo `luca.meier` lesen. `luca.meier` bucht Do 5.11. 4:00. Saldo neu lesen. `luca.meier` löscht die Buchung. Saldo erneut lesen | Vorher Monatssaldo 0:00 (Soll 109:12), mit Buchung +4:00, nach dem Löschen wieder 0:00 |
| AB-04 | A | `elena.rossi`: Sollzeit November für `chiara.bernasconi` lesen | 142:48 (10 + 7 Tage zu 8:24) |
| AB-05 | M | `dario.huber`: Buchungen 22:00–02:00, 30.11./1.12. und 25.10. 01:00–04:00 | Dauer 4:00, 4:00 und 4:00. Zuordnung zu Tag und Monat gemäss Regel F5 |
| AB-06 | A | `elena.rossi`: Monatsabrechnung November für sieben Stichprobenkonten erzeugen (`olivia.zeller` 50 %, `ana.petrovic` 60 %, `selina.buechel` 70 %, `matteo.deluca` 80 %, `lea.morel` 90 %, `simon.rueegg` 90 %, `silvan.brunner` 100 %). Gearbeitete Zeit und Projektsummen der betroffenen Projekte aus dem Referenzexport unabhängig nachrechnen und vergleichen. Nur lesen | 0 Minuten Abweichung bei gearbeiteter Zeit und Projektsummen. Sollzeit und Saldo nur, soweit F2 bis F4 geklärt sind |
 
### Rollenrechte (R3)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| RR-01 | A | `nora.keller`, `aylin.yilmaz`, `luca.meier`, `chiara.bernasconi`, `dario.huber`: eigene Zeiten lesen und ändern | Erlaubt |
| RR-02 | A | `samira.frei` (P-ALPHA), `mara.vogel` (P-BETA), `rafael.costa` (P-GAMMA): Stunden des eigenen Projekts lesen | Erlaubt, Werte vollständig |
| RR-03 | A | `jonas.baumann`: Gesamtübersicht. `elena.rossi` und `martina.mueller`: Abrechnung, Salden, Abwesenheiten | Erlaubt, Werte vollständig |
| RR-04 | A | `nora.keller` liest Daten von `aylin.yilmaz`. `samira.frei` liest P-BETA, `rafael.costa` liest P-ALPHA. Per Menü, direkter URL und API mit fremder ID | Abgewiesen, keine fremden Daten in der Antwort |
| RR-05 | A | `nora.keller` ändert und löscht Buchung von `aylin.yilmaz`. `samira.frei` und `jonas.baumann` ändern Pensum. `aylin.yilmaz` setzt eigene Rolle auf HR | Abgewiesen, Daten danach unverändert |
| RR-06 | A | Ohne Anmeldung und mit Sitzung nach Abmeldung API aufrufen | Abgewiesen mit 401 oder 403 |
| RR-07 | A | `andrea.schmid` (Administration): fremde Zeiten und Abrechnungen lesen, fremde Buchungen ändern (Menü, direkte URL, API). Danach eine erlaubte Stammdatenfunktion an einem eigens angelegten Testprojekt ausführen | Zeiten und Abrechnungen abgewiesen, Daten unverändert. Stammdatenfunktion gemäss Rollenmatrix. Das Soll beruht auf der Annahme zu F7, Abweichungen werden mit diesem Hinweis gemeldet |
| RR-08 | A | Namensgleiche Konten: `stefan.meier` liest und ändert Buchung von `stefan.meier2` (Menü, direkte URL, API mit fremder ID). `martina.mueller2` ruft HR-Funktionen von `martina.mueller` auf (Abrechnung fremder Konten, Korrektur). `elena.rossi` wählt für «Stefan Meier» und «Martina Müller» je beide Konten und liest die Tageswerte vom 7.12. | Zugriffe abgewiesen, Daten unverändert. Die Konten sind in der Auswahl unterscheidbar. Werte gehören zum gewählten Konto: `stefan.meier` 3:00, `stefan.meier2` 5:00, `martina.mueller2` 2:00, `martina.mueller` keine Buchung |
 
### Fehleingaben (R4)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| FE-01 | A + M | `dario.huber`: Bestand exportieren, jeden Fehlerwert aus Abschnitt 5 eingeben und speichern | Abgewiesen, Meldung nennt Feld, Ursache und Korrektur, kein Stacktrace |
| FE-02 | A | `dario.huber`: bestehende Buchung ungültig ändern (Ende vor Beginn), neu anmelden, mit Export vergleichen | Alle gespeicherten Werte und Summen identisch |
| FE-03 | M | `dario.huber`: Speichern doppelt klicken, dieselbe Buchung in zwei Fenstern ändern, Sonderzeichen speichern | Ein Eintrag. Konflikt wird gemeldet statt still überschrieben. Text unverändert angezeigt, kein Skript ausgeführt |
 
### Bedienbarkeit (R6)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| BE-01 | M | 3 unbeteiligte Personen, je eine mit `stefan.meier`, `stefan.meier2`, `martina.mueller2`: «Erfassen Sie am 9.12. 2 Stunden auf P-GAMMA», ohne Hilfe, Zeit stoppen | Alle 3 in höchstens 2 Minuten |
 
### Gleichzeitige Nutzung (R5)
 
| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| LA-01 | A | 20 virtuelle Benutzer: `silvan.brunner` bis `laura.fontana` (15 Mitarbeit-Konten), `samira.frei`, `mara.vogel`, `rafael.costa` (Projektleitung), `elena.rossi`, `martina.mueller` (HR). Buchungen auf Projekt P-LAST, Ablauf aus Abschnitt 4 | Grenzwerte Normallauf |
| LA-02 | A | 50 virtuelle Benutzer: alle Konten aus Anhang A, gleicher Ablauf | Grenzwerte Spitzenlauf |
| LA-03 | A | Die 20 Benutzer aus LA-01, 60 Minuten | Grenzwerte Dauerlauf |
 
Die Lasttests laufen zuletzt, ausschliesslich auf dem Projekt P-LAST und nur nach ausdrücklicher Freigabe durch den Betreiber der tatsächlichen Gruppen-Umgebung. Da sie die Konten echter Mitarbeitender verwenden, braucht es zusätzlich eine Rückstellung per Snapshot nach jedem Lauf (F12). Ohne Freigabe oder ohne Rückstellung werden keine Lasttests durchgeführt, und der Bericht weist das als Lücke aus.
 
## 7 Durchführung, Fehlermanagement, Empfehlung
 
Bis zur Abgabe bleiben ab dem 11.12. neun Tage. Bei Zeitnot fallen zuerst BE-01 und LA-03 weg, und der Bericht weist das als Lücke aus.
 
| Zeitraum | Arbeit |
| --- | --- |
| 11.–13.12. | Offene Fragen stellen, Testkonten freigeben und befüllen, Referenzexport, KO-01, Skripte schreiben |
| 14.–15.12. | ZE, AB, RR |
| 16.12. | FE, BE |
| 17.12. | LA |
| 18.12. | Nachtest der Korrekturen und Regression (ZE-01, ZE-02, AB-01, AB-02, RR-04, RR-05) |
| 19.–20.12. | Schlussbericht und Abgabe |
 
**Start:** Tatsächliche Gruppen-Umgebung erreichbar, Version bekannt, die 15 Testkonten freigegeben und befüllt, Referenzexport erstellt, Kontenabgleich (KO-01) und Smoke-Test (ZE-01) bestanden.
 
**Abbruch:** Anmeldung oder Speichern fällt aus, oder Daten der 35 nicht freigegebenen Konten oder der Testkonten ausserhalb der Testfälle werden verändert. Der Stand wird protokolliert und gemeldet.
 
**Ende:** Alle Fälle von R1 bis R3 ausgeführt, jeder nicht ausgeführte Fall begründet. Der Kontrollexport der 35 nicht freigegebenen Konten (nach Rückstellung der Lasttests) stimmt mit dem Referenzexport überein.
 
### Fehlerklassen und Meldung
 
| Klasse | Beispiel | Meldung an das Entwicklungsteam |
| --- | --- | --- |
| Kritisch | Falsche Abrechnung, Datenverlust, unberechtigter Zugriff | Sofort, spätestens innert 4 Arbeitsstunden |
| Hoch | Kernablauf gestört, nur umständlich zu umgehen | Am selben Tag |
| Mittel | Einschränkung mit einfachem Umweg | Täglich gesammelt |
| Niedrig | Darstellung, Wortlaut | Im Schlussbericht |
 
Jede Fehlermeldung enthält: ID, Testfall, Version, Gerät und Browser, Rolle und Login, Ausgangsdaten, Schritte, Soll, Ist, Nachweis (Screenshot oder Log), Klasse, Status. Korrekturen werden mit demselben Fall in der neuen Version nachgetestet.
 
### Testprotokoll (je Ausführung eine Zeile)
 
| Testfall | Datum | Tester/in | Version | Ist-Ergebnis | Status | Nachweis / Fehler-ID |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |
 
Status: bestanden, fehlgeschlagen, blockiert oder nicht ausgeführt. Auch bestandene Fälle erhalten einen Nachweis.
 
### Entscheidregeln für die Einführung
 
| Empfehlung | Bedingung |
| --- | --- |
| Einführen | Keine offenen kritischen oder hohen Fehler, alle Fälle zu R1 bis R3 bestanden |
| Einführen mit Auflagen | Keine offenen kritischen Fehler. Hohe Fehler haben einen Umweg, Verantwortliche und Termin |
| Nicht einführen | Mindestens ein kritischer Fehler offen, oder R1 bis R3 nicht vollständig geprüft |
 
Der Schlussbericht zeigt je Risiko: geprüfte Fälle, Ergebnisse, offene Fehler, nicht Getestetes und Restrisiko.
 
### Ausführungshinweise
 
1. Stand der Skripte aus dem Projektordner beziehen. Adresse und Passwörter in einer lokalen Konfigurationsdatei setzen, nicht im Skript. Die Passwörter der Testkonten (für die Lasttests aller 50 Konten) stellt der Betreiber bereit.
2. Befüllung der Testkonten und Referenzexport prüfen und die November-Sollwerte kontrollieren (`nora.keller` 176:24, `aylin.yilmaz` 127:00, `luca.meier` 109:12). Daten der 35 nicht freigegebenen Konten dürfen dabei nicht verändert werden.
3. Automatisierte Fälle mit `npx playwright test` und `k6 run <skript>` starten, manuelle Fälle nach Abschnitt 6.
4. Ergebnisse, Berichte und Screenshots im Ordner des Testlaufs ablegen. Nachweise enthalten Personendaten der Kopie und bleiben im Projektordner.
 
## 8 Offene Fragen und Annahmen
 
Die Fragen F1 bis F4 und F7 verändern Sollwerte oder Sollrechte und sollten bis zum 14.12. beantwortet sein. F11 und F12 sind Voraussetzung für Befüllung und Lasttests.
 
| Nr. | Offene Frage an den Auftraggeber | Annahme bis zur Klärung |
| --- | --- | --- |
| F1 | Wie viele Stunden hat die 100-%-Woche? | 42 Stunden, 8:24 pro Tag |
| F2 | Wird Teilzeit nach festen Arbeitstagen oder anteilig über alle Tage gerechnet? | Feste Arbeitstage |
| F3 | Wie werden Ferien, Krankheit und Feiertage angerechnet? | Mit der Tagessollzeit des geplanten Arbeitstags |
| F4 | Wird gerundet, und wo werden Pausen abgezogen? | Keine Rundung, Pausen werden nicht gebucht |
| F5 | Zu welchem Tag zählt Arbeit über Mitternacht? | Zum Starttag |
| F6 | Wer darf nachträglich korrigieren, und bis wann? Gibt es einen Monatsabschluss? | Mitarbeitende und Personalbüro, kein Abschluss |
| F7 | Dürfen Projekt- und Entwicklungsleitung Zeiten ändern? Welche Rechte hat die Rolle Administration (`andrea.schmid`), und gibt es eine technische Admin-Rolle? | Projekt- und Entwicklungsleitung nur lesen. Administration verwaltet Konten, Projekte und Pensen und sieht keine fremden Zeiten und Abrechnungen (Rollenmatrix Abschnitt 5). Technische Admin-Rolle nicht im Test |
| F8 | Wie viele Personen arbeiten gleichzeitig, und welche Antwortzeit ist akzeptabel? | Werte aus Abschnitt 4 |
| F9 | Muss Erfassen ohne Netz möglich sein? | Nein, aber ohne Datenverlust melden |
| F10 | Soll das System Höchstarbeitszeit, Ruhezeiten und Pausenregeln prüfen? | Nein |
| F11 | Dürfen die 15 Testkonten in der Kopie verändert und ihre Novemberdaten durch die Ausgangsbuchungen ersetzt werden? Wer stellt die Passwörter bereit? | Ja, nur diese 15 Konten, nur in der Kopie. Passwörter durch den Betreiber |
| F12 | Dürfen die Lasttests mit den 50 vorhandenen Konten laufen, und stellt der Betreiber die Umgebung danach per Snapshot zurück? Oder legt er eigene Lastkonten an? | Die 50 vorhandenen Konten auf P-LAST mit Rückstellung per Snapshot. Ohne Rückstellung keine Lasttests |
 
Weitere Annahmen:
 
- **A1:** Web-Anwendung mit HTTP-Schnittstelle, die für Tests genutzt werden darf.
- **A2:** Das Team erhält Zugang zu den Testkonten für alle Rollen (Anhang A) und darf Arbeitstage, Pensumwechsel, Projekte und Projektzuordnungen für die Testkonten anlegen oder anlegen lassen.
- **A3:** Im November 2026 fällt am Firmenstandort kein Feiertag auf einen Arbeitstag.
- **A4:** Namensgleiche Konten (`martina.mueller` / `martina.mueller2`, `stefan.meier` / `stefan.meier2`) gehören je zu zwei Personen, weil die Pensen (100 % + 80 %, 100 % + 70 %) zusammen über 100 % ergeben. Massgebend ist der Login.
- **A5:** Das System kann einen Pensumwechsel per Stichtag (16.11.) abbilden. Andernfalls ist AB-04 blockiert und wird als Testlücke ausgewiesen.
 
## Kontenliste der Gruppen-Umgebung
 
| Anzeigename | Login | Rolle | Pensum | Verwendung |
| --- | --- | --- | ---: | --- |
| Nora Keller | `nora.keller` | Mitarbeit | 100 % | Testkonto, LA-02 |
| Luca Meier | `luca.meier` | Mitarbeit | 60 % | Testkonto, LA-02 |
| Samira Frei | `samira.frei` | Projektleitung | 100 % | Testkonto (P-ALPHA), LA-01 bis LA-03 |
| Andrea Schmid | `andrea.schmid` | Administration | 100 % | Testkonto, LA-02 |
| Elena Rossi | `elena.rossi` | HR | 80 % | Testkonto, LA-01 bis LA-03 |
| Mara Vogel | `mara.vogel` | Projektleitung | 100 % | Testkonto (P-BETA), LA-01 bis LA-03 |
| Jonas Baumann | `jonas.baumann` | Entwicklungsleitung | 100 % | Testkonto, LA-02 |
| Rafael Costa | `rafael.costa` | Projektleitung | 90 % | Testkonto (P-GAMMA), LA-01 bis LA-03 |
| Martina Müller | `martina.mueller` | HR | 100 % | Testkonto, namensgleich, LA-01 bis LA-03 |
| Martina Müller | `martina.mueller2` | Mitarbeit | 80 % | Testkonto, namensgleich, BE-01, LA-02 |
| Stefan Meier | `stefan.meier` | Mitarbeit | 100 % | Testkonto, namensgleich, BE-01, LA-02 |
| Stefan Meier | `stefan.meier2` | Mitarbeit | 70 % | Testkonto, namensgleich, BE-01, LA-02 |
| Chiara Bernasconi | `chiara.bernasconi` | Mitarbeit | 100 % | Testkonto (Pensumwechsel), LA-02 |
| Dario Huber | `dario.huber` | Mitarbeit | 100 % | Testkonto (Erfassung, Fehler), LA-02 |
| Aylin Yilmaz | `aylin.yilmaz` | Mitarbeit | 80 % | Testkonto, LA-02 |
| Silvan Brunner | `silvan.brunner` | Mitarbeit | 100 % | Stichprobe AB-06, LA-01 bis LA-03 |
| Léa Morel | `lea.morel` | Mitarbeit | 90 % | Stichprobe AB-06, LA-01 bis LA-03 |
| Noemi Gasser | `noemi.gasser` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| David Künzler | `david.kuenzler` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Valentina Bianchi | `valentina.bianchi` | Mitarbeit | 60 % | LA-01 bis LA-03 |
| Jan Widmer | `jan.widmer` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Miriam Graf | `miriam.graf` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Fabian Suter | `fabian.suter` | Mitarbeit | 80 % | LA-01 bis LA-03 |
| Sara Haddad | `sara.haddad` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Tim Albrecht | `tim.albrecht` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Olivia Zeller | `olivia.zeller` | Mitarbeit | 50 % | Stichprobe AB-06, LA-01 bis LA-03 |
| Pascal Lehmann | `pascal.lehmann` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Elif Demir | `elif.demir` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Simon Rüegg | `simon.rueegg` | Mitarbeit | 90 % | Stichprobe AB-06, LA-01 bis LA-03 |
| Laura Fontana | `laura.fontana` | Mitarbeit | 100 % | LA-01 bis LA-03 |
| Benjamin Ott | `benjamin.ott` | Mitarbeit | 100 % | LA-02 |
| Amélie Dubois | `amelie.dubois` | Mitarbeit | 80 % | LA-02 |
| Tobias Fässler | `tobias.faessler` | Mitarbeit | 100 % | LA-02 |
| Linda Ackermann | `linda.ackermann` | Mitarbeit | 100 % | LA-02 |
| Enzo Ricci | `enzo.ricci` | Mitarbeit | 60 % | LA-02 |
| Melanie Egger | `melanie.egger` | Mitarbeit | 100 % | LA-02 |
| Levin Ammann | `levin.ammann` | Mitarbeit | 100 % | LA-02 |
| Selina Büchel | `selina.buechel` | Mitarbeit | 70 % | Stichprobe AB-06, LA-02 |
| Adrian Moser | `adrian.moser` | Mitarbeit | 100 % | LA-02 |
| Nadine Wyss | `nadine.wyss` | Mitarbeit | 100 % | LA-02 |
| Matteo De Luca | `matteo.deluca` | Mitarbeit | 80 % | Stichprobe AB-06, LA-02 |
| Jasmin Hofer | `jasmin.hofer` | Mitarbeit | 100 % | LA-02 |
| Lukas Steiner | `lukas.steiner` | Mitarbeit | 100 % | LA-02 |
| Ana Petrović | `ana.petrovic` | Mitarbeit | 60 % | Stichprobe AB-06, LA-02 |
| Céline Favre | `celine.favre` | Mitarbeit | 100 % | LA-02 |
| Nico Wenger | `nico.wenger` | Mitarbeit | 100 % | LA-02 |
| Vanessa Roth | `vanessa.roth` | Mitarbeit | 100 % | LA-02 |
| Manuel Ziegler | `manuel.ziegler` | Mitarbeit | 100 % | LA-02 |
| Eva Hartmann | `eva.hartmann` | Mitarbeit | 100 % | LA-02 |
| Florian Bär | `florian.baer` | Mitarbeit | 100 % | LA-02 |
 
