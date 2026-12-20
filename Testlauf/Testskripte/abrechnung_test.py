#!/usr/bin/env python3
"""
Tempus 1.1.0 – Abrechnungstests AB-01 bis AB-04, AB-07 (Konzept Abschnitt 5/6, Risiko R1).
Setzt voraus: befuellung.py ist gelaufen (ids_generiert.json). Reihenfolge: AB-01, AB-03, AB-04, AB-02, AB-07.
AB-02 und AB-07 verändern die Daten -> danach Datenbank zurücksetzen (Konzept Abschnitt 5).

Feldzuordnung (aus dem Code: Summe(Carry, Actual, Target, Credit, Planned, Delta, Balance)):
  gearbeitet = actual, Ferien = credit, Monatstotal = actual+credit, Sollzeit = target,
  Monatssaldo = delta, Gleitzeitsaldo = balance. Alle Werte in Minuten, Soll = nachgerechnet (Konzept Abschnitt 5).
AB-05 (Mitternacht, Zeitumstellung) ist manuell, AB-06 hängt an F13 (Demodaten haben andere Konten).
"""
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
    text = ", ".join(f"{k}={hm(ist[k]) if ist.get(k) is not None else 'fehlt'}" for k in soll)
    pruefe(fall, titel, not diffs, text + ("" if not diffs else f" | ABWEICHUNG (ist,soll in Min): {diffs}"),
           ", ".join(f"{k}={hm(v)}" for k, v in soll.items()))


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
    st2, text2 = aylin.anfrage("PUT", f"/api/entries/{eintrag['id']}", {"day": "2026-11-19", "from": "08:00", "to": "10:00",
                                                                        "pause": 0, "projectId": G["P-ALPHA"], "note": "Korrektur2"})
    s = summe(elena, ay)
    ist = {"Korrektur abgewiesen (400)": st2, "P-ALPHA": projektminuten(samira, "P-ALPHA"),
           "Monatssaldo": s["delta"] if s else None, "Gleitzeitsaldo": s["balance"] if s else None}
    vergleiche("AB-07", "Nach Abschluss: Korrektur abgewiesen, Werte unverändert", ist,
               {"Korrektur abgewiesen (400)": 400, "P-ALPHA": 14520, "Monatssaldo": -60, "Gleitzeitsaldo": 240})
    blockiert("AB-05", "Mitternacht/Zeitumstellung", "manueller Fall, siehe Konzept AB-05")
    blockiert("AB-06", "Stichprobe aus Demodatenbank", "hängt von F13: Konten der Demodatenbank haben andere Logins; manuell nachrechnen")


if __name__ == "__main__":
    test_abrechnung()
    print(json.dumps(T.ERGEBNISSE, ensure_ascii=False, indent=1))
