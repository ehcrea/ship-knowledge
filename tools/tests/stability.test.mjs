// node tools/tests/stability.test.mjs: works out the numbers in steps 5 to 10 of 'Stability and the metacentre' (tools/drawings/lesson_stability.py) with the
// code of the stability lab, and checks steps 6 and 7 of 'Mooring lines' (tools/drawings/lesson_mooring.py).
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/lesson_stability.py'), mo = read('../drawings/lesson_mooring.py');
let n = 0, bad = 0; const ok = (name, c, ...x) => { n++; if (!c) { bad++; console.log('FAIL', name, ...x); } }, near = (name, x, y, tol) => ok(name, Math.abs(x - y) <= tol, x, 'expected', y);
const arr = (src, k) => JSON.parse(src.match(new RegExp('^' + k + ' = (\\(.*?\\)) *(#.*)?$', 'm'))[1].replace(/\(/g, '[').replace(/\)/g, ']'));
const at = s.indexOf('const LAB = {'), code = s.slice(at, s.indexOf('function stabLab(', at)), { labCalc, LAB } = new Function(code + ';return { labCalc, LAB };')();
// the lab's own preset
const load = { type: 'grain', cargo: 45000, db: 0, ts: 0, deck: 12000 }, r = labCalc(load);
ok('preset in the lab', s.includes("[t('Grain and logs on deck'), { type: 'grain', cargo: 45000, db: 0, ts: 0, deck: 12000 }]"));
{ const [a, b, c] = arr(py, 'LOAD'); ok('same ship and load', '' + a === '' + LAB.LS && b[0] === load.cargo && b[1] === LAB.KG.grain && c[0] === load.deck && c[1] === LAB.DK[1]); }
const [top, high, zero] = arr(py, 'CURVE'); near('angle of the largest GZ', r.mx, top, 0); near('largest GZ', r.gz[r.mx], high, 0.005); near('zero', r.gz.findIndex((g, i) => i > 5 && g < 0), zero, 0);
ok('texts of the curve', s.includes(`it is highest at ${top}°. At ${zero}° it is back to zero`) && s.includes(`'Largest GZ at ${top}°'`) && s.includes(`'Zero at ${zero}°'`));
// the slope at the start is GM
near('slope', (r.gz[1] - r.gz[0]) * 180 / Math.PI, r.GM, 0.01);
// a slow push, and a sudden one followed in small steps of time
const [lever, slow, fast] = arr(py, 'PUSH'), gz = (d) => { const i = Math.max(0, Math.min(59, Math.floor(d))), k = d - i; return r.gz[i] * (1 - k) + r.gz[i + 1] * k; };
near('slow push', [...Array(600)].findIndex((_, i) => gz(i / 10) >= lever) / 10, slow, 0.6);
{ let a = 0, v = 0; const dt = 1e-3; do { v += (lever - gz(a)) * dt; a += v * dt; } while (v > 0 && a < 60); near('sudden push', a, fast, 0.6); }
ok('texts of the push', s.includes(`as large as the push: ${slow}° here`) && s.includes(`swings on, to ${fast}°`) && s.includes(`she stops at ${slow}°'`) && s.includes(`'Sudden push: ${fast}°'`));
// one wide tank against two halves
near('a quarter', 2 * (0.5 ** 3), 0.25, 1e-12);
// the rules: the same numbers in the lesson, its labels and the lab; this ship meets them
const R = arr(py, 'RULES'), crit = [...s.slice(s.indexOf('const crit = [')).matchAll(/\], r\.|, r\.\w+, ([\d.]+), \d, /g)].map((m) => +m[1]).filter((x) => x).slice(0, 6);
ok('same as in the lab', '' + crit === '' + R, crit, R);
[r.A30, r.A40, r.A3040, r.gz30, r.mx, r.GM].forEach((v, i) => ok('meets rule ' + (i + 1), v >= R[i], v));
for (const x of ['up to 30°: 0.055', 'up to 40°: 0.090', '30° to 40°: 0.030', 'GZ of 0.20 m', 'at 25° or more', 'GM of 0.15 m']) ok('label ' + x, s.includes(x));
// loll: the same ship with the grain's G at 11.9 m
{ const L = LAB.KG.grain; LAB.KG.grain = 11.9; const q = labCalc(load); LAB.KG.grain = L; ok('GM below zero', q.GM < 0, q.GM); near('angle of loll', q.gz.findIndex((g, i) => i > 1 && g >= 0), +py.match(/^LOLL = (\d+)/m)[1], 1); }
// inclining: weight and pendulum agree with the formula on the label
{ const D = 9000, w = 30, d = 16, GM = 3.2, phi = Math.atan(w * d / (D * GM)); near('GM from the angle', w * d / (D * Math.tan(phi)), GM, 1e-9); ok('a few degrees', phi * 180 / Math.PI > 0.5 && phi * 180 / Math.PI < 4); }
// mooring
ok('speed of a rope end', s.includes(`faster than ${mo.match(/^SNAP = (\d+)/m)[1]} metres a second`) && s.includes(`'Faster than ${mo.match(/^SNAP = (\d+)/m)[1]} m/s'`)); ok('whole deck', s.includes('the whole mooring deck counts as a danger zone'));
// wired in
for (const [id, steps, pfx, words] of [['stability', 10, 'sb', ['free-surface', 'loll', 'inclining']], ['mooring', 7, 'mr', ['snap-back']]]) {
  const e = s.slice(s.indexOf(`{ id: '${id}', cls`), s.indexOf('] },', s.indexOf(`{ id: '${id}', cls`))); near(id + ' steps', (e.match(/\n      \[t\(/g) || []).length, steps, 0); ok(id + ' count', new RegExp(`\\b${id}: ${steps}[,} ]`).test(s.match(/const LESSON_N = \{[^}]*\}/)[0]));
  for (const w of words) ok('word ' + w, e.includes(`'${w}'`) && s.includes(`id: "${w}"`));
  const part = s.slice(s.indexOf(`<!--X:${id}-->`), s.indexOf(`<!--end X:${id}-->`)), used = new Set([...part.matchAll(/an\.l\.(\w+)\}\}/g)].map((m) => m[1])), from = s.indexOf(`/*X:${id}*/`, s.indexOf('function anLabels(){')), defs = new Set([...s.slice(from, s.indexOf(`/*end X:${id}*/`, from)).matchAll(new RegExp(`\\b(${pfx}_\\w+): t\\(`, 'g'))].map((m) => m[1]));
  ok(id + ' labels', used.size > 5 && used.size === defs.size && [...used].every((k) => defs.has(k)), used.size, defs.size);
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
