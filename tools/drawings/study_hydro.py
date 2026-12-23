"""The hydrostatics lab under the lesson 'The hull under water', read by study.py: the hull formula, its sums, the curves,
the GZ curve at constant displacement, and five worked examples. The hull formula is repeated in lesson_hydro.py for the drawings.
The numbers are checked by tools/tests/hydro.test.mjs.
"""

HYD_CODE = r"""
// ---------------- the hydrostatics lab: a ship-shaped hull given by one formula; everything is found by adding up slices (Simpson's rule)
const HY = { L: 180, B: 32, D: 18, T0: 3, T1: 13, N: 60 };
// half-breadth [m] at s = 0 (aft end) .. 1 (fore end) and height z [m] above the keel
function hyY(s, z) {
  const k = Math.sin(Math.PI / 2 * Math.min(z / 15, 1)), bilge = z >= 2 ? 1 : (14 + Math.sqrt(4 - (2 - z) * (2 - z))) / 16;
  const e = 0.25 - 0.05 * k, r = 0.42 - 0.17 * k; let f = 1;
  if (s > 1 - e) f = 1 - Math.pow((s - 1 + e) / e, 1.9 + 0.7 * k);
  else if (s < r) { const t = Math.max(0, Math.min(1, (z - 5) / 12)), tr = 0.85 * t * t * (3 - 2 * t); f = 1 - (1 - tr) * Math.pow((r - s) / r, 1.9 + 0.7 * k); }
  return HY.B / 2 * bilge * Math.max(0, f);
}
// Simpson's rule over an even number of equal steps h
function hySimp(y, h) { let s = 0; for (let i = 0; i < y.length; i++) s += y[i] * (i === 0 || i === y.length - 1 ? 1 : i % 2 ? 4 : 2); return s * h / 3; }
const HYC = {};
function hyAt(T) {
  const key = 'h' + T.toFixed(2); if (HYC[key]) return HYC[key];
  const { L, N } = HY, dx = L / N, M = 40, A = [], Mz = [], Y = [], X = [];
  for (let i = 0; i <= N; i++) { const s = i / N, ys = [], yz = [];
    for (let j = 0; j <= M; j++) { const z = T * j / M, y = hyY(s, z); ys.push(y); yz.push(y * z); }
    A.push(2 * hySimp(ys, T / M)); Mz.push(2 * hySimp(yz, T / M)); Y.push(ys[M]); X.push(i * dx - L / 2); }
  const V = hySimp(A, dx), Aw = 2 * hySimp(Y, dx), KB = hySimp(Mz, dx) / V, LCB = hySimp(A.map((a, i) => a * X[i]), dx) / V, LCF = 2 * hySimp(Y.map((y, i) => y * X[i]), dx) / Aw;
  const IT = 2 / 3 * hySimp(Y.map((y) => y * y * y), dx), IL = 2 * hySimp(Y.map((y, i) => y * X[i] * X[i]), dx) - Aw * LCF * LCF;
  return (HYC[key] = { T, V, Aw, KB, LCB, LCF, IT, IL, BM: IT / V, KM: KB + IT / V, BML: IL / V, A, Y });
}
// KN, the righting lever measured from the keel, every 3 degrees up to 60, at the displacement of draught T (deck closed, no change of trim)
function hyKN(T) {
  const key = 'k' + T.toFixed(2); if (HYC[key]) return HYC[key];
  const n = 30, dx = HY.L / n, V = hyAt(T).V, secs = HYC.secs || (HYC.secs = Array.from({ length: n + 1 }, (_, i) => { const R = [], zs = [0, 0.25, 0.6, 1.1, 2, 4, 6, 8, 10, 12, 14, 16, 18];
    zs.forEach((z) => R.push([hyY(i / n, z), z])); return R.concat(R.slice().reverse().map(([y, z]) => [-y, z])); }));
  const out = [0];
  for (let deg = 3; deg <= 60; deg += 3) { const ph = deg * Math.PI / 180, sn = Math.sin(ph), cs = Math.cos(ph);
    const cut = (c) => { const a = [], my = [], mz = [];
      for (const P of secs) { let ar = 0, sy = 0, sz = 0, fx = 0, fy = 0, px = 0, py = 0, has = false;
        const add = (x, y) => { if (!has) { fx = px = x; fy = py = y; has = true; return; } const q = px * y - x * py; ar += q; sy += (px + x) * q; sz += (py + y) * q; px = x; py = y; };
        for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], da = c + sn * p[0] - cs * p[1], db = c + sn * q[0] - cs * q[1];
          if (da >= 0) add(p[0], p[1]); if ((da >= 0) !== (db >= 0)) { const k = da / (da - db); add(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k); } }
        if (has) add(fx, fy); a.push(ar / 2); my.push(sy / 6); mz.push(sz / 6); }
      return [hySimp(a, dx), hySimp(my, dx), hySimp(mz, dx)]; };
    let lo = -16 * sn, hi = 18 * cs + 16 * sn, c = T * cs, r = null;
    for (let k = 0; k < 18; k++) { r = cut(c); if (Math.abs(r[0] - V) < V * 1e-5) break; if (r[0] < V) lo = c; else hi = c; const aw = hyAt(T).Aw / cs, nx = c + (V - r[0]) / aw; c = nx > lo && nx < hi ? nx : (lo + hi) / 2; }
    out.push(cs * r[1] / r[0] + sn * r[2] / r[0]); }
  return (HYC[key] = out);
}
function hydroLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'hydro') return { on: false };
  const v = s.hyd, h = hyAt(v.T), rho = 1.025, disp = h.V * rho, loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => { const y = +x.toFixed(d); return (y === 0 ? 0 : y).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d }); };
  const set = (o) => comp.setState((p) => ({ hyd: Object.assign({}, p.hyd, o) })), f1 = (x) => x.toFixed(1);
  const btn = 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid #D6CFBF;background:#FFFDF8;color:#0B2233;';
  const tpc = (q) => q.Aw * rho / 100, mctc = (q) => rho * q.IL / (100 * HY.L), GM = h.KM - v.KG;
  // the body plan: the after sections on the left, the forward ones on the right; 8.4 px a metre, keel at y 214
  const bx = (y) => 160 + y * 8.4, by = (z) => 214 - z * 8.4, zs = Array.from({ length: 37 }, (_, i) => i / 2);
  const sec = (st, side) => zs.map((z) => f1(bx(side * hyY(st, z))) + ',' + f1(by(z))).join(' ');
  const secs = [0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5].map((st) => ({ p: sec(st, -1) })).concat([0.5, 0.8, 0.85, 0.9, 0.94, 0.97].map((st) => ({ p: sec(st, 1) })));
  const outline = sec(0.5, -1) + ' ' + sec(0.5, 1).split(' ').reverse().join(' '), high = h.KM > 23, wy = by(v.T);
  const my = high ? 12 : by(h.KM), gy = by(v.KG), byy = by(h.KB);
  const body = { secs, outline, wy: f1(wy), wh: f1(230 - wy), my: f1(my), gy: f1(gy), by: f1(byy), m: high ? 'M ↑' : 'M', aft: t('Stern half'), fore: t('Bow half'),
    label: tf('The hull from the ends, floating at {t} m, with B, G and M on the centreline', { t: nf(v.T, 1) }) };
  // the waterplane: 1.6 px a metre, midships at x 160
  const wx = (x) => 160 + x * 1.6, up = h.Y.map((y, i) => f1(wx(i * HY.L / HY.N - HY.L / 2)) + ',' + f1(38 - y * 1.6)), dn = h.Y.map((y, i) => f1(wx(i * HY.L / HY.N - HY.L / 2)) + ',' + f1(38 + y * 1.6)).reverse();
  const wp = { pts: up.concat(dn).join(' '), f: f1(wx(h.LCF)), b: f1(wx(h.LCB)), aft: t('Stern'), fore: t('Bow'), mid: t('midships'), label: t('The waterplane from above, with F and B') };
  // the curves: draught upwards, each value on a scale of its own
  const X = (k) => 34 + k * 392, Y = (T) => 330 - (T - HY.T0) / (HY.T1 - HY.T0) * 300;
  const V = [['LCB', '#7A4E9E', (q) => q.LCB, -1, 30], ['KB', '#1F6FB2', (q) => q.KB, 0, 28], ['BM', '#A8761A', (q) => q.BM, -3.6, 28], ['KM', '#B3261E', (q) => q.KM, 0, 28], ['Δ', '#0B2233', (q) => q.V * rho, 0, 100000], ['TPC', '#C2571A', tpc, 25, 62], ['MCTC', '#4B7358', mctc, 150, 745]];
  const Ts = Array.from({ length: 21 }, (_, i) => HY.T0 + i / 2);
  const curves = V.map(([n, c, g, a, b]) => { const p = Ts.map((T) => [X((g(hyAt(T)) - a) / (b - a)), Y(T)]); return { n, c, p: p.map((q) => f1(q[0]) + ',' + f1(q[1])).join(' '), tx: f1(p[20][0]), x: f1(X((g(h) - a) / (b - a))) }; });
  const chart = { curves, y: f1(Y(v.T)), ty: f1(Y(v.T) + 5), now: nf(v.T, 1) + ' m', ticks: [3, 5, 7, 9, 11, 13].map((T) => ({ y: f1(Y(T)), ty: f1(Y(T) + 4), l: nf(T, 0) })),
    axis: t('Draught (m)'), label: t('Hydrostatic curves: the values across, against the draught upwards') };
  // beside a box of the same length, breadth and draught
  const box = { D: HY.L * HY.B * v.T * rho, tpc: HY.L * HY.B * rho / 100, KB: v.T / 2, BM: HY.B * HY.B / 12 / v.T, m: rho * HY.B * HY.L * HY.L / 1200 }, at = (x) => (Math.abs(x) < 0.005 ? t('at midships') : x > 0 ? tf('{x} m forward', { x: nf(x, 2) }) : tf('{x} m aft', { x: nf(-x, 2) }));
  const col = (n) => !n ? 'display:none' : 'display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px;background:' + ((V.find((q) => q[0] === n) || [])[1]);
  const rows = [['Δ', t('Displacement'), nf(disp, 0) + ' t', nf(box.D, 0) + ' t'], ['TPC', t('TPC, tonnes per centimetre'), nf(tpc(h), 1) + ' t', nf(box.tpc, 1) + ' t'], ['MCTC', t('MCTC, moment to change trim 1 cm'), nf(mctc(h), 0) + ' t·m', nf(box.m, 0) + ' t·m'],
    ['KB', t('KB, centre of buoyancy above the keel'), nf(h.KB, 2) + ' m', nf(box.KB, 2) + ' m'], ['BM', t('BM, metacentre above B'), nf(h.BM, 2) + ' m', nf(box.BM, 2) + ' m'], ['KM', t('KM, metacentre above the keel'), nf(h.KM, 2) + ' m', nf(box.KB + box.BM, 2) + ' m'],
    ['LCB', t('LCB, position of B along the ship'), at(h.LCB), at(0)], ['', t('LCF, position of F along the ship'), at(h.LCF), at(0)], ['', t('Block coefficient C_B'), nf(h.V / (HY.L * HY.B * v.T), 3), nf(1, 3)]].map(([n, k, a, b]) => ({ k, a, b, dot: col(n) }));
  const w = { V: nf(h.V, 0), I: nf(h.IT, 0), BM: nf(h.BM, 2), A: nf(h.Aw, 0), tpc: nf(tpc(h), 1), rho: nf(rho, 3) };
  const der = [t('Heel the ship by a small angle φ. At every metre of her length, a triangle of hull with base y and height y·φ goes into the water on the low side. Its area is ½·y²·φ. The same triangle comes out on the high side.'),
    t('The centre of a triangle lies two thirds of the way out, so the buoyancy moves from ⅔·y on one side to ⅔·y on the other: a distance of 4⁄3·y.'),
    t('Area times distance is ⅔·y³·φ for each metre. Added up along the ship, ⅔·y³ is the second moment of area I_T of the waterplane, so the total is I_T·φ.'),
    t('Moving a part moves the centre of the whole, in proportion: BB₁ = I_T·φ / ∇. M lies where the line up from B₁ crosses the centreline, so BB₁ = BM·φ. Divide by φ: BM = I_T / ∇.'),
    tf('For this hull now: BM = {I} m⁴ ÷ {V} m³ = {BM} m.', w)];
  // GZ = KN - KG sin(heel), every 3 degrees; the top of the curve through the three highest points
  const kn = hyKN(v.T), gz = kn.map((k, i) => k - v.KG * Math.sin(i * Math.PI / 60)); let mi = 0; gz.forEach((g, i) => { if (g > gz[mi]) mi = i; });
  let mA = mi * 3, mG = gz[mi]; if (mi > 0 && mi < 20) { const a = gz[mi - 1], b = gz[mi], c = gz[mi + 1], q = (a - c) / (2 * (a - 2 * b + c)); mA = (mi + q) * 3; mG = b - (a - c) * q / 4; }
  const gmax = Math.max(1, ...gz), gmin = Math.min(0, ...gz), stp = gmax - gmin <= 2.5 ? 0.5 : gmax - gmin <= 6 ? 1 : 2, lo = Math.floor(gmin / stp + 1e-9) * stp, hi = Math.ceil(gmax / stp - 1e-9) * stp;
  const GX = (d) => 40 + d / 60 * 260, GY = (g) => 170 - (g - lo) / (hi - lo) * 150, yt = []; for (let k = 0; k <= Math.round((hi - lo) / stp); k++) { const g = lo + k * stp; yt.push({ y: f1(GY(g)), ty: f1(GY(g) + 4), l: nf(g, stp < 1 ? 1 : 0) }); }
  const e = GM > 0 ? Math.min(57.3, hi * 57.3 / GM) : GM < 0 ? Math.min(57.3, lo * 57.3 / GM) : 57.3, some = mi > 0 && mG > 0.005, deck = Math.atan2(HY.D - v.T, HY.B / 2) * 180 / Math.PI, okA = some && mA >= 25;
  const gzc = { pts: gz.map((g, i) => f1(GX(i * 3)) + ',' + f1(GY(g))).join(' '), yt, zero: f1(GY(0)), gm: 'M40 ' + f1(GY(0)) + ' L' + f1(GX(e)) + ' ' + f1(GY(GM * e / 57.3)), some,
    x: f1(GX(mA)), y: f1(GY(mG)), l: nf(mA, 1) + '°', xt: [0, 10, 20, 30, 40, 50, 60].map((d) => ({ x: f1(GX(d)), l: d })), label: t('Curve of righting levers (GZ) from 0° to 60° of heel'), axisX: t('Heel angle (°)'), axisY: t('GZ (m)'), gmL: t('slope of GM') };
  const notes = [];
  if (GM <= 0) notes.push(t('G is above M: she cannot stay upright. She leans over until the curve crosses zero, or capsizes if it never does.'));
  if (some) notes.push(tf('The deck edge at midships goes under at about {d}°. From there the waterplane narrows, so the curve flattens and then falls.', { d: nf(deck, 0) }));
  if (some && !okA) notes.push(t('The largest GZ comes before 25°, so she fails this rule of the IS Code. Lower G to put that right.'));
  if (h.KM > 18) notes.push(t('At a light draught the underwater volume is small and the waterplane still wide, so BM and KM are very large.'));
  if (v.T > 9.5) notes.push(t('Deeper in the water the wide stern goes under. That adds waterplane aft, so F moves towards the stern.'));
  return { on: true, h: t('Try it: read the hydrostatic curves'),
    intro: t('Change the draught and watch what the hull under water does to every value. The curves are worked out from the shape of the hull, slice by slice, in the way of a ship\'s own hydrostatic tables.'),
    presetsLabel: t('Start from:'), presets: [[t('Light, 4 m'), 4], [t('Half loaded, 8 m'), 8], [t('Loaded, 12 m'), 12]].map(([label, T]) => ({ label, style: btn, pick: () => set({ T }) })),
    T: { label: t('Draught'), value: v.T, show: nf(v.T, 1) + ' m', on: (ev) => set({ T: +ev.target.value }) }, body, wp, chart,
    scaleNote: t('Each curve has its own scale; the table gives the values at the dashed line.'), thVal: t('Value'), thHull: t('This hull'), thBox: t('A box'), rows, tableLabel: tf('Values at a draught of {t} m, beside a box of the same length, breadth and draught', { t: nf(v.T, 1) }),
    derH: t('Where BM = I_T / ∇ comes from'), der: der.map((x) => ({ x })),
    gzH: t('The GZ curve and the angle of maximum GZ'), gzP: t('For large angles M moves, so GM alone no longer tells how stable the ship is. The lab heels the whole hull at the same displacement and measures the lever. Choose the height of G and find where the curve is highest.'),
    KG: { label: t('KG, centre of gravity above the keel'), value: v.KG, show: nf(v.KG, 1) + ' m', on: (ev) => set({ KG: +ev.target.value }) }, gzc,
    res: [[t('GM, metacentric height'), nf(GM, 2) + ' m'], [t('Largest GZ'), some ? nf(mG, 2) + ' m' : '–'], [t('Angle of the largest GZ'), some ? nf(mA, 1) + '°' : '–']].map(([k, x]) => ({ k, v: x })),
    crit: { mark: okA ? '✓' : '✗', ml: okA ? t('meets it') : t('fails'), style: 'font-weight:800;color:' + (okA ? '#2E7D4F' : '#B3261E'), x: t('IS Code: the largest GZ should come at 25° or more') },
    notes: notes.map((x) => ({ x })),
    model: t('The hull is 180 m long, 32 m wide and 18 m deep, drawn by a formula: no real ship has exactly this shape. The water is sea water of 1.025 t/m³. In the GZ curve the deck is closed, there are no hatches or deckhouse, and the trim does not change as she heels. MCTC uses BM lengthwise in place of GM, as is usual.') };
}
"""

