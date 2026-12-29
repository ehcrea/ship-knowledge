// node tools/tests/securing.test.mjs: works out the examples on securing cargo (tools/drawings/study_securing.py) a second way from the numbers printed
// in the question, for the textbook set and 400 random sets, and checks the figures, drawings and labels of the lesson 'Keeping the cargo in place'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_securing.py');
let n = 0, bad = 0, P, seed = 53;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exSecuring('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exSecuring;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d), rad = Math.PI / 180, G0 = 9.81;
// the greatest sideways acceleration felt in a roll, from the path of the container: position twice differentiated, plus gravity, along its floor
const felt = (A, T, h) => { const w = 2 * Math.PI / T, phi = (t) => A * rad * Math.cos(w * t), x = (t) => [h * Math.sin(phi(t)), h * Math.cos(phi(t))], d = T / 4000; let m = 0;
  for (let k = 0; k < 400; k++) { const t = T * k / 400, a = x(t - d), b = x(t), c = x(t + d), ax = (a[0] - 2 * b[0] + c[0]) / d / d, ay = (a[1] - 2 * b[1] + c[1]) / d / d; m = Math.max(m, Math.abs(ax * Math.cos(phi(t)) - (ay + G0) * Math.sin(phi(t)))); } return m; };
const V = [
  (p, a) => { // turn the weight into the axes of the deck
    const W = p.m * G0, th = p.a * rad, along = W * Math.cos(Math.PI / 2 - th), press = Math.sqrt(W * W - along * along); near('left for the lashings', a, along - p.u * press, 1.6); ok('needs lashings', a > 0, a); },
  (p, a) => { let k = 0, sum = 0; while (sum < p.m * G0 - 1e-9) { sum += p.B / 2; k++; } near('chains', a, k, 0); ok('sensible', a >= 1 && a <= 12, a); },
  (p, a) => { // add lashings one by one until the load stays put
    const hold = (k) => { const C = p.M / 1.5 * k, th = p.al * rad; return p.u * (p.m * G0 + C * Math.sin(th)) + C * Math.cos(th); }, F = p.m * p.a; let k = 0; while (hold(k) < F - F * 0.004) k++;
    ok('enough lashings', hold(a) >= F * 0.994, hold(a), F); ok('not one too many', hold(a - 1) < F * 1.006, hold(a - 1), F); ok('close', Math.abs(a - k) <= 1); ok('sensible', a >= 1 && a <= 16, a); },
  (p, a) => { // moment around the lower edge, with a push that grows step by step
    let x = 0; while (x * p.h < G0 * p.b / 2) x += 0.001; near('tips at', a, x, 0.06); },
  (p, a) => near('felt in the roll', a, felt(p.A, p.T, p.h), 0.13)];
const G = make('securing'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('stowage').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const arr = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']')), has = (name, ...x) => x.forEach((q) => ok(name, s.includes(q), q)), c3 = (x) => x.toLocaleString('en');
{ const [a, w, p] = arr('TILT'); near('pull sideways', w * Math.sin(a * rad), p, 0.5); near('a third', Math.sin(a * rad), 1 / 3, 0.02); has('tilt', `leans over to ${a}°`, `container of ${w} tonnes that is about ${p} tonnes`, `'The ship leans ${a}°'`, `'Weight: ${w} t'`, `'Pull sideways: ${p} t'`, `sine of ${a}° is ${Math.sin(a * rad).toFixed(2)}`); }
{ const g = arr('GRIP'); g.forEach(([m, a]) => near('slides at', Math.atan(m) / rad, a, 0.5)); has('grip', `leans about ${g[1][1]}°, and on rubber or wood at about ${g[2][1]}°`, `'slides at about ${g[1][1]}°'`, `'slides at about ${g[2][1]}°'`); }
{ const [k, lo, hi] = arr('ROAD'); near('ten tonnes', k / G0, 10, 0.3); has('trucks', `between ${lo}° and ${hi}°`, `at least ${k} kN, the weight of about 10 tonnes`, `'${lo}° to ${hi}°'`, `'Each chain: at least ${k} kN'`); }
{ const [m, k, c] = arr('PULL'); near('rule of thumb', Math.ceil(m * G0 / k), c, 0); has('lashings', `machine of ${m} tonnes weighs about ${m * 10} kN. With lashings of ${k} kN, that makes four on each side`, `'${m} t'`, `'${c} × ${k} kN'`); near('question: six', Math.ceil(60 * G0 / 100), 6, 0); }
{ const [A, h, T, a, U, b] = arr('STIFF'); near('stiff', felt(A, T, h), a, 0.06); near('tender', felt(A, U, h), b, 0.06); near('almost half', a / G0, 0.48, 0.02); near('a third', b / G0, 1 / 3, 0.02);
  has('rolling', `rolls ${A}° to each side, and a container stands ${h} m above`, `back in ${T} seconds`, `In ${U} seconds it is about a third`, `'${a} m/s²'`, `'${b} m/s²'`, `'Very stable: ${T} seconds'`, `'Less stable: ${U} seconds'`); }
{ const [y, c, w, h] = arr('LOST'), [Y, l, m] = arr('YEAR'); has('the loss', `In January ${y} a very large ship lost ${c} containers`, `reached force ${w}, and waves of ${h} m`, `about ${c3(l)} of ${m} million containers in ${Y}`, `loss of ${c} containers in ${y}`); }
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', /LESSON_N = \{[^}]*\bsecuring: 9\b/.test(s)); ok('in the list', /'roro', 'securing'\]/.test(s)); const words = s.match(/id: 'securing', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(sg_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(sg_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 35); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
