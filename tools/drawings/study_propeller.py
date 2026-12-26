"""The propeller lab under the lesson 'How a propeller works' and its five worked examples, read by study.py.
The propeller has four blades with a blade area ratio of 0.55, from the Wageningen B series: PS.KT and PS.KQ are the regression polynomials of
Oosterveld and van Oossanen (1975) summed up for that propeller. The ship is the bulk carrier of the speed and power lab. Checked by tools/tests/propeller.test.mjs."""

PRL_CODE = r"""
// ---------------- the propeller lab: a four-bladed propeller of the Wageningen B series (blade area ratio 0.55) behind the bulk carrier of the speed lab
const PS = { D: 6.2, W: 0.3, TD: 0.2, MAX: 8500,
  // [coefficient, power of J, power of P/D]
  KT: [[0.019753,0,0],[-0.23762,1,0],[0.22374,0,1],[0.38163,0,2],[-0.22577,2,0],[-0.022093,1,1],[-0.20726,0,3],[0.0063841,0,6],[-0.0014242,2,6],[0.068444,3,0],[-0.0020949,1,6],[0.06737,1,3],[-0.0040918,3,3],[-0.026184,1,2],[0.0004974,3,6]],
  KQ: [[0.0077102,0,0],[0.00027757,2,0],[-0.02758,1,1],[0.0769,0,2],[-0.017146,0,1],[-0.029723,2,1],[-0.002835,1,0],[0.0018072,3,0],[-0.0051863,0,3],[0.0017495,1,3],[-0.0090916,3,1],[0.012618,2,2],[-0.00098784,0,6],[0.0048568,3,3],[-0.0038512,2,3],[0.0017992,3,2],[-0.00047556,3,6],[0.00026823,1,6]],
  LOADS: { calm: [0, 1], heavy: [0.3, 1.3], quay: null } };
function propK(c, J, p) { return c.reduce((s, [k, a, b]) => s + k * Math.pow(J, a) * Math.pow(p, b), 0); }
// the speed at which the thrust that is left equals the resistance; P in m, rpm in turns a minute
function propAt(P, rpm, load) {
  const n = rpm / 60, D = PS.D, L = PS.LOADS[load], w = L ? PS.W : 0, td = L ? PS.TD : 0, thr = (v) => propK(PS.KT, v * (1 - w) / (n * D), P / D) * RS.RHO * n * n * Math.pow(D, 4);
  let v = 0; if (L) { let a = 0.01, b = 1.5 * n * P; for (let i = 0; i < 44; i++) { const m = (a + b) / 2; if (thr(m) * (1 - td) > resAt(RS.SHIPS.bulk, m, L[0]).R * L[1]) a = m; else b = m; } v = a; }
  const va = v * (1 - w), J = va / (n * D), KT = propK(PS.KT, J, P / D), KQ = propK(PS.KQ, J, P / D), T = thr(v), Q = KQ * RS.RHO * n * n * Math.pow(D, 5), u = 0.7 * Math.PI * D * n, dg = 180 / Math.PI;
  return { n, v, va, J, KT, KQ, T, Q, power: 2 * Math.PI * n * Q, eta: J * KT / (2 * Math.PI * KQ), slip: 1 - v / (n * P), real: 1 - va / (n * P), phi: Math.atan(P / (0.7 * Math.PI * D)) * dg, beta: Math.atan(va / u) * dg };
}
function propLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'propeller') return { on: false };
  const st = s.prl, r = propAt(st.P, st.n, st.load), quay = st.load === 'quay', loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => { const y = +x.toFixed(d); return (y < 0 ? '−' : '') + Math.abs(y).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d }); }, f1 = (x) => x.toFixed(1), pc = (x) => (LANG === 'tr' ? '%' + nf(x * 100, 0) : nf(x * 100, 0) + '%');
  const set = (g) => comp.setState((p) => ({ prl: Object.assign({}, p.prl, g) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const way = r.v / r.n, k = 74, x0 = 46, xp = x0 + k * st.P, xw = x0 + k * way, wave = (w) => Array.from({ length: 49 }, (_, i) => f1(x0 + w * k * i / 48) + ',' + f1(52 - 34 * Math.cos(2 * Math.PI * i / 48))).join(' ');
  const track = { ideal: wave(st.P), real: wave(way), moves: way > 0.05, x: f1(xw), pit: 'M' + x0 + ' 104 H' + f1(xp) + ' M' + x0 + ' 97 V111 M' + f1(xp) + ' 97 V111', way: 'M' + x0 + ' 142 H' + f1(xw) + ' M' + x0 + ' 135 V149 M' + f1(xw) + ' 135 V149', gx: f1(Math.min(xw, xp)), gw: f1(Math.max(0, xp - xw)),
    l1: tf('Pitch: {m} m', { m: nf(st.P, 1) }), l2: tf('The ship moves {m} m', { m: nf(way, 1) }), l3: tf('Slip: {p}%', { p: nf(r.slip * 100, 0) }), label: tf('One turn of the propeller: its pitch is {p} m and the ship moves {w} m', { p: nf(st.P, 1), w: nf(way, 1) }) };
  // the blade at 0.7 of the radius, cut through: it moves up and ahead, to the right
  const ph = r.phi * Math.PI / 180, be = r.beta * Math.PI / 180, d = [-Math.sin(ph), Math.cos(ph)], q = [Math.cos(ph), Math.sin(ph)], c = 165, cx = 128, cy = 206, up = [], lo = [];
  for (let i = 0; i <= 20; i++) { const x = (1 - Math.cos(Math.PI * i / 20)) / 2, th = 0.5 * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x * x * x - 0.1036 * Math.pow(x, 4)), m = 0.2 * x * (1 - x); [[up, m + th], [lo, m - th]].forEach(([o, h]) => o.push(f1(cx + c * ((x - 0.5) * d[0] + h * q[0])) + ',' + f1(cy + c * ((x - 0.5) * d[1] + h * q[1])))); }
  const lx = cx - c / 2 * d[0], ly = cy - c / 2 * d[1], end = (a, l) => [lx + l * Math.sin(a), ly - l * Math.cos(a)], A = end(ph, 96), B = end(be, 110), a1 = end(be, 62), a2 = end(ph, 62), hd = (o) => f1(lx + 14 * Math.sin(be + o)) + ' ' + f1(ly - 14 * Math.cos(be + o));
  const cut = { foil: up.concat(lo.reverse()).join(' '), chord: 'M' + f1(lx) + ' ' + f1(ly) + ' L' + f1(A[0]) + ' ' + f1(A[1]), flow: 'M' + f1(B[0]) + ' ' + f1(B[1]) + ' L' + f1(lx) + ' ' + f1(ly) + ' M' + hd(0.5) + ' L' + f1(lx) + ' ' + f1(ly) + ' L' + hd(-0.5),
    arc: 'M' + f1(a1[0]) + ' ' + f1(a1[1]) + ' A62 62 0 0 1 ' + f1(a2[0]) + ' ' + f1(a2[1]), ax: f1(A[0] + 8), ay: f1(A[1] + 22), a: nf(r.phi - r.beta, 1) + '°', fl: t('Water'), bl: t('Blade'), label: tf('A blade cut through: the water meets it at an angle of {a} degrees', { a: nf(r.phi - r.beta, 1) }) };
  const kn = r.v / RS.KN, mw = (x) => nf(x / 1000, 1) + ' MW', rows = [[t('Speed of the ship'), nf(kn, 1) + ' ' + t('knots')], [t('Slip of the ship'), pc(r.slip)], [t('Slip in the water at the propeller'), pc(r.real)], [t('Angle between water and blade'), cut.a],
    [t('Thrust'), nf(r.T, 0) + ' kN'], [t('Power in the shaft'), mw(r.power)], [t('Power that becomes thrust'), pc(r.eta)]].map(([a, b]) => ({ k: a, v: b }));
  const notes = [];
  if (r.power > PS.MAX) notes.push(tf('This needs {p}, but her engine gives only {m}. With so much pitch the engine could not turn this fast.', { p: mw(r.power), m: mw(PS.MAX) }));
  if (quay) notes.push(t('Tied to the quay, she cannot move: the slip is 100%, the pull is large and no power is useful. Only the water moves.'));
  else { if (st.load === 'heavy') notes.push(t('Something holds her back: she sails more slowly, the slip grows and the water meets the blades at a larger angle.'));
    if (r.slip < 0.03) notes.push(t('Hardly any slip? The ship drags water along, so the propeller works in water that already moves with her. In that water the slip is much larger.'));
    if (st.P > 5.5) notes.push(t('A large pitch needs fewer turns for the same speed. Try to find 13 knots with a small pitch and with a large one, and compare the power.')); }
  const w = { J: nf(r.J, 3), KT: nf(r.KT, 3), KQ: nf(r.KQ, 4), va: nf(r.va, 2), n: nf(r.n, 2), D: nf(PS.D, 1), T: nf(r.T, 0), Q: nf(r.Q, 0), P: mw(r.power), e: nf(r.eta, 2), r: nf(RS.RHO, 3) };
  const der = [tf('Advance number: J = v_a / (n · D) = {va} / ({n} × {D}) = {J}. It says how far the water moves in one turn, in propeller widths.', w), tf('Tests with this kind of propeller give K_T = {KT} and K_Q = {KQ} at this J and pitch.', w), tf('Thrust: T = K_T · ρ · n² · D⁴ = {T} kN, with ρ = {r} t/m³.', w), tf('Torque and power: Q = K_Q · ρ · n² · D⁵ = {Q} kN·m, and P = 2π · n · Q = {P}.', w), tf('Share that becomes thrust: η = J · K_T / (2π · K_Q) = {e}.', w)];
  return { on: true, h: t('Try it: pitch and slip'), intro: t('Choose the pitch and the turns of the propeller. The lab finds the speed at which the thrust just balances the resistance, and shows the slip and the blade in the water. Then make it harder for the ship.'),
    loadL: t('The ship'), loads: [['calm', t('Clean hull, calm sea')], ['heavy', t('Fouled hull, headwind')], ['quay', t('Tied to the quay')]].map(([k2, label]) => ({ label, on: st.load === k2 ? 'true' : 'false', style: btn(st.load === k2), pick: () => set({ load: k2 }) })),
    P: { label: t('Pitch of the propeller'), value: st.P, show: nf(st.P, 1) + ' m', on: (e) => set({ P: +e.target.value }) }, n: { label: t('Turns a minute'), value: st.n, show: nf(st.n, 0), on: (e) => set({ n: +e.target.value }) },
    track, cut, rows, notes: notes.map((x) => ({ x })), oneL: t('One turn of the propeller'), cutL: t('The blade, cut through'), resL: t('Results'), derH: t('How the numbers are worked out'), der: der.map((x) => ({ x })),
    model: t('The propeller is 6.2 m wide with four blades. Its thrust and torque come from the Wageningen B series, tests in a towing tank that designers still use. The ship is the 180 m bulk carrier of the speed lab. The lab takes a wake fraction of 0.30 and a thrust deduction of 0.20 at every speed. Cavitation is left out.') };
}
"""

