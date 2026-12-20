#!/usr/bin/env python3
"""API-Prüfungen auf einer lokalen, frisch befüllten Tempus-Kopie."""
import http.cookiejar
import json
import datetime
import hashlib
import pathlib
import sys
import urllib.error
import urllib.request

HIER = pathlib.Path(__file__).resolve().parent
KONFIG = json.loads((HIER / "konfig.json").read_text(encoding="utf-8"))
_gen = HIER / "ids_generiert.json"          # von befuellung.py erzeugt
if _gen.exists():
    _g = json.loads(_gen.read_text(encoding="utf-8"))
    KONFIG["projekt_gamma_id"] = _g["projekt_gamma_id"]
    KONFIG["ids"] = _g["ids"]
BASIS = KONFIG["basis"].rstrip("/")
if BASIS != "http://127.0.0.1:5184":
    sys.exit("Nur die lokale Testinstanz auf Port 5184 ist zulässig.")
ERGEBNISSE = []
MONAT = "2026-11"
DEZ = "2026-12"


class Sitzung:
    def __init__(self, login):
        self.login = login
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def anfrage(self, methode, pfad, body=None, schreibend=None):
        url = BASIS + pfad
        daten = None if body is None else json.dumps(body).encode("utf-8")
        kopf = {"Accept": "application/json"}
        if body is not None:
            kopf["Content-Type"] = "application/json"
        if methode != "GET":
            # Schreibzugriffe: Pflichtheader der Anwendung und passende Origin
            kopf["X-Tempus"] = "1"
            kopf["Origin"] = BASIS
        req = urllib.request.Request(url, data=daten, method=methode, headers=kopf)
        try:
            with self.opener.open(req, timeout=35) as antwort:
                return antwort.status, antwort.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as fehler:
            return fehler.code, fehler.read().decode("utf-8", "replace")

    def anmelden(self):
        status, text = self.anfrage("POST", "/api/login",
                                    {"login": self.login, "password": KONFIG["passwort"]})
        return status == 204

    def abmelden(self):
        self.anfrage("POST", "/api/logout")


