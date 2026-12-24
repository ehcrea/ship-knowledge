"""The worked examples under the lesson 'Tides and passage planning' (study plan 3.3), read by study.py. Checked by tools/tests/tides.test.mjs."""

TID_EX = r"""
function exTides(id) {
  if (id !== 'tides') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), deg = 180 / Math.PI;
  return [
    // the height of the tide between low and high water
    (R, f) => { const a = R(1.2, 0.4, 2, 0.1), r = R(4, 2, 7, 0.2), b = rd(a + r, 1), D = R(6, 5.6, 6.6, 0.2), h = R(2, 1, 5, 0.5), u = rd(180 * h / D, 1), c = rd(Math.cos(u / deg), 3), z = rd(a + r * (1 - c) / 2, 2);
      const w = { a: f(a, 1), b: f(b, 1), r: f(r, 1), D: f(D, 1), h: f(h, 1), u: f(u, 1), c: f(c, 3), z: f(z, 2) };
      return { q: tf('Low water is {a} m and high water, {D} hours later, is {b} m. Take the rise as half a cosine wave. How high is the tide {h} hours after low water?', w),
        steps: [tf('Range = {b} − {a} = {r} m.', w), tf('{D} hours is half a wave, or 180°. After {h} hours: 180° × {h} ÷ {D} = {u}°.', w), tf('Height = {a} + {r} × (1 − cos {u}°) ÷ 2 = {a} + {r} × (1 − ({c})) ÷ 2 = {z} m.', w),
          t('Real tides are not perfect waves, and wind and air pressure change the height too. For real work, use the curve in the tide tables of the port.')], ans: z, dec: 2, unit: 'm', tol: 0.03 }; },
    // squat and under-keel clearance
    (R, f) => { const T = R(10.5, 6, 15, 0.1), C = R(0.8, 0.6, 0.85, 0.05), V = R(10, 6, 12, 1), n = R(1, 1, 2, 1), h = R(3.2, 0.5, 5, 0.1), s = rd(n * C * V * V / 100, 2), u0 = rd(s + R(1, 0.3, 2, 0.1), 1), d = rd(T + u0 - h, 1), H = rd(d + h, 1), u = rd(H - T - s, 2);
      const w = { T: f(T, 1), C: f(C, 2), V: f(V, 0), h: f(h, 1), s: f(s, 2), d: f(d, 1), H: f(H, 1), u: f(u, 2), k: f(100 / n, 0) };
      return { q: n === 1 ? tf('A ship with a draught of {T} m and a block coefficient of {C} crosses a shallow in open water at {V} knots. The charted depth is {d} m and the tide is {h} m high. Find the clearance under her keel. Squat in metres = C_B × V² ÷ {k}, with V in knots.', w)
          : tf('A ship with a draught of {T} m and a block coefficient of {C} sails through a narrow channel at {V} knots. The charted depth is {d} m and the tide is {h} m high. Find the clearance under her keel. Squat in metres = C_B × V² ÷ {k}, with V in knots.', w),
        steps: [tf('Depth of the water = {d} + {h} = {H} m.', w), tf('Squat = {C} × {V}² ÷ {k} = {s} m.', w), tf('Clearance = {H} − {T} − {s} = {u} m.', w),
          t('Waves and heel make her reach deeper still, so harbours and masters set a smallest clearance to keep.')], ans: u, dec: 2, unit: 'm', tol: 0.02 }; },
    // when is there enough water
    (R, f) => { const a = R(1.2, 0.4, 2, 0.1), r = R(4, 3, 7, 0.2), b = rd(a + r, 1), D = R(6, 5.6, 6.6, 0.2), z = rd(a + r * R(0.7, 0.2, 0.8, 0.05), 1), c = rd(1 - 2 * (z - a) / r, 3), u = rd(Math.acos(c) * deg, 1), h = rd(u * D / 180, 2);
      const w = { a: f(a, 1), b: f(b, 1), r: f(r, 1), D: f(D, 1), z: f(z, 1), c: f(c, 3), u: f(u, 1), h: f(h, 2) };
      return { q: tf('A ship needs {z} m of tide to cross a bar. Low water is {a} m and high water, {D} hours later, is {b} m. Take the rise as half a cosine wave. How many hours after low water can she cross at the earliest?', w),
        steps: [tf('Height = low water + range × (1 − cos u) ÷ 2, so cos u = 1 − 2 × ({z} − {a}) ÷ {r} = {c}.', w), tf('u = {u}°.', w), tf('Time = {u} ÷ 180 × {D} = {h} hours.', w), t('The master adds some time for safety, in case the water is lower than predicted.')], ans: h, dec: 2, unit: t('hours'), tol: 0.03 }; },
    // course to steer across a current
    (R, f) => { const V = R(12, 6, 18, 1), c = R(2, 0.5, 3.5, 0.5), k = R(90, 0, 350, 10), east = R(1, 0, 1, 1), u = rd(Math.asin(c / V) * deg, 1), g = rd(Math.sqrt(V * V - c * c), 1), z = rd((k + (east ? u : -u) + 360) % 360, 1);
      const w = { V: f(V, 0), c: f(c, 1), k: String(k).padStart(3, '0'), u: f(u, 1), g: f(g, 1), z: f(z, 1) };
      return { q: east ? tf('A ship sails at {V} knots through the water and wants to move along a course of {k}°. A current of {c} knots pushes her straight to the left. What course must she steer?', w) : tf('A ship sails at {V} knots through the water and wants to move along a course of {k}°. A current of {c} knots pushes her straight to the right. What course must she steer?', w),
        steps: [tf('Part of her speed must cancel the current: {V} × sin u = {c}.', w), tf('u = arcsin({c} ÷ {V}) = {u}°.', w), east ? tf('She points into the current, to the right: {k}° + {u}° = {z}°.', w) : tf('She points into the current, to the left: {k}° − {u}° = {z}°.', w),
          tf('Over the ground she makes √({V}² − {c}²) = {g} knots.', w)], ans: z, dec: 1, unit: '°', tol: 0.3 }; }
  ];
}
"""

TID_EX_COUNT = 4
