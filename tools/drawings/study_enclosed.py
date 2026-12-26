"""The worked examples on enclosed spaces (lesson 'Spaces that kill without warning'), read by study.py. Checked by tools/tests/enclosed.test.mjs."""

ENC_EX = r"""
function exEnclosed(id) {
  if (id !== 'enclosed') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // how long to air a tank
    (R, f) => { const V = R(1200, 300, 3000, 50), Q = R(3000, 1000, 6000, 500), n = R(5, 3, 8, 1), A = rd(V * n, 0), T = rd(A / Q, 1);
      const w = { V: f(V, 0), Q: f(Q, 0), n: f(n, 0), A: f(A, 0), T: f(T, 1) };
      return { q: tf('A ballast tank of {V} m³ must be aired before anyone may test it. The fan blows in {Q} m³ an hour, and the ship asks for {n} air changes. How many hours must the fan run?', w),
        steps: [tf('Air needed: {V} × {n} = {A} m³.', w), tf('Time: {A} ÷ {Q} = {T} hours.', w), t('Corners behind frames get less fresh air than the middle. So the time is only a plan: the tests decide, not the clock.')], ans: T, dec: 1, unit: t('hours'), tol: 0.06 }; },
    // oxygen after some time of airing, well mixed
    (R, f) => { const V = R(600, 200, 1500, 50), Q = R(1500, 500, 3000, 250), c = R(6, 3, 15, 1), m = R(30, 10, 60, 5), n = rd(Q * m / 60 / V, 2), e = rd(Math.exp(-n), 3), x = rd(20.9 - (20.9 - c) * e, 1);
      const w = { V: f(V, 0), Q: f(Q, 0), c: f(c, 0), m: f(m, 0), n: f(n, 2), e: f(e, 3), x: f(x, 1), a: f(20.9, 1) };
      return { q: tf('The air in a space of {V} m³ holds only {c}% oxygen. A fan blows in {Q} m³ of fresh air an hour, with {a}% oxygen, and it mixes well with the air inside. What percentage of oxygen is there after {m} minutes?', w),
        steps: [tf('Air changes: {Q} × {m} ÷ 60 ÷ {V} = {n}.', w), tf('Part of the old air that is left: e^(−{n}) = {e}.', w), tf('Oxygen: {a} − ({a} − {c}) × {e} = {x}%.', w), tf('Nobody may go in below {a}%. The last bit takes longest, because fresh air also pushes out fresh air.', w)], ans: x, dec: 1, unit: '%', tol: 0.15 }; },
    // iron that must rust to use up the oxygen
    (R, f) => { const V = R(40, 20, 400, 10), x = R(10, 5, 16, 1), g = rd(V * 79.1 / (100 - x), 2), r = rd(V - g, 2), m = rd(r * 1.33, 2), k = rd(m / 0.43, 1);
      const w = { V: f(V, 0), x: f(x, 0), g: f(g, 2), r: f(r, 2), m: f(m, 2), k: f(k, 1), a: f(20.9, 1), b: f(79.1, 1), y: f(100 - x, 0), d: f(1.33, 2), o: f(0.43, 2) };
      return { q: tf('A closed chain locker holds {V} m³ of air with {a}% oxygen. Rust takes oxygen out until {x}% is left. How many kilograms of iron have rusted? One m³ of oxygen weighs {d} kg, and 1 kg of iron takes up {o} kg of it.', w),
        steps: [tf('The other gases stay: {V} × {b} ÷ 100. At the end they are {y}% of what is left, so {V} × {b} ÷ {y} = {g} m³ is left.', w), tf('Oxygen gone: {V} − {g} = {r} m³, or {r} × {d} = {m} kg.', w), tf('Iron: {m} ÷ {o} = {k} kg.', w),
          t('That is a thin layer of rust on the chain and the walls. You would not notice it.')], ans: k, dec: 1, unit: 'kg', tol: 0.03 * k + 0.05 }; },
    // a little poison is enough
    (R, f) => { const V = R(500, 100, 2000, 50), p = R(100, 10, 200, 10), L = rd(V * p / 1000, 1);
      const w = { V: f(V, 0), p: f(p, 0), L: f(L, 1), M: f(1000, 0), N: f(1000000, 0) };
      return { q: tf('Hydrogen sulphide leaks into a pump room of {V} m³ and mixes with the air. How many litres of the gas are enough for {p} ppm? One ppm is one part in a million.', w),
        steps: [tf('The room in litres: {V} × {M} = {V} thousand litres.', w), tf('Gas: {V} × {M} × {p} ÷ {N} = {L} litres.', w), t('So little gas in a whole room is enough to be dangerous. At about 100 ppm the nose no longer smells it, and at 500 ppm people collapse within minutes.')], ans: L, dec: 1, unit: t('litres'), tol: 0.02 * L + 0.05 }; },
    // reading a meter for burnable gas
    (R, f) => { const m = Math.round(R(2, 0, 3, 1)), g = [1.4, 2.1, 5, 4][m], x = R(12, 2, 60, 2), v = rd(x * g / 100, 3), p = rd(v * 10000, 0), nm = [t('petrol vapour'), t('propane'), t('methane'), t('hydrogen')][m];
      const w = { g: f(g, 1), x: f(x, 0), v: f(v, 3), p: f(p, 0), nm, k: f(10000, 0) };
      return { q: tf('A meter shows {x}% LFL for {nm}. This gas can burn from {g}% of the air upwards: that is its lower flammable limit, or LFL. How many ppm of the gas are in the air?', w),
        steps: [tf('Share of the air: {x} ÷ 100 × {g} = {v}%.', w), tf('One percent is {k} ppm: {v} × {k} = {p} ppm.', w), t('To go in, the meter must show less than 1% LFL. More than that means that gas is still coming from somewhere.')], ans: p, dec: 0, unit: 'ppm', tol: 0.01 * p + 1 }; }
  ];
}
"""

ENC_EX_COUNT = 5