HYD_EX = r"""
function exHydro(id) {
  if (id !== 'hydro') return [];
  const rd = (x, d) => +(+x).toFixed(d);
  return [
    // Simpson's rule on a waterplane
    (R, f) => { const h = R(20, 10, 30, 1), m = R(11, 8, 15, 0.5), a = rd(m * R(0.3, 0.1, 0.4, 0.05), 1), b = rd(m * R(0.9, 0.8, 0.95, 0.05), 1), d = rd(m * R(0.8, 0.7, 0.9, 0.05), 1);
      const S = rd(a + 4 * b + 2 * m + 4 * d, 1), A = rd(2 * h / 3 * S, 0), v = { h: f(h, 0), a: f(a, 1), b: f(b, 1), m: f(m, 1), d: f(d, 1), S: f(S, 1), A: f(A, 0) };
      return { q: tf('The half-breadths of a waterplane, from stern to bow, are {a}, {b}, {m}, {d} and 0 m, spaced {h} m apart. Use Simpson\'s first rule to find the waterplane area.', v),
        steps: [t('Simpson\'s multipliers for five half-breadths are 1, 4, 2, 4, 1.'), tf('Sum: 1 × {a} + 4 × {b} + 2 × {m} + 4 × {d} + 1 × 0 = {S} m.', v), tf('Both sides: area = 2 × {h}/3 × {S} = {A} m².', v)], ans: A, dec: 0, unit: 'm²' }; },
    // KM from the second moment of area
    (R, f) => { const I = R(396000, 150000, 500000, 2000), V = rd(I / R(8.2, 5, 12, 0.1) / 100, 0) * 100, KB = R(5.2, 2.5, 7, 0.1), BM = rd(I / V, 2), KM = rd(KB + BM, 2);
      const v = { I: f(I, 0), V: f(V, 0), KB: f(KB, 1), BM: f(BM, 2), KM: f(KM, 2) };
      return { q: tf('At her present draught a ship has an underwater volume of {V} m³ and a KB of {KB} m. The second moment of area of her waterplane about the centreline is {I} m⁴. Find her KM.', v),
        steps: [tf('BM = I_T ÷ ∇ = {I} ÷ {V} = {BM} m.', v), tf('KM = KB + BM = {KB} + {BM} = {KM} m.', v)], ans: KM, dec: 2, unit: 'm' }; },
    // reading between two lines of the hydrostatic table (the lab's hull)
    (R, f) => { const a = R(8, 4, 12, 0.5), b = rd(a + 0.5, 1), T = rd(a + R(0.2, 0.1, 0.4, 0.1), 1), Da = rd(hyAt(a).V * 1.025, 0), Db = rd(hyAt(b).V * 1.025, 0), k = rd((T - a) / 0.5, 1), D = rd(Da + k * (Db - Da), 0);
      const v = { a: f(a, 1), b: f(b, 1), T: f(T, 1), Da: f(Da, 0), Db: f(Db, 0), k: f(k, 1), h: f(0.5, 1), t: f(T - a, 1), d: f(Db - Da, 0), D: f(D, 0) };
      return { q: tf('A hydrostatic table gives a displacement of {Da} t at a draught of {a} m, and {Db} t at {b} m. The ship floats at {T} m. Find her displacement.', v),
        steps: [tf('The draught lies {t} ÷ {h} = {k} of the way between the two lines.', v), tf('The displacement grows by {Db} − {Da} = {d} t between them.', v), tf('Displacement = {Da} + {k} × {d} = {D} t.', v)], ans: D, dec: 0, unit: 't', tol: 5 }; },
    // the angle of the largest GZ, from KN values of the lab's hull
    (R, f) => { const T = R(10, 6, 12.5, 0.5), kn = hyKN(T), A = [15, 30, 45, 60], K = A.map((d) => rd(kn[d / 3], 2)); let KG = R(10.5, 8.5, 11.5, 0.1), g, s2;
      for (let i = 0; i < 9; i++) { g = A.map((d, j) => rd(K[j] - KG * Math.sin(d * Math.PI / 180), 2)); s2 = g.slice().sort((x, y) => y - x); if (s2[0] - s2[1] > 0.02) break; KG = rd(KG + 0.1, 1); }
      const m = A[g.indexOf(s2[0])], v = { KG: f(KG, 1), k1: f(K[0], 2), k2: f(K[1], 2), k3: f(K[2], 2), k4: f(K[3], 2), g1: f(g[0], 2), g2: f(g[1], 2), g3: f(g[2], 2), g4: f(g[3], 2), m };
      return { q: tf('For her displacement a ship\'s cross curves give KN = {k1} m at 15°, {k2} m at 30°, {k3} m at 45° and {k4} m at 60°. Her KG is {KG} m. At which of these angles is GZ largest?', v),
        steps: [t('GZ = KN − KG × sin φ, worked out at each angle.'), tf('GZ is {g1} m at 15°, {g2} m at 30°, {g3} m at 45° and {g4} m at 60°.', v), tf('The largest is at {m}°. The IS Code asks for 25° or more. To find the exact top, draw the curve.', v)], ans: m, dec: 0, unit: '°', tol: 0.5 }; },
    // block coefficient to displacement
    (R, f) => { const L = R(180, 90, 300, 5), B = rd(L / R(5.6, 5.4, 6.8, 0.2), 0), T = R(10, 5, 14, 0.5), c = R(0.82, 0.6, 0.86, 0.01), V = rd(L * B * T * c, 0), D = rd(V * 1.025, 0);
      const v = { L: f(L, 0), B: f(B, 0), T: f(T, 1), c: f(c, 2), V: f(V, 0), D: f(D, 0), r: f(1.025, 3) };
      return { q: tf('A ship is {L} m long and {B} m wide and floats at {T} m in sea water ({r} t/m³). Her block coefficient is {c}. Find her displacement.', v),
        steps: [tf('Underwater volume: ∇ = C_B × L × B × T = {c} × {L} × {B} × {T} = {V} m³.', v), tf('Displacement: {V} × {r} = {D} t.', v)], ans: D, dec: 0, unit: 't' }; }
  ];
}
"""

