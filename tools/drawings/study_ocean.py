"""The dive past eight animals under the lesson 'The ocean below' and its four worked examples, read by study.py.
Depth runs along the tall picture as a square root, so the busy upper water gets room: y = 60 + 1500 * sqrt(z / 4000).
The temperatures are an example of a warm sea; the speed of sound follows Mackenzie (1981). Checked by tools/tests/ocean.test.mjs."""
from lessonkit import N, YELLOW
from lesson_dive import circ, path
from lesson_engine import rect, line
from submersible import fish, coral

OCL_CODE = r"""
// ---------------- the dive past eight animals: light, warmth, pressure and sound down to 4,000 m
const OC = { T: [[0, 25], [50, 25], [200, 17], [500, 9], [1000, 5], [2000, 3], [4000, 2]], S: 35, K: 0.0175, MAX: 4000, SUB: 300 };
// z in m: temperature (°C, an example of a warm sea), pressure of the water (bar), blue light left, speed of sound (m/s)
function oceanAt(z) {
  let T = 2; for (let i = 1; i < OC.T.length; i++) { const [a, x] = OC.T[i - 1], [b, y] = OC.T[i]; if (z <= b) { T = x + (y - x) * (z - a) / (b - a); break; } }
  const c = 1448.96 + 4.591 * T - 0.05304 * T * T + 2.374e-4 * T * T * T + 1.34 * (OC.S - 35) + 0.0163 * z + 1.675e-7 * z * z - 0.01025 * T * (OC.S - 35) - 7.139e-13 * T * z * z * z;
  return { T, bar: 1025 * 9.81 * z / 1e5, light: Math.exp(-OC.K * z), c, zone: z <= 200 ? 0 : z <= 1000 ? 1 : 2 };
}
const oceanY = (z) => 60 + 1500 * Math.sqrt(z / OC.MAX);
// id, depth by day and by night in the picture (m), x
const OC_LIFE = [['turtle', 5, 5, 150], ['reef', 10, 10, 262], ['manta', 40, 40, 170], ['coral', 350, 350, 284], ['lantern', 500, 90, 160], ['jelly', 700, 150, 232], ['angler', 1500, 1500, 170], ['worms', 2500, 2500, 268]];
function oceanLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'ocean') return { on: false };
  const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches, glide = (w) => (still ? '' : ';transition:' + w + ' 1.4s ease-in-out');
  const st = s.ocl, z = st.z, r = oceanAt(z), loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase(), night = st.night;
  const nf = (x, d) => x.toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d }), pc = (x) => (LANG === 'tr' ? '%' + x : x + '%');
  const set = (g) => comp.setState((p) => ({ ocl: Object.assign({}, p.ocl, g) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const X = { turtle: [t('Green turtle'), t('Mostly in shallow water; dives to 44 m were measured near one nesting beach'), t('A grown turtle grazes on seagrass. She breathes air, so she must come up between dives.')],
    reef: [t('Reef fish and corals'), t('From the surface to some tens of metres'), t('Reef corals need clear, sunlit water of at least 18 °C, because tiny algae in them live on light. The fish find food and shelter between the branches.')],
    manta: [t('Reef manta ray'), t('Often near the surface; the deepest dive measured is 672 m'), t('She filters plankton out of the water with her wide mouth. The deep dives were mostly at night, probably to feed.')],
    coral: [t('Cold-water coral'), t('From 39 to more than 3,000 m; large reefs off Norway at 300 to 400 m'), t('It lives without sunlight and catches its food from the current. It grows very slowly, so a reef broken by a trawl net needs a very long time.')],
    lantern: [t('Lanternfish'), t('By day 300 to 1,500 m, at night 10 to 100 m'), t('It rises every evening to feed and goes down again before daylight. Rows of small lights on its belly match the light from above, so hunters below hardly see it.')],
    jelly: [t('Helmet jellyfish'), t('By day in the twilight zone, at night higher up'), t('Sunlight harms its red colour, so it stays in the dark. Down there red looks black. When something touches it, it flashes blue-green.')],
    angler: [t('Deep-sea anglerfish'), t('From 300 to 4,000 m'), t('The female carries a small lamp on a rod in front of her mouth. Bacteria make the light. In the dark it draws prey close.')],
    worms: [t('Giant tube worms'), t('At hot springs, mostly 2,000 to 3,000 m down'), t('They can grow longer than 2 m and have no mouth. Bacteria inside them make food from the chemicals in the hot water.')] };
  const at = (a) => (night ? a[2] : a[1]), sel = OC_LIFE.find((a) => a[0] === st.a), y = oceanY(z), top = Math.min(1280, Math.max(0, y - 160));
  const Z = [[t('Sunlit zone'), t('Here there is enough light for plants, so most of the food in the sea is made here.')], [t('Twilight zone'), t('There is a little blue light, too weak for plants. About 80% of the animals in the open water here can make light themselves.')], [t('Midnight zone'), t('No sunlight at all. Most animals live on marine snow: bits of dead plants and animals that sink down from above, often for weeks.')]][r.zone];
  const go = (a, n) => ({ a: a[0], z: n ? a[2] : a[1] }), card = sel ? X[sel[0]] : null, move = (id) => 'transform:translateY(' + (oceanY(at(OC_LIFE.find((a) => a[0] === id)))).toFixed(1) + 'px)' + glide('transform');
  const blue = z > 1000 ? t('none') : night ? t('none: it is night') : r.light >= 0.0995 ? pc(nf(r.light * 100, 0)) : r.light >= 0.0005 ? pc(nf(r.light * 100, 1)) : '< ' + pc(nf(0.1, 1));
  const rows = [[t('Zone'), Z[0]], [t('Pressure of the water'), nf(r.bar, r.bar < 10 ? 1 : 0) + ' bar'], [t('Temperature'), nf(r.T, 0) + ' °C'], [t('Blue daylight left'), blue], [t('Speed of sound'), nf(r.c, 0) + ' m/s']].map(([a, b]) => ({ k: a, v: b }));
  return { on: true, h: t('Try it: a dive past eight animals'), intro: t('Choose an animal, or move the depth yourself. Then switch to night and see who has moved.'), pickL: t('Animals'), resL: t('Results'), timeL: t('Time of day'),
    animals: OC_LIFE.map((a) => ({ label: X[a[0]][0], on: st.a === a[0] ? 'true' : 'false', style: btn(st.a === a[0]), pick: () => set(go(a, night)) })), hit: Object.fromEntries(OC_LIFE.map((a) => [a[0], () => set(go(a, night))])),
    times: [[false, t('Day')], [true, t('Night')]].map(([n, label]) => ({ label, on: night === n ? 'true' : 'false', style: btn(night === n), pick: () => comp.setState((p) => { const c = OC_LIFE.find((a) => a[0] === p.ocl.a); return { ocl: Object.assign({}, p.ocl, { night: n }, c ? { z: n ? c[2] : c[1] } : {}) }; }) })),
    z: { label: t('Depth in the sea'), show: nf(z, 0) + ' m', value: (100 * Math.sqrt(z / OC.MAX)).toFixed(1), on: (e) => { const v = OC.MAX * Math.pow(+e.target.value / 100, 2), q = v < 100 ? 1 : v < 1000 ? 10 : 50; set({ z: Math.round(v / q) * q, a: null }); } },
    pic: { label: card ? tf('{a} at {z} m.', { a: card[0], z: nf(z, 0) }) : tf('The sea at {z} m: {w}.', { z: nf(z, 0), w: Z[0] }), scroll: 'transform:translateY(' + (-top).toFixed(1) + 'px)' + glide('transform'), dark: 'opacity:' + (night ? '.62' : '0') + glide('opacity'), mark: 'translate(70 ' + y.toFixed(1) + ')', ring: !!sel, rx: sel ? sel[3] : 0, ry: y.toFixed(1), lantern: move('lantern'), jelly: move('jelly'),
      ticks: [0, 10, 50, 100, 200, 500, 1000, 1500, 2000, 3000, 4000].map((d) => ({ y: (oceanY(d) + 5).toFixed(1), s: nf(d, 0) + ' m' })), z1: t('Sunlit zone'), z2: t('Twilight zone'), z3: t('Midnight zone'), sub: t('300 m: our submersible stops here') },
    name: card ? card[0] : Z[0], where: card ? card[1] : '', hasWhere: !!card, text: card ? card[2] : Z[1], rows,
    model: t('The picture is stretched near the surface, and the animals are not to scale. They move about, so each one is drawn at an example depth. The temperature is an example of a warm sea.') };
}
"""

