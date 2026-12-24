// node tools/tests/environment.test.mjs: checks the numbers in the lesson "Ships and the environment" (tools/drawings/lesson_environment.py)
// and its worked examples, as built into Main.dc.html.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8'), py = fs.readFileSync(new URL('../drawings/lesson_environment.py', import.meta.url), 'utf8');
let n = 0, bad = 0;
const near = (name, x, y, tol) => { n++; if (!(Math.abs(x - y) <= tol)) { bad++; console.log('FAIL', name, x, 'expected', y); } };
const lab = (k) => +s.match(new RegExp('ev_' + k + ": t\\('(?:CO₂: )?([\\d.]+)%?'\\)"))[1];
const F = Object.fromEntries([...py.match(/^FUELS = (.*)$/m)[1].matchAll(/'(\w+)': \(([\d.]+), ([\d.]+), ([\d.]+)\)/g)].map((m) => [m[1], m.slice(2).map(Number)]));
near('five fuels', Object.keys(F).length, 5, 0);
const O = F.oil;
for (const [k, [h, r, c]] of Object.entries(F)) { near('tank ' + k, lab('v_' + k), O[0] * O[1] / (h * r), 0.05); near('CO2 ' + k, lab('c_' + k), 100 * c / h / (O[2] / O[0]), 0.5); }
near('hydrogen holds less than a quarter', F.hyd[0] * F.hyd[1] / (O[0] * O[1]) < 0.25 ? 1 : 0, 1, 0); near('three times the energy', F.hyd[0] / O[0], 3, 0.05);
near('power', 100 * 0.9 ** 3, 73, 0.5); near('fuel for the trip', 100 * 0.9 ** 2, 81, 0.5); near('longer trip', 100 / 0.9 - 100, 11, 0.5);
near('carbon in oil', 0.8493 * 44 / 12, 3.114, 0.0005);
near('sulphur bars', lab('s1') * 10 + lab('s2') * 100 + lab('s3') * 1000, 185, 1e-9);
const src = s.slice(s.indexOf('function exEnviron('), s.indexOf('\n}\n', s.indexOf('function exEnviron(')) + 2);
let P, seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const gens = new Function('t', 'tf', src + ';return exEnviron("environment");')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (bad++, console.log('FAIL missing', k), m))); });
near('two examples', gens.length, 2, 0);
for (let i = 0; i <= 400; i++) {
  const R = (def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def);
  let Q = gens[0](R, f); const [D, V, B, m] = ['D', 'V', 'F', 'm'].map((k) => +P[k]);
  near('voyage ' + i, Q.ans, D / 24 / V * B * 3.114e6 / m / D, Q.tol / 2); if (!i) console.log('textbook sets:', JSON.stringify(P));
  Q = gens[1](R, f); near('tank ' + i, Q.ans, +P.V * 0.97 * 40.2 / P.h2 / P.r2, Q.tol / 2); if (!i) console.log(JSON.stringify(P));
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
