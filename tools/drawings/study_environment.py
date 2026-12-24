"""The worked examples under the lesson 'Ships and the environment', read by study.py. Checked by tools/tests/environment.test.mjs."""

ENV_EX = r"""
function exEnviron(id) {
  if (id !== 'environment') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // CO2 of a voyage and per tonne of cargo and nautical mile
    (R, f) => { const D = R(6000, 2000, 11000, 100), V = R(12.5, 11, 15, 0.5), F = R(28, 20, 45, 1), m = R(70000, 40000, 90000, 1000);
      const d = rd(D / (24 * V), 2), q = rd(d * F, 0), c = rd(q * 3.114, 0), e = rd(c * 1e6 / (m * D), 2);
      const w = { D: f(D, 0), V: f(V, 1), F: f(F, 0), m: f(m, 0), d: f(d, 2), q: f(q, 0), c: f(c, 0), e: f(e, 2), cf: f(3.114, 3), M: f(1000000, 0) };
      return { q: tf('A bulk carrier carries {m} t of cargo over {D} nautical miles at {V} knots. Her engine burns {F} t of heavy fuel oil a day. Each tonne of it gives {cf} t of CO₂. How many grams of CO₂ does she make per tonne of cargo and nautical mile?', w),
        steps: [tf('Time = {D} ÷ (24 × {V}) = {d} days.', w), tf('Fuel = {d} × {F} = {q} t.', w), tf('CO₂ = {q} × {cf} = {c} t. A tonne of fuel gives about three tonnes of CO₂, because each carbon atom takes two oxygen atoms from the air.', w),
          tf('Per tonne of cargo and mile = {c} × {M} g ÷ ({m} × {D}) = {e} g.', w),
          t('The yearly rating divides by what the ship can carry, not by the cargo on board, so that figure is a little lower for the same voyage.')], ans: e, dec: 2, unit: t('g per tonne-mile'), tol: 0.05 }; },
    // the tank for the same energy in another fuel
    (R, f) => { const V = R(1500, 500, 4000, 100), k = R(0, 0, 2, 1), X = [[t('methanol'), 19.9, 0.79], [t('LNG'), 48, 0.45], [t('ammonia'), 18.6, 0.68]][k];
      const m = rd(V * 0.97, 0), E = rd(m * 40.2, 0), m2 = rd(E / X[1], 0), V2 = rd(m2 / X[2], 0);
      const w = { V: f(V, 0), r: f(0.97, 2), h: f(40.2, 1), n: X[0], h2: f(X[1], 1), r2: f(X[2], 2), m: f(m, 0), E: f(E, 0), m2: f(m2, 0), V2: f(V2, 0), x: f(V2 / V, 1) };
      return { q: tf('A ship has tanks for {V} m³ of fuel oil ({r} t/m³, {h} GJ per tonne). She changes to {n} ({r2} t/m³, {h2} GJ per tonne). How large must the tanks be for the same energy?', w),
        steps: [tf('Mass of the oil = {V} × {r} = {m} t.', w), tf('Energy = {m} × {h} = {E} GJ.', w), tf('Mass of the new fuel = {E} ÷ {h2} = {m2} t.', w), tf('Volume = {m2} ÷ {r2} = {V2} m³, about {x} times as much.', w),
          t('In practice the tanks take even more room: insulation, empty spaces around the tank for safety, and a tank is never filled to the top. Many ships accept a shorter range instead.')], ans: V2, dec: 0, unit: 'm³', tol: Math.max(5, V2 * 0.01) }; }
  ];
}
"""

ENV_EX_COUNT = 2
