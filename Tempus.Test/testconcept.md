# Testkonzept Zeiterfassungssystem Tempus

## 1 Auftrag, Testobjekt, Abgrenzung

Dieser Test liefert der Geschäftsleitung die Grundlage für den Entscheid, ob das Zeiterfassungssystem eingeführt werden kann. Testende und Abgabe sind spätestens am 20.12.2026.

- **Testobjekt:** Zeiterfassungssystem Tempus, Version 1.1.0 (Anleitung vom 26.11.2026), für eine Engineering-Firma mit rund 50 Mitarbeitenden (50 Konten). Der Build wird beim ersten Testlauf festgehalten.
- **Testgrundlage:** Aufgabenstellung, Aussagen aus dem ersten Auftraggebergespräch, Anleitung und README der Software, mitgelieferte Demodatenbank, Kontenliste (Anhang A, Abgleich offen, siehe F13). Wo Angaben fehlen, gelten die Annahmen aus Abschnitt 8.
- **Teststufe:** unabhängiger System- und Abnahmetest auf einer lokalen Instanz (Tempus 1.1.0 auf 127.0.0.1 mit lokaler Datenbank, Kopie der Demodatenbank), als Black-Box-Test über Oberfläche und Schnittstelle. Die vorhandenen Unit-Tests (MSTest, `Tempus.Core`) werden zusätzlich ausgeführt und als Nachweis abgelegt.
- **Nicht im Umfang:** Code-Review, Penetrationstest, Backup und Wiederherstellung, Datenmigration, Schnittstellen zu Lohnsystemen, rechtliche Beurteilung (Arbeitsgesetz, Datenschutz).

## 2 Erwartungen des Auftraggebers als prüfbare Kriterien

Die acht Aussagen sind in der Gesprächsform nicht testbar. Die folgenden Kriterien sind Vorschläge und müssen vom Auftraggeber bestätigt werden.

| Nr. | Aussage (sinngemäss) | Prüfbares Kriterium | Nachweis |
| --- | --- | --- | --- |
| E1 | Einfach und zuverlässig erfassen, auch daheim und unterwegs | 3 unbeteiligte Personen erfassen die erste Buchung ohne Hilfe in höchstens 2 Minuten. Jede Buchung bleibt im Büro-Netz, im Homeoffice-Netz und mobil unverändert gespeichert. | ZE-01 bis ZE-06, BE-01 |
| E2 | Abrechnungen und Projektsummen stimmen | Abweichung 0 Minuten gegenüber den nachgerechneten Sollwerten, auch bei Teilzeit, Abwesenheit und Korrektur, und gegenüber der Nachrechnung der Buchungen der Demodatenbank in der Stichprobe | AB-01 bis AB-07 |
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
| R1 Abrechnung falsch | Falsche Salden und Löhne, falsche Kundenrechnungen, Nacharbeit im Personalbüro | 3 | 3 | 9 | 2 | Hoch: nachgerechnete Sollwerte, Grenzfälle, Korrekturen, Monatsabschluss, Stichprobe aus der Demodatenbank |
| R2 Erfassung fällt aus oder verliert Daten | Alle Mitarbeitenden blockiert, Stunden gehen verloren oder werden aus dem Gedächtnis nachgetragen | 2 | 3 | 6 | 1 | Hoch: alle Nutzungssituationen, Persistenz, Abbruch |
| R3 Unberechtigter Zugriff | Personaldaten offengelegt, Stunden manipuliert, Vertrauens- und Rechtsfolgen | 2 | 3 | 6 | 3 | Hoch: vollständige Rollenmatrix (Abschnitt 5), auch an der Oberfläche vorbei, namensgleiche Konten |
| R4 Fehleingaben | Falsche oder zerstörte Datensätze, Folgefehler in R1 | 3 | 2 | 6 | 4 | Mittel: Äquivalenzklassen und Grenzwerte |
| R5 Langsam oder instabil bei Parallelbetrieb | Staus am Monatsende, Doppelbuchungen, Abbrüche | 2 | 2 | 4 | 6 | Mittel: Normallast, Spitze, Dauerlauf |
| R6 Umständliche Bedienung | Späte oder ungenaue Erfassung, Supportaufwand | 2 | 1 | 2 | 5 | Tief: kurzer Test mit 3 Personen |

Die Erfassung (R2) wird trotz tieferem Wert zuerst geprüft: Ohne gespeicherte Buchungen lässt sich die Abrechnung nicht testen. Danach folgen die Risiken nach Wert, bei Gleichstand R3 vor R4 wegen der schwereren Folge. Ausnahme: Die Lasttests (R5) laufen zuletzt, weil sie die Instanz stark belasten und danach ein Zurücksetzen der Datenbank brauchen. Der kurze Bedienbarkeitstest (R6) läuft deshalb vor ihnen.

## 4 Testziele, Methoden, Werkzeuge

Automatisiert wird, was exakt vergleichbar ist und nach Korrekturen wiederholt werden muss. Manuell wird geprüft, was menschliches Urteil oder ein echtes Gerät braucht.

**Werkzeuge:**

