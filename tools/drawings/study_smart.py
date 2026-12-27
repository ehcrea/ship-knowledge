"""The sensor lab under the lesson 'Ships that sail themselves' and its five worked examples, read by study.py.
Own ship and the cargo ship are the situation 'cross-stbd' of study_road.py, read through roadOf(), so the rules are written down only once.
NL.SEE is our own simple model, not a measurement: 0 = nothing, 1 = perhaps, 2 = sure. Checked by tools/tests/smart.test.mjs."""
from lessonkit import N

SNL_CODE = r"""
// ---------------- the sensor lab: what does an autonomous ship know about the sea around her?
const NL = { SENS: ['radar', 'ais', 'cam', 'heat', 'lidar'], WX: ['day', 'night', 'fog', 'rough'],
  // the other things on the water besides the cargo ship of the rules lesson: x, y, heading
  AT: { hidden: [62, 62, 90], boat: [560, 222, 300], box: [208, 214, 20], swimmer: [326, 244, 0] },
  LAND: 'M0,112 C60,104 140,126 180,158 C186,178 150,206 92,210 L0,222 Z',
  // for each thing and each kind of weather: radar, AIS, camera, heat camera, lidar
  SEE: { cargo: { day: [2, 2, 2, 2, 0], night: [2, 2, 2, 2, 0], fog: [2, 2, 0, 0, 0], rough: [2, 2, 2, 2, 0] },
    hidden: { day: [0, 2, 0, 0, 0], night: [0, 2, 0, 0, 0], fog: [0, 2, 0, 0, 0], rough: [0, 2, 0, 0, 0] },
    boat: { day: [1, 0, 2, 1, 0], night: [1, 0, 0, 1, 0], fog: [1, 0, 0, 0, 0], rough: [0, 0, 1, 1, 0] },
    box: { day: [1, 0, 2, 0, 2], night: [1, 0, 0, 0, 2], fog: [1, 0, 1, 0, 1], rough: [0, 0, 1, 0, 1] },
    swimmer: { day: [0, 0, 1, 2, 1], night: [0, 0, 0, 2, 1], fog: [0, 0, 0, 1, 0], rough: [0, 0, 0, 1, 0] } } };
// one sure sighting is enough; two that are only 'perhaps' and agree count as sure as well
function sensAt(wx, on) {
  const out = {}; for (const id of Object.keys(NL.SEE)) { const v = NL.SEE[id][wx].map((x, i) => (on[NL.SENS[i]] ? x : 0)), n = v.filter((x) => x).length, best = Math.max(...v); out[id] = { v, n, s: best === 2 || n >= 2 ? 2 : best }; }
  return out;
}
function sensLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'smart') return { on: false };
  const st = s.snl, r = sensAt(st.w, st.on), S = roadOf().find((x) => x.id === 'cross-stbd'), ids = Object.keys(NL.SEE), sea = st.v === 'sea';
  const set = (f) => () => comp.setState((p) => ({ snl: Object.assign({}, p.snl, f(p.snl)) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const ON = { cargo: t('Cargo ship'), hidden: t('Ship behind the headland'), boat: t('Wooden boat without AIS'), box: t('Lost container, low in the water'), swimmer: t('Person in the water') };
  const SN = { radar: t('Radar'), ais: t('AIS'), cam: t('Camera'), heat: t('Heat camera'), lidar: t('Lidar') }, WN = { day: t('Clear day'), night: t('Night'), fog: t('Thick fog'), rough: t('Rough sea') };
  const dark = st.w === 'night', ink = dark ? '#F3F0E8' : '#0B2233', bg = dark ? '#0E2A3F' : st.w === 'fog' ? '#C3CBCF' : '#C8DBE4', c = (x, y, q) => 'M' + (x - q) + ',' + y + ' a' + q + ',' + q + ' 0 1 0 ' + 2 * q + ',0 a' + q + ',' + q + ' 0 1 0 ' + -2 * q + ',0 Z';
  const HULL = 'M0,-34 C9,-24 10,-14 10,-4 L10,30 L-10,30 L-10,-4 C-10,-14 -9,-24 0,-34 Z', BOAT = 'M0,-16 C8,-6 7,6 5,14 H-5 C-7,6 -8,-6 0,-16 Z', shapes = [], names = [];
  const add = (d, fill, stroke, w, tr, dash) => shapes.push({ d, fill: fill || 'none', stroke: stroke || 'none', w: w || 0, tr: tr || '', dash: dash || 'none' });
  const [ox, oy] = [S.own[1], S.own[2]];
  if (st.on.radar) add(c(ox, oy, 250), '', dark ? '#6FB3E0' : '#1F6FB2', 1.6, '', '3 7'); if (st.on.lidar) add(c(ox, oy, 96), '', dark ? '#7FE0A3' : '#2E7D4F', 2.4, '', '7 6');
  add(NL.LAND, '#C9B27A', '#0B2233', 2);
  const put = (id) => { const p = id === 'cargo' ? S.o[0].slice(1, 4) : NL.AT[id], [x, y, h] = p, k = r[id].s;
    if (!sea && !k) return; const lab = (n, dy, a) => names.push({ x: a === 'start' ? x + 20 : x, y: y + dy, a: a || 'middle', t: n });
    if (!sea && k === 1) { add(c(x, y, 19), '#F7E3A6', '#0B2233', 2, '', '5 5'); names.push({ x, y: y + 7, a: 'middle', t: '?' }); return; }
    const tr = 'translate(' + x + ' ' + y + ') rotate(' + h + ')', edge = dark ? '#F3F0E8' : '#0B2233';
    if (id === 'cargo' || id === 'hidden') { add('M0,-40 V-' + (id === 'cargo' ? 120 : 84) + ' m-6,9 l6,-9 l6,9', '', ink, 2, tr); add(HULL, '#FFFDF8', edge, 2, tr); add('M-7,14 h14 v11 h-14 Z', '#5B7380', '#0B2233', 1.2, tr); }
    if (id === 'boat') add(BOAT, '#C9963A', edge, 2, tr); if (id === 'box') add('M-7,-13 h14 v26 h-14 Z', '#B8441A', edge, 2, tr); if (id === 'swimmer') { add(c(x, y, 6), '#E8B58A', '#0B2233', 1.8); add('M' + (x - 11) + ',' + (y + 12) + ' q11,-13 22,0 Z', '#D9601E', '#0B2233', 1.8); }
    if (sea) add(c(x + (id === 'cargo' ? 34 : 22), y - (id === 'cargo' ? 24 : 18), 8), k === 2 ? '#2E7D4F' : k ? '#E2B13C' : '#B3261E', '#0B2233', 1.6); };
  ids.forEach(put); add(HULL, '#E9A26B', dark ? '#F3F0E8' : '#0B2233', 2, 'translate(' + ox + ' ' + oy + ')'); add('M0,-40 V-104 m-6,9 l6,-9 l6,9', '', ink, 2, 'translate(' + ox + ' ' + oy + ')');
  names.push({ x: ox - 20, y: oy + 26, a: 'end', t: t('Autonomous ship') });
  const L = [t('misses it'), t('not sure'), t('knows it')], CK = ['#B3261E', '#8A5A00', '#2E7D4F'], miss = ids.filter((i) => !r[i].s), doubt = ids.filter((i) => r[i].s === 1), one = ids.filter((i) => r[i].s === 2 && r[i].n === 1).length, crash = !r.cargo.s;
  const k = crash ? 3 : miss.length ? 2 : doubt.length ? 1 : 0;
  const V = [[t('She knows about everything here'), one ? tf('But look at the list: {n} of the 5 are seen by one sensor only. If that one fails, the ship loses them.', { n: one }) : t('And at least two sensors see each of them.')],
    [t('She is not sure'), t('One weak sighting is not enough. She should slow down, look again and ask a person.')],
    [t('She misses something, and does not know it'), t('Only you can see that, because the drawing shows the real sea. On board nobody would notice. That is why she must know which sensors work and how thick the weather is, and slow down in time.')],
    [t('Danger: she does not know about the cargo ship'), t('She keeps going straight ahead. Both ships reach the same place at the same time.')]][k];
  return { on: true, h: t('Try it: what does the ship see?'), intro: t('An autonomous ship meets five things on the water. Choose the weather, then switch sensors off as if they had broken. Which ones can she do without?'),
    wxL: t('Weather'), wx: NL.WX.map((x) => ({ label: WN[x], on: st.w === x ? 'true' : 'false', style: btn(st.w === x), pick: set(() => ({ w: x })) })),
    seL: t('Sensors that work'), se: NL.SENS.map((x) => ({ label: (st.on[x] ? '✓ ' : '✗ ') + SN[x], on: st.on[x] ? 'true' : 'false', style: btn(st.on[x]), pick: set((q) => ({ on: Object.assign({}, q.on, { [x]: !q.on[x] }) })) })),
    viL: t('What the drawing shows'), vi: [['sea', t('The real sea')], ['ship', t('What the ship knows')]].map(([x, l]) => ({ label: l, on: st.v === x ? 'true' : 'false', style: btn(st.v === x), pick: set(() => ({ v: x })) })),
    pic: { label: ids.map((i) => ON[i] + ': ' + L[r[i].s]).join('. ') + '.', bg, ink, halo: dark ? '#0E2A3F' : st.w === 'fog' ? '#C3CBCF' : '#DCE8ED', shapes, names, fog: st.w === 'fog' && sea },
    name: V[0], nameStyle: 'margin:0;font-size:19px;color:' + ['#2E7D4F', '#8A5A00', '#B3261E', '#B3261E'][k], text: V[1],
    rule: crash ? '' : st.w === 'fog' ? t('In fog the ships cannot see each other, so nobody has to hold her course: both sail at a safe speed and take great care (Rule 19).') : t('The cargo ship comes from the right. What do the rules say?') + ' ' + S.opts[S.right] + '. ' + S.why,
    resL: t('Results'), rows: ids.map((i) => ({ k: ON[i], v: L[r[i].s], c: 'margin:0;font-weight:700;white-space:nowrap;color:' + CK[r[i].s], by: r[i].n ? NL.SENS.filter((x, j) => r[i].v[j]).map((x) => SN[x] + (r[i].v[NL.SENS.indexOf(x)] === 1 ? ' (?)' : '')).join(', ') : '–' })),
    key: t('Green dot: she knows it. Yellow: not sure. Red: she misses it. Blue ring: radar, which reaches much further than drawn. Green ring: how far the lidar reaches.'),
    model: t('Our own simple example, not a measurement. Real sensors differ, and distances are not to scale. A question mark means a weak sighting. We count two weak sightings that agree as one sure sighting.') };
}
"""

