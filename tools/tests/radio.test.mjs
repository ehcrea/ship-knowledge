// node tools/tests/radio.test.mjs: works out the radio examples (tools/drawings/study_radio.py) a second way from the numbers printed in the question,
// for the textbook set and 400 random sets, and checks the figures and labels of the lesson 'Calling for help at sea'.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_radio.py');
let n = 0, bad = 0, P, seed = 59;
const ok = (name, c, ...x) => { n++; if (!c) { bad++; if (bad < 30) console.log('FAIL', name, ...x, JSON.stringify(P)); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const at = s.indexOf('function exRadio('), src = s.slice(at, s.indexOf('\n}\n', at) + 2);
const make = new Function('t', 'tf', src + ';return exRadio;')((x) => x, (x, v) => { P = v; return x.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : (ok('missing ' + k, false), m))); });
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, f = (x, d) => x.toFixed(d);
// line of sight over an Earth a third larger, straight from the geometry, in nautical miles
const Re = 6371000 * 4 / 3, see = (h) => Math.sqrt((Re + h) ** 2 - Re ** 2) / 1852;
const V = [
  (p, a) => { near('range', a, see(p.a) + see(p.b), 0.02 * a); /* the usual rule rounds 2.226 to 2.2, 1.2% low */ ok('sensible', a > 10 && a < 60, a); },
  (p, a) => { // fly minute by minute: out, wait, back
    let fuel = (p.E - p.r) * 60, way = 0; while (way < p.d) { way += p.v / 600; fuel -= 0.1; } while (way > 0) { way -= p.v / 600; fuel -= 0.1; } near('time with the ship', a, fuel, 1); ok('sensible', a > 20 && a < 240, a); },
  (p, a) => { // drift minute by minute
    let x = 0, y = 0; for (let i = 0; i < p.T * 60; i++) { x += p.W * p.k / 100 / 60; y += p.c / 60; } near('drift', a, Math.hypot(x, y), 0.15); /* as far off as the page accepts */ ok('sensible', a > 1 && a < 25, a); },
  (p, a) => { // sail leg by leg; the track must also stay one spacing away from itself
    let L = 0, x = 0, y = 0, d = [[0, 1], [1, 0], [0, -1], [-1, 0]]; for (let i = 0; i < p.n; i++) { const k = Math.floor(i / 2) + 1; L += k * p.s; x += d[i % 4][0] * k * p.s; y += d[i % 4][1] * k * p.s; }
    near('square search', a, L / p.v * 60, 1); near('last corner', Math.max(Math.abs(x), Math.abs(y)), p.n / 4 * p.s, p.s * 0.51); },
  (p, a) => { // add up the power through thin rings of the sphere: it must be all of it
    const r = p.d * 1000, k = 2000; let all = 0; for (let i = 0; i < k; i++) { const q = (i + 0.5) * Math.PI / k; all += a * 1e-12 * 2 * Math.PI * r * Math.sin(q) * r * Math.PI / k; } near('power', all, p.P, 0.02 * p.P); ok('sensible', a > 0.1 && a < 1, a); }];
const G = make('radio'); near('examples', G.length, V.length, 0); ok('only in its own lesson', make('fire').length === 0);
V.forEach((check, j) => { for (let i = 0; i <= 400; i++) {
  const Q = G[j]((def, lo, hi, st) => (i ? +(lo + Math.floor(rnd() * (Math.round((hi - lo) / st) + 1)) * st).toFixed(6) : def), f);
  if (!i) console.log(j + 1, Q.ans, Q.unit); ok('finite', Number.isFinite(Q.ans)); check(Object.fromEntries(Object.entries(P).map(([k, v]) => [k, +v])), Q.ans);
} });
P = {};
const val = (k) => JSON.parse(py.match(new RegExp('^' + k + ' = (\\(.*?\\)|\\d+) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
// figures in the lesson
{ const [a, b, d] = val('VHF'); near('VHF drawing', see(a) + see(b), d, 0.5); ok('VHF labels', s.includes(`'${a} m high'`) && s.includes(`'${b} m high'`) && s.includes(`'about ${d} miles'`)); }
{ const [a, b] = val('SEA_MILES'); ok('sea areas', s.includes(`20 to ${a} miles away`) && s.includes(`up to about ${b} miles out`) && s.includes(`'to ${a} miles'`) && s.includes(`'to ${b} miles'`)); }
{ const h = val('HOURS'); ok('beacon', s.includes(`at least ${h} hours`) && s.includes(`sends for ${h} hours`)); }
{ const [d, h, r] = val('SART'); ok('transponder', s.includes(`a line of ${d} dots`) && s.includes(`'${d} dots'`) && s.includes(`at least ${h} m above the sea`) && s.includes(`a ship ${r} miles away`)); near('dots drawn', (s.match(/class="ra-dot"/g) || []).length, d, 0); }
{ near('wavelength of channel 16', 299.792 / 156.8, 2, 0.1); }
// the spoken call: six parts, position before trouble before help before people
{ const m = [1, 2, 3, 4, 5, 6].map((i) => s.match(new RegExp(`ra_m${i}: t\\('([^']+)'`))[1]); ok('order of the call', /Mayday/.test(m[0]) && /name/.test(m[1]) && /Where/.test(m[2]) && /wrong/.test(m[3]) && /help/.test(m[4]) && /people/.test(m[5])); }
// wired in: steps, list of lessons, glossary words, labels
ok('nine steps', s.includes('radio: 9')); ok('in the list', /'lifeboats', 'radio'/.test(s)); const words = s.match(/id: 'radio', cls[^\]]*words: \[([^\]]*)\]/)[1].match(/[\w-]+/g);
for (const w of words) ok('glossary ' + w, new RegExp(`id: ["']${w}["']`).test(s), w);
{ const keys = new Set([...s.matchAll(/\{\{an\.l\.(ra_\w+)\}\}/g)].map((m) => m[1])), defs = new Set([...s.matchAll(/\b(ra_\w+): t\(/g)].map((m) => m[1])); ok('labels', keys.size > 40); near('labels used and defined', keys.size, defs.size, 0); for (const q of keys) ok('label ' + q, defs.has(q), q); }
// only an X-band radar triggers the transponder; two ships with antennas of 12 to 20 m reach each other over 15 to 20 miles
ok('X-band in the lesson', /transponder answers every X-band radar/.test(s) && /S-band radar, with longer waves, cannot see it/.test(s)); ok('X-band on the glossary card', s.includes('When an X-band radar touches it'));
near('3 cm waves', 29.9792 / 9.4, 3, 0.3); ok('ship to ship', see(12) * 2 > 14.9 && see(20) * 2 < 20.5, see(12) * 2, see(20) * 2); ok('range on the bridge page', s.includes('about 15 to 20 nautical miles to another large ship, and 20 to 30 to a coast station'));
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