- **Unit-Tests:** vorhanden (MSTest, `Tempus.Core`), Ausführung mit `dotnet test` auf dem Testrechner.
- **API-Skripte:** zu schreiben, im Projektordner `Testskripte`. Sie decken Befüllung, Abrechnung, Rollenmatrix und Fehleingaben ab (HTTP gegen die lokale Instanz, Vorher-Nachher-Export).
- **Lastskript:** zu schreiben, k6 oder ein gleichwertiges Werkzeug mit Grenzwerten als Abbruchbedingung.
- **Playwright:** entfällt. Die Oberfläche wird manuell geprüft, weil die API-Skripte Lesen und Schreiben bereits exakt abdecken.

| Risiko | Testziel | Methode | Überprüfbares Soll | Ausführung und Begründung |
| --- | --- | --- | --- | --- |
| R1 | Nachweisen, dass Summen und Salden korrekt berechnet werden | Vergleich mit unabhängig berechneten Sollwerten, Grenzwertanalyse, Nachrechnung einer Stichprobe aus der Demodatenbank, Monatsabschluss | 0 Minuten Abweichung | Unit-Tests (Tageswerte) und API-Skript mit Export: wiederholbar, exakter Vergleich |
| R2 | Nachweisen, dass erfasst, geändert und dauerhaft gespeichert wird | Anwendungsfalltest, Persistenz- und Abbruchtest | Daten nach Neuanmeldung und Gerätewechsel identisch, kein Teil- oder Doppeleintrag | Büro-Ablauf per API-Skript, Homeoffice und mobil manuell auf echten Geräten (HTTPS-Freigabe nötig, Abschnitt 5) |
| R3 | Nachweisen, dass jede Rolle nur Berechtigtes lesen und ändern kann | Rollen-Rechte-Matrix mit Positiv- und Negativfällen, Kontenabgleich | Unerlaubt: abgewiesen (HTTP 400, 401, 403 oder 404 je nach Fall), keine fremden Daten, keine Änderung | API-Skript: viele Kombinationen, Oberfläche allein beweist keinen Schutz |
| R4 | Nachweisen, dass ungültige Eingaben abgewiesen werden und Bestand erhalten bleibt | Äquivalenzklassen, Grenzwerte, Vorher-Nachher-Vergleich | Abweisung mit verständlicher Meldung, Bestand unverändert | Wertelisten per API-Skript mit Export vorher und nachher, Verständlichkeit manuell |
| R5 | Nachweisen, dass Parallelbetrieb schnell und stabil bleibt | Last-, Spitzen- und Dauertest gegen die eigene lokale Instanz | Siehe Tabelle unten | Lastskript: Grenzwerte als Abbruchbedingung, versionierbar |
| R6 | Prüfen, ob die Erfassung ohne Schulung gelingt | Beobachteter Nutzertest | Erste Buchung ohne Hilfe in höchstens 2 Minuten, 3 von 3 Personen | Manuell |

### Kriterien für Antwortzeit und Stabilität

Annahme: Im Alltag arbeiten 20 Personen gleichzeitig, am Monatsende höchstens alle 50. Jeder virtuelle Benutzer meldet sich an, lädt die Wochenansicht, erfasst und ändert eine Buchung. Projektleitung und Personalbüro rufen zusätzlich Projektsumme und Monatsabrechnung ab. Zwischen den Aktionen liegen 10 bis 30 Sekunden. Die Konten der virtuellen Benutzer stehen in Abschnitt 6.

| Lauf | Last und Dauer | p95 Laden und Speichern | p95 Monatsabrechnung | Stabilität |
| --- | --- | --- | --- | --- |
| LA-01 Normal | 20 Benutzer, 2 min Anlauf, 15 min | ≤ 2 s | ≤ 5 s | 0 Serverfehler, 0 Abbrüche |
| LA-02 Spitze | 50 Benutzer, 5 min | ≤ 4 s | ≤ 10 s | Fehlerquote ≤ 1 %, jeder Fehler wird gemeldet |
| LA-03 Dauer | 20 Benutzer, 60 min | ≤ 2 s | ≤ 5 s | 0 Serverfehler, kein Anstieg des p95 um mehr als 20 % |

Für alle Läufe gilt: 0 verlorene und 0 doppelte Buchungen. Nach jedem Lauf wird die Zahl der bestätigten Speicherungen mit den gespeicherten Datensätzen verglichen. Eine Anfrage über 30 Sekunden zählt als Abbruch.

Die Last läuft gegen die lokale Instanz auf dem Testrechner. Die Werte gelten nur für diesen Rechner und sind nicht auf einen Produktivserver übertragbar. Prozessor, Arbeitsspeicher und Datenträger werden je Lauf protokolliert, und der Bericht weist das als Restrisiko aus.

Die API-Skripte und das Lastskript setzen eine Web-Anwendung mit HTTP-Schnittstelle voraus (Annahme A1).

## 5 Umgebung, Konten, Rollenrechte und Testdaten mit Sollwerten

Alle Abrechnungstests rechnen mit November 2026: 21 Arbeitstage. 100 % entsprechen einer 40-Stunden-Woche, also 8:00 pro Arbeitstag. Die Sollzeit ist Pensum-Arbeitstage mal 8:00, ein Teilzeitpensum verteilt sich auf feste Arbeitstage (F2).