HYD_EX_COUNT = 5

HYD_TPL = """<!--SRC:hyd--><sc-if value="{{hyd.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{hyd.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{hyd.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{hyd.intro}}</p>
</div>
@PREP@<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center">
<span style="font-size: 13px; color: #4A5A66">{{hyd.presetsLabel}}</span>
<sc-for list="{{hyd.presets}}" as="pr" hint-placeholder-count="3">
<button onClick="{{pr.pick}}" style="{{pr.style}}">{{pr.label}}</button>
</sc-for>
</div>
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{hyd.T.label}}</span><strong>{{hyd.T.show}}</strong></span>
<input type="range" min="3" max="13" step="0.1" value="{{hyd.T.value}}" onChange="{{hyd.T.on}}" style="width: 100%; height: 28px; accent-color: #B8441A">
</label>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 280px; display: flex; flex-direction: column; gap: 10px; min-width: 0">
<svg viewBox="0 0 320 230" role="img" aria-label="{{hyd.body.label}}" style="display: block; width: 100%; height: auto; background: #EEF3F5; border-radius: 10px">
<polygon points="{{hyd.body.outline}}" fill="#FFFDF8" stroke="#0B2233" stroke-width="1.3"></polygon>
<rect x="0" y="{{hyd.body.wy}}" width="320" height="{{hyd.body.wh}}" fill="#8FB9CE" fill-opacity=".55"></rect>
<sc-for list="{{hyd.body.secs}}" as="sc" hint-placeholder-count="13">
<polyline points="{{sc.p}}" fill="none" stroke="#0B2233" stroke-width="1.3"></polyline>
</sc-for>
<path d="M160 6 L160 222" stroke="#0B2233" stroke-width="1" stroke-dasharray="10 4 2 4"></path>
<path d="M0 {{hyd.body.wy}} L320 {{hyd.body.wy}}" stroke="#1F6FB2" stroke-width="2"></path>
<g font-size="14" font-weight="800" stroke="#FFFDF8" stroke-width="3" paint-order="stroke">
<text x="170" y="{{hyd.body.my}}" dy="5" fill="#B3261E">{{hyd.body.m}}</text><text x="170" y="{{hyd.body.by}}" dy="5" fill="#1F6FB2">B</text><text x="150" y="{{hyd.body.gy}}" dy="5" text-anchor="end" fill="#0B2233">G</text></g>
<circle cx="160" cy="{{hyd.body.my}}" r="5" fill="#B3261E" stroke="#FFFFFF" stroke-width="1.5"></circle><circle cx="160" cy="{{hyd.body.by}}" r="5" fill="#1F6FB2" stroke="#FFFFFF" stroke-width="1.5"></circle><circle cx="160" cy="{{hyd.body.gy}}" r="5" fill="#0B2233" stroke="#FFFFFF" stroke-width="1.5"></circle>
<text x="8" y="18" font-size="12" fill="#33444F">{{hyd.body.aft}}</text><text x="312" y="18" text-anchor="end" font-size="12" fill="#33444F">{{hyd.body.fore}}</text>
</svg>
<svg viewBox="0 0 320 94" role="img" aria-label="{{hyd.wp.label}}" style="display: block; width: 100%; height: auto">
<polygon points="{{hyd.wp.pts}}" fill="#C8DBE4" stroke="#1F6FB2" stroke-width="1.6"></polygon>
<path d="M6 38 L314 38" stroke="#0B2233" stroke-width="1" stroke-dasharray="10 4 2 4"></path><path d="M160 6 L160 70" stroke="#6B7B86" stroke-width="1"></path>
<circle cx="{{hyd.wp.b}}" cy="38" r="4.5" fill="#1F6FB2" stroke="#FFFFFF" stroke-width="1.2"></circle><text x="{{hyd.wp.b}}" y="28" text-anchor="middle" font-size="13" font-weight="800" fill="#1F6FB2">B</text>
<circle cx="{{hyd.wp.f}}" cy="38" r="4.5" fill="#B8441A" stroke="#FFFFFF" stroke-width="1.2"></circle><text x="{{hyd.wp.f}}" y="56" text-anchor="middle" font-size="13" font-weight="800" fill="#B8441A">F</text>
<text x="8" y="88" font-size="12" fill="#33444F">← {{hyd.wp.aft}}</text><text x="160" y="88" text-anchor="middle" font-size="12" fill="#33444F">{{hyd.wp.mid}}</text><text x="312" y="88" text-anchor="end" font-size="12" fill="#33444F">{{hyd.wp.fore}} →</text>
</svg>
</div>
<div style="flex: 2 1 380px; min-width: 0; display: flex; flex-direction: column; gap: 6px">
<svg viewBox="0 0 484 350" role="img" aria-label="{{hyd.chart.label}}" style="display: block; width: 100%; height: auto">
<rect x="34" y="30" width="392" height="300" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<sc-for list="{{hyd.chart.ticks}}" as="tk" hint-placeholder-count="6">
<path d="M34 {{tk.y}} L426 {{tk.y}}" stroke="#ECE6D8"></path><text x="28" y="{{tk.ty}}" text-anchor="end" font-size="15" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<sc-for list="{{hyd.chart.curves}}" as="cu" hint-placeholder-count="7">
<polyline points="{{cu.p}}" fill="none" stroke="{{cu.c}}" stroke-width="2.6"></polyline><text x="{{cu.tx}}" y="24" text-anchor="middle" font-size="16" font-weight="800" fill="{{cu.c}}">{{cu.n}}</text>
</sc-for>
<path d="M34 {{hyd.chart.y}} L426 {{hyd.chart.y}}" stroke="#1F6FB2" stroke-width="1.8" stroke-dasharray="7 5"></path>
<text x="431" y="{{hyd.chart.ty}}" font-size="15" font-weight="800" fill="#1F6FB2" stroke="#FFFFFF" stroke-width="3" paint-order="stroke">{{hyd.chart.now}}</text>
<sc-for list="{{hyd.chart.curves}}" as="cu" hint-placeholder-count="7">
<circle cx="{{cu.x}}" cy="{{hyd.chart.y}}" r="5" fill="{{cu.c}}" stroke="#FFFFFF" stroke-width="1.6"></circle>
</sc-for>
<text x="34" y="347" font-size="14" fill="#4A5A66">↑ {{hyd.chart.axis}}</text>
</svg>
<p style="margin: 0; font-size: 13px; color: #4A5A66">{{hyd.scaleNote}}</p>
</div>
</div>
<div role="table" aria-label="{{hyd.tableLabel}}" style="font-size: 14px">
<p style="margin: 0 0 4px; font-size: 13px; color: #4A5A66">{{hyd.tableLabel}}</p>
<div role="row" style="display: flex; flex-wrap: wrap; gap: 2px 12px; padding: 7px 0; font-weight: 700"><span role="columnheader" style="flex: 1 1 230px">{{hyd.thVal}}</span><span role="columnheader" style="flex: 1 1 130px; text-align: right">{{hyd.thHull}}</span><span role="columnheader" style="flex: 0 0 100px; text-align: right; color: #4A5A66">{{hyd.thBox}}</span></div>
<sc-for list="{{hyd.rows}}" as="rw" hint-placeholder-count="9">
<div role="row" style="display: flex; flex-wrap: wrap; gap: 2px 12px; padding: 7px 0; border-top: 1px solid #ECE6D8"><span role="cell" style="flex: 1 1 230px; color: #33444F"><span style="{{rw.dot}}"></span>{{rw.k}}</span><strong role="cell" style="flex: 1 1 130px; text-align: right">{{rw.a}}</strong><span role="cell" style="flex: 0 0 100px; text-align: right; color: #4A5A66">{{rw.b}}</span></div>
</sc-for>
</div>
<div style="background: #F3F0E8; border-radius: 10px; padding: 14px 18px; display: flex; flex-direction: column; gap: 8px">
<h3 style="margin: 0; font-size: 17px; color: #0B2233">{{hyd.derH}}</h3>
<ol style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; color: #33444F; font-size: 15px; line-height: 1.5; max-width: 760px">
<sc-for list="{{hyd.der}}" as="de" hint-placeholder-count="5">
<li>{{de.x}}</li>
</sc-for>
</ol>
</div>
<div style="display: flex; flex-direction: column; gap: 6px; border-top: 1px solid #ECE6D8; padding-top: 14px">
<h3 style="margin: 0; font-size: 18px; color: #0B2233">{{hyd.gzH}}</h3>
<p style="margin: 0; color: #33444F; max-width: 760px">{{hyd.gzP}}</p>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 280px; min-width: 0; display: flex; flex-direction: column; gap: 10px">
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{hyd.KG.label}}</span><strong style="white-space: nowrap">{{hyd.KG.show}}</strong></span>
<input type="range" min="6" max="16" step="0.1" value="{{hyd.KG.value}}" onChange="{{hyd.KG.on}}" style="width: 100%; height: 28px; accent-color: #0B2233">
</label>
<dl style="margin: 0; display: flex; flex-direction: column">
<sc-for list="{{hyd.res}}" as="rs" hint-placeholder-count="3">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><dt style="color: #4A5A66">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700">{{rs.v}}</dd></div>
</sc-for>
</dl>
<p style="margin: 0; font-size: 14px" aria-live="polite"><span style="{{hyd.crit.style}}" aria-label="{{hyd.crit.ml}}">{{hyd.crit.mark}}</span> {{hyd.crit.x}}</p>
</div>
<svg viewBox="0 0 320 200" role="img" aria-label="{{hyd.gzc.label}}" style="flex: 1 1 320px; min-width: 0; max-width: 520px; display: block; width: 100%; height: auto">
<rect x="40" y="20" width="260" height="150" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<sc-for list="{{hyd.gzc.yt}}" as="tk" hint-placeholder-count="4">
<path d="M40 {{tk.y}} L300 {{tk.y}}" stroke="#ECE6D8"></path><text x="34" y="{{tk.ty}}" text-anchor="end" font-size="10" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<path d="M40 {{hyd.gzc.zero}} L300 {{hyd.gzc.zero}}" stroke="#8C979D"></path>
<sc-for list="{{hyd.gzc.xt}}" as="tk" hint-placeholder-count="7">
<text x="{{tk.x}}" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<text x="170" y="198" text-anchor="middle" font-size="10" font-weight="700" fill="#0B2233">{{hyd.gzc.axisX}}</text><text x="42" y="14" font-size="10" font-weight="700" fill="#0B2233">{{hyd.gzc.axisY}}</text>
<text x="300" y="14" text-anchor="end" font-size="10" fill="#1F6FB2">- - {{hyd.gzc.gmL}}</text>
<path d="{{hyd.gzc.gm}}" stroke="#1F6FB2" stroke-width="1.5" stroke-dasharray="5 4"></path>
<polyline points="{{hyd.gzc.pts}}" fill="none" stroke="#B8441A" stroke-width="2.5"></polyline>
<sc-if value="{{hyd.gzc.some}}" hint-placeholder-val="{{ true }}">
<g><path d="M{{hyd.gzc.x}} {{hyd.gzc.y}} L{{hyd.gzc.x}} 170" stroke="#0B2233" stroke-width="1.2" stroke-dasharray="4 3"></path><circle cx="{{hyd.gzc.x}}" cy="{{hyd.gzc.y}}" r="4.5" fill="#0B2233" stroke="#FFFFFF" stroke-width="1.5"></circle><text x="{{hyd.gzc.x}}" y="164" dx="5" font-size="12" font-weight="800" fill="#0B2233">{{hyd.gzc.l}}</text></g>
</sc-if>
</svg>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<sc-for list="{{hyd.notes}}" as="nt" hint-placeholder-count="2">
<p style="margin: 0; font-size: 14px; color: #33444F">• {{nt.x}}</p>
</sc-for>
<p style="margin: 4px 0 0; font-size: 12px; color: #4A5A66">{{hyd.model}}</p>
</div>
</section>
</sc-if><!--end SRC:hyd-->"""
