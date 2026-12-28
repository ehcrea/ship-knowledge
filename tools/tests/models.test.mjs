// node tools/tests/models.test.mjs [ids]: checks the 3D models of the anatomy pages (tools/drawings/m3d/), as published in models/:
// no broken plates, normals that point outwards, two equal sides, numbers on their own parts, every part to be seen, and the size limits.
import fs from 'node:fs';
import crypto from 'node:crypto';
const read = (p) => fs.readFileSync(new URL('../../' + p, import.meta.url), 'utf8'), app = read('app.js'), block = app.slice(app.indexOf('/*H3D*/'), app.indexOf('/*end H3D*/'));
const FILES = JSON.parse(/FILES = (\{.*?\})/.exec(block)[1]), IDS = JSON.parse(/IDS = (\{.*?\})/.exec(block)[1]), code = {}; for (const f in FILES) code[f] = new Function('window', read(FILES[f].split('?')[0]));
const fresh = () => { const w = {}; for (const f in code) code[f](w); const C = w.SK3D.core(); for (const f in code) if (f !== 'core') C.add(w.SK3D[f]); return C; }, H3D = fresh(), { ids, model, meshes, SIZE } = H3D.test;
const only = process.argv.slice(2), mine = (id) => !only.length || only.includes(id); // name some models to check only those
let n = 0, bad = 0; const seen = {};
const ok = (name, c, more) => { n++; if (!c) { bad++; seen[name] = (seen[name] || 0) + 1; if (seen[name] < 4) console.log('FAIL', name, more === undefined ? '' : more); } };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// distance from a point to a flat triangle, by the nearest of a grid of its points: good enough for "close to"
const near = (p, q) => { let d = Infinity; for (let i = 1; i < q.p.length - 1; i++) for (let a = 0; a <= 8; a++) for (let b = 0; b <= 8 - a; b++) d = Math.min(d, len(sub(p, q.p[0].map((v, k) => v + (q.p[i][k] - v) * a / 8 + (q.p[i + 1][k] - v) * b / 8)))); return d; };
// the first plate a ray meets, as the viewer picks it, whole (spread 0) or spread apart (1)
const balls = new Map(); // the balls around the plates as plain numbers, once for each model and spread
function pick(M, o, d, peel, spread) {
  const key = M.D + '|' + M.polys.length + '|' + spread; let B = balls.get(key);
  if (!B) { balls.set(key, B = new Float64Array(M.polys.length * 4)); M.polys.forEach((q, i) => { for (let k = 0; k < 3; k++) B[i * 4 + k] = q.c[k] + q.ex[k] * spread; B[i * 4 + 3] = q.r * q.r; }); }
  let best = null, bt = Infinity;
  for (let i = 0, e = 0; e < B.length; i++, e += 4) {
    const x = B[e] - o[0], y = B[e + 1] - o[1], z = B[e + 2] - o[2], al = x * d[0] + y * d[1] + z * d[2]; if (x * x + y * y + z * z - al * al > B[e + 3]) continue;
    const q = M.polys[i]; if (q.cap || (q.tag && q.tag <= peel)) continue;
    const den = dot(q.n, d); if (Math.abs(den) < 1e-9) continue;
    const t = (x * q.n[0] + y * q.n[1] + z * q.n[2]) / den; if (t < 1e-3 || t >= bt) continue;
    const h = o.map((v, k) => v + d[k] * t - q.ex[k] * spread), sg = q.p.map((p, i) => Math.sign(dot(cross(sub(q.p[(i + 1) % q.p.length], p), sub(h, p)), q.n)));
    if (sg.every((v) => v >= 0) || sg.every((v) => v <= 0)) { bt = t; best = q; }
  }
  return best;
}
const some = (l, n) => (l.length <= n ? l : Array.from({ length: n }, (_, i) => l[Math.floor(i * l.length / n)])); // an even sample
const DIRS = []; for (const y of [0.15, 0.5, 1.2, -0.3, 0.03]) for (let a = 0; a < 16; a++) DIRS.push([Math.cos(a / 8 * Math.PI) * Math.cos(y), Math.sin(y), Math.sin(a / 8 * Math.PI) * Math.cos(y)]);
// the page itself carries only the loader; it names every model, its file and version, and its last peel step
ok('app.js holds no 3D model', !/gl\.|createShader|H3D = \(\(\) => \{\n  const sub/.test(block) && block.length < 6000, block.length);
ok('every model is in the loader', Object.keys(IDS).sort().join() === [...ids].sort().join()); for (const id in IDS) ok('peel steps in the loader', IDS[id][1] === H3D.peelMax(id), id);
{ const sw = read('sw.js'); for (const f in FILES) { ok('offline copy has the file', sw.includes('"' + FILES[f] + '"'), f); ok('version fits the file', FILES[f].endsWith(crypto.createHash('sha1').update(read(FILES[f].split('?')[0])).digest('hex').slice(0, 10)), f); } }
for (const id of ids.filter(mine)) {
  // build time: the best of five new starts, so that other work on the computer does not count
  const dt = Math.min(...[1, 2, 3, 4, 5].map(() => { const h = fresh().test, t0 = performance.now(); h.meshes(h.model(id)); return performance.now() - t0; }));
  const M = model(id), ms = meshes(M), tri = ms.fill[1] / 3, parts = [...new Set(M.polys.map((q) => q.n0).filter(Boolean))];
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
    ok(id + ' part can be seen', (M.polys.some((q) => q.n0 === +k) && M.polys.every((q) => q.n0 !== +k || q.cap)) || [0, 1].some((spread) => [...Array(M.maxPeel + 1).keys()].some((peel) => some(M.polys.filter((q) => q.n0 === +k && (!q.tag || q.tag > peel)), 60).some((q) => [q.c, ...q.p.map((p) => p.map((v, i) => v + (q.c[i] - v) * 0.1))].some((c) => DIRS.some((d) => { const o = c.map((v, i) => v + q.ex[i] * spread + d[i] * M.D * 3), b = pick(M, o, d.map((v) => -v), peel, spread); return b && b.n0 === +k; }))))), k);
  }
  ok(id + ' every part has a number', parts.every((p) => M.anch[p]), parts.filter((p) => !M.anch[p]));
  console.log(id.padEnd(11), String(parts.length).padStart(2), 'parts', String(tri).padStart(6), 'triangles', dt.toFixed(0).padStart(4), 'ms');
}
// the ship's hull: both sides alike, and the plating looks away from the middle of the ship
{ const M = model('bulk'), sh = M.polys.filter((q) => q.sm === 'shell'), key = (p, m) => [p[0] * m, p[1], p[2]].map((v) => Math.round(v * 100)).join(), all = new Set(sh.flatMap((q) => q.p.map((p) => key(p, 1))));
  for (const q of sh) { for (const p of q.p) ok('both sides alike', all.has(key(p, -1)), p); if (Math.abs(q.c[0]) > 1) ok('shell looks outwards', q.n[0] * q.c[0] >= -1e-6 || Math.abs(q.n[0]) < 0.05, [q.n, q.c]); } }
// its form: about 229 m long and 32.2 m wide, and as full as a bulk carrier is (block coefficient 0.80 to 0.88 at the load line)
{ const M = model('bulk'), { Y, aft, stem, T, B } = M.form, z = M.polys.filter((q) => q.sm === 'shell').flatMap((q) => q.p.map((p) => p[2])), L = Math.max(...z) - Math.min(...z), nz = 71, nx = 400, Lpp = 219.5 - 3.4; let V = 0;
  for (let i = 0; i < nz; i++) { const h = (i + 0.5) / nz * T, a = aft(h), b = stem(h), bilge = h < 2.6 ? (16.1 - 2.6 + Math.sqrt(2.6 ** 2 - (2.6 - h) ** 2)) / 16.1 : 1; for (let j = 0; j < nx; j++) V += 2 * bilge * Y(a + (j + 0.5) / nx * (b - a), h) * (b - a) / nx * T / nz; }
  const cb = V / (Lpp * B * T); ok('length about 229 m', Math.abs(L - 229) < 2, L); ok('block coefficient of a bulk carrier', cb > 0.8 && cb < 0.88, cb); console.log(`bulk carrier: ${L.toFixed(1)} m, displacement ${(V * 1.025 / 1000).toFixed(1)} thousand tonnes, block coefficient ${cb.toFixed(3)}`); }
// the other whole ships: length over all of the hull, beam, and a fullness that fits the type (underwater volume over the box round it)
for (const [id, k, L0, B0, lo, hi] of [['container', 1, 266, 32.2, 0.55, 0.72], ['tug', 5, 39.6, 13, 0.45, 0.68], ['yacht', 13, 15, 4.3, 0.3, 0.5], ['vlcc', 0.8, 328, 57, 0.76, 0.86], ['tanker', 1.45, 180, 32.2, 0.72, 0.84], ['lng', 0.91, 288, 48, 0.68, 0.8], ['lpg', 2.62, 99.9, 17.2, 0.66, 0.8], ['capricorn', 2.2, 118.55, 15.2, 0.68, 0.82], ['reefer', 1.75, 150, 22, 0.5, 0.66], ['coaster', 2.95, 88, 13.4, 0.7, 0.86], ['heavylift', 1.14, 217, 63, 0.68, 0.84], ['ferry', 1.31, 200, 30, 0.5, 0.68], ['hydroferry', 3.1, 82, 17, 0.5, 0.75], ['rotorship', 1.45, 180, 30, 0.72, 0.86], ['usv', 12, 21, 6, 0.4, 0.72], ['roro', 1.38, 190, 26, 0.52, 0.7], ['pctc', 1.31, 200, 32.3, 0.5, 0.68], ['cruise', 0.905, 290, 36, 0.55, 0.72], ['cattle', 1.93, 136, 21, 0.5, 0.68], ['ahts', 3.27, 80, 18, 0.5, 0.76], ['psv', 3.2, 82, 18, 0.5, 0.76], ['dsv', 2.18, 120, 23, 0.5, 0.76], ['errv', 4.2, 62, 14, 0.45, 0.72], ['seismic', 2.65, 92, 28, 0.42, 0.7], ['drillship', 1.14, 230, 42, 0.7, 0.88], ['pipelay', 1.31, 200, 32, 0.68, 0.86], ['fpso', 0.8, 300, 58, 0.8, 0.93], ['cableship', 1.86, 140, 24, 0.5, 0.76], ['research', 2.88, 90, 18, 0.45, 0.72], ['wtiv', 1.55, 160, 46, 0.75, 0.95], ['dredger', 1.55, 167, 31, 0.72, 0.88], ['hopper', 3.4, 76, 14, 0.76, 0.92], ['fireboat', 6.4, 38, 10, 0.56, 0.76], ['pilotboat', 13.5, 18, 5.4, 0.36, 0.54], ['sarboat', 14, 17, 5.4, 0.3, 0.5], ['frigate', 2, 130, 17, 0.42, 0.64], ['minehunter', 4.6, 55, 11, 0.42, 0.64], ['icebreaker', 2.15, 120, 26, 0.5, 0.7], ['carrier', 0.8, 318, 40, 0.55, 0.72], ['fishing', 10.4, 24, 6.8, 0.45, 0.68], ['motoryacht', 10.2, 25, 6.1, 0.3, 0.52], ['tallship', 2.7, 80, 12, 0.42, 0.66]].filter((q) => mine(q[0]))) {
  const M = model(id), { Y, aft, stem, T, B } = M.form, low = id === 'yacht' ? -0.68 : 0, sh = M.polys.filter((q) => /^shell/.test(q.sm || '')).flatMap((q) => q.p.map((p) => p[2] / k)), L = Math.max(...sh) - Math.min(...sh), nz = 60, nx = 300; let V = 0;
  for (let j = 0; j < nz; j++) { const z = low + (T - low) * (j + 0.5) / nz, a = aft(z), b = stem(z); for (let i = 0; i < nx; i++) { const y = Y(a + (b - a) * (i + 0.5) / nx, z); if (y > 0) V += 2 * y * (b - a) / nx * (T - low) / nz; } }
  const cb = V / (L * B * (T - low)); ok(id + ' length', Math.abs(L - L0) < L0 * 0.01, L); ok(id + ' beam', Math.abs(B - B0) < 0.01, B); ok(id + ' fullness', cb > lo && cb < hi, cb); console.log(`${id}: ${L.toFixed(1)} m, displacement ${(V * 1.025).toFixed(0)} t, fullness ${cb.toFixed(2)}`);
}
// ships from the ship builder: nothing inside the hull comes through the plating (the anchors at the bow hang outside it)
const HANG = { heavylift: [9, 10], ferry: [1, 2, 26], hydroferry: [9, 10], rotorship: [13], usv: [6, 14], roro: [10, 11], cruise: [8, 10, 11], ahts: [4, 5, 10], psv: [12], dsv: [12], seismic: [11, 12], fpso: [5, 6], cableship: [11, 12], research: [1, 2, 5, 6], wtiv: [1, 2], dredger: [2, 3, 4, 12, 13], fireboat: [9, 10], pilotboat: [1, 2], sarboat: [5], frigate: [11, 12], minehunter: [5, 13, 14], icebreaker: [9, 10], carrier: [12, 13], fishing: [22] }; // two propellers with their rudders under the stern, and fins at the side
for (const id of ids.filter(mine)) { const M = model(id), f = M.form; if (!f || !f.hb) continue; let worst = 0, at = null;
  for (const q of M.polys) { if (/^shell/.test(q.sm || '') || q.sm === 'transom' || (HANG[id] || []).includes(q.n0)) continue; for (const p of q.p) { const x = p[2] / f.k + f.X0, y = Math.abs(p[0]) / f.k, z = p[1] / f.k; if (z > f.D - 0.3 || z < 0.05 || x < f.aft(z) + 0.2 || x > f.stem(f.D) * 0.94) continue; const over = y - f.hb(x, z); if (over > worst) { worst = over; at = [q.n0, x, y, z].map((v) => +v.toFixed(1)); } } }
  ok(id + ' nothing sticks out of the hull', worst < 0.5, [worst.toFixed(2), at]); }
// bodies without a ship's hull (platforms, cutter dredger, push boat and her barge, submarine): the size of the main body of each, in metres (length and breadth)
for (const [id, k, part, L0, B0] of [['jackup', 1.75, 11, 70, 62], ['semisub', 1.75, 12, 114.5, 70], ['cranevessel', 1.2, 0, 200, 88], ['floatingdock', 1.3, 1, 200, 56], ['cutterdredger', 1.9, 0, 92, 20], ['pushboat', 3.3, 0, 34, 12], ['pushboat', 3.3, 11, 42.6, 14], ['submarine', 3.75, 0, 68, 7], ['ctv', 9.8, 10, 25.6, 9.4], ['fastcat', 2.6, 2, 100, 24.6]].filter(([id]) => mine(id))) {
  const p = model(id).polys.filter((q) => q.n0 === part && /^pr/.test(q.sm || '')).flatMap((q) => q.p), of = (i) => (Math.max(...p.map((v) => v[i])) - Math.min(...p.map((v) => v[i]))) / k;
  ok(id + ' length', Math.abs(of(2) - L0) < L0 * 0.01, of(2)); ok(id + ' breadth', Math.abs(of(0) - B0) < B0 * 0.01, of(0));
}
// the submersible: her overall size, and a sphere one can look through with her crew inside it
if (mine('submersible')) { const M = model('submersible'), p = M.polys.flatMap((q) => q.p), of = (i) => (Math.max(...p.map((v) => v[i])) - Math.min(...p.map((v) => v[i]))) / 50;
  for (const [i, w, L] of [[2, 'length', 4.6], [0, 'breadth', 2.9], [1, 'height', 2.5]]) ok('submersible ' + w, Math.abs(of(i) - L) < 0.06, of(i));
  ok('submersible clear sphere', M.polys.filter((q) => q.n0 === 1).every((q) => q.a < 1 && q.mt === 4)); ok('submersible crew inside the sphere', M.polys.filter((q) => q.n0 === 3).every((q) => q.p.every((v) => Math.hypot(v[0], v[1] - 67.5, v[2] - 37.5) < 52))); }
// parts that turn (rotor sails): each plate names an axis of the model and stays close to it; the shader has room for four axes
for (const id of ids.filter(mine)) { const M = model(id), T = M.turn || [], q = M.polys.filter((p) => p.tu); ok(id + ' axes', T.length <= 4 && q.every((p) => p.tu <= T.length) && T.every((_, i) => q.some((p) => p.tu === i + 1)), T.length);
  if (id === 'rotorship') { ok('four rotors', T.length === 4); ok('only the rotors turn', M.polys.every((p) => !p.tu || p.n0 === 1 || p.n0 === 2)); ok('the rotors turn round their own axes', q.every((p) => p.p.every((v) => Math.hypot(v[0] - T[p.tu - 1][0], v[2] - T[p.tu - 1][1]) < 3.7 * 1.45))); } }
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
