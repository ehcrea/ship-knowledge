// Set sail!: a 3D sailing game. Plain WebGL, no library. Installed into the page by sail.py; edit this file, not that block.
// Session 1 of docs/PLAN_SET_SAIL.md: the sea, a simple hull that floats on it, and the drawing loop. The way the boat
// drives and steers here is a stand-in; the real sailing physics comes in session 2.
//
// World: x east, y up, z south, in metres. Boat: x forward, y up, z to starboard, with the origin amidships on the waterline.
// Everything is sent to the graphics card relative to the boat, so positions stay small and exact on phones.
const SAIL = ((t) => {
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2, RAD = Math.PI / 180, G = 9.81, KT = 1852 / 3600;
  const turn = (a) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; }; // an angle between -180° and 180°

  // ---------------- the sea
  // The sum of a few sine waves, each running at its real deep-water speed c = √(g λ / 2π) ≈ 1.25 √λ. The first NV shape the
  // surface and lift the boat; the rest are ripples too small to lift anything, which only catch the light.
  // [wavelength m, height from the middle to the crest m, direction off the wind °, start of the phase]
  const NV = 6, WAVES = [[24, 0.07, 6, 0.3], [16.3, 0.09, -14, 2.1], [11, 0.07, 22, 4.4], [7.1, 0.05, -31, 1.2], [4.7, 0.034, 38, 5.3], [3.1, 0.02, -9, 3.7],
    [1.9, 0.017, 27, 0.9], [1.27, 0.012, -42, 2.8], [0.83, 0.0085, 12, 4.9], [0.57, 0.0058, 61, 1.7], [0.41, 0.004, -67, 3.1]]
    .map(([L, a, d, ph]) => ({ L, a, d: d * RAD, ph, k: TAU / L, w: Math.sqrt(G * TAU / L) }));
  const SEAS = { calm: 0.3, moderate: 1, fresh: 2 }, SEA_IDS = Object.keys(SEAS);
  // wind from `from` (radians, clockwise from north): the waves run the other way
  const mkSea = (id, from) => ({ id, amp: SEAS[id], from, W: WAVES.map((o) => { const b = from + Math.PI + o.d; return { kx: Math.sin(b) * o.k, kz: -Math.cos(b) * o.k, a: o.a, w: o.w, ph: o.ph, L: o.L }; }) });
  // The phase of each wave at a point, brought back to one turn. The shader adds only the small distance from there.
  const phase = (o, x, z, time) => { const p = (o.kx * x + o.kz * z - o.w * time + o.ph) % TAU; return p < 0 ? p + TAU : p; };
  // Far from the boat the grid is too coarse for the short waves, so they fade out there. Anything that floats far off uses
  // the same fade (dist: metres from the boat), to sit on the water that is seen.
  const fadeFrom = (L) => L * 5, fadeTo = (L) => L * 10;
  const sstep = (a, b, x) => { const k = clamp((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
  function height(sea, x, z, time, dist) { let h = 0; for (let i = 0; i < NV; i++) { const o = sea.W[i]; h += o.a * (dist ? 1 - sstep(fadeFrom(o.L), fadeTo(o.L), dist) : 1) * Math.sin(phase(o, x, z, time)); } return h * sea.amp; }

  // ---------------- the boat
  const B = { loa: 15, lwl: 13, beam: 4.4, draught: 2.3, m: 14000, gm: 1.3, vmax: 7.5 * KT, vast: 3 * KT };
  // Points of the waterplane where the sea is felt, with their weights: the middle of the boat counts most.
  const FEEL = [-5.4, -3.6, -1.8, 0, 1.8, 3.6, 5.2].flatMap((x) => [-1.2, 0, 1.2].map((z) => ({ x, z, w: (1 - (x / 7) * (x / 7)) * (z ? 0.8 : 1) })));
  const SW = FEEL.reduce((s, f) => s + f.w, 0), SX = FEEL.reduce((s, f) => s + f.w * f.x, 0) / SW;
  const SXX = FEEL.reduce((s, f) => s + f.w * (f.x - SX) * (f.x - SX), 0), SZZ = FEEL.reduce((s, f) => s + f.w * f.z * f.z, 0);
  // The flat plane that lies best on the water under the hull: its height, and its slope along and across the boat.
  function under(sea, S, time) {
    const sh = Math.sin(S.hdg), ch = Math.cos(S.hdg); let a = 0, b = 0, c = 0;
    for (const f of FEEL) { const h = height(sea, S.p[0] + f.x * sh + f.z * ch, S.p[2] - f.x * ch + f.z * sh, time); a += f.w * h; b += f.w * (f.x - SX) * h; c += f.w * f.z * h; }
    b /= SXX; return { h: a / SW - b * SX, al: b, ac: c / SZZ };
  }
  const STEP = 1 / 120;
  // Own frequency (rad/s) and damping of the three motions: heave, pitch, heel. For heel, ω² = g · GM / k², k ≈ 0.4 × beam.
  const M = { heave: [2.6, 0.45], pitch: [2.9, 0.4], heel: [Math.sqrt(G * B.gm) / (0.4 * B.beam), 0.16] };
  function newState(sea) {
    const S = { t: 0, acc: 0, p: [0, 0, 0], hdg: 40 * RAD, pitch: 0, heel: 0, u: 0, r: 0, vy: 0, vp: 0, vh: 0, sea: sea || mkSea('moderate', 250 * RAD) };
    const w = under(S.sea, S, 0); S.p[1] = w.h; S.pitch = Math.atan(w.al); S.heel = -Math.atan(w.ac); S.w0 = w; keep(S); return S;
  }
  const keep = (S) => { S.o = { p: S.p, hdg: S.hdg, pitch: S.pitch, heel: S.heel, t: S.t }; };
  // C: thr -1..1 and rud -1..1 (to starboard positive)
  function step(S, C) {
    S.t += STEP; if (S.seaTo != null) { const d = S.seaTo - S.sea.amp, k = STEP * 0.4; S.sea.amp += clamp(d, -k, k); if (Math.abs(d) <= k) S.seaTo = null; } // a new sea builds up over a few seconds
    // stand-in for the drive, until the forces of session 2
    const want = C.thr >= 0 ? C.thr * B.vmax : C.thr * B.vast;
    S.u += (want - S.u) * STEP / 5; S.r += (C.rud * S.u / 36 - S.r) * STEP / 0.8;
    S.hdg = turn(S.hdg + S.r * STEP);
    S.p = [S.p[0] + Math.sin(S.hdg) * S.u * STEP, S.p[1], S.p[2] - Math.cos(S.hdg) * S.u * STEP];
    // heave, pitch and heel swing about the water under the hull; the damping works against the water's own movement
    const w = under(S.sea, S, S.t), o = S.w0; S.w0 = w;
    const swing = (x, v, to, was, [wn, z]) => v + (wn * wn * (to - x) - 2 * z * wn * (v - (to - was) / STEP)) * STEP;
    S.vy = swing(S.p[1], S.vy, w.h, o.h, M.heave); S.p[1] += S.vy * STEP;
    S.vp = swing(S.pitch, S.vp, Math.atan(w.al), Math.atan(o.al), M.pitch); S.pitch += S.vp * STEP;
    S.vh = swing(S.heel, S.vh, -Math.atan(w.ac), -Math.atan(o.ac), M.heel); S.heel += S.vh * STEP;
  }
  function advance(S, C, dt) { S.acc += Math.min(dt, 0.25); while (S.acc >= STEP - 1e-12) { keep(S); step(S, C); S.acc -= STEP; } return S; }
  // What to draw: the boat moves in steps of 1/120 s and a frame falls somewhere between two of them. The picture shows the
  // boat, and the sea, where they are at that moment, so the motion is even at any frame rate.
  function between(S) {
    const u = clamp(S.acc / STEP, 0, 1), o = S.o, f = (a, b) => a + (b - a) * u;
    return { t: f(o.t, S.t), p: [f(o.p[0], S.p[0]), f(o.p[1], S.p[1]), f(o.p[2], S.p[2])], hdg: o.hdg + turn(S.hdg - o.hdg) * u, pitch: f(o.pitch, S.pitch), heel: f(o.heel, S.heel), u: S.u, sea: S.sea };
  }
  // The boat's own axes in the world: forward, up, starboard. Bow up and heel to starboard are positive.
  function axes(V) {
    const sh = Math.sin(V.hdg), ch = Math.cos(V.hdg), cp = Math.cos(V.pitch), f = [sh * cp, Math.sin(V.pitch), -ch * cp], s0 = [ch, 0, sh], u0 = cross(s0, f), c = Math.cos(V.heel), s = Math.sin(V.heel);
    return { f, u: add(mul(u0, c), mul(s0, s)), s: add(mul(s0, c), mul(u0, -s)) };
  }
  const place = (A, q) => add(add(mul(A.f, q[0]), mul(A.u, q[1])), mul(A.s, q[2]));

  // ---------------- shapes
  const NF = 10; // floats a vertex: place, normal, colour, kind (1: the hull, painted by height)
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const CK = { x0: -6.3, x1: -2.5, z: 1.15, floor: 0.22, top: 0.24 }; // the cockpit: its opening, the floor, and the coaming above the deck
  const deckY = (x) => 1.05 + 0.45 * ((x + 7.5) / 15) ** 2;
  const halfB = (x) => { const u = (x + 7.5) / 15; return Math.max(0.03, 2.2 * (u < 0.45 ? 0.76 + 0.24 * Math.sin(u / 0.45 * Math.PI / 2) : Math.pow(Math.max(0, Math.cos((u - 0.45) / 0.55 * Math.PI / 2)), 0.8))); };
  const botY = (x) => x > 6.3 ? (deckY(x) - 0.04) * Math.pow((x - 6.3) / 1.2, 1.2) : x < -6.7 ? (-6.7 - x) / 0.8 * 0.4 : -0.75 * Math.pow(Math.max(0, 1 - ((x + 0.2) / 6.5) ** 2), 0.8);
  function boatMesh() {
    const T = [], IN = [], tri = (O, a, b, c, col, n, k) => { const N = n || (() => { const m = norm(cross(sub(b, a), sub(c, a))); return [m, m, m]; })(); [a, b, c].forEach((p, i) => O.push(...p, ...N[i], ...col, k || 0)); };
    const quad = (O, a, b, c, d, col, n, k) => { tri(O, a, b, c, col, n && [n[0], n[1], n[2]], k); tri(O, a, c, d, col, n && [n[0], n[2], n[3]], k); };
    const box = (O, x0, x1, y0, y1, z0, z1, col) => { const P = (i) => [i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0]; for (const f of [[0, 2, 3, 1], [4, 5, 7, 6], [0, 4, 6, 2], [1, 3, 7, 5], [2, 6, 7, 3], [0, 1, 5, 4]]) quad(O, ...f.map(P), col); };
    const XS = []; for (let x = -7.5; x < 7.49; x += 0.3) XS.push(+x.toFixed(3)); XS.push(7.5); for (const c of [CK.x0, CK.x1]) if (!XS.includes(c)) XS.push(c); XS.sort((a, b) => a - b);
    const NVV = 14, at = (x, v, sd) => { const a = v * Math.PI / 2, b = halfB(x), y0 = botY(x), y1 = deckY(x); return [x, y0 + (y1 - y0) * (1 - Math.pow(Math.sin(a), 1.1)), sd * b * Math.pow(Math.max(0, Math.cos(a)), 0.75)]; };
    const nAt = (x, v, sd) => { const e = 0.02, X0 = Math.max(-7.5, x - e), X1 = Math.min(7.5, x + e), v0 = Math.max(0, v - 0.02), v1 = Math.min(1, v + 0.02); const n = norm(cross(sub(at(X1, v, sd), at(X0, v, sd)), sub(at(x, v1, sd), at(x, v0, sd)))); return n[2] * sd < -0.001 || (Math.abs(n[2]) <= 0.001 && n[1] > 0) ? mul(n, -1) : n; };
    const NAVY = rgb('#1C3A4F'), DECK = rgb('#E9E4D6'), TEAK = rgb('#B98F5C'), WHITE = rgb('#F4F2EC'), GLASS = rgb('#22384A'), METAL = rgb('#A9B4BA'), LEAD = rgb('#4A5A66');
    for (const sd of [-1, 1]) for (let i = 0; i + 1 < XS.length; i++) for (let j = 0; j < NVV; j++) {
      const a = XS[i], b = XS[i + 1], v = j / NVV, w = (j + 1) / NVV;
      quad(T, at(a, v, sd), at(b, v, sd), at(b, w, sd), at(a, w, sd), NAVY, [nAt(a, v, sd), nAt(b, v, sd), nAt(b, w, sd), nAt(a, w, sd)], 1);
    }
    for (let j = 0; j < NVV; j++) { const v = j / NVV, w = (j + 1) / NVV, n = [-1, 0, 0]; quad(T, at(-7.5, v, -1), at(-7.5, v, 1), at(-7.5, w, 1), at(-7.5, w, -1), NAVY, [n, n, n, n], 1); }
    // the deck, with the cockpit left open
    const D = (x, z) => [x, deckY(x), z];
    for (let i = 0; i + 1 < XS.length; i++) {
      const a = XS[i], b = XS[i + 1], A = halfB(a), E = halfB(b), open = a >= CK.x0 && b <= CK.x1;
      if (open) for (const s of [-1, 1]) quad(T, D(a, s * CK.z), D(b, s * CK.z), D(b, s * E), D(a, s * A), DECK, null);
      else quad(T, D(a, -A), D(b, -E), D(b, E), D(a, A), DECK, null);
    }
    // the cockpit: coaming, inner walls, floor and two benches. They go in their own list, so a test can count their pixels.
    const top = deckY(CK.x1) + CK.top, w = 0.1, { x0, x1, z, floor } = CK;
    for (const s of [-1, 1]) { const o = s * (z + w), i = s * z; box(T, x0 - w, x1 + w, deckY(x0) - 0.05, top, Math.min(i, o), Math.max(i, o), WHITE); }
    box(T, x0 - w, x0, deckY(x0) - 0.05, top, -z, z, WHITE); box(T, x1, x1 + w, deckY(x0) - 0.05, top, -z, z, WHITE);
    for (const s of [-1, 1]) quad(IN, [x0, floor, s * z], [x1, floor, s * z], [x1, top, s * z], [x0, top, s * z], WHITE, null);
    quad(IN, [x0, floor, -z], [x0, floor, z], [x0, top, z], [x0, top, -z], WHITE, null); quad(IN, [x1, floor, -z], [x1, floor, z], [x1, top, z], [x1, top, -z], WHITE, null);
    quad(IN, [x0, floor, -z], [x1, floor, -z], [x1, floor, z], [x0, floor, z], TEAK, [0, 1, 2, 3].map(() => [0, 1, 0]));
    for (const s of [-1, 1]) box(IN, x0 + 1.5, x1, floor, floor + 0.45, Math.min(s * z, s * 0.62), Math.max(s * z, s * 0.62), TEAK);
    // the deckhouse, a bare mast and boom, the keel with its bulb, and the rudder
    box(T, -2.2, 1.9, 1.1, 1.75, -1.15, 1.15, WHITE); for (const s of [-1, 1]) box(T, -1.8, 1.4, 1.35, 1.6, s * 1.16 - 0.01, s * 1.16 + 0.01, GLASS);
    box(T, 1.05, 1.25, 1.2, 20, -0.08, 0.08, METAL); box(T, -4.6, 1.05, 2.95, 3.12, -0.07, 0.07, METAL);
    box(T, -0.9, 1.1, -2.1, -0.6, -0.1, 0.1, LEAD); box(T, -1.4, 1.5, -2.3, -2.0, -0.24, 0.24, LEAD); box(T, -6.3, -5.7, -1.7, 0.1, -0.05, 0.05, LEAD);
    // The lid: a sheet over the cockpit that is never seen. It is drawn into the depth buffer only, after the boat and before
    // the sea, so water that lies lower than the coaming cannot show inside the boat, however she heels or pitches.
    const lid = [[x0, top, -z], [x1, top, -z], [x1, top, z], [x0, top, -z], [x1, top, z], [x0, top, z]].flatMap((p) => [...p, 0, 1, 0, 1, 1, 1, 0]);
    return { out: T, inside: IN, lid };
  }
  // The sea's grid: rings around the boat, fine near her and ever wider towards the horizon.
  function grid(seg) {
    const R = [0]; let r = 0.4; while (r < 13000) { R.push(r); r *= r < 220 ? 1 + 10.2 / seg : 1 + 30 / seg; }
    const P = [0, 0], I = []; for (let i = 1; i < R.length; i++) for (let k = 0; k < seg; k++) P.push(R[i] * Math.cos(k / seg * TAU), R[i] * Math.sin(k / seg * TAU));
    const id = (i, k) => i ? 1 + (i - 1) * seg + k % seg : 0;
    for (let i = 0; i + 1 < R.length; i++) for (let k = 0; k < seg; k++) { I.push(id(i, k), id(i + 1, k), id(i + 1, k + 1)); if (i) I.push(id(i, k), id(i + 1, k + 1), id(i, k + 1)); }
    return { P, I };
  }

  // ---------------- shaders
  const SUN = norm([0.45, 0.52, 0.42]), NW = WAVES.length;
  const num = (v) => v.map((x) => x.toFixed(4)).join(',');
  const SKY = 'const vec3 sun=vec3(' + num(SUN) + ');vec3 sky(vec3 d){float u=max(d.y,0.);vec3 c=mix(vec3(.80,.87,.90),vec3(.27,.49,.72),pow(u,.5));float s=max(dot(d,sun),0.);return c+vec3(1.,.9,.7)*(.10*pow(s,8.)+.16*pow(s,64.));}'
    + 'float dith(){return (fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5)/255.;}';
  const BVS = 'attribute vec3 p,n,c;attribute float k;uniform mat4 VP,Mo;varying vec3 vn,vc,vw;varying vec2 vk;void main(){vec4 w=Mo*vec4(p,1.);vw=w.xyz;vn=mat3(Mo[0].xyz,Mo[1].xyz,Mo[2].xyz)*n;vc=c;vk=vec2(k,p.y);gl_Position=VP*w;}';
  const BFS = SKY + 'uniform vec3 eye;uniform vec4 flat_;varying vec3 vn,vc,vw;varying vec2 vk;void main(){if(flat_.a>0.){gl_FragColor=vec4(flat_.rgb,1.);return;}vec3 v=normalize(eye-vw),n=normalize(vn);if(dot(n,v)<0.)n=-n;'
    + 'vec3 c=vc;if(vk.x>.5)c=vk.y<.06?vec3(.48,.18,.12):vk.y<.17?vec3(.95,.94,.91):vc;'
    + 'vec3 l=vec3(.52,.58,.64)*(.8+.2*n.y)+vec3(.74,.69,.60)*max(dot(n,sun),0.);float f=pow(1.-max(dot(n,v),0.),4.);vec3 o=c*l;o=mix(o,sky(reflect(-v,n)),vk.x*f*.35);o+=vk.x*vec3(.35)*pow(max(dot(reflect(-sun,n),v),0.),40.);gl_FragColor=vec4(o+dith(),1.);}';
  // The same waves as height() above: W holds each wave's direction and size, height, and phase at the boat; L its length.
  const WVS = 'attribute vec2 a;uniform mat4 VP;uniform PR vec4 W[' + NW + '];uniform PR float L[' + NW + '];uniform float lift;varying PR vec3 vw;void main(){float r=length(a),h=0.;'
    + 'for(int i=0;i<' + NV + ';i++)h+=W[i].z*(1.-smoothstep(L[i]*5.,L[i]*10.,r))*sin(dot(W[i].xy,a)+W[i].w);vw=vec3(a.x,h-lift,a.y);gl_Position=VP*vec4(vw,1.);}';
  const WFS = SKY + 'uniform PR vec4 W[' + NW + '];uniform PR float L[' + NW + '];uniform vec3 eye;uniform vec4 flat_;uniform float amp,lift;uniform PR vec2 org;varying PR vec3 vw;'
    // patchy noise that repeats every 64 m, fixed to the water: org is the boat's place within those 64 m
    + 'float hs(PR vec2 c){PR vec3 q=fract(vec3(c.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float ns(PR vec2 x,float m){PR vec2 i=floor(x),f=x-i;f=f*f*(3.-2.*f);PR vec2 a=mod(i,m),b=mod(i+1.,m);return mix(mix(hs(a),hs(vec2(b.x,a.y)),f.x),mix(hs(vec2(a.x,b.y)),hs(b),f.x),f.y);}'
    + 'void main(){if(flat_.a>0.){gl_FragColor=vec4(flat_.rgb,1.);return;}'
    + 'PR vec3 e=eye-vw;PR float d=length(e);vec3 v=e/d;vec2 s=vec2(0.);float lost=0.;'
    + 'for(int i=0;i<' + NW + ';i++){PR float q=dot(W[i].xy,vw.xz)+W[i].w;float f=1.-smoothstep(L[i]*18.,L[i]*75.,d),g=W[i].z*length(W[i].xy);s+=W[i].xy*W[i].z*cos(q)*f;lost+=g*g*(1.-f);}'
    // far away the single waves are too small to see: what is left of them is a rougher, duller mirror
    + 'vec3 n=normalize(vec3(-s.x,1.,-s.y));float nv=max(dot(n,v),.02),ro=sqrt(lost);float F=.02+.98*pow(1.-nv,5.)/(1.+9.*ro);'
    + 'vec3 r=reflect(-v,n);r.y=abs(r.y)+ro*.5;r=normalize(r);float h=vw.y+lift;'
    + 'vec3 body=mix(vec3(.03,.16,.21),vec3(.09,.38,.39),clamp(.4+h*1.2+(s.x*sun.x+s.y*sun.z)*-.9,0.,1.)*(.45+.55*nv));'
    + 'vec3 c=mix(body,sky(r),F);float w=220./(1.+60.*ro);c+=vec3(1.,.93,.78)*pow(max(dot(r,sun),0.),w)*(.9/(1.+40.*ro));'
    + 'float cr=smoothstep(.62,1.,h/(.2*amp+.02))*smoothstep(1.3,2.,amp)*(1.-smoothstep(40.,160.,d));if(cr>0.){PR vec2 o=vw.xz+org;float nz=.45*ns(o,64.)+.33*ns(o*3.,192.)+.22*ns(o*8.,512.);c=mix(c,vec3(.88,.92,.92),smoothstep(.95-cr*.6,1.15-cr*.6,nz+.15)*.8);}'
    + 'vec3 hz=sky(normalize(vec3(-v.x,.0,-v.z)));c=mix(c,hz,1.-exp(-d*d/(5200.*5200.)));gl_FragColor=vec4(c+dith(),1.);}';
  const SVS = 'attribute vec2 a;uniform vec3 R,U,F;varying vec3 d;void main(){gl_Position=vec4(a,1.,1.);d=F+a.x*R+a.y*U;}';
  const SFS = SKY + 'varying vec3 d;void main(){vec3 v=normalize(d);vec3 c=sky(v);c+=vec3(1.,.95,.85)*smoothstep(.9996,.9999,dot(v,sun));gl_FragColor=vec4(c+dith(),1.);}';

  const persp = (fov, asp, n, f) => { const k = 1 / Math.tan(fov / 2); return [k / asp, 0, 0, 0, 0, k, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; };
  const look = (e, c, u) => { const z = norm(sub(e, c)), x = norm(cross(u, z)), y = cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; };
  const mm = (a, b) => { const o = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return o; };

  // ---------------- picture quality (after the flying game of Aircraft Knowledge)
  // res: the most screen pixels per CSS pixel; seg: how finely the sea's rings are cut.
  const LEVELS = [{ res: 1, seg: 128 }, { res: 1.5, seg: 192 }, { res: 2, seg: 240 }];
  // A ladder of levels and resolutions, best first. After 1.5 s of slow frames (over 19 ms) it steps down: first a slightly
  // coarser picture, which hardly shows, then less detail. If two steps bring no gain, the screen or a battery saver holds
  // the rate, so they are undone. After 10 s of steady frames it tries one rung up, and remembers a rung that was too much.
  const RUNGS = [[2, 1], [2, 0.85], [2, 0.7], [1, 1], [1, 0.8], [0, 1], [0, 0.75]];
  function autoQ(A, dt) {
    if (A.r == null) Object.assign(A, { r: Math.max(0, RUNGS.findIndex((x) => x[0] === A.lvl)), top: 0, warm: 0, slow: 0, fast: 0, steps: 0, was: 0, from: 0, hold: 0, rest: 0 });
    const to = (r) => { A.r = r; [A.lvl, A.low] = RUNGS[r]; A.slow = A.fast = 0; A.rest = 1; };
    if (A.warm < 3) { A.warm += dt; return A; } // the first seconds build shaders and say nothing
    if (A.rest > 0) { A.rest -= dt; return A; }
    A.hold = Math.max(0, A.hold - dt); A.slow = A.ft > 0.019 ? A.slow + dt : Math.max(0, A.slow - dt * 2); A.fast = A.ft < 0.0178 ? A.fast + dt : 0;
    if (A.slow > 1.5 && !A.hold) {
      if (A.steps >= 2 && A.ft > A.was * 0.9) { const f = A.from; A.hold = 300; A.steps = 0; to(f); return A; }
      if (A.up) { A.up = false; A.top = A.r + 1; }
      if (A.r < RUNGS.length - 1) { if (!A.steps || A.ft < A.was * 0.9) { A.was = A.ft; A.from = A.r; A.steps = 0; } A.steps++; to(A.r + 1); }
    } else if (A.fast > 10 && A.r > A.top) { A.up = true; A.steps = 0; to(A.r - 1); }
    return A;
  }

  // ---------------- the running game
  const has = typeof window !== 'undefined' && typeof document !== 'undefined' && !!window.matchMedia;
  const STILL = !!(has && matchMedia('(prefers-reduced-motion: reduce)').matches), COARSE = !!(has && matchMedia('(pointer: coarse)').matches);
  // ?sailwebgl1 in the address forces the older WebGL 1, and ?saildebug shows the frame time (both for testing)
  const QS = typeof location !== 'undefined' && typeof location.search === 'string' ? location.search : '';
  const G0 = { host: null, box: null, cv: null, R: null, S: null, C: { thr: 0.6, rud: 0 }, keys: {}, drag: null, cam: 0, eye: null, want: null, run: false, paused: false, t0: 0, off: false, A: { lvl: COARSE ? 1 : 2, low: 1, ft: 0 }, n: 0, cpu: 0 };
  const VIEWS = ['behind', 'wheel', 'above'];
  function setup(cv) {
    const opt = { alpha: false, antialias: true, powerPreference: 'high-performance' };
    let gl = !/sailwebgl1/.test(QS) && cv.getContext('webgl2', opt); const two = !!gl; if (!gl) gl = cv.getContext('webgl', opt); if (!gl) return null;
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), P = hp && hp.precision > 0 ? 'highp' : 'mediump';
    const sh = (ty, src) => { const s = gl.createShader(ty); gl.shaderSource(s, '#define PR ' + P + '\nprecision ' + (ty === gl.VERTEX_SHADER ? 'highp' : P) + ' float;\n' + src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) console.warn('Set sail! shader:', gl.getShaderInfoLog(s)); return s; };
    const prog = (vs, fs, at, un) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); at.forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return null; const u = {}; for (const k of un) u[k] = gl.getUniformLocation(p, k); return { p, u, n: at.length }; };
    const boat = prog(BVS, BFS, ['p', 'n', 'c', 'k'], ['VP', 'Mo', 'eye', 'flat_']), sea = prog(WVS, WFS, ['a'], ['VP', 'W', 'L', 'eye', 'flat_', 'amp', 'lift', 'org']), sky = prog(SVS, SFS, ['a'], ['R', 'U', 'F']);
    if (!boat || !sea || !sky) return null;
    const mk = (a) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(a), gl.STATIC_DRAW); return { b, n: a.length / NF }; };
    const m = boatMesh();
    return { gl, two, boat, sea, sky, out: mk(m.out), inside: mk(m.inside), lid: mk(m.lid), full: mk([-1, -1, 3, -1, -1, 3]), grids: {}, on: 0 };
  }
  function gridOf(R, seg) {
    if (R.grids[seg]) return R.grids[seg]; const { gl } = R, g = grid(seg), v = gl.createBuffer(), i = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, v); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(g.P), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(g.I), gl.STATIC_DRAW);
    return (R.grids[seg] = { v, i, n: g.I.length });
  }
  const use = (R, P) => { const { gl } = R; gl.useProgram(P.p); for (let i = 0; i < 4; i++) if (i < P.n) gl.enableVertexAttribArray(i); else gl.disableVertexAttribArray(i); };

  // The eye, what it looks at and what is up, all relative to the boat.
  function camera(V, A, dt) {
    const fh = [Math.sin(V.hdg), 0, -Math.cos(V.hdg)];
    if (G0.cam === 1) { G0.eye = null; const eye = place(A, [-6.0, 2.05, 0]); return { eye, at: STILL ? add(eye, add(mul(fh, 10), [0, -1.1, 0])) : add(eye, place(A, [10, -1.1, 0])), up: STILL ? [0, 1, 0] : A.u, fov: 1.15 }; }
    const high = G0.cam === 2, want = add(V.p, add(mul(fh, high ? -9 : -19), [0, high ? 17 : 5.2, 0])); want[1] -= V.p[1]; // the eye does not bob with the boat
    // It trails the point it wants by the exact solution for a point that moves evenly during the frame, so the distance to
    // the boat is the same at any frame rate, also when frames take unequal time.
    const k = STILL ? 1.6 : 3, w0 = G0.want && G0.wcam === G0.cam ? G0.want : want; G0.want = want; G0.wcam = G0.cam;
    if (!G0.eye) G0.eye = want; else if (dt > 0) { const lag = mul(sub(want, w0), 1 / (dt * k)); G0.eye = add(sub(want, lag), mul(add(sub(G0.eye, w0), lag), Math.exp(-dt * k))); }
    const e = G0.eye.slice(); e[1] = Math.max(e[1], height(V.sea, e[0], e[2], V.t) + 0.8);
    return { eye: sub(e, V.p), at: add(mul(fh, high ? 1 : 3.5), [0, (high ? 0 : 2.6) - V.p[1], 0]), up: [0, 1, 0], fov: 0.95 };
  }
  // mode: for tests only. 'mark' paints the sea magenta and the inside of the cockpit cyan; 'nolid' does so without the lid; 'nosea' leaves the sea out
  function paint(R, V, cam, w, h, seg, mode) {
    const { gl } = R, A = axes(V), VP = mm(persp(Math.max(cam.fov, w < h ? 1.15 : 0), w / h, 0.25, 16000), look(cam.eye, cam.at, cam.up));
    gl.viewport(0, 0, w, h); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.colorMask(true, true, true, true); gl.clearColor(0.8, 0.87, 0.9, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    use(R, R.boat); const b = R.boat.u; gl.uniformMatrix4fv(b.VP, false, VP); gl.uniformMatrix4fv(b.Mo, false, [...A.f, 0, ...A.u, 0, ...A.s, 0, 0, 0, 0, 1]); gl.uniform3fv(b.eye, cam.eye);
    const part = (m, fl) => { gl.uniform4fv(b.flat_, fl || [0, 0, 0, 0]); gl.bindBuffer(gl.ARRAY_BUFFER, m.b); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 1, 36]].forEach(([i, n, o]) => gl.vertexAttribPointer(i, n, gl.FLOAT, false, NF * 4, o)); gl.drawArrays(gl.TRIANGLES, 0, m.n); };
    part(R.out); part(R.inside, mode && [0, 1, 1, 1]);
    if (mode !== 'nolid') { gl.colorMask(false, false, false, false); part(R.lid); gl.colorMask(true, true, true, true); }
    if (mode !== 'nosea') {
      use(R, R.sea); const s = R.sea.u, g = gridOf(R, seg); gl.uniformMatrix4fv(s.VP, false, VP); gl.uniform3fv(s.eye, cam.eye); gl.uniform4fv(s.flat_, mode ? [1, 0, 1, 1] : [0, 0, 0, 0]);
      gl.uniform4fv(s.W, V.sea.W.flatMap((o) => [o.kx, o.kz, o.a * V.sea.amp, phase(o, V.p[0], V.p[2], V.t)])); gl.uniform1fv(s.L, V.sea.W.map((o) => o.L)); gl.uniform1f(s.amp, V.sea.amp); gl.uniform1f(s.lift, V.p[1]); gl.uniform2f(s.org, V.p[0] - 64 * Math.floor(V.p[0] / 64), V.p[2] - 64 * Math.floor(V.p[2] / 64));
      gl.bindBuffer(gl.ARRAY_BUFFER, g.v); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.i); gl.drawElements(gl.TRIANGLES, g.n, gl.UNSIGNED_SHORT, 0);
    }
    // the sky last, only where nothing else stands
    gl.depthMask(false); use(R, R.sky); const F = norm(sub(cam.at, cam.eye)), X = norm(cross(F, cam.up)), Y = cross(X, F), ty = 1 / VP_y(cam, w, h), tx = ty * w / h;
    gl.uniform3fv(R.sky.u.R, mul(X, tx)); gl.uniform3fv(R.sky.u.U, mul(Y, ty)); gl.uniform3fv(R.sky.u.F, F); gl.bindBuffer(gl.ARRAY_BUFFER, R.full.b); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true);
  }
  const VP_y = (cam, w, h) => 1 / Math.tan(Math.max(cam.fov, w < h ? 1.15 : 0) / 2);
  function size() {
    const cv = G0.cv, q = LEVELS[G0.A.lvl], r = Math.min((typeof devicePixelRatio !== 'undefined' && devicePixelRatio) || 1, q.res) * G0.A.low, w = Math.max(1, Math.round(cv.clientWidth * r)), h = Math.max(1, Math.round(cv.clientHeight * r));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } return [w, h, q.seg];
  }
  function draw(dt) { const R = G0.R; if (!R || R.gl.isContextLost()) return; const V = between(G0.S), [w, h, seg] = size(); paint(R, V, camera(V, axes(V), dt), w, h, seg); }

  function controls(dt) {
    const K = G0.keys, C = G0.C, want = G0.drag ? G0.drag.v : (K.right ? 1 : 0) - (K.left ? 1 : 0), k = want ? 1.6 : 2.6;
    C.rud += clamp(want - C.rud, -k * dt, k * dt); C.thr = clamp(C.thr + ((K.up ? 1 : 0) - (K.down ? 1 : 0)) * dt * 0.6, -1, 1);
  }
  function frame(now) {
    if (!G0.host || !G0.cv.isConnected || document.hidden || G0.off) { G0.run = false; return; }
    const raw = Math.max(0, (now - G0.t0) / 1000), dt = Math.min(0.1, raw); G0.t0 = now; const c0 = performance.now();
    if (!G0.paused) { controls(dt); advance(G0.S, G0.C, dt); }
    draw(G0.paused ? 0 : dt);
    if (raw < 0.25) { const A = G0.A; A.ft = A.ft ? A.ft + (raw - A.ft) * 0.05 : raw; autoQ(A, raw); } G0.cpu += (performance.now() - c0 - G0.cpu) * 0.05;
    if (G0.dbg && ++G0.n % 20 === 0) G0.dbg.textContent = (G0.A.ft * 1000).toFixed(1) + ' ms a frame, ' + G0.cpu.toFixed(1) + ' ms in the script · ' + G0.cv.width + '×' + G0.cv.height + ' · WebGL ' + (G0.R && G0.R.two ? 2 : 1) + ' · ' + (G0.S.u / KT).toFixed(1) + ' kt';
    requestAnimationFrame(frame);
  }
  function go() { if (!G0.run && G0.host && !document.hidden && !G0.off) { G0.run = true; G0.t0 = performance.now(); requestAnimationFrame(frame); } }
  const KEYS = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down' };
  function onKey(e, down) {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const k = KEYS[e.code];
    if (k) G0.keys[k] = down; else if (down && !e.repeat && e.code === 'KeyC') API.camera(); else if (down && !e.repeat && e.code === 'KeyP') API.pause(); else return;
    e.preventDefault(); e.stopPropagation();
  }
  // The game's own canvas is made once and kept for the whole visit, so only one WebGL context is ever used.
  function build() {
    const box = G0.box = document.createElement('div'), cv = G0.cv = document.createElement('canvas'); box.style.cssText = 'position:absolute;inset:0';
    cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.style.cssText = 'display:block;width:100%;height:100%;touch-action:pan-y;outline-offset:-4px;cursor:ew-resize'; box.appendChild(cv);
    if (/saildebug/.test(QS)) { G0.dbg = document.createElement('div'); G0.dbg.style.cssText = 'position:absolute;left:10px;bottom:10px;padding:4px 8px;border-radius:6px;background:rgba(11,34,51,.7);color:#FFFDF8;font:12px/1.4 ui-monospace,monospace;pointer-events:none'; box.appendChild(G0.dbg); }
    G0.S = newState(); G0.R = setup(cv);
    if (!G0.R) { const p = document.createElement('p'); p.textContent = t('The 3D picture cannot be shown: this browser or device has no WebGL.'); p.style.cssText = 'position:absolute;inset:0;display:flex;align-items:center;justify-content:center;margin:0;padding:24px;text-align:center'; box.appendChild(p); cv.style.display = 'none'; }
    cv.addEventListener('webglcontextlost', (e) => e.preventDefault()); cv.addEventListener('webglcontextrestored', () => { G0.R = setup(cv); });
    cv.addEventListener('keydown', (e) => onKey(e, true)); cv.addEventListener('keyup', (e) => onKey(e, false)); cv.addEventListener('blur', () => { G0.keys = {}; G0.drag = null; });
    cv.addEventListener('pointerdown', (e) => { cv.focus({ preventScroll: true }); G0.drag = { id: e.pointerId, x: e.clientX, v: 0 }; cv.setPointerCapture(e.pointerId); });
    cv.addEventListener('pointermove', (e) => { if (G0.drag && G0.drag.id === e.pointerId) G0.drag.v = clamp((e.clientX - G0.drag.x) / 110, -1, 1); });
    for (const ev of ['pointerup', 'pointercancel']) cv.addEventListener(ev, () => { G0.drag = null; });
    document.addEventListener('visibilitychange', go);
    if (typeof IntersectionObserver !== 'undefined') new IntersectionObserver((es) => { G0.off = !es[es.length - 1].isIntersecting; go(); }).observe(cv);
  }
  const API = {
    sim: { WAVES, NV, SEAS, SEA_IDS, mkSea, phase, height, under, fadeFrom, B, STEP, newState, step, advance, between, axes, place, deckY, halfB, CK, KT }, grid, boatMesh, autoQ, RUNGS, WVS, // for tests
    // After each render of the page. The page's renderer reuses elements by their place and strips attributes it did not write,
    // which would wipe a canvas. So the page only holds an element of its own kind, <sail-view>, and the canvas lives in that
    // element's shadow root, where the renderer never looks.
    sync() {
      if (!has) return; const host = document.querySelector('sail-view'); if (!host) { G0.host = null; G0.keys = {}; return; }
      if (!G0.box) build(); if (host !== G0.host) { (host.shadowRoot || host.attachShadow({ mode: 'open' })).appendChild(G0.box); G0.host = host; G0.eye = null; }
      const L = t('A 3D picture of a sailing yacht on the sea. Click it, then steer with the arrow keys.'); if (L !== G0.label) { G0.label = L; G0.cv.setAttribute('aria-label', L); } go();
    },
    focus() { if (G0.cv) G0.cv.focus({ preventScroll: true }); },
    camera() { G0.cam = (G0.cam + 1) % VIEWS.length; G0.eye = null; if (G0.onChange) G0.onChange(); }, view: () => VIEWS[G0.cam],
    pause(on) { G0.paused = on == null ? !G0.paused : !!on; if (G0.onChange) G0.onChange(); }, isPaused: () => G0.paused,
    sea(id) { if (SEAS[id] && G0.S) { G0.S.sea.id = id; G0.S.seaTo = SEAS[id]; } }, seaNow: () => (G0.S ? G0.S.sea.id : 'moderate'),
    onChange(fn) { G0.onChange = fn; },
    get raw() { return G0; },
    // For tests. bench: milliseconds to draw one frame, waiting for the graphics card, so it also works in a hidden window.
    bench(n, w, h, lvl) {
      const R = G0.R, { gl } = R, cv = G0.cv; cv.width = w; cv.height = h; const S = newState(mkSea(G0.S.sea.id, G0.S.sea.from)), px = new Uint8Array(4), one = () => { advance(S, G0.C, 1 / 60); const V = between(S); paint(R, V, camera(V, axes(V), 1 / 60), w, h, LEVELS[lvl].seg); };
      for (let i = 0; i < 5; i++) one(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t0 = performance.now(); for (let i = 0; i < n; i++) one(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return (performance.now() - t0) / n;
    },
    // dry: for a pose of the boat and an eye (in the boat's axes), how many pixels of the inside of the cockpit are seen
    // without a sea, with the sea, and with the sea but no lid.
    dry(V, eye) {
      const R = G0.R, { gl } = R, w = 400, h = 300, cv = G0.cv, A = axes(V), px = new Uint8Array(w * h * 4), cam = { eye: place(A, eye), at: place(A, [-4.4, 0.8, 0]), up: Math.abs(eye[0] + 4.4) + Math.abs(eye[2]) < 1 ? A.f : [0, 1, 0], fov: 0.9 }; cv.width = w; cv.height = h;
      const count = (m) => { paint(R, V, cam, w, h, 240, m); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); let n = 0; for (let i = 0; i < px.length; i += 4) if (px[i] < 40 && px[i + 1] > 215 && px[i + 2] > 215) n++; return n; };
      return { free: count('nosea'), lid: count('mark'), nolid: count('nolid') };
    },
  };
  return API;
})(typeof t === 'function' ? t : (x) => x);
