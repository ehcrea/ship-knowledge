"""The worked example under the lesson 'Damage stability', read by study.py. Checked by tools/tests/damage.test.mjs."""

DMG_EX = r"""
function exDamage(id) {
  if (id !== 'damage') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // lost buoyancy: a midship space of a box-shaped ship is flooded; the new GM
    (R, f) => { const L = R(100, 80, 160, 10), B = R(20, 14, 28, 1), T = R(6, 4, 8, 0.5), l = R(20, 10, 20, 1), m = [0.85, 0.7, 0.95][R(0, 0, 2, 1)];
      const e = rd(L - m * l, 2), T1 = rd(L * T / e, 2), V = L * B * T, KB = rd(T1 / 2, 2), I = rd(e * B * B * B / 12, 0), BM = rd(I / V, 2), KM = rd(KB + BM, 2);
      const KG = rd(KM - R(1.71, 0.6, 2, 0.1), 1), GM = rd(KM - KG, 2);
      const w = { L: f(L, 0), B: f(B, 0), T: f(T, 1), l: f(l, 0), m: f(m, 2), e: f(e, 2), T1: f(T1, 2), V: f(V, 0), KB: f(KB, 2), I: f(I, 0), BM: f(BM, 2), KM: f(KM, 2), KG: f(KG, 1), GM: f(GM, 2) };
      return { q: tf('A box-shaped ship is {L} m long and {B} m wide and floats at a draught of {T} m, with KG {KG} m. A space {l} m long, over her full breadth and depth, is flooded amidships. Its permeability is {m}, also at the water surface. Find her new GM with the lost buoyancy method.', w),
        steps: [tf('Length of hull that still carries her: L − μ · l = {L} − {m} × {l} = {e} m.', w),
          tf('Her weight has not changed, so the volume is the same: {L} × {B} × {T} = {V} m³. New draught: {L} × {T} ÷ {e} = {T1} m.', w),
          tf('KB = {T1} ÷ 2 = {KB} m.', w),
          tf('The waterplane has lost the flooded part: I = {e} × {B}³ ÷ 12 = {I} m⁴. BM = {I} ÷ {V} = {BM} m.', w),
          tf('KM = {KB} + {BM} = {KM} m. G has not moved, so GM = {KM} − {KG} = {GM} m.', w),
          t('B rises because she floats deeper, but BM falls because the waterplane is smaller. The two work against each other.')], ans: GM, dec: 2, unit: 'm', tol: 0.03 }; }
  ];
}
"""

DMG_EX_COUNT = 1
