// node tools/tests/enclosed.test.mjs: works out the examples on enclosed spaces (tools/drawings/study_enclosed.py) a second way from the numbers printed
// in the question, for the textbook set and 400 random sets, and checks the figures and labels of the lesson 'Spaces that kill without warning'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_enclosed.py');
let n = 0, bad = 0, P, seed = 71;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exEnclosed('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exEnclosed;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { // blow in air minute by minute
    let air = 0, m = 0; while (air < p.V * p.n) { air += p.Q / 600; m += 0.1; } near('fan time', a, m / 60, 0.06); ok('sensible', a > 0 && a <= 24, a); },
  (p, a) => { // small steps: fresh air in, mixed air out
    let o = p.c; const k = 20000, dt = p.m / 60 / k; for (let i = 0; i < k; i++) o += p.Q * dt / p.V * (20.9 - o); near('oxygen', a, o, 0.12); ok('between', a >= p.c && a <= 20.9, a); },
  (p, a) => { // rust kilogram by kilogram: 112 g of iron bind 48 g of oxygen
    let ox = p.V * 0.209, k = 0; const rest = p.V - ox, dk = 0.002; while (ox / (ox + rest) > p.x / 100) { ox -= dk * 48 / 112 / 1.33; k += dk; } near('iron', a, k, 0.02 * k + 0.05); },
  (p, a) => { // share of the whole room
    near('ppm back', a / (p.V * 1000) * 1e6, p.p, 0.02 * p.p + 0.2); ok('sensible', a >= 1 && a <= 400, a); },
  (p, a) => { near('reading back', a / 1e6 / (p.g / 100) * 100, p.x, 0.05); ok('below the limit', a / 1e4 < p.g, a); }];
const G = make('enclosed'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
// figures in the lesson
{ const [air, slow, faint, dead] = arr('LEVELS'); ok('levels', s.includes(`Fresh air is ${air}% oxygen`) && s.includes(`Below ${slow}% you think slowly`) && s.includes(`Below ${faint}% you may pass out, and below ${dead}% you die`));
  ok('level labels', [`Fresh air: ${air}%`, `Under ${slow}%: slow`, `Under ${faint}%: you may`, `Under ${dead}%: death`].every((x) => s.includes(x))); }
{ const R = arr('RUST_T'), at = (o) => Math.round(R.find((r) => r[1] === o)[0]); ok('time goes up, oxygen down', R.every((r, i) => !i || (r[0] > R[i - 1][0] && r[1] < R[i - 1][1])));
  ok('rust text', s.includes(`15% after ${at(15)} hours, 10% after ${at(10)} hours and 6% after ${at(6)} hours`)); for (const o of [15, 10, 6]) ok('rust label', s.includes(`'${o}% after ${at(o)} hours'`), o); ok('10% within a day', at(10) < 24); }
{ const [a, b, c, d] = arr('DEPTH'); ok('depth', s.includes(`it held ${a}% oxygen, just below the deck ${b}%, and at the foot of the ladder only ${c} to ${d}%`) && s.includes(`${a}% at the hatch`) && s.includes(`${b}% just below the deck`) && s.includes(`${c} to ${d}% at the bottom`)); }
{ const [o, c, g, p] = arr('LIMITS'); near('half the limit', p, 50, 0); ok('limits', s.includes(`oxygen ${o}%, CO₂ under ${c}%, burnable gas under ${g}% of the amount that can burn, and each poison under half its limit`) && s.includes(`Oxygen: ${o}%`) && s.includes(`CO₂: under ${c}%`) && s.includes(`Burnable gas: under ${g}%`)); }
{ const h = +py.match(/^PERMIT = (\d+)/m)[1]; ok('permit', s.includes(`It lasts at most ${h} hours`) && s.includes(`At most ${h} hours`) && s.includes(`lasts at most ${h} hours.`)); }
near('iron and oxygen', 48 / 112, 0.43, 0.002);
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', s.includes('enclosed: 9')); ok('in the list', /'fire', 'enclosed', 'lifeboats'/.test(s)); const words = s.match(/id: 'enclosed', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(es_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(es_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
