// The 3D viewer and the parts every 3D model is made of, drawn with WebGL. It is loaded when a visitor opens the first 3D model.
// Drag turns a model, pinch or Ctrl + wheel zooms, a tap or click picks a part. hull3d.py puts it in models/core.js.
(window.SK3D = window.SK3D || {}).core = () => {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const hex0 = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // Plates of one model. add(pts, o) takes a flat polygon in world units. o: n (part), co (colour on the side away from
  // ref), ci (colour towards ref), tag (peel level that hides it), a (opacity), hw (holes: [centre, ring] in world units),
  // ref (a point on the inner side; without it the winding sets the outer side), ex (how far it moves when spread apart),
  // tu (this plate turns round the upright axis M.turn[tu - 1]), nl (no edge lines), cap (a see-through cut face), sm (smooth group: corners shared inside a group are shaded as one curve
  // unless the plates meet at more than 35°, or the angle whose cosine is lim), vn (the normals of the corners, when the shape knows them), mt (material: MATS).
  const PAINT = 0, METAL = 1, GLASS = 2, MATTE = 3, CLEAR = 4; // CLEAR: a dome one looks through (give its plates an opacity below 1)
  const MATS = { '#22323D': GLASS, '#16324A': GLASS, '#123B2E': GLASS, '#1C3A2E': GLASS, '#BFD9E6': GLASS, '#9CC3D5': GLASS, '#A9B4BA': METAL, '#B4C8D3': METAL, '#B08D57': METAL, '#A07F4C': METAL,
    '#8A6E4B': MATTE, '#7A5F3F': MATTE, '#D8B46A': MATTE, '#CFC8B6': MATTE, '#33505F': MATTE, '#C8B48A': MATTE };
  const HEX = new Map(), hex = (c) => { let v = HEX.get(c); if (!v) HEX.set(c, v = hex0(c)); return v; }; // the same colour gives the same array
  function builder(exOf) {
    const polys = [];
    function add(pts, o, ref) { // ref can come apart from o
      ref = ref || o.ref; let vn = o.vn, m = pts.length; const same = (p, q) => Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) + Math.abs(p[2] - q[2]) <= 1e-6;
      for (let i = 0; i < m; i++) if (same(pts[i], pts[(i + m - 1) % m])) { const all = pts, keep = (p, k) => !same(all[k], all[(k + m - 1) % m]); pts = all.filter(keep); vn = vn && vn.filter(keep); break; }
      m = pts.length; if (m < 3) return;
      const c = [0, 0, 0]; for (const p of pts) { c[0] += p[0] / m; c[1] += p[1] / m; c[2] += p[2] / m; }
      const raw = [0, 0, 0];
      for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; raw[0] += (a[1] - b[1]) * (a[2] + b[2]); raw[1] += (a[2] - b[2]) * (a[0] + b[0]); raw[2] += (a[0] - b[0]) * (a[1] + b[1]); }
      if (Math.hypot(raw[0], raw[1], raw[2]) < 1e-9) return;
      let n = norm(raw);
      if (vn ? dot(n, vn.reduce((a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]])) < 0 : ref && dot(n, sub(c, ref)) < 0) n = n.map((v) => -v);
      let rad = 0; for (const p of pts) rad = Math.max(rad, (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2);
      polys.push({ ex: o.ex || exOf(o, c), p: pts, c, n, flip: dot(raw, n) < 0, n0: o.n || 0, co: hex(o.co), ci: hex(o.ci || o.co), tag: o.tag || 0, a: o.a || 1, hw: o.hw, cap: !!o.cap, nl: !!o.nl, cut: !!o.cut,
        sm: o.sm || '', lim: o.lim, vn, tu: o.tu || 0, mt: o.mt == null ? MATS[o.co] || PAINT : o.mt, r: Math.sqrt(rad) });
    }
    return { polys, add };
  }

  // Round things, for every model. A(pts, o) adds a plate in the model's own axes; W turns a point of those axes into world units.
  // turned: a profile [[along, radius], ...] turned about axis k (0, 1 or 2) through c; rbox: a box with rounded edges;
  // tube: a pipe along a path; loft: a skin over rows of points, with a smooth curve drawn through the rows.
  let group = 0;
  function shapes(A, W) {
    const dir = (p, n) => sub(W(p[0] + n[0], p[1] + n[1], p[2] + n[2]), W(p[0], p[1], p[2]));
    function turned(c, k, prof, o, sg) {
      sg = sg || 28; const i1 = (k + 1) % 3, i2 = (k + 2) % 3, sm = 't' + ++group;
      const at = (a, r, q) => { const p = [0, 0, 0]; p[k] = a; p[i1] = c[i1] + r * Math.cos(q); p[i2] = c[i2] + r * Math.sin(q); return p; }, an = (j) => j / sg * 2 * Math.PI;
      const ring = (a, r) => Array.from({ length: sg }, (_, j) => at(a, r, an(j)));
      for (let i = 1; i < prof.length; i++) {
        const [a0, r0] = prof[i - 1], [a1, r1] = prof[i], R0 = ring(a0, r0), R1 = ring(a1, r1);
        for (let j = 0; j < sg; j++) { const m = (j + 1) % sg; A([R0[j], R0[m], R1[m], R1[j]], Object.assign({ sm, nl: true }, o, { ref: at((a0 + a1) / 2 + (r1 - r0), (r0 + r1) / 2 - (a1 - a0), an(j + 0.5)) })); }
      }
      const e = prof[prof.length - 1], b = prof[0], sg0 = Math.sign(e[0] - b[0]);
      if (e[0] === b[0] && e[1] === b[1]) return; // a ring, such as a tyre: nothing to close
      if (b[1] > 1e-6) A(ring(b[0], b[1]), Object.assign({}, o, { ref: at(b[0] + sg0, 0, 0) }));
      if (e[1] > 1e-6) A(ring(e[0], e[1]), Object.assign({}, o, { ref: at(e[0] - sg0, 0, 0) }));
    }
    const rod = (c, k, a0, a1, r, o, sg) => { const h = Math.min(r * 0.12, (a1 - a0) * 0.2); turned(c, k, [[a0, r - h], [a0 + h, r], [a1 - h, r], [a1, r - h]], o, sg); };
    // skip lists faces left out, as '0-' (the low side of axis 0); the box runs straight down to such a side. map moves the finished box.
    function rbox(lo, hi, r, o, skip, seg, map) {
      [lo, hi] = [lo.map((v, k) => Math.min(v, hi[k])), hi.map((v, k) => Math.max(v, lo[k]))]; skip = skip || ''; seg = seg || 1; map = map || ((p) => p);
      r = Math.min(r, ...[0, 1, 2].map((k) => (hi[k] - lo[k]) * 0.49));
      const il = lo.map((v, k) => (skip.includes(k + '-') ? v : v + r)), ih = hi.map((v, k) => (skip.includes(k + '+') ? v : v - r));
      const put = (q) => { const w = q.map(([p]) => map(p)); A(w, Object.assign({ nl: true }, o, { ref: null, vn: q.map(([p, n], m) => { const e = map([p[0] + n[0] * 0.01, p[1] + n[1] * 0.01, p[2] + n[2] * 0.01]); return norm(dir(w[m], sub(e, w[m]))); }) })); };
      if (seg === 1) { // six faces, a bevel along each edge and a small triangle at each corner, shaded round
        const at = (k, sk, v) => { const p = [0, 0, 0], n = [0, 0, 0]; for (let j = 0; j < 3; j++) p[j] = v[j] < 0 ? il[j] : ih[j]; p[k] = sk < 0 ? lo[k] : hi[k]; n[k] = sk; return [p, n]; };
        const sides = [0, 1, 2].map((k) => [-1, 1].filter((e) => !skip.includes(k + (e < 0 ? '-' : '+')))), v3 = (k, a, u, b, w, c) => { const v = [0, 0, 0]; v[k] = a; v[u] = b; v[w] = c; return v; };
        for (let k = 0; k < 3; k++) {
          const u = (k + 1) % 3, w = (k + 2) % 3;
          for (const e of sides[k]) put([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([b, c]) => at(k, e, v3(k, e, u, b, w, c))));
          for (const b of sides[u]) for (const c of sides[w]) put([at(u, b, v3(k, -1, u, b, w, c)), at(u, b, v3(k, 1, u, b, w, c)), at(w, c, v3(k, 1, u, b, w, c)), at(w, c, v3(k, -1, u, b, w, c))]);
        }
        for (const a of sides[0]) for (const b of sides[1]) for (const c of sides[2]) put([at(0, a, [a, b, c]), at(1, b, [a, b, c]), at(2, c, [a, b, c])]);
        return;
      }
      const st = [0, 1, 2].map((k) => { const d = []; for (let j = seg; j >= 0; j--) d.push(r * Math.tan(Math.PI / 4 * j / seg)); return (il[k] > lo[k] ? d.map((v) => il[k] - v) : [lo[k]]).concat(ih[k] < hi[k] ? d.map((v) => ih[k] + v).reverse() : [hi[k]]); });
      const pt = (p) => { const q = p.map((v, k) => Math.max(il[k], Math.min(ih[k], v))), n = norm(sub(p, q)); return [q.map((v, k) => v + n[k] * r), n]; };
      for (let k = 0; k < 3; k++) for (const s of ['-', '+']) {
        if (skip.includes(k + s)) continue;
        const u = (k + 1) % 3, v = (k + 2) % 3, a = st[u], b = st[v], P = (i, j) => { const p = [0, 0, 0]; p[k] = s === '-' ? lo[k] : hi[k]; p[u] = a[i]; p[v] = b[j]; return pt(p); };
        for (let i = 1; i < a.length; i++) for (let j = 1; j < b.length; j++) {
          put([P(i - 1, j - 1), P(i, j - 1), P(i, j), P(i - 1, j)]);
        }
      }
    }
    // a Catmull-Rom curve through the rows, k steps between two of them
    function fair(rows, k) {
      const out = [rows[0]], n = rows.length;
      for (let i = 1; i < n; i++) for (let j = 1; j <= k; j++) {
        const t = j / k, a = rows[Math.max(0, i - 2)], b = rows[i - 1], c = rows[i], d = rows[Math.min(n - 1, i + 1)];
        out.push(b.map((p, m) => p.map((v, x) => 0.5 * (2 * v + (c[m][x] - a[m][x]) * t + (2 * a[m][x] - 5 * v + 4 * c[m][x] - d[m][x]) * t * t + (3 * v - a[m][x] - 3 * c[m][x] + d[m][x]) * t * t * t))));
      }
      return out;
    }
    function loft(rows, o, k) {
      const R = fair(rows, k || 1), sm = o.sm || 'l' + ++group;
      for (let i = 1; i < R.length; i++) for (let j = 1; j < R[i].length; j++) A([R[i - 1][j - 1], R[i][j - 1], R[i][j], R[i - 1][j]], Object.assign({ nl: true }, o, { sm }));
    }
    function tube(path, r, o, sg, k) {
      sg = sg || 14; const P = fair(path.map((p) => [p]), k || 4).map((q) => q[0]); let up = null; const rows = P.map((p, i) => {
        const d = norm(sub(P[Math.min(P.length - 1, i + 1)], P[Math.max(0, i - 1)])); up = norm(cross(cross(d, up || (Math.abs(d[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1])), d)); const s = cross(d, up);
        return Array.from({ length: sg + 1 }, (_, j) => { const a = j / sg * 2 * Math.PI, n = [0, 1, 2].map((m) => up[m] * Math.cos(a) + s[m] * Math.sin(a)); return [p.map((v, m) => v + n[m] * r), n]; });
      });
      for (let i = 1; i < rows.length; i++) for (let j = 1; j <= sg; j++) { const q = [rows[i - 1][j - 1], rows[i][j - 1], rows[i][j], rows[i - 1][j]]; A(q.map((x) => x[0]), Object.assign({ nl: true }, o, { ref: null, vn: q.map((x) => norm(dir(x[0], x[1]))) })); }
    }
    // pipe: a tube with round bends (radius R) at the corners of its path, and a flange at each end; nf leaves the flanges out
    const mix = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t);
    function pipe(path, r, o, R, sg, nf) {
      const P = [path[0]], L = path.length;
      for (let i = 1; i < L - 1; i++) {
        const c = path[i], la = Math.hypot(...sub(path[i - 1], c)), lb = Math.hypot(...sub(path[i + 1], c)), d = Math.min(R || r * 2.2, la * 0.48, lb * 0.48), a = mix(c, path[i - 1], d / la), b = mix(c, path[i + 1], d / lb);
        for (let j = 0; j <= 4; j++) { const t = j / 4; P.push(mix(mix(a, c, t), mix(c, b, t), t)); }
      }
      P.push(path[L - 1]); tube(P, r, o, sg || 10, 1);
      if (!nf) for (const [e, f] of [[path[0], path[1]], [path[L - 1], path[L - 2]]]) { const u = norm(sub(f, e)), k = [0, 1, 2].find((j) => Math.abs(u[j]) > 0.99); if (k !== undefined) rod(e, k, Math.min(e[k], e[k] + u[k] * 1.8), Math.max(e[k], e[k] + u[k] * 1.8), r * 1.55, o, sg || 10); }
    }
    // holed: a flat plate with a real oval opening [u, v, ru, rv] and a rim round it. pts is its outline [u, v], P(u, v, d) a point d off its plane.
    function holed(pts, [cu, cv, ru, rv], P, o, sg, d) {
      sg = sg || 28; d = d === undefined ? 1.6 : d; const T = 2 * Math.PI, m = pts.length, at = (a, k) => [cu + ru * k * Math.cos(a), cv + rv * k * Math.sin(a)], an = [];
      for (let i = 0; i < sg; i++) an.push(i / sg * T);
      for (const [u, v] of pts) { const a = (Math.atan2((v - cv) / rv, (u - cu) / ru) + T) % T; if (!an.some((b) => Math.abs(a - b) < 1e-3)) an.push(a); }
      an.sort((a, b) => a - b);
      const out = (a) => { const x = ru * Math.cos(a), y = rv * Math.sin(a); let t = 1e9; for (let i = 0; i < m; i++) { const [px, py] = pts[i], ex = pts[(i + 1) % m][0] - px, ey = pts[(i + 1) % m][1] - py, q = x * ey - y * ex; if (Math.abs(q) < 1e-9) continue; const f = ((px - cu) * ey - (py - cv) * ex) / q, g = ((px - cu) * y - (py - cv) * x) / q; if (f > 0 && g > -1e-6 && g < 1 + 1e-6) t = Math.min(t, f); } return at(a, t); };
      const rim = 'h' + ++group;
      an.forEach((a, i) => {
        const b = an[(i + 1) % an.length], p = at(a, 1), q = at(b, 1), O = Object.assign({ nl: true }, o); A([P(...p, 0), P(...q, 0), P(...out(b), 0), P(...out(a), 0)], O);
        if (d) A([P(...p, -d), P(...q, -d), P(...q, d), P(...p, d)], Object.assign(O, { co: '#7F919B', ci: null, sm: rim, ref: P(...at((a + b) / 2, 2), 0) }));
      });
    }
    // art: simple pictures on a screen; P(u, v, layer) is a point of the screen
    function art(P, n) {
      const put = (q, co, l) => A(q.map(([u, v]) => P(u, v, l || 1)), { n, co, nl: true });
      const line = (pts, w, co, l) => { for (let i = 1; i < pts.length; i++) { const [a, b] = [pts[i - 1], pts[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), x = -(b[1] - a[1]) / L * w / 2, y = (b[0] - a[0]) / L * w / 2; put([[a[0] + x, a[1] + y], [b[0] + x, b[1] + y], [b[0] - x, b[1] - y], [a[0] - x, a[1] - y]], co, l); } };
      const ring = (u, v, r, w, co, a0, a1) => line(Array.from({ length: 25 }, (_, i) => { const a = (a0 || 0) + i / 24 * ((a1 === undefined ? 2 * Math.PI : a1) - (a0 || 0)); return [u + r * Math.cos(a), v + r * Math.sin(a)]; }), w, co, 2);
      return { put, line, ring };
    }
    return { turned, rod, rbox, loft, tube, pipe, holed, art };
  }

  // Shade shared corners as one curve, and find the edges to outline: not between plates that run on into each other. An edge that
  // only shows when its neighbour is peeled away gets that neighbour's peel level, negative.
  function finish(M) {
    // corners at the same place get the same number, through a hash table; E lists the edges by their lower corner, G the plates whose normals are shared
    const LIM = Math.cos(35 * Math.PI / 180), MASK = (1 << 18) - 1, slot = new Int32Array(MASK + 1), xyz = [];
    const list = () => ({ head: [], next: [], q: [], to: [], put(k, q, to) { this.next.push(this.head[k]); this.head[k] = this.q.length; this.q.push(q); this.to.push(to); } }), E = list(), G = list();
    const key = (p) => {
      const x = Math.round(p[0] * 500), y = Math.round(p[1] * 500), z = Math.round(p[2] * 500); let h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & MASK;
      for (; slot[h]; h = (h + 1) & MASK) { const i = slot[h] * 3 - 3; if (xyz[i] === x && xyz[i + 1] === y && xyz[i + 2] === z) return slot[h] - 1; }
      xyz.push(x, y, z); slot[h] = xyz.length / 3; E.head.push(-1); G.head.push(-1); return slot[h] - 1;
    };
    for (const q of M.polys) {
      if (q.nl && (!q.sm || q.vn)) continue; // no outline, and nothing to share
      const k = q.k = q.p.map(key), m = k.length;
      if (q.sm && !q.vn) for (const v of k) G.put(v, q, 0);
      if (q.a === 1) for (let i = 0; i < m; i++) { const a = k[i], b = k[(i + 1) % m]; E.put(Math.min(a, b), q, Math.max(a, b)); }
    }
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], lx = lo.slice(), hx = hi.slice(); M.bb = [lo, hi, lx, hx];
    for (const q of M.polys) {
      const lim = q.lim || LIM, m = q.p.length;
      if (q.sm && !q.vn) q.vn = q.k.map((k) => { const s = [0, 0, 0]; for (let j = G.head[k]; j >= 0; j = G.next[j]) { const o = G.q[j]; if (o.sm === q.sm && dot(o.n, q.n) > lim) { s[0] += o.n[0]; s[1] += o.n[1]; s[2] += o.n[2]; } } return norm(s); });
      if (!q.nl) {
        q.free = []; q.ln = [];
        for (let i = 0; i < m; i++) {
          const a = q.k[i], b = q.k[(i + 1) % m], e = Math.max(a, b); let n = 0, v = q.tag;
          for (let j = E.head[Math.min(a, b)]; j >= 0; j = E.next[j]) {
            if (E.to[j] !== e) continue; const o = E.q[j]; n++;
            if (v === null || o === q || !(o.sm && o.sm === q.sm ? dot(o.n, q.n) > lim : o.n0 === q.n0 && Math.abs(dot(o.n, q.n)) > 0.995) || o.co !== q.co) continue;
            v = o.tag <= q.tag ? null : -o.tag;
          }
          q.free.push(n < 2); q.ln.push(v);
        }
      }
      for (const p of q.p) for (let i = 0; i < 3; i++) { const v = p[i], w = v + q.ex[i]; if (v < lo[i]) lo[i] = v; if (v > hi[i]) hi[i] = v; if (w < lx[i]) lx[i] = w; if (w > hx[i]) hx[i] = w; }
      delete q.k;
    }
    return M;
  }


  // ---- small things used on every ship: A adds plates, S are the shapes of the model, Y(x, z) is the half breadth of its hull
  function gear(A, S, Y) {
    const { rbox, turned } = S, STEEL = '#5C6B75', DARK = '#3A4650', RAIL = '#D5D2C8';
    // a straight square bar
    function bar(a, b, r, o) {
      const d = norm(sub(b, a)), u = norm(cross(d, Math.abs(d[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1])), v = cross(d, u), c = (p, i) => p.map((x, k) => x + r * ((i & 2 ? 1 : -1) * u[k] + ((i + 1) & 2 ? 1 : -1) * v[k])), m = a.map((x, k) => (x + b[k]) / 2);
      if (r < 0.05) { const e = (p, i) => p.map((x, k) => x + r * 1.3 * (u[k] * Math.cos(i * 2.0944) + v[k] * Math.sin(i * 2.0944))); for (let i = 0; i < 3; i++) A([e(a, i), e(b, i), e(b, i + 1), e(a, i + 1)], Object.assign({ nl: true }, o, { ref: m })); return; }
      for (let i = 0; i < 4; i++) A([c(a, i), c(b, i), c(b, (i + 1) % 4), c(a, (i + 1) % 4)], Object.assign({ nl: true }, o, { ref: m }));
    }
    // a plain cylinder and a plain box, for small things there are many of; map moves the finished box
    const cyl = (c, k, a0, a1, r, o, sg) => turned(c, k, [[a0, r], [a1, r]], o, sg || 10);
    function slab(lo, hi, o, map, skip) {
      const m = map || ((p) => p), c = (i) => m([0, 1, 2].map((k) => (i >> k & 1 ? hi : lo)[k])), ref = m(lo.map((v, k) => (v + hi[k]) / 2));
      [[0, 2, 6, 4], [1, 3, 7, 5], [0, 1, 5, 4], [2, 3, 7, 6], [0, 1, 3, 2], [4, 5, 7, 6]].forEach((f, i) => { if (i !== 4 || skip === false) A(f.map(c), Object.assign({ nl: true }, o, { ref })); }); // no bottom, unless asked for
    }
    // a guard rail along a path, with posts about every gap metres
    function rail(path, o, gap, h) {
      o = Object.assign({ co: RAIL }, o); h = h || 1.05; const up = (p, z) => [p[0], p[1], p[2] + z];
      for (let i = 0; i < path.length; i++) {
        bar(path[i], up(path[i], h), 0.044, o); if (!i) continue;
        const a = path[i - 1], b = path[i], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / (gap || 2.4)));
        for (let j = 1; j < n; j++) { const p = a.map((v, k) => v + (b[k] - v) * j / n); bar(p, up(p, h), 0.045, o); }
        for (const z of [h, h * 0.52]) bar(up(a, z), up(b, z), 0.045, o);
      }
    }
    function stairs(a, b, w, o) { // from a up to b, w wide across the run
      const s = norm(cross([b[0] - a[0], b[1] - a[1], 0], [0, 0, 1])).map((v) => v * w / 2), n = Math.round((b[2] - a[2]) / 0.35), at = (t, sg) => a.map((v, k) => v + (b[k] - v) * t + s[k] * sg);
      for (const sg of [1, -1]) { bar(at(0, sg), at(1, sg), 0.06, o); bar(at(0, sg).map((v, k) => v + (k === 2 ? 1 : 0)), at(1, sg).map((v, k) => v + (k === 2 ? 1 : 0)), 0.04, o); }
      for (let i = 1; i < n; i++) { const p = at(i / n, 1), q = at(i / n, -1), d = [(b[0] - a[0]) / n * 0.4, (b[1] - a[1]) / n * 0.4]; A([[p[0] - d[0], p[1] - d[1], p[2]], [q[0] - d[0], q[1] - d[1], q[2]], [q[0] + d[0], q[1] + d[1], q[2]], [p[0] + d[0], p[1] + d[1], p[2]]], Object.assign({ nl: true, ref: [p[0], p[1], p[2] - 1] }, o)); }
    }
    // a mooring winch across the ship: bed, two rope drums with flanges, warping head, gear box and motor; chain: a windlass
    function winch(x, y, z, sg, o, chain) {
      const g = Object.assign({ co: STEEL }, o), k = Object.assign({ co: DARK }, o), rope = Object.assign({ co: '#C8B48A' }, o), c = [x, 0, z + 1.05], Yy = (a, b, r, q, n) => cyl(c, 1, Math.min(y + sg * a, y + sg * b), Math.max(y + sg * a, y + sg * b), r, q, n || 12);
      slab([x - 1, Math.min(y - sg * 0.2, y + sg * 5), z], [x + 1, Math.max(y - sg * 0.2, y + sg * 5), z + 0.22], k);
      Yy(-0.1, 5.1, 0.13, k, 10);
      for (const d of [0.9, 2.6]) { Yy(d + 0.1, d + 1.2, 0.5, d > 2 || !chain ? rope : k); for (const e of [d, d + 1.2]) Yy(e, e + 0.1, 0.85, g, 18); }
      Yy(4.4, 5.1, 0.32, g); rbox([x - 0.6, Math.min(y, y + sg * 0.75), z + 0.2], [x + 0.6, Math.max(y, y + sg * 0.75), z + 1.8], 0.12, g); rbox([x - 1.5, Math.min(y + sg * 0.1, y + sg * 0.65), z + 0.3], [x - 0.6, Math.max(y + sg * 0.1, y + sg * 0.65), z + 1.1], 0.15, k);
    }
    function bollard(x, y, z, o) { slab([x - 1, y - 0.35, z], [x + 1, y + 0.35, z + 0.15], Object.assign({ co: DARK }, o)); for (const d of [-0.55, 0.55]) turned([x + d, y, 0], 2, [[z + 0.1, 0.24], [z + 0.85, 0.24], [z + 1, 0.33]], Object.assign({ co: DARK }, o), 9); }
    // a fairlead with two upright rollers at the deck edge
    function fairlead(x, z, sg, o) { const y = sg * (Y(x, z) - 0.4); slab([x - 0.8, y - 0.3, z], [x + 0.8, y + 0.3, z + 0.2], Object.assign({ co: DARK }, o)); for (const d of [-0.45, 0.45]) cyl([x + d, y, 0], 2, z + 0.15, z + 0.8, 0.2, Object.assign({ co: '#A9B4BA', mt: METAL }, o), 8); }
    const mushroom = (x, y, z, r, o) => turned([x, y, 0], 2, [[z, r * 0.7], [z + r * 2.6, r * 0.7], [z + r * 2.6, r * 1.3], [z + r * 3.1, r * 1.25], [z + r * 3.7, 0]], Object.assign({ co: RAIL }, o), 10);
    return { bar, cyl, slab, rail, stairs, winch, bollard, fairlead, mushroom };
  }





  // ---------------- drawing: WebGL with a depth buffer, numbers and the part name on a 2D canvas above it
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

  const MODELS = {}, BUILT = {};
