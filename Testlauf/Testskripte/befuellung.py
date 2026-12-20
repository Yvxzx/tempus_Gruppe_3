#!/usr/bin/env python3
"""
Tempus 1.1.0 – Befüllungsskript (Konzept Abschnitt 5, «Datenhaltung und Ausgangszustand»)

Variante A aus F13: legt die Konten aus Anhang A in der LOKALEN Kopie der Demodatenbank an
und erzeugt die Ausgangsbuchungen. Läuft nur gegen 127.0.0.1.

Voraussetzung: frisch zurückgesetzte Demodatenbank (Konzept Abschnitt 5), Instanz läuft,
konfig.json vorhanden (siehe api_test.py) mit zusätzlich  "konten": {"admin": "admin", ...}.
Das Demo-Konto «admin» (Rolle Administration) legt die Konten an.

Ablauf:
  1. Projekte P-ALPHA, P-BETA, P-GAMMA, P-LAST anlegen
  2. 50 Konten aus konten_anhang_a.csv anlegen (Eintritt 1.11.2026, Wochenplan aus Pensum)
  3. Pensumwechsel chiara.bernasconi ab 16.11. (Mo–Mi), Projektleitungen setzen
  4. November-Ausgangsbuchungen für nora, aylin, luca; Ferien aylin (Antrag aylin, Bewilligung HR)
  5. Dezember (RR-08): 7.12. stefan.meier 3:00, stefan.meier2 5:00, martina.mueller2 2:00 auf P-GAMMA
  6. Referenzexport (nur lesen) nach ./referenz/ und Kontrolle der Sollwerte
  7. ids_generiert.json (wird von api_test.py automatisch gelesen)

Alle Buchungen legt die Person selbst an (Konzept: nur die Person darf buchen).
Ids werden aus Vorher-Nachher-Differenz der Personenliste gelesen, nicht geraten.
"""
import csv
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from api_test import Sitzung, KONFIG, BASIS, json_oder_text  # noqa: E402

HIER = pathlib.Path(__file__).resolve().parent
PW = KONFIG["passwort"]
START = "2026-11-01"   # Eintritt 1.11.: sonst rechnet die App alle früheren Arbeitstage als Minus in den Gleitzeitsaldo
START_DARIO = "2026-10-01"  # dario braucht den 25.10. für AB-05 (e), Buchungen vor Eintritt sind gesperrt
IDS = {}


def muss(status, text, was):
    if status not in (200, 204):
        sys.exit(f"ABBRUCH bei {was}: HTTP {status} {text[:200]}")


def woche(pct, tage=None):
    """Sieben Tageswerte (Mo..So) in Minuten. 100 % = 40 h = 5 x 480."""
    if tage is not None:
        return [480 if i in tage else 0 for i in range(7)]
    rest, out = pct * 24, []          # 1 % = 24 Minuten pro Woche
    for _ in range(7):
        m = min(480, rest); out.append(m); rest -= m
    return out


def arbeitstage(jahr, monat, wochentage):
    d = datetime.date(jahr, monat, 1)
    while d.month == monat:
        if d.weekday() in wochentage:
            yield d
        d += datetime.timedelta(days=1)


def personenliste(admin):
    st, text = admin.anfrage("GET", "/api/hr/hours?month=2026-12")
    muss(st, text, "Personenliste")
    return {p["id"]: p["name"] for p in json_oder_text(text)}


