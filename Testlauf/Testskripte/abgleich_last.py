#!/usr/bin/env python3
"""Bewertet die Messwerte und liest alle Testkonten für den Datenabgleich erneut."""
import datetime
import json
import pathlib
import sys
import api_test as T


def auswerten(raw):
    lauf = raw["lauf"]
    if lauf not in {"LA-01", "LA-02", "LA-03"}:
        raise ValueError("Unbekannter Lastlauf")
    spitze = lauf == "LA-02"
    daten = raw["data"]
    metrics = daten["metrics"]

    def wert(name, key="count"):
        return metrics[name]["values"][key]

    def check(titel, ok, ist, soll):
        T.pruefe(lauf, titel, ok, ist, soll)

    sekunden = {"LA-01": 1020, "LA-02": 360, "LA-03": 3720}[lauf]
    dauer = daten["state"]["testRunDurationMs"] / 1000
    check("Dauer inkl. Anlauf", dauer >= sekunden, dauer, f"mindestens {sekunden} s")
    for name in ("laden", "speichern", "abrechnung", "projekt"):
        grenze = (2000 if name in ("laden", "speichern") else 5000) * (2 if spitze else 1)
        p95 = wert(name, "p(95)")
        check(name, wert(name) > 0 and p95 <= grenze, [wert(name), p95], f"Messungen vorhanden, p95 ≤ {grenze} ms")
        if lauf == "LA-03":
            a, b = name + "_start", name + "_ende"
            start, ende = wert(a, "p(95)"), wert(b, "p(95)")
            check(name + " Verlauf", min(wert(a), wert(b)) > 0 and 0 < start and ende <= 1.2 * start,
                  [start, ende], "erste und letzte 5 min, p95-Anstieg ≤ 20 %")
    rate = wert("http_req_failed", "rate")
    limit = 0.01 if spitze else 0
    check("HTTP-Fehlerquote", rate <= limit, rate, f"≤ {limit:.0%}")
    for name in ("loginfehler", "abbrueche", "fehler"):
        check(name, wert(name) == 0, wert(name), "0")
    konten = json.loads((T.HIER / "konten.json").read_text(encoding="utf-8"))
    projekt = json.loads((T.HIER / "ids_generiert.json").read_text(encoding="utf-8"))["alle_ids"]["P-LAST"]
    aktiv = {k["login"] for k in konten if spitze or k["la01"]}
    gesehen, benutzer, falsch = set(), set(), []
    for k in konten:
        login = k["login"]
        s = T.Sitzung(login)
        if not s.anmelden():
            raise RuntimeError(f"Abgleich {login} fehlgeschlagen")
        st, text = s.anfrage("GET", "/api/state?month=2026-11")
        if st != 200:
            raise RuntimeError(f"Journal {login} nicht lesbar")
        for e in json.loads(text)["entries"]:
            note = e["note"] or ""
            if e["projectId"] != projekt and not note.startswith(lauf + "-"):
                continue
            iteration = note.split("-")[-1]
            start = 480 + 3 * int(iteration) if iteration.isdecimal() else -1
            if (note in gesehen or note != f"{lauf}-{login}-{iteration}" or start < 0 or
                    e["projectId"] != projekt or e["day"] != "2026-11-28" or
                    e["fromMin"] != start or e["toMin"] != start + 1 or e["pause"] != 0):
                falsch.append([login, e["id"]])
            gesehen.add(note)
            benutzer.add(login)
        s.abmelden()
    check("Aktive Konten", benutzer == aktiv, sorted(benutzer), str(sorted(aktiv)))
    zahlen = [wert("bestaetigt"), wert("korrigiert"), len(gesehen)]
    check("Erfasst, geändert, gespeichert", zahlen[0] > 0 and len(set(zahlen)) == 1 and not falsch,
          [zahlen, falsch], "gleiche positive Anzahl, keine Duplikate oder falschen Werte")


if __name__ == "__main__":
    quelle = pathlib.Path(sys.argv[1])
    try:
        auswerten(json.loads(quelle.read_text(encoding="utf-8")))
    except Exception as exc:
        T.blockiert("Lastabgleich", "Unvollständige Messung", str(exc))
    bericht = {"Zeit": datetime.datetime.now().astimezone().isoformat(), "Version": T.KONFIG["version"],
               "Tester": T.KONFIG["tester"], "Quelle": quelle.name, "Prüfungen": T.ERGEBNISSE}
    quelle.with_name("abgleich_" + quelle.name).write_text(json.dumps(bericht, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(int(any(e["status"] != "bestanden" for e in T.ERGEBNISSE)))
