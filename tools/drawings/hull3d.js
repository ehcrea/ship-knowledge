// Hull structure in 3D: a 15 m slice of the bulk carrier's midship section, built from flat plates in the
// units of the 2D section (hull_section.py) and drawn on a canvas, far plates first, with flat shading.
// Drag turns it, pinch or Ctrl + wheel zooms, a tap or click picks a part. Installed by hull3d.py.
const H3D = (() => {
  const CX = 500, BASE = 322, LZ = 120, HZ = 100;
  const WEB = [-100, -60, -20, 20, 60, 100], ZS = [-LZ, -100, -60, -20, 20, 60, 100, LZ];
  const IN = '#B9C3C8', TANKC = '#C9D9E2', HOLDC = '#D9D2C1', STEEL = '#4A5A66';
  const W = (x, y, z) => [x - CX, BASE - y, z];
  const mir = (pts) => pts.map(([x, y]) => [2 * CX - x, y]);
  const polys = [];
  // Spread apart: how far each part moves (world units: x to starboard, y up), sg = -1 port, 0 centre, 1 starboard.
  const EXD = { 15: [0, 110], 14: [0, 70], 13: [0.45, 55], 12: [1, 25], 9: [1, 0], 10: [0.5, 0], 11: [0.55, 30], 7: [0.55, -20],
    19: [0.8, -40], 8: [1.15, -70], 2: [0, -80], 1: [0, -110], 5: [0, -50], 4: [0, -30], 18: [0, -30], 6: [0, 25], 16: [0, 80], 3: [0, -50] };
  const EX = (n, sg) => { const d = EXD[n] || [0, 0]; return [d[0] * sg * 80, d[1], 0]; };
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // One flat polygon. o: n (part), co (colour on the side away from ref), ci (colour towards ref), tag (peel level
  // that hides it), a (opacity), holes (decals: [x, y, rx, ry] in the section), ref (a point on the inner side).
  function add(pts, o) {
    const c = pts.reduce((s, p) => [s[0] + p[0], s[1] + p[1], s[2] + p[2]], [0, 0, 0]).map((v) => v / pts.length);
    let n = norm(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])));
    if (o.ref && dot(n, sub(c, o.ref)) < 0) n = n.map((v) => -v);
    const sg = Math.abs(c[0]) < 30 ? 0 : Math.sign(c[0]);
    polys.push({ ex: EX(o.host || o.n, sg), p: pts, c, n, n0: o.n, co: hex(o.co), ci: hex(o.ci || o.co), tag: o.tag || 0, a: o.a || 1, holes: o.holes, cap: !!o.cap });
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


  // ---------------- drawing: WebGL with a depth buffer, numbers and the part name on a 2D canvas above it
  const V = { yaw: -0.72, pitch: 0.4, zoom: 1, part: 0, hover: 0, numbers: true, peel: 0, spread: 0, spreadTo: 0, cv: null, ui: null, gl: null, dirty: false, dots: [], cw: 1000, ch: 560, name: String, pick: () => {} };
  const HOME = { yaw: -0.72, pitch: 0.4, zoom: 1 };
  const D = 1700, T = [0, 135, 0];
  function cam(w, h) {
    const cy = Math.cos(V.yaw), sy = Math.sin(V.yaw), cp = Math.cos(V.pitch), sp = Math.sin(V.pitch);
    const rot = (v) => { const x1 = v[0] * cy + v[2] * sy, z1 = -v[0] * sy + v[2] * cy; return [x1, v[1] * cp - z1 * sp, v[1] * sp + z1 * cp]; };
    const inv = (r) => { const z1 = -r[1] * sp + r[2] * cp; return [r[0] * cy - z1 * sy, r[1] * cp + r[2] * sp, r[0] * sy + z1 * cy]; };
    const F = D * Math.min(w / 660, h / 500) * V.zoom / (1 + 0.55 * V.spread), ox = w / 2, oy = h * 0.5;
    const proj = (p) => { const r = rot(sub(p, T)), k = F / (D - r[2]); return [ox + r[0] * k, oy - r[1] * k, r[2]]; };
    const Rm = [[cy, 0, sy], [sy * sp, cp, -cy * sp], [-sy * cp, sp, cy * cp]];
    return { rot, inv, F, ox, oy, proj, Rm };
  }
  // the matrix from the model to clip space, column-major
  function mvp(C, w, h) {
    const R = C.Rm, t = R.map((row) => -dot(row, T)); t[2] -= D;
    const n = 50, f = 6000, A = -(f + n) / (f - n), B = -2 * f * n / (f - n), cy0 = 1 - 2 * C.oy / h, sx = 2 * C.F / w, sy0 = 2 * C.F / h;
    const E = [[...R[0], t[0]], [...R[1], t[1]], [...R[2], t[2]], [0, 0, 0, 1]];
    const P = [[sx, 0, 0, 0], [0, sy0, -cy0, 0], [0, 0, A, B], [0, 0, -1, 0]];
    const M = P.map((row) => [0, 1, 2, 3].map((j) => row.reduce((s, v, k) => s + v * E[k][j], 0)));
    const out = []; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) out.push(M[i][j]);
    return out;
  }
  // meshes: filled plates (opaque and the see-through cuts), holes, and plate edges
  function meshes() {
    const fill = [], caps = [], holes = [], lines = [];
    const put = (arr, p, q) => arr.push(p[0], p[1], p[2], q.n[0], q.n[1], q.n[2], ...q.co, ...q.ci, q.n0, q.tag, ...q.ex);
    for (const q of polys) {
      let pts = q.p;
      if (dot(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])), q.n) < 0) pts = pts.slice().reverse();
      const arr = q.a < 1 ? caps : fill;
      for (let i = 1; i < pts.length - 1; i++) { put(arr, pts[0], q); put(arr, pts[i], q); put(arr, pts[i + 1], q); }
      for (let i = 0; i < q.p.length; i++) { put(lines, q.p[i], q); put(lines, q.p[(i + 1) % q.p.length], q); }
      if (q.holes) for (const [hx, hy, rx, ry] of q.holes) {
        const z = q.p[0][2], c = W(hx, hy, z);
        for (let a = 0; a < 360; a += 30) {
          const e = (b) => W(hx + rx * Math.cos(b * Math.PI / 180), hy + ry * Math.sin(b * Math.PI / 180), z);
          put(holes, c, q); put(holes, e(a), q); put(holes, e(a + 30), q);
        }
      }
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
    const ms = meshes(), buf = {};
    for (const k in ms) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(ms[k]), gl.STATIC_DRAW); buf[k] = [b, ms[k].length / 17]; }
    const at = {}; for (const a of ['p', 'n', 'co', 'ci', 'm', 'e']) { at[a] = gl.getAttribLocation(pr, a); gl.enableVertexAttribArray(at[a]); }
    const un = {}; for (const u of ['M', 'Rv', 'sel', 'hov', 'peel', 'alpha', 'fixc', 'spread']) un[u] = gl.getUniformLocation(pr, u);
    return { gl, buf, at, un };
  }
  function draw() {
    V.dirty = false;
    const cv = V.cv, G = V.gl; if (!cv || !cv.isConnected || !G) return;
    const { gl, buf, at, un } = G, w = cv.width, h = cv.height, C = cam(w, h);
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
    if (V.numbers) for (const k in ANCH) {
      const n = +k; if (TAG[n] && TAG[n] <= V.peel) continue;
      const [x, y, z] = ANCH[k], e = EX(n === 17 ? 13 : n, Math.abs(x - CX) < 30 ? 0 : Math.sign(x - CX)), w0 = W(x, y, z), p = C.proj([w0[0] + e[0] * V.spread, w0[1] + e[1] * V.spread, w0[2]]), on = n === V.part;
      g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fillStyle = on ? '#E07B2A' : '#0B2233'; g.fill();
      g.lineWidth = 2 * dpr; g.strokeStyle = '#F3F0E8'; g.stroke();
      g.fillStyle = '#FFFFFF'; g.font = '700 ' + Math.round(11 * dpr) + 'px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(String(n), p[0], p[1] + 0.5 * dpr);
      V.dots.push([n, p[0], p[1], r * 1.35]);
    }
    const n = V.hover || V.part;
    if (n && !(TAG[n] && TAG[n] <= V.peel)) {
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
    const cv = V.cv, b = cv.getBoundingClientRect(), k = cv.width / b.width, px = (ev.clientX - b.left) * k, py = (ev.clientY - b.top) * k;
    for (const [n, dx, dy, r] of V.dots) if (Math.hypot(dx - px, dy - py) <= r) return n;
    const C = cam(cv.width, cv.height), o = T.map((v, i) => v + C.inv([0, 0, D])[i]), d = C.inv([(px - C.ox) / C.F, -(py - C.oy) / C.F, -1]);
    let best = null, bt = Infinity;
    for (const q of polys) {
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
    return best;
  }
  function size() {
    const cv = V.cv; if (!cv) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (w && h && (w !== cv.width || h !== cv.height)) { cv.width = w; cv.height = h; V.cw = w; V.ch = h; }
    if (V.ui && (V.ui.width !== cv.width || V.ui.height !== cv.height)) { V.ui.width = cv.width; V.ui.height = cv.height; }
    redraw();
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
        V.zoom = Math.max(0.6, Math.min(4, pinch.z * d / pinch.d)); moved += 99;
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
    cv.addEventListener('wheel', (e) => { if (!e.ctrlKey) return; e.preventDefault(); V.zoom = Math.max(0.6, Math.min(4, V.zoom * Math.exp(-e.deltaY * 0.01))); redraw(); }, { passive: false });
    if (window.ResizeObserver) new ResizeObserver(size).observe(cv);
    // a short turn when it opens, so it is clear that the model moves
    const t0 = performance.now(), y1 = V.yaw;
    const spin = (t) => { const f = Math.min(1, (t - t0) / 900), e2 = 1 - Math.pow(1 - f, 3); V.yaw = y1 + 0.5 * (1 - e2); draw(); if (f < 1 && V.cv === cv) requestAnimationFrame(spin); };
    size(); requestAnimationFrame(spin);
  }
  return {
    get cw() { return V.cw; }, get ch() { return V.ch; },
    // After each render: find the canvas, and draw what the page state asks for.
    sync(st, name, pick) {
      const cv = document.querySelector('canvas[data-hull3d]');
      if (!cv) { V.cv = null; return; }
      V.ui = document.querySelector('canvas[data-hull3d-ui]');
      if (cv !== V.cv) attach(cv);
      V.part = st.part; V.numbers = st.numbers; V.peel = st.peel || 0; V.name = name; V.pick = pick;
      const to = st.spread ? 1 : 0;
      if (to !== V.spreadTo) {
        V.spreadTo = to; const from = V.spread, t0 = performance.now();
        const step = (t) => { const f = Math.min(1, (t - t0) / 700), e = f < .5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2; V.spread = from + (to - from) * e; draw(); if (f < 1 && V.spreadTo === to) requestAnimationFrame(step); };
        requestAnimationFrame(step);
      }
      size();
    },
    zoomBy(f) { V.zoom = f ? Math.max(0.6, Math.min(4, V.zoom * f)) : 1; redraw(); },
    reset() { Object.assign(V, HOME); redraw(); },
    turnTo(yaw, pitch) { V.yaw = yaw; V.pitch = pitch; redraw(); },
  };
})();
