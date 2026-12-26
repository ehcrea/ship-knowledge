"""The depth lab under the lesson 'How a submersible dives' and its five worked examples, read by study.py.
The craft is our own exploration submersible: 8 t with the ballast tanks full and 250 litres in the trim tank, in balance in sea water.
How fast light fades is measured: the clearest ocean water of Smith and Baker (1981), table 1. Checked by tools/tests/dive.test.mjs."""

DPL_CODE = r"""
// ---------------- the depth lab: pressure, balance and light for the exploration submersible
const DV = { G: 9.81, D: 2.1, MASS: 8000, TRIM: 250, DROP: 250, RHO: { sea: 1025, lake: 1000 },
  // how fast each colour fades in the clearest sea water, per metre (650, 600, 580, 530 and 470 nm)
  K: { red: 0.35, orange: 0.245, yellow: 0.109, green: 0.0519, blue: 0.0175 } };
// z in m, l: litres in the trim tank, water: sea or lake, drop: is the weight gone
function diveAt(z, l, water, drop) {
  const rho = DV.RHO[water], V = DV.MASS / DV.RHO.sea, dry = DV.MASS - DV.TRIM * DV.RHO.sea / 1000, p = rho * DV.G * z / 1000, A = Math.PI * DV.D * DV.D / 4;
  const weight = dry + l * rho / 1000 - (drop ? DV.DROP : 0), lift = V * rho, light = {}; for (const c in DV.K) light[c] = Math.exp(-DV.K[c] * z);
  return { rho, V, p, bar: 1.013 + p / 100, A, F: p * A / 1000, tonnes: p * A / DV.G, weight, lift, net: weight - lift, air: 1.013 / (1.013 + p / 100), light };
}
function depthLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'dive') return { on: false };
  const st = s.dpl, r = diveAt(st.z, st.l, st.w, st.drop), loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase(), still = Math.abs(r.net) < 4;
  const nf = (x, d) => { const y = +x.toFixed(d); return (y < 0 ? '−' : '') + Math.abs(y).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d }); }, f1 = (x) => x.toFixed(1), pc = (x) => (LANG === 'tr' ? '%' + x : x + '%');
  const set = (g) => comp.setState((p) => ({ dpl: Object.assign({}, p.dpl, g) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const left = (T) => (T >= 0.0995 ? pc(nf(T * 100, 0)) : T >= 0.0005 ? pc(nf(T * 100, 1)) : '< ' + pc(nf(0.1, 1)));
  const COL = [['red', t('Red'), '#D2342B'], ['orange', t('Orange'), '#E8822A'], ['yellow', t('Yellow'), '#F0C93A'], ['green', t('Green'), '#3E9E5A'], ['blue', t('Blue'), '#2E78C8']];
  const seen = (hex, T) => { const g = Math.pow(T, 0.4545); return 'rgb(' + [1, 3, 5].map((i) => Math.round(8 + (parseInt(hex.slice(i, i + 2), 16) - 8) * g)).join(',') + ')'; };
  const bars = COL.map(([k, n, c]) => ({ n, v: left(r.light[k]), bar: 'display:block;height:100%;border-radius:5px;background:' + c + ';width:' + Math.max(0.6, r.light[k] * 100).toFixed(1) + '%', dot: 'flex:none;width:26px;height:26px;border-radius:50%;border:1.5px solid #5B7380;background:' + seen(c, r.light[k]) }));
  const lum = (k, a, q, z) => Math.round(q + (a - q) * Math.exp(-DV.K[k] * z * 0.4545)), y = 48 + 188 * st.z / 300, len = Math.min(34, 14 + Math.abs(r.net) * 0.1), dir = r.net > 0 ? 1 : -1, y0 = y - dir * len / 2, y1 = y + dir * len / 2;
  const kg = nf(Math.abs(r.net), 0), afloat = st.z === 0 && !still && r.net < 0, word = still ? t('She hangs still') : afloat ? t('She floats') : r.net > 0 ? t('She sinks') : t('She rises');
  const pic = { stops: [0, 8, 20, 45, 90, 160, 230, 300].map((z) => ({ o: (z / 300).toFixed(3), c: 'rgb(' + lum('orange', 150, 5, z) + ',' + lum('green', 214, 16, z) + ',' + lum('blue', 228, 30, z) + ')' })), fish: seen('#D2342B', r.light.red), sub: 'translate(196 ' + f1(y) + ')', ty: f1(y), moves: !still && !afloat, arrow: 'M122 ' + f1(y0) + ' V' + f1(y1) + ' M' + (122 - 9) + ' ' + f1(y1 - dir * 10) + ' L122 ' + f1(y1) + ' L' + (122 + 9) + ' ' + f1(y1 - dir * 10), color: dir > 0 ? '#F0A63A' : '#5FD0EA',
    ticks: [0, 100, 200, 300].map((d) => ({ ty: f1(53 + 188 * d / 300), s: d + ' m' })), line: 'M66 48 V236 M58 48 H74 M58 110.700 H74 M58 173.300 H74 M58 236 H74', label: tf('The submersible at {z} m. {w}.', { z: st.z, w: word }) };
  const rows = [[t('Pressure of the water'), nf(r.p / 100, 1) + ' bar'], [t('With the air above it'), nf(r.bar, 1) + ' bar'], [t('Force on the sphere'), nf(r.F, 2) + ' MN'], [t('That is the weight of'), nf(r.tonnes, 0) + ' t'], [t('A litre of air from the surface becomes'), nf(r.air * 1000, 0) + ' ml'], [t('Her weight'), nf(r.weight, 0) + ' kg'], [t('Her lift'), nf(r.lift, 0) + ' kg']].map(([a, b]) => ({ k: a, v: b }));
  const notes = [];
  notes.push(still ? t('Weight and lift are equal. The thrusters can correct the last few kilos.') : r.net > 0 ? tf('She is {k} kg too heavy. Pump some water out of the trim tank.', { k: kg }) : st.drop ? tf('She is {k} kg too light, so she rises. That also works without any power.', { k: kg }) : tf('She is {k} kg too light. Let some water into the trim tank.', { k: kg }));
  if (st.w === 'lake') notes.push(t('Fresh water is lighter, so it carries her about 200 kg less. The same trim no longer fits.'));
  if (st.z >= 13) notes.push(st.z >= 90 ? t('Down here almost only blue light is left. The red fish in her lamp light is red, the same fish beside it looks black.') : t('The red light is as good as gone. Compare the two red fish: only the light of her lamps brings the colour back.'));
  const w = { r: nf(r.rho, 0), z: nf(st.z, 0), g: nf(9.81, 2), p: nf(r.p, 0), b: nf(r.p / 100, 1), A: nf(r.A, 2), F: nf(r.F, 2), t: nf(r.tonnes, 0), V: nf(r.V, 3), L: nf(r.lift, 0), W: nf(r.weight, 0), l: nf(st.l, 0), k: nf(0.35, 2), T: left(r.light.red) };
  const der = [tf('Pressure: p = ρ · g · z = {r} × {g} × {z} ÷ 1000 = {p} kPa, or {b} bar.', w), tf('The circle you see when you look at the sphere is π/4 × D² = {A} m². The force on it is p × area = {F} MN.', w), tf('Lift: she pushes {V} m³ of water aside, and that weighs {V} × {r} = {L} kg.', w), tf('Weight: craft, crew and {l} litres of trim water are {W} kg together.', w), tf('Light: the part of the red light that is left is e^(−K × z), with K = {k} per metre: {T}.', w)];
  return { on: true, h: t('Try it: down to 300 m'), intro: t('Choose a depth and see what the water does to pressure, light and colours. Then find the amount of trim water that makes her hang still, first in the sea and then in a lake.'),
    waterL: t('The water'), waters: [['sea', t('In the sea')], ['lake', t('In a lake')]].map(([k, label]) => ({ label, on: st.w === k ? 'true' : 'false', style: btn(st.w === k), pick: () => set({ w: k }) })), drop: { label: t('Drop the weight'), on: st.drop ? 'true' : 'false', style: btn(st.drop), pick: () => set({ drop: !st.drop }) },
    z: { label: t('Diving depth'), value: st.z, show: nf(st.z, 0) + ' m', on: (e) => set({ z: +e.target.value }) }, l: { label: t('Water in the trim tank'), value: st.l, show: nf(st.l, 0) + ' l', on: (e) => set({ l: +e.target.value }) },
    pic, word, bars, rows, notes: notes.map((x) => ({ x })), colL: t('Colours left from daylight'), resL: t('Results'), derH: t('How the numbers are worked out'), der: der.map((x) => ({ x })),
    model: t('The craft and her weights are examples: 8 tonnes, a trim tank of 300 litres and a drop weight of 250 kg. Light is taken for the clearest ocean water, so in most seas the colours fade sooner. The small squeeze of water and craft at depth is left out.') };
}
"""

