// k6 auf der lokalen Testkopie. Pro Lauf eine frisch befüllte Datenbank.
import http from 'k6/http';
import exec from 'k6/execution';
import { sleep } from 'k6';
import { Counter, Trend } from 'k6/metrics';

const basis = 'http://127.0.0.1:5184';
const lauf = __ENV.LAUF;
const spitze = lauf === 'LA-02';
const dauer = lauf === 'LA-03';
const minuten = spitze ? 5 : dauer ? 60 : 15;
const anlauf = spitze ? 1 : 2;
const anzahl = spitze ? 50 : 20;
const ids = JSON.parse(open('./ids_generiert.json')).alle_ids;
const konten = JSON.parse(open('./konten.json')).filter(k => spitze || k.la01);
if (!['LA-01', 'LA-02', 'LA-03'].includes(lauf) || !__ENV.PW || konten.length !== anzahl ||
    new Set(konten.map(k => k.login)).size !== anzahl || !ids['P-LAST']) {
  throw new Error('Lastprofil, Konten, Projekt oder Passwort fehlen');
}
const gespeichert = new Counter('bestaetigt');
const korrigiert = new Counter('korrigiert');
const abbrueche = new Counter('abbrueche');
const fehler = new Counter('fehler');
const loginfehler = new Counter('loginfehler');
const aktionen = ['laden', 'speichern', 'abrechnung', 'projekt'];
const zeiten = {};
const thresholds = {
  http_req_failed: [spitze ? 'rate<=0.01' : 'rate==0'],
  bestaetigt: ['count>0'], korrigiert: ['count>0'], loginfehler: ['count==0'],
  abbrueche: ['count==0'], fehler: ['count==0'],
};
for (const a of aktionen) {
  zeiten[a] = new Trend(a, true);
  thresholds[a] = ['p(95)<=' + ((a === 'abrechnung' || a === 'projekt') ? 5000 : 2000) * (spitze ? 2 : 1)];
  if (dauer) {
    zeiten[a + '_start'] = new Trend(a + '_start', true);
    zeiten[a + '_ende'] = new Trend(a + '_ende', true);
  }
}
export const options = {
  scenarios: { gruppe: { executor: 'ramping-vus', startVUs: 0,
    stages: [{duration: anlauf + 'm', target: anzahl}, {duration: minuten + 'm', target: anzahl}],
    gracefulStop: '3m' } },
  thresholds, summaryTrendStats: ['count', 'p(95)', 'max'],
};
function request(method, path, body, aktion) {
  const r = http.request(method, basis + '/api/' + path, body ? JSON.stringify(body) : null, {
    headers: {'X-Tempus':'1', Origin:basis, 'Content-Type':'application/json'},
    timeout:'30s', redirects:0, tags:{name:aktion},
  });
  const ok = r.status === (method === 'GET' ? 200 : 204);
  abbrueche.add(r.status === 0 || r.timings.duration > 30000 ? 1 : 0);
  if (aktion === 'login') loginfehler.add(ok ? 0 : 1);
  if (!ok) console.error(JSON.stringify({aktion, status:r.status, vu:__VU, iteration:__ITER}));
  const minute = (Date.now() - exec.scenario.startTime) / 60000 - anlauf;
  if (ok && zeiten[aktion] && minute >= 0 && minute < minuten) {
    zeiten[aktion].add(r.timings.duration);
    if (dauer && minute < 5) zeiten[aktion + '_start'].add(r.timings.duration);
    if (dauer && minute >= 55) zeiten[aktion + '_ende'].add(r.timings.duration);
  }
  return ok ? r : null;
}
const pause = () => sleep(10 + Math.random() * 20);
const zeit = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
export default function () {
  const k = konten[__VU - 1];
  fehler.add(0);
  if (!request('POST', 'login', {login:k.login, password:__ENV.PW}, 'login')) { sleep(10); return; }
  try {
    const state = 'state?month=2026-11';
    if (!request('GET', state, null, 'laden')) return;
    pause();
    const start = 480 + 3 * __ITER;
    if (start + 2 > 1440) { fehler.add(1); return; }
    const buchung = {day:'2026-11-28', from:zeit(start), to:zeit(start+2), pause:0,
      projectId:ids['P-LAST'], note:lauf + '-' + k.login + '-' + __ITER};
    if (!request('POST', 'entries', buchung, 'speichern')) return;
    gespeichert.add(1);
    pause();
    const journal = request('GET', state, null, 'laden');
    if (!journal) return;
    const rows = journal.json('entries').filter(e => e.note === buchung.note);
    if (rows.length !== 1) { fehler.add(1); return; }
    buchung.to = zeit(start+1);
    if (request('PUT', 'entries/' + rows[0].id, buchung, 'speichern')) korrigiert.add(1);
    pause();
    if (k.rolle === 'HR') request('GET', 'hr/hours?month=2026-11', null, 'abrechnung');
    if (k.rolle === 'Projektleitung') request('GET', 'project-report?month=2026-11', null, 'projekt');
  } catch (e) {
    fehler.add(1);
    console.error(String(e));
  } finally {
    request('POST', 'logout', null, 'logout');
  }
}
export function handleSummary(data) {
  return {['ergebnisse_' + lauf + '.json']:JSON.stringify({lauf, anzahl, minuten, anlauf, data}, null, 2),
    stdout:'Messung beendet. Datenabgleich und Sollvergleich erforderlich.\n'};
}
