// Set sail!: a 3D sailing game. Plain WebGL, no library. Published as game/sail.js by sail.py; edit this file, not that one.
// Sessions 1 to 10 of docs/PLAN_SET_SAIL.md: the sea, the yacht, the physics of sailing, the bay, the instruments and controls, the exercises, the anchor, other boats, the weather, the time of day, the coaster, and the tug and the tanker.
// The physics is simplified but true to the lessons; its numbers are those of a typical cruising yacht, not of a real one.
//
// World: x east, y up, z south, in metres. Boat: x forward, y up, z to starboard, with the origin amidships on the waterline.
// Everything is sent to the graphics card relative to the boat, so positions stay small and exact on phones.
const SAIL = ((t) => {
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2, RAD = Math.PI / 180, G = 9.81, KT = 1852 / 3600;
  const turn = (a) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; }; // an angle between -180° and 180°

  // ---------------- the sea
  // The sum of a few sine waves, each running at its real deep-water speed c = √(g λ / 2π) ≈ 1.25 √λ. The first NV shape the
  // surface and lift the boat; the rest are ripples too small to lift anything, which only catch the light.
  // [wavelength m, height from the middle to the crest m, direction off the wind °, start of the phase]
  const NV = 6, WAVES = [[24, 0.07, 6, 0.3], [16.3, 0.09, -14, 2.1], [11, 0.07, 22, 4.4], [7.1, 0.05, -31, 1.2], [4.7, 0.034, 38, 5.3], [3.1, 0.02, -9, 3.7],
    [1.9, 0.017, 27, 0.9], [1.27, 0.012, -42, 2.8], [0.83, 0.0085, 12, 4.9], [0.57, 0.0058, 61, 1.7], [0.41, 0.004, -67, 3.1]]
    .map(([L, a, d, ph]) => ({ L, a, d: d * RAD, ph, k: TAU / L, w: Math.sqrt(G * TAU / L) }));
  const SEAS = { calm: 0.3, moderate: 1, fresh: 2 }, SEA_IDS = Object.keys(SEAS);
  // wind from `from` (radians, clockwise from north): the waves run the other way
  const mkSea = (id, from, lee) => ({ id, lee: !!lee, amp: SEAS[id], from, W: WAVES.map((o) => { const b = from + Math.PI + o.d; return { kx: Math.sin(b) * o.k, kz: -Math.cos(b) * o.k, a: o.a, w: o.w, ph: o.ph, L: o.L }; }) });
  // The phase of each wave at a point, brought back to one turn. The shader adds only the small distance from there.
  const phase = (o, x, z, time) => { const p = (o.kx * x + o.kz * z - o.w * time + o.ph) % TAU; return p < 0 ? p + TAU : p; };
  // Far from the boat the grid is too coarse for the short waves, so they fade out there. Anything that floats far off uses
  // the same fade (dist: metres from the boat), to sit on the water that is seen.
  const fadeFrom = (L) => L * 5, fadeTo = (L) => L * 10;
  const sstep = (a, b, x) => { const k = clamp((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
  function height(sea, x, z, time, dist) { let h = 0; for (let i = 0; i < NV; i++) { const o = sea.W[i]; h += o.a * (dist ? 1 - sstep(fadeFrom(o.L), fadeTo(o.L), dist) : 1) * Math.sin(phase(o, x, z, time)); } return h * sea.amp * (sea.lee ? shelter(x, z) : 1); }

  // ---------------- the bay: about 3 km across, open to the sea in the west, with the harbour on its east side
  // One function gives the height of the ground above the water everywhere (below zero: the depth), for the picture, the
  // colour of the water and the boat alike, so a shoal that is seen is the shoal that is felt.
  const HB = { x0: 1165, x1: 1400, z0: -314, z1: -86, gate: [-225, -160], deep: 4.5, quay: 2 }; // the basin, its entrance in the west mole
  const ISLE = [-520, 640], SHOAL = [-330, -640], LIGHTHOUSE = [-905, -1325], SPAN = 3000;
  function shelter(x, z) { const q = Math.max(Math.abs(x - (HB.x0 + HB.x1) / 2) - (HB.x1 - HB.x0) / 2, Math.abs(z - (HB.z0 + HB.z1) / 2) - (HB.z1 - HB.z0) / 2); return 0.12 + 0.88 * sstep(-12, 25, q); }
  // metres inland from the shore (below zero: off it)
  function inland(x, z) {
    const a = Math.atan2(z, x), d = Math.hypot(x, z) - (1480 + 120 * Math.sin(3 * a + 1.1) + 70 * Math.sin(5 * a + 2.4) + 35 * Math.sin(9 * a + 0.7) + 5000 * sstep(2.3, 2.8, Math.abs(a)));
    return d + (x - HB.x1 - d) * (1 - sstep(280, 650, Math.hypot(x - HB.x1, z + 200)));
  }
  function ground(x, z) {
    const d = inland(x, z), hill = 46 + 24 * Math.sin(x * 0.0031 + 1) * Math.sin(z * 0.0027 + 0.5) + 11 * Math.sin(x * 0.0083 + z * 0.006) + 5 * Math.sin(x * 0.021 - z * 0.017);
    let g = d < 0 ? -16 * (1 - Math.exp(d / 230)) : 1.8 * (1 - Math.exp(-d / 14)) + hill * sstep(18, 620, d);
    g = Math.max(g, 30 * Math.exp(-(((x - ISLE[0]) ** 2 + (z - ISLE[1]) ** 2) / 12100)) - 16, 14.6 * Math.exp(-(((x - SHOAL[0]) ** 2 + (z - SHOAL[1]) ** 2) / 4900)) - 16);
    g = Math.max(g, -16 + 8.6 * (1 - sstep(75, 190, Math.hypot(x + 350, z - 622)))); // the anchorage: a flat bottom behind the islet
    const k = sstep(2450, 2900, Math.max(Math.abs(x), Math.abs(z))); g = g * (1 - k) - 16 * k; // the hills end in the sea all round, behind what can be seen from the bay
    if (z > HB.z0 && z < HB.z1) { if (x > HB.x0 && x < HB.x1) return Math.min(g, -HB.deep); if (x >= HB.x1 && x < HB.x1 + 120) return Math.max(g, HB.quay); }
    return g;
  }
  // Buoys by the IALA system, region A (Europe, Africa, most of Asia): coming in from the sea, red cans to port and green cones to starboard. Coming in here means heading east, so red lies to the north.
  const BUOYS = [...[1085, 900, 700].flatMap((x) => [['port', x, -230], ['stbd', x, -155]]), ['safe', 380, -192], ['danger', SHOAL[0], SHOAL[1]], ['special', -800, 290]].map(([kind, x, z]) => ({ kind, x, z }));
  const PONTOONS = [[1322, 1400, -150], [1322, 1400, -240]], MOORED = []; // [from x, to x, z], 3 m wide
  for (const [z, side, list] of [[-150, 1, [0, 1, 3, 4, 5, 7, 8]], [-240, -1, [0, 2, 3, 4, 6, 7]], [-240, 1, [1, 2, 4, 5, 6, 8]]]) for (const i of list) { const k = 0.66 + 0.1 * ((i * 7 + (z < -200 ? 3 : 0) + side + 5) % 3); MOORED.push({ x: 1333 + i * 7, z: z + side * (2 + 7.5 * k), k, hdg: ((i + (side > 0 ? 1 : 0)) % 3 ? 0 : Math.PI), c: (i * 5 + (z < -200 ? 2 : 0) + side) % 4 }); }
  const BERTH = { x: 1352, z: -150 - 1.5 - 2.2 - 0.25, hdg: -Math.PI / 2 };
  // What stops the hull: boxes [x0, x1, z0, z1], and round buoys
  const WALLS = [[HB.x1 - 0.8, HB.x1 + 60, HB.z0 - 10, HB.z1 + 10], [HB.x0 - 7, HB.x1, HB.z1 - 3, HB.z1 + 12], [HB.x0 - 7, HB.x1, HB.z0 - 12, HB.z0 + 3], [HB.x0 - 7, HB.x0 + 7, HB.gate[1], HB.z1], [HB.x0 - 7, HB.x0 + 7, HB.z0, HB.gate[0]],
    ...PONTOONS.map(([a, b, z]) => [a, b, z - 1.5, z + 1.5]), ...MOORED.map((m) => [m.x - 2.1 * m.k, m.x + 2.1 * m.k, m.z - 7.4 * m.k, m.z + 7.4 * m.k])];
  const HULL = []; for (let i = 0; i <= 14; i++) { const x = -7.4 + i * 14.8 / 14, b = 2.2 * (x < -0.8 ? 0.76 + 0.24 * Math.sin((x + 7.5) / 6.75 * Math.PI / 2) : Math.pow(Math.max(0, Math.cos((x + 0.75) / 8.25 * Math.PI / 2)), 0.8)); HULL.push([x, b], [x, -b]); }
  // What of a vessel can touch something: her outline, how far it reaches, half her width at x, [x, draught] along the keel, her weight against a push, and how hard the ground stops her
  const touching = (ship) => (ship ? fleet(ship).touch : { hull: HULL, far: 9, half: halfB, bow: 7, keel: [[0.2, B.draught], [-5.9, 1.7], [6, 0.6]], my: P.my, iz: P.iz, brake: 0.5 });
  // The hull against walls and buoys, and the keel against the ground. Both only take speed away or turn it aside.
  function touch(S, dt) {
    const sh = Math.sin(S.hdg), ch = Math.cos(S.hdg), Z = touching(S.ship); S.hitT = Math.max(0, S.hitT - dt);
    const push = (px, pz, nx, nz, pen) => { // n: out of the wall; px, pz: the place of contact, from the boat's middle
      const n = [nx * sh - nz * ch, nx * ch + nz * sh], q = [px * sh - pz * ch, px * ch + pz * sh], arm = q[0] * n[1] - q[1] * n[0], vn = (S.u - S.r * q[1]) * n[0] + (S.v + S.r * q[0]) * n[1];
      if (vn < 0) { const j = -1.15 * vn / (1 / Z.my + arm * arm / Z.iz); S.u += j * n[0] / Z.my; S.v += j * n[1] / Z.my; S.r += j * arm / Z.iz; S.u *= 0.995; if (vn < -0.25) { S.hitT = 5; S.hitV = Math.max(S.hitV, -vn); } }
      S.p = [S.p[0] + nx * pen, S.p[1], S.p[2] + nz * pen];
    };
    if (S.p[0] > HB.x0 - 21 - Z.far && S.p[2] > HB.z0 - 31 - Z.far && S.p[2] < HB.z1 + 31 + Z.far) for (const [x0, x1, z0, z1] of WALLS) {
      if (S.p[0] < x0 - Z.far || S.p[0] > x1 + Z.far || S.p[2] < z0 - Z.far || S.p[2] > z1 + Z.far) continue; let best = null;
      for (const [a, b] of Z.hull) { const px = a * sh + b * ch, pz = -a * ch + b * sh, x = S.p[0] + px, z = S.p[2] + pz; if (x <= x0 || x >= x1 || z <= z0 || z >= z1) continue; const e = [x - x0, x1 - x, z - z0, z1 - z], i = e.indexOf(Math.min(...e)); if (!best || e[i] > best[4]) best = [px, pz, [-1, 1, 0, 0][i], [0, 0, -1, 1][i], e[i]]; }
      if (best) push(...best);
    }
    for (const b of BUOYS) { const dx = S.p[0] - b.x, dz = S.p[2] - b.z; if (dx * dx + dz * dz > Z.far * Z.far) continue; const a = clamp(-dx * sh + dz * ch, -Z.bow, Z.bow), px = a * sh, pz = -a * ch, ex = S.p[0] + px - b.x, ez = S.p[2] + pz - b.z, d = Math.hypot(ex, ez) || 1, R = 0.8 + Z.half(a); if (d < R) { if (S.ship) { S.hitT = 5; S.hitV = Math.max(S.hitV, 0.9); continue; } push(px - ex / d * halfB(a), pz - ez / d * halfB(a), ex / d, ez / d, (R - d) * 0.5); S.hitV = Math.min(S.hitV, 0.9); } }
    S.depth = -ground(S.p[0], S.p[2]); let pen = 0; for (const [x, dr] of Z.keel) pen = Math.max(pen, dr * Math.max(0.5, Math.cos(S.heel)) + ground(S.p[0] + x * sh, S.p[2] - x * ch) - Math.min(0.1, S.p[1]));
    S.pen = pen; if (pen > 0) {
      const vx = sh * S.u + ch * S.v, vz = -ch * S.u + sh * S.v, up = ground(S.p[0] + vx * 0.5, S.p[2] + vz * 0.5) - ground(S.p[0] - vx * 0.5, S.p[2] - vz * 0.5) > 0, V = Math.hypot(S.u, S.v), hold = Math.min(1, pen / 0.25) * Z.brake * G * (up ? 1 : 0.004) * dt, k = V > hold ? 1 - hold / V : 0; // hard on going up, easy to slide back
      S.u *= k; S.v *= k; S.r *= 1 - Math.min(1, pen / 0.25) * dt * 3; if (V < 0.35) S.ground = 3;
    }
    S.ground = Math.max(0, S.ground - dt);
  }

  // ---------------- the boat
  const B = { loa: 15, lwl: 13, beam: 4.4, draught: 2.3, m: 14000, gm: 1.3, main: 52, genoa: 58 };
  // Points of the waterplane where the sea is felt, with their weights: the middle of the boat counts most.
  const FEEL = [-5.4, -3.6, -1.8, 0, 1.8, 3.6, 5.2].flatMap((x) => [-1.2, 0, 1.2].map((z) => ({ x, z, w: (1 - (x / 7) * (x / 7)) * (z ? 0.8 : 1) })));
  const feels = (P) => { const SW = P.reduce((s, f) => s + f.w, 0), SX = P.reduce((s, f) => s + f.w * f.x, 0) / SW; return { P, SW, SX, SXX: P.reduce((s, f) => s + f.w * (f.x - SX) * (f.x - SX), 0), SZZ: P.reduce((s, f) => s + f.w * f.z * f.z, 0) }; };
  const FEELS = feels(FEEL);
  // The flat plane that lies best on the water under the hull: its height, and its slope along and across the boat.
  function under(sea, S, time) {
    const { P, SW, SX, SXX, SZZ } = S.ship ? fleet(S.ship).feel : FEELS, sh = Math.sin(S.hdg), ch = Math.cos(S.hdg); let a = 0, b = 0, c = 0;
    for (const f of P) { const h = height(sea, S.p[0] + f.x * sh + f.z * ch, S.p[2] - f.x * ch + f.z * sh, time); a += f.w * h; b += f.w * (f.x - SX) * h; c += f.w * f.z * h; }
    b /= SXX; return { h: a / SW - b * SX, al: b, ac: c / SZZ };
  }
  const STEP = 1 / 120;
  // Own frequency (rad/s) and damping of the three motions: heave, pitch, heel. For heel, ω² = g · GM / k², k ≈ 0.4 × beam.
  const M = { heave: [2.6, 0.45], pitch: [2.9, 0.4], heel: [Math.sqrt(G * B.gm) / (0.4 * B.beam), 0.16] };
  function newState(sea, o) {
    const S = Object.assign({ t: 0, acc: 0, p: [0, 0, 0], hdg: 340 * RAD, pitch: 0, heel: 0, u: 0, v: 0, r: 0, vy: 0, vp: 0, vh: 0, sea: sea || mkSea('moderate', 250 * RAD),
      wind: null, up: 1, reef: 0, eng: 0, rud: 0, sm: 0.5, sj: 0.5, boom: 0, jib: 0, vb: 0, vj: 0, flapM: 0, flapJ: 0, bM: 0, bJ: 0, keepTo: null, helm: 0, awaS: null, bang: 0, spin: 0, air: [0, 0], fs: [0, 0, 0], land: false, moored: false, depth: 99, pen: 0, ground: 0, hitT: 0, hitV: 0, an: null, others: [], night: 0, ship: false, thr: 0 }, o);
    if (!S.wind) S.wind = { v: 12 * KT, from: S.sea.from, gust: 0.12, shift: 3 * RAD };
    const w = under(S.sea, S, 0); S.p[1] = w.h; S.pitch = Math.atan(w.al); S.heel = -Math.atan(w.ac); S.w0 = w; keep(S); return S;
  }
  const keep = (S) => { S.o = { p: S.p, hdg: S.hdg, pitch: S.pitch, heel: S.heel, t: S.t, boom: S.boom, jib: S.jib, rud: S.rud, flapM: S.flapM, flapJ: S.flapJ, bM: S.bM, bJ: S.bJ, air: S.air }; };

  // ---------------- the wind
  // It comes from S.wind.from (radians, clockwise from north) at S.wind.v m/s, shifts slowly by a few degrees, and has soft
  // gusts: wide patches that drift downwind. gust is their strength: 0.15 means 15% more wind in the middle of a patch.
  const GUSTS = [[0.021, 0.9, 0], [0.034, -0.7, 2.1], [0.013, 0.2, 4.4]]; // [waves per metre × 2π, direction off the wind, phase]
  function gustAt(W, x, z, time) {
    let g = 0; for (const [k, d, ph] of GUSTS) { const b = W.from + Math.PI + d; g += Math.sin((Math.sin(b) * x - Math.cos(b) * z) * k - W.v * 0.8 * k * Math.cos(d) * time + ph); }
    return sstep(0.6, 2.2, g);
  }
  // the same patches for the water's shader: each wave's direction and size, its phase at the boat, and how clearly the patches show
  const gustWaves = (W, p, time) => GUSTS.flatMap(([k, d, ph]) => { const b = W.from + Math.PI + d, x = Math.sin(b) * k, z = -Math.cos(b) * k; return [x, z, (x * p[0] + z * p[2] - W.v * 0.8 * k * Math.cos(d) * time + ph) % TAU, Math.min(1, (W.gust || 0) * 5)]; });
  function windAt(S) {
    const W = S.wind, b = W.from + (W.shift || 0) * (Math.sin(S.t / 47) + 0.6 * Math.sin(S.t / 19 + 1)), v = W.v * (1 + (W.gust ? W.gust * gustAt(W, S.p[0], S.p[2], S.t) : 0));
    return { v, from: b, x: -Math.sin(b) * v, z: Math.cos(b) * v }; // x, z: the way the air moves, in the world
  }

  // ---------------- the forces, in newtons. x forward, y to starboard, turning clockwise, heel to starboard positive.
  const AIR = 1.22, SEAW = 1025, DEG = Math.PI / 180;
  const P = {
    mx: 1.05 * B.m, my: 1.8 * B.m, iz: 300e3, // masses and yaw inertia with the water that moves along
    ceM: [-1.2, 8.2], ceJ: [2.9, 7.4], clr: -1.1, // middle of effort of main and genoa [forward, above the water], and of the keel
    keel: { a: 3.4, x: 0.35, k: 4.2, st: 15 * DEG }, rud: { a: 0.85, x: -6, k: 4, st: 22 * DEG, max: 30 * DEG },
    wet: 47, cf: 0.0031, thrust: 6900, astern: 2400, u0: 6.8, prop: 0.16, yaw: 22000, wash: 0.15, boomIn: 11 * DEG, boomOut: 82 * DEG, jibIn: 16 * DEG, jibOut: 78 * DEG, wind: [11, 22], // wind: drag area of hull, mast and rigging, ahead and from the side, m²
  };
  // A sail's lift and drag for the angle between the sail and the wind. Under about 5° it flaps and gives almost nothing;
  // the lift is greatest near 20°, then the flow lets go and drag takes over.
  function sailCoef(a) {
    const A = Math.abs(a), d = A / DEG, sg = a < 0 ? -1 : 1; let cl;
    if (d <= 20) cl = 1.45 * sstep(1, 21, d) ** 0.8; else if (d <= 90) cl = 1.45 * (1 - 0.35 * sstep(20, 45, d)) * Math.cos((d - 20) / 70 * Math.PI / 2); else cl = -0.6 * Math.sin(2 * (A - Math.PI / 2));
    const flap = 1 - sstep(4, 11, d < 90 ? d : 180 - d); cl *= 1 - 0.6 * flap;
    return { cl: cl * sg, cd: 0.03 + 0.055 * cl * cl + 1.6 * Math.sin(A) ** 2 * sstep(18, 50, d < 90 ? d : 180 - d) + 0.11 * flap, flap };
  }
  // Keel and rudder are wings too: lift grows with the angle until it stalls, then fades.
  const foil = (a, k, st) => { const A = Math.abs(a); return Math.sign(a) * k * (A < st ? A : Math.max(st * (1 - 0.6 * (A - st) / (Math.PI / 2 - st)), 0)); };
  const GZ = (h) => B.gm * Math.sin(h) * (1 - Math.min(1.4, (Math.abs(h) / 2.18) ** 2.5)); // the righting lever, gone at about 125°
  // the part of each sail that is up: hoisted 0..1, and less after a first and a second reef (the genoa is rolled in)
  const REEF = [[1, 1], [0.76, 0.66], [0.55, 0.36]];
  const areas = (S) => { const i = Math.floor(clamp(S.reef, 0, 2)), f = S.reef - i, at = (k) => REEF[i][k] + (f ? (REEF[i + 1][k] - REEF[i][k]) * f : 0); return [B.main * at(0) * S.up, B.genoa * at(1) * S.up]; };
  // the wind felt on board, in the boat's axes: the true wind less her own movement. awa: where it comes from, starboard positive.
  function apparent(S, high) {
    const w = windAt(S), sh = Math.sin(S.hdg), ch = Math.cos(S.hdg), tx = w.x * sh - w.z * ch, ty = w.x * ch + w.z * sh;
    const x = tx - S.u, y = (ty - S.v - S.vh * (high || 0)) * Math.cos(S.heel);
    return { x, y, v: Math.hypot(x, y), awa: Math.atan2(-y, -x), tws: w.v, twa: Math.atan2(-ty, -tx), tx, ty };
  }
  function sailForce(S, area, ang, A, shade) {
    if (area < 0.1 || A.v < 0.01) return { x: 0, y: 0, a: 0, flap: 0 };
    const wx = A.x / A.v, wy = A.y / A.v, cx = -Math.cos(ang), cy = Math.sin(ang), a = Math.atan2(cx * wy - cy * wx, cx * wx + cy * wy), c = sailCoef(a), q = 0.5 * AIR * A.v * A.v * area * shade;
    return { x: q * (c.cl * -wy + c.cd * wx), y: q * (c.cl * wx + c.cd * wy), a, flap: c.flap };
  }
  function forces(S) {
    const [aM, aJ] = areas(S), AM = apparent(S, P.ceM[1]), AJ = apparent(S, P.ceJ[1]), aft = Math.abs(AJ.awa) / DEG;
    const FM = sailForce(S, aM, S.boom, AM, 1), FJ = sailForce(S, aJ, S.jib, AJ, 1 - 0.3 * sstep(125, 165, aft)); // the main takes wind from the genoa when running
    // wind on the hull, the mast and the rigging
    const q = 0.5 * AIR * AM.v, WX = q * AM.x * P.wind[0], WY = q * AM.y * P.wind[1];
    const V = Math.hypot(S.u, S.v), lee = Math.atan2(S.v, Math.abs(S.u)), qw = 0.5 * SEAW * V * V, up = Math.cos(S.heel);
    // the keel: a side force square to the water's flow, and the drag that comes with it
    const L = -qw * P.keel.a * foil(lee, P.keel.k, P.keel.st), Di = V > 0.05 ? L * L / (Math.PI * qw * 5.2) : 0, ux = V > 1e-6 ? S.u / V : 0, uy = V > 1e-6 ? S.v / V : 0;
    const KX = L * -uy * (S.u < 0 ? -1 : 1) - Di * ux, KY = (L * Math.abs(ux) - Di * uy) * up;
    // the hull going sideways or round: five strips along it, each with the drag of its own sideways speed
    let HY = 0, HN = 0; for (const [x, a] of [[-5, 1.0], [-2.6, 1.7], [0, 3.8], [2.6, 1.6], [5, 0.8]]) { const w = S.v + S.r * x, f = -0.5 * SEAW * 0.85 * a * w * Math.abs(w); HY += f; HN += f * x; }
    // the way through the water: friction, and the wave the hull makes, which climbs steeply near the hull speed
    const au = Math.abs(S.u), Fn = au / Math.sqrt(G * B.lwl), e = 20 * (Fn - 0.4), wave = B.m * G * 0.03 * (e < 0.8 ? Math.exp(e) : Math.exp(0.8) * (1 + (e - 0.8))) * sstep(0.12, 0.3, Fn) * (S.u < 0 ? 2.5 : 1);
    const heelDrag = 1 + 0.5 * Math.sin(S.heel) ** 2, RX = -Math.sign(S.u) * (0.5 * SEAW * S.u * S.u * P.wet * P.cf * heelDrag + wave) - 110 * S.u;
    // the engine, and the rudder in the water that passes it, which the propeller speeds up when she motors ahead
    const T = S.eng >= 0 ? S.eng * P.thrust * Math.max(0, 1 - S.u / P.u0) : S.eng * P.astern * Math.max(0, 1 + S.u / 4);
    const wash = T > 0 && S.u > -0.5 ? Math.sqrt(S.u * Math.abs(S.u) + P.wash * T / (SEAW * P.prop) > 0 ? S.u * Math.abs(S.u) + P.wash * T / (SEAW * P.prop) : 0) : S.u;
    const vr = S.v + S.r * P.rud.x, sd = Math.sin(S.rud), cd = Math.cos(S.rud), vn = wash * sd + vr * cd, vt = wash * cd - vr * sd, qr = 0.5 * SEAW * (vn * vn + vt * vt) * P.rud.a * (1 - 0.45 * Math.sin(S.heel) ** 2);
    const ar = Math.atan2(vn, Math.abs(vt)), N = -qr * foil(ar, P.rud.k, P.rud.st), RY = N * cd, RDX = -Math.abs(N * Math.sin(ar)) * Math.sign(wash || 1) * 0.9;
    const X = FM.x + FJ.x + WX + KX + RX + T + RDX, Y = (FM.y + FJ.y) * up + WY + KY + HY + RY;
    // heeled, the sails pull from out over the lee side, and that turns the bow towards the wind: weather helm
    const out = (h) => h * Math.sin(S.heel), M = P.ceM[0] * FM.y * up + P.ceJ[0] * FJ.y * up - out(P.ceM[1]) * FM.x - out(P.ceJ[1]) * FJ.x + P.keel.x * KY + HN + P.rud.x * RY + WY * 1.5 - P.yaw * au * S.r - 5000 * S.r; // the wind on the high bow pushes it away
    const heelM = FM.y * (P.ceM[1] - P.clr) + FJ.y * (P.ceJ[1] - P.clr) + WY * 4;
    return { X, Y, N: M, heelM, FM, FJ, AM, T, R: RX, KY, lee: S.u > 0.2 ? Math.atan2(S.v, S.u) : 0 };
  }
  // How far the sail swings: the wind lays it downwind, as far as its sheet lets it go. Wind from behind holds it out on its
  // own side, until the wind has come well over to that side; then it slams across: a gybe.
  function swingSail(S, k, vk, A, lim, dt) {
    const b = S[k], free = Math.atan2(A.y, -A.x); let d = turn(free - b);
    if (Math.abs(free) > Math.PI / 2 && Math.sign(free) !== Math.sign(b)) { const lee = Math.PI - Math.abs(free); d = lee > 22 * DEG * Math.abs(b) / P.boomOut ? Math.sign(free) : Math.sign(b); }
    S[vk] += (A.v * A.v * 0.09 * Math.sin(clamp(d, -Math.PI / 2, Math.PI / 2)) - S[vk] * (0.6 + A.v * 0.09)) * dt;
    let n = b + S[vk] * dt; if (Math.abs(n) > lim) { // the sheet comes tight; hauling it in pulls the sail along
      const to = Math.sign(n) * lim; if (Math.abs(b) <= lim + 1e-9) { if (k === 'boom' && Math.abs(S[vk]) > 0.6) S.bang = Math.max(S.bang, Math.abs(S[vk])); } n = to; if (S[vk] * Math.sign(n) > 0) S[vk] = 0; }
    S[k] = n;
  }
  const limM = (S) => P.boomIn + (P.boomOut - P.boomIn) * S.sm, limJ = (S) => P.jibIn + (P.jibOut - P.jibIn) * S.sj;

  // C, what the crew does: rud -1..1 (wheel to starboard positive), sheet -1..1 (in negative, out positive), eng -1..1,
  // sails up (true or false), reef 0..2, help (the crew trims the sheets), hold (she keeps her heading when the wheel is let go).
  // The anchor. S.an: where it lies, how much chain is out, and how fast it drags (v). The more chain lies on the ground, the
  // flatter it pulls and the better the anchor holds: hardly at twice the depth, well at five times. Gives [X, Y, N] on the boat.
  const CHAIN = 60, BOW = 6.6, scope = (S) => (S.an ? S.an.out / S.an.h : 0);
  function ground_(S, C, dt) {
    const sh = Math.sin(S.hdg), ch = Math.cos(S.hdg), bx = S.p[0] + BOW * sh, bz = S.p[2] - BOW * ch;
    if (!S.an) { if (Math.hypot(S.u, S.v) > 1.3) { C.anchor = false; return null; } S.an = { x: bx, z: bz, out: 0, h: Math.max(1, -ground(bx, bz)) + 1.2, v: 0 }; S.keepTo = null; }
    const a = S.an, to = C.anchor ? clamp(C.chain, 0, CHAIN) : 0; a.out += clamp(to - a.out, -0.7 * dt, 1.2 * dt); a.h = Math.max(1, -ground(a.x, a.z)) + 1.2;
    const dx = a.x - bx, dz = a.z - bz, d = Math.hypot(dx, dz) || 1e-6; if (!C.anchor && a.out < a.h + 0.3 && d < a.h + 2) { S.an = null; return null; } // up and down, and off the ground
    if (a.out < a.h) { if (C.anchor) { a.x += dx / d * -Math.min(d, dt); a.z += dz / d * -Math.min(d, dt); } if (C.anchor || d < 1) return null; } // it has not reached the ground yet
    const R = Math.max(1.5, Math.sqrt(Math.max(0, a.out * a.out - a.h * a.h))), x = d / R, hold = 400 + 5600 * clamp((a.out / a.h - 2) / 3, 0, 1) ** 1.5; let f = x < 0.75 ? 0 : 5000 * ((x - 0.75) / 0.25) ** 2; f = Math.min(f, 14000);
    const ux = dx / d, uz = dz / d, vx = sh * S.u + ch * (S.v + S.r * BOW), vz = -ch * S.u + sh * (S.v + S.r * BOW), away = -(vx * ux + vz * uz); if (f > 0) f = Math.max(0, f + 900 * away);
    let drag = 0; if (f > hold) { drag = Math.min(1.5, (f - hold) / 2500); f = hold; a.x -= ux * drag * dt; a.z -= uz * drag * dt; } a.v += (drag - a.v) * dt * 2;
    const X = f * (ux * sh - uz * ch), Y = f * (ux * ch + uz * sh); return [X, Y, Y * BOW];
  }
  // The lines: made fast when she lies still beside the free side of the first pontoon, let go when asked. True when it worked.
  const atPontoon = (S) => Math.abs(S.p[0] - BERTH.x) < 24 && S.p[2] < BERTH.z + 0.6 && S.p[2] > BERTH.z - 4.5 && Math.abs(Math.sin(S.hdg)) > 0.9 && Math.hypot(S.u, S.v) < 0.6;
  function lines(S, C) {
    if (S.moored) { S.moored = false; return true; } if (!S.land || !atPontoon(S)) return false;
    S.moored = true; S.tie = [S.p[0], BERTH.z, Math.sign(Math.sin(S.hdg)) * Math.PI / 2]; S.eng = C.eng = 0; return true;
  }
  // Other boats. A sailing boat holds her course; a motor boat comes near, then turns to pass behind the player's stern.
  function traffic(S, dt) {
    for (const o of S.others) {
      o.ox = o.x; o.oz = o.z; o.oh = o.hdg; o.t += dt; if (o.kind === 'motor' && !o.keep && o.t > 18 && !o.clear) { const sh = Math.sin(S.hdg), ch = Math.cos(S.hdg), qx = S.p[0] - 75 * sh, qz = S.p[2] + 75 * ch, e = turn(Math.atan2(qx - o.x, -(qz - o.z)) - o.hdg); o.hdg = turn(o.hdg + clamp(e, -0.16 * dt, 0.16 * dt)); if (Math.hypot(qx - o.x, qz - o.z) < 25) o.clear = true; }
      o.x += Math.sin(o.hdg) * o.u * dt; o.z -= Math.cos(o.hdg) * o.u * dt; const d = Math.hypot(o.x - S.p[0], o.z - S.p[2]); o.d = d; o.min = Math.min(o.min, d); if (S.ship ? apart(S, o.x, o.z) < 2 : d < 9) { S.hitT = 5; S.hitV = Math.max(S.hitV, 1.2); }
    }
    S.others = S.others.filter((o) => o.d < (o.keep ? 2000 : 800));
  }
  // how far a point lies from the side of the ship
  function apart(S, x, z) { const B = fleet(S.ship).B, sh = Math.sin(S.hdg), ch = Math.cos(S.hdg), dx = x - S.p[0], dz = z - S.p[2]; return Math.hypot(Math.max(0, Math.abs(dx * sh - dz * ch) - B.loa / 2), Math.max(0, Math.abs(dx * ch + dz * sh) - B.beam / 2)); }
  // If the ship went on at heading h: in how many seconds the two are closest, and how far apart they are then
  function meet(S, o, h) { const x = o.x - S.p[0], z = o.z - S.p[2], vx = Math.sin(o.hdg) * o.u - Math.sin(h) * S.u, vz = -Math.cos(o.hdg) * o.u + Math.cos(h) * S.u, t = -(x * vx + z * vz) / (vx * vx + vz * vz || 1); return [t, Math.hypot(x + vx * t, z + vz * t)]; }
  // ---------------- a ship that sails herself while somebody on shore watches: S.auto. on: she steers; home: her course; cut: the link is broken until then;
  // safe: she follows the plan for a lost link, slow and straight on. She avoids only what her own sensors know (o.known), and turns to starboard for it.
  const LINK = 20, SELF = { eng: 0.7, slow: 0.25, side: 60 * DEG };
  function selfSail(S, C) {
    const a = S.auto; if (a.cut && S.t > a.cut) { a.cut = 0; a.back = true; } if (!a.on) return; let to = a.home;
    if (a.safe) to = a.hold; else { a.dodge = S.others.some((o) => { if (!o.known) return false; const [t, d] = meet(S, o, a.home); return t > 0 && t < 150 && d < (a.dodge ? 230 : 150); }); if (a.dodge) to = turn(a.home + SELF.side); }
    C.rud = C.thr = 0; C.hold = true; C.eng = a.safe ? SELF.slow : SELF.eng; S.keepTo = to;
  }
  // the person on shore takes over, or gives the steering back; nothing gets through while the link is broken
  function hand(S, C, on) { const a = S.auto; if (!a || a.cut || a.on === !on) return false; a.on = !on; a.safe = a.back = a.dodge = false; C.rud = C.thr = 0; C.eng = S.eng; S.keepTo = S.hdg; return true; }
  function cutLink(S) { const a = S.auto; a.cut = S.t + LINK; a.on = a.safe = true; a.back = false; a.hold = S.hdg; }
  // ---------------- a rotor sail on the coaster: a turning cylinder, 18 m high and 3 m wide, over her forecastle. S.rotor: how fast it turns, 0 to 1. Its surface moves
  // about three times as fast as the wind; then the pull across the wind is about 7 times, and the push with it twice, the pressure of the wind on its front. A wind
  // tunnel gives a pull of about 6 (Bordogna and others, 2019), a calculation at full size 9, with a push of 2 (Jones and others, 2019). At rest it is only a post in the wind.
  const ROTOR = { d: 3, h: 18, x: 33.4, pull: 7, push: 2, rest: 0.6, secs: 15 };
  function rotorForce(S, A) { const k = S.rotor || 0, w = 0.5 * AIR * A.v * ROTOR.d * ROTOR.h, cl = ROTOR.pull * k, cd = ROTOR.rest + (ROTOR.push - ROTOR.rest) * k; return { X: w * (cl * Math.abs(A.y) + cd * A.x), Y: w * (cd * A.y - cl * Math.sign(A.y) * A.x) }; } // it always turns the way that pulls her ahead
  // ---------------- the coaster: 88 m long over all, with the size and the resistance of the coaster in the lesson on resistance and power (Holtrop and
  // Mennen). How her hull answers to drift and turning follows the regression of Kijima (1990); the thrust, rudder and thruster are those of a typical ship.
  const SB = { loa: 88, lwl: 85, beam: 13.5, draught: 5.5, gm: 0.9, cb: 0.74 }, SK = 2 * SB.draught / SB.lwl, SM = SEAW * SB.lwl * SB.beam * SB.draught * SB.cb; // 4,800 tonnes
  const SP = { m: SM, mx: 1.05 * SM, my: 1.9 * SM, mv: 1.2 * SM, iz: 1.75 * SM * (0.25 * SB.lwl) ** 2, yb: Math.PI * SK / 2 + 1.4 * SB.cb * SB.beam / SB.lwl, nb: SK, yr: 0.07, nr: SK * SK - 0.54 * SK, wx: -5, helm: [2.5, 70, 90, 0.0025], order: [0.06, 0.09, 0.25], turn: 5,
    thrust: 230e3, astern: 130e3, u0: 14.7, prop: 8, wash: 1.1, rud: { a: 9.5, x: -41.5, k: 2, st: 35 * DEG, max: 35 * DEG, rate: 65 / 28 * DEG }, walk: 0.055, bow: { f: 36e3, x: 36 }, wind: [150, 480] };
  const shipB = (x) => 6.75 * (x > 22 ? Math.pow(Math.max(0, 1 - ((x - 22) / 22) ** 2), 0.62) : x < -28 ? 1 - 0.2 * ((x + 28) / 16) ** 2 : 1), HULL2 = []; for (let i = 0; i <= 44; i++) { const x = -44 + i * 2; HULL2.push([x, shipB(x)], [x, -shipB(x)]); }
  const shipR = (u) => 2580 * u * u + 14000 * (Math.abs(u) / 6.173) ** 9; // N: friction and form, and the waves, which climb steeply above 11 knots
  // a bow thruster pushes water through a tunnel; once the ship moves, the stream bends along the hull and little of the push is left
  const thrusts = (u) => 1 - 0.88 * sstep(0.7, 2.8, Math.abs(u));
  function shipForces(S) {
    const Z = fleet(S.ship), SB = Z.B, SP = Z.P, { u, v, r } = S, L = SB.lwl, V = Math.hypot(u, v), q = 0.5 * SEAW * L * SB.draught, e = S.eng, A = apparent(S, 0), w = 0.5 * AIR * A.v;
    const X0 = -Math.sign(u) * Z.R(u) * (u < 0 ? 1.6 : 1) - 600 * u, T = e >= 0 ? SP.thrust * e * Math.max(0, e - u / SP.u0) : -SP.astern * e * e;
    let Y = q * (SP.yb * -v * V + SP.yr * L * r * u), N = q * L * (SP.nb * -v * u + SP.nr * L * r * V); // the hull as a wing on its side
    for (let i = 0; i < 9; i++) { const x = (i - 4) * L / 9, c = v + r * x, f = -q / 9 * 0.75 * c * Math.abs(c); Y += f; N += f * x; } // and water pushed across it
    const R = SP.rud, was = u * Math.abs(u) + (T > 0 ? SP.wash * T / (SEAW * SP.prop) : 0), wash = T < 0 ? u * 0.35 : Math.sign(was) * Math.sqrt(Math.abs(was)), vr = 0.55 * (v + r * R.x); // the hull straightens the flow to the rudder; a propeller going astern spoils it
    const sd = Math.sin(S.rud), cd = Math.cos(S.rud), vn = wash * sd + vr * cd, vt = wash * cd - vr * sd, F = -0.5 * SEAW * (vn * vn + vt * vt) * R.a * foil(Math.atan2(vn, Math.abs(vt)), R.k, R.st);
    const P1 = T < 0 ? SP.walk * -T : 0, B1 = SP.bow ? S.thr * SP.bow.f * Z.push(u) : 0, WY = w * A.y * SP.wind[1]; // a right-handed propeller going astern pulls the stern to port, so the bow goes to starboard
    Y += F * cd - P1 + B1 * (SP.bow && SP.bow.y || 1) + WY; N += F * cd * R.x - P1 * R.x + (SP.bow ? B1 * SP.bow.x : 0) + WY * SP.wx;
    let Tx = T; if (SP.pod) { const d = S.rud, side = -Math.abs(T) * Math.sin(d); Tx = T * Math.cos(d); Y += side; N += side * SP.pod; } // the propellers themselves turn, so their whole push goes sideways with them
    const Q = S.rotor == null ? { X: 0, Y: 0 } : rotorForce(S, A); Y += Q.Y; N += Q.Y * ROTOR.x;
    return { X: X0 + Tx - Math.abs(F * sd) * Math.sign(u || 1) + w * A.x * SP.wind[0] + Q.X, Y, N, T, Q: Q.X, lee: V > 0.2 ? Math.atan2(v, u) : 0 };
  }
  const M2 = { heave: [1.05, 0.3], pitch: [1.15, 0.3], heel: [Math.sqrt(G * SB.gm) / (0.4 * SB.beam), 0.12] };
  // one moment of the coaster's life: a slow engine, a slow wheel, and close to five thousand tonnes that go on as they were
  function shipStep(S, C, dt) {
    const to = (v, w, k) => v + clamp(w - v, -k * dt, k * dt), SP = fleet(S.ship).P, R = SP.rud, [k0, k1, k2] = SP.order; S.up = 0; S.moored = false; S.an = null; if (S.auto) selfSail(S, C); if (S.rotor != null) { S.rotor = to(S.rotor, C.rotor ? 1 : 0, 1 / ROTOR.secs); S.turned = (S.turned + 9 * S.rotor * dt) % TAU; } // drawn slower than it really turns, or the eye sees it stand still
    S.eng = to(S.eng, C.eng || 0, S.eng * (C.eng || 0) < 0 || (!S.eng && C.eng < 0 && S.u > 1) ? k0 : k1); S.thr = to(S.thr, SP.bow ? clamp(C.thr || (SP.pod && C.hold && !C.rud && Math.abs(S.u) < 1 && Math.abs(S.r) > 0.004 ? -S.r * 6 : 0), -1, 1) : 0, k2); S.rud = to(S.rud, shipRudder(S, C) * R.max, R.rate);
    const F = shipForces(S), { u, v } = S; S.u += (F.X + SP.mv * v * S.r) / SP.mx * dt; S.v += (F.Y - SP.mx * u * S.r) / SP.my * dt; S.r += F.N / SP.iz * dt; S.F = F;
  }
  // a helmsman who begins to put the rudder back well before the ship is on her course
  function shipRudder(S, C) {
    const x = clamp(C.rud || 0, -1, 1), P = fleet(S.ship).P, [a, b, c, d] = P.helm, back = S.u < -0.2 && !P.pod ? -1 : 1; if (!C.hold) return x; if (Math.abs(x) > 0.02) { S.keepTo = null; return x; }
    if (P.pod && Math.abs(C.thr || 0) > 0.05 && Math.abs(S.u) < 1) { S.keepTo = null; return 0; } // she is being pushed round: that is not a course to go back to
    if (S.keepTo == null) { if (Math.abs(S.r) > d) return clamp(-S.r * c, -1, 1) * back; S.keepTo = S.hdg; }
    return Math.abs(S.u) < 0.4 && !S.eng ? 0 : clamp((turn(S.keepTo - S.hdg) * a - S.r * b) * back, -0.8, 0.8);
  }
  // The other ships are made in the same way. The tug: 32 m, about 800 tonnes, with two propellers under her stern that turn all the way round and pull 70 tonnes at rest.
  // The tanker: 180 m, about 50,000 tonnes with her cargo, one slow propeller, one rudder and no bow thruster. Typical values, not those of real ships.
  const mkShip = (id, B, half, R, o) => {
    const k = 2 * B.draught / B.lwl, m = SEAW * B.lwl * B.beam * B.draught * B.cb, hull = [], h = B.loa / 2;
    for (let i = 0; i <= 44; i++) { const x = -h + i * B.loa / 44; hull.push([x, half(x)], [x, -half(x)]); }
    const P = { m, mx: 1.05 * m, my: 1.9 * m, mv: 1.2 * m, iz: 1.75 * m * (0.25 * B.lwl) ** 2, yb: Math.PI * k / 2 + 1.4 * B.cb * B.beam / B.lwl, nb: k, yr: 0.07, nr: k * k - 0.54 * k, ...o.P };
    return crewed({ id, B, half, R, P, hull, push: o.push || (() => 1), M: { heave: o.heave, pitch: o.pitch, heel: [Math.sqrt(G * B.gm) / (0.4 * B.beam), 0.14] } }, o.brake);
  };
  const crewed = (Z, brake) => { const { loa, beam, draught } = Z.B, h = loa / 2; Z.k = loa / 88;
    Z.touch = { hull: Z.hull, far: h + 2, half: Z.half, bow: h - 1, keel: [[0, draught], [-0.41 * loa, draught], [0.43 * loa, draught]], my: Z.P.my, iz: Z.P.iz, brake };
    Z.feel = feels(Array.from({ length: 17 }, (_, i) => (i - 8) * loa / 88 * 4.8).flatMap((x) => [-0.37 * beam, 0, 0.37 * beam].map((z) => ({ x, z, w: 1 - (x / h) ** 4 })))); return Z; };
  const tugB = (x) => 6 * (x > 5 ? Math.pow(Math.max(0, 1 - ((x - 5) / 11) ** 2), 0.55) : x < -9 ? 1 - 0.3 * ((x + 9) / 7) ** 2 : 1), tankB = (x) => 16.1 * (x > 56 ? Math.pow(Math.max(0, 1 - ((x - 56) / 34) ** 2), 0.55) : x < -52 ? 1 - 0.42 * ((x + 52) / 38) ** 2 : 1);
  const FLEET = {
    coaster: crewed({ id: 'coaster', B: SB, P: SP, half: shipB, hull: HULL2, R: shipR, push: thrusts, M: M2 }, 0.05),
    tug: mkShip('tug', { loa: 32, lwl: 30, beam: 12, draught: 4.6, gm: 2.2, cb: 0.47 }, tugB, (u) => 2100 * u * u + 170000 * (Math.abs(u) / 6.69) ** 6, { heave: [1.7, 0.35], pitch: [1.9, 0.35], brake: 0.2, push: (u) => 1 - 0.6 * sstep(1.5, 6, Math.abs(u)),
      P: { thrust: 690e3, astern: 620e3, u0: 11, prop: 9, wash: 0, rud: { a: 5, x: -10, k: 1.6, st: 35 * DEG, max: 60 * DEG, rate: 30 * DEG }, pod: -10, walk: 0, bow: { f: -420e3, x: -10, y: 0.12 }, wind: [60, 130], wx: 2, helm: [2, 18, 5, 0.02], order: [0.35, 0.35, 0.9], turn: 13 } }),
    tanker: mkShip('tanker', { loa: 180, lwl: 174, beam: 32.2, draught: 11, gm: 4, cb: 0.8 }, tankB, (u) => 11000 * u * u + 140000 * (Math.abs(u) / 7.46) ** 9, { heave: [0.75, 0.3], pitch: [0.8, 0.3], brake: 0.05,
      P: { thrust: 1250e3, astern: 650e3, u0: 18, prop: 30, wash: 1.1, rud: { a: 36, x: -87, k: 1.8, st: 35 * DEG, max: 35 * DEG, rate: 65 / 28 * DEG }, walk: 0.055, bow: null, wind: [450, 1200], wx: -25, helm: [3, 200, 250, 0.0012], order: [0.035, 0.05, 1], turn: 3.4 } }),
  };
  const fleet = (id) => FLEET[id] || FLEET.coaster, SHIP_IDS = Object.keys(FLEET);
  const vessel = (kind, x, z, hdg, u) => ({ kind, x, z, hdg, u, ox: x, oz: z, oh: hdg, t: 0, d: 500, min: 1e9 });
  function yachtStep(S, C, dt) {
    const to = (v, w, k) => v + clamp(w - v, -k * dt, k * dt);
    S.up = to(S.up, C.sails ? 1 : 0, 0.16); S.reef = to(S.reef, C.reef || 0, 0.25); S.eng = to(S.eng, C.eng || 0, 0.5); S.rud = to(S.rud, crewRudder(S, C) * P.rud.max, 0.75);
    crewSheets(S, C, dt);
    const F = forces(S), AF = S.an || C.anchor ? ground_(S, C, dt) : null; if (AF) { F.X += AF[0]; F.Y += AF[1]; F.N += AF[2]; } swingSail(S, 'boom', 'vb', F.AM, limM(S), dt); swingSail(S, 'jib', 'vj', F.AM, limJ(S), dt); S.F = F;
    S.flapM = F.FM.flap; S.flapJ = F.FJ.flap; S.bM += (Math.sign(F.FM.a) * (1 - S.flapM) - S.bM) * dt * 5; S.bJ += (Math.sign(F.FJ.a) * (1 - S.flapJ) - S.bJ) * dt * 5; // blown out to leeward
    const u = S.u, v = S.v; S.u += (F.X + P.my * v * S.r) / P.mx * dt; S.v += (F.Y - P.mx * u * S.r) / P.my * dt; S.r += F.N / P.iz * dt;
  }
  function step(S, C) {
    const dt = STEP; S.t += dt; if (S.seaTo != null) { const d = S.seaTo - S.sea.amp, k = dt * 0.4; S.sea.amp += clamp(d, -k, k); if (Math.abs(d) <= k) S.seaTo = null; } // a new sea builds up over a few seconds
    const to = (v, w, k) => v + clamp(w - v, -k * dt, k * dt);
    if (S.windTo) { const W = S.wind, T = S.windTo; W.v = to(W.v, T.v, 0.5); W.gust = to(W.gust, T.gust, 0.03); if (W.v === T.v && W.gust === T.gust) S.windTo = null; }
    if (S.ship) shipStep(S, C, dt); else yachtStep(S, C, dt);
    S.hdg = turn(S.hdg + S.r * dt); const sh = Math.sin(S.hdg), ch = Math.cos(S.hdg);
    S.p = [S.p[0] + (sh * S.u + ch * S.v) * dt, S.p[1], S.p[2] + (-ch * S.u + sh * S.v) * dt];
    // heave and pitch swing about the water under the hull; the damping works against the water's own movement
    const w = under(S.sea, S, S.t), o = S.w0, own = S.ship ? fleet(S.ship).M : M, F = S.F; S.w0 = w;
    const swing = (x, vv, t1, was, [wn, z]) => vv + (wn * wn * (t1 - x) - 2 * z * wn * (vv - (t1 - was) / dt)) * dt;
    S.vy = swing(S.p[1], S.vy, w.h, o.h, own.heave); S.p[1] += S.vy * dt;
    S.vp = swing(S.pitch, S.vp, Math.atan(w.al), Math.atan(o.al), own.pitch); S.pitch += S.vp * dt;
    // heel: the sails push her over; her weight, hanging off to windward of the buoyancy, pushes back
    const ix = B.m * (0.4 * B.beam) ** 2, [wn, z] = own.heel, wh = -Math.atan(w.ac), wo = -Math.atan(o.ac);
    S.vh += (S.ship ? wn * wn * (-S.u * S.r * 3.5 / (G * fleet(S.ship).B.gm) - Math.sin(S.heel - wh)) : (F.heelM - B.m * G * GZ(S.heel - wh)) / ix) * dt - 2 * z * wn * (S.vh - (wh - wo) / dt) * dt; S.heel += S.vh * dt;
    { const w = windAt(S), k = dt * 4, f = S.fs; S.air = [S.air[0] + w.x * dt, S.air[1] + w.z * dt]; if (!S.ship) S.fs = [f[0] + (F.FM.x + F.FJ.x - f[0]) * k, f[1] + (F.FM.y + F.FJ.y - f[1]) * k, f[2] + (F.KY - f[2]) * k]; } S.spin = (S.spin + S.eng * (S.ship ? fleet(S.ship).P.turn : 14) * dt) % TAU;
    if (S.moored) { if (Math.abs(S.eng) > 0.05 || S.up > 0.3) S.moored = false; else { const k = Math.hypot(S.p[0] - S.tie[0], S.p[2] - S.tie[1]) < 0.02 ? 1 : dt * 1.2; S.u = S.v = S.r = 0; S.p = [S.p[0] + (S.tie[0] - S.p[0]) * k, S.p[1], S.p[2] + (S.tie[1] - S.p[2]) * k]; S.hdg = turn(S.hdg + turn(S.tie[2] - S.hdg) * k); S.keepTo = null; } } // the lines hold her until the engine or the sails pull
    if (S.land) touch(S, dt);
    if (S.others.length) traffic(S, dt);
  }

  // ---------------- the helping hands: a crew that trims and steadies. They only move the wheel and the sheets; the forces never know.
  function crewRudder(S, C) {
    const x = clamp(C.rud || 0, -1, 1); if (!C.hold) return x;
    if (Math.abs(x) > 0.02) { S.keepTo = null; S.helm = 0; return x; } // the player steers
    if (S.keepTo == null) { if (Math.abs(S.r) > 0.05) return clamp(-S.r * 2.2, -1, 1) * Math.sign(S.u || 1); S.keepTo = S.hdg; } // first she stops turning, then this is her course
    // like a helmsman she learns how much helm the sails ask for, so she ends on her course and not beside it
    const e = turn(S.keepTo - S.hdg), way = S.u < -0.1 ? -1 : 1; if (Math.abs(S.u) > 1 && Math.abs(e) < 0.3) S.helm = clamp(S.helm + e * 0.35 * STEP, -0.6, 0.6);
    return clamp((e * 2.2 + S.helm - S.r * 2.6) * way, -0.9, 0.9);
  }
  // The trim for this wind: the sail about 16–18° to the wind, let out further when she heels too much.
  function bestTrim(S, A) {
    const a = Math.abs(A.awa) / DEG, over = Math.max(0, Math.abs(S.heel) / DEG - 24) * 1.1, on = (x, lo, hi) => clamp((x * DEG - lo) / (hi - lo), 0, 1);
    return [on(a - 17 + over, P.boomIn, P.boomOut), on(a - 18 + over, P.jibIn, P.jibOut)];
  }
  function crewSheets(S, C, dt) {
    const go = (k, to, sp) => { S[k] += clamp(to - S[k], -sp * dt, sp * dt); };
    if (C.help) { const A = apparent(S, 0); S.awaS = S.awaS == null ? A.awa : turn(S.awaS + turn(A.awa - S.awaS) * dt * 2.5); const [m0, j] = bestTrim(S, { awa: S.awaS });
      // turning with the wind over the stern: the boom is about to come across, so haul the main in first, and ease it after
      const gybe = Math.abs(S.awaS) > 150 * DEG && Math.abs(S.r) > 0.03 && (S.awaS * S.r < 0 || Math.sign(S.boom) === Math.sign(S.awaS)); const m = gybe ? 0.08 : m0; go('sm', m, 0.45); go('sj', j, 0.45); }
    else { S.awaS = null; const d = C.sheet || 0; if (d) { S.sm = clamp(S.sm + d * 0.28 * dt, 0, 1); S.sj = clamp(S.sj + d * 0.28 * dt, 0, 1); } }
  }
  // What is happening now, as one word; the page puts it into a sentence.
  const ONLY = { tug: { runS: 'runT', turnS: 'runT', glideS: 'glideT', brakeS: 'brakeT', backS: 'backT', stillS: 'stillT', pushS: 'spinT', weakS: 'runT' }, tanker: { stillS: 'stillK' } }; // what is different for her
  function shipTelling(S) { const w = shipSays(S), o = ONLY[fleet(S.ship).id]; return (o && o[w]) || w; }
  function shipSays(S) {
    const u = S.u, a = S.auto; if (S.ground > 0) return 'agroundS'; if (S.hitT > 0) return S.hitV > 1 ? 'hardS' : 'buoyS';
    if (a && a.on) return a.cut ? 'cutS' : a.back ? 'backL' : S.others.some((o) => o.small && meet(S, o, a.home)[0] > 0 && meet(S, o, a.home)[0] < 150) ? 'blindS' : a.dodge ? 'dodgeS' : 'selfS'; if (S.depth < fleet(S.ship).B.draught + 2.5) return 'shoalS'; if (Math.hypot(S.p[0], S.p[2]) > 2500) return 'farS';
    if (Math.abs(S.thr) > 0.3 && Math.abs(u) > 2) return 'weakS'; if (S.eng < -0.05 && u > 0.3) return 'brakeS'; if (u < -0.3) return 'backS'; if (Math.abs(S.thr) > 0.3) return 'pushS'; if (Math.abs(u) < 0.3 && Math.abs(S.eng) < 0.05) return 'stillS';
    if (Math.abs(S.r) > 0.35 * DEG) return 'turnS'; return S.eng < 0.05 ? 'glideS' : 'runS';
  }
  function telling(S) {
    if (S.ship) return shipTelling(S);
    const A = apparent(S, 0), twa = Math.abs(A.twa) / DEG, kt = S.u / KT;
    if (S.land) { if (S.moored) return 'moored'; if (S.ground > 0) return 'aground'; if (S.an && S.an.v > 0.06) return 'drags'; if (S.hitT > 0) return S.hitV > 1 ? 'hard' : 'bump'; if (S.depth < 3.6) return 'shoal'; if (Math.hypot(S.p[0], S.p[2]) > 2600) return 'far'; }
    if (S.an && S.up < 0.5) return 'anchor'; if (S.up < 0.5) return S.eng ? 'motor' : 'bare'; if (A.tws < 0.6) return 'calm';
    if (twa < 36) return kt < 1 ? 'irons' : 'close'; if (Math.abs(S.heel) / DEG > 27) return 'heel'; if (S.flapM > 0.5 || S.flapJ > 0.5) return 'flap';
    if (bestTrim(S, A)[0] - S.sm > 0.18) return 'tight'; return twa > 168 ? 'gybe' : twa > 135 ? 'run' : twa > 58 ? 'reach' : 'haul';
  }
  // How each sail stands, in one word for each: [main, genoa]
  function trimHint(S) {
    if (S.up < 0.9) return ['down', 'down']; const A = apparent(S, 0); if (A.v < 1) return ['calm', 'calm']; const b = bestTrim(S, A), dead = Math.abs(A.awa) / DEG > 150;
    return [[S.flapM, b[0] - S.sm, S.sm - b[0]], [S.flapJ, b[1] - S.sj, S.sj - b[1]]].map(([f, tight, loose], i) => f > 0.4 ? 'flap' : tight > 0.14 ? 'tight' : loose > 0.14 ? 'loose' : i && dead ? 'hidden' : 'good');
  }
  // What there is to hear, each from 0 to 1 (pitch in Hz)
  // L: the light and weather; the bell on the safe-water buoy rings as the sea rocks it, and carries about 900 m
  const BELL = BUOYS.find((b) => b.kind === 'safe');
  function hear(S, L, C) {
    const A = apparent(S, 0), v = A.v, way = Math.abs(S.u);
    return { wind: clamp((v - 1.5) / 14, 0, 1) ** 1.4, whistle: 350 + 55 * v, water: clamp(way / 4.5, 0, 1) ** 1.6, flap: S.up * Math.max(S.flapM, S.flapJ) * clamp(v / 9, 0, 1), eng: S.eng ? 0.35 + 0.65 * Math.abs(S.eng) : S.ship ? 0.2 : 0, rpm: (24 + 26 * Math.abs(S.eng)) * (S.ship ? 0.6 : 1), creak: clamp(Math.abs(S.vh) * 6 + Math.abs(S.heel) * 0.8, 0, 1) * S.up,
      rain: L ? L.rain : 0, gull: L ? clamp(1 - 1.6 * L.dark, 0, 1) * (1 - L.rain) * (L.fog < 600 ? 0.3 : 1) : 1, chain: S.an && C && Math.abs((C.anchor ? clamp(C.chain, 0, CHAIN) : 0) - S.an.out) > 0.2 ? 1 : 0, bell: clamp(1 - Math.hypot(S.p[0] - BELL.x, S.p[2] - BELL.z) / 900, 0, 1) ** 2 };
  }
  // Where a sail begins: under way in the bay, or tied up to the pontoon with the sails down
  const START = { sea: (id) => [{ ship: id || true, p: id === 'tanker' ? [450, 0, 60] : [650, 0, 90], hdg: WEST, up: 0, eng: 0.6, u: 3.5 }, { sails: false, eng: 0.6 }], bay: () => [{ p: [0, 0, 0], hdg: 340 * RAD, u: 3 }, {}], berth: () => [{ p: [BERTH.x, 0, BERTH.z], hdg: BERTH.hdg, up: 0, moored: true, tie: [BERTH.x, BERTH.z, BERTH.hdg] }, { sails: false }], anchor: () => [{ p: [-374, 0, 631], hdg: WEST, up: 0, an: { x: -404, z: 642, out: 42, h: 8, v: 0 } }, { sails: false, anchor: true, chain: 42 }] };
  function begin(where, sea, wind, id) { const [o, c] = START[where](id); return [newState(mkSea(sea, 250 * RAD, true), { land: true, ...o, ...(wind ? { wind } : {}) }), { ...CREW(), ...c }]; }
  // ---------------- the exercises, without any words: each has a start and a few steps. A step is a function that says when it is
  // done; `held` in it means the condition has to last. X.m is what the exercise remembers, X.side the side the wind comes from.
  const WEST = 250 * RAD, MARK = BUOYS.find((b) => b.kind === 'special'), GATE = [700, -192], deg = (a) => Math.abs(a) / DEG;
  const held = (X, ok, secs, dt) => (X.h = ok ? X.h + dt : 0) >= secs;
  // open water in the middle of the bay, with the true wind at angle a (degrees, + from starboard)
  const open = (a, o, c) => [{ p: [0, 0, 0], hdg: turn(WEST - a * DEG), u: 3, ...o }, c || {}];
  const EX = [
    { id: 'berth', lesson: 'propulsion', kt: 7, from: () => START.berth(), steps: [(X, S) => !S.moored, (X, S) => S.p[0] < HB.x0 - 12, (X, S) => Math.abs(S.p[0] - GATE[0]) < 15 && Math.abs(S.p[2] - GATE[1]) < 36], aim: (X) => (X.i === 1 ? [HB.x0 - 15, GATE[1]] : X.i === 2 ? GATE : null) },
    { id: 'sails', lesson: 'sailing', kt: 12, from: () => open(80, { up: 0, eng: 0.5, u: 2 }, { sails: false, eng: 0.5 }), steps: [(X, S, C, A, dt) => held(X, deg(A.twa) < 25, 1, dt), (X, S) => S.up > 0.95, (X, S, C, A, dt) => held(X, deg(A.twa) > 45 && S.flapM < 0.3 && S.flapJ < 0.3, 2, dt), (X, S, C, A, dt) => held(X, S.eng < 0.03 && S.eng > -0.03 && S.u > 1.5, 4, dt)] },
    { id: 'trim', lesson: 'sailing/2', kt: 12, from: () => open(75, { sm: 0.12, sj: 0.12, u: 2.5 }, { help: false }), steps: [(X, S, C) => !C.help && S.flapM > 0.4, (X, S, C, A, dt) => { const ok = held(X, !C.help && S.flapM < 0.1 && trimHint(S)[0] === 'good', 2.5, dt); if (ok) X.m.a = deg(A.twa); return ok; }, (X, S, C, A, dt) => held(X, !C.help && deg(A.twa) > X.m.a + 20 && S.flapM < 0.1 && trimHint(S)[0] === 'good', 3, dt)] },
    { id: 'points', lesson: 'sailing', kt: 12, from: () => open(65), steps: [[38, 56], [78, 102], [158, 181]].map(([lo, hi], i) => (X, S, C, A, dt) => { const ok = held(X, deg(A.twa) > lo && deg(A.twa) < hi && S.up > 0.95 && Math.abs(S.eng) < 0.03, 12, dt); if (ok) X.m['abc'[i]] = S.u / KT; return ok; }) },
    { id: 'tack', lesson: 'sailing/4', kt: 12, from: () => open(50), steps: [(X, S, C, A, dt) => held(X, deg(A.twa) < 60 && S.u > 5 * KT, 2, dt), (X, S, C, A) => { if (!X.m.s) X.m.s = Math.sign(A.twa); return deg(A.twa) < 60 && deg(A.twa) > 6 && Math.sign(A.twa) !== X.m.s; }, (X, S, C, A, dt) => held(X, Math.sign(A.twa) !== X.m.s && deg(A.twa) > 36 && S.u > 4.3 * KT, 3, dt)] },
    { id: 'gybe', lesson: 'sailing/4', kt: 12, from: () => open(145, { sm: 0.85, sj: 0.75, u: 3.2 }, { help: false }), steps: [(X, S, C, A) => { X.m.s = Math.sign(S.boom); return S.sm < 0.25 && deg(A.twa) > 120; }, (X, S, C, A) => { X.m.out = S.sm; return Math.sign(S.boom) !== X.m.s && deg(S.boom) > 5 && deg(A.twa) > 100; }, (X, S, C, A, dt) => held(X, S.sm > 0.6 && deg(A.twa) > 100 && deg(A.twa) < 172, 2, dt)] },
    { id: 'upwind', lesson: 'sailing/4', kt: 12, from: () => [{ p: [MARK.x - Math.sin(WEST) * 480, 0, MARK.z + Math.cos(WEST) * 480], hdg: turn(WEST - 50 * DEG), u: 3 }, {}], steps: [(X, S, C, A, dt) => held(X, deg(A.twa) < 60 && S.u > 2, 5, dt), (X) => X.m.tacks > 0, (X, S, C) => Math.hypot(S.p[0] - MARK.x, S.p[2] - MARK.z) < 40 && Math.abs(S.eng) < 0.03], aim: () => [MARK.x, MARK.z] },
    { id: 'reef', lesson: 'stability', kt: 20, from: () => open(70, { u: 4 }), steps: [(X, S, C, A, dt) => { const ok = held(X, deg(S.heel) > 19 && S.reef < 0.1, 6, dt); if (ok) { X.m.a = deg(S.heel); X.m.b = S.u / KT; } return ok; }, (X, S) => S.reef > 1.95, (X, S, C, A, dt) => { const ok = held(X, S.reef > 1.9 && S.u > 3 && deg(A.twa) > 50 && deg(A.twa) < 100, 10, dt); if (ok) { X.m.c = deg(S.heel); X.m.d = S.u / KT; } return ok; }] },
    { id: 'anchor', lesson: 'anchoring', kt: 10, from: () => [{ p: [-232, 0, 579], hdg: WEST, up: 0, eng: 0.35, u: 1.6 }, { sails: false, eng: 0.35 }], aim: (X) => (X.i === 0 ? POOL : null),
      steps: [(X, S, C, A, dt) => held(X, Math.hypot(S.p[0] - POOL[0], S.p[2] - POOL[1]) < 22 && Math.abs(S.u) < 0.45 && deg(A.twa) < 40, 1, dt), (X, S) => !!S.an && S.an.out > S.an.h, (X, S) => scope(S) >= 4.7, (X, S, C, A, dt) => { const ok = held(X, S.an && scope(S) >= 4.5 && S.eng < -0.4 && S.an.v < 0.02 && Math.hypot(S.u, S.v) < 0.25, 8, dt); if (ok) { X.m.a = S.an.out; X.m.b = scope(S); } return ok; }] },
    { id: 'giveway', lesson: 'lights', kt: 12, from: () => open(-70, { p: [400, 0, 300], u: 4, others: [vessel('sail', 207, -192, Math.PI, 3.5)] }),
      steps: [(X, S) => { const o = S.others[0]; if (!o) return true; const sh = Math.sin(o.hdg), ch = Math.cos(o.hdg), dx = S.p[0] - o.x, dz = S.p[2] - o.z, f = dx * sh - dz * ch, l = Math.sign(dx * ch + dz * sh); if (X.m.l && l !== X.m.l && f > 0 && f < 160) X.fail = 'ahead'; X.m.l = l; if (o.d < 25) X.fail = 'near'; return !X.fail && o.d > 90 && o.d > o.min + 20; },
        (X, S, C, A, dt) => { const ok = held(X, Math.abs(turn(S.hdg - WEST - 70 * DEG)) < 12 * DEG && S.u > 2.5, 3, dt); if (ok) { const T = 60, u = 5, h = turn(S.hdg - 105 * DEG), v = [Math.sin(S.hdg) * S.u, -Math.cos(S.hdg) * S.u]; X.m.h = S.hdg; S.others.push(vessel('motor', S.p[0] + v[0] * T - Math.sin(h) * u * T, S.p[2] + v[1] * T + Math.cos(h) * u * T, h, u)); } return ok; },
        (X, S) => { const o = S.others.find((q) => q.kind === 'motor'); if (!o) return true; if (Math.abs(turn(S.hdg - X.m.h)) > 25 * DEG) X.fail = 'course'; return !X.fail && o.clear && o.d > 60 && o.d > o.min + 15; }] },
    { id: 'alongside', lesson: 'docking', kt: 5, from: () => [{ p: [1205, 0, -190], hdg: 85 * DEG, up: 0, eng: 0.25, u: 1.3 }, { sails: false, eng: 0.25 }], aim: (X) => (X.i < 2 ? [BERTH.x, BERTH.z] : null),
      steps: [(X, S) => S.p[0] > 1310 && S.p[2] > BERTH.z - 12 && S.u < 1.6, (X, S, C, A, dt) => held(X, atPontoon(S), 0.7, dt), (X, S) => S.moored] },
    { id: 'night', lesson: 'lights', kt: 5, from: () => [{ p: [140, 0, -110], hdg: 95 * DEG, up: 0, eng: 0.6, u: 2.6, night: 1 }, { sails: false, eng: 0.6 }], aim: (X) => [[380, -192], GATE, [1085, -192], [HB.x0 + 22, -192]][X.i],
      steps: [(X, S) => Math.hypot(S.p[0] - 380, S.p[2] + 192) < 45, (X, S) => Math.abs(S.p[0] - GATE[0]) < 15 && Math.abs(S.p[2] + 192) < 36, (X, S) => Math.abs(S.p[0] - 1085) < 15 && Math.abs(S.p[2] + 192) < 36, (X, S) => S.p[0] > HB.x0 + 14 && S.p[0] < HB.x1 && S.p[2] > HB.z0 && S.p[2] < HB.z1] },
    // the coaster: every distance and time in the words is measured as she sails
    { id: 'stop', lesson: 'propulsion', ship: true, kt: 5, from: () => [{ ship: true, p: [650, 0, 60], hdg: 270 * RAD, up: 0, eng: 0.7, u: 4.8 }, { sails: false, eng: 0.7 }],
      steps: [(X, S, C, A, dt) => held(X, S.u > 10 * KT && C.eng > 0.5, 2, dt), (X, S, C) => { const m = X.m; if (m.go == null && C.eng < 0.05) { m.go = X.m.way; m.t0 = S.t; m.v = S.u / KT; m.h = S.hdg; } if (m.go == null || S.u > 0.12) return false; m.a = m.way - m.go; m.b = m.a / SB.loa; m.c = (S.t - m.t0) / 60; m.d = turn(S.hdg - m.h) / DEG; return true; }, (X, S, C, A, dt) => held(X, Math.abs(S.eng) < 0.04 && Math.abs(S.u) < 0.8, 2, dt)] },
    { id: 'round', lesson: 'turning', ship: true, kt: 5, from: () => [{ ship: true, p: [350, 0, 0], hdg: 270 * RAD, up: 0, eng: 0.9, u: 5.1 }, { sails: false, eng: 0.9 }],
      steps: [(X, S) => { const m = X.m; if (m.p == null && Math.abs(S.rud) > 3 * DEG) { m.p = S.p.slice(); m.h = m.l = S.hdg; m.v = S.u / KT; m.g = 0; } if (m.p && Math.abs(S.rud) < 2 * DEG) m.p = null; return !!m.p && Math.abs(S.rud) > 30 * DEG; }, ...[90, 180].map((to) => (X, S) => { const m = X.m; m.g += turn(S.hdg - m.l); m.l = S.hdg; if (Math.abs(m.g) < to * DEG) return false; const dx = S.p[0] - m.p[0], dz = S.p[2] - m.p[2]; if (to === 90) m.a = dx * Math.sin(m.h) - dz * Math.cos(m.h); else { m.b = Math.abs(dx * Math.cos(m.h) + dz * Math.sin(m.h)); m.w = S.u / KT; } return true; })] },
    { id: 'bow', lesson: 'docking', ship: true, kt: 5, from: () => [{ ship: true, p: [150, 0, 40], hdg: 270 * RAD, up: 0 }, { sails: false }],
      steps: [(X, S) => { const m = X.m; if (m.h == null) m.h = S.hdg; m.a = Math.max(m.a || 0, Math.abs(S.r) / DEG * 60); return Math.abs(turn(S.hdg - m.h)) > 45 * DEG; }, (X, S, C, A, dt) => held(X, Math.abs(S.r) < 0.12 * DEG && Math.abs(S.thr) < 0.05, 2, dt), (X, S, C, A, dt) => { X.m.b = S.u / KT; return held(X, S.u > 6 * KT && Math.abs(S.thr) > 0.9, 5, dt); }] },
    { id: 'spin', lesson: 'docking', ship: true, kt: 5, from: () => [{ ship: 'tug', p: [150, 0, 40], hdg: 270 * RAD, up: 0 }, { sails: false }],
      steps: [(X, S) => { const m = X.m; if (m.l == null || (Math.abs(m.g) < 4 * DEG && Math.abs(S.r) < 0.02)) { m.l = S.hdg; m.g = 0; m.t0 = S.t; m.p = S.p.slice(); } m.g += turn(S.hdg - m.l); m.l = S.hdg; if (Math.abs(m.g) < TAU) return false; m.a = S.t - m.t0; m.b = Math.hypot(S.p[0] - m.p[0], S.p[2] - m.p[2]); return true; },
        (X, S, C, A, dt) => held(X, S.u > 10 * KT && C.eng > 0.5, 1, dt), (X, S, C) => { const m = X.m; if (m.go == null && C.eng < 0.05) { m.go = m.way; m.v = S.u / KT; } if (m.go == null || S.u > 0.15) return false; m.c = m.way - m.go; m.d = m.c / FLEET.tug.B.loa; return true; }] },
    { id: 'arrive', lesson: 'propulsion', ship: true, slow: true, kt: 5, from: () => [{ ship: 'tanker', p: [900, 0, 0], hdg: 270 * RAD, up: 0, eng: 0.65, u: 5 }, { sails: false, eng: 0.65 }], aim: () => STOP,
      steps: [(X, S, C) => { if (C.eng > 0.05) return false; X.m.a = Math.hypot(S.p[0] - STOP[0], S.p[2] - STOP[1]); X.m.v = S.u / KT; X.m.t0 = S.t; return true; }, (X, S, C, A, dt) => { const ok = held(X, Math.hypot(S.p[0] - STOP[0], S.p[2] - STOP[1]) < 150 && Math.abs(S.u) < 0.35, 3, dt); if (ok) X.m.c = (S.t - X.m.t0) / 60; return ok; }, (X, S, C, A, dt) => held(X, Math.abs(S.eng) < 0.04 && Math.abs(S.u) < 0.5, 2, dt)] },
    // from shore: a tug that all her sensors know, then a small boat that only the camera shows, then a broken link
    { id: 'watch', lesson: 'smart', ship: true, slow: true, rush: true, clear: true, view: 1, kt: 5, from: () => { const h = 270 * RAD, u = 4.58, T = 120, x = 800, z = 520; return [{ ship: true, p: [x, 0, z], hdg: h, up: 0, eng: SELF.eng, u, auto: { on: true, home: h, cut: 0, safe: false, back: false, dodge: false, hold: h }, others: [{ ...vessel('tug', x - u * T, z - 3.4 * T, PI2, 3.4), keep: true, known: true }] }, { sails: false, eng: SELF.eng }]; },
      look: (X, S) => S.others.find((o) => !o.past && (X.i === 0 ? o.known : X.i === 1 && o.small)), // the vessel to look at
      steps: [(X, S, C, A, dt) => { const o = S.others.find((q) => q.known); if (S.hitT > 0) X.fail = 'near'; if (!o) return true; o.past = o.past || o.d > o.min + 40; return !X.fail && held(X, o.past && !S.auto.dodge && Math.abs(turn(S.hdg - S.auto.home)) < 12 * DEG, 2, dt); },
        (X, S) => {
          const m = X.m, a = S.auto, T = 190, u = 3.09; let o = S.others.find((q) => q.small); if (!o && !m.boat) { m.boat = true; const g = (S.u * 0.4 + 4.58 * 0.6) * T; o = { ...vessel('motor', S.p[0] + Math.sin(a.home) * g, S.p[2] - Math.cos(a.home) * g - u * T, PI2, u), keep: true, small: true }; S.others = [...S.others, o]; m.near = 1e9; } if (!o) return true;
          const [t] = meet(S, o, a.home), sh = Math.sin(o.hdg), ch = Math.cos(o.hdg), dx = S.p[0] - o.x, dz = S.p[2] - o.z, f = dx * sh - dz * ch, l = Math.sign(dx * ch + dz * sh); m.t = t; m.near = Math.min(m.near, apart(S, o.x, o.z)); if (m.a == null && !a.on && Math.abs(turn(S.hdg - a.home)) > 4 * DEG) m.a = Math.max(0, t);
          if (S.hitT > 0) X.fail = a.on ? 'asleep' : 'late'; else if (m.l && l !== m.l && f > 0 && f < 400) X.fail = 'ahead'; m.l = l; o.past = o.d > o.min + 40 && o.d > 100; if (!X.fail && o.past && m.near < 50) X.fail = m.a == null ? 'asleep' : 'late'; if (X.fail || !o.past) return false; m.b = m.near; cutLink(S); return true; },
        (X, S) => !S.auto.cut && !S.auto.on, (X, S, C, A, dt) => held(X, S.auto.on && Math.abs(turn(S.hdg - S.auto.home)) < 25 * DEG, 1, dt)] },
    { id: 'rotor', lesson: 'energy', ship: true, kt: 20, from: () => [{ ship: true, p: [290, 0, 900], hdg: WEST + 90 * DEG, up: 0, eng: 0.5, u: 3.5, rotor: 0, turned: 0 }, { sails: false, eng: 0.5 }],
      steps: [(X, S, C, A, dt) => { const ok = held(X, S.rotor < 0.05 && abeam(A) && even(S, C), 5, dt); if (ok) X.m.a = (S.F.T - S.F.X) / 1000; return ok; }, (X, S, C, A, dt) => { const ok = held(X, S.rotor > 0.95 && abeam(A) && even(S, C), 5, dt); if (ok) { X.m.b = (S.F.T - S.F.X) / 1000; X.m.c = S.F.Q / 1000; } return ok; },
        (X, S, C, A, dt) => { const ok = held(X, S.rotor > 0.95 && deg(A.twa) < 10, 3, dt); if (ok) X.m.d = Math.max(0, -S.F.Q / 1000); return ok; }, (X, S) => S.rotor < 0.05] },
  ];
  const PI2 = Math.PI, abeam = (A) => deg(A.twa) > 65 && deg(A.twa) < 115, even = (S, C) => Math.abs(S.u / KT - 8) < 0.35 && Math.abs(S.eng - C.eng) < 0.02 && !!S.F && Math.abs(S.F.X) < 0.006 * SB_M; // 8 knots, and neither faster nor slower
  const SB_M = SP.mx, STOP = [-700, 0]; // where the tanker has to lie still
  const POOL = [-396, 640]; // the anchorage behind the islet
  // ---------------- "Show me": a sailor for each exercise, who has only the controls that the player has
  const toCourse = (S, C, h) => { if (S.ship) { const [a, b] = fleet(S.ship).P.helm; C.rud = clamp(turn(h - S.hdg) * a - S.r * b, -1, 1); return; } C.rud = clamp(turn(h - S.hdg) * 2 * (S.u < -0.2 ? -1 : 1) - S.r * 3, -1, 1); }, toWind = (S, C, a) => toCourse(S, C, WEST - a * DEG), toPoint = (S, C, x, z) => toCourse(S, C, Math.atan2(x - S.p[0], -(z - S.p[2])));
  const toSheet = (S, C, to) => { C.sheet = Math.abs(S.sm - to) < 0.03 ? 0 : Math.sign(to - S.sm); }, toSpeed = (S, C, v) => { C.eng = clamp((v - S.u) * 0.9 + v * 0.11, -1, 0.7); };
  const PILOT = {
    berth(X, S, C) { C.eng = 0.5; if (S.moored) C.rud = 0; else toPoint(S, C, ...(S.p[0] > 1330 ? [1250, -165] : S.p[0] > 1200 ? [1150, -192] : [680, -192])); },
    sails(X, S, C) { toWind(S, C, X.i < 2 ? 0 : 60); if (X.i >= 1) C.sails = true; if (X.i === 3) C.eng = 0; },
    trim(X, S, C) { toWind(S, C, X.i < 2 ? 75 : 105); const h = trimHint(S)[0]; C.sheet = X.i === 0 ? 1 : X.i === 1 ? (S.flapM > 0.05 ? -1 : 0) : h === 'tight' ? 1 : h === 'good' && S.flapM < 0.1 ? 0 : -1; },
    points(X, S, C) { toWind(S, C, [47, 90, 168][X.i]); },
    tack(X, S, C) { toWind(S, C, X.i ? -50 : 50); },
    gybe(X, S, C) { toWind(S, C, X.i ? -145 : 145); if (X.i === 1) C.sheet = 0; else toSheet(S, C, X.i ? 0.85 : 0.1); },
    upwind(X, S, C) { const b = turn(WEST - Math.atan2(MARK.x - S.p[0], -(MARK.z - S.p[2]))) / DEG; X.tk = X.tk || 1; if (X.i && (X.tk > 0 ? b < -48 : b > 48)) X.tk = -X.tk; toWind(S, C, 48 * X.tk); },
    reef(X, S, C) { toWind(S, C, 70); if (X.i) C.reef = 2; },
    anchor(X, S, C) {
      if (X.i === 0) { const d = Math.hypot(POOL[0] - S.p[0], POOL[1] - S.p[2]); if (d > 14) toPoint(S, C, ...POOL); else C.rud = 0; toSpeed(S, C, d > 60 ? 2 : d > 12 ? 0.9 : 0); }
      else { C.rud = 0; C.anchor = true; C.chain = X.i === 1 ? 14 : 44; C.eng = X.i === 3 || (X.i === 2 && S.an && S.an.out > 20) ? (S.u < -0.5 ? 0 : X.i === 3 ? -0.6 : -0.3) : 0; }
    },
    giveway(X, S, C) { const o = S.others[0]; if (X.i === 0 && o && o.kind === 'sail' && o.z < S.p[2] + 10 && o.d < 330) toCourse(S, C, Math.atan2(o.x - S.p[0], -(o.z - 75 - S.p[2]))); else toWind(S, C, -70); },
    alongside(X, S, C) { // a line beside the pontoon, first well clear of its end, then closer; the last bit is the lines' work
      const x = S.p[0], z = S.p[2], to = BERTH.z - (x < 1318 ? 3.4 : 0.4); toCourse(S, C, Math.PI / 2 + clamp((to - z) * 0.07, -0.5, 0.5)); toSpeed(S, C, x < 1290 ? 1.3 : x < BERTH.x - 10 ? 0.9 : 0);
      if (X.i === 2) { C.rud = 0; C.eng = 0; if (!S.moored) lines(S, C); }
    },
    night(X, S, C) { const q = X.E.aim(X); if (q) toPoint(S, C, ...q); C.eng = X.i > 2 ? 0.35 : 0.6; },
    stop(X, S, C) { C.eng = X.i ? (X.i > 1 ? 0 : -1) : 1; if (X.i) C.rud = 0; else toCourse(S, C, 270 * RAD); },
    round(X, S, C) { C.eng = 1; C.rud = 1; },
    bow(X, S, C) { C.rud = 0; if (X.i === 0) C.thr = 1; else if (X.i === 1) C.thr = Math.abs(S.r) > 0.1 * DEG ? clamp(-S.r / DEG * 3, -1, 1) : 0; else { C.eng = 1; C.thr = S.u > 6 * KT ? 1 : 0; } },
    spin(X, S, C) { C.rud = 0; C.thr = X.i ? 0 : 1; C.eng = X.i === 0 ? 0 : X.i === 1 ? (Math.abs(S.r) < 0.05 ? 1 : 0) : S.u > 0.2 ? -1 : 0; if (X.i === 1) S.keepTo = Math.abs(S.r) < 0.05 && S.keepTo != null ? S.keepTo : S.hdg; },
    watch(X, S, C) { const a = S.auto; if (X.i === 1) { if (a.on && X.m.t < 150) hand(S, C, true); if (!a.on) toCourse(S, C, a.home + 60 * DEG); } else if (X.i === 2) { if (a.back) hand(S, C, true); } else if (X.i === 3 && !a.on) { C.eng = SELF.eng; toCourse(S, C, a.home); if (Math.abs(turn(S.hdg - a.home)) < 3 * DEG) hand(S, C, false); } },
    rotor(X, S, C) { toCourse(S, C, X.i < 2 ? WEST + 90 * DEG : WEST); C.rotor = X.i === 1 || X.i === 2; if (X.i < 2) { const A = apparent(S, 0), q = S.rotor ? rotorForce(S, A).X : 0; const need = shipR(8 * KT) + 600 * 8 * KT - q, v = 8 * KT / SP.u0, e = (v + Math.sqrt(v * v + 4 * Math.max(0, need) / SP.thrust)) / 2; C.eng = clamp(e + (8 * KT - S.u) * 0.5, 0, 1); } },
    arrive(X, S, C) { const d = S.p[0] - STOP[0]; toCourse(S, C, 270 * RAD); if (X.i === 0) C.eng = d < 1250 ? 0 : 0.65; else if (X.i === 1) C.eng = clamp((Math.sqrt(2 * 0.0075 * Math.max(0, d - 15)) - S.u) * 2.2, -1, 0.4); else C.eng = 0; },
  };
  // Begin an exercise: the boat, her crew and the exercise itself
  function exBegin(id) {
    const E = EX.find((e) => e.id === id); if (!E) return null; const [o, c] = E.from(), sea = E.kt > 15 ? 'fresh' : E.kt > 9 ? 'moderate' : 'calm';
    const S = newState(mkSea(sea, WEST, true), { land: true, wind: { v: E.kt * KT, from: WEST, gust: 0, shift: 0 }, ...o }); return [S, { ...CREW(), ...c }, { id, E, i: 0, h: 0, m: { tacks: 0, way: 0 }, done: false, p: S.p.slice() }];
  }
  // Look at the exercise after the boat has moved for dt seconds. True when a step has just been done.
  function exLook(X, S, C, dt) {
    if (!X || X.done || X.fail) return false; const A = apparent(S, 0), side = deg(A.twa) > 20 ? Math.sign(A.twa) : 0; X.m.way += Math.hypot(S.p[0] - X.p[0], S.p[2] - X.p[2]); X.p = S.p.slice();
    if (side) { if (X.side && side !== X.side && deg(A.twa) < 90) X.m.tacks++; X.side = side; }
    if (!X.E.steps[X.i](X, S, C, A, dt)) return false; X.i++; X.h = 0; X.done = X.i >= X.E.steps.length; return true;
  }
  const CREW = () => ({ rud: 0, sheet: 0, eng: 0, sails: true, reef: 0, help: true, hold: true, anchor: false, chain: 0, thr: 0, rotor: false });
  function advance(S, C, dt) { S.acc += Math.min(dt, 0.25); while (S.acc >= STEP - 1e-12) { keep(S); step(S, C); S.acc -= STEP; } return S; }
  // What to draw: the boat moves in steps of 1/120 s and a frame falls somewhere between two of them. The picture shows the
  // boat, and the sea, where they are at that moment, so the motion is even at any frame rate.
  function between(S) {
    const u = clamp(S.acc / STEP, 0, 1), o = S.o, f = (a, b) => a + (b - a) * u;
    return { t: f(o.t, S.t), p: [f(o.p[0], S.p[0]), f(o.p[1], S.p[1]), f(o.p[2], S.p[2])], hdg: o.hdg + turn(S.hdg - o.hdg) * u, pitch: f(o.pitch, S.pitch), heel: f(o.heel, S.heel), boom: f(o.boom, S.boom), jib: f(o.jib, S.jib), ship: S.ship, thr: S.thr, r: S.r, rud: f(o.rud, S.rud), flapM: f(o.flapM, S.flapM), flapJ: f(o.flapJ, S.flapJ), bM: f(o.bM, S.bM), bJ: f(o.bJ, S.bJ), up: S.up, reef: S.reef, u: S.u, spin: S.spin, air: [f(o.air[0], S.air[0]), f(o.air[1], S.air[1])], fs: S.fs, moored: S.moored, an: S.an, eng: S.eng, rotor: S.rotor, turned: S.turned, others: S.others.map((q) => ({ kind: q.kind, x: f(q.ox, q.x), z: f(q.oz, q.z), hdg: q.oh + turn(q.hdg - q.oh) * u, u: q.u })), land: S.land, sea: S.sea, wind: S.wind };
  }
  // The boat's own axes in the world: forward, up, starboard. Bow up and heel to starboard are positive.
  function axes(V) {
    const sh = Math.sin(V.hdg), ch = Math.cos(V.hdg), cp = Math.cos(V.pitch), f = [sh * cp, Math.sin(V.pitch), -ch * cp], s0 = [ch, 0, sh], u0 = cross(s0, f), c = Math.cos(V.heel), s = Math.sin(V.heel);
    return { f, u: add(mul(u0, c), mul(s0, s)), s: add(mul(s0, c), mul(u0, -s)) };
  }
  const place = (A, q) => add(add(mul(A.f, q[0]), mul(A.u, q[1])), mul(A.s, q[2]));

  // ---------------- shapes
  const NF = 10; // floats a vertex: place, normal, colour, kind (1: the hull, painted by height)
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const CK = { x0: -6.3, x1: -2.5, z: 1.15, floor: 0.22, top: 0.24 }; // the cockpit: its opening, the floor, and the coaming above the deck
  const deckY = (x) => 1.05 + 0.45 * ((x + 7.5) / 15) ** 2;
  const halfB = (x) => { const u = (x + 7.5) / 15; return Math.max(0.03, 2.2 * (u < 0.45 ? 0.76 + 0.24 * Math.sin(u / 0.45 * Math.PI / 2) : Math.pow(Math.max(0, Math.cos((u - 0.45) / 0.55 * Math.PI / 2)), 0.8))); };
  const botY = (x) => x > 6.3 ? (deckY(x) - 0.04) * Math.pow((x - 6.3) / 1.2, 1.2) : x < -6.7 ? (-6.7 - x) / 0.8 * 0.4 : -0.75 * Math.pow(Math.max(0, 1 - ((x + 0.2) / 6.5) ** 2), 0.8);
  const tri = (O, a, b, c, col, n, k) => { const N = n || (() => { const m = norm(cross(sub(b, a), sub(c, a))); return [m, m, m]; })(); [a, b, c].forEach((p, i) => O.push(...p, ...N[i], ...col, k || 0)); };
  const quad = (O, a, b, c, d, col, n, k) => { tri(O, a, b, c, col, n && [n[0], n[1], n[2]], k); tri(O, a, c, d, col, n && [n[0], n[2], n[3]], k); };
  const box = (O, x0, x1, y0, y1, z0, z1, col) => { const P = (i) => [i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0]; for (const f of [[0, 2, 3, 1], [4, 5, 7, 6], [0, 4, 6, 2], [1, 3, 7, 5], [2, 6, 7, 3], [0, 1, 5, 4]]) quad(O, ...f.map(P), col); };
  // a thin rod, and a round post whose radius goes from r0 to r1
  const rod = (O, a, b, w, col) => { const d = norm(sub(b, a)), p = norm(cross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), q = cross(d, p), c = (o, i, j) => add(o, add(mul(p, i * w), mul(q, j * w))); [[1, 1, 1, -1], [1, -1, -1, -1], [-1, -1, -1, 1], [-1, 1, 1, 1]].forEach(([i, j, k, l]) => quad(O, c(a, i, j), c(b, i, j), c(b, k, l), c(a, k, l), col)); };
  const post = (O, x, z, y0, y1, r0, r1, col, n, cap) => { n = n || 10; for (let i = 0; i < n; i++) { const a = i / n * TAU, b = (i + 1) / n * TAU, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), A = [ca, 0, sa], E = [cb, 0, sb]; quad(O, [x + r0 * ca, y0, z + r0 * sa], [x + r0 * cb, y0, z + r0 * sb], [x + r1 * cb, y1, z + r1 * sb], [x + r1 * ca, y1, z + r1 * sa], col, [A, E, E, A]); if (cap && r1 > 0) tri(O, [x, y1, z], [x + r1 * ca, y1, z + r1 * sa], [x + r1 * cb, y1, z + r1 * sb], col, [[0, 1, 0], [0, 1, 0], [0, 1, 0]]); } };
  const RIG = { x: 1.0, y: 3.12, boom: 5.6, luff: 15.8, tack: [7.2, 1.72, 0], head: [1.35, 18.8, 0], foot: 7.3 }, WHEEL = { x: -5.15, y: 1.22, r: 0.56 };
  // A curved surface S(u, v) cut into nu by nv pieces, with the smooth normals of the surface itself; off lifts it along them.
  // Which way a normal points does not matter: the shader turns it to the eye.
  function skin(O, S, u0, u1, v0, v1, nu, nv, col, k, off) {
    const P = [], eu = (u1 - u0) * 0.004, ev = (v1 - v0) * 0.004, um = (u0 + u1) / 2, vm = (v0 + v1) / 2;
    const nrm = (u, v) => { for (const q of [0, 0.03, 0.12]) { const x = u + (um - u) * q, y = v + (vm - v) * q, n = cross(sub(S(x + eu, y), S(x - eu, y)), sub(S(x, y + ev), S(x, y - ev))), l = Math.hypot(n[0], n[1], n[2]); if (l > 1e-11) return mul(n, 1 / l); } return [0, 1, 0]; };
    for (let i = 0; i <= nu; i++) { P.push([]); for (let j = 0; j <= nv; j++) { const u = u0 + (u1 - u0) * i / nu, v = v0 + (v1 - v0) * j / nv, n = nrm(u, v), p = S(u, v); P[i].push([off ? add(p, mul(n, off)) : p, n]); } }
    const three = (A, C, D) => { const n = cross(sub(C[0], A[0]), sub(D[0], A[0])); if (n[0] * n[0] + n[1] * n[1] + n[2] * n[2] > 1e-18) for (const [p, m] of [A, C, D]) O.push(p[0], p[1], p[2], m[0], m[1], m[2], col[0], col[1], col[2], k || 0); };
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { three(P[i][j], P[i + 1][j], P[i + 1][j + 1]); three(P[i][j], P[i + 1][j + 1], P[i][j + 1]); }
  }
  const pw = (x, e) => Math.sign(x) * Math.pow(Math.abs(x), e), PI = Math.PI;
  // a round or oval bar from a to b; a turned shape from a list of [height, radius]; a cushion: a box with round edges (e small) or a ball (e = 1)
  const tube = (O, a, b, r0, r1, col, n, k, flat) => { const d = norm(sub(b, a)), p = norm(cross(d, Math.abs(d[1]) > 0.9 ? [0, 0, 1] : [0, 1, 0])), q = cross(d, p); skin(O, (u, v) => { const r = r0 + (r1 - r0) * u; return add(add(a, mul(sub(b, a), u)), add(mul(p, r * Math.cos(v)), mul(q, r * (flat || 1) * Math.sin(v)))); }, 0, 1, 0, TAU, 1, n, col, k); };
  const lathe = (O, x, y, z, L, col, n, k) => { for (let i = 0; i + 1 < L.length; i++) skin(O, (u, v) => { const r = L[i][1] + (L[i + 1][1] - L[i][1]) * u; return [x + r * Math.cos(v), y + L[i][0] + (L[i + 1][0] - L[i][0]) * u, z + r * Math.sin(v)]; }, 0, 1, 0, TAU, 1, n, col, k); };
  const pill = (O, c, h, e, nu, nv, col, k) => skin(O, (u, v) => { const r = pw(Math.cos(u), e); return [c[0] + h[0] * r * pw(Math.cos(v), e), c[1] + h[1] * pw(Math.sin(u), e), c[2] + h[2] * r * pw(Math.sin(v), e)]; }, -PI / 2, PI / 2, PI / 4, PI / 4 + TAU, nu, nv, col, k);
  // a deckhouse: round edges, a roof with camber; w and h give its half width and height along the boat, y its foot; v runs from side to side
  const hump = (w, h, y, e) => (x, v) => { const s = pw(Math.sin(v), e), c = Math.pow(Math.max(0, Math.cos(v)), e); return [x, y(x) + h(x) * c * (1 + 0.12 * (1 - s * s)), w(x) * s]; };
  // the angle on such a house at which the wall has reached the part f of its height
  const upTo = (f, e) => Math.acos(Math.pow(f, 1 / e));
  const TEAKY = -2, SHINY = -3; // kinds for the shader: planks along the boat, and metal or glass that mirrors the sky
  const HOUSE = hump((x) => 1.16 * Math.pow(1 - 0.98 * clamp((x - 0.7) / 2.12, 0, 1) ** 2.4, 0.5), (x) => 0.62 * Math.pow(1 - clamp((x - 1.2) / 1.62, 0, 1) ** 2, 0.7), (x) => deckY(x) - 0.03, 0.34);
  // The yacht. lod 0: the one you sail; 1: another one near by; 2: far away, or lying in the harbour.
  function boatMesh(lod) {
    lod = lod || 0; const T = [], IN = [], by = (a, b, c) => [a, b, c][lod], near = lod < 1, some = lod < 2;
    const NAVY = rgb('#1C3A4F'), DECK = rgb('#EFEBDF'), TEAK = rgb('#B98F5C'), LTEAK = rgb('#CBAA78'), WHITE = rgb('#F4F2EC'), GLASS = rgb('#1D3040'), METAL = rgb('#A9B4BA'), LEAD = rgb('#4A5A66'), BLUE = rgb('#3E5C6E'), SEAT = rgb('#D8DCD8'), BLACK = rgb('#2A343C');
    const XS = []; for (let x = -7.5; x < 7.49; x += by(0.3, 0.75, 1.5)) XS.push(+x.toFixed(3)); XS.push(7.5); for (const c of [CK.x0, CK.x1]) if (!XS.includes(c)) XS.push(c); XS.sort((a, b) => a - b);
    // The hull: full topsides that lean in a little towards the deck. At the stern the upper part stands further forward, which leaves a platform to step on.
    const PLAT = 0.66, cut = (y) => 0.3 * clamp((y - PLAT) / 0.04, 0, 1), aft = (x, y) => x + clamp((-6.4 - x) / 1.1, 0, 1) * (0.08 + cut(y)), NVV = by(14, 5, 4);
    const hull = (sd) => (x, v) => { x = clamp(x, -7.5, 7.5); const a = clamp(v, 0, 1) * PI / 2, y0 = botY(x), y = y0 + (deckY(x) - y0) * (1 - Math.pow(Math.sin(a), 1.1)); return [aft(x, y), y, sd * halfB(x) * Math.pow(Math.max(0, Math.cos(a)), 0.7) * (1 + 0.015 * Math.sin(Math.min(PI, a * 4.5)))]; };
    for (const sd of [-1, 1]) { const H = hull(sd); skin(T, (i, v) => { const q = clamp(Math.floor(i), 0, XS.length - 2); return H(XS[q] + (XS[q + 1] - XS[q]) * (i - q), v); }, 0, XS.length - 1, 0, 1, XS.length - 1, NVV, NAVY, 1);
      if (some) for (let i = 1; i + 1 < XS.length; i++) skin(T, (x, v) => { const y = deckY(x) - 0.13 - 0.035 * v; let lo = 0, hi = 0.6; for (let n = 0; n < 12; n++) { const m = (lo + hi) / 2; if (H(x, m)[1] > y) lo = m; else hi = m; } const p = H(x, lo); return [p[0], p[1], p[2] + sd * 0.012]; }, XS[i], Math.min(XS[i + 1], 7.2), 0, 1, 1, 1, rgb('#E2C98F')); }
    const rim = (v) => { const p = hull(1)(-7.5, v); return [p[1], p[2]]; };
    skin(T, (v, q) => { const [y, z] = rim(v); return [-7.5 + cut(y) + 0.08 * q * q, y, z * q]; }, 0, 1, -1, 1, by(24, 8, 6), by(8, 3, 2), NAVY, 1);
    if (some) { const z = 1.45, y = PLAT + 0.012; quad(T, [-7.47, y, -z], [-7.2, y, -z], [-7.2, y, z], [-7.47, y, z], TEAK, null, TEAKY); }
    // the deck, planked inside a painted edge, with the cockpit left open
    const D = (x, z) => [aft(x, deckY(x)), deckY(x), z]; skin(T, (u, q) => [-7.12 - 0.08 * u * (1 - q * q), deckY(-7.5), q * halfB(-7.5)], 0, 1, -1, 1, 1, by(8, 3, 2), DECK);
    for (let i = 0; i + 1 < XS.length; i++) {
      const a = XS[i], b = XS[i + 1], A = halfB(a), E = halfB(b), open = a >= CK.x0 && b <= CK.x1, m = some ? 0.14 : 0, A1 = Math.max(0, A - m), E1 = Math.max(0, E - m);
      if (m) for (const s of [-1, 1]) quad(T, D(a, s * A1), D(b, s * E1), D(b, s * E), D(a, s * A), DECK, null);
      if (open) for (const s of [-1, 1]) quad(T, D(a, s * CK.z), D(b, s * CK.z), D(b, s * E1), D(a, s * A1), LTEAK, null, TEAKY);
      else if (A1 + E1 > 0.01) { if (E1 < 0.001) tri(T, D(a, -A1), D(b, 0), D(a, A1), LTEAK, null, TEAKY); else quad(T, D(a, -A1), D(b, -E1), D(b, E1), D(a, A1), LTEAK, null, TEAKY); }
    }
    // the cockpit: a round coaming, inner walls, floor and two benches. The inside goes in its own list, so a test can count its pixels.
    const top = deckY(CK.x1) + CK.top, { x0, x1, z, floor } = CK, CP = [[0, top], [0.04, top + 0.02], [0.1, top + 0.012], [0.16, top - 0.06], [0.2, top - 0.2], [0.24, deckY(x0) - 0.05]], CC = [[x1, z, 0], [x0, z, 1], [x0, -z, 2], [x1, -z, 3]], nc = by(4, 3, 1);
    const RIM = []; for (const [cx, cz, q] of CC) for (let i = 0; i <= nc; i++) RIM.push([cx, cz, (q + i / nc) * PI / 2]); RIM.push(RIM[0]);
    const ring = (i, j) => { const [cx, cz, a] = RIM[i], [o, y] = CP[j]; return [cx + o * Math.cos(a), y, cz + o * Math.sin(a)]; }, slope = (i, j) => { const a = RIM[i][2], p = CP[Math.max(0, j - 1)], q = CP[Math.min(5, j + 1)], l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [(p[1] - q[1]) / l * Math.cos(a), (q[0] - p[0]) / l, (p[1] - q[1]) / l * Math.sin(a)]; };
    for (let i = 0; i + 1 < RIM.length; i++) for (let j = 0; j < 5; j++) quad(T, ring(i, j), ring(i + 1, j), ring(i + 1, j + 1), ring(i, j + 1), WHITE, [slope(i, j), slope(i + 1, j), slope(i + 1, j + 1), slope(i, j + 1)]);
    for (const s of [-1, 1]) quad(IN, [x0, floor, s * z], [x1, floor, s * z], [x1, top, s * z], [x0, top, s * z], WHITE, null);
    for (const x of [x0, x1]) quad(IN, [x, floor, -z], [x, floor, z], [x, top, z], [x, top, -z], WHITE, null);
    quad(IN, [x0, floor, -z], [x1, floor, -z], [x1, floor, z], [x0, floor, z], TEAK, null, TEAKY);
    for (const s of [-1, 1]) { const p = s * z, q = s * 0.6, y = floor + 0.42, X = x0 + 1.5; quad(IN, [X, floor, q], [x1, floor, q], [x1, y, q], [X, y, q], WHITE, null); quad(IN, [X, floor, p], [X, floor, q], [X, y, q], [X, y, p], WHITE, null); quad(IN, [X, y, p], [x1, y, p], [x1, y, q], [X, y, q], TEAK, null, TEAKY);
      if (some) for (const c of [0, 1]) { pill(IN, [X + 0.6 + c * 1.14, y + 0.05, s * 0.86], [0.55, 0.06, 0.24], 0.3, by(6, 3), by(20, 8), SEAT); if (near) pill(IN, [X + 0.6 + c * 1.14, y + 0.3, s * 1.09], [0.53, 0.17, 0.05], 0.3, 6, 20, SEAT); } }
    // the deckhouse with framed windows, the way below, a hatch, handrails
    const e = 0.34, NA = by(24, 12, 8), roof = (x, z) => { const w = HOUSE(x, PI / 2)[2]; return HOUSE(x, Math.asin(Math.pow(Math.min(1, Math.abs(z) / w), 1 / e)))[1]; };
    skin(T, HOUSE, -2.2, 1.2, -PI / 2, PI / 2, by(4, 2, 1), NA, WHITE); skin(T, (q, v) => HOUSE(1.2 + 1.62 * Math.sin(q), v), 0, PI / 2, -PI / 2, PI / 2, by(10, 6, 3), NA, WHITE);
    skin(T, (q, v) => { const p = HOUSE(-2.2, v), c = deckY(-2.2); return [-2.2, c + (p[1] - c) * q, p[2] * q]; }, 0, 1, -PI / 2, PI / 2, 1, NA, WHITE);
    const pane = (x0, x1, f0, f1) => { for (const s of [-1, 1]) { const a = upTo(f0, e), b = upTo(f1, e), g = 0.035; if (some) skin(T, HOUSE, x0 - g, x1 + g, s * (a + 0.03), s * (b - 0.06), 3, 3, METAL, SHINY, s * 0.008); skin(T, HOUSE, x0, x1, s * a, s * b, by(4, 3, 1), by(4, 3, 2), GLASS, SHINY, s * 0.018); } };
    if (some) { pane(-1.85, -0.8, 0.42, 0.8); pane(-0.6, 0.45, 0.42, 0.8); pane(0.65, 1.5, 0.42, 0.8); } else pane(-1.8, 1.4, 0.42, 0.8);
    if (some) {
      box(T, -2.24, -2.2, deckY(-2.2) + 0.1, roof(-2.2, 0.3) - 0.05, -0.33, 0.33, TEAK); pill(T, [-1.75, roof(-1.75, 0) + 0.02, 0], [0.5, 0.045, 0.4], 0.25, by(4, 3), by(20, 8), WHITE);
      for (const [x, w] of [[-0.3, 0.3], [2.05, 0.24]]) { const y = roof(x, 0), t = (roof(x + 0.1, 0) - roof(x - 0.1, 0)) / 0.2, tilt = (O) => { for (let i = 0; i < O.length; i += NF) O[i + 1] += (O[i] - x) * t; T.push(...O); }, A = []; pill(A, [x, y + 0.01, 0], [w + 0.04, 0.04, w + 0.04], 0.25, by(4, 3), by(20, 8), METAL, SHINY); pill(A, [x, y + 0.025, 0], [w, 0.045, w], 0.25, by(4, 3), by(20, 8), GLASS, SHINY); tilt(A); }
      { const x = 3.9, y = deckY(x); pill(T, [x, y + 0.03, 0], [0.36, 0.05, 0.36], 0.25, by(4, 3), by(20, 8), METAL, SHINY); pill(T, [x, y + 0.05, 0], [0.31, 0.055, 0.31], 0.25, by(4, 3), by(20, 8), GLASS, SHINY); }
      if (near) for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const p = (k) => { const x = -1.6 + k * 0.62; return [x, roof(x, 0.72) + 0.09, s * 0.72]; }; tube(T, p(i), p(i + 1), 0.018, 0.018, TEAK, 6); tube(T, p(i), add(p(i), [0, -0.1, 0]), 0.015, 0.02, TEAK, 5); }
    }
    // the rig: an oval mast, two pairs of swept spreaders, shrouds and stays
    const oval = (y0, y1, a, b) => skin(T, (u, v) => { const k = a + (b - a) * u; return [1.15 + 0.125 * k * Math.cos(v), y0 + (y1 - y0) * u, 0.08 * k * Math.sin(v)]; }, 0, 1, 0, TAU, 1, by(16, 8, 4), METAL, SHINY);
    oval(1.2, 17, 1, 1); oval(17, 20, 1, 0.65); if (some) box(T, 1.03, 1.27, 19.98, 20, -0.05, 0.05, METAL);
    const wire = (a, b, r) => rod(T, a, b, r || 0.011, LEAD), tip = [[8.4, 1.0], [13.9, 0.8]], TOP = [1.12, 19.4, 0];
    wire(RIG.tack, RIG.head, 0.016); wire([-6.95, deckY(-7), 0], [1.05, 19.9, 0]);
    for (const s of [-1, 1]) { let p = [0.8, deckY(0.8), s * 1.98]; for (const [y, w] of tip) { const q = [0.82, y + 0.06, s * w]; tube(T, [1.15, y, s * 0.05], q, 0.075, 0.045, METAL, by(8, 6, 4), SHINY, 0.3); wire(p, q); p = q; } wire(p, TOP); if (some) { wire([0.55, deckY(0.6), s * 1.95], [1.1, 8.3, s * 0.06]); wire([0.82, 8.46, s * 1], [1.1, 13.8, s * 0.05]); } }
    if (near) { rod(T, [1.2, 20, 0], [1.2, 20.35, 0], 0.008, BLACK); box(T, 1.05, 1.4, 20.34, 20.37, -0.01, 0.01, BLACK); tube(T, [1.28, 1.95, 0], [1.28, 2.1, 0], 0.05, 0.05, BLACK, 8); pill(T, [1.45, 9.6, 0], [0.24, 0.12, 0.24], 0.7, 8, 14, WHITE); }
    // the pedestal of the wheel, with the compass on top and a rail to hold on to
    { const x = WHEEL.x + 0.2, h = WHEEL.y - floor; lathe(T, x, floor, 0, [[0, 0.17], [0.05, 0.12], [h - 0.1, 0.085], [h + 0.03, 0.12], [h + 0.09, 0.12], [h + 0.1, 0]], WHITE, by(16, 8, 5)); if (some) pill(T, [x, WHEEL.y + 0.1, 0], [0.09, 0.085, 0.09], 1, by(8, 5), by(14, 8), BLACK, SHINY); if (near) { const R = [[0, floor, 0.2], [0, WHEEL.y - 0.05, 0.2], [0, WHEEL.y + 0.2, 0.13], [0, WHEEL.y + 0.24, 0]]; for (const s of [-1, 1]) for (let i = 0; i < 3; i++) tube(T, [x + 0.17, R[i][1], s * R[i][2]], [x + 0.17, R[i + 1][1], s * R[i + 1][2]], 0.015, 0.015, METAL, 6, SHINY); } }
    // the keel: a wing under water, thick in front and thin behind, with the ballast in a bulb at its foot; and the strut of the propeller shaft
    const foil = (v) => { const c = (1 - Math.cos(v)) / 2; return [c, Math.sign(Math.sin(v)) * 2.6 * (0.2969 * Math.sqrt(c) - 0.126 * c - 0.3516 * c * c + 0.2843 * c ** 3 - 0.1015 * c ** 4)]; };
    skin(T, (u, v) => { const [c, t] = foil(v), a = 1.0 + 0.35 * u, b = -0.75 - 0.15 * u; return [a + (b - a) * c, -2.1 + 1.5 * u, 0.17 * (1 + 0.15 * u) * t]; }, 0, 1, 0.001, TAU - 0.001, 1, by(20, 10, 6), LEAD);
    skin(T, (u, v) => { const c = (1 - Math.cos(u)) / 2, r = 0.26 * Math.pow(Math.sin(u), 0.8) * (1.12 - 0.35 * c); return [1.75 - 3.45 * c, -2.04 + r * Math.cos(v), r * Math.sin(v)]; }, 0, PI, 0, TAU, by(14, 6, 4), by(14, 6, 5), LEAD);
    if (some) { box(T, -4.15, -3.95, -0.98, -0.35, -0.03, 0.03, LEAD); tube(T, [-4.5, -0.95, 0], [-2.6, -0.62, 0], 0.03, 0.03, METAL, 8, SHINY); }
    // on deck: winches, cleats, guard rails round the edge, pulpit and pushpit, the tracks of the genoa, the bow roller and the raised rim of the deck
    const onDeck = (x, z, y) => [x, deckY(x) + y, z], DK = (x) => halfB(x) - 0.1, bar = (a, b, r) => some ? tube(T, a, b, r, r, METAL, by(6, 4), SHINY) : rod(T, a, b, r, METAL);
    for (const sd of [-1, 1]) {
      if (some) {
        for (const [x, k] of [[-2.9, 1.15], [-4.7, 0.95]]) lathe(T, x, deckY(x) - 0.01, sd * 1.6, [[0, 0.13], [0.05, 0.12], [0.07, 0.085], [0.17, 0.075], [0.22, 0.1], [0.25, 0.095], [0.26, 0]].map(([h, r]) => [h * k, r * k]), METAL, by(14, 6), SHINY);
        if (near) for (const x of [-6.6, 1.5, 6.2]) { const p = onDeck(x, sd * (DK(x) - 0.1), 0.07); tube(T, add(p, [-0.13, 0, 0]), add(p, [0.13, 0, 0]), 0.018, 0.018, METAL, by(6, 4), SHINY); box(T, x - 0.05, x + 0.05, p[1] - 0.08, p[1], p[2] - 0.02, p[2] + 0.02, METAL); }
        box(T, -1.9, 0.3, deckY(-0.8) - 0.03, deckY(-0.8) + 0.045, sd * 1.68 - 0.02, sd * 1.68 + 0.02, BLACK); box(T, 6.85, 7.44, deckY(7.1) - 0.05, deckY(7.1) + 0.1, 0.14 + sd * 0.08 - 0.008, 0.14 + sd * 0.08 + 0.008, METAL);
      }
      const P = by([-6.9, -5.2, -3.4, -1.6, 0.2, 2, 3.8, 5.4, 6.6], [-6.9, -5.2, -3.4, -1.6, 0.2, 2, 3.8, 5.4, 6.6], [-6.9, -2, 2.4, 6.6]); for (let i = 0; i < P.length; i++) { const a = P[i], z = sd * DK(a); bar(onDeck(a, z, 0), onDeck(a, z, 0.62), 0.014); if (near) lathe(T, a, deckY(a), z, [[0, 0.04], [0.025, 0.035], [0.08, 0.018]], METAL, 8, SHINY); if (i) { const b = P[i - 1], n = near ? 3 : 1; for (const h of some ? [0.32, 0.61] : [0.61]) for (let j = 0; j < n; j++) { const c = b + (a - b) * j / n, d = b + (a - b) * (j + 1) / n; rod(T, onDeck(c, sd * DK(c), h), onDeck(d, sd * DK(d), h), 0.006, METAL); } } }
      if (some) { bar(onDeck(6.6, sd * DK(6.6), 0.62), onDeck(7.38, sd * 0.1, 0.7), 0.016); bar(onDeck(7.38, sd * 0.1, 0.7), onDeck(7.38, 0, 0.7), 0.016); bar(onDeck(7.15, sd * 0.12, 0), onDeck(7.38, sd * 0.1, 0.7), 0.014); for (const h of [0.32, 0.62]) bar(onDeck(-6.9, sd * DK(-6.9), h), onDeck(-7.0, sd * 0.5, h), 0.015); bar(onDeck(-7.0, sd * 0.5, 0), onDeck(-7.0, sd * 0.5, 0.62), 0.015); }
      if (some) for (let i = 0; i + 1 < XS.length; i++) { const a = XS[i], b = XS[i + 1], r = (x, o, y) => [aft(x, deckY(x)), deckY(x) + y, sd * (halfB(x) - o)]; if (b < 7.3) for (const [o, y, p, q] of [[0.005, 0, 0.012, 0.06], [0.012, 0.06, 0.05, 0.06], [0.05, 0.06, 0.055, 0]]) quad(T, r(a, o, y), r(b, o, y), r(b, p, q), r(a, p, q), TEAK); }
    }
    // The lid: a sheet over the cockpit that is never seen. It is drawn into the depth buffer only, after the boat and before
    // the sea, so water that lies lower than the coaming cannot show inside the boat, however she heels or pitches.
    const lid = [[x0, top, -z], [x1, top, -z], [x1, top, z], [x0, top, -z], [x1, top, z], [x0, top, z]].flatMap((p) => [...p, 0, 1, 0, 1, 1, 1, 0]);
    const plain = [...T, ...IN]; skin(plain, (u, v) => [1 - 5.6 * u, 3.12 + (0.2 - 0.06 * u) * Math.sin(v), 0.13 * Math.cos(v)], 0, 1, 0, TAU, 1, 6, BLUE); // her sail is stowed on the boom under a cover
    return { out: T, inside: IN, lid, plain };
  }
  // The crew: one at the wheel, and one who sits on the high side (sd: which side). Plain round shapes, seen from some way off.
  function crewMesh(sd) {
    const O = [], SKIN = rgb('#D9A47C'), RED = rgb('#C8452F'), NAVY = rgb('#22384A'), HAIR = rgb('#4A3524'), YEL = rgb('#E8B23A'), BOOT = rgb('#E9E4D6');
    const limb = (p, r, col, arm) => { if (arm) pill(O, p[0], [r * 1.25, r * 1.2, r * 1.25], 1, 3, 6, col); for (let i = 0; i + 1 < p.length; i++) { tube(O, p[i], p[i + 1], r * (1 - 0.12 * i), r * (0.88 - 0.12 * i), col, 6); pill(O, p[i + 1], arm && i ? [0.05, 0.045, 0.045] : [r * 0.9, r * 0.9, r * 0.9], 1, 3, 6, arm && i ? SKIN : col); } };
    const body = (x, y, z, col, vest, lean) => { pill(O, [x, y + 0.3, z], [0.14, 0.33, 0.2], 0.75, 5, 9, col); pill(O, [x + 0.01, y + 0.36, z], [0.17, 0.2, 0.21], 0.6, 4, 9, vest); tube(O, [x, y + 0.6, z], [x + lean * 0.3, y + 0.72, z], 0.055, 0.05, SKIN, 6); const h = [x + lean * 0.4, y + 0.82, z]; pill(O, h, [0.105, 0.125, 0.09], 1, 5, 8, SKIN); pill(O, add(h, [-0.015, 0.045, 0]), [0.115, 0.1, 0.1], 0.9, 3, 8, sd ? HAIR : BOOT); if (!sd) pill(O, add(h, [0.1, 0.035, 0]), [0.08, 0.012, 0.07], 0.8, 3, 8, BOOT); };
    if (!sd) { // standing behind the wheel with both hands on it
      const x = -5.78, y = CK.floor; for (const s of [-1, 1]) { limb([[x, y + 0.86, s * 0.09], [x + 0.05, y + 0.46, s * 0.13], [x - 0.02, y + 0.06, s * 0.15]], 0.085, NAVY); pill(O, [x + 0.05, y + 0.05, s * 0.15], [0.14, 0.05, 0.055], 0.6, 3, 6, BOOT); limb([[x, y + 1.38, s * 0.2], [x + 0.16, y + 1.14, s * 0.34], [WHEEL.x - 0.03, WHEEL.y + 0.36, s * 0.4]], 0.055, RED, 1); }
      body(x, y + 0.82, 0, RED, NAVY, 0.1);
    } else {
      const x = -3.75, y = CK.floor + 0.55, z = sd * 0.88; for (const s of [-1, 1]) { limb([[x + s * 0.09, y + 0.06, z], [x + s * 0.13, y + 0.1, z - sd * 0.42], [x + s * 0.13, CK.floor + 0.06, z - sd * 0.44]], 0.085, NAVY); pill(O, [x + s * 0.13, CK.floor + 0.05, z - sd * 0.5], [0.055, 0.05, 0.13], 0.6, 3, 6, BOOT); }
      limb([[x + 0.2, y + 0.55, z], [x + 0.36, y + 0.3, z], [x + 0.3, y + 0.14, z - sd * 0.28]], 0.055, YEL, 1); limb([[x - 0.2, y + 0.55, z], [x - 0.42, y + 0.4, z + sd * 0.12], [x - 0.6, y + 0.52, z + sd * 0.26]], 0.055, YEL, 1); body(x, y, z, YEL, RED, 0);
    }
    return O;
  }
  // ---------------- the parts that move: sails, boom, wheel and rudder, worked out anew for every frame (about 1500 triangles)
  const reefed = (V) => areas({ up: 1, reef: V.reef });
  // A point of a sail: s from the front edge (0) to the back (1), v from the foot (0) to the head (1). The cloth follows its
  // boom or sheet, opens a little towards the top, curves to leeward when it is full and shakes when it flaps.
  function sailPoint(V, jib, s, v, A) {
    A = A || reefed(V); const k = jib ? A[1] / B.genoa * V.up : Math.sqrt(A[0] / B.main), b = jib ? V.bJ : V.bM, fl = jib ? V.flapJ : V.flapM, side = clamp((jib ? V.jib : V.boom) / 0.1, -1, 1);
    const a = (jib ? V.jib : V.boom) + side * (jib ? 0.2 : 0.16) * v * Math.abs(b), c = jib ? RIG.foot * k * Math.pow(1 - v, 1.05) + 0.06 : RIG.boom * 0.97 * k * Math.pow(1 - v, 0.82) + 0.1, sa = Math.sin(a), ca = Math.cos(a);
    const out = c * (0.12 * b * 4 * s * (1 - s) * (1.3 - 0.6 * s) * (jib ? 1 : Math.min(1, 0.3 + v * 4)) + (STILL ? 0.02 : 0.055) * fl * s * Math.sin(9 * s + 5 * v - (STILL ? 0 : 15) * V.t) * (jib ? 1 : Math.min(1, 0.2 + v * 4)));
    const o = jib ? [RIG.tack[0] + (RIG.head[0] - RIG.tack[0]) * v, RIG.tack[1] + (RIG.head[1] - RIG.tack[1]) * v + 0.1 * s * (1 - v)] : [RIG.x, RIG.y + 0.06 + RIG.luff * k * Math.max(V.up, 0.015) * v];
    return [o[0] - c * s * ca - sa * out, o[1], c * s * sa - ca * out];
  }
  const CLOTH = rgb('#F6F3EA'), ALU = rgb('#B6C0C5'), DARK = rgb('#3A4A56'), LINE = rgb('#E7E2D2'), COVER = rgb('#3E5C6E');
  const WHEELS = [];
  function wheelMesh(far) { // round the origin; one spoke is marked: up means rudder straight
    if (WHEELS[far]) return WHEELS[far]; const L = [], r = WHEEL.r - 0.02; skin(L, (u, v) => { const q = r + 0.02 * Math.cos(v); return [0.02 + 0.02 * Math.sin(v), q * Math.cos(u), q * Math.sin(u)]; }, 0, TAU, 0, TAU, far ? 8 : 28, far ? 3 : 6, DARK);
    if (!far) for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; tube(L, [0.02, 0, 0], [0.02, r * Math.cos(a), r * Math.sin(a)], 0.018, 0.012, i ? ALU : rgb('#D9742B'), 5); }
    return (WHEELS[far] = new Float32Array(L));
  }
  function moving(V, O, under) {
    const NS = V.far > 1 ? 4 : 9, NH = V.far > 1 ? 6 : 13; let n = 0; const put = (p, m, c, k) => { O[n++] = p[0]; O[n++] = p[1]; O[n++] = p[2]; O[n++] = m[0]; O[n++] = m[1]; O[n++] = m[2]; O[n++] = c[0]; O[n++] = c[1]; O[n++] = c[2]; O[n++] = k; };
    const four = (a, b, c, d, col) => { const m = norm(cross(sub(b, a), sub(d, a))); for (const p of [a, b, c, a, c, d]) put(p, m, col, 0); };
    for (const jib of [0, 1]) {
      if (V.up < 0.02) continue; const Q = [], N = [], ar = reefed(V); for (let i = 0; i <= NS; i++) { Q.push([]); N.push([]); for (let j = 0; j <= NH; j++) Q[i].push(sailPoint(V, jib, i / NS, j / NH, ar)); }
      for (let i = 0; i <= NS; i++) for (let j = 0; j <= NH; j++) N[i].push(norm(cross(sub(Q[Math.min(NS, i + 1)][j], Q[Math.max(0, i - 1)][j]), sub(Q[i][Math.min(NH, j + 1)], Q[i][Math.max(0, j - 1)]))));
      for (let i = 0; i < NS; i++) for (let j = 0; j < NH; j++) for (const [x, y] of [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]) put(Q[x][y], N[x][y], CLOTH, 2 + y / NH * 0.9);
    }
    // telltales: wool threads on both sides of the genoa. They stream back while the air flows along the cloth and dance when it does not.
    if (V.up > 0.9) for (const v of [0.18, 0.36, 0.54]) for (const sd of [-1, 1]) { const a = sailPoint(V, 1, 0.16, v), b = sailPoint(V, 1, 0.3, v), d = norm(sub(b, a)), m = norm(cross(d, [0, 1, 0])), f = V.flapJ, w = (q) => add(add(a, mul(m, sd * 0.05)), add(mul(d, 0.55 * q), [0, q * f * (STILL ? -0.3 : 0.28 * Math.sin(V.t * 19 + v * 30 + sd)), 0])), e = [0, 0.022, 0]; four(sub(w(0), e), sub(w(1), e), add(w(1), e), add(w(0), e), sd < 0 ? rgb('#C43A2A') : rgb('#1E7F56')); }
    // the propeller
    for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + (V.spin || 0), c = Math.cos(a), q = Math.sin(a), P = (k, w, x) => [-4.55 + x, -0.96 + k * c - w * q, k * q + w * c]; four(P(0.03, -0.04, 0), P(0.3, -0.09, 0.05), P(0.3, 0.09, -0.05), P(0.03, 0.04, 0), rgb('#B98A3C')); }
    // under water: specks that hang still, so the boat's way past them can be seen
    if (under) { const A = axes(V), w = 22, m = (v) => v - w * Math.floor(v / w); for (let i = 0; i < 90; i++) { const q = [m(i * 7.31 - V.p[0]) - w / 2, -0.8 - (i * 3.7) % 7 - V.p[1], m(i * 12.17 - V.p[2]) - w / 2]; if (n + 60 > O.length) break; const l = [dot(q, A.f), dot(q, A.u), dot(q, A.s)]; if (Math.abs(l[0]) < 7.5 && Math.abs(l[2]) < 2.3 && l[1] > -2.4 || Math.hypot(l[0] + 6.5, l[2] - 8.5) < 4) continue; const e = 0.02 + 0.012 * (i % 3); four([l[0] - e, l[1] - e, l[2]], [l[0] + e, l[1] - e, l[2]], [l[0] + e, l[1] + e, l[2]], [l[0] - e, l[1] + e, l[2]], rgb('#E8F2EC')); } }
    // round things that move: pts gives the places of ring i, corner j; and a rope of two crossed strips
    const round = (ni, nj, f, col, k) => { const q = [], m = []; for (let i = 0; i <= ni; i++) { q.push([]); for (let j = 0; j <= nj; j++) q[i].push(f(i, j)); } const g = (i, j) => norm(cross(sub(q[Math.min(ni, i + 1)][j], q[Math.max(0, i - 1)][j]), sub(q[ni > 1 ? clamp(i, 1, ni - 1) : i][j === nj ? 1 : j + 1], q[ni > 1 ? clamp(i, 1, ni - 1) : i][j ? j - 1 : nj - 1]))); for (let i = 0; i <= ni; i++) { m.push([]); for (let j = 0; j <= nj; j++) m[i].push(g(i, j)); } for (let i = 0; i < ni; i++) for (let j = 0; j < nj; j++) for (const [x, y] of [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]) put(q[x][y], m[x][y], col, k || 0); };
    const rope = (a, b, r, col) => { const d = norm(sub(b, a)), p = mul(norm(cross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), r), q = cross(d, p); for (const o of [p, q]) four(sub(a, o), add(a, o), add(b, o), sub(b, o), col); };
    const block = (p) => round(2, 6, (i, j) => { const a = j / 6 * TAU, r = i === 1 ? 0.055 : 0; return add(p, [r * Math.cos(a), r * Math.sin(a), (i - 1) * 0.035]); }, DARK, SHINY);
    // the boom, oval; with the sail stowed on it under a cover when it is down, and the genoa rolled up on its stay
    const ca = Math.cos(V.boom), sa = Math.sin(V.boom), bm = (d, y, w) => [RIG.x - d * ca - w * sa, RIG.y + y, d * sa - w * ca], L = RIG.boom + 0.15, nb = V.far ? 5 : 8;
    round(3, nb, (i, j) => { const a = j / nb * TAU, r = i % 3 ? 1 : 0; return bm(i < 2 ? 0 : L, -0.1 + r * 0.12 * Math.sin(a), r * 0.075 * Math.cos(a)); }, ALU, SHINY);
    if (V.up < 0.35) round(4, 8, (i, j) => { const a = j / 8 * TAU, r = [0, 1, 0.9, 0.75, 0][i]; return bm([0.05, 0.1, 2.6, L - 0.2, L - 0.15][i], 0.1 + r * 0.2 * Math.sin(a), r * 0.13 * Math.cos(a)); }, COVER);
    if (V.up < 0.1) round(3, 6, (i, j) => { const a = j / 6 * TAU, r = [0.02, 0.085, 0.05, 0.02][i], v = [0.02, 0.05, 0.6, 0.97][i], p = add(RIG.tack, mul(sub(RIG.head, RIG.tack), v)); return add(p, [r * Math.cos(a), 0, r * Math.sin(a)]); }, CLOTH);
    if (!V.far) {
      // the vang holds the boom down; the mainsheet runs through blocks to the deck behind the cockpit
      rope(bm(1.7, -0.2, 0), [1.0, 1.95, 0], 0.025, ALU); block(bm(1.7, -0.24, 0));
      const q = bm(L - 0.25, -0.27, 0), g = [-6.62, 1.2, 0]; block(q); block(g); for (const o of [-0.04, 0, 0.04]) rope(add(q, [0, 0, o]), add(g, [0, 0, o]), 0.009, LINE); four([-6.64, 1.13, -0.75], [-6.58, 1.13, -0.75], [-6.58, 1.13, 0.75], [-6.64, 1.13, 0.75], DARK);
      // the working sheet of the genoa: from its corner to a block on the side deck and on to the winch
      if (V.up > 0.6) { const c = sailPoint(V, 1, 1, 0.004), s = c[2] < 0 ? -1 : 1, k = [clamp(c[0] - 1.6, -1.8, 0.2), deckY(-0.8) + 0.12, s * 1.68], w = [-2.9, deckY(-2.9) + 0.14, s * 1.7]; block(k); rope(c, k, 0.011, LINE); rope(k, w, 0.011, LINE); round(1, 8, (i, j) => { const a = j / 8 * TAU; return [-2.9 + 0.1 * Math.cos(a), w[1] - 0.05 + 0.08 * i, s * 1.6 + 0.1 * Math.sin(a)]; }, LINE); }
    }
    // the wheel turns about two thirds of a turn to each side; its top goes the way the bow will go
    // (it is made once and then only turned)
    const W = wheelMesh(V.far ? 1 : 0), R = V.rud / P.rud.max * 4.2, cR = Math.cos(R), sR = Math.sin(R);
    for (let i = 0; i < W.length; i += NF) { O[n] = WHEEL.x + W[i]; O[n + 1] = WHEEL.y + W[i + 1] * cR - W[i + 2] * sR; O[n + 2] = W[i + 2] * cR + W[i + 1] * sR; O[n + 3] = W[i + 3]; O[n + 4] = W[i + 4] * cR - W[i + 5] * sR; O[n + 5] = W[i + 5] * cR + W[i + 4] * sR; for (let k = 6; k < NF; k++) O[n + k] = W[i + k]; n += NF; }
    // the rudder turns on its stock; its back edge swings to the side she turns to
    const cr = Math.cos(V.rud), sr = Math.sin(V.rud), rp = (d, y, z) => [-5.8 - d * cr - z * sr, y, d * sr - z * cr]; for (const z of [-0.05, 0.05]) four(rp(-0.15, 0.05, z), rp(0.5, 0.05, z), rp(0.42, -1.7, z), rp(-0.1, -1.7, z), LEADC); four(rp(0.5, 0.05, -0.05), rp(0.5, 0.05, 0.05), rp(0.42, -1.7, 0.05), rp(0.42, -1.7, -0.05), LEADC); four(rp(-0.1, -1.7, -0.05), rp(0.42, -1.7, -0.05), rp(0.42, -1.7, 0.05), rp(-0.1, -1.7, 0.05), LEADC);
    return n / NF;
  }
  // ---------------- the aids, when they are switched on: streaks that drift with the true wind, and arrows for the forces
  const AIDS = 12000, ORANGE = rgb('#F08A24'), BLUE = rgb('#4FB3E8'), LIME = rgb('#7BC950');
  function aids(V, eye, O) {
    let n = 0; const A = axes(V), put = (p, c) => { O[n++] = p[0]; O[n++] = p[1]; O[n++] = p[2]; O[n++] = 0; O[n++] = 1; O[n++] = 0; O[n++] = c[0]; O[n++] = c[1]; O[n++] = c[2]; O[n++] = 3; };
    // a flat strip from a to b that turns its broad side to the eye; w: half its width at each end
    const strip = (a, b, wa, wb, c) => { const d = sub(b, a), q = norm(cross(d, sub(eye, a))); for (const [p, w] of [[a, -wa], [b, -wb], [b, wb], [a, -wa], [b, wb], [a, wa]]) put(add(p, mul(q, w)), c); };
    const W = windAt({ wind: V.wind, p: V.p, t: V.t }), d = [W.x / (W.v || 1), 0, W.z / (W.v || 1)], w = 64, m = (v) => v - w * Math.floor(v / w), len = clamp(W.v * 0.45, 0.4, 4.5);
    if (W.v > 0.4) for (let i = 0; i < 70; i++) { const p = [m(i * 23.71 + V.air[0] - V.p[0]) - w / 2, 1.2 + (i * 5.3) % 15 - V.p[1], m(i * 41.17 + V.air[1] - V.p[2]) - w / 2], far = Math.hypot(...sub(p, eye)); if (far < 5 || Math.abs(p[0]) > w / 2 - 2 || Math.abs(p[2]) > w / 2 - 2) continue; const t = 0.0011 * far + 0.006; strip(p, add(p, mul(d, len)), t * 0.2, t, [0.97, 0.99, 1]); }
    const streaks = n / NF, arrow = (from, v, c) => { const l = Math.hypot(...v); if (l < 0.5) return; const e = add(from, v), h = Math.min(1.2, l * 0.4), b = sub(e, mul(v, h / l)); strip(from, b, 0.13, 0.13, c); strip(b, e, 0.5, 0.001, c); };
    // 1 m for each 1000 newton, no longer than 10 m
    const size = (x) => Math.sign(x) * Math.min(10, Math.abs(x) / 1000), fx = V.fs[0], fy = V.fs[1], k = Math.max(1, Math.hypot(fx, fy) / 10000), at = place(A, [0.4, 7.5, 0]);
    arrow(at, add(mul(A.f, fx / 1000 / k), mul(A.s, fy / 1000 / k)), ORANGE); arrow(add(at, mul(A.u, -0.4)), mul(A.f, fx / 1000 / k), LIME); arrow(place(A, [0.35, -1.1, 0]), mul(A.s, size(V.fs[2])), BLUE);
    return [streaks, n / NF];
  }
  const WAKE = 6 * 6 * 6 * 70, LEADC = rgb('#4A5A66'), MOVE = 50000; // numbers kept ready for the moving parts
  // ---------------- the land: the ground with its woods, the harbour, the village and the lighthouse, all made once
  const rnd = (i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
  function worldMesh() {
    const L = [], H = [], W = [], SANDY = rgb('#D8C79C'), GRASS = rgb('#7E9A58'), FIELD = rgb('#A7AC68'), WOOD = rgb('#4C6B44'), ROCK = rgb('#8D8A80'), STONE = rgb('#9C9A92'), CONC = rgb('#B9B6AB'), PLANK = rgb('#A58A63'), WHITE = rgb('#F2EFE7'), DARK = rgb('#3C464C'), RED = rgb('#B8392B'), GREEN = rgb('#1F7A50');
    const mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * clamp(k, 0, 1)), wood = (x, z) => Math.sin(x * 0.011 + 2) * Math.sin(z * 0.013 + 1) + 0.6 * Math.sin(x * 0.027 + z * 0.019);
    // the ground on a grid of 40 m, finer along the shore near the harbour, with the quay's edges cut sharp
    const cut = (list, lo, hi, extra) => { const o = []; for (let v = -SPAN; v <= SPAN; v += v >= lo && v < hi ? 15 : 45) o.push(v); for (const e of extra) o.push(e - 0.4, e + 0.4); return o.sort((a, b) => a - b); };
    const X = cut([], 1080, 1600, [HB.x1]), Z = cut([], -520, 120, [HB.z0, HB.z1]), G = X.map((x) => Z.map((z) => ground(x, z)));
    const nrm = (x, z) => { const e = 6; return norm([ground(x - e, z) - ground(x + e, z), 2 * e, ground(x, z - e) - ground(x, z + e)]); };
    const paint = (x, z, y, n) => { let c = y < 1.5 ? SANDY : mixc(GRASS, FIELD, 0.5 + 0.8 * Math.sin(x * 0.017) * Math.sin(z * 0.014)); if (y >= 1.5) c = mixc(c, WOOD, (wood(x, z) - 0.15) * 3); c = mixc(c, ROCK, (0.93 - n[1]) * 9); if (y < 0) c = mixc(SANDY, rgb('#5E7468'), -y / 8); return mixc(c, y < 4 && y > 1.5 ? SANDY : c, (4 - y) / 4); };
    const N = [], C = []; X.forEach((x, i) => { N.push([]); C.push([]); Z.forEach((z, j) => { const hb = x > HB.x0 - 20 && x < HB.x1 + 125 && z > HB.z0 - 8 && z < HB.z1 + 8, n = hb ? [0, 1, 0] : nrm(x, z); N[i].push(n); C[i].push(hb && G[i][j] > 1 ? CONC : paint(x, z, G[i][j], n)); }); });
    const put = (i, j) => L.push(X[i], G[i][j], Z[j], ...N[i][j], ...C[i][j], 0);
    for (let i = 0; i + 1 < X.length; i++) for (let j = 0; j + 1 < Z.length; j++) { if (Math.max(G[i][j], G[i + 1][j], G[i][j + 1], G[i + 1][j + 1]) < -13.5) continue; put(i, j); put(i + 1, j); put(i + 1, j + 1); put(i, j); put(i + 1, j + 1); put(i, j + 1); }
    // woods: a cone of leaves on a short trunk; round ones among the pointed
    let left = 1500; for (let i = 0; i < 26000 && left; i++) {
      const x = (rnd(i) - 0.5) * 2 * 2300, z = (rnd(i + 0.37) - 0.5) * 2 * 2300, y = ground(x, z); if (y < 4 || inland(x, z) > 520 || wood(x, z) < 0.15 || (Math.abs(x - 1500) < 130 && Math.abs(z + 200) < 190)) continue; left--;
      const h = 8 + 7 * rnd(i + 0.71), w = h * (0.24 + 0.1 * rnd(i + 0.9)), c = mixc(rgb('#3E6340'), rgb('#6E8A4A'), rnd(i + 0.53)), tip = rnd(i + 0.2) > 0.5; post(W, x, z, y - 1, y + h * 0.3, 0.3, 0.25, rgb('#5B4A38'), 3); post(W, x, z, y + h * 0.22, y + h * (tip ? 1 : 0.62), tip ? w : w * 0.75, tip ? 0 : w, c, 6); if (!tip) post(W, x, z, y + h * 0.62, y + h * 0.95, w, 0.15 * w, c, 6, 1);
    }
    // a house: walls, a pitched roof, a door and windows; sx is its length along the ridge
    const ROOF = [rgb('#A3523B'), rgb('#8A4A38'), rgb('#5C5F63'), rgb('#B0664A')], WALL = [rgb('#F1EADB'), rgb('#E6D9BE'), rgb('#EFE6E0'), rgb('#D9C7B2')];
    const house = (x, z, a, sx, sz, h, k, y) => {
      y = y == null ? Math.min(ground(x, z), ground(x + 5, z), ground(x - 5, z), ground(x, z + 5), ground(x, z - 5)) - 0.2 : y; const ca = Math.cos(a), sa = Math.sin(a), P = (u, v, w) => [x + u * ca - w * sa, y + v, z + u * sa + w * ca], wl = WALL[k % 4], rf = ROOF[(k * 3 + 1) % 4], top = h + sz * 0.42;
      for (const s of [-1, 1]) { quad(H, P(-sx, 0, s * sz), P(sx, 0, s * sz), P(sx, h, s * sz), P(-sx, h, s * sz), wl); quad(H, P(s * sx, 0, -sz), P(s * sx, 0, sz), P(s * sx, h, sz), P(s * sx, h, -sz), wl); tri(H, P(s * sx, h, -sz), P(s * sx, h, sz), P(s * sx, top, 0), wl); quad(H, P(-sx - 0.4, h - 0.25, s * (sz + 0.5)), P(sx + 0.4, h - 0.25, s * (sz + 0.5)), P(sx + 0.4, top + 0.12, 0), P(-sx - 0.4, top + 0.12, 0), rf);
        for (let f = 0; f * 2.8 + 2.2 < h; f++) for (let u = -sx + 1.4; u < sx - 0.6; u += 2.4) quad(H, P(u, f * 2.8 + 1, s * (sz + 0.03)), P(u + 1, f * 2.8 + 1, s * (sz + 0.03)), P(u + 1, f * 2.8 + 2.2, s * (sz + 0.03)), P(u, f * 2.8 + 2.2, s * (sz + 0.03)), DARK, null, rnd(x * 0.7 + u + f * 3.1 + s) > 0.5 ? -1 : 0); }
    };
    for (let i = 0; i < 9; i++) house(HB.x1 + 34 + (i % 2) * 3, HB.z0 + 14 + i * 24, Math.PI / 2, 6 + 3 * rnd(i), 4.2, i % 3 ? 5.8 : 8.6, i, HB.quay);
    for (let i = 0, n = 0; i < 400 && n < 46; i++) { const x = 1480 + rnd(i + 0.11) * 330, z = -560 + rnd(i + 0.77) * 640; if (x < 1525 && z > HB.z0 - 20 && z < HB.z1 + 20) continue; n++; house(x, z, Math.round(rnd(i) * 4) * 0.4, 4.5 + 2.5 * rnd(i + 0.4), 3.6 + rnd(i + 0.6), 3.4 + 2.8 * (i % 2), i); }
    // the church, a landmark from the bay
    { const x = 1590, z = -215, y = ground(x, z); house(x + 14, z, 0, 12, 5, 8, 0); box(H, x - 3, x + 3, y - 1, y + 17, z - 3, z + 3, WALL[0]); for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) tri(H, [x + a * 3.3, y + 17, z + b * 3.3], [x + (a === b ? -a : a) * 3.3, y + 17, z + (a === b ? b : -b) * 3.3], [x, y + 30, z], ROOF[2]); }
    // the lighthouse on the northern point: white, with one dark band
    { const [x, z] = LIGHTHOUSE, y = ground(x, z) - 1; post(H, x, z, y, y + 2.4, 6, 6, STONE, 16, 1); for (const [a, b, c] of [[2, 12, WHITE], [12, 16, RED], [16, 25, WHITE]]) post(H, x, z, y + a, y + b, 3.4 - a * 0.05, 3.4 - b * 0.05, c, 16); post(H, x, z, y + 25, y + 25.6, 3.1, 3.1, DARK, 16, 1); post(H, x, z, y + 25.6, y + 28.4, 1.6, 1.6, rgb('#CFE0E4'), 12); post(H, x, z, y + 28.4, y + 30.2, 2, 0.1, DARK, 12); house(x + 17, z + 3, 0.3, 6, 3.6, 3.6, 0); }
    // the harbour: quay, two moles of heavy stone with a light on each head (red to port, green to starboard when coming in), pontoons
    box(H, HB.x1 - 0.8, HB.x1 + 6, -6, HB.quay + 0.12, HB.z0 - 4, HB.z1 + 4, CONC); box(H, HB.x1 - 0.95, HB.x1 - 0.6, HB.quay - 0.2, HB.quay + 0.3, HB.z0, HB.z1, DARK);
    for (let z = HB.z0 + 12; z < HB.z1; z += 18) { post(H, HB.x1 + 1.2, z, HB.quay, HB.quay + 0.7, 0.25, 0.32, DARK, 8, 1); post(H, HB.x1 + 4.5, z + 7, HB.quay, HB.quay + 5.5, 0.09, 0.07, DARK, 6); box(H, HB.x1 + 4.0, HB.x1 + 4.9, HB.quay + 5.4, HB.quay + 5.6, z + 6.85, z + 7.15, DARK); }
    const mole = (x0, z0, x1, z1) => { const d = norm([x1 - x0, 0, z1 - z0]), q = [-d[2], 0, d[0]], len = Math.hypot(x1 - x0, z1 - z0), P = (a, o, y) => [x0 + d[0] * a + q[0] * o, y, z0 + d[2] * a + q[2] * o]; quad(H, P(0, -2, 2.7), P(len, -2, 2.7), P(len, 2, 2.7), P(0, 2, 2.7), CONC);
      for (const s of [-1, 1]) for (let a = 0, i = 0; a < len; a += 3.2, i++) for (let j = 0; j < 4; j++) { const k = rnd(i * 4.1 + j + x0 + z1 + s), o = 2 + j * 2.1, y = 2.6 - j * 1.75, c = mixc(STONE, rgb('#6F6E69'), k), e = 1.5 + k * 0.5, m = P(a + 1.6 + k, s * (o + 1), y - 1.1 + k * 0.5); box(H, m[0] - e, m[0] + e, m[1] - 2.2, m[1] + 0.9, m[2] - e, m[2] + e, c); } };
    mole(HB.x1 + 8, HB.z1 + 4, HB.x0 - 2, HB.z1 + 4); mole(HB.x0, HB.z1 + 6, HB.x0, HB.gate[1] + 3); mole(HB.x1 + 8, HB.z0 - 4, HB.x0 - 2, HB.z0 - 4); mole(HB.x0, HB.z0 - 6, HB.x0, HB.gate[0] - 3);
    for (const [z, c] of [[HB.gate[0] - 5, RED], [HB.gate[1] + 5, GREEN]]) { post(H, HB.x0, z, 2.2, 3.2, 1.6, 1.6, CONC, 12, 1); post(H, HB.x0, z, 3.2, 9, 0.9, 0.7, c, 12, 1); post(H, HB.x0, z, 9, 9.9, 0.45, 0.45, rgb('#DCE6E8'), 10, 1); post(H, HB.x0, z, 9.9, 10.4, 0.6, 0.05, c, 10); }
    for (const [a, b, z] of PONTOONS) { for (let x = a; x < b; x += 6) box(H, x, Math.min(b, x + 5.9), -0.35, 0.5, z - 1.5, z + 1.5, PLANK); for (let x = a + 1; x < b; x += 19) post(H, x, z - 1.75, -5, 2.6, 0.2, 0.2, DARK, 8, 1); for (let x = a + 4; x < b; x += 7) box(H, x - 0.12, x + 0.12, 0.5, 1.4, z - 0.12, z + 0.12, WHITE); box(H, b - 1, b + 0.5, 0.4, HB.quay + 0.1, z - 0.8, z + 0.8, CONC); }
    // the boats in their berths are the yacht again, smaller and in other colours
    const M = boatMesh(2).plain, HULLS = [rgb('#F1EEE6'), rgb('#2F5D7C'), rgb('#7A2E2A'), rgb('#E3E0D6')], NAVY = rgb('#1C3A4F');
    for (const m of MOORED) { const c = Math.cos(m.hdg), q = Math.sin(m.hdg); for (let i = 0; i < M.length; i += NF) { const t = (a, b) => [a * q + b * c, -a * c + b * q], o = t(M[i], M[i + 2]), n = t(M[i + 3], M[i + 5]), hull = M[i + 9] === 1; H.push(m.x + o[0] * m.k, M[i + 1] * m.k, m.z + o[1] * m.k, n[0], M[i + 4], n[1], ...(hull ? HULLS[m.c] : [M[i + 6], M[i + 7], M[i + 8]]), hull ? 1 : 0); } }
    return { land: L, built: H, trees: W };
  }
  // Each buoy stands upright on the water; the topmark and the bands say what it is.
  // ---------------- the time of day and the weather. A time gives the place of the sun and the colours, the weather greys them.
  const SUN = norm([0.45, 0.52, 0.42]), toSun = (az, el) => [Math.sin(az * DEG) * Math.cos(el * DEG), Math.sin(el * DEG), -Math.cos(az * DEG) * Math.cos(el * DEG)];
  const TIMES = {
    dawn: { sun: toSun(72, 6), hz: [0.95, 0.76, 0.62], zn: [0.36, 0.48, 0.66], am: [0.42, 0.43, 0.52], sl: [0.62, 0.43, 0.27], gc: [0.85, 0.52, 0.28], gw: [0.42, 0.20, 0.06], dark: 0.3, lamps: 0.75 },
    day: { sun: SUN, hz: [0.80, 0.87, 0.90], zn: [0.27, 0.49, 0.72], am: [0.52, 0.58, 0.64], sl: [0.74, 0.69, 0.60], gc: [1, 0.93, 0.78], gw: [0, 0, 0], dark: 0, lamps: 0 },
    dusk: { sun: toSun(282, 5), hz: [0.90, 0.58, 0.42], zn: [0.19, 0.25, 0.45], am: [0.30, 0.31, 0.42], sl: [0.52, 0.29, 0.16], gc: [0.85, 0.42, 0.17], gw: [0.50, 0.18, 0.03], dark: 0.5, lamps: 1 },
    night: { sun: SUN, hz: [0.085, 0.125, 0.2], zn: [0.026, 0.044, 0.092], am: [0.12, 0.16, 0.235], sl: [0.05, 0.06, 0.08], gc: [0, 0, 0], gw: [0, 0, 0], dark: 1, lamps: 1 },
  };
  // ov: how grey the sky is; fog: how far one can see; cov: how much of the sky is cloud
  const SKIES = { clear: { ov: 0, fog: 5200, cov: 0.36, rain: 0 }, cloudy: { ov: 0.6, fog: 4200, cov: 0.8, rain: 0 }, rain: { ov: 0.95, fog: 1300, cov: 1, rain: 1 }, fog: { ov: 0.9, fog: 230, cov: 0, rain: 0 } };
  const TIME_IDS = Object.keys(TIMES), SKY_IDS = Object.keys(SKIES);
  function lightOf(time, weather) {
    const T = TIMES[time], W = SKIES[weather], mean = T.hz.map((v, i) => (v * 0.6 + T.zn[i] * 0.4)), lum = mean[0] * 0.3 + mean[1] * 0.5 + mean[2] * 0.2, grey = [0.97, 1, 1.03].map((v) => v * lum * (W.rain ? 0.8 : 0.97)), mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
    const hz = mix(T.hz, grey, W.ov), zn = mix(T.zn, grey.map((v) => v * (weather === 'fog' ? 0.97 : 0.82)), W.ov), sun = 1 - 0.85 * W.ov;
    return { sun: T.sun, hz, zn, am: mix(T.am, [0.98, 1, 1.04].map((v) => v * (T.am[0] + T.am[1] + T.am[2]) / 3 * 1.06), W.ov), sl: T.sl.map((v) => v * sun), gc: T.gc.map((v) => v * (1 - W.ov) ** 1.5), gw: T.gw.map((v) => v * (1 - W.ov) ** 1.5), dark: T.dark, lamps: weather === 'fog' ? Math.max(0.85, T.lamps) : weather === 'rain' ? Math.max(0.6, T.lamps) : T.lamps, fog: W.fog, ov: W.ov, cov: W.cov, rain: W.rain };
  }
  // from one light to another, k of the way; the sky at the horizon is the same for water, land and sky, so the far shore never shows an edge
  function blend(a, b, k) { const o = {}; for (const q in b) o[q] = q === 'Q' ? null : Array.isArray(b[q]) ? b[q].map((v, i) => a[q][i] + (v - a[q][i]) * k) : q === 'fog' ? Math.exp(Math.log(a.fog) + Math.log(b.fog / a.fog) * k) : a[q] + (b[q] - a[q]) * k; o.sun = norm(o.sun); return o; }
  function pack(L, t) { L.Q = new Float32Array([...L.sun, ...L.hz, ...L.zn, ...L.am, ...L.sl, ...L.gc, ...L.gw, L.dark, L.fog, L.ov, (t * 0.006) % 64, (t * 0.002) % 64, L.cov]); return L; }
  // rain: thin streaks in a box round the eye. They fall at 8 m/s and lean with the wind; places as seen from the boat
  const DROPS = 700;
  function rainMesh(V, eye, O, n) {
    const w = V.wind ? windAt({ ...V, wind: V.wind }) : { v: 0, from: 0 }, vx = -Math.sin(w.from) * w.v * 0.8, vz = Math.cos(w.from) * w.v * 0.8, B2 = 16, wrap = (v) => v - B2 * Math.floor(v / B2) - B2 / 2, c = 0.55 * (1 - 0.8 * V.light.dark) + 0.12; let j = 0;
    for (let i = 0; i < n; i++) { const x = wrap(i * 7.913 + vx * V.t - V.p[0] - eye[0]), y = wrap(i * 3.371 - 8.5 * V.t - V.p[1] - eye[1]), z = wrap(i * 11.77 + vz * V.t - V.p[2] - eye[2]), k = 0.05; for (const q of [0, 1]) { O[j++] = eye[0] + x - vx * k * q; O[j++] = eye[1] + y + 8.5 * k * q; O[j++] = eye[2] + z - vz * k * q; O[j++] = 0; O[j++] = 1; O[j++] = 0; O[j++] = c; O[j++] = c * 1.04; O[j++] = c * 1.08; O[j++] = 3; } }
    return n * 2;
  }
  // The coaster, seen from close by at any time, so there is one mesh: x forward, y up from the waterline, z to starboard. Laden, her main deck is 1.5 m above the water.
  const DECK2 = 1.5, EYE2 = [-30.9, 12.9, 0]; // the eye on the bridge, just before its windows
  function shipHull(sd) {
    return (u, v) => {
      const x0 = -43.6 + 87.4 * u, top = DECK2 + 2.7 * sstep(30.5, 33, x0) + 0.5 * sstep(33, 44, x0), y = -5.5 + (top + 5.5) * Math.pow(v, 1.25), yn = clamp((y + 5.5) / 7, 0, 1.4);
      const xe = -43.6 + 9.6 * sstep(-0.6, -4.2, y), xs = 41.6 + 0.5 * Math.max(0, y) + 1.2 * sstep(-1.2, -3.4, y) * sstep(-5.6, -4, y), x = xe + (xs - xe) * u;
      const xr = 17 + 8 * yn, xa = -16 - 14 * yn, fw = clamp((x - xr) / (xs - xr), 0, 1), af = clamp((xa - x) / (xa - xe), 0, 1), c = 0.8 * sstep(-3.2, 0.8, y);
      const b = 6.75 * Math.pow(1 - fw * fw, 1.05 - 0.4 * Math.min(1, yn)) * (1 - (1 - c) * af * af), yb = clamp((y + 5.5) / 1.6, 0, 1);
      return [x, y, sd * b * (1 - 0.24 * (1 - Math.sqrt(1 - (1 - yb) ** 2)))];
    };
  }
  function shipMesh() {
    const T = [], HULLC = rgb('#24485F'), DK = rgb('#8C4A3A'), WHITE = rgb('#F1EEE6'), GREY = rgb('#8E9AA0'), COV = rgb('#5E7F6A'), COV2 = rgb('#6B8C77'), YEL = rgb('#D9A441'), DARK = rgb('#2A343C'), GLASS = rgb('#1D3040'), ORANGE = rgb('#D9642B'), STEEL = rgb('#A9B4BA'), LAMP = rgb('#C9D3D6');
    const H = [shipHull(-1), shipHull(1)], stretch = (q) => 0.5 - 0.5 * Math.cos(PI * q); // closer together at both ends
    H.forEach((h) => { skin(T, (q, v) => h(stretch(clamp(q, 0, 1)), clamp(v, 0, 1)), 0, 1, 0, 1, 64, 16, HULLC, 1); });
    const across = (u, v, q) => { const p = H[1](u, v); return [p[0], p[1], p[2] * q]; };
    skin(T, (v, q) => across(0, clamp(v, 0, 1), q), 0, 1, -1, 1, 14, 4, HULLC, 1); skin(T, (u, q) => across(clamp(u, 0, 1), 0, q), 0, 1, -1, 1, 30, 2, HULLC, 1); // the transom and the flat bottom
    skin(T, (q, z) => across(stretch(clamp(q, 0, 1)), 1, z), 0, 1, -1, 1, 64, 2, DK);
    // the edge of the hull above the forecastle and round the stern
    for (const h of H) { skin(T, (u, v) => { const p = h(u, 1); return [p[0] + 0.25 * v, p[1] + 1.05 * v, p[2]]; }, 0.905, 0.9995, 0, 1, 16, 1, HULLC); skin(T, (u, v) => { const p = h(u, 1); return [p[0] + 0.25, p[1] + 1.05, p[2] * (1 - 0.03 * v)]; }, 0.905, 0.9995, 0, 1, 16, 1, WHITE); }
    // rails: along the deck beside the hatch, and round the stern
    for (const h of H) { let q = null; for (let i = 0; i <= 34; i++) { const u = 0.004 + i / 34 * 0.84, a = h(u, 1), e = [a[0], a[1] + 1.05, a[2] * 0.975]; rod(T, [a[0], a[1] - 0.02, a[2] * 0.975], e, 0.028, WHITE); if (q) for (const k of [0, 0.42]) rod(T, add(q, [0, -k, 0]), add(e, [0, -k, 0]), 0.024, WHITE); q = e; } }
    // one long hatch: the coaming, eleven covers with ribs, and the gantry that lifts them
    const x0 = -27.4, x1 = 31, N = 11, d = (x1 - x0) / N, y = DECK2 + 1.3; box(T, x0 - 0.2, x1 + 0.2, DECK2 - 0.1, y, -5.1, 5.1, GREY); for (const z of [-5.2, 5.2]) for (let x = x0; x <= x1; x += d / 2) box(T, x - 0.08, x + 0.08, DECK2, y - 0.05, z - 0.14, z + 0.14, GREY);
    for (let i = 0; i < N; i++) { const a = x0 + i * d + 0.05, b = a + d - 0.1, c = i % 2 ? COV : COV2; box(T, a, b, y, y + 0.55, -5.4, 5.4, c); for (let k = 1; k < 5; k++) box(T, a + k * d / 5 - 0.06, a + k * d / 5 + 0.06, y + 0.55, y + 0.64, -5.3, 5.3, c); for (const z of [-3.4, 3.4]) box(T, (a + b) / 2 - 0.4, (a + b) / 2 + 0.4, y + 0.55, y + 0.85, z - 0.14, z + 0.14, YEL); }
    { const a = x0 + 0.6, b = a + 6, t = DECK2 + 4.6; for (const z of [-5.85, 5.85]) { for (const x of [a, b]) { rod(T, [x, DECK2 + 0.3, z], [x, t, z], 0.16, YEL); post(T, x, z, DECK2, DECK2 + 0.4, 0.3, 0.3, DARK, 8, 1); } rod(T, [a, t, z], [b, t, z], 0.18, YEL); rod(T, [a, DECK2 + 1, z], [b, t, z], 0.07, YEL); } for (const x of [a, b]) rod(T, [x, t, -5.85], [x, t, 5.85], 0.2, YEL); rod(T, [(a + b) / 2, t, -5.85], [(a + b) / 2, t, 5.85], 0.12, YEL); }
    // the house aft: two decks of cabins, the tower, and the bridge with windows all round
    const win = (x, y0, z, n, w, gap, h, side) => { for (let i = 0; i < n; i++) { const o = i * (w + gap); if (side) quad(T, [x + o, y0, z], [x + o + w, y0, z], [x + o + w, y0 + h, z], [x + o, y0 + h, z], GLASS, null, i % 3 ? 0 : -1); else quad(T, [x, y0, z + o], [x, y0, z + o + w], [x, y0 + h, z + o + w], [x, y0 + h, z + o], GLASS, null, i % 3 ? 0 : -1); } };
    for (const [a, b, w, f] of [[-41.4, -29.6, 5.3, DECK2], [-40.6, -30.4, 4.7, DECK2 + 2.7]]) { box(T, a, b, f, f + 2.7, -w, w, WHITE); box(T, a - 0.6, b + 0.4, f + 2.62, f + 2.76, -w - 0.7, w + 0.7, GREY); for (const z of [-w - 0.02, w + 0.02]) win(a + 1.1, f + 1.1, z, 5, 0.8, 1.2, 0.9, true); win(b + 0.02, f + 1.1, -3.6, 4, 0.8, 1.3, 0.9, false); win(a - 0.02, f + 1.1, -3.2, 3, 0.8, 1.6, 0.9, false); }
    const zb = DECK2 + 5.4, zw = zb + 4.2; box(T, -38, -33.2, zb, zw, -2.4, 2.4, WHITE); box(T, -40.2, -31.6, zw, zw + 1.05, -4, 4, WHITE); box(T, -39.9, -31.9, zw + 1.05, zw + 2.15, -3.8, 3.8, GLASS); box(T, -40.2, -31.6, zw + 2.15, zw + 2.7, -4, 4, WHITE); box(T, -40.6, -31.1, zw + 2.7, zw + 2.84, -4.3, 4.3, GREY);
    for (const x of [-40.1, -37.3, -34.5, -31.7]) for (const z of [-3.9, 3.9]) box(T, x - 0.08, x + 0.08, zw + 1, zw + 2.2, z - 0.09, z + 0.09, WHITE); for (const z of [-2.35, -0.8, 0.8, 2.35]) for (const x of [-40.05, -31.75]) box(T, x - 0.09, x + 0.09, zw + 1, zw + 2.2, z - 0.07, z + 0.07, WHITE);
    { const r = zw + 2.84, C = [[-40.3, -4.1], [-31.4, -4.1], [-31.4, 4.1], [-40.3, 4.1]]; C.forEach(([a, b], i) => { const [c, e] = C[(i + 1) % 4]; for (const k of [0.5, 0.95]) rod(T, [a, r + k, b], [c, r + k, e], 0.025, WHITE); for (let j = 0; j < 4; j++) rod(T, [a + (c - a) * j / 4, r, b + (e - b) * j / 4], [a + (c - a) * j / 4, r + 0.95, b + (e - b) * j / 4], 0.025, WHITE); });
      post(T, -36.4, 0, r, r + 3.6, 0.2, 0.12, WHITE, 10, 1); box(T, -36.6, -36.2, r + 1.7, r + 1.9, -1.7, 1.7, WHITE); box(T, -36.15, -35.85, r + 2, r + 2.25, -1.4, 1.4, STEEL); pill(T, [-38.8, r + 0.9, 2.6], [0.6, 0.65, 0.6], 1, 8, 12, WHITE); post(T, -38.8, 2.6, r, r + 0.4, 0.14, 0.14, WHITE, 8); }
    // funnel, free-fall boat of the crew, provision crane
    box(T, -41, -38.6, DECK2 + 5.4, DECK2 + 9.2, 2.6, 4.4, HULLC); box(T, -41.05, -38.55, DECK2 + 7.6, DECK2 + 8.4, 2.55, 4.45, WHITE); for (const z of [3.1, 3.9]) post(T, -39.8, z, DECK2 + 9.2, DECK2 + 10.1, 0.22, 0.22, DARK, 10, 1);
    pill(T, [-36.4, DECK2 + 4.1, -6.1], [2.6, 0.95, 0.95], 0.75, 8, 18, ORANGE); for (const x of [-38, -34.8]) { rod(T, [x, DECK2 + 2.7, -5.4], [x, DECK2 + 5.4, -5.4], 0.09, WHITE); rod(T, [x, DECK2 + 5.4, -5.4], [x, DECK2 + 5.2, -6.6], 0.08, WHITE); }
    // the forecastle: windlass, bollards, the foremast, and an anchor in its pipe on each side
    const fy = DECK2 + 2.95; for (const z of [-1.6, 1.6]) { tube(T, [35.6, fy + 0.6, z - 0.7], [35.6, fy + 0.6, z + 0.7], 0.5, 0.5, STEEL, 14); box(T, 35, 36.2, fy - 0.1, fy + 0.5, z - 0.85, z + 0.85, COV); rod(T, [36.2, fy + 0.6, z], [39.3, fy + 0.35, z * 0.9], 0.07, DARK); }
    for (const [x, z] of [[33.8, 4], [38.6, 2.5]]) for (const q of [-1, 1]) for (const e of [-0.35, 0.35]) post(T, x + e, q * z, fy - 0.2, fy + 0.65, 0.16, 0.19, DARK, 8, 1); for (const q of [-1, 1]) for (const e of [-0.35, 0.35]) post(T, -42.6 + e, q * 3.4, DECK2, DECK2 + 0.75, 0.16, 0.19, DARK, 8, 1);
    post(T, 33.4, 0, fy - 0.3, fy + 6.6, 0.2, 0.12, WHITE, 10, 1); box(T, 33.35, 33.75, fy + 6.2, fy + 6.5, -0.16, 0.16, LAMP); for (const sd of [-1, 1]) { rod(T, [40.35, 2.5, sd * 2.35], [39.75, 1.1, sd * 2.45], 0.14, DARK); rod(T, [39.4, 1.25, sd * 2.75], [40.2, 0.95, sd * 2.1], 0.12, DARK); }
    // the bow thruster's tunnel: a ring round a dark hole on each side, and the white mark above the water that warns small boats of it
    for (let i = 0; i < 2; i++) { const h = H[i], sd = i ? 1 : -1, at = (x, y, off) => { let a = 0, b = 1, v = Math.pow((y + 5.5) / 7.2, 0.8); for (let k = 0; k < 14; k++) { const m = (a + b) / 2; if (h(m, v)[0] < x) a = m; else b = m; } return add(h(a, v), [0, 0, sd * off]); }; for (const [r, off, c] of [[1.15, 0.05, YEL], [0.95, 0.09, DARK]]) for (let k = 0; k < 16; k++) { const f = (j) => at(35.5 + r * Math.cos(j / 16 * TAU), -3.2 + r * Math.sin(j / 16 * TAU), off); tri(T, at(35.5, -3.2, off), f(k), f(k + 1), c); } }
    return T;
  }
  // the rotor sail, round the foremast: a short foot, the cylinder with two stripes that show it turn, and a disc on top
  function rotorMesh() {
    const T = [], y = DECK2 + 2.95, r = ROTOR.d / 2, WHITE = rgb('#F1EEE6'), GREY = rgb('#8E9AA0'), RED = rgb('#D9642B'); post(T, 0, 0, y - 0.3, y + 1, 1.25, 1.25, GREY, 24); post(T, 0, 0, y + 1, y + 1 + ROTOR.h, r, r, WHITE, 32, 1); post(T, 0, 0, y + 1 + ROTOR.h, y + 1.35 + ROTOR.h, 2 * r, 2 * r, WHITE, 32, 1); post(T, 0, 0, y + 1 + ROTOR.h, y + 0.99 + ROTOR.h, 2 * r, 0.01, GREY, 32);
    for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { const P = (a, h) => { const g = i * PI + a * 0.09; return [(r + 0.03) * Math.cos(g), h, (r + 0.03) * Math.sin(g)]; }; quad(T, P(j - 2, y + 1.2), P(j - 1, y + 1.2), P(j - 1, y + 0.6 + ROTOR.h), P(j - 2, y + 0.6 + ROTOR.h), RED); }
    return T;
  }
  // what turns on her: the propeller and the rudder
  function shipMoving(V, O) {
    const T = [], BR = rgb('#C9984A'), LEAD = rgb('#7A2E22'), c = [-39.2, -3.6, 0], r = 1.6; tube(T, [-33, -3.6, 0], [-38.7, -3.6, 0], 0.75, 0.42, LEAD, 14); tube(T, [-38.7, -3.6, 0], [-39.8, -3.6, 0], 0.42, 0.2, BR, 12, SHINY);
    for (let i = 0; i < 4; i++) { const a = V.spin + i * PI / 2; skin(T, (u, w) => { const R = 0.3 + (r - 0.3) * u, b = 0.62 * Math.sin(PI * (0.18 + 0.78 * u)) * w, f = 1.1 - 0.6 * u, g = a + b * Math.cos(f) / R; return [c[0] + b * Math.sin(f), c[1] + R * Math.cos(g), c[2] + R * Math.sin(g)]; }, 0, 1, -1, 1, 6, 4, BR, SHINY); }
    const cr = Math.cos(V.rud), sr = Math.sin(V.rud), P = (x, y, z) => [-41.5 + x * cr + z * sr, y, -x * sr + z * cr], w = (u, y, sd) => P(0.9 - 2.6 * u, y, sd * 0.24 * Math.sin(PI * Math.pow(u, 0.6)));
    for (const sd of [-1, 1]) skin(T, (u, y) => w(u, y, sd), 0, 1, -5.1, -1.3, 8, 1, LEAD); for (const y of [-5.1, -1.3]) skin(T, (u, q) => w(u, y, q), 0, 1, -1, 1, 8, 1, LEAD); tube(T, P(0, -1.3, 0), P(0, 0.5, 0), 0.2, 0.2, STEELC, 8);
    const n = Math.min(T.length, O.length); for (let i = 0; i < n; i++) O[i] = T[i]; return n / NF;
  }
  const STEELC = rgb('#A9B4BA');
  // ---------------- the tug and the tanker, drawn like the coaster: x forward, y up from the waterline, z to starboard
  // A hull from a few numbers. At the waterline it is just as wide as the outline that touches things; above it the bow flares out, below it the ends grow finer.
  function hullOf(Z, o, sd) {
    const h = Z.B.loa / 2, bm = Z.B.beam / 2; return (u, v) => {
      const x0 = -h + 2 * h * u, top = o.top(x0), y = -o.keel + (top + o.keel) * Math.pow(v, 1.25), up = clamp(y / top, 0, 1), dn = clamp(-y / o.keel, 0, 1);
      const xe = -h + o.run * sstep(o.keel * 0.05, o.keel * 0.6, -y), xs = h + o.rake * up - o.foot * dn, w = Z.half(x0) / bm, a = clamp((o.fine - u) / o.fine, 0, 1), b = clamp((y + o.keel) / o.bilge, 0, 1);
      return [xe + (xs - xe) * u, y, sd * bm * Math.pow(w, 1 - 0.45 * up + 0.5 * dn) * (1 - o.lean * sstep(0.05, 0.7, dn) * a * a) * (1 - o.round * (1 - Math.sqrt(1 - (1 - b) ** 2)))];
    };
  }
  const FORM = {
    tug: { keel: 3.2, top: (x) => 1.5 + 1.9 * sstep(-2, 14, x), run: 6, rake: 0.9, foot: 2.2, fine: 0.4, lean: 0.55, bilge: 2.6, round: 0.5 },
    tanker: { keel: 11, top: (x) => 7.6 + 2.7 * sstep(74, 76, x), run: 15, rake: 3, foot: 1.5, fine: 0.3, lean: 0.85, bilge: 2.4, round: 0.13 },
  };
  // the plating, the flat ends, the deck, and a bulwark from u0 to u1
  function shellOf(T, Z, n, m, col, deck, bul, h) {
    const o = FORM[Z.id], H = [hullOf(Z, o, -1), hullOf(Z, o, 1)], st = (q) => 0.5 - 0.5 * Math.cos(PI * clamp(q, 0, 1)), ac = (u, v, q) => { const p = H[1](clamp(u, 0, 1), clamp(v, 0, 1)); return [p[0], p[1], p[2] * q]; };
    for (const f of H) skin(T, (q, v) => f(st(q), clamp(v, 0, 1)), 0, 1, 0, 1, n, m, col, 1);
    skin(T, (v, q) => ac(0, v, q), 0, 1, -1, 1, m, 4, col, 1); skin(T, (u, q) => ac(u, 0, q), 0, 1, -1, 1, 24, 2, col, 1); skin(T, (q, z) => ac(st(q), 1, z), 0, 1, -1, 1, n, 2, deck);
    for (const f of H) for (const [a, b] of bul) { skin(T, (u, v) => { const p = f(u, 1); return [p[0], p[1] + h * v, p[2]]; }, a, b, 0, 1, 22, 1, col); skin(T, (u, v) => { const p = f(u, 1); return [p[0], p[1] + h, p[2] * (1 - 0.03 * v)]; }, a, b, 0, 1, 22, 1, rgb('#F1EEE6')); }
    { const [a, b] = H.map((f) => f(bul[bul.length - 1][1], 1)), up = (p) => [p[0], p[1] + h, p[2]]; quad(T, a, b, up(b), up(a), col); quad(T, b, a, up(a), up(b), col); } // the flat of the bow, between the two sides
    return H;
  }
  const panesOn = (T, x, y0, z, n, w, gap, h, side) => { const GLASS = rgb('#1D3040'); for (let i = 0; i < n; i++) { const o = i * (w + gap); if (side) quad(T, [x + o, y0, z], [x + o + w, y0, z], [x + o + w, y0 + h, z], [x + o, y0 + h, z], GLASS, null, i % 3 ? 0 : -1); else quad(T, [x, y0, z + o], [x, y0, z + o + w], [x, y0 + h, z + o + w], [x, y0 + h, z + o], GLASS, null, i % 3 ? 0 : -1); } };
  const railOn = (T, P, h, step) => { const W = rgb('#F1EEE6'); for (let i = 0; i + 1 < P.length; i++) { const a = P[i], b = P[i + 1], n = Math.max(1, Math.round(Math.hypot(...sub(b, a)) / step)), w = h * 0.026; for (const k of [0.5, 1]) rod(T, add(a, [0, h * k, 0]), add(b, [0, h * k, 0]), w, W); for (let j = 0; j <= n; j++) { const p = add(a, mul(sub(b, a), j / n)); rod(T, p, add(p, [0, h, 0]), w, W); } } };
  function tugMesh() {
    const T = [], Z = FLEET.tug, HC = rgb('#1F4C6B'), DECK = rgb('#6F7F78'), WHITE = rgb('#F1EEE6'), GREY = rgb('#8E9AA0'), DARK = rgb('#20282E'), RUB = rgb('#2B353D'), RED = rgb('#B8432C'), YEL = rgb('#E2B13C'), STEEL = rgb('#A9B4BA'), GLASS = rgb('#1D3040'), ROPE = rgb('#C8B48A'), WOOD = rgb('#A98555');
    const H = shellOf(T, Z, 40, 12, HC, DECK, [[0.02, 0.9995]], 0.75), top = FORM.tug.top;
    // rubber all round: a thick roll at the bow for pushing, a strake along the side, and tyres
    for (const f of H) { for (const [a, b, dy, r, n] of [[0.66, 0.999, 0.55, 0.45, 16], [0.7, 0.999, -0.45, 0.34, 14], [0.01, 0.66, 0.0, 0.2, 14]]) { let q = null; for (let i = 0; i <= n; i++) { const p = f(a + (b - a) * i / n, 1), e = [p[0] + (p[0] > 12 ? 0.25 : 0), p[1] + dy, p[2]]; if (q) tube(T, q, e, r, r, i % 2 ? DARK : RUB, 8); q = e; } }
      for (let i = 0; i < 6; i++) { const p = f(0.13 + i * 0.09, 0.86), s = Math.sign(p[2]); for (let k = 0; k < 10; k++) { const c = (j) => [p[0] + 0.42 * Math.cos(j / 10 * TAU), p[1] - 0.1 + 0.42 * Math.sin(j / 10 * TAU), p[2] + s * 0.24]; tube(T, c(k), c(k + 1), 0.17, 0.17, RUB, 5); } } }
    for (const [dy, r] of [[0.55, 0.45], [-0.45, 0.34]]) { const [a, b] = H.map((f) => { const p = f(0.999, 1); return [p[0] + 0.25, p[1] + dy, p[2]]; }); tube(T, a, b, r, r, DARK, 10); }
    box(T, -14, -5.5, 1.48, 1.56, -3.6, 3.6, WOOD); // the wooden towing deck
    // the house, the bridge deck and a wheelhouse with windows all round, also in its roof
    const y0 = 1.5, y1 = 4.6, y2 = 6.9, y3 = 9.5; box(T, -0.6, 7.6, y0, y1, -3.7, 3.7, WHITE); box(T, -1.1, 8, y1, y1 + 0.12, -4, 4, GREY); box(T, 0, 6.6, y1, y2, -3, 3, WHITE); box(T, -0.5, 7, y2, y2 + 0.12, -3.4, 3.4, GREY);
    for (const z of [-3.72, 3.72]) panesOn(T, 1, 2.9, z, 5, 0.7, 0.6, 0.7, true); for (const z of [-3.02, 3.02]) panesOn(T, 1, 5.4, z, 4, 0.7, 0.6, 0.7, true); panesOn(T, 7.62, 3.1, -2.6, 4, 0.8, 0.6, 0.7, false); panesOn(T, 6.62, 5.4, -2.1, 3, 0.8, 0.7, 0.7, false);
    { const lean = (x, y, z) => { const k = 1 + 0.1 * (y - y2) / (y3 - y2); return [3.3 + (x - 3.3) * k, y, z * k]; }, ring = (a, b, col, k) => { const C = [[0.7, -2.5], [5.9, -2.5], [5.9, 2.5], [0.7, 2.5]]; C.forEach(([x, z], i) => { const [p, q] = C[(i + 1) % 4]; quad(T, lean(x, a, z), lean(p, a, q), lean(p, b, q), lean(x, b, z), col, null, k); }); };
      ring(y2, y2 + 0.95, WHITE); ring(y2 + 0.95, y3 - 0.25, GLASS); ring(y3 - 0.25, y3, WHITE); for (let i = 0; i <= 4; i++) for (const z of [-2.53, 2.53]) rod(T, lean(0.72 + i * 1.295, y2 + 0.9, z), lean(0.72 + i * 1.295, y3 - 0.2, z), 0.06, WHITE); for (let i = 1; i < 4; i++) for (const x of [0.68, 5.92]) rod(T, lean(x, y2 + 0.9, -2.5 + i * 1.25), lean(x, y3 - 0.2, -2.5 + i * 1.25), 0.06, WHITE);
      box(T, 0, 6.7, y3, y3 + 0.2, -3, 3, GREY); }
    for (const z of [-3.85, 3.85]) railOn(T, [[7.8, y1 + 0.12, z], [-1, y1 + 0.12, z]], 1, 1.1); for (const z of [-3.3, 3.3]) railOn(T, [[6.8, y2 + 0.12, z], [-0.4, y2 + 0.12, z]], 1, 1.2); railOn(T, [[-1, y1 + 0.12, -3.85], [-1, y1 + 0.12, 3.85]], 1, 1.3);
    // two uptakes with a red band, the mast with radar, and two fire monitors
    for (const s of [-1, 1]) { const a = s < 0 ? -2.9 : 1.7, b = a + 1.2; box(T, -2.7, -1.2, y0, 6.4, a, b, HC); box(T, -2.75, -1.15, 6.4, 7, a - 0.05, b + 0.05, RED); box(T, -2.7, -1.2, 7, 7.9, a, b, DARK); post(T, -1.95, (a + b) / 2, 7.9, 8.6, 0.28, 0.28, STEEL, 10, 1); }
    post(T, 2.4, 0, y3 + 0.2, y3 + 5.2, 0.18, 0.07, WHITE, 10, 1); box(T, 2.3, 2.5, y3 + 2.6, y3 + 2.78, -1, 1, WHITE); box(T, 2.55, 2.8, y3 + 3, y3 + 3.2, -0.9, 0.9, STEEL); pill(T, [4.6, y3 + 0.75, 1.4], [0.45, 0.5, 0.45], 1, 8, 12, WHITE);
    for (const s of [-1, 1]) { post(T, 5.6, s * 2.2, y3 + 0.2, y3 + 0.9, 0.12, 0.12, RED, 8, 1); tube(T, [5.5, y3 + 0.9, s * 2.2], [6.9, y3 + 1.5, s * 2.45], 0.13, 0.1, RED, 8); }
    // towing: a winch with two drums of rope behind the house, the yellow arch over the deck, and a winch and a post at the bow for pushing
    for (const s of [-1, 1]) { const a = s < 0 ? -2.1 : 0.2; tube(T, [-4.2, 2.6, a], [-4.2, 2.6, a + 1.9], 0.68, 0.68, ROPE, 14); for (const z of [a, a + 1.9]) tube(T, [-4.2, 2.6, z - 0.06], [-4.2, 2.6, z + 0.06], 1.02, 1.02, GREY, 16); } box(T, -5.1, -3.3, 1.5, 1.75, -2.4, 2.4, DARK);
    { const P = [[1.5, -2.9], [3.5, -2.6], [4.15, -1.9], [4.3, 0], [4.15, 1.9], [3.5, 2.6], [1.5, 2.9]]; for (let i = 0; i < 6; i++) tube(T, [-8.6, P[i][0], P[i][1]], [-8.6, P[i + 1][0], P[i + 1][1]], 0.2, 0.2, YEL, 10); for (const s of [-1, 1]) rod(T, [-7, 1.5, s * 2.8], [-8.6, 3.6, s * 2.5], 0.1, YEL); }
    { const y = top(11); tube(T, [10.8, y + 0.8, -1], [10.8, y + 0.8, 1], 0.5, 0.5, ROPE, 12); for (const z of [-1.05, 1.05]) tube(T, [10.8, y + 0.8, z - 0.06], [10.8, y + 0.8, z + 0.06], 0.75, 0.75, GREY, 14); for (const s of [-1, 1]) { rod(T, [13, y, s * 0.7], [13, y + 1.2, s * 0.7], 0.12, GREY); } rod(T, [13, y + 1.2, -0.75], [13, y + 1.2, 0.75], 0.14, GREY); }
    for (const [x, z] of [[-13, 3.6], [-6, 5], [8.8, 4.2]]) for (const s of [-1, 1]) for (const e of [-0.3, 0.3]) post(T, x + e, s * z, top(x), top(x) + 0.7, 0.14, 0.17, DARK, 8, 1);
    skin(T, (u, v) => { const x = 9.5 - 9 * u; return [x, -2.2 - 2.4 * v * (0.35 + 0.65 * u), 0]; }, 0, 1, 0, 1, 6, 2, rgb('#7A2E22')); // the skeg under her bow
    return T;
  }
  function tankerMesh() {
    const T = [], Z = FLEET.tanker, HC = rgb('#20303C'), DECK = rgb('#8A4636'), WHITE = rgb('#F1EEE6'), GREY = rgb('#8E9AA0'), DARK = rgb('#2A343C'), PIPE = rgb('#C9CFCB'), PIPE2 = rgb('#7FA08C'), YEL = rgb('#D9A441'), STEEL = rgb('#A9B4BA'), GLASS = rgb('#1D3040'), ORANGE = rgb('#D9642B'), RED = rgb('#B8432C'), D = 7.6;
    const H = shellOf(T, Z, 64, 14, HC, DECK, [[0.93, 0.9995]], 1.1); pill(T, [89, -6.6, 0], [6.2, 3.2, 2.7], 0.9, 10, 18, rgb('#7A2E22')); // the bulb under her bow
    for (const f of H) { let q = null; for (let i = 0; i <= 44; i++) { const a = f(0.004 + i / 44 * 0.905, 1), e = [a[0], a[1], a[2] * 0.985]; rod(T, e, add(e, [0, 1.1, 0]), 0.045, WHITE); if (q) for (const k of [0.55, 1.1]) rod(T, add(q, [0, k, 0]), add(e, [0, k, 0]), 0.04, WHITE); q = e; } }
    // the cargo deck: pipes along the middle on low frames, the manifold across her with a crane, hatches and vents over the tanks
    [[-1.9, 0.32, PIPE], [-0.95, 0.32, PIPE], [0, 0.26, PIPE2], [0.85, 0.32, PIPE], [1.8, 0.32, PIPE]].forEach(([z, r, c]) => tube(T, [-61, D + 1.5, z], [66, D + 1.5, z], r, r, c, 8)); for (let x = -58; x < 66; x += 8) { box(T, x - 0.15, x + 0.15, D, D + 1.2, -2.6, 2.6, GREY); }
    box(T, -61, 72, D + 2.55, D + 2.67, 3, 4.1, GREY); for (let x = -60; x < 72; x += 8.2) for (const z of [3.1, 4]) rod(T, [x, D, z], [x, D + 3.6, z], 0.06, WHITE); for (const z of [3.05, 4.05]) rod(T, [-61, D + 3.6, z], [72, D + 3.6, z], 0.05, WHITE); // the raised walkway
    for (let i = 0; i < 5; i++) { const x = -3.6 + i * 1.8; tube(T, [x, D + 1.9, -14.2], [x, D + 1.9, 14.2], 0.3, 0.3, i === 2 ? PIPE2 : PIPE, 8); for (const s of [-1, 1]) { tube(T, [x, D + 1.9, s * 14.2], [x, D + 1.9, s * 14.45], 0.5, 0.5, RED, 10); post(T, x, s * 11.4, D + 1.9, D + 2.9, 0.12, 0.12, DARK, 6); post(T, x, s * 11.4, D + 2.9, D + 3, 0.4, 0.4, RED, 10, 1); } } for (const s of [-1, 1]) box(T, -5, 5, D, D + 0.9, s * 14 - 1, s * 14 + 1, GREY);
    { post(T, 6.8, 0, D, D + 9.5, 0.9, 0.7, YEL, 12, 1); tube(T, [6.8, D + 9, 0], [-9, D + 11.5, 0], 0.45, 0.25, YEL, 8); rod(T, [6.8, D + 11.8, 0], [-5, D + 11.2, 0], 0.05, DARK); post(T, 6.8, 0, D + 9.5, D + 11.8, 0.3, 0.2, YEL, 8, 1); rod(T, [-8.8, D + 11.3, 0], [-8.8, D + 6, 0], 0.05, DARK); }
    for (let i = 0; i < 7; i++) for (const s of [-1, 1]) { const x = -51 + i * 17.4 + (i > 2 ? 3 : 0); post(T, x, s * 7.6, D, D + 0.9, 0.75, 0.75, GREY, 12, 1); post(T, x + 4.4, s * 5.4, D, D + 3, 0.16, 0.16, WHITE, 6); post(T, x + 4.4, s * 5.4, D + 3, D + 3.5, 0.34, 0.2, RED, 8, 1); box(T, x - 7.4, x - 7.1, D, D + 0.35, s * 8 - 6.6, s * 8 + 6.6, DECK); }
    // the house aft: five decks, the bridge with its wings out to the sides, the funnel and the lifeboat that falls free over the stern
    const a = -80, b = -66, F = 2.75, zb = D + 5 * F; box(T, a - 4, b + 0.5, D, D + F, -12.5, 12.5, WHITE); box(T, a, b, D + F, zb, -10.5, 10.5, WHITE); for (let i = 1; i <= 5; i++) { const y = D + i * F, w = i === 1 ? 13 : 11.2; box(T, a - (i === 1 ? 4.4 : 0.5), b + 0.9, y - 0.08, y + 0.08, -w, w, GREY); }
    for (let i = 0; i < 5; i++) { const y = D + 1.2 + i * F, w = i ? 10.52 : 12.52; for (const z of [-w, w]) panesOn(T, a + 1, y, z, 6, 0.9, 1.2, 0.9, true); panesOn(T, (i ? b : b + 0.5) + 0.02, y, -9, 9, 0.95, 1.15, 0.9, false); }
    box(T, -76, b + 0.6, zb, zb + 1.1, -9, 9, WHITE); box(T, -75.7, b + 0.4, zb + 1.1, zb + 2.35, -8.8, 8.8, GLASS); box(T, -76.2, b + 1, zb + 2.35, zb + 2.9, -9.2, 9.2, WHITE); for (let i = 0; i <= 9; i++) rod(T, [b + 0.45, zb + 1, -8.8 + i * 1.955], [b + 0.45, zb + 2.4, -8.8 + i * 1.955], 0.09, WHITE); for (let i = 0; i <= 5; i++) for (const z of [-8.85, 8.85]) rod(T, [-75.7 + i * 2, zb + 1, z], [-75.7 + i * 2, zb + 2.4, z], 0.09, WHITE);
    for (const s of [-1, 1]) { const p = s < 0 ? -16.1 : 9, q = s < 0 ? -9 : 16.1; box(T, -71, b + 0.6, zb - 0.1, zb + 0.1, p, q, GREY); box(T, b + 0.45, b + 0.6, zb, zb + 1.2, p, q, WHITE); box(T, -71, b + 0.6, zb, zb + 1.2, s * 16.05 - 0.07, s * 16.05 + 0.07, WHITE); rod(T, [-70, zb, s * 15], [-70, zb - 3, s * 10.5], 0.12, WHITE); }
    { const r = zb + 2.9; for (const z of [-9, 9]) railOn(T, [[b + 0.8, r, z], [-76, r, z]], 1.1, 1.8); railOn(T, [[b + 0.8, r, -9], [b + 0.8, r, 9]], 1.1, 2.2); post(T, -71, 0, r, r + 7.5, 0.35, 0.16, WHITE, 10, 1); box(T, -71.2, -70.8, r + 3, r + 3.25, -2.4, 2.4, WHITE); box(T, -70.6, -70.2, r + 3.5, r + 3.85, -2, 2, STEEL); box(T, -70.7, -70.3, r + 5.2, r + 5.5, -1.3, 1.3, STEEL); pill(T, [-74, r + 1.3, 5], [0.9, 1, 0.9], 1, 8, 12, WHITE); post(T, -74, 5, r, r + 0.5, 0.2, 0.2, WHITE, 8); }
    box(T, -86, -81, D + F, D + 15, -3.4, 3.4, HC); box(T, -86.08, -80.92, D + 11, D + 13, -3.48, 3.48, WHITE); box(T, -85.8, -81.2, D + 15, D + 15.5, -3.1, 3.1, DARK); for (const z of [-1.6, 0, 1.6]) post(T, -83.5, z, D + 15.5, D + 17, 0.45, 0.45, DARK, 10, 1);
    { const A = [-81.5, D + 6.4, 7.6], B = [-90.5, D + 2.4, 7.6]; for (const z of [6.5, 8.7]) { rod(T, [A[0], A[1] - 0.9, z], [B[0], B[1] - 0.9, z], 0.14, ORANGE); for (const [x, y] of [[-82.5, D + 5.1], [-86, D + 3.5], [-89, D + 2.2]]) rod(T, [x, D, z], [x, y, z], 0.13, WHITE); } const d = norm(sub(B, A)), n = [-d[1], d[0], 0], c = mul(add(A, B), 0.5); skin(T, (u, v) => { const r = pw(Math.cos(u), 0.7); return add(add(add(c, mul(d, 4.2 * Math.sin(u))), mul(n, 1.25 * r * Math.cos(v))), [0, 0, 1.35 * r * Math.sin(v)]); }, -PI / 2, PI / 2, 0, TAU, 10, 14, ORANGE); }
    // the forecastle: windlasses, bollards, the foremast; and an anchor in its pipe on each side
    const y = D + 2.7; for (const z of [-3.4, 3.4]) { tube(T, [79, y + 1.1, z - 1.2], [79, y + 1.1, z + 1.2], 0.9, 0.9, STEEL, 14); box(T, 78, 80, y, y + 0.9, z - 1.5, z + 1.5, PIPE2); rod(T, [79.9, y + 1.1, z], [84.4, y + 0.5, z * 0.8], 0.14, DARK); }
    post(T, 77, 0, y, y + 10, 0.32, 0.18, WHITE, 10, 1); box(T, 76.95, 77.6, y + 9.4, y + 9.8, -0.25, 0.25, PIPE); for (const [x, z] of [[76.4, 9], [83, 5.4], [-87, 7], [-62.5, 14.4], [30, 14.8], [-25, 14.8]]) for (const s of [-1, 1]) for (const e of [-0.6, 0.6]) { const q = x > 75 ? y : D; post(T, x + e, s * z, q, q + 1.2, 0.27, 0.32, DARK, 8, 1); }
    for (const f of H) { const p = f(0.955, 0.86), s = Math.sign(p[2]); rod(T, [p[0], p[1], p[2] + s * 0.15], [p[0] - 0.7, p[1] - 2.6, p[2] + s * 0.05], 0.26, DARK); rod(T, [p[0] - 2, p[1] - 2.3, p[2] + s * 0.3], [p[0] + 0.6, p[1] - 2.9, p[2] - s * 0.1], 0.24, DARK); }
    return T;
  }
  // a propeller at c, of radius r, looking aft along a direction turned by the angle g about the upright through the place o
  function screwOn(T, o, d, g, r, n, spin, col) {
    const cg = Math.cos(g), sg = Math.sin(g), P = (x, y, z) => [o[0] + x * cg + z * sg, o[1] + y, o[2] - x * sg + z * cg]; tube(T, P(d + 0.25 * r, 0, 0), P(d - 0.4 * r, 0, 0), 0.24 * r, 0.12 * r, col, 10, SHINY);
    for (let i = 0; i < n; i++) { const a = spin + i * TAU / n; skin(T, (u, w) => { const R = r * (0.18 + 0.82 * u), b = 0.4 * r * Math.sin(PI * (0.18 + 0.78 * u)) * w, f = 1.1 - 0.6 * u, q = a + b * Math.cos(f) / R; return P(d + b * Math.sin(f), R * Math.cos(q), R * Math.sin(q)); }, 0, 1, -1, 1, 5, 4, col, SHINY); }
    return P;
  }
  function tugMoving(V, O) { // two propellers in rings, each under a leg that turns all the way round
    const T = [], BR = rgb('#C9984A'), LEAD = rgb('#5C6B75'); for (const s of [-1, 1]) {
      const g = V.rud + (V.thr || 0) * (s < 0 ? 70 : 110) * DEG, o = [-10, -3.5, s * 2.5], P = screwOn(T, o, -0.75, g, 1.02, 4, s * V.spin, BR); tube(T, [o[0], -1.4, o[2]], [o[0], -3.2, o[2]], 0.5, 0.34, LEAD, 12); tube(T, P(0.75, 0, 0), P(-0.5, 0, 0), 0.26, 0.34, LEAD, 10);
      skin(T, (u, v) => { const x = -0.25 - 1.0 * u, r = 1.24 - 0.12 * u; return P(x, r * Math.cos(v), r * Math.sin(v)); }, 0, 1, 0, TAU, 2, 22, rgb('#8E9CA5')); skin(T, (u, v) => { const x = -0.25 - 1.0 * u, r = 1.1; return P(x, r * Math.cos(v), r * Math.sin(v)); }, 0, 1, 0, TAU, 1, 22, LEAD); rod(T, P(-0.1, 0, 0), P(-0.35, 1.2, 0), 0.09, LEAD);
    }
    const n = Math.min(T.length, O.length); for (let i = 0; i < n; i++) O[i] = T[i]; return n / NF;
  }
  function tankerMoving(V, O) {
    const T = [], BR = rgb('#C9984A'), LEAD = rgb('#7A2E22'), y = -7.1; tube(T, [-70, y, 0], [-79.6, y, 0], 1.9, 0.95, LEAD, 16); screwOn(T, [-80.4, y, 0], 0, 0, 3.4, 5, V.spin, BR);
    const cr = Math.cos(V.rud), sr = Math.sin(V.rud), P = (x, q, z) => [-86 + x * cr + z * sr, q, -x * sr + z * cr], w = (u, q, s) => P(1.9 - 5 * u, q, s * 0.5 * Math.sin(PI * Math.pow(u, 0.6)));
    for (const s of [-1, 1]) skin(T, (u, q) => w(u, q, s), 0, 1, -10.6, -2.6, 10, 1, LEAD); for (const q of [-10.6, -2.6]) skin(T, (u, s) => w(u, q, s), 0, 1, -1, 1, 10, 1, LEAD); tube(T, P(0, -2.6, 0), P(0, 1, 0), 0.45, 0.45, STEELC, 10);
    const n = Math.min(T.length, O.length); for (let i = 0; i < n; i++) O[i] = T[i]; return n / NF;
  }
  // How each ship is shown: her mesh and moving parts; the eye on the bridge; the camera behind and above her; the one under water [x, y, away];
  // her lights: on the port side (the starboard one mirrors it), astern, at the masthead; the box that shades the sea and mirrors in it; and her shape on the dial.
  Object.assign(FLEET.coaster, { mesh: shipMesh, moving: shipMoving, eye: EYE2, far: [100, 31], high: [55, 150], ahead: 12, low: [-39.5, -3.2, 9], lamps: { side: [-32, 11.4, -4.4], stern: [-43.8, 3.4, 0], mast: [[33.7, 10.9, 0], [-36.4, 17.6, 0]] }, box: [[-1, 0.9, 0], [41, 1, 5.9]], dial: 0.17 });
  Object.assign(FLEET.tug, { mesh: tugMesh, moving: tugMoving, eye: [6.5, 9, 0], far: [46, 15], high: [26, 78], ahead: 5, low: [-10, -3.1, 6.5], lamps: { side: [3.4, 9.2, -2.9], stern: [-15.8, 2.4, 0], mast: [[2.6, 14.4, 0]] }, box: [[0, 1.2, 0], [14.5, 1.2, 5]], dial: 0.36 });
  Object.assign(FLEET.tanker, { mesh: tankerMesh, moving: tankerMoving, eye: [-64.9, 23.2, 0], far: [185, 56], high: [100, 285], ahead: 26, low: [-82, -6.8, 15], lamps: { side: [-64.9, 22.2, -16.4], stern: [-90.4, 9, 0], mast: [[77.9, 19.9, 0], [-70.6, 31.5, 0]] }, box: [[-1, 4, 0], [86, 4, 15]], dial: 0.17 });
  // ---------------- other boats, the anchor and its chain, the mooring lines, and the lights at night
  function craftMesh(kind, far) {
    if (kind === 'sail') { // the same kind of yacht under sail on starboard tack, the wind from her side
      const q = -18 * DEG, O = new Float32Array(MOVE), n = moving({ far: far ? 2 : 1, up: 1, reef: 0, boom: q * 2, jib: q * 1.7, flapM: 0, flapJ: 0, bM: 1, bJ: 1, rud: 0, t: 0, spin: 0, p: [0, 0, 0] }, O, false), M = boatMesh(far ? 2 : 1), T = [...M.out, ...M.inside], NAVY = rgb('#1F4C6B'); for (let i = 0; i < T.length; i += NF) if (T[i + 9] === 1) for (let k = 0; k < 3; k++) T[i + 6 + k] = NAVY[k]; for (let i = 0; i < n * NF; i++) T.push(O[i]); return T;
    }
    // a motor boat of 11 m: a bow that flares out over a sharp stem, a rounded cabin, an open cockpit behind it
    const O = [], WHITE = rgb('#F2EFE7'), BLUE2 = rgb('#274E66'), GL = rgb('#1B2A34'), STEEL = rgb('#A9B4BA'), DK = rgb('#CDB58C'), SEAT = rgb('#8FA3AE'), by = (a, b) => far ? b : a;
    const fw = (x) => clamp((x + 0.6) / 6.2, 0, 1), W = (x) => (1.68 + 0.12 * clamp((x + 5.4) / 3, 0, 1)) * Math.pow(Math.max(0, 1 - fw(x) ** 2.6), 0.62) + 0.02, D = (x) => 1.05 + 0.7 * fw(x) ** 1.7, low = (x) => -0.5 + 0.55 * fw(x) ** 4;
    const H = (s) => (x, v) => { x = clamp(x, -5.4, 5.6); v = clamp(v, 0, 1); return [x - 0.95 * fw(x) ** 2 * (1 - v), low(x) + (D(x) - low(x)) * v, s * W(x) * Math.pow(v, 0.3 + 0.75 * fw(x))]; };
    for (const s of [-1, 1]) { for (const [a, b, n] of [[-5.4, 0, by(4, 2)], [0, 5.6, by(13, 6)]]) { skin(O, H(s), a, b, 0, 1, n, by(11, 6), WHITE, 1); skin(O, (x, v) => add(H(s)(x, 0.9 - 0.07 * v), [0, 0, s * 0.02]), a, b, 0, 1, n, 1, BLUE2); if (!far) skin(O, (x, v) => { const p = H(s)(x, 1); return [p[0], p[1] + 0.035 * Math.sin(v), p[2] + s * 0.035 * Math.cos(v)]; }, a, b, -PI / 2, PI / 2, n, 3, STEEL, SHINY); } }
    skin(O, (v, q) => { const p = H(1)(-5.4, v); return [-5.4, p[1], p[2] * q]; }, 0, 1, -1, 1, by(14, 6), 1, WHITE, 1); // the transom
    const deck = (a, b, n) => skin(O, (x, q) => [x, D(x) - 0.01, W(x) * q], a, b, -1, 1, n, 1, DK, null); deck(-2.7, 5.6, by(20, 7));
    // the cockpit behind the cabin: a floor half a metre down, side decks and a bench across the stern
    for (const s of [-1, 1]) { const w = 1.3 * s; quad(O, [-5.4, 1.04, s * W(-5.4)], [-2.7, 1.04, s * W(-2.7)], [-2.7, 1.04, w], [-5.4, 1.04, w], DK); quad(O, [-5.2, 0.55, w], [-2.7, 0.55, w], [-2.7, 1.04, w], [-5.2, 1.04, w], WHITE); }
    quad(O, [-5.2, 0.55, -1.3], [-2.7, 0.55, -1.3], [-2.7, 0.55, 1.3], [-5.2, 0.55, 1.3], DK, null, far ? 0 : TEAKY); quad(O, [-5.4, 1.04, -1.3], [-5.2, 1.04, -1.3], [-5.2, 1.04, 1.3], [-5.4, 1.04, 1.3], DK); quad(O, [-5.2, 0.55, -1.3], [-5.2, 0.55, 1.3], [-5.2, 1.04, 1.3], [-5.2, 1.04, -1.3], WHITE);
    pill(O, [-4.9, 0.78, 0], [0.26, 0.2, 1.2], 0.3, by(4, 3), by(12, 8), SEAT);
    // the cabin and the low trunk in front of it, both of the same rounded kind
    const e = 0.3, C = hump((x) => 1.32 - 0.25 * clamp((x + 0.2) / 2.2, 0, 1) ** 2, (x) => 1.25 * Math.pow(1 - clamp((x - 0.3) / 1.75, 0, 1) ** 1.8, 0.5), () => 1.0, e), N = by(18, 10), house = (S, a, m, b) => { skin(O, S, a, m, -PI / 2, PI / 2, by(3, 1), N, WHITE); skin(O, (q, v) => S(m + (b - m) * Math.sin(q), v), 0, PI / 2, -PI / 2, PI / 2, by(9, 4), N, WHITE); };
    house(C, -2.7, 0.3, 2.05); house(hump((x) => 1.05 - 0.55 * clamp((x - 1.4) / 2.7, 0, 1) ** 2, (x) => 0.42 * Math.pow(1 - clamp((x - 2.2) / 1.9, 0, 1) ** 2, 0.6), (x) => D(x) - 0.03, 0.4), 1.2, 2.2, 4.1);
    skin(O, (q, v) => { const p = C(-2.7, v); return [-2.7, 0.9 + (p[1] - 0.9) * q, p[2] * q]; }, 0, 1, -PI / 2, PI / 2, 1, N, WHITE); quad(O, [-2.7, 0.55, -1.3], [-2.7, 0.55, 1.3], [-2.7, 1.05, 1.3], [-2.7, 1.05, -1.3], WHITE); box(O, -2.73, -2.69, 0.56, 2.05, -0.36, 0.36, GL);
    const a0 = upTo(0.5, e), a1 = upTo(0.88, e); for (const s of [-1, 1]) for (const [a, b] of far ? [[-2.4, 0.9]] : [[-2.45, -1.35], [-1.2, -0.1], [0.05, 1.05]]) { if (!far) skin(O, C, a - 0.04, b + 0.04, s * (a0 + 0.03), s * (a1 - 0.05), 3, 3, STEEL, SHINY, s * 0.008); skin(O, C, a, b, s * a0, s * a1, by(4, 2), by(4, 2), GL, SHINY, s * 0.02); }
    skin(O, (q, v) => C(0.3 + 1.75 * q, v), 0.72, 0.95, -1.05, 1.05, by(6, 2), by(12, 6), GL, SHINY, -0.02); // the windscreen
    pill(O, [-0.95, 2.44, 0], [2.0, 0.05, 1.36], 0.35, by(6, 3), by(20, 12), WHITE); tube(O, [-0.8, 2.45, 0], [-1.1, 4.3, 0], 0.05, 0.025, WHITE, by(8, 4));
    if (!far) {
      pill(O, [-0.95, 3.25, 0], [0.3, 0.11, 0.3], 0.8, 6, 12, WHITE); box(O, -1.05, -0.95, 3.0, 3.16, -0.05, 0.05, WHITE); box(O, -5.75, -5.4, 0.28, 0.34, -1.2, 1.2, DK);
      for (const s of [-1, 1]) { let p = null; for (const x of [0.9, 2, 3, 3.9, 4.7, 5.4]) { const q = [x, D(x) + 0.6, s * Math.max(0.05, W(x) - 0.1)]; tube(O, [x, D(x) - 0.02, q[2]], q, 0.015, 0.015, STEEL, 6, SHINY); if (p) tube(O, p, q, 0.017, 0.017, STEEL, 6, SHINY); p = q; } tube(O, p, [5.42, p[1], 0], 0.017, 0.017, STEEL, 6, SHINY); for (const x of [-4.2, 3.4]) tube(O, [x - 0.13, D(x) + 0.06, s * (W(x) - 0.16)], [x + 0.13, D(x) + 0.06, s * (W(x) - 0.16)], 0.02, 0.02, STEEL, 6, SHINY); for (const x of [-3.6, -0.6]) pill(O, [x, 0.72, s * (W(x) + 0.09)], [0.11, 0.3, 0.11], 0.8, 5, 8, BLUE2); }
      pill(O, [2.75, D(2.75) + 0.42, 0], [0.28, 0.035, 0.28], 0.25, 4, 16, GL, SHINY); rod(O, [-1.3, 2.45, 0.9], [-1.6, 4.0, 0.9], 0.01, WHITE);
    }
    return O;
  }
  // how another boat lies on the waves: her axes, and the height of the water under her
  function afloat(V, q) {
    const d = Math.hypot(q.x - V.p[0], q.z - V.p[2]), y = height(V.sea, q.x, q.z, V.t, d), k = 4, sh = Math.sin(q.hdg), ch = Math.cos(q.hdg), up = (a, b) => height(V.sea, q.x + a * sh + b * ch, q.z - a * ch + b * sh, V.t, d);
    return { ...axes({ hdg: q.hdg, pitch: Math.atan((up(k, 0) - up(-k, 0)) / (2 * k)) * 0.7, heel: q.kind === 'sail' ? -15 * DEG : Math.atan((up(0, -2) - up(0, 2)) / 4) * 0.4 }), y };
  }
  const GEAR = 24 * 36 * NF, CHROME = rgb('#A9B4B9'), ROPE = rgb('#E9DFC4');
  // the anchor on its roller or on the ground with the chain to it, and the lines when she is tied up; places as seen from the boat
  function gear(V, A, O) {
    if (V.ship) return 0;
    const L = [], at = (q) => place(A, q), rel = (x, y, z) => [x - V.p[0], y - V.p[1], z - V.p[2]], hook = (p, f, u, s) => { const g = (a, b, c) => add(p, add(mul(f, a), add(mul(u, b), mul(s, c)))); rod(L, g(0, 0, 0), g(0.56, -0.13, 0), 0.04, CHROME); rod(L, g(0.54, -0.13, -0.22), g(0.54, -0.13, 0.22), 0.035, CHROME); for (const q of [-1, 1]) rod(L, g(0.54, -0.13, q * 0.22), g(0.35, -0.25, q * 0.26), 0.03, CHROME); };
    if (!V.an) hook(at([6.9, 1.55, 0.14]), A.f, A.u, A.s);
    else {
      const a = V.an, deep = a.out >= a.h, gy = ground(a.x, a.z) + 0.15, top = at([7.3, 1.45, 0.14]), b = deep ? rel(a.x, gy, a.z) : add(top, [0, -a.out, 0]), w = [b[0] - top[0], 0, b[2] - top[2]], d = Math.hypot(w[0], w[2]) || 1, h = top[1] - b[1], slack = Math.max(0, a.out - Math.hypot(d, h)), dir = d > 0.5 ? [w[0] / d, 0, w[2] / d] : A.f;
      hook(b, dir, [0, 1, 0], cross(dir, [0, 1, 0])); let p = top; const N = 14, e = 1 + Math.min(5, 1.2 + slack * 1.6); for (let i = 1; i <= N; i++) { const u = i / N, q = [top[0] + w[0] * u, b[1] + h * Math.pow(1 - u, deep ? e : 1), top[2] + w[2] * u]; rod(L, p, q, 0.035, CHROME); p = q; }
    }
    if (V.moored) { const sd = Math.sin(V.hdg) > 0 ? 1 : -1, z = BERTH.z + 2.75; for (const [x, dx] of [[6.2, 2.6], [-6.6, -2.6], [1.5, -4.5], [-2, 4.5]]) { const a = at([x, deckY(x) + 0.1, sd * (halfB(x) - 0.1)]), b = rel(V.p[0] + sd * (x + dx), 0.6, z), m = add(mul(add(a, b), 0.5), [0, -0.12, 0]); rod(L, a, m, 0.022, ROPE); rod(L, m, b, 0.022, ROPE); } for (const x of [3, 0, -3.4]) rod(L, at([x, deckY(x) - 0.1, sd * (halfB(x) + 0.1)]), at([x, 0.25, sd * (halfB(x) + 0.1)]), 0.11, rgb('#2F5D7C')); }
    const n = Math.min(L.length, O.length); for (let i = 0; i < n; i++) O[i] = L[i]; return n / NF;
  }
  // The lights. Each buoy has its own rhythm, as on a chart; the red and green on the moles burn steadily. A boat's lights are
  // seen only from the side they point to: red to port, green to starboard, white astern, and a white one ahead under engine.
  const LAMPS = 420 * 6 * 10, beat = (t, period, on, n) => { const q = t - period * Math.floor(t / period); for (let i = 0; i < (n || 1); i++) if (q >= i * 1.6 && q < i * 1.6 + on) return true; return false; };
  const RED1 = [1, 0.13, 0.08], GREEN1 = [0.08, 1, 0.42], WHITE1 = [1, 0.95, 0.82], YELLOW1 = [1, 0.75, 0.12], WARM = [1, 0.66, 0.3];
  const BUOY_LIGHT = { port: [RED1, 4, 0.9, 1, 4.4], stbd: [GREEN1, 4, 0.9, 1, 4.5], safe: [WHITE1, 4, 2, 1, 4.7], danger: [WHITE1, 5, 0.6, 2, 5.1], special: [YELLOW1, 5, 0.9, 1, 4.2] };
  const STARS = Array.from({ length: 170 }, (_, i) => { const a = rnd(i + 0.13) * TAU, y = 0.06 + 0.9 * rnd(i + 0.57) ** 1.3, c = Math.sqrt(1 - y * y), k = 0.3 + 0.9 * rnd(i + 0.83) ** 3; return [[Math.sin(a) * c * 9000, y * 9000, Math.cos(a) * c * 9000], k]; });
  function shown(eye, at, hdg) { // which of a boat's lights the eye can see: [red, green, stern, masthead]
    const b = turn(Math.atan2(eye[0] - at[0], -(eye[2] - at[2])) - hdg) / DEG; return [b < 1 && b > -112.5, b > -1 && b < 112.5, Math.abs(b) > 112.5, Math.abs(b) < 112.5];
  }
  function lamps(V, A, eye, asp, O) {
    let n = 0; const quad6 = [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]], put = (p, c, k, sy, sx) => { if (n + 60 > O.length) return; for (const [x, y] of quad6) { O[n++] = p[0]; O[n++] = p[1]; O[n++] = p[2]; O[n++] = c[0] * k; O[n++] = c[1] * k; O[n++] = c[2] * k; O[n++] = x; O[n++] = y; O[n++] = (sx || sy) / asp; O[n++] = sy; } };
    const LT = V.light, see = (D) => LT.lamps * Math.exp(-((D / (LT.fog * 1.5)) ** 2)), lamp = (p, c, big) => { // p as seen from the boat; it is drawn a little nearer than it is, so that its own post does not hide it
      const d = sub(p, eye), D = Math.hypot(...d), s = clamp((big || 1) * 2.2 / D, 0.019 * Math.sqrt(big || 1), 0.11), k = 1 - Math.min(0.5, 1.6 / D); const q = see(D); if (q < 0.02) return; put(add(eye, mul(d, k)), c, q, s);
      const hp = p[1] + V.p[1], he = eye[1] + V.p[1]; if (hp > 0.5 && he > 0.3 && D > 12) { const f = he / (he + hp), x = eye[0] + d[0] * f, z = eye[2] + d[2] * f; put([x, 0.35 + height(V.sea, x + V.p[0], z + V.p[2], V.t) - V.p[1], z], c, 0.35 * q, Math.min(0.2, s * 3.2), s * 0.8); } // its path on the water
    };
    const st = clamp(LT.dark * 2 - 1, 0, 1) * (1 - LT.ov); if (st > 0.05) for (const [p, k] of STARS) put(p, [0.85, 0.92, 1], k * st, 0.0075);
    const rel = (x, y, z) => [x - V.p[0], y - V.p[1], z - V.p[2]], t = V.t;
    BUOYS.forEach((b, i) => { const [c, T, on, m, y] = BUOY_LIGHT[b.kind]; if (beat(t + i * 1.37, T, on, m)) lamp(rel(b.x, y + height(V.sea, b.x, b.z, t), b.z), c, 1.3); });
    lamp(rel(HB.x0, 9.5, HB.gate[0] - 5), RED1, 1.7); lamp(rel(HB.x0, 9.5, HB.gate[1] + 5), GREEN1, 1.7); if (beat(t, 10, 0.8, 2)) lamp(rel(LIGHTHOUSE[0], ground(...LIGHTHOUSE) + 26, LIGHTHOUSE[1]), WHITE1, 5);
    for (let z = HB.z0 + 19; z < HB.z1; z += 18) lamp(rel(HB.x1 + 4.4, HB.quay + 5.2, z), WARM, 0.9); for (const [a, b, z] of PONTOONS) for (let x = a + 4; x < b; x += 14) lamp(rel(x, 1.6, z), WARM, 0.4);
    const boat = (at, F, hdg, eng, anchored, H) => { const v = shown(eye, at, hdg), on = (q) => add(at, place(F, q)); if (anchored) return lamp(on([H ? 1 : 6.6, H || 2.6, 0]), WHITE1, 0.8); if (v[0]) lamp(on([H ? 3.2 : 6.6, 2, -0.35]), RED1, 0.8); if (v[1]) lamp(on([H ? 3.2 : 6.6, 2, 0.35]), GREEN1, 0.8); if (v[2]) lamp(on([H ? -5.4 : -7.2, 1.9, 0]), WHITE1, 0.6); if (eng && v[3]) lamp(on([H ? -1.1 : 1.4, H || 11.6, 0]), WHITE1, 0.8); };
    if (V.ship) { const L = fleet(V.ship).lamps, [x, y, z] = L.side, v = shown(eye, [0, 0, 0], V.hdg), on = (q) => place(A, q); if (v[0]) lamp(on([x, y, z]), RED1, 1); if (v[1]) lamp(on([x, y, -z]), GREEN1, 1); if (v[2]) lamp(on(L.stern), WHITE1, 0.8); if (v[3]) for (const q of L.mast) lamp(on(q), WHITE1, 1); } // 50 m or longer: two white lights ahead, the one aft higher
    else if (!V.moored) boat([0, 0, 0], A, V.hdg, Math.abs(V.eng) > 0.02, !!V.an); for (const q of V.others) { const F = afloat(V, q); boat(rel(q.x, F.y, q.z), F, q.hdg, q.kind !== 'sail', false, { motor: 4.4, tug: 14 }[q.kind] || 0); }
    return n / 10;
  }
  function buoyMesh(kind) {
    const O = [], RED = rgb('#C6281E'), GREEN = rgb('#17995A'), BLACK = rgb('#22262A'), YELLOW = rgb('#E8B71C'), WHITE = rgb('#F5F2EA'), ball = (y, r, c) => { for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI, b = (i + 1) / 4 * Math.PI; post(O, 0, 0, y - r * Math.cos(a), y - r * Math.cos(b), Math.max(0.001, r * Math.sin(a)), Math.max(0.001, r * Math.sin(b)), c, 10); } };
    if (kind === 'port') { post(O, 0, 0, -0.8, 1.5, 1, 1, RED, 16, 1); post(O, 0, 0, 1.5, 3.3, 0.16, 0.12, RED, 6); post(O, 0, 0, 3.3, 4.1, 0.38, 0.38, RED, 12, 1); } // a can, with a can on top
    if (kind === 'stbd') { post(O, 0, 0, -0.8, 0.4, 1, 1, GREEN, 16); post(O, 0, 0, 0.4, 2.6, 1, 0.1, GREEN, 16, 1); post(O, 0, 0, 2.6, 3.3, 0.1, 0.1, GREEN, 6); post(O, 0, 0, 3.3, 4.2, 0.45, 0.01, GREEN, 12); } // a cone, with a cone on top
    if (kind === 'safe') { for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, b = (i + 1) / 12 * TAU, c = i % 4 < 2 ? RED : WHITE, P = (q, y, r) => [r * Math.cos(q), y, r * Math.sin(q)]; quad(O, P(a, -0.8, 1), P(b, -0.8, 1), P(b, 0.9, 1), P(a, 0.9, 1), c); quad(O, P(a, 0.9, 1), P(b, 0.9, 1), P(b, 3.4, 0.3), P(a, 3.4, 0.3), c); } ball(3.95, 0.45, RED); } // red and white upright stripes, one red ball
    if (kind === 'danger') { post(O, 0, 0, -0.8, 1.0, 1, 0.75, BLACK, 16); post(O, 0, 0, 1.0, 2.1, 0.75, 0.5, RED, 16); post(O, 0, 0, 2.1, 3.2, 0.5, 0.25, BLACK, 16, 1); ball(3.6, 0.36, BLACK); ball(4.5, 0.36, BLACK); } // black with a red band, two black balls
    if (kind === 'special') { post(O, 0, 0, -0.8, 0.4, 1, 1, YELLOW, 16); post(O, 0, 0, 0.4, 2.8, 1, 0.18, YELLOW, 16, 1); rod(O, [-0.45, 3.0, 0], [0.45, 3.9, 0], 0.09, YELLOW); rod(O, [0.45, 3.0, 0], [-0.45, 3.9, 0], 0.09, YELLOW); } // yellow, with a cross
    return O;
  }
  // ---------------- the wake: foam behind the boat, and the two waves that spread about 19° to each side from the bow
  function wakeMesh(V, trail, O) {
    const big = V.ship ? fleet(V.ship) : null, k = big ? big.k : 1, hb = big ? big.B.beam / 2 : 0, bow = big ? 42.5 * k : 7.2, end = big ? 300 * k : 96, P = [[V.p[0], V.p[2]], ...trail.slice().reverse().map((q) => [q[0], q[1], q[2]])], sh = Math.sin(V.hdg), ch = Math.cos(V.hdg), sp = clamp(V.u / 3.6, 0, 1.2) ** 1.5; let n = 0; if (sp < 0.02 && !trail.length) return 0;
    const D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const len = D[D.length - 1];
    const R = []; let j = 0; for (let s = 0; s <= end; s += big ? (s < 100 * k ? 4 : 7) * k : s < 45 ? 1 : 3) { // s: metres behind the bow
      const a = s - bow; if (a > len) break; let x, z, dx = sh, dz = -ch, st = sp; if (a <= 0) { x = V.p[0] - sh * a; z = V.p[2] + ch * a; } else { while (j + 2 < D.length && D[j + 1] < a) j++; const f = (a - D[j]) / Math.max(0.01, D[j + 1] - D[j]), l = Math.max(0.01, D[j + 1] - D[j]); x = P[j][0] + (P[j + 1][0] - P[j][0]) * f; z = P[j][1] + (P[j + 1][1] - P[j][1]) * f; dx = (P[j][0] - P[j + 1][0]) / l; dz = (P[j][1] - P[j + 1][1]) / l; st = P[j + 1][2]; }
      R.push({ x, z, dx, dz, s, st: st * clamp((len + bow - s) / (big ? 40 * k : 8), 0, 1) }); // a young wake fades out at its end
    }
    const pt = (q, off, al, u) => { const x = q.x - q.dz * off, z = q.z + q.dx * off, rx = x - V.p[0], rz = z - V.p[2]; O[n++] = rx; O[n++] = height(V.sea, x, z, V.t, Math.hypot(rx, rz)) - V.p[1] + 0.035; O[n++] = rz; O[n++] = al; O[n++] = u; O[n++] = q.s; };
    const strip = (off, wid, al, parts = 1) => { for (let i = 0; i + 1 < R.length; i++) { const a = R[i], b = R[i + 1], A = al(a), E = al(b); if (A < 0.01 && E < 0.01) continue; const oa = off(a), ob = off(b), wa = wid(a), wb = wid(b); for (let k = 0; k < parts; k++) { const u = -1 + 2 * k / parts, w = -1 + 2 * (k + 1) / parts; for (const [q, o, l, v] of [[a, oa + wa * u, A, u], [b, ob + wb * u, E, u], [b, ob + wb * w, E, w], [a, oa + wa * u, A, u], [b, ob + wb * w, E, w], [a, oa + wa * w, A, w]]) pt(q, o, l, v); } } };
    if (big) { // two bow waves that leave the side of the hull, and the wide, flat water behind the propeller
      for (const sd of [-1, 1]) strip((q) => sd * ((q.s < 60 * k ? big.half(Math.min(43 * k, bow - q.s)) : hb) + 0.5 + q.s * 0.02 + Math.max(0, q.s - 60 * k) * 0.26), (q) => 0.7 + q.s * 0.016, (q) => q.st * Math.exp(-q.s / (120 * k)) * 0.85);
      strip(() => 0, (q) => 0.68 * hb + Math.max(0, q.s - 86 * k) * 0.022, (q) => (q.s < 84 * k ? 0 : q.st * 0.8 * Math.min(1, (q.s / k - 80) / 10) * Math.exp(-(q.s / k - 84) / 120)), 4); return n / 6;
    }
    for (const sd of [-1, 1]) strip((q) => sd * (q.s < 13 ? Math.max(halfB(7.2 - q.s) * 1.0, 0.1) + q.s * 0.1 : 2.2 + 1.3 + (q.s - 13) * 0.33), (q) => 0.35 + q.s * 0.018, (q) => q.st * Math.exp(-q.s / 34) * 0.9);
    strip(() => 0, (q) => 1.0 + 0.9 * (1 - Math.exp(-Math.max(0, q.s - 14) / 6)) + Math.max(0, q.s - 14) * 0.03, (q) => (q.s < 14 ? 0 : q.st * 0.85 * Math.min(1, (q.s - 13) / 5) * Math.exp(-(q.s - 14) / 30)), 4);
    return n / 6;
  }
  // The sea's grid: rings around the boat, fine near her and ever wider towards the horizon.
  function grid(seg) {
    const R = [0]; let r = 0.4; while (r < 13000) { R.push(r); r *= r < 220 ? 1 + 10.2 / seg : 1 + 30 / seg; }
    const P = [0, 0], I = []; for (let i = 1; i < R.length; i++) for (let k = 0; k < seg; k++) P.push(R[i] * Math.cos(k / seg * TAU), R[i] * Math.sin(k / seg * TAU));
    const id = (i, k) => i ? 1 + (i - 1) * seg + k % seg : 0;
    for (let i = 0; i + 1 < R.length; i++) for (let k = 0; k < seg; k++) { I.push(id(i, k), id(i + 1, k), id(i + 1, k + 1)); if (i) I.push(id(i, k), id(i + 1, k + 1), id(i, k + 1)); }
    return { P, I };
  }

  // ---------------- shaders
  const NW = WAVES.length;
  const num = (v) => v.map((x) => x.toFixed(4)).join(',');
  // The light of the moment, the same nine colours for every shader: L[0] where the sun is, L[1] and L[2] the sky at the horizon
  // and overhead, L[3] light from the sky, L[4] light from the sun, L[5] its glitter, L[6] its glow in the haze, L[7] how dark it is,
  // how far one can see (m) and how grey the sky is, L[8] the clouds: how far they have drifted, and how much of the sky they fill.
  const SKY = 'uniform vec3 Q[9];\n#define sun Q[0]\n#define nt Q[7].x\nfloat ng(){return 1.-.86*nt;}vec3 sky(vec3 d){float u=max(d.y,0.),s=max(dot(d,sun),0.);return mix(Q[1],Q[2],pow(u,.5))+Q[4]*(.14*pow(s,8.)+.22*pow(s,64.))*(1.-nt)*(1.-Q[7].z)+Q[6]*pow(s,3.)*exp(-u*5.);}'
    + 'float dith(){return (fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5)/255.;}';
  const BVS = 'attribute vec3 p,n,c;attribute float k;uniform mat4 VP,Mo;varying vec3 vn,vc,vw,vq;varying vec2 vk;void main(){vq=p;vec4 w=Mo*vec4(p,1.);vw=w.xyz;vn=mat3(Mo[0].xyz,Mo[1].xyz,Mo[2].xyz)*n;vc=c;vk=vec2(k,p.y);gl_Position=VP*w;}';
  // uw: the colour of the water when the eye is below the surface (its fourth number then says so)
  const FAR = 'uniform vec4 uw;vec3 deep(vec3 d){return uw.rgb*(.95+.55*d.y);}vec3 far(vec3 o,vec3 v,float D){if(uw.a>0.)return mix(deep(-v),o*vec3(1.0,1.4,1.45)+vec3(.02,.07,.08),exp(-D/26.));return mix(o,sky(normalize(vec3(-v.x,0.,-v.z))),1.-exp(-pow(D/Q[7].y,2.)));}';
  // Light on board: sl is the sun as seen from the boat (nothing when another thing is drawn), SC the corners of her two sails. A
  // place is in the shade when its line to the sun meets a sail, the deckhouse, or the edge of the cockpit it lies in.
  const TRI = 'uniform vec3 SC[6];float tr(vec3 o,vec3 l,vec3 a,vec3 b,vec3 c){vec3 e=b-a,f=c-a,h=cross(l,f),s=o-a,q=cross(s,e);float d=dot(e,h);if(abs(d)<.001)return 0.;float u=dot(s,h)/d,w=dot(l,q)/d;return dot(f,q)/d>.12?smoothstep(-.012,.012,min(min(u,w),1.-u-w)):0.;}';
  const SHD = 'uniform vec3 sl;' + TRI + 'float lit(){if(sl.y<.03||vq.y<.1)return 1.;float s=max(tr(vq,sl,SC[0],SC[1],SC[2]),tr(vq,sl,SC[3],SC[4],SC[5]));if(vq.y<1.33&&vq.x>-6.31&&vq.x<-2.49&&abs(vq.z)<1.16){vec2 q=vq.xz+sl.xz*(1.34-vq.y)/sl.y;s=max(s,1.-smoothstep(-.03,.03,min(min(q.x+6.3,-2.5-q.x),1.15-abs(q.y))));}'
    + 'vec3 i=1./(abs(sl)+1e-4),m=(vec3(-.3,1.35,0.)-vq)*i*sign(sl+1e-5),k=vec3(1.85,.3,1.)*i,a=m-k,b=m+k;s=max(s,smoothstep(0.,.12,min(b.x,min(b.y,b.z))-max(max(a.x,max(a.y,a.z)),0.)));return 1.-.85*s*smoothstep(.1,.3,vq.y);}';
  const BFS = SKY + FAR + 'uniform vec3 eye;uniform vec4 flat_;varying vec3 vn,vc,vw,vq;varying vec2 vk;' + SHD + 'void main(){if(flat_.a>0.){gl_FragColor=vec4(flat_.rgb,1.);return;}if(vk.x>2.95){gl_FragColor=vec4(vc,1.);return;}vec3 v=normalize(eye-vw),n=normalize(vn);if(dot(n,v)<0.)n=-n;'
    + 'float hu=step(.5,vk.x)*step(vk.x,1.5),cl=step(1.5,vk.x);vec3 c=vc;if(hu>.5)c=vk.y<.06?vec3(.48,.18,.12):vk.y<.17?vec3(.95,.94,.91):vc;'
    + 'float D=length(eye-vw),sh=cl>.5?1.:lit(),te=step(vk.x,-1.5)*step(-2.5,vk.x),gs=step(vk.x,-2.5);if(te>.5){float g=vq.z/.075;c*=1.-(1.-smoothstep(9.,24.,D))*(.5*smoothstep(.40,.47,abs(fract(g)-.5))+.12*fract(sin(floor(g)*12.9)*43.7));}'
    + 'vec3 l=Q[3]*(.8+.2*n.y)+Q[4]*sh*max(dot(n,sun),0.);if(cl>.5){l+=Q[4]*.6*max(-dot(n,sun),0.);c*=1.-.10*smoothstep(.03,.0,abs(fract((vk.x-2.)*7.)-.5));}float f=pow(1.-max(dot(n,v),0.),4.);vec3 o=c*l;if(vk.x<-.5&&vk.x>-1.5)o=mix(o,vec3(1.,.76,.40),nt);if(gs>.5)o=mix(o,sky(reflect(-v,n))*(.4+.6*sh),.22+.6*f)+sh*.5*Q[5]*pow(max(dot(reflect(-sun,n),v),0.),60.);o=mix(o,sky(reflect(-v,n)),hu*f*.35);o+=hu*.35*Q[5]*pow(max(dot(reflect(-sun,n),v),0.),40.);gl_FragColor=vec4(far(o,v,D)+dith(),1.);}';
  const NOISE = 'float hs(PR vec2 c){PR vec3 q=fract(vec3(c.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float ns(PR vec2 x,float m){PR vec2 i=floor(x),f=x-i;f=f*f*(3.-2.*f);PR vec2 a=mod(i,m),b=mod(i+1.,m);return mix(mix(hs(a),hs(vec2(b.x,a.y)),f.x),mix(hs(vec2(a.x,b.y)),hs(b),f.x),f.y);}';
  // The same waves as height() above: W holds each wave's direction and size, height, and phase at the boat; L its length.
  const WVS = 'attribute vec2 a;uniform mat4 VP;uniform PR vec4 W[' + NW + '];uniform PR float L[' + NW + '];uniform float lift;uniform PR vec4 HB;varying PR vec3 vw;varying float vl;void main(){float r=length(a),h=0.;'
    + 'for(int i=0;i<' + NV + ';i++)h+=W[i].z*(1.-smoothstep(L[i]*5.,L[i]*10.,r))*sin(dot(W[i].xy,a)+W[i].w);PR vec2 hq=abs(a-HB.xy)-HB.zw;vl=HB.z>0.?.12+.88*smoothstep(-12.,25.,max(hq.x,hq.y)):1.;h*=vl;vw=vec3(a.x,h-lift,a.y);gl_Position=VP*vec4(vw,1.);}';
  const WFS = SKY + FAR + 'uniform PR vec4 W[' + NW + '];uniform PR float L[' + NW + '];uniform vec3 eye;uniform vec4 flat_;uniform float amp,lift;uniform PR vec2 org;uniform PR vec4 GU[3];uniform PR vec3 pos;uniform sampler2D dm;uniform mat3 BM;uniform vec3 HC,HS;varying PR vec3 vw;varying float vl;' + TRI
    // how much of the boat a line from o towards l meets: her sails (x) and her hull (y), both in her own axes
    + 'vec2 meets(vec3 o,vec3 l){vec3 i=1./(abs(l)+1e-4),m=(HC-o)*i*sign(l+1e-5),k=HS*i,a=m-k,b=m+k;return vec2(max(tr(o,l,SC[0],SC[1],SC[2]),tr(o,l,SC[3],SC[4],SC[5])),smoothstep(0.,.5,min(b.x,min(b.y,b.z))-max(max(a.x,max(a.y,a.z)),0.)));}'
    // patchy noise that repeats every 64 m, fixed to the water: org is the boat's place within those 64 m
    + NOISE
    + 'void main(){if(flat_.a>0.){gl_FragColor=vec4(flat_.rgb,1.);return;}'
    + 'PR vec3 e=eye-vw;PR float d=length(e);vec3 v=e/d;vec2 s=vec2(0.);float lost=0.;'
    + 'for(int i=0;i<' + NW + ';i++){PR float q=dot(W[i].xy,vw.xz)+W[i].w;float f=1.-smoothstep(L[i]*18.,L[i]*75.,d),g=W[i].z*length(W[i].xy);s+=W[i].xy*W[i].z*cos(q)*f;lost+=g*g*(1.-f);}'
    // far away the single waves are too small to see: what is left of them is a rougher, duller mirror
    // the crests are not equally high everywhere, and small ripples run across them: each is a wave of its own, tied to a long one
    + 'PR vec2 oo=vw.xz+org;float near=1.-smoothstep(10.,60.,d);s*=.5+1.05*ns(oo*.125,8.);if(near>0.&&uw.a<=0.){PR float q0=dot(W[0].xy,vw.xz)+W[0].w,q1=dot(W[2].xy,vw.xz)+W[2].w;PR vec2 k1=vec2(1.767,1.080),k2=vec2(-1.374,2.258),k3=vec2(3.632,-1.963),k4=vec2(2.553,4.418);float ra=near*(.022+.03*min(amp,1.5));s+=ra*(normalize(k1)*cos(dot(k1,oo)+2.*q0)+normalize(k2)*cos(dot(k2,oo)+3.*q1)+.8*normalize(k3)*cos(dot(k3,oo)+4.*q0)+.7*normalize(k4)*cos(dot(k4,oo)-5.*q1));}'
    + 's*=vl;lost*=vl*vl;vec3 n=normalize(vec3(-s.x,1.,-s.y));'
    + 'if(uw.a>0.){float q=abs(dot(n,v));vec3 c=mix(deep(-v)*1.15,vec3(.62,.88,.90),smoothstep(.50,.86,q));c+=vec3(.5,.5,.4)*pow(max(dot(-v,sun),0.),24.);gl_FragColor=vec4(far(c,v,d)+dith(),1.);return;}'
    + 'float nv=max(dot(n,v),.02),ro=sqrt(lost);float F=.02+.98*pow(1.-nv,5.)/(1.+9.*ro);'
    + 'vec3 r=reflect(-v,n);r.y=abs(r.y)+ro*.5;r=normalize(r);float h=vw.y+lift;'
    + 'vec3 body=mix(vec3(.03,.16,.21),vec3(.09,.38,.39),clamp(.4+h*1.2+(s.x*sun.x+s.y*sun.z)*-.9,0.,1.)*(.45+.55*nv));'
    // over the shallows the ground shines through; pos.z says whether there is a bay at all
    + 'PR vec2 wp=vw.xz+pos.xy;float dep=pos.z>0.?16.*texture2D(dm,wp/(2.*pos.z)+.5).r:16.;body=mix(body,vec3(.17,.50,.47),.8*(1.-smoothstep(1.,7.5,dep)));body=mix(body,vec3(.60,.62,.46),.75*(1.-smoothstep(.1,1.6,dep)));'
    + 'body*=ng();PR float gs=0.;for(int i=0;i<3;i++)gs+=sin(dot(GU[i].xy,vw.xz)+GU[i].z);float gu=GU[0].w*smoothstep(.6,2.2,gs)*smoothstep(8.,40.,d);vec3 sr=sky(r);float su=1.;float r2=dot(vw,vw)/(HS.x*HS.x);if(r2<25.&&SC[2].y>-50.){float fa=1.-smoothstep(12.5,25.,r2);vec3 bo=BM*vw,lu=Q[3]*.8+Q[4]*.5;vec2 a=meets(bo,BM*r)*fa;sr=mix(mix(sr,lu*vec3(.90,.89,.86),a.x*.85),lu*vec3(.10,.19,.26),a.y*.9);if(sun.y>.03){a=meets(bo,BM*sun)*fa;su=1.-max(a.x,a.y);body*=.62+.38*su;}}vec3 c=mix(body,sr,F*(1.-.45*gu))*(1.-.22*gu);float w=220./(1.+60.*ro);c+=su*Q[5]*pow(max(dot(r,sun),0.),w)*(.9/(1.+40.*ro));'
    + 'float cr=smoothstep(.62,1.,h/(.2*amp+.02))*smoothstep(1.3,2.,amp)*(1.-smoothstep(40.,160.,d));if(cr>0.){PR vec2 o=vw.xz+org;float nz=.45*ns(o,64.)+.33*ns(o*3.,192.)+.22*ns(o*8.,512.);c=mix(c,vec3(.88,.92,.92)*ng(),smoothstep(.95-cr*.6,1.15-cr*.6,nz+.15)*.8);}'
    + 'if(dep<.9&&pos.z>0.){PR vec2 o=vw.xz+org;c=mix(c,vec3(.93,.95,.94)*ng(),smoothstep(.45,.7,ns(o*1.5,96.)*.6+.5*(1.-dep/.9)+h*.5)*.75*(1.-smoothstep(300.,900.,d)));}'
    + 'vec3 hz=sky(normalize(vec3(-v.x,.0,-v.z)));c=mix(c,hz,1.-exp(-pow(d/Q[7].y,2.)));gl_FragColor=vec4(c+dith(),1.);}';
  // the wake: a strip that fades to both edges, broken up by noise that stays with the water
  const KVS = 'attribute vec3 p;attribute vec3 k;uniform mat4 VP;varying PR vec3 vw;varying vec3 vk;void main(){vw=p;vk=k;vec4 g=VP*vec4(p,1.);g.z=g.w+(g.z-g.w)*g.w/max(g.w-.6,.3);gl_Position=g;}'; // judged 0.6 m nearer than it lies, or small crests cut holes in it
  const KFS = 'uniform PR vec2 org;uniform float nt;varying PR vec3 vw;varying vec3 vk;' + NOISE + 'void main(){PR vec2 o=vw.xz+org;float e=1.-vk.y*vk.y,n=.55*ns(o*1.,64.)+.45*ns(o*4.,256.);gl_FragColor=vec4(vec3(.93,.96,.96)*(1.-.8*nt),clamp(vk.x*e*smoothstep(.45-vk.x*.5,1.15-vk.x*.35,n+.2),0.,.9));}';
  const SVS = 'attribute vec2 a;uniform vec3 R,U,F;varying vec3 d;void main(){gl_Position=vec4(a,1.,1.);d=F+a.x*R+a.y*U;}';
  const SFS = SKY + FAR + NOISE + 'varying vec3 d;void main(){vec3 v=normalize(d);if(uw.a>0.){gl_FragColor=vec4(deep(v)+dith(),1.);return;}vec3 c=sky(v);float u=max(v.y,0.);if(Q[8].z>0.&&v.y>.0){PR vec2 p=v.xz/(v.y+.16)*2.2+Q[8].xy;float n=.52*ns(p,64.)+.26*ns(p*2.,128.)+.14*ns(p*4.,256.)+.08*ns(p*8.,512.),k=smoothstep(1.-Q[8].z,1.22-Q[8].z,n+.18);vec3 w=(Q[3]*1.15+Q[4]*(.35+.5*pow(max(dot(v,sun),0.),4.)))*(1.-.22*Q[7].z*n)*(1.04-.16*smoothstep(.95-Q[8].z,1.5-Q[8].z,n+.18));c=mix(c,w,k*.85*smoothstep(.0,.22,u));}c+=Q[5]*smoothstep(.9996,.9999,dot(v,sun))*(1.-.9*Q[7].z);gl_FragColor=vec4(c+dith(),1.);}';

  const persp = (fov, asp, n, f) => { const k = 1 / Math.tan(fov / 2); return [k / asp, 0, 0, 0, 0, k, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; };
  const look = (e, c, u) => { const z = norm(sub(e, c)), x = norm(cross(u, z)), y = cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; };
  // a light: a small square that always faces the eye, bright in the middle with a soft glow round it
  const LVS = 'attribute vec3 p;attribute vec3 c;attribute vec4 q;uniform mat4 VP;varying vec3 vc;varying vec2 vq;void main(){vc=c;vq=q.xy;vec4 g=VP*vec4(p,1.);g.xy+=q.xy*q.zw*g.w;gl_Position=g;}';
  const LFS = 'varying vec3 vc;varying vec2 vq;void main(){float r=length(vq);gl_FragColor=vec4(vc*(smoothstep(.26,.12,r)+.4*pow(max(0.,1.-r),3.))+vec3(.5)*smoothstep(.16,.04,r)*dot(vc,vec3(.34)),1.);}';
  const mm = (a, b) => { const o = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return o; };

  // ---------------- picture quality (after the flying game of Aircraft Knowledge)
  // res: the most screen pixels per CSS pixel; seg: how finely the sea's rings are cut.
  const LEVELS = [{ res: 1, seg: 128 }, { res: 1.5, seg: 192 }, { res: 2, seg: 240 }];
  // A ladder of levels and resolutions, best first. After 1.5 s of slow frames (over 19 ms) it steps down: first a slightly
  // coarser picture, which hardly shows, then less detail. If two steps bring no gain, the screen or a battery saver holds
  // the rate, so they are undone. After 10 s of steady frames it tries one rung up, and remembers a rung that was too much.
  const RUNGS = [[2, 1], [2, 0.85], [2, 0.7], [1, 1], [1, 0.8], [0, 1], [0, 0.75]];
  function autoQ(A, dt) {
    if (A.r == null) Object.assign(A, { r: Math.max(0, RUNGS.findIndex((x) => x[0] === A.lvl)), top: 0, warm: 0, slow: 0, fast: 0, steps: 0, was: 0, from: 0, hold: 0, rest: 0 });
    const to = (r) => { A.r = r; [A.lvl, A.low] = RUNGS[r]; A.slow = A.fast = 0; A.rest = 1; };
    if (A.warm < 3) { A.warm += dt; return A; } // the first seconds build shaders and say nothing
    if (A.rest > 0) { A.rest -= dt; return A; }
    A.hold = Math.max(0, A.hold - dt); A.slow = A.ft > 0.019 ? A.slow + dt : Math.max(0, A.slow - dt * 2); A.fast = A.ft < 0.0178 ? A.fast + dt : 0;
    if (A.slow > 1.5 && !A.hold) {
      if (A.steps >= 2 && A.ft > A.was * 0.9) { const f = A.from; A.hold = 300; A.steps = 0; to(f); return A; }
      if (A.up) { A.up = false; A.top = A.r + 1; }
      if (A.r < RUNGS.length - 1) { if (!A.steps || A.ft < A.was * 0.9) { A.was = A.ft; A.from = A.r; A.steps = 0; } A.steps++; to(A.r + 1); }
    } else if (A.fast > 10 && A.r > A.top) { A.up = true; A.steps = 0; to(A.r - 1); }
    return A;
  }

  // ---------------- the running game
  const has = typeof window !== 'undefined' && typeof document !== 'undefined' && !!window.matchMedia;
  const STILL = !!(has && matchMedia('(prefers-reduced-motion: reduce)').matches), COARSE = !!(has && matchMedia('(pointer: coarse)').matches);
  // ?sailwebgl1 in the address forces the older WebGL 1, and ?saildebug shows the frame time (both for testing)
  const QS = typeof location !== 'undefined' && typeof location.search === 'string' ? location.search : '';
  const G0 = { host: null, box: null, cv: null, R: null, S: null, C: CREW(), keys: {}, trail: [], pulse: 0, gone: 0, msg: '', msgT: 0, X: null, did: {}, time: 'day', sky: 'clear', light: null, lk: 1, jump: false, demo: false, tip: null, pad: null, gearNow: -1, listOn: false, sayDone: false, fast: false, mapN: 0, aids: false, sound: false, mode: 'sheets', track: [], where: 'bay', touch: COARSE, drag: null, cam: 0, eye: null, want: null, run: false, paused: false, t0: 0, off: false, A: { lvl: COARSE ? 1 : 2, low: 1, ft: 0 }, n: 0, cpu: 0 };
  const WINDS = { light: [7, 0.1, 'calm'], moderate: [12, 0.12, 'moderate'], strong: [20, 0.15, 'fresh'] }; // knots, gusts, sea
  const VIEWS = ['behind', 'wheel', 'above', 'under'];
  function setup(cv) {
    const opt = { alpha: false, antialias: true, powerPreference: 'high-performance' };
    let gl = !/sailwebgl1/.test(QS) && cv.getContext('webgl2', opt); const two = !!gl; if (!gl) gl = cv.getContext('webgl', opt); if (!gl) return null;
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), P = hp && hp.precision > 0 ? 'highp' : 'mediump';
    const sh = (ty, src) => { const s = gl.createShader(ty); gl.shaderSource(s, '#define PR ' + P + '\nprecision ' + (ty === gl.VERTEX_SHADER ? 'highp' : P) + ' float;\n' + src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) console.warn('Set sail! shader:', gl.getShaderInfoLog(s)); return s; };
    const prog = (vs, fs, at, un) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); at.forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return null; const u = {}; for (const k of un) u[k] = gl.getUniformLocation(p, k); return { p, u, n: at.length }; };
    const boat = prog(BVS, BFS, ['p', 'n', 'c', 'k'], ['VP', 'Mo', 'eye', 'flat_', 'uw', 'Q', 'sl', 'SC']), sea = prog(WVS, WFS, ['a'], ['VP', 'W', 'L', 'eye', 'flat_', 'amp', 'lift', 'org', 'GU', 'uw', 'HB', 'pos', 'dm', 'Q', 'BM', 'SC', 'HC', 'HS']), sky = prog(SVS, SFS, ['a'], ['R', 'U', 'F', 'uw', 'Q']), wake = prog(KVS, KFS, ['p', 'k'], ['VP', 'org', 'nt']), lamp = prog(LVS, LFS, ['p', 'c', 'q'], ['VP']);
    if (!boat || !sea || !sky || !wake || !lamp) return null;
    const mk = (a) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(a), gl.STATIC_DRAW); return { b, n: a.length / NF }; };
    const m = boatMesh(0), mv = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, mv); gl.bufferData(gl.ARRAY_BUFFER, MOVE * 4, gl.DYNAMIC_DRAW);
    const blocks = (a) => { const m = blocked(a), o = mk(m.a); o.cells = m.cells; return o; }, w = worldMesh(), buoys = {}; for (const { kind } of BUOYS) if (!buoys[kind]) buoys[kind] = mk(buoyMesh(kind));
    // the depths as a small picture, for the colour of the water: 0 to 16 m in each point
    const DN = 320, px = new Uint8Array(DN * DN); for (let j = 0; j < DN; j++) for (let i = 0; i < DN; i++) px[j * DN + i] = Math.round(clamp(-ground(((i + 0.5) / DN - 0.5) * 2 * SPAN, ((j + 0.5) / DN - 0.5) * 2 * SPAN) / 16, 0, 1) * 255);
    const dm = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, dm); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, DN, DN, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, px); for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const kb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, kb); gl.bufferData(gl.ARRAY_BUFFER, WAKE * 4, gl.DYNAMIC_DRAW);
    const dyn = (n) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, n * 4, gl.DYNAMIC_DRAW); return { b, n: 0, a: new Float32Array(n) }; };
    return { gl, two, boat, sea, sky, wake, lamp, lamps: dyn(LAMPS), drops: dyn(DROPS * 2 * NF), gear: dyn(GEAR), craft: { sail: mk(craftMesh('sail')), motor: mk(craftMesh('motor')), sail2: mk(craftMesh('sail', 1)), motor2: mk(craftMesh('motor', 1)) }, land: blocks(w.land), built: blocks(w.built), trees: blocks(w.trees), buoys, dm, foam: { b: kb, a: new Float32Array(WAKE) }, aid: { b: (() => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, AIDS * 4, gl.DYNAMIC_DRAW); return b; })(), a: new Float32Array(AIDS) }, ship: null, mk, out: mk(m.out), crew: [0, -1, 1].map((q) => mk(crewMesh(q))), inside: mk(m.inside), lid: mk(m.lid), move: { b: mv, n: 0, a: new Float32Array(MOVE) }, full: mk([-1, -1, 3, -1, -1, 3]), grids: {}, on: 0 };
  }
  // The land cut into squares of 500 m, so that only those in front of the eye are sent to the graphics card
  function blocked(a) {
    const T = new Map(), E = NF * 3; for (let i = 0; i < a.length; i += E) { const k = Math.floor((a[i] + a[i + NF] + a[i + 2 * NF]) / 1500) * 1000 + Math.floor((a[i + 2] + a[i + NF + 2] + a[i + 2 * NF + 2]) / 1500); if (!T.has(k)) T.set(k, []); T.get(k).push(i); }
    const o = new Float32Array(a.length), cells = []; let n = 0; for (const L of T.values()) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], at = n / NF; for (const i of L) for (let j = 0; j < E; j++) { const v = a[i + j], c = j % NF; o[n++] = v; if (c < 3) { lo[c] = Math.min(lo[c], v); hi[c] = Math.max(hi[c], v); } } cells.push({ at, n: n / NF - at, c: lo.map((v, i) => (v + hi[i]) / 2), r: Math.hypot(...lo.map((v, i) => (hi[i] - v) / 2)) }); }
    return { a: o, cells };
  }
  // is a ball of radius r at p (from the eye) inside the cone that the picture covers, and not lost in the fog?
  const inView = (p, r, F, half, far) => { const d = Math.hypot(p[0], p[1], p[2]); if (d < r) return true; if (d - r > far) return false; return Math.acos(clamp(dot(p, F) / d, -1, 1)) - Math.asin(Math.min(1, r / d)) < half; };
  function gridOf(R, seg) {
    if (R.grids[seg]) return R.grids[seg]; const { gl } = R, g = grid(seg), v = gl.createBuffer(), i = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, v); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(g.P), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(g.I), gl.STATIC_DRAW);
    return (R.grids[seg] = { v, i, n: g.I.length });
  }
  const use = (R, P) => { const { gl } = R; gl.useProgram(P.p); for (let i = 0; i < 4; i++) if (i < P.n) gl.enableVertexAttribArray(i); else gl.disableVertexAttribArray(i); };

  // The eye, what it looks at and what is up, all relative to the boat.
  function camera(V, A, dt) {
    if (G0.look) return { eye: sub(G0.look[0], V.p), at: sub(G0.look[1], V.p), up: [0, 1, 0], fov: 0.95, under: G0.look[0][1] < -0.5 }; // for tests: a fixed eye in the world
    const yw = V.hdg + (G0.yaw || 0), fh = [Math.sin(yw), 0, -Math.cos(yw)], zo = G0.zoom || 1;
    if (G0.cam === 1) { G0.eye = null; const eye = place(A, V.ship ? fleet(V.ship).eye : [-6.0, 2.05, 0]), see = V.ship && G0.X && !G0.X.done && G0.X.E.look, dip = see ? 0.8 : -1.1; { const q = see && G0.cv.clientWidth < G0.cv.clientHeight ? G0.X.E.look(G0.X, G0.S) : null, to = q ? clamp(0.6 * turn(Math.atan2(q.x - V.p[0], -(q.z - V.p[2])) - V.hdg), -0.6, 0.6) : 0; G0.pan = STILL ? to : (G0.pan || 0) + (to - (G0.pan || 0)) * Math.min(1, dt * 1.5); } const ya = (G0.yaw || 0) + G0.pan; fh[0] = Math.sin(V.hdg + ya); fh[2] = -Math.cos(V.hdg + ya); return { eye, at: STILL ? add(eye, add(mul(fh, 10), [0, dip, 0])) : add(eye, place(A, [10 * Math.cos(ya), dip, 10 * Math.sin(ya)])), up: STILL ? [0, 1, 0] : A.u, fov: 1.15 }; } // dip: the horizon lower in the picture when there is a vessel to look at under the message; on an upright phone the camera also turns towards it
    if (G0.cam === 3) { // below the surface beside the boat, level, deep enough to stay under in the troughs but off the ground
      G0.eye = null; const sd = [Math.cos(V.hdg), 0, Math.sin(V.hdg)]; if (V.ship) { const [lx, ly, ld] = fleet(V.ship).low, c = add(mul([Math.sin(V.hdg), 0, -Math.cos(V.hdg)], lx), [0, ly - V.p[1], 0]), e = add(c, add(mul(fh, -0.945 * ld), mul([Math.cos(yw), 0, Math.sin(yw)], ld))), g = V.land ? ground(e[0] + V.p[0], e[2] + V.p[2]) + 0.7 - V.p[1] : -99; e[1] = Math.max(e[1], g); return { eye: e, at: c, up: [0, 1, 0], fov: 0.95, under: true }; } // her propeller and rudder
      const e = add(V.p, add(mul(fh, -6.5), mul(sd, 8.5))), y = Math.min(-2.6, -1.2 - V.sea.amp * 0.4), g = V.land ? ground(e[0], e[2]) + 0.7 : -99; e[1] = Math.min(Math.max(y, g), -0.9);
      return { eye: sub(e, V.p), at: [0, -1.25 - V.p[1], 0], up: [0, 1, 0], fov: 0.95, under: true };
    }
    const high = G0.cam === 2, Z = V.ship ? fleet(V.ship) : null, [zb, zh] = Z ? (high ? Z.high : Z.far) : [0, 0], want = add(V.p, add(mul(fh, (V.ship ? -zb : high ? -15 : -23) * zo), [0, (V.ship ? zh : high ? 33 : 6.2) * zo, 0])); want[1] -= V.p[1]; // the eye does not bob with the boat
    // It trails the point it wants by the exact solution for a point that moves evenly during the frame, so the distance to
    // the boat is the same at any frame rate, also when frames take unequal time.
    const k = STILL ? 1.6 : 3, w0 = G0.want && G0.wcam === G0.cam ? G0.want : want; G0.want = want; G0.wcam = G0.cam;
    if (!G0.eye) G0.eye = want; else if (dt > 0) { const lag = mul(sub(want, w0), 1 / (dt * k)); G0.eye = add(sub(want, lag), mul(add(sub(G0.eye, w0), lag), Math.exp(-dt * k))); }
    const e = G0.eye.slice(); e[1] = Math.max(e[1], height(V.sea, e[0], e[2], V.t) + 0.8, V.land ? ground(e[0], e[2]) + 2 : -99);
    return { eye: sub(e, V.p), at: V.ship ? add(mul(fh, high ? Z.ahead / 3 : Z.ahead), [0, 5 * Math.sqrt(Z.k) - V.p[1], 0]) : add(mul(fh, high ? 1 : 3.5), [0, (high ? 1 : 7.4 * Math.min(1, zo)) - V.p[1], 0]), up: [0, 1, 0], fov: 0.95 };
  }
  // mode: for tests only. 'mark' paints the sea magenta and the inside of the cockpit cyan; 'nolid' does so without the lid; 'nosea' leaves the sea out
  function paint(R, V, cam, w, h, seg, mode) {
    if (!V.light) V.light = lightOf('day', 'clear'); if (!V.light.Q) pack(V.light, V.t || 0); const { gl } = R, A = axes(V), VP = mm(persp(Math.max(cam.fov, w < h ? 1.15 : 0), w / h, G0.cam === 1 ? 0.25 : 0.5, 16000), look(cam.eye, cam.at, cam.up)), gl_ = 1 - 0.8 * V.light.dark - 0.2 * V.light.ov, uw = cam.under ? [0.06 * gl_, 0.38 * gl_, 0.42 * gl_, 1] : [0, 0, 0, 0], id = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
    gl.viewport(0, 0, w, h); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.colorMask(true, true, true, true); gl.clearColor(0.8, 0.87, 0.9, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    use(R, R.boat); const b = R.boat.u; gl.uniformMatrix4fv(b.VP, false, VP); gl.uniformMatrix4fv(b.Mo, false, [...A.f, 0, ...A.u, 0, ...A.s, 0, 0, 0, 0, 1]); gl.uniform3fv(b.eye, cam.eye); gl.uniform4fv(b.uw, uw); gl.uniform3fv(b.Q, V.light.Q);
    const part = (m, fl) => { gl.uniform4fv(b.flat_, fl || [0, 0, 0, 0]); gl.bindBuffer(gl.ARRAY_BUFFER, m.b); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 1, 36]].forEach(([i, n, o]) => gl.vertexAttribPointer(i, n, gl.FLOAT, false, NF * 4, o)); gl.drawArrays(gl.TRIANGLES, 0, m.n); };
    const own = V.light.Q; if (V.ship) gl.uniform3f(b.sl, 0, 0, 0); else gl.uniform3f(b.sl, dot(own, A.f), dot(own, A.u), dot(own, A.s)); const SC = !V.ship && V.boom != null && V.up > 0.4 ? [[0, 0, 0], [0, 1, 0], [0, 0, 1], [1, 0, 0], [1, 1, 0], [1, 0, 1]].flatMap((q) => sailPoint({ ...V, flapM: 0, flapJ: 0 }, ...q)) : new Array(18).fill(0); gl.uniform3fv(b.SC, SC);
    const ship = V.ship ? fleet(V.ship) : null; if (ship && !(R.ships = R.ships || {})[ship.id]) R.ships[ship.id] = R.mk(ship.mesh()); // made when she is first sailed
    if (V.ship ? cam.under : V.boom != null) { R.move.n = (ship ? ship.moving(V, R.move.a) : moving(V, R.move.a, cam.under)); gl.bindBuffer(gl.ARRAY_BUFFER, R.move.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, R.move.a.subarray(0, R.move.n * NF)); part(R.move); }
    if (V.rotor != null) { const tu = STILL ? 0 : V.turned || 0, c = Math.cos(tu), k = Math.sin(tu); gl.uniformMatrix4fv(b.Mo, false, [...add(mul(A.f, c), mul(A.s, k)), 0, ...A.u, 0, ...add(mul(A.s, c), mul(A.f, -k)), 0, ...place(A, [ROTOR.x, 0, 0]), 1]); part(R.rotor = R.rotor || R.mk(rotorMesh())); gl.uniformMatrix4fv(b.Mo, false, [...A.f, 0, ...A.u, 0, ...A.s, 0, 0, 0, 0, 1]); }
    if (ship) part(R.ships[ship.id]); else { part(R.out); part(R.inside, mode && [0, 1, 1, 1]); } if (!mode && !cam.under && !V.ship) { if (G0.cam !== 1 || G0.look) part(R.crew[0]); if (V.boom > 0.12) G0.side = 1; else if (V.boom < -0.12) G0.side = 2; part(R.crew[G0.side || 1]); } gl.uniform3f(b.sl, 0, 0, 0);
    if (mode !== 'nolid' && !V.ship) { gl.colorMask(false, false, false, false); part(R.lid); gl.colorMask(true, true, true, true); }
    if (V.land && !mode) { // the land stands still in the world, so it moves the other way past the boat
      gl.uniformMatrix4fv(b.Mo, false, [...id, -V.p[0], -V.p[1], -V.p[2], 1]); const F = norm(sub(cam.at, cam.eye)), ty = Math.tan(Math.max(cam.fov, w < h ? 1.15 : 0) / 2), half = Math.atan(ty * Math.hypot(1, w / h)), fogged = V.light.fog * 2.6; G0.sent = 0;
      for (const m of cam.under ? [R.land, R.built] : [R.land, R.built, R.trees]) { gl.uniform4fv(b.flat_, [0, 0, 0, 0]); gl.bindBuffer(gl.ARRAY_BUFFER, m.b); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 1, 36]].forEach(([i, n, o]) => gl.vertexAttribPointer(i, n, gl.FLOAT, false, NF * 4, o)); for (const c of m.cells) if (inView([c.c[0] - V.p[0] - cam.eye[0], c.c[1] - V.p[1] - cam.eye[1], c.c[2] - V.p[2] - cam.eye[2]], c.r, F, half, fogged)) { gl.drawArrays(gl.TRIANGLES, c.at, c.n); G0.sent += c.n / 3; } }
      for (const q of BUOYS) { const dx = q.x - V.p[0], dz = q.z - V.p[2], d = Math.hypot(dx, dz); if (d > 2600) continue; const h = height(V.sea, q.x, q.z, V.t, d), tx = (height(V.sea, q.x + 1, q.z, V.t, d) - h) * 0.7, tz = (height(V.sea, q.x, q.z + 1, V.t, d) - h) * 0.7, U = norm([-tx, 1, -tz]), F = norm(cross(U, [0, 0, 1])), N = cross(F, U); gl.uniformMatrix4fv(b.Mo, false, [...F, 0, ...U, 0, ...N, 0, dx, h - V.p[1], dz, 1]); part(R.buoys[q.kind]); }
      for (const q of V.others || []) { const dx = q.x - V.p[0], dz = q.z - V.p[2], A2 = afloat(V, q); gl.uniformMatrix4fv(b.Mo, false, [...A2.f, 0, ...A2.u, 0, ...A2.s, 0, dx, A2.y - V.p[1], dz, 1]); part(q.kind === 'tug' ? (R.ships.tug = R.ships.tug || R.mk(fleet('tug').mesh())) : R.craft[q.kind + (Math.hypot(dx - cam.eye[0], dz - cam.eye[2]) > 90 ? '2' : '')]); }
      const g = R.gear; g.n = gear(V, A, g.a); gl.uniformMatrix4fv(b.Mo, false, [...id, 0, 0, 0, 1]); gl.bindBuffer(gl.ARRAY_BUFFER, g.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, g.a.subarray(0, g.n * NF)); part(g);
    }
    if (mode !== 'nosea') {
      use(R, R.sea); const s = R.sea.u, g = gridOf(R, seg); gl.uniform3fv(s.Q, V.light.Q); gl.uniformMatrix4fv(s.VP, false, VP); gl.uniformMatrix3fv(s.BM, false, [0, 1, 2].flatMap((i) => [A.f[i], A.u[i], A.s[i]])); gl.uniform3fv(s.SC, SC); gl.uniform3fv(s.HC, V.ship ? fleet(V.ship).box[0] : [-0.1, 0.6, 0]); gl.uniform3fv(s.HS, V.ship ? fleet(V.ship).box[1] : [6.9, 0.55, 1.75]); gl.uniform3fv(s.eye, cam.eye); gl.uniform4fv(s.flat_, mode ? [1, 0, 1, 1] : [0, 0, 0, 0]);
      gl.uniform4fv(s.W, V.sea.W.flatMap((o) => [o.kx, o.kz, o.a * V.sea.amp, phase(o, V.p[0], V.p[2], V.t)])); gl.uniform1fv(s.L, V.sea.W.map((o) => o.L)); gl.uniform1f(s.amp, V.sea.amp); gl.uniform1f(s.lift, V.p[1]); gl.uniform4fv(s.uw, uw); gl.uniform4fv(s.HB, V.sea.lee ? [(HB.x0 + HB.x1) / 2 - V.p[0], (HB.z0 + HB.z1) / 2 - V.p[2], (HB.x1 - HB.x0) / 2, (HB.z1 - HB.z0) / 2] : [0, 0, 0, 0]); gl.uniform3f(s.pos, V.p[0], V.p[2], V.land ? SPAN : 0); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, R.dm); gl.uniform1i(s.dm, 0); gl.uniform4fv(s.GU, V.wind ? gustWaves(V.wind, V.p, V.t) : new Array(12).fill(0)); gl.uniform2f(s.org, V.p[0] - 64 * Math.floor(V.p[0] / 64), V.p[2] - 64 * Math.floor(V.p[2] / 64));
      gl.bindBuffer(gl.ARRAY_BUFFER, g.v); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.i); gl.drawElements(gl.TRIANGLES, g.n, gl.UNSIGNED_SHORT, 0);
    }
    if (!mode && !cam.under && V.trail) { // the wakes: the player's, and those of other boats on a straight course
      use(R, R.wake); gl.uniform1f(R.wake.u.nt, V.light.dark); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -4); gl.bindBuffer(gl.ARRAY_BUFFER, R.foam.b);
      const foam = (W, dx, dz) => {
        const kn = wakeMesh(W, W.trail, R.foam.a); if (!kn) return; gl.uniformMatrix4fv(R.wake.u.VP, false, dx == null ? VP : mm(VP, [...id, dx, 0, dz, 1])); gl.uniform2f(R.wake.u.org, W.p[0] - 64 * Math.floor(W.p[0] / 64), W.p[2] - 64 * Math.floor(W.p[2] / 64));
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, R.foam.a.subarray(0, kn * 6)); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12); gl.drawArrays(gl.TRIANGLES, 0, kn);
      };
      foam(V); for (const o of V.others || []) { const aft = o.kind === 'motor' ? 1.7 : 0, q = { ...o, x: o.x - Math.sin(o.hdg) * aft, z: o.z + Math.cos(o.hdg) * aft }, st = clamp(q.u / 3.6, 0, 1.2) ** 1.5, T = []; for (let i = 45; i > 0; i--) T.push([q.x - Math.sin(q.hdg) * i * 2, q.z + Math.cos(q.hdg) * i * 2, st]); foam({ p: [q.x, V.p[1], q.z], hdg: q.hdg, u: q.u, sea: V.sea, t: V.t, trail: T }, q.x - V.p[0], q.z - V.p[2]); }
      gl.disable(gl.POLYGON_OFFSET_FILL); gl.disable(gl.BLEND);
    }
    // the sky last, only where nothing else stands
    gl.depthMask(false); use(R, R.sky); const F = norm(sub(cam.at, cam.eye)), X = norm(cross(F, cam.up)), Y = cross(X, F), ty = 1 / VP_y(cam, w, h), tx = ty * w / h;
    gl.uniform3fv(R.sky.u.R, mul(X, tx)); gl.uniform3fv(R.sky.u.U, mul(Y, ty)); gl.uniform3fv(R.sky.u.F, F); gl.uniform4fv(R.sky.u.uw, uw); gl.uniform3fv(R.sky.u.Q, V.light.Q); gl.bindBuffer(gl.ARRAY_BUFFER, R.full.b); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true);
    if (V.light.lamps > 0 && V.land && !mode && !cam.under) {
      const L = R.lamps; L.n = lamps(V, A, cam.eye, w / h, L.a); use(R, R.lamp); gl.uniformMatrix4fv(R.lamp.u.VP, false, VP); gl.bindBuffer(gl.ARRAY_BUFFER, L.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, L.a.subarray(0, L.n * 10)); [[0, 3, 0], [1, 3, 12], [2, 4, 24]].forEach(([i, k, o]) => gl.vertexAttribPointer(i, k, gl.FLOAT, false, 40, o));
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, L.n); gl.depthMask(true); gl.disable(gl.BLEND);
    }
    if (V.light.rain > 0.02 && !mode && !cam.under && !STILL) {
      const D = R.drops, n = rainMesh(V, cam.eye, D.a, Math.round(DROPS * [0.4, 0.7, 1][G0.A.lvl] * V.light.rain)); use(R, R.boat); gl.uniformMatrix4fv(b.Mo, false, [...id, 0, 0, 0, 1]); gl.uniform4fv(b.flat_, [0, 0, 0, 0]); gl.bindBuffer(gl.ARRAY_BUFFER, D.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, D.a.subarray(0, n * NF)); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 1, 36]].forEach(([i, k, o]) => gl.vertexAttribPointer(i, k, gl.FLOAT, false, NF * 4, o));
      gl.enable(gl.BLEND); gl.blendColor(0, 0, 0, 0.42); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); gl.depthMask(false); gl.drawArrays(gl.LINES, 0, n); gl.depthMask(true); gl.disable(gl.BLEND);
    }
    if (G0.aids && !mode && V.fs && !V.ship) { // the streaks hide behind things, the arrows show through them: half of them is under water
      const [a, n] = aids(V, cam.eye, R.aid.a); use(R, R.boat); gl.uniformMatrix4fv(b.Mo, false, [...id, 0, 0, 0, 1]); gl.uniform4fv(b.flat_, [0, 0, 0, 0]); gl.bindBuffer(gl.ARRAY_BUFFER, R.aid.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, R.aid.a.subarray(0, n * NF)); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 1, 36]].forEach(([i, k, o]) => gl.vertexAttribPointer(i, k, gl.FLOAT, false, NF * 4, o));
      if (!cam.under) gl.drawArrays(gl.TRIANGLES, 0, a); gl.disable(gl.DEPTH_TEST); gl.drawArrays(gl.TRIANGLES, a, n - a); gl.enable(gl.DEPTH_TEST);
    }
  }
  const VP_y = (cam, w, h) => 1 / Math.tan(Math.max(cam.fov, w < h ? 1.15 : 0) / 2);
  function size() {
    const cv = G0.cv, q = LEVELS[G0.A.lvl], r = Math.min((typeof devicePixelRatio !== 'undefined' && devicePixelRatio) || 1, q.res) * G0.A.low, w = Math.max(1, Math.round(cv.clientWidth * r)), h = Math.max(1, Math.round(cv.clientHeight * r));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } return [w, h, q.seg];
  }
  const timeNow = () => (G0.S && G0.S.night ? 'night' : G0.time);
  // the light moves to the chosen time and weather in about two seconds; with reduced motion, and at a new start, at once
  function lightNow(dt) {
    const id = timeNow() + ' ' + G0.sky; if (!G0.light || STILL || G0.jump) { G0.light = lightOf(timeNow(), G0.sky); G0.jump = false; } else if (G0.lightId !== id || G0.lk < 1) { if (G0.lightId !== id) { G0.l0 = G0.light; G0.lk = 0; } G0.lk = Math.min(1, G0.lk + dt / 2); G0.light = blend(G0.l0, lightOf(timeNow(), G0.sky), G0.lk * G0.lk * (3 - 2 * G0.lk)); } G0.lightId = id;
    return pack(G0.light, G0.S.t);
  }
  function draw(dt) { const R = G0.R; if (!R || R.gl.isContextLost()) return; const off = cut(); if (G0.dark !== off) { G0.dark = off; G0.cv.style.filter = off ? 'grayscale(1) brightness(.62)' : ''; G0.still = off ? between(G0.S) : null; tellPage(); } if (off && G0.stillW === G0.cv.clientWidth + '/' + G0.cv.clientHeight) return; G0.stillW = off ? G0.cv.clientWidth + '/' + G0.cv.clientHeight : ''; // no link: the last picture stays
    const V = G0.still || between(G0.S), [w, h, seg] = size(), T = G0.trail, e = T[T.length - 1]; if (!e || Math.hypot(V.p[0] - e[0], V.p[2] - e[1]) > (V.ship ? 5 * fleet(V.ship).k : 2)) { if (e && Math.hypot(V.p[0] - e[0], V.p[2] - e[1]) > 60) T.length = 0; T.push([V.p[0], V.p[2], clamp(V.u / 3.6, 0, 1.2) ** 1.5]); if (T.length > 52) T.shift(); } V.trail = T; V.light = lightNow(dt); const cam = camera(V, axes(V), dt); paint(R, V, cam, w, h, seg); pointer(V, cam, w, h); }
  // A marker over the place where the exercise wants her to go; when that is out of the picture, an arrow at the side to turn to
  function pointer(V, cam, w, h) {
    const e = G0.go; if (!e) return; const see = G0.X && !G0.X.done && G0.X.E.look ? G0.X.E.look(G0.X, G0.S) : null, g = see ? [see.x, see.z] : goal(), on = !!g && !cam.under && !G0.greet && !G0.X.fail; if (G0.goOn !== on) { G0.goOn = on; e.style.display = on ? 'block' : 'none'; } if (!on) return;
    const M = mm(persp(Math.max(cam.fov, w < h ? 1.15 : 0), w / h, 0.5, 16000), look(cam.eye, cam.at, cam.up)), p = [g[0] - V.p[0], 5 - V.p[1], g[1] - V.p[2]], q = (i) => M[i] * p[0] + M[4 + i] * p[1] + M[8 + i] * p[2] + M[12 + i], W = G0.box.clientWidth, H = G0.box.clientHeight, k = q(3), x = q(0) / Math.abs(k || 1), inn = k > 0 && Math.abs(x) < 0.9, side = inn ? '' : q(0) < 0 ? 'l' : 'r';
    const px = inn ? (x + 1) / 2 * W : side === 'l' ? 26 : W - 26, py = inn ? clamp((1 - q(1) / k) / 2 * H, H * 0.25, H * 0.8) : Math.max(H * 0.46, G0.sayB + 34); e.style.transform = 'translate(' + px.toFixed(1) + 'px,' + py.toFixed(1) + 'px)'; { const c = side + (see ? ' see' : ''); if (G0.goSide !== c) { G0.goSide = c; e.className = 'go ' + c; } }
  }

  function controls(dt) {
    const K = G0.keys, C = G0.C, Q = G0.pad;
    if (G0.demo) { if (Object.keys(K).some((k) => K[k]) || (G0.drag && Math.abs(G0.drag.v) > 0.15) || (Q && (Q.x || Q.t))) mine(); else { if (G0.X && !G0.X.done) PILOT[G0.X.id](G0.X, G0.S, C); else C.sheet = 0; return; } }
    const want = G0.drag ? G0.drag.v : clamp((K.right ? 1 : 0) - (K.left ? 1 : 0) + (Q ? Q.x : 0), -1, 1), k = want ? 1.6 : 2.6;
    C.rud += clamp(want - C.rud, -k * dt, k * dt);
    let sh = clamp((K.out ? 1 : 0) - (K.in ? 1 : 0) + (Q ? Q.t : 0), -1, 1); if (!sh && G0.pulse) { sh = Math.sign(G0.pulse); G0.pulse = Math.abs(G0.pulse) <= dt ? 0 : G0.pulse - sh * dt; }
    if (G0.S.ship) { const e = clamp((K.ahead || K.in ? 1 : 0) - (K.astern || K.out ? 1 : 0), -1, 1); if (e) C.eng = clamp(C.eng + e * dt * 0.7, -1, 1); C.sheet = 0; if (G0.S.auto && (G0.S.auto.on || G0.S.auto.cut)) { if ((want || e || K.bowL || K.bowR) && !cut()) note('autoN', 2.5); C.rud = C.thr = 0; return; } C.thr = clamp((K.bowR ? 1 : 0) - (K.bowL ? 1 : 0) - (Q ? Q.t : 0), -1, 1); return; }
    if (chaining()) { if (sh) { C.chain = clamp(C.chain + sh * 10 * dt, 5, CHAIN); if (G0.mode !== 'chain') { G0.mode = 'chain'; buttons(); } } C.sheet = 0; sh = 0; G0.sheetTo = null; }
    if (G0.sheetTo != null) { const d = G0.sheetTo - G0.S.sm; if (Math.abs(d) < 0.01) { G0.sheetTo = null; G0.S.sj = G0.S.sm; } else sh = clamp(d * 12, -1, 1); }
    if (sh && C.help) { C.help = false; tellPage(); } C.sheet = sh; // whoever takes the sheets in hand trims alone from then on
    const e = (K.ahead ? 1 : 0) - (K.astern ? 1 : 0); if (e) C.eng = clamp(C.eng + e * dt * 0.7, -1, 1);
  }
  const chaining = () => G0.C.anchor && !G0.C.sails; // at anchor with the sails down, the sheet controls work the chain
  // "Show me": PILOT sails the exercise from its start with the same controls. Whatever the player moves hands the yacht over, and
  // the exercise goes on from there; one that was shown in part does not count as done until it is sailed from the start.
  function mine() { if (!G0.demo) return; G0.demo = false; G0.C.sheet = G0.C.thr = 0; if (G0.X && !G0.X.done) { G0.X.shown = G0.X.i > 0; note('mine', 3); } tellPage(); }
  function note(k, secs) { G0.tip = [k, performance.now() + secs * 1000]; G0.msg = k; }
  // A game controller in the standard layout: the left stick steers, the triggers work the sheets, the D-pad the engine and the sails.
  function pad() {
    let g = null; try { for (const x of (navigator.getGamepads && navigator.getGamepads()) || []) if (x && x.connected && x.axes.length > 1 && (!g || x.mapping === 'standard')) g = x; } catch (e) { g = null; }
    if (!g) { if (G0.pad) { G0.pad = null; tellPage(); } return; } const first = !G0.pad, std = g.mapping === 'standard', dz = (v) => { const a = Math.abs(v || 0); return a < 0.14 ? 0 : Math.sign(v) * ((Math.min(1, a) - 0.14) / 0.86) ** 1.4; };
    const b = (k) => (std && g.buttons[k] ? g.buttons[k].value || (g.buttons[k].pressed ? 1 : 0) : 0), was = G0.padB || {}, now = G0.padB = {}, hit = (k) => { now[k] = b(k) > 0.5; return now[k] && was[k] === false; };
    const id = g.index + g.id; if (G0.padId !== id) { G0.padId = id; G0.padOk = false; } const x = dz(g.axes[0]); if (!x) G0.padOk = true; // some devices that are no controller report a stick held at its end, so it counts only once it has been seen at rest
    const tr = (k) => (b(k) > 0.08 ? b(k) : 0); G0.pad = { x: G0.padOk ? x : 0, t: tr(6) - tr(7) }; if (first) tellPage();
    const DO = { 0: () => { if (G0.X && (G0.X.done || G0.X.fail)) G0.btnNext.click(); }, 1: () => (G0.S.ship ? (G0.S.auto ? API.hand() : G0.S.rotor != null ? API.rotor() : 0) : G0.S.moored || atPontoon(G0.S) ? API.lines() : API.anchor()), 2: () => API.show(), 3: () => API.camera(), 4: () => API.reef(-1), 5: () => API.reef(1), 8: () => API.start(), 9: () => API.pause(), 12: () => API.engine(G0.C.eng + 0.25), 13: () => API.engine(G0.C.eng - 0.25), 14: () => API.sails(), 15: () => API.fast() };
    for (const k in DO) if (hit(k)) DO[k]();
  }
  const tellPage = () => { if (G0.onChange) G0.onChange(); buttons(); };
  // ---------------- the line that says what is happening, and the instruments
  const says = () => ({ // asked again after every change of language
    motor: t('Under engine. The rudder works best with water flowing past it.'), bare: t('The sails are down. Hoist them or start the engine.'), calm: t('No wind: the sails hang. Use the engine.'),
    irons: t('Head to wind: the yacht has stopped. Let her drift back with the wheel turned to one side, and the bow will turn away.'), close: t('Too close to the wind: the sails flap and she slows down. Turn away from the wind.'),
    heel: t('She heels a lot. Let the sheets out or take in a reef.'), flap: t('The sails flap. Pull the sheets in or turn away from the wind.'), tight: t('The sheets are too tight. Let them out until the sails begin to flap, then pull in a little.'),
    moored: t('Tied up at the pontoon. Start the engine ahead and the lines are let go. The way out is to the west, between the two lights.'), aground: t('The keel has touched the ground and the yacht is stuck. Lower the sails and go astern, or start again.'), bump: t('She has touched something. Stop the engine, look around and push off slowly.'),
    hard: t('That was a hard knock. In a harbour, go no faster than a person walks. You can start again.'), shoal: t('The water is getting shallow. This yacht needs 2.3 m: turn towards darker water.'), far: t('You are leaving the bay. Turn round to sail back.'),
    anchor: t('At anchor. The chain lies on the ground and keeps the pull on the anchor flat. Press K or the anchor button to bring it up.'), drags: t('The anchor drags over the ground. Let out more chain.'), fast: t('Too fast to anchor. Stop the yacht first.'), noline: t('To tie up, lie still beside the pontoon, about a boat\'s width away.'), mine: t('You have control.'), fog: t('Fog: go slowly and keep a good lookout. Near the red and white buoy you can hear its bell.'),
    runS: t('Under way. She answers slowly: steer early, and stop early.'), glideS: t('The engine is stopped, but she glides on for a long way.'), brakeS: t('The propeller works astern. She loses speed only little by little, and her bow swings to starboard.'), backS: t('Going astern. The rudder hardly works now.'),
    turnS: t('She is turning. Put the rudder back early, because she keeps on turning for a while.'), stillS: t('She lies still. Start the engine, or push her bow round with the bow thruster.'), pushS: t('The bow thruster pushes her bow sideways.'), weakS: t('At this speed the bow thruster hardly works. Steer with the rudder.'),
    runT: t('Under way. A tug answers at once: her propellers turn to push the way you steer.'), glideT: t('The engines are stopped. Her propellers still steer her a little, like rudders.'), brakeT: t('Her propellers pull backwards with nearly full force, so she stops in about her own length.'), backT: t('Going astern. A tug steers just as well this way.'),
    stillT: t('She lies still. Turn her on the spot, or start the engines.'), spinT: t('Her two propellers push in different directions, so she turns on the spot.'), selfS: t('She steers herself.'), autoG: t('She steers herself.'), dodgeS: t('She turns to starboard by herself, to pass behind the other vessel.'), blindS: t('She does not turn. Take over now!'), autoN: t('She steers herself. Take over first.'),
    cutS: t('No link. She keeps her course and slows down.'), backL: t('The link is back. Take over.'), stillK: t('She lies still. She has no bow thruster: in a harbour, tugs turn her.'),
    agroundS: t('The ship has run aground. Go astern, or start again.'), shoalS: t('The water is getting shallow. This ship needs {n} m, and the harbour is not deep enough for her: turn towards darker water.').replace('{n}', num1(fleet(G0.S && G0.S.ship).B.draught, 1)), buoyS: t('She has run over a buoy. Keep clear of them.'), hardS: t('That was a hard knock. You can start again.'), farS: t('You are leaving the bay. Turn round early: she needs a lot of room.'),
    gybe: t('The wind is almost straight behind. Turn further and the boom swings across: a gybe.'), run: t('Running: the wind comes from behind, so it feels weak on board.'), reach: t('Reaching: with the wind from the side she sails fastest.'), haul: t('Close-hauled: the keel turns the sideways pull of the sails into forward motion.'),
  });
  // The words of the exercises: [name, steps, what you learned]. Asked again after every change of language.
  const exWords = (X) => { const m = (X && X.m) || {}, n = (v, d) => num1(v || 0, d), put = (x, o) => Object.keys(o).reduce((y, k) => y.replace('{' + k + '}', o[k]), x); return {
    berth: [t('Leave the harbour'), [t('Start the engine ahead. The lines are let go.'), t('Motor slowly to the west and out between the two lights.'), t('Follow the channel between the red and the green buoys until you pass the last pair.')],
      t('A rudder only steers when water flows past it, so a yacht needs a little speed before she turns. Going out to sea you had the red buoys on your right and the green ones on your left; coming home it is the other way round. In the Americas, Japan, South Korea and the Philippines the two colours are swapped.')],
    sails: [t('Set the sails'), [t('With the engine running, turn the bow into the wind: towards the arrows on the wind dial.'), t('Hoist the sails.'), t('Turn away from the wind until both sails fill.'), t('Stop the engine and sail on.')],
      t('Head to wind the sails only flap, so they are easy to hoist. Once she turns away from the wind they fill, and she sails on without the engine.')],
    trim: [t('Find the trim'), [t('Sail help is off. Let the sheets out until the mainsail begins to flap.'), t('Pull the sheets in, only until the flapping stops.'), t('Turn about 30° further away from the wind and trim again.')],
      t('A sail pulls best when it is let out as far as it will go without flapping. Pulled in too far it mostly pushes her sideways. Each time you change course or the wind turns, trim again.')],
    points: [t('Points of sail'), [t('Close-hauled: sail as close to the wind as you can with full sails, and hold your course.'), t('Beam reach: turn until the true wind comes straight from the side, and hold your course.'), t('Running: turn until the wind comes from behind, and hold your course.')],
      put(t('Close-hauled you sailed {a} knots, on a beam reach {b} and running {c}. The beam reach is the fastest here. Running, she sails away from the wind, so the wind on board is weaker and pulls less.'), { a: n(m.a, 1), b: n(m.b, 1), c: n(m.c, 1) })],
    tack: [t('Tack'), [t('Sail close-hauled until she makes 5 knots.'), t('Turn the bow through the wind in one steady turn, towards the arrows on the wind dial.'), t('Straighten up when the sails fill on the other side, and gather speed.')],
      t('In a tack the bow turns through the wind and the sails change sides. She has no drive while she points into the wind, so she needs speed to get through. If she stops halfway, let her drift back with the wheel turned to one side until the bow turns away.')],
    gybe: [t('Gybe with care'), [t('Sail help is off. Pull the sheets in until the boom is near the middle.'), t('Turn the stern slowly through the wind until the boom swings across.'), t('Let the sheets out again on the other side.')],
      (m.out > 0.35 ? t('This time the boom came across hard. Pull it in further before you turn.') : t('The boom came across gently, because it had only a short way to go.')) + ' ' + t('In a gybe the stern turns through the wind. A boom that is far out swings across with great force and can hurt people and break the rig, so pull it in first.')],
    upwind: [t('Sail to windward'), [t('The yellow buoy lies straight upwind; the orange dot on the wind dial shows where. Sail close-hauled.'), t('Tack when the buoy lies well to the side.'), t('Tack again when you need to, until you are close to the buoy. Do not use the engine.')],
      put(t('No boat can sail straight into the wind, so you zigzag: this is called beating to windward. You sailed {a} m to a buoy that was {b} m away.'), { a: String(Math.round((m.way || 0) / 10) * 10), b: '480' })],
    reef: [t('Too much wind'), [t('The wind is strong. Sail on and watch how far she heels.'), t('Take in two reefs.'), t('Hold your course and compare.')],
      put(t('Before, she heeled {a}° at {b} knots; with two reefs {c}° at {d} knots. A reef makes the sails smaller and lower, so she stands up straighter and loses little speed. Reef early, before you need to.'), { a: n(m.a, 0), b: n(m.b, 1), c: n(m.c, 0), d: n(m.d, 1) })],
    anchor: [t('Drop the anchor'), [t('Motor slowly into the wind to the orange marker behind the islet, and stop there.'), t('Let go the anchor.'), t('Let out more chain while she drifts back: about 5 times the depth.'), t('Run the engine astern at about half power and see that the anchor holds.')],
      put(t('{a} m of chain lie out, {b} times the height from the ground to her bow. The anchor holds because much of the chain lies on the ground and pulls it along the bottom, not up. On short chain it is lifted and drags.'), { a: n(m.a, 0), b: n(m.b, 1) })],
    giveway: [t('Who gives way?'), [t('The yacht on your right has the wind on her starboard side, you have it on your port side. Give way: pass behind her stern.'), t('Well done. Turn back to a heading of 320° and hold it.'), t('A motor boat comes from the right. Under sail you have right of way: hold your course and speed, and watch her.')],
      t('When two yachts sail on different tacks, the one with the wind on her port side gives way. A boat under engine usually gives way to one under sail. But whoever overtakes keeps clear, and in a narrow channel a yacht must not hinder large ships. The one with right of way holds her course and speed, so that the other can plan. If the other can no longer avoid a collision alone, you must act too.')],
    alongside: [t('Back alongside'), [t('Go in slowly under engine towards the free side of the first pontoon, at walking pace.'), t('Come parallel to the pontoon and stop with a short burst astern.'), t('Make the lines fast.')],
      t('Slow is safe: at walking pace the yacht still steers, and a short burst astern stops her. Without speed the rudder does nothing, so line her up early. The lines along her side, the springs, keep her from moving ahead and astern.')],
    night: [t('Night entry'), [t('Steer for the white light that is on for 2 seconds and off for 2. It marks safe water.'), t('Enter the channel: green flashes on your right, red ones on your left.'), t('Follow the pairs of lights to the harbour.'), t('Go in between the steady red and the steady green light.')],
      t('At night you know a buoy by the colour and rhythm of its light, and the chart tells you what they mean. Two white flashes close together mark a danger. Your own lights show others where you are heading: red on the port side, green on the starboard side, white astern, and one more white light ahead when the engine drives her.')],
    stop: [t('Stop a heavy ship'), [t('This coaster weighs about 4,800 tonnes. Set the engine full ahead until she makes 10 knots.'), t('Now stop her: set the engine full astern, and wait until she lies still.'), t('Stop the engine, or she will go astern.')],
      put(t('From {v} knots she needed {a} m to stop, {b} times her own length, and it took {c} minutes. A heavy ship keeps going, because her propeller is small for her weight. Going astern, it also pushes her stern to port, so her bow swung {d}° to starboard.'), { v: n(m.v, 0), a: String(Math.round((m.a || 0) / 10) * 10), b: n(m.b, 1), c: n(m.c, 1), d: n(Math.max(0, m.d || 0), 0) })],
    round: [t('Turn a heavy ship'), [t('Put the rudder hard over to one side and hold it there.'), t('Hold the rudder until her heading has changed by 90°.'), t('Hold on until she points back the way she came.')],
      put(t('She went {a} m ahead before her heading had changed by 90°: that is the advance. After 180° she lay {b} m to the side: the tactical diameter. The turn also took speed off her, from {c} to {d} knots. So a big ship must begin her turn early.'), { a: String(Math.round((m.a || 0) / 10) * 10), b: String(Math.round((m.b || 0) / 10) * 10), c: n(m.v, 1), d: n(m.w, 1) })],
    bow: [t('Use the bow thruster'), [t('She lies still, so the rudder does nothing. Push the bow round with the bow thruster until her heading has changed by 45°.'), t('Stop the turn: push the bow the other way until she lies still, then let go.'), t('Set the engine ahead. When she makes more than 6 knots, push with the bow thruster again and feel how little it does.')],
      put(t('Lying still, the bow thruster turned her at up to {a}° a minute. At {b} knots it hardly moved her: the water that rushes past the tunnel takes its force away. With the rudder it is the other way round, because it needs flowing water. So a ship steers with her rudder at sea and with her thruster beside the quay.'), { a: n(m.a, 0), b: n(m.b, 1) })],
    spin: [t('Drive a harbour tug'), [t('She lies still. Push her bow round, always to the same side, until she has turned right round.'), t('Now set the engines full ahead until she makes 10 knots.'), t('Set the engines full astern until she lies still.')],
      put(t('She turned right round in {a} seconds and moved only {b} m while she did it. From {v} knots she stopped in {c} m, {d} times her own length. A tug is small, but her engines are very strong. Her two propellers hang under her stern and turn all the way round, so she can push in any direction. That is how tugs turn and stop large ships in a harbour.'), { a: n(m.a, 0), b: n(m.b, 0), v: n(m.v, 0), c: n(m.c, 0), d: n(m.d, 1) })],
    arrive: [t('Stop a tanker in time'), [t('This loaded tanker weighs about 50,000 tonnes. The marker is 1,600 m ahead. Hold her course and stop the engine in good time.'), t('Bring her to a stop within 150 m of the marker. Use the engine astern when you need it. Time ×4 makes the wait shorter.'), t('Stop the engine, or she will go astern.')],
      put(t('You stopped the engine {a} m before the marker at {v} knots, and {c} minutes later she lay still. She weighs about ten times as much as the coaster, but her engine is only about five times as strong. Even with the engine full astern she needs about 1,000 m to stop from 10 knots. So her crew plan every stop long before, and tugs help her in the harbour.'), { a: String(Math.round((m.a || 0) / 10) * 10), v: n(m.v, 0), c: n(m.c, 0) })],
    watch: [t('Watch from shore'), [t('You watch from a control room on shore. This coaster sails west by herself and knows about the tug that comes from the right. See what she does. The time runs four times as fast.'), t('A small boat comes from the right. Only the camera shows it, so she will not turn away. Take over in good time, turn to starboard and pass behind it.'), t('The link is broken: the picture stands still and your controls do nothing. Wait until it is back, then take over.'), t('Steer back towards 270° and give the steering back to her.')],
      put(t('You turned {a} minutes before the meeting, and the small boat stayed {b} m away from her side. She avoids only what her sensors tell her, so somebody has to keep looking and take over early. In fog the camera would show the boat too late. That is why such a ship needs a plan for bad sight and for a broken link.'), { a: n(m.a / 60, 1), b: String(Math.round((m.b || 0) / 10) * 10) })],
    rotor: [t('Let the rotor help'), [t('The coaster has a rotor sail on her bow, but it stands still. The wind comes from the side. Bring her to 8 knots with the engine alone, and hold that speed.'), t('Start the rotor. Then ease the engine until she holds 8 knots again.'), t('Leave the rotor on and turn to port until the wind comes from ahead.'), t('From ahead the wind only pushes the rotor back. Stop the rotor.')],
      put(t('To hold 8 knots the engine had to push with {a} kN. With the rotor {b} kN was enough, because the rotor pulled with {c} kN. Into the wind it held her back with {d} kN. This was one good moment, with a strong wind from the side. Over a whole year the wind helps much less: a tanker with two rotor sails saved about 8% of her fuel. A small motor also needs power to turn the rotor.'), { a: n(m.a, 0), b: n(m.b, 0), c: n(m.c, 0), d: n(m.d, 0) })],
  }; };
  const FAILS = () => ({ ahead: t('You crossed ahead of her, so she had to look out for you. Turn away early and clearly, and pass behind her stern.'), near: t('That was too close. Turn away earlier, so that the other crew can see what you do.'), course: t('You have right of way here, so hold your course: if you turn, the other boat cannot tell what you will do.'),
    asleep: t('Nobody took over. She did not turn away, because her sensors had not told her about the small boat.'), late: t('You turned too late: the small boat came too close. A heavy ship needs a minute or two before a turn moves her aside.') });
  const URGENT = ['fog', 'mine', 'fast', 'noline', 'drags', 'irons', 'aground', 'bump', 'hard', 'shoal', 'far', 'calm', 'agroundS', 'shoalS', 'buoyS', 'hardS', 'farS', 'cutS', 'backL', 'blindS', 'dodgeS', 'autoN', 'autoG']; // during an exercise only these come in beside the step
  // The card on the picture: the step of the exercise, and what is happening
  const again = () => !!G0.X && !!(G0.X.fail || G0.X.done && (G0.demo || G0.X.shown)); // the first button starts the same exercise again
  function card() {
    const X = G0.X, m = G0.msg, W = X && G0.EXW(X)[X.id], txt = !X ? G0.MSG[m] || '' : X.fail ? FAILS()[X.fail] : X.done ? W[2] : W[1][X.i], head = !X ? '' : X.fail ? W[0] : X.done ? (G0.demo || X.shown ? t('That is how it is done') : t('Done')) + ': ' + W[0] : (G0.demo ? t('Demonstration') + ': ' : '') + W[0] + ' · ' + (X.i + 1) + '/' + W[1].length, warn = X && !X.done && !X.fail && URGENT.includes(m) ? G0.MSG[m] : ''; let far = '';
    if (X && !X.done && X.E.aim) { const a = X.E.aim(X); if (a) far = t('Distance: {n} m').replace('{n}', String(Math.round(Math.hypot(a[0] - G0.S.p[0], a[1] - G0.S.p[2]) / 10) * 10)); }
    if (X && !X.done && !X.fail && X.E.look) { const o = X.E.look(X, G0.S), q = (v) => (v ? t('yes') : t('no')); if (o && !G0.S.auto.cut) far = t('Radio (AIS)') + ': ' + q(o.known) + ' · ' + t('Radar') + ': ' + q(o.known) + ' · ' + t('Camera') + ': ' + q(true) + ' · ' + t('Distance: {n} m').replace('{n}', String(Math.round(Math.hypot(o.x - G0.S.p[0], o.z - G0.S.p[2]) / 10) * 10)); }
    if (!far && G0.S.rotor != null && G0.S.F && !(X && (X.done || X.fail))) { const F = G0.S.F, q = Math.round(F.Q / 1000); far = t('Engine') + ': ' + num1(F.T / 1000, 0) + ' kN · ' + t('Rotor') + ': ' + (q < 0 ? '−' : '') + Math.abs(q) + ' kN'; }
    if (!far && G0.S.an && !(X && (X.done || X.fail))) far = t('Chain: {n} m, {x} times the depth').replace('{n}', num1(G0.S.an.out, 0)).replace('{x}', num1(scope(G0.S), 1));
    const set = (e, v) => { if (e.textContent === v) return false; const was = e.textContent.length; e.textContent = v; e.style.display = v ? '' : 'none'; return was !== v.length || e !== G0.sayFar; }; let moved = false;
    for (const [e, v] of [[G0.sayHead, head], [G0.sayText, txt], [G0.sayWarn, warn], [G0.sayFar, far]]) moved = set(e, v) || moved;
    const d = !!(X && (X.done || X.fail)), redo = again(); if (G0.sayDone !== d) { G0.sayDone = d; G0.sayBtns.style.display = d ? 'flex' : 'none'; G0.say.classList.toggle('done', d && X.done); G0.say.classList.toggle('fail', d && !X.done); moved = true; } if (d) { const i = EX.findIndex((e) => e.id === X.id); set(G0.btnNext, redo ? (X.fail ? t('Start the exercise again') : t('Now you')) : i + 1 < EX.length ? t('Next') + ': ' + G0.EXW()[EX[i + 1].id][0] : t('Exercises')); set(G0.btnFree, t('Sail on')); }
    { const P2 = G0.sayPg, n = X ? W[1].length : 0, k = X ? X.id + X.i + X.done : ''; if (P2.k !== k) { P2.k = k; P2.textContent = ''; P2.style.display = n ? '' : 'none'; for (let i = 0; i < n; i++) { const e = document.createElement('i'); e.className = X.done || i < X.i ? 'ok' : i === X.i ? 'on' : ''; P2.appendChild(e); } moved = true; } G0.say.classList.toggle('alert', !X && URGENT.includes(m) || !!warn); }
    if (moved) layout();
  }
  function exList() { // the list over the picture, for full screen
    const L = G0.list, W = G0.EXW(); L.textContent = ''; const h = document.createElement('b'); h.textContent = t('Exercises'); L.appendChild(h);
    const add = (n, label, on, fn) => { const b = document.createElement('button'), i = document.createElement('i'), q = document.createElement('span'); b.type = 'button'; q.textContent = label; if (n) { i.textContent = n; if (n === '✓') i.className = 'ok'; b.appendChild(i); } b.appendChild(q); if (on != null) b.setAttribute('aria-pressed', String(on)); b.addEventListener('click', () => { showList(false); fn(); }); L.appendChild(b); return b; };
    EX.forEach((e, i) => add(G0.did[e.id] ? '✓' : String(i + 1), W[e.id][0], !!G0.X && G0.X.id === e.id, () => API.exercise(e.id))); add('~', t('Sail freely'), !G0.X, () => API.exercise(null)); add('', t('Close'), null, () => {});
  }
  function showList(on) { const was = G0.listOn; G0.listOn = on; if (on) exList(); G0.list.style.display = on ? 'grid' : 'none'; G0.btn.list.setAttribute('aria-expanded', String(on)); if (on) G0.list.querySelector('button').focus(); else if (was) API.focus(); }
  const num1 = (v, d) => { const x = v.toFixed(d); return (+x === 0 ? (0).toFixed(d) : x).replace('.', typeof document === 'undefined' || document.documentElement.lang === 'en' ? '.' : ','); }, kn = (v, d) => t('{n} knots').replace('{n}', num1(v / KT, d));
  const HINTS = () => ({ flap: t('flapping'), tight: t('too tight'), loose: t('too loose'), good: t('good'), down: t('down'), calm: t('no wind'), hidden: t('behind the mainsail') });
  const cut = () => !!(G0.S && G0.S.auto && G0.S.auto.cut);
  function readout(dt) {
    if (cut()) { G0.msg = 'cutS'; card(); needs(); return; } // no link: the instruments stand still
    const S = G0.S, A = apparent(S, 0), deg = (a) => Math.round(Math.abs(a) / RAD) + '°', h = trimHint(S), H = G0.HINTS, put = (k, v) => { const e = G0.val[k]; if (e.was === v) return; e.was = v; const m = /^([>−]? ?[\d.,]+) ([^\d]+)$/.exec(v); e.textContent = m ? m[1] : v; if (m) { const u = document.createElement('small'); u.textContent = ' ' + m[2]; e.appendChild(u); } }; // the figure large, its unit small
    put('speed', kn(S.u, 1)); put('kmh', num1(S.u * 3.6, 1) + ' km/h'); if (S.ship) { const lr = (v, u) => { const x = num1(Math.abs(v), 0); return x === '0' ? '0' + u : v < 0 ? '◀ ' + x + u : x + u + ' ▶'; }; put('heel', lr(S.rud / RAD, '°')); put('tw', lr(S.r / RAD * 60, t('°/min'))); put('aw', (S.eng < -0.005 ? '−' : '') + num1(Math.abs(S.eng) * 100, 0) + '%'); put('main', fleet(S.ship).P.bow ? lr(S.thr * 100, '%') : '–'); } else { put('heel', deg(S.heel)); put('tw', kn(A.tws, 0)); put('aw', kn(A.v, 0)); put('main', H[h[0]]); put('genoa', H[h[1]]); }
    put('head', String((Math.round(S.hdg / RAD) + 360) % 360).padStart(3, '0') + '°'); put('depth', t('{n} m').replace('{n}', S.depth > 15.5 ? '> 15' : num1(Math.max(0, S.depth), 1))); { const c = S.depth < (S.ship ? fleet(S.ship).B.draught * 1.4 : 3.5) ? 'v warn' : 'v'; if (G0.val.depth.className !== c) G0.val.depth.className = c; }
    for (const k of ['main', 'genoa']) { const on = !S.ship && ['flap', 'tight', 'loose'].includes(h[k === 'main' ? 0 : 1]) ? 'v warn' : 'v'; { const c = on + (k === 'genoa' ? ' y' : ''); if (G0.val[k].className !== c) G0.val[k].className = c; } }
    const m = G0.tip && performance.now() < G0.tip[1] ? G0.tip[0] : telling(S); if (m === G0.next) G0.msgT += dt; else { G0.next = m; G0.msgT = 0; } if (m !== G0.msg && (G0.msgT > 0.8 || !G0.msg)) G0.msg = m; card();
    const T = G0.track, e = T[T.length - 1]; if (!e || Math.hypot(S.p[0] - e[0], S.p[2] - e[1]) > 15) { T.push([S.p[0], S.p[2]]); if (T.length > 500) T.shift(); }
    slide(); needs(); { const k = G0.light && G0.light.dark > 0.5; if (G0.dim !== k) { G0.dim = k; G0.box.classList.toggle('night', !!k); } }
  }
  // A canvas for an instrument, sharp on any screen: s is its size on the page
  function pen(cv, w, h = w) { const r = Math.min(3, (typeof devicePixelRatio !== 'undefined' && devicePixelRatio) || 1), n = Math.round(w * r), m = Math.round(h * r); if (cv.width !== n || cv.height !== m) { cv.width = n; cv.height = m; } const c = cv.getContext('2d'); c.setTransform(n / w, 0, 0, m / h, 0, 0); c.clearRect(0, 0, w, h); return c; }
  const FACE = "Inter,system-ui,-apple-system,sans-serif", PORT = '#F0605A', STBD = '#3FC68A', INK = '#EAF4F8', PALE = 'rgba(234,244,248,.62)', AMBER = '#F6A54C', CYAN = '#7CD0F2';
  // The compass tape: the headings to both sides of the bow slide past a fixed line, as on a ship's bridge
  function tape() {
    const cv = G0.tape, w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return; const c = pen(cv, w, h), S = G0.S, hd = S.hdg / RAD, k = w / 110, half = w / 2 / k, A = apparent(S, 0), NAMES = {}, off = (a) => ((a % 360) + 540) % 360 - 180; t('N E S W').split(' ').forEach((n, i) => { NAMES[i * 90] = n; });
    c.textAlign = 'center'; c.lineCap = 'round'; for (let d = Math.ceil((hd - half) / 5) * 5; d <= hd + half; d += 5) { const x = w / 2 + (d - hd) * k, a = ((d % 360) + 360) % 360, big = a % 30 === 0; c.beginPath(); c.moveTo(x, h - 3); c.lineTo(x, h - (big ? 12 : a % 10 ? 7 : 9)); c.strokeStyle = big ? INK : PALE; c.lineWidth = big ? 1.8 : 1; c.stroke(); if (big && Math.abs(d - hd) > 14) { const n = NAMES[a]; c.fillStyle = n ? AMBER : INK; c.font = (n ? '700 13px ' : '600 11px ') + FACE; c.fillText(n || String(a).padStart(3, '0'), x, h - 17); } }
    const mark = (a, draw) => { const x = w / 2 + clamp(off(a), -half * 0.8, half * 0.8) * k; c.save(); c.translate(x, 0); draw(); c.restore(); };
    if (A.tws > 0.6) mark(A.twa / RAD, () => { c.beginPath(); c.moveTo(-5, 2); c.lineTo(5, 2); c.lineTo(0, 10); c.closePath(); c.fillStyle = INK; c.fill(); });
    const g = goal(); if (g) mark((Math.atan2(g[0] - S.p[0], -(g[1] - S.p[2])) - S.hdg) / RAD, () => { c.beginPath(); c.arc(0, h - 6, 4.5, 0, TAU); c.fillStyle = AMBER; c.fill(); c.strokeStyle = '#0A1B28'; c.lineWidth = 1.5; c.stroke(); });
  }
  // The rudder indicator between the steering buttons: red to port, green to starboard
  function helm() {
    const cv = G0.rai, w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return; const c = pen(cv, w, h), S = G0.S, max = (S.ship ? fleet(S.ship).P : P).rud.max, v = clamp(S.rud / max, -1, 1), R = 62, cy = R + 7, Z = 50 * RAD, at = (q, r) => [w / 2 + Math.sin(q * Z) * r, cy - Math.cos(q * Z) * r];
    for (const [a, b, col] of [[-1, 0, PORT], [0, 1, STBD]]) { c.beginPath(); c.arc(w / 2, cy, R, a * Z - Math.PI / 2, b * Z - Math.PI / 2); c.strokeStyle = col; c.globalAlpha = 0.4; c.lineWidth = 5; c.stroke(); c.globalAlpha = 1; }
    if (Math.abs(v) > 0.01) { c.beginPath(); c.arc(w / 2, cy, R, Math.min(0, v) * Z - Math.PI / 2, Math.max(0, v) * Z - Math.PI / 2); c.strokeStyle = v < 0 ? PORT : STBD; c.lineWidth = 5; c.stroke(); }
    c.strokeStyle = PALE; c.lineWidth = 1.2; for (let i = -4; i <= 4; i++) { const p = at(i / 4, R - 5), q = at(i / 4, R - (i % 2 ? 9 : 12)); c.beginPath(); c.moveTo(...p); c.lineTo(...q); c.stroke(); }
    const p = at(v, R + 4), q = at(v, R - 17); c.beginPath(); c.moveTo(...p); c.lineTo(...q); c.strokeStyle = INK; c.lineWidth = 3; c.lineCap = 'round'; c.stroke();
    const d = Math.round(Math.abs(S.rud) / RAD); c.textAlign = 'center'; c.font = '700 17px ' + FACE; c.fillStyle = INK; c.fillText(d + '°', w / 2 + 2, h - 5);
  }
  const goal = () => (G0.X && !G0.X.done && G0.X.E.aim ? G0.X.E.aim(G0.X) : null); // where the exercise wants her to go
  // The wind dial: the boat seen from above with her bow up, her boom, genoa and rudder as they stand, and around her the
  // true wind (full arrow), the wind on board (open arrow) and, shaded, the angles at which no boat can sail.
  function dial() {
    const cv = G0.dial, s = cv.clientWidth; if (!s) return; const c = pen(cv, s), S = G0.S, A = apparent(S, 0), R = s / 2 - 1, at = (a, r) => [Math.sin(a) * r, -Math.cos(a) * r], line = (...p) => { c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); };
    c.translate(s / 2, s / 2); c.beginPath(); c.arc(0, 0, R, 0, TAU); { const g = c.createRadialGradient(0, -R * 0.3, R * 0.1, 0, 0, R); g.addColorStop(0, '#17384C'); g.addColorStop(1, '#0A1B28'); c.fillStyle = g; } c.fill(); c.strokeStyle = 'rgba(234,244,248,.22)'; c.lineWidth = 1.5; c.stroke(); c.lineCap = c.lineJoin = 'round';
    if (!S.ship) for (const d of [-1, 1]) { const a = -Math.PI / 2 + d * 20 * RAD, b = -Math.PI / 2 + d * 60 * RAD; c.beginPath(); c.arc(0, 0, R - 4, a, b, d < 0); c.strokeStyle = d < 0 ? PORT : STBD; c.lineCap = 'butt'; c.lineWidth = 5; c.stroke(); c.lineCap = 'round'; } // close-hauled on either side, as on a yacht's wind display
    if (A.tws > 0.6 && !S.ship) { const w = A.twa - Math.PI / 2, z = 40 * RAD; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, R - 8, w - z, w + z); c.closePath(); c.fillStyle = 'rgba(246,165,76,.22)'; c.fill(); c.strokeStyle = 'rgba(246,165,76,.55)'; c.lineWidth = 1; c.stroke(); }
    for (let i = 0; i < 36; i++) { const a = i * 10 * RAD, big = i % 3 === 0; c.strokeStyle = big ? INK : PALE; c.lineWidth = big ? 1.8 : 1; line(at(a, R - 2), at(a, R - (big ? 9 : 5))); c.stroke(); }
    if (s > 120) { c.fillStyle = PALE; c.font = '600 9.5px ' + FACE; c.textAlign = 'center'; c.textBaseline = 'middle'; for (const d of [30, 60, 90, 120, 150]) for (const q of [-1, 1]) { const [x, y] = at(q * d * RAD, R - 17); c.fillText(d, x, y); } }
    if (S.ship) {
      const Z = fleet(S.ship), pod = !!Z.P.pod, L = R * 0.56, b = L * Z.dial; c.beginPath(); c.moveTo(0, -L); c.bezierCurveTo(b * 0.9, -L * 0.8, b, -L * 0.66, b, -L * 0.5); c.lineTo(b, L * 0.8); c.lineTo(b * 0.8, L * 0.9); c.lineTo(-b * 0.8, L * 0.9); c.lineTo(-b, L * 0.8); c.lineTo(-b, -L * 0.5); c.bezierCurveTo(-b, -L * 0.66, -b * 0.9, -L * 0.8, 0, -L); c.fillStyle = 'rgba(255,253,248,.92)'; c.fill(); if (pod) { c.fillStyle = '#A98555'; c.fillRect(-b * 0.6, L * 0.3, b * 1.2, L * 0.5); c.fillStyle = '#24485F'; c.fillRect(-b * 0.55, -L * 0.42, b * 1.1, L * 0.5); }
      else { c.fillStyle = Z.id === 'tanker' ? '#8A4636' : '#5E7F6A'; c.fillRect(-b * 0.62, -L * 0.6, b * 1.24, L * 1.02); c.fillStyle = '#24485F'; c.fillRect(-b * 0.75, L * 0.5, b * 1.5, L * 0.24); }
      c.strokeStyle = '#F0A35E'; c.lineWidth = Math.max(3, s * 0.03); for (const q of pod ? [-0.5, 0.5] : [0]) { line([q * b, L * 0.92], [q * b + Math.sin(S.rud) * L * 0.34, L * 0.92 + Math.cos(S.rud) * L * 0.34]); c.stroke(); }
      if (Math.abs(S.thr) > 0.05) { const d = Math.sign(S.thr) * (pod ? -1 : 1), x0 = -d * (b + 3), x1 = x0 - d * Math.abs(S.thr) * L * 0.42, y = pod ? L * 0.7 : -L * 0.72; c.strokeStyle = '#7BC950'; line([x1, y], [x0, y]); c.stroke(); line([x0 - d * 6, y - 5], [x0, y], [x0 - d * 6, y + 5]); c.stroke(); } // the arrow pushes against her bow, or against the stern of the tug
      const w = Math.min(1.9, Math.abs(S.r) / RAD * 1.6); if (w > 0.06) { const d = Math.sign(S.r), a0 = -Math.PI / 2, a1 = a0 + d * w; c.beginPath(); c.arc(0, 0, R * 0.76, a0, a1, d < 0); c.strokeStyle = '#4FB3E8'; c.stroke(); const q = [Math.cos(a1) * R * 0.76, Math.sin(a1) * R * 0.76], g = a1 + d * Math.PI / 2; c.beginPath(); for (const k of [2.5, -2.5]) { c.moveTo(q[0], q[1]); c.lineTo(q[0] + Math.cos(g + k) * 7, q[1] + Math.sin(g + k) * 7); } c.stroke(); } // how fast she turns
    }
    const L = R * 0.46, b = L * 0.3; if (!S.ship) { c.beginPath(); c.moveTo(0, -L); c.bezierCurveTo(b * 1.1, -L * 0.35, b * 1.15, L * 0.2, b * 0.75, L * 0.85); c.lineTo(-b * 0.75, L * 0.85); c.bezierCurveTo(-b * 1.15, L * 0.2, -b * 1.1, -L * 0.35, 0, -L); c.fillStyle = 'rgba(255,253,248,.92)'; c.fill();
    const aft = (p, a, l) => [p[0] + Math.sin(a) * l, p[1] + Math.cos(a) * l]; c.lineWidth = Math.max(2, s * 0.018);
    c.strokeStyle = '#0B2233'; const st = [0, L * 0.82]; line(st, aft(st, S.rud, L * 0.3)); c.stroke(); line(st, aft(st, S.rud, L * 0.3)); c.strokeStyle = '#FFFDF8'; c.lineWidth *= 0.6; c.stroke(); c.lineWidth /= 0.6;
    if (S.up > 0.3) { const sail = (p, a, l, f, side, col) => { const e = aft(p, a, l), k = f > 0.4 ? 0 : side * l * 0.16, m = [(p[0] + e[0]) / 2 - Math.cos(a) * k, (p[1] + e[1]) / 2 + Math.sin(a) * k]; c.beginPath(); c.moveTo(p[0], p[1]); c.quadraticCurveTo(m[0], m[1], e[0], e[1]); c.strokeStyle = col; c.setLineDash(f > 0.4 ? [3, 4] : []); c.stroke(); c.setLineDash([]); }; sail([0, -L * 0.95], S.jib, L * 0.95, S.flapJ, S.bJ, '#2F7FB0'); sail([0, -L * 0.14], S.boom, L * 0.78, S.flapM, S.bM, '#B8441A'); } }
    const wind = (a, full) => { const p = at(a, R * 0.6), q = at(a - 0.16, R * 0.95), o = at(a + 0.16, R * 0.95); line(p, q, at(a, R * 0.87), o, p); c.closePath(); c.lineWidth = 2; c.strokeStyle = full ? '#0A1B28' : CYAN; c.fillStyle = full ? INK : '#0A1B28'; if (full) { c.stroke(); c.fill(); } else { c.fill(); c.stroke(); } };
    if (A.tws > 0.6) wind(A.twa, true); if (A.v > 0.6 && !S.ship) wind(A.awa, false); const g = goal(); if (g) { const q = at(Math.atan2(g[0] - S.p[0], -(g[1] - S.p[2])) - S.hdg, R - 6); c.beginPath(); c.arc(q[0], q[1], 5.5, 0, TAU); c.fillStyle = AMBER; c.fill(); c.lineWidth = 1.5; c.strokeStyle = '#0A1B28'; c.stroke(); }
  }
  // The map, north up: land, depths, buoys, the harbour, the way she came and the wind
  const REACH = 1750;
  function chart() {
    const cv = G0.map, s = cv.clientWidth; if (!s || !G0.full) return; const c = pen(cv, s), S = G0.S, k = s / (2 * REACH), X = (x, z) => [s / 2 + x * k, s / 2 + z * k];
    if (!G0.paper) { const n = 180, q = G0.paper = document.createElement('canvas'); q.width = q.height = n; const g = q.getContext('2d'), im = g.createImageData(n, n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const y = ground(((i + 0.5) / n - 0.5) * 2 * REACH, ((j + 0.5) / n - 0.5) * 2 * REACH), col = y > 0 ? [226, 205, 150] : y > -2.3 ? [120, 180, 170] : y > -5 ? [150, 203, 222] : y > -10 ? [190, 224, 236] : [232, 243, 247]; im.data.set([...col, 255], (j * n + i) * 4); } g.putImageData(im, 0, 0); }
    c.save(); c.beginPath(); c.roundRect ? c.roundRect(0, 0, s, s, 10) : c.rect(0, 0, s, s); c.clip(); c.drawImage(G0.paper, 0, 0, s, s);
    c.fillStyle = '#5A5F63'; for (const w of WALLS.slice(1, 7)) { const [a, b] = X(w[0], w[2]), [d, e] = X(w[1], w[3]); c.fillRect(a, b, Math.max(1.2, d - a), Math.max(1.2, e - b)); }
    { const [a, b] = X(...LIGHTHOUSE); c.fillStyle = '#7A2E8A'; c.beginPath(); c.moveTo(a, b - 5); c.lineTo(a + 3.5, b + 3); c.lineTo(a - 3.5, b + 3); c.fill(); }
    const COL = { port: '#C6281E', stbd: '#0F7A46', safe: '#C6281E', danger: '#111', special: '#C79400' }; for (const q of BUOYS) { const [a, b] = X(q.x, q.z); c.fillStyle = COL[q.kind]; c.beginPath(); if (q.kind === 'port') c.rect(a - 2, b - 2, 4, 4); else if (q.kind === 'stbd') { c.moveTo(a, b - 2.8); c.lineTo(a + 2.6, b + 2); c.lineTo(a - 2.6, b + 2); } else c.arc(a, b, 2.3, 0, TAU); c.fill(); }
    c.beginPath(); G0.track.forEach((q, i) => { const [a, b] = X(q[0], q[1]); i ? c.lineTo(a, b) : c.moveTo(a, b); }); c.strokeStyle = 'rgba(184,68,26,.8)'; c.lineWidth = 1.4; c.stroke();
    const g = goal(); if (g) { const [u, v] = X(...g); c.beginPath(); c.arc(u, v, 8, 0, TAU); c.lineWidth = 2.5; c.strokeStyle = '#D9642B'; c.stroke(); }
    for (const o of S.others) { const [u, v] = X(o.x, o.z); c.save(); c.translate(u, v); c.rotate(o.hdg); c.beginPath(); c.moveTo(0, -6); c.lineTo(3.5, 5); c.lineTo(-3.5, 5); c.closePath(); c.fillStyle = o.kind === 'sail' ? '#2F7FB0' : '#7A2E8A'; c.fill(); c.restore(); }
    const [a, b] = X(S.p[0], S.p[2]).map((v) => clamp(v, 7, s - 7)); c.strokeStyle = 'rgba(10,27,40,.32)'; c.lineWidth = 1; for (const m of [500, 1000]) { c.beginPath(); c.arc(a, b, m * k, 0, TAU); c.stroke(); } // rings at 500 and 1,000 m, and where she will be in three minutes
    { const go = Math.min(1200, Math.abs(S.u) * 180) * k * Math.sign(S.u); c.beginPath(); c.moveTo(a, b); c.lineTo(a + Math.sin(S.hdg) * go, b - Math.cos(S.hdg) * go); c.setLineDash([4, 3]); c.strokeStyle = '#0A1B28'; c.lineWidth = 1.5; c.stroke(); c.setLineDash([]); } c.save(); c.translate(a, b); c.rotate(S.hdg); c.beginPath(); c.moveTo(0, -8); c.lineTo(4.5, 6); c.lineTo(0, 3.5); c.lineTo(-4.5, 6); c.closePath(); c.fillStyle = '#0B2233'; c.fill(); c.strokeStyle = '#FFFDF8'; c.lineWidth = 1.2; c.stroke(); c.restore();
    // north, the wind as an arrow that flies with it, and a scale of 1 km
    c.fillStyle = '#0B2233'; c.strokeStyle = '#0B2233'; c.font = '700 11px system-ui,sans-serif'; c.textAlign = 'center'; c.fillText(t('N'), s - 12, 22); c.beginPath(); c.moveTo(s - 12, 4); c.lineTo(s - 8.5, 11); c.lineTo(s - 15.5, 11); c.fill();
    const w = windAt(S); if (w.v > 0.6) { c.save(); c.translate(17, 18); c.rotate(w.from + Math.PI); c.lineWidth = 1.8; c.beginPath(); c.moveTo(0, 10); c.lineTo(0, -9); c.moveTo(-4, -4); c.lineTo(0, -10); c.lineTo(4, -4); c.stroke(); c.restore(); }
    c.lineWidth = 2; c.beginPath(); c.moveTo(8, s - 8); c.lineTo(8 + 1000 * k, s - 8); c.stroke(); c.textAlign = 'left'; c.font = '600 10px system-ui,sans-serif'; c.fillText('1 km', 8, s - 12); c.restore();
  }
  // ---------------- buttons over the picture
  const svg = (d) => '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>';
  const PIC = {
    more: svg('<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.200"/><circle cx="9" cy="17" r="2.200"/>'),
    list: svg('<path d="M9 6h11M9 12h11M9 18h11"/><path d="M3.500 6l1 1 2-2M3.500 12l1 1 2-2M3.500 18l1 1 2-2"/>'),
    view: svg('<path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.7"/>'), wind: svg('<path d="M3 9h11a3 3 0 1 0-3-3M3 13h15a3 3 0 1 1-3 3M3 17h7"/>'),
    aids: svg('<path d="M4 20L18 6M11 5.5h7.5V13M4 20h9M10.5 17.5L13 20l-2.500 2.500"/>'), time: '<b class="tm"></b>', sound: svg('<path d="M4 9.500h3.500L12 5.500v13L7.500 14.500H4z"/><path class="on" d="M15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/><path class="no" d="M16 9.500l5 5M21 9.500l-5 5"/>'),
    pause: svg('<path class="no" d="M8.500 5.500v13M15.500 5.500v13"/><path class="on" d="M8 5l11 7-11 7z"/>'), again: svg('<path d="M4.500 12a7.500 7.500 0 1 0 2.400-5.500M4 4v5h5"/>'), full: svg('<path class="no" d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/><path class="on" d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/>'),
    sun: svg('<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2.500M12 19v2.500M2.500 12H5M19 12h2.500M5.300 5.300l1.800 1.800M16.900 16.900l1.800 1.800M18.700 5.300l-1.800 1.800M7.100 16.900l-1.800 1.800"/>'), sky: svg('<path d="M7 15.500a4 4 0 0 1 .4-8 5.500 5.500 0 0 1 10.400 1.400 3.400 3.400 0 0 1-.6 6.600zM8 18.500l-1 2.500M12.500 18.500l-1 2.500M17 18.500l-1 2.500"/>'),
    ship: svg('<path d="M2.500 14h19l-2.500 5.500H5zM5 14V8h4.500v6M12 14v-3h7.500v3M7 8V4.500"/>'), bowL: svg('<path d="M14 21V9c0-3 1.500-5 3-6.500C18.500 4 20 6 20 9v12zM11 8H3M6 5L3 8l3 3"/>'), bowR: svg('<path d="M4 21V9c0-3 1.500-5 3-6.500C8.500 4 10 6 10 9v12zM13 8h8M18 5l3 3-3 3"/>'),
    anchor: svg('<circle cx="12" cy="5" r="2.200"/><path d="M12 7.200V21M8 10.500h8M4 13.500c.5 4.500 3.500 7.500 8 7.500s7.500-3 8-7.500M4 13.500l-1.500 2M4 13.500l2.200 1.500M20 13.500l1.500 2M20 13.500l-2.200 1.500"/>'), lines: svg('<path d="M3 20h18M7 20v-6M5 14h4M17 20v-6M15 14h4M7 16.500c3 3 7 3 10 0M7 14c0-5 10-5 10-10"/>'), show: svg('<path d="M7 4.500l12 7.500-12 7.500z"/>'),
    hand: svg('<circle cx="12" cy="12" r="6.500"/><circle cx="12" cy="12" r="1.800"/><path d="M12 2v8.200M12 13.800V22M2 12h8.200M13.800 12H22M5 5l5.700 5.700M13.300 13.300L19 19M19 5l-5.700 5.700M10.700 13.300L5 19"/>'), rotor: svg('<path d="M9.500 7.500V19h5V7.500M6 7.500h12v-3H6zM4 19h16M12 10.500V16"/>'),
    sails: svg('<path d="M11 3v15H4.500C8 14 10.500 9 11 3zM13.500 7c3 3 4.800 7 5 11h-5zM3 21h18"/>'), reef: svg('<path d="M12 3v11M12 3c4 4 6 7.500 6.500 11H12M5 18h14"/><path d="M9 21.500h6"/>'), unreef: svg('<path d="M12 3v15M12 3c4.500 5 6.500 10 7 15h-7M8 10V4M5.500 6.500L8 4l2.500 2.500"/>'), help: svg('<circle cx="12" cy="8" r="3.500"/><path d="M5 20c.5-4 3.300-6 7-6s6.500 2 7 6"/>'),
  };
  const CSS = `.ui{position:absolute;inset:12px;pointer-events:none;font:500 13px/1.3 Inter,system-ui,-apple-system,sans-serif;color:#EAF4F8;user-select:none;-webkit-user-select:none;--p:rgba(10,27,40,.8);--e:rgba(234,244,248,.16);--a:#F6A54C}
    .full .ui{inset:max(12px,env(safe-area-inset-top)) max(12px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left))}
    .ui button{pointer-events:auto;box-sizing:border-box;width:44px;height:44px;padding:0;display:flex;align-items:center;justify-content:center;border-radius:12px;border:1px solid var(--e);background:var(--p);color:#EAF4F8;font:600 14px Inter,system-ui,sans-serif;cursor:pointer;touch-action:manipulation;transition:background .15s,color .15s,border-color .15s}
    .ui button:hover{background:#1B4058}.ui button:active{background:#25536F}.ui button[aria-pressed=true]{background:#DCEFF8;border-color:#DCEFF8;color:#0A1B28}.ui button[aria-disabled=true]{color:rgba(234,244,248,.5)}.ui button:focus-visible,.tr:focus-visible{outline:3px solid var(--a);outline-offset:2px}
    button .on{display:none}button[aria-pressed=true] .on{display:inline}button[aria-pressed=true] .no{display:none}
    .tl,.tp{position:absolute;top:0;display:flex;gap:6px}.tl{left:0}.tp{right:0}.ui .tl button:has(.tt){width:auto;padding:0 13px 0 10px;gap:7px}.tt{white-space:nowrap}.narrow .ui .tl button:has(.tt){width:44px;padding:0}.narrow .tt{display:none}
    .tape{position:absolute;box-sizing:border-box;height:44px;border-radius:12px;border:1px solid var(--e);background:var(--p);overflow:hidden}.tape canvas{display:block;width:100%;height:100%;-webkit-mask-image:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent);mask-image:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent)}.hd{position:absolute;left:50%;top:0;transform:translateX(-50%);padding:3px 9px 4px;border-radius:0 0 8px 8px;background:#EAF4F8;color:#0A1B28;font-size:16px;font-weight:700;line-height:1.2;font-variant-numeric:tabular-nums}.hd:after{content:"";position:absolute;left:50%;top:100%;margin-left:-1px;width:2px;height:20px;background:var(--a)}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
    .st{position:absolute;bottom:0;display:flex;align-items:center;gap:4px;padding:5px;border-radius:16px;border:1px solid var(--e);background:var(--p)}.ui .st button{width:54px;height:54px;touch-action:none;background:rgba(234,244,248,.09);border-color:transparent}.ui .st button:first-child{box-shadow:inset 3px 0 #F0605A}.ui .st button:last-child{box-shadow:inset -3px 0 #3FC68A}.ui .st button:hover{background:rgba(234,244,248,.18)}.ui .st .held,.ui .sh .held{background:#DCEFF8!important;color:#0A1B28}.rai{width:116px;height:54px;display:block}.tiny .rai,.narrow .rai{display:none}.tiny .ui .st button,.low .ui .st button,.narrow .ui .st button{width:44px;height:44px}.snug .rai{display:none}.snug .dial{width:128px;height:128px}.small .dial{width:92px;height:92px}.small .ins{gap:7px;padding:6px 8px 6px 6px}.small .vals{gap:1px 8px;grid-template-columns:repeat(2,minmax(60px,auto))}.small .vals dd{font-size:13px;max-width:84px}.small .big .v{font-size:20px}.small .act{gap:5px}.small .ui .bow button{width:42px}.small .bow{padding:5px 3px}.small .bow span{max-width:88px}.narrow .st{padding:0;border:0;background:none}.narrow .ui .st button{background:var(--p);border-color:var(--e)}.low .rai{height:44px}
    .tiny .tl,.tiny .tp{gap:4px}.tiny .ui .tl button,.tiny .ui .tp button{width:40px!important}.tiny .say{font-size:13px;padding:6px 10px;line-height:1.3}
    .need{animation:need 1.3s ease-in-out infinite;border-radius:16px}@keyframes need{50%{box-shadow:0 0 0 5px rgba(246,165,76,.95)}}@keyframes in{from{opacity:0;translate:0 6px}}
    .hi,.list,.say.done{animation:in .22s ease-out}@media (prefers-reduced-motion:reduce){.need{animation:none;box-shadow:0 0 0 4px #F6A54C}.hi,.list,.say.done{animation:none}.ui button{transition:none}}
    .ui .sh{display:none!important}.ship .ui .sh{display:flex!important}.ship .ui .y,.ship .vals .y{display:none!important}.ship.nobow .ui .sh{display:none!important}
    .bow{flex-direction:column;align-items:center;gap:5px;padding:6px 5px 5px;border-radius:16px;border:1px solid var(--e);background:var(--p)}.bow span{font-size:11px;font-weight:600;line-height:1.1;max-width:112px;text-align:center}.bow div{display:flex;gap:4px}.ui .bow button{width:52px;height:48px;touch-action:none;background:rgba(234,244,248,.09);border-color:transparent}.narrow .bow{padding:0;border:0;background:none}.narrow .bow span{display:none}.narrow .bow div{flex-direction:column}.narrow .ui .bow button{width:44px;height:44px;background:var(--p);border-color:var(--e)}
    .hi{position:absolute;display:none;left:0;bottom:0;box-sizing:border-box;width:min(100%,430px);max-height:100%;overflow:auto;padding:20px 22px;border-radius:18px;border:1px solid var(--e);background:rgba(10,27,40,.92);font-size:15px;line-height:1.45;pointer-events:auto}.hi b{font-size:23px;letter-spacing:-.01em}.hi p{margin:6px 0 12px;color:rgba(234,244,248,.86)}.hi .bt{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.ui .hi .bt button{width:auto;height:auto;min-height:46px;padding:6px 18px;font-size:15px}.ui .hi .bt button:first-child{background:var(--a);border-color:var(--a);color:#0A1B28}.greet .hi{display:block}.narrow .hi{width:100%;max-height:calc(100% - 50px);padding:15px 16px;font-size:14px;line-height:1.4}.narrow .hi b{font-size:20px}.narrow .hi p{margin:4px 0 10px}.narrow .hi .sg{display:grid;grid-template-columns:auto auto}.narrow .hi .bt{margin-top:10px}.narrow .ui .hi .bt button{flex:1 1 auto;padding:6px 10px;font-size:14px}.narrow .ui .hi .bt button:first-child{flex-basis:100%}.greet .say,.greet .ins,.greet .act,.greet .st,.greet .key,.greet .tape{visibility:hidden}
    .sg{display:flex;flex-wrap:wrap;gap:3px;padding:3px;border-radius:12px;background:rgba(234,244,248,.1)}.ui .sg button{flex:1 1 auto;width:auto;min-width:0;height:auto;min-height:44px;padding:4px 10px;border:0;border-radius:9px;background:none;font-size:13.5px}.ui .sg button:hover{background:rgba(234,244,248,.14)}.ui .sg button[aria-pressed=true]{background:#DCEFF8;color:#0A1B28}
    .say{position:absolute;box-sizing:border-box;padding:8px 16px;border-radius:12px;border:1px solid var(--e);background:var(--p);font-size:14px;line-height:1.4;text-align:center}.say.alert{border-color:var(--a);box-shadow:inset 0 3px var(--a)}.say.done{background:rgba(10,27,40,.92)}
    .say b{display:block}.say .w{color:#FFC88C;font-weight:600}.say .f{display:block;font-size:13px;font-variant-numeric:tabular-nums;color:rgba(234,244,248,.86)}.pg{display:flex;gap:4px;margin:7px auto 1px;max-width:180px}.pg i{flex:1;height:4px;border-radius:2px;background:rgba(234,244,248,.24)}.pg .on{background:var(--a)}.pg .ok{background:#3FC68A}.say .bt{display:none;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:8px}.ui .say button{width:auto;min-height:44px;height:auto;padding:6px 16px;font-size:14px;background:rgba(234,244,248,.1)}.ui .say .bt button:first-child{background:var(--a);border-color:var(--a);color:#0A1B28}.tiny .say.done .tx,div:not(.full)>.ui .say.done .tx{display:none!important}.narrow:not(.full) .say.fail~.ins{display:none}.low .say.done{font-size:12px;line-height:1.25;padding:5px 10px}.low .say.done .bt{margin-top:5px}.low .pg{display:none!important}
    .list{position:absolute;z-index:3;display:none;left:50%;top:50%;transform:translate(-50%,-50%);box-sizing:border-box;width:min(100%,560px);max-height:100%;overflow:auto;pointer-events:auto;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:6px;padding:16px;border-radius:18px;border:1px solid var(--e);background:#0A1B28;box-shadow:0 12px 40px rgba(0,0,0,.35)}.list b{grid-column:1/-1;font-size:18px;margin-bottom:4px}.ui .list>button{width:auto;height:auto;min-height:44px;padding:6px 12px;gap:10px;justify-content:flex-start;text-align:left;background:rgba(234,244,248,.08);border-color:transparent}.ui .list>button:hover{background:rgba(234,244,248,.18)}.ui .list>button[aria-pressed=true]{background:#DCEFF8}.list i{flex:none;width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(127,160,180,.35);font-size:12px;font-style:normal;font-weight:700}.list i.ok{background:#1E7F56;color:#fff}
    .menu{left:auto;right:0;top:52px;transform:none;width:min(100%,680px);max-height:calc(100% - 52px);grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 14px;background:#0A1B28}.narrow .menu{grid-template-columns:minmax(0,1fr);gap:10px}.menu .tg,.ui .menu>.x2{grid-column:1/-1}.menu .cap{display:block;margin:0 0 4px 2px;font-size:12px;font-weight:600;color:rgba(234,244,248,.8)}.tg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}.ship .tg{grid-template-columns:repeat(3,minmax(0,1fr))}.narrow .ui .tg{grid-template-columns:repeat(2,minmax(0,1fr))}.ui .tg button{width:auto;height:auto;min-height:46px;padding:5px 10px;gap:9px;justify-content:flex-start;text-align:left;font-size:13px;line-height:1.2;background:rgba(234,244,248,.08);border-color:transparent}.ui .tg button[aria-pressed=true]{background:#DCEFF8}.menu button svg,.menu .tm{flex:none;width:22px}.ui .list>button:last-child{grid-column:1/-1;justify-content:center}
    .ins{position:absolute;left:0;bottom:0;display:flex;gap:10px;align-items:center;padding:8px 10px 8px 8px;border-radius:18px;border:1px solid var(--e);background:var(--p)}.dial{width:158px;height:158px;display:block;flex:none}
    .vals{display:grid;grid-template-columns:repeat(2,minmax(78px,auto));gap:5px 12px;margin:0;font-variant-numeric:tabular-nums}.vals dt{font-size:11px;font-weight:500;color:rgba(234,244,248,.78);white-space:nowrap}.vals dd{margin:0;font-weight:700;font-size:15px;line-height:1.2;max-width:104px}.vals small{font-size:11px;font-weight:500;color:rgba(234,244,248,.78)}.vals .big{grid-column:1/3;display:flex;gap:8px;align-items:baseline;justify-content:space-between;padding-bottom:4px;border-bottom:1px solid var(--e)}.big .v{font-size:28px;font-weight:700;line-height:1.05;letter-spacing:-.02em}.big .v small{font-size:13px;letter-spacing:0}.big .k,.big .k small{font-weight:500;font-size:12px;color:rgba(234,244,248,.78)}.vals .warn{color:#FFC88C}
    .narrow .ins{flex-direction:column-reverse;align-items:flex-start;gap:6px;padding:0;border:0;background:none}.narrow .dial{width:116px;height:116px}.narrow .vals{gap:2px 8px;padding:6px 9px;border-radius:12px;background:var(--p);grid-template-columns:repeat(2,minmax(56px,auto))}.narrow .vals dt{font-size:10.5px}.narrow .vals dd{font-size:13px;max-width:78px}.narrow .big .v{font-size:21px}
    .low:not(.small) .dial{width:128px;height:128px}.low .vals{gap:1px 10px}.low .vals dd{font-size:13px}.low .big .v{font-size:21px}.tiny .dial{width:92px;height:92px}.tiny .vals .tile,.tiny .vals .k{display:none}.tiny .vals{display:block}.tiny .vals .big{padding:0;border:0}.narrow:not(.full) .vals .tile{display:none}.narrow:not(.full) .vals{display:block}.narrow:not(.full) .vals .big{padding:0;border:0}.narrow:not(.full) .vals .k{display:none}
    .act{position:absolute;right:0;bottom:0;display:flex;gap:8px;align-items:flex-end}.tiny .act .x:not(.need),.low .act .x:not(.need){display:none}.act .col{display:flex;flex-direction:column;gap:6px}.act .grid{display:grid;grid-template-columns:1fr 1fr}.ui .col button{flex-direction:column;gap:2px;width:68px;height:58px}.cp{font-size:10.5px;font-weight:600;line-height:1.05;text-align:center;max-width:64px}.low .act .grid{grid-template-columns:1fr}.narrow .act{gap:4px}.narrow .act .grid{display:flex}.narrow .ui .col button{width:44px;height:44px}.narrow .cp{display:none}
    .sl{display:flex;flex-direction:column;align-items:center;gap:4px;width:76px;box-sizing:border-box;padding:6px 4px;border-radius:16px;border:1px solid var(--e);background:var(--p)}.sl>span{font-size:11px;font-weight:600;text-align:center;line-height:1.15}.narrow .sl{width:64px;padding:5px 2px}.tr{pointer-events:auto;position:relative;width:54px;height:120px;border-radius:12px;background:repeating-linear-gradient(rgba(234,244,248,.5) 0 1px,transparent 1px 12px) 5px 12px/7px 97px no-repeat,repeating-linear-gradient(rgba(234,244,248,.5) 0 1px,transparent 1px 12px) 42px 12px/7px 97px no-repeat,linear-gradient(#06121B,#06121B) 50% 50%/6px 100px no-repeat,rgba(234,244,248,.09);touch-action:none;cursor:ns-resize}.tr.mid:before{content:"";position:absolute;left:25px;top:12px;width:4px;height:96px;border-radius:2px;background:linear-gradient(#3FC68A 0 48%,#EAF4F8 48% 52%,#F0605A 52%)}.kn{position:absolute;left:4px;right:4px;height:26px;margin-top:-13px;border-radius:7px;background:linear-gradient(#FFFFFF,#C9DCE6);box-shadow:0 2px 6px rgba(0,0,0,.45);box-sizing:border-box;color:#0A1B28;font-size:12px;font-weight:700;line-height:26px;text-align:center;font-variant-numeric:tabular-nums}.kn:empty:after{content:"";position:absolute;left:12px;right:12px;top:9px;height:7px;border:solid #55707F;border-width:1.500px 0}
    .ui .sl button{width:68px;height:44px;gap:4px;font-size:11.5px;background:rgba(234,244,248,.1);border-color:transparent}.sl button svg{flex:none}.narrow .ui .sl button{width:60px;font-size:11px}.narrow .sl button svg{display:none}
    .go{position:absolute;left:0;top:0;display:none;pointer-events:none}.go svg{position:absolute;left:-14px;top:-26px;filter:drop-shadow(0 1px 2px rgba(11,34,51,.6))}.go.l svg,.go.r svg{top:-14px;transform:rotate(90deg)}.go.r svg{transform:rotate(-90deg)}
    .go .bx,.go.see:not(.l):not(.r) .ar{display:none}.go.see:not(.l):not(.r) .bx{display:block}.go.see .bx{left:-20px;top:-20px}
    .map{position:absolute;display:none;border-radius:14px;box-shadow:0 0 0 1px var(--e),0 0 0 5px var(--p)}.full .map{display:block}.full.greet .map{display:none}.night .map{filter:brightness(.5)}.night .dial,.night .rai,.night .tape canvas{filter:brightness(.82)}.night .kn{background:#9DB4C0}.night .hd{background:#B9CDD7}
    .key{position:absolute;display:none;margin:0;padding:7px 11px;border-radius:12px;border:1px solid var(--e);background:var(--p);font-size:12px;line-height:1.5;list-style:none;white-space:nowrap}.aids .key{display:block}.key i{display:inline-block;width:16px;height:4px;border-radius:2px;margin-right:6px;vertical-align:middle}`;
  const skyWords = () => ({ clear: t('Clear'), cloudy: t('Cloudy'), rain: t('Rain'), fog: t('Fog') }), timeWords = () => ({ dawn: t('Dawn'), day: t('Midday'), dusk: t('Dusk'), night: t('Night') });
  function more(on) { const was = G0.moreOn; G0.moreOn = on; G0.menu.style.display = on ? 'grid' : 'none'; G0.btn.more.setAttribute('aria-expanded', String(on)); if (on) G0.menu.querySelector('button').focus(); else if (was) API.focus(); }
  function hello(on) { if (!!G0.greet === on) return; G0.greet = on; G0.box.classList.toggle('greet', on); layout(); }
  // the control that the step of the exercise asks for glows
  const NEED = { berth0: 'tr', sails1: 'sails', sails3: 'tr', trim0: 'tr', trim1: 'tr', gybe0: 'tr', gybe2: 'tr', reef1: 'reef', anchor0: 'tr', anchor1: 'anchor', anchor2: 'tr', anchor3: 'tr', alongside0: 'tr', alongside2: 'lines', stop0: 'tr', stop1: 'tr', stop2: 'tr', round0: 'st', round1: 'st', round2: 'st', bow0: 'bow', bow1: 'bow', bow2: 'tr', spin0: 'bow', spin1: 'tr', spin2: 'tr', arrive0: 'tr', arrive1: 'tr', arrive2: 'tr', watchh: 'hand', watchs: 'st', rotor0: 'tr', rotor2: 'st', rotor3: 'rotor', tack1: 'st', points0: 'st', points1: 'st', points2: 'st' };
  function needs() {
    const X = G0.X, a = G0.S.auto, near = a && Math.abs(turn(G0.S.hdg - a.home)) < 15 * RAD, q0 = !X || X.done || X.fail || G0.demo ? '' : X.id === 'watch' ? 'watch' + (a.cut || !X.i ? '' : X.i === 1 ? (a.on ? (X.m.t < 150 ? 'h' : '') : 's') : X.i === 2 || near ? 'h' : 's') : X.id + X.i, k = q0 === 'rotor1' ? (G0.C.rotor ? 'rotor0' : 'rotor3') : q0, n = NEED[k] || ''; if (G0.needK === k) return; G0.needK = k;
    for (const [q, e] of [['tr', G0.tr], ['st', G0.st], ['bow', G0.bow], ...['sails', 'reef', 'anchor', 'lines', 'hand', 'rotor'].map((q) => [q, G0.btn[q]])]) e.classList.toggle('need', q === n);
    if (k === 'anchor3' || k === 'anchor0' || k === 'sails3') G0.mode = 'engine'; else if (k === 'anchor2') G0.mode = 'chain'; else if (n === 'tr' && /^(trim|gybe)/.test(k)) G0.mode = 'sheets'; buttons(); layout();
  }
  function buttons() { // names and states, after every change and every change of language
    const B = G0.btn; if (!B) return; const C = G0.C, set = (k, label, on, off) => { const b = B[k]; if (b.title !== label) { b.title = label; b.setAttribute('aria-label', label); } if (on != null) b.setAttribute('aria-pressed', String(!!on)); if (off != null) b.setAttribute('aria-disabled', String(!!off)); };
    const W = { light: t('Light'), moderate: t('Moderate'), strong: t('Strong') }; set('list', t('Exercises')); set('view', t('Change the view')); set('aids', t('Show wind and forces'), G0.aids); set('time', t('Time') + ' ×' + (G0.fast ? 4 : 1), G0.fast); set('more', t('Wind, weather and more')); set('left', t('Steer to port')); set('right', t('Steer to starboard')); set('bowL', t('Push the bow to port')); set('bowR', t('Push the bow to starboard')); if (G0.S.ship) G0.mode = 'engine'; { const c = G0.box.classList, nb = !!G0.S.ship && !fleet(G0.S.ship).P.bow, ch = c.contains('ship') !== !!G0.S.ship || c.contains('nobow') !== nb; c.toggle('ship', !!G0.S.ship); c.toggle('nobow', nb); if (ch) setTimeout(layout, 0); } { const tm = B.time.querySelector('.tm'), x = '×' + (G0.fast ? 4 : 1); if (tm.textContent !== x) tm.textContent = x; }
    set('sound', t('Sound'), G0.sound); set('pause', G0.paused ? t('Go on') : t('Pause'), G0.paused); set('again', t('Start again')); set('full', G0.full ? t('Leave full screen') : t('Full screen'), G0.full); set('sails', C.sails ? t('Lower the sails') : t('Hoist the sails'), C.sails); set('reef', t('Take in a reef'), null, C.reef > 1); set('unreef', t('Shake out a reef'), null, C.reef < 1); set('help', t('Sail help'), C.help); set('anchor', C.anchor ? t('Bring up the anchor') : t('Let go the anchor'), C.anchor); set('lines', G0.S.moored ? t('Let go the lines') : t('Make the lines fast'), G0.S.moored); set('show', t('Show me'), G0.demo); set('hand', G0.S.auto && !G0.S.auto.on ? t('Give the steering back to her') : t('Take over the steering'), null, cut()); set('rotor', C.rotor ? t('Stop the rotor') : t('Start the rotor'), C.rotor); const sv = G0.X ? '' : 'none'; if (B.show.style.display !== sv) { B.show.style.display = sv; layout(); }
    for (const [k, head, L, now] of [['ship', t('Vessel'), API.names(), API.which()], ['wind', t('Wind'), W, API.windNow()], ['sky', t('Weather'), skyWords(), G0.sky], ['sun', t('Time of day'), timeWords(), timeNow()], ['start', '', API.names(), API.which()]]) { const g = G0.seg[k]; if (g.cap && g.cap.textContent !== head) { g.cap.textContent = head; g.row.setAttribute('aria-label', head); } for (const id in g.b) { const b = g.b[id], on = String(id === now); if (b.textContent !== L[id]) b.textContent = L[id]; if (b.getAttribute('aria-pressed') !== on) b.setAttribute('aria-pressed', on); } }
    G0.seg.start.row.setAttribute('aria-label', t('Vessel')); { const V = [t('From behind'), t('On board'), t('From above'), t('Under water')][G0.cam], c = { sails: t('Sails'), help: t('Sail help'), reef: t('Reef in'), unreef: t('Reef out'), anchor: t('Anchor'), lines: t('Lines'), hand: G0.S.auto && !G0.S.auto.on ? t('Give back') : t('Take over'), rotor: C.rotor ? t('Rotor off') : t('Rotor on') }; if (G0.viewT.textContent !== V) { G0.viewT.textContent = V; layout(); } for (const k in c) if (G0.caps[k].textContent !== c[k]) G0.caps[k].textContent = c[k]; const b = API.which() === 'tug' ? t('Turn on the spot') : t('Bow thruster'); if (G0.bowT.textContent !== b) G0.bowT.textContent = b; }
    { const say = (e, v) => { if (e.textContent !== v) e.textContent = v; }; for (const k in G0.menuT) say(G0.menuT[k], B[k].title); say(G0.listT, t('Exercises')); say(G0.showT, t('Show me')); say(G0.menuH, t('Wind, weather and more')); say(G0.menuX, t('Close')); [t('Take the wheel'), G0.S.ship ? t('Steer with the two arrows, or drag sideways on the picture. The lever on the right works the engine.') : t('Steer with the two arrows, or drag sideways on the picture. The crew trims the sails until you take over.'), t('Learn step by step'), t('Watch a demonstration'), t('Sail freely')].forEach((v, i) => say(G0.hiT[i], v)); }
    const eng = G0.mode === 'engine', tx = (e, v) => { if (e.textContent !== v) e.textContent = v; }; tx(G0.top, eng ? t('Ahead') : t('Pull in')); tx(G0.low, eng ? t('Astern') : t('Let out')); const what = eng ? t('Engine') : G0.mode === 'chain' ? t('Chain') : t('Sheets'); tx(G0.modeT, what); B.mode.title = t('Change what the slider works'); G0.tr.classList.toggle('mid', eng); G0.tr.setAttribute('aria-label', what); G0.box.classList.toggle('aids', G0.aids && !G0.S.ship); slide();
  }
  const share = () => (G0.mode === 'engine' ? (1 - G0.C.eng) / 2 : G0.mode === 'chain' ? G0.C.chain / CHAIN : G0.sheetTo != null ? G0.sheetTo : G0.S.sm); // 0: top of the slider, 1: foot
  function slide() { const v = share(), top = (12 + v * 96).toFixed(1) + 'px'; { const n = G0.mode === 'engine' ? (G0.C.eng < -0.005 ? '−' : '') + num1(Math.abs(G0.C.eng) * 100, 0) + '%' : ''; if (G0.knob.textContent !== n) G0.knob.textContent = n; } if (G0.knob.style.top !== top) { G0.knob.style.top = top; G0.tr.setAttribute('aria-valuenow', String(Math.round(G0.mode === 'engine' ? G0.C.eng * 100 : (1 - v) * 100))); } }
  function slideTo(v) { mine(); v = clamp(v, 0, 1); if (G0.mode === 'chain') G0.C.chain = Math.max(5, v * CHAIN); else if (G0.mode === 'engine') { const e = 1 - 2 * v; G0.C.eng = Math.abs(e) < 0.12 ? 0 : e; } else { G0.sheetTo = v; if (G0.C.help) { G0.C.help = false; } } slide(); }
  // One place decides where everything goes, from the measured sizes, so nothing covers anything else.
  function layout() {
    const box = G0.box, w = box.clientWidth, h = box.clientHeight; if (!w || !G0.ui || !G0.hi) return; const full = !!G0.full, cl = (k, on) => box.classList.toggle(k, on); cl('narrow', w < 620); cl('tiny', w < 350 || (w < 620 && h < 420)); // tiny: the dial and the speed only
    cl('snug', w >= 620 && w < 930); cl('small', w >= 620 && w < 760); cl('low', h < 450); cl('touch', G0.touch); cl('full', full);
    const U = G0.ui.getBoundingClientRect(), q = (e) => { const b = e.getBoundingClientRect(); return { l: b.left - U.left, r: b.right - U.left, t: b.top - U.top, b: b.bottom - U.top, w: b.width, h: b.height }; }, L = q(G0.tl), R = q(G0.tp), narrow = w < 620, say = G0.say, st = say.style;
    // the compass tape stands between the buttons at the top, or in a row of its own under them; the message comes under it
    const gap = R.l - L.r - 24, T = G0.tapeBox, mid = !narrow && gap > 200, tw = mid ? Math.min(340, gap) : Math.min(340, U.width), show = mid || (!box.classList.contains('tiny') && h >= 450); T.style.display = show ? '' : 'none'; T.style.width = tw + 'px'; T.style.left = (mid ? clamp(U.width / 2 - tw / 2, L.r + 12, R.l - 12 - tw) : (U.width - tw) / 2) + 'px'; T.style.top = (mid ? 0 : Math.max(L.b, R.b) + 6) + 'px'; const y0 = show ? q(T).b : Math.max(L.b, R.b);
    st.width = 'max-content'; st.maxWidth = Math.min(560, U.width) + 'px'; const sw = Math.min(say.offsetWidth + 1, U.width); st.left = (U.width - sw) / 2 + 'px'; st.top = Math.max(y0, narrow ? 0 : Math.max(L.b, R.b)) + 6 + 'px';
    const M = G0.map, I = q(G0.ins), A = q(G0.act); if (!narrow && A.h && q(say).b > A.t - 6 && q(say).r > A.l - 8) { st.maxWidth = A.l - 8 + 'px'; st.left = Math.max(0, A.l - 8 - say.offsetWidth) / 2 + 'px'; } const S2 = q(say); G0.sayB = S2.b; let free = 0;
    let side = false; if (full) { // on the left above the instruments; where that leaves no room on a wide screen, beside the buttons on the right
      const over = (n) => Math.max(L.b, S2.l < n + 14 ? S2.b : 0), fit = (n) => Math.min(n, I.t - over(n) - 20), top = Math.min(300, U.height * 0.42); let size = narrow ? clamp(Math.min(U.width - 120, I.t - S2.b - 20, Math.max(A.t - S2.b - 16, A.l - 8)), 0, 170) : clamp(Math.max(fit(top), fit(Math.min(top, S2.l - 14))), 0, top);
      if (!narrow && size < 90) { size = clamp(Math.min(A.l - I.r - 36 - G0.st.offsetWidth, U.height * 0.42), 0, 280); side = size >= 90; }
      M.style.width = M.style.height = size + 'px'; M.style.visibility = size < 90 ? 'hidden' : ''; M.style.left = (side ? A.l - 12 - size : narrow ? 0 : 5) + 'px'; M.style.top = (side ? U.height - size : I.t - (narrow ? 8 : 13) - size) + 'px'; free = size < 90 ? 0 : size;
    }
    { const s = G0.st.style, r = side ? A.l - 12 - free : A.l, sw = G0.st.offsetWidth, room = r - I.r; up = room < sw + 8; s.left = (up ? 0 : clamp(U.width / 2 - sw / 2, I.r + 6, Math.max(I.r + 6, r - 6 - sw))) + 'px'; s.bottom = (up ? U.height - I.t + 8 : 0) + 'px'; s.visibility = up && I.t - 8 - G0.st.offsetHeight < S2.b ? 'hidden' : ''; if (up && full && !side) { const y = I.t - 16 - G0.st.offsetHeight, z = Math.min(free, y - S2.b - 8); if (z < free) { M.style.width = M.style.height = Math.max(0, z) + 'px'; M.style.visibility = z < 90 ? 'hidden' : ''; free = z < 90 ? 0 : z; } M.style.top = y - Math.max(0, z) + 'px'; } }
    const K = G0.key; if (G0.aids && !(G0.S && G0.S.ship)) { const k = K.offsetHeight, wide = K.offsetWidth; if (narrow) { K.style.left = U.width - wide + 'px'; K.style.top = (A.h ? S2.b + 8 : U.height - k) + 'px'; K.style.visibility = (A.h && S2.b + k + 12 > A.t) || (!A.h && I.r + 8 > U.width - wide) ? 'hidden' : ''; } // no room: the message matters more
      else { const y = Math.max(L.b, S2.l < wide + 8 ? S2.b : 0) + 8, beside = y + k + 8 > I.t; K.style.visibility = ''; K.style.left = (beside ? I.r + 8 : 0) + 'px'; K.style.top = (beside ? U.height - k : I.t - k - 8) + 'px'; if (beside && I.r + 16 + wide > (side ? A.l - 12 - free : A.h ? A.l : U.width)) K.style.visibility = 'hidden'; if (full && free && !side) { K.style.visibility = ''; K.style.left = free + 20 + 'px'; K.style.top = I.t - k - 8 + 'px'; } } if (narrow && full && free && U.width - wide < free + 8) { M.style.top = Math.max(S2.b + k + 16, I.t - 8 - free) + 'px'; } }
  }
  // ---------------- full screen: the real one where there is one, or a layer that fills the window (iPhone)
  const fsEl = () => { const r = G0.box && G0.box.getRootNode(); return (r && r.fullscreenElement) || document.fullscreenElement || document.webkitFullscreenElement || null; };
  function window_(on) { G0.winFull = on; const b = G0.box.style; b.position = on ? 'fixed' : 'absolute'; b.zIndex = on ? '2147483000' : ''; document.documentElement.style.overflow = on ? 'hidden' : ''; if (G0.host) { G0.host.style.overflow = on ? 'visible' : 'hidden'; G0.host.style.zIndex = on ? '2147483000' : ''; } changed(); }
  function changed() { if (fsEl() && G0.winFull) return window_(false); G0.full = !!(G0.winFull || fsEl()); G0.cv.style.touchAction = G0.full ? 'none' : 'pan-y'; layout(); tellPage(); layout(); }
  function fullscreen(on) {
    const b = G0.box; if (!b) return; if (on == null) on = !G0.full; const ask = !/sailnofs/.test(QS) && (b.requestFullscreen || b.webkitRequestFullscreen);
    if (!on) { if (G0.winFull) window_(false); else if (fsEl()) (document.exitFullscreen || document.webkitExitFullscreen).call(document); return; }
    if (!ask) return window_(true); setTimeout(() => { if (!fsEl() && !G0.winFull) window_(true); }, 900); // some built-in browsers never answer
    Promise.resolve(ask.call(b, { navigationUI: 'hide' })).then(() => { if (G0.touch && typeof screen !== 'undefined' && screen.orientation && screen.orientation.lock) screen.orientation.lock('landscape').catch(() => {}); }).catch(() => { if (!G0.winFull) window_(true); });
  }
  // ---------------- sound, made from noise and two oscillators. It starts off.
  function audio() {
    const AC = typeof window !== 'undefined' && (window.AudioContext || window.webkitAudioContext); if (!AC) return null; const ctx = new AC(), gain = (v, to) => { const g = ctx.createGain(); g.gain.value = v; g.connect(to); return g; }, filt = (type, f, q, to) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.connect(to); return b; };
    const len = ctx.sampleRate * 3, buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0); let a = 0, b = 0, c = 0; for (let i = 0; i < len; i++) { const w = Math.random() * 2 - 1; a = 0.997 * a + w * 0.03; b = 0.96 * b + w * 0.1; c = 0.6 * c + w * 0.25; d[i] = (a * 2 + b + c) * 0.4; } for (let i = 0; i < 2000; i++) d[i] = d[i] * (i / 2000) + d[len - 2000 + i] * (1 - i / 2000); // the end runs into the start
    const loop = (at, rate, to) => { const n = ctx.createBufferSource(); n.buffer = buf; n.loop = true; n.loopEnd = 3 - 2000 / ctx.sampleRate; n.playbackRate.value = rate; n.connect(to); n.start(0, at); }, osc = (type, f, to) => { const o = ctx.createOscillator(); o.type = type; o.frequency.value = f; o.connect(to); o.start(); return o; };
    const cmp = ctx.createDynamicsCompressor(); cmp.threshold.value = -14; cmp.connect(ctx.destination); const out = gain(0, cmp), wg = gain(0, out), wl = filt('lowpass', 420, 0.5, wg), wb = filt('bandpass', 700, 3, gain(0.5, wg)), sg = gain(0, out), sb = filt('bandpass', 900, 0.5, sg), fg = gain(0, out), fm = gain(0.5, fg), fb = filt('bandpass', 260, 0.8, fm), eg = gain(0, out), el = filt('lowpass', 240, 0.8, eg);
    loop(0, 1, wl); loop(1.1, 1, wb); loop(0.6, 1.4, sb); loop(1.9, 1.2, fb); const rg = gain(0, out), rh = filt('highpass', 1800, 0.4, rg), cg = gain(0, out), cb = filt('bandpass', 2300, 2.5, cg); loop(0.3, 1.7, rh); loop(2.2, 1.9, cb); osc('square', 7.3, gain(0.5, fm.gain)); const e1 = osc('sawtooth', 30, el), e2 = osc('triangle', 60, el); return { ctx, rg, cg, bell: 3, rat: 0, out, wg, wb, sg, sb, fg, eg, e1, e2, gain, filt, loop, buf, next: 4, gull: 9, bang: 0, hit: 0 };
  }
  function sounds(dt, on) {
    const A = G0.au; if (!A) return; const S = G0.S, now = A.ctx.currentTime, to = (p, v, k) => p.setTargetAtTime(v, now, k); on = on && G0.sound && !G0.paused; to(A.out.gain, on ? 0.9 : 0, 0.08); if (!on) return; const h = hear(S, G0.light, G0.C);
    to(A.wg.gain, h.wind * 0.9, 0.3); to(A.wb.frequency, h.whistle, 0.4); to(A.sg.gain, h.water * 0.5, 0.2); to(A.sb.frequency, 500 + 900 * h.water, 0.3); to(A.fg.gain, h.flap * 1.3, 0.12); to(A.eg.gain, h.eng * 0.28, 0.15); to(A.e1.frequency, h.rpm, 0.2); to(A.e2.frequency, h.rpm * 2, 0.2); to(A.rg.gain, h.rain * 0.55, 0.5);
    A.rat += dt; to(A.cg.gain, h.chain * (A.rat % 0.16 < 0.06 ? 1.1 : 0.25), 0.012); // the links go over the bow roller one by one
    const ping = (type, f0, f1, secs, vol) => { const o = A.ctx.createOscillator(), g = A.gain(0, A.out); o.type = type; o.frequency.setValueAtTime(f0, now); o.frequency.exponentialRampToValueAtTime(f1, now + secs); g.gain.setValueAtTime(0.0001, now); g.gain.exponentialRampToValueAtTime(vol, now + secs * 0.2); g.gain.exponentialRampToValueAtTime(0.0001, now + secs); o.connect(g); o.start(now); o.stop(now + secs + 0.05); };
    if ((A.bell -= dt) < 0) { A.bell = 2.2 + Math.random() * 3; if (h.bell > 0.01) for (const [f, v, d] of [[523, 1, 2.2], [1250, 0.5, 1.2], [1790, 0.25, 0.7]]) { const o = A.ctx.createOscillator(), g = A.gain(0, A.out); o.frequency.value = f; g.gain.setValueAtTime(0.0001, now); g.gain.linearRampToValueAtTime(0.09 * v * h.bell, now + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, now + d); o.connect(g); o.start(now); o.stop(now + d + 0.05); } }
    if ((A.next -= dt) < 0) { A.next = 2 + Math.random() * 5; if (h.creak > 0.12) ping('sawtooth', 95 + Math.random() * 40, 140 + Math.random() * 60, 0.3, 0.025 * h.creak); } // a rope
    if ((A.gull -= dt) < 0) { A.gull = 14 + Math.random() * 25; if (Math.random() < h.gull) for (let i = 0; i < 3; i++) setTimeout(() => { if (G0.sound && G0.run && !G0.paused) { const n = A.ctx.currentTime, o = A.ctx.createOscillator(), g = A.gain(0, A.out); o.type = 'triangle'; o.frequency.setValueAtTime(1250, n); o.frequency.linearRampToValueAtTime(1650, n + 0.08); o.frequency.linearRampToValueAtTime(980, n + 0.34); g.gain.setValueAtTime(0.0001, n); g.gain.linearRampToValueAtTime(0.022, n + 0.07); g.gain.linearRampToValueAtTime(0.0001, n + 0.36); o.connect(g); o.start(n); o.stop(n + 0.4); } }, i * 420); }
    if (S.bang > A.bang + 0.01) ping('sine', 130, 45, 0.35, Math.min(0.6, S.bang * 0.25)); A.bang = S.bang = Math.max(0, S.bang - dt * 2); if (S.hitT > A.hit + 0.5) ping('sine', 90, 35, 0.5, Math.min(0.7, 0.2 + S.hitV * 0.3)); A.hit = S.hitT; // the boom, and a knock
  }
  // two soft notes for a step, three for the whole exercise
  function chime(all) { const A = G0.au; if (!A || !G0.sound) return; (all ? [523, 659, 784] : [523, 659]).forEach((f, i) => { const o = A.ctx.createOscillator(), g = A.gain(0, A.out), n = A.ctx.currentTime + i * 0.13; o.frequency.value = f; g.gain.setValueAtTime(0.0001, n); g.gain.linearRampToValueAtTime(0.1, n + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, n + 0.5); o.connect(g); o.start(n); o.stop(n + 0.55); }); }
  function sound(on) { G0.sound = on == null ? !G0.sound : !!on; if (G0.sound && !G0.au) G0.au = audio(); if (!G0.au) G0.sound = false; else if (G0.sound) G0.au.ctx.resume(); else G0.au.ctx.suspend(); tellPage(); }
  function frame(now) {
    if (!G0.host || !G0.cv.isConnected || document.hidden || G0.off) { G0.run = false; if (G0.au) G0.au.ctx.suspend(); return; }
    const raw = Math.max(0, (now - G0.t0) / 1000), dt = Math.min(0.1, raw); G0.t0 = now; const c0 = performance.now();
    pad(); const dts = dt * (G0.fast ? 4 : 1); if (!G0.paused) { controls(dts); advance(G0.S, G0.C, dts); if (G0.X && exLook(G0.X, G0.S, G0.C, dts)) { if (G0.X.done) { if (!G0.X.shown && !G0.demo) G0.did[G0.X.id] = true; G0.fast = false; } else if (G0.X.E.rush && G0.X.i === 1 && !G0.demo) G0.fast = false; chime(G0.X.done); tellPage(); } if (G0.X && G0.X.fail && !G0.X.told) { G0.X.told = true; G0.fast = false; tellPage(); } gearing(); } sounds(dt, true);
    draw(G0.paused ? 0 : dt); if (now - G0.hudT > 120 || !G0.hudT) { readout(G0.hudT ? (now - G0.hudT) / 1000 : 0); G0.hudT = now; }
    if (!(now - G0.penT < 30)) { G0.penT = now; if (!cut()) { dial(); tape(); helm(); if (G0.full && ++G0.mapN % 6 === 0) chart(); } } // the instruments 30 times a second, the map 5 times
    if (raw < 0.25) { const A = G0.A; A.ft = A.ft ? A.ft + (raw - A.ft) * 0.05 : raw; autoQ(A, raw); } G0.cpu += (performance.now() - c0 - G0.cpu) * 0.05;
    if (G0.dbg && ++G0.n % 20 === 0) G0.dbg.textContent = (G0.A.ft * 1000).toFixed(1) + ' ms a frame, ' + G0.cpu.toFixed(1) + ' ms in the script · ' + G0.cv.width + '×' + G0.cv.height + ' · WebGL ' + (G0.R && G0.R.two ? 2 : 1) + ' · ' + (G0.S.u / KT).toFixed(1) + ' kt';
    requestAnimationFrame(frame);
  }
  // what the anchor and the lines allow right now decides which buttons are shown
  function gearing() {
    const S = G0.S, C = G0.C, a = !!(S.an || C.anchor), k = S.ship ? (S.auto ? 16 : 0) + (S.rotor != null ? 32 : 0) : (a ? 1 : !S.moored && Math.hypot(S.u, S.v) < 1.2 && S.up < 0.5 && !atPontoon(S) ? 2 : 0) + (S.moored ? 4 : S.land && atPontoon(S) ? 8 : 0); if (k === G0.gearNow) return; G0.gearNow = k;
    if (!a && G0.mode === 'chain') G0.mode = C.sails ? 'sheets' : 'engine'; G0.btn.anchor.style.display = k & 3 ? '' : 'none'; G0.btn.lines.style.display = k & 12 ? '' : 'none'; G0.btn.hand.style.display = k & 16 ? '' : 'none'; G0.btn.rotor.style.display = k & 32 ? '' : 'none'; tellPage(); layout();
  }
  function go() { if (!G0.run && G0.host && !document.hidden && !G0.off) { G0.run = true; G0.t0 = performance.now(); if (G0.au && G0.sound) G0.au.ctx.resume(); requestAnimationFrame(frame); } }
  const KEYS = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'in', KeyW: 'in', ArrowDown: 'out', KeyS: 'out', ShiftLeft: 'ahead', ShiftRight: 'ahead', KeyN: 'astern', Digit1: 'bowL', Digit2: 'bowR' };
  const after = (L, v) => L[(L.indexOf(v) + 1) % L.length];
  const ONCE = { KeyC: () => API.camera(), KeyP: () => API.pause(), Escape: () => (G0.moreOn ? more(false) : G0.listOn ? showList(false) : G0.winFull ? fullscreen(false) : G0.full ? 0 : API.pause()), KeyF: () => fullscreen(), KeyE: () => showList(!G0.listOn), KeyV: () => API.aids(), KeyX: () => API.fast(), KeyO: () => sound(), Backspace: () => API.start(), KeyH: () => API.sails(), KeyR: () => API.reef(1), KeyT: () => API.reef(-1), KeyL: () => API.help(), KeyK: () => API.anchor(), KeyJ: () => API.daytime(after(TIME_IDS, timeNow())), KeyU: () => API.weather(after(SKY_IDS, G0.sky)), KeyM: () => API.lines(), KeyQ: () => API.hand(), KeyB: () => API.rotor(), KeyG: () => API.show(), Digit0: () => API.engine(0), Numpad0: () => API.engine(0) };
  function onKey(e, down) {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const k = KEYS[e.code]; if (down && (k || ONCE[e.code])) hello(false);
    if (k) { if (down) G0.sheetTo = null; G0.keys[k] = down; if (!down && (k === 'ahead' || k === 'astern' || (G0.S.ship && (k === 'in' || k === 'out')))) tellPage(); } else if (ONCE[e.code]) { if (down && !e.repeat) ONCE[e.code](); } else return;
    e.preventDefault(); e.stopPropagation();
  }
  // The game's own canvas is made once and kept for the whole visit, so only one WebGL context is ever used.
  function build() {
    const box = G0.box = document.createElement('div'), cv = G0.cv = document.createElement('canvas'); box.style.cssText = 'position:absolute;inset:0';
    cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.style.cssText = 'display:block;width:100%;height:100%;touch-action:pan-y;outline-offset:-4px;cursor:ew-resize'; box.appendChild(cv);
    if (/saildebug/.test(QS)) { G0.dbg = document.createElement('div'); G0.dbg.style.cssText = 'position:absolute;left:10px;bottom:10px;padding:4px 8px;border-radius:6px;background:rgba(11,34,51,.7);color:#FFFDF8;font:12px/1.4 ui-monospace,monospace;pointer-events:none'; box.appendChild(G0.dbg); }
    const el = (tag, cls, to, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; if (to) to.appendChild(e); return e; }, css = el('style', '', box); css.textContent = CSS;
    const ui = G0.ui = el('div', 'ui', box), B = {}, btn = (k, to, fn) => { const b = B[k] = el('button', '', to, PIC[k]); b.type = 'button'; b.addEventListener('click', () => { fn(); if (!G0.touch && !G0.listOn && !G0.moreOn) API.focus(); }); return b; };
    // On the picture only what is used all the time; everything else is in a panel, each with its name
    G0.tl = el('div', 'tl', ui); btn('list', G0.tl, () => { more(false); showList(!G0.listOn); }); G0.listT = el('span', 'tt', B.list); btn('view', G0.tl, () => API.camera()); G0.viewT = el('span', 'tt', B.view); btn('show', G0.tl, () => API.show()); G0.showT = el('span', 'tt', B.show);
    G0.tp = el('div', 'tp', ui); btn('more', G0.tp, () => { showList(false); more(!G0.moreOn); }); btn('pause', G0.tp, () => API.pause()); btn('full', G0.tp, () => fullscreen());
    G0.menu = el('div', 'list menu', ui); G0.menu.setAttribute('role', 'group'); G0.menuH = el('b', '', G0.menu); G0.seg = {};
    // every choice in sight: a row of buttons for each setting, the chosen one filled
    const segment = (k, to, ids, fn, cap) => { const row = el('div', 'row', to), g = G0.seg[k] = { row, cap: cap ? el('span', 'cap', row) : null, b: {} }, sg = el('div', 'sg', row); row.setAttribute('role', 'group'); for (const id of ids) { const b = g.b[id] = el('button', '', sg); b.type = 'button'; b.addEventListener('click', () => fn(id)); } };
    segment('ship', G0.menu, ['yacht', ...SHIP_IDS], (id) => API.vessel(id), true); segment('wind', G0.menu, Object.keys(WINDS), (id) => API.wind(id), true); segment('sky', G0.menu, SKY_IDS, (id) => API.weather(id), true); segment('sun', G0.menu, TIME_IDS, (id) => API.daytime(id), true);
    const cyc = { aids: () => API.aids(), time: () => API.fast(), sound: () => sound(), again: () => { more(false); API.start(); } };
    G0.menuT = {}; const two2 = el('div', 'tg', G0.menu); for (const k in cyc) { const b = B[k] = el('button', '', two2, PIC[k]); b.type = 'button'; b.addEventListener('click', cyc[k]); G0.menuT[k] = el('span', '', b); if (k === 'aids') b.classList.add('y'); } G0.menuX = el('button', 'x2', G0.menu); G0.menuX.type = 'button'; G0.menuX.addEventListener('click', () => more(false));
    // two buttons to steer with, held down as long as she should turn; the bar between them shows where the rudder stands
    const hold = (k, to, html) => { const b = B[k] = el('button', '', to, html), on = (v) => { G0.keys[k] = v; b.classList.toggle('held', v); }; b.type = 'button'; b.addEventListener('pointerdown', (e) => { b.setPointerCapture(e.pointerId); hello(false); on(true); }); for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) b.addEventListener(ev, () => on(false)); b.addEventListener('contextmenu', (e) => e.preventDefault()); b.addEventListener('click', (e) => { if (!e.detail) { on(true); setTimeout(() => on(false), 500); } }); return b; };
    G0.st = el('div', 'st', ui); for (const [k, d] of [['left', 'M15 5l-7 7 7 7'], ['right', 'M9 5l7 7-7 7']]) { hold(k, G0.st, svg('<path d="' + d + '"/>')); if (k === 'left') { G0.rai = el('canvas', 'rai', G0.st); G0.rai.setAttribute('aria-hidden', 'true'); } }
    // the first thing a visitor sees: what this is, how to steer, and three ways to begin
    G0.hi = el('div', 'hi', ui); G0.hiT = [el('b', '', G0.hi), el('p', '', G0.hi)]; segment('start', G0.hi, ['yacht', ...SHIP_IDS], (id) => { G0.hi.style.animation = 'none'; API.vessel(id); hello(true); }); { const r = el('div', 'bt', G0.hi), ex = (a) => ({ coaster: 'stop', tug: 'spin', tanker: 'arrive' }[API.which()] || a); for (const fn of [() => API.exercise(ex(EX[0].id)), () => API.exercise(ex('tack'), true), () => {}]) { const b = el('button', '', r); b.type = 'button'; b.addEventListener('click', () => { hello(false); fn(); API.focus(); }); G0.hiT.push(b); } }
    G0.say = el('div', 'say', ui); { const live = el('div', '', G0.say); live.setAttribute('role', 'status'); G0.sayHead = el('b', '', live); G0.sayText = el('span', 'tx', live); G0.sayWarn = el('div', 'w', live); G0.sayFar = el('span', 'f', G0.say); G0.sayPg = el('div', 'pg', G0.say); G0.sayPg.setAttribute('aria-hidden', 'true'); for (const e of [G0.sayHead, G0.sayWarn, G0.sayFar]) e.style.display = 'none'; const bt = G0.sayBtns = el('div', 'bt', G0.say), two = (fn) => { const b = el('button', '', bt); b.type = 'button'; b.addEventListener('click', () => { fn(); if (!G0.listOn) API.focus(); }); return b; }; G0.btnNext = two(() => { if (again()) return API.exercise(G0.X.id); const i = EX.findIndex((e) => G0.X && e.id === G0.X.id) + 1; if (EX[i]) API.exercise(EX[i].id); else showList(true); }); G0.btnFree = two(() => API.exercise(null)); } G0.list = el('div', 'list', ui); G0.list.setAttribute('role', 'group'); G0.key = el('ul', 'key', ui, '<li><i style="background:#F08A24"></i><span></span></li><li><i style="background:#7BC950"></i><span></span></li><li><i style="background:#4FB3E8"></i><span></span></li><li><i style="background:#FFFDF8"></i><span></span></li>');
    G0.ins = el('div', 'ins', ui); G0.dial = el('canvas', 'dial', G0.ins); G0.dial.setAttribute('role', 'img'); const dl = el('dl', 'vals', G0.ins); G0.val = {}; G0.heads = {}; { const b = el('div', 'big', dl); G0.val.speed = el('span', 'v', b); G0.val.kmh = el('span', 'k', b); } for (const k of ['depth', 'heel', 'tw', 'aw', 'main', 'genoa']) { const c = el('div', 'tile', dl); G0.heads[k] = el('dt', '', c); G0.val[k] = el('dd', 'v', c); if (k === 'genoa') c.classList.add('y'); }
    G0.tapeBox = el('div', 'tape', ui); G0.tape = el('canvas', '', G0.tapeBox); G0.tape.setAttribute('aria-hidden', 'true'); { const c = el('div', 'hd', G0.tapeBox); G0.heads.head = el('span', 'sr', c); G0.val.head = el('span', '', c); }
    G0.go = el('div', 'go', G0.box); G0.go.setAttribute('aria-hidden', 'true'); G0.go.innerHTML = '<svg class="bx" viewBox="-20 -20 40 40" width="40" height="40"><path d="M-16 -8V-16H-8M8 -16H16V-8M16 8V16H8M-8 16H-16V8" fill="none" stroke="#F6A54C" stroke-width="3"/></svg><svg class="ar" viewBox="-14 -14 28 28" width="28" height="28"><path d="M-10 -7L0 9L10 -7Z" fill="#F08A24" stroke="#FFFDF8" stroke-width="2.500" stroke-linejoin="round"/></svg>'; G0.box.insertBefore(G0.go, ui);
    G0.map = el('canvas', 'map', ui); G0.map.setAttribute('role', 'img'); G0.act = el('div', 'act', ui); const c0 = el('div', 'col', G0.act); btn('lines', c0, () => API.lines()); btn('anchor', c0, () => API.anchor()); btn('hand', c0, () => API.hand()); btn('rotor', c0, () => API.rotor()); for (const k of ['lines', 'anchor', 'hand', 'rotor']) B[k].style.display = 'none'; const c1 = el('div', 'col', G0.act); c1.classList.add('grid'); G0.bow = el('div', 'bow sh', G0.act); G0.bowT = el('span', '', G0.bow); { const r = el('div', '', G0.bow); for (const k of ['bowL', 'bowR']) hold(k, r, PIC[k]); } btn('help', c1, () => API.help()); btn('unreef', c1, () => API.reef(-1)); btn('reef', c1, () => API.reef(1)); btn('sails', c1, () => API.sails()); G0.caps = {}; for (const k of ['lines', 'anchor', 'hand', 'rotor', 'help', 'unreef', 'reef', 'sails']) G0.caps[k] = el('span', 'cp', B[k]); for (const k of ['help', 'unreef', 'reef']) B[k].classList.add('x'); for (const k of ['help', 'unreef', 'reef', 'sails']) B[k].classList.add('y');
    const sl = el('div', 'sl', G0.act); G0.top = el('span', '', sl); const tr = G0.tr = el('div', 'tr', sl); G0.knob = el('div', 'kn', tr); G0.low = el('span', '', sl); B.mode = el('button', 'y', sl); G0.modeT = el('span', '', B.mode); B.mode.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.400" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8h15l-4-4M20 16H5l4 4"/></svg>'); B.mode.type = 'button'; B.mode.addEventListener('click', () => { G0.mode = G0.mode !== 'engine' ? 'engine' : chaining() ? 'chain' : 'sheets'; buttons(); });
    tr.tabIndex = 0; tr.setAttribute('role', 'slider'); tr.setAttribute('aria-orientation', 'vertical'); tr.setAttribute('aria-valuemin', '-100'); tr.setAttribute('aria-valuemax', '100'); const drag = (e) => { const b = tr.getBoundingClientRect(); slideTo((e.clientY - b.top - 12) / (b.height - 24)); }; let held = false;
    tr.addEventListener('pointerdown', (e) => { held = true; tr.setPointerCapture(e.pointerId); drag(e); e.preventDefault(); }); tr.addEventListener('pointermove', (e) => { if (held) drag(e); }); for (const ev of ['pointerup', 'pointercancel']) tr.addEventListener(ev, () => { if (held) { held = false; tellPage(); } });
    tr.addEventListener('keydown', (e) => { const d = { ArrowUp: -0.1, ArrowDown: 0.1 }[e.key]; if (d) { slideTo(share() + d * (G0.mode === 'engine' ? 1.3 : 1)); tellPage(); e.preventDefault(); e.stopPropagation(); } }); ui.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (G0.moreOn) { more(false); e.preventDefault(); e.stopPropagation(); } else if (G0.listOn) { showList(false); e.preventDefault(); e.stopPropagation(); } else onKey(e, true); } });
    G0.btn = B; if (typeof ResizeObserver !== 'undefined') new ResizeObserver(() => layout()).observe(box); for (const ev of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(ev, changed);
    const first = !G0.X; if (first) API.start('bay'); G0.R = setup(cv); if (first && G0.R) hello(true);   // a link can choose an exercise before the first build
    if (!G0.R) { const p = document.createElement('p'); p.textContent = t('The 3D picture cannot be shown: this browser or device has no WebGL.'); p.style.cssText = 'position:absolute;inset:0;display:flex;align-items:center;justify-content:center;margin:0;padding:24px;text-align:center'; box.appendChild(p); cv.style.display = ui.style.display = 'none'; }
    cv.addEventListener('webglcontextlost', (e) => e.preventDefault()); cv.addEventListener('webglcontextrestored', () => { G0.R = setup(cv); });
    cv.addEventListener('keydown', (e) => onKey(e, true)); cv.addEventListener('keyup', (e) => onKey(e, false)); cv.addEventListener('blur', () => { G0.keys = {}; G0.drag = null; });
    const F = new Map(), turn = (x) => { if (G0.look2 != null) G0.yaw = (G0.yaw || 0) - (x - G0.look2) / 160; G0.look2 = x; };
    cv.addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch' && !G0.touch) { G0.touch = true; layout(); } more(false); hello(false); cv.focus({ preventScroll: true }); cv.setPointerCapture(e.pointerId); F.set(e.pointerId, e.clientX); if (e.button === 2 || F.size > 1) { G0.drag = null; G0.look2 = null; G0.looks = e.pointerId; } else G0.drag = { id: e.pointerId, x: e.clientX, v: 0 }; });
    cv.addEventListener('pointermove', (e) => { if (!F.has(e.pointerId)) return; F.set(e.pointerId, e.clientX); if (G0.looks === e.pointerId) turn(e.clientX); else if (G0.drag && G0.drag.id === e.pointerId) G0.drag.v = clamp((e.clientX - G0.drag.x) / 110, -1, 1); });
    for (const ev of ['pointerup', 'pointercancel']) cv.addEventListener(ev, (e) => { F.delete(e.pointerId); if (G0.looks === e.pointerId) G0.looks = null; if (G0.drag && G0.drag.id === e.pointerId) G0.drag = null; });
    cv.addEventListener('contextmenu', (e) => e.preventDefault()); cv.addEventListener('wheel', (e) => { if (!G0.full) return; e.preventDefault(); G0.zoom = clamp((G0.zoom || 1) * Math.exp(e.deltaY * 0.0012), 0.45, 1.8); }, { passive: false });
    document.addEventListener('visibilitychange', () => { if (document.hidden && G0.au) G0.au.ctx.suspend(); go(); }); // no frames come while the page is hidden
    if (typeof IntersectionObserver !== 'undefined') new IntersectionObserver((es) => { G0.off = !es[es.length - 1].isIntersecting; go(); }).observe(cv);
  }
  const camBack = () => { if (G0.camWas != null) { G0.cam = G0.camWas; G0.camWas = null; } }; // after watching from shore, the view the player had before
  const API = {
    sim: { FLEET, SHIP_IDS, fleet, shipMesh, rotorMesh, shipMoving, shipHull, apart, meet, selfSail, hand, cutLink, LINK, ROTOR, rotorForce, SB, SP, shipR, shipB, shipForces, thrusts, touching, ground, inland, shelter, HB, BUOYS, WALLS, MOORED, PONTOONS, BERTH, ISLE, SHOAL, LIGHTHOUSE, SPAN, begin, WAVES, NV, SEAS, SEA_IDS, mkSea, phase, height, under, fadeFrom, B, STEP, newState, step, advance, forces, apparent, windAt, gustAt, sailCoef, EX, PILOT, scope, lines, atPontoon, vessel, craftMesh, crewMesh, lightOf, blend, pack, TIMES, SKIES, TIME_IDS, SKY_IDS, rainMesh, DROPS, blocked, inView, gear, GEAR, lamps, LAMPS, shown, beat, CHAIN, exBegin, exLook, bestTrim, telling, trimHint, hear, aids, AIDS, reefed, sailPoint, moving, MOVE, wakeMesh, worldMesh, buoyMesh, WAKE, RIG, NF, limM, limJ, areas, GZ, CREW, P, between, axes, place, deckY, halfB, CK, KT }, grid, boatMesh, autoQ, RUNGS, WVS, // for tests
    // After each render of the page. The page's renderer reuses elements by their place and strips attributes it did not write,
    // which would wipe a canvas. So the page only holds an element of its own kind, <sail-view>, and the canvas lives in that
    // element's shadow root, where the renderer never looks.
    sync() {
      if (!has) return; const host = document.querySelector('sail-view'); if (!host) { if (G0.winFull) window_(false); if (G0.au) G0.au.ctx.suspend(); G0.host = null; G0.keys = {}; return; }
      if (!G0.box) build(); if (host !== G0.host) { (host.shadowRoot || host.attachShadow({ mode: 'open' })).appendChild(G0.box); G0.host = host; G0.eye = null; }
      const ship = !!G0.S && G0.S.ship, L = ship ? { coaster: t('A 3D picture of a coaster on the sea. Click it, then steer with the arrow keys.'), tug: t('A 3D picture of a harbour tug on the sea. Click it, then steer with the arrow keys.'), tanker: t('A 3D picture of a tanker on the sea. Click it, then steer with the arrow keys.') }[API.which()] : t('A 3D picture of a sailing yacht on the sea. Click it, then steer with the arrow keys.'); if (L !== G0.label) { G0.label = L; G0.MSG = says(); G0.EXW = exWords; G0.list.setAttribute('aria-label', t('Exercises')); if (G0.listOn) showList(false); G0.cv.setAttribute('aria-label', L); }
      const H = ship ? { head: t('Heading'), depth: t('Water depth'), heel: API.which() === 'tug' ? t('Propellers') : t('Rudder'), tw: t('Rate of turn'), aw: t('Engine'), main: API.which() === 'tug' ? t('Turn on the spot') : t('Bow thruster'), genoa: '' } : { head: t('Heading'), depth: t('Water depth'), heel: t('Heel'), tw: '▲ ' + t('True wind'), aw: '△ ' + t('Wind on board'), main: t('Mainsail'), genoa: t('Genoa') }; for (const k in H) if (G0.heads[k].textContent !== H[k]) G0.heads[k].textContent = H[k]; G0.HINTS = HINTS();
      [t('Sail force'), t('Forward part'), t('Keel force'), t('Wind')].forEach((x, i) => { G0.key.querySelectorAll('span')[i].textContent = x; }); G0.dial.setAttribute('aria-label', ship ? (API.which() === 'tug' ? t('The tug from above, with her bow up, the way her two propellers point, their push to the side and how fast she turns. The full arrow is the true wind.') : t('The ship from above, with her bow up, her rudder, the push of the bow thruster and how fast she turns. The full arrow is the true wind.')) : t('Wind dial: the boat in the middle with her bow up. The full arrow is the true wind, the open arrow the wind on board. No boat can sail in the shaded part.')); G0.map.setAttribute('aria-label', t('Map of the bay, north up')); buttons(); layout(); if (!G0.run && G0.R) { draw(0); readout(0); dial(); tape(); helm(); } go();
    },
    focus() { if (G0.cv) G0.cv.focus({ preventScroll: true }); },
    camera() { G0.cam = (G0.cam + 1) % VIEWS.length; G0.eye = null; G0.yaw = 0; G0.zoom = 1; tellPage(); }, view: () => VIEWS[G0.cam],
    aids(on) { G0.aids = on == null ? !G0.aids : !!on; tellPage(); layout(); }, fast(on) { G0.fast = on == null ? !G0.fast : !!on; tellPage(); }, sound, fullscreen, now: () => ({ aids: G0.aids, fast: G0.fast, sound: G0.sound, full: !!G0.full }),
    pause(on) { G0.paused = on == null ? !G0.paused : !!on; tellPage(); }, isPaused: () => G0.paused,
    // the wind, and after a while the sea that goes with it
    wind(id) { if (!WINDS[id] || !G0.S) return; mine(); G0.wind = id; G0.S.windTo = { v: WINDS[id][0] * KT, gust: WINDS[id][1] }; G0.S.sea.id = WINDS[id][2]; G0.S.seaTo = SEAS[WINDS[id][2]]; tellPage(); }, windNow: () => G0.wind || 'moderate',
    // the time of day and the weather; choosing a time in the night exercise changes that too
    daytime(id) { if (!TIMES[id]) return; G0.time = id; if (G0.S) G0.S.night = 0; tellPage(); }, timeNow, weather(id) { if (!SKIES[id]) return; G0.sky = id; if (id === 'fog' && G0.S) note('fog', 7); else if (G0.tip && G0.tip[0] === 'fog') { G0.tip = null; G0.msgT = 0; } tellPage(); }, weatherNow: () => G0.sky,
    help(on) { if (G0.S.ship) return; mine(); G0.C.help = on == null ? !G0.C.help : !!on; tellPage(); }, sheet(d) { if (G0.S.ship) return; mine(); G0.sheetTo = null; G0.pulse = d * 0.4; }, sails() { if (G0.S.ship) return; mine(); G0.C.sails = !G0.C.sails; tellPage(); },
    reef(d) { if (G0.S.ship) return; mine(); G0.C.reef = clamp(G0.C.reef + d, 0, 2); tellPage(); }, engine(v) { mine(); G0.C.eng = clamp(v, -1, 1); tellPage(); }, crew: () => G0.C, isShip: () => !!(G0.S && G0.S.ship), which: () => (G0.S && G0.S.ship ? fleet(G0.S.ship).id : 'yacht'), names: () => ({ yacht: t('Yacht'), coaster: t('Coaster'), tug: t('Harbour tug'), tanker: t('Tanker') }), hasBow: () => !!(G0.S && G0.S.ship && fleet(G0.S.ship).P.bow), thrust(d) { mine(); const k = d < 0 ? 'bowL' : 'bowR'; G0.keys[k] = true; setTimeout(() => { G0.keys[k] = false; }, 4000); }, // four seconds of push
    // take the steering from her, or give it back; start or stop the rotor; put a rotor on the coaster or take it off
    hand() { const a = G0.S.auto; if (!a) return; mine(); if (a.cut) return; hand(G0.S, G0.C, a.on); G0.keys = {}; note(a.on ? 'autoG' : 'mine', 3); tellPage(); }, hands: () => (G0.S && G0.S.auto ? (G0.S.auto.cut ? 'cut' : G0.S.auto.on ? 'self' : 'you') : ''), rotor() { if (G0.S.rotor == null) return; mine(); G0.C.rotor = !G0.C.rotor; tellPage(); }, rig(on) { const S = G0.S; if (!S.ship || fleet(S.ship).id !== 'coaster') return; if (G0.X) API.exercise(null); G0.rig = on == null ? S.rotor == null : !!on; S.rotor = G0.rig ? 0 : null; S.turned = 0; G0.C.rotor = false; tellPage(); }, rigged: () => !!G0.S && G0.S.rotor != null,
    vessel(kind) { const id = SHIP_IDS.includes(kind) ? kind : ''; G0.kind = id; G0.where = id ? 'sea' : 'bay'; G0.X = null; G0.mode = id ? 'engine' : 'sheets'; API.start(G0.where); },
    anchor() { if (G0.S.ship) return; mine(); const S = G0.S, C = G0.C; if (C.anchor) { C.anchor = false; C.chain = 0; } else if (S.moored || Math.hypot(S.u, S.v) > 1.2) note('fast', 4); else { C.anchor = true; C.chain = Math.max(C.chain, Math.ceil(Math.max(1, S.depth) + 5)); if (!C.sails) G0.mode = 'chain'; } tellPage(); },
    lines() { if (G0.S.ship) return; mine(); const was = G0.S.moored; if (!lines(G0.S, G0.C)) note('noline', 4); else if (was) G0.C.eng = 0; tellPage(); }, show() { if (G0.X) API.exercise(G0.X.id, !G0.demo); }, demo: () => !!G0.demo, skyWords, timeWords, hasPad: () => !!G0.pad, gear: () => ({ anchor: G0.C.anchor, moored: !!(G0.S && G0.S.moored) }),
    // start again, in the bay or at the pontoon; wind, sea and view stay as they are
    // an exercise, or null to sail on freely from where she is
    exercise(id, demo) { if (G0.btn) hello(false); const b = id && exBegin(id); G0.demo = !!(b && demo); if (b) G0.jump = true; G0.tip = null; G0.gearNow = -1; if (!b) { G0.X = null; if (G0.S) { G0.S.auto = null; G0.rig = G0.S.rotor != null; } if (G0.box) { G0.msg = ''; } tellPage(); return; } [G0.S, G0.C, G0.X] = b; if (G0.X.E.clear && G0.sky === 'fog') G0.sky = 'clear'; if (G0.X.E.view != null) { if (G0.camWas == null) G0.camWas = G0.cam; G0.cam = G0.X.E.view; } else camBack(); G0.X.shown = G0.demo; G0.wind = G0.X.E.kt > 15 ? 'strong' : G0.X.E.kt > 9 ? 'moderate' : 'light'; G0.kind = G0.S.ship ? fleet(G0.S.ship).id : ''; G0.where = G0.S.ship ? 'sea' : id === 'berth' ? 'berth' : 'bay'; G0.fast = !!G0.X.E.rush || G0.demo && !!G0.X.E.slow; // a long demonstration runs at ×4, and so does a first step in which one only watches
       G0.paused = false; G0.track = []; G0.trail = []; G0.sheetTo = null; G0.pulse = 0; G0.mode = G0.S.ship || ['berth', 'sails', 'anchor', 'alongside', 'night'].includes(id) ? 'engine' : 'sheets'; G0.eye = null; G0.msg = ''; tellPage(); },
    exNow: () => G0.X, exIds: () => EX.map((e) => e.id), exWords: (X) => exWords(X), exDone: (id) => !!G0.did[id], exLesson: (id) => (EX.find((e) => e.id === id) || {}).lesson,
    start(where) { if (G0.btn) hello(false); if (!where && G0.X) return API.exercise(G0.X.id); G0.X = null; G0.demo = false; G0.jump = true; G0.tip = null; G0.gearNow = -1; const S = G0.S; where = G0.where = where || G0.where; G0.fast = false; G0.track = []; G0.sheetTo = null; [G0.S, G0.C] = begin(where, 'moderate', S && { ...S.wind }, G0.kind); camBack(); if (G0.rig && G0.kind === 'coaster') { G0.S.rotor = 0; G0.S.turned = 0; } if (where === 'anchor') G0.mode = 'chain'; else if (G0.mode === 'chain') G0.mode = 'sheets'; if (S) { G0.S.sea = S.sea; G0.S.seaTo = S.seaTo; G0.S.windTo = S.windTo; } G0.eye = null; G0.trail = []; G0.msg = ''; tellPage(); },
    onChange(fn) { G0.onChange = fn; },
    get raw() { return G0; },
    // what the dive borrows (dive.js)
    kit: { add, sub, mul, dot, cross, norm, clamp, sstep, TAU, RAD, KT, G, turn, rgb, persp, look, mm, skin, tube, quad, autoQ, LEVELS, svg, PIC, pen, num1, FACE, STILL, COARSE, has, QS, CSS },
    // For tests. bench: milliseconds to draw one frame, waiting for the graphics card, so it also works in a hidden window.
    bench(n, w, h, lvl, real) { // real: the whole scene as it is now, with the land, instead of open water
      const R = G0.R, { gl } = R, cv = G0.cv; cv.width = w; cv.height = h; const S = real ? G0.S : newState(mkSea(G0.S.sea.id, G0.S.sea.from)), px = new Uint8Array(4), one = () => { if (!real) advance(S, G0.C, 1 / 60); const V = between(S); if (real) V.trail = G0.trail; V.light = pack(G0.light || lightOf('day', 'clear'), V.t); paint(R, V, camera(V, axes(V), 1 / 60), w, h, LEVELS[lvl].seg); };
      for (let i = 0; i < 5; i++) one(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t0 = performance.now(); for (let i = 0; i < n; i++) one(); const js = performance.now() - t0; gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); G0.js = js / n; return (performance.now() - t0) / n;
    },
    // dry: for a pose of the boat and an eye (in the boat's axes), how many pixels of the inside of the cockpit are seen
    // without a sea, with the sea, and with the sea but no lid.
    dry(V, eye) {
      const R = G0.R, { gl } = R, w = 400, h = 300, cv = G0.cv, A = axes(V), px = new Uint8Array(w * h * 4), cam = { eye: place(A, eye), at: place(A, [-4.4, 0.8, 0]), up: Math.abs(eye[0] + 4.4) + Math.abs(eye[2]) < 1 ? A.f : [0, 1, 0], fov: 0.9 }; cv.width = w; cv.height = h;
      const count = (m) => { paint(R, V, cam, w, h, 240, m); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); let n = 0; for (let i = 0; i < px.length; i += 4) if (px[i] < 40 && px[i + 1] > 215 && px[i + 2] > 215) n++; return n; };
      return { free: count('nosea'), lid: count('mark'), nolid: count('nolid') };
    },
  };
  return API;
})(typeof t === 'function' ? t : (x) => x);
