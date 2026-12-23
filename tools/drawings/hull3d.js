// Ship structure in 3D, drawn with WebGL: hull() is a 15 m slice of the bulk carrier's midship section, built from flat
// plates in the units of the 2D section (hull_section.py); bulk() is the whole bulk carrier, from one formula for its form;
// bridge() is the ship's bridge, in the units of its 2D plan (bridge_plan.py); engineroom() is the engine room, open at the top,
// in the units of its 2D plan (engine_room.py); cargohold() is one hold of the bulk carrier, in the units of its 2D section (cargo_hold.py).
// Drag turns a model, pinch or Ctrl + wheel zooms, a tap or click picks a part. Installed by hull3d.py.
const H3D = (() => {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const hex0 = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // Plates of one model. add(pts, o) takes a flat polygon in world units. o: n (part), co (colour on the side away from
  // ref), ci (colour towards ref), tag (peel level that hides it), a (opacity), hw (holes: [centre, ring] in world units),
  // ref (a point on the inner side; without it the winding sets the outer side), ex (how far it moves when spread apart),
  // nl (no edge lines), cap (a see-through cut face), sm (smooth group: corners shared inside a group are shaded as one curve
  // unless the plates meet at more than 35°, or the angle whose cosine is lim), vn (the normals of the corners, when the shape knows them), mt (material: MATS).
  const PAINT = 0, METAL = 1, GLASS = 2, MATTE = 3;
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
        sm: o.sm || '', lim: o.lim, vn, mt: o.mt == null ? MATS[o.co] || PAINT : o.mt, r: Math.sqrt(rad) });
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

  // ---------------- the midship slice, in the units of the 2D section: x to starboard, y down, z along the ship
  function hull() {
    const CX = 500, BASE = 322, LZ = 120, HZ = 100;
    const WEB = [-100, -60, -20, 20, 60, 100], ZS = [-LZ, -100, -60, -20, 20, 60, 100, LZ];
    const IN = '#B9C3C8', TANKC = '#C9D9E2', HOLDC = '#D9D2C1', STEEL = '#4A5A66';
    const W = (x, y, z) => [x - CX, BASE - y, z];
    const mir = (pts) => pts.map(([x, y]) => [2 * CX - x, y]);
    // Spread apart: how far each part moves (world units: x to starboard, y up), sg = -1 port, 0 centre, 1 starboard.
    const EXD = { 15: [0, 110], 14: [0, 70], 13: [0.45, 55], 12: [1, 25], 9: [1, 0], 10: [0.5, 0], 11: [0.55, 30], 7: [0.55, -20],
      19: [0.8, -40], 8: [1.15, -70], 2: [0, -80], 1: [0, -110], 5: [0, -50], 4: [0, -30], 18: [0, -30], 6: [0, 25], 16: [0, 80], 3: [0, -50] };
    const EX = (n, sg) => { const d = EXD[n] || [0, 0]; return [d[0] * sg * 80, d[1], 0]; };
    const { polys, add } = builder((o, c) => EX(o.host || o.n, Math.abs(c[0]) < 30 ? 0 : Math.sign(c[0])));
    // A plate along the ship: a section line swept from z0 to z1, cut at the web frames so far-first sorting holds.
    function sweep(line, z0, z1, o, ref2) {
      const zs = [z0].concat(ZS.filter((z) => z > z0 && z < z1), [z1]);
      for (let i = 1; i < line.length; i++) {
        const [x1, y1] = line[i - 1], [x2, y2] = line[i];
        for (let k = 1; k < zs.length; k++) {
          const ref = ref2 ? W(ref2[0], ref2[1], (zs[k - 1] + zs[k]) / 2) : null;
          add([W(x1, y1, zs[k - 1]), W(x2, y2, zs[k - 1]), W(x2, y2, zs[k]), W(x1, y1, zs[k])], Object.assign({}, o, { ref }));
        }
      }
    }
    const flat = (line, z, o) => add(line.map(([x, y]) => W(x, y, z)), o);
    const arc = (cx, cy, r, a0, a1) => { const o = []; for (let a = a0; a1 > a0 ? a <= a1 : a >= a1; a += a1 > a0 ? 5 : -5) o.push([cx + r * Math.cos(a * Math.PI / 180), cy + r * Math.sin(a * Math.PI / 180)]); return o; };
    const quad = (p0, p1, p2, n) => { const o = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; o.push([u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]]); } return o; };
    const { holed, tube } = shapes((pts, o) => add(pts.map((p) => W(...p)), Object.assign({}, o, { ref: o.ref ? W(...o.ref) : null })), W);
    // a plate across the ship with openings: cut into strips at the lines xs, one opening in each
    const web = (line, z, o, holes, xs) => holes.forEach((h, i) => {
      let q = line.map(([x, y]) => [500 + (x - 500) * 0.9965, y < 60 ? y + 0.9 : Math.min(y, 321.2)]); const cut = (x, sg) => { const out = []; q.forEach((a, k) => { const b = q[(k + 1) % q.length], da = (a[0] - x) * sg, db = (b[0] - x) * sg; if (da >= 0) out.push(a); if (da * db < 0) out.push([x, a[1] + (b[1] - a[1]) * da / (da - db)]); }); q = out; };
      if (xs) { cut(xs[i], 1); cut(xs[i + 1], -1); }
      holed(q, h, (u, v, d) => [u, v, z + d], o);
    });
    // T bars along a plate: the web starts just off the plate, the flange closes it.
    function longis(x1, y1, x2, y2, n, side, tag, host) {
      const dx = x2 - x1, dy = y2 - y1, ln = Math.hypot(dx, dy), nx = -dy / ln * side, ny = dx / ln * side;
      for (let k = 1; k <= n; k++) { const t = k / (n + 1), x = x1 + dx * t, y = y1 + dy * t; const o = { n: 17, co: STEEL, tag, host }, e = [x + nx * 8, y + ny * 8]; sweep([[x + nx, y + ny], e], -LZ, LZ, o); sweep([[e[0] - ny * 2.6, e[1] + nx * 2.6], [e[0] + ny * 2.6, e[1] - nx * 2.6]], -LZ, LZ, Object.assign({ nl: true }, o, { co: '#5B6C78' })); }
    }
    const floorLine = [[250, 292], [250, 296]].concat(arc(276, 296, 26, 180, 90), arc(724, 296, 26, 90, 0), [[750, 292]]);

    for (const R of [false, true]) {
      const m = R ? (p) => p : mir, s = R ? 1 : -1, X = (x) => (R ? x : 2 * CX - x);
      const inner = [500, 180];
      // shell: sheer strake, side above and below the waterline, bilge, bottom
      sweep(m([[750, 50], [750, 84]]), -LZ, LZ, { n: 12, co: '#14303F', ci: IN, sm: 'shell' }, inner);
      sweep(m([[750, 84], [750, 141]]), -LZ, LZ, { n: 9, co: '#1C3A4F', ci: IN, sm: 'shell' }, inner);
      sweep(m([[750, 141], [750, 296]]), -LZ, LZ, { n: 9, co: '#7A2E1F', ci: IN, sm: 'shell' }, inner);
      sweep(m(arc(724, 296, 26, 0, 90)), -LZ, LZ, { n: 19, co: '#7A2E1F', ci: IN, sm: 'shell' }, inner);
      sweep(m([[724, 322], [612, 322], [530, 322]]), -LZ, LZ, { n: 2, co: '#7A2E1F', ci: IN, sm: 'shell' }, inner);
      // deck between the side and the hatch coaming
      sweep(m([[640, 54], [750, 50]]), -LZ, LZ, { n: 13, co: '#8C979D', ci: IN, tag: 2 }, [700, 120]);
      // hatch coaming along the side of the hatch
      sweep(m([[640, 54], [640, 24]]), -HZ, HZ, { n: 14, co: '#5C6B75', tag: 2 });
      // topside tank and hopper tank: sloping plates (hold paint on the hold side), web frames with a hole, front cut
      sweep(m([[640, 54], [750, 128]]), -LZ, LZ, { n: 11, co: HOLDC, ci: TANKC, tag: 3 }, [735, 70]);
      sweep(m([[650, 292], [700, 256], [750, 220]]), -LZ, LZ, { n: 7, co: HOLDC, ci: TANKC, tag: 3 }, [735, 280]);
      for (const z of WEB) {
        web(m([[650, 292], [750, 220], [750, 292]]), z, { n: 7, co: '#B4C8D3', mt: PAINT }, [[X(720), 263, 10, 14]]);
        web(m([[640, 54], [750, 50], [750, 128]]), z, { n: 11, co: '#B4C8D3', mt: PAINT }, [[X(716), 78, 14, 9]]);
      }
      flat(m([[650, 292], [750, 220], [750, 292]]), LZ, { n: 7, co: '#8FB7CC', a: 0.5, tag: 3, cap: true });
      flat(m([[640, 54], [750, 50], [750, 128]]), LZ, { n: 11, co: '#8FB7CC', a: 0.5, tag: 3, cap: true });
      // side frames in the hold, with their brackets
      for (let z = -112; z <= 112; z += 16) for (const f of [[[750, 106], [722, 110], [742, 140], [750, 140]], [[742, 140], [742, 206], [750, 206], [750, 140]], [[742, 206], [722, 240], [750, 240], [750, 206]]]) flat(m(f.map(([x, y]) => [Math.min(x, 749), y])), z, { n: 10, co: '#566672', nl: true });
      for (let z = -112; z <= 112; z += 16) sweep(m([[722, 110], [742, 140], [742, 206], [722, 240]]), z - 2.6, z + 2.6, { n: 10, co: '#6B7C88', nl: true });
      // bilge keel
      sweep(m([[742.4, 314.4], [756.4, 328.4]]), -90, 90, { n: 8, co: '#3A2A24' });
      // longitudinals: deck, topside and hopper plates, side shell in the tanks, bottom, tank top
      const L = (x1, y1, x2, y2, n, side, tag, host) => longis(X(x1), y1, X(x2), y2, n, R ? side : -side, tag, host);
      L(640, 53, 750, 50, 4, 1, 2, 13);
      L(640, 54, 750, 128, 4, 1, 0, 11);
      L(650, 292, 750, 220, 4, -1, 0, 7);
      for (const y of [72, 94, 116, 238, 260, 280]) { sweep([[X(749), y], [X(742), y]], -LZ, LZ, { n: 17, co: STEEL, host: 9 }); sweep([[X(742), y - 2.6], [X(742), y + 2.6]], -LZ, LZ, { n: 17, co: '#5B6C78', host: 9, nl: true }); }
      L(508, 322, 724, 322, 9, -1, 0, 2);
      L(508, 292, 650, 292, 5, 1, 0, 6);
      // side girder in the double bottom
      sweep([[X(600), 292], [X(600), 322]], -LZ, LZ, { n: 18, co: '#AEBAC1' });
      // weld beads where the shell plates meet: round the section at the block joint, and along the ship at the seams
      const bead = (path, n, co) => tube(path, 0.7, { n, co, tag: 0 }, 6, 1);
      for (const z of [-40, 40]) { bead([[X(750.7), 86, z], [X(750.7), 140, z]], 9, '#2C4E66'); bead([[X(750.7), 142, z], [X(750.7), 296, z]], 9, '#8E4030'); bead(arc(724, 296, 26.7, 0, 90).map(([x, y]) => [X(x), y, z]), 19, '#8E4030'); bead([[X(724), 322.7, z], [X(531), 322.7, z]], 2, '#8E4030'); }
      for (const y of [200, 250]) bead([[X(750.7), y, -LZ], [X(750.7), y, LZ]], 9, '#8E4030');
      for (const x of [590, 660]) bead([[X(x), 322.7, -LZ], [X(x), 322.7, LZ]], 2, '#8E4030');
      // stays that hold the hatch coaming upright, and its top bar
      for (const z of WEB.slice(1, 5)) flat(m([[641, 28], [641, 53], [658, 52.6]]), z, { n: 14, co: '#6C7C88', tag: 2, nl: true });
      sweep(m([[637, 24], [645, 24]]), -HZ, HZ, { n: 14, co: '#7A8A94', tag: 2 });
      void s;
    }
    // keel, centre girder, tank top
    sweep([[470, 322], [470, 328], [530, 328], [530, 322]], -LZ, LZ, { n: 1, co: '#5A2416', ci: IN }, [500, 300]);
    sweep([[500, 292], [500, 322]], -LZ, LZ, { n: 4, co: '#AEBAC1' });
    sweep([[250, 292], [350, 292], [500, 292], [650, 292], [750, 292]], -LZ, LZ, { n: 6, co: '#A9B3B8', ci: TANKC, tag: 3 }, [500, 310]);
    // floors with lightening holes, and the front cut through the double bottom
    const holes = [300, 350, 440, 560, 650, 700].map((x) => [x, 307, 14, 8]);
    for (const z of WEB) web(floorLine, z, { n: 5, co: '#CFD8DC' }, holes, [250, 325, 395, 500, 605, 675, 750]);
    flat(floorLine, LZ, { n: 3, co: '#8FB7CC', a: 0.5, tag: 3, cap: true });
    // cross deck at both ends of the hatch, and the end coamings
    for (const [z0, z1] of [[HZ, LZ], [-LZ, -HZ]]) add([W(360, 54, z0), W(640, 54, z0), W(640, 54, z1), W(360, 54, z1)], { n: 13, co: '#8C979D', ci: IN, tag: 2, ref: W(500, 120, 0) });
    for (const z of [HZ, -HZ]) flat([[360, 54], [640, 54], [640, 24], [360, 24]], z, { n: 14, co: '#5C6B75', tag: 2 });
    // hatch cover: cambered top and its end plates
    const cover = quad([354, 24], [500, 4], [646, 24], 20);
    sweep(cover, -HZ - 4, HZ + 4, { n: 15, co: '#4A5A66', ci: '#3A4650', tag: 1, sm: 'cover' }, [500, 40]);
    for (const z of [HZ + 4, -HZ - 4]) flat(cover, z, { n: 15, co: '#3F4C56', tag: 1 });
    // cargo: a heap of ore on the tank top
    const heap = quad([330, 292], [440, 226], [500, 228], 12).concat(quad([500, 228], [560, 226], [670, 292], 12).slice(1));
    sweep(heap, -80, 80, { n: 16, co: '#8A6E4B', tag: 3, sm: 'heap' }, [500, 300]);
    for (const z of [80, -80]) flat(heap, z, { n: 16, co: '#7A5F3F', tag: 3 });

    // Balloons: where each part's number sits, in section units and z.
    const ANCH = { 1: [500, 328, LZ], 2: [400, 322, LZ], 3: [680, 307, LZ], 4: [500, 297, LZ], 5: [330, 307, 100], 6: [440, 290, LZ],
      7: [272, 252, LZ], 8: [250, 324, 90], 9: [751, 180, LZ], 10: [258, 175, 112], 11: [268, 102, LZ], 12: [750, 64, LZ], 13: [694, 50, LZ],
      14: [640, 36, HZ], 15: [430, 18, HZ], 16: [500, 200, 0], 17: [722, 80, LZ], 18: [600, 300, LZ], 19: [742, 309, LZ] };
    const TAG = {}; polys.forEach((q) => { if (q.tag && !q.cap) TAG[q.n0] = Math.max(TAG[q.n0] || 0, q.tag); });
    TAG[3] = 3;
    const anch = {}; for (const k in ANCH) { const [x, y, z] = ANCH[k], n = +k; anch[k] = [W(x, y, z), EX(n === 17 ? 13 : n, Math.abs(x - CX) < 30 ? 0 : Math.sign(x - CX))]; }
    return { polys, anch, tag: TAG, maxPeel: 3, home: { yaw: -0.72, pitch: 0.4 }, T: [0, 135, 0], D: 1700, fw: 660, fh: 500, sp: 0.55 };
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

  // ---------------- the bridge, in the units of the 2D plan (bridge_plan.py): x to starboard, y aft, h up (26 units ≈ 1 m)
  function bridge() {
    const W = (x, y, h) => [x - 500, h, y - 170];
    const UP = (d) => [0, d, 0], OUT = (dx, dz) => [dx, 0, dz];
    const EXB = { 7: UP(60), 22: OUT(0, -50) };
    const { polys, add } = builder((o) => EXB[o.n] || [0, 0, 0]);
    const A = (pts, o) => add(pts.map((p) => W(p[0], p[1], p[2])), Object.assign({}, o, { ref: o.ref ? W(o.ref[0], o.ref[1], o.ref[2]) : null }));
    const { rbox, turned, rod, tube, pipe, art } = shapes(A, W);
    const N = '#0B2233', CON = '#5C6B75', DARK = '#3A4650', SCR = '#16324A', WALL = '#EEEBE3', WALLO = '#DCD8CE', FLOOR = '#CFC8B6', RH = 73;
    function box(x0, x1, y0, y1, h0, h1, o, skip) {
      if (o.n ? o.r !== 0 : o.r) return rbox([x0, y0, h0], [x1, y1, h1], o.r || Math.min(1.4, Math.min(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(h1 - h0)) * 0.25), o, (skip || '').includes('-h') ? '2-' : '');
      const c = [(x0 + x1) / 2, (y0 + y1) / 2, (h0 + h1) / 2], f = {
        '-x': [[x0, y0, h0], [x0, y1, h0], [x0, y1, h1], [x0, y0, h1]], '+x': [[x1, y0, h0], [x1, y1, h0], [x1, y1, h1], [x1, y0, h1]],
        '-y': [[x0, y0, h0], [x1, y0, h0], [x1, y0, h1], [x0, y0, h1]], '+y': [[x0, y1, h0], [x1, y1, h0], [x1, y1, h1], [x0, y1, h1]],
        '-h': [[x0, y0, h0], [x1, y0, h0], [x1, y1, h0], [x0, y1, h0]], '+h': [[x0, y0, h1], [x1, y0, h1], [x1, y1, h1], [x0, y1, h1]] };
      for (const k in f) if (!(skip || '').includes(k)) A(f[k], Object.assign({ ref: c }, o));
    }
    // a flat face just off a surface: d is the side it faces ('-y' faces forward)
    function face(x0, x1, y0, y1, h0, h1, d, o) {
      const e = 0.6, p = d === '-y' ? [[x0, y0 - e, h0], [x1, y0 - e, h0], [x1, y0 - e, h1], [x0, y0 - e, h1]] : d === '+y' ? [[x0, y1 + e, h0], [x1, y1 + e, h0], [x1, y1 + e, h1], [x0, y1 + e, h1]]
        : d === '-x' ? [[x0 - e, y0, h0], [x0 - e, y1, h0], [x0 - e, y1, h1], [x0 - e, y0, h1]] : d === '+x' ? [[x1 + e, y0, h0], [x1 + e, y1, h0], [x1 + e, y1, h1], [x1 + e, y0, h1]]
        : [[x0, y0, h1 + e], [x1, y0, h1 + e], [x1, y1, h1 + e], [x0, y1, h1 + e]];
      A(p, Object.assign({ nl: true }, o));
    }
    // floor of the wheelhouse and the wings
    box(120, 880, 40, 300, -4, 0, { co: FLOOR }, '-h');
    for (const [x0, x1] of [[14, 120], [880, 986]]) box(x0, x1, 40, 124, -4, 0, { co: '#B9C3C8' }, '-h');
    // wing bulwarks
    for (const [x0, x1, sg] of [[14, 120, -1], [880, 986, 1]]) {
      const xo = sg < 0 ? x0 : x1, xi = sg < 0 ? x0 + 3 : x1 - 3;
      box(Math.min(xo, xi), Math.max(xo, xi), 40, 124, 0, 29, { co: '#8C979D' });
      box(x0, x1, 40, 43, 0, 29, { co: '#8C979D' }); box(x0, x1, 121, 124, 0, 29, { co: '#8C979D' });
    }
    // walls: front sill, sides with a door and windows aft, aft wall with the stairway; peeled away last
    const wall = { co: WALLO, ci: WALL, tag: 2 };
    box(120, 880, 36, 40, 0, 26, Object.assign({ ex: OUT(0, -50) }, wall));
    for (const [x0, x1, sg] of [[116, 120, -1], [880, 884, 1]]) {
      const o = Object.assign({ ex: OUT(sg * 50, 0) }, wall), wy = sg < 0 ? 222 : 210;
      box(x0, x1, 40, 84, 0, RH, o); box(x0, x1, 84, 112, 62, RH, o); box(x0, x1, 112, wy, 0, RH, o);
      box(x0, x1, wy, 300, 0, 30, o); box(x0, x1, wy, 300, 64, RH, o);
      A([[x0 + 2, wy, 30], [x0 + 2, 300, 30], [x0 + 2, 300, 64], [x0 + 2, wy, 64]], { n: 22, co: '#9CC3D5', a: 0.35, cap: true, tag: 2, ex: OUT(sg * 50, 0) });
    }
    { const o = Object.assign({ ex: OUT(0, 50) }, wall); box(116, 590, 300, 304, 0, RH, o); box(630, 884, 300, 304, 0, RH, o); box(590, 630, 300, 304, 62, RH, o); }
    // front windows, sloped outwards at the top, with their posts
    const fy = (h) => 40 - (h - 26) * 0.27;
    for (let x = 120; x < 880; x += 38) {
      const x1 = Math.min(880, x + 38);
      A([[x, fy(26), 26], [x1, fy(26), 26], [x1, fy(RH), RH], [x, fy(RH), RH]], { n: 22, co: '#9CC3D5', a: 0.35, cap: true, tag: 2 });
      A([[x - 2, fy(26) - 1, 26], [x + 2, fy(26) - 1, 26], [x + 2, fy(RH) - 1, RH], [x - 2, fy(RH) - 1, RH]], { n: 22, co: N, ref: [x, 60, 50], tag: 2 });
      if (x > 120) A([[x - 1.6, fy(26) + 3, 26], [x + 1.6, fy(26) + 3, 26], [x + 1.6, fy(RH) + 3, RH], [x - 1.6, fy(RH) + 3, RH]], { n: 22, co: '#8C979D', tag: 2, nl: true });
      if (x > 230 && x < 780 && x % 3 === 0) { const g = (dx, h, w) => [x + 19 + dx, fy(h) - 2.2 - (w || 0), h]; tube([g(0, 70), g(9, 44)], 0.7, { n: 22, co: N, tag: 2 }, 6, 1); tube([g(4, 32), g(12, 58)], 0.9, { n: 22, co: N, tag: 2 }, 6, 1); }
    }
    A([[120, fy(26) - 1.5, 26], [880, fy(26) - 1.5, 26], [880, fy(26) - 1.5, 29], [120, fy(26) - 1.5, 29]], { n: 22, co: N, ref: [500, 60, 27], tag: 2 });
    A([[120, fy(70) - 1.6, 70], [880, fy(70) - 1.6, 70], [880, fy(RH) - 1.6, RH], [120, fy(RH) - 1.6, RH]], { n: 22, co: N, ref: [500, 60, 71], tag: 2 });
    // the grab rail under the front windows
    pipe([[128, 41, 25], [128, 45, 25], [872, 45, 25], [872, 41, 25]], 1.1, { co: '#A9B4BA' }, 3, 8, true);
    // roof, with what stands on it: satellite antennas and the capsule of the voyage data recorder
    box(110, 890, fy(RH) - 6, 308, RH, RH + 5, { co: '#E2DED4', ci: '#C9C3B5', tag: 1, ex: UP(70) });
    for (const x of [300, 700]) { box(x - 3, x + 3, 257, 263, RH + 5, RH + 17, { n: 8, co: '#8C979D', tag: 1, ex: UP(70) }); turned([x, 260, 0], 2, [[RH + 16, 6], [RH + 17, 8], [RH + 20, 8.4], [RH + 24, 7.4], [RH + 27, 5], [RH + 28.6, 2.4], [RH + 29, 0]], { n: 8, co: '#F3F0E8', tag: 1, ex: UP(70) }); }
    box(300, 330, 120, 140, RH + 5, RH + 17, { n: 17, co: '#E07B2A', tag: 1, ex: UP(70) });

    // forward console: port workstation, centre (conning), starboard workstation; screens face aft
    const desk = (x0, x1, y0, y1) => box(x0, x1, y0, y1, 0, 28, { co: CON, r: 2.5 }, '-h');
    desk(220, 410, 62, 118); desk(420, 590, 62, 122); desk(600, 790, 62, 118);
    // the sloping keyboard shelf along each console, with its keys and trackball, and a grab rail in front of the watchkeeper
    for (const [x0, x1, y] of [[222, 408, 117], [422, 482, 121], [518, 588, 121], [602, 788, 117]]) {
      const Y0 = y, Y1 = y + 11, S = (x, d, u) => [x, Y0 + d, 27.4 - d * 0.42 + (u || 0)], O = { co: '#6E7E89', mt: PAINT };
      A([S(x0, 0), S(x1, 0), S(x1, 11), S(x0, 11)], Object.assign({ ref: [x0 + 1, Y0, 0] }, O)); A([[x0, Y1, 22.78], [x1, Y1, 22.78], [x1, Y1, 19], [x0, Y1, 19]], Object.assign({ ref: [x0, 0, 20] }, O)); A([[x0, Y1, 19], [x1, Y1, 19], [x1, Y0, 12], [x0, Y0, 12]], Object.assign({ ref: [x0, Y0, 40] }, O));
      for (const x of [x0, x1]) A([[x, Y0, 27.4], [x, Y1, 22.78], [x, Y1, 19], [x, Y0, 12]], Object.assign({ ref: [(x0 + x1) / 2, Y0, 20] }, O));
      for (let x = x0 + 10; x < x1 - 26; x += 62) { for (let i = 0; i < 6; i++) for (let k = 0; k < 2; k++) A([S(x + 3.6 * i, 3 + 3.4 * k, 0.4), S(x + 2.8 + 3.6 * i, 3 + 3.4 * k, 0.4), S(x + 2.8 + 3.6 * i, 5.6 + 3.4 * k, 0.4), S(x + 3.6 * i, 5.6 + 3.4 * k, 0.4)], { co: i === 5 ? '#F2B33D' : '#DCE3E6', nl: true }); turned([x + 28, Y0 + 6, 0], 2, [[24.6, 2.6], [26, 2.2], [26.8, 0]], { co: N }, 12); }
      if (x1 - x0 > 100) pipe([[x0 + 6, Y1 - 1, 21], [x0 + 6, Y1 + 5, 21], [x1 - 6, Y1 + 5, 21], [x1 - 6, Y1 - 1, 21]], 1.1, { co: '#A9B4BA' }, 4, 8, true);
    }
    const screen = (x0, x1, n, col, pic) => {
      rbox([x0, 64, 29], [x1, 69, 58], 1.8, { n, co: DARK }); rod([(x0 + x1) / 2, 66, 0], 2, 27, 30, 3, { n, co: DARK }, 10);
      const w = x1 - x0 - 5, h = 24, D = art((u, v, l) => [x0 + 2.5 + u, 69.2 + 0.32 * l, 31.5 + v], n); D.put([[0, 0], [w, 0], [w, h], [0, h]], col); pic(D, w, h);
    };
    // the pictures: a radar with range rings, heading line and targets; a sea chart with land, shallows and the route; text and dials
    const targets = [[9, 4], [-6, 7], [-8, -5], [5, -8]];
    const radar = (D, w, h) => { const u = h / 2 + 2, v = h / 2; for (const q of [3.6, 7.2, 10.8]) D.ring(u, v, q, 0.35, '#2E8F63'); D.line([[u, v], [u, h - 1.2]], 0.5, '#9FE8BE', 2); D.line([[u, v], [u + 8.6, v + 6.4]], 0.7, '#4FD08C', 2); D.put([[u - 10, v + 1], [u - 6, v + 3], [u - 7, v + 6.4], [u - 9, v + 5]], '#C98F26', 2);
      for (const [a, b] of targets) { D.put([[u + a - 0.7, v + b - 0.7], [u + a + 0.7, v + b - 0.7], [u + a + 0.7, v + b + 0.7], [u + a - 0.7, v + b + 0.7]], '#F2D06B', 3); D.line([[u + a, v + b], [u + a - a * 0.3, v + b + 1.8]], 0.3, '#F2D06B', 3); }
      for (let i = 0; i < 6; i++) D.line([[h + 6, h - 3 - 3.4 * i], [h + 6 + (w - h - 9) * (i % 2 ? 0.6 : 0.95), h - 3 - 3.4 * i]], 0.8, '#7FCFA6', 2); };
    const chart = (D, w, h) => { D.put([[0, h], [0, h * 0.45], [w * 0.12, h * 0.5], [w * 0.3, h * 0.78], [w * 0.42, h]], '#9CCBE3', 2); D.put([[0, h], [0, h * 0.62], [w * 0.1, h * 0.66], [w * 0.24, h * 0.86], [w * 0.3, h]], '#E3D08F', 3);
      D.put([[w, 0], [w, h * 0.5], [w * 0.88, h * 0.36], [w * 0.74, 0]], '#9CCBE3', 2); D.put([[w, 0], [w, h * 0.3], [w * 0.92, h * 0.2], [w * 0.84, 0]], '#E3D08F', 3);
      D.line([[w * 0.16, 2], [w * 0.36, h * 0.4], [w * 0.62, h * 0.55], [w * 0.8, h - 2]], 0.6, '#C2402F', 3); for (const [a, b] of [[0.36, 0.4], [0.62, 0.55]]) D.ring(w * a, h * b, 1.2, 0.4, '#C2402F'); D.put([[w * 0.45, h * 0.41], [w * 0.5, h * 0.47], [w * 0.43, h * 0.47]], N, 3); };
    const conning = (D, w, h) => { D.ring(w * 0.3, h * 0.62, 6, 0.6, '#BFD9E6'); D.line([[w * 0.3, h * 0.62], [w * 0.3 + 2.4, h * 0.62 + 4.6]], 0.7, '#F2B33D', 3); D.ring(w * 0.74, h * 0.55, 6.4, 0.6, '#BFD9E6', Math.PI, 2 * Math.PI); D.line([[w * 0.74, h * 0.55], [w * 0.74 - 2, h * 0.55 - 5]], 0.7, '#3FAF7A', 3); for (let i = 0; i < 4; i++) D.line([[3 + i * w * 0.24, 3.4], [3 + i * w * 0.24 + 6, 3.4]], 2, i === 2 ? '#F2B33D' : '#3FAF7A', 2); };
    const depth = (D, w, h) => { const p = Array.from({ length: 13 }, (_, i) => [w * i / 12, h * (0.36 + 0.12 * Math.sin(i * 0.9) + 0.05 * Math.sin(i * 2.3))]); for (let i = 1; i < 13; i++) D.put([[p[i - 1][0], 0], [p[i][0], 0], p[i], p[i - 1]], '#B0683A', 2); D.line(p, 0.7, '#F2D06B', 3); D.line([[2, h - 4], [12, h - 4]], 2.6, '#BFD9E6', 2); };
    screen(232, 292, 2, '#CFE6F0', chart); screen(300, 360, 0, '#123B2E', radar); screen(428, 476, 3, SCR, conning); screen(612, 672, 1, '#123B2E', radar); screen(680, 740, 0, '#CFE6F0', chart); screen(748, 784, 9, '#1C3A2E', depth);
    box(368, 402, 72, 108, 28, 40, { n: 18, co: DARK }); box(374, 396, 78, 86, 40, 44, { n: 18, co: N });
    face(377, 383, 96, 102, 28, 40, '+h', { n: 18, co: '#E0412A' });
    box(482, 512, 72, 110, 28, 32, { n: 5, co: DARK }); box(492, 502, 84, 94, 32, 36, { n: 5, co: '#22323D' });
    box(518, 556, 72, 112, 28, 31, { n: 6, co: DARK }); for (let i = 0; i < 7; i++) for (const x of [524, 550]) face(x - 1.6, x + 1.6, 78 + 4.4 * i, 78.8 + 4.4 * i, 28, 31, '+h', { n: 6, co: i === 3 ? '#F2B33D' : '#DCE3E6' });
    for (const [x, y] of [[528, 86], [544, 96]]) { tube([[x + 2, y - 2, 30], [x + 2, y, 38], [x + 2, y + 2, 45]], 1.5, { n: 6, co: '#A9B4BA' }, 10, 2); rbox([x - 3.5, y - 1, 44], [x + 7.5, y + 5, 49.6], 2.4, { n: 6, co: '#E07B2A' }, '', 2); }
    box(562, 586, 70, 76, 28, 56, { n: 13, co: DARK });
    for (const [h, c] of [[50, '#E0412A'], [42, '#F2B33D'], [34, '#3FAF7A']]) face(568, 580, 70, 76, h - 3, h + 3, '+y', { n: 13, co: c });
    // steering stand with its wheel, facing aft
    rbox([484, 133, 0], [516, 148, 34], 3.5, { n: 4, co: CON }, '2-', 2); turned([500, 141, 0], 2, [[33.6, 6], [35.4, 6], [36, 5], [36.1, 0]], { n: 4, co: '#EEF3F5' }, 24);
    { const m = 32, R = 11, q = 1.3, P = (i, j) => { const u = i / m * 2 * Math.PI, v = j / 10 * 2 * Math.PI, k = R + q * Math.cos(v); return [500 + k * Math.cos(u), 151 + q * Math.sin(v), 40 + k * Math.sin(u)]; };
      for (let i = 0; i < m; i++) for (let j = 0; j < 10; j++) { const u = (i + 0.5) / m * 2 * Math.PI; A([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], { n: 4, co: N, nl: true, sm: 'wheel', ref: [500 + R * Math.cos(u), 151, 40 + R * Math.sin(u)] }); }
      box(499, 501, 150, 152, 30, 50, { n: 4, co: N }); box(490, 510, 150, 152, 39, 41, { n: 4, co: N }); rod([500, 0, 40], 1, 147, 153, 3, { n: 4, co: '#A9B4BA' }, 16); }
    // chairs
    for (const cx of [315, 695]) { rod([cx, 150, 0], 2, 0, 14, 4, { co: '#5C6B75', mt: METAL }, 16); rod([cx, 150, 0], 2, 0, 2, 12, { co: '#3A4650' }, 20); for (const [y0, y1, h0, h1] of [[137, 165, 14, 21], [160, 167, 22, 50]]) rbox([cx - 14, y0, h0], [cx + 14, y1, h1], 3.4, { co: '#33505F' }, '', 3); rbox([cx - 8, 160.5, 51], [cx + 8, 166, 59], 2.4, { co: '#33505F' }); pipe([[cx - 9, 146, 9], [cx - 9, 134, 5], [cx + 9, 134, 5], [cx + 9, 146, 9]], 1, { co: '#A9B4BA' }, 3, 8, true); for (const d of [-15, 15]) rbox([cx + d - 2, 142, 27], [cx + d + 2, 163, 30], 1.4, { co: '#3A4650' }, '', 2); }
    // magnetic compass on the roof, with the tube that shows it to the helmsman below
    rod([500, 210, 0], 2, RH + 5, RH + 26, 9, { n: 7, co: '#D8CFB8' }); turned([500, 210, 0], 2, [[RH + 26, 11], [RH + 29, 11.4], [RH + 32, 10], [RH + 35, 7], [RH + 36.6, 3.4], [RH + 37, 0]], { n: 7, co: '#B08D57' });
    rod([500, 210, 0], 2, 46, RH + 5, 3, { n: 7, co: '#8C979D', mt: METAL }, 16); rod([500, 210, 0], 2, 40, 46, 7, { n: 7, co: '#5C6B75' }, 20);

    // port wall: navigation lights and signals, watch alarm, voyage data recorder
    box(128, 196, 70, 120, 0, 28, { n: 21, co: CON }); box(122, 132, 72, 118, 28, 60, { n: 21, co: DARK });
    for (const [y, h, c] of [[80, 50, '#E0412A'], [92, 50, '#3FAF7A'], [104, 50, '#FFFFFF'], [80, 40, '#F2B33D'], [92, 40, '#FFFFFF']]) face(122, 132, y - 3, y + 3, h - 3, h + 3, '+x', { n: 21, co: c });
    box(120, 128, 140, 166, 40, 60, { n: 16, co: DARK }); face(120, 128, 147, 159, 44, 56, '+x', { n: 16, co: '#F2B33D' });
    box(124, 170, 182, 212, 0, 50, { n: 17, co: '#E07B2A' }); face(124, 170, 182, 212, 38, 42, '+x', { n: 17, co: '#22323D' });
    // starboard wall: AIS and the machinery alarm cabinet
    box(822, 872, 70, 112, 0, 28, { co: CON }, '-h'); box(858, 872, 74, 108, 28, 56, { n: 10, co: DARK }); { const D = art((u, v, l) => [857.4 - 0.32 * l, 78 + u, 31 + v], 10); D.put([[0, 0], [26, 0], [26, 22], [0, 22]], '#123B2E'); for (let i = 0; i < 5; i++) D.line([[2, 19 - 4 * i], [i % 2 ? 17 : 23, 19 - 4 * i]], 1.2, '#7FCFA6', 2); }
    box(840, 876, 128, 200, 0, 66, { n: 14, co: DARK });
    for (let i = 0; i < 20; i++) face(840, 876, 134 + 14 * (i % 4) + 2, 134 + 14 * (i % 4) + 10, 56 - 8 * Math.floor(i / 4) - 3, 56 - 8 * Math.floor(i / 4) + 2, '-x', { n: 14, co: i === 3 || i === 9 ? '#E0412A' : '#3FAF7A' });
    // aft: fire and safety panel, phones, chart table with the satellite receivers, GMDSS station
    box(140, 290, 290, 298, 18, 66, { n: 15, co: DARK }); face(146, 284, 290, 298, 24, 60, '-y', { n: 15, co: '#DCE3E6' });
    for (const [x, h, c] of [[180, 44, '#E0412A'], [222, 40, '#3FAF7A'], [254, 48, '#3FAF7A']]) A([[x - 3, 289, h - 3], [x + 3, 289, h - 3], [x + 3, 289, h + 3], [x - 3, 289, h + 3]], { n: 15, co: c, nl: true, ref: [x, 300, h] });
    box(300, 356, 292, 298, 28, 62, { n: 20, co: DARK }); for (const x of [308, 334]) { rbox([x, 287, 36], [x + 14, 292, 57], 1.6, { n: 20, co: N }); tube([[x + 3, 285, 38], [x + 3, 283.6, 42], [x + 3, 283.6, 51], [x + 3, 285, 55]], 2, { n: 20, co: '#33505F' }, 10, 3); for (let i = 0; i < 6; i++) A([[x + 7 + 3 * (i % 2), 286.6, 50 - 4 * (i >> 1)], [x + 9 + 3 * (i % 2), 286.6, 50 - 4 * (i >> 1)], [x + 9 + 3 * (i % 2), 286.6, 52.4 - 4 * (i >> 1)], [x + 7 + 3 * (i % 2), 286.6, 52.4 - 4 * (i >> 1)]], { n: 20, co: '#DCE3E6', nl: true }); }
    box(380, 560, 236, 296, 0, 26, { n: 11, co: '#C8B48A' }); { const D = art((u, v, l) => [430 + u, 242 + v, 26.3 + 0.32 * l], 11); D.put([[0, 0], [120, 0], [120, 48], [0, 48]], '#EEF3F5'); D.put([[2, 2], [44, 2], [36, 12], [22, 16], [12, 28], [2, 30]], '#E3D08F', 2); D.put([[118, 46], [118, 24], [104, 30], [92, 40], [90, 46]], '#E3D08F', 2);
      D.line([[8, 42], [34, 32], [66, 26], [98, 8]], 0.7, '#C2402F', 2); for (const [u, v] of [[34, 32], [66, 26]]) D.ring(u, v, 2, 0.5, '#C2402F'); D.ring(80, 38, 6, 0.5, '#6B8FA6'); D.line([[80, 31], [80, 45]], 0.4, '#6B8FA6', 2);
      rbox([478, 268, 26.6], [520, 272, 27.8], 0.5, { n: 11, co: '#B08D57' }); for (const y of [246, 262, 278]) { box(560, 561, y - 6, y + 8, 5, 22, { n: 11, co: '#B59E72' }); rod([0, y + 1, 14], 0, 560, 562.6, 1.6, { n: 11, co: '#A9B4BA' }, 10); } }
    for (const y of [244, 266]) { box(386, 420, y, y + 18, 26, 30, { n: 8, co: DARK }); box(386, 420, y + 12, y + 18, 30, 44, { n: 8, co: DARK }); const D = art((u, v, l) => [389 + u, y + 11.8 - 0.32 * l, 32 + v], 8); D.put([[0, 0], [28, 0], [28, 10], [0, 10]], SCR); D.line([[2, 7], [24, 7]], 1.6, '#9FE8BE', 2); D.line([[2, 3.4], [18, 3.4]], 1.6, '#9FE8BE', 2); }
    box(640, 800, 236, 296, 0, 26, { n: 19, co: DARK });
    for (const x of [648, 688, 728]) { box(x, x + 34, 280, 296, 26, 58, { n: 19, co: CON }); const D = art((u, v, l) => [x + 3 + u, 279.8 - 0.32 * l, 30 + v], 19); D.put([[0, 0], [28, 0], [28, 24], [0, 24]], SCR); for (let i = 0; i < 5; i++) D.line([[2, 20 - 3.6 * i], [i % 2 ? 16 : 25, 20 - 3.6 * i]], 1.1, i ? '#BFD9E6' : '#F2B33D', 2); }
    box(768, 792, 268, 292, 26, 40, { n: 19, co: '#EEF3F5' });
    // wing consoles
    for (const x0 of [26, 914]) { // the top slopes down towards the officer, who looks along the ship's side
      const dn = (y) => (y - 56) * 0.2, top = (x, y, u) => [x, y, 34 - dn(y) + (u || 0)]; rbox([x0, 56, 0], [x0 + 60, 96, 34], 3, { n: 12, co: CON }, '2-', 1, (p) => (p[2] > 20 ? [p[0], p[1], p[2] - dn(p[1])] : p));
      for (const dx of [16, 34]) { tube([top(x0 + dx + 2, 72, -1), top(x0 + dx + 2, 73, 6), top(x0 + dx + 2, 75, 11)], 1.4, { n: 12, co: '#A9B4BA' }, 10, 2); rbox([x0 + dx - 2.5, 72.5, 39.5], [x0 + dx + 6.5, 77.5, 44.5], 2.2, { n: 12, co: '#E07B2A' }, '', 2); }
      A([top(x0 + 8, 82, 0.5), top(x0 + 30, 82, 0.5), top(x0 + 30, 93, 0.5), top(x0 + 8, 93, 0.5)], { n: 12, co: SCR, nl: true }); for (let i = 0; i < 5; i++) A([top(x0 + 36 + 4 * i, 85, 0.5), top(x0 + 38.6 + 4 * i, 85, 0.5), top(x0 + 38.6 + 4 * i, 88, 0.5), top(x0 + 36 + 4 * i, 88, 0.5)], { n: 12, co: i % 2 ? '#3FAF7A' : '#F2B33D', nl: true }); }

    const ANCH = { 1: [642, 67, 60], 2: [262, 67, 60], 3: [452, 67, 60], 4: [500, 150, 54], 5: [497, 91, 36], 6: [537, 92, 50], 7: [500, 210, RH + 34],
      8: [403, 262, 46], 9: [766, 67, 60], 10: [865, 91, 58], 11: [490, 266, 27], 12: [56, 76, 44], 13: [574, 73, 58], 14: [858, 164, 68], 15: [215, 289, 64],
      16: [121, 153, 62], 17: [147, 197, 52], 18: [385, 90, 46], 19: [705, 288, 60], 20: [328, 291, 64], 21: [127, 95, 62], 22: [840, fy(50), 50] };
    const anch = {}; for (const k in ANCH) anch[k] = [W(...ANCH[k]), EXB[k] || [0, 0, 0]];
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    return { polys, anch, tag: TAG, maxPeel: 2, home: { yaw: 2.65, pitch: 0.4 }, T: [0, 30, 0], D: 2600, fw: 1020, fh: 560, sp: 0.15,
      narrow: { yaw: 2.05, pitch: 0.7, fw: 720, fh: 760 } };
  }

  // ---------------- the engine room, in the units of its 2D plan (engine_room.py); open at the top, so nothing hides the machines
  function engineroom() {
    const W = (x, y, h) => [x - 500, h, y - 170];
    const UP = (d) => [0, d, 0], OUT = (dx, dz) => [dx, 0, dz];
    const EXE = { 2: UP(45), 20: UP(80), 6: OUT(-40, 0) };
    const { polys, add } = builder((o, c) => EXE[o.n] || (!o.n ? [0, 0, 0] : c[2] < -60 ? [0, 0, -45] : c[2] > 60 ? [0, 0, 45] : [0, 0, 0]));
    const A = (pts, o) => add(pts.map((p) => W(p[0], p[1], p[2])), Object.assign({}, o, { ref: o.ref ? W(o.ref[0], o.ref[1], o.ref[2]) : null }));
    const { rbox, rod: rod0, turned, tube, pipe, art } = shapes(A, W);
    // thin rods and flat rings need no bevel, thin bars no round edges: they are too small to show them
    const rod = (c, k, a0, a1, r, o, sg) => (r <= 3.3 || a1 - a0 < r * 0.62 ? turned(c, k, [[a0, r], [a1, r]], o, Math.min(sg || 24, r < 2 ? 8 : 24)) : rod0(c, k, a0, a1, r, o, Math.min(sg || 28, r < 7 ? 18 : 28)));
    const N = '#0B2233', MACH = '#5C6B75', DARK = '#3A4650', STEEL = '#8C979D', PUMP = '#4A7A8C', GEN = '#6C7A84', TANK = '#C9D9E2', HH = 92;
    function box(x0, x1, y0, y1, h0, h1, o, skip) {
      const thin = Math.min(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(h1 - h0)) < 5; if (thin && o.r !== 0) o = Object.assign({ nl: true }, o);
      if (!thin && (o.n ? o.r !== 0 : o.r)) return rbox([x0, y0, h0], [x1, y1, h1], o.r || Math.min(1.4, Math.min(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(h1 - h0)) * 0.25), o, (skip || '').includes('-h') ? '2-' : '');
      const c = [(x0 + x1) / 2, (y0 + y1) / 2, (h0 + h1) / 2], f = {
        '-x': [[x0, y0, h0], [x0, y1, h0], [x0, y1, h1], [x0, y0, h1]], '+x': [[x1, y0, h0], [x1, y1, h0], [x1, y1, h1], [x1, y0, h1]],
        '-y': [[x0, y0, h0], [x1, y0, h0], [x1, y0, h1], [x0, y0, h1]], '+y': [[x0, y1, h0], [x1, y1, h0], [x1, y1, h1], [x0, y1, h1]],
        '-h': [[x0, y0, h0], [x1, y0, h0], [x1, y1, h0], [x0, y1, h0]], '+h': [[x0, y0, h1], [x1, y0, h1], [x1, y1, h1], [x0, y1, h1]] };
      for (const k in f) if (!(skip || '').includes(k)) A(f[k], Object.assign({ ref: c }, o));
    }
    function face(x0, x1, y0, y1, h0, h1, d, o) {
      const e = 0.6, p = d === '-y' ? [[x0, y0 - e, h0], [x1, y0 - e, h0], [x1, y0 - e, h1], [x0, y0 - e, h1]] : d === '+y' ? [[x0, y1 + e, h0], [x1, y1 + e, h0], [x1, y1 + e, h1], [x0, y1 + e, h1]]
        : d === '-x' ? [[x0 - e, y0, h0], [x0 - e, y1, h0], [x0 - e, y1, h1], [x0 - e, y0, h1]] : d === '+x' ? [[x1 + e, y0, h0], [x1 + e, y1, h0], [x1 + e, y1, h1], [x1 + e, y0, h1]]
        : [[x0, y0, h1 + e], [x1, y0, h1 + e], [x1, y1, h1 + e], [x0, y1, h1 + e]];
      A(p, Object.assign({ nl: true }, o));
    }
    // a standing cylinder, and one lying along the ship
    const cyl = (cx, cy, r, h0, h1, o) => rod([cx, cy, 0], 2, h0, h1, r, o, r > 12 ? 40 : 24), hcyl = (x0, x1, cy, ch, r, o) => rod([0, cy, ch], 0, x0, x1, r, o, 28);
    // half breadth of the hull in the plan: full from x 320 forward, narrowing aft to the stern
    const hb = (x) => {
      if (x >= 320) return 140;
      let lo = 0, hi = 1; for (let k = 0; k < 40; k++) { const t = (lo + hi) / 2; if ((1 - t) * (1 - t) * 20 + 2 * (1 - t) * t * 150 + t * t * 320 < x) lo = t; else hi = t; }
      const t = lo; return (1 - t) * (1 - t) * 75 + 2 * (1 - t) * t * 135 + t * t * 140;
    };
    const XS = []; for (let x = 20; x < 320; x += 10) XS.push(x); XS.push(320, 640, 960);
    // ship's sides: red below the waterline outside, light inside; the starboard side is cut away by the peel
    for (const sg of [-1, 1]) {
      const o = sg < 0 ? { ex: OUT(0, -90) } : { tag: 1, ex: OUT(0, 90) };
      for (let i = 0; i < XS.length - 1; i++) {
        const a = XS[i], b = XS[i + 1], ya = 170 + sg * hb(a), yb = 170 + sg * hb(b), m = (a + b) / 2;
        A([[a, ya, 0], [b, yb, 0], [b, yb, 50], [a, ya, 50]], Object.assign({ co: '#8E3B2E', ci: '#C3CBD0', ref: [m, 170, 35], sm: 'side' }, o));
        A([[a, ya, 50], [b, yb, 50], [b, yb, HH], [a, ya, HH]], Object.assign({ co: '#1F3A4D', ci: '#C3CBD0', ref: [m, 170, 95], sm: 'side' }, o));
        // the deck edge, cut short so the room stays open from above
        const ia = 170 + sg * (hb(a) - 10), ib = 170 + sg * (hb(b) - 10);
        A([[a, ya, HH], [b, yb, HH], [b, ib, HH], [a, ia, HH]], Object.assign({ co: '#9AA5AB', ref: [m, 170, 0] }, o));
      }
    }
    { const t = 170 - hb(20), b = 170 + hb(20); A([[20, t, 0], [20, b, 0], [20, b, HH], [20, t, HH]], { co: '#1F3A4D', ci: '#C3CBD0', ref: [60, 170, 60], ex: OUT(-60, 0) }); }
    A([[960, 30, 0], [960, 310, 0], [960, 310, HH], [960, 30, HH]], { co: '#C3CBD0', ref: [900, 170, 60], ex: OUT(50, 0) });
    // floor plates, and the steering flat above the stern tube with its bulkhead
    { const f = []; for (const x of XS.filter((x) => x >= 130)) f.push([x, 170 - hb(x), 0]); for (const x of XS.filter((x) => x >= 130).reverse()) f.push([x, 170 + hb(x), 0]);
      A(f, { co: '#CFC8B6', ref: [500, 170, 50] });
      const g = []; for (const x of XS.filter((x) => x <= 130)) g.push([x, 170 - hb(x), 50]); for (const x of XS.filter((x) => x <= 130).reverse()) g.push([x, 170 + hb(x), 50]);
      A(g, { co: '#B9C3C8', ref: [80, 170, 100], ex: OUT(-40, 0) });
      A([[130, 170 - hb(130), 0], [130, 170 + hb(130), 0], [130, 170 + hb(130), 50], [130, 170 - hb(130), 50]], { co: '#B9C3C8', ref: [200, 170, 25] }); }
    for (let x = 160; x < 960; x += 40) face(x - 0.5, x + 0.5, 170 - hb(x) + 2, 170 + hb(x) - 2, 0, 0, 'top', { co: '#B8B09C' });

    // the frames of the ship's sides, seen from inside
    for (const sg of [-1, 1]) for (let x = 180; x < 960; x += 40) { const y = 170 + sg * (hb(x) - 0.5), e = 170 + sg * (hb(x) - 6); A([[x, y, 0], [x, e, 0], [x, e, HH - 1], [x, y, HH - 1]], Object.assign({ co: '#A9B3B8', nl: true }, sg < 0 ? { ex: OUT(0, -90) } : { tag: 1, ex: OUT(0, 90) })); }
    // small fittings: a dome-ended vessel, a valve with its handwheel, a pressure gauge, a handrail; and the colours of the pipes
    const SEA = '#3E8E6B', FRESH = '#4F8FBF', FUEL = '#8A5A34', STEAM = '#B7BEC2', YEL = '#F2B33D';
    const vessel = (cx, cy, rr, h, o, sg) => turned([cx, cy, 0], 2, [[0, rr * 0.8], [rr * 0.12, rr], [h - rr * 0.6, rr], [h - rr * 0.3, rr * 0.86], [h - rr * 0.1, rr * 0.5], [h, 0]], o, sg || 26);
    const valve = (x, y, h, n, co) => { rod([x, y, 0], 2, h - 2, h + 5, 2.4, { n, co: co || STEEL }, 10); rod([x, y, 0], 2, h + 5, h + 9, 0.7, { n, co: STEEL }, 6); turned([x, y, 0], 2, [[h + 8, 3.2], [h + 8.8, 3.9], [h + 9.6, 3.2]], { n, co: '#C2402F' }, 10); };
    const rail = (P, h, k) => { const at = (d) => P.map((p) => [p[0], p[1], p[2] + d]); for (const d of [h / 2, h]) for (let i = 1; i < P.length; i++) tube([at(d)[i - 1], at(d)[i]], 0.8, { co: YEL }, 6, 1);
      for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], m = Math.max(1, Math.round(Math.hypot(...sub(a, b)) / (k || 28))); for (let j = i > 1 ? 1 : 0; j <= m; j++) { const q = a.map((v, c) => v + (b[c] - v) * j / m); tube([q, [q[0], q[1], q[2] + h]], 0.8, { co: YEL }, 6, 1); } } };

    // 1 main engine: bedplate, frame with its crankcase doors, cylinder block, six cylinder covers held by studs, each with its exhaust valve; the exhaust receiver along the port side
    box(420, 700, 132, 208, 0, 24, { n: 1, co: DARK, r: 2.5 }, '-h');
    box(424, 696, 138, 202, 24, 70, { n: 1, co: MACH, r: 3 }, '-h');
    for (let i = 0; i < 6; i++) for (const y of [135.6, 199.6]) { const x = 430 + 44 * i; rbox([x, y, 31], [x + 34, y + 4.8, 61], 3.5, { n: 1, co: '#6F7F8A' }, y < 170 ? '1+' : '1-'); rod([x + 17, 0, 46], 1, y < 170 ? y - 1.4 : y + 4, y < 170 ? y + 1 : y + 6.2, 5, { n: 1, co: DARK }, 18); }
    box(428, 692, 140, 200, 70, 96, { n: 1, co: '#7A8A94', r: 3.5 }, '-h');
    for (let i = 0; i < 6; i++) {
      const x = 452 + 44 * i; turned([x, 170, 0], 2, [[96, 18], [99, 18], [100, 16.6], [103.5, 15], [105.5, 8]], { n: 1, co: '#A9B4BA' }, 28);
      for (let j = 0; j < 8; j++) { const a = (j + 0.5) / 8 * 2 * Math.PI; rod([x + 16.6 * Math.cos(a), 170 + 16.6 * Math.sin(a), 0], 2, 98, 103, 1.3, { n: 1, co: DARK }, 6); }
      turned([x, 170, 0], 2, [[105, 7], [106, 7.4], [111, 7.4], [112, 5], [118, 5], [119.4, 3.4], [120, 0]], { n: 1, co: DARK }, 14);
      tube([[x, 164, 109], [x, 152, 110], [x, 138, 109], [x, 127, 104], [x, 124, 97]], 3.6, { n: 1, co: '#B4C8D3' }, 10, 2); rod([x, 0, 110], 1, 151, 153, 5.4, { n: 1, co: STEEL }, 16);
      tube([[x + 9, 173, 107], [x + 11, 186, 108], [x + 11, 196, 103], [x + 11, 201, 92], [x + 11, 204, 84]], 1.1, { n: 1, co: '#B08D57' }, 6, 2); rbox([x + 5, 200, 76], [x + 17, 209, 86], 2, { n: 1, co: '#4A5A66' });
    }
    turned([0, 124, 96], 0, [[432, 0], [433, 5], [436, 8.2], [440, 9.4], [680, 9.4], [684, 8.2], [687, 5], [688, 0]], { n: 1, co: '#B4C8D3' }, 26);
    for (const x of [474, 518, 562, 606, 650]) rod([0, 124, 96], 0, x - 1.5, x + 1.5, 10.8, { n: 1, co: '#94A6B0' }, 28);
    // the gallery along the engine, with a grating, handrails and a stair down to the floor plates
    box(424, 696, 203, 219, 67, 69, { co: '#6B767D', r: 0.6 }); for (let x = 430; x < 694; x += 6) face(x, x + 1.4, 204, 218, 67, 69, '+h', { co: '#3A4650' });
    rail([[425, 218, 69], [695, 218, 69], [695, 204, 69]], 18, 34);
    for (const x of [470, 560, 650]) tube([[x, 216, 67], [x, 203, 50]], 1.2, { co: STEEL }, 6, 1);
    for (let i = 0; i < 9; i++) { const x = 420 - 6 * i, h = 61 - 7.2 * i; box(x - 6, x + 1, 205, 217, h, h + 1.4, { co: '#6B767D', r: 0.4 }); }
    for (const y of [204, 218]) { A([[424, y, 69], [424, y, 64], [366, y, 0], [370, y, 0]], { co: YEL, nl: true }); for (const d of [9, 18]) tube([[425, y, 69 + d], [370, y, 2 + d]], 0.8, { co: YEL }, 6, 1); tube([[370, y, 0], [370, y, 20]], 0.8, { co: YEL }, 6, 1); }

    // 2 turbocharger: turbine and compressor casings, the air filter, and the exhaust uptake to the funnel
    turned([0, 109, 96], 0, [[556, 9], [558, 13], [566, 13], [567, 9], [570, 12], [574, 16], [582, 17], [588, 13], [591, 9.5], [597, 9.5], [600, 14], [606, 17.5], [614, 17.5], [619, 14], [622, 9], [623, 0]], { n: 2, co: '#E07B2A', lim: 0.6 }, 28);
    for (let i = 0; i < 4; i++) rod([0, 109, 96], 0, 557.5 + i * 2.2, 558.6 + i * 2.2, 13.8, { n: 2, co: DARK }, 24);
    box(566, 614, 100, 118, 68, 82, { n: 2, co: DARK, r: 2.5 }); pipe([[606, 109, 110], [606, 109, 128], [590, 109, 138], [590, 109, 154]], 7.5, { n: 2, co: '#8C979D' }, 9, 20);
    tube([[610, 122, 96], [610, 128, 90], [606, 134, 84], [600, 142, 80]], 6, { n: 2, co: '#C98A54' }, 14, 3);
    // 3 thrust block, 4 shaft with its couplings and bearings, 5 stern tube with its seal
    box(382, 418, 150, 190, 0, 30, { n: 3, co: DARK, r: 2.5 }, '-h'); turned([0, 170, 30], 0, [[382, 14], [384, 17], [416, 17], [418, 14]], { n: 3, co: '#4A5863' }, 28);
    for (const x of [388, 412]) for (const y of [152, 188]) rod([x, y, 0], 2, 29, 33, 2, { n: 3, co: STEEL }, 8);
    hcyl(160, 382, 170, 30, 7, { n: 4, co: '#A9B4BA' });
    for (const x of [262, 374]) for (const d of [0, 3.6]) rod([0, 170, 30], 0, x + d, x + d + 3.2, 12, { n: 4, co: '#94A6B0' }, 26);
    for (const x of [210, 300]) { box(x, x + 18, 154, 186, 0, 24, { n: 4, co: MACH, r: 2 }, '-h'); turned([0, 170, 30], 0, [[x, 11], [x + 1.5, 13], [x + 16.5, 13], [x + 18, 11]], { n: 4, co: MACH }, 26); vessel(x + 9, 170, 2.2, 47, { n: 4, co: YEL }, 10); }
    hcyl(20, 160, 170, 30, 11, { n: 5, co: '#7A8A94' }); turned([0, 170, 30], 0, [[131, 20], [134, 20], [135, 17], [146, 17], [147, 19], [152, 19], [153, 15], [158, 14]], { n: 5, co: DARK }, 26);
    for (let j = 0; j < 8; j++) { const a = j / 8 * 2 * Math.PI; rod([0, 170 + 17.4 * Math.cos(a), 30 + 17.4 * Math.sin(a)], 0, 151, 154.5, 1.3, { n: 5, co: STEEL }, 6); }
    // 6 steering gear on its flat: rudder stock, tiller, two pairs of rams and the pump unit
    turned([62, 170, 0], 2, [[50, 16], [53, 16], [54, 11], [70, 11], [84, 9], [86, 7]], { n: 6, co: '#7A2E1F' }, 26);
    rbox([44, 164, 60], [80, 176, 70], 3, { n: 6, co: N });
    for (const x of [48, 76]) { rod([x, 0, 65], 1, 150, 190, 3, { n: 6, co: '#A9B4BA' }, 16); for (const [a, b] of [[124, 152], [188, 216]]) { rod([x, 0, 65], 1, a, b, 6.5, { n: 6, co: MACH }, 24); box(x - 6, x + 6, a + 8, b - 8, 50, 60, { n: 6, co: DARK }); } }
    box(96, 122, 138, 166, 50, 66, { n: 6, co: PUMP, r: 2 }); for (const y of [145, 158]) turned([109, y, 0], 2, [[66, 5], [67, 5.6], [77, 5.6], [79, 4], [79.4, 0]], { n: 6, co: '#33505F' }, 18);
    pipe([[97, 144, 58], [88, 144, 58], [88, 130, 58], [82, 130, 65]], 1.3, { n: 6, co: YEL }, 4, 7, true); pipe([[97, 162, 56], [90, 162, 56], [90, 210, 56], [82, 210, 65]], 1.3, { n: 6, co: YEL }, 4, 7, true); vessel(107, 188, 7, 74, { n: 6, co: PUMP }, 20);
    // 7 generators: an engine with its cylinder heads and an alternator on one bed, three times
    for (const a of [714, 784, 854]) {
      box(a, a + 62, 240, 280, 0, 5, { n: 7, co: DARK, r: 1.2 }, '-h'); box(a + 1, a + 40, 245, 275, 5, 30, { n: 7, co: GEN, r: 3 }, '-h');
      for (let i = 0; i < 4; i++) { rbox([a + 3 + 9 * i, 250, 29], [a + 10.4 + 9 * i, 270, 38], 2, { n: 7, co: MACH }, '2-'); tube([[a + 6.7 + 9 * i, 251, 34], [a + 6.7 + 9 * i, 246, 36], [a + 6.7 + 9 * i, 243, 40]], 1.4, { n: 7, co: '#B4C8D3' }, 7, 2); }
      rod([0, 243, 42], 0, a + 2, a + 40, 3.2, { n: 7, co: '#B4C8D3' }, 16); rod([0, 260, 19], 0, a + 39, a + 43, 12, { n: 7, co: DARK }, 24);
      turned([0, 260, 20], 0, [[a + 42, 13], [a + 43.5, 15.5], [a + 57, 15.5], [a + 58, 13], [a + 62, 11], [a + 63, 7]], { n: 7, co: '#33505F' }, 28); rbox([a + 45, 253, 34], [a + 56, 267, 41], 1.6, { n: 7, co: '#4A6472' }, '2-');
    }
    // 8 engine control room, open at the top, with its window on the engine; 9 main switchboard
    const ecr = { n: 8, co: '#E8E4DA', ci: '#F3F0E8', r: 0 };
    box(720, 940, 34, 37, 0, 50, ecr); box(720, 723, 37, 117, 0, 50, ecr); box(937, 940, 37, 117, 0, 50, ecr);
    box(720, 940, 117, 120, 0, 20, ecr); box(720, 940, 117, 120, 44, 50, ecr); box(720, 760, 117, 120, 20, 44, ecr); box(900, 940, 117, 120, 20, 44, ecr);
    A([[760, 118.5, 20], [900, 118.5, 20], [900, 118.5, 44], [760, 118.5, 44]], { n: 8, co: '#9CC3D5', a: 0.35, cap: true });
    for (const x of [795, 830, 865]) box(x - 1, x + 1, 117.4, 119.6, 20, 44, { n: 8, co: N, r: 0.4 });
    rbox([772, 58, 0], [858, 84, 24], 2.5, { n: 8, co: MACH }, '2-', 1, (p) => (p[2] > 14 ? [p[0], p[1], p[2] - (p[1] - 58) * 0.2] : p));
    [776, 804, 832].forEach((x0, i) => { rbox([x0, 60, 25], [x0 + 24, 64, 43], 1.4, { n: 8, co: DARK }); rod([x0 + 12, 62, 0], 2, 21, 26, 1.6, { n: 8, co: DARK }, 8);
      const { put, line } = art((u, v, l) => [x0 + 1.6 + u, 64.1 + 0.3 * l, 26.6 + v], 8); put([[0, 0], [20.8, 0], [20.8, 14.8], [0, 14.8]], '#16324A', 1);
      if (i === 1) for (let k = 0; k < 6; k++) put([[2 + 3 * k, 2], [4 + 3 * k, 2], [4 + 3 * k, 7 + 3 * Math.sin(k * 2)], [2 + 3 * k, 7 + 3 * Math.sin(k * 2)]], '#3FAF7A', 2); else { line(Array.from({ length: 9 }, (_, k) => [1.5 + 2.2 * k, 8 + 3 * Math.sin(k * 1.3 + i)]), 0.5, '#F2B33D', 2); line([[1.5, 3], [19, 3]], 0.4, '#7FA8BC', 2); } });
    for (const x of [796, 832]) { rod([x, 102, 0], 2, 0, 11, 2, { n: 8, co: STEEL }, 10); rod([x, 102, 0], 2, 0, 1.4, 7, { n: 8, co: DARK }, 16); rbox([x - 8, 95, 11], [x + 8, 109, 15], 2, { n: 8, co: '#33505F' }); rbox([x - 8, 107, 16], [x + 8, 110.5, 32], 2, { n: 8, co: '#33505F' }); }
    box(920, 936, 46, 112, 0, 44, { n: 9, co: GEN }, '-h');
    for (let i = 0; i < 5; i++) { const y = 48 + 12.8 * i; rbox([918.6, y, 4], [921, y + 11.6, 41], 0.8, { n: 9, co: '#7D8B95' }, '0+'); const { put, ring } = art((u, v, l) => [918.5 - 0.3 * l, y + u, v], 9); for (const u of [3.2, 8.4]) { put([[u - 2, 31], [u + 2, 31], [u + 2, 36], [u - 2, 36]], '#EEF3F5', 1); ring(u, 32, 1.6, 0.4, N, 0.5, 2.6); } put([[2, 24], [4, 24], [4, 26], [2, 26]], i === 2 ? '#E0412A' : '#3FAF7A', 1); put([[7, 24], [9, 24], [9, 26], [7, 26]], '#F2B33D', 1); rbox([916.8, y + 9, 14], [918.6, y + 10.2, 21], 0.4, { n: 9, co: N }); }
    // 10 auxiliary boiler with its burner, steam pipe and flue; 11 purifiers; 12 settling and service tanks; 19 workshop
    turned([265, 80, 0], 2, [[0, 25], [5, 25], [6, 28], [78, 28], [86, 25.5], [92, 19], [95, 12], [95.5, 9]], { n: 10, co: '#B8432C' }, 34); for (const h of [24, 50, 76]) rod([265, 80, 0], 2, h - 1, h + 1, 28.8, { n: 10, co: '#8E3423' }, 34);
    cyl(265, 80, 9, 95, 140, { n: 10, co: '#8C979D' }); rod([265, 80, 0], 2, 138, 141, 11, { n: 10, co: STEEL }, 24);
    turned([265, 0, 22], 1, [[104, 11], [110, 11], [111, 8], [120, 8], [122, 5]], { n: 10, co: DARK }, 24); rbox([252, 109, 10], [262, 121, 20], 1.5, { n: 10, co: PUMP });
    pipe([[282, 80, 86], [298, 80, 98], [298, 56, 98], [298, 56, 40]], 2.4, { n: 10, co: STEAM }, 6, 12); valve(298, 56, 98, 10);
    for (const x of [330, 362, 394]) { box(x, x + 24, 46, 84, 0, 8, { n: 11, co: DARK, r: 1.5 }, '-h'); turned([x + 12, 58, 0], 2, [[8, 7], [12, 7], [15, 11], [28, 11.5], [33, 9.5], [38, 5], [41, 4], [41.4, 0]], { n: 11, co: '#B4C8D3' }, 28); rod([x + 12, 58, 0], 2, 20, 22, 12.4, { n: 11, co: STEEL }, 28);
      rod([x + 12, 0, 16], 1, 67, 84, 6, { n: 11, co: PUMP }, 20); pipe([[x + 12, 58, 41], [x + 12, 58, 50], [x + 12, 44, 50]], 1.5, { n: 11, co: FUEL }, 4, 7, true); }
    pipe([[342, 44, 50], [440, 44, 50]], 2, { n: 11, co: FUEL }, 0, 8); valve(428, 44, 51, 11);
    box(440, 560, 34, 78, 0, 82, { n: 12, co: TANK, r: 2 }, '-h'); box(566, 700, 34, 78, 0, 82, { n: 12, co: TANK, r: 2 }, '-h');
    for (const [x, co] of [[446, '#E07B2A'], [572, '#7A2E1F']]) { face(x - 4, x + 110, 34, 78, 54, 58, '+y', { n: 12, co }); for (const d of [0, 9]) tube([[x + 2 + d, 81, 2], [x + 2 + d, 81, 82]], 0.8, { n: 12, co: N }, 6, 1); for (let h = 8; h < 82; h += 8) tube([[x + 2, 81, h], [x + 11, 81, h]], 0.6, { n: 12, co: N }, 6, 1);
      rod([x + 60, 0, 28], 1, 77, 80, 11, { n: 12, co: '#B2C4CE' }, 28); for (let j = 0; j < 8; j++) { const a = j / 8 * 2 * Math.PI; rod([x + 60 + 9 * Math.cos(a), 0, 28 + 9 * Math.sin(a)], 1, 79.5, 81.2, 1, { n: 12, co: STEEL }, 6); }
      tube([[x + 92, 80, 10], [x + 92, 80, 70]], 1.1, { n: 12, co: '#F2B33D' }, 8, 1); pipe([[x + 104, 78, 8], [x + 104, 88, 8]], 2, { n: 12, co: FUEL }, 0, 8); rod([x + 50, 56, 0], 2, 81, 92, 2, { n: 12, co: STEEL }, 10); }
    pipe([[538, 88, 8], [676, 88, 8]], 2, { n: 12, co: FUEL }, 0, 8); valve(550, 88, 9, 12); valve(664, 88, 9, 12);
    face(140, 220, 62, 108, 0, 0, 'top', { n: 19, co: '#D8CFB8' });
    box(146, 190, 68, 84, 18, 21, { n: 19, co: '#C8B48A', r: 0.8 }); for (const x of [148, 185]) for (const y of [70, 80]) box(x, x + 3, y, y + 3, 0, 18, { n: 19, co: MACH }, '-h'); rbox([152, 74, 21], [160, 80, 25], 1, { n: 19, co: '#33505F' });
    box(196, 208, 68, 104, 0, 14, { n: 19, co: MACH, r: 1.5 }, '-h'); box(196, 208, 68, 80, 14, 30, { n: 19, co: '#4A7A8C', r: 2 }); rod([202, 0, 23], 1, 79, 85, 5, { n: 19, co: '#A9B4BA' }, 20); rod([202, 0, 23], 1, 85, 97, 1.6, { n: 19, co: '#A9B4BA' }, 10); box(197, 207, 96, 102, 14, 26, { n: 19, co: DARK });
    box(168, 178, 92, 104, 0, 4, { n: 19, co: DARK }); rod([173, 100, 0], 2, 4, 36, 1.8, { n: 19, co: STEEL }, 10); rbox([169, 89, 30], [177, 102, 38], 1.6, { n: 19, co: '#4A7A8C' }); rod([173, 92, 0], 2, 20, 31, 1, { n: 19, co: '#A9B4BA' }, 8); rod([173, 93, 0], 2, 14, 16, 5, { n: 19, co: STEEL }, 16);

    // starboard side: 13 starting air, 14 sea water pumps, 15 central coolers, 16 oily water separator, 17 fresh water generator, 18 sea chest, 21 bilge pumps
    for (const x of [250, 284]) { vessel(x, 271, 15, 76, { n: 13, co: '#B4C8D3' }); for (const h of [18, 52]) rod([x, 271, 0], 2, h, h + 2, 15.6, { n: 13, co: STEEL }, 26); valve(x, 271, 77, 13); }
    pipe([[250, 271, 79], [250, 252, 79], [322, 252, 79], [322, 262, 30]], 1.4, { n: 13, co: STEAM }, 5, 8, true);
    box(306, 338, 256, 290, 0, 6, { n: 13, co: DARK, r: 1.2 }, '-h'); box(310, 326, 262, 284, 6, 20, { n: 13, co: MACH, r: 2.5 }); for (const y of [266, 278]) { rod([318, y, 0], 2, 19, 30, 4.6, { n: 13, co: '#4A7A8C' }, 16); rod([318, y, 0], 2, 22, 23, 5.6, { n: 13, co: DARK }, 16); rod([318, y, 0], 2, 25, 26, 5.6, { n: 13, co: DARK }, 16); } rod([0, 273, 14], 0, 326, 330, 9, { n: 13, co: N }, 24); rod([0, 273, 14], 0, 330, 338, 5.5, { n: 13, co: '#33505F' }, 18);
    const pump = (x, y, n, k) => { const h = (v) => v * k; turned([x, y, 0], 2, [[0, h(12)], [h(2), h(12)], [h(3), h(8)], [h(6), h(8)], [h(8), h(11)], [h(14), h(11)], [h(16), h(6)], [h(21), h(7)], [h(37), h(8.4)], [h(41), h(5)]], { n, co: PUMP }, 20); for (let i = 0; i < 3; i++) rod([x, y, 0], 2, h(24 + 4.2 * i), h(25.4 + 4.2 * i), h(9.4), { n, co: '#33505F' }, 16); };
    for (const x of [362, 395, 428]) { pump(x, 274, 14, 1); pipe([[x, 284, 11], [x, 298, 11]], 2.6, { n: 14, co: SEA }, 0, 9); pipe([[x, 264, 11], [x, 252, 11], [x, 252, 32]], 2.6, { n: 14, co: SEA }, 5, 9); valve(x, 252, 22, 14); }
    pipe([[356, 298, 11], [446, 298, 11]], 3.6, { n: 14, co: SEA }, 0, 14); pipe([[356, 252, 32], [462, 252, 32]], 3.6, { n: 14, co: SEA }, 0, 14);
    for (const x of [462, 514]) {
      for (const d of [0, 36]) box(x + d, x + d + 4, 248, 296, 0, 62, { n: 15, co: '#4F7F96', r: 1 }, '-h'); for (let k = 0; k < 9; k++) box(x + 5 + 3.4 * k, x + 7.4 + 3.4 * k, 252, 292, 5, 57, { n: 15, co: '#A9B4BA', r: 0.8 });
      for (const y of [250.4, 293.6]) for (const h of [16, 46]) rod([0, y, h], 0, x - 2, x + 44, 1.2, { n: 15, co: STEEL }, 8); box(x + 1, x + 39, 270, 274, 58, 61, { n: 15, co: DARK, r: 0.8 });
    }
    pipe([[502, 262, 48], [514, 262, 48]], 3, { n: 15, co: SEA }, 0, 9); pipe([[554, 284, 14], [566, 284, 14], [566, 284, 40], [566, 304, 40]], 3, { n: 15, co: SEA }, 5, 9);
    pipe([[462, 284, 46], [454, 284, 46], [454, 236, 46], [454, 203, 46]], 3, { n: 15, co: FRESH }, 6, 10); pipe([[554, 262, 48], [562, 262, 48], [562, 236, 48], [562, 205, 48]], 3, { n: 15, co: FRESH }, 6, 10); valve(454, 240, 47, 15); valve(562, 240, 49, 15);
    box(580, 634, 260, 292, 0, 5, { n: 16, co: DARK, r: 1.2 }, '-h'); vessel(594, 276, 12, 42, { n: 16, co: '#C2B59B' }); vessel(620, 276, 10, 34, { n: 16, co: '#C2B59B' }, 26); pipe([[594, 276, 42], [594, 276, 50], [620, 276, 50], [620, 276, 34]], 1.8, { n: 16, co: FUEL }, 5, 8, true); valve(607, 276, 51, 16); rbox([602, 260, 5], [612, 266, 26], 1, { n: 16, co: PUMP });
    turned([675, 274, 0], 2, [[0, 17], [3, 20], [36, 20], [42, 17], [47, 10], [49, 0]], { n: 17, co: '#B4C8D3' }, 28); for (const h of [14, 34]) rod([675, 274, 0], 2, h, h + 2, 21.2, { n: 17, co: STEEL }, 28); rod([675, 0, 25], 1, 252, 256, 6, { n: 17, co: '#16324A' }, 22); pipe([[656, 274, 24], [646, 274, 24], [646, 258, 24], [646, 258, 4]], 2, { n: 17, co: FRESH }, 5, 8); pipe([[675, 274, 48], [675, 274, 56], [675, 296, 56]], 2, { n: 17, co: SEA }, 5, 8);
    box(380, 440, 296, 308, 0, 18, { n: 18, co: '#7A2E1F' }, '-h'); for (let k = 0; k < 5; k++) box(385 + 11 * k, 391 + 11 * k, 294.8, 296.4, 2, 7, { n: 18, co: N, r: 0.4 }); for (const x of [394, 426]) { rod([x, 302, 0], 2, 17, 26, 4.4, { n: 18, co: SEA }, 16); rod([x, 302, 0], 2, 25, 27, 5.8, { n: 18, co: STEEL }, 16); }
    for (const x of [176, 204]) { pump(x, 260, 21, 0.86); pipe([[x + 9, 260, 9], [x + 14, 260, 9], [x + 14, 244, 9], [x + 14, 244, 2]], 1.8, { n: 21, co: SEA }, 4, 7, true); }
    pipe([[186, 244, 2.4], [222, 244, 2.4]], 2, { n: 21, co: SEA }, 0, 8);
    // 20 overhead crane: two I-shaped rails on posts, the bridge girder on its wheels, and the hoist with its hook
    for (const y of [115, 227]) { box(400, 720, y - 3, y + 3, 112, 114, { n: 20, co: YEL, r: 0.6 }); box(400, 720, y - 0.8, y + 0.8, 106, 112, { n: 20, co: YEL, r: 0.3 }); box(400, 720, y - 3, y + 3, 104, 106, { n: 20, co: YEL, r: 0.6 }); for (const x of [402, 718]) { box(x - 2, x + 2, y - 2, y + 2, 1, 104, { n: 20, co: STEEL }, '-h'); box(x - 5, x + 5, y - 5, y + 5, 0, 2, { n: 20, co: STEEL }, '-h'); } }
    box(636, 646, 110, 232, 117, 126, { n: 20, co: YEL, r: 1.6 }); for (const y of [115, 227]) { box(626, 656, y - 4, y + 4, 117, 122, { n: 20, co: '#C98F26', r: 1.4 }); for (const x of [630, 652]) rod([x, 0, 117], 1, y - 2, y + 2, 3.2, { n: 20, co: N }, 16); }
    box(632, 650, 158, 180, 110, 117, { n: 20, co: DARK, r: 1.6 }); rod([641, 0, 108], 1, 160, 174, 4.6, { n: 20, co: '#B08D57' }, 20); rod([641, 0, 108], 1, 174, 182, 5.6, { n: 20, co: '#33505F' }, 18);
    for (const x of [638, 644]) tube([[x, 168, 106], [x, 168, 92]], 0.5, { n: 20, co: N }, 5, 1); rbox([636, 165, 85], [646, 171, 93], 1.8, { n: 20, co: YEL }); tube([[641, 168, 86], [641, 168, 82], [644, 168, 79], [643, 168, 75.5], [640, 168, 75], [638, 168, 77.5]], 1, { n: 20, co: N }, 8, 3);

    const ANCH = { 1: [520, 170, 116], 2: [590, 109, 120], 3: [400, 170, 50], 4: [260, 170, 42], 5: [150, 170, 52], 6: [84, 170, 90], 7: [813, 260, 50],
      8: [790, 80, 30], 9: [928, 80, 52], 10: [265, 80, 104], 11: [374, 64, 46], 12: [630, 56, 88], 13: [267, 271, 80], 14: [395, 276, 46],
      15: [508, 272, 68], 16: [614, 276, 50], 17: [675, 274, 56], 18: [410, 302, 24], 19: [176, 86, 32], 20: [641, 200, 126], 21: [190, 262, 38] };
    const anch = {}; for (const k in ANCH) { const p = W(...ANCH[k]); anch[k] = [p, EXE[k] || (p[2] < -60 ? [0, 0, -45] : p[2] > 60 ? [0, 0, 45] : [0, 0, 0])]; }
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    return { polys, anch, tag: TAG, maxPeel: 1, home: { yaw: -0.3, pitch: 1.1 }, T: [0, 40, 0], D: 2600, fw: 1020, fh: 580, sp: 0.15,
      narrow: { yaw: -0.95, pitch: 1.1, fw: 840, fh: 860 } };
  }

  // ---------------- one cargo hold of the bulk carrier, in the units of its 2D section (cargo_hold.py): x along the ship,
  // h up (310 - y in the drawing), z to starboard. The hatch covers stand rolled open and the starboard side shell is cut away;
  // the peel opens the starboard tanks too.
  function cargohold() {
    const W = (x, h, z) => [x - 500, h, z];
    const UP = (d) => [0, d, 0];
    const exn = (n, c) => { const sx = c[0] < 0 ? -1 : 1, sz = c[2] < 0 ? -1 : 1;
      switch (n) { case 1: return UP(70); case 2: case 3: return UP(40); case 15: case 16: return UP(55); case 4: return [0, 20, sz * 50];
        case 5: return [0, 0, sz * 70]; case 6: return [0, -10, sz * 50]; case 9: case 10: case 11: return [sx * 60, 0, 0]; case 12: return UP(30);
        case 8: return UP(-40); default: return [0, 0, 0]; } };
    const { polys, add } = builder((o, c) => exn(o.n, c));
    const A = (pts, o) => add(pts.map((p) => W(p[0], p[1], p[2])), Object.assign({}, o, { ref: o.ref ? W(o.ref[0], o.ref[1], o.ref[2]) : null }));
    const { rbox, rod, turned, tube, pipe, loft, holed } = shapes(A, W);
    const N = '#0B2233', IN = '#C9CFD3', SLOPE = '#B7C0C5', X0 = 280, X1 = 720, BH = [305, 695];
    function box(x0, x1, h0, h1, z0, z1, o) {
      if (o.n && !o.nl) return rbox([x0, h0, z0], [x1, h1, z1], Math.min(1.4, Math.min(Math.abs(x1 - x0), Math.abs(h1 - h0), Math.abs(z1 - z0)) * 0.25), o);
      const c = [(x0 + x1) / 2, (h0 + h1) / 2, (z0 + z1) / 2], f = [
        [[x0, h0, z0], [x0, h1, z0], [x0, h1, z1], [x0, h0, z1]], [[x1, h0, z0], [x1, h1, z0], [x1, h1, z1], [x1, h0, z1]],
        [[x0, h0, z0], [x1, h0, z0], [x1, h1, z0], [x0, h1, z0]], [[x0, h0, z1], [x1, h0, z1], [x1, h1, z1], [x0, h1, z1]],
        [[x0, h0, z0], [x1, h0, z0], [x1, h0, z1], [x0, h0, z1]], [[x0, h1, z0], [x1, h1, z0], [x1, h1, z1], [x0, h1, z1]]];
      for (const p of f) A(p, Object.assign({ ref: c }, o));
    }
    // a plate running the length of the model between two points of the cross section, [z, h]
    const run = (a, b, o, x0, x1) => A([[x0 || X0, a[1], a[0]], [x1 || X1, a[1], a[0]], [x1 || X1, b[1], b[0]], [x0 || X0, b[1], b[0]]], o);
    const cyl = (cx, cz, r, h0, h1, o) => rod([cx, 0, cz], 1, h0, h1, r, o, 24);

    for (const s of [-1, 1]) {
      const cut = s > 0 ? { tag: 1 } : {}, o = (x) => Object.assign({}, x, cut);
      // ship's side and bilge: only on the port side, since the starboard side is cut away to look in; deck beside the hatch
      if (s < 0) {
        run([s * 225, 25], [s * 225, 140], { co: '#8E3B2E', ci: IN, ref: [500, 125, 0], ex: [0, 0, s * 90] });
        run([s * 225, 140], [s * 225, 250], { co: '#1F3A4D', ci: IN, ref: [500, 125, 0], ex: [0, 0, s * 90] });
        run([s * 200, 0], [s * 225, 25], { co: '#8E3B2E', ci: '#9AA5AB', ref: [500, 125, 0], ex: [0, -30, s * 90] });
      }
      run([s * 105, 250], [s * 225, 250], o({ co: '#9AA5AB', ci: '#C3CBD0', ref: [500, 125, 0], ex: [0, 40, s * 50] }));
      // 4 topside tank and the hatch side girder, 6 hopper tank, with their ends cut open at the model's ends
      run([s * 225, 185], [s * 105, 232], o({ n: 4, co: SLOPE, ref: [500, 125, 0] }));
      run([s * 105, 232], [s * 105, 250], o({ n: 4, co: SLOPE, ref: [500, 125, 0] }));
      run([s * 150, 25], [s * 225, 100], o({ n: 6, co: SLOPE, ref: [500, 125, 0] }));
      for (const x of [X0, X1]) {
        A([[x, 185, s * 225], [x, 250, s * 225], [x, 250, s * 105], [x, 232, s * 105]], o({ n: 4, co: '#9CC3D5', a: 0.35, cap: true }));
        A([[x, 25, s * 150], [x, 100, s * 225], [x, 25, s * 225]], o({ n: 6, co: '#9CC3D5', a: 0.35, cap: true }));
      }
      // 5 side frames with their brackets, on the port side, whose shell stands
      if (s < 0) for (let x = 318; x <= 684; x += 20) { A([[x, 96, s * 224], [x, 108, s * 211], [x, 176, s * 211], [x, 190, s * 224]], { n: 5, co: '#8C979D', nl: true }); for (const [a, b] of [[[96, 224], [108, 211]], [[108, 211], [176, 211]], [[176, 211], [190, 224]]]) A([[x - 2.5, a[0], s * a[1]], [x + 2.5, a[0], s * a[1]], [x + 2.5, b[0], s * b[1]], [x - 2.5, b[0], s * b[1]]], { n: 5, co: '#A3AEB4', nl: true }); }
      // 1 hatch cover, rolled open onto the deck on its rails
      box(372, 628, 272, 284, s * 112, s * 220, o({ n: 1, co: '#2F5D7C' }));
      for (let x = 404; x < 620; x += 32) box(x, x + 3, 283, 286.5, s * 114, s * 218, o({ n: 1, co: '#3A6A8A' }));
      for (const x of [380, 616]) { box(x, x + 6, 250, 262, s * 110, s * 222, o({ n: 1, co: '#5C6B75' })); for (const z of [124, 208]) rod([0, 267, s * z], 0, x - 1, x + 7, 5.5, o({ n: 1, co: '#22323D', mt: METAL }), 16); }
      // stays along the hatch coaming, with its top bar
      for (let x = 396; x < 620; x += 26) A([[x, 251, s * 109], [x, 268, s * 109], [x, 251, s * 120]], { n: 2, co: '#6C7C88', nl: true });
      box(370, 630, 270, 273, s * 103, s * 110, { n: 2, co: '#8C9BA4' });
      // 2 hatch coaming, its long sides
      box(372, 628, 250, 272, s * 105, s * 108, { n: 2, co: '#7A8A94' });
    }
    // bottom shell, 8 double bottom: floors and the centre girder; 7 tank top
    run([-200, 0], [200, 0], { co: '#8E3B2E', ci: '#9AA5AB', ref: [500, 125, 0], ex: UP(-60) });
    for (let x = 294; x <= 706; x += 28) for (const z of [-167, -100, -33, 33, 100, 167]) holed([[z - 33.4, 0.5], [z + 33.4, 0.5], [z + 33.4, 24.5], [z - 33.4, 24.5]], [z, 12.5, 14, 7], (u, v, d) => [x + d, v, u], { n: 8, co: '#B9C3C8' }, 20, 1);
    run([0, 0], [0, 25], { n: 8, co: '#A7B2B8', ref: [500, 12, 50] });
    for (const x of [X0, X1]) A([[x, 0, -200], [x, 0, 200], [x, 25, 225], [x, 25, -225]], { n: 8, co: '#9CC3D5', a: 0.35, cap: true, ref: [500, 12, 0] });
    run([-150, 25], [150, 25], { n: 7, co: '#8F9796', ref: [500, 0, 0] });
    // 2 coaming ends, 3 cross decks
    for (const x of [372, 625]) box(x, x + 3, 250, 272, -108, 108, { n: 2, co: '#7A8A94' });
    run([-105, 250], [105, 250], { n: 3, co: '#9AA5AB', ci: '#C3CBD0', ref: [500, 125, 0] }, X0, 372);
    run([-105, 250], [105, 250], { n: 3, co: '#9AA5AB', ci: '#C3CBD0', ref: [500, 125, 0] }, 628, X1);
    // 9 corrugated bulkheads between 10 lower and 11 upper stools
    for (const xb of BH) {
      // the folds, bent with a radius as a rolled plate is
      const zz = [[-130, 0]]; for (let z0 = -130; z0 < 130; z0 += 52) zz.push([z0 + 5, -9], [z0 + 18, -9], [z0 + 31, 9], [z0 + 44, 9]); zz.push([130, 0]);
      const fold = [zz[0]]; for (let i = 1; i < zz.length - 1; i++) { const [a, c, b] = [zz[i - 1], zz[i], zz[i + 1]], to = (p) => { const l = Math.hypot(p[0] - c[0], p[1] - c[1]), d = Math.min(5, l * 0.45) / l; return [c[0] + (p[0] - c[0]) * d, c[1] + (p[1] - c[1]) * d]; }, p = to(a), q = to(b); for (let j = 0; j <= 5; j++) { const t = j / 5, u = 1 - t; fold.push([0, 1].map((k) => u * u * p[k] + 2 * u * t * c[k] + t * t * q[k])); } } fold.push(zz[zz.length - 1]);
      loft([81, 220].map((h) => fold.map(([z, x]) => [xb + x, h, z])), { n: 9, co: '#A9B4BA', mt: PAINT });
      for (const s of [-1, 1]) A([[xb, 81, s * 130], [xb, 81, s * 206], [xb, 100, s * 225], [xb, 185, s * 225], [xb, 220, s * 136], [xb, 220, s * 130]], { n: 9, co: '#A9B4BA', ref: [xb + 20, 150, 0] });
      const L = { n: 10, co: '#A7B2B8', ref: [xb, 50, 0] };
      for (const d of [-1, 1]) A([[xb + d * 25, 25, -150], [xb + d * 25, 25, 150], [xb + d * 12, 81, 206], [xb + d * 12, 81, -206]], L);
      A([[xb - 12, 81, -206], [xb + 12, 81, -206], [xb + 12, 81, 206], [xb - 12, 81, 206]], L);
      for (const s of [-1, 1]) A([[xb - 25, 25, s * 150], [xb + 25, 25, s * 150], [xb + 12, 81, s * 206], [xb - 12, 81, s * 206]], L);
      const U = { n: 11, co: '#A7B2B8', ref: [xb, 240, 0] };
      for (const d of [-1, 1]) A([[xb + d * 12, 220, -136], [xb + d * 12, 220, 136], [xb + d * 25, 250, 105], [xb + d * 25, 250, -105]], U);
      A([[xb - 12, 220, -136], [xb + 12, 220, -136], [xb + 12, 220, 136], [xb - 12, 220, 136]], U);
      for (const s of [-1, 1]) A([[xb - 12, 220, s * 136], [xb + 12, 220, s * 136], [xb + 25, 250, s * 105], [xb - 25, 250, s * 105]], U);
    }
    // 12 the cargo, heaped under the hatch
    // poured along the hatch, so a ridge with round ends, at the slope loose cargo comes to rest at (about 36 degrees)
    { const G = { n: 12, co: '#D8B46A', ref: [500, -300, 0], lim: 0.3 }, rows = [];
      for (let i = 0; i <= 14; i++) { const q = i / 14, row = []; for (let j = 0; j <= 56; j++) { const a = j / 56 * 2 * Math.PI, d = 100 * q * (1 + q * (0.022 * Math.sin(5 * a + 1) + 0.014 * Math.sin(11 * a))); row.push([500 + 26 * Math.max(-1, Math.min(1, Math.cos(a) * 2)) + d * Math.cos(a), 25 + 73 * (Math.sqrt(1.02) - Math.sqrt(q * q + 0.02)) + 0.9 * Math.sin(9 * a + 6 * q) * q * (1 - q), d * Math.sin(a)]); } rows.push(row); }
      loft(rows, G); }
    // 13 access hatch and ladder, with a resting platform; 14 bilge well; 15 ventilator; 16 air pipe
    box(316, 340, 250, 262, -112, -88, { n: 13, co: '#E07B2A' });
    { const L = { n: 13, co: N }, C = { n: 13, co: '#F2B33D' };
      for (const z of [-106, -94]) pipe([[337, 26, z], [324, 82, z], [324, 233, z]], 1.1, L, 8, 8, true); // out along the slope of the lower stool
      for (let h = 34; h < 232; h += 8) { const x = h < 82 ? 337 - 13 * (h - 26) / 56 : 324; tube([[x, h, -106], [x, h, -94]], 0.7, L, 6, 1); }
      // the cage: hoops and upright straps, open at the bottom and at the resting platform
      const hoop = (h, m) => Array.from({ length: m }, (_, i) => { const a = -Math.PI / 2 + i / (m - 1) * Math.PI; return [324 + 15 * Math.cos(a), h, -100 + 9 * Math.sin(a)]; });
      for (const [a, b] of [[92, 140], [174, 232]]) { for (let h = a; h <= b; h += (b - a) / Math.round((b - a) / 15) - 1e-6) tube(hoop(h, 11), 0.8, C, 6, 1); for (const p of hoop(0, 7).slice(1, 6)) tube([[p[0], a, p[2]], [p[0], b, p[2]]], 0.6, C, 6, 1); }
      box(316, 346, 148, 150, -122, -90, { n: 13, co: '#5C6B75' }); for (const [x, z] of [[345, -121], [345, -106], [345, -91]]) tube([[x, 150, z], [x, 170, z]], 0.8, C, 6, 1); for (const h of [160, 170]) tube([[345, h, -121], [345, h, -91]], 0.8, C, 6, 1); }
    A([[340, 25.6, -146], [360, 25.6, -146], [360, 25.6, -128], [340, 25.6, -128]], { n: 14, co: '#22323D', ref: [350, 0, -137] });
    for (let x = 344; x < 360; x += 4) A([[x, 25.9, -146], [x + 1, 25.9, -146], [x + 1, 25.9, -128], [x, 25.9, -128]], { n: 14, co: '#8C979D', nl: true, ref: [350, 0, -137] });
    cyl(290, 60, 5, 250, 270, { n: 15, co: '#5C6B75' }); turned([290, 0, 60], 1, [[266, 10], [267, 12.5], [272, 12.5], [276, 9.5], [278, 5], [278.6, 0]], { n: 15, co: '#F3F0E8' });
    pipe([[702, 250, -190], [702, 276, -190], [702, 276, -179], [702, 266, -179]], 3.6, { n: 16, co: '#5C6B75' }, 5, 14); rod([702, 0, -179], 1, 262, 270, 6, { n: 16, co: '#7A8A94' }, 18);

    const ANCH = { 1: [500, 290, -166], 2: [626, 276, 40], 3: [670, 254, -40], 4: [440, 212, -165], 5: [560, 140, -212], 6: [440, 64, -186], 7: [640, 28, 60],
      8: [600, 12, 205], 9: [695, 150, 0], 10: [676, 58, 50], 11: [683, 232, 60], 12: [500, 110, 0], 13: [324, 150, -100], 14: [350, 28, -137],
      15: [290, 282, 60], 16: [702, 286, -190] };
    const anch = {}; for (const k in ANCH) { const p = W(...ANCH[k]); anch[k] = [p, exn(+k, p)]; }
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    return { polys, anch, tag: TAG, maxPeel: 1, home: { yaw: -0.4, pitch: 0.5 }, T: [0, 130, 0], D: 2600, fw: 800, fh: 600, sp: 0.2,
      narrow: { yaw: -0.45, pitch: 0.55, fw: 660, fh: 720 } };
  }

  // ---------------- drawing: WebGL with a depth buffer, numbers and the part name on a 2D canvas above it
