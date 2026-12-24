// Ship structure in 3D: hull() is a 15 m slice of the bulk carrier's midship section, built from flat plates in the units of
// the 2D section (hull_section.py); bridge() is the ship's bridge, in the units of its 2D plan (bridge_plan.py); engineroom() is the
// engine room, open at the top (engine_room.py); cargohold() is one hold of the bulk carrier (cargo_hold.py).
(window.SK3D = window.SK3D || {}).structure = (K) => {
  const { METAL, PAINT, builder, shapes, sub } = K;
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
  return { hull, bridgeplan: bridge, engineroom, cargohold };
};
