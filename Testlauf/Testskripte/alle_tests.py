#!/usr/bin/env python3
"""Protokolliert auch abgebrochene Systemtests."""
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


def kontenabgleich():
    admin = T.Sitzung(KONTEN["admin"])
    if not admin.anmelden():
        raise RuntimeError("Administration nicht angemeldet")
    with (T.HIER / "konten_anhang_a.csv").open(encoding="utf-8-sig") as f:
        soll = list(csv.DictReader(f, delimiter=";"))
    ids = json.loads((T.HIER / "ids_generiert.json").read_text(encoding="utf-8"))["alle_ids"]
    st, text = admin.anfrage("GET", "/api/state?month=2026-11")
    personen = json.loads(text)["people"] if st == 200 else []
    gruppe = {p["login"]: p for p in personen if p["login"] in ids}
    if len(personen) != 100 or len(gruppe) != 50 or len(soll) != 50:
        raise ValueError(f"KO-01: {len(personen)} Personen, {len(gruppe)} Testkonten")
    for z in soll:
        login = z["login"]
        p = gruppe[login]
        st, text = admin.anfrage("GET", f"/api/state?month=2026-11&person={p['id']}")
        state = json.loads(text) if st == 200 else {}
        plan = next((v["tage"] for v in state.get("plans", []) if v["since"] == p["start"]), [])
        ist = [p["id"], p["name"], p["role"], sum(plan)]
        erwartet = [ids[login], z["name"], z["rolle"], 24 * int(z["pensum"])]
        T.pruefe("KO-01:" + login, "ID, Name, Rolle, Wochenminuten", ist == erwartet, ist, str(erwartet))
    if any(e["status"] != "bestanden" for e in T.ERGEBNISSE):
        raise ValueError("Kontenabgleich fehlgeschlagen")


def durchlauf():
    kontenabgleich()
    dario, nora, elena, samira, stefan = (T.Sitzung(KONTEN[k]) for k in ("dario", "nora", "elena", "samira", "stefan"))
    for s in (dario, nora, elena, samira, stefan):
        if not s.anmelden():
            raise RuntimeError(f"Anmeldung {s.login} fehlgeschlagen")
    T.test_ze01_ze02(dario)
    if any(e["status"] != "bestanden" for e in T.ERGEBNISSE):
        raise RuntimeError("Ausgangsbuchung ZE-01/02 fehlt oder weicht ab")
    T.test_rollen(dario, nora, elena, samira, stefan)
    R.test_rollen_erlaubt()
    A.test_abrechnung()
    T.test_fehleingaben(dario)


def main():
    tester = T.KONFIG.get("tester", "").strip()
    version = T.KONFIG.get("version", "").strip()
    if not (tester and version):
        sys.exit("Tester und Version inklusive Build in konfig.json erfassen.")
    jetzt = datetime.datetime.now().astimezone()
    ausgabe = T.HIER.parent / "Nachweise" / "API" / jetzt.strftime("%Y%m%d-%H%M%S")
    ausgabe.mkdir(parents=True)
    meta = {"Start": jetzt.isoformat(), "Tester": tester, "Version": version, "Basis": T.BASIS,
            "System": platform.platform(), "Python": platform.python_version()}
    try:
        durchlauf()
    except (Exception, SystemExit, KeyboardInterrupt) as exc:
        T.blockiert("LAUF", "Abbruch, nachfolgende Fälle offen", f"{type(exc).__name__}: {exc}")
    finally:
        meta["Ende"] = datetime.datetime.now().astimezone().isoformat()
        for name, daten in (("umgebung", meta), ("ergebnisse", T.ERGEBNISSE)):
            (ausgabe / (name + ".json")).write_text(json.dumps(daten, ensure_ascii=False, indent=2), encoding="utf-8")
        with (ausgabe / "Testprotokoll_Lauf.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["Testfall", "Datum", "Tester/in", "Version", "Soll", "Ist-Ergebnis", "Status", "Nachweis", "Fehler-ID"])
            for e in T.ERGEBNISSE:
                w.writerow([e["id"], meta["Start"], tester, version, e["soll"], e["ist"], e["status"],
                            str((ausgabe / "ergebnisse.json").relative_to(T.HIER.parent)), ""])
    print(ausgabe)
    return int(any(e["status"] != "bestanden" for e in T.ERGEBNISSE))


if __name__ == "__main__":
    sys.exit(main())
