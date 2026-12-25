"""'What would you do?': twelve situations at sea under the lesson 'Lights and rules of the road', seen from above.
Each: mode, own ship and others as [kind, x, y, heading, speed, name], the shapes or lights you see, question, [right, wrong, wrong], why, the way to go.
Headings in degrees from straight up, clockwise; speeds in drawing units a minute. tools/tests/road.test.mjs works out from these numbers
whether they really would collide, from which side the other comes, and so which answer the rules give.
study.py puts the code and the template into Main.dc.html."""

A, B, C, D = 'ship', 'yacht', 'trawler', 'boat'
SIT = [
    # id, mode, own, others, sees, question, options, why, path, the case for the test
    ('cross-stbd', 'day', [A, 260, 280, 0, 40, ''], [[A, 460, 120, 270, 50, 'Cargo ship']], '',
     'You are under engine. A cargo ship comes from your right, and her bearing stays the same. What do you do?',
     ['Turn to starboard and pass behind her', 'Keep your course and speed', 'Turn to port and pass in front of her'],
     'She is on your starboard side, so you give way. Do not pass in front of her if you can avoid it (Rule 15).', 'M260,238 C262,170 330,120 500,62'),
    ('cross-port', 'day', [A, 380, 280, 0, 40, ''], [[A, 180, 120, 90, 50, 'Cargo ship']], '',
     'You are under engine. A cargo ship comes from your left, and her bearing stays the same. What do you do?',
     ['Keep your course and speed, and keep watching her', 'Turn to port and pass behind her', 'Slow down and let her pass in front of you'],
     'You are on her starboard side, so she gives way. She must be able to count on your course and speed (Rules 15 and 17).', 'M380,238 V50'),
    ('head-on', 'day', [A, 318, 280, 0, 35, ''], [[A, 328, 60, 180, 35, 'Cargo ship']], '',
     'A cargo ship under engine comes straight towards you, almost dead ahead. What do you do?',
     ['Turn to starboard', 'Turn to port', 'Keep your course, she gives way'],
     'Both ships turn to starboard and pass port side to port side. If you are not sure that it is head-on, act as if it is (Rule 14).', 'M318,238 C322,190 390,170 400,50'),
    ('overtake', 'day', [A, 318, 285, 0, 50, ''], [[A, 322, 140, 0, 20, 'Slow ship']], '',
     'You are faster than the ship ahead and come up from behind. Who keeps clear?',
     ['You do, until you are well past her', 'She does, because you are faster', 'The one that has the other on her starboard side'],
     'Whoever overtakes keeps clear until she is past and clear, whatever kind of ship she is (Rule 13).', 'M318,242 C312,190 250,190 250,50'),
    ('overtaken', 'day', [A, 300, 150, 0, 20, ''], [[A, 400, 290, 335.6, 60.4, 'Fast ship']], '',
     'A fast ship comes up from behind, on your starboard side. What do you do?',
     ['Keep your course and speed', 'Give way, she is on your starboard side', 'Turn to port to make room for her'],
     'She comes from more than 22.5° behind your beam, so she is overtaking and must keep clear of you (Rule 13).', 'M300,108 V30'),
    ('sail', 'day', [A, 400, 280, 0, 40, ''], [[B, 240, 120, 90, 40, 'Yacht']], '',
     'You are under engine in open water. A yacht under sail comes from your left. What do you do?',
     ['Keep clear of her, for example by passing behind her', 'Keep your course and speed: she comes from your port side', 'Sound two long blasts so that she turns away from you'],
     'Under engine you give way to a sailing vessel, from whichever side she comes (Rule 18).', 'M400,238 C398,180 330,130 200,56'),
    ('motorsail', 'day', [A, 400, 280, 0, 40, ''], [[B, 240, 120, 90, 40, 'Yacht']], 'cone',
     'The same yacht, but now she shows a black cone with its point down. What do you do?',
     ['Keep your course and speed', 'Give way, she has her sails up', 'Stop: she has a problem and needs help'],
     'The cone says that her engine is running too. Then she counts as a power-driven ship, and she has you on her starboard side (Rules 15 and 25).', 'M400,238 V50'),
    ('fishing', 'day', [B, 260, 280, 0, 30, ''], [[C, 160, 130, 90, 20, 'Trawler']], 'cones',
     'You are sailing without an engine. A trawler shows two black cones with their points together. What do you do?',
     ['Keep clear of her: she is fishing', 'Keep your course: sail goes before engine', 'Keep your course: she is at anchor'],
     'A vessel that is fishing with nets or lines that hold her back cannot turn easily. A sailing vessel gives way to her (Rules 18 and 26).', 'M260,238 C256,190 200,140 90,70'),
    ('channel', 'channel', [D, 330, 285, 0, 21, ''], [[A, 200, 180, 90, 26, 'Large ship']], '',
     'You want to cross a narrow channel in a boat of 10 m. A large ship that can sail only in the channel comes from your left. What do you do?',
     ['Wait until she has passed', 'Cross: she has you on her starboard side', 'Cross quickly, just in front of her'],
     'A small boat must not hinder a ship that can sail safely only in the channel, and nobody may cross if that hinders her (Rule 9).', ''),
    ('doubt', 'day', [A, 380, 255, 0, 40, ''], [[A, 290, 165, 90, 40, 'Cargo ship']], '',
     'This ship should give way to you, but she comes closer and does nothing. What do you do first?',
     ['Sound at least five short blasts', 'Sound one long blast and hold on', 'Turn to port, towards her stern'],
     'Five short blasts say that you doubt what she is doing. If she still does nothing, act yourself, but do not turn to port for a ship on your port side (Rules 17 and 34).', ''),
    ('fog', 'fog', [A, 318, 280, 0, 30, ''], [], '',
     'Thick fog. You hear one long blast from somewhere ahead, and there is nothing on the radar yet. What do you do?',
     ['Slow down until you can only just steer', 'Turn to port, away from the sound', 'Keep your speed and sound five short blasts'],
     'You do not know where she is or where she is going. Slow down, stop if you must, and go on with great care until the danger is over (Rule 19).', ''),
    ('nuc', 'night', [A, 318, 285, 0, 40, ''], [['lights', 322, 110, 0, 0, '']], '',
     'At night you see two red lights ahead, one above the other. What do you do?',
     ['Keep well clear: that ship cannot steer', 'Pass close by: it is the port side of a ship', 'Keep your course: that ship is at anchor'],
     'Two red lights in a vertical line mean "not under command": she cannot keep out of your way. A ship at anchor shows white lights (Rules 27 and 30).', 'M318,242 C322,190 410,180 420,50'),
]

