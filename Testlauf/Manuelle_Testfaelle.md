# Manuelle Testfälle (wiederholbar)

Pro Durchlauf Zeile ausfüllen. Konto, Ausgangsdaten und Soll stammen aus `Testkonzept.md` Abschnitt 5/6. Nachweis = Screenshot in `Nachweise/`, Dateiname `<Fall>_<Gerät>.png`.
Vorher: Datenbank zurücksetzen, `befuellung.py` ausführen, Version/Build notieren (Anleitung, Startausgabe oder Datei `Tempus.Web.dll`).

| Fall | Gerät / Browser / Netz | Schritte | Soll | Ist | Status | Nachweis |
| --- | --- | --- | --- | --- | --- | --- |
| ZE-03 | anderes Gerät, HTTPS-Freigabe | `dario.huber` anmelden, 8.12. 08:00–12:00 auf P-GAMMA erfassen, dann auf 08:00–11:30 ändern | 3:30, ein Eintrag | | | |
| ZE-04 | iPhone und Android, hoch und quer | je eine Buchung erfassen und ändern | alle Felder bedienbar, Eintrag korrekt | | | |
| ZE-05 | Handy | Flugmodus ein, speichern, Flugmodus aus, erneut speichern | verständliche Meldung, Eingaben bleiben, danach genau ein Eintrag | | | |
| ZE-06 | zweites Gerät | abmelden, Browser schliessen, auf anderem Gerät anmelden, Buchungen ZE-01 bis ZE-05 vergleichen | alle Werte identisch | | | |
| AB-05a | Browser | 22:00–02:00 als eine Buchung | abgewiesen mit verständlicher Meldung | | | |
| AB-05b | Browser | 22:00–23:59 am Tag 1, 00:00–02:00 am Tag 2 | zwei Buchungen, je Teil am eigenen Tag | | | |
| AB-05c | Browser | Stempeluhr über Mitternacht (nur wenn Lauf über Mitternacht geht, sonst Testlücke) | automatisch zwei Buchungen | | | |
| AB-05d | Browser | wie b) am 30.11./1.12. | Teil bis 30.11. zählt zum November, Teil ab 1.12. zum Dezember | | | |
| AB-05e | Browser | 25.10. 01:00–04:00 (Zeitumstellung) | App rechnet 3:00 (real 4:00): Einschränkung protokollieren | | | |
| FE-01 (M) | Browser | Fehlerwerte aus `ergebnisse.json` ansehen: Meldung nennt Feld, Ursache, Korrektur? Kein Stacktrace? | verständlich | | | |
| FE-03 | Browser, zwei Fenster | Speichern doppelt klicken; dieselbe Buchung in zwei Fenstern ändern | ein Eintrag, Konflikt gemeldet statt still überschrieben | | | |
| BE-01 | beliebiges Gerät, 3 unbeteiligte Personen | `stefan.meier`, `stefan.meier2`, `martina.mueller2`: «Erfassen Sie am 9.12. 2 Stunden auf P-GAMMA», ohne Hilfe, Zeit stoppen | alle 3 in höchstens 2 Minuten | | | |
| KO-01 | Datenbank-Export | Konten der Instanz mit Anhang A vergleichen (50 Konten, Sonderzeichen, 2 × Martina Müller, 2 × Stefan Meier) | identisch | | | |
