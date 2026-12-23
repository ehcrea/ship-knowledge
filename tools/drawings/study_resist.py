"""The speed and power lab under the lesson 'Resistance and power', read by study.py: the resistance of three ships by the
method of Holtrop and Mennen (1982), power, fuel and five worked examples. The numbers are checked by tools/tests/resist.test.mjs.
"""

RSL_CODE = r"""
// ---------------- the speed and power lab: the resistance of three ships by the method of Holtrop and Mennen (1982), and the power and fuel it takes
const RS = { RHO: 1.025, G: 9.81, NU: 1.1883e-6, KN: 0.514444, SFOC: 170, CO2: 3.114, SHAFT: 0.98,
  // length on the waterline, breadth, draught [m], block, midship and waterplane coefficients, centre of buoyancy [% L forward of midships], bulb area [m²] and its height,
  // immersed transom [m²], stern shape, rudder area [m²], front above water [m²], propulsive efficiency, speeds [knots]: lowest, highest, usual
  SHIPS: { bulk: { L: 180, B: 32, T: 11, CB: 0.82, CM: 0.995, CW: 0.9, lcb: 2.5, bulb: 25, hb: 5, tr: 5, cs: 0, app: 60, air: 700, eta: 0.72, v0: 8, v1: 17, v: 14 },
    box: { L: 300, B: 43, T: 13.5, CB: 0.65, CM: 0.98, CW: 0.79, lcb: -1.5, bulb: 35, hb: 6, tr: 10, cs: 0, app: 110, air: 1600, eta: 0.74, v0: 12, v1: 26, v: 21 },
    coaster: { L: 85, B: 13.5, T: 5.5, CB: 0.74, CM: 0.985, CW: 0.85, lcb: 0, bulb: 5, hb: 2.4, tr: 1, cs: 0, app: 20, air: 170, eta: 0.64, v0: 6, v1: 14.5, v: 11 } } };
// resistance [kN] at v [m/s]; foul: extra friction from a fouled hull, 0.2 = 20%
function resAt(s, v, foul) {
  const { L, B, T, CB, CM, CW, lcb } = s, V = CB * L * B * T, CP = CB / CM, q = 0.5 * RS.RHO * v * v, Fn = v / Math.sqrt(RS.G * L), Re = v * L / RS.NU;
  const CF = 0.075 / Math.pow(Math.log10(Re) - 2, 2), S = L * (2 * T + B) * Math.sqrt(CM) * (0.453 + 0.4425 * CB - 0.2862 * CM - 0.003467 * B / T + 0.3696 * CW) + 2.38 * s.bulb / CB;
  const LR = L * (1 - CP + 0.06 * CP * lcb / (4 * CP - 1)), c12 = T / L > 0.05 ? Math.pow(T / L, 0.2228446) : 48.2 * Math.pow(T / L - 0.02, 2.078) + 0.479948;
  const k1 = (1 + 0.003 * s.cs) * (0.93 + c12 * Math.pow(B / LR, 0.92497) * Math.pow(0.95 - CP, -0.521448) * Math.pow(1 - CP + 0.0225 * lcb, 0.6906));
  const RF = q * S * CF, RApp = q * s.app * 1.5 * CF;
  const c7 = B / L < 0.11 ? 0.229577 * Math.pow(B / L, 1 / 3) : B / L < 0.25 ? B / L : 0.5 - 0.0625 * L / B;
  const iE = 1 + 89 * Math.exp(-Math.pow(L / B, 0.80856) * Math.pow(1 - CW, 0.30484) * Math.pow(1 - CP - 0.0225 * lcb, 0.6367) * Math.pow(LR / B, 0.34574) * Math.pow(100 * V / (L * L * L), 0.16302));
  const c1 = 2223105 * Math.pow(c7, 3.78613) * Math.pow(T / B, 1.07961) * Math.pow(90 - iE, -1.37565), c3 = 0.56 * Math.pow(s.bulb, 1.5) / (B * T * (0.31 * Math.sqrt(s.bulb) + T - s.hb));
  const c2 = Math.exp(-1.89 * Math.sqrt(c3)), c5 = 1 - 0.8 * s.tr / (B * T * CM), slim = L * L * L / V, c15 = slim < 512 ? -1.69385 : slim > 1727 ? 0 : -1.69385 + (L / Math.cbrt(V) - 8) / 2.36;
  const c16 = CP < 0.8 ? 8.07981 * CP - 13.8673 * CP * CP + 6.984388 * CP * CP * CP : 1.73014 - 0.7067 * CP, la = L / B < 12 ? 1.446 * CP - 0.03 * L / B : 1.446 * CP - 0.36;
  const m1 = 0.0140407 * L / T - 1.75254 * Math.cbrt(V) / L - 4.79323 * B / L - c16, m2 = c15 * CP * CP * Math.exp(-0.1 / (Fn * Fn));
  const RW = c1 * c2 * c5 * V * RS.RHO * RS.G * Math.exp(m1 * Math.pow(Fn, -0.9) + m2 * Math.cos(la / (Fn * Fn)));
  const c4 = Math.min(T / L, 0.04), CA = 0.006 * Math.pow(L + 100, -0.16) - 0.00205 + 0.003 * Math.sqrt(L / 7.5) * Math.pow(CB, 4) * c2 * (0.04 - c4), RA = q * S * CA, air = 0.5 * 0.001226 * 0.8 * s.air * v * v;
  const f = RF * (1 + (foul || 0)) + RApp, form = RF * (k1 - 1);
  return { V, S, Fn, Re, CF, k1, RF, RApp, RW, RA, air, c1, c2, c3, c5, iE, LR, m1, m2, la, f, form, w: RW, o: RA + air, R: f + form + RW + RA + air };
}
// power [kW]: to tow the hull, and at the engine; fuel [t a day]
function resPower(s, v, foul) { const r = resAt(s, v, foul), PE = r.R * v, PB = PE / (s.eta * RS.SHAFT); return { r, PE, PB, day: PB * RS.SFOC * 24 / 1e6 }; }
function speedLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'resist') return { on: false };
  const st = s.rsl, S = RS.SHIPS[st.ship], kn = st.v[st.ship], f = st.foul / 100, loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => (+x.toFixed(d)).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d }), f1 = (x) => x.toFixed(1);
  const set = (g) => comp.setState((p) => ({ rsl: Object.assign({}, p.rsl, g(p.rsl)) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const at = (k, foul) => { const p = resPower(S, k * RS.KN, foul), h = st.nm / k; return { p, h, fuel: p.day * h / 24 }; };
  const A = at(kn, f), B = at(kn * 0.9, f), C = at(kn, 0), r = A.p.r, mw = (x) => (x >= 10000 ? nf(x / 1000, 1) : nf(x / 1000, 2)) + ' MW';
  // the ship and the wave she makes, 480 px long at x 110; the length of the wave is to scale, its height is not
  const lam = 2 * Math.PI * Math.pow(kn * RS.KN, 2) / RS.G, amp = Math.min(15, 1 + 260 * r.Fn * r.Fn), wy = (x) => { const q = 590 - x; return q < 0 ? 92 - amp * Math.exp(-Math.pow(q / 14, 2)) : 92 - amp * Math.cos(2 * Math.PI * q / (lam / S.L * 480)) * (1 - 0.35 * Math.min(1.3, q / 480)); };
  const wpt = []; for (let x = 0; x <= 640; x += 4) wpt.push(x + ',' + f1(wy(x)));
  const lx = Math.max(6, 590 - lam / S.L * 480), prof = { line: wpt.join(' '), sea: wpt.join(' ') + ' 640,150 0,150', x0: f1(lx), arrow: 'M' + f1(lx) + ' 134 L590 134 M' + f1(lx) + ' 128 L' + f1(lx) + ' 140 M590 128 L590 140', l: tf('Wave length {l} m', { l: nf(lam, 0) }),
    label: tf('The ship from the side with the waves she makes, {l} m long; the ship is {s} m long', { l: nf(lam, 0), s: nf(S.L, 0) }) };
  // resistance against speed, stacked, and power against speed
  const ks = Array.from({ length: 41 }, (_, i) => S.v0 + (S.v1 - S.v0) * i / 40), P = ks.map((k) => resPower(S, k * RS.KN, f)), X = (k) => 52 + (k - S.v0) / (S.v1 - S.v0) * 412;
  const nice = (m) => { const e = Math.pow(10, Math.floor(Math.log10(m))), q = m / e; return (q <= 1.5 ? 0.25 : q <= 3 ? 0.5 : q <= 6 ? 1 : 2) * e; };
  const axis = (m) => { const d = nice(m), n = Math.ceil(m / d), top = d * n, Y = (y) => 270 - y / top * 240; return { Y, t: Array.from({ length: n + 1 }, (_, i) => ({ y: f1(Y(i * d)), ty: f1(Y(i * d) + 5), l: nf(i * d, d < 0.1 ? 2 : d < 1 ? 1 : 0) })) }; };
  const xt = []; for (let k = Math.ceil(S.v0 / 2) * 2; k <= S.v1; k += 2) xt.push({ x: f1(X(k)), l: k });
  const parts = [['f', t('Friction'), '#2F5E7A'], ['form', t('Shape of the hull'), '#6FA3BC'], ['o', t('Roughness and air'), '#B9B09C'], ['w', t('Waves'), '#C2571A']], ar = axis(P[40].r.R), base = ks.map(() => 0);
  const areas = parts.map(([k, name, c]) => { const lo = base.slice(); P.forEach((p, i) => { base[i] += p.r[k]; }); return { c, name, share: nf(r[k] / r.R * 100, 0) + '%', style: 'display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px;background:' + c,
    p: ks.map((q, i) => f1(X(q)) + ',' + f1(ar.Y(base[i]))).concat(ks.map((q, i) => f1(X(q)) + ',' + f1(ar.Y(lo[i]))).reverse()).join(' ') }; });
  const ap = axis(P[40].PB / 1000), cube = ks.map((k) => A.p.PB / 1000 * Math.pow(k / kn, 3));
  const slowIn = kn * 0.9 >= S.v0, ch = { areas, rt: ar.t, pt: ap.t, xt, x: f1(X(kn)), line: ks.map((k, i) => f1(X(k)) + ',' + f1(ap.Y(P[i].PB / 1000))).join(' '), cube: ks.map((k, i) => f1(X(k)) + ',' + f1(ap.Y(cube[i]))).join(' '),
    y: f1(ap.Y(A.p.PB / 1000)), slow: slowIn, xs: f1(X(kn * 0.9)), ys: f1(ap.Y(B.p.PB / 1000)), rh: t('Resistance (kN)'), ph: t('Power of the engine (MW)'), ax: t('Speed (knots)'), cubeL: t('exactly the cube of the speed'),
    rl: t('Resistance against speed, stacked: friction, shape of the hull, roughness and air, waves'), pl: t('Power of the engine against speed') };
  const pct = (a, b) => { const x = (b / a - 1) * 100; return (x > 0 ? '+' : '−') + nf(Math.abs(x), 0) + '%'; }, dh = (h) => tf('{d} days', { d: nf(h / 24, 1) });
  const rows = [[t('Speed'), nf(kn, 1) + ' ' + t('knots'), nf(kn * 0.9, 1) + ' ' + t('knots'), '−10%'], [t('Resistance'), nf(r.R, 0) + ' kN', nf(B.p.r.R, 0) + ' kN', pct(r.R, B.p.r.R)], [t('Power of the engine'), mw(A.p.PB), mw(B.p.PB), pct(A.p.PB, B.p.PB)],
    [t('Fuel a day'), nf(A.p.day, 1) + ' t', nf(B.p.day, 1) + ' t', pct(A.p.day, B.p.day)], [t('Time for the voyage'), dh(A.h), dh(B.h), pct(A.h, B.h)], [t('Fuel for the voyage'), nf(A.fuel, 0) + ' t', nf(B.fuel, 0) + ' t', pct(A.fuel, B.fuel)],
    [t('CO₂ for the voyage'), nf(A.fuel * RS.CO2, 0) + ' t', nf(B.fuel * RS.CO2, 0) + ' t', pct(A.fuel, B.fuel)]].map(([k, a, b, c]) => ({ k, a, b, c }));
  const w = { a: nf(0.075, 3), v: nf(kn * RS.KN, 2), Re: nf(r.Re / 1e9, 2), CF: nf(r.CF * 1000, 3), S: nf(r.S, 0), RF: nf(r.f, 0), Fn: nf(r.Fn, 3), R: nf(r.R, 0), PE: mw(A.p.PE), e: nf(S.eta, 2), sh: nf(RS.SHAFT, 2), PB: mw(A.p.PB), fr: nf(r.RF, 0) };
  const der = [tf('Reynolds number: Re = v · L / ν = {Re} × 10⁹. Friction line of the ITTC: C_F = {a} / (log₁₀ Re − 2)² = {CF} × 10⁻³.', w), tf('Friction of the clean hull: ½ · ρ · v² · S · C_F = {fr} kN, with a wetted surface S of {S} m² and v = {v} m/s.', w),
    tf('Froude number: Fn = v / √(g · L) = {Fn}. It decides how large the waves are.', w), tf('Add the other parts: R = {R} kN. Power to move the hull: P_E = R · v = {PE}.', w), tf('Power of the engine: P_B = P_E / (η_D · η_S) = {PE} / ({e} × {sh}) = {PB}.', w)];
  const notes = [], ws = r.w / r.R;
  if (ws < 0.05) notes.push(t('She hardly makes waves at this speed. Almost all the power goes into friction, so a clean hull matters most.'));
  else if (ws > 0.25) notes.push(tf('Waves now take {p}% of the resistance and grow fast: every extra knot is very expensive.', { p: nf(ws * 100, 0) }));
  if (kn > S.v + 0.01) notes.push(tf('Ships of this kind usually sail at about {v} knots.', { v: nf(S.v, 0) }));
  if (f > 0) notes.push(tf('The fouled hull costs {t} t of fuel a day more than a clean one at this speed.', { t: nf(A.p.day - C.p.day, 1) }));
  return { on: true, h: t('Try it: choose a speed'), intro: t('Choose a ship and move the speed. The lab works out what holds her back, how much power her engine must give, and how much fuel she burns on the voyage. Then compare with sailing 10% slower.'),
    shipL: t('Ship'), ships: [['bulk', t('Bulk carrier, 180 m')], ['box', t('Container ship, 300 m')], ['coaster', t('Coaster, 85 m')]].map(([k, label]) => ({ label, on: st.ship === k ? 'true' : 'false', style: btn(st.ship === k), pick: () => set(() => ({ ship: k })) })),
    v: { label: t('Speed'), min: S.v0, max: S.v1, value: kn, show: nf(kn, 1) + ' ' + t('knots'), on: (e) => { const x = +e.target.value; set((p) => ({ v: Object.assign({}, p.v, { [p.ship]: x }) })); } },
    foul: { label: t('Extra friction from a fouled hull'), value: st.foul, show: nf(st.foul, 0) + '%', on: (e) => { const x = +e.target.value; set(() => ({ foul: x })); } },
    nm: { label: t('Length of the voyage'), value: st.nm, show: tf('{n} nautical miles', { n: nf(st.nm, 0) }), on: (e) => { const x = +e.target.value; set(() => ({ nm: x })); } },
    prof, ch, rows, tableL: t('This speed, and 10% slower'), h1: t('Value'), h2: t('This speed'), h3: t('10% slower'), h4: t('Change'),
    derH: t('How the numbers are worked out'), der: der.map((x) => ({ x })), notes: notes.map((x) => ({ x })),
    model: t('The resistance follows the method of Holtrop and Mennen (1982), which naval architects use for a first estimate. The three ships are typical sizes, not real ships. Calm, deep sea water, no wind and no current; at sea an engine needs a margin of about 15% more. The lab takes 170 g of fuel per kWh and a fixed propeller efficiency, and counts only the main engine.') };
}
"""

