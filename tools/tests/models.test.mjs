// node tools/tests/models.test.mjs: checks the five 3D models of the anatomy pages (tools/drawings/hull3d.js), as built into Main.dc.html:
// no broken plates, normals that point outwards, two equal sides, numbers on their own parts, every part to be seen, and the size limits.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
const H3D = new Function('t', 'document', 'window', s.slice(s.indexOf('/*H3D*/'), s.indexOf('/*end H3D*/')) + ';return H3D')((x) => x, {}, {}), { ids, model, meshes, SIZE } = H3D.test;
let n = 0, bad = 0; const seen = {};
const ok = (name, c, more) => { n++; if (!c) { bad++; seen[name] = (seen[name] || 0) + 1; if (seen[name] < 4) console.log('FAIL', name, more === undefined ? '' : more); } };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// distance from a point to a flat triangle, by the nearest of a grid of its points: good enough for "close to"
const near = (p, q) => { let d = Infinity; for (let i = 1; i < q.p.length - 1; i++) for (let a = 0; a <= 8; a++) for (let b = 0; b <= 8 - a; b++) d = Math.min(d, len(sub(p, q.p[0].map((v, k) => v + (q.p[i][k] - v) * a / 8 + (q.p[i + 1][k] - v) * b / 8)))); return d; };
// the first plate a ray meets, as the viewer picks it, whole (spread 0) or spread apart (1)
function pick(M, o, d, peel, spread) {
  let best = null, bt = Infinity;
  for (const q of M.polys) {
    if (q.cap || (q.tag && q.tag <= peel)) continue;
    const c = sub(q.c, o).map((v, i) => v + q.ex[i] * spread), al = dot(c, d); if (dot(c, c) - al * al > q.r * q.r) continue;
    const den = dot(q.n, d); if (Math.abs(den) < 1e-9) continue;
    const t = dot(c, q.n) / den; if (t < 1e-3 || t >= bt) continue;
    const h = o.map((v, k) => v + d[k] * t - q.ex[k] * spread), sg = q.p.map((p, i) => Math.sign(dot(cross(sub(q.p[(i + 1) % q.p.length], p), sub(h, p)), q.n)));
    if (sg.every((v) => v >= 0) || sg.every((v) => v <= 0)) { bt = t; best = q; }
  }
  return best;
}
const DIRS = []; for (const y of [0.15, 0.5, 1.2, -0.3, 0.03]) for (let a = 0; a < 16; a++) DIRS.push([Math.cos(a / 8 * Math.PI) * Math.cos(y), Math.sin(y), Math.sin(a / 8 * Math.PI) * Math.cos(y)]);
for (const id of ids) {
  const t0 = performance.now(), M = model(id), ms = meshes(M), dt = performance.now() - t0, tri = ms.fill[1] / 3, parts = [...new Set(M.polys.map((q) => q.n0).filter(Boolean))];
  ok(id + ' at most 40,000 triangles', tri <= 40000, tri); ok(id + ' built in 150 ms', dt <= 150, dt); ok(id + ' buffer size', ms.fill[0].byteLength === ms.fill[1] * SIZE);
  for (const q of M.polys) {
    const flat = q.p.every((p) => p.every(Number.isFinite)), e = q.p.length > 2 && flat;
    let area = [0, 0, 0]; if (e) for (let i = 1; i < q.p.length - 1; i++) area = area.map((v, k) => v + cross(sub(q.p[i], q.p[0]), sub(q.p[i + 1], q.p[0]))[k]);
    ok(id + ' plate is whole', e && len(area) > 1e-9, q.p); ok(id + ' normal has length 1', Math.abs(len(q.n) - 1) < 1e-6, q.n); ok(id + ' plate normal fits its corners', dot(area, q.n) * (q.flip ? -1 : 1) > 0);
    if (q.vn) { ok(id + ' one normal a corner', q.vn.length === q.p.length); for (const v of q.vn) ok(id + ' corner normal', Math.abs(len(v) - 1) < 1e-4 && dot(v, q.n) > 0.5, [v, q.n]); }
    ok(id + ' ball holds the plate', q.p.every((p) => len(sub(p, q.c)) <= q.r + 1e-9));
  }
  // a part drawn only as a see-through cut (a tank, a hold) is a space: its number picks it
  for (const k in M.anch) {
    const d = Math.min(...M.polys.filter((q) => q.n0 === +k).map((q) => near(M.anch[k][0], q))); ok(id + ' number close to its part', d < M.D * 0.02, [k, +d.toFixed(1), M.D]);
    ok(id + ' part can be seen', (M.polys.some((q) => q.n0 === +k) && M.polys.every((q) => q.n0 !== +k || q.cap)) || [0, 1].some((spread) => [...Array(M.maxPeel + 1).keys()].some((peel) => M.polys.filter((q) => q.n0 === +k && (!q.tag || q.tag > peel)).some((q) => [q.c, ...q.p.map((p) => p.map((v, i) => v + (q.c[i] - v) * 0.1))].some((c) => DIRS.some((d) => { const o = c.map((v, i) => v + q.ex[i] * spread + d[i] * M.D * 3), b = pick(M, o, d.map((v) => -v), peel, spread); return b && b.n0 === +k; }))))), k);
  }
  ok(id + ' every part has a number', parts.every((p) => M.anch[p]), parts.filter((p) => !M.anch[p]));
  console.log(id.padEnd(11), String(parts.length).padStart(2), 'parts', String(tri).padStart(6), 'triangles', dt.toFixed(0).padStart(4), 'ms');
}
// the ship's hull: both sides alike, and the plating looks away from the middle of the ship
{ const M = model('bulk'), sh = M.polys.filter((q) => q.sm === 'shell'), key = (p, m) => [p[0] * m, p[1], p[2]].map((v) => Math.round(v * 100)).join(), all = new Set(sh.flatMap((q) => q.p.map((p) => key(p, 1))));
  for (const q of sh) { for (const p of q.p) ok('both sides alike', all.has(key(p, -1)), p); if (Math.abs(q.c[0]) > 1) ok('shell looks outwards', q.n[0] * q.c[0] >= -1e-6 || Math.abs(q.n[0]) < 0.05, [q.n, q.c]); } }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
