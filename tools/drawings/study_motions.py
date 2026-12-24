"""The worked examples under the lesson 'How a ship moves in waves' (study plan 3.4), read by study.py. Checked by tools/tests/motions.test.mjs."""

MOT_EX = r"""
function exMotions(id) {
  if (id !== 'motions') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), cosd = (a) => rd(Math.cos(a * Math.PI / 180), 3);
  return [
    // length and speed of a wave
    (R, f) => { const T = R(10, 5, 15, 0.5), l = rd(1.56 * T * T, 0), c = rd(1.56 * T, 1), w = { T: f(T, 1), l: f(l, 0), c: f(c, 1), k: f(rd(c / 0.514, 0), 0) };
      return { q: tf('In deep water the crests of the waves pass a fixed buoy every {T} seconds. How long are the waves?', w),
        steps: [t('In deep water the length in metres is g × T² ÷ 2π = 1.56 × T².'), tf('Length = 1.56 × {T}² = {l} m.', w), tf('Speed = length ÷ period = 1.56 × {T} = {c} m/s, about {k} knots.', w),
          t('Deep means deeper than half the length of the wave. In shallower water waves become shorter, slower and steeper.')], ans: l, dec: 0, unit: 'm', tol: 1 }; },
    // natural roll period
    (R, f) => { const B = R(30, 12, 50, 1), G = R(2.25, 0.5, 4, 0.25), s = rd(Math.sqrt(G), 3), T = rd(0.8 * B / s, 1), w = { B: f(B, 0), G: f(G, 2), s: f(s, 3), T: f(T, 1) };
      return { q: tf('A ship is {B} m wide and has a metacentric height GM of {G} m. Estimate her own roll period with 0.8 × B ÷ √GM.', w),
        steps: [tf('√GM = √{G} = {s}.', w), tf('Roll period = 0.8 × {B} ÷ {s} = {T} s.', w), t('The number 0.8 stands for how the weight is spread over the breadth. It differs a little from ship to ship.'),
          t('Officers also use it the other way round: they time the rolling and work out GM.')], ans: T, dec: 1, unit: t('seconds'), tol: 0.15 }; },
    // period of encounter
    (R, f) => { const T = R(10, 8, 14, 0.5), V = R(16, 8, 16, 1), a = R(135, 0, 180, 15), c = cosd(a), z = rd(3 * T * T / (3 * T + V * c), 1), w = { T: f(T, 1), V: f(V, 0), a: f(a, 0), c: f(c, 3), n: f(rd(3 * T * T, 1), 1), d: f(rd(3 * T + V * c, 2), 2), z: f(z, 1) };
      return { q: tf('A ship sails at {V} knots in waves with a period of {T} seconds. The angle between her bow and the direction the waves come from is {a}°, so 0° is from ahead and 180° from behind. How many seconds pass between two crests that meet her? Use T_e = 3 × T_w² ÷ (3 × T_w + V × cos α).', w),
        steps: [tf('cos {a}° = {c}.', w), tf('3 × {T}² = {n}, and 3 × {T} + {V} × ({c}) = {d}.', w), tf('T_e = {n} ÷ {d} = {z} s.', w), t('Compare this with her own roll period. If the two are close, change speed or course.')], ans: z, dec: 1, unit: t('seconds'), tol: 0.15 }; },
    // the speed at which waves and roll are in step
    (R, f) => { const T = R(10, 8, 12, 0.5), r = R(16, 14, 18, 0.5), a = R(135, 130, 180, 5), c = cosd(a), d = rd(3 * T * T / r - 3 * T, 2), z = rd(d / c, 1), w = { T: f(T, 1), r: f(r, 1), a: f(a, 0), c: f(c, 3), d: f(d, 2), z: f(z, 1) };
      return { q: tf('A ship has a roll period of {r} seconds. The waves have a period of {T} seconds and come from {a}° off the bow, so partly from behind. At what speed do they arrive in step with her rolling?', w),
        steps: [t('In step means T_e = roll period. So 3 × T_w + V × cos α = 3 × T_w² ÷ roll period.'), tf('V × cos α = 3 × {T}² ÷ {r} − 3 × {T} = {d}.', w), tf('V = {d} ÷ ({c}) = {z} knots.', w), t('The master stays well away from this speed, or chooses another course.')], ans: z, dec: 1, unit: t('knots'), tol: 0.15 }; },
    // acceleration at the bow
    (R, f) => { const z = R(3, 1, 5, 0.5), T = R(7, 5, 12, 0.5), o = rd(2 * Math.PI / T, 3), a = rd(o * o * z, 2), w = { z: f(z, 1), T: f(T, 1), o: f(o, 3), a: f(a, 2), p: f(rd(100 * a / 9.81, 0), 0) };
      return { q: tf('In waves from ahead the bow of a ship goes {z} m up and {z} m down from its middle position, once every {T} seconds. Take this as a sine wave. What is the greatest acceleration at the bow?', w),
        steps: [tf('ω = 2π ÷ {T} = {o} per second.', w), tf('Acceleration = ω² × {z} = {o}² × {z} = {a} m/s².', w), tf('That is {p}% of gravity. Lashings on deck and stomachs feel it on top of the normal weight.', w), t('Near the middle of the ship the motion is much smaller. That is the best place if you get seasick.')], ans: a, dec: 2, unit: 'm/s²', tol: 0.03 }; }
  ];
}
"""

MOT_EX_COUNT = 5
