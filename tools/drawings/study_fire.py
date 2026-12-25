"""The worked examples on fire (lesson 'Fighting a fire on board'), read by study.py. Checked by tools/tests/fire.test.mjs."""

FIR_EX = r"""
function exFire(id) {
  if (id !== 'fire') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // CO2 for an engine room
    (R, f) => { const V = R(4000, 1500, 9000, 100), G = rd(V * 0.4, 0), m = rd(G / 0.56, 0), n = Math.ceil(m / 45 - 1e-9);
      const w = { V: f(V, 0), G: f(G, 0), m: f(m, 0), n: f(n, 0), s: f(0.56, 2), b: f(45, 0), p: f(40, 0), r: f(rd(m / 45, 1), 1) };
      return { q: tf('An engine room has a volume of {V} m³. The CO₂ gas must fill {p}% of it. One kilogram of CO₂ gives {s} m³ of gas, and one bottle holds {b} kg. How many bottles are needed?', w),
        steps: [tf('Gas needed: {V} × {p} ÷ 100 = {G} m³.', w), tf('Mass: {G} ÷ {s} = {m} kg.', w), tf('Bottles: {m} ÷ {b} = {r}, so {n} bottles.', w),
          t('Always round up: with one bottle too few, the fire may keep burning.')], ans: n, dec: 0, unit: t('bottles'), tol: 0.4 }; },
    // how long the air lasts
    (R, f) => { const V = R(6, 6, 9, 0.5), p = R(300, 200, 300, 10), r = R(50, 50, 60, 5), u = R(50, 40, 80, 5), A = rd(V * (p - r), 0), T = rd(A / u, 1);
      const w = { V: f(V, 1), p: f(p, 0), r: f(r, 0), u: f(u, 0), A: f(A, 0), T: f(T, 1), d: f(p - r, 0) };
      return { q: tf('A firefighter carries a {V} litre cylinder with air at {p} bar and must be out when {r} bar is left. At hard work a person uses {u} litres of air a minute. How many minutes are there, for the way in, the work and the way out together?', w),
        steps: [tf('Pressure that may be used: {p} − {r} = {d} bar.', w), tf('Air at normal pressure: {V} × {d} = {A} litres.', w), tf('Time: {A} ÷ {u} = {T} minutes.', w),
          t('The way out counts too, and it takes longer in smoke. So a team turns back well before half of this time is over.')], ans: T, dec: 1, unit: t('min'), tol: 0.3 }; },
    // water from a nozzle
    (R, f) => { const d = R(19, 12, 19, 1), p = R(2.7, 2.5, 6, 0.1), A = rd(Math.PI * d * d / 4, 0), v = rd(Math.sqrt(200 * p), 1), q = rd(A * v / 1000, 2), h = rd(q * 3.6, 1);
      const w = { d: f(d, 0), p: f(p, 1), A: f(A, 0), v: f(v, 1), q: f(q, 2), h: f(h, 1), k: f(200, 0), s: f(3.6, 1) };
      return { q: tf('A fire hose has a nozzle with an opening of {d} mm. The pressure just before it is {p} bar. How many tonnes of water leave it in an hour? The speed in m/s is the square root of {k} times the pressure in bar.', w),
        steps: [tf('Opening: π × {d}² ÷ 4 = {A} mm².', w), tf('Speed: √({k} × {p}) = {v} m/s.', w), tf('Flow: {A} × {v} ÷ 1000 = {q} litres, or {q} kg, every second.', w), tf('In an hour: {q} × {s} = {h} t.', w),
          t('All this water must leave the ship again. A real nozzle gives a few percent less.')], ans: h, dec: 1, unit: t('t/h'), tol: 0.03 * h }; },
    // heat taken away by water
    (R, f) => { const q = R(6, 3, 12, 0.5), T = R(15, 5, 30, 1), e = R(30, 20, 60, 5), a = rd(4.2 * (100 - T), 0), b = a + 2257, m = rd(q * e / 100, 2), P = rd(m * b / 1000, 1);
      const w = { q: f(q, 1), T: f(T, 0), e: f(e, 0), a: f(a, 0), b: f(b, 0), m: f(m, 2), P: f(P, 1), c: f(4.2, 1), L: f(2257, 0) };
      return { q: tf('A water mist brings {q} kg of water at {T} °C into a fire every second. Only {e}% of it turns into steam, the rest runs away. How many megawatts of heat does the steam take? Warming 1 kg by 1 °C takes {c} kJ, and turning it into steam takes {L} kJ more.', w),
        steps: [tf('Warming 1 kg to 100 °C: {c} × (100 − {T}) = {a} kJ.', w), tf('With the steam: {a} + {L} = {b} kJ for each kilogram.', w), tf('Water that turns into steam: {q} × {e} ÷ 100 = {m} kg every second.', w), tf('Heat: {m} × {b} ÷ 1000 = {P} MW.', w),
          t('Most of the cooling comes from making steam. That is why a fine mist, which turns into steam easily, does more than the same water as a jet.')], ans: P, dec: 1, unit: 'MW', tol: 0.02 * P + 0.05 }; },
    // free surface of the water on a deck
    (R, f) => { const l = R(20, 10, 30, 1), b = R(12, 8, 16, 1), D = R(6000, 4000, 12000, 500), G = R(1.2, 1, 1.6, 0.1), I = rd(l * b * b * b / 12, 0), g = rd(I * 1.025 / D, 2), N = rd(G - g, 2);
      const w = { l: f(l, 0), b: f(b, 0), D: f(D, 0), G: f(G, 1), I: f(I, 0), g: f(g, 2), N: f(N, 2), r: f(1.025, 3) };
      return { q: tf('A ship of {D} t has a GM of {G} m. Sea water from the hoses covers the deck of a space {l} m long and {b} m wide, and can run from side to side. What GM is left, in metres? Look only at the moving water, not at its weight.', w),
        steps: [tf('Second moment of the water surface: {l} × {b}³ ÷ 12 = {I} m⁴.', w), tf('Loss of GM: {I} × {r} ÷ {D} = {g} m.', w), tf('Left: {G} − {g} = {N} m.', w),
          t('The width counts three times over. The weight of water high in the ship takes away still more.')], ans: N, dec: 2, unit: 'm', tol: 0.02 }; }
  ];
}
"""

FIR_EX_COUNT = 5