OCL_EX = r"""
function exOcean(id) {
  if (id !== 'ocean') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // depth from an echo
    (R, f) => { const T = R(5.2, 0.4, 12, 0.2), c = 1500, x = rd(c * T, 0), d = rd(c * T / 2, 0), w = { T: f(T, 1), c: f(c, 0), x: f(x, 0), d: f(d, 0) };
      return { q: tf('A research ship sends a pulse of sound to the seabed. The echo is back after {T} s. Sound travels at {c} m/s here. How deep is the sea?', w),
        steps: [tf('Way of the sound: {c} × {T} = {x} m.', w), tf('That is down and up again, so the depth is {x} ÷ 2 = {d} m.', w)], ans: d, dec: 0, unit: 'm', tol: 0.005 * d }; },
    // the speed of sound
    (R, f) => { const T = R(5, 2, 25, 1), Sa = R(35, 33, 38, 1), z = R(1000, 0, 1000, 50), a = rd(4.6 * T - 0.055 * T * T + 0.00029 * T * T * T, 2), b = rd((1.34 - 0.01 * T) * (Sa - 35), 2), p = rd(0.016 * z, 1), x = rd(1449.2 + a + b + p, 1), w = { T: f(T, 0), S: f(Sa, 0), z: f(z, 0), a: f(a, 2), b: f(b, 2), p: f(p, 1), x: f(x, 1), k: f(1449.2, 1) };
      return { q: tf('The water is {T} °C at a depth of {z} m and holds {S} g of salt in a kilogram. How fast is sound there? Use c = 1449.2 + 4.6 T − 0.055 T² + 0.00029 T³ + (1.34 − 0.01 T)(S − 35) + 0.016 z.', w),
        steps: [tf('Warmth: 4.6 T − 0.055 T² + 0.00029 T³ = {a} m/s.', w), tf('Salt: (1.34 − 0.01 T)(S − 35) = {b} m/s.', w), tf('Depth: 0.016 × {z} = {p} m/s.', w), tf('Together: {k} + {a} + {b} + {p} = {x} m/s.', w), t('One degree near 5 °C counts as much as about 250 m of depth. That is why the thermocline bends sound so strongly.')], ans: x, dec: 1, unit: 'm/s', tol: 0.6 }; },
    // which water is heavier
    (R, f) => { const T1 = R(20, 15, 28, 1), S1 = R(36, 35, 36, 0.5), T2 = R(2, 0, 5, 1), S2 = R(35, 34.5, 35, 0.5), a = rd(0.17 * (T1 - T2), 2), b = rd(0.78 * (S1 - S2), 2), x = rd(a - b, 2), w = { T1: f(T1, 0), S1: f(S1, 1), T2: f(T2, 0), S2: f(S2, 1), dT: f(T1 - T2, 0), dS: f(S1 - S2, 1), a: f(a, 2), b: f(b, 2), x: f(x, 2), u: f(0.17, 2), v: f(0.78, 2) };
      return { q: tf('Surface water is {T1} °C with {S1} g of salt in a kilogram. Deep water is {T2} °C with {S2} g. A cubic metre gets about {u} kg heavier for each degree colder, and {v} kg heavier for each gram more salt. How much heavier is a cubic metre of the deep water, without the effect of pressure?', w),
        steps: [tf('Colder: {dT} × {u} = {a} kg heavier.', w), tf('Less salt: {dS} × {v} = {b} kg lighter.', w), tf('Together: {a} − {b} = {x} kg heavier.', w), t('It is only a few kilos on more than a thousand, but enough to keep the ocean in layers. The effect of one degree is smaller in cold water, so this is an average.')], ans: x, dec: 2, unit: 'kg', tol: 0.03 }; },
    // a float that sinks
    (R, f) => { const m = R(25, 18, 40, 1), a = R(1024, 1022, 1026, 1), b = R(1037, 1035, 1038, 1), V1 = rd(m * 1000 / a, 3), V2 = rd(m * 1000 / b, 3), x = rd((V1 - V2) * 1000, 0), w = { m: f(m, 0), a: f(a, 0), b: f(b, 0), V1: f(V1, 3), V2: f(V2, 3), x: f(x, 0) };
      return { q: tf('A float of {m} kg hangs still near the surface, where the water is {a} kg/m³. It must hang still at 2,000 m, where the pressed water is {b} kg/m³. By how many millilitres must its volume shrink?', w),
        steps: [tf('Volume at the surface: {m} × 1000 ÷ {a} = {V1} litres.', w), tf('Volume at 2,000 m: {m} × 1000 ÷ {b} = {V2} litres.', w), tf('Difference: {V1} − {V2} litres = {x} ml.', w), t('The float does this by pumping oil from a rubber bladder outside into its body. The water also squeezes the float itself a little, so in reality the pump has less to do.')], ans: x, dec: 0, unit: 'ml', tol: 3 + 0.01 * x }; }
  ];
}
"""

