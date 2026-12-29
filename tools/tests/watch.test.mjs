// node tools/tests/watch.test.mjs: works out the examples on rest and watchkeeping (tools/drawings/study_watch.py) a second way from the numbers printed
// in the question, for the textbook set and 400 random sets, and checks the figures, drawings and labels of the lesson 'Awake on watch'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_watch.py');
let n = 0, bad = 0, P, seed = 83;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exWatch('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exWatch;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { // mark the day in steps of six minutes
    let rest = 0; for (let k = 0; k < 240; k++) { const h = k / 10; if (!(h < 6 || (h >= 12 && h < 18) || (h >= 18 && h < 18 + p.p))) rest += 0.1; } near('rest missing', a, 10 - rest, 0.02); ok('breaks the rule', a > 0, a); },
  (p, a) => { let d = 0; for (let k = 0; k < p.n; k++) d += 8 - p.s; near('debt', a, d, 0.05); ok('some debt', a > 0); },
  (p, a) => { // second by second
    let m = 0; for (let k = 0; k < p.m * 60 + 15 + 15 + p.k; k++) m += p.v * 1852 / 3600; near('miles', a, m / 1852, 0.006); ok('sensible', a > 0.3 && a < 6, a); },
  (p, a) => { let c = p.c; const dt = 1e-3, k = Math.LN2 / 5.5; for (let h = 0; h < p.h; h += dt) c -= k * c * dt; near('caffeine', a, c, 0.02 * c + 1); ok('less than at the start', a < p.c); },
  (p, a) => { near('all three fail', a, p.N * (1 / p.a) * (1 / p.b) * (1 / p.c), 0.02 * a + 0.06); near('without the alarm', p.y, p.N / p.a / p.b, 0.51); ok('the alarm helps', p.y > a); }];
const G = make('watch'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']').replace(/ \./g, ' 0.')), num = (k) => +py.match(new RegExp('^' + k + ' = (\\d+)', 'm'))[1], has = (name, ...x) => x.forEach((q) => ok(name, s.includes(q), q));
// figures in the lesson
{ const [d, w, parts, long, gap] = arr('REST'); has('rest', `at least ${d} hours of rest in any 24 hours, and ${w} hours in any 7 days`, `split into ${parts} parts at most, and one of them must be at least ${long} hours long`, `no more than ${gap} hours`, `'${d} hours of rest in every 24'`, `'${long} hours or more'`, `'At most ${gap} hours between'`, `'${w} hours of rest in every 7 days'`, `at least ${d} hours in any 24 hours and ${w} hours in any 7 days`);
  // the day and the week as drawn keep the rules
  const day = [...py.matchAll(/\((\d+), (\d+), (BLUE|PALE)\)/g)].filter((m) => m[3] === 'BLUE').map((m) => [+m[1], +m[2]]).filter(([a, b]) => b > a && b <= 24), rest = day.map(([a, b]) => b - a); near('drawn rest', rest.reduce((a, b) => a + b, 0), d, 0); ok('drawn parts', rest.length <= parts && Math.max(...rest) >= long); near('drawn week', 7 * +py.match(/width="\{(\d+) \/ 24 \* 112/)[1], w, 0);
  // the question about 10 hours in three parts
  const q = [[22, 26], [8, 11], [15, 18]].map(([a, b]) => b - a); near('question: ten hours', q.reduce((a, b) => a + b, 0), d, 0); ok('question: but not allowed', q.length > parts && Math.max(...q) < long); }
{ const [a, b, c, d, e] = arr('ALARM'); has('alarm', `Every ${a} to ${b} minutes a light`, `After ${c} seconds an alarm sounds on the bridge. After ${d} more`, `After ${e} more it calls other crew`, `'after ${a} to ${b} min'`, `'+ ${c} s'`, `'+ ${e} s'`); }
{ const [a, b] = arr('SLEEP'), [[l, m], [x, y]] = arr('SPLIT'); has('sleep', `${a} to ${b} hours of good sleep`, `You need ${a} to ${b} hours`, `two pieces, of ${l} to ${m} hours and ${x} to ${y} hours`, `'${l} to ${m} hours'`, `'${x} to ${y} hours'`); ok('less than needed', (l + m + x + y) / 2 < a);
  has('after the watch', `it took ${num('AFTER')} minutes on average`, `'${num('AFTER')} minutes until asleep'`, `about ${num('NODDED')}% of those on watch`); }
{ const [[a, b], [c, d]] = arr('LOW'); near('afternoon', c - 12, a, 0); has('body clock', `between ${a} and ${b} in the morning`, `between ${c - 12} and ${d - 12} in the afternoon`);
  const K = arr('KNOTS'), low = K.slice().sort((x, y) => x[1] - y[1])[0]; ok('lowest point of the curve', low[0] >= a && low[0] <= b); const dip = K.find(([h]) => h >= c && h <= d); ok('dip of the curve', dip && K.filter(([h]) => h > 10 && h < 21).every(([, v]) => v >= dip[1])); }
{ const [t, v, m] = arr('DOZE'); near('metres in a microsleep', v * 1852 / 3600 * t, m, 5); has('microsleep', `In ${t} seconds, a ship at ${v} knots sails about ${m} metres`, `'Asleep for ${t} s'`, `'at ${v} knots: ${m} m'`); }
{ const [a, b] = arr('NAP'), [c, d] = arr('COFFEE'); has('what helps', `A nap of about ${a} minutes`, `after more than ${b} minutes`, `after ${c} to ${d} minutes`, `'A nap: ${a} minutes'`); }
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', /LESSON_N = \{[^}]*\bwatch: 9\b/.test(s)); ok('in the list', /'watch', 'fire', 'enclosed'/.test(s)); const words = s.match(/id: 'watch', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(wt_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(wt_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