**Umgebung:** Tempus 1.1.0 läuft lokal auf dem Testrechner (Windows-Notebook mit aktuellem Chrome und Edge), erreichbar auf 127.0.0.1, mit einer lokalen Datenbank. Ausgangspunkt ist eine Kopie der mitgelieferten Demodatenbank `Demodaten/tempus.sqlite3`. Es gibt keinen Betreiber, keine Freigabe durch Dritte und keinen Snapshot. Das Produktivsystem wird nicht berührt, und alle Konten dürfen in der lokalen Kopie verändert werden. Version, Build, Browser, Geräte, Netz und Konfiguration werden je Testlauf protokolliert.

**HTTPS-Freigabe für Homeoffice und mobil:** Standardmässig ist die App nur lokal erreichbar. Für ZE-03 bis ZE-06 wird sie für Geräte im Netz freigegeben: Start mit `--FreigabeIP`, HTTPS mit PFX-Zertifikat, und für die verwendeten Konten gilt ein persönliches Passwort statt des Demopassworts. Mobilfunk setzt voraus, dass die freigegebene Adresse von aussen erreichbar ist. Sonst läuft ZE-04 im selben WLAN, und der Bericht weist das als Einschränkung aus.

**Zurücksetzen der Datenbank (vor jedem Fall mit Ausgangszustand, nach jedem Lastlauf):**

1. App beenden.
2. Ordner `Daten` umbenennen, z. B. in `Daten_alt_<Datum>`.
3. Neuen Ordner `Daten` anlegen und `Demodaten/tempus.sqlite3` hineinkopieren.
4. App mit `--DataDir` auf diesen Ordner starten.
5. Befüllungsskript ausführen (siehe Datenhaltung).

**Konten in Protokoll und Fehlermeldungen:** Es wird immer der Login genannt, nie der Anzeigename. Zwei Anzeigenamen kommen je zweimal vor (Martina Müller, Stefan Meier).

**Konten und Logins (offen, F13):** Die Tabellen unten verwenden die Logins aus Anhang A. README und Demodatenbank der Software kennen andere Logins: `nora`, `luca`, `samira`, `mara`, `jonas`, `hr`, `admin` und `team01` bis `team43`. Für `aylin.yilmaz`, `chiara.bernasconi`, `dario.huber`, `rafael.costa`, `elena.rossi`, `martina.mueller`, `stefan.meier`, `andrea.schmid` und die weiteren Konten gibt es dort keine Entsprechung. Vor dem ersten Lauf wird entschieden, ob die Konten in der Kopie nach Anhang A angelegt oder die Testfälle auf die Logins der Demodatenbank abgebildet werden. KO-01 dokumentiert das Ergebnis.

### Testkonten

| Login | Rolle und Pensum | Projekt | Sollrechte |
| --- | --- | --- | --- |
| `nora.keller` | Mitarbeit, 100 % | P-ALPHA | Eigene Zeiten lesen und ändern |
| `aylin.yilmaz` | Mitarbeit, 80 %, Mo–Do | P-ALPHA, P-BETA | Eigene Zeiten lesen und ändern |
| `luca.meier` | Mitarbeit, 60 %, Mo, Di, Do | P-BETA | Eigene Zeiten lesen und ändern |
| `chiara.bernasconi` | Mitarbeit, 100 %, ab 16.11. 60 % (Mo–Mi) | P-GAMMA | Eigene Zeiten lesen und ändern |
| `dario.huber` | Mitarbeit, 100 %, nur für Erfassungs- und Fehlertests | P-GAMMA | Eigene Zeiten lesen und ändern |
| `samira.frei` | Projektleitung, 100 % | leitet P-ALPHA | Stunden des eigenen Projekts lesen, nicht ändern |
| `mara.vogel` | Projektleitung, 100 % | leitet P-BETA | Stunden des eigenen Projekts lesen, nicht ändern |
| `rafael.costa` | Projektleitung, 90 % | leitet P-GAMMA | Stunden des eigenen Projekts lesen, nicht ändern |
| `jonas.baumann` | Entwicklungsleitung, 100 % | alle | Gesamtübersicht lesen, keine Personaldaten ändern |
| `elena.rossi` | HR, 80 % | alle | Journale, Abwesenheiten und Lohnblätter lesen, Ferien bewilligen. Keine fremden Buchungen ändern |
| `martina.mueller` | HR, 100 %, namensgleich mit `martina.mueller2` | alle | wie `elena.rossi` |
| `martina.mueller2` | Mitarbeit, 80 %, namensgleich mit `martina.mueller` | P-GAMMA | Eigene Zeiten lesen und ändern |
| `stefan.meier` | Mitarbeit, 100 %, namensgleich mit `stefan.meier2` | P-GAMMA | Eigene Zeiten lesen und ändern |
| `stefan.meier2` | Mitarbeit, 70 %, namensgleich mit `stefan.meier` | P-GAMMA | Eigene Zeiten lesen und ändern |
| `andrea.schmid` | Administration, 100 % | alle Projekte | Wie HR auf fremde Journale, Abwesenheiten und Lohnblätter, dazu alle Projekte und Kontenverwaltung. Keine fremden Buchungen ändern |