OCL_EX_COUNT = 4

W = '#FFFFFF'
Y = lambda z: 60 + 1500 * (z / 4000) ** .5
SK = f'stroke="{N}" stroke-width="1.6" stroke-linejoin="round"'
g_at = lambda x, y, inner, k=1: f'<g transform="translate({x} {y:.1f})' + (f' scale({k})' if k != 1 else '') + f'">{inner}</g>'
hit = lambda i, inner: f'<g onClick="{{{{ocl.hit.{i}}}}}" style="cursor: pointer">{inner}</g>'


def turtle():
    return (path('M-20 6 Q-34 14 -40 24 Q-26 24 -12 12 Z M14 8 Q10 26 0 34 Q22 32 28 10 Z', '#6F8F5A', SK) + path('M30 -2 Q40 -14 50 -7 Q55 -1 48 4 Q38 8 30 5 Z', '#8FA86E', SK) + circ(46, -4, 1.7, N) + path('M-34 4 Q-22 -22 6 -20 Q28 -16 34 2 Q16 14 -10 12 Q-26 10 -34 4 Z', '#5E7F4A', SK)
            + line('M-20 -8 L-10 4 L4 4 L12 -8 L4 -19 M-10 4 L-16 11 M4 4 L10 11 M12 -8 L29 -8 M-20 -8 L-27 -7', '#33482A', 1.4))