/*SHIPS3D*/
  const MODELS = { hull, bulk, bridgeplan: bridge, engineroom, cargohold, container, tug, yacht }, BUILT = {};
  const model = (id) => BUILT[id] || (BUILT[id] = finish(MODELS[id]()));
  const V = { yaw: -0.72, pitch: 0.4, zoom: 1, part: 0, hover: 0, numbers: true, peel: 0, spread: 0, spreadTo: 0, cv: null, ui: null, gl: null, M: null, dirty: false, dots: [], cw: 1000, ch: 560, name: String, pick: () => {} };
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
  // normal and peel level (4 shorts), both colours with the material and the part number (8 bytes), and the way it moves when spread apart
  const SIZE = 40;
  function meshes(M) {
    const out = {};
    for (const k of ['fill', 'caps', 'holes', 'lines']) {
      let len = 0, cap = 0, f, h, w, u, cw, iw, ex, tg; // the buffer as floats, shorts, words and bytes; and the plate's own values
      const room = (n) => { const b = new ArrayBuffer(n * SIZE), o = new Uint8Array(b); if (u) o.set(u.subarray(0, len * SIZE)); u = o; f = new Float32Array(b); h = new Int16Array(b); w = new Int32Array(b); cap = n; };
      const plate = (q, tag) => { cw = q.co[0] | q.co[1] << 8 | q.co[2] << 16 | q.mt << 24; iw = q.ci[0] | q.ci[1] << 8 | q.ci[2] << 16 | q.n0 << 24; ex = q.ex; tg = tag * 1000; };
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
  const VS = 'attribute vec3 p,e;attribute vec4 n,co,ci;uniform mat4 M,L;uniform mat3 Rv;uniform vec3 tv;uniform float spread,off;varying vec3 vn,vp,vs,vo,vco,vci;varying vec3 vm;'
    + 'void main(){vec3 w=p+e*spread;gl_Position=M*vec4(w,1.);vn=Rv*n.xyz;vp=Rv*w+tv;vs=(L*vec4(w,1.)).xyz;vo=(L*vec4(n.xyz*off,0.)).xyz;vco=co.rgb;vci=ci.rgb;vm=vec3(ci.a*255.,floor(n.w*32.767+.5),co.a*255.);}';
  const FS = 'varying vec3 vn,vp,vs,vo,vco,vci;varying vec3 vm;uniform float sel,hov,peel,alpha,ns;uniform vec4 fixc;uniform vec3 lv,uv;uniform sampler2D sh;'
    + 'float lit(vec3 q){if(ns<1.)return 1.;q=q*.5+.5;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)return 1.;vec2 t=q.xy*ns-.5,b=floor(t),f=t-b;float a=0.;'
    + 'for(int i=-1;i<3;i++)for(int j=-1;j<3;j++){float d=dot(texture2D(sh,(b+vec2(float(i),float(j))+.5)/ns),vec4(1.,1./255.,1./65025.,1./16581375.));'
    + 'a+=step(q.z-.0006,d)*(i==-1?1.-f.x:i==2?f.x:1.)*(j==-1?1.-f.y:j==2?f.y:1.);}return a/9.;}'
    + 'void main(){' + PEEL + 'if(fixc.a>0.){gl_FragColor=fixc;return;}'
    + 'float s=gl_FrontFacing?1.:-1.;vec3 n=normalize(vn)*s,v=normalize(-vp),b=s>0.?vco:vci;float d=dot(n,lv),k=d>0.?d*lit(vs+vo*s):0.,m=floor(vm.z+.5),up=dot(n,uv)*.5+.5;'
    + 'vec3 c=b*(mix(vec3(.45,.44,.43),vec3(.56,.585,.61),up)+vec3(.47,.455,.42)*k+.09*max(dot(n,v),0.));'
    + 'float h=max(dot(n,normalize(lv+v)),0.),f=pow(1.-max(dot(n,v),0.),4.);vec3 r=mix(vec3(.55,.57,.58),vec3(.84,.90,.94),smoothstep(-.2,.6,dot(reflect(-v,n),uv)));'
    + 'if(m<.5)c+=.10*pow(h,28.)*k+r*f*.07;else if(m<1.5)c=mix(c,c*.5+r*b*.6,.55)+.26*pow(h,48.)*k;else if(m<2.5)c=mix(c,r,.10+.45*f)+.5*pow(h,120.)*k;'
    + 'c=mix(c,.72+.28*(1.-exp((.72-c)/.28)),step(.72,c));float g=abs(vm.x-sel)<.5?.6:(abs(vm.x-hov)<.5?.35:0.);gl_FragColor=vec4(mix(c,vec3(.878,.482,.165)*(.62+.42*k+.1*up),g),alpha);}';
  const DS = 'varying vec3 vs,vm;uniform float peel;void main(){' + PEEL + 'vec4 q=fract(clamp(vs.z*.5+.5,0.,.9999)*vec4(1.,255.,65025.,16581375.));gl_FragColor=q-q.yzww*vec4(1./255.,1./255.,1./255.,0.);}';
  function setup(cv) {
    const gl = cv.getContext('webgl', { antialias: true, premultipliedAlpha: false });
    if (!gl) return null;
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), fine = !!hp && hp.precision > 0, AT = ['p', 'n', 'co', 'ci', 'e'];
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, (type === gl.VERTEX_SHADER || fine ? 'precision highp float;' : 'precision mediump float;') + src); gl.compileShader(s); return s; };
    const make = (fs) => {
      const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); AT.forEach((a, i) => gl.bindAttribLocation(pr, i, a)); gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
      const un = {}; for (const u of ['M', 'L', 'Rv', 'tv', 'off', 'sel', 'hov', 'peel', 'alpha', 'fixc', 'spread', 'ns', 'lv', 'uv', 'sh']) un[u] = gl.getUniformLocation(pr, u);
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
      gl.uniformMatrix4fv(un.M, false, S.m); gl.uniformMatrix4fv(un.L, false, S.m); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.spread, V.spread);
      run('fill', gl.TRIANGLES); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }
    const un = G.main.un, R = C.Rm, turn = (v) => R.map((q) => dot(q, v)), tv = turn(V.at || M.T).map((v) => -v); tv[2] -= M.D; gl.useProgram(G.main.pr);
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniformMatrix4fv(un.M, false, mvp(C, w, h)); gl.uniformMatrix4fv(un.L, false, S.m); gl.uniform1f(un.off, S.off); gl.uniform1f(un.ns, shade ? shade.n : 0); gl.uniform1i(un.sh, 0);
    gl.uniformMatrix3fv(un.Rv, false, [R[0][0], R[1][0], R[2][0], R[0][1], R[1][1], R[2][1], R[0][2], R[1][2], R[2][2]]); gl.uniform3fv(un.tv, tv); gl.uniform3fv(un.lv, turn(S.dir)); gl.uniform3fv(un.uv, turn([0, 1, 0]));
    gl.uniform1f(un.sel, V.part || -9); gl.uniform1f(un.hov, V.hover || -9); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.spread, V.spread);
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
  function spin() {
    const cv = V.cv, t0 = performance.now(), y1 = V.yaw;
    const step = (t) => { const f = Math.min(1, (t - t0) / 900), e2 = 1 - Math.pow(1 - f, 3); V.yaw = y1 + 0.5 * (1 - e2); draw(); if (f < 1 && V.cv === cv) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  function attach(cv) {
    V.cv = cv; V.gl = setup(cv);
    const pts = new Map(); let pinch = null, moved = 0;
    cv.addEventListener('pointerdown', (e) => {
      try { cv.setPointerCapture(e.pointerId); } catch (er) { /* a pointer the browser does not track */ } pts.set(e.pointerId, [e.clientX, e.clientY]); moved = 0;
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
    has: (id) => !!MODELS[id],
    test: { ids: Object.keys(MODELS), model, meshes, SIZE }, // for tools/tests/models.test.mjs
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
      if (fresh) spin();
    },
    zoomBy(f) { V.zoom = f ? Math.max(0.6, Math.min(5, V.zoom * f)) : 1; redraw(); },
    reset() { if (V.M) home(); redraw(); },
    turnTo(yaw, pitch, at) { V.yaw = yaw; V.pitch = pitch; V.at = at || null; redraw(); },
  };
})();
