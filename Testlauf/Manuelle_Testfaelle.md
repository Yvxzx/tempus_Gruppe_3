# Manuelle Testfälle (wiederholbar)

Pro Durchlauf Zeile ausfüllen. Konto, Ausgangsdaten und Soll stammen aus `Testkonzept.md` Abschnitt 5/6. Nachweis = Screenshot in `Nachweise/`, Dateiname `<Fall>_<Gerät>.png`.
Nach dem API-Lauf dieselbe Datenkopie behalten. Vor ZE-03 das Gerätepasswort lokal ändern. ZE-03 bis ZE-06 nacheinander mit `dario.huber` auf P-GAMMA ohne Pause prüfen. Alle Daten beziehen sich auf 2026. Bei jedem Gerätewechsel Login, Browser, Netz, Zeit und Build erfassen.

| Fall | Gerät / Browser / Netz | Schritte | Soll | Ist | Status | Nachweis |
| --- | --- | --- | --- | --- | --- | --- |
| ZE-03 | anderes Gerät, HTTPS-Freigabe | `dario.huber` anmelden, 8.12. 08:00–12:00 auf P-GAMMA erfassen, dann auf 08:00–11:30 ändern | 3:30, ein Eintrag | | | |
| ZE-04 | iPhone und Android, hoch und quer | 8.12. ab 13 Uhr (iPhone) bzw. 15 Uhr (Android) je 60 Minuten buchen, auf 45 kürzen | beide Formate bedienbar, zweimal 45 Minuten | | | |
| ZE-05 | Handy | 8.12. 17–18 Uhr, Flugmodus ein, speichern, Flugmodus aus, erneut speichern | verständliche Meldung, Eingaben bleiben, danach genau ein Eintrag | | | |
| ZE-06 | zweites Gerät | abmelden, Browser schliessen, auf anderem Gerät anmelden, Buchungen ZE-01 bis ZE-05 vergleichen | 7.12. genau 210 Minuten, 8.12. vier Einträge mit 210, 45, 45 und 60 Minuten | | | |
| AB-05a | Browser | 22:00–02:00 als eine Buchung | abgewiesen mit verständlicher Meldung | | | |
| AB-05b | Browser | 22:00–24:00 am 14.11., 00:00–02:00 am 15.11. | je 120 Minuten am eigenen Tag | | | |
| AB-05c | Browser | Stempeluhr über Mitternacht (nur wenn Lauf über Mitternacht geht, sonst Testlücke) | automatisch zwei Buchungen | | | |
| AB-05d | Browser | wie b) am 30.11./1.12. | Teil bis 30.11. zählt zum November, Teil ab 1.12. zum Dezember | | | |
| AB-05e | Browser | 25.10. 01:00–04:00 (Zeitumstellung) | App rechnet 3:00 (real 4:00): Einschränkung protokollieren | | | |
| FE-01 (M) | Browser | Fehlerwerte aus `ergebnisse.json` ansehen: Meldung nennt Feld, Ursache, Korrektur? Kein Stacktrace? | verständlich | | | |
| FE-03 | Browser, zwei Fenster | 9.12. 08–09 Uhr doppelt speichern, in zwei Fenstern öffnen, Ende auf 09:15 bzw. 09:30 setzen, nacheinander speichern | ein Eintrag, Konflikt gemeldet statt still überschrieben | | | |
| BE-01 | beliebiges Gerät, 3 unbeteiligte Personen | `stefan.meier`, `stefan.meier2`, `martina.mueller2`: «Erfassen Sie am 9.12. 2 Stunden auf P-GAMMA», ohne Hilfe, Zeit stoppen | alle 3 in höchstens 2 Minuten | | | |
| RR-04/07 | Browser | Nora und Andrea getrennt anmelden, über Menü und direkte Journaladresse Aylins Eintrag prüfen | Nora sieht keine fremden Details, Andrea darf lesen, keine fremde Änderung möglich |
| RR-08 | Browser | Elena wählt jeden namensgleichen Eintrag am 7.12. über Login aus | Stefan 180 bzw. 300, Martina 0 bzw. 120 Minuten, Konten unterscheidbar |
| FE-03 Anzeige | Browser | Kommentare vom 9.12. mit den drei Eingaben aus FE-03 vergleichen | Wortlaut erhalten, keine Ausführung |

Für AB-05 ebenfalls Dario auf P-GAMMA verwenden. Bei a) den 14.11. verwenden, bei c) über eine reale Mitternacht stempeln und beide Kalendertage mit den Uhrzeiten vergleichen. Nicht beobachtbare Schritte als Lücke festhalten.

## FE-01 – je Fehlerwert eine Zeile

API-Meldung mit der Anzeige im Browser vergleichen. Vor und nach dem Versuch die Buchungen vom 7. und 9.12. vergleichen. Eine generische Meldung ohne Ursache als Abweichung erfassen.

| Eingabe | Meldung im Wortlaut | Feld erkennbar | Ursache klar | Korrektur klar | Keine internen Details | Bestand gleich | Nachweis / Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Beginn fehlt | | | | | | | |
| Ende vor Beginn | | | | | | | |
| Null Minuten | | | | | | | |
| Minus eine Minute | | | | | | | |
| 24:01 | | | | | | | |
| abc | | | | | | | |
| Projekt fehlt | | | | | | | |
| 31.11. | | | | | | | |
| Über Mitternacht | | | | | | | |
| Zukunft | | | | | | | |
| Negative Pause | | | | | | | |
| Zu lange Pause | | | | | | | |
| 301 Zeichen | | | | | | | |
| Überlappung | | | | | | | |
| Monat abgeschlossen (AB-07) | | | | | | | |

## BE-01 – Beobachtung ohne Hilfe

| Konto | Dauer in Sekunden | Ohne Hilfe | Eintrag 120 Minuten | Nachweis / Status |
| --- | --- | --- | --- | --- |
| stefan.meier | | | | |
| stefan.meier2 | | | | |
| martina.mueller2 | | | | |
