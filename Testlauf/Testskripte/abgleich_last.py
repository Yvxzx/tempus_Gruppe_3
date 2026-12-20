#!/usr/bin/env python3
"""
Lastabgleich (Konzept Abschnitt 4): «0 verlorene und 0 doppelte Buchungen».
Vergleicht nach einem k6-Lauf die Zahl der bestätigten Speicherungen (Zähler `bestaetigt` aus
ergebnisse_<LAUF>.json) mit den gespeicherten Datensätzen (Notiz «LAST», November) aller Konten.
Aufruf:  python abgleich_last.py ergebnisse_LA-01.json [LA-01|LA-02]
Hinweis: Datenbank vor dem Lauf zurücksetzen und befuellung.py ausführen, sonst sind Altbestände dabei.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import api_test as T  # noqa: E402


def main():
    if len(sys.argv) < 2:
        sys.exit("Aufruf: python abgleich_last.py ergebnisse_LA-01.json [LA-01|LA-02]")
    summary = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    lauf = sys.argv[2] if len(sys.argv) > 2 else "LA-01"
    bestaetigt = int(summary["metrics"]["bestaetigt"]["values"]["count"])
    konten = json.loads((T.HIER / "konten.json").read_text(encoding="utf-8"))
    konten = [k for k in konten if lauf == "LA-02" or k["la01"]]
    gespeichert, doppelt = 0, []
    for k in konten:
        s = T.Sitzung(k["login"])
        if not s.anmelden():
            T.blockiert(f"{lauf}:abgleich:{k['login']}", "Anmeldung", "fehlgeschlagen")
            continue
        _, text = s.anfrage("GET", "/api/state?month=2026-11")
        eintraege = [d for d in T.alle_dicts(T.json_oder_text(text)) if d.get("note") == "LAST" and "fromMin" in d]
        gespeichert += len(eintraege)
        gesehen = set()
        for e in eintraege:
            schluessel = (e["day"], e["fromMin"], e["toMin"])
            if schluessel in gesehen:
                doppelt.append((k["login"], schluessel))
            gesehen.add(schluessel)
    ok = bestaetigt == gespeichert and not doppelt
    T.pruefe(f"{lauf}:abgleich", "bestätigte Speicherungen = gespeicherte Datensätze, keine Doppelten", ok,
             f"bestätigt {bestaetigt}, gespeichert {gespeichert}, Doppelte {doppelt}", "gleich, 0 Doppelte")
    out = pathlib.Path(sys.argv[1]).with_name(f"abgleich_{lauf}.json")
    out.write_text(json.dumps(T.ERGEBNISSE, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