RSL_EX = r"""
function exResist(id) {
  if (id !== 'resist') return [];
  const rd = (x, d) => +(+x).toFixed(d);
  return [
    // Froude number
    (R, f) => { const L = R(180, 80, 340, 10), k = R(14, 10, 24, 0.5), v = rd(k * 0.5144, 2), q = rd(Math.sqrt(9.81 * L), 2), F = rd(v / q, 3), w = { L: f(L, 0), k: f(k, 1), v: f(v, 2), q: f(q, 2), F: f(F, 3), c: f(0.5144, 4), g: f(9.81, 2) };
      return { q: tf('A ship has a waterline {L} m long and sails at {k} knots. Find her Froude number. One knot is {c} m/s.', w),
        steps: [tf('Speed: {k} × {c} = {v} m/s.', w), tf('√(g × L) = √({g} × {L}) = {q} m/s.', w), tf('Fn = {v} ÷ {q} = {F}.', w)], ans: F, dec: 3, unit: '' }; },
    // friction with the ITTC-57 line
    (R, f) => { const S = R(8900, 2000, 15000, 100), v = R(7.2, 5, 11, 0.1), e = R(1.1, 0.5, 2.4, 0.1), lg = rd(Math.log10(e * 1e9), 3), C = rd(75 / Math.pow(lg - 2, 2), 3), F = rd(0.5 * 1.025 * v * v * S * C / 1000, 0);
      const w = { S: f(S, 0), v: f(v, 1), e: f(e, 1), lg: f(lg, 3), C: f(C, 3), F: f(F, 0), a: f(0.075, 3), r: f(1.025, 3) };
      return { q: tf('A hull has a wetted surface of {S} m² and moves at {v} m/s in sea water ({r} t/m³). The Reynolds number is {e} × 10⁹. Use the ITTC-57 line to find the friction in kN.', w),
        steps: [tf('log₁₀ Re = {lg}.', w), tf('C_F = {a} ÷ ({lg} − 2)² = {C} × 10⁻³.', w), tf('R_F = ½ × {r} × {v}² × {S} × {C} × 10⁻³ = {F} kN.', w)], ans: F, dec: 0, unit: 'kN' }; },
    // from resistance to the power of the engine
    (R, f) => { const T = R(650, 200, 2500, 10), k = R(14, 10, 22, 0.5), h = R(0.72, 0.6, 0.78, 0.01), v = rd(k * 0.5144, 2), E = rd(T * v, 0), B = rd(E / (h * 0.98), 0), w = { T: f(T, 0), k: f(k, 1), h: f(h, 2), v: f(v, 2), E: f(E, 0), B: f(B, 0), s: f(0.98, 2), c: f(0.5144, 4) };
      return { q: tf('At {k} knots the resistance of a ship is {T} kN. The propulsive efficiency is {h} and the shaft efficiency {s}. Find the power of the engine in kW. One knot is {c} m/s.', w),
        steps: [tf('Speed: {k} × {c} = {v} m/s.', w), tf('Effective power: P_E = {T} × {v} = {E} kW.', w), tf('Power of the engine: {E} ÷ ({h} × {s}) = {B} kW.', w)], ans: B, dec: 0, unit: 'kW' }; },
    // slow steaming: daily fuel with the cube, voyage fuel with the square
    (R, f) => { const a = R(20, 16, 24, 1), b = a - R(4, 2, 5, 1), F = R(100, 40, 180, 5), n = R(4800, 2400, 9600, 240), D = rd(F * Math.pow(b / a, 3), 1), t1 = rd(n / b / 24, 2), T = rd(D * t1, 0);
      const w = { a: f(a, 0), b: f(b, 0), F: f(F, 0), n: f(n, 0), D: f(D, 1), t: f(t1, 2), T: f(T, 0) };
      return { q: tf('A ship burns {F} t of fuel a day at {a} knots. She sails {n} nautical miles at {b} knots instead. Take the fuel a day as growing with the cube of the speed. How much fuel does she burn on the voyage?', w),
        steps: [tf('Fuel a day at {b} knots: {F} × ({b} ÷ {a})³ = {D} t.', w), tf('Time: {n} ÷ {b} ÷ 24 = {t} days.', w), tf('Fuel for the voyage: {D} × {t} = {T} t.', w)], ans: T, dec: 0, unit: 't' }; },
    // the speed at which the wave is as long as the ship
    (R, f) => { const L = R(120, 20, 300, 10), v = rd(Math.sqrt(9.81 * L / (2 * Math.PI)), 2), k = rd(v / 0.5144, 1), w = { L: f(L, 0), v: f(v, 2), k: f(k, 1), c: f(0.5144, 4), g: f(9.81, 2) };
      return { q: tf('A wave that runs along with a ship at speed v has a length λ = 2π · v² / g. At what speed in knots is the wave as long as a ship of {L} m? One knot is {c} m/s.', w),
        steps: [tf('Put λ = L: v = √(g · L / 2π) = √({g} × {L} ÷ 2π) = {v} m/s.', w), tf('In knots: {v} ÷ {c} = {k}.', w), t('Cargo ships stay well below this speed. Only fast ships with slender or planing hulls go beyond it.')], ans: k, dec: 1, unit: t('knots') }; }
  ];
}
"""