def alle_dicts(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from alle_dicts(v)
    elif isinstance(x, list):
        for v in x:
            yield from alle_dicts(v)


def main():
    admin = Sitzung(KONFIG["konten"].get("admin", "admin"))
    if not admin.anmelden():
        sys.exit("Anmeldung admin fehlgeschlagen")

    # 1 Projekte
    for name in ("P-ALPHA", "P-BETA", "P-GAMMA", "P-LAST"):
        st, text = admin.anfrage("POST", "/api/projects", {"name": name})
        if st not in (204, 400):          # 400 = «Projektname bereits vorhanden», ok bei Wiederholung
            muss(st, text, f"Projekt {name}")
    st, text = admin.anfrage("GET", "/api/project-report?month=2026-11")
    muss(st, text, "Projektliste")
    for d in alle_dicts(json_oder_text(text)):
        if d.get("name") in ("P-ALPHA", "P-BETA", "P-GAMMA", "P-LAST") and "id" in d:
            IDS[d["name"]] = d["id"]
    if len(IDS) < 4:
        sys.exit(f"Projekt-Ids nicht lesbar: {IDS}. Antwortformat von /api/project-report prüfen.")

    # 2 Konten
    zeilen = list(csv.DictReader(open(HIER / "konten_anhang_a.csv", encoding="utf-8"), delimiter=";"))
    vorhanden = personenliste(admin)
    for z in zeilen:
        pct = int(z["pensum"]); lg = z["login"]
        tage = {"luca.meier": {0, 1, 3}}.get(lg)           # Mo, Di, Do
        konto = {"name": z["name"], "login": lg, "password": PW, "role": z["rolle"], "start": START_DARIO if lg == "dario.huber" else START,
                 "opening": 300 if lg == "aylin.yilmaz" else 0, "minutes": woche(pct, tage)}
        st, text = admin.anfrage("POST", "/api/people", konto)
        muss(st, text, f"Konto {lg}")
        neu = personenliste(admin)
        diff = set(neu) - set(vorhanden)
        if len(diff) != 1:
            sys.exit(f"Id für {lg} nicht eindeutig: {diff}")
        IDS[lg] = diff.pop(); vorhanden = neu
    print(f"{len(zeilen)} Konten angelegt")

    # 3 Pensumwechsel und Projektleitungen
    st, text = admin.anfrage("POST", f"/api/people/{IDS['chiara.bernasconi']}/plan",
                             {"since": "2026-11-16", "minutes": woche(60, {0, 1, 2})})
    if st not in (200, 204):
        print(f"WARNUNG A5: Pensumwechsel nicht möglich ({st}) -> AB-04 blockiert")
    for leiter, projekt in (("samira.frei", "P-ALPHA"), ("mara.vogel", "P-BETA"), ("rafael.costa", "P-GAMMA")):
        st, text = admin.anfrage("PUT", f"/api/projects/{IDS[projekt]}/lead", {"personId": IDS[leiter]})
        muss(st, text, f"Projektleitung {projekt}")

    def buche(login, tag, von, bis, projekt, notiz="Basis"):
        s = SITZ[login]
        st, text = s.anfrage("POST", "/api/entries", {"day": tag.isoformat(), "from": von, "to": bis,
                                                       "pause": 0, "projectId": IDS[projekt], "note": notiz})
        muss(st, text, f"Buchung {login} {tag}")

    SITZ = {}
    for lg in ("nora.keller", "aylin.yilmaz", "luca.meier", "stefan.meier", "stefan.meier2", "martina.mueller2"):
        SITZ[lg] = Sitzung(lg)
        if not SITZ[lg].anmelden():
            sys.exit(f"Anmeldung {lg} fehlgeschlagen")
    hr = Sitzung(KONFIG["konten"].get("elena", "elena.rossi"))
    if not hr.anmelden():
        sys.exit("Anmeldung HR fehlgeschlagen")

    # 4 November
    for t in arbeitstage(2026, 11, {0, 1, 2, 3, 4}):                        # nora: 21 x 8:00 P-ALPHA
        buche("nora.keller", t, "08:00", "16:00", "P-ALPHA")
    ay = SITZ["aylin.yilmaz"]
    st, text = ay.anfrage("POST", "/api/absences", {"von": "2026-11-10", "bis": "2026-11-11",
                                                     "kind": "Ferien", "note": "Basis"})
    muss(st, text, "Ferienantrag aylin")
    st, text = ay.anfrage("GET", "/api/state?month=2026-11")
    muss(st, text, "State aylin")
    antrag = [d for d in alle_dicts(json_oder_text(text)) if d.get("von") == "2026-11-10"]
    if not antrag:
        sys.exit("Ferienantrag in State nicht gefunden")
    st, text = hr.anfrage("PUT", f"/api/absences/{antrag[0]['id']}", {"status": "Bewilligt"})
    muss(st, text, "Bewilligung HR")
    for t in arbeitstage(2026, 11, {0, 1, 2, 3}):                            # aylin: 17 Mo–Do, minus 2 Ferientage
        if t.day in (10, 11):
            continue
        if t.day == 19:
            buche("aylin.yilmaz", t, "08:00", "14:00", "P-ALPHA"); buche("aylin.yilmaz", t, "14:30", "17:30", "P-BETA")
        else:
            buche("aylin.yilmaz", t, "08:00", "13:00", "P-ALPHA"); buche("aylin.yilmaz", t, "13:30", "16:30", "P-BETA")
    for t in arbeitstage(2026, 11, {0, 1, 3}):                               # luca: 13 x 8:00 P-BETA
        buche("luca.meier", t, "08:00", "16:00", "P-BETA")

    # 5 Dezember (RR-08)
    d7 = datetime.date(2026, 12, 7)
    buche("stefan.meier", d7, "08:00", "11:00", "P-GAMMA", "RR-08")
    buche("stefan.meier2", d7, "08:00", "13:00", "P-GAMMA", "RR-08")
    buche("martina.mueller2", d7, "08:00", "10:00", "P-GAMMA", "RR-08")

    # 6 Referenzexport (nur lesen) und Kontrolle
    ref = HIER / "referenz"; ref.mkdir(exist_ok=True)
    for name, pfad in (("stunden_2026-11", "/api/hr/hours?month=2026-11"),
                       ("projekte_2026-11", "/api/project-report?month=2026-11"),
                       ("stunden_2026-12", "/api/hr/hours?month=2026-12")):
        st, text = admin.anfrage("GET", pfad)
        muss(st, text, name)
        (ref / f"{name}.json").write_text(text, encoding="utf-8")
    st, text = admin.anfrage("GET", "/api/hr/hours?month=2026-11")
    soll = {"Nora Keller": 168 * 60, "Aylin Yilmaz": 121 * 60, "Luca Meier": 104 * 60}
    for p in json_oder_text(text):
        if p["name"] in soll:
            ist = p["sum"]["actual"]
            print(f"Kontrolle {p['name']}: {ist} Min, Soll {soll[p['name']]} -> {'OK' if ist == soll[p['name']] else 'ABWEICHUNG'}")

    # 7 Ids für api_test.py
    st, text = SITZ["aylin.yilmaz"].anfrage("GET", "/api/state?month=2026-11")
    fremd = [d["id"] for d in alle_dicts(json_oder_text(text)) if "fromMin" in d and "id" in d]
    ids_out = {"projekt_gamma_id": IDS["P-GAMMA"], "ids": {
        "aylin_id": IDS["aylin.yilmaz"], "stefan_id": IDS["stefan.meier"], "stefan2_id": IDS["stefan.meier2"],
        "fremde_buchung_id": fremd[0] if fremd else 0}, "alle_ids": IDS}
    (HIER / "ids_generiert.json").write_text(json.dumps(ids_out, indent=1), encoding="utf-8")
    print("Fertig. Referenzexport in ./referenz/, Ids in ids_generiert.json")


if __name__ == "__main__":
    main()
