# Fehlerliste Tempus 1.1.0

Für die aktuelle Fassung liegen keine bestätigten Systemtestbefunde vor. Jeder Eintrag folgt der Vorlage aus Konzept Abschnitt 7. Klassen: Kritisch (Meldung innert 4 Arbeitsstunden), Hoch (am selben Tag), Mittel (täglich gesammelt), Niedrig (im Schlussbericht).

## Vorlage

| Feld | Inhalt |
| --- | --- |
| ID | F-001 |
| Testfall | z. B. RR-07 |
| Version | 1.1.0 (Build …) |
| Gerät und Browser | |
| Rolle und Login | |
| Ausgangsdaten | |
| Schritte | |
| Soll | |
| Ist | |
| Nachweis | Screenshot oder Log |
| Klasse | |
| Status | offen / behoben / nachgetestet |
| Meldung | Datum, Uhrzeit, Empfänger und Beleg |
| Nachtest | Build, Datum, Tester/in, Ist, Status und Beleg |
| Restrisiko | Auswirkung, Umgehung, Verantwortliche und Termin |

## Zu prüfende Verdachtsfälle aus der Code-Lesung (noch keine Fehler)

| Nr. | Verdacht | Konzept-Bezug | Vermutete Klasse | Prüfung |
| --- | --- | --- | --- | --- |
| V-01 | `Manages()` sperrt nur HR beim Zugriff auf das eigene Konto. Ein Konto mit Rolle Administration kann vermutlich den **eigenen** Ferienantrag bewilligen. | RR-05, E3 | Hoch bis Kritisch | `andrea.schmid` beantragt Ferien und bewilligt sie selbst |
| V-02 | Pensum ändern und Konten anlegen sind im Code nur für Administration erlaubt. Die Rollenmatrix nennt auch HR (mit Stern, Annahme). | Rollenmatrix, RR-05 | Niedrig (Annahme klären) | `elena.rossi` ändert Pensum |
| V-03 | Anmeldesperre pro Login (10 Fehlversuche, 2 Minuten): fremde Personen können ein Konto sperren. | E3 | Niedrig | 11 Fehlversuche auf ein Testkonto |
| V-04 | Demopasswort-Sperre über HTTPS gilt nur für zwei feste Passwörter. | ZE-03/04 | Niedrig | HTTPS-Login mit einem anderen unveränderten Demo-Konto |
