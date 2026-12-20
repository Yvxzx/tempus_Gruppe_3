#!/usr/bin/env python3
"""
Führt alle automatisierten API-Fälle in der richtigen Reihenfolge aus und schreibt:
  ergebnisse/<Zeitstempel>/ergebnisse.json      (alle Fälle mit Ist, Soll, Status)
  ergebnisse/<Zeitstempel>/Testprotokoll_Lauf.csv (je Fall eine Zeile: Konzept Abschnitt 7)
  ergebnisse/<Zeitstempel>/umgebung.txt         (Version, Basisadresse, Python, Zeit)
Reihenfolge: ZE -> RR (api_test) -> FE -> RR erlaubt (rollen_test) -> AB (abrechnung_test, verändert Daten).
Nach dem Lauf: Datenbank zurücksetzen (Konzept Abschnitt 5).

Optional in konfig.json: "tester": "Name", "version": "1.1.0 (Build ...)".
"""
import csv
import datetime
import json
import pathlib
import platform
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import api_test as T  # noqa: E402
import abrechnung_test as A  # noqa: E402
import rollen_test as R  # noqa: E402

KONTEN = T.KONFIG["konten"]


def main():
    jetzt = datetime.datetime.now()
    ausgabe = T.HIER / "ergebnisse" / jetzt.strftime("%Y%m%d-%H%M%S")
    ausgabe.mkdir(parents=True, exist_ok=True)
    dario, nora, elena, samira, stefan = (T.Sitzung(KONTEN[k]) for k in ("dario", "nora", "elena", "samira", "stefan"))
    for s in (dario, nora, elena, samira, stefan):
        if not s.anmelden():
            sys.exit(f"Anmeldung fehlgeschlagen: {s.login}. Abbruch (Konzept Abschnitt 7).")
    T.test_ze01_ze02(dario)
    T.test_rollen(dario, nora, elena, samira, stefan)
    T.test_fehleingaben(dario)
    R.test_rollen_erlaubt()
    A.test_abrechnung()

    version = T.KONFIG.get("version", "1.1.0")
    tester = T.KONFIG.get("tester", "")
    (ausgabe / "ergebnisse.json").write_text(json.dumps(T.ERGEBNISSE, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(ausgabe / "Testprotokoll_Lauf.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Testfall", "Datum", "Tester/in", "Version", "Ist-Ergebnis", "Status", "Nachweis / Fehler-ID"])
        for e in T.ERGEBNISSE:
            w.writerow([e["id"], jetzt.strftime("%Y-%m-%d %H:%M"), tester, version, e["ist"], e["status"], str(ausgabe / "ergebnisse.json")])
    (ausgabe / "umgebung.txt").write_text(
        f"Zeit: {jetzt.isoformat()}\nBasis: {T.BASIS}\nVersion: {version}\nPython: {platform.python_version()} {platform.platform()}\n",
        encoding="utf-8")
    n = {s: sum(1 for e in T.ERGEBNISSE if e["status"] == s) for s in ("bestanden", "fehlgeschlagen", "blockiert")}
    print(f"\n{n}\nNachweise: {ausgabe}")


if __name__ == "__main__":
    main()
