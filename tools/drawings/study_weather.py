"""The worked examples on weather and routes (lesson 'Weather and the route'), read by study.py. Checked by tools/tests/weather.test.mjs."""

WEA_EX = r"""
function exWeather(id) {
  if (id !== 'weather') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), r = Math.PI / 180;
  return [
    // great circle against the parallel of latitude
    (R, f) => { const a = R(40, 30, 60, 5), d = R(60, 40, 100, 5), p = rd(d * 60 * Math.cos(a * r), 0), g = rd(2 * Math.asin(Math.cos(a * r) * Math.sin(d / 2 * r)) / r, 2), G = rd(g * 60, 0), x = p - G;
      const w = { a: f(a, 0), d: f(d, 0), h: f(d / 2, 1), p: f(p, 0), g: f(g, 2), G: f(G, 0), x: f(x, 0), s: f(60, 0) };
      return { q: tf('Two ports both lie at {a}° N, {d}° of longitude apart. A ship can sail due east all the way, or follow the great circle. How many nautical miles shorter is the great circle?', w),
        steps: [tf('Due east: {d} × {s} × cos {a}° = {p} miles.', w), tf('Angle of the great circle: 2 × arcsin(cos {a}° × sin {h}°) = {g}°.', w), tf('One degree is {s} miles: {g} × {s} = {G} miles.', w), tf('Shorter: {p} − {G} = {x} miles.', w), t('The gain grows with the latitude and the distance. But the great circle also goes closer to the pole, where storms and ice may wait.')], ans: x, dec: 0, unit: t('nautical miles'), tol: 0.02 * x + 2 }; },
    // round the storm or through it
    (R, f) => { const P = R(600, 400, 900, 50), v = R(8, 6, 9, 1), V = R(15, 14, 18, 1), e = R(150, 50, 150, 10), A = rd(P / v, 1), B = rd((P + e) / V, 1), x = rd(A - B, 1);
      const w = { P: f(P, 0), v: f(v, 0), V: f(V, 0), e: f(e, 0), s: f(P + e, 0), A: f(A, 1), B: f(B, 1), x: f(x, 1) };
      return { q: tf('A storm covers {P} miles of the route. In it, the ship can make only {v} knots. Going round adds {e} miles, but there she makes {V} knots. How many hours does going round save?', w),
        steps: [tf('Through the storm: {P} ÷ {v} = {A} hours.', w), tf('Round it: ({P} + {e}) ÷ {V} = {s} ÷ {V} = {B} hours.', w), tf('Saved: {A} − {B} = {x} hours.', w), t('And that does not count the damage to ship and cargo that she avoids.')], ans: x, dec: 1, unit: t('hours'), tol: 0.15 }; },
    // when the gales arrive
    (R, f) => { const D = R(500, 400, 900, 20), g = R(150, 100, 200, 10), e = R(55, 50, 100, 5), c = R(12, 8, 20, 1), s = D - g - e, x = rd(s / c, 1);
      const w = { D: f(D, 0), g: f(g, 0), e: f(e, 0), c: f(c, 0), s: f(s, 0), x: f(x, 1) };
      return { q: tf('The centre of a tropical storm is {D} miles from a port and comes straight towards it at {c} knots. Gales reach {g} miles out from the centre. The forecast may be wrong by {e} miles. After how many hours must the ship be gone, if you count with the worst case?', w),
        steps: [tf('The gales may be nearer than you think: {D} − {g} − {e} = {s} miles.', w), tf('{s} ÷ {c} = {x} hours.', w), t('The ship must have left well before that, because she also needs time to get out of its way.')], ans: x, dec: 1, unit: t('hours'), tol: 0.1 }; },
    // the two sides of a storm
    (R, f) => { const u = R(70, 60, 100, 5), c = R(12, 6, 20, 1), a = u + c, b = u - c, q = rd(a / b, 3), x = rd(q * q, 1);
      const w = { u: f(u, 0), c: f(c, 0), a: f(a, 0), b: f(b, 0), q: f(q, 3), x: f(x, 1) };
      return { q: tf('The wind around the eye of a storm blows at {u} knots, and the storm moves at {c} knots. The push of the wind grows with the square of its speed. How many times harder does the wind push on the dangerous side than on the other side?', w),
        steps: [tf('Dangerous side: {u} + {c} = {a} knots. Other side: {u} − {c} = {b} knots.', w), tf('{a} ÷ {b} = {q}, and {q}² = {x}.', w), t('Real storms are less tidy than this sum, but the difference between the two sides is real.')], ans: x, dec: 1, unit: t('times'), tol: 0.06 }; },
    // slow down and let the storm pass
    (R, f) => { const D = R(1200, 1200, 2400, 60), V = R(16, 14, 20, 1), h = R(15, 5, 15, 1), T = rd(D / V, 1), U = rd(T + h, 1), v = rd(D / U, 2), x = rd((1 - v * v / V / V) * 100, 0);
      const w = { D: f(D, 0), V: f(V, 0), h: f(h, 0), T: f(T, 1), U: f(U, 1), v: f(v, 2), x: f(x, 0) };
      return { q: tf('A ship is {D} miles from a strait and sails at {V} knots. A storm will leave the strait {h} hours after she would get there. She slows down, so that she arrives just then. The fuel for each mile grows with the square of the speed. How many percent of the fuel does she save on this stretch?', w),
        steps: [tf('At full speed: {D} ÷ {V} = {T} hours. She may take {T} + {h} = {U} hours.', w), tf('New speed: {D} ÷ {U} = {v} knots.', w), tf('Fuel: ({v} ÷ {V})² of the old amount, so she saves {x}%.', w), t('Hurrying and then waiting would cost more fuel, and she would wait close to the storm.')], ans: x, dec: 0, unit: '%', tol: 1 }; }
  ];
}
"""

WEA_EX_COUNT = 5
