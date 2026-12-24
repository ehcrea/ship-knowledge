  // ---------------- the ship builder: one hull formula and the parts many ships share. In metres: x forward from the stern, y to port, z up.
  // form(o): a merchant ship's hull from its sizes. L, B, D (deck), T (draught), top (upper edge at the bow); optional: xb and xr
  // (where the bow and the stern begin to narrow, as parts of the length, at the keel and at the deck), pe (fullness of the bow),
  // tw (half width of the stern), bulb [length, half width] or 0, r (bilge radius), zs (height of the propeller shaft).
  function form(o) {
    const { L, B, D, T } = o, H = B / 2, e = o.e || B / 32.2, v = T / 14.2, top = o.top || D + 3, r = o.r || 2.4 * e, zs = o.zs || 4.6 * v, tw = o.tw || H * 0.86, pe = o.pe || 1;
    const [bl, br] = o.bulb === 0 ? [0, 0] : o.bulb || [8 * e, 2.9 * e], xf = L - 9.5 * e, ap = o.ap || 9.5 * e, xb = o.xb || [0.79, 0.83], xr = o.xr || [0.35, 0.2], z1 = 11 * v;
    const ent = (z) => (z < z1 ? xf + 2.5 * e * soft(z / z1) : xf + 2.5 * e + 7 * e * Math.pow((z - z1) / (top - z1), 1.9));
    const be = (z) => (bl ? 1 - Math.pow((z - 0.4 * T) / (z < 0.4 * T ? 0.4 * T : 0.35 * T), 2) : -1), stem = (z) => Math.max(ent(z), be(z) > 0 ? xf + bl * Math.sqrt(be(z)) : 0);
    const aft = (z) => (z < 9.6 * v ? ap + 3.5 * e * Math.pow(1 - Math.min(1, z / (3 * v)), 2) : z < 12 * v ? ap * (1 - (z / v - 9.6) / 2.4) : 0);
    const yA = (z) => (z < 9.6 * v ? (0.4 + Math.exp(-Math.pow((z - zs) / (1.3 * e), 2))) * e * (1 - soft(z / v - 8.6)) : z < 12 * v ? 0 : tw * Math.pow(1 - Math.pow(1 - clamp((z / v - 12) / 7), 2.4), 0.6));
    const Y = (x, z) => {
      const h = Math.min(1, z / D), x1 = L * (xb[0] + (xb[1] - xb[0]) * h), x0 = L * (xr[0] + (xr[1] - xr[0]) * Math.min(1, z / (16 * v)));
      if (x > x1) {
        const m = H * Math.pow(1 - Math.pow(clamp((x - x1) / (ent(z) - x1)), (1.9 + 0.8 * h) * pe), 0.95 - 0.42 * h);
        const b = br * Math.pow(Math.max(0, be(z) - Math.pow(Math.max(0, x - xf) / (bl || 1), 2)), 0.62) * soft((x - xf + 16 * e) / (12 * e)); return Math.cbrt(m * m * m + b * b * b);
      }
      if (x < x0) { const s = clamp((x - aft(z)) / (x0 - aft(z))), w = soft((z / v - 2) / 9), a = yA(z); return a + (H - a) * ((1 - w) * soft(s) + w * (1 - Math.pow(1 - s, 3.2))); }
      return H;
    };
    const BASE = [[0, 0], [0.3, 0], [0.6, 0]]; for (let i = 0; i <= 5; i++) { const a = i / 5 * Math.PI / 2; BASE.push([1 - r / H + r / H * Math.sin(a), r - r * Math.cos(a)]); }
    for (const z of [4, 5.2, 6.4, 7.6, 8.8, 9.6, 10.2, 10.9, 11.6, 12, 12.5, 13.2].map((z) => z * v).concat([T, T + 0.4, T + (D - T) * 0.35, T + (D - T) * 0.7])) if (z > r + 0.3) BASE.push([1, z]);
    const hb = (x, z) => (x < aft(z) || x > stem(z) ? 0 : Y(x, z) * (z >= r ? 1 : 1 - r / H + Math.sqrt(Math.max(0, r * r - (r - z) * (r - z))) / H)); // half breadth with the round of the bilge
    return { Y, hb, aft, stem, BASE, T, B, H, L, D, xf, ap, e, v, zs };
  }
  // The shell of such a hull, with the paint at the waterline; fc: [x, height] of the forecastle; n: parts of the bulb and the bow.
  function shell(S, F, o) {
    const [fx, fz] = o.fc || [F.L, F.D], top = (x) => F.D + (fz + (o.fc ? 1 : 0) - F.D) * soft((x - fx) / (3 * F.e));
    plating(S.A, { Y: F.Y, aft: F.aft, stem: F.stem, BASE: F.BASE, XA: F.L * 0.08, XF: F.L * 0.9, NA: 11, NM: o.NM || 26, NF: 18, top, up: 3,
      look: (x, z) => ({ co: z < F.T ? KEEL : z < F.T + 0.4 ? '#D9D6CC' : o.co || SEABLUE, n: (o.part && o.part(x, z)) || (o.bulb && x > F.xf - 0.5 && z < 0.74 * F.T ? o.bulb : 0), ci: z > F.D ? PALE : '#B9C3C8' }) });
    return top;
  }
  // A wall across the ship at x from the height z0 up to the deck, and a floor at the height z, both inside the plating.
  function bulkhead(S, F, x, z0, o, z1) {
    const zs = steps(z0, z1 || F.D, 9), y = (z) => Math.max(0, F.hb(x, z) - 0.35); for (let i = 1; i < zs.length; i++) for (const s of [1, -1]) S.A([[x, 0, zs[i - 1]], [x, s * y(zs[i - 1]), zs[i - 1]], [x, s * y(zs[i]), zs[i]], [x, 0, zs[i]]], Object.assign({ nl: true, cut: true }, o));
  }
  function floor(S, F, x0, x1, z, w, o) {
    const xs = steps(x0, x1, 6), y = (x) => Math.max(0.3, Math.min(w, F.hb(x, z) - 0.5)); for (let i = 1; i < 7; i++) S.A([[xs[i - 1], -y(xs[i - 1]), z], [xs[i], -y(xs[i]), z], [xs[i], y(xs[i]), z], [xs[i - 1], y(xs[i - 1]), z]], Object.assign({ co: '#7E8F88', ref: [x0, 0, 0], nl: true }, o));
  }
  // A white deckhouse: n decks of 2.8 m with windows, walkways and stairs, the wheelhouse with its wings, mast, radars and satellite dome.
  function house(S, G, o) {
    const { A, rbox, rod, turned } = S, { bar, slab, rail, stairs } = G, { x0, x1, yh, z, n, wing } = o, P = { n: o.part || 0 }, TW = 2.8, zb = z + n * TW, w = (co) => Object.assign({ co }, P), yb = Math.min(yh, o.yb || yh * 0.75), nx = Math.floor((x1 - x0 - 2.6) / 2.2), ny = Math.floor((2 * yh - 2) / 2.3);
    for (let t = 0; t < n; t++) {
      const a = z + t * TW, b = a + TW; rbox([x0, -yh, a], [x1, yh, b], 0.2, w(PALE), '2-2+', 2); slab([x0 - 1.4, -yh - 0.85, b - 0.08], [x1 + (t < n - 1 ? 0.2 : 0.8), yh + 0.85, b + 0.06], w('#D5D2C8'), null, false);
      if (!(o.front && t === 0)) panes(A, [x1, -(ny - 1) * 1.15 - 0.4, a + 1.1], [0, 1, 0], ny, 2.3, 0.85, 0.95, [1, 0, 0], P);
      for (const s of [1, -1]) {
        panes(A, [x0 + 2.4, s * yh, a + 1.1], [1, 0, 0], nx, 2.2, 0.8, 0.95, [0, s, 0], P); panes(A, [x0 + 0.7, s * yh, a + 0.15], [1, 0, 0], 1, 1, 0.85, 2, [0, s, 0], Object.assign({}, P, { co: '#8C979D' }));
        rail([[x1, s * (yh + 0.75), b], [x0 - 1.3, s * (yh + 0.75), b], [x0 - 1.3, s * yh * 0.35, b]], P, 3.4); stairs([x0 - 0.7, s * yh * (t % 2 ? 0.92 : 0.6), a], [x0 - 0.7, s * yh * (t % 2 ? 0.6 : 0.92), b], 0.8, w('#8C979D'));
      }
    }
    const xa = x0 + (x1 - x0) * 0.25, zt = zb + 3; rbox([xa, -yb, zb], [x1, yb, zt], 0.25, w(PALE), '2-', 2); rbox([xa - 0.5, -yb - 0.5, zt - 0.02], [x1 + 0.6, yb + 0.5, zt + 0.2], 0.08, w('#D5D2C8'));
    const nb = Math.floor((2 * yb - 0.6) / 1.5), ns = Math.floor((x1 - xa - 0.8) / 1.5); panes(A, [x1, -nb * 0.75 + 0.1, zb + 1.2], [0, 1, 0], nb, 1.5, 1.3, 1.2, [1, 0, 0], P);
    for (const s of [1, -1]) {
      panes(A, [xa + 0.5, s * yb, zb + 1.2], [1, 0, 0], ns, 1.5, 1.28, 1.2, [0, s, 0], P);
      if (wing) { const lo = Math.min(s * yb, s * wing), hi = Math.max(s * yb, s * wing); rbox([x1 - 4, lo, zb - 0.1], [x1 + 0.6, hi, zb + 0.12], 0.06, w('#D5D2C8')); rbox([x1 + 0.45, lo, zb], [x1 + 0.6, hi, zb + 1.2], 0.05, w(PALE)); slab([x1 - 4, s * wing - 0.08, zb], [x1 + 0.6, s * wing + 0.08, zb + 1.2], w(PALE)); rail([[x1 - 3.9, s * (yb + 0.6), zb + 0.1], [x1 - 3.9, s * (wing - 0.2), zb + 0.1]], P); bar([x1 - 1.5, s * yh, zb - 2.4], [x1 - 1.5, s * (wing - 0.8), zb - 0.1], 0.14, w(PALE)); }
    }
    const m = zt + 0.2, xm = (xa + x1) / 2; rail([[x1 + 0.4, -yb - 0.3, m], [x1 + 0.4, yb + 0.3, m], [xa - 0.3, yb + 0.3, m], [xa - 0.3, -yb - 0.3, m], [x1 + 0.4, -yb - 0.3, m]], P, 2.6);
    turned([xm, 0, 0], 2, [[m, 0.5], [m + 4.8, 0.3], [m + 8.4, 0.15]], w(PALE), 12); for (const [h, q] of [[3, 1.9], [5.2, 1.4]]) { slab([xm - 0.3, -0.9, m + h], [xm + 1.9, 0.9, m + h + 0.13], w('#D5D2C8')); rod([xm + 1.3, 0, 0], 2, m + h + 0.1, m + h + 0.6, 0.24, w('#5C6B75'), 10); rbox([xm + 1.15, -q, m + h + 0.6], [xm + 1.45, q, m + h + 0.92], 0.1, w(PALE)); }
    bar([xm, -2.2, m + 6.8], [xm, 2.2, m + 6.8], 0.07, w(PALE)); turned([xa + 1.6, yb * 0.6, 0], 2, [[m, 0.3], [m + 0.9, 0.3], [m + 1, 0.8], [m + 1.7, 1], [m + 2.4, 0.8], [m + 2.9, 0]], w(PALE), 16);
    return m;
  }
  // The funnel: a rounded casing from z to h, in a colour with a dark top, and the exhaust pipes that stand out of it.
  function funnel(S, [x0, x1], w, z, h, o) {
    const g = Object.assign({}, o), q = h - (h - z) * 0.22; S.rbox([x0, -w, z], [x1, w, q], w * 0.45, Object.assign({}, g, { co: g.co || '#B8432C' }), '2-2+', 5); S.rbox([x0, -w, q], [x1, w, h], w * 0.45, Object.assign({}, g, { co: '#1E262B' }), '2-', 5);
    const c = (x0 + x1) / 2; for (const [dx, y, r] of [[0.22, 0, 0.24], [-0.1, -0.42, 0.12], [-0.1, 0.42, 0.12], [-0.28, 0, 0.1]]) S.rod([c + dx * (x1 - x0), y * w, 0], 2, h - 0.3, h + 1.7, r * w, Object.assign({}, g, { co: '#5C6B75', mt: METAL }), 14);
  }
  // A slow-running main engine from x0 to x1 on the floor z, h high, k cylinders, and the shaft to the propeller at xs.
  function engine(S, x0, x1, z, h, k, zs, xs, o) {
    const w = h * 0.24, c = (co, mt) => Object.assign({ co, mt }, o), d = (x1 - x0) / k; S.rbox([x0, -w, z], [x1, w, z + h * 0.36], 0.3, c('#5C6B75')); S.rbox([x0 + 0.3, -w * 0.94, z + h * 0.36], [x1 - 0.3, w * 0.94, z + h * 0.8], 0.3, c('#6C7A84'));
    for (let i = 0; i < k; i++) S.rod([x0 + d * (i + 0.5), 0, 0], 2, z + h * 0.8, z + h, Math.min(d * 0.36, w * 0.6), c('#A9B4BA', METAL), 16);
    S.rod([0, w * 1.35, z + h * 0.86], 0, x0 + 0.4, x1 - 0.2, h * 0.075, c('#B4C8D3', METAL), 16); S.rod([0, 0, zs], 0, xs, x0 + 0.2, h * 0.045, c('#8C979D', METAL), 14);
  }
  // A closed lifeboat, len long, its middle at c, turned down by the angle th at the bow (towards the stern).
  function boat(S, c, len, th, o, nu, nv) { // nu, nv: how many plates along and round it
    const q = len / 7.4, G = (p) => [c[0] + p[0] * Math.cos(th) - p[2] * Math.sin(th), c[1] + p[1], c[2] + p[0] * Math.sin(th) + p[2] * Math.cos(th)], g = Object.assign({ co: '#E8762B' }, o);
    const rows = steps(0, 1, nu || 12).map((u) => { const k = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * u - 1), 3.2)), 0.55); return steps(0, 1, nv || 18).map((i) => { const a = i * 2 * Math.PI; return G([q * (3.7 - 7.4 * u), 1.4 * q * k * Math.cos(a), q * (Math.sin(a) > 0 ? 1.25 : 1.1) * k * Math.sin(a)]); }); });
    S.loft(rows, g); for (const s of [1, -1]) for (let i = 0; i < 4; i++) { const x = q * (1.9 - i * 1.1), y = s * 1.27 * q, z = 0.45 * q; S.A([[x, y, z], [x - 0.6 * q, y, z], [x - 0.6 * q, y, z + 0.28 * q], [x, y, z + 0.28 * q]].map(G), Object.assign({}, o, { co: INK, nl: true, ref: G([x, 0, z]) })); }
    return G;
  }
  // A crane on a post: foot at (x, y, z), post h high, jib of length len towards the direction a (0: forward) and the angle up.
  function crane(S, G, [x, y, z], h, len, a, up, o) {
    const g = Object.assign({ co: '#D9A441' }, o), d = [Math.cos(a) * Math.cos(up), Math.sin(a) * Math.cos(up), Math.sin(up)], r = Math.max(0.3, len * 0.035), p = [x, y, z + h + r * 1.5], t = p.map((v, k) => v + d[k] * len);
    S.turned([x, y, 0], 2, [[z, r * 1.7], [z + h * 0.15, r * 1.25], [z + h, r * 1.25]], g, 16); S.rbox([x - r * 2.2, y - r * 2, z + h], [x + r * 2.2, y + r * 2, z + h + r * 3], r * 0.5, g); G.bar(p, t, r * 0.7, g);
    G.bar(p.map((v, k) => v + d[k] * len * 0.08), p.map((v, k) => v + d[k] * len * 0.55 - (k === 2 ? 0 : 0)).map((v, k) => v - (k === 2 ? r * 1.6 : 0)), r * 0.35, Object.assign({}, g, { co: '#8C979D' }));
    G.bar(t, [t[0], t[1], t[2] - len * 0.35], 0.05, Object.assign({}, o, { co: '#3A4650' })); S.rbox([t[0] - r * 0.6, t[1] - r * 0.6, t[2] - len * 0.35 - r * 1.4], [t[0] + r * 0.6, t[1] + r * 0.6, t[2] - len * 0.35], r * 0.2, Object.assign({}, o, { co: '#3A4650' }));
    return t;
  }
  // An anchor in its pocket at each side of the bow, m high.
  function anchors(S, F, m, o) {
    const { Y, e } = F, k = (p) => S.tube(p, 0.2 * Math.sqrt(e), Object.assign({ co: INK }, o), 8, 3), u = 1.7 * Math.sqrt(e), xa = F.xf + 0.5 * e;
    for (const s of [1, -1]) { const q = (dx, z, d) => [xa + dx * u, s * (Y(xa + dx * u, z) + d), z]; k([q(0, m + u, 0.12), q(0, m - u * 0.4, 0.22)]); k([q(-0.75, m + u * 0.1, 0.25), q(-0.45, m - u * 0.45, 0.3), q(0, m - u * 0.62, 0.3), q(0.45, m - u * 0.45, 0.3), q(0.75, m + u * 0.1, 0.25)]); }
  }
  // Two propellers of radius R on open shafts at y to each side, xr long, each with its own rudder.
  function twin(S, F, x, y0, R, len, np, nr, blades) {
    const { v } = F, z = R + 0.5, e = R / 2.7;
    for (const s of [1, -1]) {
      const y = s * y0; S.rod([0, y, z], 0, x + 0.2 * R, x + len, R * 0.15, { n: np, co: '#8C979D', mt: METAL }, 12); screw(S, [x, y, z], R, np, blades || 4);
      for (const s2 of [0.6, -0.6]) S.loft([0, 1].map((t) => [[x + 1.4 * e, y + s2 * t * 2 * e, z + t * (13.4 * v - z)], [x + 2.8 * e, y + s2 * t * 2 * e + 0.12, z + t * (13.4 * v - z)], [x + 2.8 * e, y + s2 * t * 2 * e - 0.12, z + t * (13.4 * v - z)], [x + 1.4 * e, y + s2 * t * 2 * e, z + t * (13.4 * v - z)]]), { n: np, co: KEEL });
      wing(S, S.A, [[x - 1.3 * R, 1.6 * R, 0.3 * R, 0.6], [x - 1.2 * R, 1.8 * R, 0.36 * R, 12 * v]], { n: nr, co: KEEL }, y); S.rod([x - 1.8 * R, y, 0], 2, 11.8 * v, 14.4 * v, 0.16 * R, { n: nr, co: '#5C6B75' }, 12);
    }
  }
  // Both ends of a ship: windlass, winches, bollards, rollers and rails on the forecastle and aft, the anchors, and the foremast.
  function moor(S, G, F, fc, o) {
    const { Y, D, L, e } = F, [fx, fz, nm] = fc, small = e < 0.75, g = Object.assign({}, o), x = (t) => fx + (F.xf - fx) * t;
    anchors(S, F, o && o.m || (D + F.T) / 2 + (D - F.T) * 0.16, { n: o && o.an || g.n || 0 }); const aft = !(o && o.bare); // bare: no gear on the deck aft
    if (small) { G.winch(x(0.5), -2.5, fz, 1, g, true); if (aft) G.winch(5.5 * e + 1.4, -2.5 - (o.aft || 0), D, 1, {}); }
    for (const s of [1, -1]) {
      if (!small) G.winch(x(0.78), s * 1.4, fz, s, g, true); if (e > 0.9) G.winch(x(0.3), s * 1.8, fz, s, g); G.bollard(x(0.5), s * Y(x(0.5), fz) * 0.72, fz, g); G.fairlead(x(0.62), fz, s, g); G.fairlead(x(0.2), fz, s, g);
      G.rail(steps(0.05, 0.85, 5).map((t) => [x(t), s * (Y(x(t), fz + 1) - 0.12), fz]), g, 3); if (!aft) continue; if (!small) G.winch(7 * e, s * 4.6 * e, D, s, {}); G.bollard(3.4 * e, s * Y(3.4 * e, D) * 0.68, D, {}); G.bollard(14 * e, s * (Y(14 * e, D) - 2.4), D, {}); G.fairlead(1.8 * e, D, s, {}); G.fairlead(9 * e, D, s, {});
    }
    G.rail([[0.3, -(Y(0.4, D) - 0.3), D], [0.3, Y(0.4, D) - 0.3, D]], {}, 3); const xm = x(small ? 0.12 : 0.45), M = nm ? { n: nm } : g; S.turned([xm, 0, 0], 2, [[fz, 0.42], [fz + 7, 0.28], [fz + 10.5, 0.14]], Object.assign({}, M, { co: '#E0A13A' }), 12); G.slab([xm - 0.6, -0.7, fz + 6.6], [xm + 0.8, 0.7, fz + 6.72], Object.assign({}, M, { co: '#5C6B75' }));
  }
  // The propeller (radius R) and the rudder behind it.
  function stern(S, F, R, np, nr, blades) {
    const { ap, e, v, zs } = F; screw(S, [ap - 1.6 * e, 0, zs], R, np, blades || 5);
    wing(S, S.A, [[ap - 4.6 * e, 3.8 * e, 0.9 * e, 1.1 * v], [ap - 4.1 * e, 4.7 * e, 1.1 * e, 9.6 * v]], { n: nr, co: KEEL }); wing(S, S.A, [[ap - 3.6 * e, 1.9 * e, 0.7 * e, 6 * v], [ap - 3 * e, 3.2 * e, 1.1 * e, 11.4 * v]], { n: nr, co: KEEL });
  }
  const TANK = '#D9D2C1', BALLAST = '#C9D9E2', STEEL = '#5C6B75';
  // The tanks of a double-hulled ship between the bulkheads xs: inner sides and floor, the space round them, and the cut through the
  // middle of the ship that shows when the near side is away. w: thickness of the double side, h: of the double bottom.
  function tanks(S, F, xs, w, h, o) {
    const { A } = S, { Y, hb, D, H } = F, a = xs[0], b = xs[xs.length - 1], hop = o.hop || 3.2 * F.e, zs = [h, h + hop, D * 0.55, D * 0.8, D], X = [];
    xs.forEach((x, i) => { if (i) for (let j = 1; j <= 3; j++) X.push(xs[i - 1] + (x - xs[i - 1]) * j / 3); else X.push(x); });
    const y = (x, z) => Math.max(0.6, Math.min(hb(x, z) - w * 0.7, Math.min(H, Y(x, Math.max(z, h + 1.5))) - w - (z < h + hop ? (h + hop - z) * 0.9 : 0)));
    for (let i = 1; i < X.length; i++) for (const s of [1, -1]) {
      const p = X[i - 1], q = X[i], m = (p + q) / 2;
      for (let k = 1; k < zs.length; k++) A([[p, s * y(p, zs[k - 1]), zs[k - 1]], [q, s * y(q, zs[k - 1]), zs[k - 1]], [q, s * y(q, zs[k]), zs[k]], [p, s * y(p, zs[k]), zs[k]]], { n: o.wall, co: TANK, ci: TANK, cut: true, ref: [m, 90 * s, 10], sm: 'inner', lim: 0.8 });
      A([[p, 0, h], [q, 0, h], [q, s * y(q, h), h], [p, s * y(p, h), h]], { n: o.top || o.wall, co: TANK, ref: [m, 0, 0], cut: o.open });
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
  function manifold(S, G, F, x, n, gap, r, n0, yi) {
    const y1 = F.H - 4.2 * F.e, z = F.D + 2.1; for (let i = 0; i < n; i++) { const q = x + (i - (n - 1) / 2) * gap; for (const [a, b] of yi ? [[-y1, -yi], [yi, y1]] : [[-y1, y1]]) S.rod([q, 0, z], 1, a, b, r, { n: n0, co: '#B8441A', tag: 1 }, 14); for (const s of [1, -1]) { S.rod([q, 0, z], 1, Math.min(s * y1, s * (y1 + 0.35)), Math.max(s * y1, s * (y1 + 0.35)), r * 1.7, { n: n0, co: '#A9B4BA', mt: METAL, tag: 1 }, 16); G.bar([q, s * y1 * 0.94, F.D], [q, s * y1 * 0.94, z - r], 0.16, { n: n0, co: STEEL, tag: 1 }); S.rod([q, s * y1 * 0.82, 0], 2, z + r, z + r + 1.1, 0.12, { n: n0, co: STEEL, tag: 1 }, 8); S.rod([q, s * y1 * 0.82, 0], 2, z + r + 1, z + r + 1.15, 0.6, { n: n0, co: '#D9A441', tag: 1 }, 14); } }
    for (const s of [1, -1]) S.rbox([x - n * gap / 2 - 0.6, Math.min(s * (y1 - 1.6), s * (y1 + 2)), F.D], [x + n * gap / 2 + 0.6, Math.max(s * (y1 - 1.6), s * (y1 + 2)), F.D + 0.5], 0.1, { n: n0, co: '#3A4650', tag: 1 });
  }
  function deckrail(G, F, xa, xb) { for (const s of [1, -1]) G.rail(steps(xa, xb, Math.round((xb - xa) / 8)).map((x) => [x, s * (F.Y(x, F.D) - 0.15), F.D]), { cut: true }, 8); }
  // The forecastle deck fc: [x, height] with its aft wall.
  function fore(S, F, [x, z], n) {
    const xe = F.stem(z), y0 = F.Y(x, F.D), y1 = F.Y(x, z); decking(S.A, steps(0, 1, 9).map((u) => x + (xe - x) * (1 - Math.pow(1 - u, 1.5)) * 0.995), () => z, F.Y, { n, co: '#7E8F88' });
    S.A([[x, y0, F.D], [x, y1, z], [x, -y1, z], [x, -y0, F.D]], { n, co: PALE, ref: [x + 9, 0, z] });
  }
  // A bow thruster: the mouths of the tunnel at both sides, radius r, with the propeller in it.
  function thruster(S, F, x, z, r, n) {
    const { A } = S, { Y } = F, w = Y(x, z);
    for (const s of [1, -1]) {
      const q = (a, r) => [x + r * Math.cos(a), s * (Y(x + r * Math.cos(a), z + r * Math.sin(a)) + 0.07), z + r * Math.sin(a)], m = 20, g = { n, nl: true, ref: [x, 0, z] };
      for (let i = 0; i < m; i++) { const a = i / m * 2 * Math.PI, b = (i + 1) / m * 2 * Math.PI; A([q(a, r), q(b, r), q(b, r * 1.24), q(a, r * 1.24)], Object.assign({ co: '#D9D6CC' }, g)); A([[x, s * (w + 0.06), z], q(a, r), q(b, r)], Object.assign({ co: '#16232C' }, g)); }
      for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.4, p = (k, d) => { const u = q(a + d, r * k); return [u[0], u[1] + s * 0.05, u[2]]; }; A([p(0.15, -0.4), p(0.9, -0.28), p(0.9, 0.28), p(0.15, 0.4)], Object.assign({ co: '#B08D57', mt: METAL }, g)); }
    }
  }
  // A free-fall lifeboat of length len on its ramp over the stern; z: the deck it stands on.
  function freefall(S, G, x, z, len, o) {
    const g = Object.assign({}, o, { co: STEEL }), th = 0.5, w = len * 0.13, c = [x + len * 0.5, 0, z + len * 0.62], at = (d, y) => [c[0] + d * Math.cos(th), y, c[2] + d * Math.sin(th) - len * 0.2]; boat(S, c, len, th, o);
    for (const s of [1, -1]) { G.bar(at(-len * 0.5, s * w), at(len * 0.55, s * w), 0.14, g); for (const d of [-0.3, 0.5]) { const p = at(d * len, s * w); G.bar([p[0], p[1], z], p, 0.12, g); } }
  }
  // A cargo hatch from xa to xb, w to each side, coaming h high, k covers with ribs (part n; m: the part of the coaming). Returns the top.
  function hatch(S, G, z, xa, xb, w, h, k, n, m, co) {
    const c = (o) => Object.assign({ n: m, co: STEEL }, o), d = (xb - xa) / k, t = z + h;
    for (const s of [1, -1]) G.slab([xa, Math.min(s * w, s * (w + 0.25)), z], [xb, Math.max(s * w, s * (w + 0.25)), t], c({ cut: true })); for (const x of [xa - 0.25, xb]) G.slab([x, -w - 0.25, z], [x + 0.25, w + 0.25, t], c());
    for (let i = 0; i < k; i++) { const a = xa + d * i + 0.06, b = a + d - 0.12, o = { n, co: co || '#3E6480', tag: 1 }; G.slab([a, -w - 0.3, t], [b, w + 0.3, t + 0.5], o); for (const s of [1, -1]) for (let x = a + 1; x < b - 0.4; x += 1.4) G.slab([x, Math.min(s * (w + 0.3), s * (w + 0.42)), t + 0.05], [x + 0.2, Math.max(s * (w + 0.3), s * (w + 0.42)), t + 0.45], o); }
    return t + 0.5;
  }
  // A container, its low corner at p, len long, with folds on the sides named in out ('-' starboard, '+' port); cool: with a cooling unit at the end that looks aft.
  function box(G, [x, y, z], len, o, out, cool) {
    o = Object.assign({ mt: MATTE }, o); G.slab([x, y, z], [x + len, y + 2.4, z + 2.55], o);
    for (const [k, q] of [['-', y - 0.02], ['+', y + 2.42]]) if (out.includes(k)) for (let i = 1; i < 6; i++) { const a = x + len * i / 6; G.slab([a - 0.1, q - 0.02, z + 0.25], [a + 0.1, q + 0.02, z + 2.3], Object.assign({}, o, { co: '#5C6B75' })); }
    if (cool) { G.slab([x - 0.05, y + 0.25, z + 0.3], [x, y + 2.15, z + 2.3], Object.assign({}, o, { co: '#8C979D' })); G.slab([x - 0.1, y + 0.6, z + 1.3], [x - 0.05, y + 1.8, z + 2.1], Object.assign({}, o, { co: INK })); }
  }