ROAD_CODE = r"""
// ---------------- what would you do? situations at sea under the lesson on the rules of the road, drawn from above
function roadBlock(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'lights') return { on: false };
  const L = roadOf(), r = Object.assign({ i: 0, p: [] }, s.road), i = Math.min(r.i, L.length - 1), S = L[i], got = r.p[i], done = got !== undefined && got !== null;
  // handlers can outlive a render, so each change reads the live state
  const set = (f) => () => comp.setState((p) => { const c = Object.assign({ i: 0, p: [] }, p.road); return { road: Object.assign({}, c, f(c)) }; });
  const HULL = 'M0,-34 C9,-24 10,-14 10,-4 L10,30 L-10,30 L-10,-4 C-10,-14 -9,-24 0,-34 Z', BOAT = 'M0,-24 C10,-10 9,8 6,18 H-6 C-9,8 -10,-10 0,-24 Z', c = (x, y, q) => 'M' + (x - q) + ',' + y + ' a' + q + ',' + q + ' 0 1 0 ' + 2 * q + ',0 a' + q + ',' + q + ' 0 1 0 ' + -2 * q + ',0 Z';
  const dark = S.m === 'night', ink = dark ? '#F3F0E8' : '#0B2233', under = [], ships = [], over = [], names = [];
  const add = (to, d, fill, stroke, w, tr, dash) => to.push({ d, fill: fill || 'none', stroke: stroke || 'none', w: w || 0, tr: tr || '', dash: dash || 'none' });
  if (S.m === 'channel') { add(under, 'M0,105 H640 V225 H0 Z', '#9CC0D0'); for (const x of [70, 250, 430, 600]) { add(under, 'M' + (x - 7) + ',94 h14 v18 h-14 Z', '#C62828', '#0B2233', 1.2); add(under, 'M' + x + ',214 l9,20 h-18 Z', '#2E8B57', '#0B2233', 1.2); } }
  if (S.m === 'fog') for (const q of [26, 52, 78, 104]) add(under, 'M' + (330 - q) + ',70 a' + q + ',' + q + ' 0 0 0 ' + 2 * q + ',0', '', '#5B7380', 3, '', '7 7');
  const put = (o, own) => { const [k, x, y, h, v] = o, tr = 'translate(' + x + ' ' + y + ') rotate(' + h + ')', col = own ? '#E9A26B' : '#FFFDF8';
    if (k === 'lights') { add(ships, c(x, y - 14, 8), '#FF4B4B'); add(ships, c(x, y + 10, 8), '#FF4B4B'); return; }
    if (v) add(ships, 'M0,-40 V' + -(40 + v * 1.6) + ' m-6,9 l6,-9 l6,9', '', ink, 2, tr);
    add(ships, k === 'boat' || k === 'yacht' ? BOAT : HULL, col, dark ? '#F3F0E8' : '#0B2233', 2, tr);
    if (k === 'yacht') add(ships, 'M0,-12 C13,-4 15,8 11,20', '', '#B8441A', 3.5, tr);
    if (k === 'trawler') { add(ships, 'M-7,30 L-13,62 M7,30 L13,62', '', '#0B2233', 1.5, tr); add(ships, 'M-13,62 L0,92 L13,62', '', '#0B2233', 1.5, tr, '3 3'); }
    if (k === 'ship' || k === 'trawler') add(ships, k === 'ship' ? 'M-7,14 h14 v11 h-14 Z' : 'M-7,-12 h14 v11 h-14 Z', '#5B7380', '#0B2233', 1.2, tr); };
  S.o.forEach((o) => { put(o); if (o[5]) names.push({ x: o[1] + (o[3] === 90 ? -20 : 24), y: o[3] === 90 || o[3] === 270 ? o[2] - 24 : o[2] + 6, a: o[3] === 90 ? 'middle' : 'start', x1: o[5] }); });
  put(S.own, true); names.push({ x: S.own[1] - 20, y: S.own[2] + 8, a: 'end', x1: t('You') });
  if (done && S.path) add(over, S.path, '', dark ? '#7FE0A3' : '#1F6B3F', 5, '', '11 8');
  const see = S.see ? [{ x: t('You see:') }] : [], K = '#0B1218';
  if (S.see === 'cone') add(over, 'M553,64 h34 l-17,34 Z', K); if (S.see === 'cones') add(over, 'M555,58 h30 l-15,25 Z M570,83 l15,25 h-30 Z', K);
  const n = L.length, dn = r.p.filter((x) => x !== undefined && x !== null).length, ok = L.filter((x, j) => r.p[j] === x.right).length, ABC = 'ABC';
  const opts = S.opts.map((o, oi) => { const isR = oi === S.right, isP = oi === got;
    const look = !done ? 'border:1px solid #B9B09C;background:#FFFFFF;color:#0B2233;' : isR ? 'border:2px solid #2E7D4F;background:#E6F2EA;color:#0B2233;' : isP ? 'border:2px solid #B3261E;background:#FBE9E7;color:#0B2233;' : 'border:1px solid #E2DCCD;background:#FFFFFF;color:#6B7B86;';
    return { label: ABC[oi] + '. ' + o, mark: done && isR ? '✓' : done && isP ? '✗' : '', pressed: isP ? 'true' : 'false', disabled: done ? 'true' : 'false',
      pick: set((k) => { if (k.i !== i || (k.p[i] !== undefined && k.p[i] !== null)) return {}; const p = k.p.slice(); p[i] = oi; return { p }; }),
      style: 'display:flex;align-items:center;gap:10px;justify-content:space-between;text-align:left;min-height:44px;padding:8px 14px;border-radius:10px;font:inherit;font-size:15px;line-height:1.35;' + look + (done ? 'cursor:default;' : '') }; });
  const nav = (off) => 'min-height:44px;padding:0 18px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid #0B2233;' + (off ? 'opacity:.35;cursor:default;background:#FFFDF8;color:#0B2233;' : 'background:#FFFDF8;color:#0B2233;');
  return { on: true, h: t('What would you do?'), intro: t('Twelve situations at sea, seen from above. You steer the orange vessel. Each arrow shows where a vessel is heading: the longer it is, the faster she goes. After your answer, a green line shows a good way to go, if there is one to draw.'),
    n: tf('Situation {n} of {m}', { n: i + 1, m: n }), q: S.q, bg: dark ? '#0E2A3F' : S.m === 'fog' ? '#C3CBCF' : '#C8DBE4', ink, halo: dark ? '#0E2A3F' : S.m === 'fog' ? '#C3CBCF' : '#DCE8ED', under, ships, over, names, see, opts, done,
    res: !done ? '' : got === S.right ? t('Right.') : tf('Not quite: the answer is {a}.', { a: ABC[S.right] }), resStyle: 'margin:0;font-weight:700;color:' + (got === S.right ? '#2E7D4F' : '#B3261E'), why: S.why,
    back: set((k) => ({ i: Math.max(0, k.i - 1) })), next: set((k) => ({ i: Math.min(n - 1, k.i + 1) })), backLabel: t('Previous situation'), nextLabel: t('Next situation'), backStyle: nav(i === 0), nextStyle: nav(i === n - 1), backOff: i === 0 ? 'true' : 'false', nextOff: i === n - 1 ? 'true' : 'false',
    all: dn === n, score: tf('You got {n} of {m} right.', { n: ok, m: n }), retry: set(() => ({ i: 0, p: [] })), retryLabel: t('Try again') };
}
"""

