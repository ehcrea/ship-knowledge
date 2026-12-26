// node tools/tests/lifeboats.test.mjs: works out the examples on lifeboats and liferafts (tools/drawings/study_lifeboats.py) a second way from the numbers printed
// in the question, for the textbook set and 400 random sets, and checks the figures and labels of the lesson 'Lifeboats and liferafts'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_lifeboats.py');
let n = 0, bad = 0, P, seed = 83;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exLifeboats('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exLifeboats;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const V = [
  (p, a) => { // fall in small steps of time
    let v = 0, x = 0; const dt = 1e-4; while (x < p.h) { v += p.g * dt; x += v * dt; } near('speed', a, v * 3.6, 0.7); ok('sensible', a > 40 && a < 100, a); },
  (p, a) => { // weight of the water standing on the plate, ring by ring
    let F = 0; const k = 2000, dr = p.d / 200 / k; for (let i = 0; i < k; i++) F += 2 * Math.PI * (i + 0.5) * dr * dr * p.z * p.r * p.g; near('push', a, F, 0.01 * F + 1); },
  (p, a) => { // one tube, filled litre by litre, until it carries everyone
    const m = p.n * p.a + p.e; let L = 0; while (L * p.r / 1000 < m) L++; near('tube', a, L / 1000, 0.007); ok('sensible', a > 0.4 && a < 5, a); },
  (p, a) => { // twenty thin layers, each with its own resistance
    let r = 0; for (let i = 0; i < 20; i++) r += p.m / 20 / (p.k * p.A); near('heat', a, (p.s - p.T) / r, 1); ok('sensible', a > 150 && a < 1000, a); },
  (p, a) => { // hour by hour after a dry first day
    let w = p.c * p.a, h = 24; while (w > 1e-9) { w -= p.n * p.b / 24; h++; } near('days', a, h / 24, 0.1); ok('not more people than places', p.n <= p.c); }];
const G = make('lifeboats'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
// figures in the lesson
{ const [j, mouth] = arr('JACKET'), [m, h, c] = arr('SUIT'); ok('lifejacket', s.includes(`easy to put on in ${j} minute.`) && s.includes(`about ${mouth} cm above the water`) && s.includes(`'${mouth} cm above the water'`) && s.includes(`On in ${j} minute'`));
  ok('suit', s.includes(`goes on in ${m} minutes`) && s.includes(`more than ${c} °C in ${h} hours`) && s.includes(`On in ${m} minutes`) && s.includes(`Tested for ${h} hours`)); }
{ const [trim, list] = arr('DAVIT'); ok('davits', trim === 10 && s.includes(`when the ship leans over by ${list}°`) && s.includes(`the ship at ${list}°`)); ok('drawing leans as far', s.includes(`rotate(-${list}deg)}to{transform:rotate(${list}deg)`)); }
{ const [drop, min, deep] = arr('RAFT_N'); ok('raft', drop === 18 && s.includes(`within about ${min} minute when that line`) && s.includes(`before it is ${deep} metres under water`)); }
{ const [a, b, c] = arr('COLD'); ok('cold water', s.includes(`Cold water: ${a}, ${b}, ${c}`) && s.includes(`for about ${a} minute.`) && s.includes(`about ${b} minutes in which`) && s.includes(`about ${c} hour before the cold`)); }
{ const [w, e] = arr('RATION'), k = e.toLocaleString('en-US'); ok('rations', s.includes(`${w} litres of water and ${k} kJ of food for each person`) && s.includes(`'${w} litres of water each'`) && s.includes(`'${k} kJ of food each'`)); }
{ const [m, q] = arr('DRILL'); ok('drills', m === 1 && s.includes(`a drill each month, and each lifeboat goes into the water every ${q} months`) && s.includes(`Every ${q} months:`)); }
// wired in: steps, list of lessons, glossary words, labels
ok('ten steps', s.includes('lifeboats: 10')); ok('in the list', /'fire', 'enclosed', 'lifeboats'/.test(s)); const words = s.match(/id: 'lifeboats', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(lb_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(lb_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
