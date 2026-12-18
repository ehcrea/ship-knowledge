// Checks the Set sail! game without a browser: the sea, the floating hull and the drawing between two steps.
// Run: node tools/tests/sail.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/sail.js', import.meta.url), 'utf8');
const SAIL = new Function('t', src + '; return SAIL;')((x) => x), F = SAIL.sim, D = 180 / Math.PI;
let n = 0;
const near = (a, b, tol, what) => { n++; assert.ok(Math.abs(a - b) <= tol, `${what}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, what) => { n++; assert.ok(a >= lo && a <= hi, `${what}: got ${a}, want ${lo} to ${hi}`); };
const ok = (v, what) => { n++; assert.ok(v, what); };
const sea = (id, from = 250) => F.mkSea(id, from / D);
const run = (S, C, secs) => { for (let i = 0; i < Math.round(secs * 120); i++) F.step(S, C); return S; };

// Waves: the deep-water speed c = 1.25 √λ, running away from where the wind comes from
for (const w of F.WAVES) near(w.w / w.k, 1.25 * Math.sqrt(w.L), 0.01 * Math.sqrt(w.L), `speed of the ${w.L} m wave`);
{ const W = sea('moderate', 0).W; ok(W.every((o) => o.kz > 0), 'with a north wind every wave runs south'); } // z points south
// A crest really moves at that speed: follow one wave's phase
{ const o = sea('moderate').W[0], k = Math.hypot(o.kx, o.kz), c = o.w / k; near(F.phase(o, 0, 0, 0), F.phase(o, o.kx / k * c * 7, o.kz / k * c * 7, 7), 1e-9, 'a crest followed for 7 s'); }

// The shader starts from a phase reduced to one turn at the boat and adds the small way from there, in single precision.
// Far from the start of the world and after hours, that must still give the height the boat feels.
{
  const s = sea('fresh'), f = Math.fround, x0 = 2913.7, z0 = -1871.2, time = 7 * 3600 + 0.3; let worst = 0;
  for (let i = 0; i < 400; i++) {
    const dx = Math.sin(i * 12.9) * 12, dz = Math.cos(i * 7.7) * 12; let h = 0;
    for (let j = 0; j < F.NV; j++) { const o = s.W[j]; h = f(h + f(f(o.a * s.amp) * f(Math.sin(f(f(f(f(o.kx) * f(dx)) + f(f(o.kz) * f(dz))) + f(F.phase(o, x0, z0, time))))))); }
    worst = Math.max(worst, Math.abs(h - F.height(s, x0 + dx, z0 + dz, time)));
  }
  within(worst, 0, 1e-4, 'the seen and the felt sea differ by, m');
}
ok(F.fadeFrom(F.WAVES[F.NV - 1].L) > F.B.loa, 'no wave fades out where the hull is');

// On flat water she lies still, level and on her marks
{ const s = sea('calm'); s.amp = 0; const S = run(F.newState(s), { thr: 0, rud: 0 }, 60); near(Math.abs(S.p[1]) + Math.abs(S.pitch) + Math.abs(S.heel) + Math.abs(S.u), 0, 1e-9, 'movement on flat water'); }
// Pushed down, she comes back and settles
{ const s = sea('calm'); s.amp = 0; const S = F.newState(s); S.p[1] = -0.4; S.heel = 0.3; S.pitch = 0.1; run(S, { thr: 0, rud: 0 }, 40); near(Math.abs(S.p[1]) + Math.abs(S.pitch) + Math.abs(S.heel), 0, 1e-3, 'left after 40 s'); }

// Ten minutes in every sea, at three speeds: she follows the water, and the motion neither grows nor breaks
for (const id of F.SEA_IDS) for (const thr of [0, 0.5, 1]) {
  const S = F.newState(sea(id)); let gap = 0, heel = 0, pitch = 0;
  for (let i = 0; i < 600 * 120; i++) { F.step(S, { thr, rud: thr * 0.4 }); const w = F.under(S.sea, S, S.t); gap = Math.max(gap, Math.abs(S.p[1] - w.h)); heel = Math.max(heel, Math.abs(S.heel)); pitch = Math.max(pitch, Math.abs(S.pitch)); }
  ok([...S.p, S.heel, S.pitch, S.hdg].every(Number.isFinite), 'numbers stay sound');
  within(gap, 0, 0.5, `${id}, ${thr}: the hull leaves the water by, m`); within(heel * D, 0, 30, `${id}, ${thr}: heel, °`); within(pitch * D, 0, 12, `${id}, ${thr}: pitch, °`);
}

// The axes are square to each other, and the signs are those of the comments
{
  const A = F.axes({ hdg: 0.7, pitch: 0.2, heel: -0.4 }), d = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  near(d(A.f, A.u), 0, 1e-12, 'f·u'); near(d(A.f, A.s), 0, 1e-12, 'f·s'); near(d(A.u, A.s), 0, 1e-12, 'u·s');
  const E = F.axes({ hdg: 90 / D, pitch: 0, heel: 0 }); near(E.f[0], 1, 1e-12, 'heading 090 points east'); near(E.s[2], 1, 1e-12, 'then starboard is south');
  ok(F.axes({ hdg: 0, pitch: 0, heel: 0.2 }).s[1] < 0, 'heel to starboard puts the starboard side down'); ok(F.axes({ hdg: 0, pitch: 0.1, heel: 0 }).f[1] > 0, 'pitch raises the bow');
}
// The stand-in drive: right turns right, and a turn at speed takes 2–3 boat lengths of radius
{ const S = run(F.newState(sea('calm')), { thr: 1, rud: 1 }, 6); ok(S.r > 0, 'right turns to starboard'); run(S, { thr: 1, rud: 1 }, 20); within(S.u / S.r / F.B.loa, 2, 3, 'turning radius, boat lengths'); }

// The same sail at 30, 60, 120 and 144 frames a second ends in the same place
{
  const at = (fps) => { const S = F.newState(sea('fresh')); for (let i = 0; i < 20 * fps; i++) F.advance(S, { thr: 0.8, rud: 0.3 }, 1 / fps); return F.between(S); }, a = at(120);
  for (const fps of [30, 60, 144]) { const b = at(fps); near(Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]), 0, 1e-3, `${fps} frames a second, m`); near(a.heel, b.heel, 1e-4, `${fps} frames a second, heel`); }
}
// What is drawn moves evenly: at a steady speed every frame covers the same distance, at any frame rate; the raw steps do not
for (const fps of [50, 59.94, 75, 90, 144, 165]) {
  const s = sea('calm'); s.amp = 0; const S = F.newState(s); for (let i = 0; i < 60 * 120; i++) F.advance(S, { thr: 1, rud: 0 }, F.STEP);
  const C = { thr: 1, rud: 0 }, want = S.u / fps; let was = null, rawWas = null, worst = 0, raw = 0;
  for (let i = 0; i < 1500; i++) { F.advance(S, C, 1 / fps); const p = F.between(S).p, q = S.p; if (was) { worst = Math.max(worst, Math.abs(Math.hypot(p[0] - was[0], p[2] - was[2]) - want)); raw = Math.max(raw, Math.abs(Math.hypot(q[0] - rawWas[0], q[2] - rawWas[2]) - want)); } was = p; rawWas = q; }
  within(worst / want, 0, 0.001, `${fps} Hz: unevenness of the drawn motion`); ok(raw / want > 0.1, `${fps} Hz: the raw steps would be uneven`);
}
// Turning through 180° does not spin the picture the long way round
{ const S = F.newState(sea('calm')); S.hdg = 179.99 / D; S.r = 0.2; S.u = 3; F.advance(S, { thr: 1, rud: 1 }, 1 / 100); near(Math.cos(F.between(S).hdg), -1, 1e-3, 'heading while crossing south'); }

// The meshes are whole: no broken numbers, unit normals, small enough for 16-bit indices, and the lid covers the opening
{
  const m = SAIL.boatMesh(); for (const l of [m.out, m.inside]) { ok(l.every(Number.isFinite), 'mesh numbers'); for (let i = 0; i < l.length; i += 10) if (Math.abs(Math.hypot(l[i + 3], l[i + 4], l[i + 5]) - 1) > 1e-6) assert.fail('normal at ' + l.slice(i, i + 6)); }
  let lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < m.out.length; i += 10) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], m.out[i + k]); hi[k] = Math.max(hi[k], m.out[i + k]); }
  near(hi[0] - lo[0], F.B.loa, 0.02, 'length, m'); near(hi[2] - lo[2], F.B.beam, 0.05, 'beam, m'); near(-lo[1], F.B.draught, 0.01, 'draught, m');
  const X = [], Z = []; for (let i = 0; i < m.lid.length; i += 10) { X.push(m.lid[i]); Z.push(m.lid[i + 2]); } ok(Math.min(...X) <= F.CK.x0 && Math.max(...X) >= F.CK.x1 && Math.max(...Z) >= F.CK.z, 'the lid covers the cockpit');
  for (const seg of [128, 192, 240]) { const g = SAIL.grid(seg); ok(g.P.length / 2 < 65536 && Math.max(...new Set(g.I)) < g.P.length / 2, 'grid indices'); ok(Math.hypot(g.P.at(-2), g.P.at(-1)) > 10000, 'the sea reaches the horizon'); }
}

// Automatic quality: steps down when slow, climbs back at a steady 16.7 ms, and undoes steps that bring nothing
{
  const go = (A, ft, secs) => { for (let i = 0; i < secs * 60; i++) { A.ft = typeof ft === 'function' ? ft(A) : ft; SAIL.autoQ(A, 1 / 60); } return A; };
  const A = go({ lvl: 2, low: 1 }, (a) => 0.034 * 0.84 ** (a.r || 0), 20), low = A.r; within(low, 3, 6, 'rung after slow frames'); go(A, 0.0167, 60); ok(A.r < low, 'it climbs back at 60 Hz');
  near(go({ lvl: 2, low: 1 }, 0.0333, 60).r, 0, 0, 'a screen held at 30 Hz keeps the best picture');
}
console.log(n + ' checks passed');
