"""The worked examples on navigation (lesson 'Finding the way at sea'), read by study.py.
The horizon with normal refraction is 3.86 x sqrt(height in m) km, which is 2.08 x sqrt(height) nautical miles.
Checked by tools/tests/navigation.test.mjs."""

NAV_EX = r"""
function exNavigation(id) {
  if (id !== 'navigation') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), r = Math.PI / 180, n3 = (x) => String(x).padStart(3, '0');
  return [
    // plane sailing over a short distance
    (R, f) => { const a = R(50, 10, 60, 1), p = R(24, 10, 50, 2), q = R(40, 10, 60, 2), m = rd(a + p / 120, 1), e = rd(q * Math.cos(m * r), 1), D = rd(Math.hypot(p, e), 1), C = rd(Math.atan2(e, p) / r, 0);
      const w = { a: f(a, 0), p: f(p, 0), q: f(q, 0), m: f(m, 1), e: f(e, 1), D: f(D, 1), C: f(C, 0) };
      return { q: tf('A ship starts at latitude {a}° N. Her next waypoint lies {p} minutes of latitude further north and {q} minutes of longitude further east. How far is it, in nautical miles?', w),
        steps: [tf('North: {p} minutes of latitude is {p} miles.', w), tf('Halfway, the latitude is {m}°. East: {q} × cos {m}° = {e} miles, because a minute of longitude is shorter there.', w), tf('Distance: √({p}² + {e}²) = {D} miles.', w), tf('Course: the angle whose tangent is {e} ÷ {p}, so {C}° from north towards east.', w),
          t('This treats the sea as flat. Over a few hundred miles or more you need the real shape of the Earth: a great circle.')], ans: D, dec: 1, unit: t('nautical miles'), tol: 0.15 }; },
    // compass course to true course
    (R, f) => { const c = R(112, 20, 340, 1), d = R(3, 1, 6, 1), v = R(8, 2, 15, 1), g = c - d, T = g + v;
      const w = { c: n3(c), d: f(d, 0), v: f(v, 0), g: n3(g), T: n3(T) };
      return { q: tf('The magnetic compass shows {c}°. On this course the deviation is {d}° west, and the variation here is {v}° east. What is the true course?', w),
        steps: [t('From compass to true: add what is east, take off what is west.'), tf('Deviation west: {c}° − {d}° = {g}°. That is the magnetic course.', w), tf('Variation east: {g}° + {v}° = {T}°. That is the true course.', w),
          t('To go the other way, from the chart to the compass, turn the signs round.')], ans: T, dec: 0, unit: '°', tol: 0.5 }; },
    // doubling the angle on the bow
    (R, f) => { const a = R(30, 25, 45, 5), V = R(12, 8, 20, 1), m = R(20, 10, 30, 5), D = rd(V * m / 60, 2), A = rd(D * Math.sin(2 * a * r), 2), b = 2 * a;
      const w = { a: f(a, 0), b: f(b, 0), V: f(V, 0), m: f(m, 0), D: f(D, 2), A: f(A, 2) };
      return { q: tf('A ship sails straight on at {V} knots. A lighthouse lies {a}° off the bow. After {m} minutes it lies {b}° off the bow. How far away is it then?', w),
        steps: [tf('Distance sailed: {V} × {m} ÷ 60 = {D} miles.', w), t('The angle has doubled, so the two sight lines and the track form a triangle with two equal sides: the distance sailed and the distance to the lighthouse.'), tf('So the lighthouse is {D} miles away.', w), tf('On this course she will pass it at {D} × sin {b}° = {A} miles.', w),
          t('This needs only a compass and a clock. A current makes it wrong, because then the distance over the ground is different.')], ans: D, dec: 2, unit: t('nautical miles'), tol: 0.02 }; },
    // how far off a light comes over the horizon
    (R, f) => { const h = R(16, 4, 36, 1), H = R(49, 16, 100, 1), x = rd(2.08 * Math.sqrt(h), 1), y = rd(2.08 * Math.sqrt(H), 1), D = rd(x + y, 1);
      const w = { h: f(h, 0), H: f(H, 0), x: f(x, 1), y: f(y, 1), D: f(D, 1), k: f(2.08, 2) };
      return { q: tf('A lighthouse stands {H} m above the sea. The officer\'s eyes are {h} m above the sea. At what distance does the light come over the horizon? Distance to the horizon in nautical miles = {k} × √height in metres.', w),
        steps: [tf('From the bridge to the horizon: {k} × √{h} = {x} miles.', w), tf('From the light to the same horizon: {k} × √{H} = {y} miles.', w), tf('Together: {x} + {y} = {D} miles.', w),
          t('The light must also be bright enough and the air clear enough. The chart gives how far the light reaches.')], ans: D, dec: 1, unit: t('nautical miles'), tol: 0.15 }; },
    // radar echo
    (R, f) => { const u = R(74, 20, 240, 2), s = rd(u * 299.8 / 2 / 1000, 2), D = rd(s / 1.852, 2);
      const w = { u: f(u, 0), s: f(s, 2), D: f(D, 2), c: f(299.8, 1), h: f(rd(u * 299.8, 0), 0), k: f(1.852, 3), n: f(1000, 0) };
      return { q: tf('A radar pulse comes back after {u} microseconds. Radio waves travel {c} m in one microsecond. How far away is the target, in nautical miles?', w),
        steps: [tf('Out and back: {u} × {c} = {h} m.', w), tf('One way: {h} ÷ 2 ÷ {n} = {s} km.', w), tf('In nautical miles: {s} ÷ {k} = {D}.', w),
          t('An error of one tenth of a microsecond is only 15 m. That is why radar measures distance so well.')], ans: D, dec: 2, unit: t('nautical miles'), tol: 0.03 }; }
  ];
}
"""

NAV_EX_COUNT = 5