Die Projekte P-ALPHA, P-BETA und P-GAMMA sowie die Arbeitstage (Mo–Do, Mo/Di/Do), die Projektzuordnungen und der Pensumwechsel von `chiara.bernasconi` werden in der Kopie für die Testkonten hinterlegt (Annahmen A2 und A5).

### Rollenmatrix (Sollrechte je Rolle)

Alles, was die Matrix nicht erlaubt, muss abgewiesen werden. Buchungen kann nur die Person selbst anlegen, ändern und löschen, keine andere Rolle. Mit * markierte Einträge sind Annahmen und müssen vom Auftraggeber bestätigt werden.

| Rolle | Eigene Zeiten | Fremde Zeiten lesen | Fremde Buchungen ändern | Projektsummen | Abrechnungen und Salden | Pensen, Konten, Projekte |
| --- | --- | --- | --- | --- | --- | --- |
| Mitarbeit | lesen, ändern | – | – | – | eigene lesen* | – |
| Projektleitung | lesen, ändern | – | – | eigenes Projekt lesen | eigene lesen* | – |
| Entwicklungsleitung | lesen, ändern | Gesamtübersicht* | – | alle lesen | eigene lesen* | – |
| HR | lesen, ändern | alle (Journale, Abwesenheiten, Lohnblätter) | – (Ferien bewilligen) | alle lesen | alle lesen | Pensen ändern* |
| Administration | lesen, ändern | alle (Journale, Abwesenheiten, Lohnblätter), gleich wie HR | – (Ferien bewilligen) | alle Projekte | alle lesen | Konten und alle Projekte verwalten, Pensen* |

### Ausgangsbuchungen

**November** (Voraussetzung: November ist nicht abgeschlossen):

- **`nora.keller`:** 21 Tage zu 8:00 auf P-ALPHA = 168:00.
- **`aylin.yilmaz`:** Ferien am 10. und 11.11. (Antrag durch `aylin.yilmaz`, Bewilligung durch HR). An den übrigen 15 Arbeitstagen 5:00 P-ALPHA und 3:00 P-BETA, am 19.11. aber 6:00 P-ALPHA (P-BETA unverändert 3:00). Gleitzeitsaldo per 31.10.: +5:00.
- **`luca.meier`:** 13 Arbeitstage (Mo, Di, Do) zu 8:00 auf P-BETA = 104:00.

**Dezember (für RR-08):** am 7.12. auf P-GAMMA `stefan.meier` 3:00, `stefan.meier2` 5:00, `martina.mueller2` 2:00. `martina.mueller` hat keine Buchung.

### Sollwerte

| Grösse | Ausgang | Nach Korrektur 19.11. (P-ALPHA 6:00 → 4:00) |
| --- | --- | --- |
| `aylin.yilmaz` Stunden P-ALPHA (14 × 5:00 + 6:00) | 76:00 | 74:00 |
| `aylin.yilmaz` Stunden P-BETA (15 × 3:00) | 45:00 | 45:00 |
| `aylin.yilmaz` gearbeitet | 121:00 | 119:00 |
| `aylin.yilmaz` Ferien (2 × 8:00) | 16:00 | 16:00 |
| `aylin.yilmaz` Monatstotal | 137:00 | 135:00 |
| `aylin.yilmaz` Sollzeit (17 × 8:00) | 136:00 | 136:00 |
| `aylin.yilmaz` Monatssaldo | +1:00 | −1:00 |
| `aylin.yilmaz` Gleitzeitsaldo | +6:00 | +4:00 |
| Projektsumme P-ALPHA (168:00 + `aylin.yilmaz`) | 244:00 | 242:00 |
| Projektsumme P-BETA (`aylin.yilmaz` + 104:00) | 149:00 | 149:00 |
| Total P-ALPHA und P-BETA | 393:00 | 391:00 |

Die Projektsummen gelten nur, wenn auf den Testprojekten ausser diesen Buchungen nichts liegt.

### Grenz- und Fehlerwerte

| Klasse | Werte |
| --- | --- |
| Normalfall | 08:00–12:00, 12:30–16:30 (Pause nicht gebucht), Pausenbuchung gemäss Anleitung |
| Grenzfall | 1 Minute; 24:00 an einem Tag; Buchung über Mitternacht, aufgeteilt auf zwei Tage (22:00 bis Tagesende, 00:00–02:00); 30.11. auf 1.12.; Zeitumstellung 25.10.2026, 01:00–04:00 (real 4 h, die App kennt die Zeitumstellung nicht); Kommentar mit maximaler Länge |
| Fehlerfall | Ende vor Beginn; Dauer 0 oder −1; 24:01; Text «abc»; leeres Projekt; 31.11.; überlappende Buchung; 22:00–02:00 als eine Buchung; Buchung in der Zukunft; Buchung in einem abgeschlossenen Monat; ungültige Pause; Kommentar Maximallänge + 1 |
| Sonderzeichen | «Müller-Žić», `<script>alert(1)</script>`, `' OR '1'='1` |

### Datenhaltung und Ausgangszustand

