// node tools/tests/energy.test.mjs: works out the examples of 'Clean energy on board' (tools/drawings/study_energy.py) a second way from the numbers
// printed in the question, for the textbook set and 400 random sets; checks the fuel lab (energy, weight, room, CO2, verdict and limits) against its own
// sums, the figures in the lesson, and its labels, links and glossary words.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html');
let n = 0, bad = 0, P, seed = 53;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const cut = (a, b) => { const i = s.indexOf(a); ok('found ' + a, i >= 0); return s.slice(i, s.indexOf(b, i) + b.length); };
const tf = (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); };
const make = new Function('t', 'tf', cut('function exEnergy(', '\n}\n') + ';return exEnergy;')((x) => x, tf);
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { near('battery', a * 1000 * p.k * 0.8 * 0.92, p.P * p.D / p.V, 0.012 * p.P * p.D / p.V + 5); ok('sensible', a > 1 && a < 500, a); },
  (p, a) => { near('hydrogen', a * 33.3 * p.e, p.E * 1000, 12); near('33.3 kWh is 120 MJ', p.h * 3.6, 120, 0.2); ok('sensible', a > 90 && a < 2700, a); },
  (p, a) => { near('energy into the battery', a * p.T / 60 * 0.92, p.E, 0.01 * p.E + 0.05); ok('sensible', a > 1 && a < 140, a); },
  (p, a) => { near('co2 saved', a, p.F * p.d * p.s / 100 * p.k, 2.1); ok('sensible', a > 400 && a < 9100, a); },
  (p, a) => { near('from the source', a, p.m * p.h * p.g * 1e-6, 0.006); near('Mega', p.M, 1e6, 0); }];
const G = make('energy'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('environment').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const { FL, fuelAt } = new Function(cut('const FL = {', '\n}\n') + ';return { FL, fuelAt };')();
// the fuels are the ones of the lesson on the environment
const FUELS = JSON.parse(read('../drawings/lesson_environment.py').match(/^FUELS = (\{.*?\})/m)[1].replace(/'/g, '"').replace(/\(/g, '[').replace(/\)/g, ']').replace(/([[ ,])\./g, '$10.'));
near('five fuels', Object.keys(FUELS).length, 5, 0);
for (const [k, [H, rho, c]] of Object.entries(FUELS)) { P = { k }; near('energy', FL.E[k][0], H, 1e-9); near('density', FL.E[k][1], rho, 1e-9); near('co2', FL.E[k][3], c, 1e-9); }
P = {}; near('110 Wh/kg', FL.E.bat[0] / 3.6, 0.11, 1e-9); near('92% of 80%', FL.E.bat[2], 0.92 * 0.8, 1e-9);
for (const [ship, [kW, kn, dwt, room, d0, lo, hi, st]] of Object.entries(FL.S)) {
  ok('start on the slider', d0 >= lo && d0 <= hi && ((d0 - lo) / st) % 1 === 0, ship); ok('end on the slider', ((hi - lo) / st) % 1 === 0, ship);
  for (const e of Object.keys(FL.E)) for (let d = lo, q = -1; d <= hi; d += st) { P = { ship, e, d }; const r = fuelAt(ship, e, d), J = kW * 1e3 * d / kn * 3600, [H, rho, eta, c] = FL.E[e];
    near('energy', r.E * 3.6e9, J, J * 1e-9); near('weight', r.m * 1000 * H * 1e6 * eta, J, J * 1e-9); near('room', r.V * rho, r.m, r.m * 1e-9); near('CO2', r.co2, r.m * c, 1e-9);
    ok('larger share', r.q === Math.max(r.m / dwt, r.V / room)); ok('grows', r.q > q); q = r.q; ok('verdict', r.mark === [0.05, 0.15, 1].filter((x) => r.q > x).length, r.q); }
}
const q = (a, e) => fuelAt(a, e, FL.S[a][4]).q;
P = {}; ok('a battery suits the small ferry', fuelAt('small', 'bat', 5).mark === 0, q('small', 'bat')); ok('not the ocean', fuelAt('box', 'bat', 11000).mark === 3, q('box', 'bat'));
ok('coaster on a battery loses much cargo', fuelAt('coaster', 'bat', 800).mark === 2, q('coaster', 'bat')); ok('oil needs least', ['lng', 'met', 'amm', 'hyd', 'bat'].every((e) => q('box', e) > q('box', 'oil')));
// figures in the lesson
near('1 litre of oil against 60 kg', 40.2 * 0.97 / 3.6 * 0.47 / 0.92 / 0.8 / 0.11, 60, 5); near('1 MWh', fuelAt('small', 'bat', 5).E, 1, 0.01); ok('over 20,000 MWh', fuelAt('box', 'oil', 11000).E > 20000);
near('85% by battery', 0.92 * 0.92 * 100, 85, 0.5); near('25% by liquid hydrogen', 33.3 * 0.49 / (55 + 11.5) * 100, 25, 1); ok('EU figures', s.includes('132 g of greenhouse gas') && s.includes('about 91 g for marine diesel'));
ok('model note', s.includes('47% of the energy in a fuel reaches the propeller through an engine, 49% through a fuel cell and 92% from a battery, of which 80% is used')); near('fuel cell', FL.E.hyd[2], 0.49, 0); near('engine', FL.E.oil[2], 0.47, 0);
// wired in
ok('nine steps', /\benergy: 9\b/.test(s)); ok('in the list', /'environment', 'energy'/.test(s)); ok('the lab is on the page', s.includes('<sc-if value="{{fll.on}}"') && s.includes('fll: fuelLab(this, s)'));
for (const w of s.match(/id: 'energy', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g)) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(ce_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(ce_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40, keys.size); near('labels used and defined', keys.size, defs.size, 0); for (const k of keys) ok('label ' + k, defs.has(k), k); }
{ const used = new Set([...cut('<!--SRC:fll-->', '<!--end SRC:fll-->').matchAll(/\{\{fll\.(\w+)/g)].map((m) => m[1])), code = cut('function fuelLab(', '\n}\n'); for (const k of used) ok('lab value ' + k, new RegExp(`\\b${k}\\b`).test(code), k); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