def manta():
    return path('M34 0 Q26 -8 14 -10 Q0 -34 -40 -40 Q-22 -22 -20 -4 L-62 2 L-20 6 Q-22 22 -40 36 Q0 32 14 11 Q26 9 34 1 Z', '#33424D', SK) + path('M30 -6 Q42 -12 44 -5 Q40 -1 33 -1 Z M30 6 Q42 12 44 6 Q40 2 33 2 Z', '#33424D', SK) + path('M8 -8 Q-2 -20 -18 -26 Q-8 -14 -8 -4 Z M8 8 Q-2 20 -18 25 Q-8 14 -8 5 Z', W, 'fill-opacity=".75"')


def lantern():
    return path('M34 0 Q20 -13 -8 -8 L-24 -3 L-38 -13 Q-34 0 -38 13 L-24 4 Q0 14 34 2 Z', '#8FA3B0', SK) + path('M4 -10 L-6 -20 L-12 -8 Z', '#6F8593', SK) + circ(22, -3, 5, W, SK) + circ(23, -3, 2.6, N) + ''.join(circ(18 - i * 7, 7 - abs(i - 2) * .8, 1.9, '#7FE3F0') for i in range(6))


def jelly():
    return ''.join(line(f'M{x} 6 q{d} 16 0 28 t{d} 22', '#D9604A', 2.2) for x, d in ((-18, -8), (-10, -4), (-2, 4), (7, 5), (15, 9))) + path('M-25 6 Q-24 -34 0 -38 Q24 -34 25 6 Q12 14 0 8 Q-12 14 -25 6 Z', '#B8302A', SK) + path('M-10 2 Q-10 -22 0 -26 Q10 -22 10 2 Z', '#6E1414', 'fill-opacity=".8"') + line('M-24 -2 Q0 8 24 -2', '#7FE3F0', 2.4, 'stroke-dasharray="3 5"')


def angler():
    return (path('M-30 0 L-46 -12 V12 Z', '#4A3B36', SK) + path('M-32 0 Q-22 -28 6 -26 Q26 -22 32 -6 L18 2 L31 10 Q18 26 -6 24 Q-26 20 -32 0 Z', '#5B4943', SK) + path('M32 -6 L18 2 L31 10 L26 -1 Z', '#1B0F0D', SK) + line('M29 -4 l-3 5 M25 -1 l-2 4 M28 8 l-3 -4 M24 5 l-1 -3', W, 1.8)
            + circ(12, -11, 3.6, W, SK) + circ(13, -11, 1.6, N) + line('M4 -26 Q18 -48 40 -36', '#4A3B36', 2.6) + circ(42, -34, 13, '#7FE3F0', 'fill-opacity=".25"') + circ(42, -34, 4.6, '#D9FBFF', SK) + path('M-10 2 q8 4 4 12 q-8 0 -12 -6 Z', '#4A3B36', SK))


