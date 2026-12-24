// node tools/tests/handling.test.mjs: works out the examples of anchoring, turning and propulsion (tools/drawings/study_handling.py) a second
// way from the numbers printed in the question, for the textbook set and 400 random sets, and checks that they stay realistic.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
let n = 0, bad = 0, P, seed = 5;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const src = s.slice(s.indexOf('function exHandling('), s.indexOf('\n}\n', s.indexOf('function exHandling(')) + 2);
const make = new Function('t', 'tf', src + ';return exHandling;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
// a hanging chain added up piece by piece from the seabed: its length when it reaches height h
const chain = (h, F, w) => { let y = 0, l = 0; const d = 0.01; while (y < h) { const V = w * (l + d / 2); y += d * V / Math.hypot(V, F); l += d; } return l; };
// a disc in a stream: the thrust fixes the speed gained; useful power over power given to the water
const disc = (T, va, A) => { let lo = 0, hi = 50; for (let i = 0; i < 60; i++) { const u = (lo + hi) / 2; 1.025 * A * (va + u / 2) * u < T ? lo = u : hi = u; } return va / (va + lo / 2); };
// a ship drawn as four corners, turned by the drift angle: her extent across the way she moves
const strip = (L, B, b) => { const a = b * Math.PI / 180, y = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([i, j]) => i * L / 2 * Math.sin(a) + j * B / 2 * Math.cos(a)); return Math.max(...y) - Math.min(...y); };
const V = { anchoring: [
  (p, a) => { let k = 0; while (k * 27.5 < p.k * (p.D + p.a) - 1e-9) k++; near('shackles', a, k, 0); ok('sensible chain', a >= 3 && a <= 25, a); },
  (p, a, i) => { near('catenary', a, i % 8 ? Math.sqrt(p.h ** 2 + 2 * p.h * p.F / p.g) : chain(p.h, p.F, p.g), 0.6); },
  (p, a) => near('swing', a, p.L + p.n * 27.5 * Math.cos(Math.asin(p.h / (p.n * 27.5))), 0.6)],
turning: [
  (p, a) => { near('wheel over', a, p.k * p.L / 1852, 0.0055); ok('inside the IMO limit', p.k <= 4.5); },
  (p, a) => near('rate', a, 360 / (2 * Math.PI * p.r / p.V * 60), 0.06),
  (p, a) => { near('strip', a, strip(p.L, p.B, p.b), 0.11); ok('beam', p.L / p.B > 5.5 && p.L / p.B < 8); }],
propulsion: [
  (p, a) => { near('slip', a, 100 - 100 * p.V * 1852 / 3600 / (p.P * p.n / 60), 0.15); ok('sensible slip', a > 3 && a < 27, a); ok('sensible turns', p.n >= 50 && p.n <= 220, p.n); },
  (p, a) => near('torque', a, p.P * 60 / (2 * Math.PI * p.n), a * 0.002),
  (p, a) => { near('ideal efficiency', a, disc(p.r / (1 - p.u), p.v * (1 - p.q), Math.PI * p.D ** 2 / 4), 0.003); ok('sensible efficiency', a > 0.6 && a < 0.9, a); }] };
for (const [id, L] of Object.entries(V)) {
  const G = make(id); near(id + ' examples', G.length, L.length, 0);
  L.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
    const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
    if (!i) console.log(id, j + 1, Q.ans, Q.unit); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans, i);
  } });
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