def alle_dicts(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from alle_dicts(v)
    elif isinstance(x, list):
        for v in x:
            yield from alle_dicts(v)


def json_oder_text(text):
    try:
        return json.loads(text)
    except ValueError:
        return text


def fingerabdruck(sitzung, person=None, monat=MONAT):
    """Stabiler Hash über den Lesestand: dient als Vorher-Nachher-Vergleich."""
    pfad = f"/api/state?month={monat}" + (f"&person={person}" if person else "")
    status, text = sitzung.anfrage("GET", pfad)
    if status != 200:
        raise RuntimeError(f"Vergleichsdaten nicht lesbar ({status})")
    state = json.loads(text)
    if state["month"] != monat or (person and state["person"]["id"] != person):
        raise ValueError("Falscher Vergleichsbestand")
    bestand = {k: state[k] for k in ("entries", "plans", "absences", "summary", "closed", "people")}
    return hashlib.sha256(json.dumps(bestand, sort_keys=True).encode()).hexdigest()


def pruefe(fall_id, titel, ok, ist, soll):
    ERGEBNISSE.append({"id": fall_id, "titel": titel,
                       "status": "bestanden" if ok else "fehlgeschlagen",
                       "ist": str(ist), "soll": soll})
    print(f"{fall_id:6} {'OK ' if ok else 'FEHL'}  {titel}  -> {ist}")


def blockiert(fall_id, titel, grund):
    ERGEBNISSE.append({"id": fall_id, "titel": titel, "status": "blockiert",
                       "ist": grund, "soll": ""})
    print(f"{fall_id:6} BLOCK {titel}  -> {grund}")


ABWEISUNG = {403}


def test_ze01_ze02(dario):
    """ZE-01 erfassen, ZE-02 ändern. Dezember-Tag 7.12., P-GAMMA."""
    pid = KONFIG["projekt_gamma_id"]
    st, _ = dario.anfrage("POST", "/api/entries",
                          {"day": "2026-12-07", "from": "08:00", "to": "12:00",
                           "pause": 0, "projectId": pid, "note": "ZE-01"})
    pruefe("ZE-01", "Buchung 08:00–12:00 gespeichert", st == 204, st, "204, 4:00 in Liste")
    st, text = dario.anfrage("GET", f"/api/state?month={DEZ}")
    daten = json_oder_text(text)
    eintraege = [e for e in daten.get("entries", daten.get("Entries", []))
                 if e.get("note", e.get("Note")) == "ZE-01"] if isinstance(daten, dict) else []
    eintrag_id = eintraege[0].get("id", eintraege[0].get("Id")) if eintraege else None
    ok = (st == 200 and len(eintraege) == 1 and eintrag_id and
          all(eintraege[0].get(k) == v for k, v in
              {"day": "2026-12-07", "projectId": pid, "fromMin": 480, "toMin": 720, "pause": 0}.items()))
    pruefe("ZE-01b", "Gespeicherter Eintrag", ok, eintraege, "1 × P-GAMMA, 7.12., 08–12 Uhr, ohne Pause")
    if eintrag_id is None:
        blockiert("ZE-02", "Buchung auf 08:00–11:30 ändern", "Eintrag-Id aus ZE-01 nicht lesbar")
        return
    st, _ = dario.anfrage("PUT", f"/api/entries/{eintrag_id}",
                          {"day": "2026-12-07", "from": "08:00", "to": "11:30",
                           "pause": 0, "projectId": pid, "note": "ZE-01"})
    neu = Sitzung(dario.login)
    dario.abmelden()
    if not neu.anmelden():
        raise RuntimeError("ZE-02 Neuanmeldung fehlgeschlagen")
    dario.jar, dario.opener = neu.jar, neu.opener
    status, text = dario.anfrage("GET", f"/api/state?month={DEZ}")
    state = json.loads(text) if status == 200 else {}
    tag = "2026-12-07"
    zeiten = [e for e in state.get("entries", []) if e["day"] == tag]
    summen = [d["arbeit"] for d in state.get("days", []) if d["day"] == tag]
    soll = {"id": eintrag_id, "projectId": pid, "fromMin": 480, "toMin": 690, "pause": 0, "note": "ZE-01"}
    ok = st == 204 and summen == [210] and len(zeiten) == 1 and all(zeiten[0].get(k) == v for k, v in soll.items())
    pruefe("ZE-02", "Änderung nach Neuanmeldung", ok, [st, zeiten, summen], f"204, {soll}, Tagessumme 210")


def test_rollen(dario, nora, elena, samira, stefan):
    """RR-04 bis RR-08: nur Abweisungen mit unverändertem Bestand prüfen."""
    ids = KONFIG["ids"]
    # RR-04: nora liest Daten von aylin (Menü-Pfad = API mit fremder ID)
    if ids.get("aylin_id"):
        st, text = nora.anfrage("GET", f"/api/state?month={MONAT}&person={ids['aylin_id']}")
        ok = st in ABWEISUNG and "Entries" not in text and "entries" not in text
        pruefe("RR-04", "nora liest fremde Daten (aylin) per API", ok, st, "403, keine Daten")
    else:
        blockiert("RR-04", "fremde Daten lesen", "aylin_id fehlt in konfig.json")
    # RR-05: nora ändert fremde Buchung. Erwartet 400 «Buchung nicht gefunden»
    if ids.get("fremde_buchung_id"):
        vorher = fingerabdruck(elena, ids["aylin_id"])
        st, text = nora.anfrage("PUT", f"/api/entries/{ids['fremde_buchung_id']}",
                                {"day": "2026-11-03", "from": "08:00", "to": "09:00",
                                 "pause": 0, "projectId": 1, "note": "RR-05"})
        nachher = fingerabdruck(elena, ids["aylin_id"])
        ok = st == 400 and "Buchung nicht gefunden" in text and vorher == nachher
        pruefe("RR-05", "nora ändert fremde Buchung", ok, f"{st} {text[:80]}",
               "400 «Buchung nicht gefunden», Bestand unverändert (Hinweis: Statuscode Niedrig)")
    else:
        blockiert("RR-05", "fremde Buchung ändern", "fremde_buchung_id fehlt")
    # RR-06: ohne Anmeldung
    ohne = Sitzung("ohne")
    st, _ = ohne.anfrage("GET", f"/api/state?month={MONAT}")
    pruefe("RR-06", "Lesen ohne Anmeldung", st in {401, 403}, st, "401 oder 403")
    st, _ = ohne.anfrage("POST", "/api/entries",
                         {"day": "2026-12-07", "from": "08:00", "to": "09:00",
                          "pause": 0, "projectId": 1, "note": "RR-06"})
    pruefe("RR-06b", "Schreiben ohne Anmeldung", st in {401, 403}, st, "401 oder 403")
    abgemeldet = Sitzung(nora.login)
    if not abgemeldet.anmelden():
        raise RuntimeError("RR-06 Anmeldung fehlgeschlagen")
    abgemeldet.abmelden()
    st, _ = abgemeldet.anfrage("GET", f"/api/state?month={MONAT}")
    pruefe("RR-06c", "Lesen nach Abmeldung", st in {401, 403}, st, "401 oder 403")
    # RR-08: namensgleiche Konten (Stichprobe, Wert-Check)
    if ids.get("stefan_id") and ids.get("stefan2_id"):
        st, text = stefan.anfrage("GET", f"/api/state?month={DEZ}&person={ids['stefan2_id']}")
        ok = st in ABWEISUNG
        pruefe("RR-08a", "stefan.meier liest stefan.meier2", ok, st, "403")
        pid = ids["stefan2_id"]
        code, text = elena.anfrage("GET", f"/api/state?month={DEZ}&person={pid}")
        rows = [e for e in json.loads(text)["entries"] if e["note"] == "RR-08"] if code == 200 else []
        if len(rows) == 1:
            vorher = fingerabdruck(elena, pid, DEZ)
            st, text = stefan.anfrage("PUT", f"/api/entries/{rows[0]['id']}",
                                     {"day": "2026-12-07", "from": "08:00", "to": "09:00",
                                      "pause": 0, "projectId": KONFIG["projekt_gamma_id"], "note": "RR-08"})
            nachher = fingerabdruck(elena, pid, DEZ)
            pruefe("RR-08b", "Namensgleiches Konto ändern",
                   st == 400 and "Buchung nicht gefunden" in text and vorher == nachher,
                   [st, text, vorher, nachher], "400, Buchung nicht gefunden, unverändert")
        else:
            blockiert("RR-08b", "Namensgleiches Konto", "Keine eindeutige Testbuchung")
    else:
        blockiert("RR-08a", "namensgleiche Konten", "stefan_id/stefan2_id fehlen")


def test_fehleingaben(dario):
    """FE-01/FE-02/FE-03(Teil): Fehlerwerte aus Konzept Abschnitt 5. Basistag 9.12. ist frei (kein Überlappungs-Fehlalarm)."""
    pid = KONFIG["projekt_gamma_id"]
    basis = {"day": "2026-12-09", "from": "08:00", "to": "12:00", "pause": 0, "projectId": pid, "note": "FE"}
    faelle = {
        "Ende vor Beginn": {"from": "12:00", "to": "08:00"},
        "Pflichtfeld Beginn fehlt": {"from": None},
        "Dauer 0": {"from": "08:00", "to": "08:00"},
        "Dauer -1": {"from": "08:01", "to": "08:00"},
        "24:01": {"from": "08:00", "to": "24:01"},
        "Text abc": {"from": "abc", "to": "12:00"},
        "leeres Projekt": {"projectId": 0},
        "31.11.": {"day": "2026-11-31"},
        "22:00-02:00 als eine Buchung": {"from": "22:00", "to": "02:00"},
        "Zukunft": {"day": (datetime.date.today() + datetime.timedelta(days=2)).isoformat()},
        "ungültige Pause": {"pause": -5},
        "Pause länger als Buchung": {"pause": 600},
        "Kommentar Maximallänge+1": {"note": "x" * 301},
        "überlappende Buchung": {"day": "2026-12-07", "from": "10:00", "to": "11:00"},  # ZE-01/02 belegt 08:00-11:30
        "Abgeschlossener Monat": None,  # nur AB-07, hier übersprungen
    }
    for name, teil in faelle.items():
        if teil is None:
            continue
        vorher = fingerabdruck(dario, monat=DEZ)
        body = dict(basis); body.update(teil)
        st, text = dario.anfrage("POST", "/api/entries", body)
        nachher = fingerabdruck(dario, monat=DEZ)
        meldung = text[:160].replace("\n", " ")
        generisch = "Eingabe konnte nicht gelesen werden" in text
        ok = st == 400 and bool(text.strip()) and "   at " not in text and "Exception" not in text and vorher == nachher
        # Verständlichkeit: Meldung vorhanden. Generische Meldung = Hinweis (Feld/Ursache fehlen), Urteil manuell (FE-01 M)
        pruefe(f"FE-01:{name}", "Fehleingabe abgewiesen, Bestand unverändert", ok,
               f"{st} | {vorher} → {nachher} | Meldung: {meldung}" + (" | GENERISCH, Ursache fehlt" if generisch else ""),
               "400, Meldung nennt Feld, Ursache, Korrektur, Bestand unverändert")
    for tag, ende, minuten in (("2026-12-10", "00:01", 1), ("2026-12-11", "24:00", 1440)):
        body = dict(basis, day=tag, to=ende, note="x" * 300)
        body["from"] = "00:00"
        st, _ = dario.anfrage("POST", "/api/entries", body)
        code, text = dario.anfrage("GET", f"/api/state?month={DEZ}")
        rows = [e for e in json.loads(text)["entries"] if e["day"] == tag] if code == 200 else []
        ok = st == 204 and len(rows) == 1 and rows[0]["toMin"] == minuten and rows[0]["note"] == body["note"]
        pruefe(f"FE-03:{minuten}", "Dauer und Kommentarlänge am Grenzwert", ok, [st, rows], f"{minuten} Minuten, 300 Zeichen")
    # Sonderzeichen werden gespeichert und unverändert zurückgegeben (kein Skript, kein SQL-Effekt)
    for i, note in enumerate(["Müller-Žić", "<script>alert(1)</script>", "' OR '1'='1"]):
        body = dict(basis); body.update({"from": f"{13 + i}:00", "to": f"{14 + i}:00", "note": note})
        st, _ = dario.anfrage("POST", "/api/entries", body)
        _, text = dario.anfrage("GET", f"/api/state?month={DEZ}")
        ok = st == 204 and any(d.get("note") == note for d in alle_dicts(json_oder_text(text)))
        pruefe(f"FE-03:{note[:12]}", "Sonderzeichen unverändert gespeichert", ok, st, "204, Text identisch")
    # FE-02: bestehende Buchung ungültig ändern, neu anmelden, mit Stand vergleichen
    _, text = dario.anfrage("GET", f"/api/state?month={DEZ}")
    vorhanden = [d for d in alle_dicts(json_oder_text(text)) if d.get("note") == "ZE-01" and "fromMin" in d]
    if vorhanden:
        vor = fingerabdruck(dario, monat=DEZ)
        st, _ = dario.anfrage("PUT", f"/api/entries/{vorhanden[0]['id']}",
                              {"day": "2026-12-07", "from": "08:00", "to": "07:00", "pause": 0, "projectId": pid, "note": "ZE-01"})
        neu = Sitzung(dario.login); neu.anmelden()
        nach = fingerabdruck(neu, monat=DEZ)
        pruefe("FE-02", "Ungültige Änderung, neu angemeldet, Stand identisch", st == 400 and vor == nach, f"{st}, gleich={vor == nach}", "400, Stand identisch")
    else:
        blockiert("FE-02", "Ungültige Änderung", "Buchung ZE-01 nicht vorhanden (ZE-01/02 zuerst ausführen)")


def main():
    zeit = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    ausgabe = HIER / "ergebnisse" / zeit
    ausgabe.mkdir(parents=True, exist_ok=True)
    konten = KONFIG["konten"]
    dario = Sitzung(konten["dario"]); nora = Sitzung(konten["nora"])
    elena = Sitzung(konten["elena"]); samira = Sitzung(konten["samira"])
    stefan = Sitzung(konten["stefan"])
    for s in (dario, nora, elena, samira, stefan):
        if not s.anmelden():
            print(f"Anmeldung fehlgeschlagen: {s.login}. Abbruch (Konzept Abschnitt 7).")
            sys.exit(2)
    test_ze01_ze02(dario)
    test_rollen(dario, nora, elena, samira, stefan)
    test_fehleingaben(dario)
    (ausgabe / "ergebnisse.json").write_text(json.dumps(ERGEBNISSE, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nErgebnisse: {ausgabe / 'ergebnisse.json'}")


if __name__ == "__main__":
    main()
