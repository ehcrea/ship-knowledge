// The gas carriers in 3D, in metres: x forward from the stern, y to port, z up. Hull and shared parts come from the ship builder (kit.js).
(window.SK3D = window.SK3D || {}).gas = (K) => {
  const { MATTE, METAL, PALE, bulkhead, crane, decking, deckrail, engine, floor, fore, form, freefall, funnel, gear, house, lines, manifold, moor, panes, shell, steps, stern, tanks, yard } = K;
  const STEEL = '#5C6B75', DECK = '#5E7F6A', LIQUID = '#7FA9C0', PIPE = '#A9B4BA';

  // ---------------- the LNG carrier: 288 m long, 48 m wide. Four round tanks on skirts, each under its own cover, and a steam turbine.
  function lng() {
    const F = form({ L: 288, B: 48, D: 26.5, T: 11.4, top: 31, zs: 3.9, xb: [0.73, 0.82], xr: [0.38, 0.19] }), { Y, D, H } = F, fc = [258, 29.8];
    const S = yard(144, 0.91, { 1: [0, 0, 16], 2: [0, 0, 34], 3: [0, 0, 44], 4: [0, -18, 14], 5: [0, 0, 52], 6: [-14, 0, 0], 7: [-24, 0, 6], 8: [0, -18, 0], 9: [-26, 0, 0], 10: [-36, 0, 0], 11: [0, 0, -10], 12: [16, 0, 0], 13: [14, 0, 6] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y);
    const TX = [86, 129.5, 173, 216.5], R = 19.6, CZ = 23, HB = 2.6, XT = [64, 108, 151.5, 195, 238], LV = CZ + 3;
    shell(S, F, { fc, bulb: 12, part: (x, z) => (z > D && x > fc[0] + 3 ? 13 : 0) }); decking(A, steps(0, 64, 12), () => D, Y, { co: '#7E8F88' }); decking(A, steps(64, 238, 24), () => D, Y, { co: DECK, tag: 1 }); decking(A, steps(238, 259, 4), () => D, Y, { co: '#7E8F88' }); fore(S, F, fc, 13);
    tanks(S, F, XT, 2.2, HB, { wall: 0, dh: 11, frames: 24, hop: 2 }); for (const x of XT) bulkhead(S, F, x, HB, { co: '#A7B8C2' }); bulkhead(S, F, 20, 8, { co: '#D9D2C1' });
    TX.forEach((x, i) => {
      const arc = (r, a, b, m) => steps(a, b, m).map((t) => [CZ - r * Math.cos(t), Math.max(0, r * Math.sin(t))]), t0 = Math.acos((CZ - D) / 20.9), at = (r, t) => [x + r * Math.sin(t), -0.04, CZ - r * Math.cos(t)];
      // the sphere with its insulation, open towards the near side once the hull is cut; the gas in it; the skirt that carries it
      turned([x, 0, 0], 2, arc(R, 0, Math.PI, 14), { n: 1, co: '#E3C98F', ci: '#D5DCE0', cut: true }, 32); for (let j = 0; j < 24; j++) { const q = (i, z) => [x + (R + 0.15) * Math.cos(i * Math.PI / 12), (R + 0.15) * Math.sin(i * Math.PI / 12), z]; A([q(j, HB), q(j + 1, HB), q(j + 1, CZ), q(j, CZ)], { co: '#A9B4BA', ci: '#8C979D', cut: true, nl: true, sm: 'skirt' + i, ref: [x, 0, 12] }); }
      const rl = Math.sqrt(R * R - 9) - 0.5; for (const s of [1, -1]) A(steps(0, Math.PI, 16).map((a) => [x + rl * Math.cos(a), s * rl * Math.sin(a), LV]), { n: 1, co: LIQUID, ref: [x, 0, 0], cut: true, nl: true });
      const g = { n: 1, tag: -2, ref: [x, 30, CZ], nl: true }, tl = Math.PI - Math.acos(3 / (R - 0.9)); A(steps(-tl, tl, 24).map((t) => at(R - 0.9, t)), Object.assign({ co: LIQUID }, g)); for (let j = 0; j < 40; j++) { const a = j / 20 * Math.PI, b = (j + 1) / 20 * Math.PI; A([at(R - 0.9, a), at(R - 0.9, b), at(R + 0.1, b), at(R + 0.1, a)], Object.assign({ co: '#E3C98F' }, g)); }
      rod([x, 0, 0], 2, CZ - R + 0.6, CZ + R, 0.9, { co: PIPE, mt: METAL }, 14); rod([x, 0, 0], 2, CZ - R + 0.4, CZ - R + 1.6, 1.8, { co: STEEL }, 16);
      // the cover, the dome on top, the vent mast beside it
      turned([x, 0, 0], 2, [[D, 21]].concat(steps(t0, Math.PI, 10).map((t) => [CZ - 20.9 * Math.cos(t), Math.max(0, 20.9 * Math.sin(t))])), { n: 2, co: '#EFEBE0', tag: 1 }, 32);
      rod([x, 0, 0], 2, CZ + R - 0.6, CZ + 23.6, 2.3, { n: 3, co: '#8C979D' }, 20); for (const [a, b] of [[1.3, 0], [-1.3, 0], [0, 1.3], [0, -1.3]]) rod([x + a, b, 0], 2, CZ + 23.5, CZ + 24.7, 0.35, { n: 3, co: '#B8441A' }, 10);
      turned([x + 6, 0, 0], 2, [[CZ + 19.6, 0.6], [CZ + 31, 0.4], [CZ + 31.4, 0.9], [CZ + 33, 0.9], [CZ + 33.3, 0]], { n: 5, co: PALE, tag: 1 }, 14); G.bar([x + 9.5, 0, CZ + 18.4], [x + 6, 0, CZ + 27], 0.12, { n: 5, co: STEEL, tag: 1 });
      for (const s of [1, -1]) { const y = s * 22.4; rod([x - 10, y, 0], 2, D, D + 1, 0.8, { co: STEEL, tag: 1 }, 14); G.bollard(x + 21.7, s * (Y(x + 21.7, D) - 1.6), D, { tag: 1 }); }
    });
    // the walkway over the tanks with the gas pipes beside it, on posts between the covers
    { const z = CZ + 22.2, o = { co: '#7E8F88', tag: 1 }; G.slab([38, 3, z - 0.15], [219, 4.8, z], o, null, false); for (const y of [3, 4.8]) G.rail([[38, y, z], [219, y, z]], { tag: 1 }, 9); for (const [y, r, c] of [[-3.4, 0.45, PIPE], [-4.6, 0.3, '#B8441A']]) { rod([0, y, z - 0.2], 0, 58, 219, r, { co: c, tag: 1, mt: METAL }, 10); rod([58.4, y, 0], 2, D, z - 0.2, r, { co: c, tag: 1, mt: METAL }, 10); }
      for (const x of [64, 107.7, 151.2, 194.7]) { for (const y of [-4, 3.9]) G.bar([x, y, D], [x, y, z - 0.6], 0.35, { co: STEEL, tag: 1 }); G.bar([x, -5.2, z - 0.7], [x, 4.8, z - 0.7], 0.22, { co: STEEL, tag: 1 }); } }
    manifold(S, G, F, 151.2, 4, 2.1, 0.45, 4, 13); for (const s of [1, -1]) { G.winch(246, s * 6, D, s, {}); G.winch(60, s * 12, D, s, {}); }
    // the engine room: two boilers, the turbines, the gearbox and the shaft
    floor(S, F, 26, 63, 2.4, 9, { n: 8 }); const e = { n: 8 }, c = (co, mt) => Object.assign({ co, mt }, e); rod([0, 0, F.zs], 0, F.ap - 1, 33, 0.5, c('#8C979D', METAL), 14); rbox([32, -3.2, 2.4], [36.5, 3.2, 8.4], 0.5, c('#5E7F6A'));
    for (const [y, r] of [[-1.9, 1.3], [1.9, 1.9]]) { turned([0, y, 6.2], 0, [[36.5, r * 0.6], [38, r], [42.5, r * 1.25], [43.5, r * 0.7], [45, r * 0.6]], c('#B4C8D3', METAL), 18); G.slab([37.5, y - r, 2.4], [43, y + r, 5.2], c(STEEL)); }
    for (const y of [-5.4, 5.4]) { rbox([49, y - 3.6, 10], [58, y + 3.6, 21], 0.8, c('#C9D3DA'), '', 2); rod([53.5, y, 0], 2, 21, 25, 0.9, c(STEEL), 14); for (const x of [51, 56]) rod([x, 0, 12.4], 1, y - 3.8, y - 3.5, 0.7, c('#E0762B'), 14); } G.slab([47, -9.4, 9.7], [60, 9.4, 10], c('#7E8F88'));
    house(S, G, { x0: 22, x1: 38, yh: 15, z: D, n: 7, wing: H, yb: 12, part: 6 }); rbox([12.5, -7, D], [20, 7, D + 12], 0.3, { co: PALE }, '2-', 2); funnel(S, [13, 19.6], 3.6, D + 12, D + 25, { n: 7, co: '#2F5468' }); freefall(S, G, 1.4, D, 8, {});
    moor(S, G, F, fc, { n: 13 }); stern(S, F, 3.4, 9, 10, 5); deckrail(G, F, 1, 256);
    S.cut(2, (x, y) => y < -0.02 && x > 21 && x < 238.5);
    return S.done({ 1: [129.5, -19.4, CZ + 1], 2: [173, -17, CZ + 12], 3: [86, -2.3, CZ + 22.4], 4: [151.2, -H + 7, D + 2.8], 5: [222.5, -0.4, CZ + 30], 6: [38.2, -6, D + 12], 7: [16, -3.6, D + 19], 8: [53, -9, 15], 9: [F.ap - 1.6 * F.e, -2, F.zs - 1.6], 10: [F.ap - 7.5 * F.e, -0.7, 3], 11: [195, -0.4, 1.2], 12: [F.xf + 5, -3.4, 4.6], 13: [266, -6, 29.8] },
      { maxPeel: 2, home: { yaw: 0.98, pitch: 0.32 }, T: S.W(144, 0, 24), D: 1250, fw: 266, fh: 146, form: { Y, hb: F.hb, aft: F.aft, stem: F.stem, T: F.T, B: F.B, D, k: 0.91, X0: 144 }, narrow: { yaw: 0.6, pitch: 0.44, fw: 250, fh: 196 } });
  }

  // ---------------- a small LPG carrier: 100 m long, 17.2 m wide. Three pressure tanks, each made of two round halves side by side.
  function lpg() {
    const F = form({ L: 99.9, B: 17.2, D: 10, T: 6.2, top: 12.8, zs: 2.15, xb: [0.75, 0.84], xr: [0.36, 0.18] }), { Y, D } = F, fc = [88, 12];
    const S = yard(50, 2.62, { 1: [-12, 0, 0], 2: [-8, 0, 0], 3: [0, 0, 6], 4: [0, 0, 9], 5: [0, 0, 6], 6: [0, 0, 13], 7: [0, -7, 6], 8: [0, 0, 11], 9: [0, -6, 8], 10: [-3, 0, 5], 11: [0, -7, 0], 12: [-10, 0, 4], 13: [0, 0, -5], 14: [7, 0, 0] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y), HB = 1.2, XT = [26, 45.2, 64.2, 83], CZ = 5.7, R = 4.2, C = 3;
    shell(S, F, { fc, bulb: 14 }); decking(A, steps(0, 26, 8), () => D, Y, { co: '#7E8F88' }); decking(A, steps(26, 83, 18), () => D, Y, { co: DECK, tag: 1 }); decking(A, [83, 85.5, 88.4], () => D, Y, { co: '#7E8F88' }); fore(S, F, fc, 0);
    tanks(S, F, XT, 0.7, HB, { wall: 0, dh: 13, frames: 24, hop: 0.6 }); for (const x of XT) bulkhead(S, F, x, HB, { co: '#A7B8C2' }); bulkhead(S, F, 7, 5, { co: '#D9D2C1' });
    const a0 = Math.acos(-C / R), out = steps(-a0, a0, 16);
    for (let i = 1; i < XT.length; i++) {
      const a = XT[i - 1] + 1.1, b = XT[i] - 1.1, m = (a + b) / 2, U = [0, 0.12, 0.4, 1, 1.9, 3].map((d) => [a + d, Math.sqrt(1 - Math.pow(1 - d / 3, 2)) || 0.02]), X = U.concat([[m, 1]], U.slice().reverse().map(([x, k]) => [a + b - x, k])), half = Math.sqrt(R * R - C * C);
      for (const s of [1, -1]) for (let j = 1; j < X.length; j++) for (let q = 1; q < out.length; q++) { const p = ([x, k], t) => [x, s * k * Math.max(0, C + R * Math.cos(t)), CZ + k * R * Math.sin(t)]; A([p(X[j - 1], out[q - 1]), p(X[j], out[q - 1]), p(X[j], out[q]), p(X[j - 1], out[q])], { n: 3, co: '#E8E2D4', ci: '#C9D3DA', cut: true, nl: true, sm: 'tank' + i + s, ref: [(X[j - 1][0] + X[j][0] + m * 0.2) / 2.2, s * C, CZ] }); }
      // the wall between the two halves, with the liquid gas in front of it
      const lv = CZ + 0.9, low = X.map(([x, k]) => [x, 0, CZ - k * half]), hi = X.map(([x, k]) => [x, 0, CZ + k * half]).reverse(); A(low.concat(hi), { n: 3, co: '#C9D3DA', ref: [m, 9, CZ], nl: true, tag: -2 }); A([[a + 0.5, -0.05, lv]].concat(X.slice(2, -2).map(([x, k]) => [x, -0.05, CZ - k * half + 0.12]), [[b - 0.5, -0.05, lv]]), { n: 3, co: LIQUID, ref: [m, 9, CZ], nl: true, tag: -2, mt: MATTE });
      for (const x of [a + 3.4, b - 3.4]) for (const s of [1, -1]) { rbox([x - 0.45, Math.min(s * 0.05, s * 6), HB], [x + 0.45, Math.max(s * 0.05, s * 6), CZ - 2.6], 0.1, { co: STEEL, cut: true }); }
      for (const s of [1, -1]) { rod([m + s * 1.6, s * C, 0], 2, CZ + R - 0.5, D + 1.3, 0.95, { n: 4, co: '#C9D3DA' }, 18); for (const d of [-0.4, 0.4]) { rod([m + s * 1.6 + d, s * C, 0], 2, D + 1.2, D + 2, 0.16, { n: 4, co: '#B8441A' }, 10); rod([m + s * 1.6 + d, s * C, 0], 2, D + 2, D + 2.1, 0.32, { n: 4, co: '#D9A441' }, 12); } }
    }
    lines(S, G, D, 27.6, 82, [-1.5, -1, 1, 1.5], 0.15, [0, 0.7, 2.6], { pipe: 6, walk: 6 }); manifold(S, G, F, 45.2, 4, 0.95, 0.17, 7, 1.9);
    rbox([20.6, -3.2, D], [26.6, 3.2, D + 3], 0.15, { n: 5, co: '#F1EEE6' }, '2-', 2); panes(A, [21.4, -3.2, D + 1.2], [1, 0, 0], 3, 1.7, 1.1, 0.9, [0, -1, 0], { n: 5, co: '#8C979D' }); for (const y of [-1.5, 1.5]) { rod([23.6, y, 0], 2, D + 3, D + 3.7, 0.8, { n: 5, co: STEEL }, 16); rod([23.6, y, 0], 2, D + 3.7, D + 3.75, 0.6, { n: 5, co: '#22323D' }, 16); } rod([0, 2.4, D + 2.2], 0, 26.5, 29, 0.22, { n: 5, co: PIPE, mt: METAL }, 10);
    crane(S, G, [51, -5.8, D], 4.6, 8.5, -0.25, 0.35, { n: 9, tag: 1 }); turned([64.2, 4.4, 0], 2, [[D, 0.4], [D + 9, 0.28], [D + 9.2, 0.6], [D + 10.2, 0.6], [D + 10.5, 0]], { n: 8, co: PALE, tag: 1 }, 14); for (const q of [-1, 1]) G.bar([64.2 + q * 1.8, 4.4, D], [64.2, 4.4, D + 5], 0.07, { n: 8, co: STEEL, tag: 1 });
    house(S, G, { x0: 8.6, x1: 19.4, yh: 6.4, z: D, n: 3, wing: 8.6, yb: 5, part: 10 }); funnel(S, [8.9, 11], 1.3, D + 8.4, D + 14, {}); freefall(S, G, 0.6, D, 5.6, { n: 12 });
    floor(S, F, 9, 25.6, 1.3, 5, { n: 11 }); engine(S, 12.5, 20, 1.3, 4.6, 6, F.zs, F.ap - 0.5, { n: 11 }); for (const s of [1, -1]) rbox([20.8, s * 3 - 0.8, 1.3], [24.6, s * 3 + 0.8, 3.2], 0.2, { n: 11, co: '#5E7F6A' });
    moor(S, G, F, fc, {}); stern(S, F, 1.85, 2, 1, 4); deckrail(G, F, 1, 87);
    S.cut(2, (x, y) => y < -0.02 && x > 8 && x < 83.5);
    return S.done({ 1: [F.ap - 7.5 * F.e, -0.3, 1.8], 2: [F.ap - 1.6 * F.e, -1, F.zs - 0.8], 3: [33, -5.6, 8.9], 4: [53.1, -3.9, D + 0.8], 5: [23.6, -3.2, D + 1.6], 6: [74, -0.7, D + 2.6], 7: [45.2, -6.4, D + 2.3], 8: [64.2, 4, D + 8], 9: [51, -6.2, D + 5], 10: [19.4, -2, D + 6], 11: [16, -1.1, 4], 12: [3.4, -0.8, D + 3.5], 13: [54.7, -0.2, 0.6], 14: [F.xf + 2, -1.2, 2.5] },
      { maxPeel: 2, home: { yaw: 0.98, pitch: 0.34 }, T: S.W(50, 0, 9), D: 1250, fw: 266, fh: 146, form: { Y, hb: F.hb, aft: F.aft, stem: F.stem, T: F.T, B: F.B, D, k: 2.62, X0: 50 }, narrow: { yaw: 0.6, pitch: 0.44, fw: 250, fh: 196 } });
  }
  return { lng, lpg };
};
