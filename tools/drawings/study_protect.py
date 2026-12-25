"""The worked examples on cathodic protection (lesson 'Rust, paint and anodes') and on a ship's magnetic field, read by study.py.
Current densities, breakdown factors and the anode formula: ABS Guidance Notes on Cathodic Protection of Ships (2017), Sections 2 and 3.
Checked by tools/tests/protect.test.mjs."""

PRO_EX = r"""
function exProtect(id) {
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  const E = {
    corrosion: [
      // current for a painted hull after some years
      (R, f) => { const S = R(8000, 2000, 14000, 500), j = R(300, 220, 350, 10), y = R(5, 2, 5, 1), b = R(1.5, 0.5, 1.5, 0.5), c = rd(2 + b * y, 1), i = rd(j * c / 100, 2), I = rd(S * i / 1000, 0);
        const w = { S: f(S, 0), j: f(j, 0), y: f(y, 0), b: f(b, 1), c: f(c, 1), i: f(i, 2), I: f(I, 0), o: f(2, 0) };
        return { q: tf('A ship has {S} m² of painted steel under water. Bare steel would need {j} mA/m² at her speed. The paint starts with {o}% damage, and {b}% is added each year. What current does the hull need after {y} years?', w),
          steps: [tf('Damaged part of the paint: {o} + {b} × {y} = {c}%.', w), tf('Current per square metre: {j} × {c} ÷ 100 = {i} mA/m².', w), tf('Whole hull: {S} × {i} ÷ 1,000 = {I} A.', w),
            t('Paint does most of the work: without it the current would be many times larger. The propeller has no paint and needs its own share on top.')], ans: I, dec: 0, unit: 'A', tol: 1 }; },
      // mass of the anodes until the next docking
      (R, f) => { const S = R(1500, 500, 3000, 100), i = R(30, 26, 45, 1), T = R(2.5, 2, 3, 0.5), u = R(0.85, 0.75, 0.9, 0.05), I = rd(S * i / 1000, 1), A = rd(I * T * 8760, 0), m = rd(A / (2500 * u), 0), k = Math.ceil(m / 20);
        const w = { S: f(S, 0), i: f(i, 0), T: f(T, 1), u: f(u, 2), I: f(I, 1), A: f(A, 0), m: f(m, 0), k: f(k, 0), Q: f(2500, 0), h: f(8760, 0), g: f(20, 0) };
        return { q: tf('A small ship has {S} m² of painted steel under water and needs {i} mA/m² on average. Her next docking is in {T} years. Aluminium anodes give {Q} A·h per kg, and {u} of each block can be used. How many kilograms of anode does she need?', w),
          steps: [tf('Average current: {S} × {i} ÷ 1,000 = {I} A.', w), tf('Charge until the docking: {I} × {T} × {h} hours = {A} A·h.', w), tf('Mass: {A} ÷ ({Q} × {u}) = {m} kg.', w), tf('With blocks of {g} kg that is at least {k} blocks, spread over the hull.', w),
            t('Zinc gives only about 780 A·h per kg, so more than three times the mass would be needed.')], ans: m, dec: 0, unit: 'kg', tol: 1.5 }; }
    ],
    magnet: [
      // the Earth's field split over the ship
      (R, f) => { const B = R(49, 40, 60, 1), d = R(67, 55, 75, 1), a = R(30, 10, 80, 5), r = Math.PI / 180, z = rd(B * Math.sin(d * r), 1), h = rd(B * Math.cos(d * r), 1), x = rd(h * Math.cos(a * r), 1), y = rd(h * Math.sin(a * r), 1);
        const w = { B: f(B, 0), d: f(d, 0), a: f(a, 0), z: f(z, 1), h: f(h, 1), x: f(x, 1), y: f(y, 1) };
        return { q: tf('In northern Europe the Earth\'s field is {B} µT and points down at {d}° below the horizontal. A ship sails {a}° away from magnetic north. How large is the part of the field along the ship?', w),
          steps: [tf('Straight down: {B} × sin {d}° = {z} µT. This is the part for the M coil.', w), tf('Level, towards the north: {B} × cos {d}° = {h} µT.', w), tf('Along the ship: {h} × cos {a}° = {x} µT. This is the part for the L coil.', w), tf('Across the ship: {h} × sin {a}° = {y} µT, for the A coil.', w),
            t('When the ship turns, the part straight down stays the same. The other two change, so the current in their coils must follow the course.')], ans: x, dec: 1, unit: 'µT', tol: 0.15 }; },
      // current in a flat round coil
      (R, f) => { const B = R(10, 5, 20, 1), r = R(8, 5, 12, 1), n = R(20, 10, 40, 5), A = rd(2 * r * B / (4 * Math.PI * 0.1), 0), I = rd(A / n, 1);
        const w = { B: f(B, 0), r: f(r, 0), n: f(n, 0), A: f(A, 0), I: f(I, 1), k: f(0.4, 1) };
        return { q: tf('A flat round coil with a radius of {r} m has {n} turns of cable. What current gives a field of {B} µT in its centre?', w),
          steps: [t('Field in the centre of a round coil: B = µ₀ × turns × current ÷ (2 × radius), with µ₀ = 4π × 10⁻⁷ T·m/A.'), tf('Turns × current = 2 × {r} × {B} ÷ ({k} × π) = {A} A. The {k} × π is µ₀ in microtesla.', w), tf('Current = {A} ÷ {n} = {I} A.', w),
            t('A real ship\'s coil is long and narrow, and the steel around it changes the field. So the current is not only worked out but also set on a measuring range.')], ans: I, dec: 1, unit: 'A', tol: 0.15 }; },
      // the field far away
      (R, f) => { const a = R(100, 80, 150, 10), m = R(2, 1.5, 4, 0.5), b = rd(a * m, 0), F = R(800, 200, 2000, 100), c = rd(m * m * m, 2), G = rd(F / c, 0);
        const w = { a: f(a, 0), b: f(b, 0), F: f(F, 0), m: f(m, 1), c: f(c, 2), G: f(G, 0) };
        return { q: tf('At {a} m from a small steel ship her own field is {F} nT. How large is it at {b} m?', w),
          steps: [tf('The distance is {b} ÷ {a} = {m} times as large.', w), t('Far from a magnet the field falls with the third power of the distance.'), tf('{F} ÷ {m}³ = {F} ÷ {c} = {G} nT.', w),
            t('That is why a mine notices a ship only when she passes close by. Nearer than about the length of the ship this simple rule no longer works.')], ans: G, dec: 0, unit: 'nT', tol: 1 }; }
    ]
  };
  return E[id] || [];
}
"""

PRO_EX_COUNT = 5
