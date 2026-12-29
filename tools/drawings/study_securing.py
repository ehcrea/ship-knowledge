"""The worked examples on securing cargo (lesson 'Keeping the cargo in place'), read by study.py. Checked by tools/tests/securing.test.mjs."""

SEC_EX = r"""
function exSecuring(id) {
  if (id !== 'securing') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), r = Math.PI / 180, g = 9.81, u = 0.3;
  return [
    // sliding on a leaning deck
    (R, f) => { const m = R(25, 5, 60, 1), a = R(30, 22, 40, 1), W = rd(m * g, 0), D = rd(W * Math.sin(a * r), 0), G = rd(u * W * Math.cos(a * r), 0), x = D - G;
      const w = { m: f(m, 0), a: f(a, 0), g: f(g, 2), u: f(u, 1), W: f(W, 0), D: f(D, 0), G: f(G, 0), x: f(x, 0) };
      return { q: tf('A crate of {m} t stands on wood on a steel deck, with friction {u}. The ship leans over to {a}°. How many kN must the lashings hold, along the deck, to stop it from sliding?', w),
        steps: [tf('Weight: {m} × {g} = {W} kN.', w), tf('Pull along the deck: {W} × sin {a}° = {D} kN.', w), tf('Friction holds {u} × {W} × cos {a}° = {G} kN.', w), tf('Left for the lashings: {D} − {G} = {x} kN.', w), t('This is a ship that leans and stays still. A rolling ship adds more.')], ans: x, dec: 0, unit: 'kN', tol: 0.01 * x + 1 }; },
    // rule of thumb
    (R, f) => { const m = R(45, 12, 90, 1), B = R(200, 160, 240, 20), L = B / 2, W = rd(m * g, 1), q = rd(W / L, 2), x = Math.ceil(W / L - 1e-9);
      const w = { m: f(m, 0), g: f(g, 2), B: f(B, 0), L: f(L, 0), W: f(W, 1), q: f(q, 2), x: f(x, 0) };
      return { q: tf('A machine of {m} t is tied down with chains that break at {B} kN. The maximum securing load of a chain is half of that. How many chains does the rule of thumb ask for on each side?', w),
        steps: [tf('One chain may carry {B} ÷ 2 = {L} kN.', w), tf('Weight: {m} × {g} = {W} kN. Each side must be able to carry all of it.', w), tf('{W} ÷ {L} = {q}, so {x} chains on each side.', w), t('Always round up. Chains steeper than 60° do not count.')], ans: x, dec: 0, unit: t('chains'), tol: 0 }; },
    // full balance against sliding
    (R, f) => { const m = R(60, 30, 120, 5), a = R(6.7, 5, 7.4, 0.1), M = R(100, 80, 150, 10), al = R(45, 30, 60, 5), F = rd(m * a, 0), G = rd(u * m * g, 0), S = F - G, C = rd(M / 1.5, 1), k = rd(u * Math.sin(al * r) + Math.cos(al * r), 2), h = rd(C * k, 1), q = rd(S / h, 2), x = Math.ceil(S / h - 1e-9);
      const w = { m: f(m, 0), a: f(a, 1), M: f(M, 0), al: f(al, 0), u: f(u, 1), g: f(g, 2), F: f(F, 0), G: f(G, 0), S: f(S, 0), C: f(C, 1), k: f(k, 2), h: f(h, 1), q: f(q, 2), x: f(x, 0) };
      return { q: tf('A load of {m} t stands on wood (friction {u}). At sea it is pushed sideways with {a} m/s². Each lashing has a maximum securing load of {M} kN and makes an angle of {al}° with the deck. Count with a safety factor of 1.5. How many lashings are needed on each side against sliding? Leave out wind and water.', w),
        steps: [tf('Push sideways: {m} × {a} = {F} kN.', w), tf('Friction holds {u} × {m} × {g} = {G} kN, so {S} kN is left.', w), tf('One lashing counts for {M} ÷ 1.5 = {C} kN.', w), tf('At {al}° it works with the factor {u} × sin {al}° + cos {al}° = {k}: {C} × {k} = {h} kN.', w), tf('{S} ÷ {h} = {q}, so {x} on each side.', w), t('The load may also tip over. That needs a check of its own.')], ans: x, dec: 0, unit: t('lashings'), tol: 0 }; },
    // tipping
    (R, f) => { const b = R(2.4, 1.6, 3.2, 0.1), h = R(2.2, 1.5, 3, 0.1), e = rd(b / 2, 2), x = rd(g * e / h, 1);
      const w = { b: f(b, 1), h: f(h, 1), e: f(e, 2), g: f(g, 2), x: f(x, 1) };
      return { q: tf('A tall crate is {b} m wide, and its centre of gravity is in the middle, {h} m above the deck. It cannot slide. At what sideways acceleration does it start to tip over, if nothing ties it down?', w),
        steps: [tf('Its weight holds it down with a lever of half its width: {b} ÷ 2 = {e} m.', w), tf('The push works with a lever of {h} m. It tips when a × {h} = {g} × {e}.', w), tf('a = {g} × {e} ÷ {h} = {x} m/s².', w), t('For a ship of 100 m, the IMO method counts on 5 to 7.4 m/s², depending on the place on board.')], ans: x, dec: 1, unit: 'm/s²', tol: 0.06 }; },
    // stiff and tender
    (R, f) => { const A = R(16, 8, 25, 1), T = R(15, 12, 30, 1), h = R(40, 10, 45, 1), G = rd(g * Math.sin(A * r), 2), p = rd(A * r, 3), o = rd(2 * Math.PI / T, 3), s = rd(o * o * p * h, 2), x = rd(G + s, 1);
      const w = { A: f(A, 0), T: f(T, 0), h: f(h, 0), g: f(g, 2), G: f(G, 2), p: f(p, 3), o: f(o, 3), s: f(s, 2), x: f(x, 1) };
      return { q: tf('A ship rolls {A}° to each side, there and back in {T} seconds. A container stands {h} m above the point she rolls around. What is the greatest sideways acceleration along its floor?', w),
        steps: [tf('At the end of the roll, gravity pulls along the floor with {g} × sin {A}° = {G} m/s².', w), tf('Swing: 2π ÷ {T} = {o} per second, and {A}° = {p} rad.', w), tf('The swing adds {o}² × {p} × {h} = {s} m/s².', w), tf('Together: {G} + {s} = {x} m/s².', w), t('Half the roll period makes the second part four times as large. The ship also goes up and down, which adds more.')], ans: x, dec: 1, unit: 'm/s²', tol: 0.1 }; }
  ];
}
"""

SEC_EX_COUNT = 5
