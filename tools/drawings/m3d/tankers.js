// The tankers in 3D, in metres: x forward from the stern, y to port, z up. Hull and shared parts come from the ship builder (kit.js).
(window.SK3D = window.SK3D || {}).tankers = (K) => {
  const { MATTE, METAL, PALE, boat, bulkhead, crane, decking, engine, floor, form, funnel, gear, house, moor, panes, shell, steps, stern, yard } = K;
  const DECK = '#8A5A48', TANK = '#D9D2C1', BALLAST = '#C9D9E2', STEEL = '#5C6B75', OIL = '#4A3526';

  // The tanks of a double-hulled ship between the bulkheads xs: inner sides and floor, the space round them, and the cut through the
  // middle of the ship that shows when the near side is away. w: thickness of the double side, h: of the double bottom.
  function tanks(S, F, xs, w, h, o) {
    const { A } = S, { Y, hb, D, H } = F, a = xs[0], b = xs[xs.length - 1], hop = 3.2 * F.e, zs = [h, h + hop, D * 0.55, D * 0.8, D], X = [];
    xs.forEach((x, i) => { if (i) for (let j = 1; j <= 3; j++) X.push(xs[i - 1] + (x - xs[i - 1]) * j / 3); else X.push(x); });
    const y = (x, z) => Math.max(0.6, Math.min(hb(x, z) - w * 0.7, Math.min(H, Y(x, Math.max(z, h + 1.5))) - w - (z < h + hop ? (h + hop - z) * 0.9 : 0)));
    for (let i = 1; i < X.length; i++) for (const s of [1, -1]) {
      const p = X[i - 1], q = X[i], m = (p + q) / 2;
      for (let k = 1; k < zs.length; k++) A([[p, s * y(p, zs[k - 1]), zs[k - 1]], [q, s * y(q, zs[k - 1]), zs[k - 1]], [q, s * y(q, zs[k]), zs[k]], [p, s * y(p, zs[k]), zs[k]]], { n: o.wall, co: TANK, ci: TANK, cut: true, ref: [m, 90 * s, 10], sm: 'inner', lim: 0.8 });
      A([[p, 0, h], [q, 0, h], [q, s * y(q, h), h], [p, s * y(p, h), h]], { n: o.wall, co: TANK, ref: [m, 0, 0], cut: o.open });
    }
    // the frames of the double hull, seen where the shell is cut away
    for (let x = a; x <= b + 0.1; x += (b - a) / o.frames) for (const s of [1, -1]) { const e = (z) => hb(x, z) - 0.6, r = 2.4 * F.e; for (const q of [[[0, 0.1], [e(0.1) - 0.2, 0.1], [e(r), r], [y(x, h), h], [0, h]], [[e(r), r], [e(h + hop), h + hop], [y(x, h + hop), h + hop], [y(x, h), h]], [[e(h + hop), h + hop], [e(D), D], [y(x, D), D], [y(x, h + hop), h + hop]]]) A(q.map(([u, z]) => [x, s * u, z]), { n: o.dh, co: BALLAST, cut: true }); }
    // the ballast space in the plane of the cut
    A([[a, 0, 0.05], [b, 0, 0.05], [b, 0, h], [a, 0, h]], { n: o.dh, co: '#7FA9C0', tag: -2, ref: [a, 9, 1] });
    return y;
  }
  // Pipes along the deck on low supports, and the raised walkway with its rails and posts.
  function lines(S, G, D, xa, xb, ys, r, walk, o) {
    for (const [i, y] of ys.entries()) S.rod([0, y, D + 1.3], 0, xa, xb, r, { n: o.pipe, co: i % 2 ? '#8A3A24' : '#A9B4BA', tag: 1, mt: i % 2 ? undefined : METAL }, 10);
    for (let x = xa + 3; x < xb; x += 12) G.slab([x - 0.2, ys[0] - 0.8, D], [x + 0.2, ys[ys.length - 1] + 0.8, D + 1.3 - r], { co: STEEL, tag: 1 });
    const [y, w, h] = walk, z = D + h; G.slab([xa, y - w, z - 0.12], [xb, y + w, z], { n: o.walk, co: '#7E8F88', tag: 1 }, null, false);
    for (const s of [1, -1]) G.rail([[xa, y + s * w, z], [xb, y + s * w, z]], { n: o.walk, tag: 1 }, 6); for (let x = xa + 1; x < xb; x += 12) for (const s of [1, -1]) G.bar([x, y + s * w * 0.9, D], [x, y + s * w * 0.9, z], 0.1, { n: o.walk, co: '#5C6B75', tag: 1 });
  }
  // The manifold: pipes across the ship that end in flanges at both sides, over a drip tray.
  function manifold(S, G, F, x, n, gap, r, n0) {
    const y1 = F.H - 4.2 * F.e, z = F.D + 2.1; for (let i = 0; i < n; i++) { const q = x + (i - (n - 1) / 2) * gap; S.rod([q, 0, z], 1, -y1, y1, r, { n: n0, co: '#B8441A', tag: 1 }, 14); for (const s of [1, -1]) { S.rod([q, 0, z], 1, Math.min(s * y1, s * (y1 + 0.35)), Math.max(s * y1, s * (y1 + 0.35)), r * 1.7, { n: n0, co: '#A9B4BA', mt: METAL, tag: 1 }, 16); G.bar([q, s * y1 * 0.94, F.D], [q, s * y1 * 0.94, z - r], 0.16, { n: n0, co: STEEL, tag: 1 }); S.rod([q, s * y1 * 0.82, 0], 2, z + r, z + r + 1.1, 0.12, { n: n0, co: STEEL, tag: 1 }, 8); S.rod([q, s * y1 * 0.82, 0], 2, z + r + 1, z + r + 1.15, 0.6, { n: n0, co: '#D9A441', tag: 1 }, 14); } }
    for (const s of [1, -1]) S.rbox([x - n * gap / 2 - 0.6, Math.min(s * (y1 - 1.6), s * (y1 + 2)), F.D], [x + n * gap / 2 + 0.6, Math.max(s * (y1 - 1.6), s * (y1 + 2)), F.D + 0.5], 0.1, { n: n0, co: '#3A4650', tag: 1 });
  }
  function deckrail(G, F, xa, xb) { for (const s of [1, -1]) G.rail(steps(xa, xb, Math.round((xb - xa) / 8)).map((x) => [x, s * (F.Y(x, F.D) - 0.15), F.D]), { cut: true }, 8); }

  // ---------------- the crude oil tanker (VLCC): 328 m long, 57 m wide. Five rows of three cargo tanks, two slop tanks, a pump room.
  function vlcc() {
    const F = form({ L: 328, B: 57, D: 30.5, T: 20.2, top: 35, bulb: [9.5, 5.2], xb: [0.84, 0.88], xr: [0.33, 0.19], ap: 14 }), { Y, D, H, L } = F, fc = [303, 33.5];
    const S = yard(164, 0.8, { 9: [0, 0, 24], 11: [-14, 0, 0], 12: [-26, 0, 0], 14: [18, 0, 0], 15: [0, 0, 12], 4: [0, 0, 14], 5: [0, 0, 20], 6: [0, 0, 26], 7: [0, 0, 20], 8: [0, 0, 16], 10: [0, -20, 0], 3: [0, -14, 0] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y), HB = 3, SW = 3.4, XT = [62, 77, 121, 165, 209, 253, 297], CL = 10.5;
    shell(S, F, { fc, bulb: 14, part: (x, z) => (z > D && x > fc[0] + 3 ? 15 : z < F.T - 2 && x > 185 && x < 270 ? 13 : 0) });
    const top = { co: DECK }; decking(A, steps(0, 62, 12), () => D, Y, { co: '#7E8F88' }); decking(A, steps(62, 297, 24), () => D, Y, Object.assign({ tag: 1 }, top)); decking(A, [297, 300, 304, 308], () => D, Y, { co: '#7E8F88' });
    decking(A, [305, 309, 313, 316, 319, 321, 323, 325].concat(326.4), () => fc[1], Y, { n: 15, co: '#7E8F88' }); { const y0 = Y(305, D), y1 = Y(305, fc[1]); A([[305, y0, D], [305, y1, fc[1]], [305, -y1, fc[1]], [305, -y0, D]], { n: 15, co: PALE, ref: [320, 0, 31] }); }

    const y = tanks(S, F, XT, SW, HB, { wall: 1, dh: 13, frames: 30, open: true });
    XT.forEach((x, i) => { for (const s of [1, -1]) A([[x, 0, HB], [x, s * y(x, HB), HB], [x, s * y(x, HB + 5.7), HB + 5.7], [x, s * y(x, D), D], [x, 0, D]], { n: i < 2 ? 2 : 1, co: '#A7B8C2', cut: true }); });
    for (let i = 1; i < XT.length; i++) {
      const [a, b] = [XT[i - 1] + 0.15, XT[i] - 0.15], slop = i === 1, n = slop ? 2 : 1, z = slop ? D * 0.72 : [0, 0, 0.94, 0.9, 0.93, 0.6, 0.9][i] * D, co = slop ? '#7A5F3F' : OIL, m = (a + b) / 2;
      for (const s of slop ? [0] : [1, -1]) A([[a, s * CL, HB], [b, s * CL, HB], [b, s * CL, D], [a, s * CL, D]], { n, co: '#B9C3C8', cut: true });
      if (slop) A([[a, 0, HB], [b, 0, HB], [b, 0, D], [a, 0, D]], { n, co: '#B9C3C8' });
      for (const s of [1, -1]) A([[a, 0, z], [b, 0, z], [b, s * (y(b, z) - 0.1), z], [a, s * (y(a, z) - 0.1), z]], { n, co, ref: [m, 0, 0], cut: true, mt: MATTE, nl: true });
      A([[a, -0.06, HB], [b, -0.06, HB], [b, -0.06, z], [a, -0.06, z]], { n, co, tag: -2, ref: [m, 9, 9], mt: MATTE });
      if (!slop) for (let k = 1; k < 9; k++) { const x = a + (b - a) * k / 9; G.bar([x, CL - 0.3, z], [x, CL - 0.3, D], 0.16, { n, co: STEEL }); }
    }
    // the pump room between the tanks and the engine room, open towards the near side; the engine room
    bulkhead(S, F, 61.8, 0.6, { co: '#A7B8C2' }); bulkhead(S, F, 54, 0.6, { n: 3, co: TANK }); bulkhead(S, F, 24, 9, { co: TANK }); floor(S, F, 54.2, 61.6, 3, 9, { n: 3 }); for (const q of [-6, -2, 2, 6]) { turned([57.6, q, 0], 2, [[3, 1.4], [5, 1.4], [5.4, 0.9], [8.6, 0.9], [8.8, 0.5]], { n: 3, co: q > 0 ? '#5E7F6A' : '#B8441A' }, 16); rod([59.6, q, 0], 2, 4, D + 1.2, 0.42, { n: 3, co: '#A9B4BA', mt: METAL }, 12); rod([0, q, 4], 0, 57.6, 59.7, 0.42, { n: 3, co: '#A9B4BA', mt: METAL }, 12); }
    rbox([54.6, -3.2, D], [60.6, 3.2, D + 3.4], 0.2, { n: 3, co: PALE }, '2-', 2);
    floor(S, F, 30, 53.6, 3.8, 11, { n: 10 }); engine(S, 32, 47, 3.8, 14, 7, F.zs, F.ap - 1, { n: 10 });
    for (const s of [1, -1]) for (const x of [32, 40]) { rbox([x, s * 9 - 1.4, 15], [x + 5.5, s * 9 + 1.4, 18.2], 0.3, { n: 10, co: '#5E7F6A' }); G.slab([x - 1.4, s * 9 - 2.4, 14.7], [x + 7, s * 9 + 2.4, 15], { n: 10, co: '#7E8F88' }); }

    lines(S, G, D, 63, 300, [-5.4, -3.6, 3.6, 5.4], 0.55, [0, 1.1, 3.4], { pipe: 4, walk: 7 }); manifold(S, G, F, 180, 4, 3.2, 0.6, 5);
    for (const s of [1, -1]) crane(S, G, [191, s * 17, D], 8, 17, s * Math.PI / 2, 0.32, { n: 6, tag: 1 });
    turned([79, 8, 0], 2, [[D, 0.8], [D + 1.6, 0.5], [D + 14, 0.42], [D + 14.4, 0.9], [D + 15.6, 0.9], [D + 16, 0]], { n: 8, co: PALE, tag: 1 }, 14); for (const q of [-1, 1]) G.bar([79 + q * 3, 8, D], [79, 8, D + 9], 0.1, { n: 8, co: STEEL, tag: 1 }); rod([0, 8, D + 1.1], 0, 79, 296, 0.3, { n: 8, co: '#5E7F6A', tag: 1 }, 8);
    for (let i = 2; i < XT.length; i++) for (const q of [-19, 0, 19]) { const x = XT[i] - 8; rod([x, q ? q : 8.6, 0], 2, D, D + 0.9, 0.9, { co: STEEL, tag: 1 }, 14); rod([x + 6, q || -8.6, 0], 2, D, D + 2.4, 0.22, { co: '#A9B4BA', mt: METAL, tag: 1 }, 8); }
    for (const x of [100, 145, 230, 275]) for (const s of [1, -1]) { G.winch(x, s * 12, D, s, { tag: 1 }); G.bollard(x + 5, s * (Y(x + 5, D) - 2), D, { tag: 1 }); }

    house(S, G, { x0: 30, x1: 47, yh: 19, z: D, n: 6, wing: H, yb: 13, part: 9 }); rbox([12, -8, D], [27, 8, D + 9], 0.3, { co: PALE }, '2-', 2); funnel(S, [14, 24], 4.6, D + 9, D + 24, {});
    { const c = [5, 0, D + 5.4]; boat(S, c, 9, 0.5, {}); for (const s of [1, -1]) { G.bar([1, s * 1.2, D + 1.6], [10.6, s * 1.2, D + 7], 0.2, { co: STEEL }); G.bar([1.6, s * 1.2, D], [1.6, s * 1.2, D + 2], 0.18, { co: STEEL }); G.bar([10, s * 1.2, D], [10, s * 1.2, D + 6.6], 0.18, { co: STEEL }); } }
    moor(S, G, F, fc, { n: 15 }); stern(S, F, 4.9, 11, 12, 4); deckrail(G, F, 1, 300);
    S.cut(2, (x, q) => q < -0.05 && x > 24 && x < 297.5);
    return S.done({ 1: [143, -2, D * 0.94], 2: [69.5, 9, D], 3: [57.6, -6, 4], 4: [240, -5.4, D + 1.85], 5: [180, -H + 6.6, D + 2.8], 6: [191, 17, D + 8.6], 7: [115, -1.1, D + 4], 8: [79, 8, D + 12], 9: [47.2, -4, D + 15], 10: [36, -3.4, 17], 11: [F.ap - 1.6 * F.e, -2.6, F.zs - 2], 12: [F.ap - 7.5 * F.e, -0.9, 4], 13: [235, -0.3, 1.5], 14: [F.xf + 6, -3.4, 8], 15: [312, -6, 34.4] },
      { maxPeel: 2, home: { yaw: 1.0, pitch: 0.36 }, T: S.W(164, 0, 20), D: 1250, fw: 266, fh: 142, form: { Y, hb: F.hb, aft: F.aft, stem: F.stem, T: F.T, B: F.B, D: F.D, k: 0.8, X0: 164 }, narrow: { yaw: 0.6, pitch: 0.46, fw: 200, fh: 196 }, });
  }

  // ---------------- the chemical tanker: 180 m long. Six rows of two smooth tanks between corrugated walls, each tank with its own pump.
  function tanker() {
    const F = form({ L: 180, B: 32.2, D: 18.6, T: 12, top: 22.6, bulb: [6, 2.7], xb: [0.76, 0.82], xr: [0.36, 0.2] }), { Y, D, H } = F, fc = [163.5, 21.4];
    const S = yard(90, 1.45, { 1: [-14, 0, 0], 3: [0, -9, 6], 5: [8, 0, 0], 8: [0, 0, 9], 10: [0, 0, 16], 11: [0, 0, 11], 17: [0, 0, -7], 18: [0, 0, 13], 23: [0, 0, 8], 24: [0, 0, -8], 25: [11, 0, 0], 13: [0, 0, -9] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y), HB = 1.9, SW = 1.9, XT = steps(41, 161, 6);
    shell(S, F, { fc, bulb: 25, part: (x, z) => (z > D && x > fc[0] + 2 ? 23 : 0) });
    decking(A, steps(0, 41, 10), () => D, Y, { co: '#7E8F88' }); decking(A, steps(41, 161, 20), () => D, Y, { co: DECK, tag: 1 }); decking(A, [161, 163, 165], () => D, Y, { co: '#7E8F88' });
    decking(A, [164.6, 167, 169, 171, 173, 175, 176.6, 178, 179], () => fc[1], Y, { n: 23, co: '#7E8F88' }); { const y0 = Y(164.6, D), y1 = Y(164.6, fc[1]); A([[164.6, y0, D], [164.6, y1, fc[1]], [164.6, -y1, fc[1]], [164.6, -y0, D]], { n: 23, co: PALE, ref: [172, 0, 20] }); }

    const y = tanks(S, F, XT, SW, HB, { wall: 0, dh: 13, frames: 24 }), N = 8, zz = steps(HB, D, N * 2);
    // walls across the ship, folded in level corrugations; the wall along the middle, folded in upright ones
    const wall = (x, n) => { for (let i = 1; i < zz.length; i++) for (const s of [1, -1]) { const f = (k) => x + [0.45, 0.45, -0.45, -0.45][k % 4], g = (k) => [[f(k), 0, zz[k]], [f(k), s * y(x, zz[k]), zz[k]]], [a, b] = g(i - 1), [c, d] = g(i); A([a, b, d, c], { n, co: '#C9D3DA', ci: '#C9D3DA', cut: true, lim: 0.99 }); } };
    XT.slice(1, -1).forEach((x) => wall(x, 16)); for (const x of [38.4, 41]) bulkhead(S, F, x, 0.4, { n: 7, co: x > 40 ? '#C9D3DA' : '#B9C3C8' }); bulkhead(S, F, 19, 6, { co: TANK }); bulkhead(S, F, 161, 0.4, { co: '#C9D3DA' });
    A([[38.4, 0, 0.4], [41, 0, 0.4], [41, 0, D], [38.4, 0, D]], { n: 7, co: '#E3C98F', tag: -2, ref: [39, 9, 9] });
    for (let i = 1; i < XT.length; i++) for (let k = 0, m = 10; k < m; k++) { const f = (q) => [0.35, 0.35, -0.35, -0.35][q % 4], a = XT[i - 1] + (XT[i] - XT[i - 1]) * k / m, b = XT[i - 1] + (XT[i] - XT[i - 1]) * (k + 1) / m; A([[a, f(k), HB], [b, f(k + 1), HB], [b, f(k + 1), D], [a, f(k), D]], { co: '#D5DCE0', ci: '#D5DCE0' }); }
    for (let i = 1; i < XT.length; i++) for (const s of [1, -1]) {
      const a = XT[i - 1], x = a + 4, q = s * 3.4; rod([x, q, 0], 2, HB + 0.9, D + 1, 0.3, { n: 17, co: '#A9B4BA', mt: METAL }, 12); turned([x, q, 0], 2, [[HB + 0.1, 0.55], [HB + 0.35, 0.95], [HB + 0.9, 0.95], [HB + 1.3, 0.35]], { n: 17, co: '#B8441A' }, 16); turned([x, q, 0], 2, [[D, 0.75], [D + 0.25, 0.75], [D + 0.3, 0.45], [D + 1.1, 0.45], [D + 1.2, 0]], { n: 17, co: '#4E7FA3' }, 14); for (const z of [6, 11, 15.5]) G.bar([x, q, z], [x, s * 0.4, z], 0.09, { n: 17, co: STEEL });
      const v = a + 10.5; rod([v, s * 5.6, 0], 2, D, D + 3.2, 0.16, { n: 8, co: PALE, tag: 1 }, 10); turned([v, s * 5.6, 0], 2, [[D + 3.1, 0.2], [D + 3.3, 0.42], [D + 3.9, 0.42], [D + 4.2, 0.12], [D + 4.3, 0]], { n: 8, co: '#B8441A', tag: 1 }, 12);
      rod([a + 14, s * 8, 0], 2, D, D + 0.8, 0.65, { co: STEEL, tag: 1 }, 14); rod([a + 7, s * 10, 0], 2, D, D + 0.5, 0.35, { co: STEEL, tag: 1 }, 10); G.bar([x, q, D + 0.8], [x, s * 2.6, D + 1.3], 0.13, { co: '#A9B4BA', tag: 1 });
    }
    lines(S, G, D, 43, 162, [-2.8, -2.2, -1.6, 1.6, 2.2, 2.8], 0.2, [0, 0.8, 2.7], { pipe: 0, walk: 18 }); manifold(S, G, F, 101, 7, 1.3, 0.24, 11); crane(S, G, [109.5, 0, D + 0.2], 8.2, 13, -Math.PI / 2, 0.35, { n: 10, tag: 1 });

    house(S, G, { x0: 19, x1: 34, yh: 11, z: D, n: 5, wing: H, part: 0, front: true }); rbox([33.6, -6.4, D + 0.05], [36.2, 6.4, D + 2.9], 0.15, { n: 5, co: '#F1EEE6' }, '', 2); panes(A, [36.2, -5.7, D + 1.05], [0, 1, 0], 6, 1.95, 1.6, 1.2, [1, 0, 0], { n: 5 });
    rbox([8, -4.4, D], [17, 4.4, D + 7], 0.25, { co: PALE }, '2-', 2); funnel(S, [9, 15.4], 2.8, D + 7, D + 17, {});
    for (const s of [1, -1]) { const b = s * 13.6, z = D + 5; boat(S, [27, b, z], 7.6, 0, { n: 3 }); for (const x of [24.6, 29.4]) { S.tube([[x, s * 12.2, D], [x, s * 12.2, D + 5.6], [x, s * 12.7, D + 7.2], [x, s * 13.6, D + 7.6]], 0.17, { n: 3, co: PALE }, 8, 3); G.bar([x, b, z + 1.2], [x, b, D + 7.6], 0.05, { n: 3, co: STEEL }); } }
    floor(S, F, 22, 38.2, 2.6, 7, {}); engine(S, 24, 34, 2.6, 9, 6, F.zs, F.ap - 1, {}); for (const s of [1, -1]) rbox([24, s * 7 - 1, 9.5], [30, s * 7 + 1, 11.8], 0.25, { co: '#5E7F6A' });
    moor(S, G, F, fc, { n: 23 }); stern(S, F, 2.9, 1, 1, 4); deckrail(G, F, 1, 162);
    // the bow thruster: a tunnel right through the bow with a propeller in it
    { const x = 166.5, z = 4.4, w = Y(x, z); for (const s of [1, -1]) { const q = (a, r) => [x + r * Math.cos(a), s * (Y(x + r * Math.cos(a), z + r * Math.sin(a)) + 0.07), z + r * Math.sin(a)], n = 20; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, b = (i + 1) / n * 2 * Math.PI; A([q(a, 1.05), q(b, 1.05), q(b, 1.3), q(a, 1.3)], { n: 24, co: '#D9D6CC', nl: true, ref: [x, 0, z] }); A([[x, s * (w + 0.06), z], q(a, 1.05), q(b, 1.05)], { n: 24, co: '#16232C', nl: true, ref: [x, 0, z] }); }
        for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.4, p = (r, d) => { const u = q(a + d, r); return [u[0], u[1] + s * 0.05, u[2]]; }; A([p(0.15, -0.4), p(0.95, -0.28), p(0.95, 0.28), p(0.15, 0.4)], { n: 24, co: '#B08D57', nl: true, ref: [x, 0, z], mt: METAL }); } } }
    S.cut(2, (x, q) => q < -0.4 && x > 20 && x < 161.5);
    return S.done({ 1: [F.ap - 7 * F.e, -0.7, 2.4], 3: [28.5, -14.9, D + 6.5], 5: [36.3, -3, D + 1.7], 7: [39.7, -0.2, 11], 8: [71.5, -5.6, D + 3.6], 10: [109.5, -6, D + 11.6], 11: [101, -H + 4.4, D + 2.2], 13: [108, -0.2, 0.9], 16: [141, -5, 8], 17: [65, -3.4, 10], 18: [130, -0.8, D + 3.2], 23: [171, -4, 22.2], 24: [166.5, -Y(166.5, 4.4) - 0.1, 4.4], 25: [F.xf + 4, -2, 4.8] },
      { maxPeel: 2, home: { yaw: 0.98, pitch: 0.34 }, T: S.W(90, 0, 13), D: 1250, fw: 266, fh: 146, form: { Y, hb: F.hb, aft: F.aft, stem: F.stem, T: F.T, B: F.B, D: F.D, k: 1.45, X0: 90 }, narrow: { yaw: 0.6, pitch: 0.44, fw: 200, fh: 196 } });
  }
  return { vlcc, tanker };
};