DPL_EX = r"""
function exDive(id) {
  if (id !== 'dive') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // the force on the sphere
    (R, f) => { const z = R(300, 50, 600, 50), D = R(2.1, 1.6, 2.5, 0.1), p = rd(1025 * 9.81 * z / 1e6, 2), A = rd(Math.PI / 4 * D * D, 2), F = rd(p * A, 2), m = rd(F * 1000 / 9.81, 0), w = { z: f(z, 0), D: f(D, 1), p: f(p, 2), A: f(A, 2), F: f(F, 2), m: f(m, 0), r: f(1025, 0), g: f(9.81, 2) };
      return { q: tf('A submersible with a clear sphere {D} m wide dives to {z} m in sea water of {r} kg/m³. With the weight of how many tonnes does the water press on the circle that you see from one side? Take g = {g} m/s².', w),
        steps: [tf('Pressure: {r} × {g} × {z} = {p} MPa.', w), tf('Area of the circle: π/4 × {D}² = {A} m².', w), tf('Force: {p} × {A} = {F} MN.', w), tf('As a weight: {F} × 1000 ÷ {g} = {m} t.', w), t('The same force presses on the other side too, so it does not push her along. It squeezes the wall.')], ans: m, dec: 0, unit: 't', tol: 0.012 * m }; },
    // from fresh to salt water
    (R, f) => { const m = R(8, 4, 20, 1), a = 1000, b = R(1025, 1010, 1028, 1), V = rd(m * 1000 / a, 2), L = rd(V * b, 0), d = rd(L - m * 1000, 0), w = { m: f(m, 0), k: f(m * 1000, 0), a: f(a, 0), b: f(b, 0), V: f(V, 2), L: f(L, 0), d: f(d, 0) };
      return { q: tf('A submersible of {m} t hangs still in fresh water ({a} kg/m³). Now she dives in water of {b} kg/m³. How many kilos of extra trim water does she need to hang still again?', w),
        steps: [tf('She pushes {k} ÷ {a} = {V} m³ of water aside.', w), tf('In the salt water that volume weighs {V} × {b} = {L} kg.', w), tf('The lift has grown by {L} − {k} = {d} kg, so she must take in {d} kg of water.', w), t('A loaded ship feels the same: she floats a little higher in the sea than in a river.')], ans: d, dec: 0, unit: 'kg', tol: 1 + 0.005 * d }; },
    // how much trim water
    (R, f) => { const l = R(250, 60, 300, 10), V = R(7.8, 6, 12, 0.1), M = rd(1.025 * V - 1.025 * l / 1000, 2), L = rd(1.025 * V, 3), d = rd((L - M) * 1000, 0), x = rd(d / 1.025, 0), w = { V: f(V, 1), M: f(M, 2), L: f(L, 3), d: f(d, 0), x: f(x, 0), r: f(1.025, 3) };
      return { q: tf('A submersible pushes {V} m³ of sea water aside ({r} t/m³). With her crew and an empty trim tank she weighs {M} t. How many litres of sea water must the trim tank take in to make her hang still?', w),
        steps: [tf('Lift: {V} × {r} = {L} t.', w), tf('Missing weight: {L} − {M} t = {d} kg.', w), tf('One litre of sea water weighs {r} kg: {d} ÷ {r} = {x} litres.', w), t('A visitor who weighs 20 kg more changes the answer. So the pilot asks for everybody\'s weight before the dive.')], ans: x, dec: 0, unit: t('litres'), tol: 3 }; },
    // oxygen for the reserve time
    (R, f) => { const n = R(3, 2, 6, 1), h = R(96, 24, 120, 12), P = R(200, 150, 300, 50), O = rd(n * h * 28.3, 0), x = rd(O / P, 0), w = { n: f(n, 0), h: f(h, 0), P: f(P, 0), O: f(O, 0), x: f(x, 0), u: f(28.3, 1) };
      return { q: tf('A submersible carries {n} people and must keep oxygen for {h} hours. The rules count on {u} litres an hour for each person, at normal pressure. The bottles are filled to {P} bar. How many litres must the bottles hold together?', w),
        steps: [tf('Oxygen: {n} × {h} × {u} = {O} litres at normal pressure.', w), tf('At {P} bar the same gas takes about {P} times less room: {O} ÷ {P} = {x} litres.', w), t('This is a little too simple: a bottle cannot be emptied completely, and gas at high pressure is not perfect. Real craft carry more.')], ans: x, dec: 0, unit: t('litres'), tol: 1 + 0.01 * x }; },
    // how deep a colour goes
    (R, f) => { const j = Math.round(R(0, 0, 4, 1)), C = [[t('red'), 0.35], [t('orange'), 0.245], [t('yellow'), 0.109], [t('green'), 0.0519], [t('blue'), 0.0175]][j], P = R(1, 1, 10, 1), n = rd(Math.log(100 / P), 2), x = rd(n / C[1], 1), w = { c: C[0], K: f(C[1], 4).replace(/0+$/, ''), P: f(P, 0), n: f(n, 2), x: f(x, 1) };
      return { q: tf('In the clearest sea water, light of one colour ({c}) fades with K = {K} per metre. The part that is left at depth z is e^(−K × z). At what depth is {P}% left?', w),
        steps: [tf('{P}% is left when e^(−K × z) = {P} ÷ 100.', w), tf('So K × z = ln(100 ÷ {P}) = {n}.', w), tf('z = {n} ÷ {K} = {x} m.', w), t('Red goes first and blue goes deepest. That is why the deep sea looks blue, and why divers and submersibles carry lamps.')], ans: x, dec: 1, unit: 'm', tol: 0.1 + 0.006 * x }; }
  ];
}
"""