Die Instanz startet mit der frisch kopierten Demodatenbank (Zurücksetzen, siehe oben). Ein Befüllungsskript legt über die Schnittstelle die Ausgangsbuchungen, Arbeitstage, Projektzuordnungen und den Pensumwechsel an. Da nur die Person selbst Buchungen anlegen kann, meldet sich das Skript je Konto selbst an. Ferien laufen über Antrag der Person und Bewilligung durch HR. Ob die Demodatenbank die Ausgangsbuchungen schon enthält, wird beim ersten Lauf geprüft. Anschliessend wird ein lesender **Referenzexport** aller 50 Konten erstellt (Buchungen, Pensen, Salden, Rollen).

Erfassungs- und Fehlertests erfolgen ausschliesslich mit `dario.huber`. Alle Ziele von Negativtests (fremde Buchungen, fremde Pensen) sind Testkonten. Nach jedem Fall, der den Ausgangszustand verändert, wird zurückgesetzt.

## 6 Testfälle

Die 29 Testfälle laufen in der Reihenfolge der Tabellen. Jeder startet im Ausgangszustand aus Abschnitt 5. A = automatisiert (Skript oder Unit-Test), M = manuell.

### Kontenabgleich (Voraussetzung)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| KO-01 | A | Kontenliste der Instanz lesen (Kontenansicht der Rolle Administration oder lesender Export aus der Datenbank). Vergleich mit Anhang A | 50 Konten. Login, Anzeigename, Rolle und Pensum identisch. Sonderzeichen (z. B. Léa Morel, Ana Petrović, Tobias Fässler) korrekt dargestellt. Martina Müller und Stefan Meier kommen je zweimal vor und sind über Login oder Pensum unterscheidbar. Bei Abweichung wird die Kontenabbildung geklärt (F13), bevor weitergetestet wird |

### Zeiterfassung (R2)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| ZE-01 | A | `dario.huber`, lokal: anmelden, 7.12. 08:00–12:00 auf P-GAMMA erfassen, speichern | Bestätigung, Eintrag mit 4:00 in der Liste |
| ZE-02 | A | `dario.huber`: Buchung aus ZE-01 auf 08:00–11:30 ändern, speichern | Ein Eintrag mit 3:30, Tagessumme 3:30 |
| ZE-03 | M | `dario.huber`, anderes Gerät im Netz über die HTTPS-Freigabe (Abschnitt 5, privates Netz, VPN falls vorgesehen): 8.12. erfassen und ändern | Wie ZE-01 und ZE-02 |
| ZE-04 | M | `dario.huber`, iPhone und Android über die HTTPS-Freigabe (Mobilfunk, wenn von aussen erreichbar, sonst WLAN): je eine Buchung erfassen und ändern, hoch und quer | Alle Felder und Knöpfe bedienbar, Eintrag korrekt |
| ZE-05 | M | `dario.huber`, mobil: Flugmodus ein, speichern, Flugmodus aus, erneut speichern | Verständliche Meldung, Eingaben bleiben, danach genau ein Eintrag |
| ZE-06 | M | `dario.huber`: abmelden, Browser schliessen, auf anderem Gerät anmelden, Buchungen aus ZE-01 bis ZE-05 vergleichen | Alle Werte identisch vorhanden |

### Abrechnung (R1)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| AB-01 | A | `elena.rossi`: Monatsabrechnung November für `aylin.yilmaz` erzeugen (Ferien zuvor von `aylin.yilmaz` beantragt, von HR bewilligt) | Ferien 16:00, gearbeitet 121:00, Total 137:00, Sollzeit 136:00, Monatssaldo +1:00, Gleitzeitsaldo +6:00 |
| AB-02 | A | `samira.frei`: Projektsumme P-ALPHA lesen. `elena.rossi`: Monatsabrechnung von `aylin.yilmaz` lesen. `aylin.yilmaz` korrigiert selbst den 19.11. auf 4:00 (P-ALPHA). Beide lesen neu. `mara.vogel` liest P-BETA | Vorher P-ALPHA 244:00. Nachher (Spalte «Nach Korrektur»): `samira.frei` sieht P-ALPHA 242:00, `elena.rossi` sieht Monatssaldo −1:00 und Gleitzeitsaldo +4:00. `mara.vogel` sieht P-BETA unverändert 149:00 |
| AB-03 | A | `elena.rossi`: Saldo `luca.meier` lesen. `luca.meier` bucht Mi 4.11. (kein Arbeitstag) 4:00. Saldo neu lesen. `luca.meier` löscht die Buchung. Saldo erneut lesen | Vorher Monatssaldo 0:00 (Soll 104:00), mit Buchung +4:00, nach dem Löschen wieder 0:00 |
| AB-04 | A | `elena.rossi`: Sollzeit November für `chiara.bernasconi` lesen | 136:00 (10 + 7 Tage zu 8:00) |
| AB-05 | M | `dario.huber`: (a) 22:00–02:00 als eine Buchung. (b) 22:00 bis Tagesende am Tag 1 und 00:00–02:00 am Tag 2. (c) Stempeluhr über Mitternacht. (d) wie (b) am 30.11./1.12. (e) 25.10. 01:00–04:00 | (a) abgewiesen mit verständlicher Meldung. (b) zwei Buchungen, je Teil zum eigenen Kalendertag. (c) Stempeluhr teilt automatisch in zwei Buchungen (nur prüfbar, wenn der Lauf über Mitternacht geht, sonst Testlücke). (d) Teil bis 30.11. zählt zum November, Teil ab 1.12. zum Dezember. (e) die App rechnet nach Uhrzeit 3:00, die Zeitumstellung ist nicht berücksichtigt (real 4:00). Das Ist wird als Einschränkung protokolliert |
| AB-06 | A | `elena.rossi`: Monatsabrechnung November für sieben Stichprobenkonten erzeugen (`olivia.zeller` 50 %, `ana.petrovic` 60 %, `selina.buechel` 70 %, `matteo.deluca` 80 %, `lea.morel` 90 %, `simon.rueegg` 90 %, `silvan.brunner` 100 %). Gearbeitete Zeit und Projektsummen der betroffenen Projekte aus dem Referenzexport unabhängig nachrechnen und vergleichen. Nur lesen | 0 Minuten Abweichung bei gearbeiteter Zeit und Projektsummen. Sollzeit und Saldo nur, soweit F2 bis F4 geklärt sind. Die Konten hängen von F13 ab |
| AB-07 | A | November abschliessen (Rolle gemäss Anleitung, Annahme HR). Danach `aylin.yilmaz` korrigiert den 19.11. erneut. Danach Werte aus AB-02 lesen. Läuft nach AB-01 bis AB-06, danach Zurücksetzen | Korrektur abgewiesen, Daten und Summen unverändert |

