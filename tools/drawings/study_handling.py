"""The worked examples under the lessons 'Anchoring', 'Turning a ship' and 'Propulsion and steering' (study plan 3.2), read by study.py.
Checked by tools/tests/handling.test.mjs."""

HND_EX = r"""
function exHandling(id) {
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), rad = Math.PI / 180;
  const E = {
    anchoring: [
      // how many shackles
      (R, f) => { const D = R(25, 15, 60, 1), a = R(9, 5, 14, 1), k = R(6, 4, 8, 1), h = D + a, c = k * h, q = rd(c / 27.5, 2), n = Math.ceil(q);
        const w = { D: f(D, 0), a: f(a, 0), k: f(k, 0), h: f(h, 0), c: f(c, 0), q: f(q, 2), n: f(n, 0), s: f(27.5, 1) };
        return { q: tf('A ship anchors in {D} m of water. Her hawse pipe is {a} m above the water. The master wants chain of {k} times the height from the seabed to the hawse pipe. One shackle of chain is {s} m. How many whole shackles must be paid out?', w),
          steps: [tf('Height from the seabed to the hawse pipe = {D} + {a} = {h} m.', w), tf('Chain = {k} × {h} = {c} m.', w), tf('{c} ÷ {s} = {q}, so {n} shackles: always round up.', w),
            t('With strong wind, a strong current or a poor seabed, more is paid out.')], ans: n, dec: 0, unit: t('shackles'), tol: 0.4 }; },
      // the chain that hangs free of the seabed
      (R, f) => { const h = R(35, 20, 60, 1), F = R(300, 100, 600, 10), g = R(1.9, 0.8, 2.4, 0.1), a = rd(h * h, 0), b = rd(2 * h * F / g, 0), s = rd(Math.sqrt(a + b), 0);
        const w = { h: f(h, 0), F: f(F, 0), g: f(g, 1), a: f(a, 0), b: f(b, 0), s: f(s, 0) };
        return { q: tf('Wind and current pull a ship at anchor back with {F} kN. Her hawse pipe is {h} m above the seabed, and her chain weighs {g} kN per metre in water. What length of chain hangs free of the seabed?', w),
          steps: [t('A hanging chain follows a curve called a catenary. For it: s² = h² + 2 · h · F ÷ w.'), tf('h² = {h}² = {a} m².', w), tf('2 × {h} × {F} ÷ {g} = {b} m².', w), tf('s = √({a} + {b}) = {s} m.', w),
            t('All chain beyond this length lies on the seabed and keeps the pull on the anchor flat. If less is paid out, the chain pulls the anchor upward and it may drag.')], ans: s, dec: 0, unit: 'm' }; },
      // the room she needs to swing
      (R, f) => { const n = R(8, 5, 12, 1), h = R(35, 20, 60, 1), L = R(200, 90, 330, 10), c = rd(n * 27.5, 1), x = rd(Math.sqrt(c * c - h * h), 0), r = x + L;
        const w = { n: f(n, 0), h: f(h, 0), L: f(L, 0), c: f(c, 1), x: f(x, 0), r: f(r, 0), s: f(27.5, 1) };
        return { q: tf('A ship {L} m long lies at anchor with {n} shackles out, each {s} m. Her hawse pipe is {h} m above the seabed. When the wind turns, she swings around her anchor. Find the largest radius her stern can reach, with the chain pulled straight.', w),
          steps: [tf('Chain = {n} × {s} = {c} m.', w), tf('Seen from above, a straight chain covers √({c}² − {h}²) = {x} m.', w), tf('The ship herself comes on top: {x} + {L} = {r} m.', w),
            t('Officers add a margin for safety, and check that no other ship, shallow or cable lies inside the circle.')], ans: r, dec: 0, unit: 'm' }; }
    ],
    turning: [
      // where to put the rudder over
      (R, f) => { const L = R(230, 100, 340, 10), k = R(3.2, 2.6, 4.4, 0.1), a = rd(k * L, 0), d = rd(a / 1852, 2), w = { L: f(L, 0), k: f(k, 1), a: f(a, 0), d: f(d, 2), n: f(1852, 0), i: f(4.5, 1) };
        return { q: tf('A ship {L} m long must turn 90° into a channel. Her trials show an advance of {k} ship lengths. How many nautical miles before the middle line of the channel must the rudder go over? One nautical mile is {n} m.', w),
          steps: [tf('Advance = {k} × {L} = {a} m.', w), tf('{a} ÷ {n} = {d} nautical miles.', w), tf('This point is called the wheel-over point. The IMO standard allows an advance of at most {i} ship lengths with the rudder hard over.', w)], ans: d, dec: 2, unit: t('nautical miles'), tol: 0.006 }; },
      // rate of turn on a planned radius
      (R, f) => { const V = R(12, 6, 20, 1), r = R(0.8, 0.4, 2, 0.1), o = rd(V / r, 2), p = rd(o / 60 * 180 / Math.PI, 1), w = { V: f(V, 0), r: f(r, 1), o: f(o, 2), p: f(p, 1) };
        return { q: tf('A ship sails at {V} knots and must follow a bend with a radius of {r} nautical miles. What rate of turn must she keep, in degrees per minute?', w),
          steps: [tf('Angle per hour = speed ÷ radius = {V} ÷ {r} = {o} radians.', w), tf('Per minute, in degrees: {o} ÷ 60 × 180 ÷ π = {p}° per minute.', w), t('The officer reads this on the rate of turn indicator. If the ship slows down in the bend, the rate must fall with her speed, or she turns too sharply.')], ans: p, dec: 1, unit: t('° per minute') }; },
      // the width she needs in a bend
      (R, f) => { const L = R(200, 90, 340, 10), B = rd(L / R(6.4, 6, 7.5, 0.1), 0), b = R(8, 3, 14, 1), x = rd(L * Math.sin(b * rad), 1), y = rd(B * Math.cos(b * rad), 1), W = rd(x + y, 1);
        const w = { L: f(L, 0), B: f(B, 0), b: f(b, 0), x: f(x, 1), y: f(y, 1), W: f(W, 1) };
        return { q: tf('In a bend a ship slides a little sideways: she points {b}° further into the turn than she moves. This is the drift angle. The ship is {L} m long and {B} m wide. How wide is the strip of water she needs? Take her as a rectangle.', w),
          steps: [tf('Her length adds {L} × sin {b}° = {x} m.', w), tf('Her width adds {B} × cos {b}° = {y} m.', w), tf('Together {x} + {y} = {W} m.', w), t('That is much more than her own width, so channels are dredged wider in the bends.')], ans: W, dec: 1, unit: 'm' }; }
    ],
    propulsion: [
      // slip
      (R, f) => { const P = R(5.6, 3, 9, 0.1), z = 5.6 / P, n = Math.round(R(100, 85, 115, 1) * z), t0 = rd(P * n / 60, 2), k = rd(t0 / 0.5144, 2), s = R(14, 5, 25, 1), V = rd(k * (1 - s / 100), 1), a = rd(100 * (1 - V / k), 1);
        const w = { P: f(P, 1), n: f(n, 0), v: f(t0, 2), k: f(k, 2), V: f(V, 1), a: f(a, 1), c: f(0.5144, 4) };
        return { q: tf('A propeller has a pitch of {P} m: in something solid it would move that far in one turn. It makes {n} turns a minute, and the ship sails at {V} knots. Find the apparent slip in percent. One knot is {c} m/s.', w),
          steps: [tf('Without slip: {P} × {n} ÷ 60 = {v} m/s.', w), tf('In knots: {v} ÷ {c} = {k}.', w), tf('Slip = (1 − {V} ÷ {k}) × 100 = {a}%.', w), t('Water gives way, so some slip is normal: without it there would be no thrust. If the slip grows on the same route, the hull may be fouled, or wind and current are against her.')], ans: a, dec: 1, unit: '%', tol: 0.3 }; },
      // torque in the shaft
      (R, f) => { const P = R(10000, 3000, 60000, 500), n = R(100, 65, 140, 1), o = rd(2 * Math.PI * n / 60, 2), q = rd(P / o, 0), w = { P: f(P, 0), n: f(n, 0), o: f(o, 2), q: f(q, 0) };
        return { q: tf('An engine gives {P} kW to the shaft at {n} turns a minute. Find the torque in the shaft in kN·m.', w),
          steps: [tf('Turning speed: ω = 2π × {n} ÷ 60 = {o} radians per second.', w), tf('Power is torque times turning speed, so Q = {P} ÷ {o} = {q} kN·m.', w), t('The slower the shaft turns, the larger the torque for the same power. That is why the shafts of big ships are so thick.')], ans: q, dec: 0, unit: 'kN·m' }; },
      // thrust and the best possible efficiency
      (R, f) => { const v = R(7.2, 5, 11, 0.1), D = R(6.5, 4, 9.5, 0.1), u = R(0.2, 0.14, 0.24, 0.01), q = R(0.3, 0.2, 0.38, 0.01), Va = rd(v * (1 - q), 2), A = rd(Math.PI * D * D / 4, 2), r = Math.round(0.5 * 1.025 * Va * Va * A * R(1.5, 0.8, 2.4, 0.1) / 10) * 10, T = rd(r / (1 - u), 0), C = rd(T / (0.5 * 1.025 * Va * Va * A), 2), e = rd(2 / (1 + Math.sqrt(1 + C)), 3);
        const w = { v: f(v, 1), D: f(D, 1), u: f(u, 2), q: f(q, 2), r: f(r, 0), T: f(T, 0), V: f(Va, 2), A: f(A, 2), C: f(C, 2), e: f(e, 3), d: f(1.025, 3) };
        return { q: tf('A ship moves at {v} m/s with a resistance of {r} kN. Her propeller is {D} m wide, the thrust deduction t is {u} and the wake fraction w is {q}. Find the ideal efficiency of the propeller (ρ = {d} t/m³).', w),
          steps: [tf('The propeller sucks water away from the stern, so it must push harder than the resistance: T = {r} ÷ (1 − {u}) = {T} kN.', w), tf('The hull drags water along, so the propeller meets it more slowly: {v} × (1 − {q}) = {V} m/s.', w), tf('Area of the circle: π × {D}² ÷ 4 = {A} m².', w),
            tf('Thrust loading: C = {T} ÷ (½ × {d} × {V}² × {A}) = {C}.', w), tf('Ideal efficiency = 2 ÷ (1 + √(1 + {C})) = {e}.', w), t('No propeller can do better than this. A real one loses more, to friction and to the turning of the water. A larger propeller has a lower loading, and so a higher limit.')], ans: e, dec: 3, unit: '', tol: 0.006 }; }
    ]
  };
  return E[id] || [];
}
"""

HND_EX_COUNT = 9
