// node tools/tests/ocean.test.mjs: works out the examples of 'The ocean below' (tools/drawings/study_ocean.py) a second way from the numbers printed in
// the question, for the textbook set and 400 random sets; checks the dive past the animals (speed of sound against a second formula, zones, depths,
// what is drawn where) and the figures, labels and links of the lesson; and two Dutch texts that once held a German word and an empty explanation.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_ocean.py');
let n = 0, bad = 0, P, seed = 41;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const cut = (a, b) => { const i = s.indexOf(a); ok('found ' + a, i >= 0); return s.slice(i, s.indexOf(b, i) + b.length); };
const tf = (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); };
const make = new Function('t', 'tf', cut('function exOcean(', '\n}\n') + ';return exOcean;')((x) => x, tf);
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
const medwin = (T, S, z) => 1449.2 + T * (4.6 + T * (-0.055 + T * 0.00029)) + (1.34 - 0.01 * T) * (S - 35) + 0.016 * z;
const mackenzie = (T, S, D) => 1448.96 + 4.591 * T - 5.304e-2 * T ** 2 + 2.374e-4 * T ** 3 + 1.34 * (S - 35) + 1.63e-2 * D + 1.675e-7 * D ** 2 - 1.025e-2 * T * (S - 35) - 7.139e-13 * T * D ** 3;
near('check value of the formula of Mackenzie', mackenzie(25, 35, 1000), 1550.744, 0.0006);
const V = [
  (p, a) => { let d = 0; const dt = 0.001; for (let t = 0; t < p.T / 2 - dt / 2; t += dt) d += p.c * dt; near('depth', a, d, 2); ok('sensible', a >= 300 && a <= 9000, a); },
  (p, a) => { near('speed', a, medwin(p.T, p.S, p.z), 0.1); near('against the other formula', a, mackenzie(p.T, p.S, p.z), 1.3); ok('sensible', a > 1450 && a < 1560, a); },
  (p, a) => { near('heavier', a, p.u * (p.T1 - p.T2) - p.v * (p.S1 - p.S2), 0.011); ok('deep water is the heavier', a > 0.4 && a < 6, a); },
  (p, a) => { near('volume', a, 1e6 * p.m * (p.b - p.a) / (p.a * p.b), 1.5); ok('sensible', a > 100 && a < 700, a); }];
const G = make('ocean'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('dive').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const { OC, oceanAt, oceanY, OC_LIFE } = new Function(cut('const OC = {', '\n}\n') + cut('const oceanY', '\n') + cut('const OC_LIFE', '\n') + ';return { OC, oceanAt, oceanY, OC_LIFE };')();
let slow = [0, 9999], last = 99;
for (let z = 0; z <= 4000; z += 10) { P = { z }; const a = oceanAt(z);
  near('sound', a.c, mackenzie(a.T, 35, z), 1e-6); if (z <= 1000) near('sound, second formula', a.c, medwin(a.T, 35, z), 1); near('about 1 bar every 10 m', a.bar, z / 10, 0.006 * z / 10 + 1e-9);
  near('blue light', a.light, Math.pow(0.9826522, z), 1e-4); ok('never warmer going down', a.T <= last + 1e-9); last = a.T; if (a.c < slow[1]) slow = [z, a.c]; near('zone', a.zone, z <= 200 ? 0 : z <= 1000 ? 1 : 2, 0);
}
P = {}; near('slowest near 1,000 m', slow[0], 1000, 100); near('about 1,500 m/s', slow[1], 1500, 20); ok('deep sea 0 to 4 degrees', [2000, 3000, 4000].every((z) => oceanAt(z).T >= 0 && oceanAt(z).T <= 4));
near('one degree against 250 m', 250 * 0.016, medwin(5.5, 35, 0) - medwin(4.5, 35, 0), 0.2);
// every animal is drawn inside the depths its text gives
const RANGE = { turtle: [0, 44], reef: [0, 60], manta: [0, 672], coral: [39, 3380], lantern: [300, 1500, 10, 100], jelly: [200, 1000, 0, 200], angler: [300, 4000], worms: [2000, 3000] };
near('eight animals', OC_LIFE.length, 8, 0);
for (const [id, day, night] of OC_LIFE) { const [a, b, c = a, d = b] = RANGE[id]; ok('day ' + id, day >= a && day <= b, day); ok('night ' + id, night >= c && night <= d, night); ok('can be clicked ' + id, s.includes(`{{ocl.hit.${id}}}`)); ok('has a text ' + id, new RegExp('\\b' + id + ': \\[t\\(').test(s)); }
ok('two rise at night', OC_LIFE.filter((a) => a[2] < a[1]).map((a) => a[0]).join() === 'lantern,jelly'); near('scale', oceanY(1000), 810, 1e-9); near('scale', oceanY(4000), 1560, 1e-9);
// figures in the lesson
for (const [k, z, w] of [[0.35, 13, 'red light is left at 13 m'], [0.0175, 260, 'blue at about 260 m']]) { near('1% left', Math.exp(-k * z), 0.01, 0.0008); ok('text', s.includes(w)); }
ok('four times as fast as in air', 1500 / 343 > 4 && s.includes('more than four times as fast as in air'));
{ const table = JSON.parse('[' + py.match(/^TEMP = \((.*)\) +#/m)[1].replace(/\(/g, '[').replace(/\)/g, ']') + ']'); ok('same temperatures in the drawing and in the dive', JSON.stringify(table) === JSON.stringify(OC.T)); }
// wired in: steps, list of lessons, glossary words, labels
ok('seven steps', s.includes('ocean: 7')); ok('in the list', /'dive', 'ocean'/.test(s)); ok('the dive is on the page', s.includes('<sc-if value="{{ocl.on}}"') && s.includes('ocl: oceanLab(this, s)'));
for (const w of s.match(/id: 'ocean', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g)) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(oc_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(oc_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40, keys.size); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
// Dutch: no German words left over, and 'stuurboord' explained by its parts
{ const nl = read('../i18n/nl.tsv'), row = (k) => nl.split('\n').find((l) => l.startsWith(k + '\t')) || ''; ok('no German coaming', !/s[üu]ll/i.test(nl)); ok('hatch', row('1vjfff8').endsWith('heet het luikhoofd.')); ok('starboard', !/oude stuurboord/.test(nl) && row('13ab6an').includes('waar vroeger het stuur zat')); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