PRL_EX = r"""
function exPropeller(id) {
  if (id !== 'propeller') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), dg = 180 / Math.PI;
  return [
    // how fast the tip goes round
    (R, f) => { const D = R(8, 3, 10, 0.5), n = Math.round(R(1900, 1200, 2100, 100) / (Math.PI * D)), u = rd(Math.PI * D * n / 60, 1), k = rd(u * 3.6, 0), w = { D: f(D, 1), n: f(n, 0), u: f(u, 1), k: f(k, 0), c: f(3.6, 1) };
      return { q: tf('A propeller {D} m wide makes {n} turns a minute. How fast does the tip of a blade go round, in km/h?', w),
        steps: [tf('Way round in one second: π × {D} × {n} ÷ 60 = {u} m/s.', w), tf('In km/h: {u} × {c} = {k}.', w), t('The faster the tip, the sooner it cavitates. That is one reason why large propellers turn slowly.')], ans: k, dec: 0, unit: 'km/h', tol: 1 }; },
    // turns needed for a speed
    (R, f) => { const P = R(5.5, 3, 9, 0.5), s = R(12, 5, 25, 1), V = R(15, 10, 22, 0.5), v = rd(V * 0.5144, 2), q = rd(P * (1 - s / 100), 2), n = rd(v / q * 60, 0), w = { P: f(P, 1), s: f(s, 0), V: f(V, 1), v: f(v, 2), q: f(q, 2), n: f(n, 0), c: f(0.5144, 4) };
      return { q: tf('A ship must sail at {V} knots. Her propeller has a pitch of {P} m and works with a slip of {s}%. How many turns a minute must it make? One knot is {c} m/s.', w),
        steps: [tf('Speed: {V} × {c} = {v} m/s.', w), tf('Way in one turn: {P} × (1 − {s} ÷ 100) = {q} m.', w), tf('Turns: {v} ÷ {q} × 60 = {n} a minute.', w), t('With more slip, for example against the wind, she needs more turns for the same speed.')], ans: n, dec: 0, unit: t('turns a minute'), tol: 1.5 }; },
    // the angle at which the water meets the blade
    (R, f) => { const D = R(6, 4, 9, 0.5), P = rd(D * R(0.8, 0.6, 1.1, 0.1), 2), n = Math.round(R(1900, 1500, 2100, 100) / (Math.PI * D)), J = R(0.5, 0.35, 0.55, 0.05), v = rd(J * n / 60 * D, 1), r = rd(0.35 * D, 2), c = rd(2 * Math.PI * r, 2), a = rd(Math.atan(P / c) * dg, 1), u = rd(c * n / 60, 1), b = rd(Math.atan(v / u) * dg, 1), x = rd(a - b, 1);
      const w = { D: f(D, 1), P: f(P, 2), n: f(n, 0), v: f(v, 1), r: f(r, 2), c: f(c, 2), a: f(a, 1), u: f(u, 1), b: f(b, 1), x: f(x, 1) };
      return { q: tf('A propeller has a pitch of {P} m and makes {n} turns a minute. The water reaches it at {v} m/s. At what angle, in degrees, does the water meet the blade at a distance of {r} m from the middle of the shaft?', w),
        steps: [tf('Way round in one turn: 2π × {r} = {c} m.', w), tf('Angle of the blade: tan φ = {P} ÷ {c}, so φ = {a}°.', w), tf('The blade goes round at {c} × {n} ÷ 60 = {u} m/s.', w), tf('Angle of the water: tan β = {v} ÷ {u}, so β = {b}°.', w), tf('The water meets the blade at {a} − {b} = {x}°.', w),
          t('This leaves out the water that the propeller itself sucks in, so the real angle is smaller. If the ship slows down, the angle grows.')], ans: x, dec: 1, unit: '°', tol: 0.25 }; },
    // thrust from the thrust coefficient
    (R, f) => { const D = R(6.2, 3, 9, 0.2), n = Math.round(R(1900, 1500, 2100, 100) / (Math.PI * D)), K = R(0.17, 0.12, 0.26, 0.01), s = rd(n / 60, 3), T = rd(K * 1.025 * s * s * Math.pow(D, 4), 0), w = { D: f(D, 1), n: f(n, 0), K: f(K, 2), s: f(s, 3), T: f(T, 0), r: f(1.025, 3), t: f(T / 9.81, 0) };
      return { q: tf('Tests with a model give K_T = {K} for a propeller. The real one is {D} m wide and makes {n} turns a minute in sea water ({r} t/m³). Find its thrust in kN.', w),
        steps: [tf('Turns per second: {n} ÷ 60 = {s}.', w), tf('T = K_T × ρ × n² × D⁴ = {K} × {r} × {s}² × {D}⁴ = {T} kN.', w), tf('That is about the weight of {t} tonnes. The diameter counts with its fourth power: that is why designers want it as large as possible.', w)], ans: T, dec: 0, unit: 'kN', tol: 0.006 * T + 0.5 }; },
    // efficiency from J, K_T and K_Q
    (R, f) => { const j = Math.round(R(2, 0, 4, 1)), S = [[0.4, 0.8, 0.211, 0.0278], [0.5, 0.8, 0.171, 0.0237], [0.6, 1, 0.224, 0.0366], [0.7, 1, 0.181, 0.0309], [0.8, 1.2, 0.23, 0.0452]][j], n = R(1.6, 1.2, 2, 0.1), D = R(6, 4, 8, 0.5), v = rd(S[0] * n * D, 2), J = rd(v / (n * D), 3), e = rd(J * S[2] / (2 * Math.PI * S[3]), 3), a = rd(e * 100, 0);
      const w = { n: f(n, 1), D: f(D, 1), v: f(v, 2), J: f(J, 3), T: f(S[2], 3), Q: f(S[3], 4), e: f(e, 3), a: f(a, 0) };
      return { q: tf('Water reaches a propeller {D} m wide at {v} m/s. It makes {n} turns a second. For these conditions a diagram gives K_T = {T} and K_Q = {Q}. What percentage of the power in the shaft becomes useful thrust?', w),
        steps: [tf('Advance number: J = {v} ÷ ({n} × {D}) = {J}.', w), tf('η = J × K_T ÷ (2π × K_Q) = {J} × {T} ÷ (2π × {Q}) = {e}.', w), tf('That is {a}%.', w), t('The rest goes into friction on the blades and into water left moving and swirling behind the ship.')], ans: a, dec: 0, unit: '%', tol: 0.8 }; }
  ];
}
"""

