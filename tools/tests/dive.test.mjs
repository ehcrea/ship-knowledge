// node tools/tests/dive.test.mjs: works out the submersible examples (tools/drawings/study_dive.py) a second way from the numbers printed in the question,
// for the textbook set and 400 random sets, checks the depth lab against sums done in small steps and against the measured light table,
// and checks the figures, labels and links of the lesson 'How a submersible dives'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_dive.py');
let n = 0, bad = 0, P, seed = 73;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const cut = (a, b) => { const i = s.indexOf(a); ok('found ' + a, i >= 0); return s.slice(i, s.indexOf(b, i) + b.length); };
const tf = (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); };
const make = new Function('t', 'tf', cut('function exDive(', '\n}\n') + ';return exDive;')((x) => x, tf);
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
// the push of the water on one half of a sphere, added up ring by ring (N); the depth is that of the middle
const half = (D, p) => { let F = 0; const m = 2000, R = D / 2; for (let i = 0; i < m; i++) { const a = (i + 0.5) / m * Math.PI / 2; F += p * Math.cos(a) * 2 * Math.PI * R * Math.sin(a) * R * Math.PI / 2 / m; } return F; };
const V = [
  (p, a) => { near('force on a half sphere', a, half(p.D, p.r * p.g * p.z) / p.g / 1000, 0.012 * a); ok('sensible', a > 80 && a < 3200, a); },
  (p, a) => { near('salt', a, p.m * 1000 * (p.b / p.a - 1), 1.01 + 0.0001 * p.m * 1000); ok('sensible', a > 30 && a < 600, a); },
  (p, a) => { near('floats level again', p.M + a * p.r / 1000, p.V * p.r, 0.0021); ok('sensible', a > 40 && a < 320, a); },
  (p, a) => { let left = a * p.P, h = 0; while (left > 0.5 * p.n * p.u) { left -= p.n * p.u; h++; } near('hours of oxygen', h, p.h, Math.ceil(p.P / p.n / p.u)); near('litres', a, p.n * p.h * p.u / p.P, 0.51); },
  (p, a) => { let T = 1, z = 0; const d = 0.001; while (T > p.P / 100) { T *= 1 - p.K * d; z += d; } near('depth of a colour', a, z, 0.06 + 0.004 * a); ok('sensible', a > 6 && a < 265, a); }];
const G = make('dive'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('propeller').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const { DV, diveAt } = new Function(cut('const DV = {', '\n}\n') + ';return { DV, diveAt };')();
// measured values for the clearest ocean water, per metre (Smith and Baker 1981, table 1: 650, 600, 580, 530 and 470 nm)
near('light table', JSON.stringify(DV.K) === JSON.stringify({ red: 0.35, orange: 0.245, yellow: 0.109, green: 0.0519, blue: 0.0175 }) ? 1 : 0, 1, 0);
for (let z = 0; z <= 300; z += 10) for (let l = 0; l <= 300; l += 25) for (const w of ['sea', 'lake']) {
  P = { z, l, w }; const a = diveAt(z, l, w, false), b = diveAt(z, l, w, true), rho = w === 'sea' ? 1025 : 1000;
  near('pressure', a.p, rho * 9.81 * z / 1000, 1e-6); near('about 1 bar every 10 m', a.bar, 1 + z / 10, 0.014 + 0.02 * z / 10); near('force', a.F, half(2.1, a.p * 1000) / 1e6, 0.0001 + a.F * 1e-5);
  near('Boyle', a.air * a.bar, 1.013, 1e-9); near('the weight she drops', a.net - b.net, 250, 1e-9); ok('without it she always rises', b.net < 0, b.net);
  ok('red goes first', z === 0 || (a.light.red < a.light.orange && a.light.orange < a.light.yellow && a.light.yellow < a.light.green && a.light.green < a.light.blue));
  if (l < 300) ok('more water, heavier', diveAt(z, l + 5, w, false).net > a.net);
}
P = {};
{ const trims = (w) => Array.from({ length: 61 }, (_, i) => i * 5).filter((l) => Math.abs(diveAt(100, l, w, false).net) < 4); ok('one position hangs still in the sea', trims('sea').join() === '250', trims('sea')); ok('and about 60 litres in a lake', trims('lake').join() === '60,65', trims('lake'));
  near('fresh water carries less', diveAt(0, 0, 'sea', false).lift - diveAt(0, 0, 'lake', false).lift, 200, 6); near('her weight', diveAt(0, 250, 'sea', false).weight, 8000, 0.001);
  ok('red as good as gone at 13 m', diveAt(13, 0, 'sea').light.red < 0.011); ok('almost only blue at 90 m', diveAt(90, 0, 'sea').light.green < 0.01 && diveAt(90, 0, 'sea').light.blue > 0.2); }
// figures in the lesson
const val = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\([^#]*\\)|\\d+) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
{ const [z, D, m] = val('DEEP'); near('force at 300 m', half(D, 1025 * 9.81 * z) / 9810, m, 2); ok('text', s.includes(`At ${z} m the water presses on this ${D} m sphere with the weight of about 1,065 tonnes`)); }
for (const [z, b] of val('BAR')) { near('bar', 1.013 + 1025 * 9.81 * z / 1e5, b, 0.25); ok('label', s.includes(`'${z} m: ${b} bar'`)); }
{ const [m, kg] = val('SALT'); near('salt water', m * 1000 * 0.025, kg, 1); ok('text', s.includes(`Salt water carries her about ${kg} kg better`)); near('oxygen', val('OXY'), 28.3, 0.5); ok('text', s.includes('about 28 litres an hour for each person')); }
ok('same figures on her page', /id: 'submersible'.*"front"/.test(s) && s.includes('"about 300 m"') && s.includes('"about 96 hours"'));
// wired in: steps, list of lessons, glossary words, labels
ok('six steps', s.includes('dive: 6')); ok('in the list', /'radio', 'dive'/.test(s)); ok('the lab is on the page', s.includes('<sc-if value="{{dpl.on}}"') && s.includes('dpl: depthLab(this, s)'));
for (const w of s.match(/id: 'dive', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g)) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(dv_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(dv_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 28, keys.size); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