SNL_EX = r"""
function exSmart(id) {
  if (id !== 'smart') return [];
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
  return [
    // how far she sails before an order arrives
    (R, f) => { const V = R(14, 8, 22, 1), a = R(0.7, 0.1, 1.5, 0.1), b = R(12, 5, 40, 1), v = rd(V * 0.5144, 2), T = rd(2 * a + b, 1), x = rd(v * T, 0), w = { V: f(V, 0), a: f(a, 1), b: f(b, 0), v: f(v, 2), T: f(T, 1), x: f(x, 0), k: f(0.5144, 4), n: f(2, 0) };
      return { q: tf('A ship sails at {V} knots and is steered from shore. A picture takes {a} seconds to reach the shore, and an order takes just as long to come back. The operator needs {b} seconds to understand and decide. How far does the ship sail before she obeys?', w),
        steps: [tf('Speed = {V} × {k} = {v} m/s.', w), tf('Time = {n} × {a} + {b} = {T} seconds.', w), tf('Distance = {v} × {T} = {x} m.', w), t('The person takes far longer than the link. A clear picture on the screen helps more than a faster satellite.')], ans: x, dec: 0, unit: 'm', tol: 1 + 0.01 * x }; },
    // time left to take over
    (R, f) => { const d = R(3, 1, 8, 0.5), A = R(14, 8, 20, 1), B = R(16, 8, 22, 1), h = R(5, 1, 6, 0.5), C = A + B, m = rd(d / C * 60, 1), x = rd(m - h, 1), w = { d: f(d, 1), A: f(A, 0), B: f(B, 0), h: f(h, 1), C: f(C, 0), m: f(m, 1), x: f(x, 1) };
      return { q: tf('Two ships sail straight towards each other at {A} and {B} knots. The autonomous one sees the other at {d} nautical miles and calls her operator, who needs {h} minutes to take over. How many minutes are left until they meet? A negative answer means that it is too late.', w),
        steps: [tf('They come closer at {A} + {B} = {C} knots.', w), tf('Time until they meet = {d} ÷ {C} × 60 = {m} minutes.', w), tf('Left for the operator = {m} − {h} = {x} minutes.', w), t('This is why a ship must be able to do something safe by herself while she waits for a person.')], ans: x, dec: 1, unit: 'min', tol: 0.15 }; },
    // two sensors together
    (R, f) => { const a = R(90, 60, 98, 1), b = R(80, 50, 95, 1), p = 100 - a, q = 100 - b, z = rd(p * q / 100, 2), x = rd(100 - z, 1), w = { a: f(a, 0), b: f(b, 0), p: f(p, 0), q: f(q, 0), z: f(z, 2), x: f(x, 1), n: f(100, 0) };
      return { q: tf('Radar finds a certain small boat in {a} of {n} cases, a camera in {b} of {n}. Suppose that they fail independently of each other. In how many of {n} cases does at least one of them find the boat?', w),
        steps: [tf('Radar misses it in {p} of {n} cases, the camera in {q} of {n}.', w), tf('Both miss it in {p} × {q} ÷ {n} = {z} of {n} cases.', w), tf('At least one finds it in {n} − {z} = {x} cases.', w), t('Be careful: heavy rain bothers both at once. Then they do not fail independently, and the real result is worse.')], ans: x, dec: 1, unit: '', tol: 0.15 }; },
    // how large an object is on a camera picture
    (R, f) => { const l = R(6, 3, 30, 1), d = R(2, 0.5, 5, 0.5), g = R(40, 20, 90, 5), n = R(3840, 1920, 7680, 960), r = rd(d * 1852, 0), u = rd(l / r * 57.3, 3), x = rd(u / g * n, 1), w = { l: f(l, 0), d: f(d, 1), g: f(g, 0), n: f(n, 0), r: f(r, 0), u: f(u, 3), x: f(x, 1), k: f(57.3, 1), M: f(1852, 0) };
      return { q: tf('A boat of {l} m lies across the view at {d} nautical miles. The camera sees {g}° from side to side and has {n} pixels in that direction. How many pixels wide is the boat in the picture?', w),
        steps: [tf('Distance = {d} × {M} = {r} m.', w), tf('Angle = {l} ÷ {r} × {k} = {u}°.', w), tf('Pixels = {u} ÷ {g} × {n} = {x}.', w), t('With only a few pixels a computer can hardly tell a boat from a wave. A camera that zooms in sees more detail, but a smaller part of the sea.')], ans: x, dec: 1, unit: '', tol: 0.2 + 0.02 * x }; },
    // one operator, several ships
    (R, f) => { const n = R(4, 2, 8, 1), a = R(3, 1, 6, 1), m = R(3, 1, 5, 1), z = n * a * m, x = rd(z / 60 * 100, 0), w = { n: f(n, 0), a: f(a, 0), m: f(m, 0), z: f(z, 0), x: f(x, 0) };
      return { q: tf('One operator watches {n} ships. Each gives {a} alarms an hour, and each alarm takes {m} minutes. What part of the hour goes to alarms, in percent?', w),
        steps: [tf('Work in one hour = {n} × {a} × {m} = {z} minutes.', w), tf('Part of the hour = {z} ÷ 60 × 100 = {x}%.', w), x > 100 ? t('More than 100% cannot be done: alarms are left waiting.') : t('It can be done on average. But alarms do not wait their turn: two at once are a problem already.')], ans: x, dec: 0, unit: '%', tol: 1 + 0.005 * x }; }
  ];
}
"""

