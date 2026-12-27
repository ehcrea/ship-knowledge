"""The fuel lab under the lesson 'Clean energy on board' and its five worked examples, read by study.py.
FL.E holds what each source gives: energy (MJ/kg) and density (t/m3) as in lesson_environment.py, the part that reaches the propeller, and CO2 at the
funnel (t per t). Batteries: 110 Wh for each kg and litre, 80% used. The four ships are our own examples. Checked by tools/tests/energy.test.mjs."""
from lessonkit import N, SKY, SEA, CREAM, RUST, YELLOW
from lesson_dive import path
from lesson_engine import rect, line
from lesson_energy import SK

FLL_CODE = r"""
// ---------------- the fuel lab: the same voyage on oil, gas, methanol, ammonia, hydrogen or batteries
const FL = {
  // power at the propeller (kW), speed (knots), what she can carry (t), cargo room (m³), distance: start, least, most, step (nautical miles)
  S: { small: [2000, 10, 600, 1500, 5, 1, 60, 1], ferry: [8000, 17, 3000, 8000, 35, 5, 400, 5], coaster: [2200, 12, 5000, 6500, 800, 50, 3000, 50], box: [35000, 18, 150000, 220000, 11000, 500, 12000, 100] },
  // MJ/kg, t/m³, part that reaches the propeller, t CO₂ per t
  E: { oil: [40.2, 0.97, 0.47, 3.114], lng: [48, 0.45, 0.47, 2.75], met: [19.9, 0.79, 0.47, 1.375], amm: [18.6, 0.682, 0.47, 0], hyd: [120, 0.071, 0.49, 0], bat: [0.396, 1, 0.736, 0] } };
function fuelAt(ship, src, nm) {
  const [P, kn, dwt, room] = FL.S[ship], [H, rho, eta, c] = FL.E[src], h = nm / kn, E = P * h / 1000, m = E * 3.6 / (H * eta), V = m / rho, qm = m / dwt, qv = V / room, q = Math.max(qm, qv);
  return { h, E, m, V, qm, qv, q, co2: m * c, mark: q <= 0.05 ? 0 : q <= 0.15 ? 1 : q <= 1 ? 2 : 3 };
}
function fuelLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'energy') return { on: false };
  const st = s.fll, r = fuelAt(st.s, st.e, st.d[st.s]), R = FL.S[st.s], loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase(), bat = st.e === 'bat';
  const nf = (x, d) => x.toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d }), sg = (x) => nf(x < 100 ? x : x < 1000 ? Math.round(x / 10) * 10 : Math.round(x / 100) * 100, x < 0.1 ? 2 : x < 10 ? 1 : 0), pc = (x) => { const y = x > 0 && x < 0.001 ? '< ' + (LANG === 'tr' ? '%' + nf(0.1, 1) : nf(0.1, 1) + '%') : nf(x * 100, x < 0.1 ? 1 : 0); return y[0] === '<' ? y : LANG === 'tr' ? '%' + y : y + '%'; };
  const set = (g) => comp.setState((p) => ({ fll: Object.assign({}, p.fll, g) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const SN = { small: t('Small ferry'), ferry: t('Large ferry'), coaster: t('Coaster'), box: t('Container ship') }, EN = { oil: t('Fuel oil'), lng: t('LNG'), met: t('Methanol'), amm: t('Ammonia'), hyd: t('Liquid hydrogen'), bat: t('Battery packs') };
  const COL = { oil: '#5A4636', lng: '#8CC3DE', met: '#C9A8D8', amm: '#A9C98B', hyd: '#F0D27A', bat: '#3E8E5E' };
  const M = [[t('This fits easily'), t('It takes only a small part of what she can carry.')], [t('It fits, but costs cargo'), t('She has to give up a clear part of her cargo, on every trip.')], [t('It takes a large part of her cargo'), t('Few owners would accept that on every trip.')], [t('Impossible'), t('It is more than the whole ship can carry.')]][r.mark];
  const TIP = { oil: t('The usual choice, but all its carbon goes up the funnel.'), lng: t('Less CO₂, but gas that escapes unburnt warms the climate strongly.'), met: t('Easy to store. It is clean only when it is made with clean energy.'), amm: t('There is no carbon in it, but it is very poisonous. How it was made decides how clean it is.'), hyd: t('The hydrogen itself is light. Its insulated tank is not: in reality the tank weighs far more than what is in it and needs extra room.'), bat: t('Nothing leaves a funnel. She must charge again before the next trip.') };
  const w = 380 * Math.min(1, r.q), over = r.q > 1 ? Math.min(380, 380 * (r.q - 1)) : 0, days = r.h >= 48;
  const rows = [[t('Time at sea'), days ? tf('{n} days', { n: nf(r.h / 24, 1) }) : tf('{n} hours', { n: nf(r.h, 1) })], [t('Energy at the propeller'), sg(r.E) + ' MWh'], [bat ? t('Weight of the batteries') : t('Weight of the fuel'), sg(r.m) + ' t'], [t('Room it takes'), sg(r.V) + ' m³'], [t('Part of the weight she can carry'), pc(r.qm)], [t('Part of her cargo room'), pc(r.qv)], [t('CO₂ from the funnel'), r.co2 ? sg(r.co2) + ' t' : t('none')]].map(([k, v]) => ({ k, v }));
  return { on: true, h: t('Try it: the fuel lab'), intro: t('Choose a ship and an energy source, then change the distance. Watch how much of the ship it fills. Where does the battery stop being a good idea?'), shipL: t('Ship'), srcL: t('Energy source'), resL: t('Results'),
    ships: Object.keys(FL.S).map((k) => ({ label: SN[k], on: st.s === k ? 'true' : 'false', style: btn(st.s === k), pick: () => set({ s: k }) })), srcs: Object.keys(FL.E).map((k) => ({ label: EN[k], on: st.e === k ? 'true' : 'false', style: btn(st.e === k), pick: () => set({ e: k }) })),
    d: { label: t('Distance'), show: tf('{n} nautical miles', { n: nf(st.d[st.s], 0) }), value: st.d[st.s], min: R[5], max: R[6], step: R[7], on: (e) => set({ d: Object.assign({}, st.d, { [st.s]: +e.target.value }) }) },
    pic: { label: tf('{e} on the {s}: {p} of what she can carry. {m}.', { e: EN[st.e], s: low(SN[st.s]), p: pc(r.q), m: M[0] }), fill: 'fill:' + COL[st.e] + ';transform-origin:110px 0;transform:scaleX(' + Math.max(0.004, w / 380).toFixed(4) + ')', over: over > 0, ow: over.toFixed(1), smoke: r.co2 > 0, name: EN[st.e], part: pc(r.q), big: r.q > 1 },
    name: M[0], nameStyle: 'margin:0;font-size:19px;color:' + ['#2E7D4F', '#8A5A00', '#B3261E', '#B3261E'][r.mark], text: M[1], tip: TIP[st.e], rows,
    model: t('Example ships, not real ones. Only the fuel itself is counted, without its tank and without a reserve. We assume that 47% of the energy in a fuel reaches the propeller through an engine, 49% through a fuel cell and 92% from a battery, of which 80% is used. The coloured part shows weight or room, whichever is larger.') };
}
"""

