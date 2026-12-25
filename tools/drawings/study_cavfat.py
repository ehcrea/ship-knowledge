"""The worked examples on cavitation (lesson 'Propulsion and steering') and fatigue (lesson 'Hogging and sagging'), study plan 3.5, read by study.py.
Checked by tools/tests/cavfat.test.mjs."""

CAV_EX = r"""
function exCavFat(id) {
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  const E = {
    propulsion: [
      // cavitation number at 0.7 of the radius
      (R, f) => { const D = R(6.5, 4, 9, 0.1), h = rd(D * R(0.9, 0.7, 1.2, 0.05), 1), n = Math.round(R(24, 20, 28, 1) / (0.7 * Math.PI * D) * 60), v = R(5.8, 4, 9, 0.1), pw = rd(1.025 * 9.81 * h, 1), p = rd(101.3 + pw - 1.7, 1), u = rd(0.7 * Math.PI * D * n / 60, 1), q = rd(0.5 * 1.025 * (v * v + u * u), 0), s = rd(p / q, 2);
        const w = { D: f(D, 1), h: f(h, 1), n: f(n, 0), v: f(v, 1), w: f(pw, 1), p: f(p, 1), u: f(u, 1), q: f(q, 0), s: f(s, 2), a: f(101.3, 1), e: f(1.7, 1), d: f(1.025, 3), g: f(9.81, 2), r: f(0.7, 1), k: f(0.5, 1) };
        return { q: tf('A propeller {D} m wide makes {n} turns a minute. Its shaft is {h} m under water, and the water reaches it at {v} m/s. Find the cavitation number at {r} of the radius. Air pressure is {a} kPa, the vapour pressure {e} kPa and ρ = {d} t/m³.', w),
          steps: [tf('Pressure of the water above: {d} × {g} × {h} = {w} kPa.', w), tf('Margin before the water boils: {a} + {w} − {e} = {p} kPa.', w), tf('The blade moves round at {r} × π × {D} × {n} ÷ 60 = {u} m/s.', w), tf('Pressure of the moving water: {k} × {d} × ({v}² + {u}²) = {q} kPa.', w), tf('Cavitation number = {p} ÷ {q} = {s}.', w),
            t('The lower this number, the sooner the blade cavitates. A deeper shaft raises it, and faster blades lower it.')], ans: s, dec: 2, unit: '', tol: 0.012 }; },
      // blade area by Keller
      (R, f) => { const D = R(6.5, 4.5, 9, 0.1), h = rd(D * R(0.9, 0.7, 1.2, 0.05), 1), z = R(4, 4, 6, 1), T = Math.round(R(19, 12, 24, 1) * D * D / 10) * 10, p = rd(101.3 + 1.025 * 9.81 * h - 1.7, 1), c = rd(1.3 + 0.3 * z, 1), b = rd(p * D * D, 0), x = rd(c * T / b, 3), A = rd(x + 0.2, 2);
        const w = { D: f(D, 1), z: f(z, 0), T: f(T, 0), p: f(p, 1), c: f(c, 1), b: f(b, 0), x: f(x, 3), A: f(A, 2), i: f(1.3, 1), j: f(0.3, 1), k: f(0.2, 1) };
        return { q: tf('A ship with one propeller needs a thrust of {T} kN. The propeller is {D} m wide and has {z} blades. At the shaft the pressure is {p} kPa above the vapour pressure. What blade area ratio does Keller\'s formula ask for?', w),
          steps: [t('Keller: area ratio = (1.3 + 0.3 × number of blades) × T ÷ (pressure margin × D²) + 0.2, for a ship with one propeller.'), tf('{i} + {j} × {z} = {c}.', w), tf('{p} × {D}² = {b} kN.', w), tf('{c} × {T} ÷ {b} + {k} = {x} + {k} = {A}.', w),
            t('The ratio compares the area of all blades with the full circle. More area keeps cavitation small but adds friction, so designers do not take much more than they need.')], ans: A, dec: 2, unit: '', tol: 0.012 }; }
    ],
    hogsag: [
      // cycles until a welded joint cracks
      (R, f) => { const C = [71, 80, 90][R(2, 0, 2, 1)], q = R(100, 50, 160, 5), r = rd(C / q, 3), N = rd(2 * r * r * r, 2), w = { C: f(C, 0), q: f(q, 0), r: f(r, 3), N: f(N, 2) };
        return { q: tf('A welded joint of fatigue class {C} can stand 2 million cycles with a stress range of {C} MPa. How many million cycles can it stand if the range is {q} MPa?', w),
          steps: [t('For welded steel the life goes with the third power: N = 2 million × (class ÷ stress range)³.'), tf('{C} ÷ {q} = {r}.', w), tf('N = 2 × {r}³ = {N} million cycles.', w), t('The stress range is the whole step from the lowest to the highest stress. Halve it, and the life becomes eight times as long.')], ans: N, dec: 2, unit: t('million cycles'), tol: 0.02 }; },
      // Miner's sum over a year
      (R, f) => { const C = 90, a = R(25, 18, 30, 1), b = R(60, 50, 80, 5), n = R(2.9, 2.5, 3.4, 0.1), m = R(0.1, 0.04, 0.14, 0.02), Na = rd(2 * Math.pow(C / a, 3), 1), Nb = rd(2 * Math.pow(C / b, 3), 2), x = rd(n / Na, 4), y = rd(m / Nb, 4), s = rd(x + y, 4), Y = rd(1 / s, 0);
        const w = { C: f(C, 0), a: f(a, 0), b: f(b, 0), n: f(n, 1), m: f(m, 2), A: f(Na, 1), B: f(Nb, 2), x: f(x, 4), y: f(y, 4), s: f(s, 4), Y: f(Y, 0) };
        return { q: tf('Each year a welded joint of class {C} gets {n} million cycles of {a} MPa in normal waves and {m} million cycles of {b} MPa in storms. After how many years does Miner\'s rule expect a crack?', w),
          steps: [tf('Life at {a} MPa: 2 × ({C} ÷ {a})³ = {A} million cycles. Life at {b} MPa: 2 × ({C} ÷ {b})³ = {B} million.', w), tf('Normal waves use up {n} ÷ {A} = {x} of the life in a year.', w), tf('Storms use up {m} ÷ {B} = {y}.', w), tf('Together {s} a year, so the life is 1 ÷ {s} = {Y} years.', w),
            t('Storms bring few cycles but much damage. A designer wants at least 25 years. If the answer is less, the joint gets a better shape or thicker plates.')], ans: Y, dec: 0, unit: t('years'), tol: 1 }; }
    ]
  };
  return E[id] || [];
}
"""

CAV_EX_COUNT = 4
