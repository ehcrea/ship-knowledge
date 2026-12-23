  // ---------------- more whole ships, in metres: x forward from the stern, y to port, z up. Installed inside H3D by hull3d.py.
  const clamp = (a) => Math.max(0, Math.min(1, a)), soft = (a) => { a = clamp(a); return a * a * (3 - 2 * a); };
  // the start of a ship: k makes small ships as large in the scene as big ones, X0 is the point the model turns about
  function yard(X0, k, EX) {
    const W = (x, y, z) => [y * k, z * k, (x - X0) * k], exOf = (o) => { const d = EX[o.n] || [0, 0, 0]; return [d[1] * k, d[2] * k, d[0] * k]; }, { polys, add } = builder(exOf);
    const A = (pts, o) => add(pts.map((p) => W(p[0], p[1], p[2])), o, o.ref ? W(o.ref[0], o.ref[1], o.ref[2]) : null);
    // cut: which plates peel level lv takes away, by the middle of the plate in ship axes. ANCH: where the numbers stand
    const done = (ANCH, rest) => {
      const anch = {}, tag = {}, open = {}; for (const n in ANCH) anch[n] = [W(...ANCH[n]), exOf({ n: +n })];
      for (const q of polys) if (!q.tag) open[q.n0] = 1; else tag[q.n0] = Math.min(tag[q.n0] || 99, q.tag);
      for (const n in tag) if (open[n]) delete tag[n];
      return Object.assign({ polys, anch, tag, sp: 0.25 }, rest);
    };
    const cut = (lv, f) => { for (const q of polys) if (q.cut && !q.tag && f(q.c[2] / k + X0, q.c[0] / k, q.c[1] / k)) q.tag = lv; };
    return Object.assign({ W, A, polys, done, cut }, shapes(A, W));
  }
  // The plating of a hull. f: Y(x, z) half breadth, aft(z) and stem(z) its ends, XA to XF the part with upright frames, BASE [[y / half breadth, z], ...]
  // up to a level below the deck, top(x) the upper edge, up: rows from there to the edge, look(x, z): colour and part.
  function plating(A, f) {
    const { Y, BASE, XA, XF } = f, NB = BASE.length, zu = BASE[NB - 1][1], up = f.up || 3, K = NB + up, ST = [];
    for (let i = f.NA; i > 0; i--) { const u = 1 - Math.pow(1 - i / f.NA, 1.6); ST.push((z) => XA - u * (XA - f.aft(z))); }
    for (let i = 0; i <= f.NM; i++) ST.push(() => XA + (XF - XA) * i / f.NM);
    for (let i = 1; i <= f.NF; i++) { const u = 1 - Math.pow(1 - i / f.NF, 1.7); ST.push((z) => XF + u * (f.stem(z) - XF)); }
    const pt = (i, k) => { let z = BASE[Math.min(k, NB - 1)][1], x = ST[i](z); if (k >= NB) for (let n = 0; n < 6; n++) { z = zu + (f.top(x) - zu) * (k - NB + 1) / up; x = ST[i](z); } return [x, Y(x, z) * (k < NB ? BASE[k][0] : 1), z]; };
    const G = ST.map((_, i) => Array.from({ length: K }, (_, k) => pt(i, k))), big = (q) => { let s = [0, 0, 0]; for (let i = 1; i < 3; i++) { const c = cross(sub(q[i], q[0]), sub(q[i + 1], q[0])); s = s.map((v, k) => v + c[k]); } return Math.hypot(...s) > 1e-5; };
    for (let i = 1; i < ST.length; i++) for (let k = 1; k < K; k++) {
      const q = [G[i - 1][k - 1], G[i][k - 1], G[i][k], G[i - 1][k]]; if (!big(q)) continue; const c = q.map((p) => p[0]).reduce((a, b) => a + b) / 4, z = q.map((p) => p[2]).reduce((a, b) => a + b) / 4;
      const o = Object.assign({ ci: '#B9C3C8', cut: true, sm: 'shell', lim: 0.4 }, f.look(c, z)); A(q.slice().reverse(), o); A(q.map(([x, y, z]) => [x, -y, z]), o);
    }
    for (let k = 1; k < K; k++) { const [a, b] = [G[0][k - 1], G[0][k]], q = [a, b, [b[0], -b[1], b[2]], [a[0], -a[1], a[2]]]; if (big(q)) A(q, Object.assign({ ci: '#B9C3C8', sm: 'transom' }, f.look(a[0], (a[2] + b[2]) / 2), { ref: [XA, 0, (a[2] + b[2]) / 2] })); }
    return { edge: G.map((g) => g[K - 1]) };
  }
  // a deck between stations xs at the height z(x), from inner(x) (an opening round the centre line) out to the side
  function decking(A, xs, z, Y, o, inner) {
    for (let i = 1; i < xs.length; i++) for (const s of [1, -1]) {
      const [a, b] = [xs[i - 1], xs[i]], m = (a + b) / 2, r = inner ? inner(m) : 0, e = (x, y) => [x, s * y, z(x)]; if (Y(a, z(a)) <= r + 1e-3 && Y(b, z(b)) <= r + 1e-3) continue;
      A([e(a, r), e(b, r), e(b, Math.max(r, Y(b, z(b)))), e(a, Math.max(r, Y(a, z(a))))], Object.assign({ co: '#8C979D', ci: '#B9C3C8', ref: [m, 0, z(m) - 50], sm: 'deck', cut: true }, o));
    }
  }
  const steps = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);
  // a screw propeller at c, turning about the ship's length: radius R, pitch p
  function screw(S, c, R, n, blades, co) {
    S.turned(c, 0, [[c[0] - R * 0.45, 0], [c[0] - R * 0.4, R * 0.1], [c[0] - R * 0.1, R * 0.2], [c[0] + R * 0.4, R * 0.24]], { n, co: '#A07F4C' }, 18);
    for (let i = 0; i < blades; i++) S.loft(steps(0.16, 1, 7).map((u) => {
      const r = R * u, th = Math.atan2(R * 1.45, 2 * Math.PI * r), w = R * (0.2 + 0.5 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.12 + 0.82 * u)), 0.8)) * Math.sqrt(Math.max(0.02, 1 - Math.pow(u, 7)));
      return steps(-0.5, 0.5, 4).map((k) => { const s = k * w + R * 0.1 * u * u, q = i / blades * 2 * Math.PI + 0.6 + s * Math.cos(th) / r; return [c[0] + s * Math.sin(th), c[1] + r * Math.cos(q), c[2] + r * Math.sin(q)]; });
    }), { n, co: co || '#B08D57' });
  }
  // a wing that stands upright: rudder, keel or skeg. rows: [front x, chord, thickness, z]
  function wing(S, A, rows, o, y) {
    const R = rows.map(([x0, c, w, z]) => steps(0, 24, 24).map((i) => { const a = i / 12 * Math.PI, s = (1 - Math.cos(a)) / 2, d = w * (1.48 * Math.sqrt(s) - 0.63 * s - 1.76 * s * s + 1.42 * s * s * s - 0.51 * s * s * s * s); return [x0 - c * s, (y || 0) + (a < Math.PI ? d : -d), z]; }));
    S.loft(R, o); for (const [r, d] of [[R[0], 1], [R[R.length - 1], -1]]) A(r.slice(0, -1), Object.assign({ nl: true, ref: [r[0][0], y || 0, r[0][2] + d * Math.sign(R[R.length - 1][0][2] - R[0][0][2])] }, o));
  }
  // windows in a wall: from p along d (a unit step), n of them, w wide and h high; out: the way they look
  function panes(A, p, d, n, gap, w, h, out, o) {
    for (let i = 0; i < n; i++) { const q = p.map((v, k) => v + d[k] * gap * i + out[k] * 0.03); A([q, q.map((v, k) => v + d[k] * w), q.map((v, k) => v + d[k] * w + (k === 2 ? h : 0)), q.map((v, k) => v + (k === 2 ? h : 0))], Object.assign({ co: '#22323D', nl: true, ref: q.map((v, k) => v - out[k]) }, o)); }
  }
  const PALE = '#ECEAE3', INK = '#22323D', KEEL = '#7A2E1F', SEABLUE = '#1C3A4F';

  // ---------------- the open container ship: 266 m long, 32.2 m wide. Eleven rows stand in the holds, one more on each side deck.
  function container() {
    const DP = 21.5, FC = 24.6, WL = 12.2, H = 16.1, B0 = 62, PB = 14, NB = 12, B1 = B0 + PB * NB, RW = 2.5, TI = 2.6, ZT = 2;
    const S = yard(133, 1, { 22: [16, 0, 0], 1: [-24, 0, 0], 2: [-13, 0, 0], 3: [10, 0, 0], 21: [0, 0, 12], 6: [0, -14, 0], 7: [0, -9, 0], 16: [0, 0, 16], 17: [0, 0, 16], 18: [0, -16, 6], 4: [0, -16, 10], 5: [0, -16, 10] }), { A, rbox, rod, turned, tube, loft } = S;
    const be = (z) => 1 - Math.pow((z - 5.6) / (z < 5.6 ? 5.6 : 4.6), 2), ent = (z) => (z < 10 ? 250 + soft(z / 10) : 251 + 14.5 * Math.pow((z - 10) / 15.6, 1.5)), stem = (z) => Math.max(ent(z), be(z) > 0 ? 250 + 9 * Math.sqrt(be(z)) : 0);
    const aft = (z) => (z < 10 ? 10.5 + 3.5 * Math.pow(1 - Math.min(1, z / 3), 2) : z < 12.6 ? 10.5 * (1 - (z - 10) / 2.6) : 0), yA = (z) => (z < 10 ? (0.4 + Math.exp(-Math.pow((z - 4.8) / 1.4, 2))) * (1 - soft(z - 9)) : z < 12.6 ? 0 : 14.6 * Math.pow(1 - Math.pow(1 - clamp((z - 12.6) / 7), 2.4), 0.6));
    const Y = (x, z) => {
      const h = Math.min(1, z / DP), xb = 158 + 52 * h, xr = 122 - 82 * Math.min(1, z / 17);
      if (x > xb) { const m = H * Math.pow(1 - Math.pow(clamp((x - xb) / (ent(z) - xb)), 1.5 + 0.9 * h), 1 - 0.42 * h), b = 2.8 * Math.pow(Math.max(0, be(z) - Math.pow(Math.max(0, x - 250) / 9, 2)), 0.62) * soft((x - 232) / 14); return Math.cbrt(m * m * m + b * b * b); }
      if (x < xr) { const s = clamp((x - aft(z)) / (xr - aft(z))), w = soft((z - 2) / 9), a = yA(z); return a + (H - a) * ((1 - w) * soft(s) + w * (1 - Math.pow(1 - s, 3))); }
      return H;
    };
    const { bar, cyl, slab, rail, stairs, winch, bollard, fairlead, mushroom } = gear(A, S, Y);
    const BASE = [[0, 0], [0.3, 0], [0.6, 0]]; for (let i = 0; i <= 5; i++) { const a = i / 5 * Math.PI / 2; BASE.push([1 - 2.8 / H + 2.8 / H * Math.sin(a), 2.8 - 2.8 * Math.cos(a)]); }
    for (const z of [4, 5.2, 6.4, 7.6, 8.8, 9.6, 10, 10.6, 11.3, WL, WL + 0.4, 12.7, 13.2, 14.4, 16.5, 19]) BASE.push([1, z]);
    const top = (x) => DP + (FC + 1 - DP) * soft((x - 236) / 5);
    plating(A, { Y, aft, stem, BASE, XA: 20, XF: 232, NA: 11, NM: 40, NF: 18, top, up: 3, look: (x, z) => ({ co: z < WL ? KEEL : z < WL + 0.4 ? '#D9D6CC' : SEABLUE, n: x > 249.5 && z < 10.3 ? 22 : x > 252 && z > 10.3 ? 3 : 0, ci: z > DP ? PALE : '#B9C3C8' }) });
    // decks: aft, beside the holds, and the raised forecastle with the wall that closes it
    const D = { co: '#8C979D' }; decking(A, steps(0, B0, 16), () => DP, Y, D); decking(A, steps(B0, B1, 48), () => DP, Y, D, () => 13.9); decking(A, steps(B1, 238.5, 3), () => DP, Y, D);
    decking(A, [238.5, 241, 244, 247, 250, 253, 256, 258.5, 260.5, 262, 263.4], () => FC, Y, { co: '#7E8F88' });
    { const y0 = Y(238.5, DP), y1 = Y(238.5, FC); A([[238.5, y0, DP], [238.5, y1, FC], [238.5, -y1, FC], [238.5, -y0, DP]], { co: PALE, ref: [250, 0, 23] }); }

    // ---- holds: tank top, inner sides (the wing tanks behind them) and a bulkhead after every second bay
    const COL = ['#B8441A', '#4E6E82', '#C9A24A', '#6E8796', '#8A3A24', '#5E7F6A'], pick = (a, b, c) => COL[(a * 7 + b * 5 + c * 3 + ((a * b + c) % 4)) % 6];
    decking(A, steps(B0, B1, 24), () => ZT, (x) => Math.max(0.5, Math.min(13.9, Y(x, ZT + 1) - 1.4)), { co: '#A9B3B8', cut: false, sm: '' });
    for (let j = 0; j < NB; j++) for (const s of [1, -1]) { const a = B0 + j * PB, b = a + PB, y = (x, z) => s * Math.max(0.5, Math.min(13.9, Y(x, z) - 1.4)), zs = [ZT, 6, 10, 15, DP]; for (let k = 1; k < 5; k++) A([[a, y(a, zs[k - 1]), zs[k - 1]], [b, y(b, zs[k - 1]), zs[k - 1]], [b, y(b, zs[k]), zs[k]], [a, y(a, zs[k]), zs[k]]], { co: '#D9D2C1', ci: '#C9D9E2', cut: true, ref: [(a + b) / 2, 40 * s, 10] }); }
    for (let j = 0; j <= NB; j += 2) { const x = B0 + j * PB, P = []; for (const z of [ZT, 6, 10, 15, DP]) P.push([z, Math.max(0.5, Math.min(13.9, Y(x, z) - 1.4))]); for (let k = 1; k < 5; k++) for (const d of [-0.5, 0.5]) A([[x + d, P[k - 1][1], P[k - 1][0]], [x + d, P[k][1], P[k][0]], [x + d, -P[k][1], P[k][0]], [x + d, -P[k - 1][1], P[k - 1][0]]], { co: '#A7B8C2', ref: [x, 0, P[k][0]] }); slab([x - 0.5, -13.9, DP - 0.3], [x + 0.5, 13.9, DP], { co: '#8C979D' }); }

    // ---- the boxes. fits: does a cell lie inside the hull? Only faces that can be seen are drawn.
    const tiers = [4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3], EMPTY = { 4: 1, 9: 1 }, low = 7, x0 = (j) => B0 + j * PB + 0.9;
    const fits = (j, r, t) => { const z = ZT + t * TI, y = Math.abs(r) * RW + 1.25; return t < low ? Math.abs(r) < 6 && y <= Math.min(Y(x0(j), z), Y(x0(j) + 12.2, z)) - 1.35 && !(EMPTY[j] && r < 1) : t - low < tiers[j] && y <= Math.min(Y(x0(j), DP), Y(x0(j) + 12.2, DP)) + 0.3; };
    const part = (j, r, t, half) => { // bays are counted from the bow, odd rows to starboard, deck tiers 82, 84, 86 ...
      const b = NB - 1 - j, d = t - low; if (d < 0) return t === 3 && j > 1 && j < 4 ? 11 : j > 9 ? 19 : 0;
      return b === 3 && half === 0 ? 16 : b === 1 ? 17 : j === 1 && d === 2 ? 18 : j === 5 && r === -6 && d === 3 ? 4 : j === 7 && r === -6 && d === 3 && half === 1 ? 5 : 0; };
    for (let j = 0; j < NB; j++) for (let t = 0; t < low + tiers[j]; t++) for (let r = -6; r <= 6; r++) {
      if (!fits(j, r, t)) continue; const deck = t >= low, two = deck && (j === 8 || j === 7 || j === 3), z = (deck ? DP + 0.5 + (t - low) * TI : ZT + 0.1 + t * TI), y = r * RW, hw = deck ? 1.2 : RW / 2;
      const free = { top: !fits(j, r, t + 1) || t === low - 1, l: !fits(j, r - 1, t), h: !fits(j, r + 1, t) };
      for (let h = 0; h < (two ? 2 : 1); h++) {
        const a = x0(j) + (two ? h * 6.15 : 0), b = a + (two ? 6.05 : 12.2), n = part(j, r, t, two ? h : 0), ya = y - hw, yb = y + hw, zb = z + 2.5, m = [(a + b) / 2, y, z + 1.2], o = { n, co: n === 4 ? '#F1EEE6' : n === 16 ? '#E0762B' : n === 18 ? '#D9A441' : pick(j + h, r + 6, t), ref: m, tag: deck ? 1 : 0, mt: MATTE };
        if (deck || free.l || t === low - 1) { if (free.l || n) A([[a, ya, z], [b, ya, z], [b, ya, zb], [a, ya, zb]], o); }
        if ((free.h || n) && deck) A([[a, yb, z], [b, yb, z], [b, yb, zb], [a, yb, zb]], o);
        if (free.top) A([[a, ya, zb], [b, ya, zb], [b, yb, zb], [a, yb, zb]], o);
        if (deck || EMPTY[j] || EMPTY[j - 1] || EMPTY[j + 1]) for (const x of [a, b]) A([[x, ya, z], [x, yb, z], [x, yb, zb], [x, ya, zb]], o);
        // the folds of the side plating, on the outer rows
        if (deck && free.l) for (let i = 1; i < (two ? 4 : 8); i++) { const x = a + (b - a) * i / (two ? 4 : 8); A([[x - 0.12, ya - 0.02, z + 0.25], [x + 0.12, ya - 0.02, z + 0.25], [x + 0.12, ya - 0.02, zb - 0.25], [x - 0.12, ya - 0.02, zb - 0.25]], Object.assign({}, o, { nl: true, co: '#2B353D', a: 1 })); }
        if (deck && free.h) for (let i = 1; i < (two ? 4 : 8); i++) { const x = a + (b - a) * i / (two ? 4 : 8); A([[x - 0.12, yb + 0.02, z + 0.25], [x + 0.12, yb + 0.02, z + 0.25], [x + 0.12, yb + 0.02, zb - 0.25], [x - 0.12, yb + 0.02, zb - 0.25]], Object.assign({}, o, { nl: true, co: '#2B353D' })); }
      }
    }
    // cell guides: angle bars from the tank top to above deck at the corners of the cells, with cross beams at the top
    for (let j = 0; j < NB; j++) for (const x of [x0(j) - 0.28, x0(j) + 12.48]) {
      const zt = DP + 0.4 + tiers[j] * TI * 0.8, full = EMPTY[j];
      for (let r = -5; r <= 6; r++) { const y = (r - 0.5) * RW; if (Math.abs(y) > Math.min(13.9, Y(x, DP) - 1.2)) continue; let zl = DP; if (full || r === -5) { zl = ZT; while (zl < DP && Y(x, zl) - 1.4 < Math.abs(y)) zl += 1; } bar([x, y, zl], [x, y, DP], 0.09, { n: 8, co: '#5C6B75' }); bar([x, y, DP], [x, y, zt], 0.09, { n: 8, co: '#5C6B75', tag: 1 }); }
      bar([x, -13.75, DP + 3], [x, 13.75, DP + 3], 0.12, { n: 8, co: '#5C6B75', tag: 1 });
    }
    // rails along the side decks
    for (const s of [1, -1]) rail(steps(1, 236, 40).map((x) => [x, s * (Y(x, DP) - 0.12), DP]), { cut: true }, 6);
    rail([[0.3, -13.8, DP], [0.3, 13.8, DP]], {}, 3);

    // ---- accommodation: eight decks and the wheelhouse, with windows, side galleries and stairs
    const HX = [38, 51], yh = 13, TW = 2.8, N = 8, ZW = DP + N * TW;
    for (let i = 0; i < N; i++) {
      const z = DP + i * TW; rbox([HX[0], -yh, z], [HX[1], yh, z + TW], 0.2, { co: PALE }, '2-2+', 2); slab([HX[0] - 1.4, -yh - 0.8, z + TW - 0.08], [HX[1] + 0.2, yh + 0.8, z + TW + 0.06], { co: '#D5D2C8' }, null, false);
      panes(A, [HX[1], -yh + 1.3, z + 1.1], [0, 1, 0], 11, 2.2, 0.9, 0.95, [1, 0, 0]);
      for (const s of [1, -1]) { panes(A, [HX[0] + 2, s * yh, z + 1.1], [1, 0, 0], 5, 2.1, 0.8, 0.95, [0, s, 0]); rail([[HX[1], s * (yh + 0.7), z + TW], [HX[0] - 1.3, s * (yh + 0.7), z + TW], [HX[0] - 1.3, s * 5, z + TW]], {}, 4); stairs([HX[0] - 0.7, s * (i % 2 ? 12 : 8), z], [HX[0] - 0.7, s * (i % 2 ? 8 : 12), z + TW], 0.8, { co: '#8C979D' }); }
    }
    rbox([HX[0] + 3, -9, ZW], [HX[1], 9, ZW + 3], 0.25, { co: PALE }, '2-', 2); rbox([HX[0] + 2.5, -9.5, ZW + 3], [HX[1] + 0.6, 9.5, ZW + 3.2], 0.08, { co: '#D5D2C8' });
    panes(A, [HX[1], -8.6, ZW + 1.2], [0, 1, 0], 12, 1.44, 1.3, 1.2, [1, 0, 0]);
    for (const s of [1, -1]) { panes(A, [HX[0] + 4, s * 9, ZW + 1.2], [1, 0, 0], 6, 1.45, 1.25, 1.2, [0, s, 0]); const y = [9, 16.1].map((v) => v * s).sort((a, b) => a - b); rbox([HX[1] - 4, y[0], ZW - 0.1], [HX[1] + 0.6, y[1], ZW + 0.1], 0.06, { co: '#D5D2C8' }); rbox([HX[1] + 0.45, y[0], ZW], [HX[1] + 0.6, y[1], ZW + 1.2], 0.05, { co: PALE }); slab([HX[1] - 4, s * 16 - 0.08, ZW], [HX[1] + 0.6, s * 16 + 0.08, ZW + 1.2], { co: PALE }); bar([HX[1] - 2, s * 13, ZW - 2.4], [HX[1] - 2, s * 15.6, ZW], 0.14, { co: PALE }); }
    turned([45, 0, 0], 2, [[ZW + 3.2, 0.5], [ZW + 8, 0.3], [ZW + 11.5, 0.14]], { co: PALE }, 12); for (const [z, w] of [[ZW + 6, 2], [ZW + 8.4, 1.4]]) { slab([44.6, -0.9, z], [46.8, 0.9, z + 0.14], { co: '#D5D2C8' }); rbox([46, -w, z + 0.6], [46.35, w, z + 0.95], 0.1, { co: PALE }); }
    for (const y of [-5.5, 5.5]) turned([47, y, 0], 2, [[ZW + 3.2, 0.3], [ZW + 4.1, 0.3], [ZW + 4.2, 0.85], [ZW + 5, 1.1], [ZW + 5.9, 0.75], [ZW + 6.2, 0]], { co: PALE }, 16);
    // funnel with its red band and pipes, on the engine casing
    rbox([22, -5.5, DP], [35, 5.5, 31], 0.2, { co: PALE }, '2-', 2); for (const [a, b, c] of [[31, 40, '#16232C'], [40, 42, '#B8432C'], [42, 45.5, '#16232C']]) rbox([24, -3.6, a], [32.5, 3.6, b], 1.7, { co: c }, b > 45 ? '2-' : '2-2+', 5);
    for (const [x, y, r] of [[30, 0, 0.8], [27.6, -1.4, 0.35], [27.6, 1.4, 0.35], [26, 0, 0.3]]) rod([x, y, 0], 2, 45, 47.4, r, { co: '#5C6B75', mt: METAL }, 16);
    // lifeboats in davits on both sides, abaft the house
    for (const s of [1, -1]) {
      const y = s * 14.6, z = DP + 5.4; loft(steps(0, 1, 12).map((u) => { const k = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * u - 1), 3.4)), 0.55); return steps(0, 18, 18).map((i) => { const a = i / 9 * Math.PI; return [24 + 8 * u, y + 1.35 * k * Math.cos(a), z + (Math.sin(a) > 0 ? 1.35 : 1.15) * k * Math.sin(a)]; }); }), { co: '#E8762B' });
      panes(A, [25.6, y + s * 1.18, z + 0.55], [1, 0, 0], 4, 1.4, 0.7, 0.3, [0, s, 0]); for (const x of [25.4, 30.6]) tube([[x, s * 11.6, DP], [x, s * 11.6, DP + 7.2], [x, s * 12.4, DP + 8.4], [x, s * 14.4, DP + 8.4], [x, s * 14.6, DP + 7]], 0.16, { co: PALE }, 8, 3);
    }
    // the ladder along the side, and the pilot door below it. Starboard is the side with the parts.
    { const y = (x, z) => -(Y(x, z) + 0.55), a = [30, y(30, 13.6), 13.6], b = [18.5, y(18.5, DP), DP + 0.2]; stairs(a, b, 1, { n: 6, co: '#D5D2C8' }); slab([29.6, a[1] - 0.6, 13.3], [31.6, a[1] + 0.6, 13.6], { n: 6, co: '#D5D2C8' }); slab([16.8, b[1] - 0.6, DP], [18.8, b[1] + 0.9, DP + 0.25], { n: 6, co: '#D5D2C8' }); }
    for (const s of [1, -1]) { const q = (x, z) => [x, s * (Y(x, z) + 0.06), z]; A([q(52, 14.6), q(55.4, 14.6), q(55.4, 17.8), q(52, 17.8)], { n: 7, co: '#D9D2C1', ref: [53, 0, 16] }); A([[52.4, 14.95], [55, 14.95], [55, 17.45], [52.4, 17.45]].map(([x, z]) => [x, s * (Y(x, z) + 0.1), z]), { n: 7, co: '#5C6B75', nl: true, ref: [53, 0, 16] }); }

    // ---- under the stern, and the main engine and its shaft are left to the engine room page
    screw(S, [8.6, 0, 4.7], 4, 2, 5); wing(S, A, [[5, 4, 0.95, 1.2], [5.6, 5.4, 1.15, 10.4]], { n: 1, co: '#16232C' }); wing(S, A, [[6.6, 2, 0.75, 6], [7, 3.4, 1.2, 12.4]], { co: KEEL });
    // ---- forecastle: breakwater, windlasses, foremast; mooring gear aft
    for (const s of [1, -1]) {
      for (const e of [0, 0.25]) A([[241 - e, s * 12.6, FC], [249 - e, 0, FC], [249.6 - e, 0, FC + 4], [241 - e, s * 12.6, FC + 2.8]], { n: 21, co: '#C9C2B0', ref: [e ? 260 : 230, 0, FC] });
      for (let i = 1; i < 5; i++) { const t = i / 5, x = 249 - 8 * t, y = s * 12.6 * t; A([[x - 0.25, y, FC], [x - 2, y, FC], [x - 0.25, y, FC + 3.2 - 0.6 * t]], { n: 21, co: '#8E8877' }); }
      winch(253.5, s * 1.3, FC, s, {}, true); bollard(251, s * 6.6, FC, {}); fairlead(247, FC, s, {}); rail([239, 242, 245, 248, 251].map((x) => [x, s * (Y(x, FC + 1) - 0.1), FC]), {}, 3);
      winch(8, s * 5, DP, s, {}); bollard(3.4, s * 9, DP, {}); bollard(15, s * 12.6, DP, {}); fairlead(1.8, DP, s, {}); fairlead(10, DP, s, {}); for (const x of [B0 - 5, 237]) mushroom(x, s * 9, DP, 0.45, {});
      const q = (x, z, d) => [x, s * (Y(x, z) + d), z]; tube([q(253, 20.4, 0.15), q(253, 18.2, 0.25)], 0.2, { co: INK }, 8, 1); tube([q(251.6, 18.9, 0.3), q(252.2, 18, 0.35), q(253, 17.7, 0.35), q(253.8, 18, 0.35), q(254.4, 18.9, 0.3)], 0.24, { co: INK }, 8, 3);
    }
    turned([258, 0, 0], 2, [[FC, 0.42], [FC + 7, 0.28], [FC + 11, 0.14]], { co: '#E0A13A' }, 12); slab([257.4, -0.7, FC + 7], [258.8, 0.7, FC + 7.12], { co: '#5C6B75' });

    S.cut(2, (x, y) => y < -0.05 && x > 62.2 && x < 229.8);
    return S.done({ 1: [2.4, -1, 5.5], 2: [8.6, -2.6, 6.6], 3: [264.4, 0, 23], 4: [x0(5) + 6, -16.2, DP + 9.6], 5: [x0(7) + 9.4, -16.2, DP + 9.6], 6: [24, -(Y(24, 17) + 1), 17.6], 7: [53.7, -Y(53, 16), 16.2], 8: [x0(4) - 0.28, -13.75, 14], 11: [x0(3) + 6, -13.7, ZT + 9], 16: [x0(8) + 3, -16.2, DP + 6.5], 17: [x0(10) + 6, -14, DP + 9.5], 18: [x0(1) + 6, -16.2, DP + 6.9], 19: [x0(10) + 4, -6, ZT + 14], 21: [246, -5, FC + 2.6], 22: [258.6, 0, 5.6] },
      { maxPeel: 2, home: { yaw: 1.0, pitch: 0.3 }, T: S.W(133, 0, 18), D: 1250, fw: 268, fh: 142, form: { Y, aft, stem, T: WL, B: 2 * H, r: 2.8 }, narrow: { yaw: 0.6, pitch: 0.42, fw: 205, fh: 200 } });
  }

  // ---------------- the seagoing escort tug: 40 m long, 13 m wide, with two thrusters aft and a skeg forward
  function tug() {
    const H = 6.5, WL = 4.4, S = yard(20, 5, { 1: [0, 0, 5], 6: [0, 0, 8], 12: [0, 0, 2.5], 11: [-2, 0, 5], 2: [0, 0, 3], 3: [-3, 0, 2], 5: [-2, 0, 5], 8: [-2, 0, -4], 9: [2, 0, -4], 7: [3, 0, 0] }), { A, rbox, rod, turned, tube } = S;
    const aft = (z) => (z < 3.2 ? 9.5 * Math.pow(1 - clamp(z / 3.2), 0.8) : 0), stem = (z) => 35 + 4.6 * Math.pow(clamp(z / 9.6), 0.8), deck = (x) => 6 + 2.6 * soft((x - 19) / 22);
    const Y = (x, z) => { const h = clamp(z / 6), xb = 20 + 3 * h, xr = 15 - 5 * h; if (x > xb) return H * Math.pow(1 - Math.pow(clamp((x - xb) / (stem(z) - xb)), 1.9 + 0.5 * h), 0.95 - 0.4 * h); if (x < xr) { const s = clamp((x - aft(z)) / (xr - aft(z))), a = 0.45 * h; return H * (a + (1 - a) * Math.pow(1 - Math.pow(1 - s, 2.4), 0.75)); } return H; };
    const { bar, cyl, slab, rail, stairs, bollard } = gear(A, S, Y);
    const BASE = [[0, 0], [0.35, 0.12], [0.62, 0.3]]; for (let i = 1; i <= 5; i++) { const a = i / 5 * Math.PI / 2; BASE.push([0.62 + 0.38 * Math.sin(a), 0.3 + 1.9 * (1 - Math.cos(a))]); } for (const z of [2.7, 3.2, 3.8, WL, WL + 0.22, 5]) BASE.push([1, z]);
    const top = (x) => deck(x) + 1; plating(A, { Y, aft, stem, BASE, XA: 10, XF: 24, NA: 14, NM: 14, NF: 18, top, up: 4, look: (x, z) => ({ co: z < WL ? KEEL : z < WL + 0.22 ? '#E6E3DA' : SEABLUE, ci: z > 5.9 ? PALE : '#B9C3C8' }) });
    decking(A, [0.05, 0.4, 1, 2, 3.5, 5, 7, 9, 10, 12, 14, 16].concat(steps(18, 38, 20), [38.6, 39]), deck, (x, z) => Y(x, z) - 0.02, { n: 0, co: '#6F7F78' });
    A([[1, -4.2, 6.03], [13, -4.8, 6.03], [13, 4.8, 6.03], [1, 4.2, 6.03]], { n: 4, co: '#A98555', nl: true, ref: [7, 0, 0], mt: MATTE }); for (let y = -4; y <= 4; y += 0.5) A([[1.1, y - 0.02, 6.05], [12.9, y - 0.02, 6.05], [12.9, y + 0.02, 6.05], [1.1, y + 0.02, 6.05]], { n: 4, co: '#6F5534', nl: true, ref: [7, 0, 0] });
    // fenders: a thick roll round the bow, a strake along the side, and tyres
    const edge = (x, z, d) => (s) => [x, s * (Y(x, z) + d), z], roll = steps(-Math.PI / 2, Math.PI / 2, 26).map((t) => { const x = 29 + 10.75 * Math.pow(Math.max(0, Math.cos(t)), 1.74); return [x, -6.72 * Math.sin(t), deck(x) + 0.75]; });
    tube(roll, 0.55, { n: 7, co: '#1E262B', mt: MATTE }, 14, 2); tube(roll.map((p) => [p[0] - 0.3, p[1] * 0.98, p[2] - 1.15]), 0.42, { n: 7, co: '#2B353D', mt: MATTE }, 12, 2);
    for (const s of [1, -1]) {
      for (const [r, d, h] of [[0.55, 0, 0], [0.42, 0.3, 1.15]]) turned([29, s * 6.72 * (d ? 0.98 : 1), deck(29) + 0.75 - h], 0, [[28.7 - d, 0], [28.75 - d, r * 0.7], [28.88 - d, r * 0.95], [29.05 - d, r]], { n: 7, co: d ? '#2B353D' : '#1E262B', mt: MATTE }, 14);
      tube([0.15, 0.6, 1.5, 3, 6, 10, 15, 20, 25, 29.4].map((x) => edge(x, deck(x) - 0.2, 0.1)(s)), 0.26, { n: 7, co: '#1E262B', mt: MATTE }, 8, 2);
      for (let x = 5; x < 28; x += 3.6) { const p = edge(x, 4.9, 0.28)(s); turned(p, 1, s > 0 ? [[p[1] - 0.2, 0.32], [p[1] - 0.2, 0.62], [p[1] + 0.2, 0.62], [p[1] + 0.2, 0.32], [p[1] - 0.2, 0.32]] : [[p[1] - 0.2, 0.32], [p[1] - 0.2, 0.62], [p[1] + 0.2, 0.62], [p[1] + 0.2, 0.32], [p[1] - 0.2, 0.32]], { n: 7, co: '#2B353D', mt: MATTE }, 14); bar([p[0], p[1], p[2] + 0.6], [p[0], s * Y(x, 6.4), 6.7], 0.04, { n: 7, co: '#5C6B75' }); }
    }
    // the house: two decks of cabins, the bridge deck, and a wheelhouse that leans out
    const N12 = { n: 12, co: PALE }, Z1 = 5.9, Z2 = 9.2, Z3 = 11.8;
    rbox([21, -4.6, Z1], [30.6, 4.6, Z2], 0.35, N12, '2-2+', 3); rbox([20.4, -4.9, Z2], [31, 4.9, Z2 + 0.14], 0.06, { n: 12, co: '#D5D2C8' }); rbox([21.8, -3.8, Z2 + 0.1], [29.6, 3.8, Z3], 0.35, N12, '2-2+', 3); rbox([21, -4.4, Z3], [30.4, 4.4, Z3 + 0.14], 0.06, { n: 12, co: '#D5D2C8' });
    for (const s of [1, -1]) {
      for (const [x, y, z, n] of [[22.4, 4.6, 7.4, 6], [22.8, 3.8, 10, 5]]) for (let i = 0; i < n; i++) { const c = [x + i * 1.35, s * y, z + 0.45]; turned(c, 1, s > 0 ? [[c[1], 0.36], [c[1] + 0.05, 0.33]] : [[c[1] - 0.05, 0.33], [c[1], 0.36]], { n: 12, co: '#8C979D' }, 14); turned(c, 1, s > 0 ? [[c[1], 0.25], [c[1] + 0.07, 0.25]] : [[c[1] - 0.07, 0.25], [c[1], 0.25]], { n: 12, co: INK }, 14); }
      panes(A, [21.25, s * 4.6, 6.1], [1, 0, 0], 1, 1, 0.8, 2, [0, s, 0], { n: 12, co: '#5C6B75' }); rail([[30.8, s * 4.75, Z2 + 0.14], [20.6, s * 4.75, Z2 + 0.14], [20.6, s * 0.6, Z2 + 0.14]], { n: 12 }, 1.7); rail([[30.2, 0, Z3 + 0.14], [30.2, s * 4.25, Z3 + 0.14], [21.2, s * 4.25, Z3 + 0.14], [21.2, s * 0.6, Z3 + 0.14]], { n: 12 }, 1.7); stairs([19.2, s * 4, 6], [21.4, s * 4, Z2 + 0.1], 0.7, { n: 12, co: '#8C979D' });
    }
    panes(A, [30.6, -3.6, 7.6], [0, 1, 0], 5, 1.6, 0.8, 0.8, [1, 0, 0], { n: 12 });
    { const lean = (p) => { const t = (p[2] - Z3) / 2.9, k = 1 + 0.09 * t; return [25.8 + (p[0] - 25.8) * k, p[1] * k, p[2]]; }, w = { n: 1, co: PALE }; rbox([22.6, -3, Z3 + 0.1], [29, 3, Z3 + 2.9], 0.5, w, '2-2+', 3, lean); rbox([22, -3.6, Z3 + 2.9], [29.9, 3.6, Z3 + 3.15], 0.12, { n: 1, co: '#5C6B75' });
      const g = { n: 1, co: INK, nl: true }, zz = [Z3 + 1.15, Z3 + 2.6]; for (const s of [1, -1]) { for (let i = 0; i < 5; i++) { const a = 23.2 + i * 1.08, b = a + 0.96; A([[a, s * 3.02, zz[0]], [b, s * 3.02, zz[0]], [b, s * 3.02, zz[1]], [a, s * 3.02, zz[1]]].map(lean), Object.assign({ ref: [25, 0, 13] }, g)); } }
      for (const [x, d] of [[29.02, 1], [22.58, -1]]) for (let i = 0; i < 5; i++) { const a = -2.6 + i * 1.06; A([[x, a, zz[0]], [x, a + 0.95, zz[0]], [x, a + 0.95, zz[1]], [x, a, zz[1]]].map(lean), Object.assign({ ref: [25.8, 0, 13] }, g)); } }
    // mast with radar, lights and the two monitors on their platform
    { const Z = Z3 + 3.15, m = { n: 1, co: '#D5D2C8' }; turned([25, 0, 0], 2, [[Z, 0.24], [Z + 3, 0.16], [Z + 6.2, 0.07]], m, 10); for (const s of [1, -1]) bar([24, s * 0.9, Z], [25, 0, Z + 2.6], 0.06, m); rbox([24.9, -1.2, Z + 3.5], [25.15, 1.2, Z + 3.72], 0.08, m); bar([25, -1.4, Z + 4.8], [25, 1.4, Z + 4.8], 0.04, m); turned([27.6, 1.6, 0], 2, [[Z, 0.1], [Z + 0.4, 0.12], [Z + 0.45, 0.4], [Z + 0.85, 0.45], [Z + 1.2, 0.2], [Z + 1.25, 0]], m, 14);
      slab([25.6, -2.6, Z + 1.5], [27, 2.6, Z + 1.62], { n: 6, co: '#5C6B75' }); for (const s of [1, -1]) { bar([26.3, s * 2, Z], [26.3, s * 2, Z + 1.5], 0.09, { n: 6, co: '#5C6B75' }); rod([26.3, s * 2, 0], 2, Z + 1.6, Z + 2.2, 0.17, { n: 6, co: '#B8432C' }, 12); tube([[26.1, s * 2, Z + 2.2], [26.6, s * 2.05, Z + 2.5], [27.4, s * 2.2, Z + 2.85], [28.3, s * 2.4, Z + 3.2]], 0.13, { n: 6, co: '#B8432C' }, 10, 3); turned([28.3, s * 2.4, Z + 3.2], 0, [[28.2, 0.13], [28.55, 0.2]], { n: 6, co: '#8A3A24' }, 10); } }
    // exhaust uptakes with their red bands
    for (const s of [1, -1]) { for (const [a, b, c] of [[5.9, 11.6, SEABLUE], [11.6, 12.3, '#B8432C'], [12.3, 13.4, '#16232C']]) rbox([18.4, Math.min(s * 2.2, s * 3.6), a], [20, Math.max(s * 2.2, s * 3.6), b], 0.4, { n: 11, co: c }, b > 13 ? '2-' : '2-2+', 3); rod([19.2, s * 2.9, 0], 2, 13.3, 14.1, 0.36, { n: 11, co: '#5C6B75', mt: METAL }, 14); }
    // towing gear: the winch with two drums of rope, the staple over the deck, and the line running out over the stern
    { const c = [15.4, 0, 7.5], n = { n: 2, co: '#5C6B75' }; slab([13.8, -3, 6], [17.2, 3, 6.25], { n: 2, co: '#3A4650' }); rod(c, 1, -3, 3, 0.2, n, 12); for (const y of [-2.5, 0.15]) { rod(c, 1, y + 0.1, y + 2.2, 0.85, { n: 2, co: '#C8B48A' }, 22); for (let i = 1; i < 7; i++) turned(c, 1, [[y + 0.1 + i * 0.3 - 0.05, 0.85], [y + 0.1 + i * 0.3, 0.9], [y + 0.1 + i * 0.3 + 0.05, 0.85]], { n: 2, co: '#A98F5E' }, 18); for (const e of [y, y + 2.2]) rod(c, 1, e, e + 0.14, 1.3, n, 26); }
      for (const y of [-2.9, 2.6]) rbox([14.7, y, 6.2], [16.1, y + 0.3, 8], 0.1, n); rbox([15.8, -2.2, 6.2], [17.1, -0.8, 7.3], 0.18, { n: 2, co: '#7FA3B5' });
      const Y5 = { n: 5, co: '#E2B13C' }; tube([[8.6, -3.4, 6], [8.6, -3.1, 8.6], [8.6, -2.5, 9.3], [8.6, 0, 9.5], [8.6, 2.5, 9.3], [8.6, 3.1, 8.6], [8.6, 3.4, 6]], 0.24, Y5, 12, 3); for (const s of [1, -1]) bar([10.4, s * 3.3, 6], [8.6, s * 2.9, 8.8], 0.13, Y5);
      tube([[14.6, 1.2, 8], [8.6, 0.4, 9.12], [1, 0, 7.4], [-4, 0, 6.1], [-11, 0, 5.2]], 0.11, { n: 3, co: '#C8A24A', mt: MATTE }, 8, 4); rod([0.5, 0, 6.95], 1, -1.2, 1.2, 0.22, { co: '#A9B4BA' }, 14); for (const s of [1, -1]) { slab([0.2, s * 1.4 - 0.15, 6], [0.8, s * 1.4 + 0.15, 7.6], { co: '#5C6B75' }); bollard(4, s * 4, 6, {}); bollard(12.4, s * 5.3, 6, {}); } }
    // the bow: winch and staple for pushing and escort work
    { const z = deck(33); rod([33.4, 0, z + 0.9], 1, -1.1, 1.1, 0.55, { co: '#C8B48A' }, 18); for (const s of [1, -1]) { rod([33.4, 0, z + 0.9], 1, s * 1.1 - 0.08, s * 1.1 + 0.08, 0.85, { co: '#5C6B75' }, 20); rbox([32.8, s * 1.4 - 0.15, z], [34, s * 1.4 + 0.15, z + 1.4], 0.08, { co: '#5C6B75' }); } tube([[36.6, -0.9, deck(36.6)], [36.6, -0.8, deck(36.6) + 1.3], [36.6, 0.8, deck(36.6) + 1.3], [36.6, 0.9, deck(36.6)]], 0.14, { co: '#5C6B75' }, 10, 3); }
    // under water: two thrusters in nozzles, and the skeg
    for (const s of [1, -1]) {
      const c = [5.2, s * 2.7, -0.55]; turned([5.8, s * 2.7, 0], 2, [[-0.6, 0.38], [0.4, 0.42], [1.9, 0.62]], { n: 8, co: '#5C6B75' }, 16); turned(c, 0, [[5.9, 0.3], [6.5, 0.42], [7.2, 0.34], [7.5, 0]], { n: 8, co: '#5C6B75' }, 16); rod(c, 0, 5.2, 6, 0.32, { n: 8, co: '#5C6B75' }, 14);
      turned(c, 0, [[4.5, 1.36], [4.6, 1.44], [5.7, 1.58], [5.95, 1.5], [5.7, 1.36], [5, 1.3], [4.5, 1.36]], { n: 8, co: '#8E9CA5' }, 30); screw(S, c, 1.24, 8, 4); for (const a of [0.6, 2.54]) bar([5.7, c[1], c[2]], [5.7, c[1] + 1.4 * Math.cos(a), c[2] + 1.4 * Math.sin(a)], 0.09, { n: 8, co: '#5C6B75' });
    }
    wing(S, A, [[32, 5.6, 0.28, -2.2], [33.4, 9.4, 0.34, 0.35]], { n: 9, co: '#23465A' });
    // the engine room: floor, bulkheads and two engines with their shafts
    const ER = { n: 10 }; A([[10, -4.2, 0.9], [19, -5.2, 0.9], [19, 5.2, 0.9], [10, 4.2, 0.9]], { n: 10, co: '#A9B3B8', ref: [14, 0, 0] }); for (const x of [9.9, 19.1]) A([[x, x < 12 ? -4.2 : -5.4, 0.9], [x, x < 12 ? -5.6 : -6.2, 2.4], [x, -6.3, 5.9], [x, 6.3, 5.9], [x, x < 12 ? 5.6 : 6.2, 2.4], [x, x < 12 ? 4.2 : 5.4, 0.9]], { n: 10, co: '#D9D2C1', ref: [14, 0, 3] });
    for (const s of [1, -1]) { const y = s * 2.4; rbox([11.6, y - 0.75, 1], [17.2, y + 0.75, 1.5], 0.08, Object.assign({ co: '#3A4650' }, ER)); rbox([11.8, y - 0.6, 1.5], [17, y + 0.6, 2.9], 0.15, Object.assign({ co: '#7FA3B5' }, ER)); for (let i = 0; i < 6; i++) { rbox([12.1 + i * 0.8, y - 0.42, 2.9], [12.7 + i * 0.8, y + 0.42, 3.5], 0.1, Object.assign({ co: '#8E9CA5' }, ER)); rbox([12.1 + i * 0.8, y - s * 0.62 - 0.04, 1.8], [12.65 + i * 0.8, y - s * 0.62 + 0.04, 2.4], 0.03, Object.assign({ co: '#5C6B75' }, ER)); }
      tube([[12.2, y + s * 0.55, 3.4], [16.3, y + s * 0.55, 3.4], [17.5, y + s * 0.5, 4], [18.4, y + s * 0.5, 5.6]], 0.24, Object.assign({ co: '#B4C8D3', mt: METAL }, ER), 12, 3); rod([0, y, 1.9], 0, 9.9, 11.8, 0.16, Object.assign({ co: '#A9B4BA' }, ER), 12); rod([0, y, 1.9], 0, 11.3, 11.6, 0.62, Object.assign({ co: '#5C6B75' }, ER), 20); }
    S.cut(1, (x, y, z) => y < -0.02 && x > 9.8 && x < 19.4 && z < 6.4);
    return S.done({ 1: [25.8, -3.2, Z3 + 2], 2: [15.4, -1.4, 8.4], 3: [-4, 0, 6.2], 4: [5, -2.6, 6.05], 5: [8.6, -2.8, 9], 6: [27.6, -2.25, Z3 + 6.1], 7: [38, -Y(38, 9) - 0.5, 9.1], 8: [5.2, -4.2, -0.5], 9: [29, -0.2, -1], 10: [14.5, -3, 2.4], 11: [19.2, -3.6, 10], 12: [26, -4.6, 7] },
      { maxPeel: 1, home: { yaw: 0.95, pitch: 0.24 }, T: S.W(19, 0, 7.2), D: 1000, fw: 236, fh: 132, form: { Y, aft, stem, T: WL, B: 2 * H }, narrow: { yaw: 0.62, pitch: 0.34, fw: 165, fh: 165 } });
  }

  // ---------------- the sailing yacht: 15 m long, 4.3 m wide, close-hauled with the sails to port. z = 0 is the waterline.
  function yacht() {
    const S = yard(7.5, 13, { 1: [0, 0, 2], 2: [-1.6, 1, 1], 3: [2.4, 1, 1], 4: [-1.4, 0, 0], 5: [0, 0, 3], 6: [0, 0, 1.6], 7: [-1, 0, 0.8], 8: [0, 0, -1.6], 9: [-1.4, 0, -0.8], 11: [-0.8, 0, -1] }), { A, rbox, rod, turned, tube, loft } = S;
    const hb = (x) => { const u = x / 15; return u < 0.42 ? 2.15 - 0.55 * Math.pow(1 - u / 0.42, 2) : 2.15 * Math.pow(Math.max(0, 1 - Math.pow((u - 0.42) / 0.58, 2.1)), 0.86); }, zd = (x) => 1.2 + 0.45 * Math.pow(Math.max(0, (x / 15 - 0.3) / 0.7), 2);
    const zb = (x) => { const u = x / 15; return u < 0.45 ? -0.68 + 0.74 * Math.pow((0.45 - u) / 0.45, 2) : -0.68 + 0.86 * Math.pow((u - 0.45) / 0.55, 3.2); }, Yh = (x, z) => hb(x) * Math.pow(Math.max(0, 1 - Math.pow(1 - clamp((z - zb(x)) / (zd(x) - zb(x))), 1.9)), 0.42);
    const { bar, rail } = gear(A, S, Yh), XS = steps(0, 1.2, 3).concat(steps(1.6, 13.2, 26), [13.6, 14, 14.4, 14.7, 14.9, 15]), TEAK = '#B98F5C', LEAD = '#4A5A66', ALU = '#A9B4BA', WHITE = '#F1EEE6';
    // the plating in three bands: antifouling, a white line and the topsides
    const band = (x, i) => { const b = zb(x), w = Math.max(b, 0), v = Math.max(b, 0.09); return i < 9 ? b + (w - b) * Math.pow(i / 8, 1.6) : i < 10 ? v : v + (zd(x) - v) * (i - 9) / 6; };
    for (let i = 1; i < XS.length; i++) for (let k = 1; k <= 15; k++) for (const s of [1, -1]) { const p = (x, j) => { const z = band(x, j); return [x, s * Yh(x, z), z]; }, q = [p(XS[i - 1], k - 1), p(XS[i], k - 1), p(XS[i], k), p(XS[i - 1], k)]; if (s > 0) q.reverse(); A(q, { co: k < 9 ? KEEL : k < 10 ? WHITE : SEABLUE, ci: '#E9DFC8', cut: true, sm: 'shell' + s, nl: true }); }
    for (let k = 1; k <= 15; k++) { const [a, b] = [band(0, k - 1), band(0, k)]; A([[0, Yh(0, a), a], [0, Yh(0, b), b], [0, -Yh(0, b), b], [0, -Yh(0, a), a]], { co: k < 9 ? KEEL : k < 10 ? WHITE : SEABLUE, nl: true, ref: [2, 0, 0.6] }); }
    // teak deck with its seams, round the open cockpit; a rim along the edge
    const CK = [1, 4.6, 1.02], dk = XS.concat([CK[0], CK[1]]).sort((a, b) => a - b).filter((x, i, l) => !i || x - l[i - 1] > 1e-6), inn = (x) => (x > CK[0] && x < CK[1] ? CK[2] : 0); decking(A, dk, zd, (x) => hb(x) - 0.02, { co: '#CBAA78', mt: MATTE, sm: 'deck', nl: true }, inn);
    for (const s of [1, -1]) { for (let j = 1; j < 14; j++) { const y = 0.15 * j; for (let i = 1; i < dk.length; i++) { const [a, b] = [dk[i - 1], dk[i]]; if (y > Math.min(hb(a), hb(b)) - 0.1 || y < inn((a + b) / 2)) continue; A([[a, s * y - 0.008, zd(a) + 0.006], [b, s * y - 0.008, zd(b) + 0.006], [b, s * y + 0.008, zd(b) + 0.006], [a, s * y + 0.008, zd(a) + 0.006]], { co: '#7A5F3F', nl: true, cut: true, ref: [a, 0, -9] }); } } tube(XS.filter((x, i) => i % 2 === 0 && x < 14.95).map((x) => [x, s * (hb(x) - 0.03), zd(x) + 0.03]), 0.035, { co: TEAK, cut: true }, 6, 1); }
    // the cockpit: floor, benches, coaming, wheel on its pedestal
    { const c = { n: 7 }, [a, b, w] = CK, z0 = 0.5; A([[a, -w, z0], [b, -w, z0], [b, w, z0], [a, w, z0]], { n: 7, co: TEAK, ref: [2, 0, 0], mt: MATTE }); for (const s of [1, -1]) { A([[a, s * w, z0], [b, s * w, z0], [b, s * w, 1.24], [a, s * w, 1.24]], { n: 7, co: WHITE, ref: [2, 3 * s, 1] }); rbox([a + 1.4, Math.min(s * 0.55, s * w), z0], [b, Math.max(s * 0.55, s * w), 0.95], 0.04, { n: 7, co: WHITE }, '2-'); for (const x of [a + 1.5, a + 2.6]) rbox([x, Math.min(s * 0.58, s * 0.98), 0.95], [x + 1, Math.max(s * 0.58, s * 0.98), 1.05], 0.05, { n: 7, co: '#3E5C6E' }, '2-', 2); rbox([a - 0.1, s * (w + 0.07) - 0.09, 1.16], [b + 0.3, s * (w + 0.07) + 0.09, 1.46], 0.07, { n: 7, co: WHITE }, '2-', 2); }
      for (const x of [a, b]) A([[x, -w, z0], [x, w, z0], [x, w, 1.24], [x, -w, 1.24]], { n: 7, co: WHITE, ref: [x < 2 ? 0 : 9, 0, 1] });
      turned([1.75, 0, 0], 2, [[z0, 0.17], [z0 + 0.06, 0.11], [1.3, 0.08], [1.42, 0.12], [1.52, 0.1], [1.56, 0]], { n: 7, co: WHITE }, 14); const wc = [1.55, 0, 1.36], R = 0.58, rim = steps(0, 28, 28).map((i) => { const t = i / 14 * Math.PI; return [wc[0], R * Math.cos(t), wc[2] + R * Math.sin(t)]; }); tube(rim, 0.022, { n: 7, co: ALU }, 8, 1); for (let i = 0; i < 6; i++) bar(wc, rim[Math.round(i * 28 / 6)], 0.012, { n: 7, co: ALU }); rod(wc, 0, 1.5, 1.7, 0.05, { n: 7, co: ALU }, 10); }
    // the deckhouse, higher in the middle and lower towards the bow, with windows, hatches and handrails
    { const h = (p) => { const t = clamp((p[0] - 4.9) / 5.6), e = (p[2] - 1.15) / 0.75; return [p[0] - 0.2 * e * t * t, p[1] * (1 - 0.42 * t * t) * (1 - 0.12 * Math.max(0, e)), 1.15 + (p[2] - 1.15) * (1 - 0.45 * t * t) + 0.1 * t]; }, c = { n: 6, co: WHITE, cut: true };
      for (let i = 0; i < 7; i++) rbox([4.9 + i * 0.8, -1.42, 1.15], [5.7 + i * 0.8, 1.42, 1.9], 0.2, c, '2-' + (i ? '0-' : '') + (i < 6 ? '0+' : ''), 3, h);
      for (const s of [1, -1]) { for (const [a, b] of [[5.3, 6.4], [6.7, 7.8], [8.1, 9.2]]) for (let i = 0; i < 4; i++) { const u = a + (b - a) * i / 4, v = a + (b - a) * (i + 1) / 4; A([[u, s * 1.435, 1.36], [v, s * 1.435, 1.36], [v, s * 1.435, 1.68], [u, s * 1.435, 1.68]].map(h), { n: 6, co: INK, nl: true, cut: true, ref: h([u, 0, 1.4]) }); } tube(steps(5.4, 9.2, 5).map((x) => h([x, s * 1.02, 2.0])), 0.02, { n: 6, co: TEAK, cut: true }, 6, 1); }
      for (const [x, w] of [[7, 0.28], [9.4, 0.24]]) { const z = h([x, 0, 1.9])[2]; rbox([x - w, -w, z], [x + w, w, z + 0.05], 0.02, { n: 6, co: ALU, cut: true }); rbox([x - w + 0.04, -w + 0.04, z + 0.03], [x + w - 0.04, w - 0.04, z + 0.07], 0.02, { n: 6, co: INK, cut: true }); }
      A([[4.885, -0.33, 1.2], [4.885, 0.33, 1.2], [4.885, 0.33, 1.82], [4.885, -0.33, 1.82]], { n: 6, co: TEAK, cut: true, ref: [6, 0, 1.5] }); }
    // mast, spreaders, boom, wires
    const M = [8.65, 0], TOP = 19.6, oval = (z, k) => steps(0, 16, 16).map((i) => { const t = i / 8 * Math.PI; return [M[0] + 0.125 * k * Math.cos(t), 0.08 * k * Math.sin(t), z]; }); loft([oval(1.6, 1), oval(16.5, 1), oval(TOP, 0.65)], { n: 1, co: ALU }); A(oval(TOP, 0.65).slice(0, -1), { n: 1, co: ALU, nl: true, ref: [M[0], 0, 0] });
    for (const s of [1, -1]) { let p = [8.35, s * (hb(8.3) - 0.12), zd(8.3)]; for (const [z, w] of [[7.6, 1.05], [13.2, 0.8]]) { const q = [8.38, s * w, z + 0.05]; bar([M[0], s * 0.05, z], q, 0.03, { n: 1, co: ALU }); bar(p, q, 0.009, { n: 1, co: LEAD }); p = q; } bar(p, [M[0], s * 0.04, 19.1], 0.009, { n: 1, co: LEAD }); bar([8, s * (hb(8) - 0.15), zd(8)], [M[0], s * 0.05, 7.5], 0.009, { n: 1, co: LEAD }); }
    bar([14.75, 0, zd(14.7) + 0.1], [8.8, 0, 19.1], 0.014, { n: 5, co: LEAD }); bar([0.15, 0, zd(0) + 0.05], [8.6, 0, 19.5], 0.014, { n: 5, co: LEAD }); turned([14.72, 0, 0], 2, [[zd(14.7), 0.08], [zd(14.7) + 0.12, 0.11], [zd(14.7) + 0.3, 0.11], [zd(14.7) + 0.34, 0.05]], { n: 5, co: LEAD }, 12);
    const ang = 0.2, BM = (d, z) => [M[0] - 0.12 - d * Math.cos(ang), d * Math.sin(ang), z]; loft([0, 5.9].map((d) => steps(0, 14, 14).map((i) => { const t = i / 7 * Math.PI, c = BM(d, 2.75); return [c[0], c[1] + 0.07 * Math.cos(t), c[2] + 0.11 * Math.sin(t)]; })), { n: 4, co: ALU }); A(steps(0, 13, 13).map((i) => { const t = i / 7 * Math.PI, c = BM(5.9, 2.75); return [c[0], c[1] + 0.07 * Math.cos(t), c[2] + 0.11 * Math.sin(t)]; }), { n: 4, co: LEAD, nl: true, ref: BM(3, 2.75) }); bar(BM(1.6, 2.7), [M[0] - 0.1, 0, 1.95], 0.025, { n: 4, co: ALU }); bar(BM(4.6, 2.65), [4.3, 0.1, 1.5], 0.015, { n: 4, co: WHITE });
    // the sails: curved sheets, with the belly to port and the seams and battens drawn on them
    const sail = (n, co, P, seams) => { const NU = 14, NV = 22, o = { n, co, ci: co, tag: 1, mt: MATTE }; loft(steps(0, 1, NV).map((v) => steps(0, 1, NU).map((u) => P(u, v))), o); for (const v of seams) { const L = steps(0, 1, NU).map((u) => [P(u, v), P(u, v + 0.0028)]); for (let i = 1; i <= NU; i++) for (const d of [0.012, -0.012]) A([L[i - 1][0], L[i][0], L[i][1], L[i - 1][1]].map(([x, y, z]) => [x, y + d, z]), { n, co: '#B9B4A4', nl: true, tag: 1, ref: [L[i][0][0], L[i][0][1] - d * 99, L[i][0][2]] }); } };
    const curve = (a, b, u, belly) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, k = belly * l * Math.sin(Math.PI * Math.pow(u, 0.75)); return [a[0] + (b[0] - a[0]) * u - (a[1] - b[1]) / l * k * -1 * 0, a[1] + (b[1] - a[1]) * u + k, a[2] + (b[2] - a[2]) * u]; };
    sail(2, '#F4F1E7', (u, v) => { const z = 2.95 + 16.2 * v, a = [M[0] - 0.14, 0, z], c = 5.7 * (1 - v) + 0.95 * Math.sin(Math.PI * Math.pow(v, 0.9)) * 0.9 + 0.12, t = ang + 0.12 * v; return curve(a, [a[0] - c * Math.cos(t), c * Math.sin(t), z - 0.02 * u], u, 0.085); }, [0.12, 0.26, 0.4, 0.54, 0.68, 0.82]);
    sail(3, '#E9DFC8', (u, v) => { const l = (w) => [14.6 - 5.75 * w, 0, 1.95 + 16.4 * w], a = l(v), c = [6.9, 1.75, 2.45], h = l(1), e = c.map((q, k) => q + (h[k] - q) * v); return curve(a, e, u, 0.1); }, [0.14, 0.3, 0.46, 0.62, 0.78]); bar([6.9, 1.75, 2.45], [4.4, 1.62, 1.45], 0.014, { n: 3, co: '#3E5C6E', tag: 1 });
    // on deck: winches, guard rails, pulpit, and the flag at the stern
    for (const s of [1, -1]) { for (const x of [3.3, 4.6]) turned([x, s * 1.42, 0], 2, [[zd(x), 0.12], [zd(x) + 0.05, 0.11], [zd(x) + 0.08, 0.075], [zd(x) + 0.18, 0.07], [zd(x) + 0.23, 0.095], [zd(x) + 0.26, 0]], { co: ALU }, 12); const P = [0.4, 2, 3.8, 5.6, 7.4, 9.2, 11, 12.6, 13.9]; P.forEach((x, i) => { const e = (q, z) => [q, s * (hb(q) - 0.1), zd(q) + z]; bar(e(x, 0), e(x, 0.62), 0.013, { co: ALU }); if (i) for (const z of [0.32, 0.61]) bar(e(P[i - 1], z), e(x, z), 0.007, { co: ALU }); }); bar([13.9, s * (hb(13.9) - 0.1), zd(13.9) + 0.62], [14.9, 0, zd(14.9) + 0.68], 0.014, { co: ALU }); bar([0.4, s * (hb(0.4) - 0.1), zd(0.4) + 0.62], [0.15, s * 0.5, zd(0) + 0.62], 0.014, { co: ALU }); bar([0.15, s * 0.5, zd(0)], [0.15, s * 0.5, zd(0) + 0.62], 0.014, { co: ALU }); }
    // under water: keel with its bulb, rudder, propeller on its shaft
    wing(S, A, [[8.5, 1.7, 0.13, -2.35], [8.7, 2.2, 0.15, -0.55]], { n: 8, co: LEAD }); loft(steps(0, 1, 14).map((u) => { const c = (1 - Math.cos(Math.PI * u)) / 2, r = 0.27 * Math.pow(Math.max(0, Math.sin(Math.PI * u)), 0.8) * (1.12 - 0.35 * c); return steps(0, 16, 16).map((i) => { const t = i / 8 * Math.PI; return [9.25 - 3.4 * c, r * Math.cos(t), -2.36 + r * Math.sin(t)]; }); }), { n: 8, co: '#3A4650' });
    wing(S, A, [[1.5, 0.45, 0.06, -1.95], [1.75, 0.8, 0.09, 0]], { n: 9, co: SEABLUE }); { const c = [3.1, 0, -0.98]; bar([3, 0, -1], [4.9, 0, -0.3], 0.025, { n: 11, co: ALU }); bar([3.3, 0, -0.9], [3.4, 0, -0.45], 0.03, { n: 11, co: LEAD }); screw(S, c, 0.27, 11, 3); }
    // below deck: engine under the steps, then galley, table with settees, and the berths in the bow
    { const zf = -0.38, W0 = { n: 12 }, w = (x, z) => Yh(x, z) - 0.06; rbox([4.75, -0.3, -0.34], [5.75, 0.3, 0.2], 0.08, { n: 10, co: '#C9A24A' }); for (let i = 0; i < 4; i++) rod([4.95 + i * 0.2, 0, 0], 2, 0.18, 0.34, 0.07, { n: 10, co: '#8E9CA5' }, 10); rod([0, 0, -0.1], 0, 4.62, 4.76, 0.22, { n: 10, co: '#5C6B75' }, 16);
      const xs = steps(5.9, 12.6, 8); for (let i = 1; i < xs.length; i++) { const [a, b] = [xs[i - 1], xs[i]], y = (x) => Math.max(0.1, w(x, zf)); A([[a, -y(a), zf], [b, -y(b), zf], [b, y(b), zf], [a, y(a), zf]], { n: 12, co: '#B98F5C', ref: [a, 0, -3], nl: true, mt: MATTE }); }
      // furniture follows the hull: every section of a box is cut off at the planking
      const box = (a, b, c, d, e, f, co) => { const sg = Math.sign(c + d), [i, o] = [Math.min(Math.abs(c), Math.abs(d)), Math.max(Math.abs(c), Math.abs(d))], mid = c * d < 0, zs = steps(e, f, f - e > 0.3 ? 4 : 1), y = (x, z) => (mid ? d : sg * Math.max(i + 0.02, Math.min(o, w(x, z) - 0.04))), l = mid ? c : sg * i, xs = steps(a, b, 3), ref = [(a + b) / 2, mid ? 0 : (l + sg * (i + 0.15)) / 2, (e + f) / 2], q = Object.assign({ co, ref }, W0);
        for (let k = 1; k < 4; k++) { const [u, v] = [xs[k - 1], xs[k]]; A([[u, l, e], [v, l, e], [v, l, f], [u, l, f]], Object.assign({ nl: true }, q)); A([[u, l, f], [v, l, f], [v, y(v, f), f], [u, y(u, f), f]], Object.assign({ nl: true }, q)); for (let j = 1; j < zs.length; j++) A([[u, y(u, zs[j - 1]), zs[j - 1]], [v, y(v, zs[j - 1]), zs[j - 1]], [v, y(v, zs[j]), zs[j]], [u, y(u, zs[j]), zs[j]]], Object.assign({ nl: true }, q)); }
        for (const x of [a, b]) A([[x, l, e]].concat(zs.map((z) => [x, y(x, z), z]), [[x, l, f]]), q); };
      box(5.95, 7.6, 0.95, 1.75, zf, 0.5, '#E9DFC8'); box(5.95, 7.6, 0.93, 1.77, 0.5, 0.55, '#8A6E4B'); box(6.3, 6.8, 1.15, 1.55, 0.54, 0.6, '#5C6B75'); box(5.95, 7, -1.7, -1, zf, 0.45, '#A97B4B'); box(7.9, 10.2, 1, 1.75, zf, 0.05, '#B98F5C'); box(7.9, 10.2, 1, 1.7, 0.05, 0.17, '#C9A24A'); box(7.9, 10.2, -1.65, -1, zf, 0.05, '#B98F5C'); box(7.9, 10.2, -1.62, -1, 0.05, 0.17, '#C9A24A'); box(8.95, 9.9, -0.4, 0.4, 0.28, 0.33, '#8A5E38'); box(9.35, 9.5, -0.07, 0.07, zf, 0.3, '#8A5E38');
      const vb = steps(10.9, 13.4, 5); for (let i = 1; i < 6; i++) { const [a, b] = [vb[i - 1], vb[i]], y = (x) => Math.max(0.12, w(x, 0.25)); A([[a, -y(a), 0.25], [b, -y(b), 0.25], [b, y(b), 0.25], [a, y(a), 0.25]], { n: 12, co: '#C9A24A', ref: [a, 0, -3], nl: true }); } A([[10.9, -w(10.9, 0.2), 0.25], [10.9, w(10.9, 0.2), 0.25], [10.9, w(10.9, 0) * 0.9, zf], [10.9, -w(10.9, 0) * 0.9, zf]], { n: 12, co: '#B98F5C', ref: [13, 0, 0] });
      for (const x of [10.6]) A([[x, 0.35, zf], [x, w(x, 0), zf + 0.3], [x, w(x, 1), 1.2], [x, 0.35, 1.3]], { n: 12, co: '#D9C7A0' }); }
    // peeled: the deckhouse, the deck forward of the cockpit, and the near side from there to the bow
    S.cut(2, (x, y, z) => x > 4.7 && (y < -0.01 || z > zd(x) - 0.12) && x < 14.2);
    return S.done({ 1: [8.7, -0.1, 12], 2: [6.4, 0.7, 8], 3: [10.6, 1.1, 6], 4: [4.6, 0.8, 2.86], 5: [11.8, 0, 10], 6: [8, -1.4, 1.6], 7: [2.4, -1.1, 1.35], 8: [7.6, -0.2, -2.35], 9: [1.3, -0.1, -1.1], 10: [5.2, -0.3, 0], 11: [3.05, -0.1, -0.95], 12: [9.2, -1.3, 0.17] },
      { maxPeel: 2, home: { yaw: 0.98, pitch: 0.2 }, T: S.W(7.5, 0, 8), D: 1500, fw: 250, fh: 310, form: { Y: Yh, aft: () => 0, stem: () => 15, T: 0, B: 4.3 }, narrow: { yaw: 0.8, pitch: 0.24, fw: 200, fh: 316 } });
  }