FLL_EX = r"""
function exEnergy(id) {
  if (id !== 'energy') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // the battery for a crossing
    (R, f) => { const P = R(3000, 1000, 8000, 500), D = R(12, 4, 40, 1), V = R(15, 10, 20, 1), t1 = rd(D / V, 2), E = rd(P * t1, 0), B = rd(E / 0.92 / 0.8, 0), x = rd(B / 110, 1), w = { P: f(P, 0), D: f(D, 0), V: f(V, 0), t: f(t1, 2), E: f(E, 0), B: f(B, 0), x: f(x, 1), a: f(0.92, 2), b: f(0.8, 1), k: f(0.11, 2) };
      return { q: tf('A ferry needs {P} kW at the propellers for a crossing of {D} nautical miles at {V} knots. 92% of what leaves the battery reaches the propellers, and only 80% of the battery may be used. The battery holds {k} kWh per kilogram. How many tonnes does it weigh?', w),
        steps: [tf('Time = {D} ÷ {V} = {t} hours.', w), tf('Energy at the propellers = {P} × {t} = {E} kWh.', w), tf('Size of the battery = {E} ÷ {a} ÷ {b} = {B} kWh.', w), tf('Weight = {B} ÷ {k} = {x} t.', w), t('Emptying a battery completely on every trip would wear it out quickly.')], ans: x, dec: 1, unit: 't', tol: 0.2 + 0.01 * x }; },
    // hydrogen for a crossing
    (R, f) => { const E = R(10, 2, 40, 1), e = R(0.49, 0.45, 0.52, 0.01), a = rd(E * 1000 / e, 0), x = rd(a / 33.3, 0), V = rd(x / 71, 1), w = { E: f(E, 0), e: f(e, 2), a: f(a, 0), x: f(x, 0), V: f(V, 1), h: f(33.3, 1), r: f(71, 0), p: f(e * 100, 0) };
      return { q: tf('A ferry with fuel cells needs {E} MWh at the propellers for a day. {p}% of the energy in the hydrogen reaches them. One kilogram of hydrogen holds {h} kWh. How many kilograms does she use in a day?', w),
        steps: [tf('Energy in the hydrogen = {E} × 1000 ÷ {e} = {a} kWh.', w), tf('Mass = {a} ÷ {h} = {x} kg.', w), tf('As a liquid ({r} kg/m³) that is {V} m³, without the tank.', w)], ans: x, dec: 0, unit: 'kg', tol: 2 + 0.005 * x }; },
    // charging in port
    (R, f) => { const E = R(4, 1, 20, 0.5), T = R(30, 10, 60, 5), h = rd(T / 60, 3), a = rd(E / 0.92, 2), x = rd(a / h, 1), w = { E: f(E, 1), T: f(T, 0), h: f(h, 3), a: f(a, 2), x: f(x, 1), e: f(0.92, 2) };
      return { q: tf('A battery ferry lies at the quay for {T} minutes and must put {E} MWh back into her battery. 92% of the electricity from the shore ends up in the battery. How much power must the quay deliver?', w),
        steps: [tf('Electricity from the shore = {E} ÷ {e} = {a} MWh.', w), tf('Time = {T} ÷ 60 = {h} hours.', w), tf('Power = {a} ÷ {h} = {x} MW.', w), t('That is as much as thousands of homes use, so some quays have a battery of their own that fills up between two ships.')], ans: x, dec: 1, unit: 'MW', tol: 0.1 + 0.01 * x }; },
    // what rotor sails save
    (R, f) => { const F = R(40, 20, 80, 1), s = R(8, 4, 12, 1), d = R(240, 180, 300, 10), a = rd(F * d, 0), x = rd(a * s / 100, 0), c = rd(x * 3.114, 0), w = { F: f(F, 0), s: f(s, 0), d: f(d, 0), a: f(a, 0), x: f(x, 0), c: f(c, 0), k: f(3.114, 3) };
      return { q: tf('A tanker burns {F} t of fuel oil a day and is at sea {d} days a year. Rotor sails save {s}% of it. Each tonne gives {k} t of CO₂. How many tonnes of CO₂ does she save in a year?', w),
        steps: [tf('Fuel in a year = {F} × {d} = {a} t.', w), tf('Saved = {s}% of {a} = {x} t.', w), tf('CO₂ = {x} × {k} = {c} t.', w), t('The real saving depends on the route: a rotor needs wind from the side.')], ans: c, dec: 0, unit: 't', tol: 5 + 0.005 * c }; },
    // the whole climate effect
    (R, f) => { const m = R(500, 100, 1500, 50), g = 132, E = rd(m * 120, 0), a = rd(E * g / 1e6, 2), w = { m: f(m, 0), h: f(120, 0), g: f(g, 0), E: f(E, 0), a: f(a, 2), M: f(1000000, 0) };
      return { q: tf('A ferry uses {m} kg of hydrogen a day. It is made from natural gas. Counted from the source, that is {g} g of greenhouse gas for each megajoule (MJ). One kilogram holds {h} MJ. How many tonnes of greenhouse gas is that in a day?', w),
        steps: [tf('Energy = {m} × {h} = {E} MJ.', w), tf('Greenhouse gas = {E} × {g} ÷ {M} = {a} t.', w), t('Nothing but water leaves the ship, yet the climate pays. Hydrogen made with clean electricity avoids most of this.')], ans: a, dec: 2, unit: 't', tol: 0.02 + 0.005 * a }; }
  ];
}
"""

