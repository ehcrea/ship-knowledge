// Checks the Set sail! game without a browser: the sea, the floating hull, the physics of sailing and the drawing between two steps.
// Run: node tools/tests/sail.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/sail.js', import.meta.url), 'utf8');
const PAGE = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
const SAIL = new Function('t', src + '; return SAIL;')((x) => x), F = SAIL.sim, D = 180 / Math.PI;
let n = 0;
const near = (a, b, tol, what) => { n++; assert.ok(Math.abs(a - b) <= tol, `${what}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, what) => { n++; assert.ok(a >= lo && a <= hi, `${what}: got ${a}, want ${lo} to ${hi}`); };
const ok = (v, what) => { n++; assert.ok(v, what); };
const sea = (id, from = 250) => F.mkSea(id, from / D);
const run = (S, C, secs, each) => { for (let i = 0; i < Math.round(secs * 120); i++) { F.step(S, C); if (each) each(S); } return S; };
const flat = () => { const s = sea('calm', 0); s.amp = 0; return s; }, CALM = { v: 0, from: 0, gust: 0, shift: 0 }, KT = F.KT;
const crew = (C) => ({ ...F.CREW(), ...C });
// A yacht on flat water with a steady north wind of kt knots, heading twa degrees off it (positive: wind from starboard), already moving
const boat = (twa, kt, o) => { const S = F.newState(flat(), { wind: { v: kt * KT, from: 0, gust: 0, shift: 0 }, hdg: -twa / D, u: 3 * KT, ...o }); S.keepTo = S.hdg; return S; };
const speed = (S) => S.u / KT, upwind = (S) => (S.u * Math.cos(S.hdg) - S.v * Math.sin(S.hdg)) / KT; // knots made good towards the north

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
{ const S = run(F.newState(flat(), { wind: CALM }), crew(), 60); near(Math.abs(S.p[1]) + Math.abs(S.pitch) + Math.abs(S.heel) + Math.abs(S.u), 0, 1e-9, 'movement on flat water'); }
// Pushed down, she comes back and settles
{ const S = F.newState(flat(), { wind: CALM }); S.p[1] = -0.4; S.heel = 0.3; S.pitch = 0.1; run(S, crew(), 40); near(Math.abs(S.p[1]) + Math.abs(S.pitch) + Math.abs(S.heel), 0, 1e-3, 'left after 40 s'); }

// Ten minutes in every sea under engine, at three speeds: she follows the water, and the motion neither grows nor breaks
for (const id of F.SEA_IDS) for (const thr of [0, 0.5, 1]) {
  const S = F.newState(sea(id), { wind: { ...CALM }, up: 0 }); let gap = 0, heel = 0, pitch = 0;
  for (let i = 0; i < 600 * 120; i++) { F.step(S, crew({ sails: false, eng: thr, rud: thr * 0.4 })); const w = F.under(S.sea, S, S.t); gap = Math.max(gap, Math.abs(S.p[1] - w.h)); heel = Math.max(heel, Math.abs(S.heel)); pitch = Math.max(pitch, Math.abs(S.pitch)); }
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

// ---------------- the physics of sailing. The ranges are the targets of docs/PLAN_SET_SAIL.md, set before the boat was tuned.
// The wheel: right turns right, and a tight turn under engine takes 2–3 boat lengths across
{
  const S = run(F.newState(flat(), { wind: CALM, up: 0 }), crew({ sails: false, eng: 0.6 }), 60), C = crew({ sails: false, eng: 0.6, rud: 1 }); run(S, C, 30); ok(S.r > 0, 'right turns to starboard');
  const lo = [1e9, 1e9], hi = [-1e9, -1e9]; run(S, C, 90, () => { [S.p[0], S.p[2]].forEach((q, i) => { lo[i] = Math.min(lo[i], q); hi[i] = Math.max(hi[i], q); }); }); within((hi[0] - lo[0]) / F.B.loa, 2, 3, 'turning circle, boat lengths');
}
// Engine: 7–8 kt, and stopping from 6 kt in a few boat lengths
{
  const S = run(F.newState(flat(), { wind: CALM, up: 0 }), crew({ sails: false, eng: 1 }), 120); within(speed(S), 7, 8, 'full power, kt');
  S.u = 6 * KT; const p = S.p.slice(); let way = 0; run(S, crew({ sails: false, eng: -1 }), 40, () => { if (S.u > 0) way = Math.hypot(S.p[0] - p[0], S.p[2] - p[2]); }); within(way / F.B.loa, 1, 4, 'stopping distance, boat lengths'); ok(S.u < 0, 'and then she backs');
}
// Speeds and heel in 12 kt of wind
{
  const at = (twa, kt = 12, C) => run(boat(twa, kt), crew(C), 150), close = at(45);
  within(speed(close), 6, 7, 'close-hauled, kt'); within(-close.heel * D, 14, 20, 'close-hauled, heel to leeward, °'); within(-close.F.lee * D, 3, 5, 'leeway, °');
  within(speed(at(90)), 7.5, 8.5, 'beam reach, kt'); within(speed(at(178)), 5.5, 7, 'running, kt');
  // progress against the wind: best at 42–48°, and dying away quickly closer to it
  const V = {}; for (let a = 24; a <= 60; a += 2) V[a] = upwind(at(a)); const best = +Object.keys(V).reduce((a, b) => (V[a] > V[b] ? a : b)); within(best, 42, 48, 'best angle to the true wind, °');
  ok(V[34] < 0.8 * V[best] && V[30] < 0.5 * V[best] && V[26] < 0.25 * V[best], 'pinching does not pay: ' + JSON.stringify(V));
  for (let a = 0; a <= 20; a += 5) ok(upwind(at(a)) < 0.2, `no progress at ${a}° to the wind`);
  // in 20 kt she heels too far, and reefing helps
  const hard = run(boat(45, 20, { sm: 0, sj: 0 }), crew({ help: false }), 150), full = at(45, 20), one = at(45, 20, { reef: 1 }), two = at(45, 20, { reef: 2 });
  within(-hard.heel * D, 27, 40, '20 kt, full sail, sheets in: heel, °'); ok(hard.heel < full.heel && full.heel < one.heel && one.heel < two.heel, 'each reef heels her less'); within(-two.heel * D, 12, 22, 'second reef, heel °'); ok(speed(two) > 0.85 * speed(full), 'and costs little speed');
  // the sails drive the boat, never past what the wind can give: no speed above the true wind in light air, none from nothing
  ok(speed(at(90, 6)) < 6, 'slower than a light wind'); ok(Math.abs(speed(run(F.newState(flat(), { wind: CALM, u: 3 }), crew(), 900))) < 0.02, 'without wind or engine she comes to rest');
}
// Trim on a beam reach: sheets out, the sails flap and she slows; too tight, she is slower than well trimmed
{
  const good = run(boat(90, 12), crew(), 150), T = (v) => run(boat(90, 12, { sm: v, sj: v }), crew({ help: false }), 150), out = T(1), tight = T(0);
  ok(out.flapM > 0.8 && out.flapJ > 0.8, 'sheets out: both sails flap'); within(speed(out), 0, 3, 'sheets out, kt'); within(speed(tight), 2, 0.8 * speed(good), 'sheets too tight, kt'); ok(good.flapM < 0.2 && good.flapJ < 0.2, 'well trimmed sails are full');
}
// Port and starboard tack are mirror images
for (const twa of [45, 90, 150]) {
  const a = run(boat(twa, 14), crew({ rud: 0.1 }), 40), b = run(boat(-twa, 14), crew({ rud: -0.1 }), 40);
  near(a.u, b.u, 1e-9, 'mirror: speed'); near(a.heel, -b.heel, 1e-9, 'mirror: heel'); near(a.boom, -b.boom, 1e-9, 'mirror: boom'); near(a.p[0], -b.p[0], 1e-6, 'mirror: place');
}
// Tacking: from 6 kt she carries through the wind; from 1–2 kt she stops head to wind
{
  const tack = (kt) => { const S = boat(45, 12, { u: kt * KT }); let through = 0; run(S, crew({ rud: 1 }), 25, () => { if (!through && S.hdg > 45 / D) through = S.t; }); return through; };
  within(tack(6), 6, 18, 'a tack from 6 kt, s'); for (const kt of [1, 1.5, 2]) near(tack(kt), 0, 0, `a tack from ${kt} kt fails`);
  const S = boat(45, 12); run(S, crew(), 60); ok(S.boom < 0, 'wind from starboard holds the boom to port'); run(S, crew({ rud: 1 }), 14); run(S, crew(), 60); ok(S.boom > 0 && S.jib > 0 && S.heel > 0 && speed(S) > 5, 'on the new tack everything has changed side and she sails on');
}
// In irons, and out again: she lies head to wind and drifts back. Going astern the wheel works the other way; the bow falls off and she sails again.
for (const side of [-1, 1]) {
  const S = boat(0, 12, { u: 0 }); run(S, crew(), 30); ok(S.u < 0 && Math.abs(S.hdg * D) < 8, 'in irons she drifts backwards');
  let secs = 0; while (Math.abs(S.hdg * D) < 48 && secs < 120) { run(S, crew({ rud: side }), 1); secs++; } ok(secs < 60 && S.hdg * side < 0, 'wheel over while drifting back turns the bow away: ' + secs + ' s'); run(S, crew(), 40); ok(speed(S) > 3, 'and then she sails: ' + speed(S));
}
// A gybe: turning the stern through the wind brings the boom across, harder when the sheet is left out
{
  const G = (C, o) => { const S = boat(160, 14, o); run(S, crew(), 60); if (C.help === false) S.sm = S.sj = 1; S.bang = 0; run(S, crew({ rud: -1, ...C }), 16); return S; }, S = G({}), W = G({ help: false });
  ok(S.boom > 0 && W.boom > 0, 'the boom has come across'); S.keepTo = null; run(S, crew(), 20); near(S.sm, F.bestTrim(S, F.apparent(S, 0))[0], 0.05, 'and the crew eases the main again'); ok(W.bang > 1.2 * Math.max(S.bang, 1), `the uncontrolled gybe is the hard one: ${W.bang} against ${S.bang}`);
}
// No steering without water past the rudder
{ const S = run(F.newState(flat(), { wind: CALM, up: 0 }), crew({ sails: false, rud: 1 }), 60); near(S.hdg * D, 340 - 360, 1e-9, 'no speed, no steering'); }
// The wheel let go, she keeps her course on every point of sailing; without that help she turns up into the wind (weather helm)
for (const twa of [45, 70, 90, 120, 150]) { const S = boat(twa, 14); run(S, crew(), 90); near(turnTo(S.hdg - S.keepTo) * D, 0, 1, `course kept at ${twa}°`); }
function turnTo(a) { return Math.atan2(Math.sin(a), Math.cos(a)); }
{ const S = run(boat(60, 18), crew(), 60), was = S.hdg; run(S, crew({ hold: false }), 6); ok(S.hdg > was, 'hands off and heeled, she turns towards the wind'); }
// Hands off in every wind, sea and direction: no capsize, no wild swings, no broken numbers
for (const [kt, id] of [[0, 'calm'], [6, 'calm'], [14, 'moderate'], [25, 'fresh']]) for (let a = 0; a < 360; a += 30) for (const C of [{}, { hold: false }, { help: false, hold: false }, { sails: false }]) {
  const S = F.newState(sea(id, 0), { wind: { v: kt * KT, from: 0, gust: 0.25, shift: 5 / D }, hdg: turnTo(a / D), u: 2 }); let heel = 0, r = 0; run(S, crew(C), 90, () => { heel = Math.max(heel, Math.abs(S.heel)); r = Math.max(r, Math.abs(S.r)); });
  if (![...S.p, S.heel, S.pitch, S.hdg, S.u, S.v, S.r, S.boom, S.jib].every(Number.isFinite)) assert.fail('broken numbers'); within(heel * D, 0, 60, `${kt} kt, ${a}°, ${JSON.stringify(C)}: heel`); within(r * D, 0, 25, `${kt} kt, ${a}°: turning, °/s`); within(Math.abs(speed(S)), 0, 12, 'speed, kt');
}
// The wind: gusts stay within their strength, shifts within a few degrees
{ const S = F.newState(flat(), { wind: { v: 8, from: 1, gust: 0.2, shift: 5 / D } }); let lo = 99, hi = 0, off = 0; for (S.t = 0; S.t < 3000; S.t += 0.5) { const w = F.windAt(S); lo = Math.min(lo, w.v); hi = Math.max(hi, w.v); off = Math.max(off, Math.abs(w.from - 1) * D); } near(lo, 8, 1e-9, 'lightest'); within(hi, 9, 9.6, 'strongest'); within(off, 3, 8, 'shift, °'); }

// The same sail at 30, 60, 120 and 144 frames a second ends in the same place
{
  const at = (fps) => { const S = F.newState(sea('fresh')), C = crew({ rud: 0.3 }); for (let i = 0; i < 20 * fps; i++) F.advance(S, C, 1 / fps); return F.between(S); }, a = at(120);
  for (const fps of [30, 60, 144]) { const b = at(fps); near(Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]), 0, 1e-3, `${fps} frames a second, m`); near(a.heel, b.heel, 1e-4, `${fps} frames a second, heel`); }
}
// What is drawn moves evenly: at a steady speed every frame covers the same distance, at any frame rate; the raw steps do not
for (const fps of [50, 59.94, 75, 90, 144, 165]) {
  const C = crew({ sails: false, eng: 1 }), S = F.newState(flat(), { wind: CALM, up: 0 }); for (let i = 0; i < 120 * 120; i++) F.advance(S, C, F.STEP);
  const want = S.u / fps; let was = null, rawWas = null, worst = 0, raw = 0;
  for (let i = 0; i < 1500; i++) { F.advance(S, C, 1 / fps); const p = F.between(S).p, q = S.p; if (was) { worst = Math.max(worst, Math.abs(Math.hypot(p[0] - was[0], p[2] - was[2]) - want)); raw = Math.max(raw, Math.abs(Math.hypot(q[0] - rawWas[0], q[2] - rawWas[2]) - want)); } was = p; rawWas = q; }
  within(worst / want, 0, 0.001, `${fps} Hz: unevenness of the drawn motion`); ok(raw / want > 0.1, `${fps} Hz: the raw steps would be uneven`);
}
// Turning through 180° does not spin the picture the long way round
{ const S = F.newState(sea('calm')); S.hdg = 179.99 / D; S.r = 0.2; S.u = 3; F.advance(S, crew({ rud: 1 }), 1 / 100); near(Math.cos(F.between(S).hdg), -1, 1e-3, 'heading while crossing south'); }

// The meshes are whole: no broken numbers, unit normals, small enough for 16-bit indices, and the lid covers the opening
{
  const m = SAIL.boatMesh(); for (const l of [m.out, m.inside]) { ok(l.every(Number.isFinite), 'mesh numbers'); for (let i = 0; i < l.length; i += 10) if (Math.abs(Math.hypot(l[i + 3], l[i + 4], l[i + 5]) - 1) > 1e-6) assert.fail('normal at ' + l.slice(i, i + 6)); }
  let lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < m.out.length; i += 10) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], m.out[i + k]); hi[k] = Math.max(hi[k], m.out[i + k]); }
  near(hi[0] - lo[0], F.B.loa, 0.02, 'length, m'); near(hi[2] - lo[2], F.B.beam, 0.05, 'beam, m'); near(-lo[1], F.B.draught, 0.01, 'draught, m');
  const X = [], Z = []; for (let i = 0; i < m.lid.length; i += 10) { X.push(m.lid[i]); Z.push(m.lid[i + 2]); } ok(Math.min(...X) <= F.CK.x0 && Math.max(...X) >= F.CK.x1 && Math.max(...Z) >= F.CK.z, 'the lid covers the cockpit');
  for (const seg of [128, 192, 240]) { const g = SAIL.grid(seg); ok(g.P.length / 2 < 65536 && Math.max(...new Set(g.I)) < g.P.length / 2, 'grid indices'); ok(Math.hypot(g.P.at(-2), g.P.at(-1)) > 10000, 'the sea reaches the horizon'); }
}

// The line that says what is happening fits what happens
{
  const say = (twa, kt, C, o, secs = 60) => F.telling(run(boat(twa, kt, o), crew(C), secs)), same = (a, b) => ok(a === b, `told "${a}", want "${b}"`);
  same(say(48, 12), 'haul'); same(say(90, 12), 'reach'); same(say(150, 12), 'run'); same(say(175, 12), 'gybe'); same(say(20, 12, {}, {}, 10), 'close'); same(say(0, 12, {}, { u: 0 }, 5), 'irons');
  same(say(90, 12, { help: false }, { sm: 1, sj: 1 }), 'flap'); same(say(100, 12, { help: false }, { sm: 0, sj: 0 }), 'tight'); same(say(50, 22, { help: false }, { sm: 0, sj: 0 }), 'heel'); same(say(90, 12, { sails: false }), 'bare'); same(say(90, 12, { sails: false, eng: 1 }), 'motor'); same(say(90, 0), 'calm');
}
// The moving parts: whole, small enough for their buffer, and the sails stand to leeward and shrink with each reef
for (const twa of [-90, 45, 170]) for (const reef of [0, 2]) {
  const S = boat(twa, 12); run(S, crew({ reef }), 40); F.advance(S, crew({ reef }), 0.01); const V = F.between(S), O = new Float32Array(F.MOVE), n = F.moving(V, O); ok(n * F.NF <= F.MOVE && O.subarray(0, n * F.NF).every(Number.isFinite), 'moving mesh: ' + n);
  for (const jib of [0, 1]) { if (twa < 170) ok(F.sailPoint(V, jib, 0.6, 0.4)[2] * twa < 0, 'the sail stands to leeward'); let A = 0; for (let j = 0; j < 40; j++) { const a = F.sailPoint(V, jib, 0, j / 40), b = F.sailPoint(V, jib, 1, j / 40), c = F.sailPoint(V, jib, 0, (j + 1) / 40); A += Math.hypot(a[0] - b[0], a[2] - b[2]) * (c[1] - a[1]); } near(A / F.areas(S)[jib], 1, 0.25, `${jib ? 'genoa' : 'main'}, reef ${reef}: area drawn against area felt`); }
}

// ---------------- the bay
{
  const Gd = F.ground, deep = (x, z) => -Gd(x, z), motor = (C) => crew({ sails: false, ...C });
  // the way in: deep all the way from the open sea to the berth, between red on the north side and green on the south
  for (let x = -2400; x <= 1120; x += 20) ok(deep(x, -192) > 4, `the fairway is deep at ${x}`); for (let x = 1120; x < 1395; x += 5) ok(deep(x, -192) >= 4.4, `the harbour is deep at ${x}`);
  for (const b of F.BUOYS) { ok(b.kind === 'danger' ? deep(b.x, b.z) < F.B.draught : deep(b.x, b.z) > 4, b.kind + ' buoy stands where it should'); if (b.kind === 'port') ok(b.z < -192, 'red to the north, so to port when coming in eastwards'); if (b.kind === 'stbd') ok(b.z > -192, 'green to the south'); }
  ok(Gd(F.LIGHTHOUSE[0], F.LIGHTHOUSE[1]) > 1.5 && Gd(F.ISLE[0], F.ISLE[1]) > 10 && Gd(1450, -200) >= F.HB.quay, 'lighthouse, islet and quay stand on land'); for (let a = -2.2; a <= 2.2; a += 0.02) { let land = false; for (let d = 1200; d < 2300; d += 20) land = land || Gd(Math.cos(a) * d, Math.sin(a) * d) > 5; ok(land, 'the bay is closed at ' + a); }
  const box = (x, z) => F.WALLS.some(([a, b, c, d]) => x > a && x < b && z > c && z < d); for (let x = -7.4; x < 7.5; x += 0.5) for (const z of [-2.25, 0, 2.25]) ok(!box(F.BERTH.x + x, F.BERTH.z + z), 'the berth is free'); ok(!box(F.HB.x0, -192), 'and so is the entrance');
  // tied up she stays put in a strong wind; with the engine ahead she is free and motors out through the entrance
  const [S, C] = F.begin('berth', 'moderate', { v: 11, from: 250 / D, gust: 0.1, shift: 0.05 }), at = S.p.slice(); run(S, C, 60); near(Math.hypot(S.p[0] - at[0], S.p[2] - at[2]), 0, 1e-9, 'tied up'); ok(F.telling(S) === 'moored', 'and says so');
  C.eng = 0.5; for (let i = 0; i < 4000 && S.p[0] > 900; i++) { const aim = S.p[0] > 1330 ? [1250, -165] : S.p[0] > 1200 ? [1150, -192] : [880, -192], e = turnTo(Math.atan2(aim[0] - S.p[0], -(aim[1] - S.p[2])) - S.hdg); C.rud = Math.max(-1, Math.min(1, e * 2 - S.r * 3)); run(S, C, 0.1); }
  ok(S.p[0] <= 900 && S.hitV === 0, 'out of the harbour without touching anything: ' + S.p + ' ' + S.hitV);
  // the water is calm inside
  const s = F.mkSea('fresh', 250 / D, true); let i0 = 0, o0 = 0; for (let i = 0; i < 300; i++) { i0 = Math.max(i0, Math.abs(F.height(s, 1300, -192, i))); o0 = Math.max(o0, Math.abs(F.height(s, 900, -192, i))); } ok(i0 < 0.2 * o0, 'calm in the harbour');
  // aground on the beach and on the shoal: she stops, says so, and comes off astern
  for (const [x, z, hdg] of [[1000, 600, 90], [0, 1100, 180], [-330, -420, 0]]) { const [A, K] = F.begin('bay', 'calm', { ...CALM }); A.p = [x, 0, z]; A.hdg = hdg / D; A.keepTo = null; Object.assign(K, motor({ eng: 0.6 })); let secs = 0; while (!A.ground && secs < 400) { run(A, K, 1); secs++; } ok(F.telling(A) === 'aground' && A.depth > 1 && A.depth < 2.4, `aground at ${[x, z]}: ${A.depth}`); run(A, K, 30); ok(Math.abs(A.u) < 0.1, 'and stays'); K.eng = -1; run(A, K, 60); ok(A.pen <= 0 && A.u < -0.5, 'astern brings her off'); }
  // against the quay, the moles and a buoy: the hull does not go through, and nothing gains speed
  for (const [x, z, hdg, u] of [[1340, -192, 90, 3], [1250, -192, 180, 3], [1250, -192, 5, 2], [1120, -290, 80, 3], [1060, -229, 90, 3]]) { const [A, K] = F.begin('bay', 'calm', { ...CALM }); A.p = [x, 0, z]; A.hdg = hdg / D; A.u = u; A.up = 0; Object.assign(K, motor({ eng: 0.5 })); let deepest = 0, fast = 0; run(A, K, 60, () => { const sh = Math.sin(A.hdg), ch = Math.cos(A.hdg); for (const a of [-7, -3, 0, 3, 7]) { const X = A.p[0] + a * sh, Z = A.p[2] - a * ch; for (const w of F.WALLS) if (X > w[0] && X < w[1] && Z > w[2] && Z < w[3]) deepest = Math.max(deepest, Math.min(X - w[0], w[1] - X, Z - w[2], w[3] - Z)); } fast = Math.max(fast, Math.hypot(A.u, A.v)); }); within(deepest, 0, 0.6, `${[x, z]}: into the wall, m`); within(fast, 0, 4.2, 'speed while touching'); ok(A.hitV > 0, 'the touch is noticed'); }
  // what is drawn
  const w = F.worldMesh(); for (const k of ['land', 'built', 'trees']) { let sound = w[k].length % F.NF === 0; for (const v of w[k]) if (!Number.isFinite(v)) sound = false; ok(sound && w[k].length / F.NF < 160000, `${k}: ${w[k].length / F.NF} points`); } for (const { kind } of F.BUOYS) ok(F.buoyMesh(kind).every(Number.isFinite), kind + ' buoy');
  { const V = { ...F.between(F.begin('bay', 'fresh')[0]), u: 4 }, T = []; for (let i = 52; i; i--) T.push([i * 2 * -Math.sin(V.hdg), i * 2 * Math.cos(V.hdg), 1]); const O = new Float32Array(F.WAKE), k = F.wakeMesh(V, T, O); ok(k > 200 && k * 6 <= F.WAKE && O.subarray(0, k * 6).every(Number.isFinite), 'wake: ' + k); ok(F.wakeMesh({ ...V, u: 0 }, [], O) === 0, 'no way, no wake'); }
}

// ---------------- the instruments and the aids
{
  const set = (o) => Object.assign(boat(70, 12), o), [m, j] = F.bestTrim(boat(70, 12), F.apparent(boat(70, 12), 0)), hint = (o) => F.trimHint(set({ sm: m, sj: j, ...o }));
  ok(hint({}).join() === 'good,good', 'trimmed well: ' + hint({})); ok(hint({ sm: m - 0.3, sj: j - 0.3 }).join() === 'tight,tight', 'sheets too tight'); ok(hint({ sm: m + 0.3, sj: j + 0.3 }).join() === 'loose,loose', 'sheets too loose'); ok(hint({ flapM: 1, flapJ: 1 }).join() === 'flap,flap', 'flapping'); ok(hint({ up: 0 }).join() === 'down,down', 'sails down'); { const S = boat(180, 12), b = F.bestTrim(S, F.apparent(S, 0)); Object.assign(S, { sm: b[0], sj: b[1], flapM: 0, flapJ: 0 }); ok(F.trimHint(S)[1] === 'hidden', 'dead downwind the mainsail shades the genoa'); }
  // what the sail help sets is what the hint calls good, on every point of sail
  for (const a of [50, 70, 90, 120, 140]) { const S = boat(a, 12); run(S, crew({ help: true }), 60); ok(F.trimHint(S).every((h) => h === 'good'), `sail help at ${a}: ${F.trimHint(S)}`); }
  for (const [S, w] of [[boat(90, 0), 'still'], [boat(90, 12), 'sailing'], [boat(90, 40), 'storm']]) { const h = F.hear(S); for (const k of ['wind', 'water', 'flap', 'eng', 'creak']) within(h[k], 0, 1, w + ' sound ' + k); ok(Number.isFinite(h.whistle + h.rpm), 'pitches'); } ok(F.hear(boat(90, 20)).wind > F.hear(boat(90, 7)).wind, 'more wind is louder');
  // arrows and streaks: whole triangles, finite, within the buffer, and the arrows point the right way
  for (const a of [60, 90, 150]) { const S = boat(a, 12); run(S, crew({ help: true }), 60); const V = F.between(S), O = new Float32Array(F.AIDS), [s, k] = F.aids(V, [12, 6, 12], O); ok(k % 3 === 0 && s % 3 === 0 && k > s && k * F.NF <= F.AIDS && O.subarray(0, k * F.NF).every(Number.isFinite), 'aids: ' + [s, k]); ok(V.fs[0] > 0, 'the sails drive forward at ' + a); ok(V.fs[1] * V.fs[2] < 0, 'the keel pushes against the sails at ' + a); }
}

// ---------------- the exercises: a scripted sailor does each one, only with the wheel, sheets, sails, reefs and engine
{
  const T = turnTo, W = 250 / D;
  const head=(S,C,h)=>{const e=T(h-S.hdg);C.rud=Math.max(-1,Math.min(1,e*2-S.r*3));};
  const wind=(S,C,a)=>head(S,C,W-a / D); // a: true wind angle, + starboard
  const sheet=(S,C,to)=>{C.sheet=Math.abs(S.sm-to)<.02?0:Math.sign(to-S.sm);};
  const PILOT = F.PILOT; // the same sailor that "Show me" uses
  const play = (id, set, max = 900, hz = 30) => { const [S, C, X] = F.exBegin(id), at = []; let t = 0; while (!X.done && !X.fail && t < max) { if (set) set(X, S, C); PILOT[id](X, S, C); for (let i = 0; i < 120 / hz; i++) F.step(S, C); t += 1 / hz; if (F.exLook(X, S, C, 1 / hz)) at.push(t); } return { S, C, X, at, t, m: X.m }; };
  const words = SAIL.exWords(null); for (const { id, steps, lesson } of F.EX) {
    const q = play(id); ok(q.X.done, `${id}: done, stopped at step ${q.X.i}`); ok(q.at.length === steps.length, id + ': one tick for each step'); ok(q.S.hitV === 0 && q.S.pen <= 0, id + ': nothing touched'); within(q.t / (q.X.E.slow ? 4 : 1), 5, 400, id + ': seconds to watch'); ok(words[id][1].length === steps.length && words[id][2], id + ': a text for every step'); ok(!/\{\w\}/.test(SAIL.exWords(q.X)[id][2]), id + ': every number is filled in'); ok(/^[a-z]+(\/\d)?$/.test(lesson) && new RegExp('LESSON_N = \\{[^}]*\\b' + lesson.split('/')[0] + ': ([4-9]|1\\d)\\b').test(PAGE), id + ': a lesson that exists');
    for (const hz of [15, 120]) ok(play(id, null, 900, hz).X.done, `${id}: "Show me" also works at ${hz} steps a second`);
    // hands off, no exercise finishes by itself
    const [S, C, X] = F.exBegin(id); for (let i = 0; i < 120 * 30; i++) { for (let k = 0; k < 4; k++) F.step(S, C); F.exLook(X, S, C, 1 / 30); } ok(!X.done, id + ': not done by itself');
  }
  { const m = play('points').m; ok(m.b > m.a && m.b > m.c, 'the beam reach is the fastest, as the text says'); } { const m = play('reef').m; ok(m.c < m.a - 5 && m.d > m.b * 0.85, 'two reefs: much less heel, little speed lost'); } { const m = play('upwind').m; within(m.way, 600, 1000, 'metres sailed to a buoy 480 m to windward'); }
  // a gybe with the boom in is gentle, with the boom far out it is hard, and the text says which
  { const a = play('gybe'), b = play('gybe', (X, S) => { if (X.i === 1 && !X.out) { X.out = 1; S.sm = 0.9; } }); ok(a.m.out < 0.3 && b.m.out > 0.7, `sheet as the boom crossed: ${a.m.out} and ${b.m.out}`); ok(/gently/.test(SAIL.exWords(a.X).gybe[2]) && /hard/.test(SAIL.exWords(b.X).gybe[2]), 'and the text fits'); }
  // watching from shore: she avoids what her sensors know, not the small boat; the player has to take over early, and nothing gets through a broken link
  { const run = (at, extra) => { const [S, C, X] = F.exBegin('watch'), log = { gap: 1e9, eng: [], hdg: [], u: [] }; for (let i = 0; i < 30 * 700 && !X.fail && !X.done; i++) {
        if (X.i === 1) { if (S.auto.on && X.m.t < at) F.hand(S, C, true); if (!S.auto.on) head(S, C, S.auto.home + 60 / D); } else if (X.i > 1) PILOT.watch(X, S, C); if (extra) extra(X, S, C, log);
        const tug = S.others.find((o) => o.known); if (tug && X.i === 0) log.gap = Math.min(log.gap, F.apart(S, tug.x, tug.z)); for (let k = 0; k < 4; k++) F.step(S, C); F.exLook(X, S, C, 1 / 30); } return { S, C, X, log }; };
    const a = run(140), none = run(-1e9), late = run(45), min = run(60); ok(a.X.done && !a.X.fail, 'taking over 140 s before: ' + a.X.fail); ok(a.log.gap > 150, 'she keeps clear of the tug by herself, ' + a.log.gap.toFixed(0) + ' m'); within(a.X.m.b, 200, 400, 'and the small boat stays clear of her side');
    ok(none.X.fail === 'asleep' && none.X.i === 1, 'nobody takes over: ' + none.X.fail); ok(late.X.fail === 'late', 'a turn 45 s before is too late: ' + late.X.fail); within(min.X.m.near, 50, 70, 'a minute before is only just enough'); ok(late.X.m.near < min.X.m.near && min.X.m.near < a.X.m.near - 150, 'the later, the closer');
    const F2 = SAIL.exWords(a.X).watch[2]; ok(F2.includes((a.X.m.a / 60).toFixed(1)) && F2.includes(String(Math.round(a.X.m.b / 10) * 10)), 'the text tells the two results');
    // the broken link: she keeps her course and slows down, whatever the player tries
    let n = 0, h0 = null, u0 = 0, u1 = 0, off = 0, tried = 0; run(140, (X, S, C) => { if (X.i !== 2 || !S.auto.cut) return; if (h0 == null) { h0 = S.auto.hold; u0 = S.u; } n++; C.rud = 1; C.eng = 1; C.thr = 1; if (F.hand(S, C, true)) tried++; u1 = S.u; off = Math.max(off, Math.abs(T(S.hdg - h0))); });
    within(n / 30, F.LINK - 0.5, F.LINK + 0.5, 'seconds without a link'); ok(!tried, 'nobody can take over meanwhile'); ok(off < 6 / D, 'she keeps her course: ' + (off * D).toFixed(1) + '°'); ok(u1 < u0 - 0.1, 'and slows down');
    // giving the steering back too early: she turns home and does not see the boat
    { const [S, C, X] = F.exBegin('watch'); let back = false; for (let i = 0; i < 30 * 700 && !X.fail && X.i < 2; i++) { if (X.i === 1 && S.auto.on && !back) F.hand(S, C, true); if (X.i === 1 && !S.auto.on && X.m.t < 175) { F.hand(S, C, false); back = true; } for (let k = 0; k < 4; k++) F.step(S, C); F.exLook(X, S, C, 1 / 30); } ok(X.fail, 'given back at once she does not see the boat: ' + X.fail); } }
  // the rotor sail: its push worked out a second way, from the wind on board and the angle it comes from; the numbers of the text; and nothing changes on a ship without one
  { const R = F.ROTOR, u = 8 * F.KT, tw = 20 * F.KT, share = []; for (const a of [0, 30, 60, 90, 120, 150]) { const wx = tw * Math.cos(a / D) + u, wy = tw * Math.sin(a / D), v = Math.hypot(wx, wy), be = Math.atan2(wy, wx), q = 0.5 * 1.225 * v * v * R.d * R.h, want = q * (R.pull * Math.sin(be) - R.push * Math.cos(be)), got = F.rotorForce({ rotor: 1 }, { v, x: -wx, y: -wy }).X; ok(Math.abs(got - want) < 0.05 * q, `rotor with the wind from ${a}°: ${(got / 1000).toFixed(1)} and ${(want / 1000).toFixed(1)} kN`); share.push(got / F.shipR(u)); }
    ok(share[0] < -0.2 && share[3] > 0.4 && share[3] < 0.65 && share[3] > share[1] && share[3] > share[5], 'best with the wind from the side, a brake from ahead: ' + share.map((x) => x.toFixed(2))); const L = F.rotorForce({ rotor: 1 }, { v: 10, x: 0, y: 10 }).X, M = F.rotorForce({ rotor: 1 }, { v: 10, x: 0, y: -10 }).X; ok(Math.abs(L - M) < 1e-6 && L > 0, 'it pulls ahead with the wind from either side'); ok(F.rotorForce({ rotor: 0 }, { v: 10, x: 0, y: 10 }).X === 0, 'at rest it only stands in the wind');
    const m = play('rotor').m; within(m.b / m.a, 0.35, 0.7, 'the share of the engine that is still needed'); within(m.a - m.b, m.c - 2, m.c + 2, 'what the engine saves is what the rotor pulls'); ok(m.d > 3, 'and it holds her back into the wind');
    const go = (rotor) => { const S = F.newState(F.mkSea(F.SEA_IDS[0], 0), { ship: true, p: [0, 0, 0], hdg: 0, up: 0, eng: 0.6, u: 4, wind: { from: Math.PI / 2, v: tw, gust: 0, shift: 0 } }), C = F.CREW(); C.eng = 0.6; if (rotor != null) { S.rotor = 0; S.turned = 0; C.rotor = rotor; } for (let i = 0; i < 120 * 120; i++) F.step(S, C); return S; }; const off = go(null), still = go(false), on = go(true); ok(off.rotor == null && on.u > still.u + 0.3 && still.u <= off.u + 0.01, `after two minutes: ${off.u.toFixed(2)}, ${still.u.toFixed(2)} and ${on.u.toFixed(2)} m/s`); }
  // giving way: whoever holds on, or turns for the motor boat, is told so; an exercise that went wrong does not tick on
  { const hold = (a) => { const [S, C, X] = F.exBegin('giveway'); for (let i = 0; i < 30 * 200 && !X.fail; i++) { a(X, S, C); for (let k = 0; k < 4; k++) F.step(S, C); F.exLook(X, S, C, 1 / 30); } return X; };
    const A = hold(() => {}); ok(A.fail && A.i === 0, 'holding on past the first yacht: ' + A.fail); const B2 = hold((X, S, C) => { if (X.i < 2) PILOT.giveway(X, S, C); else C.rud = 1; }); ok(B2.fail === 'course' && B2.i === 2, 'turning away with right of way: ' + B2.fail); }
  { const q = play('giveway'); ok(q.S.others.every((o) => o.min > 50), 'everyone keeps 50 m apart'); }
  // sail help cannot do the trimming exercises, and an accidental gybe does not tick a step
  { const [S, C, X] = F.exBegin('trim'); C.help = true; run(S, C, 60, () => F.exLook(X, S, C, 1 / 120)); ok(X.i === 0, 'trim with the help on'); }
}

// The anchor: holds on long chain, drags on short chain in strong wind, comes up again, and adds no motion in a calm
{
  const lie = (kt, chain, o = {}) => { const [S, C] = F.begin('anchor', kt > 15 ? 'fresh' : 'moderate', { v: kt * F.KT, from: 250 * Math.PI / 180, gust: 0.1, shift: 0.05 }); Object.assign(S, { p: [-396, 0, 640], an: null }); Object.assign(C, { chain, ...o }); for (let i = 0; i < 120 * 200; i++) F.step(S, C); const a = [S.an.x, S.an.z]; for (let i = 0; i < 120 * 60; i++) F.step(S, C); return { S, C, moved: Math.hypot(S.an.x - a[0], S.an.z - a[1]) }; };
  for (const kt of [10, 20]) { const q = lie(kt, 43); within(F.scope(q.S), 4.5, 6, 'times the depth'); near(q.moved, 0, 0.05, `the anchor holds in ${kt} knots`); ok(Math.hypot(q.S.u, q.S.v) < 0.3, 'and she lies still'); const A = F.apparent(q.S, 0); ok(Math.abs(A.twa) < 0.35, 'with her bow to the wind'); }
  ok(lie(20, 14).moved > 5, 'twice the depth is not enough in 20 knots'); ok(lie(10, 14).moved < 1, 'but it is in light wind');
  { const { S, C } = lie(10, 30); C.anchor = false; let t = 0; while (S.an && t < 120) { F.step(S, C); t += 1 / 120; } ok(!S.an && t < 90, 'weighed in seconds: ' + t); }
  { const { S } = lie(0, 43); ok(Math.hypot(S.u, S.v) < 0.02, 'no wind, no motion'); }
  { const [S, C] = F.begin('bay', 'moderate'); C.anchor = true; C.chain = 30; F.step(S, C); ok(!S.an && !C.anchor, 'it does not go down at speed'); }
}
// The lines: only beside the pontoon and nearly stopped
{
  const [S, C] = F.begin('berth', 'moderate'); ok(S.moored && F.lines(S, C) && !S.moored, 'let go'); ok(F.lines(S, C) && S.moored, 'and made fast again'); const [S2, C2] = F.begin('bay', 'moderate'); ok(!F.lines(S2, C2) && !S2.moored, 'not in open water'); const [S3, C3] = F.begin('berth', 'moderate'); F.lines(S3, C3); S3.u = 1.5; ok(!F.lines(S3, C3), 'not at speed');
}
// The lights of a boat: one side each, white astern, and from dead ahead both sides
{
  const s = (brg, hdg) => F.shown([Math.sin(brg * Math.PI / 180) * 100, 2, -Math.cos(brg * Math.PI / 180) * 100], [0, 2, 0], hdg * Math.PI / 180).map(Number).join('');
  ok(s(0, 0) === '1101', 'ahead: red, green, masthead'); ok(s(60, 0) === '0101', 'from starboard: green'); ok(s(-60, 0) === '1001', 'from port: red'); ok(s(180, 0) === '0010', 'astern: white'); ok(s(60, 90) === '1001', 'it turns with her');
  const [S, C] = F.exBegin('night'), V = Object.assign(F.between(S), { light: F.lightOf('night', 'clear') }), A = F.axes(V), O = new Float32Array(F.LAMPS), n = F.lamps(V, A, [0, 7, 20], 1.6, O); ok(n > 600 && n * 10 <= F.LAMPS && O.every(Number.isFinite), 'lights fit: ' + n);
  for (const w of ['berth', 'anchor']) { const [S] = F.begin(w, 'moderate'), V = F.between(S), G = new Float32Array(F.GEAR), k = F.gear(V, F.axes(V), G); ok(k > 60 && k * F.NF < F.GEAR && G.every(Number.isFinite), w + ': chain and lines fit: ' + k); }
  for (const k of ['sail', 'motor']) for (const [far, max] of [[0, 4000], [1, 1000]]) { const c = F.craftMesh(k, far), n = c.length / F.NF / 3; ok(c.every(Number.isFinite), k); ok(n > 100 && n <= max, `${k}, ${far ? 'far' : 'near'}: ${n} triangles`); let bad = 0; for (let i = 0; i < c.length; i += F.NF) if (Math.abs(Math.hypot(c[i + 3], c[i + 4], c[i + 5]) - 1) > 1e-3) bad++; ok(!bad, `${k}: ${bad} bad normals`); }
  // the yacht stays within what the graphics card is asked to draw, and both sides of her have the same shapes
  for (const sd of [0, -1, 1]) { const c = F.crewMesh(sd), n = c.length / F.NF / 3; ok(c.every(Number.isFinite) && n > 200 && n <= 700, `crew ${sd}: ${n} triangles`); let bad = 0; for (let i = 0; i < c.length; i += F.NF) if (Math.abs(Math.hypot(c[i + 3], c[i + 4], c[i + 5]) - 1) > 1e-3) bad++; ok(!bad, `crew ${sd}: ${bad} bad normals`); }
  { const near = SAIL.boatMesh(0), tris = (m) => (m.out.length + m.inside.length) / F.NF / 3; ok(tris(near) <= 13500, 'yacht: ' + tris(near)); ok(tris(SAIL.boatMesh(2)) <= 1000, 'yacht far away'); const key = (i, s) => near.out.slice(i, i + 2).concat(near.out[i + 2] * s).map((v) => Math.round(v * 200)).join(), glass = [[], []]; for (let i = 0; i < near.out.length; i += F.NF) if (near.out[i + 9] === -3 && near.out[i] > -2 && near.out[i] < 1.6 && Math.abs(near.out[i + 2]) > 0.9 && near.out[i + 1] < 1.8) glass[near.out[i + 2] > 0 ? 1 : 0].push(key(i, Math.sign(near.out[i + 2]))); ok(glass[0].length > 100 && glass[0].sort().join() === glass[1].sort().join(), 'the windows are the same on both sides'); }
}
// Time of day and weather: every pair gives sensible colours, blending ends where it should, fog hides the land but not the lights
{
  const lum = (c) => c[0] * 0.3 + c[1] * 0.5 + c[2] * 0.2; for (const t of F.TIME_IDS) for (const w of F.SKY_IDS) { const L = F.lightOf(t, w), id = t + ' ' + w; for (const k of ['hz', 'zn', 'am', 'sl', 'gc', 'gw']) ok(L[k].every((v) => v >= 0 && v <= 1.05), id + ' ' + k); near(Math.hypot(...L.sun), 1, 1e-9, id + ' sun'); ok(L.sun[1] > 0.05, id + ': the sun is up'); within(L.fog, 200, 5200, id + ' sight'); ok(F.pack(L, 12).Q.length === 27 && L.Q.every(Number.isFinite), id + ' packed'); ok(lum(L.hz) >= lum(L.zn) * 0.95, id + ': not darker at the horizon'); }
  const a = F.lightOf('day', 'clear'), b = F.lightOf('night', 'fog'), e = F.blend(a, b, 1); near(e.fog, b.fog, 1e-6, 'fog after blending'); near(e.hz[0], b.hz[0], 1e-9, 'colour after blending'); within(F.blend(a, b, 0.5).fog, 1000, 1200, 'half way'); ok(lum(F.lightOf('dusk', 'clear').hz) < lum(a.hz) && lum(b.hz) < 0.3, 'it gets darker');
  ok(a.lamps === 0 && F.lightOf('day', 'fog').lamps > 0.5 && F.lightOf('dusk', 'clear').lamps === 1, 'lights are lit in the dark and in fog');
  const [S] = F.begin('bay', 'moderate'), V = Object.assign(F.between(S), { light: F.lightOf('day', 'rain'), t: 500 }), O = new Float32Array(F.DROPS * 2 * F.NF), eye = [0, 7, 20], n = F.rainMesh(V, eye, O, F.DROPS); ok(n === F.DROPS * 2 && O.every(Number.isFinite), 'drops'); let far = 0; for (let i = 0; i < n; i++) far = Math.max(far, Math.abs(O[i * F.NF] - eye[0]), Math.abs(O[i * F.NF + 2] - eye[2])); ok(far < 9, 'they fall round the eye');
}
// The land in blocks: no triangle is lost, and what is behind the eye is left out
{
  const W = F.worldMesh(); for (const k of ['land', 'built', 'trees']) { const m = F.blocked(W[k]); let sum = 0; for (const c of m.cells) sum += c.n; ok(sum * F.NF === W[k].length && m.a.length === W[k].length, k + ': all there'); near(m.a.reduce((x, v) => x + v, 0) / W[k].reduce((x, v) => x + v, 0), 1, 1e-4, k + ': the same'); ok(m.cells.length > 2 && m.cells.length < 300, k + ' blocks: ' + m.cells.length); for (const c of m.cells) for (let i = c.at; i < c.at + c.n; i += 97) ok(Math.hypot(...[0, 1, 2].map((q) => m.a[i * F.NF + q] - c.c[q])) <= c.r + 0.01, 'inside its ball'); }
  const f = [0, 0, -1]; ok(F.inView([0, 0, -500], 10, f, 0.6, 1e4) && !F.inView([0, 0, 500], 10, f, 0.6, 1e4) && F.inView([0, 0, 50], 60, f, 0.6, 1e4) && F.inView([400, 0, -500], 60, f, 0.6, 1e4) && !F.inView([0, 0, -5000], 10, f, 0.6, 600), 'what is in view');
}
// The sounds of the weather, the chain and the bell on the buoy
{
  const L = (t, w) => F.lightOf(t, w), [S, C] = F.begin('bay', 'moderate'); ok(F.hear(S, L('day', 'rain'), C).rain === 1 && F.hear(S, L('day', 'clear'), C).rain === 0, 'rain is heard'); ok(F.hear(S, L('day', 'clear'), C).gull === 1 && F.hear(S, L('night', 'clear'), C).gull === 0 && F.hear(S, L('day', 'rain'), C).gull === 0, 'gulls sleep at night');
  const b = F.BUOYS.find((q) => q.kind === 'safe'), at = (d) => F.hear({ ...S, p: [b.x + d, 0, b.z] }, L('day', 'fog'), C).bell; ok(at(10) > 0.9 && at(300) < at(100) && at(1000) === 0, 'the bell fades with the distance');
  const [Q, K] = F.begin('anchor', 'moderate'); ok(F.hear(Q, null, K).chain === 0, 'a chain at rest is silent'); K.chain = 50; ok(F.hear(Q, null, K).chain === 1, 'a running chain is not');
}
// The coaster: the same ship as in the resistance lesson, slow to answer, and her exercises say what was measured
{
  const { SB } = F, tonnes = SB.lwl * SB.beam * SB.draught * SB.cb * 1.025; within(tonnes, 4700, 4900, 'the text says about 4,800 tonnes');
  for (const [kn, kN] of [[10, 70.1], [11, 89.2], [12, 112.4], [13, 150], [14, 192.8]]) near(F.shipR(kn * KT) / 1000, kN, kN * 0.06, `resistance at ${kn} knots, as in the lesson, kN`);
  const ship = (o) => F.newState(flat(), { wind: CALM, ship: true, up: 0, ...o }), sc = (o) => crew({ sails: false, ...o });
  let last = 0; for (const e of [0.25, 0.5, 0.75, 1]) { const v = speed(run(ship({ u: 4 }), sc({ eng: e }), 500)); ok(v > last + 1.5, `faster at ${e}: ${v}`); last = v; } within(last, 12, 13, 'knots at full ahead');
  { const S = run(ship({}), sc({ eng: 0 }), 60); near(Math.hypot(S.u, S.v, S.r), 0, 1e-3, 'at rest without wind she stays at rest'); near(S.p[1], 0, 0.05, 'and on her marks'); }
  { const g = ship({ u: 10 * KT }); run(g, sc({ eng: 0 }), 180); ok(speed(g) > 3, 'three minutes after stopping the engine she still glides at ' + speed(g)); }
  // both ways round she turns alike, apart from the small push of the propeller
  { const a = run(ship({ u: 5, eng: 0.8 }), sc({ eng: 0.8, rud: 1 }), 120), b = run(ship({ u: 5, eng: 0.8 }), sc({ eng: 0.8, rud: -1 }), 120); ok(a.r > 0.01 && b.r < -0.01, 'the rudder turns her to its own side'); near(a.r, -b.r, 0.004, 'port and starboard'); }
  // the thruster: strong at rest, nearly nothing at speed, and to the side of the button
  { const turn = (u, thr) => { const S = ship({ u, eng: u ? 0.6 : 0 }); S.keepTo = null; run(S, sc({ eng: u ? 0.6 : 0, thr }), 20); return S.r; }; ok(turn(0, 1) > 0.004 && turn(0, -1) < -0.004, 'it pushes the bow both ways'); ok(Math.abs(turn(4, 1)) < 0.35 * turn(0, 1), 'and hardly works at 8 knots'); }
  // the numbers in the texts, against the usual range for a loaded coaster and the IMO limits (15 lengths to stop, 4.5 advance, 5 tactical diameter)
  const doIt = (id) => { const [S, C, X] = F.exBegin(id); for (let i = 0; i < 30 * 600 && !X.done; i++) { F.PILOT[id](X, S, C); for (let k = 0; k < 4; k++) F.step(S, C); F.exLook(X, S, C, 1 / 30); } return X.m; };
  { const m = doIt('stop'); within(m.b, 4, 15, 'ship lengths to stop'); near(m.a, m.b * SB.loa, 1, 'the same in metres'); within(m.d, 5, 40, 'her bow swings to starboard'); } { const m = doIt('round'); within(m.a / SB.loa, 2, 4.5, 'advance in lengths'); within(m.b / SB.loa, 2, 5, 'tactical diameter in lengths'); ok(m.w < m.v * 0.75, 'the turn takes speed'); } { const m = doIt('bow'); within(m.a, 20, 80, 'degrees a minute with the thruster'); ok(m.b > 6, 'over 6 knots'); }
  // she runs aground where the yacht still floats, and stops there
  { const S = F.begin('sea', 'calm')[0]; ok(F.ground(S.p[0], S.p[2]) < -SB.draught - 2, 'she starts in deep water'); let hit = false; const C = sc({ eng: 0.5 }); S.hdg = 0; S.keepTo = 0; for (let i = 0; i < 120 * 900 && !(hit = S.pen > 0); i++) F.step(S, C); if (hit) { ok(F.ground(S.p[0], S.p[2]) > -40, 'on the ground'); run(S, C, 60); ok(speed(S) < 1, 'and she stops there'); } }
  // what is drawn
  const m = F.shipMesh(), tris = m.length / F.NF / 3; ok(m.every(Number.isFinite) && tris > 5000 && tris <= 13500, 'coaster: ' + tris); let bad = 0; for (let i = 0; i < m.length; i += F.NF) if (Math.abs(Math.hypot(m[i + 3], m[i + 4], m[i + 5]) - 1) > 1e-3) bad++; ok(!bad, `coaster: ${bad} bad normals`);
  { const O = new Float32Array(F.MOVE), k = F.shipMoving({ spin: 1, rud: 0.5 }, O); ok(k > 300 && k * F.NF <= F.MOVE && O.every(Number.isFinite), 'propeller and rudder fit'); }
  { const [S] = F.begin('sea', 'moderate'), V = F.between(S), tr = []; for (let i = 80; i > 0; i--) tr.push([S.p[0] + i * 5, S.p[2], 1]); const O = new Float32Array(F.WAKE), k = F.wakeMesh(V, tr, O); ok(k * 6 <= F.WAKE && O.every(Number.isFinite), 'wake fits: ' + k * 6); }
  for (let z = -1; z <= 1; z += 2) { const h = F.shipHull(z); for (let i = 0; i <= 40; i++) { const v = (y) => Math.pow((5.5 + y) / 7, 0.8), p = h(i / 40, v(0)); // at the waterline
     ok(Math.abs(Math.abs(p[2]) - F.shipB(p[0])) < (p[0] > 42 ? 1.8 : 0.7), `the hull that is seen and the one that touches, at ${p[0]}: ${p[2]} and ${F.shipB(p[0])}`); } }
}
// The tug and the tanker: their size, their engines, and the numbers their exercises and texts give
{
  const ship = (id, o) => F.newState(flat(), { wind: CALM, ship: id, up: 0, ...o }), sc = (o) => crew({ sails: false, ...o });
  const doIt = (id) => { const [S, C, X] = F.exBegin(id); for (let i = 0; i < 30 * 900 && !X.done; i++) { F.PILOT[id](X, S, C); for (let k = 0; k < 4; k++) F.step(S, C); F.exLook(X, S, C, 1 / 30); } ok(X.done, id + ': "Show me" gets to the end'); ok(!S.pen && S.depth > F.fleet(S.ship).B.draught, id + ': and she stays afloat'); return [X.m, S]; };
  ok(F.fleet(true) === F.FLEET.coaster && F.SHIP_IDS.join() === 'coaster,tug,tanker', 'the fleet');
  for (const [id, lo, hi, top0, top1] of [['tug', 780, 820, 12.5, 13.5], ['tanker', 49000, 51500, 13.5, 15]]) {
    const Z = F.fleet(id), B = Z.B; within(B.lwl * B.beam * B.draught * B.cb * 1.025, lo, hi, id + ': tonnes'); within(speed(run(ship(id, { u: top0 * KT, eng: 1 }), sc({ eng: 1 }), 200)), top0, top1, id + ': knots at full ahead');
    { const S = run(ship(id, {}), sc({ eng: 0 }), 40); near(Math.hypot(S.u, S.v, S.r), 0, 1e-3, id + ': at rest she stays at rest'); near(S.p[1], 0, 0.05, id + ': on her marks'); }
    for (const h of [1, -1]) { const S = ship(id, { u: 8 * KT, eng: 0.6 }); S.keepTo = 0.6 * h; let far = 0; const C = sc({ eng: 0.6 }); for (let i = 0; i < 120 * (id === 'tug' ? 60 : 400); i++) { F.step(S, C); far = Math.max(far, S.hdg * h); } near(S.hdg, 0.6 * h, 0.03, id + ': the helmsman finds the course'); ok(far < 0.75, id + ': without swinging far past it, ' + far); }
    { const [S] = F.begin('sea', 'calm', null, id), H = Z.B.loa / 2; for (const a of [-1, 0, 1]) ok(F.ground(S.p[0] + Math.sin(S.hdg) * a * H, S.p[2] - Math.cos(S.hdg) * a * H) < -B.draught - 1, id + ' starts in deep water'); ok(S.ship === id, id + ' is the one that starts'); }
    const m = Z.mesh(), tris = m.length / F.NF / 3; ok(m.every(Number.isFinite) && tris > 5000 && tris <= 13500, id + ': ' + tris); let bad = 0; for (let i = 0; i < m.length; i += F.NF) if (Math.abs(Math.hypot(m[i + 3], m[i + 4], m[i + 5]) - 1) > 1e-3) bad++; ok(!bad, `${id}: ${bad} bad normals`);
    { const O = new Float32Array(F.MOVE), k = Z.moving({ spin: 1, rud: 0.5, thr: 0.5 }, O); ok(k > 300 && k * F.NF < F.MOVE && O.every(Number.isFinite), id + ': the moving parts fit'); }
    { const [S] = F.begin('sea', 'moderate', null, id), V = F.between(S), tr = []; for (let i = 130; i > 0; i--) tr.push([S.p[0] + i * 5 * Z.k, S.p[2], 1]); const O = new Float32Array(F.WAKE), k = F.wakeMesh(V, tr, O); ok(k > 100 && k * 6 <= F.WAKE && O.every(Number.isFinite), id + ': wake fits: ' + k * 6); }
    // the hull that is seen, cut at the waterline, against the one that touches
    let cut = 0; for (let i = 0; i < m.length; i += 3 * F.NF) { if (m[i + 9] !== 1) continue; const P = [0, 1, 2].map((k) => m.slice(i + k * F.NF, i + k * F.NF + 3)); for (let k = 0; k < 3; k++) { const a = P[k], b = P[(k + 1) % 3]; if ((a[1] < 0) === (b[1] < 0)) continue; const f = a[1] / (a[1] - b[1]), x = a[0] + (b[0] - a[0]) * f, z = Math.abs(a[2] + (b[2] - a[2]) * f); if (Math.abs(x) < 0.45 * B.loa && z > 0.3 * B.beam) { cut++; ok(Math.abs(z - Z.half(x)) < 0.05 * B.beam, `${id}: seen and touched at ${x}: ${z} and ${Z.half(x)}`); } } } ok(cut > 20, id + ': the waterline was found: ' + cut);
  }
  // a tug steers going astern too, and turns on the spot both ways
  { const go = (e, u) => run(ship('tug', { u, eng: e }), sc({ eng: e, rud: 1 }), 6); ok(Math.abs(go(0.6, 3).r) > 0.05 && Math.abs(go(-0.6, -2).r) > 0.05, 'ahead and astern'); const a = run(ship('tug', {}), sc({ thr: 1 }), 15), b = run(ship('tug', {}), sc({ thr: -1 }), 15); ok(a.r > 0.1 && b.r < -0.1, 'round on the spot'); near(a.r, -b.r, 0.01, 'alike both ways'); near(a.rud, 0, 0.01, 'and the helmsman does not steer against it'); }
  { const S = ship('tanker', {}); S.keepTo = null; run(S, sc({ thr: 1 }), 20); near(S.r, 0, 1e-4, 'the tanker has no bow thruster'); }
  { const [m] = doIt('spin'); within(m.a, 15, 60, 'seconds to turn round'); ok(m.b < 5, 'nearly on the spot: ' + m.b); within(m.d, 0.7, 2, 'lengths to stop: "about her own length"'); near(m.c, m.d * F.FLEET.tug.B.loa, 0.5, 'the same in metres'); }
  { const [m, S] = doIt('arrive'); ok(Math.hypot(S.p[0] + 700, S.p[2]) < 160, 'she lies at the marker'); within(m.c, 4, 15, 'minutes'); within(m.v, 8, 11, 'knots'); }
  { const S = ship('tanker', { u: 10 * KT, eng: 0.7 }); S.keepTo = null; const C = sc({ eng: -1, hold: false }); for (let i = 0; i < 120 * 900 && S.u > 0.1; i++) F.step(S, C); within(Math.hypot(S.p[0], S.p[2]), 900, 1100, 'the text says about 1,000 m to stop from 10 knots'); }
  within(F.FLEET.tanker.P.m / F.FLEET.coaster.P.m, 9, 12, 'about ten times as heavy'); within(F.FLEET.tanker.P.thrust / F.FLEET.coaster.P.thrust, 4.5, 5.5, 'about five times the push');
}
// Every lesson that offers exercises, and every exercise it offers, exists
{ const T = PAGE.match(/const TRY_SAIL = (\{.*?\});/)[1]; for (const [l, ids] of Object.entries(eval('(' + T + ')'))) { ok(new RegExp('LESSON_N = \\{[^}]*\\b' + l + ': \\d').test(PAGE), l + ' exists'); for (const id of ids) ok(id === 'dive' || SAIL.exIds().includes(id) || PAGE.match(/DX = \(\) => \((\{.*?\})\)/)[1].includes(id + ': '), id + ' exists'); } }
// Automatic quality: steps down when slow, climbs back at a steady 16.7 ms, and undoes steps that bring nothing
{
  const go = (A, ft, secs) => { for (let i = 0; i < secs * 60; i++) { A.ft = typeof ft === 'function' ? ft(A) : ft; SAIL.autoQ(A, 1 / 60); } return A; };
  const A = go({ lvl: 2, low: 1 }, (a) => 0.034 * 0.84 ** (a.r || 0), 20), low = A.r; within(low, 3, 6, 'rung after slow frames'); go(A, 0.0167, 60); ok(A.r < low, 'it climbs back at 60 Hz');
  near(go({ lvl: 2, low: 1 }, 0.0333, 60).r, 0, 0, 'a screen held at 30 Hz keeps the best picture');
}
// the map waits until the start box has closed
if (!(src.indexOf('.full.greet .map{display:none}') > src.indexOf('.full .map{display:block}') && src.includes("classList.toggle('greet', on)") && fs.readFileSync(new URL('../../game/sail.js', import.meta.url), 'utf8').includes('.full.greet .map{display:none}'))) throw new Error('the map must be hidden while the start box is open'); n++;
console.log(n + ' checks passed');