def worms():
    o = path('M52 24 Q48 -14 52 -30 L46 -62 H70 L68 -30 Q78 0 82 24 Z', '#6E5F52', SK) + ''.join(circ(58 + d, -74 - i * 17, 8 + i * 4, '#59636A', 'fill-opacity=".7"') for i, d in enumerate((0, 6, -2)))
    for x, h, l in ((-26, 34, -7), (-14, 50, -4), (-2, 40, 1), (10, 54, 4), (22, 36, 8)):
        d = f'M{x} 22 q{l} {-h / 2:g} {l} {-h}'; o += line(d, N, 8) + line(d, '#F1EDE2', 5.4) + path(f'M{x + l - 5} {22 - h} q-4 -13 5 -19 q9 6 5 19 Z', '#D2342B', SK)
    return o


def scene():
    st = ((0, '#7CCBDA'), (.05, '#3E9DBD'), (.16, '#1F6E99'), (.28, '#124468'), (.5, '#081F33'), (1, '#030C15'))
    o = '<defs><linearGradient id="oclSea" x1="0" y1="60" x2="0" y2="1560" gradientUnits="userSpaceOnUse">' + ''.join(f'<stop offset="{a}" stop-color="{c}"></stop>' for a, c in st) + f'</linearGradient><linearGradient id="oclRock" x1="0" y1="130" x2="0" y2="1300" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8B7B63"></stop><stop offset=".6" stop-color="#3A352E"></stop><stop offset="1" stop-color="#2C2925"></stop></linearGradient><linearGradient id="oclN" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#04101C"></stop><stop offset="1" stop-color="#04101C" stop-opacity="0"></stop></linearGradient></defs>'
    o += '<rect width="360" height="1600" fill="#DCE9EF"></rect><rect y="60" width="360" height="1540" fill="url(#oclSea)"></rect>' + path('M70 60 ' + 'q10 -5 20 0 t20 0 ' * 8, 'none', 'stroke="#FFFFFF" stroke-width="2.4"')
    o += ''.join(path(f'M{x} 62 h22 l26 {h} h-60 Z', W, 'fill-opacity=".1"') for x, h in ((110, 250), (180, 320)))
    # food sinking down: marine snow
    o += ''.join(circ(84 + (i * 73) % 232, 560 + i * 58, 1.5, W, 'fill-opacity=".45"') for i in range(17))
    o += path('M360 128 L300 144 Q262 150 226 158 Q270 180 312 196 L330 470 Q300 506 250 520 Q270 536 318 552 L334 900 L326 1210 Q280 1250 214 1272 Q244 1294 310 1312 L322 1480 Q240 1540 70 1560 V1600 H360 Z', 'url(#oclRock)', f'stroke="{N}" stroke-width="2.4"') + line('M344 230 L350 420 M340 600 L348 860 M338 960 L336 1160 M330 1340 L336 1450 M120 1576 H300', N, 1.6, 'stroke-opacity=".35"')
    o += ''.join(line(f'M70 {Y(z):.1f} H360', '#D6EDF3', 1.6, 'stroke-dasharray="7 6" stroke-opacity=".8"') for z in (200, 1000))
    # the deepest point of the submersible
    o += line(f'M70 {Y(300):.1f} H238', YELLOW, 1.6, 'stroke-dasharray="3 5"')
    o += f'<rect class="ocl-dark" y="60" width="360" height="1000" fill="url(#oclN)" style="{{{{ocl.pic.dark}}}}"></rect>'
    tx = lambda x, y, k, c='#FFFFFF', a='start', sz=13: f'<text x="{x}" y="{y:.1f}" text-anchor="{a}" font-size="{sz}" font-weight="600" fill="{c}" stroke="{N}" stroke-width="3" paint-order="stroke" stroke-linejoin="round">{{{{ocl.pic.{k}}}}}</text>'
    o += tx(78, 80, 'z1') + tx(78, Y(200) + 18, 'z2') + tx(78, Y(1000) + 18, 'z3') + tx(78, Y(300) - 6, 'sub', '#F6D77A', sz=11)
    o += hit('turtle', g_at(150, Y(5), turtle(), .8)) + hit('reef', g_at(262, Y(10) + 12, coral(-22, 14, .8, '#E07B5A', 0) + coral(8, 8, .75, '#C77BA8', 1) + coral(38, 4, .8, '#E2B13C', 2) + fish(-8, -26, 1.1, '#E9B94A') + fish(20, -36, 1, '#F08A4A') + fish(40, -24, .9, '#5FA9E0', -1)))
    o += hit('manta', g_at(170, Y(40), manta(), .82)) + hit('coral', g_at(284, Y(350) + 6, coral(-18, 4, .95, '#F1EDE2', 0) + coral(6, -4, 1.05, '#F6D9CF', 0) + coral(26, -8, .85, '#F1EDE2', 0)))
    o += hit('lantern', '<g style="{{ocl.pic.lantern}}">' + g_at(160, 0, lantern() + g_at(-44, 26, lantern(), .6) + g_at(38, 30, lantern(), .5), .9) + '</g>') + hit('jelly', '<g style="{{ocl.pic.jelly}}">' + g_at(232, 0, jelly(), .85) + '</g>')
    o += hit('angler', g_at(170, Y(1500), angler())) + hit('worms', g_at(268, Y(2500) + 4, worms(), .8))
    o += '<sc-if value="{{ocl.pic.ring}}" hint-placeholder-val="{{ true }}">\n<circle cx="{{ocl.pic.rx}}" cy="{{ocl.pic.ry}}" r="50" fill="none" stroke="#F6D77A" stroke-width="2.6" stroke-dasharray="6 5"></circle>\n</sc-if>'
    o += f'<rect width="70" height="1600" fill="{N}"></rect>' + line(' '.join(f'M60 {Y(z):.1f} H70' for z in (0, 10, 50, 100, 200, 500, 1000, 1500, 2000, 3000, 4000)), '#F3F0E8', 2)
    o += '\n<sc-for list="{{ocl.pic.ticks}}" as="tk" hint-placeholder-count="11">\n<text x="56" y="{{tk.y}}" text-anchor="end" font-size="13" font-weight="600" fill="#F3F0E8">{{tk.s}}</text>\n</sc-for>\n'
    return o + '<path d="M0 0 L-11 -7 V7 Z" transform="{{ocl.pic.mark}}" fill="#E2B13C"></path>'