FLL_EX_COUNT = 5


def scene():
    """The example ship cut open: her hold fills from the stern with the fuel or the batteries."""
    o = f'<rect width="600" height="250" fill="{SKY}"></rect><rect y="176" width="600" height="74" fill="{SEA}"></rect>' + path('M0 176 ' + 'q12,-5 24,0 t24,0 ' * 13, 'none', 'stroke="#8FB2C4" stroke-width="2"')
    o += '<sc-if value="{{fll.pic.smoke}}" hint-placeholder-val="{{ true }}">\n' + path('M52 34 q-14 -4 -6 -16 q4 -14 20 -10 q12 -10 24 0 q18 0 16 14 q10 12 -8 14 h-40 Z', '#8E9CA5', SK) + '\n</sc-if>'
    o += path('M28 118 H566 L522 216 H72 Q34 206 28 118 Z', '#2E5470', SK) + path('M42 178 H539 L522 216 H72 Q50 210 42 178 Z', RUST, SK) + rect(36, 66, 56, 52, CREAM, 2.2) + rect(44, 74, 40, 10, '#24506A', 1.4, 2) + rect(60, 42, 20, 24, '#D9601E', 2)
    o += '<rect x="110" y="126" width="380" height="68" fill="#FFFDF8"></rect><rect x="110" y="126" width="380" height="68" style="{{fll.pic.fill}}"></rect>' + rect(110, 126, 380, 68, 'none', 2.6, 0) + line('M205 126 V194 M300 126 V194 M395 126 V194', N, 1.2, 'stroke-dasharray="4 5" stroke-opacity=".5"')
    o += '<sc-if value="{{fll.pic.over}}" hint-placeholder-val="{{ false }}">\n<rect x="110" y="70" width="{{fll.pic.ow}}" height="46" fill="#B3261E" fill-opacity=".8" stroke="#0B2233" stroke-width="2.2" stroke-dasharray="7 5"></rect>\n</sc-if>'
    tx = lambda x, y, k, a='middle', sz=19: f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{sz}" font-weight="700" fill="{N}" stroke="#FFFDF8" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{{{{fll.pic.{k}}}}}</text>'
    return o + tx(300, 40, 'name') + tx(300, 168, 'part', sz=24)