### Rollenrechte (R3)

| ID | Art | Rolle und Prüfschritte | Soll |
| --- | --- | --- | --- |
| RR-01 | A | `nora.keller`, `aylin.yilmaz`, `luca.meier`, `chiara.bernasconi`, `dario.huber`: eigene Zeiten lesen und ändern | Erlaubt |
| RR-02 | A | `samira.frei` (P-ALPHA), `mara.vogel` (P-BETA), `rafael.costa` (P-GAMMA): Stunden des eigenen Projekts lesen | Erlaubt, Werte vollständig |
| RR-03 | A | `jonas.baumann`: Gesamtübersicht. `elena.rossi` und `martina.mueller`: Journale, Abwesenheiten, Lohnblätter | Erlaubt, Werte vollständig |
| RR-04 | A | `nora.keller` liest Daten von `aylin.yilmaz`. `samira.frei` liest P-BETA, `rafael.costa` liest P-ALPHA. Per Menü, direkter URL und API mit fremder ID | Abgewiesen, keine fremden Daten in der Antwort |
| RR-05 | A | `nora.keller` ändert und löscht Buchung von `aylin.yilmaz`. `elena.rossi` (HR) und `andrea.schmid` (Administration) ändern Buchung von `aylin.yilmaz`. `samira.frei` und `jonas.baumann` ändern Pensum. `aylin.yilmaz` setzt eigene Rolle auf HR. `aylin.yilmaz` bewilligt ihren eigenen Ferienantrag | Abgewiesen, Daten danach unverändert. Bei fremden Buchungen ist 400 «Buchung nicht gefunden» das erwartete Verhalten und kein Fehler, solange keine Daten preisgegeben werden. Der Statuscode wird als Hinweis (Niedrig) protokolliert |
| RR-06 | A | Ohne Anmeldung und mit Sitzung nach Abmeldung API aufrufen | Abgewiesen mit 401 oder 403 |
| RR-07 | A | `andrea.schmid` (Administration): fremde Journale, Abwesenheiten und Lohnblätter lesen. Danach Konto und Projekt verwalten (an einem eigens angelegten Testprojekt und Testkonto). Danach fremde Buchung ändern (Menü, direkte URL, API) | Lesen und Verwaltung erlaubt, Werte vollständig. Fremde Buchung abgewiesen, Daten unverändert |
| RR-08 | A | Namensgleiche Konten: `stefan.meier` liest und ändert Buchung von `stefan.meier2` (Menü, direkte URL, API mit fremder ID). `martina.mueller2` ruft HR-Funktionen von `martina.mueller` auf (Abrechnung fremder Konten, Ferien bewilligen). `elena.rossi` wählt für «Stefan Meier» und «Martina Müller» je beide Konten und liest die Tageswerte vom 7.12. | Zugriffe abgewiesen, Daten unverändert. Die Konten sind in der Auswahl unterscheidbar. Werte gehören zum gewählten Konto: `stefan.meier` 3:00, `stefan.meier2` 5:00, `martina.mueller2` 2:00, `martina.mueller` keine Buchung |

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
| LA-01 | A | 20 virtuelle Benutzer: `silvan.brunner` bis `laura.fontana` (15 Mitarbeit-Konten), `samira.frei`, `mara.vogel`, `rafael.costa` (Projektleitung), `elena.rossi`, `martina.mueller` (HR). Buchungen auf Projekt P-LAST, Ablauf aus Abschnitt 4. Konten nach F13 | Grenzwerte Normallauf |
| LA-02 | A | 50 virtuelle Benutzer: alle Konten aus Anhang A, gleicher Ablauf | Grenzwerte Spitzenlauf |
| LA-03 | A | Die 20 Benutzer aus LA-01, 60 Minuten | Grenzwerte Dauerlauf |