BTNS = lambda lst, lab: f"""<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center" role="group" aria-label="{{{{ocl.{lab}}}}}">
<sc-for list="{{{{ocl.{lst}}}}}" as="sh" hint-placeholder-count="2">
<button onClick="{{{{sh.pick}}}}" aria-pressed="{{{{sh.on}}}}" style="{{{{sh.style}}}}">{{{{sh.label}}}}</button>
</sc-for>
</div>
"""

OCL_TPL = """<!--SRC:ocl--><sc-if value="{{ocl.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{ocl.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{ocl.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{ocl.intro}}</p>
</div>
@PREP@""" + BTNS('animals', 'pickL') + BTNS('times', 'timeL') + """<label style="display: flex; flex-direction: column; gap: 2px; font-size: 14px; color: #0B2233; max-width: 560px">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{ocl.z.label}}</span><strong style="white-space: nowrap">{{ocl.z.show}}</strong></span>
<input type="range" min="0" max="100" step="0.1" value="{{ocl.z.value}}" aria-valuetext="{{ocl.z.show}}" onChange="{{ocl.z.on}}" style="width: 100%; height: 28px; accent-color: #1F6FB2">
</label>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<svg viewBox="0 0 360 320" role="img" aria-label="{{ocl.pic.label}}" style="display: block; flex: 1 1 280px; min-width: 0; max-width: 480px; width: 100%; height: auto; border-radius: 10px">
<g style="{{ocl.pic.scroll}}">""" + scene() + """</g>
</svg>
<div style="flex: 1 1 280px; min-width: 0; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px; min-height: 150px" aria-live="polite">
<h3 style="margin: 0; font-size: 19px; color: #0B2233">{{ocl.name}}</h3>
<sc-if value="{{ocl.hasWhere}}" hint-placeholder-val="{{ true }}">
<p style="margin: 0; font-size: 14px; font-weight: 600; color: #B8441A">{{ocl.where}}</p>
</sc-if>
<p style="margin: 0; color: #33444F">{{ocl.text}}</p>
</div>
<dl aria-label="{{ocl.resL}}" style="margin: 0; display: flex; flex-direction: column">
<sc-for list="{{ocl.rows}}" as="rs" hint-placeholder-count="5">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><dt style="color: #33444F">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700; white-space: nowrap">{{rs.v}}</dd></div>
</sc-for>
</dl>
</div>
</div>
<p style="margin: 0; font-size: 12px; color: #4A5A66">{{ocl.model}}</p>
</section>
</sc-if><!--end SRC:ocl-->"""
