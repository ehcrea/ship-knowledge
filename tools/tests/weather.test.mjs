// node tools/tests/weather.test.mjs: works out the examples on weather and routes (tools/drawings/study_weather.py) a second way from the numbers printed
// in the question, for the textbook set and 400 random sets, and checks the figures, drawings and labels of the lesson 'Weather and the route'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_weather.py');
let n = 0, bad = 0, P, seed = 97;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exWeather('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exWeather;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d), rad = Math.PI / 180;
// the angle between two places, from their positions in space
const vec = (la, lo) => [Math.cos(la * rad) * Math.cos(lo * rad), Math.cos(la * rad) * Math.sin(lo * rad), Math.sin(la * rad)];
const arc = (a, b) => { const p = vec(...a), q = vec(...b), c = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; return Math.atan2(Math.hypot(...c), p[0] * q[0] + p[1] * q[1] + p[2] * q[2]) / rad * 60; };
const steer = (a, b, N = 20000) => { // a constant course: small steps along the straight line of a Mercator chart
  const m = (la) => Math.log(Math.tan(Math.PI / 4 + la * rad / 2)), im = (y) => (2 * Math.atan(Math.exp(y)) - Math.PI / 2) / rad; let L = 0, o = a;
  for (let k = 1; k <= N; k++) { const q = [im(m(a[0]) + (m(b[0]) - m(a[0])) * k / N), a[1] + (b[1] - a[1]) * k / N]; L += Math.hypot(q[0] - o[0], (q[1] - o[1]) * Math.cos((q[0] + o[0]) / 2 * rad)) * 60; o = q; } return L; };
const V = [
  (p, a) => { near('miles shorter', a, steer([p.a, 0], [p.a, p.d], 200) - arc([p.a, 0], [p.a, p.d]), 1.6); ok('shorter', a > 0, a); },
  (p, a) => { let A = 0, B = 0; const k = 0.05; for (let x = 0; x < p.P - 1e-6; x += k) A += k / p.v; for (let x = 0; x < p.P + p.e - 1e-6; x += k) B += k / p.V; near('hours saved', a, A - B, 0.12); ok('worth it', a > 0, a); },
  (p, a) => { let h = 0, d = p.D; while (d - p.e > p.g + 1e-9) { d -= p.c / 100; h += 0.01; } near('gales arrive', a, h, 0.07); ok('some time left', a > 3); },
  (p, a) => { near('push', a, (p.u + p.c) ** 2 / (p.u - p.c) ** 2, 0.06); ok('harder', a > 1); },
  (p, a) => { // power with the cube of the speed, hour by hour
    const T = p.D / p.V, U = T + p.h, v = p.D / U; near('percent saved', a, 100 * (1 - (v ** 3 * U) / (p.V ** 3 * T)), 1); ok('sensible', a > 5 && a < 45, a); }];
const G = make('weather'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('tides').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']')), has = (name, ...x) => x.forEach((q) => ok(name, s.includes(q), q)), c3 = (x) => x.toLocaleString('en');
{ const [m, v, h, M, V2, H] = arr('WAY'); near('through', m / v, h, 0); near('round', M / V2, H, 0); has('the way', `it is ${c3(m)} miles, but in the storm the ship makes only ${v} knots: ${h} hours`, `way round is ${M - m} miles longer`, `makes ${V2} knots and arrives after ${H} hours`, `'${c3(m)} miles at ${v} knots: ${h} hours'`, `'${c3(M)} miles at ${V2} knots: ${H} hours'`); }
{ const [g, c, top] = arr('GC'), [a, b] = arr('PORTS'); near('great circle', arc(a, b), g, 5); near('constant course', steer(a, b), c, 5);
  let hi = 0; { const p = vec(...a), q = vec(...b), w = arc(a, b) / 60 * rad; for (let t = 0; t <= 1; t += 0.001) hi = Math.max(hi, Math.asin((Math.sin((1 - t) * w) * p[2] + Math.sin(t * w) * q[2]) / Math.sin(w)) / rad); } ok('almost that far north', hi < top && hi > top - 0.6, hi);
  has('curve', `is about ${c3(c)} miles`, `about ${c3(g)} miles`, `almost ${top}° north`, `'Constant course: ${c3(c)} miles'`, `'Great circle: ${c3(g)} miles'`); }
{ const B = arr('BFT'); has('beaufort', ...B.map(([k, h]) => `'${h} m'`), ...B.map(([k]) => `'Force ${k}`)); const T = s.match(/On the open sea, force 4[^']*/)[0]; ok('heights in the text', B.every(([k, h]) => new RegExp(`force ${k} (makes waves of )?about ${String(h).replace('.', '\\.')} m`).test(T)), T); }
{ const [L, w, h] = arr('HEAVY'); near('0.8 L', w, 0.8 * L, 1e-9); near('0.04 L', h, 0.04 * L, 1e-9); has('heavy weather', `ship of ${L} m`, `longer than ${w} m and higher than ${h} m`, `'Ship: ${L} m'`, `'Waves: ${w} m long, ${h} m high'`); }
{ const [u, c, r, l] = arr('TWO'), g = +py.match(/^GALE = (\d+)/m)[1]; near('right side', u + c, r, 0); near('left side', u - c, l, 0); has('storm', `blows at ${u} knots and the storm moves at ${c}`, `about ${r} knots. On the left about ${l}`, `gales, ${g} knots or more`, `'${r} knots'`, `'${l} knots'`, `a gale, ${g} to 40 knots`, `${g} to 40 knots, ${Math.round(g * 1.852)} to ${Math.round(40 * 1.852)} km/h`); }
{ const M = arr('MISS'); has('forecast', `by ${M[0][1]} nautical miles on average after ${M[0][0]} hours, ${M[1][1]} after two days and ${M[2][1]} after five`, ...M.map((x) => `'${x[1]} miles'`)); ok('gets worse', M[0][1] < M[1][1] && M[1][1] < M[2][1]); near('days', M[1][0] / 24, 2, 0); near('five days', M[2][0] / 24, 5, 0); }
{ const [p, h] = arr('LOST'); has('the loss', `with ${p} people on board`, `almost ${h} hours old`, `${h} hours old'`); }
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', /LESSON_N = \{[^}]*\bweather: 9\b/.test(s)); ok('in the list', /'motions', 'weather'/.test(s)); const words = s.match(/id: 'weather', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(wx_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(wx_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
