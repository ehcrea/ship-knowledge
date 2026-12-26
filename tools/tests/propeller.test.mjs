// node tools/tests/propeller.test.mjs: works out the propeller examples (tools/drawings/study_propeller.py) a second way from the numbers printed in the question,
// for the textbook set and 400 random sets, checks the propeller lab against published values and its own balance of forces,
// and checks the figures and labels of the lesson 'How a propeller works'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_propeller.py');
let n = 0, bad = 0, P, seed = 61;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const cut = (a, b) => { const i = s.indexOf(a); ok('found ' + a, i >= 0); return s.slice(i, s.indexOf(b, i) + b.length); };
const tf = (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); };
const make = new Function('t', 'tf', cut('function exPropeller(', '\n}\n') + ';return exPropeller;')((x) => x, tf);
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d), deg = 180 / Math.PI;
const V = [
  (p, a) => { // walk round the circle in small straight steps
    let L = 0; for (let i = 0; i < 3600; i++) L += 2 * p.D / 2 * Math.sin(Math.PI / 3600); near('tip speed', a, L * p.n * 60 / 1000, 1); ok('sensible', a > 60 && a < 150, a); },
  (p, a) => { // turn the propeller for an hour and see how far she gets
    near('turns', a * 60 * p.P * (1 - p.s / 100) / 1852, p.V, p.V * 0.012); ok('sensible', a > 35 && a < 330, a); },
  (p, a) => { // the angle between two directions: along the blade and along the water
    const c = 2 * Math.PI * p.r, b = [c, p.P], w = [c * p.n / 60, p.v]; near('angle', a, Math.acos((b[0] * w[0] + b[1] * w[1]) / Math.hypot(...b) / Math.hypot(...w)) * deg, 0.2); ok('sensible', a > 0.5 && a < 25, a); },
  (p, a) => { near('thrust', a / 1.025 / (p.n / 60) ** 2 / p.D ** 4, p.K, p.K * 0.005); ok('sensible', a > 60 && a < 4500, a); },
  (p, a) => { // useful power over power in the shaft, both in kW
    const T = p.T * 1.025 * p.n ** 2 * p.D ** 4, Q = p.Q * 1.025 * p.n ** 2 * p.D ** 5; near('efficiency', a, T * p.v / (2 * Math.PI * p.n * Q) * 100, 0.8); ok('sensible', a > 40 && a < 75, a); }];
const G = make('propeller'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('radio').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
// the lab: RS and resAt come from the speed lab
const L = new Function(cut('const RS = {', 'function resAt(').replace(/function resAt\($/, '') + cut('function resAt(', '\n}\n') + cut('const PS = {', '\n}\n') + cut('function propAt(', '\n}\n') + ';return { RS, PS, resAt, propK, propAt };')();
const { RS, PS, resAt, propK, propAt } = L;
{ // published values for four blades and a blade area ratio of 0.55 (Helma, J. Mar. Sci. Eng. 2020, 8(3), 211)
  for (const [J, p, kt, kq, e] of [[0.699, 1, 0.181, 0.031, 0.651], [0.7007, 1.004, 0.1823, 0.03124, 0.6509]]) { const T = propK(PS.KT, J, p), Q = propK(PS.KQ, J, p); near('K_T', T, kt, 0.0006); near('K_Q', Q, kq, 0.0002); near('efficiency of the series', J * T / (2 * Math.PI * Q), e, 0.002); } }
{ // the five diagram values used in the last example
  const S = JSON.parse(s.match(/S = (\[\[0\.4, 0\.8.*?\]\])/)[1]); for (const [J, p, kt, kq] of S) { near('example K_T', propK(PS.KT, J, p), kt, 0.0006); near('example K_Q', propK(PS.KQ, J, p), kq, 0.00006); } }
for (let p = 3; p <= 7.51; p += 0.5) for (let r = 40; r <= 120; r += 10) {
  P = { p, r }; const c = propAt(p, r, 'calm'), h = propAt(p, r, 'heavy'), q = propAt(p, r, 'quay'), bal = (x, foul, k) => x.T * (1 - PS.TD) - resAt(RS.SHIPS.bulk, x.v, foul).R * k;
  near('thrust balances resistance', bal(c, 0, 1), 0, 0.5); near('the same in a headwind', bal(h, 0.3, 1.3), 0, 0.5);
  ok('a headwind slows her', h.v < c.v); ok('and the slip grows', h.slip > c.slip); ok('and the angle', h.phi - h.beta > c.phi - c.beta); ok('slip in the wake is larger', c.real > c.slip);
  ok('at the quay', q.v === 0 && q.slip === 1 && q.eta === 0 && q.T > c.T); ok('angles', c.phi > c.beta && c.beta > 0); ok('efficiency below the ideal', c.eta > 0.3 && c.eta < 2 / (1 + Math.sqrt(1 + c.T / (0.5 * RS.RHO * c.va ** 2 * Math.PI / 4 * PS.D ** 2))), c.eta);
  near('energy', c.eta * c.power, c.T * c.va, 0.001 * c.power); ok('more turns, more speed', propAt(p, r + 5, 'calm').v > c.v); ok('more pitch, more speed', propAt(p + 0.2, r, 'calm').v > c.v);
}
P = {};
{ const c = propAt(4.4, 105, 'calm'); ok('the first choice fits her engine', c.power < PS.MAX && c.v / RS.KN > 12 && c.v / RS.KN < 15, c.power, c.v / RS.KN); }
// figures in the lesson
const val = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\([^#]*\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
{ const [p, r, kn, way] = val('TURN'); near('speed without slip', p * r * 60 / 1852, 19.4, 0.05); near('way in one turn', kn * 1852 / 60 / r, way, 0.05); near('slip', 1 - way / p, 0.1, 0.001);
  ok('figures of step 2', s.includes(`that would be 19.4 knots. The ship makes ${kn} knots, so she moves only ${way} m`) && s.includes(`'The ship moves ${way} m'`) && s.includes("'Slip: 0.6 m'")); }
{ const [p, a, v] = val('TWIST'); [1, 0.6, 0.3].forEach((q, i) => { near('twist', Math.atan(p / (2 * Math.PI * 3 * q)) * deg, a[i], 0.55); near('speed of a part', 2 * Math.PI * 3 * q * 100 / 60 * 3.6, v[i], 0.55); ok('label', s.includes(`'${v[i]} km/h, ${a[i]}°'`)); }); }
{ const [T, va, d1, e1, d2, e2] = val('DISC'); for (const [d, e] of [[d1, e1], [d2, e2]]) { near('ideal efficiency', 200 / (1 + Math.sqrt(1 + T / (0.5 * 1.025 * va * va * Math.PI / 4 * d * d))), e, 0.6); ok('label', s.includes(`'${e}% useful at best'`) && s.includes(`'${d} m wide'`)); } }
// wired in: steps, list of lessons, glossary words, labels
ok('eight steps', s.includes('propeller: 8')); ok('in the list', /'propulsion', 'propeller'/.test(s)); ok('the lab is on the page', s.includes('<sc-if value="{{prl.on}}"') && s.includes('prl: propLab(this, s)'));
for (const w of s.match(/id: 'propeller', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g)) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(pw_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(pw_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 35, keys.size); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
