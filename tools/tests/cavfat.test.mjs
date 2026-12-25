// node tools/tests/cavfat.test.mjs: works out the examples on cavitation and fatigue (tools/drawings/study_cavfat.py) a second way from the
// numbers printed in the question, for the textbook set and 400 random sets, checks that they stay realistic, and checks the figures in the lessons.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
let n = 0, bad = 0, P, seed = 11;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exCavFat('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exCavFat;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
// vapour pressure of fresh water in kPa (Antoine equation, constants for 1 to 100 °C)
const pv = (T) => Math.pow(10, 8.07131 - 1730.63 / (233.426 + T)) * 0.133322;
// life of a joint from the straight line through two points on logarithmic scales, not from the power formula
const life = (C, q) => Math.exp(Math.log(2e6) + (Math.log(q) - Math.log(C)) / (Math.log(2 * C) - Math.log(C)) * Math.log(1 / 8));
const V = { propulsion: [
  (p, a) => { const V2 = p.v ** 2 + (2 * Math.PI * (p.n / 60) * 0.7 * p.D / 2) ** 2, m = 101325 + 1025 * 9.81 * p.h - 1700; near('cavitation number', a, m / (0.5 * 1025 * V2), 0.012); ok('sensible number', a > 0.25 && a < 1.1, a); ok('shaft covered', p.h > p.D / 2); ok('sensible turns', p.n >= 50 && p.n <= 200, p.n); },
  (p, a) => { near('blade area', a, (1.3 + 0.3 * p.z) * p.T * 1000 / (p.p * 1000 * p.D ** 2) + 0.2, 0.0075); ok('sensible area', a > 0.33 && a < 1, a); }],
hogsag: [
  (p, a) => { near('life', a, life(p.C, p.q) / 1e6, 0.012 + a * 0.004); ok('range below yield', p.q < 235); },
  (p, a) => { let d = 0, y = 0; while (d < 1 && y < 500) { d += (p.n * 1e6 / life(p.C, p.a) + p.m * 1e6 / life(p.C, p.b)) / 100; y += 0.01; } near('years', a, y, 0.8); ok('sensible years', a > 8 && a < 80, a); }] };
for (const [id, L] of Object.entries(V)) {
  const G = make(id); near(id + ' examples', G.length, L.length, 0);
  L.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
    const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
    if (!i) console.log(id, j + 1, Q.ans, Q.unit); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
  } });
}
// the figures in the two lessons
P = {};
near('boils at 15 °C', pv(15), 1.7, 0.05); near('a sixtieth of the air', 101.3 / 1.7, 60, 1); near('boils at 72 °C', pv(72), 34, 0.6); near('boils at 100 °C', pv(100), 101.3, 0.5);
near('waves in 25 years: 85% at sea, one each 8 s', 25 * 365.25 * 86400 * 0.85 / 8 / 1e6, 80, 6);
near('100 MPa', life(90, 100) / 1e6, 1.5, 0.05); near('50 MPa', life(90, 50) / 1e6, 12, 0.4); near('half the range', life(90, 50) / life(90, 100), 8, 1e-6);
for (const x of ['1.7 kPa, a sixtieth', 'about 80 million waves', '100 MPa: 1.5 million', '50 MPa: 12 million', '34 kPa: at 72 °C']) ok('in the page: ' + x, s.includes(x));
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