/*KIT*/
  const KIT = { CLEAR, form, shell, bulkhead, floor, house, funnel, engine, boat, crane, moor, anchors, twin, stern, tanks, lines, manifold, deckrail, fore, thruster, freefall, hatch, box, GLASS, HEX, INK, KEEL, MATS, MATTE, METAL, PAINT, PALE, SEABLUE, builder, clamp, cross, decking, dot, finish, gear, hex, hex0, norm, panes, plating, screw, shapes, soft, steps, sub, wing, yard };
  const model = (id) => BUILT[id] || (BUILT[id] = finish(MODELS[id]()));
  const V = { yaw: -0.72, pitch: 0.4, zoom: 1, part: 0, hover: 0, numbers: true, peel: 0, spread: 0, spreadTo: 0, ra: 0, whirl: null, until: 0, cv: null, ui: null, gl: null, M: null, dirty: false, dots: [], cw: 1000, ch: 560, name: String, pick: () => {} };
  const hidden = (n) => V.M.tag[n] && V.M.tag[n] <= V.peel;
  function cam(w, h) {
    const M = V.M, TT = V.at || M.T, cy = Math.cos(V.yaw), sy = Math.sin(V.yaw), cp = Math.cos(V.pitch), sp = Math.sin(V.pitch);
    const rot = (v) => { const x1 = v[0] * cy + v[2] * sy, z1 = -v[0] * sy + v[2] * cy; return [x1, v[1] * cp - z1 * sp, v[1] * sp + z1 * cp]; };
    const inv = (r) => { const z1 = -r[1] * sp + r[2] * cp; return [r[0] * cy - z1 * sy, r[1] * cp + r[2] * sp, r[0] * sy + z1 * cy]; };
    const fit = (V.nar && M.narrow) || M, F = M.D * Math.min(w / fit.fw, h / fit.fh) * V.zoom / (1 + M.sp * V.spread), ox = w / 2, oy = h * 0.5;
    const proj = (p) => { const r = rot(sub(p, TT)), k = F / (M.D - r[2]); return [ox + r[0] * k, oy - r[1] * k, r[2]]; };
    const Rm = [[cy, 0, sy], [sy * sp, cp, -cy * sp], [-sy * cp, sp, cy * cp]];
    return { rot, inv, F, ox, oy, proj, Rm };
  }
  // the matrix from the model to clip space, column-major
  function mvp(C, w, h) {
    const M = V.M, R = C.Rm, t = R.map((row) => -dot(row, V.at || M.T)); t[2] -= M.D;
    const n = M.D * 0.03, f = M.D * 4, A = -(f + n) / (f - n), B = -2 * f * n / (f - n), cy0 = 1 - 2 * C.oy / h, sx = 2 * C.F / w, sy0 = 2 * C.F / h;
    const E = [[...R[0], t[0]], [...R[1], t[1]], [...R[2], t[2]], [0, 0, 0, 1]];
    const P = [[sx, 0, 0, 0], [0, sy0, -cy0, 0], [0, 0, A, B], [0, 0, -1, 0]];
    const Mx = P.map((row) => [0, 1, 2, 3].map((j) => row.reduce((s, v, k) => s + v * E[k][j], 0)));
    const out = []; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) out.push(Mx[i][j]);
    return out;
  }
  // meshes: filled plates (opaque and the see-through cuts), holes, and plate edges. A corner takes 40 bytes: place (3 floats),
  // normal and peel level (4 shorts), both colours with the material (and 8 times the axis it turns round) and the part number (8 bytes), and the way it moves when spread apart
  const SIZE = 40;
  function meshes(M) {
    const out = {};
    for (const k of ['fill', 'caps', 'holes', 'lines']) {
      let len = 0, cap = 0, f, h, w, u, cw, iw, ex, tg; // the buffer as floats, shorts, words and bytes; and the plate's own values
      const room = (n) => { const b = new ArrayBuffer(n * SIZE), o = new Uint8Array(b); if (u) o.set(u.subarray(0, len * SIZE)); u = o; f = new Float32Array(b); h = new Int16Array(b); w = new Int32Array(b); cap = n; };
      const plate = (q, tag) => { cw = q.co[0] | q.co[1] << 8 | q.co[2] << 16 | (q.mt | q.tu << 3) << 24; iw = q.ci[0] | q.ci[1] << 8 | q.ci[2] << 16 | q.n0 << 24; ex = q.ex; tg = tag * 1000; };
      const put = (p, n) => {
        if (len === cap) room(len * 2);
        const a = len * 10, b = len * 20; len++;
        f[a] = p[0]; f[a + 1] = p[1]; f[a + 2] = p[2]; h[b + 6] = Math.round(n[0] * 32767); h[b + 7] = Math.round(n[1] * 32767); h[b + 8] = Math.round(n[2] * 32767); h[b + 9] = tg;
        w[a + 5] = cw; w[a + 6] = iw; f[a + 7] = ex[0]; f[a + 8] = ex[1]; f[a + 9] = ex[2];
      };
      room(k === 'fill' ? M.polys.length * 7 : k === 'lines' ? M.polys.length + 1024 : 512);
      for (const q of M.polys) {
        const m = q.p.length;
        if (k === 'holes') { if (q.hw) for (const [c, r] of q.hw) for (let i = 1; i < r.length; i++) { plate(q, q.tag); for (const p of [c, r[i - 1], r[i]]) put(p, q.n); } continue; }
        if (k === 'lines' ? q.nl : (q.a < 1) !== (k === 'caps')) continue;
        // frames and stiffeners (corners between edges that no other plate shares) stand a hair clear of the plating, so that they do not
        // show through it; a loose edge is outlined there too
        const inn = q.nl || q.sm || q.a < 1 ? q.p : q.p.map((p) => p.map((v, i) => { const d = q.c[i] - v; return v + Math.sign(d) * Math.min(M.D * 0.0006, Math.abs(d) * 0.3); }));
        if (k === 'lines') { q.ln.forEach((tag, i) => { if (tag === null) return; plate(q, tag); const l = q.free[i] ? inn : q.p; put(l[i], q.n); put(l[(i + 1) % m], q.n); }); continue; }
        plate(q, q.tag);
        const one = (t) => { const j = q.flip ? m - 1 - t : t; put((inn !== q.p && q.free[j] && q.free[(j + m - 1) % m] ? inn : q.p)[j], q.vn ? q.vn[j] : q.n); };
        for (let i = 1; i < m - 1; i++) { one(0); one(i); one(i + 1); }
      }
      out[k] = [u.subarray(0, len * SIZE), len];
    }
    return out;
  }
  // SH: the shadow map; the lamp stands still while the model turns, up and to the left of the eye.
  const PEEL = 'if(vm.y>.5&&vm.y<peel+.5||vm.y<-.5&&-vm.y>peel+.5)discard;';
  const VS = 'attribute vec3 p,e;attribute vec4 n,co,ci;uniform mat4 M,L;uniform mat3 Rv;uniform vec3 tv;uniform vec2 rc[5];uniform float spread,off,ra;varying vec3 vn,vp,vs,vo,vco,vci;varying vec3 vm;'
    + 'void main(){float a=floor(co.a*255.+.5),i=floor(a/8.);vec3 w=p,q=n.xyz;if(i>.5){vec2 c=rc[int(i)];float s=sin(ra),k=cos(ra);mat2 t=mat2(k,s,-s,k);w.xz=c+t*(w.xz-c);q.xz=t*q.xz;}w+=e*spread;gl_Position=M*vec4(w,1.);vn=Rv*q;vp=Rv*w+tv;vs=(L*vec4(w,1.)).xyz;vo=(L*vec4(q*off,0.)).xyz;vco=co.rgb;vci=ci.rgb;vm=vec3(ci.a*255.,floor(n.w*32.767+.5),a-i*8.);}';
  const FS = 'varying vec3 vn,vp,vs,vo,vco,vci;varying vec3 vm;uniform float sel,hov,peel,alpha,ns;uniform vec4 fixc;uniform vec3 lv,uv;uniform sampler2D sh;'
    + 'float lit(vec3 q){if(ns<1.)return 1.;q=q*.5+.5;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)return 1.;vec2 t=q.xy*ns-.5,b=floor(t),f=t-b;float a=0.;'
    + 'for(int i=-1;i<3;i++)for(int j=-1;j<3;j++){float d=dot(texture2D(sh,(b+vec2(float(i),float(j))+.5)/ns),vec4(1.,1./255.,1./65025.,1./16581375.));'
    + 'a+=step(q.z-.0006,d)*(i==-1?1.-f.x:i==2?f.x:1.)*(j==-1?1.-f.y:j==2?f.y:1.);}return a/9.;}'
    + 'void main(){' + PEEL + 'if(fixc.a>0.){gl_FragColor=fixc;return;}'
    + 'float s=gl_FrontFacing?1.:-1.;vec3 n=normalize(vn)*s,v=normalize(-vp),b=s>0.?vco:vci;float d=dot(n,lv),k=d>0.?d*lit(vs+vo*s):0.,m=floor(vm.z+.5),up=dot(n,uv)*.5+.5;'
    + 'vec3 c=b*(mix(vec3(.45,.44,.43),vec3(.56,.585,.61),up)+vec3(.47,.455,.42)*k+.09*max(dot(n,v),0.));'
    + 'float h=max(dot(n,normalize(lv+v)),0.),f=pow(1.-max(dot(n,v),0.),4.);vec3 r=mix(vec3(.55,.57,.58),vec3(.84,.90,.94),smoothstep(-.2,.6,dot(reflect(-v,n),uv)));'
    + 'if(m<.5)c+=.10*pow(h,28.)*k+r*f*.07;else if(m<1.5)c=mix(c,c*.5+r*b*.6,.55)+.26*pow(h,48.)*k;else if(m<2.5)c=mix(c,r,.10+.45*f)+.5*pow(h,120.)*k;'
    + 'c=mix(c,.72+.28*(1.-exp((.72-c)/.28)),step(.72,c));float g=abs(vm.x-sel)<.5?.6:(abs(vm.x-hov)<.5?.35:0.);if(m>3.5)gl_FragColor=vec4(mix(mix(b,vec3(1.),.5*r.g+.5*pow(h,60.)),vec3(.93,.52,.18),g*1.4),.07+g*.12+.6*f+.6*pow(h,90.)*k);else gl_FragColor=vec4(mix(c,vec3(.878,.482,.165)*(.62+.42*k+.1*up),g),alpha);}';
  const DS = 'varying vec3 vs,vm;uniform float peel;void main(){' + PEEL + 'vec4 q=fract(clamp(vs.z*.5+.5,0.,.9999)*vec4(1.,255.,65025.,16581375.));gl_FragColor=q-q.yzww*vec4(1./255.,1./255.,1./255.,0.);}';
  function setup(cv) {
    const gl = cv.getContext('webgl', { antialias: true, premultipliedAlpha: false });
    if (!gl) return null;
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), fine = !!hp && hp.precision > 0, AT = ['p', 'n', 'co', 'ci', 'e'];
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, (type === gl.VERTEX_SHADER || fine ? 'precision highp float;' : 'precision mediump float;') + src); gl.compileShader(s); return s; };
    const make = (fs) => {
      const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); AT.forEach((a, i) => gl.bindAttribLocation(pr, i, a)); gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
      const un = {}; for (const u of ['M', 'L', 'Rv', 'tv', 'off', 'sel', 'hov', 'peel', 'alpha', 'fixc', 'spread', 'ns', 'lv', 'uv', 'sh', 'rc', 'ra']) un[u] = gl.getUniformLocation(pr, u);
      return { pr, un };
    };
    const main = make(FS); if (!main) return null;
    AT.forEach((a, i) => gl.enableVertexAttribArray(i));
    return { gl, main, shade: fine ? shadeMap(gl, make(DS), cv) : null, bufs: new Map() };
  }
  // the shadow map: a texture the model is drawn into as the lamp sees it. Without it, the model is drawn without shadows.
  function shadeMap(gl, prog, cv) {
    if (!prog) return null;
    const n = Math.min((cv.clientWidth || 900) < 600 ? 1024 : 2048, gl.getParameter(gl.MAX_TEXTURE_SIZE), gl.getParameter(gl.MAX_RENDERBUFFER_SIZE)), tex = gl.createTexture(), fb = gl.createFramebuffer(), rb = gl.createRenderbuffer();
    gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, n, n);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb);
    const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return ok ? { prog, n, fb } : null;
  }
  // the lamp: its direction in the model's axes, and the matrix from the model to the shadow map
  function lamp(M, n) {
    const cy = Math.cos(V.yaw), sy = Math.sin(V.yaw), l = norm([-0.5, 0.78, 0.56]), z = [l[0] * cy - l[2] * sy, l[1], l[0] * sy + l[2] * cy], x = norm(cross([0, 1, 0], z)), y = cross(z, x), B = M.bb;
    const row = (a, sg) => { let lo = 1e9, hi = -1e9; for (let i = 0; i < 8; i++) { const p = [0, 1, 2].map((k) => { const h = i >> k & 1; return B[h][k] + (B[h + 2][k] - B[h][k]) * V.spread; }), v = dot(a, p) * sg; lo = Math.min(lo, v); hi = Math.max(hi, v); }
      const w = (hi - lo) * 1.02 || 1; return { r: a.map((v) => v * sg * 2 / w), t: -(hi + lo) / w, w }; };
    const X = row(x, 1), Y = row(y, 1), Z = row(z, -1), m = []; for (let j = 0; j < 3; j++) m.push(X.r[j], Y.r[j], Z.r[j], 0); m.push(X.t, Y.t, Z.t, 1);
    return { dir: z, m, off: 1.6 * Math.max(X.w, Y.w) / n };
  }
  // the model's vertex buffers on this canvas, made the first time it is drawn there
  function buffers(G, M) {
    let buf = G.bufs.get(M);
    if (!buf) {
      const gl = G.gl, ms = meshes(M); buf = {};
      for (const k in ms) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, ms[k][0], gl.STATIC_DRAW); buf[k] = [b, ms[k][1]]; }
      G.bufs.set(M, buf);
    }
    return buf;
  }
  function draw() {
    V.dirty = false;
    const cv = V.cv, G = V.gl, M = V.M; if (!cv || !cv.isConnected || !G || !M) return;
    const { gl, shade } = G, buf = buffers(G, M), w = cv.width, h = cv.height, C = cam(w, h), S = lamp(M, shade ? shade.n : 1);
    const axes = (un) => { if (M.turn) { gl.uniform2fv(un.rc, [0, 0].concat(...M.turn, [0, 0, 0, 0, 0, 0, 0, 0]).slice(0, 10)); gl.uniform1f(un.ra, V.ra); } };
    const run = (k, mode) => {
      const [b, n] = buf[k]; if (!n) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, SIZE, 0); gl.vertexAttribPointer(1, 4, gl.SHORT, true, SIZE, 12); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, SIZE, 20); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, SIZE, 24); gl.vertexAttribPointer(4, 3, gl.FLOAT, false, SIZE, 28);
      gl.drawArrays(mode, 0, n);
    };
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true);
    if (shade) {
      const un = shade.prog.un; gl.useProgram(shade.prog.pr); gl.bindFramebuffer(gl.FRAMEBUFFER, shade.fb); gl.viewport(0, 0, shade.n, shade.n); gl.disable(gl.BLEND);
      gl.clearColor(1, 1, 1, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.uniformMatrix4fv(un.M, false, S.m); gl.uniformMatrix4fv(un.L, false, S.m); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.spread, V.spread); axes(un);
      run('fill', gl.TRIANGLES); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }
    const un = G.main.un, R = C.Rm, turn = (v) => R.map((q) => dot(q, v)), tv = turn(V.at || M.T).map((v) => -v); tv[2] -= M.D; gl.useProgram(G.main.pr);
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniformMatrix4fv(un.M, false, mvp(C, w, h)); gl.uniformMatrix4fv(un.L, false, S.m); gl.uniform1f(un.off, S.off); gl.uniform1f(un.ns, shade ? shade.n : 0); gl.uniform1i(un.sh, 0);
    gl.uniformMatrix3fv(un.Rv, false, [R[0][0], R[1][0], R[2][0], R[0][1], R[1][1], R[2][1], R[0][2], R[1][2], R[2][2]]); gl.uniform3fv(un.tv, tv); gl.uniform3fv(un.lv, turn(S.dir)); gl.uniform3fv(un.uv, turn([0, 1, 0]));
    gl.uniform1f(un.sel, V.part || -9); gl.uniform1f(un.hov, V.hover || -9); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.spread, V.spread); axes(un);
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 2);
    gl.uniform1f(un.alpha, 1); gl.uniform4f(un.fixc, 0, 0, 0, 0);
    run('fill', gl.TRIANGLES);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.uniform4f(un.fixc, 0.29, 0.36, 0.41, 1); run('holes', gl.TRIANGLES);
    gl.depthMask(false);
    gl.uniform4f(un.fixc, 0.043, 0.133, 0.2, 0.3); run('lines', gl.LINES);
    gl.uniform4f(un.fixc, 0, 0, 0, 0); gl.uniform1f(un.alpha, 0.45); run('caps', gl.TRIANGLES);
    gl.depthMask(true);
    // numbers and the name of the part
    const ui = V.ui; if (!ui) return;
    const g = ui.getContext('2d'), dpr = w / (cv.clientWidth || w), r = 11 * dpr;
    g.clearRect(0, 0, ui.width, ui.height);
    V.dots = [];
    if (V.numbers) for (const k in M.anch) {
      const n = +k; if (hidden(n)) continue;
      const [w0, e] = M.anch[k], p = C.proj([w0[0] + e[0] * V.spread, w0[1] + e[1] * V.spread, w0[2] + e[2] * V.spread]), on = n === V.part;
      g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fillStyle = on ? '#E07B2A' : '#0B2233'; g.fill();
      g.lineWidth = 2 * dpr; g.strokeStyle = '#F3F0E8'; g.stroke();
      g.fillStyle = '#FFFFFF'; g.font = '700 ' + Math.round(11 * dpr) + 'px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(String(n), p[0], p[1] + 0.5 * dpr);
      V.dots.push([n, p[0], p[1], r * 1.35]);
    }
    const n = V.hover || V.part;
    if (n && !hidden(n)) {
      const txt = n + '  ' + V.name(n);
      g.font = '600 ' + Math.round(14 * dpr) + 'px Inter, system-ui, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle';
      const tw = Math.min(g.measureText(txt).width, w - 44 * dpr), x = 10 * dpr, y = h - 42 * dpr;
      g.fillStyle = 'rgba(11,34,51,.9)'; g.beginPath(); if (g.roundRect) g.roundRect(x, y, tw + 24 * dpr, 30 * dpr, 8 * dpr); else g.rect(x, y, tw + 24 * dpr, 30 * dpr); g.fill();
      g.fillStyle = '#F3F0E8'; g.fillText(txt, x + 12 * dpr, y + 15.5 * dpr, tw);
    }
  }
  const redraw = () => { if (!V.dirty) { V.dirty = true; requestAnimationFrame(draw); } };

  // the part under a point: a number first, else the nearest plate the ray from the eye meets
  function hit(ev) {
    const cv = V.cv, M = V.M, b = cv.getBoundingClientRect(), k = cv.width / b.width, px = (ev.clientX - b.left) * k, py = (ev.clientY - b.top) * k;
    for (const [n, dx, dy, r] of V.dots) if (Math.hypot(dx - px, dy - py) <= r) return n;
    const C = cam(cv.width, cv.height), o = (V.at || M.T).map((v, i) => v + C.inv([0, 0, M.D])[i]), d = C.inv([(px - C.ox) / C.F, -(py - C.oy) / C.F, -1]);
    let best = null, bt = Infinity; const dd = dot(d, d);
    for (const q of M.polys) {
      if (q.cap || (q.tag && q.tag <= V.peel)) continue;
      // first a quick test: does the ray pass through the ball around the plate?
      const X = q.c[0] + q.ex[0] * V.spread - o[0], Y = q.c[1] + q.ex[1] * V.spread - o[1], Z = q.c[2] + q.ex[2] * V.spread - o[2], al = X * d[0] + Y * d[1] + Z * d[2];
      if (X * X + Y * Y + Z * Z - al * al / dd > q.r * q.r) continue;
      const den = dot(q.n, d); if (Math.abs(den) < 1e-9) continue;
      const sh = q.ex.map((v) => v * V.spread), t = dot(q.n, sub([q.c[0] + sh[0], q.c[1] + sh[1], q.c[2] + sh[2]], o)) / den; if (t <= 0 || t >= bt) continue;
      const P = [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t], ax = q.n.map(Math.abs), drop = ax[0] > ax[1] ? (ax[0] > ax[2] ? 0 : 2) : (ax[1] > ax[2] ? 1 : 2);
      const [i, j] = [0, 1, 2].filter((a) => a !== drop), pp = q.p.map((v) => [v[0] + sh[0], v[1] + sh[1], v[2] + sh[2]]);
      let c = false;
      for (let a = 0, e = pp.length - 1; a < pp.length; e = a++) {
        const yi = pp[a][j], yj = pp[e][j];
        if ((yi > P[j]) !== (yj > P[j]) && P[i] < (pp[e][i] - pp[a][i]) * (P[j] - yi) / (yj - yi) + pp[a][i]) c = !c;
      }
      if (c) { best = q.n0; bt = t; }
    }
    return best || null;
  }
  function size() {
    const cv = V.cv; if (!cv) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (w && h && (w !== cv.width || h !== cv.height)) { cv.width = w; cv.height = h; V.cw = w; V.ch = h; }
    if (V.ui && (V.ui.width !== cv.width || V.ui.height !== cv.height)) { V.ui.width = cv.width; V.ui.height = cv.height; }
    redraw();
  }
  // the view a model opens with; narrow frames (phones) get their own, closer to bow-on
  function home() {
    const M = V.M, cv = V.cv;
    V.nar = !!(M.narrow && cv && cv.clientWidth && cv.clientWidth / cv.clientHeight < 1.25);
    const H = V.nar ? M.narrow : M.home;
    Object.assign(V, { yaw: H.yaw, pitch: H.pitch, zoom: 1, at: null });
  }
  // a short turn when a model opens, so it is clear that it moves
  const still = () => !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  // parts that turn, such as rotor sails (M.turn: their axes): for 5 seconds after the model opens and after each touch, never with reduced motion
  function whirl() {
    const M = V.M; if (!M || !M.turn || still()) return;
    V.until = performance.now() + 5000; if (V.whirl === M) return;
    V.whirl = M; const t0 = performance.now(); let last = t0;
    const step = (t) => {
      const left = V.until - t; if (V.whirl !== M) return;
      if (V.M !== M || !V.cv || !V.cv.isConnected || left <= 0) { V.whirl = null; return; }
      V.ra = (V.ra + Math.max(0, Math.min(50, t - last)) * 0.003 * Math.max(0, Math.min(1, left / 1200, (t - t0) / 700))) % (2 * Math.PI); last = t; draw(); requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  function spin() {
    if (still()) return;
    const cv = V.cv, t0 = performance.now(), y1 = V.yaw;
    const step = (t) => { const f = Math.min(1, (t - t0) / 900), e2 = 1 - Math.pow(1 - f, 3); V.yaw = y1 + 0.5 * (1 - e2); draw(); if (f < 1 && V.cv === cv) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  function attach(cv) {
    V.cv = cv; V.gl = setup(cv);
    const pts = new Map(); let pinch = null, moved = 0;
    cv.addEventListener('pointerdown', (e) => {
      try { cv.setPointerCapture(e.pointerId); } catch (er) { /* a pointer the browser does not track */ } pts.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; whirl();
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: V.zoom }; }
      cv.style.cursor = 'grabbing';
    });
    cv.addEventListener('pointermove', (e) => {
      if (!pts.has(e.pointerId)) {
        if (e.pointerType === 'mouse') { const n = hit(e) || 0; if (n !== V.hover) { V.hover = n; redraw(); } }
        return;
      }
      const [px, py] = pts.get(e.pointerId), dx = e.clientX - px, dy = e.clientY - py;
      pts.set(e.pointerId, [e.clientX, e.clientY]);
      if (pts.size === 2 && pinch) {
        const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        V.zoom = Math.max(0.6, Math.min(5, pinch.z * d / pinch.d)); moved += 99;
      } else if (pts.size === 1) {
        moved += Math.abs(dx) + Math.abs(dy);
        V.yaw += dx * 0.009; V.pitch = Math.max(-0.25, Math.min(1.45, V.pitch + dy * 0.007));
      }
      redraw();
    });
    const end = (e) => {
      if (!pts.has(e.pointerId)) return;
      pts.delete(e.pointerId); if (pts.size < 2) pinch = null;
      cv.style.cursor = 'grab';
      if (e.type === 'pointerup' && moved < 8 && !pts.size) { const n = hit(e); if (n) V.pick(n); }
    };
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
    cv.addEventListener('pointerleave', () => { if (V.hover) { V.hover = 0; redraw(); } });
    cv.addEventListener('wheel', (e) => { if (!e.ctrlKey) return; e.preventDefault(); V.zoom = Math.max(0.6, Math.min(5, V.zoom * Math.exp(-e.deltaY * 0.01))); redraw(); }, { passive: false });
    if (window.ResizeObserver) new ResizeObserver(size).observe(cv);
  }
  return {
    get cw() { return V.cw; }, get ch() { return V.ch; },
    // a family file (models/*.js) adds its models
    add(f) { Object.assign(MODELS, f(KIT)); },
    has: (id) => !!MODELS[id],
    test: { get ids() { return Object.keys(MODELS); }, model, meshes, SIZE }, // for tools/tests/models.test.mjs
    // the last peel step of a model
    peelMax: (id) => (MODELS[id] ? model(id).maxPeel : 0),
    // After each render: find the canvas, and draw the model (id) the page state asks for.
    sync(st, id, name, pick) {
      const cv = document.querySelector('canvas[data-hull3d]');
      if (!cv || !MODELS[id]) { V.cv = null; return; }
      V.ui = document.querySelector('canvas[data-hull3d-ui]');
      const M = model(id), fresh = cv !== V.cv || M !== V.M;
      if (cv !== V.cv) attach(cv);
      if (M !== V.M) { V.M = M; V.hover = 0; home(); }
      V.part = st.part; V.numbers = st.numbers; V.peel = Math.min(st.peel || 0, M.maxPeel); V.name = name; V.pick = pick;
      const to = st.spread ? 1 : 0;
      if (to !== V.spreadTo) {
        V.spreadTo = to; const from = V.spread, t0 = performance.now();
        const step = (t) => { const f = Math.min(1, (t - t0) / 700), e = f < .5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2; V.spread = from + (to - from) * e; draw(); if (f < 1 && V.spreadTo === to) requestAnimationFrame(step); };
        requestAnimationFrame(step);
      }
      size();
      if (fresh) { spin(); whirl(); }
    },
    zoomBy(f) { V.zoom = f ? Math.max(0.6, Math.min(5, V.zoom * f)) : 1; redraw(); },
    reset() { if (V.M) home(); redraw(); },
    turnTo(yaw, pitch, at) { V.yaw = yaw; V.pitch = pitch; V.at = at || null; redraw(); },
  };
};
