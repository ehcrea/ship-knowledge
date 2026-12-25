// node tools/tests/motions.test.mjs: checks the numbers in the lesson "How a ship moves in waves" (tools/drawings/lesson_motions.py) and its
// worked examples (study_motions.py), as built into Main.dc.html, a second way: by rolling a ship and sailing her through waves in small steps.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
let n = 0, bad = 0, P, seed = 5;
const g = 9.81, kn = 0.5144;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 25) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const lab = (k) => s.match(new RegExp('mo_' + k + ": t\\('([^']*)'\\)"))[1], sec = (k) => +lab(k).match(/([\d.]+) s/)[1], met = (k) => +lab(k).match(/([\d.]+) m/)[1];
// how long the wave of period T is, from the balance of its speed and its length (halving steps)
const wave = (T) => { let a = 1, b = 2000; for (let i = 0; i < 50; i++) { const l = (a + b) / 2; if (Math.sqrt(g * l / (2 * Math.PI)) * T > l) a = l; else b = l; } return a; };
// let her go at a small angle, mass 0.4 B from the axis: time until she is back
const roll = (B, GM) => { const w2 = g * GM / (0.4 * B) ** 2, d = 2e-3; let y = 0.087, v = 0, t = 0, up = false; while (t < 200) { v -= w2 * y * d; y += v * d; t += d; if (v > 0) up = true; else if (up) break; } return t; };
// sail among the crests: time between two that pass the ship; a = 0 means from ahead
const meet = (T, V, a) => { const l = wave(T), e = l / T + V * kn * Math.cos(a * Math.PI / 180), d = 1e-3; let t = 0, x = 0; while (x < l && t < 200) { x += e * d; t += d; } return t; };
near('5 s wave', met('w5'), wave(5), 0.6); near('10 s wave', met('w10'), wave(10), 1); near('stiff', sec('t16'), roll(30, met('stiff')), 0.35); near('tender', sec('t24'), roll(30, met('soft')), 0.5);
near('ahead', sec('e6'), meet(10, 16, 0), 0.1); near('behind', sec('e21'), meet(10, 16, 180), 0.6); near('in step', sec('same'), meet(10, 16, 135), 0.25); near('slower', sec('slow'), meet(10, 8, 135), 0.5); near('turned', sec('into'), meet(10, 16, 45), 0.4);
near('own rhythm', sec('same'), sec('t16'), 0);
const src = s.slice(s.indexOf('function exMotions('), s.indexOf('\n}\n', s.indexOf('function exMotions(')) + 2);
const G = new Function('t', 'tf', src + ';return exMotions("motions");')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { near('length', a, wave(p.T), 0.004 * a + 0.6); near('speed', p.k * kn, wave(p.T) / p.T, 0.4); },
  (p, a) => near('roll period', a, roll(p.B, p.G), 0.02 * a + 0.05),
  (p, a) => { near('encounter', a, meet(p.T, p.V, p.a), 0.045 * a); ok('sensible', a > 4 && a < 40, a); },
  (p, a) => { near('in step', meet(p.T, a, p.a), p.r, 0.03 * p.r); ok('a ship can sail this', a > 5 && a < 22, a); },
  (p, a) => { const h = 1e-3, z = (t) => p.z * Math.sin(2 * Math.PI * t / p.T); let m = 0; for (let t = 0; t < p.T; t += p.T / 400) m = Math.max(m, Math.abs(z(t + h) - 2 * z(t) + z(t - h)) / h / h); near('acceleration', a, m, 0.02); near('share of gravity', p.p, 100 * m / g, 0.8); }];
near('five examples', G.length, 5, 0);
V.forEach((check, j) => { for (let i = 0; i <= 120; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
// 'When the rhythms match': the two cures, each with its own speed
near('8 knots, same course', meet(10, 8, 135), 12, 0.5); near('16 knots, turned into them', meet(10, 16, 45), 7, 0.5); ok('the text keeps them apart', s.includes('If she slows down to 8 knots, she meets them every 12 seconds. If she keeps her 16 knots but turns into them, every 7.'));
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
