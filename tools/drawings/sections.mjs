// node tools/drawings/sections.mjs: cuts cross-sections from the hulls of the 3D models (models/) and writes sections.json, from which
// polish.py draws the bow in the front views and the stern in the rear views. Run it after changing a hull in m3d/, then finedetail.py.
// Each section is a row of half breadths, in thousandths of half the ship's beam, at the heights Z: parts of the draught, then of the side above it.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL('../../' + p, import.meta.url), 'utf8'), app = read('app.js'), block = app.slice(app.indexOf('/*H3D*/'), app.indexOf('/*end H3D*/'));
const FILES = JSON.parse(/FILES = (\{.*?\})/.exec(block)[1]), w = {}; for (const f in FILES) new Function('window', read(FILES[f].split('?')[0]))(w);
const C = w.SK3D.core(); for (const f in FILES) if (f !== 'core') C.add(w.SK3D[f]);
const Z = [[0.02, 0], [0.1, 0], [0.22, 0], [0.36, 0], [0.52, 0], [0.68, 0], [0.84, 0], [1, 0], [1, 0.33], [1, 0.67], [1, 1]];
const SKIP = ['ctv', 'fastcat', 'yacht'], out = {}; // two hulls, or a round one with its own drawing
for (const id of C.test.ids) {
  const F = C.test.model(id).form; if (!F || !F.stem || SKIP.includes(id)) continue;
  const D = F.D || F.T * 1.45, H = F.B / 2, z = Z.map(([a, b]) => a * F.T + b * (D - F.T)), hb = F.hb || ((x, z) => (x < F.aft(z) || x > F.stem(z) ? 0 : F.Y(x, z)));
  const row = (x) => z.map((z) => Math.round(1000 * Math.min(1, hb(x, z) / H))), fore = Math.max(...z.map((z) => F.stem(z))), mid = fore / 2;
  // the place where the hull has the breadth t at the height q, going from the middle of the ship to the end e
  const find = (t, q, e) => { let a = mid, b = e; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (hb(m, q) / H > t) a = m; else b = m; } return a; };
  const F1 = [0.97, 0.86, 0.72, 0.56, 0.38, 0.18].map((t) => row(find(t, F.T + 0.33 * (D - F.T), fore)));
  const R1 = [0.95, 0.76, 0.54, 0.32].map((t) => row(find(t, 0.68 * F.T, 0))), end = Math.max(0.2, F.aft(D) + 0.004 * fore);
  out[id] = { F: F1, R: R1.concat([row(end)]) };
}
fs.writeFileSync(new URL('sections.json', import.meta.url), '{\n' + Object.entries(out).map(([k, v]) => JSON.stringify(k) + ': ' + JSON.stringify(v)).join(',\n') + '\n}\n');
console.log(Object.keys(out).length + ' ships');
