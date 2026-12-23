// node tools/tests/resist.test.mjs: checks the speed and power lab (tools/drawings/study_resist.py), as built into Main.dc.html,
// against the example ship printed by Holtrop and Mennen (1982), and the numbers written in the lesson against the lab.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
const { RS, resAt, resPower } = new Function(s.slice(s.indexOf('const RS = {'), s.indexOf('function speedLab(')) + ';return { RS, resAt, resPower };')();
let n = 0, bad = 0;
const near = (name, x, y, tol) => { n++; if (!(Math.abs(x - y) <= tol)) { bad++; console.log('FAIL', name, x, 'expected', y); } };
// the paper's ship: 205 m, 37,500 m³, 25 knots; every value within 1%
const X = { L: 205, B: 32, T: 10, CB: 37500 / (205 * 32 * 10), CM: 0.98, CW: 0.75, lcb: -0.75, bulb: 20, hb: 4, tr: 16, cs: 10, app: 50, air: 0 }, r = resAt(X, 25 * 0.5144, 0);
for (const [k, y] of Object.entries({ Fn: 0.2868, S: 7381.45, CF: 0.00139, k1: 1.156, RF: 869.63, RApp: 8.83, RW: 557.11, RA: 221.98, iE: 12.08, c1: 1.398, c2: 0.7595, c5: 0.9592, LR: 81.385, m1: -2.1274, la: 0.6513 })) near(k, r[k], y, Math.abs(y) * 0.01);
for (const [id, S] of Object.entries(RS.SHIPS)) {
  let last = 0;
  for (let k = S.v0; k <= S.v1; k += 0.5) {
    const p = resPower(S, k * RS.KN, 0), q = p.r;
    near(id + ' parts add up', q.f + q.form + q.w + q.o, q.R, 1e-6 * q.R); near(id + ' power rises with speed at ' + k, p.PB > last ? 1 : 0, 1, 0); last = p.PB;
    near(id + ' friction is the largest part up to the usual speed', k > S.v || q.f > Math.max(q.w, q.form, q.o) ? 1 : 0, 1, 0);
    near(id + ' fouling adds friction only', resAt(S, k * RS.KN, 0.2).R - q.R, 0.2 * q.RF, 1e-6 * q.R);
  }
}
// the lesson: the power curve (MW at 12 .. 26 knots) and the voyage of step 5
const box = RS.SHIPS.box, src = fs.readFileSync(new URL('../drawings/lesson_resist.py', import.meta.url), 'utf8');
JSON.parse(src.match(/^POWER = (\[.*?\])/m)[1]).forEach((p, i) => near('lesson power at ' + (12 + i), p, resPower(box, (12 + i) * RS.KN, 0).PB / 1000, 0.06));
const fuel = (k) => resPower(box, k * RS.KN, 0).day * 5000 / k / 24;
near('fuel at 21 knots', fuel(21), 1197, 2); near('fuel at 17 knots', fuel(17), 740, 2); near('saving', 1 - fuel(17) / fuel(21), 0.38, 0.005); near('days', 5000 / 21 / 24, 9.9, 0.05); near('days', 5000 / 17 / 24, 12.3, 0.05);
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
