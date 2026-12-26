// node tools/tests/fire.test.mjs: works out the fire examples (tools/drawings/study_fire.py) a second way from the numbers printed in the question,
// for the textbook set and 400 random sets, and checks the figures and labels of the lesson 'Fighting a fire on board'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_fire.py');
let n = 0, bad = 0, P, seed = 53;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exFire('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exFire;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { // open bottles one by one until the gas fills the share
    let gas = 0, k = 0; while (gas < p.V * p.p / 100 - 0.6) { gas += p.b * p.s; k++; } near('bottles', a, k, 1); ok('enough gas', a * p.b * p.s >= p.V * p.p / 100 - 0.6); ok('sensible', a > 20 && a < 150, a); },
  (p, a) => { // breathe minute by minute
    let bar = p.p, m = 0; const dt = 0.01; while (bar > p.r) { bar -= p.u * dt / p.V; m += dt; } near('air time', a, m, 0.1); ok('sensible', a > 10 && a < 60, a); },
  (p, a) => { // energy: the work of the pressure on 1 kg becomes its speed
    const speed = Math.sqrt(2 * p.p * 1e5 / 1000), r = p.d / 2000; near('nozzle', a, Math.PI * r * r * speed * 3600, a * 0.012); ok('sensible', a > 5 && a < 40, a); },
  (p, a) => { // degree by degree, then the steam
    let kJ = 0; const m = p.q * p.e / 100; for (let T = p.T; T < 100; T++) kJ += 4.2; near('steam', a, m * (kJ + 2257) / 1000, 0.02 * a + 0.05); ok('sensible', a > 1 && a < 20, a); },
  (p, a) => { // moment of the wedge of water that moves over at a small angle, strip by strip
    const th = 1e-3, k = 2000, dy = p.b / k; let M = 0; for (let i = 0; i < k; i++) { const y = -p.b / 2 + (i + 0.5) * dy; M += p.l * y * Math.tan(th) * dy * y * p.r; } near('GM left', a, p.G - M / (p.D * Math.sin(th)), 0.012); }];
const G = make('fire'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
// figures in the lesson
{ const [share, min] = arr('CO2'); ok('CO2 text', s.includes(`about ${share}% of the space, most of it within ${min} minutes`) && s.includes(`${share}% of the space'`) && s.includes(`in ${min} minutes'`)); }
{ const [T, far, min] = arr('WALL'), iso = 20 + 345 * Math.log10(8 * min + 1); near('standard fire curve', iso, T, 1); ok('wall text', s.includes(`about ${T} °C in an hour`) && s.includes(`at most ${far} °C warmer`) && s.includes(`Fire side: ${T} °C`) && s.includes(`at most ${far} °C more`)); }
{ const [d, p, t] = arr('HOSE'), q = Math.PI * (d / 2000) ** 2 * Math.sqrt(2 * p * 1e5 / 1000) * 3.6e3; ok('over 20 tonnes', q * 0.95 > t && q < t * 1.25, q); ok('hose text', s.includes(`over ${t} tonnes of water an hour`) && s.includes(`over ${t} t an hour`)); }
{ const warm = 4.19 * 80, steam = 2257; near('335 kJ', warm, 335, 1); ok('almost seven times', steam / warm > 6.5 && steam / warm < 7); }
{ const min = 1200 / 40; near('30 minutes from 1200 litres', min, 30, 0); }
// what puts out what: one mark for each fire and each means, and water never on oil or live electrics
{ const rows = [...py.match(/^ROWS = (.*?) {2,}#/m)[1].matchAll(/\('(\w+)', '(\w+)'\)/g)]; ok('four fires', rows.length === 4); for (const [, k, v] of rows) { ok('four marks', v.length === 4, k); if (k === 'oil' || k === 'elec') ok('no water jet', v[0] === 'n', k); } }
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', s.includes('fire: 9')); ok('in the list', /'fire', 'enclosed', 'lifeboats'/.test(s)); const words = s.match(/id: 'fire', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(fi_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(fi_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
