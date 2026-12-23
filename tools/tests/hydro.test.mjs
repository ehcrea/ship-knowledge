// node tools/tests/hydro.test.mjs: checks the sums of the hydrostatics lab (tools/drawings/study_hydro.py) against exact answers for a box
// and against each other for the ship-shaped hull. It reads the code as built into Main.dc.html.
import fs from 'node:fs';
import vm from 'node:vm';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
const a = s.indexOf('const HY = {'), b = s.indexOf('function hydroLab(');
const load = (over = '') => { const c = { Math, Array }; vm.createContext(c); vm.runInContext(s.slice(a, b) + over + ';globalThis.K = { HY, hyY, hyAt, hyKN };', c); return c.K; };
let n = 0, bad = 0;
const near = (name, x, y, tol) => { n++; if (!(Math.abs(x - y) <= tol)) { bad++; console.log('FAIL', name, x, 'expected', y); } };
// a box: every value is known exactly, and past the deck edge GZ still follows the wall-sided formula up to that angle
const B = load(';hyY = () => 16;');
for (const T of [3, 6, 9, 12]) {
  const h = B.hyAt(T);
  near('box volume', h.V, 180 * 32 * T, 0.5); near('box KB', h.KB, T / 2, 1e-6); near('box BM', h.BM, 32 * 32 / 12 / T, 1e-6);
  near('box LCB', h.LCB, 0, 1e-9); near('box LCF', h.LCF, 0, 1e-9); near('box BML', h.BML, 180 * 180 / 12 / T, 1e-6);
  const kn = B.hyKN(T), edge = Math.min(Math.atan2(18 - T, 16), Math.atan2(T, 16));
  for (let i = 1; i * Math.PI / 60 < edge; i++) { const p = i * Math.PI / 60; near('box KN ' + i * 3, kn[i], Math.sin(p) * (T / 2 + h.BM * (1 + Math.tan(p) ** 2 / 2)), 2e-3); }
}
// the hull: the volume grows by the waterplane, dKB and dLCB follow from moments, and KN starts with the slope of KM
const H = load();
for (let T = 3.5; T <= 12.5; T += 0.5) {
  const h = H.hyAt(T), u = H.hyAt(T + 0.1), d = H.hyAt(T - 0.1);
  near('dV/dT at ' + T, (u.V - d.V) / 0.2, h.Aw, h.Aw * 0.002);
  near('moment of the layer at ' + T, (u.V * u.KB - d.V * d.KB) / 0.2, h.Aw * T, h.Aw * T * 0.003);
  near('LCF from LCB at ' + T, (u.V * u.LCB - d.V * d.LCB) / 0.2 / h.Aw, h.LCF, 0.15);
  near('KN slope at ' + T, H.hyKN(T)[1] / Math.sin(Math.PI / 60), h.KM, 0.06);
  const cb = h.V / (180 * 32 * T); near('block coefficient at ' + T, cb, 0.8, 0.06);
}
for (let z = 0; z < 18; z += 0.25) for (let i = 0; i <= 60; i++) near('half-breadth in range', H.hyY(i / 60, z), 8, 8.0001);
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