RSL_EX_COUNT = 5

RSL_TPL = """<!--SRC:rsl--><sc-if value="{{rsl.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{rsl.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{rsl.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{rsl.intro}}</p>
</div>
@PREP@<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center" role="group" aria-label="{{rsl.shipL}}">
<sc-for list="{{rsl.ships}}" as="sh" hint-placeholder-count="3">
<button onClick="{{sh.pick}}" aria-pressed="{{sh.on}}" style="{{sh.style}}">{{sh.label}}</button>
</sc-for>
</div>
<div style="display: flex"><label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; flex: 1 1 260px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{rsl.v.label}}</span><strong style="white-space: nowrap">{{rsl.v.show}}</strong></span>
<input type="range" min="{{rsl.v.min}}" max="{{rsl.v.max}}" step="0.5" value="{{rsl.v.value}}" onChange="{{rsl.v.on}}" style="width: 100%; height: 28px; accent-color: #B8441A">
</label></div>
<svg viewBox="0 0 640 150" role="img" aria-label="{{rsl.prof.label}}" style="display: block; width: 100%; height: auto; background: #EEF3F5; border-radius: 10px; max-width: 860px">
<polygon points="{{rsl.prof.sea}}" fill="#C8DBE4"></polygon>
<path d="M106 70 L598 70 L591 87 Q600 101 587 118 L155 118 Q136 116 129 101 L108 88 Z" fill="#2F5E7A"></path><path d="M108 89 L591 89 Q600 101 587 118 L155 118 Q136 116 129 101 Z" fill="#9A3A1E"></path>
<path d="M106 70 L598 70 L591 87 Q600 101 587 118 L155 118 Q136 116 129 101 L108 88 Z" fill="none" stroke="#0B2233" stroke-width="1.6"></path>
<path d="M130 70 L130 30 L172 30 L172 70 M136 30 L136 18 L147 18 L147 30" fill="#FFFDF8" stroke="#0B2233" stroke-width="1.4"></path><path d="M196 70 V62 H560 V70" fill="#5B7380" stroke="#0B2233" stroke-width="1.2"></path>
<polygon points="{{rsl.prof.sea}}" fill="#C8DBE4" fill-opacity=".5"></polygon><polyline points="{{rsl.prof.line}}" fill="none" stroke="#1F6FB2" stroke-width="2"></polyline>
<path d="{{rsl.prof.arrow}}" fill="none" stroke="#0B2233" stroke-width="1.6"></path></svg>
<p style="margin: -10px 0 0; font-size: 14px; font-weight: 600; color: #0B2233">{{rsl.prof.l}}</p>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 8px">
<svg viewBox="0 0 484 316" role="img" aria-label="{{rsl.ch.rl}}" style="display: block; width: 100%; height: auto">
<rect x="52" y="30" width="412" height="240" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<sc-for list="{{rsl.ch.rt}}" as="tk" hint-placeholder-count="5">
<path d="M52 {{tk.y}} L464 {{tk.y}}" stroke="#ECE6D8"></path><text x="46" y="{{tk.ty}}" text-anchor="end" font-size="14" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<sc-for list="{{rsl.ch.xt}}" as="tk" hint-placeholder-count="5">
<text x="{{tk.x}}" y="288" text-anchor="middle" font-size="14" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<text x="52" y="20" font-size="15" font-weight="700" fill="#0B2233">{{rsl.ch.rh}}</text><text x="258" y="310" text-anchor="middle" font-size="14" font-weight="700" fill="#0B2233">{{rsl.ch.ax}}</text>
<sc-for list="{{rsl.ch.areas}}" as="ar" hint-placeholder-count="4">
<polygon points="{{ar.p}}" fill="{{ar.c}}"></polygon>
</sc-for>
<path d="M{{rsl.ch.x}} 30 L{{rsl.ch.x}} 270" stroke="#0B2233" stroke-width="1.8" stroke-dasharray="6 4"></path>
</svg>
<div style="display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: 14px; color: #33444F">
<sc-for list="{{rsl.ch.areas}}" as="ar" hint-placeholder-count="4">
<span><span style="{{ar.style}}"></span>{{ar.name}} <strong>{{ar.share}}</strong></span>
</sc-for>
</div>
</div>
<div style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 8px">
<svg viewBox="0 0 484 316" role="img" aria-label="{{rsl.ch.pl}}" style="display: block; width: 100%; height: auto">
<rect x="52" y="30" width="412" height="240" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<sc-for list="{{rsl.ch.pt}}" as="tk" hint-placeholder-count="5">
<path d="M52 {{tk.y}} L464 {{tk.y}}" stroke="#ECE6D8"></path><text x="46" y="{{tk.ty}}" text-anchor="end" font-size="14" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<sc-for list="{{rsl.ch.xt}}" as="tk" hint-placeholder-count="5">
<text x="{{tk.x}}" y="288" text-anchor="middle" font-size="14" fill="#4A5A66">{{tk.l}}</text>
</sc-for>
<text x="52" y="20" font-size="15" font-weight="700" fill="#0B2233">{{rsl.ch.ph}}</text><text x="258" y="310" text-anchor="middle" font-size="14" font-weight="700" fill="#0B2233">{{rsl.ch.ax}}</text>
<svg x="52" y="30" width="412" height="240" viewBox="52 30 412 240"><polyline points="{{rsl.ch.cube}}" fill="none" stroke="#1F6FB2" stroke-width="1.8" stroke-dasharray="6 5"></polyline></svg>
<polyline points="{{rsl.ch.line}}" fill="none" stroke="#B8441A" stroke-width="3"></polyline>
<sc-if value="{{rsl.ch.slow}}" hint-placeholder-val="{{ true }}">
<circle cx="{{rsl.ch.xs}}" cy="{{rsl.ch.ys}}" r="6" fill="#2E7D4F" stroke="#FFFFFF" stroke-width="1.8"></circle>
</sc-if>
<circle cx="{{rsl.ch.x}}" cy="{{rsl.ch.y}}" r="7" fill="#0B2233" stroke="#FFFFFF" stroke-width="1.8"></circle>
</svg>
<div style="display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: 14px; color: #33444F"><span><span style="color: #0B2233">●</span> {{rsl.h2}}</span><span><span style="color: #2E7D4F">●</span> {{rsl.h3}}</span><span><span style="color: #1F6FB2; font-weight: 800">- -</span> {{rsl.ch.cubeL}}</span></div>
</div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 14px 28px">
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; flex: 1 1 260px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{rsl.foul.label}}</span><strong style="white-space: nowrap">{{rsl.foul.show}}</strong></span>
<input type="range" min="0" max="60" step="5" value="{{rsl.foul.value}}" onChange="{{rsl.foul.on}}" style="width: 100%; height: 28px; accent-color: #5E7F6A">
</label>
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; flex: 1 1 260px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{rsl.nm.label}}</span><strong style="white-space: nowrap">{{rsl.nm.show}}</strong></span>
<input type="range" min="500" max="12000" step="100" value="{{rsl.nm.value}}" onChange="{{rsl.nm.on}}" style="width: 100%; height: 28px; accent-color: #1F6FB2">
</label>
</div>
<div role="table" aria-label="{{rsl.tableL}}" style="font-size: 14px">
<div role="row" style="display: flex; flex-wrap: wrap; gap: 2px 12px; padding: 7px 0; font-weight: 700"><span role="columnheader" style="flex: 1 1 330px; ">{{rsl.h1}}</span><span role="columnheader" style="flex: 1 1 78px; text-align: right; ">{{rsl.h2}}</span><span role="columnheader" style="flex: 1 1 78px; text-align: right; color: #4A5A66">{{rsl.h3}}</span><span role="columnheader" style="flex: 1 1 78px; text-align: right; color: #4A5A66">{{rsl.h4}}</span></div>
<sc-for list="{{rsl.rows}}" as="rw" hint-placeholder-count="7">
<div role="row" style="display: flex; flex-wrap: wrap; gap: 2px 12px; padding: 7px 0; border-top: 1px solid #ECE6D8"><span role="cell" style="flex: 1 1 330px; color: #33444F">{{rw.k}}</span><strong role="cell" style="flex: 1 1 78px; text-align: right; ">{{rw.a}}</strong><span role="cell" style="flex: 1 1 78px; text-align: right; color: #4A5A66">{{rw.b}}</span><span role="cell" style="flex: 1 1 78px; text-align: right; color: #4A5A66">{{rw.c}}</span></div>
</sc-for>
</div>
<div style="display: flex; flex-direction: column; gap: 6px" aria-live="polite">
<sc-for list="{{rsl.notes}}" as="nt" hint-placeholder-count="1">
<p style="margin: 0; font-size: 14px; color: #33444F">• {{nt.x}}</p>
</sc-for>
</div>
<div style="background: #F3F0E8; border-radius: 10px; padding: 14px 18px; display: flex; flex-direction: column; gap: 8px">
<h3 style="margin: 0; font-size: 17px; color: #0B2233">{{rsl.derH}}</h3>
<ol style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; color: #33444F; font-size: 15px; line-height: 1.5; max-width: 760px">
<sc-for list="{{rsl.der}}" as="de" hint-placeholder-count="5">
<li>{{de.x}}</li>
</sc-for>
</ol>
</div>
<p style="margin: 0; font-size: 12px; color: #4A5A66">{{rsl.model}}</p>
</section>
</sc-if><!--end SRC:rsl-->"""
