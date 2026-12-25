// node tools/tests/navigation.test.mjs: works out the navigation examples (tools/drawings/study_navigation.py) a second way from the numbers printed
// in the question, for the textbook set and 400 random sets, and checks the figures and drawings of the lesson 'Finding the way at sea'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_navigation.py');
let n = 0, bad = 0, P, seed = 31;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exNavigation('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exNavigation;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d), rad = Math.PI / 180, NM = 1.852;
// a round Earth on which one minute of latitude is one nautical mile
const RE = 60 / rad, vec = (la, lo) => [Math.cos(la * rad) * Math.cos(lo * rad), Math.cos(la * rad) * Math.sin(lo * rad), Math.sin(la * rad)];
const great = (a, b) => { const u = vec(...a), v = vec(...b), c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; return RE * Math.atan2(Math.hypot(...c), u[0] * v[0] + u[1] * v[1] + u[2] * v[2]); };
// distance to the horizon in nautical miles over an Earth of radius k times 6371 km; air that bends light by the usual amount acts like a larger Earth
const horizon = (h, k = 1) => Math.sqrt(2 * 6371000 * k * h + h * h) / 1000 / NM;
const V = [
  (p, a) => { const g = great([p.a, 0], [p.a + p.p / 60, p.q / 60]); near('distance on a round Earth', a, g, 0.12 + g * 0.002); near('course', p.C, Math.atan2(p.e, p.p) / rad, 0.6); },
  (p, a) => { const mag = p.c - p.d; near('magnetic', p.g, mag, 0); near('true', a, mag + p.v, 0); ok('a course', a > 0 && a < 360); },
  (p, a) => { // walk along the track and look at the lighthouse from both places
    const L = [a * Math.sin(p.b * rad), p.V * p.m / 60 + a * Math.cos(p.b * rad)], b1 = Math.atan2(L[0], L[1]) / rad; near('first angle', b1, p.a, 0.2); near('passing distance', p.A, L[0], 0.02); ok('not past it', p.b <= 90); },
  (p, a) => { near('horizon with refraction', a, horizon(p.h, 7 / 6) + horizon(p.H, 7 / 6), 0.15 + a * 0.006); ok('further than without air', a > horizon(p.h) + horizon(p.H)); },
  (p, a) => { near('radar', a, p.u * 1e-6 * 299792458 / 2 / 1852, 0.02); ok('sensible range', a > 1 && a < 24); }];
const G = make('navigation'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
// the figures in the lesson
near('a minute of longitude at 45°', Math.cos(45 * rad), 0.71, 0.005); near('at 60°', Math.cos(60 * rad), 0.5, 1e-9); near('one mile out and back', 2 * 1852 / 299.792458, 12.4, 0.05);
near('3.86 km is 2.08 miles', 3.86 / NM, 2.08, 0.005); near('horizon without air', horizon(1), 1.93, 0.005);
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
const [c, d, v] = arr('COMPASS'); ok('compass to true', s.includes(`Compass: 0${c}°`) && s.includes(`True course: 0${c + d + v}°`) && s.includes(`Deviation: ${d}° east`) && s.includes(`Variation: ${v}° east`));
const [kn, cur, k] = arr('DR'); ok('dead reckoning', s.includes(`${kn} knots for one hour is ${kn} miles`) && s.includes(`here ${cur} miles in that hour`) && 110 + kn * k < 900);
// the three bearings: a small triangle around the ship
{ const M = arr('MARKS'), S = arr('SHIP'), O = arr('OFF'), B = M.map(([x, y], i) => { const l = Math.hypot(S[0] - x, S[1] - y), u = [(S[0] - x) / l, (S[1] - y) / l]; return [[S[0] - u[1] * O[i], S[1] + u[0] * O[i]], u]; });
  const X = [[0, 1], [1, 2], [2, 0]].map(([i, j]) => { const [a, u] = B[i], [b, w] = B[j], t = ((b[0] - a[0]) * w[1] - (b[1] - a[1]) * w[0]) / (u[0] * w[1] - u[1] * w[0]); return [a[0] + u[0] * t, a[1] + u[1] * t]; });
  for (const p of X) ok('a corner near the ship', Math.hypot(p[0] - S[0], p[1] - S[1]) < 30, p); ok('but not one point', Math.hypot(X[0][0] - X[1][0], X[0][1] - X[1][1]) > 5);
  for (let i = 0; i < 3; i++) { const a = Math.abs(Math.atan2(B[i][1][0], B[i][1][1]) - Math.atan2(B[(i + 1) % 3][1][0], B[(i + 1) % 3][1][1])) / rad; ok('the lines cross well', a > 30 && a < 150, a); } }
// wired in: steps, list of lessons, glossary words, sources, questions, and every label
ok('eight steps', s.includes('navigation: 8')); ok('in the list', /'navigation', 'tides'/.test(s)); const words = s.match(/id: 'navigation', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = [...new Set([...s.matchAll(/\{\{an\.l\.(nv_\w+)\}\}/g)].map((m) => m[1]))]; near('labels used and defined', keys.length, new Set([...s.matchAll(/\b(nv_\w+): t\(/g)].map((m) => m[1])).size, 0); for (const q of keys) ok('label ' + q, s.includes(`${q}: t(`), q); }
ok('no empty glossary entry', !/,\s*(\/\*[^*]*\*\/\s*)*,/.test(s.slice(s.indexOf('const GLOSS = ['), s.indexOf('\n];', s.indexOf('const GLOSS = ['))).replace(/"(\\.|[^"\\])*"|'(\\.|[^'\\])*'/g, '""')));
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
