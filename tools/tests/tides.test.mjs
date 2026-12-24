// node tools/tests/tides.test.mjs: checks the numbers in the lesson "Tides and passage planning" (tools/drawings/lesson_tides.py) and its
// worked examples (study_tides.py), as built into Main.dc.html, a second way: step by step in time, and with arrows for ship and current.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
let n = 0, bad = 0, P, seed = 3;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 25) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const lab = (k) => s.match(new RegExp('td_' + k + ": t\\('([^']*)'\\)"))[1], num = (k) => +lab(k).match(/[\d.]+(?= m)/)[0];
// a tide that swings like a weight on a spring, followed in small steps
const swing = (lo, hi, D, stop) => { const m = (lo + hi) / 2, k = (Math.PI / D) ** 2, d = 1e-3; let y = lo, v = 0, t = 0; while (t < 2 * D && !stop(t, y)) { v += -k * (y - m) * d / 2; y += v * d; v += -k * (y - m) * d / 2; t += d; } return [t, y]; };
const LW = num('low'), HW = num('high'), h = num('h'), cd = num('cd'), T = num('dr');
near('clearance', num('uk'), cd + h - T, 1e-9); near('squat', num('c1') - num('c2'), 0.8 * 100 / 100, 1e-9); near('stopped', num('c1'), num('uk'), 1e-9);
const terms = lab('sum').match(/[\d.]+/g).map(Number); near('sum', terms[0] + terms[1] + terms[2] - terms[3], terms[4], 1e-9); near('needed', num('need'), terms[4], 1e-9); near('same chart', terms[3], cd, 0);
near('opens at 9', 6 + swing(LW, HW, 6, (t, y) => y >= h)[0], 9, 0.01); let up = false; near('closes at 3', 6 + swing(LW, HW, 6, (t, y) => { if (y > h + 0.1) up = true; return up && y <= h; })[0], 15, 0.01);
[1, 3, 6, 9, 11, 12].forEach((c, i) => near('twelfths after hour ' + (i + 1), LW + (HW - LW) * c / 12, swing(LW, HW, 6, (t) => t >= i + 1)[1], 0.09));
near('third hour', (HW - LW) * 3 / 12, 1, 1e-9);
const src = s.slice(s.indexOf('function exTides('), s.indexOf('\n}\n', s.indexOf('function exTides(')) + 2);
const G = new Function('t', 'tf', src + ';return exTides("tides");')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => near('height', a, swing(p.a, p.b, p.D, (t) => t >= p.h - 5e-4)[1], 0.015),
  (p, a, q) => { near('clearance', a, p.d + p.h - p.T - p.C * p.V * p.V / (/narrow/.test(q) ? 50 : 100), 0.011); ok('afloat', a > 0.2 && a < 2.2, a); ok('charted depth', p.d > 0, p.d); },
  (p, a) => near('earliest', a, swing(p.a, p.b, p.D, (t, y) => y >= p.z)[0], 0.015),
  (p, a, q) => { const r = Math.PI / 180, side = /left/.test(q) ? -1 : 1, k = p.k * r, E = p.V * Math.sin(a * r) + side * p.c * Math.cos(k), M = p.V * Math.cos(a * r) - side * p.c * Math.sin(k);   // over the ground: east, north
    near('stays on the line', Math.abs(E * Math.cos(k) - M * Math.sin(k)), 0, 0.03); near('speed over the ground', Math.hypot(E, M), p.g, 0.07); ok('0 to 360', a >= 0 && a < 360, a); }];
near('four examples', G.length, 4, 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans, Q.q);
} });
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
