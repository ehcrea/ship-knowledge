  // Shared by the small craft (harbour.js and small.js); hull3d.py puts it in place of their /*BOAT*/. Uses c, id, WHITE and TYRE of the file it is in.
  // A body with flat sides: its outline seen from the side [x, z], from y0 to y1, painted below T; xs: where it is divided, so that a part can be cut away.
  function ext(S, prof, y0, y1, xs, T, o) {
    const sm = 'pr' + ++id, zs = prof.map((p) => p[1]), lo = Math.min(...zs), hi = Math.max(...zs), Z = T > lo ? [[lo, T, KEEL], [T, T + 0.18, WHITE], [T + 0.18, hi, o.co]] : [[lo, hi, o.co]]; let ar = 0;
    prof.forEach((p, i) => { const q = prof[(i + 1) % prof.length]; ar += p[0] * q[1] - q[0] * p[1]; });
    const clip = (P, k, v, sg) => { const R = []; P.forEach((p, i) => { const q = P[(i + 1) % P.length], a = (p[k] - v) * sg, b = (q[k] - v) * sg; if (a >= 0) R.push(p); if (a * b < 0) { const t = a / (a - b); R.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } }); return R; };
    const edge = (p, q) => prof.some((a, i) => { const b = prof[(i + 1) % prof.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); return [p, q].every((r) => Math.abs((b[0] - a[0]) * (r[1] - a[1]) - (b[1] - a[1]) * (r[0] - a[0])) / L < 1e-6); });
    const g = { n: o.n || 0, cut: !o.whole, ci: '#B9C3C8', nl: true, sm, lim: 0.9 }, ym = (y0 + y1) / 2;
    for (let i = 1; i < xs.length; i++) for (const [a, b, co] of Z) {
      const P = clip(clip(clip(clip(prof, 0, xs[i - 1], 1), 0, xs[i], -1), 1, a, 1), 1, b, -1).filter((p, j, L) => { const q = L[(j + 1) % L.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6; }); if (P.length < 3) continue;
      const mx = P.reduce((s, p) => s + p[0], 0) / P.length, mz = P.reduce((s, p) => s + p[1], 0) / P.length; for (const y of [y0, y1]) S.A(P.map(([x, z]) => [x, y, z]), Object.assign({ ref: [mx, ym, mz] }, g, { co }));
      P.forEach((p, j) => { const q = P[(j + 1) % P.length]; if (!edge(p, q)) return; const L = Math.hypot(q[0] - p[0], q[1] - p[1]), sg = Math.sign(ar) / L, up = p[1] > hi - 1e-6 && q[1] > hi - 1e-6;
        for (const [u, v] of [[y0, ym], [ym, y1]]) S.A([[p[0], u, p[1]], [q[0], u, q[1]], [q[0], v, q[1]], [p[0], v, p[1]]], Object.assign({ ref: [(p[0] + q[0]) / 2 - (q[1] - p[1]) * sg, (u + v) / 2, (p[1] + q[1]) / 2 + (q[0] - p[0]) * sg] }, g, { co: up ? o.deck || co : co })); });
    }
  }
  // The hull of a fast boat: a V-shaped bottom, a chine that rises to the bow, a raked stem and a flat stern. up: how much the deck rises to the bow.
  function fast(o) {
    const { L, B, D, T, up, rake, zc } = o, H = B / 2, zt = D + up, top = (x) => D + up * Math.pow(clamp((x / L - 0.3) / 0.7), o.q || 1.8), stem = (z) => L - rake * Math.pow(1 - clamp(z / zt), o.sq || 1.5), aft = () => 0, xm = L * (o.xm || 0.5);
    const Y = (x, z) => { const k = zc[0] + (zc[1] - zc[0]) * soft((x / L - 0.35) / 0.6), t = clamp((x - xm) / (stem(z) - xm)); return H * (z < k ? 0.9 * z / k : 0.9 + 0.1 * clamp((z - k) / (D - k))) * (x < xm ? 1 - 0.06 * Math.pow(1 - x / xm, 2) : Math.pow(1 - Math.pow(t, o.p || 2.3), 0.82)); };
    return { L, B, D, T, H, Y, hb: Y, aft, stem, top, e: 0.2, xf: stem(0), zc, BASE: [[0, 0]].concat([0.12, 0.25, 0.4, 0.55, 0.72, 0.88, 1].map((t) => [1, T * t]), [[1, T + 0.09], [1, T + (D - T) * 0.45], [1, D * 0.87]]) };
  }
  function fastshell(S, F, co, sn) { // sn: colour of the strip under the deck
    plating(S.A, { Y: F.Y, aft: F.aft, stem: F.stem, BASE: F.BASE, XA: F.L * 0.08, XF: F.stem(0) * 0.86, NA: 3, NM: 20, NF: 14, top: F.top, up: 2, look: (x, z) => ({ co: z < F.T ? KEEL : z < F.T + 0.09 ? WHITE : z > F.top(x) - 0.12 ? sn : co, n: 0, ci: PALE }) });
    decking(S.A, steps(0, 0.6, 9).concat(steps(0.6, 1, 12).slice(1)).map((t) => t * F.L * 0.998), F.top, (x, z) => F.Y(x, Math.min(z, F.top(x))), { co: '#8E9CA5', cut: true });
  }
  // a band along both sides, d off the hull, h below its edge
  const band = (S, F, xa, xb, h, d, r, o, zf) => { for (const s of [1, -1]) S.tube(steps(xa, xb, 22).map((x) => { const z = (zf ? zf(x) : F.top(x)) - h; return [x, s * (F.Y(x, z) + d), z]; }), r, o, 8, 1); };
  // a light rail for a small boat
  const lite = (G, P, h, o) => { o = Object.assign({ co: '#D5D2C8' }, o); const up = (p, k) => [p[0], p[1], p[2] + h * k]; P.forEach((p, i) => { G.bar(p, up(p, 1), 0.02, o); if (i) for (const k of [0.55, 1]) G.bar(up(P[i - 1], k), up(p, k), 0.02, o); }); };
  // ---- houses
  // A cabin of h high with windows all round. fr, ba, inn: how much its front, back and sides lean in at the top; w: [sill, top] of the windows; nx, ny: how many.
  function cabin(S, o) {
    const { x0, x1, yh, z, h, n } = o, fr = o.fr || 0, ba = o.ba || 0, inn = o.inn || 0, m = (p) => { const t = (p[2] - z) / h, u = (p[0] - x0) / (x1 - x0); return [p[0] + t * ((1 - u) * ba - u * fr), p[1] * (1 - inn * t / yh), p[2]]; }, g = Object.assign({ co: INK, nl: true, ref: [(x0 + x1) / 2, 0, z + h / 2] }, { n }, o.g);
    S.rbox([x0, -yh, z], [x1, yh, z + h], o.r || 0.12, Object.assign({ n, co: o.co || PALE }, o.g), '2-', o.sg || 2, m); if (!o.w) return m; const [a, b] = o.w.map((v) => z + v), q = o.gap || 0.1, e = o.e || 0.25, sx = [o.xa || x0 + e, o.xb || x1 - e];
    for (const s of [1, -1]) for (let i = 0; i < o.nx; i++) { const d = (sx[1] - sx[0]) / o.nx, u = sx[0] + i * d, y = s * (yh + 0.015); S.A([[u, y, a], [u + d - q, y, a], [u + d - q, y, b], [u, y, b]].map(m), g); }
    for (const x of o.back === false ? [x1 + 0.015] : [x1 + 0.015, x0 - 0.015]) for (let i = 0; i < o.ny; i++) { const d = (2 * yh - 2 * e) / o.ny, u = -yh + e + i * d; S.A([[x, u + q / 2, a], [x, u + d - q / 2, a], [x, u + d - q / 2, b], [x, u + q / 2, b]].map(m), g); }
    return m;
  }
  const radar = (S, x, y, z, w, n) => { S.rod([x, y, 0], 2, z, z + w * 0.35, w * 0.14, c(n, STEEL), 10); S.rbox([x - w * 0.09, y - w / 2, z + w * 0.35], [x + w * 0.09, y + w / 2, z + w * 0.52], w * 0.05, c(n, WHITE)); };
  const lamp = (S, x, y, z, r, n) => { S.rod([x, y, 0], 2, z, z + r * 1.4, r * 0.3, c(n, STEEL), 8); S.turned([x, y, z + r * 2.2], 0, [[x - r, r * 0.4], [x - r * 0.6, r * 0.9], [x + r, r]], c(n, STEEL), 14); S.rod([x, y, z + r * 2.2], 0, x + r, x + r * 1.06, r * 0.92, c(n, '#FFF1B0'), 14); };
  const tyre = (S, F, x, s, z, r) => { const y = s * (F.Y(x, z) + r * 0.35), P = [[-0.35, 0.55], [-0.35, 1], [0.35, 1], [0.35, 0.55]].map(([d, q]) => [y + d * r, q * r]); S.turned([x, y, z], 1, P, { co: TYRE, mt: MATTE }, 12); S.rod([x, s * (F.Y(x, z) + 0.12), 0], 2, z + r, F.D, 0.04, { co: STEEL }, 6); };
