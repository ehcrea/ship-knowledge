// The exploration submersible in 3D: our own design with typical sizes, not a copy of a real craft.
// In metres: x forward from the stern (4.6 m long), y to port (2.9 m wide), z up from the skids (2.5 m high). submersible.py draws the 2D views from the same numbers.
(window.SK3D = window.SK3D || {}).dive = (K) => {
  const { CLEAR, METAL, gear, steps, yard } = K, YEL = '#F0BC3E', DARK = '#3A4650', INK = '#1E262B', STEEL = '#8C979D', WHITE = '#F3F0E8', NAVY = '#1C3A4F';
  const c = (n, co, mt, tag) => ({ n, co, mt, tag, nl: true });

  function submersible() {
    const S = yard(2.3, 50, { 1: [0.9, 0, 0.9], 2: [0.9, 0, 1.5], 3: [0.9, 0, 0.1], 5: [0, 0, -0.9], 6: [0, 0, 0], 7: [-0.3, 0, -0.5], 8: [-1.1, 0, 0], 9: [-0.5, 0, 0.7], 10: [0.4, 0, -1], 11: [-0.3, 0, 0.5], 12: [0.3, 0, 0.1], 13: [1.6, 0, 0], 14: [1.5, 0, -0.7], 15: [1.6, 0, 0.6], 16: [0.2, 0, 0.9], 17: [0, 0, 1.2], 4: [-0.4, 0, 1.4] });
    const { A, turned, rod, rbox, tube } = S, G = gear(A, S), C = [3.05, 0, 1.35], R = 1.05;
    const round = (p, r) => { const o = [p[0]], L = p.length, mix = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t); // bends with a radius, as a bent tube has
      for (let i = 1; i < L - 1; i++) { const q = p[i], e = [p[i - 1], p[i + 1]].map((n) => mix(q, n, Math.min(0.45, r * 2.4 / Math.hypot(...n.map((v, k) => v - q[k]))))); for (const t of [0, 0.25, 0.5, 0.75, 1]) o.push(mix(mix(e[0], q, t), mix(q, e[1], t), t)); }
      return o.concat([p[L - 1]]); };
    const pipe = (p, r, o, sg) => tube(p.length > 8 ? p : round(p, r), r, o, sg || 8, 1), ball = (p, r, o, sg) => turned(p, 2, steps(0, 1, sg ? 8 : 6).map((t) => [p[2] - r * Math.cos(t * Math.PI), r * Math.sin(t * Math.PI)]), o, sg || 12);
    // a propeller of any direction: four twisted blades round axis k
    const fan = (p, k, r, n) => { const i1 = (k + 1) % 3, i2 = (k + 2) % 3, at = (q, u, d) => { const v = p.slice(); v[k] += d; v[i1] += u * Math.cos(q); v[i2] += u * Math.sin(q); return v; };
      for (let b = 0; b < 4; b++) { const q = b * Math.PI / 2 + 0.4; S.loft([0.2, 0.5, 0.8, 0.96].map((u) => [-0.32, 0, 0.32].map((e) => at(q + e * (1.25 - u * 0.5), r * u, e * r * (0.75 - 0.4 * u)))), c(n, '#B08D57', METAL), 1); } };
    const ring = (p, k, a, b, r, R1, o, sg) => turned(p, k, [[a, r], [a, R1], [b, R1], [b, r], [a, r]], Object.assign({ sm: '' }, o), sg || 24);

    // the clear sphere, open at the top for the hatch
    const te = Math.PI - Math.asin(0.33 / R); turned(C, 2, steps(0, te, 24).map((t) => [C[2] - R * Math.cos(t), R * Math.sin(t)]).map(([a, r], i) => [a, i ? r : 0]), Object.assign(c(1, '#CFE9F2', CLEAR, 3), { a: 0.3 }), 44);
    // hatch: a steel ring in the sphere, a lid with a hinge and a hand wheel
    const zh = C[2] + R * Math.cos(Math.asin(0.33 / R)); ring(C, 2, zh - 0.05, zh + 0.04, 0.3, 0.39, c(2, STEEL, METAL, 3), 32); turned(C, 2, [[zh + 0.035, 0.36], [zh + 0.075, 0.355], [zh + 0.1, 0.3], [zh + 0.115, 0.16], [zh + 0.12, 0]], c(2, YEL, undefined, 3), 32);
    rbox([C[0] - 0.5, -0.09, zh - 0.02], [C[0] - 0.3, 0.09, zh + 0.09], 0.02, c(2, DARK, undefined, 3)); { const w = steps(0, 1, 14).map((t) => [C[0] + 0.12 * Math.cos(t * 2 * Math.PI), 0.12 * Math.sin(t * 2 * Math.PI), 2.488]); pipe(w, 0.012, c(2, INK, undefined, 3), 6); }

    // inside: floor, three seats with their crew, the joystick box and the screens
    turned([C[0], 0, 0], 2, [[0.66, 0.72], [0.7, 0.76], [0.72, 0.75]], c(0, '#6B7880'), 28);
    const seat = (x, y, z, shirt) => { const n = 3; rbox([x - 0.22, y - 0.21, z - 0.08], [x + 0.22, y + 0.21, z + 0.03], 0.04, c(n, NAVY), '', 2); rbox([x - 0.3, y - 0.2, z], [x - 0.2, y + 0.2, z + 0.62], 0.04, c(n, NAVY), '', 2); rod([x, y, 0], 2, 0.72, z - 0.08, 0.05, c(n, STEEL, METAL), 10);
      rbox([x - 0.19, y - 0.17, z + 0.03], [x + 0.03, y + 0.17, z + 0.56], 0.08, c(n, shirt), '', 3); ball([x - 0.06, y, z + 0.72], 0.105, c(n, '#C99A74'), 14); turned([x - 0.08, y, 0], 2, [[z + 0.72, 0.112], [z + 0.78, 0.105], [z + 0.83, 0.05], [z + 0.84, 0]], c(n, '#4A3426'), 14);
      for (const s of [1, -1]) { pipe([[x - 0.08, y + s * 0.09, z + 0.1], [x + 0.3, y + s * 0.09, z + 0.1], [x + 0.33, y + s * 0.09, 0.8]], 0.062, c(n, '#33424D')); pipe([[x - 0.08, y + s * 0.19, z + 0.48], [x - 0.02, y + s * 0.21, z + 0.24], [x + 0.2, y + s * 0.13, z + 0.26]], 0.042, c(n, shirt)); } };
    seat(2.68, 0, 1.24, '#D9762B'); for (const s of [1, -1]) seat(3.22, s * 0.42, 1.0, s > 0 ? '#5E8C9F' : '#7A9A5A');
    rbox([2.86, -0.12, 1.47], [3.02, 0.12, 1.53], 0.02, c(3, INK)); rod([2.94, 0, 0], 2, 1.53, 1.6, 0.014, c(3, INK), 8); for (const y of [-0.52, 0.52]) { rbox([2.6, y - 0.13, 1.28], [2.66, y + 0.13, 1.58], 0.02, c(3, INK)); A([[2.665, y - 0.11, 1.31], [2.665, y + 0.11, 1.31], [2.665, y + 0.11, 1.55], [2.665, y - 0.11, 1.55]], Object.assign(c(3, '#4BB7C9'), { ref: [2.5, y, 1.4] })); }
    // the CO2 absorber stands behind the pilot
    rod([2.45, 0.34, 0], 2, 0.76, 1.12, 0.12, c(12, WHITE), 20); ring([2.45, 0.34, 0], 2, 1.12, 1.17, 0.07, 0.13, c(12, '#2F7A5B'), 20); rod([2.45, 0.34, 0], 2, 1.1, 1.13, 0.07, c(12, INK), 14); rod([2.45, 0.34, 0], 2, 0.9, 0.96, 0.123, c(12, '#2F7A5B'), 20);

    // the frame that carries everything, with the skids she stands on
    for (const s of [1, -1]) {
      pipe([[0.45, s * 0.6, 0.66], [2.0, s * 0.78, 0.58], [4.0, s * 0.78, 0.58]], 0.04, c(0, STEEL, METAL)); pipe([[0.4, s * 1.15, 0.05], [3.95, s * 1.15, 0.05]], 0.05, c(0, INK)); for (const x of [0.8, 2.1, 3.5]) pipe([[x, s * 1.15, 0.05], [x, s * 1.15, 0.2]], 0.035, c(0, INK));
      for (const x of [0.9, 1.9, 3.95]) pipe([[x, s * (x < 1 ? 0.65 : 0.77), 0.6], [x, s * 0.98, 0.5]], 0.035, c(0, STEEL, METAL)); pipe([[1.9, s * 0.77, 0.6], [1.9, s * 0.62, 1.95]], 0.035, c(0, STEEL, METAL)); pipe([[0.55, s * 0.62, 0.66], [0.55, s * 0.62, 1.95], [1.9, s * 0.62, 1.95]], 0.03, c(0, STEEL, METAL));
    }
    for (const [x, y, z] of [[0.55, 0.62, 1.95], [1.9, 0.62, 1.95], [0.55, 0.62, 0.68], [1.9, 0.77, 0.6], [3.98, 0.78, 0.58]]) pipe([[x, -y, z], [x, y, z]], 0.03, c(0, STEEL, METAL));
    // clamps that hold the sphere to the frame
    for (const s of [1, -1]) for (const x of [2.55, 3.55]) { const d = [x - C[0], s * 0.6, 0.62 - C[2]], l = Math.hypot(...d), p = d.map((v, i) => C[i] + v / l * (R + 0.02)); pipe([p, [x, s * 0.78, 0.58]], 0.045, c(0, DARK)); ball(p, 0.06, c(0, DARK), 10); }

    // side floats: the ballast tanks, open below, with a vent valve on top
    for (const s of [1, -1]) {
      const p = [0, s * 1.15, 0.42]; turned(p, 0, [[0.15, 0.02], [0.17, 0.1], [0.25, 0.19], [0.4, 0.26], [0.62, 0.3], [2.2, 0.3], [3.55, 0.3], [3.85, 0.27], [4.05, 0.2], [4.17, 0.1], [4.2, 0]], c(5, YEL, undefined, 2), 30);
      for (const x of [1.0, 2.2, 3.4]) turned(p, 0, [[x, 0.304], [x + 0.07, 0.304]], c(5, DARK, undefined, 2), 30); for (const x of [0.75, 3.15]) { rod([x, p[1], 0], 2, 0.7, 0.78, 0.05, c(5, STEEL, METAL, 2), 12); rod([x, p[1], 0], 2, 0.78, 0.8, 0.07, c(5, INK, undefined, 2), 12); }
      for (let i = 0; i < 5; i++) { const x = 1.3 + i * 0.17; A([[x, s * 1.4485, 0.36], [x + 0.11, s * 1.4485, 0.36], [x + 0.11, s * 1.4485, 0.48], [x, s * 1.4485, 0.48]].map(([a, , z]) => [a, s * (1.15 + Math.sqrt(0.09 - (z - 0.42) ** 2) + 0.006), z]), Object.assign(c(5, INK, undefined, 2), { ref: [x, 0, 0.42] })); }
    }

    // the body behind the sphere: panels with slots; under them the bottles, tanks and batteries
    rbox([0.35, -0.72, 0.78], [1.95, 0.72, 2.0], 0.2, c(4, YEL, undefined, 1), '', 4);
    for (const s of [1, -1]) { for (let i = 0; i < 5; i++) rbox([1.05, s * 0.715, 0.98 + i * 0.14], [1.7, s * 0.73, 1.06 + i * 0.14], 0.006, c(4, INK, undefined, 1)); rbox([0.55, s * 0.715, 0.95], [0.9, s * 0.728, 1.1], 0.005, c(4, NAVY, undefined, 1)); }
    for (let i = 0; i < 4; i++) rbox([0.75 + i * 0.16, -0.4, 1.995], [0.83 + i * 0.16, 0.4, 2.012], 0.006, c(4, INK, undefined, 1));
    turned([1.66, 0, 1.12], 2, steps(0, 1, 12).map((t) => [1.12 - 0.24 * Math.cos(t * Math.PI), 0.24 * Math.sin(t * Math.PI)]), c(6, '#7FA9C0'), 24); ring([1.66, 0, 0], 2, 1.105, 1.135, 0.235, 0.27, c(6, DARK), 24); pipe([[1.66, 0, 1.35], [1.66, 0, 1.45], [1.45, 0, 1.45]], 0.02, c(6, STEEL, METAL));
    for (const y of [-0.51, -0.17, 0.17, 0.51]) { rod([0, y, 1.0], 0, 0.5, 1.32, 0.15, c(7, '#33424D'), 20); for (const x of [0.48, 1.28]) rod([0, y, 1.0], 0, x, x + 0.06, 0.16, c(7, '#C2412B'), 20); pipe([[1.33, y, 1.0], [1.38, y, 1.05], [1.38, y * 0.4, 1.22]], 0.015, c(7, '#D9762B')); }
    for (const [y, z, co, cap] of [[-0.48, 1.74, WHITE, '#2F6E92'], [0.48, 1.74, WHITE, '#2F6E92'], [-0.2, 1.78, '#A9B4BA', DARK], [0.2, 1.78, '#A9B4BA', DARK]]) { turned([0, y, z], 0, [[0.85, 0.02], [0.87, 0.08], [0.94, 0.12], [1.62, 0.12], [1.7, 0.08], [1.74, 0.03], [1.78, 0.03]], c(11, co), 18); turned([0, y, z], 0, [[1.54, 0.123], [1.62, 0.123]], c(11, cap), 18); ball([1.8, y, z], 0.035, c(11, '#B08D57', METAL), 8); }
    pipe([[1.8, -0.48, 1.74], [1.86, -0.48, 1.6], [2.0, -0.4, 1.2]], 0.014, c(11, '#2F6E92'));

    // thrusters: two at the stern, two upright, one across
    for (const s of [1, -1]) {
      const p = [0.2, s * 0.98, 1.3]; ring(p, 0, 0.02, 0.32, 0.205, 0.235, c(8, INK), 28); fan([0.17, p[1], p[2]], 0, 0.19, 8); turned(p, 0, [[0.08, 0], [0.1, 0.04], [0.24, 0.065], [0.62, 0.065], [0.7, 0.03], [0.72, 0]], c(8, STEEL, METAL), 16); for (let i = 0; i < 3; i++) { const a = i * 2.094 + 0.5; pipe([[0.27, p[1], p[2]], [0.27, p[1] + 0.21 * Math.cos(a), p[2] + 0.21 * Math.sin(a)]], 0.012, c(8, INK)); } pipe([[0.52, p[1], p[2]], [0.52, s * 0.62, 1.3]], 0.035, c(8, DARK));
      const q = [1.3, s * 1.02, 1.55]; ring(q, 2, 1.44, 1.68, 0.185, 0.21, c(9, INK), 28); fan([q[0], q[1], 1.56], 2, 0.17, 9); turned(q, 2, [[1.3, 0], [1.32, 0.05], [1.56, 0.05], [1.6, 0]], c(9, STEEL, METAL), 14); pipe([[q[0], q[1], 1.38], [q[0], s * 0.62, 1.38]], 0.03, c(9, DARK));
      ring([0.62, 0, 1.6], 1, s > 0 ? 0.7 : -0.75, s > 0 ? 0.75 : -0.7, 0.15, 0.19, c(9, INK), 24);
    }
    ring([0.62, 0, 1.6], 1, -0.7, 0.7, 0.148, 0.155, c(9, DARK), 20); fan([0.62, 0, 1.6], 1, 0.14, 9); fan([0.62, -0.6, 1.6], 1, 0.14, 9);

    // under the sphere: the drop weight on its release hook
    rbox([2.6, -0.4, 0.08], [3.5, 0.4, 0.2], 0.03, c(10, '#5C6B75'), '', 2); for (const s of [1, -1]) G.slab([2.7, s * 0.3 - 0.05, 0.198], [3.4, s * 0.3 + 0.05, 0.215], c(10, YEL)); rod([3.05, 0, 0], 2, 0.2, 0.29, 0.05, c(10, '#C2412B'), 12);
    for (const s of [1, -1]) pipe([[3.05, s * 0.46, 0.24], [3.05, s * 0.78, 0.55]], 0.025, c(10, STEEL, METAL)); pipe([[3.05, -0.46, 0.24], [3.05, 0.46, 0.24]], 0.025, c(10, STEEL, METAL));

    // the robot arm at starboard and the sample basket in front
    { const a = [[4.0, -0.74, 0.62], [4.0, -0.8, 0.86], [4.28, -0.84, 1.2], [4.46, -0.6, 0.9], [4.49, -0.52, 0.72]]; for (let i = 1; i < 5; i++) pipe([a[i - 1], a[i]], i < 3 ? 0.05 : 0.038, c(13, i % 2 ? WHITE : '#D9762B'), 10); a.slice(0, 4).forEach((p) => ball(p, 0.068, c(13, DARK), 12)); for (const s of [1, -1]) pipe([a[4], [4.5 + 0.02 * s, -0.5 + s * 0.055, 0.64], [4.52, -0.48 + s * 0.015, 0.55]], 0.014, c(13, STEEL, METAL)); ball(a[4], 0.045, c(13, DARK), 10); }
    { const x0 = 4.06, x1 = 4.58, y = 0.44, w = c(14, '#A9B4BA', METAL); for (const z of [0.16, 0.44]) pipe([[x0, -y, z], [x1, -y, z], [x1, y, z], [x0, y, z], [x0, -y, z]], 0.016, w, 6); G.slab([x0, -y, 0.15], [x1, y, 0.165], c(14, DARK), null, false); for (const v of steps(-y, y, 6)) for (const x of [x0, x1]) pipe([[x, v, 0.16], [x, v, 0.44]], 0.01, w, 5); for (const x of steps(x0, x1, 3).slice(1, 3)) for (const s of [1, -1]) pipe([[x, s * y, 0.16], [x, s * y, 0.44]], 0.01, w, 5);
      for (const s of [1, -1]) pipe([[x0, s * y, 0.44], [3.98, s * 0.5, 0.58]], 0.02, w); for (const [v, co] of [[-0.25, '#7FA9C0'], [-0.1, '#7FA9C0'], [0.05, '#7FA9C0']]) { rod([4.2, v, 0], 2, 0.17, 0.46, 0.05, c(14, co), 12); rod([4.2, v, 0], 2, 0.46, 0.49, 0.052, c(14, INK), 12); } rbox([4.32, 0.08, 0.17], [4.53, 0.38, 0.3], 0.02, c(14, '#C2412B')); }

    // lamps and cameras on two posts, sonar, underwater telephone, and the lifting points
    for (const s of [1, -1]) {
      pipe([[3.75, s * 1.12, 0.68], [3.75, s * 1.12, 1.5], [3.72, s * 1.02, 2.0]], 0.03, c(15, STEEL, METAL)); for (const [z, y] of [[1.92, 1.04], [1.62, 1.1], [1.0, 1.12]]) { turned([0, s * y, z], 0, [[3.76, 0.05], [3.78, 0.075], [3.92, 0.095], [3.95, 0.095]], c(15, INK), 16); rod([0, s * y, z], 0, 3.945, 3.956, 0.08, c(15, '#FFF3C4'), 16); }
      rbox([3.78, s * 1.12 - 0.05, 1.24], [3.98, s * 1.12 + 0.05, 1.36], 0.02, c(15, DARK)); rod([0, s * 1.12, 1.3], 0, 3.98, 4.02, 0.038, c(15, INK), 12);
      pipe(steps(0, 1, 10).map((t) => [3.72 + 0.07 * Math.sin(t * 2 * Math.PI), s * 1.02, 2.07 - 0.07 * Math.cos(t * 2 * Math.PI)]), 0.016, c(17, '#C2412B'), 6); pipe(steps(0, 1, 10).map((t) => [1.88 + 0.08 * Math.sin(t * 2 * Math.PI), s * 0.55, 2.09 - 0.08 * Math.cos(t * 2 * Math.PI)]), 0.018, c(17, '#C2412B'), 6); rbox([1.8, s * 0.55 - 0.05, 1.94], [1.96, s * 0.55 + 0.05, 2.02], 0.015, c(17, '#C2412B'));
    }
    rod([3.95, 0.9, 0], 2, 0.6, 0.86, 0.045, c(16, STEEL, METAL), 12); turned([3.95, 0.9, 0], 2, [[0.84, 0.08], [0.86, 0.1], [1.0, 0.1], [1.04, 0.07], [1.05, 0]], c(16, INK), 18); rod([0.5, 0, 0], 2, 1.9, 2.1, 0.03, c(16, STEEL, METAL), 10); turned([0.5, 0, 0], 2, [[2.08, 0.05], [2.1, 0.07], [2.2, 0.07], [2.24, 0.04], [2.25, 0]], c(16, INK), 16);

    return S.done({ 1: [3.3, 0.3, 2.33], 2: [3.05, 0, 2.49], 3: [3.3, 0.42, 1.62], 5: [2.75, -1.45, 0.45], 6: [1.66, -0.24, 1.12], 7: [0.9, -0.66, 1.0], 8: [0.1, -1.2, 1.4], 9: [1.3, -1.21, 1.6], 10: [3.05, -0.4, 0.14], 11: [1.45, -0.6, 1.74], 12: [2.45, 0.22, 1.0], 13: [4.28, -0.89, 1.2], 14: [4.58, 0.2, 0.3], 15: [3.95, 1.04, 1.92], 16: [3.95, 0.9, 1.05], 17: [1.88, -0.55, 2.17], 4: [0.5, -0.6, 2.0] },
      { maxPeel: 3, home: { yaw: 0.72, pitch: 0.2 }, T: S.W(2.32, 0, 1.08), D: 900, fw: 275, fh: 172, narrow: { yaw: 0.55, pitch: 0.24, fw: 232, fh: 190 } });
  }
  return { submersible };
};
