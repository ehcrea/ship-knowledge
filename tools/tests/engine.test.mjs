// node tools/tests/engine.test.mjs: works out the engine examples (tools/drawings/study_engine.py) a second way from the numbers printed in the question,
// for the textbook set and 400 random sets, and checks the figures and the moving parts of the lesson 'How a ship's engine works'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_engine.py');
let n = 0, bad = 0, P, seed = 47;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exEngine('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exEngine;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { // force on the piston times the distance it moves in a second of power strokes
    const F = p.p * 1e5 * Math.PI * (p.d / 2) ** 2, W = F * p.s * (p.n / 60) * p.z / 1000; near('power', a / W, 1, 0.006); ok('a sensible engine', a > 3000 && a < 100000, a); },
  (p, a) => { const inDay = p.F * 1000 * p.H, out = p.P * 86400 / 1000; near('efficiency', a, 100 * out / inDay, 0.15); ok('sensible', a > 44 && a < 54); },
  (p, a) => { // squeeze the gas in 20,000 small steps: each step's work goes into heat
    const g = 1 / (1 - 0.26); let T = p.c + 273, pr = p.a, m = 20000, q = (p.b / p.a) ** (1 / m); for (let i = 0; i < m; i++) { T += T * (g - 1) / g * (q - 1); pr *= q; } near('temperature', a, T - 273, 6); ok('hot enough', a > 450); },
  (p, a) => { const kJ = p.Q * 3600, perTonne = 1000 * p.c * p.d; near('cooling water', a, kJ / perTonne, 1 + a * 0.004); },
  (p, a) => { let air = p.V * p.a, k = 0; while (air - p.u >= p.V * p.b - 1e-9) { air -= p.u; k++; } near('starts', a, k, 0); }];
const G = make('engine'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
// figures in the lesson
const [p1, p2, c, k] = arr('AIR'); ok('pressures', s.includes(`from about ${p1} bar to about ${p2}`) && s.includes(`Pressure: ${p1} to ${p2} bar`));
{ const T = (c + 273) * (p2 / p1) ** ((k - 1) / k) - 273; ok('well over 500 °C', T > 540 && T < 620, T); near('power 0.26', (k - 1) / k, 0.26, 0.002); }
{ const cars = 160e5 * Math.PI * 0.3 ** 2 / 9.81 / 1500; ok('hundreds of cars', cars > 200 && cars < 1000, cars); }
{ const [i, h] = arr('HOT'); ok('only one cylinder over the line', 150 * h > 170 && 150 * 1.02 < 170 && i < 6); }
// the moving parts: read back from the keyframes. Rod length and crank radius must stay the same all the way round.
const [cy, r, l, crown] = arr('CRANK'), [ptop, pbot] = arr('PORT');
for (const q of [3, 4, 5, 8]) {
  const get = (x) => [...s.match(new RegExp(`@keyframes eg-${x}${q}\\{(.*?\\}\\})`))[1].matchAll(/translate\(0px,([\d.]+)px\)(?: rotate\((-?[\d.]+)deg\))?/g)].map((m) => [+m[1], +m[2]]);
  const pis = get('p'), rod = get('r'), cr = get('k'); ok('frames', pis.length > 10 && pis.length === rod.length && rod.length === cr.length, q);
  pis.forEach(([y], i) => { const a = cr[i][1] * Math.PI / 180, b = rod[i][1] * Math.PI / 180, pin = [r * Math.sin(a), cy - r * Math.cos(a)], end = [-l * Math.sin(b), y + l * Math.cos(b)];
    near('rod meets the crank', Math.hypot(pin[0] - end[0], pin[1] - end[1]), 0, 0.35); near('rod and piston together', rod[i][0], y, 0.01); });
  const crownY = pis.map(([y]) => y - crown); ok('piston stays in the cylinder', Math.min(...crownY) > 65 && Math.max(...crownY) + 30 < 212, q, Math.min(...crownY), Math.max(...crownY));
  if (q === 3) ok('goes up, ports open at the start and covered at the end', crownY[0] > pbot - 2 && crownY.at(-1) < ptop); if (q === 4) ok('goes down', crownY.at(-1) > crownY[0]); if (q === 5) ok('uncovers the ports', crownY.at(-1) > ptop && crownY[0] < ptop);
}
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', s.includes('engine: 9')); ok('in the list', /'engine', 'propulsion'/.test(s)); const words = s.match(/id: 'engine', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(eg_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(eg_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
