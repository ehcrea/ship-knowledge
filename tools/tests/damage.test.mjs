// node tools/tests/damage.test.mjs: checks the numbers in the damage stability lesson (tools/drawings/lesson_damage.py) and its worked
// example, as built into Main.dc.html, with an independent sum: a box cut into columns that sinks, trims and heels until she balances.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8'), py = fs.readFileSync(new URL('../drawings/lesson_damage.py', import.meta.url), 'utf8');
let n = 0, bad = 0;
const near = (name, x, y, tol) => { n++; if (!(Math.abs(x - y) <= tol)) { bad++; console.log('FAIL', name, x, 'expected', y); } };
// flooded space: [x0, x1, y0, y1, permeability], from midships and the centre line; returns draughts (m) and heel (degrees)
function flood(L, B, D, T, KG, h) {
  const nx = 100, ny = 80, C = [], V = L * B * T;
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const x = (i + 0.5) * L / nx - L / 2, y = (j + 0.5) * B / ny - B / 2; C.push([x, y, (1 - (x > h[0] && x < h[1] && y > h[2] && y < h[3] ? h[4] : 0)) * L * B / nx / ny]); }
  const F = ([d, a, b]) => { let v = 0, mx = 0, my = 0, mz = 0; for (const [x, y, A] of C) { const z = Math.min(D, Math.max(0, d + a * x + b * y)) * A; v += z; mx += z * x; my += z * y; mz += z * z / A / 2 || 0; } return [v / V - 1, mx / v + a * (mz / v - KG), my / v + b * (mz / v - KG)]; };
  let p = [T, 0, 0];
  for (let k = 0; k < 40; k++) {
    const f = F(p), J = [0, 1, 2].map((i) => F(p.map((q, j) => q + (i === j ? 1e-5 : 0))).map((q, r) => (q - f[r]) / 1e-5));
    const det = (a, b, c) => a[0] * (b[1] * c[2] - b[2] * c[1]) - b[0] * (a[1] * c[2] - a[2] * c[1]) + c[0] * (a[1] * b[2] - a[2] * b[1]), D0 = det(...J), g = f.map((q) => -q);
    p = [p[0] + det(g, J[1], J[2]) / D0, p[1] + det(J[0], g, J[2]) / D0, p[2] + det(J[0], J[1], g) / D0];
  }
  return { mean: p[0], bow: p[0] + p[1] * L / 2, stern: p[0] - p[1] * L / 2, heel: Math.atan(p[2]) * 180 / Math.PI };
}
const box = (h) => flood(100, 20, 10, 6, 6.5, h);
near('empty space amidships', box([-10, 10, -10, 10, 1]).mean, 7.5, 1e-6);
near('with cargo', box([-10, 10, -10, 10, 0.7]).mean, 6.98, 0.005);
const [, BOW, STERN, MEAN] = py.match(/^BOW, STERN, MEAN = ([\d.]+), ([\d.]+), ([\d.]+)/m).map(Number), [, HEEL, MID] = py.match(/^HEEL, MID = ([\d.]+), ([\d.]+)/m).map(Number);
const e = box([40, 50, -10, 10, 1]), w = box([-10, 10, 5, 10, 1]);
near('bow', e.bow, BOW, 0.006); near('stern', e.stern, STERN, 0.006); near('mean', e.mean, MEAN, 0.006); near('heel', w.heel, HEEL, 0.05); near('depth at the centre line', w.mean, MID, 0.006);
// added weight: the same draught and the same righting moment as lost buoyancy
const water = 1.025 * 20 * 20 * 7.5; near('water on board', water, 3075, 1e-6); near('added weight gives the same draught', (12300 + water) / (1.025 * 2000), 7.5, 1e-9);
const gm1 = 3.75 + 80 * 8000 / 12 / 12000 - 6.5, D2 = 12300 + water, gm2 = 3.75 + 100 * 8000 / 12 / 15000 - (12300 * 6.5 + water * 3.75) / D2 - 1.025 * 20 * 8000 / 12 / D2;
near('the same righting moment', D2 * gm2, 12300 * gm1, 0.01);
// the worked example, textbook numbers and 400 random sets: the answer from the numbers in the question
const src = s.slice(s.indexOf('function exDamage('), s.indexOf('\n}\n', s.indexOf('function exDamage(')) + 2);
const gen = new Function('t', 'tf', src + ';return exDamage("damage")[0];')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (bad++, console.log('FAIL missing', k), m))); });
let P, seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
for (let i = 0; i <= 400; i++) {
  const Q = gen((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f), [L, B, T, l, m, KG] = ['L', 'B', 'T', 'l', 'm', 'KG'].map((k) => +P[k]);
  const T1 = L * T / (L - m * l), GM = T1 / 2 + (L - m * l) * B ** 3 / 12 / (L * B * T) - KG;
  near('example ' + i, Q.ans, GM, 0.02); near('example ' + i + ' is stable', GM > 0.4 ? 1 : 0, 1, 0); near('example ' + i + ' KG is positive', KG > 1 ? 1 : 0, 1, 0);
  if (!i) console.log('textbook set:', JSON.stringify(P));
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
