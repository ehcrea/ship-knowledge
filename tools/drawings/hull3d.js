// Ship structure in 3D, drawn with WebGL: hull() is a 15 m slice of the bulk carrier's midship section, built from flat
// plates in the units of the 2D section (hull_section.py); bulk() is the whole bulk carrier, lofted from its midship section.
// Drag turns a model, pinch or Ctrl + wheel zooms, a tap or click picks a part. Installed by hull3d.py.
const H3D = (() => {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // Plates of one model. add(pts, o) takes a flat polygon in world units. o: n (part), co (colour on the side away from
  // ref), ci (colour towards ref), tag (peel level that hides it), a (opacity), hw (holes: [centre, ring] in world units),
  // ref (a point on the inner side; without it the winding sets the outer side), ex (how far it moves when spread apart),
  // nl (no edge lines), cap (a see-through cut face).
  function builder(exOf) {
    const polys = [];
    function add(pts, o) {
      pts = pts.filter((p, i) => { const q = pts[(i + pts.length - 1) % pts.length]; return Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) + Math.abs(p[2] - q[2]) > 1e-6; });
      if (pts.length < 3) return;
      const c = pts.reduce((s, p) => [s[0] + p[0], s[1] + p[1], s[2] + p[2]], [0, 0, 0]).map((v) => v / pts.length);
      const raw = [0, 0, 0];
      for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; raw[0] += (a[1] - b[1]) * (a[2] + b[2]); raw[1] += (a[2] - b[2]) * (a[0] + b[0]); raw[2] += (a[0] - b[0]) * (a[1] + b[1]); }
      if (Math.hypot(raw[0], raw[1], raw[2]) < 1e-9) return;
      let n = norm(raw);
      if (o.ref && dot(n, sub(c, o.ref)) < 0) n = n.map((v) => -v);
      polys.push({ ex: o.ex || exOf(o, c), p: pts, c, n, flip: dot(raw, n) < 0, n0: o.n || 0, co: hex(o.co), ci: hex(o.ci || o.co), tag: o.tag || 0, a: o.a || 1, hw: o.hw, cap: !!o.cap, nl: !!o.nl, cut: !!o.cut });
    }
    return { polys, add };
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
    const { polys, add: add0 } = builder((o, c) => EX(o.host || o.n, Math.abs(c[0]) < 30 ? 0 : Math.sign(c[0])));
    // One flat polygon; holes are [x, y, rx, ry] in the section, on the plate's z.
    function add(pts, o) {
      const z = pts[0][2];
      const hw = o.holes && o.holes.map(([hx, hy, rx, ry]) => { const r = []; for (let a = 0; a <= 360; a += 30) r.push(W(hx + rx * Math.cos(a * Math.PI / 180), hy + ry * Math.sin(a * Math.PI / 180), z)); return [W(hx, hy, z), r]; });
      add0(pts, Object.assign({}, o, { hw }));
    }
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
    const arc = (cx, cy, r, a0, a1) => { const o = []; for (let a = a0; a1 > a0 ? a <= a1 : a >= a1; a += a1 > a0 ? 15 : -15) o.push([cx + r * Math.cos(a * Math.PI / 180), cy + r * Math.sin(a * Math.PI / 180)]); return o; };
    const quad = (p0, p1, p2, n) => { const o = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; o.push([u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]]); } return o; };
    // Longitudinal flat bars along a plate, as in the 2D drawing.
    function longis(x1, y1, x2, y2, n, side, tag, host) {
      const dx = x2 - x1, dy = y2 - y1, ln = Math.hypot(dx, dy), nx = -dy / ln * side, ny = dx / ln * side;
      for (let k = 1; k <= n; k++) { const t = k / (n + 1), x = x1 + dx * t, y = y1 + dy * t; sweep([[x, y], [x + nx * 8, y + ny * 8]], -LZ, LZ, { n: 17, co: STEEL, tag, host }); }
    }
    const floorLine = [[250, 292], [250, 296]].concat(arc(276, 296, 26, 180, 90), arc(724, 296, 26, 90, 0), [[750, 292]]);

    for (const R of [false, true]) {
      const m = R ? (p) => p : mir, s = R ? 1 : -1, X = (x) => (R ? x : 2 * CX - x);
      const inner = [500, 180];
      // shell: sheer strake, side above and below the waterline, bilge, bottom
      sweep(m([[750, 50], [750, 84]]), -LZ, LZ, { n: 12, co: '#14303F', ci: IN }, inner);
      sweep(m([[750, 84], [750, 141]]), -LZ, LZ, { n: 9, co: '#1C3A4F', ci: IN }, inner);
      sweep(m([[750, 141], [750, 296]]), -LZ, LZ, { n: 9, co: '#7A2E1F', ci: IN }, inner);
      sweep(m(arc(724, 296, 26, 0, 90)), -LZ, LZ, { n: 19, co: '#7A2E1F', ci: IN }, inner);
      sweep(m([[724, 322], [612, 322], [530, 322]]), -LZ, LZ, { n: 2, co: '#7A2E1F', ci: IN }, inner);
      // deck between the side and the hatch coaming
      sweep(m([[640, 54], [750, 50]]), -LZ, LZ, { n: 13, co: '#8C979D', ci: IN, tag: 2 }, [700, 120]);
      // hatch coaming along the side of the hatch
      sweep(m([[640, 54], [640, 24]]), -HZ, HZ, { n: 14, co: '#5C6B75', tag: 2 });
      // topside tank and hopper tank: sloping plates (hold paint on the hold side), web frames with a hole, front cut
      sweep(m([[640, 54], [750, 128]]), -LZ, LZ, { n: 11, co: HOLDC, ci: TANKC, tag: 3 }, [735, 70]);
      sweep(m([[650, 292], [700, 256], [750, 220]]), -LZ, LZ, { n: 7, co: HOLDC, ci: TANKC, tag: 3 }, [735, 280]);
      for (const z of WEB) {
        flat(m([[650, 292], [750, 220], [750, 292]]), z, { n: 7, co: '#B4C8D3', holes: [[X(716), 262, 9, 13]] });
        flat(m([[640, 54], [750, 50], [750, 128]]), z, { n: 11, co: '#B4C8D3', holes: [[X(712), 78, 13, 8]] });
      }
      flat(m([[650, 292], [750, 220], [750, 292]]), LZ, { n: 7, co: '#8FB7CC', a: 0.5, tag: 3, cap: true });
      flat(m([[640, 54], [750, 50], [750, 128]]), LZ, { n: 11, co: '#8FB7CC', a: 0.5, tag: 3, cap: true });
      // side frames in the hold, with their brackets
      for (let z = -112; z <= 112; z += 16) for (const f of [[[750, 106], [722, 110], [742, 140], [750, 140]], [[742, 140], [742, 206], [750, 206], [750, 140]], [[742, 206], [722, 240], [750, 240], [750, 206]]]) flat(m(f), z, { n: 10, co: '#566672' });
      // bilge keel
      sweep(m([[742.4, 314.4], [756.4, 328.4]]), -90, 90, { n: 8, co: '#3A2A24' });
      // longitudinals: deck, topside and hopper plates, side shell in the tanks, bottom, tank top
      const L = (x1, y1, x2, y2, n, side, tag, host) => longis(X(x1), y1, X(x2), y2, n, R ? side : -side, tag, host);
      L(640, 53, 750, 50, 4, 1, 2, 13);
      L(640, 54, 750, 128, 4, 1, 0, 11);
      L(650, 292, 750, 220, 4, -1, 0, 7);
      for (const y of [72, 94, 116, 238, 260, 280]) sweep([[X(750), y], [X(742), y]], -LZ, LZ, { n: 17, co: STEEL, host: 9 });
      L(508, 322, 724, 322, 9, -1, 0, 2);
      L(508, 292, 650, 292, 5, 1, 0, 6);
      // side girder in the double bottom
      sweep([[X(600), 292], [X(600), 322]], -LZ, LZ, { n: 18, co: '#AEBAC1' });
      void s;
    }
    // keel, centre girder, tank top
    sweep([[470, 322], [470, 328], [530, 328], [530, 322]], -LZ, LZ, { n: 1, co: '#5A2416', ci: IN }, [500, 300]);
    sweep([[500, 292], [500, 322]], -LZ, LZ, { n: 4, co: '#AEBAC1' });
    sweep([[250, 292], [350, 292], [500, 292], [650, 292], [750, 292]], -LZ, LZ, { n: 6, co: '#A9B3B8', ci: TANKC, tag: 3 }, [500, 310]);
    // floors with lightening holes, and the front cut through the double bottom
    const holes = [300, 350, 440, 560, 650, 700].map((x) => [x, 307, 14, 8]);
    for (const z of WEB) flat(floorLine, z, { n: 5, co: '#CFD8DC', holes });
    flat(floorLine, LZ, { n: 3, co: '#8FB7CC', a: 0.5, tag: 3, cap: true });
    // cross deck at both ends of the hatch, and the end coamings
    for (const [z0, z1] of [[HZ, LZ], [-LZ, -HZ]]) add([W(360, 54, z0), W(640, 54, z0), W(640, 54, z1), W(360, 54, z1)], { n: 13, co: '#8C979D', ci: IN, tag: 2, ref: W(500, 120, 0) });
    for (const z of [HZ, -HZ]) flat([[360, 54], [640, 54], [640, 24], [360, 24]], z, { n: 14, co: '#5C6B75', tag: 2 });
    // hatch cover: cambered top and its end plates
    const cover = quad([354, 24], [500, 4], [646, 24], 8);
    sweep(cover, -HZ - 4, HZ + 4, { n: 15, co: '#4A5A66', ci: '#3A4650', tag: 1 }, [500, 40]);
    for (const z of [HZ + 4, -HZ - 4]) flat(cover, z, { n: 15, co: '#3F4C56', tag: 1 });
    // cargo: a heap of ore on the tank top
    const heap = quad([330, 292], [440, 226], [500, 228], 5).concat(quad([500, 228], [560, 226], [670, 292], 5).slice(1));
    sweep(heap, -80, 80, { n: 16, co: '#8A6E4B', tag: 3 }, [500, 300]);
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

  // ---------------- the whole bulk carrier, in metres: x forward from the transom, y to starboard, z up from the keel
  function bulk() {
    const DP = 16.5, X0 = 93, LO = 42, HI = 150, NH = 7, HL = (HI - LO) / NH;
    const W = (x, y, z) => [y, z, x - X0];
    // Spread apart: how far each part moves, in ship axes (forward, starboard, up).
    const EXB = { 1: [0, 0, 14], 6: [0, 0, 20], 7: [0, 0, 34], 13: [-16, 0, 14], 11: [0, 0, 9], 9: [-14, 0, 0], 10: [-26, 0, 0], 12: [16, 0, 0], 15: [0, 0, 6] };
    const exOf = (o) => { const d = EXB[o.host || o.n] || [0, 0, 0]; return [d[1], d[2], d[0]]; };
    const { polys, add } = builder(exOf);
    const A = (pts, o) => add(pts.map((p) => W(p[0], p[1], p[2])), Object.assign({}, o, { ref: o.ref ? W(o.ref[0], o.ref[1], o.ref[2]) : null }));
    const IN = '#B9C3C8', TANKC = '#C9D9E2', HOLDC = '#D9D2C1', DECK = '#8C979D', WHITE = '#ECEAE3', GLASS = '#22323D';
    // a box; skip lists faces to leave out ('-z' is the bottom)
    function box(x0, x1, y0, y1, z0, z1, o, skip) {
      const c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], f = {
        '-x': [[x0, y0, z0], [x0, y1, z0], [x0, y1, z1], [x0, y0, z1]], '+x': [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]],
        '-y': [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], '+y': [[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]],
        '-z': [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]], '+z': [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]] };
      for (const k in f) if (!(skip || '').includes(k)) A(f[k], Object.assign({ ref: c }, o));
    }
    // a box turned about the athwartships axis by th (radians), centred on c
    function tbox(c, L, B, H, th, o) {
      const p = (lx, ly, lz) => [c[0] + lx * Math.cos(th) - lz * Math.sin(th), c[1] + ly, c[2] + lx * Math.sin(th) + lz * Math.cos(th)];
      const v = []; for (const lx of [-L / 2, L / 2]) for (const ly of [-B / 2, B / 2]) for (const lz of [-H / 2, H / 2]) v.push(p(lx, ly, lz));
      for (const f of [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]) A(f.map((i) => v[i]), Object.assign({ ref: c }, o));
    }
    // the midship section, starboard half, keel to deck edge; the waterline is at BASE[WL]
    const BASE = [[0, 0], [5, 0], [10, 0], [12.5, 0], [13.75, 0.335], [14.665, 1.25], [15, 2.5], [15, 6], [15, 11], [15, 14], [15, 16.5]], WL = 8;
    const sm = (a) => { a = Math.max(0, Math.min(1, a)); return a * a * (3 - 2 * a); };
    const zb = (x) => (x < 32 ? 8 * Math.pow((32 - x) / 32, 1.5) : 0);
    // a point of the hull at station x, from the point (y, z) of the midship section: fine bow with a raked stem,
    // stern narrowing to a skeg below the waterline and rising to the transom
    function P(x, y, z) {
      if (x > HI) { const t = (x - HI) / 30, f = 1 - Math.pow(t, 1.5 + 1.5 * z / DP); return [HI + t * (30 + 4 * z / DP), y * f, z]; }
      if (x < 40) {
        const t = (40 - x) / 40, s = sm((z - 4) / 7), f = (1 - 0.97 * Math.pow(t, 1.2)) * (1 - s) + (1 - 0.18 * t * t) * s, b = zb(x);
        return [x, y * f, z < 11 ? b + z * (11 - b) / 11 : z];
      }
      return [x, y, z];
    }
    const HB = []; for (let i = 0; i <= NH; i++) HB.push(LO + i * HL);
    const STA = [0, 2, 4, 7, 10, 14, 19, 25, 32, 40].concat(HB, [155, 160, 165, 168, 170, 174, 177, 179, 180]);
    const mir = (q) => q.map(([x, y, z]) => [x, -y, z]);
    // a strip of plating between two stations: starboard then port, outer side by the winding
    const strip = (q, o) => { A(q.slice().reverse(), o); A(mir(q), o); };

    // shell
    const shellC = (k) => (k + 1 <= WL ? '#7A2E1F' : k === BASE.length - 2 ? '#14303F' : '#1C3A4F');
    for (let i = 1; i < STA.length; i++) {
      const xa = STA[i - 1], xb = STA[i];
      for (let k = 0; k < BASE.length - 1; k++) strip([P(xa, ...BASE[k]), P(xb, ...BASE[k]), P(xb, ...BASE[k + 1]), P(xa, ...BASE[k + 1])], { co: shellC(k), ci: IN, cut: true });
    }
    // transom
    for (let k = 0; k < BASE.length - 1; k++) {
      const a = P(0, ...BASE[k]), b = P(0, ...BASE[k + 1]);
      A([a, b, [b[0], -b[1], b[2]], [a[0], -a[1], a[2]]], { co: k + 1 <= WL ? '#7A2E1F' : '#1C3A4F', ci: IN, ref: [5, 0, 12] });
    }
    // main deck outside the hold area, in halves
    const deckHalf = (xa, xb, z, o) => {
      const a = P(xa, 15, z), b = P(xb, 15, z), xm = (xa + xb) / 2;
      for (const sg of [1, -1]) A([[a[0], 0, z], [b[0], 0, z], [b[0], b[1] * sg, z], [a[0], a[1] * sg, z]], Object.assign({ co: DECK, ci: IN, ref: [xm, 0, z - 5] }, o));
    };
    for (let i = 1; i < STA.length; i++) if (STA[i] <= LO || (STA[i - 1] >= HI && STA[i] <= 168)) deckHalf(STA[i - 1], STA[i], DP, {});
    // forecastle: sides, deck, its aft wall, windlasses, bitts and the foremast
    const FS = [168, 170, 174, 177, 179, 180];
    for (let i = 1; i < FS.length; i++) {
      strip([P(FS[i - 1], 15, DP), P(FS[i], 15, DP), P(FS[i], 15, 19), P(FS[i - 1], 15, 19)], { n: 11, co: '#1C3A4F', ci: IN });
      deckHalf(FS[i - 1], FS[i], 19, { n: 11, co: '#7E8F88' });
    }
    { const a = P(168, 15, DP), b = P(168, 15, 19); A([a, b, [b[0], -b[1], b[2]], [a[0], -a[1], a[2]]], { n: 11, co: WHITE, ci: IN, ref: [172, 0, 18] }); }
    for (const sg of [1, -1]) {
      box(170.5, 173, sg * 2.4, sg * 5, 19, 20.3, { n: 11, co: '#55636D' }, '-z');
      box(175, 175.8, sg * 3.2, sg * 4, 19, 19.9, { n: 11, co: '#3A4650' }, '-z');
    }
    box(176.6, 177.1, -0.25, 0.25, 19, 26, { n: 11, co: '#E07B2A' }, '-z');

    // the cargo area, hold by hold
    for (let h = 0; h < NH; h++) {
      const a = HB[h], b = HB[h + 1], xm = (a + b) / 2, ha = a + 2.2, hb = b - 2.2;
      // deck beside the hatch, and the cross decks between hatches
      strip([[a, 9, DP], [b, 9, DP], [b, 15, DP], [a, 15, DP]], { co: DECK, ci: IN, ref: [xm, 0, 10], cut: true });
      for (const [x0, x1] of [[a, ha], [hb, b]]) strip([[x0, 0, DP], [x1, 0, DP], [x1, 9, DP], [x0, 9, DP]], { co: DECK, ci: IN, ref: [xm, 0, 10], cut: true });
      // hatch coaming
      for (const sg of [1, -1]) A([[ha, 9 * sg, DP], [hb, 9 * sg, DP], [hb, 9 * sg, 18.1], [ha, 9 * sg, 18.1]], { n: 15, co: '#5C6B75', ci: DECK, ref: [xm, 0, 17] });
      for (const x of [ha, hb]) A([[x, -9, DP], [x, 9, DP], [x, 9, 18.1], [x, -9, 18.1]], { n: 15, co: '#5C6B75', ci: DECK, ref: [xm, 0, 17] });
      // hatch cover, cambered
      const c0 = ha - 0.15, c1 = hb + 0.15;
      for (const sg of [1, -1]) {
        A([[c0, 0, 19.5], [c1, 0, 19.5], [c1, 9.3 * sg, 19], [c0, 9.3 * sg, 19]], { n: 1, co: '#4A5A66', tag: 1, ref: [xm, 0, 17] });
        A([[c0, 9.3 * sg, 18.1], [c1, 9.3 * sg, 18.1], [c1, 9.3 * sg, 19], [c0, 9.3 * sg, 19]], { n: 1, co: '#3F4C56', tag: 1, ref: [xm, 0, 18.6] });
      }
      for (const x of [c0, c1]) A([[x, -9.3, 18.1], [x, 9.3, 18.1], [x, 9.3, 19], [x, 0, 19.5], [x, -9.3, 19]], { n: 1, co: '#3F4C56', tag: 1, ref: [xm, 0, 18.6] });
      A([[xm - 0.05, -9.3, 19.02], [xm + 0.05, -9.3, 19.02], [xm + 0.05, 0, 19.52], [xm - 0.05, 0, 19.52]], { n: 1, co: '#2B353D', tag: 1, nl: true, ref: [xm, 0, 17] });
      A([[xm - 0.05, 9.3, 19.02], [xm + 0.05, 9.3, 19.02], [xm + 0.05, 0, 19.52], [xm - 0.05, 0, 19.52]], { n: 1, co: '#2B353D', tag: 1, nl: true, ref: [xm, 0, 17] });
      // tank top, hopper and topside tank slopes, duct keel
      strip([[a, 0, 1.8], [b, 0, 1.8], [b, 8, 1.8], [a, 8, 1.8]], { n: 14, co: '#A9B3B8', ci: TANKC, ref: [xm, 0, 0], cut: true });
      for (const sg of [1, -1]) {
        A([[a, 8 * sg, 1.8], [b, 8 * sg, 1.8], [b, 15 * sg, 7], [a, 15 * sg, 7]], { n: 4, co: HOLDC, ci: TANKC, ref: [xm, 14 * sg, 3], cut: true });
        A([[a, 15 * sg, 12], [b, 15 * sg, 12], [b, 9 * sg, DP], [a, 9 * sg, DP]], { n: 3, co: HOLDC, ci: TANKC, ref: [xm, 14 * sg, 15.5], cut: true });
        A([[a, sg, 0], [b, sg, 0], [b, sg, 1.8], [a, sg, 1.8]], { n: 17, co: '#AEBAC1', ref: [xm, 0, 0.9] });
        // side frames with their brackets
        for (let j = 0; j < 5; j++) {
          const x = a + (j + 0.5) * HL / 5, Y = (y) => y * sg, o = { n: 16, co: '#566672', cut: true };
          A([[x, Y(15), 7], [x, Y(15), 8.6], [x, Y(14.4), 8.6], [x, Y(13.6), 6.18]], o);
          A([[x, Y(15), 8.6], [x, Y(15), 10.4], [x, Y(14.4), 10.4], [x, Y(14.4), 8.6]], o);
          A([[x, Y(15), 10.4], [x, Y(15), 12], [x, Y(13.6), 13.05], [x, Y(14.4), 10.4]], o);
        }
      }
      // ore in every other hold, as it is loaded at sea
      if (h % 2) {
        const sec = [[0, 6.4], [3.5, 5.6], [6.5, 3.6], [8, 1.8]], xs = [[a + 1.2, 0], [a + 5, 1], [b - 5, 1], [b - 1.2, 0]];
        const pt = (j, k, sg) => [xs[j][0], sec[k][0] * sg, 1.8 + (sec[k][1] - 1.8) * xs[j][1]];
        for (let j = 1; j < xs.length; j++) for (let k = 1; k < sec.length; k++) for (const sg of [1, -1])
          A([pt(j - 1, k - 1, sg), pt(j, k - 1, sg), pt(j, k, sg), pt(j - 1, k, sg)], { n: 2, co: '#8A6E4B', ref: [xm, 0, 0], nl: true, cut: true });
      }
    }
    // transverse bulkheads, the ends of the wing tanks, and floors in the double bottom
    const half = (pts, x, sg) => pts.map(([y, z]) => [x, y * sg, z]);
    for (const x of HB) for (const sg of [1, -1]) {
      A(half([[0, 1.8], [8, 1.8], [15, 7], [15, 12], [9, DP], [0, DP]], x, sg), { n: 5, co: '#A7B8C2', cut: true });
      if (x === LO || x === HI) {
        A(half([[8, 1.8], [15, 7], [15, 1.8]], x, sg), { n: 4, co: TANKC, cut: true });
        A(half([[15, 12], [9, DP], [15, DP]], x, sg), { n: 3, co: TANKC, cut: true });
      }
    }
    for (let i = 0; i <= 30; i++) for (const sg of [1, -1]) A(half([[0, 0], [12.5, 0], [13.75, 0.335], [14.665, 1.25], [14.9, 1.8], [0, 1.8]], LO + i * (HI - LO) / 30, sg), { n: 14, co: '#CFD8DC', cut: true });

    // engine room: main engine and shaft
    box(16, 28, -4, 4, 3.4, 11, { n: 8, co: '#6C7A84' }, '-z');
    box(17, 27, -2.6, 2.6, 11, 13, { n: 8, co: '#5C6B75' }, '-z');
    const ring = (x, yc, zc, ry, rz, m) => { const r = []; for (let i = 0; i <= m; i++) { const a = i / m * 2 * Math.PI; r.push([x, yc + ry * Math.cos(a), zc + rz * Math.sin(a)]); } return r; };
    { const r0 = ring(5, 0, 4.6, 0.35, 0.35, 8), r1 = ring(16, 0, 4.6, 0.35, 0.35, 8); for (let k = 1; k < r0.length; k++) A([r0[k - 1], r1[k - 1], r1[k], r0[k]], { n: 8, co: '#8C979D', ref: [10, 0, 4.6], nl: true }); }
    // propeller: hub and four blades
    { const r0 = ring(3.6, 0, 4.6, 0.7, 0.7, 10), r1 = ring(5.0, 0, 4.6, 0.7, 0.7, 10);
      for (let k = 1; k < r0.length; k++) A([r0[k - 1], r1[k - 1], r1[k], r0[k]], { n: 9, co: '#A07F4C', ref: [4.3, 0, 4.6], nl: true });
      A(r0.slice(0, -1), { n: 9, co: '#A07F4C', ref: [4.3, 0, 4.6] });
      for (let i = 0; i < 4; i++) {
        const a0 = Math.PI / 4 + i * Math.PI / 2, pt = (r, da, dx) => [4.3 + dx, r * Math.cos(a0 + da), 4.6 + r * Math.sin(a0 + da)];
        A([pt(0.6, -0.42, -0.3), pt(2.5, -0.3, -0.3), pt(3.4, 0, 0), pt(2.5, 0.3, 0.3), pt(0.6, 0.42, 0.3)], { n: 9, co: '#B08D57', ci: '#9A7A48' });
      }
    }
    // skeg: the fin under the stern that carries the shaft out to the propeller
    { const xs = [5, 8, 12, 16, 20, 24, 27], lo = (x) => 3.6 * (32 - x) / 27, hi = (x) => zb(x) + 0.4;
      for (let i = 1; i < xs.length; i++) {
        const xa = xs[i - 1], xb = xs[i];
        for (const sg of [1, -1]) A([[xa, 0.9 * sg, lo(xa)], [xb, 0.9 * sg, lo(xb)], [xb, 0.9 * sg, hi(xb)], [xa, 0.9 * sg, hi(xa)]], { co: '#7A2E1F', ci: IN, ref: [xa, 0, 3] });
        A([[xa, -0.9, lo(xa)], [xb, -0.9, lo(xb)], [xb, 0.9, lo(xb)], [xa, 0.9, lo(xa)]], { co: '#7A2E1F', ref: [xa, 0, 6] });
      }
      A([[5, -0.9, lo(5)], [5, 0.9, lo(5)], [5, 0.9, hi(5)], [5, -0.9, hi(5)]], { co: '#7A2E1F', ref: [8, 0, 5] });
    }
    // rudder
    box(0.4, 3.0, -0.35, 0.35, 1.0, 8.0, { n: 10, co: '#7A2E1F' });
    // bulbous bow
    { const rs = [];
      for (const x of [171, 174, 177, 179, 181, 183, 184.5, 185.5, 186.1, 186.2]) { const k = x <= 179 ? 1 : Math.sqrt(Math.max(0, 1 - Math.pow((x - 179) / 7.2, 2))); rs.push(ring(x, 0, 4.4, 3.0 * k, 3.6 * k, 12)); }
      for (let i = 1; i < rs.length; i++) for (let k = 1; k < rs[i].length; k++) A([rs[i - 1][k - 1], rs[i][k - 1], rs[i][k], rs[i - 1][k]], { n: 12, co: '#7A2E1F', ci: IN, ref: [180, 0, 4.4], nl: true });
    }

    // accommodation: house, wheelhouse with bridge wings, windows, mast
    box(12, 25, -11, 11, DP, 28, { n: 6, co: WHITE }, '-z');
    box(17.5, 25, -8, 8, 28, 30.8, { n: 6, co: WHITE }, '-z');
    box(21.5, 25, -14.5, 14.5, 28, 28.4, { n: 6, co: '#D5D2C8' });
    box(20, 20.6, -0.3, 0.3, 30.8, 35, { n: 6, co: '#E07B2A' }, '-z');
    const win = (o) => Object.assign({ n: 6, co: GLASS, nl: true }, o);
    for (const z of [18.4, 21.2, 24, 26.8]) {
      A([[25.04, -10, z], [25.04, 10, z], [25.04, 10, z + 0.9], [25.04, -10, z + 0.9]], win({ ref: [20, 0, z] }));
      for (const sg of [1, -1]) A([[13, 11.04 * sg, z], [24, 11.04 * sg, z], [24, 11.04 * sg, z + 0.9], [13, 11.04 * sg, z + 0.9]], win({ ref: [18, 0, z] }));
    }
    A([[25.04, -7.6, 29.2], [25.04, 7.6, 29.2], [25.04, 7.6, 30.4], [25.04, -7.6, 30.4]], win({ ref: [20, 0, 29] }));
    for (const sg of [1, -1]) A([[18.5, 8.04 * sg, 29.2], [24.5, 8.04 * sg, 29.2], [24.5, 8.04 * sg, 30.4], [18.5, 8.04 * sg, 30.4]], win({ ref: [20, 0, 29] }));
    // funnel with a black top
    box(6.5, 11, -2.8, 2.8, DP, 31.2, { n: 7, co: '#B8432C' }, '-z');
    box(6.5, 11, -2.8, 2.8, 31.2, 32.8, { n: 7, co: '#1E262B' }, '-z');
    // free-fall lifeboat on its ramp over the stern, bow down
    tbox([3.6, 0, 19.8], 6.2, 1.4, 0.25, 0.5, { n: 13, co: '#5C6B75' });
    tbox([3.1, 0, 20.8], 6.4, 2.6, 2.0, 0.5, { n: 13, co: '#E8762B' });
    tbox([2.5, 0, 21.95], 4.2, 2.0, 0.6, 0.5, { n: 13, co: '#F08A3E' });
    box(5.6, 6.0, -0.9, 0.9, DP, 20.9, { n: 13, co: '#5C6B75' }, '-z');
    box(1.4, 1.8, -0.9, 0.9, DP, 18.6, { n: 13, co: '#5C6B75' }, '-z');

    // the side cut away: plating to port of the centreline, from the stern to the forward hold
    for (const q of polys) if (q.cut && !q.tag && q.c[0] < -0.05 && q.c[2] + X0 > 6 && q.c[2] + X0 < HI + 0.5) q.tag = 2;

    const ANCH = { 1: [(HB[4] + HB[5]) / 2, 0, 19.6], 2: [96, 0, 6.8], 3: [50, 12.2, 14.4], 4: [58, 11.5, 4.4], 5: [HB[5], 5, 11], 6: [25, -6, 23],
      7: [8.75, 0, 33.4], 8: [22, 0, 9], 9: [4.3, -2.4, 7.0], 10: [1.7, -0.4, 1.6], 11: [174, 0, 19.6], 12: [184.5, 0, 4.4],
      13: [2.8, 0, 22.6], 14: [75, 2, 1.8], 15: [70, -9, 17.3], 16: [HB[6] + 4.6, 14.4, 9.5], 17: [112, -1, 0.9] };
    const anch = {}; for (const k in ANCH) anch[k] = [W(...ANCH[k]), exOf({ n: +k })];
    // a part's number goes when all of its plates are peeled away
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    return { polys, anch, tag: TAG, maxPeel: 2, home: { yaw: 1.0, pitch: 0.33 }, T: W(93, 0, 10), D: 900, fw: 188, fh: 100, sp: 0.25,
      narrow: { yaw: 0.62, pitch: 0.42, fw: 146, fh: 140 } };
  }

  // ---------------- drawing: WebGL with a depth buffer, numbers and the part name on a 2D canvas above it
  const MODELS = { hull, bulk }, BUILT = {};
  const model = (id) => BUILT[id] || (BUILT[id] = MODELS[id]());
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
  // meshes: filled plates (opaque and the see-through cuts), holes, and plate edges
  function meshes(M) {
    const fill = [], caps = [], holes = [], lines = [];
    const put = (arr, p, q) => arr.push(p[0], p[1], p[2], q.n[0], q.n[1], q.n[2], ...q.co, ...q.ci, q.n0, q.tag, ...q.ex);
    for (const q of M.polys) {
      const pts = q.flip ? q.p.slice().reverse() : q.p;
      const arr = q.a < 1 ? caps : fill;
      for (let i = 1; i < pts.length - 1; i++) { put(arr, pts[0], q); put(arr, pts[i], q); put(arr, pts[i + 1], q); }
      if (!q.nl) for (let i = 0; i < q.p.length; i++) { put(lines, q.p[i], q); put(lines, q.p[(i + 1) % q.p.length], q); }
      if (q.hw) for (const [c, r] of q.hw) for (let i = 1; i < r.length; i++) { put(holes, c, q); put(holes, r[i - 1], q); put(holes, r[i], q); }
    }
    return { fill, caps, holes, lines };
  }
  const VS = 'attribute vec3 p,n,co,ci,e;attribute vec2 m;uniform mat4 M;uniform mat3 Rv;uniform float spread;varying vec3 vn,vco,vci;varying vec2 vm;'
    + 'void main(){gl_Position=M*vec4(p+e*spread,1.);vn=Rv*n;vco=co/255.;vci=ci/255.;vm=m;}';
  const FS = 'precision mediump float;varying vec3 vn,vco,vci;varying vec2 vm;uniform float sel,hov,peel,alpha;uniform vec4 fixc;'
    + 'void main(){if(vm.y>.5&&vm.y<peel+.5)discard;'
    + 'if(fixc.a>0.){gl_FragColor=fixc;return;}'
    + 'bool f=gl_FrontFacing;vec3 nn=normalize(f?vn:-vn);vec3 c=(f?vco:vci)*(.58+.42*max(0.,dot(nn,normalize(vec3(-.35,.6,.72)))));'
    + 'float h=abs(vm.x-sel)<.5?.6:(abs(vm.x-hov)<.5?.35:0.);gl_FragColor=vec4(mix(c,vec3(.878,.482,.165),h),alpha);}';
  function setup(cv) {
    const gl = cv.getContext('webgl', { antialias: true, premultipliedAlpha: false });
    if (!gl) return null;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr);
    const at = {}; for (const a of ['p', 'n', 'co', 'ci', 'm', 'e']) { at[a] = gl.getAttribLocation(pr, a); gl.enableVertexAttribArray(at[a]); }
    const un = {}; for (const u of ['M', 'Rv', 'sel', 'hov', 'peel', 'alpha', 'fixc', 'spread']) un[u] = gl.getUniformLocation(pr, u);
    return { gl, at, un, bufs: new Map() };
  }
  // the model's vertex buffers on this canvas, made the first time it is drawn there
  function buffers(G, M) {
    let buf = G.bufs.get(M);
    if (!buf) {
      const gl = G.gl, ms = meshes(M); buf = {};
      for (const k in ms) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(ms[k]), gl.STATIC_DRAW); buf[k] = [b, ms[k].length / 17]; }
      G.bufs.set(M, buf);
    }
    return buf;
  }
  function draw() {
    V.dirty = false;
    const cv = V.cv, G = V.gl, M = V.M; if (!cv || !cv.isConnected || !G || !M) return;
    const { gl, at, un } = G, buf = buffers(G, M), w = cv.width, h = cv.height, C = cam(w, h);
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    gl.uniformMatrix4fv(un.M, false, mvp(C, w, h));
    const R = C.Rm; gl.uniformMatrix3fv(un.Rv, false, [R[0][0], R[1][0], R[2][0], R[0][1], R[1][1], R[2][1], R[0][2], R[1][2], R[2][2]]);
    gl.uniform1f(un.sel, V.part || -9); gl.uniform1f(un.hov, V.hover || -9); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.spread, V.spread);
    const run = (k, mode) => {
      const [b, n] = buf[k]; if (!n) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      const o = [['p', 3, 0], ['n', 3, 3], ['co', 3, 6], ['ci', 3, 9], ['m', 2, 12], ['e', 3, 14]];
      for (const [a, s, off] of o) gl.vertexAttribPointer(at[a], s, gl.FLOAT, false, 68, off * 4);
      gl.drawArrays(mode, 0, n);
    };
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 2);
    gl.uniform1f(un.alpha, 1); gl.uniform4f(un.fixc, 0, 0, 0, 0); gl.depthMask(true);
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
    let best = null, bt = Infinity;
    for (const q of M.polys) {
      if (q.tag && q.tag <= V.peel) continue;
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
