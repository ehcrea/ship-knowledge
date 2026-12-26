"""The worked examples on lifeboats and liferafts (lesson 'Lifeboats and liferafts'), read by study.py. Checked by tools/tests/lifeboats.test.mjs."""

LFB_EX = r"""
function exLifeboats(id) {
  if (id !== 'lifeboats') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // how fast a free-fall boat hits the water
    (R, f) => { const h = R(20, 10, 30, 1), v = rd(Math.sqrt(2 * 9.81 * h), 1), k = rd(v * 3.6, 0), w = { h: f(h, 0), v: f(v, 1), k: f(k, 0), g: f(9.81, 2), c: f(3.6, 1) };
      return { q: tf('A free-fall lifeboat drops {h} m from its ramp to the sea. How fast does it hit the water, in km/h? Leave out the slide down the ramp and the air. Use g = {g} m/s².', w),
        steps: [tf('Energy of height becomes energy of motion: v = √(2 × {g} × {h}) = {v} m/s.', w), tf('In km/h: {v} × {c} = {k}.', w), t('That is as fast as a car. The pointed bow cuts into the water, so the boat slows down over several metres, and the seats spread the push over the whole back.')], ans: k, dec: 0, unit: t('km/h'), tol: 1 }; },
    // the push on the hydrostatic release
    (R, f) => { const z = R(3, 1.5, 4, 0.5), d = R(6, 4, 10, 1), p = rd(1025 * 9.81 * z / 1000, 1), A = rd(Math.PI * d * d / 4, 1), F = rd(p * A / 10, 0), w = { z: f(z, 1), d: f(d, 0), p: f(p, 1), A: f(A, 1), F: f(F, 0), r: f(1025, 0), g: f(9.81, 2), m: f(1000, 0), n: f(10, 0) };
      return { q: tf('A hydrostatic release holds a liferaft on a sinking ship. Water presses on a round plate {d} cm across, with air behind it. With how many newtons does the water push at a depth of {z} m? Sea water weighs {r} kg/m³.', w),
        steps: [tf('Water pressure: {r} × {g} × {z} ÷ {m} = {p} kPa.', w), tf('Area of the plate: π × {d}² ÷ 4 = {A} cm².', w), tf('Push: {p} × {A} ÷ {n} = {F} N, because 1 kPa on 1 cm² is 0.1 N.', w), t('The push moves a spring or a knife that cuts the raft loose. Rain and waves on deck press far less, so they do not set it off.')], ans: F, dec: 0, unit: 'N', tol: 0.02 * F + 1 }; },
    // size of one tube
    (R, f) => { const n = R(25, 6, 50, 1), e = R(180, 80, 300, 10), M = rd(n * 82.5 + e, 1), V = rd(M / 1025, 2), w = { n: f(n, 0), e: f(e, 0), a: f(82.5, 1), M: f(M, 1), V: f(V, 2), r: f(1025, 0) };
      return { q: tf('A liferaft has two tubes, one on top of the other. If one bursts, the other must still carry everyone. The raft is for {n} people of {a} kg and weighs {e} kg itself. How many m³ must one tube hold at least? Sea water weighs {r} kg/m³.', w),
        steps: [tf('Mass to carry: {n} × {a} + {e} = {M} kg.', w), tf('A floating raft pushes aside its own mass of water: {M} ÷ {r} = {V} m³.', w), t('A real raft needs more, because the sides must also stand above the waves.')], ans: V, dec: 2, unit: 'm³', tol: 0.015 }; },
    // heat lost through a suit
    (R, f) => { const d = R(5, 3, 8, 1), T = R(4, 0, 14, 1), dT = 32 - T, Q = rd(0.05 * 1.8 * dT / (d / 1000), 0), w = { d: f(d, 0), T: f(T, 0), D: f(dT, 0), Q: f(Q, 0), s: f(32, 0), k: f(0.05, 2), A: f(1.8, 1), m: f(d / 1000, 3) };
      return { q: tf('An immersion suit is made of foam rubber {d} mm thick, which conducts {k} W for each metre and degree. The skin inside is {s} °C, the sea {T} °C, and the suit covers {A} m². How many watts of heat does the body lose through it?', w),
        steps: [tf('Difference in temperature: {s} − {T} = {D} °C.', w), tf('Heat: {k} × {A} × {D} ÷ {m} = {Q} W.', w), t('A resting body makes about 100 W, and more when it shivers. What it loses beyond that cools it down. Air and warm clothes under the suit slow the loss much further.')], ans: Q, dec: 0, unit: 'W', tol: 0.01 * Q + 1 }; },
    // how long the water lasts
    (R, f) => { const c = R(25, 10, 50, 5), n = R(15, 5, 50, 1), m = Math.min(n, c), W = rd(c * 1.5, 1), u = rd(m * 0.5, 1), D = rd(1 + W / u, 1), w = { c: f(c, 0), n: f(m, 0), W: f(W, 1), u: f(u, 1), D: f(D, 1), a: f(1.5, 1), b: f(0.5, 1), x: f(rd(W / u, 1), 1) };
      return { q: tf('A liferaft for {c} people carries {a} litres of water for each place. Only {n} people are on board. They drink nothing on the first day and then {b} litres each a day. After how many days is the water gone?', w),
        steps: [tf('Water on board: {c} × {a} = {W} litres.', w), tf('Used each day: {n} × {b} = {u} litres.', w), tf('Days: 1 + {W} ÷ {u} = {D}.', w), t('Healthy people can wait a day, because the body still has water to spare. The injured and children drink from the start. Rain is collected from the canopy.')], ans: D, dec: 1, unit: t('days'), tol: 0.1 }; }
  ];
}
"""

LFB_EX_COUNT = 5