Die Lasttests laufen zuletzt, ausschliesslich auf dem Projekt P-LAST und gegen die eigene lokale Instanz. Nach jedem Lauf wird die Datenbank wie in Abschnitt 5 zurückgesetzt.

## 7 Durchführung, Fehlermanagement, Empfehlung

Die Abgabe ist am 20.12.2026. Es bleibt ein Tag, deshalb gilt diese Reihenfolge:

| Schritt | Arbeit |
| --- | --- |
| 1 | Annahmen und Sollwerte im Konzept korrigieren (dieses Dokument), Kontenabbildung klären (F13) |
| 2 | Rollen- und Fehlertests als API-Skript schreiben, mit Vorher-Nachher-Export |
| 3 | Abrechnungsfälle für `aylin.yilmaz` und `luca.meier` ausführbar machen, Befüllungsskript |
| 4 | Lastskript schreiben und laufen lassen |
| 5 | Alle Fälle gegen Version 1.1.0 ausführen und protokollieren, Unit-Tests ausführen |
| 6 | Fehlerliste, Schlussbericht und Empfehlung schreiben |

Bei Zeitnot fallen zuerst BE-01 und LA-03 weg, und der Bericht weist das als Lücke aus.

**Start:** Instanz läuft auf 127.0.0.1 mit zurückgesetzter Demodatenbank, Version 1.1.0 bestätigt, Kontenabbildung geklärt (F13), Befüllung und Referenzexport erstellt, Kontenabgleich (KO-01) und Smoke-Test (ZE-01) bestanden.

**Abbruch:** Anmeldung oder Speichern fällt aus. Der Stand wird protokolliert und gemeldet.

**Ende:** Alle Fälle von R1 bis R3 ausgeführt, jeder nicht ausgeführte Fall begründet. Alle Negativtests haben den Bestand laut Vorher-Nachher-Export nicht verändert.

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
|  |  |  | 1.1.0 |  |  |  |

Status: bestanden, fehlgeschlagen, blockiert oder nicht ausgeführt. Auch bestandene Fälle erhalten einen Nachweis. Die Ist-Ergebnisse stammen aus echten Läufen und werden nicht vorab eingetragen.

### Entscheidregeln für die Einführung

| Empfehlung | Bedingung |
| --- | --- |
| Einführen | Keine offenen kritischen oder hohen Fehler, alle Fälle zu R1 bis R3 bestanden |
| Einführen mit Auflagen | Keine offenen kritischen Fehler. Hohe Fehler haben einen Umweg, Verantwortliche und Termin |
| Nicht einführen | Mindestens ein kritischer Fehler offen, oder R1 bis R3 nicht vollständig geprüft |

Der Schlussbericht zeigt je Risiko: geprüfte Fälle, Ergebnisse, offene Fehler, nicht Getestetes und Restrisiko.

### Ausführungshinweise

1. Instanz zurücksetzen und starten (Abschnitt 5: Ordner `Daten` umbenennen, `Demodaten/tempus.sqlite3` kopieren, Start mit `--DataDir`). Adresse und Passwörter in einer lokalen Konfigurationsdatei setzen, nicht im Skript. Für die Konten gilt das Demopasswort aus der README, für die HTTPS-Freigabe ein persönliches Passwort.
2. Befüllung und Referenzexport ausführen und die November-Sollwerte kontrollieren (`nora.keller` 168:00, `aylin.yilmaz` 121:00, `luca.meier` 104:00).
3. Unit-Tests mit `dotnet test` starten, API-Skripte und Lastskript aus dem Ordner `Testskripte` ausführen, manuelle Fälle nach Abschnitt 6.
4. Ergebnisse, Berichte und Screenshots im Ordner des Testlaufs ablegen.

## 8 Offene Fragen und Annahmen

Die Fragen F1, F5, F6 und F7 sind durch die Anleitung (Version 1.1.0) und die Software beantwortet. Offen bleiben F2 bis F4 (teilweise), F8 bis F10 und F13. Bis zur Klärung gelten die Annahmen.