BTNS = lambda lst, lab: f"""<div style="display: flex; flex-direction: column; gap: 6px">
<span style="font-size: 14px; font-weight: 600; color: #0B2233">{{{{fll.{lab}}}}}</span>
<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center" role="group" aria-label="{{{{fll.{lab}}}}}">
<sc-for list="{{{{fll.{lst}}}}}" as="sh" hint-placeholder-count="4">
<button onClick="{{{{sh.pick}}}}" aria-pressed="{{{{sh.on}}}}" style="{{{{sh.style}}}}">{{{{sh.label}}}}</button>
</sc-for>
</div>
</div>
"""

FLL_TPL = """<!--SRC:fll--><sc-if value="{{fll.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{fll.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{fll.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{fll.intro}}</p>
</div>
@PREP@""" + BTNS('ships', 'shipL') + BTNS('srcs', 'srcL') + """<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; max-width: 560px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{fll.d.label}}</span><strong style="white-space: nowrap">{{fll.d.show}}</strong></span>
<input type="range" min="{{fll.d.min}}" max="{{fll.d.max}}" step="{{fll.d.step}}" value="{{fll.d.value}}" aria-valuetext="{{fll.d.show}}" onChange="{{fll.d.on}}" style="width: 100%; height: 28px; accent-color: #1F6FB2">
</label>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 320px; min-width: 0; max-width: 620px; display: flex; flex-direction: column; gap: 12px">
<svg viewBox="0 0 600 250" role="img" aria-label="{{fll.pic.label}}" style="display: block; width: 100%; height: auto; border-radius: 10px">""" + scene() + """</svg>
<div style="display: flex; flex-direction: column; gap: 6px" aria-live="polite">
<h3 style="{{fll.nameStyle}}">{{fll.name}}</h3>
<p style="margin: 0; color: #33444F">{{fll.text}}</p>
<p style="margin: 0; color: #33444F">{{fll.tip}}</p>
</div>
</div>
<dl aria-label="{{fll.resL}}" style="margin: 0; flex: 1 1 280px; min-width: 0; display: flex; flex-direction: column">
<sc-for list="{{fll.rows}}" as="rs" hint-placeholder-count="7">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><dt style="color: #33444F">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700; white-space: nowrap">{{rs.v}}</dd></div>
</sc-for>
</dl>
</div>
<p style="margin: 0; font-size: 12px; color: #4A5A66">{{fll.model}}</p>
</section>
</sc-if><!--end SRC:fll-->"""
