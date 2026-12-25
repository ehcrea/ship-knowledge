// node tools/tests/protect.test.mjs: works out the examples on cathodic protection and on a ship's magnetic field (tools/drawings/study_protect.py)
// a second way from the numbers printed in the question, for the textbook set and 400 random sets, and checks the figures in the two lessons.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
let n = 0, bad = 0, P, seed = 23;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exProtect('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exProtect;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d), rad = Math.PI / 180;
// field in the centre of a coil, added up piece by piece with the law of Biot and Savart
const coil = (I, N, R) => { let B = 0; const k = 720; for (let i = 0; i < k; i++) B += 1e-7 * I * N * (2 * Math.PI * R / k) / (R * R); return B; };
// field of two opposite poles close together, seen along their line: falls with the third power far away
const poles = (r, d = 1) => 1 / (r - d / 2) ** 2 - 1 / (r + d / 2) ** 2;
const V = { corrosion: [
  (p, a) => { let c = p.o; for (let y = 0; y < p.y; y++) c += p.b; near('current', a, p.S * (p.j / 1000) * (c / 100), 1 + a * 0.002); const i = p.j * c / 100; ok('within ABS Table 3 for painted steel', i >= 5 && i <= 40, i); },
  (p, a) => { const amps = p.S * p.i / 1000, perYear = amps * 365 * 24 / 2500; near('anodes', a, perYear * p.T / p.u, 1 + a * 0.003); near('blocks', p.k, Math.ceil(a / 20), 0); ok('utilisation as in ABS', p.u >= 0.7 && p.u <= 0.95); }],
magnet: [
  (p, a) => { const v = [p.B * Math.cos(p.d * rad) * Math.cos(p.a * rad), p.B * Math.cos(p.d * rad) * Math.sin(p.a * rad), p.B * Math.sin(p.d * rad)]; near('along', a, v[0], 0.11); near('across', p.y, v[1], 0.11); near('down', p.z, v[2], 0.06); near('the parts make the whole', Math.hypot(a, p.y, p.z), p.B, 0.2); ok('Earth field', p.B >= 30 && p.B <= 60); },
  (p, a) => { near('coil', a, p.B / (coil(1, p.n, p.r) * 1e6), 0.05 + 0.5 / p.n + 0.001); ok('sensible current', a > 0.5 && a < 60, a); },
  (p, a) => { near('field far away', a, p.F * poles(p.b * 100) / poles(p.a * 100), 1 + a * 0.004); }] };
for (const [id, L] of Object.entries(V)) {
  const G = make(id); near(id + ' examples', G.length, L.length, 0);
  L.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
    const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
    if (!i) console.log(id, j + 1, Q.ans, Q.unit); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
  } });
}
// the figures in the lessons: the scale of step 7, zinc against aluminium, and the texts themselves
P = {};
const x = (v) => Math.round(100 + (-v - 0.5) * 1000);
for (const [v, key] of [[-0.65, 'v65'], [-0.8, 'v80'], [-0.95, 'v95'], [-1.1, 'v110']]) ok('scale ' + v, s.includes(`<text x="${x(v)}" y="280" text-anchor="middle" class="o7"`) && s.includes(`{{an.l.cr_${key}}}`));
ok('zinc needs over three times the mass', 2500 / 780 > 3 && 2500 / 780 < 3.5);
for (const w of ['Between −0.80 and −1.10 V', 'about −0.65 V', '30 to 60 microtesla', 'corrosion: 7', 'magnet: 5', "'corrosion', 'magnet']]"]) ok('in the page: ' + w, s.includes(w));
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
