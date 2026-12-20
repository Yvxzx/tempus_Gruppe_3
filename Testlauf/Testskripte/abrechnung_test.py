#!/usr/bin/env python3
"""
Tempus 1.1.0 – Abrechnungstests AB-01 bis AB-04, AB-07 (Konzept Abschnitt 5/6, Risiko R1).
Setzt voraus: befuellung.py ist gelaufen (ids_generiert.json). Reihenfolge: AB-01, AB-03, AB-04, AB-02, AB-07.
AB-02 und AB-07 verändern die Daten -> danach Datenbank zurücksetzen (Konzept Abschnitt 5).

Feldzuordnung (aus dem Code: Summe(Carry, Actual, Target, Credit, Planned, Delta, Balance)):
  gearbeitet = actual, Ferien = credit, Monatstotal = actual+credit, Sollzeit = target,
  Monatssaldo = delta, Gleitzeitsaldo = balance. Alle Werte in Minuten, Soll = nachgerechnet (Konzept Abschnitt 5).
AB-05 (Mitternacht, Zeitumstellung) ist manuell, AB-06 nutzt die ursprünglichen Demokonten.
"""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import api_test as T  # noqa: E402
from api_test import Sitzung, pruefe, blockiert, json_oder_text, alle_dicts, KONFIG  # noqa: E402

MON = "2026-11"


def hm(minuten):
    v = "-" if minuten < 0 else ""
    return f"{v}{abs(minuten) // 60}:{abs(minuten) % 60:02d}"


def summe(sitzung, person):
    st, text = sitzung.anfrage("GET", f"/api/state?person={person}&month={MON}")
    if st != 200:
        return None
    return json_oder_text(text)["summary"]


def projektminuten(sitzung, name):
    st, text = sitzung.anfrage("GET", f"/api/project-report?month={MON}")
    if st != 200:
        return None
    for d in alle_dicts(json_oder_text(text)):
        if d.get("name") == name and "minuten" in d:
            return d["minuten"]
    return None


def vergleiche(fall, titel, ist, soll):
    """ist/soll: dict Name -> Minuten. Abweichung muss 0 Minuten sein (Kriterium E2)."""
    diffs = {k: (ist.get(k), v) for k, v in soll.items() if ist.get(k) != v}
    def format_wert(k):
        if ist.get(k) is None:
            return "fehlt"
        return str(ist[k]) if str(k).startswith("Korrektur") else hm(ist[k])
    text = ", ".join(f"{k}={format_wert(k)}" for k in soll)
    pruefe(fall, titel, not diffs, text + ("" if not diffs else f" | ABWEICHUNG (ist,soll in Min): {diffs}"),
           ", ".join(f"{k}={v} (Status bzw. Minuten)" for k, v in soll.items()))


def stichprobe(hr, admin, demo_ids):
    """Rohbuchungen der Demogruppe unabhängig von den Berichtssummen addieren."""
    from collections import Counter
    projekte, personen = Counter(), {}
    with (T.HIER.parent / "Nachweise" / "Demo_November.csv").open(encoding="utf-8-sig") as f:
        referenz = {int(p["ID"]): p for p in csv.DictReader(f, delimiter=";")}
    if set(demo_ids) != set(referenz):
        raise ValueError("AB-06 Demokonten passen nicht zur Referenz")
    for pid in sorted(demo_ids):
        st, text = hr.anfrage("GET", f"/api/state?month={MON}&person={pid}")
        if st != 200:
            raise RuntimeError(f"AB-06 Journal {pid}: HTTP {st}")
        state = json.loads(text)
        minuten = 0
        for e in state["entries"]:
            netto = e["toMin"] - e["fromMin"] - e["pause"]
            minuten += netto
            projekte[e["projectId"]] += netto
        ref = referenz[pid]
        erwartet = [ref["Login"], int(ref["Buchungen"]), int(ref["Minuten"])]
        ist = [state["person"]["login"], len(state["entries"]), minuten]
        pruefe(f"AB-06:{pid}", "Rohdaten der Demokopie", ist == erwartet, ist, str(erwartet))
        personen[pid] = int(ref["Minuten"])
    if len(personen) < 7:
        blockiert("AB-06", "Stichprobe", "Weniger als sieben Demokonten mit Novemberbuchungen")
        return
    st, text = hr.anfrage("GET", f"/api/hr/hours?month={MON}")
    st2, bericht = admin.anfrage("GET", f"/api/project-report?month={MON}")
    if st != 200 or st2 != 200:
        raise RuntimeError("AB-06 Monatsbericht nicht lesbar")
    personen_ist = {p["id"]: p["sum"]["actual"] for p in json.loads(text)}
    projekte_ist = {p["id"]: p["minuten"] for p in json.loads(bericht)["projekte"]}
    vergleiche("AB-06a", "Demokonten mit Buchungen", personen_ist, personen)
    erwartet = {1: 130150, 2: 130600, 3: 129670}
    pruefe("AB-06b", "Projektwerte aus Rohdaten", dict(projekte) == erwartet, dict(projekte), str(erwartet))
    vergleiche("AB-06c", "Projektbericht der Demogruppe", projekte_ist, erwartet)


