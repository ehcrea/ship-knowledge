"""The worked examples on rest and watchkeeping (lesson 'Awake on watch'), read by study.py. Checked by tools/tests/watch.test.mjs."""

WAT_EX = r"""
function exWatch(id) {
  if (id !== 'watch') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // port work on top of six on, six off
    (R, f) => { const p = R(3.5, 2.5, 6, 0.5), r = rd(24 - 12 - p, 1), x = rd(10 - r, 1);
      const w = { p: f(p, 1), r: f(r, 1), x: f(x, 1), a: f(24, 0), b: f(12, 0), m: f(10, 0) };
      return { q: tf('An officer has two watches of 6 hours in one day. The ship is in port for part of it, and cargo work takes {p} more hours. How many hours of rest are missing from the {m} hours that the rules ask for?', w),
        steps: [tf('Rest: {a} − {b} − {p} = {r} hours.', w), tf('Missing: {m} − {r} = {x} hours.', w), t('So the plan breaks the rules before the ship has even sailed. Somebody else must do the work, or the ship must wait.')], ans: x, dec: 1, unit: t('hours'), tol: 0.02 }; },
    // sleep debt
    (R, f) => { const s = R(5.5, 4, 7, 0.5), n = R(6, 3, 14, 1), g = rd(8 - s, 1), x = rd(g * n, 1);
      const w = { s: f(s, 1), n: f(n, 0), g: f(g, 1), x: f(x, 1), e: f(8, 0) };
      return { q: tf('Somebody needs {e} hours of sleep a day but gets only {s} hours, for {n} days. How large is the sleep debt at the end, in hours?', w),
        steps: [tf('Each day: {e} − {s} = {g} hours too little.', w), tf('After {n} days: {g} × {n} = {x} hours.', w), t('Resting without sleep does not pay this back. Only sleep does, and it can take several nights.')], ans: x, dec: 1, unit: t('hours'), tol: 0.05 }; },
    // how far she sails before help is on the bridge
    (R, f) => { const m = R(12, 3, 12, 1), v = R(14, 8, 22, 1), k = R(60, 30, 120, 10), s = m * 60 + 30 + k, x = rd(v * s / 3600, 2);
      const w = { m: f(m, 0), v: f(v, 0), k: f(k, 0), s: f(s, 0), x: f(x, 2), a: f(15, 0), h: f(3600, 0), c: f(60, 0) };
      return { q: tf('The officer falls asleep just after pressing the button of the watch alarm, which is set to {m} minutes. After that come {a} s until the alarm on the bridge and {a} s until the alarm in the master\'s cabin. The officer sleeps through it all, and the master needs {k} s to reach the bridge. How many nautical miles does the ship sail in that time at {v} knots?', w),
        steps: [tf('Time: {m} × {c} + {a} + {a} + {k} = {s} s.', w), tf('Distance: {v} × {s} ÷ {h} = {x} nautical miles.', w), t('Near a coast that can be too far. A shorter setting and a lookout make it safer.')], ans: x, dec: 2, unit: t('nautical miles'), tol: 0.01 * x + 0.01 }; },
    // coffee before going to bed
    (R, f) => { const c = R(200, 80, 300, 10), h = R(4, 2, 12, 1), H = 5.5, y = rd(h / H, 2), x = rd(c * Math.pow(0.5, y), 0);
      const w = { c: f(c, 0), h: f(h, 0), H: f(H, 1), y: f(y, 2), x: f(x, 0) };
      return { q: tf('An officer drinks coffee with {c} mg of caffeine and goes to bed {h} hours later. About half of the caffeine disappears every {H} hours. How many milligrams are still in the body at bedtime?', w),
        steps: [tf('Number of halvings: {h} ÷ {H} = {y}.', w), tf('Left: {c} × 0.5^{y} = {x} mg.', w), t('People differ a lot, so this is only a guide. Coffee late in the watch costs sleep afterwards.')], ans: x, dec: 0, unit: 'mg', tol: 0.02 * x + 1 }; },
    // independent safeguards
    (R, f) => { const a = R(20, 10, 40, 5), b = R(10, 5, 30, 5), c = R(50, 20, 100, 10), n = R(100, 20, 300, 20), N = n * 1000, d = a * b * c, x = rd(N / d, 1), y = rd(N / (a * b), 0);
      const w = { a: f(a, 0), b: f(b, 0), c: f(c, 0), N: f(N, 0), d: f(d, 0), x: f(x, 1), y: f(y, 0) };
      return { q: tf('On a fleet of ships, the officer nods off in 1 night watch out of {a}. The lookout misses it 1 time in {b}, and the watch alarm fails 1 time in {c}. These numbers are made up, and the three do not affect each other. In how many of {N} night watches do all three fail?', w),
        steps: [tf('All three together: 1 in {a} × {b} × {c} = 1 in {d}.', w), tf('{N} ÷ {d} = {x} watches.', w), tf('With the alarm switched off it would be {N} ÷ ({a} × {b}) = {y} watches. In real life one cause, such as too little crew, often makes several safeguards fail at once.', w)], ans: x, dec: 1, unit: t('watches'), tol: 0.02 * x + 0.06 }; }
  ];
}
"""

WAT_EX_COUNT = 5