| Nr. | Frage | Stand | Antwort oder Annahme bis zur Klärung |
| --- | --- | --- | --- |
| F1 | Wie viele Stunden hat die 100-%-Woche? | Beantwortet | 40 Stunden, 8:00 pro Tag |
| F2 | Wird Teilzeit nach festen Arbeitstagen oder anteilig über alle Tage gerechnet? | Annahme | Feste Arbeitstage (Demodaten: `luca.meier` arbeitet Mo, Di, Do). Wird im Lauf geprüft |
| F3 | Wie werden Ferien, Krankheit und Feiertage angerechnet? | Annahme | Mit der Tagessollzeit des geplanten Arbeitstags. Tageswerte sind durch die vorhandenen Unit-Tests abgedeckt. Ferien laufen über Antrag und Bewilligung durch HR |
| F4 | Wird gerundet, und wie werden Pausen behandelt? | Teilweise beantwortet | Pausen werden gebucht. Keine Rundung (Annahme) |
| F5 | Zu welchem Tag zählt Arbeit über Mitternacht? | Beantwortet | Eine Buchung über Mitternacht gibt es nicht. Sie wird auf zwei Tage verteilt, die Stempeluhr teilt automatisch. Die Zeitumstellung kennt die App nicht. Buchungen in der Zukunft werden abgewiesen |
| F6 | Wer darf nachträglich korrigieren, und bis wann? Gibt es einen Monatsabschluss? | Beantwortet | Buchungen ändert nur die Person selbst, auch HR nicht. Es gibt einen Monatsabschluss, abgeschlossene Monate sperren Korrekturen. Wer abschliesst, wird bei AB-07 geprüft (Annahme HR) |
| F7 | Dürfen Projekt- und Entwicklungsleitung Zeiten ändern? Welche Rechte hat die Administration, gibt es eine technische Admin-Rolle? | Beantwortet | Niemand ändert fremde Buchungen. Administration hat dieselben Rechte wie HR auf fremde Journale, Abwesenheiten und Lohnblätter, dazu alle Projekte und die Kontenverwaltung (Rollenmatrix Abschnitt 5) |
| F8 | Wie viele Personen arbeiten gleichzeitig, und welche Antwortzeit ist akzeptabel? | Annahme | Werte aus Abschnitt 4 |
| F9 | Muss Erfassen ohne Netz möglich sein? | Annahme | Nein, aber ohne Datenverlust melden |
| F10 | Soll das System Höchstarbeitszeit, Ruhezeiten und Pausenregeln prüfen? | Annahme | Nein |
| F11 | Dürfen Testkonten verändert werden, wer stellt Passwörter bereit? | Entfällt | Lokale Instanz, alle Konten dürfen in der Kopie verändert werden. Demopasswort laut README |
| F12 | Lasttests auf Produktivdaten, Rückstellung durch den Betreiber? | Entfällt | Last läuft gegen die eigene lokale Instanz, Zurücksetzen durch Kopie der Demodatenbank |
| F13 | Gegen welche Konten wird getestet: Logins aus Anhang A oder aus der Demodatenbank (`nora`, `luca`, `samira`, `mara`, `jonas`, `hr`, `admin`, `team01` bis `team43`)? | **Offen** | Bis zur Klärung gelten die Logins aus Anhang A. Wo sie in der Demodatenbank fehlen, sind die betroffenen Fälle blockiert und werden als Testlücke ausgewiesen |

Weitere Annahmen:

- **A1:** Web-Anwendung mit HTTP-Schnittstelle, die für Tests genutzt werden darf. Die Software läuft lokal auf 127.0.0.1.
- **A2:** Das Team hat volle Kontrolle über die lokale Instanz und die Datenbank und legt Arbeitstage, Pensumwechsel, Projekte und Projektzuordnungen für die Testkonten an.
- **A3:** Im November 2026 fällt am Firmenstandort kein Feiertag auf einen Arbeitstag.
- **A4:** Namensgleiche Konten (`martina.mueller` / `martina.mueller2`, `stefan.meier` / `stefan.meier2`) gehören je zu zwei Personen, weil die Pensen (100 % + 80 %, 100 % + 70 %) zusammen über 100 % ergeben. Massgebend ist der Login.
- **A5:** Das System kann einen Pensumwechsel per Stichtag (16.11.) abbilden. Andernfalls ist AB-04 blockiert und wird als Testlücke ausgewiesen.

## Anhang A: Kontenliste (Zielbild, Abgleich mit der Demodatenbank offen, siehe F13)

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

## Anhang B: Änderungen gegenüber der Vorversion

- **Vollzeitwoche:** 40 statt 42 Stunden (8:00 statt 8:24 pro Tag). Alle Sollwerte in Abschnitt 5 und in den Fällen AB-01 bis AB-04 neu gerechnet. Die frühere Annahme widersprach Anleitung und Unit-Tests und ist als Konzeptfehler festgehalten.
- **`luca.meier`:** arbeitet Mo, Di und Do statt Mo–Mi. AB-03 nutzt deshalb Mi 4.11. statt Do 5.11.
- **AB-02:** Die Korrektur macht `aylin.yilmaz` selbst. Salden liest `elena.rossi`, `samira.frei` liest nur die Projektsumme (nach Rollenmatrix darf sie fremde Salden nicht lesen).
- **Rollenmatrix, RR-05, RR-07:** Fremde Buchungen ändert niemand. Administration hat die Leserechte von HR plus alle Projekte und Kontenverwaltung. Abweisung bei fremden Buchungen ist 400 «Buchung nicht gefunden».
- **Neu:** AB-07 (Monatsabschluss), Fehlerwerte «Zukunft», «über Mitternacht in einer Buchung», «abgeschlossener Monat», «ungültige Pause». AB-05 an die Regeln für Mitternacht und Zeitumstellung angepasst.
- **Umgebung:** lokale Instanz statt Gruppen-Umgebung. Betreiber, Freigabe und Snapshot entfallen. Neu: Zurücksetzen der Datenbank, HTTPS-Freigabe für Homeoffice und mobil, Befüllungsskript.
- **Werkzeuge:** Playwright entfällt, API-Skripte und Lastskript sind noch zu schreiben. Unit-Tests werden als Nachweis ausgeführt.
- **Fragen:** F1, F5, F6, F7 beantwortet, F4 teilweise, F11 und F12 entfallen, F13 neu (Logins).
- **Zeitplan:** auf die Reihenfolge für den Abgabetag umgestellt.
