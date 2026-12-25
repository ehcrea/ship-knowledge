  // Shared by the two offshore families (offshore.js and special.js); hull3d.py puts it in place of their /*OFF*/.
  const { INK, KEEL, MATTE, METAL, PALE, SEABLUE, anchors, boat, box, bulkhead, clamp, crane, decking, floor, fore, form, gear, panes, screw, shell, soft, steps, stern, thruster, twin, yard } = K;
  const STEEL = '#5C6B75', GREY = '#7E8F88', EDGE = '#D5D2C8', WALL = '#D9D2C1', GOLD = '#D9A441', ORANGE = '#E07B2A', RED = '#B8432C';
  const view = (F, S, k, X0, zt, more) => Object.assign({ maxPeel: 2, home: { yaw: 0.98, pitch: 0.34 }, T: S.W(X0, 0, zt), D: 1250, fw: 266, fh: 146, form: { Y: F.Y, hb: F.hb, aft: F.aft, stem: F.stem, T: F.T, B: F.B, D: F.D, k, X0 }, narrow: { yaw: 0.6, pitch: 0.44, fw: 250, fh: 196 } }, more);
  const dome = (S, x, y, z, r, o) => S.turned([x, y, 0], 2, [[z, r * 0.4], [z + r * 0.7, r * 0.45], [z + r * 0.8, r * 0.8], [z + r * 1.5, r], [z + r * 2.2, r * 0.75], [z + r * 2.6, 0]], Object.assign({ co: PALE }, o), 14);
  function mast(S, G, x, z, h, o) { const c = (co) => Object.assign({ co }, o); S.turned([x, 0, 0], 2, [[z, 0.45], [z + h * 0.6, 0.3], [z + h, 0.12]], c(PALE), 12); for (const [t, w] of [[0.42, 1.7], [0.66, 1.2]]) { G.slab([x - 0.3, -0.8, z + h * t], [x + 1.6, 0.8, z + h * t + 0.12], c(EDGE)); S.rbox([x + 0.9, -w, z + h * t + 0.5], [x + 1.2, w, z + h * t + 0.8], 0.09, c(PALE)); G.bar([x + 1.05, 0, z + h * t], [x + 1.05, 0, z + h * t + 0.55], 0.14, c(STEEL)); } G.bar([x, -2, z + h * 0.85], [x, 2, z + h * 0.85], 0.07, c(PALE)); }
  // The house over the bow: n decks with a sloping front, and a wheelhouse with windows all round that leans out. acc, br, ms: the parts of the decks, the bridge and the mast.
  function tower(S, G, o) {
    const { A, rbox } = S, { x0, x1, yh, z, n, wing, yb, bl } = o, H = 2.8, c = (n, co) => ({ n, co }), xm = (x0 + x1) / 2;
    for (let t = 0; t < n; t++) {
      const p = o.low && t === 0 ? o.low : o.acc, a = z + t * H, b = a + H, xe = x1 - t * 0.9, m = (q) => [q[0] > xm ? q[0] - (q[2] - a) / H * 0.9 : q[0], q[1], q[2]], nx = Math.floor((xe - x0 - 3.4) / 2.1), ny = Math.floor((2 * yh - 1.6) / 2.1);
      rbox([x0, -yh, a], [xe, yh, b], 0.2, c(p, PALE), '2-2+', 2, m); G.slab([x0 - 1.2, -yh - 0.7, b - 0.08], [xe - 0.6, yh + 0.7, b + 0.06], c(p, EDGE), null, false);
      for (let i = 0; i < ny; i++) { const y = -ny * 1.05 + 0.5 + i * 2.1; A([[xe + 0.04, y, a + 1.1], [xe + 0.04, y + 1.1, a + 1.1], [xe + 0.04, y + 1.1, a + 2], [xe + 0.04, y, a + 2]].map(m), { n: p, co: INK, nl: true, ref: [xm, 0, a] }); }
      panes(A, [x0, -ny * 1.05 + 0.5, a + 1.1], [0, 1, 0], ny, 2.1, 0.8, 0.9, [-1, 0, 0], { n: p });
      for (const s of [1, -1]) { panes(A, [x0 + 2.2, s * yh, a + 1.1], [1, 0, 0], nx, 2.1, 0.85, 0.9, [0, s, 0], { n: p }); panes(A, [x0 + 0.7, s * yh, a + 0.15], [1, 0, 0], 1, 1, 0.85, 1.95, [0, s, 0], c(p, '#8C979D')); G.rail([[xe - 0.8, s * (yh + 0.6), b], [x0 - 1.1, s * (yh + 0.6), b], [x0 - 1.1, s * yh * 0.35, b]], { n: p }, 3.6); }
      G.stairs([x0 - 0.65, (t % 2 ? 0.9 : 0.5) * yh, a], [x0 - 0.65, (t % 2 ? 0.5 : 0.9) * yh, b], 0.8, c(p, '#8C979D'));
    }
    const zb = z + n * H, xe = x1 - n * 0.9 - 0.3, xa = xe - bl, h = 2.9, zt = zb + h, cx = (xa + xe) / 2, B = { n: o.br, co: PALE }, g = { n: o.br, co: INK, nl: true }, lean = (p) => { const k = 1 + 0.07 * (p[2] - zb) / h; return [cx + (p[0] - cx) * k, p[1] * k, p[2]]; };
    rbox([xa, -yb, zb], [xe, yb, zt], 0.3, B, '2-2+', 3, lean); rbox([xa - 0.9, -yb - 0.9, zt], [xe + 0.9, yb + 0.9, zt + 0.22], 0.08, c(o.br, STEEL));
    const z1 = zb + 1.05, z2 = zb + 2.55, nx = Math.round((bl - 0.8) / 1.5), ny = Math.round((2 * yb - 0.8) / 1.5), dx = (bl - 0.8) / nx, dy = (2 * yb - 0.8) / ny;
    for (const s of [1, -1]) for (let i = 0; i < nx; i++) { const a = xa + 0.4 + i * dx, y = s * (yb + 0.03); A([[a, y, z1], [a + dx - 0.14, y, z1], [a + dx - 0.14, y, z2], [a, y, z2]].map(lean), Object.assign({ ref: [cx, 0, zb] }, g)); }
    for (const x of [xe + 0.03, xa - 0.03]) for (let i = 0; i < ny; i++) { const a = -yb + 0.4 + i * dy; A([[x, a, z1], [x, a + dy - 0.14, z1], [x, a + dy - 0.14, z2], [x, a, z2]].map(lean), Object.assign({ ref: [cx, 0, zb] }, g)); }
    for (const s of [1, -1]) { const lo = Math.min(s * yb, s * wing), hi = Math.max(s * yb, s * wing); rbox([xe - 3.4, lo, zb - 0.1], [xe, hi, zb + 0.12], 0.06, c(o.br, EDGE)); G.slab([xe - 3.4, s * wing - 0.07, zb], [xe, s * wing + 0.07, zb + 1.15], B); G.slab([xe - 0.14, lo, zb], [xe, hi, zb + 1.15], B); G.slab([xe - 2, s * wing - 0.25, zb + 1.15], [xe - 1.4, s * wing + 0.25, zb + 1.6], c(o.br, s > 0 ? '#C2412B' : '#3E8E5A')); }
    const q = zt + 0.22; G.rail([[xe + 0.6, -yb - 0.6, q], [xe + 0.6, yb + 0.6, q], [xa - 0.6, yb + 0.6, q], [xa - 0.6, -yb - 0.6, q], [xe + 0.6, -yb - 0.6, q]], { n: o.br }, 3); mast(S, G, cx, q, o.mh || 8, { n: o.ms });
    // exhaust casings behind the house
    for (const s of o.plain ? [] : [1, -1]) { const lo = Math.min(s * (yh - 1.9), s * (yh - 0.3)), hi = Math.max(s * (yh - 1.9), s * (yh - 0.3)), x = x0 - 2.9; for (const [a, b, co] of [[z, zb + 0.6, PALE], [zb + 0.6, zb + 1.5, o.band || RED], [zb + 1.5, zb + 2.4, '#1E262B']]) rbox([x, lo, a], [x + 1.7, hi, b], 0.35, { co }, b > zb + 2 ? '2-' : '2-2+', 3); for (const d of [0.5, 1.15]) S.rod([x + d, (lo + hi) / 2, 0], 2, zb + 2.3, zb + 3.3, 0.22, { co: STEEL, mt: METAL }, 10); }
    return { zb, zt: q, xa, xe, cx };
  }
  // The gear on the foredeck from x on, and the anchors.
  function bow(S, G, F, x, z, m, o) {
    const { Y } = F, xe = F.stem(z), at = (t) => x + (xe - x) * t; anchors(S, F, m, { n: o.an || 0 }); if (!o.bare) G.winch(at(0.3), -2.5, z, 1, { n: o.n || 0 }, true);
    for (const s of [1, -1]) { G.bollard(at(0.42), s * Y(at(0.42), z) * 0.74, z, {}); G.fairlead(at(0.55), z, s, {}); G.rail(steps(0, 0.94, 6).map((t) => [at(t), s * Math.max(0.1, Y(at(t), z + 1) - 0.12), z + 0.9]), {}, 3, 0.7); }
  }
  // A steerable thruster in a ring, hanging under the hull; c: the middle of its propeller, zt: where its leg meets the hull.
  function azimuth(S, G, c, zt, R, n) {
    const [x, y, z] = c; S.turned([x + R * 0.7, y, 0], 2, [[z, R * 0.24], [z + R * 0.8, R * 0.28], [zt, R * 0.5]], { n, co: STEEL }, 14); S.turned(c, 0, [[x + 0.05, R * 0.2], [x + R * 0.5, R * 0.32], [x + R * 1.1, R * 0.26], [x + R * 1.35, 0]], { n, co: STEEL }, 16);
    S.turned(c, 0, [[x - R * 0.42, R * 1.1], [x - R * 0.34, R * 1.17], [x + R * 0.5, R * 1.27], [x + R * 0.62, R * 1.2], [x + R * 0.4, R * 1.1], [x - R * 0.42, R * 1.1]], { n, co: '#8E9CA5' }, 26); screw(S, c, R, n, 4); for (const a of [0.6, 2.54, -1.57]) G.bar([x + R * 0.45, y, z], [x + R * 0.45, y + R * 1.15 * Math.cos(a), z + R * 1.15 * Math.sin(a)], R * 0.06, { n, co: STEEL });
  }
  // A diesel engine with a generator behind it (g long; 0: none).
  function diesel(S, G, x0, x1, y, z, h, g, o) {
    const c = (co, mt) => Object.assign({ co, mt }, o), a = x0 + g; S.rbox([x0, y - h * 0.34, z], [x1, y + h * 0.34, z + h * 0.1], 0.05, c('#3A4650'), '2-'); S.rbox([a, y - h * 0.28, z + h * 0.1], [x1, y + h * 0.28, z + h * 0.72], 0.15, c('#7FA3B5'), '2-'); const n = Math.max(3, Math.round((x1 - a) / 0.9)), d = (x1 - a) / n;
    for (let i = 0; i < n; i++) { G.cyl([a + (i + 0.5) * d, y, 0], 2, z + h * 0.72, z + h * 0.9, d * 0.34, c('#A9B4BA', METAL), 8); G.slab([a + i * d + 0.12, y - h * 0.28 - 0.04, z + h * 0.24], [a + (i + 1) * d - 0.12, y - h * 0.28, z + h * 0.48], c(STEEL)); }
    S.rod([0, y + h * 0.26, z + h * 0.92], 0, a, x1, h * 0.08, c('#8E6F4E'), 10); if (g) { S.rod([0, y, z + h * 0.42], 0, x0 + 0.1, a - 0.25, h * 0.29, c('#5E7F6A'), 18); S.rbox([x0 + g * 0.25, y - h * 0.15, z + h * 0.66], [x0 + g * 0.65, y + h * 0.15, z + h * 0.86], 0.05, c('#5E7F6A')); }
  }
  // What stands in a tank: a block of liquid that follows the hull, w to each side at most.
  function liquid(S, F, a, b, z0, z1, w, o) {
    const xs = steps(a, b, 3), y = (x, z) => Math.max(0.3, Math.min(w, F.hb(x, z) - 0.7)), g = Object.assign({ nl: true, ref: [(a + b) / 2, 0, (z0 + z1) / 2] }, o);
    for (let i = 1; i < 4; i++) { const p = xs[i - 1], q = xs[i]; S.A([[p, -y(p, z1), z1], [q, -y(q, z1), z1], [q, y(q, z1), z1], [p, y(p, z1), z1]], g); for (const s of [1, -1]) S.A([[p, s * y(p, z0), z0], [q, s * y(q, z0), z0], [q, s * y(q, z1), z1], [p, s * y(p, z1), z1]], g); }
    for (const x of [a, b]) S.A([[x, -y(x, z0), z0], [x, y(x, z0), z0], [x, y(x, z1), z1], [x, -y(x, z1), z1]], g);
  }
  // An upright pressure tank for powder, with a cone below and a pipe on top.
  function silo(S, G, x, y, z, h, r, n) { S.turned([x, y, 0], 2, [[z, 0.25], [z + r * 1.1, r], [z + h - r * 0.6, r], [z + h - r * 0.2, r * 0.7], [z + h, 0]], { n, co: '#C9C4B6' }, 20); for (const t of [0.42, 0.72]) S.turned([x, y, 0], 2, [[z + h * t, r + 0.04], [z + h * t + 0.14, r + 0.04]], { n, co: '#8C979D' }, 20); for (const a of [0.8, 2.36, 3.9, 5.5]) G.bar([x + r * 0.9 * Math.cos(a), y + r * 0.9 * Math.sin(a), z], [x + r * 0.9 * Math.cos(a), y + r * 0.9 * Math.sin(a), z + r * 1.3], 0.08, { n, co: STEEL }); }
  function mixer(S, G, x, y, z0, z1, n) { S.rod([x, y, 0], 2, z0 + 0.5, z1, 0.09, { n, co: STEEL }, 8); G.slab([x - 0.9, y - 0.12, z0 + 0.6], [x + 0.9, y + 0.12, z0 + 0.8], { n, co: STEEL }, null, false); S.rbox([x - 0.4, y - 0.4, z1], [x + 0.4, y + 0.4, z1 + 0.8], 0.08, { n, co: '#7FA3B5' }); }
  // A drum across the ship, w to each side of y, wound with rope or cable, between two flanges.
  function reel(S, x, y, z, r, w, o, co, sg) { const c = [x, y, z], g = Object.assign({ co: STEEL }, o); S.turned(c, 1, [[y - w, r * 0.72], [y + w, r * 0.72]], Object.assign({ co: co || '#C8B48A' }, o), sg || 20); for (const e of [-w - 0.12, w]) S.turned(c, 1, [[y + e, 0.3], [y + e, r], [y + e + 0.12, r], [y + e + 0.12, 0.3]], g, sg || 20); }
  const planks = (S, a, b, w, z) => { S.A([[a, -w, z], [b, -w, z], [b, w, z], [a, w, z]], { co: '#A98555', nl: true, ref: [(a + b) / 2, 0, 0], mt: MATTE }); for (let y = -w + 1; y < w - 0.3; y += 1) S.A([[a, y - 0.03, z + 0.02], [b, y - 0.03, z + 0.02], [b, y + 0.03, z + 0.02], [a, y + 0.03, z + 0.02]], { co: '#6F5534', nl: true, ref: [(a + b) / 2, 0, 0] }); };
  // The helicopter deck: a round platform with its marks, a net round it and struts down to the deck at zd.
  function helideck(S, G, x, z, r, zd, xs, n) {
    const o = (co) => ({ n, co }); S.rod([x, 0, 0], 2, z - 0.35, z, r, o('#5E7F6A'), 32); S.turned([x, 0, 0], 2, [[z + 0.03, r * 0.62], [z + 0.03, r * 0.7]], Object.assign({ nl: true }, o('#E2B13C')), 32); for (const y of [-r * 0.2, r * 0.2]) G.slab([x - r * 0.3, y - 0.2, z], [x + r * 0.3, y + 0.2, z + 0.05], o('#F1EEE6')); G.slab([x - 0.2, -r * 0.2, z], [x + 0.2, r * 0.2, z + 0.05], o('#F1EEE6'));
    S.turned([x, 0, 0], 2, [[z - 0.2, r], [z, r + 1.1], [z + 0.06, r + 1.1], [z - 0.1, r]], o('#8C979D'), 32); for (const [a, y] of xs) for (const s of [1, -1]) { G.bar([a, s * y, zd], [a + 1, s * y * 1.15, z - 0.35], 0.18, o(PALE)); G.bar([a, s * y, zd + 1], [a + 4, s * y * 0.4, z - 0.35], 0.12, o(PALE)); }
  }
  const siderail = (G, F, a, b) => { for (const s of [1, -1]) G.rail(steps(a, b, Math.max(1, Math.round((b - a) / 7))).map((x) => [x, s * (F.Y(x, F.D) - 0.2), F.D]), {}, 4); };
  const aftgear = (G, F, xs) => { for (const x of xs) for (const s of [1, -1]) { G.bollard(x, s * (F.Y(x, F.D) - 0.8), F.D, {}); G.fairlead(x + 2.4, F.D, s, {}); } };
  // A lattice tower: P(t, i) gives the corner i (0 to 3, going round) at the height t from 0 to 1; n: the number of bays.
  function lattice(G, P, n, r, o) {
    for (let k = 0; k < n; k++) for (let i = 0; i < 4; i++) { const a = k / n, b = (k + 1) / n, j = (i + 1) % 4; G.bar(P(a, i), P(b, i), r, o); G.bar(P(b, i), P(b, j), r * 0.55, o); G.bar(P(a, i), P(b, j), r * 0.45, o); G.bar(P(a, j), P(b, i), r * 0.45, o); }
  }
  // Racks with pipes along the ship, from xa to xb between the sides ya and yb: rows of pipes, lying in layers between posts.
  function piperack(S, G, xa, xb, ya, yb, z, rows, r, n, cols) {
    const m = Math.floor((yb - ya) / (2.15 * r)), g = { n, co: STEEL }; for (const x of steps(xa + 1, xb - 1, 4)) { G.slab([x - 0.25, ya - 0.3, z], [x + 0.25, yb + 0.3, z + 0.35], g); for (const y of [ya - 0.3, (ya + yb) / 2, yb + 0.3]) G.bar([x, y, z], [x, y, z + 0.6 + rows * 2 * r], 0.17, g); }
    for (let k = 0; k < rows; k++) for (let i = 0; i < m; i++) { const y = ya + (yb - ya) * (i + 0.5) / m; if (Math.abs(y - (ya + yb) / 2) < r + 0.1) continue; S.rod([0, y, z + 0.4 + r + k * 2 * r], 0, xa + (i % 3) * 0.3, xb - ((i + k) % 2) * 0.4, r, { n, co: cols[(i + k) % cols.length], mt: METAL }, 6); }
  }