def test_abrechnung():
    gen = T.HIER / "ids_generiert.json"
    if not gen.exists():
        for f in ("AB-01", "AB-02", "AB-03", "AB-04", "AB-07"):
            blockiert(f, "Abrechnung", "ids_generiert.json fehlt: befuellung.py zuerst ausführen")
        return
    G = json.loads(gen.read_text(encoding="utf-8"))["alle_ids"]
    K = KONFIG["konten"]
    elena, samira, aylin, luca = (Sitzung(K["elena"]), Sitzung(K["samira"]), Sitzung("aylin.yilmaz"), Sitzung("luca.meier"))
    mara = Sitzung("mara.vogel")
    for s in (elena, samira, aylin, luca, mara):
        if not s.anmelden():
            sys.exit(f"Anmeldung {s.login} fehlgeschlagen")
    ay, lu, ch = G["aylin.yilmaz"], G["luca.meier"], G["chiara.bernasconi"]

    admin = Sitzung(K["admin"])
    if not admin.anmelden():
        raise RuntimeError("AB-06 Administration nicht angemeldet")
    stichprobe(elena, admin, json.loads(gen.read_text(encoding="utf-8"))["demo_ids"])

    # AB-01 Monatsabrechnung aylin mit Ferien (Teilzeit 80 %, Gleitzeit-Anfangssaldo +5:00)
    s = summe(elena, ay)
    if s is None:
        blockiert("AB-01", "Monatsabrechnung aylin", "State nicht lesbar")
    else:
        vergleiche("AB-01", "aylin: Ferien, gearbeitet, Total, Soll, Saldo, Gleitzeit", {
            "Ferien": s["credit"], "gearbeitet": s["actual"], "Total": s["actual"] + s["credit"],
            "Sollzeit": s["target"], "Monatssaldo": s["delta"], "Gleitzeitsaldo": s["balance"]},
            {"Ferien": 960, "gearbeitet": 7260, "Total": 8220, "Sollzeit": 8160, "Monatssaldo": 60, "Gleitzeitsaldo": 360})

    # AB-03 Buchung an einem Nicht-Arbeitstag (luca, Mi 4.11.), danach löschen
    v = summe(elena, lu)
    st, _ = luca.anfrage("POST", "/api/entries", {"day": "2026-11-04", "from": "08:00", "to": "12:00",
                                                   "pause": 0, "projectId": G["P-BETA"], "note": "AB-03"})
    m = summe(elena, lu)
    _, text = luca.anfrage("GET", f"/api/state?month={MON}")
    eid = next((d["id"] for d in alle_dicts(json_oder_text(text)) if d.get("note") == "AB-03" and "fromMin" in d), None)
    if v is None or m is None or st != 204 or eid is None:
        blockiert("AB-03", "Nicht-Arbeitstag", f"Buchung nicht möglich (Status {st})")
    else:
        luca.anfrage("DELETE", f"/api/entries/{eid}")
        n = summe(elena, lu)
        vergleiche("AB-03", "luca: Saldo vorher/mit Buchung/nach Löschen", {"vorher": v["delta"], "mit": m["delta"], "nachher": n["delta"]},
                   {"vorher": 0, "mit": 240, "nachher": 0})

    # AB-04 Pensumwechsel chiara: Sollzeit November 136:00 (10 + 7 Tage zu 8:00)
    s = summe(elena, ch)
    if s is None:
        blockiert("AB-04", "Pensumwechsel chiara", "State nicht lesbar (A5: Pensumwechsel evtl. nicht abbildbar)")
    else:
        vergleiche("AB-04", "chiara: Sollzeit November", {"Sollzeit": s["target"]}, {"Sollzeit": 8160})

    # AB-02 Korrektur 19.11. P-ALPHA 6:00 -> 4:00, Projektsumme und Salden danach
    vor = summe(elena, ay)
    if vor is None:
        blockiert("AB-02", "Ausgangszustand", "Monatswerte fehlen")
        return
    vergleiche("AB-02a", "Vorher: Monat", {"Arbeit": vor["actual"], "Total": vor["actual"] + vor["credit"],
               "Saldo": vor["delta"], "Gleitzeit": vor["balance"]},
               {"Arbeit": 7260, "Total": 8220, "Saldo": 60, "Gleitzeit": 360})
    alpha, beta = projektminuten(samira, "P-ALPHA"), projektminuten(mara, "P-BETA")
    vergleiche("AB-02a", "Vorher: Projektsummen", {"P-ALPHA": alpha, "P-BETA": beta}, {"P-ALPHA": 14640, "P-BETA": 8940})
    _, text = aylin.anfrage("GET", f"/api/state?month={MON}")
    eintrag = next((d for d in alle_dicts(json_oder_text(text))
                    if d.get("day") == "2026-11-19" and d.get("projectId") == G["P-ALPHA"] and "fromMin" in d), None)
    if eintrag is None:
        blockiert("AB-02", "Korrektur 19.11.", "Buchung 19.11. P-ALPHA nicht gefunden")
        return
    st, _ = aylin.anfrage("PUT", f"/api/entries/{eintrag['id']}", {"day": "2026-11-19", "from": "08:00", "to": "12:00",
                                                                   "pause": 0, "projectId": G["P-ALPHA"], "note": "Korrektur"})
    s = summe(elena, ay)
    if s is None:
        blockiert("AB-02b", "Nach Korrektur", "Monatswerte fehlen")
        return
    vergleiche("AB-02b", "Nach Korrektur: Monat", {"Arbeit": s["actual"], "Ferien": s["credit"],
               "Total": s["actual"] + s["credit"], "Sollzeit": s["target"]},
               {"Arbeit": 7140, "Ferien": 960, "Total": 8100, "Sollzeit": 8160})
    nach = {"Korrektur gespeichert (204)": 204 if st == 204 else st,
            "P-ALPHA (samira)": projektminuten(samira, "P-ALPHA"), "P-BETA (mara)": projektminuten(mara, "P-BETA"),
            "Monatssaldo": s["delta"] if s else None, "Gleitzeitsaldo": s["balance"] if s else None}
    vergleiche("AB-02b", "Nach Korrektur: Projektsumme, Monatssaldo, Gleitzeitsaldo", nach,
               {"Korrektur gespeichert (204)": 204, "P-ALPHA (samira)": 14520, "P-BETA (mara)": 8940,
                "Monatssaldo": -60, "Gleitzeitsaldo": 240})

    # AB-07 Monatsabschluss: danach Korrektur abgewiesen, Werte unverändert
    st, text = elena.anfrage("POST", f"/api/people/{ay}/close", {"month": MON, "closed": True})
    if st != 204:
        blockiert("AB-07", "Monatsabschluss", f"Abschluss durch HR nicht möglich: {st} {text[:120]}")
        return
    vorher = T.fingerabdruck(elena, ay)
    st2, text2 = aylin.anfrage("PUT", f"/api/entries/{eintrag['id']}", {"day": "2026-11-19", "from": "08:00", "to": "10:00",
                                                                        "pause": 0, "projectId": G["P-ALPHA"], "note": "Korrektur2"})
    s = summe(elena, ay)
    pruefe("AB-07b", "Sperre und Datenerhalt", st2 == 400 and "abgeschlossenen Monat" in text2
           and vorher == T.fingerabdruck(elena, ay), [st2, text2], "Monat gesperrt, Journal unverändert")
    ist = {"Korrektur abgewiesen (400)": st2, "P-ALPHA": projektminuten(samira, "P-ALPHA"),
           "Monatssaldo": s["delta"] if s else None, "Gleitzeitsaldo": s["balance"] if s else None}
    vergleiche("AB-07", "Nach Abschluss: Korrektur abgewiesen, Werte unverändert", ist,
               {"Korrektur abgewiesen (400)": 400, "P-ALPHA": 14520, "Monatssaldo": -60, "Gleitzeitsaldo": 240})



if __name__ == "__main__":
    test_abrechnung()
    print(json.dumps(T.ERGEBNISSE, ensure_ascii=False, indent=1))