_G = lambda name, v: f'<sc-for list="{{{{road.{name}}}}}" as="{v}" hint-placeholder-count="1"><path d="{{{{{v}.d}}}}" fill="{{{{{v}.fill}}}}" stroke="{{{{{v}.stroke}}}}" stroke-width="{{{{{v}.w}}}}" stroke-dasharray="{{{{{v}.dash}}}}" transform="{{{{{v}.tr}}}}" stroke-linejoin="round" stroke-linecap="round"></path></sc-for>'
ROAD_TPL = ("""<!--SRC:road--><sc-if value="{{road.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{road.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{road.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{road.intro}}</p>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 16px 22px; align-items: flex-start">
<svg viewBox="0 0 640 330" role="img" aria-label="{{road.q}}" style="display: block; flex: 1 1 320px; min-width: 0; max-width: 640px; width: 100%; height: auto; border-radius: 12px; border: 1px solid #D6CFBF">
<rect width="640" height="330" fill="{{road.bg}}"></rect>"""
            + _G('under', 'ru') + _G('over', 'ro') + _G('ships', 'rs') +
            """<sc-for list="{{road.names}}" as="rn" hint-placeholder-count="2"><text x="{{rn.x}}" y="{{rn.y}}" text-anchor="{{rn.a}}" fill="{{road.ink}}" stroke="{{road.halo}}" stroke-width="5" paint-order="stroke" stroke-linejoin="round" style="font: 700 18px Inter, system-ui, sans-serif">{{rn.x1}}</text></sc-for>
<sc-for list="{{road.see}}" as="rv" hint-placeholder-count="1"><text x="570" y="38" text-anchor="middle" fill="{{road.ink}}" style="font: 700 17px Inter, system-ui, sans-serif">{{rv.x}}</text></sc-for>
</svg>
<div style="flex: 1 1 300px; min-width: 0; display: flex; flex-direction: column; gap: 8px">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #B8441A; font-weight: 700">{{road.n}}</p>
<p style="margin: 0; color: #0B2233; font-weight: 600">{{road.q}}</p>
<div role="group" aria-label="{{road.q}}" style="display: flex; flex-direction: column; gap: 6px">
<sc-for list="{{road.opts}}" as="rp" hint-placeholder-count="3">
<button onClick="{{rp.pick}}" aria-pressed="{{rp.pressed}}" aria-disabled="{{rp.disabled}}" style="{{rp.style}}"><span>{{rp.label}}</span><span aria-hidden="true" style="font-weight: 800">{{rp.mark}}</span></button>
</sc-for>
</div>
<div aria-live="polite">
<sc-if value="{{road.done}}" hint-placeholder-val="{{ false }}">
<p style="{{road.resStyle}}">{{road.res}}</p>
<p style="margin: 2px 0 0; color: #33444F">{{road.why}}</p>
</sc-if>
</div>
</div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 10px">
<button onClick="{{road.back}}" aria-disabled="{{road.backOff}}" style="{{road.backStyle}}">{{road.backLabel}}</button>
<button onClick="{{road.next}}" aria-disabled="{{road.nextOff}}" style="{{road.nextStyle}}">{{road.nextLabel}}</button>
</div>
<sc-if value="{{road.all}}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; padding: 12px 16px; background: #F3F0E8; border-radius: 10px">
<p style="margin: 0; font-weight: 800; color: #0B2233" aria-live="polite">{{road.score}}</p>
<button onClick="{{road.retry}}" style="min-height: 44px; padding: 0 16px; border-radius: 999px; border: 1px solid #0B2233; background: #0B2233; color: #F3F0E8; font: inherit; font-size: 14px; font-weight: 600">↻ {{road.retryLabel}}</button>
</div>
</sc-if>
</section>
</sc-if><!--end SRC:road-->""")


def road_js(js, order):
    """roadOf(): the situations as t() literals, the options in their fixed shuffled order."""
    rows = []
    for sid, m, own, oth, see, q, opts, why, path in SIT:
        at = order(q, 3)
        shown = opts[1:at + 1] + [opts[0]] + opts[at + 1:]
        ship = lambda o: '[' + ', '.join([f"'{o[0]}'"] + [str(x) for x in o[1:5]] + [js(o[5]) if o[5] else "''"]) + ']'
        rows.append(f"    {{ id: '{sid}', m: '{m}', own: {ship(own)}, o: [{', '.join(ship(o) for o in oth)}], see: '{see}', path: '{path}', right: {at},\n      q: {js(q)}, opts: [{', '.join(js(o) for o in shown)}], why: {js(why)} }}")
    return 'function roadOf() {\n  return [\n' + ',\n'.join(rows) + '\n  ];\n}\n'
