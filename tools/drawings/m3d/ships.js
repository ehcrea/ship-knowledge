// The first four whole ships in 3D, in metres: x forward from the stern, y to port, z up.
(window.SK3D = window.SK3D || {}).ships = (K) => {
  const { INK, KEEL, MATTE, METAL, PALE, SEABLUE, builder, clamp, cross, decking, gear, norm, panes, plating, screw, shapes, soft, steps, sub, wing, yard } = K;
  // ---------------- the bulk carrier, in metres: x forward from the transom, y to port, z up from the keel. A Panamax type
  // ship, 229 m long and 32.2 m wide. Everything in the hull goes through P, so the holds follow the plating at the ends.
  function bulk() {
    const DP = 20, FC = 22.8, H = 16.1, HJ = H - 0.1, WLZ = 14.2, X0 = 114, LO = 40, HI = 202, NH = 7, HL = (HI - LO) / NH, XA = 16, XF = 207;
    const W = (x, y, z) => [y, z, x - X0];
    // Spread apart: how far each part moves, in ship axes (forward, port, up).
    const EXB = { 1: [0, 0, 14], 6: [0, 0, 20], 7: [0, 0, 34], 13: [-16, 0, 14], 11: [0, 0, 9], 9: [-14, 0, 0], 10: [-26, 0, 0], 12: [16, 0, 0], 15: [0, 0, 6] };
    const exOf = (o) => { const d = EXB[o.host || o.n] || [0, 0, 0]; return [d[1], d[2], d[0]]; };
    const { polys, add } = builder(exOf);
    const A = (pts, o) => { const w = []; for (const p of pts) w.push([p[1], p[2], p[0] - X0]); add(w, o, o.ref ? W(o.ref[0], o.ref[1], o.ref[2]) : null); };
    const { rbox, rod, turned, loft, tube } = shapes(A, W);
    const IN = '#B9C3C8', TANKC = '#C9D9E2', HOLDC = '#D9D2C1', DECK = '#8C979D', WHITE = '#ECEAE3', GL = '#22323D', RED = '#7A2E1F', BLUE = '#1C3A4F', STEEL = '#5C6B75', DARK = '#3A4650', ORANGE = '#E8762B', RAIL = '#D5D2C8';
    const clamp = (a) => Math.max(0, Math.min(1, a)), sm = (a) => { a = clamp(a); return a * a * (3 - 2 * a); };

    // ---- the hull form: half breadth Y(x, z) between the stern line aft(z) and the stem line stem(z)
    const ent = (z) => (z < 11 ? 219 + 2.5 * sm(z / 11) : 221.5 + 7.5 * Math.pow((z - 11) / 12.9, 1.9));
    const be = (z) => 1 - Math.pow((z - 5.7) / (z < 5.7 ? 5.72 : 4.9), 2), stem = (z) => Math.max(ent(z), be(z) > 0 ? 219.5 + 8 * Math.sqrt(be(z)) : 0);
    const aft = (z) => (z < 9.6 ? 9.5 + 3.5 * Math.pow(1 - Math.min(1, z / 3), 2) : z < 12 ? 9.5 * (1 - (z - 9.6) / 2.4) : 0);
    const yAft = (z) => (z < 9.6 ? (0.4 + Math.exp(-Math.pow((z - 4.6) / 1.3, 2))) * (1 - sm(z - 8.6)) : z < 12 ? 0 : 13.8 * Math.pow(1 - Math.pow(1 - clamp((z - 12) / 8), 2.4), 0.6));
    function Y(x, z) {
      const h = Math.min(1, z / DP), xb = 180 + 10 * h, xr = 80 - 34 * Math.min(1, z / 16);
      if (x > xb) {
        const s = clamp((x - xb) / (ent(z) - xb)), m = H * Math.pow(1 - Math.pow(s, 1.9 + 0.8 * h), 0.95 - 0.42 * h);
        const b = 2.9 * Math.pow(Math.max(0, be(z) - Math.pow(Math.max(0, x - 219.5) / 8, 2)), 0.62) * sm((x - 203) / 12);
        return Math.cbrt(m * m * m + b * b * b);
      }
      if (x < xr) {
        const s = clamp((x - aft(z)) / (xr - aft(z))), w = sm((z - 2) / 9), a = yAft(z);
        return a + (H - a) * ((1 - w) * sm(s) + w * (1 - Math.pow(1 - s, 3.2)));
      }
      return H;
    }
    // a point of the ship at station x, from the point (y, z) of the midship section. The hatches stay straight.
    const P = (x, y, z) => [x, z >= DP - 1e-6 && Math.abs(y) < 9.1 ? y : y / H * Y(x, z), z];
    const BASE = [[0, 0], [4.5, 0], [9, 0]]; for (let i = 0; i <= 6; i++) { const a = i / 6 * Math.PI / 2; BASE.push([H - 2.6 + 2.6 * Math.sin(a), 2.6 - 2.6 * Math.cos(a)]); }
    for (const z of [3.6, 4.6, 5.8, 7, 8.2, 9.1, 9.6, 10, 10.4, 10.8, 11.4, 12, 12.12, 12.5, 13.2, WLZ, WLZ + 0.35, 16, 18, DP]) BASE.push([H, z]);
    const HB = []; for (let i = 0; i <= NH; i++) HB.push(LO + i * HL);
    // stations: columns that run out to the stern line and to the stem, closer together towards the ends, and straight ones between
    const STA = [], NA = 10, NF = 17;
    for (let i = NA; i > 0; i--) { const u = 1 - Math.pow(1 - i / NA, 1.6); STA.push((z) => XA - u * (XA - aft(z))); }
    const MID = [XA]; for (let x = XA + 3; x < LO - 1; x += 3) MID.push(x);
    for (let h = 0; h < NH; h++) { const n = h === 0 ? 6 : h === 1 ? 4 : h === NH - 1 ? 5 : 1; for (let j = 0; j < n; j++) MID.push(HB[h] + HL * j / n); } MID.push(HI, HI + 2.5);
    for (const x of MID) STA.push(() => x);
    const F0 = STA.length; for (let i = 0; i <= NF; i++) { const u = 1 - Math.pow(1 - i / NF, 1.7); STA.push((z) => XF + u * (stem(z) - XF)); }
    const pt = (i, k) => P(STA[i](BASE[k][1]), BASE[k][0], BASE[k][1]), mir = (q) => q.map(([x, y, z]) => [x, -y, z]);
    // a strip of plating between two stations: port then starboard, outer side by the winding
    const strip = (q, o) => { A(q.slice().reverse(), o); A(mir(q), o); };
    const area = (q) => { let s = [0, 0, 0]; for (let i = 1; i < q.length - 1; i++) { const c = cross(sub(q[i], q[0]), sub(q[i + 1], q[0])); s = s.map((v, k) => v + c[k]); } return Math.hypot(...s); };

    // shell, with the bulb as part 12, and the plates that close it aft: the end of the skeg and the transom
    const shellC = (z) => (z < WLZ - 0.1 ? RED : z < WLZ + 0.2 ? '#D9D6CC' : BLUE), LAST = BASE.length - 1;
    for (let i = 1; i < STA.length; i++) for (let k = 0; k < LAST; k++) {
      const q = [pt(i - 1, k), pt(i, k), pt(i, k + 1), pt(i - 1, k + 1)]; if (area(q) < 1e-4) continue;
      strip(q, { n: i > F0 + 5 && BASE[k][1] < 10.3 ? 12 : 0, co: shellC(BASE[k][1]), ci: IN, cut: true, sm: 'shell', lim: 0.4 });
    }
    for (let k = 0; k < LAST; k++) { const a = pt(0, k), b = pt(0, k + 1), q = [a, b, [b[0], -b[1], b[2]], [a[0], -a[1], a[2]]]; if (area(q) > 1e-3) A(q, { co: shellC(BASE[k][1]), ci: IN, ref: [30, 0, 12], sm: 'transom' }); }
    // decks outside the hold area, in halves
    const deckHalf = (xa, xb, z, o) => {
      const a = [xa, Y(xa, z), z], b = [xb, Y(xb, z), z];
      for (const sg of [1, -1]) { const q = [[xa, 0, z], [xb, 0, z], [xb, b[1] * sg, z], [xa, a[1] * sg, z]]; if (area(q) > 1e-3) A(q, Object.assign({ co: DECK, ci: IN, ref: [(xa + xb) / 2, 0, z - 5] }, o)); }
    };
    for (let i = 1; i < STA.length; i++) { const a = STA[i - 1](DP), b = STA[i](DP); if (b <= LO + 1e-6 || a >= HI - 1e-6) deckHalf(a, b, DP, {}); }
    // forecastle: sides, deck, bulwark round the stem and the aft wall with its doors
    const FCN = { n: 11 }, D11 = '#7E8F88';
    for (let i = F0 + 1; i < STA.length; i++) {
      const zs = [DP, 21.4, FC].concat(i > F0 + 4 ? [FC + 1.1] : []), f = (j, z) => { const x = STA[j](z); return [x, Y(x, z), z]; };
      for (let k = 1; k < zs.length; k++) { const q = [f(i - 1, zs[k - 1]), f(i, zs[k - 1]), f(i, zs[k]), f(i - 1, zs[k])]; if (area(q) > 1e-4) strip(q, { n: 11, co: BLUE, ci: k > 2 ? WHITE : IN, sm: 'shell', lim: 0.4 }); }
      deckHalf(STA[i - 1](FC), STA[i](FC), FC, { n: 11, co: D11 });
    }
    { const a = Y(XF, DP), b = Y(XF, FC); A([[XF, a, DP], [XF, b, FC], [XF, -b, FC], [XF, -a, DP]], { n: 11, co: WHITE, ci: IN, ref: [215, 0, 21] });
      for (const y of [-6, 6]) A([[XF - 0.05, y - 0.45, DP + 0.2], [XF - 0.05, y + 0.45, DP + 0.2], [XF - 0.05, y + 0.45, DP + 2.1], [XF - 0.05, y - 0.45, DP + 2.1]], { n: 11, co: STEEL, nl: true, ref: [215, y, 21] }); }

    const { bar, cyl, slab, rail, stairs, winch, bollard, fairlead, mushroom } = gear(A, { rbox, turned }, Y);
    // ---- the cargo area, hold by hold
    const CUT = { cut: true };
    for (let h = 0; h < NH; h++) {
      const a = HB[h], b = HB[h + 1], xm = (a + b) / 2, ha = a + 2.7, hb = b - 2.7, xs = MID.filter((x) => x >= a - 1e-6 && x <= b + 1e-6);
      for (let i = 1; i < xs.length; i++) {
        const c = xs[i - 1], d = xs[i], q = (y0, z0, y1, z1) => [P(c, y0, z0), P(d, y0, z0), P(d, y1, z1), P(c, y1, z1)];
        strip(q(9, DP, H, DP), { co: DECK, ci: IN, ref: [xm, 0, 10], cut: true });
        // tank top, hopper and topside tank slopes, duct keel
        strip(q(0, 1.9, 8.6, 1.9), { n: 14, co: '#A9B3B8', ci: TANKC, ref: [xm, 0, 0], cut: true });
        for (const sg of [1, -1]) {
          const m = (p) => p.map(([x, y, z]) => [x, y * sg, z]);
          A(m(q(8.6, 1.9, HJ, 7.6)), { n: 4, co: HOLDC, ci: TANKC, ref: [xm, 15 * sg, 3], cut: true });
          A(m(q(HJ, 14.8, 9, DP)), { n: 3, co: HOLDC, ci: TANKC, ref: [xm, 15 * sg, 19], cut: true });
          A(m(q(1, 0, 1, 1.9)), { n: 17, co: '#AEBAC1', ref: [xm, 0, 0.9] });
        }
      }
      for (const [x0, x1] of [[a, ha], [hb, b]]) strip([[x0, 0, DP], [x1, 0, DP], [x1, 9, DP], [x0, 9, DP]], { co: DECK, ci: IN, ref: [xm, 0, 10], cut: true });
      // hatch coaming with its top bar and brackets
      const CO = { n: 15, co: STEEL, ci: DECK, ref: [xm, 0, 20.8] }, zc = DP + 1.7;
      for (const sg of [1, -1]) {
        A([[ha, 9 * sg, DP], [hb, 9 * sg, DP], [hb, 9 * sg, zc], [ha, 9 * sg, zc]], CO);
        A([[ha - 0.35, 9 * sg, zc], [hb + 0.35, 9 * sg, zc], [hb + 0.35, 9.35 * sg, zc], [ha - 0.35, 9.35 * sg, zc]], { n: 15, co: DARK, nl: true, ref: [xm, 0, 18] });
        for (let j = 0; j <= 8; j++) { const x = ha + (hb - ha) * j / 8; A([[x, 9 * sg, DP], [x, 9.7 * sg, DP], [x, 9.3 * sg, zc], [x, 9 * sg, zc]], { n: 15, co: STEEL }); }
      }
      for (const x of [ha, hb]) {
        A([[x, -9, DP], [x, 9, DP], [x, 9, zc], [x, -9, zc]], CO); const e = x < xm ? -1 : 1;
        for (let j = -4; j <= 4; j++) A([[x, j * 2, DP], [x + e * 0.6, j * 2, DP], [x + e * 0.25, j * 2, zc], [x, j * 2, zc]], { n: 15, co: STEEL });
      }
      // hatch cover: two side-rolling panels with stiffeners and wheels
      const c0 = ha - 0.3, c1 = hb + 0.3, slope = (p) => [p[0], p[1], p[2] - Math.abs(p[1]) * 0.045], CV = { n: 1, co: '#4A5A66', tag: 1 };
      for (const sg of [1, -1]) {
        const y0 = sg > 0 ? 0.04 : -9.4, y1 = sg > 0 ? 9.4 : -0.04;
        rbox([c0, y0, zc + 0.45], [c1, y1, zc + 1.45], 0.14, CV, '2-', 1, slope);
        for (let j = 0; j < 6; j++) { const x = c0 + (c1 - c0) * (j + 0.5) / 6; slab([x - 0.09, y0 + 0.3, zc + 1.4], [x + 0.09, y1 - 0.3, zc + 1.6], { n: 1, co: '#3F4C56', tag: 1 }, slope); }
        for (const x of [c0 + 0.9, c1 - 0.9]) for (const y of [2, 8.4]) cyl([0, sg * y, zc + 0.35], 0, (x < xm ? c0 : c1) - 0.14, (x < xm ? c0 : c1) + 0.14, 0.33, { n: 1, co: '#2B353D', tag: 1 }, 9);
      }
      // side frames with their brackets
      for (let j = 0; j < 7; j++) for (const sg of [1, -1]) {
        const x = a + (j + 0.5) * HL / 7, F = (y, z) => { const p = P(x, y, z); return [p[0], p[1] * sg, z]; }, o = { n: 16, co: '#566672', cut: true };
        A([F(HJ, 7.6), F(HJ, 9.4), F(H - 0.65, 9.4), F(H - 1.5, 6.46)], o); A([F(HJ, 9.4), F(HJ, 13), F(H - 0.65, 13), F(H - 0.65, 9.4)], o); A([F(HJ, 13), F(HJ, 14.8), F(H - 1.5, 15.9), F(H - 0.65, 13)], o);
      }
      // ore in every other hold, as it is loaded at sea
      if (h % 2) {
        const N = 8, M = 7, zt = (u, v) => 1.9 + 5.6 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.6)) * Math.max(0, 1 - v * v), 0.8), g = (i, j) => { const u = i / N * 2 - 1, v = j / M; return P(a + 1.3 + (HL - 2.6) * i / N, 8.5 * v, zt(u, v)); };
        for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) for (const sg of [1, -1]) { const q = [g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)].map(([x, y, z]) => [x, y * sg, z]); A(q, { n: 2, co: '#8A6E4B', ref: [xm, 0, -20], nl: true, cut: true, sm: 'ore' + h }); }
      }
      // on deck beside the hatch: air pipes of the wing tanks, access hatches, pipes along the coaming
      for (const sg of [1, -1]) {
        for (const x of [a + 1.2, b - 5]) { const y = sg * 14.2 * Math.min(1, Y(x, DP) / H); tube([[x, y, DP], [x, y, DP + 0.75], [x + 0.25, y, DP + 1], [x + 0.5, y, DP + 0.75]], 0.13, Object.assign({ co: RAIL }, CUT), 6, 1); }
        slab([xm - 0.5, sg * 12.4 - 0.5, DP], [xm + 0.5, sg * 12.4 + 0.5, DP + 0.6], Object.assign({ co: STEEL }, CUT));
        cyl([0, sg * 10.5, DP + 0.4], 0, a, b, 0.16, Object.assign({ co: sg > 0 ? '#A9B4BA' : '#7F8F6A' }, CUT), 8);
      }
      // cross deck: ventilators and the way down into the hold
      for (const sg of [1, -1]) { mushroom(a + 1.3, sg * 6.5, DP, 0.42, CUT); slab([a + 0.7, sg * 3 - 0.55, DP], [a + 1.8, sg * 3 + 0.55, DP + 0.75], Object.assign({ co: STEEL }, CUT)); }
    }
    // rails along the main deck, following the deck edge
    for (const sg of [1, -1]) { const e = (x) => [x, sg * (Y(x, DP) - 0.15), DP]; rail(MID.filter((x) => x >= LO).concat([XF - 0.3]).map(e), CUT, 3.8); rail([0.3, 3, 7, 12, 18, 26, 33, LO].map(e), {}, 2.4); }
    rail([[0.25, -(Y(0.3, DP) - 0.15), DP], [0.25, Y(0.3, DP) - 0.15, DP]], {}, 2.4);
    // transverse bulkheads, the ends of the wing tanks, and floors in the double bottom
    const half = (pts, x, sg) => pts.map(([y, z]) => { const p = P(x, y, z); return [x, p[1] * sg, z]; });
    for (const x of HB) for (const sg of [1, -1]) {
      A(half([[0, 1.9], [8.6, 1.9], [HJ, 7.6], [HJ, 9.6], [HJ, 12], [HJ, 14.8], [9, DP], [0, DP]], x, sg), { n: 5, co: '#A7B8C2', cut: true });
      if (x === LO || x === HI) {
        A(half([[8.6, 1.9], [HJ, 7.6], [HJ, 4.6], [H - 0.2, 1.9]], x, sg), { n: 4, co: TANKC, cut: true });
        A(half([[H, 14.8], [9, DP], [H, DP]], x, sg), { n: 3, co: TANKC, cut: true });
      }
    }
    const BIL = BASE.filter((q) => q[1] < 1.9).slice(3), IB = Math.min(...BASE.filter((q) => q[1] >= 1.9).map((q) => q[0]));
    for (let i = 0; i <= 42; i++) for (const sg of [1, -1]) A(half([[0, 0], ...BIL, [IB - 0.1, 1.9], [0, 1.9]], LO + i * (HI - LO) / 42, sg), { n: 14, co: '#CFD8DC', cut: true });

    // ---- engine room: main engine with its cylinders, and the shaft
    rbox([27.5, -1.8, 3.4], [38.8, 1.8, 6.4], 0.3, { n: 8, co: '#5C6B75' }); rbox([27.8, -2, 6.4], [38.5, 2, 11.4], 0.3, { n: 8, co: '#6C7A84' });
    for (let i = 0; i < 5; i++) rod([29.2 + i * 2, 0, 0], 2, 11.4, 13.2, 0.8, { n: 8, co: '#A9B4BA', mt: METAL }, 20);
    rod([0, 2.6, 12], 0, 28, 38.2, 0.7, { n: 8, co: '#B4C8D3', mt: METAL }, 20);
    rod([0, 0, 4.6], 0, 9.2, 27.6, 0.4, { n: 8, co: '#8C979D', mt: METAL }, 16);

    // ---- under the stern. Propeller: hub with its cap and four twisted blades
    turned([0, 0, 4.6], 0, [[5.9, 0], [6.1, 0.35], [6.6, 0.62], [7.2, 0.78], [9.5, 0.95]], { n: 9, co: '#A07F4C' }, 24);
    for (let i = 0; i < 4; i++) {
      const a0 = Math.PI / 4 + i * Math.PI / 2, NR = 8, NC = 4;
      loft(Array.from({ length: NR + 1 }, (_, j) => {
        const u = j / NR, r = 0.6 + 2.95 * u, th = Math.atan2(4.9, 2 * Math.PI * r), c = (0.75 + 1.75 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.12 + 0.82 * u)), 0.8)) * Math.sqrt(Math.max(0.02, 1 - Math.pow(u, 7)));
        return Array.from({ length: NC + 1 }, (_, k) => { const s = (k / NC - 0.5) * c + 0.35 * u * u, q = a0 + s * Math.cos(th) / r; return [7.9 + s * Math.sin(th), r * Math.cos(q), 4.6 + r * Math.sin(q)]; });
      }), { n: 9, co: '#B08D57', ci: '#B08D57' });
    }
    // rudder: a wing section on its horn
    { const sec = (x0, c, w, z) => { const r = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * 2 * Math.PI, s = (1 - Math.cos(a)) / 2, y = w * (1.48 * Math.sqrt(s) - 0.63 * s - 1.76 * s * s + 1.42 * s * s * s - 0.51 * s * s * s * s); r.push([x0 - c * s, a < Math.PI ? y : -y, z]); } return r; };
      const cap = (r, z, o, k) => A(r.slice(0, -1), Object.assign({ nl: true, ref: [r[0][0] - 1, 0, z + k] }, o)), o = { n: 10, co: RED };
      const r0 = sec(5.1, 3.7, 0.9, 1.2), r1 = sec(5.5, 4.6, 1.1, 9.3); loft([r0, r1], o); cap(r0, 1.2, o, 1); cap(r1, 9.3, o, -1);
      const h0 = sec(6, 2, 0.75, 5.6), h1 = sec(6.6, 3.2, 1.15, 10.9); loft([h0, h1], o); cap(h0, 5.6, o, 1); }

    // ---- accommodation: five decks, wheelhouse with wings, windows, rails, stairs and the mast
    const N6 = { n: 6 }, TW = 2.8, x0 = 20, x1 = 33, yh = 11.5, ZB = DP + 5 * TW, win = (p, ref) => A(p, { n: 6, co: GL, nl: true, ref });
    const wx = (x, y, z, w, h, s) => win([[x, y - w / 2, z], [x, y + w / 2, z], [x, y + w / 2, z + h], [x, y - w / 2, z + h]], [x - s, y, z]), wy = (x, y, z, w, h, s) => win([[x - w / 2, y, z], [x + w / 2, y, z], [x + w / 2, y, z + h], [x - w / 2, y, z + h]], [x, y - s, z]);
    for (let t = 0; t < 5; t++) {
      const z = DP + t * TW, zt = z + TW;
      rbox([x0, -yh, z], [x1, yh, zt], 0.2, { n: 6, co: WHITE }, '2-2+', 2);
      slab([x0 - 1.5, -yh - 0.9, zt - 0.09], [x1 + (t < 4 ? 0.25 : 0.9), yh + 0.9, zt + 0.06], { n: 6, co: RAIL }, null, false);
      for (let i = 0; i < 10; i++) wx(x1 + 0.03, -yh + 1.6 + i * (2 * yh - 3.2) / 9, z + 1.15, 0.8, 0.9, 1);
      for (const sg of [1, -1]) {
        for (let i = 0; i < 6; i++) wy(x0 + 2.6 + i * 1.75, sg * (yh + 0.03), z + 1.15, 0.7, 0.9, sg);
        win([[x0 + 0.7, sg * (yh + 0.03), z + 0.2], [x0 + 1.55, sg * (yh + 0.03), z + 0.2], [x0 + 1.55, sg * (yh + 0.03), z + 2.1], [x0 + 0.7, sg * (yh + 0.03), z + 2.1]], [x0 + 1, 0, z]);
        for (const y of [5, 7.6]) wx(x0 - 0.03, sg * y, z + 1.15, 0.7, 0.9, -1);
        const p = zt + 0.06, y = sg * (yh + 0.75);
        rail([[x1, y, p], [x0 - 1.35, y, p], [x0 - 1.35, sg * 4.6, p]], N6, 3);
        stairs([x0 - 0.75, sg * (t % 2 ? 10.9 : 7.3), z + (t ? 0.06 : 0)], [x0 - 0.75, sg * (t % 2 ? 7.3 : 10.9), zt + 0.06], 0.8, { n: 6, co: '#8C979D' });
      }
    }
    rbox([x0 + 3, -8.4, ZB], [x1, 8.4, ZB + 3], 0.25, { n: 6, co: WHITE }, '2-', 2); rbox([x0 + 2.5, -8.9, ZB + 2.95], [x1 + 0.6, 8.9, ZB + 3.15], 0.08, { n: 6, co: RAIL });
    for (let i = 0; i < 11; i++) wx(x1 + 0.03, -7.5 + i * 1.5, ZB + 1.25, 1.28, 1.2, 1);
    for (const sg of [1, -1]) {
      for (let i = 0; i < 6; i++) wy(x0 + 4.4 + i * 1.5, sg * 8.43, ZB + 1.25, 1.25, 1.2, sg);
      for (let i = 0; i < 4; i++) wx(x0 + 2.97, sg * (1.6 + i * 1.7), ZB + 1.25, 1.2, 1.1, -1);
      // bridge wing: floor, front and side screen, and a strut
      const lo = (a, b) => [Math.min(a, b), Math.max(a, b)], [ya, yb] = lo(sg * 8.4, sg * H);
      rbox([x1 - 4, ya, ZB - 0.1], [x1 + 0.6, yb, ZB + 0.1], 0.06, { n: 6, co: RAIL }); rbox([x1 + 0.45, ya, ZB], [x1 + 0.6, yb, ZB + 1.2], 0.05, { n: 6, co: WHITE });
      const [yc, yd] = lo(sg * (H - 0.15), sg * H); rbox([x1 - 4, yc, ZB], [x1 + 0.6, yd, ZB + 1.2], 0.05, { n: 6, co: WHITE }); rail([[x1 - 3.9, sg * 9.3, ZB + 0.1], [x1 - 3.9, sg * (H - 0.2), ZB + 0.1]], N6);
      bar([x1 - 1.5, sg * (yh + 0.1), ZB - 2.4], [x1 - 1.5, sg * (H - 0.8), ZB - 0.1], 0.14, { n: 6, co: WHITE });
    }
    const ZM = ZB + 3.15; rail([[x1 + 0.4, -8.7, ZM], [x1 + 0.4, 8.7, ZM], [x0 + 2.7, 8.7, ZM], [x0 + 2.7, -8.7, ZM], [x1 + 0.4, -8.7, ZM]], N6, 2.4);
    turned([27, 0, 0], 2, [[ZM, 0.5], [ZM + 5, 0.32], [ZM + 8.6, 0.16]], { n: 6, co: WHITE }, 14); for (const sg of [1, -1]) bar([25.2, sg * 1.3, ZM], [27, 0, ZM + 5], 0.1, { n: 6, co: WHITE });
    for (const [z, w] of [[ZM + 3.2, 1.9], [ZM + 5.4, 1.4]]) { rbox([26.8, -1, z], [28.9, 1, z + 0.12], 0.04, { n: 6, co: RAIL }); rod([28.3, 0, 0], 2, z + 0.1, z + 0.6, 0.26, { n: 6, co: STEEL }, 12); rbox([28.15, -w, z + 0.6], [28.45, w, z + 0.9], 0.1, { n: 6, co: WHITE }); }
    bar([27, -2.4, ZM + 7], [27, 2.4, ZM + 7], 0.07, { n: 6, co: WHITE }); for (const y of [-2.3, 2.3]) rod([27, y, 0], 2, ZM + 7, ZM + 8.3, 0.04, { n: 6, co: STEEL }, 6);
    turned([29.5, 5.6, 0], 2, [[ZM, 0.3], [ZM + 0.9, 0.3], [ZM + 1, 0.8], [ZM + 1.7, 1], [ZM + 2.4, 0.8], [ZM + 2.8, 0.4], [ZM + 2.9, 0]], { n: 6, co: WHITE }, 20);

    // ---- casing and funnel, with louvres and the exhaust pipes
    rbox([10.6, -4.2, DP], [18, 4.2, 30], 0.2, { co: WHITE }, '2-', 2);
    for (const sg of [1, -1]) for (let j = 0; j < 6; j++) A([[12, sg * 4.23, 26 + j * 0.45], [16.6, sg * 4.23, 26 + j * 0.45], [16.6, sg * 4.23, 26.25 + j * 0.45], [12, sg * 4.23, 26.25 + j * 0.45]], { co: STEEL, nl: true, ref: [14, 0, 26] });
    rail([[10.8, -4, 30], [10.8, 4, 30], [17.8, 4, 30], [17.8, -4, 30], [10.8, -4, 30]], {}, 2);
    rbox([11.4, -2.9, 30], [17.2, 2.9, 38], 1.4, { n: 7, co: '#B8432C' }, '2-2+', 5); rbox([11.4, -2.9, 38], [17.2, 2.9, 39.6], 1.4, { n: 7, co: '#1E262B' }, '2-2+', 5);
    { const c = [14.3, 0], m = 20, r = Array.from({ length: m }, (_, i) => { const a = (i + 0.5) / m * 2 * Math.PI, k = 1.4, ux = 2.9 - k, uy = 2.9 - k; return [c[0] + Math.sign(Math.cos(a)) * ux + k * Math.cos(a), Math.sign(Math.sin(a)) * uy + k * Math.sin(a), 39.3]; }); A(r, { n: 7, co: '#2B353D', nl: true, ref: [14, 0, 20] }); }
    for (const [x, y, r, h] of [[15.3, 0, 0.62, 41], [13.4, -1.1, 0.3, 40.7], [13.4, 1.1, 0.3, 40.7], [12.7, 0, 0.24, 40.5]]) rod([x, y, 0], 2, 39.3, h, r, { n: 7, co: '#5C6B75', mt: METAL }, 18);

    // ---- free-fall lifeboat on its ramp over the stern, bow down
    { const th = 0.52, C = [4.4, 0, 26.6], G = (p) => [C[0] + p[0] * Math.cos(th) - p[2] * Math.sin(th), C[1] + p[1], C[2] + p[0] * Math.sin(th) + p[2] * Math.cos(th)];
      // the boat: sections from the stern (forward, high) to the pointed bow (aft, low); then the canopy with the helmsman's cupola
      const rows = []; for (let i = 0; i <= 14; i++) { const u = i / 14, x = 3.7 - 7.4 * u, k = Math.pow(Math.max(0, 1 - Math.pow(u, 3.4)), 0.62) * (0.84 + 0.16 * sm(u * 4)), lift = 0.35 * Math.pow(u, 3); rows.push(Array.from({ length: 21 }, (_, j) => { const a = j / 20 * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a), q = 0.72; return G([x, 1.35 * k * Math.sign(c) * Math.pow(Math.abs(c), q), 1.3 * k * Math.sign(s) * Math.pow(Math.abs(s), s < 0 ? 0.95 : q) + lift]); })); }
      const o = { n: 13, co: ORANGE }; loft(rows, o); A(rows[0].slice(0, -1), Object.assign({ nl: true, ref: G([0, 0, 0]) }, o));
      rbox([1.6, -0.75, 1], [3.3, 0.75, 1.95], 0.3, { n: 13, co: '#F08A3E' }, '2-', 3, G);
      for (const sg of [1, -1]) { A([[1.95, sg * 0.77, 1.35], [2.95, sg * 0.77, 1.35], [2.95, sg * 0.77, 1.65], [1.95, sg * 0.77, 1.65]].map(G), { n: 13, co: GL, nl: true, ref: G([2.4, 0, 1.5]) }); for (const x of [-1.6, -0.3, 0.9]) A([[x, sg * 1.4, 0.35], [x + 0.55, sg * 1.4, 0.35], [x + 0.55, sg * 1.36, 0.62], [x, sg * 1.36, 0.62]].map(G), { n: 13, co: GL, nl: true, ref: G([x, 0, 0.4]) }); }
      A([[1.58, -0.5, 1.35], [1.58, 0.5, 1.35], [1.58, 0.5, 1.65], [1.58, -0.5, 1.65]].map(G), { n: 13, co: GL, nl: true, ref: G([2.4, 0, 1.5]) });
      // the ramp: two rails with cross beams on four legs, and a boarding platform with stairs
      const st = { n: 13, co: STEEL }; for (const sg of [1, -1]) { bar(G([-4.2, sg * 0.75, -1.4]), G([4.6, sg * 0.75, -1.4]), 0.15, st); for (const x of [-2.6, 3.6]) { const p = G([x, sg * 1.1, -1.5]); bar([p[0], sg * 1.5, DP], p, 0.14, st); } bar([G([3.6, 0, 0])[0], sg * 1.5, DP + 0.3], G([-2.6, sg * 1.1, -1.5]), 0.09, st); }
      for (const x of [-4, -2.6, -0.8, 1.2, 3.6]) bar(G([x, -1.1, -1.5]), G([x, 1.1, -1.5]), 0.1, st);
      rbox([7.4, -1.9, 26.9], [10.6, 1.9, 27.05], 0.05, st); rail([[7.6, -1.8, 27.05], [10.4, -1.8, 27.05]], { n: 13 }); rail([[7.6, 1.8, 27.05], [10.4, 1.8, 27.05]], { n: 13 }); }

    // ---- rescue boat with its davit, on the starboard side of the house
    { const yb = -13.9, zb = DP + 1.5, rows = []; for (let i = 0; i <= 12; i++) { const u = i / 12, x = 22.4 + 5 * u, k = Math.pow(1 - Math.pow(u, 3), 0.7); rows.push(Array.from({ length: 13 }, (_, j) => { const a = Math.PI + j / 12 * Math.PI; return [x, yb + 0.95 * k * Math.cos(a), zb + 0.55 + 0.35 * u * u + 0.85 * k * Math.sin(a) + 0.2 * (1 - k)]; })); }
      loft(rows, { co: ORANGE, ci: '#B9C3C8' }); A(rows[0], { co: ORANGE, nl: true, ref: [25, yb, zb] }); tube([rows[0][0], rows[4][0], rows[8][0], rows[10][0], rows[12][0], rows[10][12], rows[8][12], rows[4][12], rows[0][12]], 0.16, { co: DARK }, 8, 3); rod([22.2, yb, 0], 2, zb - 0.2, zb + 1.2, 0.18, { co: DARK }, 10);
      for (const x of [23.4, 26]) slab([x - 0.12, yb - 0.8, DP], [x + 0.12, yb + 0.8, zb - 0.1], { co: STEEL }); rod([28.6, yb + 0.6, 0], 2, DP, DP + 2.4, 0.3, { co: WHITE }, 14); tube([[28.6, yb + 0.6, DP + 2.3], [28.4, yb + 0.55, DP + 4], [27.2, yb + 0.3, DP + 5], [24.9, yb, DP + 5]], 0.2, { co: WHITE }, 10, 4); bar([24.9, yb, DP + 5], [24.9, yb, zb + 0.8], 0.04, { co: DARK }); }

    // ---- mooring gear: aft deck, main deck and forecastle; windlasses with chain, anchors and the foremast
    for (const sg of [1, -1]) {
      winch(8, sg * 5.6, DP, sg, {}); bollard(3.4, sg * 8.5, DP, {}); bollard(14, sg * 13.4, DP, {}); fairlead(1.6, DP, sg, {}); fairlead(9, DP, sg, {});
      for (const x of [HB[2] - 0.2, HB[5] - 0.2]) { bollard(x + 3, sg * 14.6, DP, CUT); fairlead(x + 6, DP, sg, CUT); }
      winch(210.5, sg * 1.6, FC, sg, FCN); winch(216, sg * 1.4, FC, sg, FCN, true); bollard(213.4, sg * 8.6, FC, FCN); bollard(221.6, sg * 2.6, FC, FCN); fairlead(210.5, FC, sg, FCN); fairlead(212.6, FC, sg, FCN); mushroom(208.6, sg * 9.4, FC, 0.4, FCN);
      // chain from the windlass to its pipe in the deck: links in turn flat and upright
      const y = sg * 2.95; turned([219.2, y, 0], 2, [[FC, 0.62], [FC + 0.3, 0.55], [FC + 0.35, 0.36]], { n: 11, co: DARK }, 18);
      for (let i = 0; i < 9; i++) { const a = i / 9, p = [216.6 + 2.5 * a, y, FC + 1.4 - 1.05 * a], q = [216.6 + 2.5 * (a + 0.13), y, FC + 1.4 - 1.05 * (a + 0.13)], w = 0.13; for (const e of [-1, 1]) { const d = i % 2 ? [0, 0, w * e] : [0, w * e, 0]; bar(p.map((v, k) => v + d[k]), q.map((v, k) => v + d[k]), 0.045, { n: 11, co: '#2B353D' }); } }
      rail([207.2, 209, 211, 213, STA[F0 + 5](FC)].map((x) => [x, sg * (Y(x, FC) - 0.12), FC]), FCN, 2);
      stairs([XF - 2.6, sg * 10.4, DP], [XF, sg * 10.4, FC], 0.8, { n: 11, co: '#8C979D' });
      // the anchor in its pocket: a frame on the plating, u up along it, v along the ship, n outwards
      const s = (x, z) => [x, sg * Y(x, z), z], c = s(217.2, 18), v = norm(sub(s(217.4, 18), s(217, 18))), u0 = norm(sub(s(217.2, 18.2), s(217.2, 17.8)));
      let n = norm(cross(v, u0)); if (n[1] * sg < 0) n = n.map((q) => -q); let up = cross(n, v); if (up[2] < 0) up = up.map((q) => -q); const G = (p) => c.map((q, k) => q + p[0] * v[k] + p[1] * n[k] + p[2] * up[k]), an = { n: 11, co: '#2B353D' };
      const pk = Array.from({ length: 24 }, (_, i) => { const a = i / 24 * 2 * Math.PI, q = s(217.2 + 1.35 * Math.cos(a) * v[0], 17.75 + 1.75 * Math.sin(a)); return q.map((t, k) => t + n[k] * 0.05); });
      for (let i = 0; i < 24; i++) A([G([0, 0.05, -0.25]), pk[i], pk[(i + 1) % 24]], { n: 11, co: '#122736', nl: true, ref: [205, 0, 17], sm: 'pocket' + sg });
      rbox([-0.16, 0.08, -1.2], [0.16, 0.42, 1.35], 0.06, an, '', 1, G); rbox([-0.95, 0.05, -1.6], [0.95, 0.6, -1.15], 0.12, an, '', 1, G);
      for (const e of [-1, 1]) slab([-0.2, 0.1, 0], [0.2, 0.36, 1.35], an, (p) => { const t = p[2] / 1.35; return G([e * (0.78 + 0.12 * t) + p[0] * (1 - 0.75 * t), p[1] + 0.2 * t, -1.4 + p[2]]); });
    }
    turned([213.4, 0, 0], 2, [[FC, 0.42], [FC + 6, 0.3], [FC + 10, 0.16]], { n: 11, co: '#E0A13A' }, 16); rbox([212.8, -0.7, FC + 6.4], [214.2, 0.7, FC + 6.5], 0.03, { n: 11, co: STEEL }); rbox([213.75, -0.2, FC + 6.5], [214.1, 0.2, FC + 7], 0.08, { n: 11, co: WHITE }); rbox([213.3, -0.18, FC + 10], [213.65, 0.18, FC + 10.45], 0.08, { n: 11, co: WHITE });
    for (const sg of [1, -1]) bar([211.6, sg * 1.2, FC], [213.4, 0, FC + 6], 0.07, { n: 11, co: '#E0A13A' });

    // ---- marks on the plating: draught figures at the bow, amidships and aft, and the load line
    const skin = (x, z, sg) => [x, sg * (Y(x, z) + (x > 60 && x < 190 ? 0.05 : 0.16)), z], MK = { co: '#F0EEE6', nl: true, cut: true }, SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 4: 'fgbc', 6: 'afgedc', 8: 'abcdefg' };
    const patch = (xa, xb, za, zb, sg) => A([skin(xa, za, sg), skin(xb, za, sg), skin(xb, zb, sg), skin(xa, zb, sg)], Object.assign({ ref: [(xa + xb) / 2, 0, za] }, MK));
    for (const sg of [1, -1]) {
      for (const x of [211.5, 124, 24]) for (let d = 4; d <= 14; d += 2) String(d).split('').forEach((ch, i) => {
        const w = 0.75, t = 0.2, h = 1.15, u = (i - (d > 9 ? 1 : 0.5)) * 1.1, X = (a) => x - sg * (u + a); // seen from outside, starboard (y < 0) reads towards the bow
        for (const c of SEG[ch]) { const [a, b, e, f] = { a: [0, w, h - t, h], g: [0, w, (h - t) / 2, (h + t) / 2], d: [0, w, 0, t], f: [0, t, h / 2, h], b: [w - t, w, h / 2, h], e: [0, t, 0, h / 2], c: [w - t, w, 0, h / 2] }[c]; patch(Math.min(X(a), X(b)), Math.max(X(a), X(b)), d + e, d + f, sg); }
      });
      const c = [116, WLZ], R = (r, a) => skin(c[0] + r * Math.cos(a), c[1] + r * Math.sin(a), sg);
      for (let i = 0; i < 28; i++) { const a = i / 14 * Math.PI, b = (i + 1) / 14 * Math.PI; A([R(1, a), R(1.25, a), R(1.25, b), R(1, b)], Object.assign({ ref: [116, 0, 13] }, MK)); }
      patch(114.2, 117.8, WLZ + 0.36, WLZ + 0.56, sg); patch(119.3, 119.5, WLZ - 1, WLZ + 1.2, sg); for (const z of [-1, -0.4, 0.4, 1]) patch(119.5, 120.8, WLZ + z, WLZ + z + 0.17, sg);
    }

    // the side cut away: plating to starboard of the centreline, from the stern to the forward hold
    for (const q of polys) if (q.cut && !q.tag && q.c[0] < -0.05 && q.c[2] + X0 > XA && q.c[2] + X0 < HI + 0.5) q.tag = 2;

    const ANCH = { 1: [(HB[4] + HB[5]) / 2, 0, 23.2], 2: [HB[3] + HL / 2, 0, 7.6], 3: [51, 12.8, 17.4], 4: [62, 12.3, 4.7], 5: [HB[5], 5, 12], 6: [33, -7, 29],
      7: [14.3, 0, 40], 8: [33, 0, 10], 9: [7.9, -2.4, 7.1], 10: [3.4, -0.8, 2.2], 11: [212, 0, 23.1], 12: [227.3, 0, 5.7],
      13: [3.6, 0, 28], 14: [HB[1] + 12, 2, 1.9], 15: [HB[1] + 8, -9, 20.9], 16: [HB[6] + 5.8, 15, 11], 17: [134, -1, 0.9] };
    const anch = {}; for (const k in ANCH) anch[k] = [W(...ANCH[k]), exOf({ n: +k })];
    // a part's number goes when all of its plates are peeled away
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    return { polys, anch, tag: TAG, maxPeel: 2, home: { yaw: 1.0, pitch: 0.33 }, T: W(114, 0, 14), D: 1100, fw: 231, fh: 122, sp: 0.25, form: { Y, aft, stem, T: WLZ, B: 2 * H, L: 229 },
      narrow: { yaw: 0.62, pitch: 0.42, fw: 180, fh: 172 } };
  }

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
  return { bulk, container, tug, yacht };
};
