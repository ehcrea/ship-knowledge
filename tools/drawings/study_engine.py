"""The worked examples on the engine (lesson 'How a ship's engine works'), read by study.py. Checked by tools/tests/engine.test.mjs."""

ENG_EX = r"""
function exEngine(id) {
  if (id !== 'engine') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // power from the mean effective pressure
    (R, f) => { const d = R(0.6, 0.5, 0.9, 0.05), s = R(2.4, 2, 3.4, 0.1), n = R(105, 75, 120, 5), z = R(6, 5, 9, 1), p = R(20, 16, 21, 1), V = rd(Math.PI * d * d / 4 * s, 3), W = rd(p * 100 * V, 0), N = rd(n / 60, 2), P1 = rd(W * N, 0), P = P1 * z;
      const w = { d: f(d, 2), s: f(s, 1), n: f(n, 0), z: f(z, 0), p: f(p, 0), V: f(V, 3), k: f(p * 100, 0), W: f(W, 0), N: f(N, 2), P1: f(P1, 0), P: f(P, 0) };
      return { q: tf('A two-stroke engine has {z} cylinders with a bore of {d} m and a stroke of {s} m. It turns {n} times a minute, and the mean effective pressure is {p} bar. Find its power in kW. One bar is 100 kPa.', w),
        steps: [tf('Volume swept by one piston: π × {d}² ÷ 4 × {s} = {V} m³.', w), tf('Work of one cylinder in one turn: {k} kPa × {V} m³ = {W} kJ.', w), tf('Turns per second: {n} ÷ 60 = {N}. One cylinder gives {W} × {N} = {P1} kW.', w), tf('{z} cylinders: {z} × {P1} = {P} kW.', w),
          t('A four-stroke engine works only on every second turn, so the same size, pressure and speed would give half of this.')], ans: P, dec: 0, unit: 'kW', tol: P * 0.01 }; },
    // efficiency from the fuel burnt in a day
    (R, f) => { const P = R(10000, 6000, 30000, 1000), g = R(170, 160, 185, 1), F = rd(P * g * 24 / 1e6, 1), H = 42.7, m = rd(F * 1000 / 86400, 3), Q = rd(m * H * 1000, 0), e = rd(P / Q * 100, 1);
      const w = { P: f(P, 0), F: f(F, 1), H: f(H, 1), m: f(m, 3), Q: f(Q, 0), e: f(e, 1), h: f(100, 0) };
      return { q: tf('An engine gives {P} kW and burns {F} t of fuel a day. One kilogram of fuel holds {H} MJ. What percentage of that energy becomes work?', w),
        steps: [tf('Fuel per second: {F} × 1000 ÷ 86,400 = {m} kg.', w), tf('Energy per second: {m} × {H} × 1000 = {Q} kW.', w), tf('Efficiency: {P} ÷ {Q} × 100 = {e}%.', w),
          t('The rest is heat. Some of it is used again, for example to make steam and fresh water.')], ans: e, dec: 1, unit: '%', tol: 0.6 }; },
    // temperature at the end of compression
    (R, f) => { const c = R(50, 35, 60, 1), a = R(4, 3, 4.5, 0.5), b = R(160, 120, 180, 5), T = c + 273, r = rd(b / a, 1), k = rd(Math.pow(r, 0.26), 2), T2 = rd(T * k, 0), A = T2 - 273;
      const w = { c: f(c, 0), a: f(a, 1), b: f(b, 0), T: f(T, 0), r: f(r, 1), k: f(k, 2), T2: f(T2, 0), A: f(A, 0), x: f(0.26, 2) };
      return { q: tf('Air in a cylinder is at {c} °C and {a} bar when the ports close. The piston squeezes it to {b} bar. Find the temperature in °C. In kelvin, it grows with the pressure ratio to the power {x}.', w),
        steps: [tf('Starting temperature: {c} + 273 = {T} K.', w), tf('Pressure ratio: {b} ÷ {a} = {r}.', w), tf('{r} to the power {x} is {k}, so the temperature is {T} × {k} = {T2} K.', w), tf('In °C: {T2} − 273 = {A} °C.', w),
          t('That is hot enough to light the fuel without a spark. The power is a little lower than for air that loses no heat, because the cylinder wall is cooler.')], ans: A, dec: 0, unit: '°C', tol: 6 }; },
    // cooling water
    (R, f) => { const Q = R(1500, 800, 4000, 100), d = R(10, 8, 15, 1), m = rd(Q / (4.19 * d), 1), h = rd(m * 3.6, 0);
      const w = { Q: f(Q, 0), d: f(d, 0), m: f(m, 1), h: f(h, 0), c: f(4.19, 2), s: f(3.6, 1) };
      return { q: tf('The cooling water must carry {Q} kW of heat away from the cylinders. It may warm up by {d} °C. How many tonnes of water must the pump move in an hour? One kilogram of water takes {c} kJ to warm up by 1 °C.', w),
        steps: [tf('Each kilogram carries {c} × {d} kJ. So {Q} ÷ ({c} × {d}) = {m} kg must flow every second.', w), tf('In an hour: {m} × {s} = {h} t.', w),
          t('The same water goes round and round, and gives its heat to sea water in the cooler.')], ans: h, dec: 0, unit: t('t/h'), tol: Math.max(1.5, h * 0.01) }; },
    // starting air
    (R, f) => { const V = R(12, 6, 20, 1), b = R(10, 8, 15, 1), u = R(16, 8, 24, 1), A = V * (30 - b), n = Math.floor(A / u + 1e-9);
      const w = { V: f(V, 0), b: f(b, 0), u: f(u, 0), A: f(A, 0), n: f(n, 0), a: f(30, 0), r: f(rd(A / u, 1), 1) };
      return { q: tf('The air bottles hold {V} m³ together, at {a} bar. The engine still starts when the pressure has fallen to {b} bar. One start takes as much air as fills {u} m³ at 1 bar. How many full starts are possible?', w),
        steps: [tf('Air that can be used, measured at 1 bar: {V} × ({a} − {b}) = {A} m³.', w), tf('Starts: {A} ÷ {u} = {r}, so {n} full starts.', w),
          t('For an engine that must also run astern the class rules ask for at least twelve, without filling the bottles in between.')], ans: n, dec: 0, unit: t('starts'), tol: 0.4 }; }
  ];
}
"""

ENG_EX_COUNT = 5
