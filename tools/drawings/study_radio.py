"""The worked examples on radio and rescue (lesson 'Calling for help at sea'), read by study.py. Checked by tools/tests/radio.test.mjs."""

RAD_EX = r"""
function exRadio(id) {
  if (id !== 'radio') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // how far VHF reaches
    (R, f) => { const a = R(16, 4, 40, 1), b = R(81, 30, 200, 1), p = rd(Math.sqrt(a), 2), q = rd(Math.sqrt(b), 2), D = rd(2.2 * (p + q), 1);
      const w = { a: f(a, 0), b: f(b, 0), p: f(p, 2), q: f(q, 2), D: f(D, 1), k: f(2.2, 1), s: f(rd(p + q, 2), 2) };
      return { q: tf('A ship\'s VHF antenna is {a} m above the sea, the antenna of the coast station {b} m. About how many nautical miles apart can they still talk? For each antenna, take {k} times the square root of its height in metres, and add the two.', w),
        steps: [tf('Square roots: √{a} = {p} and √{b} = {q}.', w), tf('Together: {p} + {q} = {s}.', w), tf('Range: {k} × {s} = {D} nautical miles.', w),
          t('This is an estimate for a flat sea with no land in between. A handheld radio is weaker and is held low, so it reaches only a few miles.')], ans: D, dec: 1, unit: 'nm', tol: 0.2 }; },
    // how long a helicopter can stay
    (R, f) => { const d = R(75, 30, 100, 5), v = R(125, 110, 150, 5), E = R(3.5, 3, 4.5, 0.5), r = R(0.5, 0.5, 0.5, 0.5), g = rd(2 * d / v, 2), h = rd(E - r - g, 2), m = rd(h * 60, 0);
      const w = { d: f(d, 0), v: f(v, 0), E: f(E, 1), r: f(r, 1), g: f(g, 2), h: f(h, 2), m: f(m, 0) };
      return { q: tf('A rescue helicopter has fuel for {E} hours and must land with {r} hours in reserve. The ship in danger is {d} nautical miles from the base. The helicopter flies at {v} knots, with no wind. How many minutes can it stay with the ship?', w),
        steps: [tf('Out and back: 2 × {d} ÷ {v} = {g} hours.', w), tf('Time left: {E} − {r} − {g} = {h} hours.', w), tf('In minutes: {h} × 60 = {m}.', w),
          t('Every mile farther out counts twice. That is why ships are asked to steer towards the helicopter.')], ans: m, dec: 0, unit: t('min'), tol: 1.5 }; },
    // where the raft has drifted
    (R, f) => { const W = R(30, 15, 40, 5), k = R(4, 3, 5, 0.5), c = R(0.9, 0.5, 1.5, 0.1), T = R(5, 2, 8, 1), l = rd(W * k / 100, 2), V = rd(Math.sqrt(l * l + c * c), 2), D = rd(V * T, 1);
      const w = { W: f(W, 0), k: f(k, 1), c: f(c, 1), T: f(T, 0), l: f(l, 2), V: f(V, 2), D: f(D, 1) };
      return { q: tf('A liferaft drifts with the wind at {k}% of the wind speed. The wind blows at {W} knots to the east, and a current runs at {c} knots to the north. How many nautical miles from the start is the raft after {T} hours?', w),
        steps: [tf('Drift with the wind: {W} × {k} ÷ 100 = {l} knots to the east.', w), tf('Together with the current, at right angles: √({l}² + {c}²) = {V} knots.', w), tf('Distance: {V} × {T} = {D} nautical miles.', w),
          t('So a search does not start at the last position but where the raft should be by now.')], ans: D, dec: 1, unit: 'nm', tol: 0.15 }; },
    // expanding square search
    (R, f) => { const s = R(0.5, 0.2, 1, 0.1), n = R(8, 6, 12, 2), v = R(12, 8, 18, 1), k = n / 2, L = rd(s * k * (k + 1), 2), m = rd(L / v * 60, 0);
      const w = { s: f(s, 1), n: f(n, 0), v: f(v, 0), k: f(k, 0), j: f(k + 1, 0), L: f(L, 2), m: f(m, 0) };
      return { q: tf('A ship searches in growing squares. The first two legs are {s} nautical miles long, the next two twice as long, the next two three times, and so on. She sails {n} legs at {v} knots. How many minutes does this take?', w),
        steps: [tf('There are {k} pairs of legs. Together they are {s} × {k} × {j} = {L} nautical miles.', w), tf('Time: {L} ÷ {v} × 60 = {m} minutes.', w),
          t('The path grows with the square of the number of legs. So the first position matters more than anything else.')], ans: m, dec: 0, unit: t('min'), tol: 1.5 }; },
    // how weak the signal is at the satellite
    (R, f) => { const Pw = R(5, 5, 5, 1), d = R(850, 800, 1500, 50), A = rd(4 * Math.PI * d * d / 1e6, 2), I = rd(Pw / A, 2);
      const w = { P: f(Pw, 0), d: f(d, 0), A: f(A, 2), I: f(I, 2) };
      return { q: tf('An emergency beacon sends with a power of {P} W, equally in all directions. A satellite is {d} km away. How many picowatts (millionths of a millionth of a watt) reach each square metre there?', w),
        steps: [tf('The power spreads over a sphere: 4 × π × {d}² ÷ 1,000,000 = {A} million km².', w), tf('One million km² is a million million m². So {P} W ÷ {A} = {I} picowatts for each square metre.', w),
          t('Twice as far away, only a quarter arrives. That is enough, because the beacon sends on a quiet channel kept free for it.')], ans: I, dec: 2, unit: 'pW/m²', tol: 0.02 * I + 0.005 }; }
  ];
}
"""

RAD_EX_COUNT = 5
