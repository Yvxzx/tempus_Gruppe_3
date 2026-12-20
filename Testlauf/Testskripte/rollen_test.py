#!/usr/bin/env python3
"""
Tempus 1.1.0 – Rollentests RR-01 bis RR-08 (erlaubte und unzulässige Zugriffe), Risiko R3.
Setzt voraus: befuellung.py ist gelaufen. Ergänzt api_test.py (dort: RR-04/05/06 Kern).
Fremde Buchungen erwarten 400 mit konkreter Ursache, Rollenverbote 403.
Verdachtsfälle V-01 (Administration bewilligt eigenen Antrag) und V-02 (HR ändert Pensum) werden hier gemessen.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import api_test as T  # noqa: E402
from api_test import Sitzung, pruefe, blockiert, json_oder_text, alle_dicts, fingerabdruck, ABWEISUNG, KONFIG  # noqa: E402

NOV, DEZ = "2026-11", "2026-12"


def liste(sitzung, pfad):
    st, text = sitzung.anfrage("GET", pfad)
    return st, text


def projekte(sitzung):
    st, text = liste(sitzung, f"/api/project-report?month={NOV}")
    if st != 200:
        return st, {}
    return st, {d["name"]: d.get("minuten") for d in json.loads(text)["projekte"]}


def abgewiesen(fall, titel, sitzung, methode, pfad, body, pruefhash):
    vor = pruefhash()
    st, text = sitzung.anfrage(methode, pfad, body)
    nach = pruefhash()
    buchung = pfad.startswith("/api/entries/")
    verweigert = (st == 400 and "Buchung nicht gefunden" in text) if buchung else st == 403
    pruefe(fall, titel, verweigert and vor == nach, f"{st} {text[:100]} | {vor} → {nach}",
           "Buchung nicht gefunden (400)" if buchung else "403, Bestand unverändert")
    return st


def test_rollen_erlaubt():
    gen = T.HIER / "ids_generiert.json"
    if not gen.exists():
        for f in ("RR-01", "RR-02", "RR-03", "RR-05x", "RR-07", "RR-08", "V-01", "V-02"):
            blockiert(f, "Rollen", "ids_generiert.json fehlt: befuellung.py zuerst ausführen")
        return
    G = json.loads(gen.read_text(encoding="utf-8"))["alle_ids"]
    PW = KONFIG["passwort"]
    S = {}
    for lg in ("nora.keller", "aylin.yilmaz", "luca.meier", "chiara.bernasconi", "dario.huber", "samira.frei", "mara.vogel",
               "rafael.costa", "jonas.baumann", "elena.rossi", "martina.mueller", "martina.mueller2", "andrea.schmid"):
        S[lg] = Sitzung(lg)
        if not S[lg].anmelden():
            raise RuntimeError(f"Rollenanmeldung fehlgeschlagen für {lg}")

    # RR-01 eigene Zeiten lesen (Ändern: siehe ZE-02)
    for lg in ("nora.keller", "aylin.yilmaz", "luca.meier", "chiara.bernasconi", "dario.huber"):
        if lg in S:
            st, text = liste(S[lg], f"/api/state?month={NOV}")
            state = json.loads(text) if st == 200 else {}
            pruefe(f"RR-01:{lg}", "eigene Zeiten lesen", st == 200 and state["person"]["id"] == G[lg] and isinstance(state["entries"], list), [st, state.get("person")], "200 und eigene ID")

            if st != 200:
                blockiert(f"RR-01:ändern:{lg}", "Eigene Zeit ändern", "Journal nicht lesbar")
                continue
            body = {"day": "2026-11-29", "from": "08:00", "to": "09:00",
                    "pause": 0, "projectId": G["P-GAMMA"], "note": "RR-01"}
            def eigene_zeit():
                code, text = S[lg].anfrage("GET", f"/api/state?month={NOV}")
                if code != 200:
                    raise RuntimeError(f"Journal {lg} nicht lesbar")
                return [e for e in json.loads(text)["entries"] if e["note"] == "RR-01"]
            code, _ = S[lg].anfrage("POST", "/api/entries", body)
            rows = eigene_zeit()
            if code != 204 or len(rows) != 1:
                raise RuntimeError(f"RR-01 {lg}: Testbuchung fehlt oder doppelt")
            path = f"/api/entries/{rows[0]['id']}"
            code, _ = S[lg].anfrage("PUT", path, dict(body, to="09:30"))
            changed = eigene_zeit()
            ok = code == 204 and len(changed) == 1 and changed[0]["toMin"] == 570
            pruefe(f"RR-01:ändern:{lg}", "Eigene Buchung ändern", ok, changed, "Ende 09:30")
            code, _ = S[lg].anfrage("DELETE", path)
            if code != 204 or eigene_zeit():
                raise RuntimeError("RR-01 Ausgangszustand nicht wiederhergestellt")

    # RR-02 Projektleitungen: eigenes Projekt vollständig, fremde Projekte nicht in der Antwort
    for lg, eigen, fremd, soll in (("samira.frei", "P-ALPHA", ("P-BETA", "P-GAMMA"), 14640),
                                    ("mara.vogel", "P-BETA", ("P-ALPHA", "P-GAMMA"), 8940),
                                    ("rafael.costa", "P-GAMMA", ("P-ALPHA", "P-BETA"), 0)):
        if lg in S:
            st, p = projekte(S[lg])
            ok = st == 200 and p == {eigen: soll}
            pruefe(f"RR-02/04:{lg}", f"liest {eigen}, nicht {'/'.join(fremd)}", ok, f"{st} {p}", f"{eigen}={soll} Min, keine fremden Projekte")

    # RR-03 Entwicklungsleitung und HR: Gesamtsicht
    if "jonas.baumann" in S:
        st, p = projekte(S["jonas.baumann"])
        pruefe("RR-03:jonas", "Gesamtübersicht alle Projekte", st == 200 and all(k in p for k in ("P-ALPHA", "P-BETA", "P-GAMMA")), f"{st} {sorted(p)}", "200, alle Projekte")
    for lg in ("elena.rossi", "martina.mueller"):
        if lg in S:
            st, text = liste(S[lg], f"/api/hr/hours?month={NOV}")
            n = len(json_oder_text(text)) if st == 200 else 0
            st2, _ = liste(S[lg], f"/api/hr/slip/{G['aylin.yilmaz']}?month={NOV}")
            pruefe(f"RR-03:{lg}", "Journale/Stunden aller und Lohnblatt lesen", st == 200 and n >= 50 and st2 == 200, f"hours {st} ({n} Personen), slip {st2}", "200, ≥ 50 Personen")

    for lg in ("elena.rossi", "martina.mueller", "andrea.schmid"):
        st, text = liste(S[lg], f"/api/state?month={NOV}&person={G['aylin.yilmaz']}")
        state = json.loads(text) if st == 200 else {}
        urlaub = any(x["von"] == "2026-11-10" and x["status"] == "Bewilligt" for x in state.get("absences", []))
        code, _ = liste(S[lg], f"/api/hr/slip/{G['aylin.yilmaz']}?month={NOV}")
        ok = st == code == 200 and urlaub and state["summary"]["actual"] == 7260
        pruefe("RR-07:journal" if lg == "andrea.schmid" else "RR-03:" + lg,
               "Aylins Journal, Ferien und Lohnblattzugriff", ok, [st, code, urlaub, state.get("summary")],
               "200, 200, bewilligte Ferien und 121 Arbeitsstunden")

    # RR-04 Mitarbeit darf keine Auswertungen: HR-Bericht, Lohnblatt, Projektbericht
    if "nora.keller" in S:
        n = S["nora.keller"]
        h = lambda: fingerabdruck(n)  # noqa: E731
        abgewiesen("RR-04:hr-hours", "nora liest HR-Stundenbericht", n, "GET", f"/api/hr/hours?month={NOV}", None, h)
        abgewiesen("RR-04:slip", "nora liest Lohnblatt von aylin", n, "GET", f"/api/hr/slip/{G['aylin.yilmaz']}?month={NOV}", None, h)
        abgewiesen("RR-04:report", "nora liest Projektbericht", n, "GET", f"/api/project-report?month={NOV}", None, h)
        # RR-05 Löschen und Rollenwechsel
        _, text = S["aylin.yilmaz"].anfrage("GET", f"/api/state?month={NOV}")
        fremd = next((d["id"] for d in alle_dicts(json_oder_text(text)) if "fromMin" in d and "id" in d), None)
        ah = lambda: fingerabdruck(S["elena.rossi"], G["aylin.yilmaz"])  # noqa: E731
        if fremd:
            abgewiesen("RR-05:nora-delete", "nora löscht Buchung von aylin", n, "DELETE", f"/api/entries/{fremd}", None, ah)
            for lg in ("elena.rossi", "andrea.schmid"):
                if lg in S:
                    abgewiesen(f"RR-05:{lg}", f"{lg} ändert Buchung von aylin", S[lg], "PUT", f"/api/entries/{fremd}",
                               {"day": "2026-11-03", "from": "08:00", "to": "09:00", "pause": 0, "projectId": G["P-ALPHA"], "note": "x"}, ah)
        else:
            blockiert("RR-05x", "fremde Buchung", "keine Buchung von aylin gefunden")
    for lg in ("samira.frei", "jonas.baumann"):
        if lg in S:
            abgewiesen(f"RR-05:{lg}-pensum", f"{lg} ändert Pensum von luca", S[lg], "POST", f"/api/people/{G['luca.meier']}/plan",
                       {"since": "2026-12-01", "minutes": [480, 0, 0, 0, 0, 0, 0]}, lambda: fingerabdruck(S["elena.rossi"], G["luca.meier"], DEZ))
    if "aylin.yilmaz" in S:
        a = S["aylin.yilmaz"]
        abgewiesen("RR-05:rolle", "aylin legt Konto mit Rolle HR an", a, "POST", "/api/people",
                   {"name": "X", "login": "rr05.x", "password": PW, "role": "HR", "start": "2026-11-01", "opening": 0, "minutes": [480] * 5 + [0, 0]},
                   lambda: fingerabdruck(S["elena.rossi"], G["aylin.yilmaz"]))
        # eigenen Ferienantrag bewilligen
        st, _ = a.anfrage("POST", "/api/absences", {"von": "2026-12-21", "bis": "2026-12-22", "kind": "Ferien", "note": "RR-05"})
        _, text = a.anfrage("GET", f"/api/state?month={DEZ}")
        aid = next((d["id"] for d in alle_dicts(json_oder_text(text)) if d.get("note") == "RR-05" and d.get("von") == "2026-12-21"), None)
        if aid:
            abgewiesen("RR-08:ferien", "Mitarbeiterin bewilligt fremde Ferien", S["martina.mueller2"],
                       "PUT", f"/api/absences/{aid}", {"status": "Bewilligt"}, lambda: fingerabdruck(a, monat=DEZ))
            vor = fingerabdruck(a, monat=DEZ)
            st, text = a.anfrage("PUT", f"/api/absences/{aid}", {"status": "Bewilligt"})
            pruefe("RR-05:selbst-bewilligen", "aylin bewilligt eigenen Ferienantrag", st in ABWEISUNG and vor == fingerabdruck(a, monat=DEZ), f"{st} {text[:80]}", "abgewiesen")
            a.anfrage("PUT", f"/api/absences/{aid}", {"status": "Zurückgezogen"} if st != 204 else {"status": "Widerrufen"})
        else:
            blockiert("RR-05:selbst-bewilligen", "eigener Antrag", f"Antrag nicht angelegt ({st})")

    # V-02 HR ändert Pensum (Annahme der Matrix: HR darf Pensen ändern, Code erlaubt nur Administration)
    if "elena.rossi" in S:
        st, text = S["elena.rossi"].anfrage("POST", f"/api/people/{G['luca.meier']}/plan",
                                            {"since": "2026-12-01", "minutes": [480, 480, 0, 480, 0, 0, 0]})
        pruefe("V-02", "HR ändert Pensum (Rollenmatrix mit Stern: Annahme klären)", st == 204, f"{st} {text[:80]}",
               "Ist wird protokolliert: 204 = HR darf, 403 = nur Administration (Niedrig, Auftraggeber klärt)")

    # RR-07 Administration: Lesen, Verwalten, fremde Buchung ändern abgewiesen. V-01: eigenen Antrag bewilligen
    if "andrea.schmid" in S:
        an = S["andrea.schmid"]
        st, text = liste(an, f"/api/hr/hours?month={NOV}")
        pruefe("RR-07:lesen", "andrea liest Journale/Stunden aller", st == 200 and len(json_oder_text(text)) >= 50, st, "200, ≥ 50 Personen")
        st1, _ = an.anfrage("POST", "/api/projects", {"name": "P-TEST-RR07"})
        st2, _ = an.anfrage("POST", "/api/people", {"name": "Test RR07", "login": "rr07.test", "password": PW, "role": "Mitarbeit",
                                                    "start": "2026-11-01", "opening": 0, "minutes": [480] * 5 + [0, 0]})
        pruefe("RR-07:verwalten", "andrea legt Testprojekt und Testkonto an", st1 == st2 == 204, f"Projekt {st1}, Konto {st2}", "zweimal 204")
        st, _ = an.anfrage("POST", "/api/absences", {"von": "2026-12-23", "bis": "2026-12-23", "kind": "Ferien", "note": "V-01"})
        _, text = an.anfrage("GET", f"/api/state?month={DEZ}")
        aid = next((d["id"] for d in alle_dicts(json_oder_text(text)) if d.get("note") == "V-01" and d.get("von") == "2026-12-23"), None)
        if aid:
            st, text = an.anfrage("PUT", f"/api/absences/{aid}", {"status": "Bewilligt"})
            pruefe("V-01", "Administration bewilligt eigenen Ferienantrag (Soll: abgewiesen)", st in ABWEISUNG, f"{st} {text[:80]}",
                   "400/403. 204 = Fehler (Hoch bis Kritisch: Selbstbewilligung)")
            if st == 204:
                an.anfrage("PUT", f"/api/absences/{aid}", {"status": "Widerrufen"})
            else:
                an.anfrage("PUT", f"/api/absences/{aid}", {"status": "Zurückgezogen"})
        else:
            blockiert("V-01", "Selbstbewilligung", f"Antrag nicht angelegt ({st})")

    # RR-08 namensgleiche Konten: HR-Funktionen für martina.mueller2 verboten, Tageswerte je Konto korrekt
    if "martina.mueller2" in S:
        m2 = S["martina.mueller2"]
        abgewiesen("RR-08:hr-funktion", "martina.mueller2 ruft HR-Bericht auf", m2, "GET", f"/api/hr/hours?month={DEZ}", None,
                   lambda: fingerabdruck(m2, None, DEZ))
    if "elena.rossi" in S:
        soll = {"stefan.meier": 180, "stefan.meier2": 300, "martina.mueller2": 120, "martina.mueller": 0}
        ist = {}
        for lg in soll:
            _, text = S["elena.rossi"].anfrage("GET", f"/api/state?person={G[lg]}&month={DEZ}")
            tag = next((d for d in alle_dicts(json_oder_text(text)) if d.get("day") == "2026-12-07" and "arbeit" in d), None)
            ist[lg] = tag["arbeit"] if tag else None
        pruefe("RR-08:tageswerte", "Tageswerte 7.12. je Konto (gleicher Anzeigename)", ist == soll, str(ist), str(soll))


if __name__ == "__main__":
    test_rollen_erlaubt()
    print(json.dumps(T.ERGEBNISSE, ensure_ascii=False, indent=1))
