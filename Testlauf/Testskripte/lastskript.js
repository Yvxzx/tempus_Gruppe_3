// Tempus 1.1.0 – Lastskript (k6). Konzept Abschnitt 4, LA-01 bis LA-03.
// Nur gegen die LOKALE Instanz. Vor und nach jedem Lauf Datenbank zurücksetzen.
// Start (Beispiel): k6 run -e BASIS=http://127.0.0.1:5184 -e PW=... -e LAUF=LA-01 lastskript.js
// Die Konten-Liste kommt aus konten.json (Logins aus Anhang A nach F13-Entscheid).
import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';
import { Counter } from 'k6/metrics';

const bestaetigt = new Counter('bestaetigt'); // bestätigte Speicherungen (HTTP 204) für abgleich_last.py

const BASIS = __ENV.BASIS || 'http://127.0.0.1:5184';
const PW = __ENV.PW;
const LAUF = __ENV.LAUF || 'LA-01';
const PROJEKT_LAST = Number(__ENV.PROJEKT_LAST || 0); // id von P-LAST aus Referenzexport
// LA-01/LA-03: die 20 Konten mit la01=true. LA-02: alle 50 Konten.
const KONTEN = new SharedArray('konten', () =>
  JSON.parse(open('./konten.json')).filter((k) => (__ENV.LAUF || 'LA-01') === 'LA-02' || k.la01));

const laeufe = {
  'LA-01': { stages: [{ duration: '2m', target: 20 }, { duration: '15m', target: 20 }], vus: 20, p95Laden: 2000, p95Abr: 5000 },
  'LA-02': { stages: [{ duration: '1m', target: 50 }, { duration: '5m', target: 50 }], vus: 50, p95Laden: 4000, p95Abr: 10000 },
  'LA-03': { stages: [{ duration: '2m', target: 20 }, { duration: '60m', target: 20 }], vus: 20, p95Laden: 2000, p95Abr: 5000 },
};
const lauf = laeufe[LAUF];

export const options = {
  stages: lauf.stages,
  thresholds: {
    // Grenzwerte als Abbruchbedingung (Konzept Abschnitt 4)
    'http_req_duration{tag:laden}': [{ threshold: `p(95)<${lauf.p95Laden}`, abortOnFail: true, delayAbortEval: '1m' }],
    'http_req_duration{tag:speichern}': [{ threshold: `p(95)<${lauf.p95Laden}`, abortOnFail: true, delayAbortEval: '1m' }],
    'http_req_duration{tag:abrechnung}': [{ threshold: `p(95)<${lauf.p95Abr}`, abortOnFail: true, delayAbortEval: '1m' }],
    // Serverfehler (5xx): LA-01/LA-03 0, LA-02 höchstens 1 %
    'checks{tag:kein5xx}': [{ threshold: LAUF === 'LA-02' ? 'rate>0.99' : 'rate==1', abortOnFail: true }],
  },
  // Anfrage über 30 s gilt als Abbruch (Konzept Abschnitt 4)
  httpDebug: 'none',
};

function anmelden(login) {
  const r = http.post(`${BASIS}/api/login`, JSON.stringify({ login, password: PW }),
    { headers: { 'Content-Type': 'application/json' }, timeout: '30s' });
  return r.status === 204;
}

function kopf() {
  return { headers: { 'Content-Type': 'application/json', 'X-Tempus': '1', Origin: BASIS }, timeout: '30s', tags: {} };
}

export default function () {
  const konto = KONTEN[(__VU - 1) % KONTEN.length];
  if (!anmelden(konto.login)) { sleep(1); return; }
  const monat = '2026-11';

  let r = http.get(`${BASIS}/api/state?month=${monat}`, { tags: { tag: 'laden' }, timeout: '30s' });
  check(r, { kein5xx: (x) => x.status < 500 }, { tag: 'kein5xx' });
  sleep(10 + Math.random() * 20);

  // Buchung auf Testprojekt, Tag streut über Monat, Zeiten variieren je VU/Iteration
  const tag = `2026-11-${String(((__VU + __ITER) % 20) + 1).padStart(2, '0')}`;
  const von = `${String(8 + (__ITER % 4)).padStart(2, '0')}:00`;
  r = http.post(`${BASIS}/api/entries`, JSON.stringify({ day: tag, from: von, to: '12:00', pause: 0, projectId: PROJEKT_LAST, note: 'LAST' }),
    Object.assign(kopf(), { tags: { tag: 'speichern' } }));
  check(r, { kein5xx: (x) => x.status < 500 }, { tag: 'kein5xx' });
  if (r.status === 204) bestaetigt.add(1);
  sleep(10 + Math.random() * 20);

  r = http.get(`${BASIS}/api/state?month=${monat}`, { tags: { tag: 'laden' }, timeout: '30s' });
  check(r, { kein5xx: (x) => x.status < 500 }, { tag: 'kein5xx' });

  // Projektleitung und HR zusätzlich Abrechnung abrufen
  if (konto.rolle === 'Projektleitung' || konto.rolle === 'HR') {
    r = http.get(`${BASIS}/api/project-report?month=${monat}`, { tags: { tag: 'abrechnung' }, timeout: '30s' });
    check(r, { kein5xx: (x) => x.status < 500 }, { tag: 'kein5xx' });
  }
  sleep(10 + Math.random() * 20);
  http.post(`${BASIS}/api/logout`, null, kopf());
}

// Hinweis: Buchungen auf dasselbe Tagesfenster können sich überschneiden (400 «überschneidet sich»).
// Das ist eine fachliche Abweisung, keine Serverstörung. Der Abgleich
// «bestätigte Speicherungen = gespeicherte Datensätze» (0 verlorene/doppelte Buchungen)
// erfolgt NACH dem Lauf mit dem Referenzexport, nicht in diesem Skript.

export function handleSummary(data) {
  // Rohdaten als Nachweis. Danach: python abgleich_last.py ergebnisse_<LAUF>.json <LAUF>
  return {
    [`ergebnisse_${LAUF}.json`]: JSON.stringify(data, null, 1),
    stdout: `Zusammenfassung gespeichert: ergebnisse_${LAUF}.json\n`,
  };
}