PRL_EX_COUNT = 5

_SL = """<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; flex: 1 1 260px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{prl.%s.label}}</span><strong style="white-space: nowrap">{{prl.%s.show}}</strong></span>
<input type="range" min="%s" max="%s" step="%s" value="{{prl.%s.value}}" onChange="{{prl.%s.on}}" style="width: 100%%; height: 28px; accent-color: %s">
</label>"""

PRL_TPL = """<!--SRC:prl--><sc-if value="{{prl.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{prl.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{prl.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{prl.intro}}</p>
</div>
@PREP@<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center" role="group" aria-label="{{prl.loadL}}">
<sc-for list="{{prl.loads}}" as="sh" hint-placeholder-count="3">
<button onClick="{{sh.pick}}" aria-pressed="{{sh.on}}" style="{{sh.style}}">{{sh.label}}</button>
</sc-for>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 14px 28px">
""" + _SL % ('P', 'P', 3, 7.5, 0.1, 'P', 'P', '#B8441A') + '\n' + _SL % ('n', 'n', 40, 120, 1, 'n', 'n', '#1F6FB2') + """
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<h3 style="margin: 0; font-size: 15px; color: #0B2233">{{prl.oneL}}</h3>
<svg viewBox="0 0 640 156" role="img" aria-label="{{prl.track.label}}" style="display: block; width: 100%; height: auto; background: #C8DBE4; border-radius: 10px; max-width: 860px">
<path d="M0 52 H640" stroke="#5B7380" stroke-dasharray="3 6"></path><polyline points="{{prl.track.ideal}}" fill="none" stroke="#5B7380" stroke-width="2.4" stroke-dasharray="7 6"></polyline>
<sc-if value="{{prl.track.moves}}" hint-placeholder-val="{{ true }}">
<polyline points="{{prl.track.real}}" fill="none" stroke="#1F6FB2" stroke-width="3"></polyline>
</sc-if>
<g transform="translate({{prl.track.x}} 52)"><path d="M-3 -4 C-10 -16 -6 -30 2 -36 C9 -30 7 -16 3 -4 V4 C10 16 6 30 -2 36 C-9 30 -7 16 -3 4 Z" fill="#D3A045" stroke="#0B2233" stroke-width="1.6"></path><rect x="-10" y="-5" width="18" height="10" rx="4" fill="#B07F2C" stroke="#0B2233" stroke-width="1.6"></rect></g>
<path d="{{prl.track.pit}}" fill="none" stroke="#0B2233" stroke-width="2"></path><path d="{{prl.track.way}}" fill="none" stroke="#1F6FB2" stroke-width="2.6"></path><rect x="{{prl.track.gx}}" y="134" width="{{prl.track.gw}}" height="16" fill="#C0412A"></rect>
</svg>
<div style="display: flex; flex-wrap: wrap; gap: 4px 18px; font-size: 14px; font-weight: 600; color: #0B2233"><span>{{prl.track.l1}}</span><span style="color: #1F6FB2">{{prl.track.l2}}</span><span style="color: #A33420">{{prl.track.l3}}</span></div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 240px; min-width: 0; max-width: 340px; display: flex; flex-direction: column; gap: 6px">
<h3 style="margin: 0; font-size: 15px; color: #0B2233">{{prl.cutL}}</h3>
<svg viewBox="0 0 300 300" role="img" aria-label="{{prl.cut.label}}" style="display: block; width: 100%; height: auto; background: #EEF3F5; border-radius: 10px">
<path d="{{prl.cut.chord}}" stroke="#B07F2C" stroke-width="2.6" stroke-dasharray="7 6"></path><path d="{{prl.cut.arc}}" fill="none" stroke="#C0412A" stroke-width="3"></path>
<polygon points="{{prl.cut.foil}}" fill="#D3A045" stroke="#0B2233" stroke-width="2.4" stroke-linejoin="round"></polygon><path d="{{prl.cut.flow}}" fill="none" stroke="#1F6FB2" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"></path>
<text x="{{prl.cut.ax}}" y="{{prl.cut.ay}}" font-size="20" font-weight="800" fill="#A33420">{{prl.cut.a}}</text>
<path d="M34 250 V178 M26 190 L34 178 L42 190" fill="none" stroke="#0B2233" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"></path>
</svg>
<div style="display: flex; flex-wrap: wrap; gap: 4px 18px; font-size: 14px; font-weight: 600"><span style="color: #1F6FB2">— {{prl.cut.fl}}</span><span style="color: #7D5710">— {{prl.cut.bl}}</span></div>
</div>
<div style="flex: 1 1 300px; min-width: 0; display: flex; flex-direction: column; gap: 8px">
<dl style="margin: 0; display: flex; flex-direction: column">
<sc-for list="{{prl.rows}}" as="rs" hint-placeholder-count="7">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><dt style="color: #33444F">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700; white-space: nowrap">{{rs.v}}</dd></div>
</sc-for>
</dl>
<div style="display: flex; flex-direction: column; gap: 6px" aria-live="polite">
<sc-for list="{{prl.notes}}" as="nt" hint-placeholder-count="1">
<p style="margin: 0; font-size: 14px; color: #33444F">• {{nt.x}}</p>
</sc-for>
</div>
</div>
</div>
<div style="background: #F3F0E8; border-radius: 10px; padding: 14px 18px; display: flex; flex-direction: column; gap: 8px">
<h3 style="margin: 0; font-size: 17px; color: #0B2233">{{prl.derH}}</h3>
<ol style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; color: #33444F; font-size: 15px; line-height: 1.5; max-width: 760px">
<sc-for list="{{prl.der}}" as="de" hint-placeholder-count="5">
<li>{{de.x}}</li>
</sc-for>
</ol>
</div>
<p style="margin: 0; font-size: 12px; color: #4A5A66">{{prl.model}}</p>
</section>
</sc-if><!--end SRC:prl-->"""