DPL_EX_COUNT = 5

_SL = """<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; flex: 1 1 260px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{dpl.%s.label}}</span><strong style="white-space: nowrap">{{dpl.%s.show}}</strong></span>
<input type="range" min="0" max="300" step="%s" value="{{dpl.%s.value}}" onChange="{{dpl.%s.on}}" style="width: 100%%; height: 28px; accent-color: %s">
</label>"""

DPL_TPL = """<!--SRC:dpl--><sc-if value="{{dpl.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{dpl.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{dpl.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{dpl.intro}}</p>
</div>
@PREP@<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center" role="group" aria-label="{{dpl.waterL}}">
<sc-for list="{{dpl.waters}}" as="sh" hint-placeholder-count="2">
<button onClick="{{sh.pick}}" aria-pressed="{{sh.on}}" style="{{sh.style}}">{{sh.label}}</button>
</sc-for>
<button onClick="{{dpl.drop.pick}}" aria-pressed="{{dpl.drop.on}}" style="{{dpl.drop.style}}">{{dpl.drop.label}}</button>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 14px 28px">
""" + _SL % ('z', 'z', 1, 'z', 'z', '#1F6FB2') + '\n' + _SL % ('l', 'l', 5, 'l', 'l', '#B8441A') + """
</div>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 260px; min-width: 0; max-width: 380px; display: flex; flex-direction: column; gap: 8px">
<svg viewBox="0 0 320 300" role="img" aria-label="{{dpl.pic.label}}" style="display: block; width: 100%; height: auto; border-radius: 10px">
<defs><linearGradient id="dplSea" x1="0" y1="38" x2="0" y2="236" gradientUnits="userSpaceOnUse">
<sc-for list="{{dpl.pic.stops}}" as="sp" hint-placeholder-count="8">
<stop offset="{{sp.o}}" stop-color="{{sp.c}}"></stop>
</sc-for>
</linearGradient></defs>
<rect width="320" height="300" fill="#DCE9EF"></rect><rect y="38" width="320" height="262" fill="url(#dplSea)"></rect><path d="M100 38 q10 -5 20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0" fill="none" stroke="#5B9DB8" stroke-width="2.4"></path><path d="M100 276 Q160 266 220 274 T320 270 V300 H100 Z" fill="#2A3942" stroke="#0B1B27" stroke-width="1.6"></path><rect width="100" height="300" fill="#0B2233"></rect>
<path d="{{dpl.pic.line}}" stroke="#F3F0E8" stroke-width="2" fill="none"></path>
<sc-for list="{{dpl.pic.ticks}}" as="tk" hint-placeholder-count="4">
<text x="52" y="{{tk.ty}}" text-anchor="end" font-size="14" font-weight="600" fill="#F3F0E8">{{tk.s}}</text>
</sc-for>
<circle cx="66" cy="{{dpl.pic.ty}}" r="6" fill="#E2B13C" stroke="#0B2233" stroke-width="1.5"></circle>
<g transform="{{dpl.pic.sub}}" stroke="#0B2233" stroke-width="1.6"><path d="M14 -2 L130 -34 V20 Z" fill="#FFF3C4" fill-opacity=".22" stroke="none"></path><rect x="-40" y="-16" width="34" height="26" rx="5" fill="#E2B13C"></rect><circle cx="14" cy="-3" r="21" fill="#D6EEF4"></circle><path d="M8 12 V2 a5 5 0 0 1 10 0 V12 Z" fill="#D9601E"></path><circle cx="13" cy="-8" r="5" fill="#C99A74"></circle><rect x="-45" y="10" width="84" height="13" rx="6.500" fill="#E2B13C"></rect><path d="M-49 -10 V4" stroke-width="4"></path><path d="M106 -5 Q98 -12 86 -7 L78 -12 V2 L86 -3 Q98 2 106 -5 Z" fill="#E0382E"></path><path d="M106 31 Q98 24 86 29 L78 24 V38 L86 33 Q98 38 106 31 Z" fill="{{dpl.pic.fish}}" stroke="#7F95A3" stroke-width="1"></path></g>
<sc-if value="{{dpl.pic.moves}}" hint-placeholder-val="{{ true }}">
<path d="{{dpl.pic.arrow}}" fill="none" stroke="{{dpl.pic.color}}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"></path>
</sc-if>
</svg>
<p style="margin: 0; font-weight: 700; font-size: 17px; color: #0B2233">{{dpl.word}}</p>
<div style="display: flex; flex-direction: column; gap: 6px" aria-live="polite">
<sc-for list="{{dpl.notes}}" as="nt" hint-placeholder-count="1">
<p style="margin: 0; font-size: 14px; color: #33444F">• {{nt.x}}</p>
</sc-for>
</div>
</div>
<div style="flex: 1 1 300px; min-width: 0; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h3 style="margin: 0; font-size: 15px; color: #0B2233">{{dpl.colL}}</h3>
<sc-for list="{{dpl.bars}}" as="ba" hint-placeholder-count="5">
<div style="display: flex; align-items: center; gap: 10px; font-size: 14px"><span aria-hidden="true" style="{{ba.dot}}"></span><span style="flex: 0 0 66px; color: #33444F">{{ba.n}}</span><span aria-hidden="true" style="flex: 1; height: 10px; border-radius: 5px; background: #ECE6D8"><span style="{{ba.bar}}"></span></span><strong style="flex: 0 0 58px; text-align: right; white-space: nowrap">{{ba.v}}</strong></div>
</sc-for>
</div>
<dl aria-label="{{dpl.resL}}" style="margin: 0; display: flex; flex-direction: column">
<sc-for list="{{dpl.rows}}" as="rs" hint-placeholder-count="7">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><dt style="color: #33444F">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700; white-space: nowrap">{{rs.v}}</dd></div>
</sc-for>
</dl>
</div>
</div>
<div style="background: #F3F0E8; border-radius: 10px; padding: 14px 18px; display: flex; flex-direction: column; gap: 8px">
<h3 style="margin: 0; font-size: 17px; color: #0B2233">{{dpl.derH}}</h3>
<ol style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; color: #33444F; font-size: 15px; line-height: 1.5; max-width: 760px">
<sc-for list="{{dpl.der}}" as="de" hint-placeholder-count="5">
<li>{{de.x}}</li>
</sc-for>
</ol>
</div>
<p style="margin: 0; font-size: 12px; color: #4A5A66">{{dpl.model}}</p>
</section>
</sc-if><!--end SRC:dpl-->"""