SNL_EX_COUNT = 5

BTNS = lambda lst, lab: f"""<div style="display: flex; flex-direction: column; gap: 6px">
<span style="font-size: 14px; font-weight: 600; color: #0B2233">{{{{snl.{lab}}}}}</span>
<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center" role="group" aria-label="{{{{snl.{lab}}}}}">
<sc-for list="{{{{snl.{lst}}}}}" as="sh" hint-placeholder-count="4">
<button onClick="{{{{sh.pick}}}}" aria-pressed="{{{{sh.on}}}}" style="{{{{sh.style}}}}">{{{{sh.label}}}}</button>
</sc-for>
</div>
</div>
"""

SNL_TPL = """<!--SRC:snl--><sc-if value="{{snl.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{snl.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{snl.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{snl.intro}}</p>
</div>
@PREP@""" + BTNS('wx', 'wxL') + BTNS('se', 'seL') + BTNS('vi', 'viL') + f"""<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 320px; min-width: 0; max-width: 640px; display: flex; flex-direction: column; gap: 12px">
<svg viewBox="0 0 640 330" role="img" aria-label="{{{{snl.pic.label}}}}" style="display: block; width: 100%; height: auto; border-radius: 12px; border: 1px solid #D6CFBF">
<rect width="640" height="330" fill="{{{{snl.pic.bg}}}}"></rect>
<sc-for list="{{{{snl.pic.shapes}}}}" as="np" hint-placeholder-count="1"><path d="{{{{np.d}}}}" fill="{{{{np.fill}}}}" stroke="{{{{np.stroke}}}}" stroke-width="{{{{np.w}}}}" stroke-dasharray="{{{{np.dash}}}}" transform="{{{{np.tr}}}}" stroke-linejoin="round" stroke-linecap="round"></path></sc-for>
<sc-if value="{{{{snl.pic.fog}}}}" hint-placeholder-val="{{{{ false }}}}"><g fill="#E9EEF0" fill-opacity=".5" pointer-events="none"><ellipse cx="430" cy="110" rx="170" ry="52"></ellipse><ellipse cx="120" cy="80" rx="150" ry="46"></ellipse><ellipse cx="520" cy="230" rx="140" ry="44"></ellipse></g></sc-if>
<sc-for list="{{{{snl.pic.names}}}}" as="nn" hint-placeholder-count="2"><text x="{{{{nn.x}}}}" y="{{{{nn.y}}}}" text-anchor="{{{{nn.a}}}}" fill="{{{{snl.pic.ink}}}}" stroke="{{{{snl.pic.halo}}}}" stroke-width="4" paint-order="stroke" stroke-linejoin="round" style="font: 700 18px Inter, system-ui, sans-serif">{{{{nn.t}}}}</text></sc-for>
</svg>""" + """<p style="margin: 0; font-size: 13px; color: #4A5A66">{{snl.key}}</p>
<div style="display: flex; flex-direction: column; gap: 6px" aria-live="polite">
<h3 style="{{snl.nameStyle}}">{{snl.name}}</h3>
<p style="margin: 0; color: #33444F">{{snl.text}}</p>
<p style="margin: 0; color: #33444F">{{snl.rule}}</p>
</div>
</div>
<dl aria-label="{{snl.resL}}" style="margin: 0; flex: 1 1 280px; min-width: 0; display: flex; flex-direction: column">
<sc-for list="{{snl.rows}}" as="rs" hint-placeholder-count="5">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 8px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><dt style="color: #0B2233; min-width: 0"><strong>{{rs.k}}</strong><br><span style="color: #4A5A66">{{rs.by}}</span></dt><dd style="{{rs.c}}">{{rs.v}}</dd></div>
</sc-for>
</dl>
</div>
<p style="margin: 0; font-size: 12px; color: #4A5A66">{{snl.model}}</p>
</section>
</sc-if><!--end SRC:snl-->"""
