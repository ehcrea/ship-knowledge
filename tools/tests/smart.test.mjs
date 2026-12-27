// node tools/tests/smart.test.mjs: works out the examples of 'Ships that sail themselves' (tools/drawings/study_smart.py) a second way from the numbers
// printed in the question, for the textbook set and 400 random sets; checks the sensor lab in every weather with every set of sensors, that its crossing is
// the one of the rules of the road, that it agrees with the lesson, and the lesson's labels, links and glossary words.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
let n = 0, bad = 0, P, seed = 71;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const cut = (a, b) => { const i = s.indexOf(a); ok('found ' + a, i >= 0); return s.slice(i, s.indexOf(b, i) + b.length); };
const tf = (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); };
const make = new Function('t', 'tf', cut('function exSmart(', '\n}\n') + ';return exSmart;')((x) => x, tf);
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { const m = p.V * 1852 / 3600 * (2 * p.a + p.b); near('sailed', a, m, 1 + 0.002 * m); ok('sensible', a > 15 && a < 500, a); },
  (p, a) => { near('meeting', (a + p.h) / 60 * (+p.A + p.B), p.d, 0.06); ok('sensible', a > -6 && a < 30, a); },
  (p, a) => { near('either', a / 100, p.a / 100 + p.b / 100 - p.a * p.b / 1e4, 0.0006); ok('better than each alone', a >= Math.max(p.a, p.b) && a <= 100, a); },
  (p, a) => { const x = Math.atan(p.l / (p.d * 1852)) * 180 / Math.PI / p.g * p.n; near('pixels', a, x, 0.1 + 0.012 * x); ok('sensible', a > 0.1 && a < 800, a); },
  (p, a) => { near('part of the hour', a * 60 / 100, p.n * p.a * p.m, 0.31); ok('sensible', a >= 3 && a <= 400, a); }];
const G = make('smart'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('energy').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
// the sensor lab
const { NL, sensAt } = new Function(cut('const NL = {', '\n}\n') + ';return { NL, sensAt };')();
const all = Object.fromEntries(NL.SENS.map((x) => [x, true])), only = (...k) => Object.fromEntries(NL.SENS.map((x) => [x, k.includes(x)])), but = (...k) => Object.fromEntries(NL.SENS.map((x) => [x, !k.includes(x)]));
near('five things', Object.keys(NL.SEE).length, 5, 0);
for (const [id, W] of Object.entries(NL.SEE)) for (const wx of NL.WX) { P = { id, wx }; near('a value per sensor', W[wx].length, 5, 0); ok('0, 1 or 2', W[wx].every((x) => [0, 1, 2].includes(x)));
  W[wx].forEach((x, i) => ok(wx + ' is never better than a clear day', NL.SENS[i] === 'heat' && wx === 'night' || x <= W.day[i], NL.SENS[i]));
  for (let m = 0; m < 32; m++) { const on = Object.fromEntries(NL.SENS.map((x, i) => [x, !!(m >> i & 1)])), r = sensAt(wx, on)[id], v = W[wx].filter((x, i) => m >> i & 1), sum = v.reduce((a, b) => a + b, 0);
    near('state', r.s, sum >= 2 ? 2 : sum, 0); near('seen by', r.n, v.filter((x) => x).length, 0);
    for (const x of NL.SENS) if (!on[x]) ok('one more sensor never hurts', sensAt(wx, { ...on, [x]: true })[id].s >= r.s, x); } }
P = {};
const st = (wx, on, id) => sensAt(wx, on)[id].s;
ok('a clear day: she knows all five', Object.keys(NL.SEE).every((id) => st('day', all, id) === 2)); ok('fog: not all', Object.keys(NL.SEE).some((id) => st('fog', all, id) < 2));
ok('only AIS sees round the headland', NL.WX.every((w) => st(w, but('ais'), 'hidden') === 0 && st(w, only('ais'), 'hidden') === 2)); ok('AIS shows only senders', ['boat', 'box', 'swimmer'].every((id) => NL.WX.every((w) => st(w, only('ais'), id) === 0)));
ok('radar hardly sees a wooden boat', st('day', only('radar'), 'boat') === 1 && st('rough', only('radar'), 'boat') === 0); ok('radar works at night and in fog', st('night', only('radar'), 'cargo') === 2 && st('fog', only('radar'), 'cargo') === 2);
ok('a camera sees no ship in fog', st('fog', only('cam'), 'cargo') === 0); ok('danger can be shown', st('fog', but('radar', 'ais'), 'cargo') === 0); ok('lidar only close by', ['cargo', 'hidden', 'boat'].every((id) => NL.WX.every((w) => st(w, only('lidar'), id) === 0)) && st('day', only('lidar'), 'box') === 2);
ok('a person at night: the heat camera', st('night', but('heat'), 'swimmer') < 2 && st('night', only('heat'), 'swimmer') === 2);
// what the lidar sees is inside its ring, what it does not see is outside; the crossing is the one of the rules lesson
const code = cut('function sensLab(', '\n}\n'), SIT = s.match(/id: 'cross-stbd'[^\n]*|"id": ?"cross-stbd"[^\n]*|cross-stbd[^\n]{0,900}/)[0]; ok('uses the rules lesson', code.includes("roadOf().find((x) => x.id === 'cross-stbd')") && SIT.length > 20);
const own = [260, 280], ring = +code.match(/c\(ox, oy, (\d+)\), '', dark \? '#7FE0A3'/)[1];
for (const [id, [x, y]] of Object.entries(NL.AT)) { P = { id, x, y }; const near1 = Math.hypot(x - own[0], y - own[1]) <= ring; ok('lidar ring', near1 === NL.SEE[id].day[4] > 0); ok('on the drawing', x > 20 && x < 620 && y > 20 && y < 310); }
P = {};
// the lesson
ok('month checked', s.includes('Checked in December 2026.')); ok('eight steps', /\bsmart: 8\b/.test(s)); ok('own topic', /\['New energy and smart ships', \['energy', 'smart'\]\]/.test(s)); ok('the lab is on the page', s.includes('<sc-if value="{{snl.on}}"') && s.includes('snl: sensLab(this, s)'));
for (const w of s.match(/id: 'smart', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g)) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(au_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(au_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 35, keys.size); near('labels used and defined', keys.size, defs.size, 0); for (const k of keys) ok('label ' + k, defs.has(k), k); }
{ const used = new Set([...cut('<!--SRC:snl-->', '<!--end SRC:snl-->').matchAll(/\{\{snl\.(\w+)/g)].map((m) => m[1])); for (const k of used) ok('lab value ' + k, new RegExp(`\\b${k}\\b`).test(code), k); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
