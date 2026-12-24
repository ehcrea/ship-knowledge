// Ships for dry cargo in 3D, in metres: x forward from the stern, y to port, z up. Hull and shared parts come from the ship builder (kit.js).
(window.SK3D = window.SK3D || {}).cargo = (K) => {
  const { INK, KEEL, MATTE, METAL, PALE, SEABLUE, boat, box, bulkhead, crane, decking, deckrail, engine, floor, fore, form, freefall, funnel, gear, hatch, house, moor, panes, screw, shell, steps, stern, tanks, thruster, wing, yard } = K;
  const STEEL = '#5C6B75', GREY = '#7E8F88', WALL = '#A7B8C2', BOX = ['#B8441A', '#4E6E82', '#C9A24A', '#6E8796', '#5E7F6A'];
  const view = (F, S, k, X0, zt, home, more) => Object.assign({ maxPeel: 2, home: home || { yaw: 0.98, pitch: 0.36 }, T: S.W(X0, 0, zt), D: 1250, fw: 266, fh: 146, form: { Y: F.Y, hb: F.hb, aft: F.aft, stem: F.stem, T: F.T, B: F.B, D: F.D, k, X0 }, narrow: { yaw: 0.6, pitch: 0.46, fw: 250, fh: 196 } }, more);
  // the deck beside an open hatch from xa to xb, w to each side, and the whole deck before and behind it
  function decks(S, F, xa, xb, xe, w, co) { decking(S.A, steps(0, xa, 10), () => F.D, F.Y, { co: GREY }); decking(S.A, steps(xa, xb, 16), () => F.D, F.Y, { co: co || GREY }, () => w); if (xe > xb) decking(S.A, steps(xb, xe, 3), () => F.D, F.Y, { co: GREY }); }

  // ---------------- the multi-purpose ship: 118.55 m long, 15.2 m wide. Three holds under one long hatch, each with another cargo.
  function capricorn() {
    const F = form({ L: 118.55, B: 15.2, D: 8.6, T: 6.3, top: 12.2, zs: 2.15, xb: [0.76, 0.86], xr: [0.36, 0.18] }), { Y, D } = F, fc = [104, 11.2, 33];
    const S = yard(59.3, 2.2, { 1: [-12, 0, 0], 2: [-8, 0, 0], 3: [0, -7, 0], 4: [0, -6, 0], 5: [0, -6, 4], 6: [-9, 0, 4], 7: [0, 4, 8], 8: [-3, 0, 10], 12: [0, 0, 6], 14: [0, 0, -4], 15: [0, 0, 5], 17: [0, 0, 6], 18: [0, 0, 5], 19: [0, 0, 10], 20: [0, 0, 6], 25: [0, 0, -3], 26: [0, 0, 15], 32: [0, 0, 13], 29: [0, 0, -5], 38: [5, 0, 0], 39: [8, 0, 0], 33: [4, 0, 6], 34: [4, 0, 4], 35: [6, 0, 4] });
    const { A, rbox, rod, turned } = S, G = gear(A, S, Y), HB = 1.2, XT = [29, 53, 77.5, 102], W = 5.8;
    shell(S, F, { fc, bulb: 39, part: (x, z) => (z > 7.8 && z < D ? 21 : 0) }); decks(S, F, 29.4, 101.6, 104.4, W); fore(S, F, fc, 0);
    tanks(S, F, XT, 0.9, HB, { wall: 0, top: 25, dh: 29, frames: 24, hop: 0.4 }); bulkhead(S, F, 29, HB, { co: WALL }); bulkhead(S, F, 53, HB, { n: 23, co: '#8C979D' }); bulkhead(S, F, 77.5, HB, { n: 16, co: '#D9B77A' }); bulkhead(S, F, 102, HB, { n: 36, co: WALL }); bulkhead(S, F, 8, 4.5, { co: '#D9D2C1' });
    // hold 1: a long drum on saddles and steel coils; hold 2: bulk cargo; hold 3: rolls of paper
    turned([0, 0, HB + 2.5], 0, [[31.4, 0], [31.7, 1.3], [32.6, 2], [41.6, 2], [42.5, 1.3], [42.8, 0]], { n: 18, co: '#5E7F6A' }, 24); for (const x of [34, 40]) rbox([x - 0.5, -1.9, HB], [x + 0.5, 1.9, HB + 1.3], 0.1, { n: 18, co: '#8E6F4E' });
    for (let i = 0; i < 4; i++) for (const y of [-2.6, 0, 2.6]) for (const [dx, z] of i < 3 ? [[0, 0.95], [0.97, 2.6]] : [[0, 0.95]]) { const x = 45 + i * 1.95 + dx; rod([x, 0, HB + z], 1, y - 0.75, y + 0.75, 0.94, { n: 17, co: '#8C979D', mt: METAL }, 16); rod([x, 0, HB + z], 1, y - 0.78, y + 0.78, 0.36, { n: 17, co: INK }, 10); }
    for (const x of [59.4, 70.8]) turned([x, 0, 0], 2, [[HB, 5.6], [HB + 0.8, 4.9], [HB + 2.4, 2.9], [HB + 3.8, 1.1], [HB + 4.2, 0]], { n: 15, co: '#C9A34E', mt: MATTE }, 24);
    for (let i = 0; i < 13; i++) for (let j = -3; j <= 3; j++) if (Math.abs(j) * 1.42 + 0.8 < F.hb(79.2 + i * 1.5 + 0.7, 1.5) - 0.9) for (const z of i > 9 ? [0] : j === -3 || !i || i === 9 ? [0, 2.3] : [2.3]) G.cyl([79.2 + i * 1.5, j * 1.42, 0], 2, HB + z, HB + z + 2.2, 0.68, { n: 20, co: '#EFEBE0' }, 10);
    const t = hatch(S, G, D, 29.4, 101.6, W, 1.4, 12, 19, 28); for (let i = 0; i < 3; i++) G.slab([94, -5.6, t + i * 0.55], [99.6, 5.6, t + 0.45 + i * 0.55], { n: 32, co: '#5E7F6A', tag: 1 });
    for (let b = 0; b < 3; b++) for (let r = 0; r < 5; r++) for (let h = 0; h < (b < 2 ? 2 : 1); h++) box(G, [33 + b * 6.3, -6.2 + r * 2.5, t + h * 2.6], 6.05, { n: 26, co: BOX[(b * 2 + r * 3 + h) % 5], tag: 1 }, r ? (r === 4 ? '+' : '') : '-');
    for (const x of [33, 39.3, 45.6, 51.8]) for (const s of [1, -1]) rbox([x - 0.3, s * 6.5 - 0.25, D], [x + 0.3, s * 6.5 + 0.25, D + 1.8], 0.05, { n: 24, co: '#D9A441', tag: 1 });
    house(S, G, { x0: 10, x1: 22, yh: 6.2, z: D, n: 4, wing: 7.6, yb: 5, part: 12 }); funnel(S, [10.3, 12.4], 1.4, D + 11.2, D + 17.4, { n: 8, co: SEABLUE }); freefall(S, G, 0.8, D, 6.2, { n: 6 });
    boat(S, [25.4, -5.9, D + 1.6], 3.6, 0, { n: 5 }); for (const x of [24.4, 26.4]) G.bar([x, -5.9, D], [x, -5.9, D + 1.2], 0.1, { n: 5, co: STEEL }); crane(S, G, [26.4, 5.6, D], 5, 7.5, 2.9, 0.75, { n: 7 });
    floor(S, F, 9.5, 28.6, 1.3, 5, {}); engine(S, 12.5, 19, 1.4, 3.6, 6, F.zs, F.ap - 0.5, { n: 3 }); rbox([10.2, -1, 1.4], [12, 1, 3.4], 0.2, { n: 3, co: '#5E7F6A' }); rbox([22, -4, 1.4], [27.6, 4, 4.4], 0.2, { n: 14, co: '#4A5560' }); for (let i = 0; i < 5; i++) for (const y of [-3, -2.2]) turned([22.6 + i * 1, y, 0], 2, [[4.45, 0.3], [5.9, 0.3], [6.2, 0.12], [6.4, 0]], { n: 4, co: '#B8441A' }, 12);
    for (const s of [1, -1]) { const y = s * Y(105.4, fc[1]) * 0.8; A([[105.4, y, fc[1]], [107, 0, fc[1]], [107, 0, fc[1] + 1.5], [105.4, y, fc[1] + 1.5]], { n: 34, co: PALE, ci: '#D5D2C8', ref: [103, 0, 11] }); } thruster(S, F, 107.5, 2.6, 0.75, 38);
    moor(S, G, F, fc, { n: 35 }); stern(S, F, 1.85, 2, 1, 4); deckrail(G, F, 1, 103);
    S.cut(2, (x, y) => y < -0.02 && x > 9 && x < 102.5);
    return S.done({ 1: [F.ap - 7.5 * F.e, -0.3, 1.8], 2: [F.ap - 1.6 * F.e, -1, F.zs - 0.8], 3: [16, -0.9, 3.6], 4: [24.6, -3.3, 5.4], 5: [25.4, -6.7, D + 1.6], 6: [3.8, -0.8, D + 3.8], 7: [26.4, 5.2, D + 4], 8: [11.4, -1.4, D + 14], 12: [22, -2, D + 6], 14: [25, -4, 3], 15: [59.4, -2.9, HB + 2.4], 16: [77.5, -3, 6], 17: [47.9, -3.4, HB + 2.6], 18: [36, -1.9, HB + 3], 19: [70, -3, t], 20: [86, -4.9, HB + 3], 21: [62, -7.6, 8.2], 23: [53, -3, 7], 24: [33, -6.75, D + 1], 25: [66, -3, HB], 26: [42, -6.2, t + 1.3], 28: [86, -6.05, D + 0.7], 29: [90, -0.2, 0.6], 32: [96.8, -5, t + 1.5], 33: [105.3, -0.3, 17], 34: [106.2, -Y(105.4, fc[1]) * 0.4, fc[1] + 1], 35: [109, -1, fc[1] + 1], 36: [102, -2.5, 6.5], 38: [107.5, -Y(107.5, 2.6) - 0.1, 2.6], 39: [F.xf + 1.8, -1.1, 2.5] }, view(F, S, 2.2, 59.3, 9));
  }

  // ---------------- the reefer: 150 m long, 22 m wide and slender. Four insulated holds with tweendecks, air ducts, cranes and cooled containers.
  function reefer() {
    const F = form({ L: 150, B: 22, D: 13.2, T: 8.8, top: 17.4, zs: 3, pe: 0.72, xb: [0.49, 0.71], xr: [0.54, 0.28] }), { Y, D } = F, fc = [130, 16.2];
    const S = yard(75, 1.75, { 1: [0, 0, 7], 2: [0, 0, 12], 3: [0, 0, 22], 4: [0, 0, 17], 5: [0, -9, 0], 6: [0, 0, 9], 7: [-6, 0, 6], 8: [0, -9, -3], 9: [-12, 0, 0], 10: [-17, 0, 0], 11: [9, 0, 0], 12: [8, 0, 5] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y), HB = 1.5, XT = [30, 54, 78, 102, 124], W = 5.4;
    shell(S, F, { fc, bulb: 11, co: '#EDEAE2', part: (x, z) => (z > D && x > 132 ? 12 : 0) }); decking(A, steps(0, 124, 36), () => D, Y, { co: '#6E8E7C' }, (x) => (XT.some((a, i) => i < 4 && x > a + 3 && x < a + 19) ? W : 0)); decking(A, steps(124, 130.6, 3), () => D, Y, { co: '#6E8E7C' }); fore(S, F, fc, 12);
    tanks(S, F, XT, 0.8, HB, { wall: 0, dh: 0, frames: 24, hop: 1 }); for (const x of XT) bulkhead(S, F, x, HB, { co: '#D9D2C1' }); bulkhead(S, F, 22, 2, { co: '#D9D2C1' }); bulkhead(S, F, 9, 7, { co: '#D9D2C1' });
    const LV = [HB, 4.4, 7.3, 10.2], in_ = (x, z) => Math.max(0.6, Math.min(F.hb(x, z), Y(x, z + 1)) - 1.1);
    for (let i = 0; i < 4; i++) {
      const a = XT[i], b = XT[i + 1], m = (a + b) / 2;
      for (const z of LV) {
        const xs = steps(a + 0.2, b - 0.2, 3); if (z > HB) for (let j = 1; j < 4; j++) for (const s of [1, -1]) A([[xs[j - 1], 0, z], [xs[j], 0, z], [xs[j], s * in_(xs[j], z), z], [xs[j - 1], s * in_(xs[j - 1], z), z]], { n: 1, co: '#A9B4BA', ref: [m, 0, 0], cut: true });
        // pallets of fruit on the far side, and on the near side of the top deck, which shows under the hatches
        for (let x = a + 3.2, j = 0; x < b - 2; x += 2.9, j++) for (const s of z > 10 ? [1, -1] : [1]) { const w = Math.min(in_(x, z), in_(x + 2.3, z)) - 0.5; if (w < 1) continue; G.slab([x, Math.min(s * 0.3, s * w), z + 0.1], [x + 2.3, Math.max(s * 0.3, s * w), z + 2], { n: 1, co: (j + i + Math.round(z)) % 2 ? '#E2B13C' : '#7FA65A', cut: true, mt: MATTE }); }
      }
      // the duct that brings the cold air down, with an opening at each deck, and the fan house above it
      { const w = Math.min(3.4, in_(a + 0.6, HB + 1)); rbox([a + 0.4, 0.2, HB], [a + 2.2, w, D], 0.1, { n: 6, co: '#9FC1CF' }); for (const z of LV) panes(A, [a + 2.2, 0.6, z + 0.4], [0, 1, 0], 1, 1, w - 0.8, 0.6, [1, 0, 0], { n: 6, co: '#4E8FB3' }); }
      for (const s of [1, -1]) { rbox([a + 20.4, s * 7 - 1, D], [a + 22.6, s * 7 + 1, D + 2.4], 0.15, { n: 6, co: PALE }, '2-', 2); if (Y(a + 22, D) > 8.4) for (let k = 0; k < 4; k++) G.slab([a + 20.7, s * 8.03 - 0.03, D + 0.6 + k * 0.4], [a + 22.3, s * 8.03 + 0.03, D + 0.8 + k * 0.4], { n: 6, co: STEEL }); }
      const t = hatch(S, G, D, a + 3, a + 19, W, 1.5, 4, 2, 0, '#2F5468');
      for (let c = 0; c < 2; c++) for (let r = 0; r < 4; r++) for (let h = 0; h < 2; h++) box(G, [a + 4.6 + c * 6.4, -5 + r * 2.52, t + h * 2.6], 6.05, { n: 4, co: '#F3F0E8', tag: 1 }, r ? (r === 3 ? '+' : '') : '-', true);
      if (i) crane(S, G, [a + 0.6, i === 1 ? 7.6 : -7.6, D], 10.4, 15.5, Math.PI - (i === 1 ? 0.12 : -0.12), 0.3, { n: 3 });
    }
    // the refrigeration machinery between the holds and the engine room: compressors below, receivers and a cooler above
    floor(S, F, 22.2, 29.8, 6.4, 8, { n: 5 }); for (const y of [-3.4, 0.6]) { rbox([23.4, y, 6.5], [26, y + 2.2, 8.2], 0.25, { n: 5, co: '#5E7F6A' }); rod([0, y + 1.1, 7.4], 0, 26, 28.4, 0.7, { n: 5, co: '#B4C8D3', mt: METAL }, 14); rod([0, y + 1.1, 10.6], 0, 23, 28.8, 0.8, { n: 5, co: '#C9D3DA' }, 16); G.bar([25, y + 1.1, 8.2], [25, y + 1.1, 10], 0.14, { n: 5, co: '#4E8FB3' }); }
    floor(S, F, 11, 29.6, 2.2, 6, { n: 8 }); engine(S, 16.4, 23.6, 2.2, 6, 7, F.zs, F.ap - 0.6, { n: 8 });
    house(S, G, { x0: 9.4, x1: 20.6, yh: 8.2, z: D, n: 5, wing: 11, yb: 6.4, part: 7 }); funnel(S, [9.8, 12.2], 1.9, D + 14, D + 21.6, {}); freefall(S, G, 0.6, D, 6.8, {});
    for (const s of [1, -1]) A([[126, s * (Y(126, 11.2) + 0.03), 11.2], [139, s * (Y(139, 11.2) + 0.03), 11.2], [139, s * (Y(139, 12) + 0.03), 12], [126, s * (Y(126, 12) + 0.03), 12]], { co: '#2F5468', nl: true, ref: [130, 0, 11] });
    moor(S, G, F, fc, { n: 12 }); stern(S, F, 2.6, 9, 10, 5); deckrail(G, F, 1, 129);
    S.cut(2, (x, y) => y < -0.02 && x > 10 && x < 124.5);
    return S.done({ 1: [66, -1.2, 10.2], 2: [40, -5.7, D + 1.8], 3: [78.6, -8.2, D + 9], 4: [91, -5, D + 5], 5: [26, -3.4, 7.4], 6: [51.6, -8, D + 1.2], 7: [20.6, -2.4, D + 9], 8: [20, -1.4, 4.6], 9: [F.ap - 1.6 * F.e, -1.4, F.zs - 1.1], 10: [F.ap - 7.5 * F.e, -0.4, 2.5], 11: [F.xf + 2.6, -1.7, 3.5], 12: [136, -3.4, 16.2] }, view(F, S, 1.75, 75, 14));
  }

  // ---------------- the coaster: 88 m long, 13.4 m wide. One long hold, loose hatch covers moved by a gantry, and a wheelhouse that can sink.
  function coaster() {
    const F = form({ L: 88, B: 13.4, D: 7, T: 5.3, top: 10.8, bulb: 0, zs: 1.8, xb: [0.8, 0.88], xr: [0.3, 0.14] }), { Y, D } = F, fc = [79, 9.4, 9];
    const S = yard(44, 2.95, { 1: [0, 0, -3], 2: [0, 0, 4], 3: [0, 0, 5], 4: [0, 0, 8], 5: [0, 0, 11], 6: [0, 0, 10], 7: [0, 0, 4], 8: [2, 0, 9], 9: [3, 0, 6], 10: [5, 0, 2], 11: [0, -7, 0], 12: [-6, 0, 0], 13: [-10, 0, 0], 14: [5, 0, 0] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y), HB = 0.9, W = 5.1;
    shell(S, F, { fc, co: '#2F4F6B', part: (x, z) => (z > D && x > 80.5 ? 10 : 0) }); decks(S, F, 16.4, 76, 79.4, W); fore(S, F, fc, 10);
    tanks(S, F, steps(16, 76.4, 5), 0.8, HB, { wall: 1, dh: 0, frames: 24, hop: 0.3 }); bulkhead(S, F, 16, HB, { co: WALL }); bulkhead(S, F, 76.4, HB, { co: WALL }); bulkhead(S, F, 2.4, 4.4, { co: '#D9D2C1' });
    for (let i = 0; i < 8; i++) for (const y of [-3, 0, 3]) for (const [dx, z] of i > 1 && i < 6 ? [[0, 0.95], [0.98, 2.62]] : [[0, 0.95]]) { const x = 18.4 + i * 1.98 + dx; rod([x, 0, HB + z], 1, y - 0.8, y + 0.8, 0.95, { n: 2, co: '#8C979D', mt: METAL }, 16); rod([x, 0, HB + z], 1, y - 0.83, y + 0.83, 0.36, { n: 2, co: INK }, 10); }
    for (let i = 0; i < 6; i++) for (let h = 0; h < (i < 5 ? 4 : 2); h++) for (const y of [-4.2, -1.4, 1.4]) { const x = 37 + i * 6, z = HB + 0.15 + h * 1.3; G.slab([x, y, z], [x + 5.6, y + 2.7, z + 1.15], { n: 3, co: (i + h) % 2 ? '#C79A5B' : '#B98A4C', mt: MATTE }); for (const d of [1.4, 4.2]) G.slab([x + d - 0.06, y - 0.03, z - 0.02], [x + d + 0.06, y + 2.73, z + 1.18], { n: 3, co: INK }); }
    const t = hatch(S, G, D, 16.4, 76, W, 1.3, 1, 0, 0, '#5C6B75'), N = 11, d = (76 - 16.4) / N; S.polys.splice(0, S.polys.length, ...S.polys.filter((q) => q.tag !== 1)); // the coaming only: the covers are loose pontoons
    for (let i = 0; i < N; i++) if (i !== 6) { const a = 16.4 + d * i + 0.05, b = a + d - 0.1, o = { n: 4, co: '#3E6E99', tag: 1 }; rbox([a, -W - 0.3, t - 0.5], [b, W + 0.3, t + 0.15], 0.08, o, '2-'); for (let x = a + 1; x < b - 0.4; x += 1.1) G.slab([x, -W, t + 0.15], [x + 0.14, W, t + 0.24], o); for (const s of [1, -1]) rbox([a + d / 2 - 0.4, s * 3.4 - 0.15, t + 0.15], [a + d / 2 + 0.4, s * 3.4 + 0.15, t + 0.5], 0.05, Object.assign({}, o, { co: '#D9A441' }), '2-'); }
    // the gantry runs on the coaming; it holds the cover it has just lifted
    { const a = 16.4 + d * 6 - 0.6, b = a + d + 1.2, z = D + 7, o = { n: 5, co: '#D9A441' }; for (const s of [1, -1]) { for (const x of [a, b]) { G.bar([x, s * 5.75, D + 0.5], [x, s * 5.75, z], 0.2, o); rod([x, 0, D + 0.4], 1, Math.min(s * 5.55, s * 5.95), Math.max(s * 5.55, s * 5.95), 0.36, { n: 5, co: INK }, 14); } G.bar([a, s * 5.75, z], [b, s * 5.75, z], 0.22, o); G.bar([a, s * 5.75, D + 1.3], [b, s * 5.75, D + 1.3], 0.16, o); G.bar([a, s * 5.75, D + 1.3], [b, s * 5.75, z], 0.08, o); for (const x of [a + 1.4, b - 1.4]) G.bar([x, s * 3.4, z], [x, s * 3.4, z - 2], 0.05, { n: 5, co: INK }); }
      for (const x of [a, b]) G.bar([x, -5.75, z], [x, 5.75, z], 0.24, o); rbox([a + 0.65, -W - 0.2, z - 2.6], [b - 0.65, W + 0.2, z - 2], 0.08, { n: 5, co: '#3E6E99' }, '', 1); }
    // two low decks of cabins, a column, and the wheelhouse that slides down it
    { const P = { n: 7 }, w = (n, co) => ({ n, co }); for (const [x0, x1, y, z] of [[2.6, 14.4, 5.4, D], [3.4, 13.8, 4.8, D + 2.6]]) { rbox([x0, -y, z], [x1, y, z + 2.6], 0.2, w(7, PALE), '2-', 2); G.slab([x0 - 0.7, -y - 0.6, z + 2.52], [x1 + 0.3, y + 0.6, z + 2.64], w(7, '#D5D2C8'), null, false); for (const s of [1, -1]) panes(A, [x0 + 1, s * y, z + 1], [1, 0, 0], 5, 2, 0.8, 0.9, [0, s, 0], P); panes(A, [x1, -3.6, z + 1], [0, 1, 0], 4, 2.1, 0.8, 0.9, [1, 0, 0], P); }
      G.rail([[14, -5.2, D + 5.25], [2.9, -5.2, D + 5.25], [2.9, 5.2, D + 5.25], [14, 5.2, D + 5.25]], P, 2.4); const z = D + 5.2, zw = D + 9.4; rbox([6.6, -1.5, z], [9.6, 1.5, zw], 0.15, w(6, '#8C979D'), '2-', 2); for (const s of [1, -1]) for (const x of [6.9, 9.3]) G.bar([x, s * 1.62, z], [x, s * 1.62, zw], 0.1, { n: 6, co: '#A9B4BA', mt: METAL });
      rbox([4, -3.8, zw], [12.4, 3.8, zw + 2.8], 0.3, w(6, PALE), '', 2); panes(A, [12.4, -3.4, zw + 1.1], [0, 1, 0], 5, 1.4, 1.2, 1.2, [1, 0, 0], { n: 6 }); for (const s of [1, -1]) panes(A, [5, s * 3.8, zw + 1.1], [1, 0, 0], 5, 1.4, 1.2, 1.2, [0, s, 0], { n: 6 }); panes(A, [4, -3, zw + 1.1], [0, 1, 0], 4, 1.6, 1.2, 1.2, [-1, 0, 0], { n: 6 }); rbox([3.6, -4.2, zw + 2.78], [12.9, 4.2, zw + 3], 0.06, w(6, '#5C6B75')); G.rail([[12.6, -3.9, zw + 3], [4, -3.9, zw + 3], [4, 3.9, zw + 3], [12.6, 3.9, zw + 3]], { n: 6 }, 2.4);
      rod([8.4, 0, 0], 2, zw + 3, zw + 5, 0.16, w(6, PALE), 10); rbox([8.2, -1.7, zw + 5], [8.6, 1.7, zw + 5.3], 0.1, w(6, PALE)); }
    funnel(S, [14.5, 15.9], 0.9, D, D + 7.2, { n: 8, co: '#2F4F6B' }); boat(S, [4.4, 5.9, D + 4], 4.4, 0, {}); for (const x of [3, 5.8]) G.bar([x, 5.9, D], [x, 5.9, D + 3.3], 0.1, { co: STEEL });
    floor(S, F, 3.4, 15.6, 1, 4.6, { n: 11 }); engine(S, 6.4, 12, 1, 3.2, 6, F.zs, F.ap - 0.4, { n: 11 }); rbox([12.4, 1.6, 1], [15, 3.2, 2.6], 0.15, { n: 11, co: '#5E7F6A' }); rbox([12.4, -3.2, 1], [15, -1.6, 2.6], 0.15, { n: 11, co: '#5E7F6A' });
    thruster(S, F, 78.6, 2.2, 0.65, 14); moor(S, G, F, fc, { n: 10 }); stern(S, F, 1.55, 12, 13, 4); deckrail(G, F, 1, 78);
    S.cut(2, (x, y) => y < -0.02 && x > 2.5 && x < 76.9);
    return S.done({ 1: [34.6, 3, HB], 2: [22.4, -3.8, HB + 1.2], 3: [51.8, -4.2, HB + 3.4], 4: [30, -5.4, t], 5: [52, -5.95, D + 6], 6: [12.4, -2, D + 11], 7: [8, -5.4, D + 1.4], 8: [15.2, -0.9, D + 5.4], 9: [79.6, -0.3, 15], 10: [82, -2, 9.4], 11: [9, -0.8, 2.8], 12: [F.ap - 1.6 * F.e, -0.8, F.zs - 0.7], 13: [F.ap - 7.5 * F.e, -0.3, 1.6], 14: [78.6, -Y(78.6, 2.2) - 0.1, 2.2] }, view(F, S, 2.95, 44, 9));
  }

  // ---------------- the semi-submersible heavy-lift ship: 217 m long, 63 m wide. A jack-up rig stands on the open deck; ballast tanks sink the ship under it.
  function heavylift() {
    const F = form({ L: 217, B: 63, D: 13, T: 9.4, top: 21.4, e: 1.2, zs: 3.2, bulb: [8, 4], xb: [0.84, 0.88], xr: [0.27, 0.12], tw: 30 }), { Y, D, H } = F, fc = [177, 20];
    const S = yard(108, 1.14, { 1: [0, 0, 4], 2: [0, 0, 36], 3: [0, 0, 14], 4: [-14, 0, 0], 5: [0, 0, -14], 6: [0, 0, 18], 7: [14, 0, 8], 8: [14, 0, 0], 9: [-12, 0, -6], 10: [-22, 0, -4] }), { A, rbox, rod, turned } = S, G = gear(A, S, Y), GOLD = '#DDAF3E';
    shell(S, F, { fc, co: GOLD }); decking(A, steps(0, 178, 30), () => D, Y, { n: 1, co: '#8C979D', cut: false }); fore(S, F, fc, 0);
    for (let x = 14; x < 176; x += 13.5) for (const s of [1, -1]) A([[x, s * 6, D + 0.02], [x + 0.3, s * 6, D + 0.02], [x + 0.3, s * (Y(x, D) - 1), D + 0.02], [x, s * (Y(x, D) - 1), D + 0.02]], { n: 1, co: '#6E7B84', nl: true, ref: [x, s * 9, 0] });
    // the ballast tanks along the side, half full, seen when the side is cut away
    { let xa = 16; while (F.hb(xa, 0.9) < 13.6) xa += 1; const XT = steps(xa, 172, 7), a = -13, y = (x, z) => -Math.max(13.2, F.hb(x, z) - 0.5), zz = [0.9, 2.4, 5, 7, D - 0.1], o = (co, r) => ({ n: 5, co, ref: r, nl: true });
      for (const x of XT) for (let k = 1; k < 5; k++) A([[x, a, zz[k - 1]], [x, y(x, zz[k - 1]), zz[k - 1]], [x, y(x, zz[k]), zz[k]], [x, a, zz[k]]], o('#A7B8C2', [x + 1, -20, 5]));
      for (let i = 1; i < 8; i++) { const p = XT[i - 1], q = XT[i], m = (p + q) / 2, lv = [7, 7.8, 6.4, 7.4, 6.8, 7.6, 7][i - 1]; A([[p, a, 0.9], [q, a, 0.9], [q, a, D - 0.1], [p, a, D - 0.1]], o('#C9D9E2', [m, 0, 6])); A([[p, a, lv], [q, a, lv], [q, y(q, lv), lv], [p, y(p, lv), lv]], Object.assign(o('#7FA9C0', [m, -20, 0]), { mt: MATTE }));
        for (const [u, v] of [[0.9, 1.6], [1.6, 3], [3, lv]]) A([[p, y(p, u) + 0.1, u], [q, y(q, u) + 0.1, u], [q, y(q, v) + 0.1, v], [p, y(p, v) + 0.1, v]], Object.assign(o('#5F93B0', [m, 0, 5]), { tag: -2, mt: MATTE })); rod([q - 2.4, a - 1.2, 0], 2, 0.6, D - 0.2, 0.35, { n: 5, co: '#5E7F6A' }, 10); } }
    // cribbing on deck, and the braces that hold the cargo at sea
    for (let i = 0; i < 9; i++) for (const y of [-20, -7, 7, 20]) rbox([44 + i * 11.6, y - 4, D], [46 + i * 11.6, y + 4, D + 2.4], 0.1, { n: 3, co: '#8E6F4E', mt: MATTE }, '2-'); for (const y of [-20, -8, 8, 20]) { G.bar([34, y, D], [42.6, y, D + 6.6], 0.4, { n: 3, co: '#B8441A', tag: 1 }); G.bar([148.4, y, D], [139.8, y, D + 6.6], 0.4, { n: 3, co: '#B8441A', tag: 1 }); }
    // the jack-up rig: hull, three lattice legs, derrick, cabins, helideck and crane
    { const c = (co) => ({ n: 2, co, tag: 1 }), z0 = D + 2.4, z1 = z0 + 7.6; rbox([42, -26, z0], [140, 26, z1], 1, c('#D8D2C4'), '', 2); G.rail([[42.6, -25.4, z1], [139.4, -25.4, z1], [139.4, 25.4, z1], [42.6, 25.4, z1], [42.6, -25.4, z1]], { n: 2, tag: 1 }, 8);
      const lattice = (x, y, w0, w1, a, b, n, r, co) => { const C = [[-1, -1], [1, -1], [1, 1], [-1, 1]], p = (q, u) => { const w = w0 + (w1 - w0) * u; return [x + C[q % 4][0] * w, y + C[q % 4][1] * w, a + (b - a) * u]; }; for (let q = 0; q < 4; q++) { G.bar(p(q, 0), p(q, 1), r, c(co)); for (let i = 0; i < n; i++) { G.bar(p(q + i % 2, i / n), p(q + 1 - i % 2, (i + 1) / n), r * 0.45, c(co)); G.bar(p(q, (i + 1) / n), p(q + 1, (i + 1) / n), r * 0.45, c(co)); } } };
      for (const [x, y] of [[52, -17], [52, 17], [130, 0]]) { rbox([x - 5.4, y - 5.4, z1 - 0.5], [x + 5.4, y + 5.4, z1 + 4.6], 0.4, c('#8C979D'), '2-', 2); lattice(x, y, 3.6, 3.6, D + 0.4, 74, 10, 0.5, '#2B4256'); rbox([x - 4.4, y - 4.4, z0 - 1.6], [x + 4.4, y + 4.4, z0], 0.5, c(STEEL)); }
      rbox([84, -9, z1], [102, 9, z1 + 4.5], 0.4, c(STEEL), '2-', 2); lattice(93, 0, 5, 1.6, z1 + 4.5, z1 + 40, 7, 0.36, '#B8441A'); rbox([90.8, -2.2, z1 + 40], [95.2, 2.2, z1 + 42], 0.2, c(INK)); rbox([104, -22, z1], [122, 22, z1 + 3.2], 0.3, c(PALE), '2-', 2); rbox([106, -20, z1 + 3.2], [121, 8, z1 + 6.4], 0.3, c(PALE), '2-', 2);
      for (const [y, z, n] of [[22, z1, 7], [20, z1 + 3.2, 6]]) panes(A, [106.6, -y, z + 1.1], [1, 0, 0], n, 2.3, 1.2, 1, [0, -1, 0], { n: 2, tag: 1 });
      rod([36, 0, 0], 2, z1 + 3, z1 + 3.5, 10, c('#5E7F6A'), 24); for (const s of [1, -1]) { G.bar([42.4, s * 5, z1 - 3], [36, s * 5, z1 + 3], 0.35, c(STEEL)); G.slab([35.1, Math.min(s * 1.6, s * 2.3), z1 + 3.5], [38.9, Math.max(s * 1.6, s * 2.3), z1 + 3.56], c('#F1EEE6')); } G.slab([36.6, -1.7, z1 + 3.5], [37.4, 1.7, z1 + 3.56], c('#F1EEE6'));
      for (const [x, y, a] of [[78, -22, 2.8], [110, 24, 0.3]]) crane(S, G, [x, y, z1], 9, 26, a, 0.5, c('#D9A441')); for (const x of [64, 70, 76]) rod([x, 14, 0], 2, z1, z1 + 5, 2.2, c('#C9D3DA'), 16); }
    for (const s of [1, -1]) { const lo = Math.min(s * 17, s * 29.4), hi = Math.max(s * 17, s * 29.4); rbox([1, lo, D], [11.5, hi, D + 15], 0.4, { n: 4, co: GOLD }, '2-', 2); G.rail([[1.4, lo + 0.4, D + 15], [11, lo + 0.4, D + 15], [11, hi - 0.4, D + 15], [1.4, hi - 0.4, D + 15], [1.4, lo + 0.4, D + 15]], { n: 4 }, 3); G.stairs([11.9, s * 18, D], [11.9, s * 27, D + 7], 1, { n: 4, co: STEEL }); }
    house(S, G, { x0: 182, x1: 197, yh: 20, z: fc[1], n: 4, wing: 29, yb: 14, part: 6 }); funnel(S, [182.6, 187], 2.4, fc[1] + 11.2, fc[1] + 21, {}); for (const s of [1, -1]) { boat(S, [189, s * 23.2, fc[1] + 4.2], 8, 0, {}); for (const x of [186.4, 191.6]) G.bar([x, s * 23.2, fc[1]], [x, s * 23.2, fc[1] + 3], 0.18, { co: STEEL }); }
    // two propellers on open shafts, each with its own rudder
    for (const s of [1, -1]) { const y = s * 13, x = 12; screw(S, [x, y, F.zs], 2.7, 9, 4); rod([0, y, F.zs], 0, x + 0.6, 46, 0.42, { n: 9, co: '#8C979D', mt: METAL }, 12); G.bar([x + 4, y, F.zs], [x + 5, y, 8.4], 0.35, { n: 9, co: KEEL }); wing(S, A, [[x - 3.4, 4.4, 0.9, 0.7], [x - 3.2, 4.8, 1.1, 7.4]], { n: 10, co: KEEL }, y); rod([x - 5, y, 0], 2, 7.2, 9, 0.5, { n: 10, co: STEEL }, 12); }
    thruster(S, F, 190, 4.4, 1.5, 8); moor(S, G, F, [199, 20], { n: 7 }); deckrail(G, F, 13, 176);
    S.cut(2, (x, y, z) => y < -12 && z > 0.6 && x > 20 && x < 172);
    return S.done({ 1: [160, -12, D], 2: [80, -26, D + 6], 3: [67.2, -24, D + 1.2], 4: [6, -29.4, D + 8], 5: [125, -13.1, 10.4], 6: [197, -5, fc[1] + 7], 7: [203.6, -4, fc[1] + 1], 8: [190, -Y(190, 4.4) - 0.1, 4.4], 9: [12, -14.5, F.zs - 1], 10: [7, -13.8, 4] }, view(F, S, 1.14, 108, 30, { yaw: 0.92, pitch: 0.34 }));
  }
  return { capricorn, reefer, coaster, heavylift };
};
