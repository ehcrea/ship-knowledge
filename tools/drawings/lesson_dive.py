"""'How a submersible dives': six steps with one craft that really goes down and comes up again, and four glossary words.

    python3 tools/drawings/lesson_dive.py      (rerun-safe; then study.py, home.py, tools/build.py)

The craft is the exploration submersible of submersible.py, simplified: 100 units a metre, drawn round the middle of the craft and
moved by the step classes. Checked by tools/tests/dive.test.mjs. The depth lab and the worked examples are in study_dive.py.
"""
import json
import math
import re

from lessonkit import P, N, CREAM, STEEL, ORANGE, YELLOW, RUST, arrow, labels, step_css, wrap_svg, install
from lesson_engine import rect, line
from submersible import person, fish, coral

DEEP = (300, 2.1, 1065)      # depth (m), outside diameter of the sphere (m), force on it as a weight (t)
BAR = ((0, 1), (100, 11), (200, 21), (300, 31))   # depth (m), pressure with the air above it (bar)
SALT = (8, 200)              # weight of the craft (t), extra lift from fresh to salt water (kg)
OXY = 28                     # oxygen for one person (litres an hour, from the IMO guidelines)
W, INK, SKIN = '#FFFFFF', '#1E262B', '#C99A74'
circ = lambda x, y, r, fill, more='': f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" {more}></circle>'
path = lambda d, fill, more='': f'<path d="{d}" fill="{fill}" {more}></path>'
SK = f'stroke="{N}" stroke-width="2.2"'
bub = lambda *q: ''.join(circ(x, y, r, W, 'fill-opacity=".3" stroke="#FFFFFF" stroke-width="1.4"') for x, y, r in q)


def craft():
    """the submersible, 4.6 x 2.5 m, looking to the right; (0, 0) is her middle"""
    g = path('M-196 116 H168', 'none', f'stroke="{INK}" stroke-width="8" stroke-linecap="round"') + line('M-150 112 V60 M-20 112 V60 M120 112 V60', '#3A4650', 6)
    g += rect(-195, -75, 162, 124, YELLOW, 2.4, 20) + line('M-180 -66 H-52', W, 3, 'stroke-opacity=".5"')
    g += rect(-184, -62, 112, 17, '#A9B4BA', 1.8, 8) + rect(-184, -40, 78, 26, INK, 1.8, 6) + rect(-178, -35, 66, 6, '#C9A34E', 1.2, 3)
    g += rect(-184, 4, 82, 15, '#33424D', 1.8, 7) + rect(-184, 24, 82, 15, '#33424D', 1.8, 7)
    g += circ(-62, 10, 25, '#DCE9EF', SK) + '<g class="dv-trim">' + path('M-85.500 13 q12 -5 24 0 t23 0 A24 24 0 0 1 -85.500 13 Z', '#2F7FB0') + '</g>'
    g += line('M-196 -8 H-222', STEEL, 9) + rect(-240, -34, 34, 52, 'none', 2.6, 5) + path('M-224 -8 q-7 -14 0 -23 q7 9 0 23 q7 14 0 23 q-7 -9 0 -23 Z', '#C9A34E', SK)
    g += circ(75, -10, 103, '#CDEAF1', 'fill-opacity=".85"') + rect(-2, 52, 152, 8, '#6B7880', 1.6, 3) + person(98, 26, '#7A9A5A', .95) + person(46, 8, ORANGE, .95)
    g += circ(75, -10, 104, '#DDF3F8', f'fill-opacity=".16" stroke="{N}" stroke-width="3"') + circ(75, -10, 99, 'none', 'stroke="#FFFFFF" stroke-opacity=".6" stroke-width="3"') + path('M-8 -46 Q10 -90 48 -100 Q16 -76 4 -40 Z', W, 'fill-opacity=".6"')
    g += rect(36, -118, 78, 10, STEEL, 2, 3) + path('M42 -118 Q75 -134 108 -118 Z', YELLOW, SK) + line('M172 60 V-60 L166 -92', STEEL, 6) + rect(160, -82, 20, 15, '#FFF3C4', 2, 4) + rect(162, -30, 20, 15, '#FFF3C4', 2, 4)
    # the side float, cut open: the ballast tank, open below
    g += path('M-215 83 Q-211 58 -168 53 H125 Q175 56 190 83 Q175 110 125 113 H-168 Q-211 108 -215 83 Z', YELLOW, f'stroke="{N}" stroke-width="2.6"') + rect(-176, 61, 304, 45, '#EEF6F9', 2)
    g += '<rect class="dv-tank" x="-175" y="62" width="302" height="43" fill="#2F7FB0"></rect>' + rect(-150, 47, 14, 9, '#C2412B', 1.6, 2) + rect(92, 47, 14, 9, '#C2412B', 1.6, 2) + line('M-150 107 h26 M76 107 h26', '#EEF6F9', 5)
    return '<g class="dv-w">' + rect(-14, 110, 78, 20, '#5C6B75', 2.2, 3) + '</g>' + g


def diver(x, y, k):
    return (f'<g transform="translate({x} {y}) scale({k})">' + path('M-62 6 L-98 -5 L-104 8 L-66 13 Z M-60 14 L-94 20 L-94 32 L-60 21 Z', INK, SK) + line('M-64 9 L-14 5 M-62 17 L-14 9', '#2B3B46', 13)
            + path('M-20 -7 Q14 -14 42 -9 Q48 2 40 11 Q10 17 -20 15 Z', '#4A7186', SK) + rect(-14, -21, 48, 14, YELLOW, 2, 7) + line('M36 6 L58 22 L76 16', '#4A7186', 8) + circ(79, 15, 4.5, SKIN, SK)
            + circ(56, -2, 12, '#2B3B46', SK) + rect(58, -8, 12, 11, '#BFE3EE', 2, 4) + '</g>' + bub((x + 98, y - 40, 7), (x + 88, y - 68, 9), (x + 102, y - 98, 6)))


def water():
    """sky, surface and a tall sea; the step classes pull it up as she goes down"""
    g = '<rect width="1000" height="192" fill="#EEF3F5"></rect><rect y="190" width="1000" height="1300" fill="url(#dv-sea)"></rect>'
    g += path('M0 190 ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(21)) + ' V196 H0 Z', '#8FC6D6')
    # the mother ship's stern with its frame and hook
    g += path('M-10 120 H236 L226 214 Q222 232 196 236 H-10 Z', '#2E5470', SK) + path('M-10 210 H227 L226 214 Q222 232 196 236 H-10 Z', RUST) + rect(-10, 40, 92, 80, CREAM, 2.4) + ''.join(rect(8 + i * 24, 58, 14, 14, '#24506A', 1.6, 2) for i in range(3))
    g += line('M206 118 L262 22 H232', N, 13) + line('M206 118 L262 22 H232', ORANGE, 9) + line('M262 24 V72', N, 3) + line('M262 72 q9 5 2 13 q-9 4 -9 -4', N, 4) + line('M96 120 V100 H200 V120', N, 2.4)
    g += ''.join(path(f'M{a} 196 L{b} 196 L{b + c} 640 L{a + c - 60} 640 Z', 'url(#dv-ray)', '') for a, b, c in ((330, 390, 120), (560, 650, 140), (820, 860, 150)))
    g += ''.join(fish(*q) for q in ((80, 392, 1.7, '#E9B94A', 1), (134, 420, 1.4, '#E9B94A', 1), (900, 330, 1.6, '#E07B5A', -1), (930, 560, 1.8, '#7FB3D9', -1), (930, 790, 1.7, '#E9B94A', -1), (966, 816, 1.4, '#E9B94A', -1)))
    return g


def s1():
    return line('M866 158 L650 312', N, 2.4) + circ(650, 312, 5, N)


def s2():
    return bub((400, 130, 8), (412, 96, 6), (398, 70, 9), (640, 128, 7), (652, 92, 9), (636, 64, 6)).join(('<g class="dv-up">', '</g>')) + ''.join(arrow(x, 418, x, 366, 'dv-pulse', '#CFF1FA', 6, 15) for x in (410, 592))


def s3():
    g = arrow(560, 128, 560, 62, 'dv-pulse', '#BDE8F5', 8, 22) + arrow(560, 330, 560, 396, 'dv-pulse', '#FFD27A', 8, 22)
    g += line('M255 214 L470 226', W, 2.4, 'stroke-dasharray="7 7"') + circ(170, 210, 84, '#DCE9EF', f'stroke="{N}" stroke-width="4"')
    g += '<g clip-path="url(#dv-c)"><g class="dv-lev"><rect x="80" y="206" width="180" height="180" fill="#2F7FB0"></rect>' + line('M80 206 q12 -6 24 0 t24 0 t24 0 t24 0 t24 0 t24 0 t24 0', W, 3) + '</g></g>'
    return g + rect(160, 290, 20, 26, STEEL, 2.2) + arrow(150, 350, 150, 322, 'dv-pulse', '#BDE8F5', 5, 12) + arrow(190, 322, 190, 350, 'dv-pulse', '#BDE8F5', 5, 12)


def s4():
    ys = [64, 172, 280, 388]
    g = line('M250 40 V412', W, 3) + ''.join(line(f'M240 {y} h20', W, 3) for y in ys)
    for y, (_, b) in zip(ys, BAR):       # the same air, squeezed: its volume goes with 1 / pressure
        r = 34 / b ** (1 / 3); g += circ(308, y, round(r, 1), '#E07B5A', f'stroke="{W}" stroke-width="2"') + circ(round(308 - r * .35, 1), round(y - r * .35, 1), round(r * .22, 1), W, 'fill-opacity=".7"')
    cx, cy = 530, 190
    g += circ(cx, cy, 84, '#CDEAF1', f'stroke="{N}" stroke-width="3"') + circ(cx, cy, 74, '#EAF7FA', f'stroke="{N}" stroke-width="1.6"') + path(f'M{cx - 54} {cy - 22} Q{cx - 40} {cy - 54} {cx - 12} {cy - 60} Q{cx - 36} {cy - 42} {cx - 42} {cy - 18} Z', W, '')
    for i in range(12):
        a = i * math.pi / 6; c, s = math.cos(a), math.sin(a); g += arrow(cx + 136 * c, cy + 136 * s, cx + 92 * c, cy + 92 * s, 'dv-pulse', '#FFD27A', 4.5, 11)
    bx = 830
    g += path(f'M{bx - 80} {cy - 80} Q{bx} {cy - 34} {bx + 80} {cy - 80} Q{bx + 34} {cy} {bx + 80} {cy + 80} Q{bx} {cy + 34} {bx - 80} {cy + 80} Q{bx - 34} {cy} {bx - 80} {cy - 80} Z', '#CDEAF1', f'stroke="{N}" stroke-width="5" stroke-linejoin="round"') + f'<rect x="{bx - 80}" y="{cy - 80}" width="160" height="160" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-dasharray="7 7"></rect>'
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        for o in (-42, 0, 42):
            x, y = bx + dx * 134 + dy * o, cy + dy * 134 + dx * o; g += arrow(x, y, x - dx * 44, y - dy * 44, 'dv-pulse', '#FFD27A', 4.5, 11)
    return g


def s5():
    g = diver(142, 214, 1.15)
    cx, cy = 510, 196
    g += circ(cx, cy, 158, '#CDEAF1', 'fill-opacity=".92"') + rect(cx - 118, cy + 92, 236, 10, '#6B7880', 2, 4) + person(cx - 62, cy + 66, ORANGE, 1.4) + person(cx + 34, cy + 66, '#7A9A5A', 1.4) + circ(cx, cy, 158, 'none', f'stroke="{N}" stroke-width="5"') + circ(cx, cy, 151, 'none', 'stroke="#FFFFFF" stroke-opacity=".7" stroke-width="4"')
    # oxygen in, and the absorber with its fan
    g += rect(724, 92, 150, 44, '#A9B4BA', 2.6, 20) + rect(706, 106, 20, 16, '#B08D57', 2) + line('M706 114 H624', N, 9) + line('M706 114 H624', '#7FD0E8', 6, 'class="dv-flow" stroke-dasharray="12 8"') + line('M744 102 h96', W, 3, 'stroke-opacity=".7"')
    g += rect(724, 236, 150, 74, CREAM, 2.6, 8) + ''.join(line(f'M{744 + i * 20} 250 V296', '#2F7A5B', 7) for i in range(6))
    for d, c in (('M652 254 H716', '#F0A08A'), ('M716 292 H646', '#7FD0E8')):
        g += line(d, N, 9) + line(d, c, 6, 'class="dv-flow" stroke-dasharray="12 8"')
    return g


def s6():
    g = ''.join(arrow(x, 122, x, 52, 'dv-pulse', '#BDE8F5', 8, 20) for x in (400, 600))
    return g + bub((330, 344, 8), (352, 372, 6), (640, 350, 8), (662, 380, 6), (618, 392, 5)).join(('<g class="dv-up">', '</g>'))


def svg():
    stops = ((0, '#7CC0D0'), (.14, '#3E8FAE'), (.36, '#1C5B80'), (.62, '#0F3A5A'), (1, '#071E33'))
    o = ['<defs><linearGradient id="dv-sea" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{a}" stop-color="{c}"></stop>' for a, c in stops) + '</linearGradient><linearGradient id="dv-ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".16"></stop><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"></stop></linearGradient><clipPath id="dv-c"><circle cx="170" cy="210" r="81"></circle></clipPath></defs>',
         f'<g class="dv-bg">{water()}</g>', f'<g class="dv-sub"><g class="dv-bob">{craft()}</g></g>']
    o += [f'<g class="dv-sc dv-s{i}">{f()}</g>' for i, f in ((1, s1), (2, s2), (3, s3), (4, s4), (5, s5), (6, s6))]
    o.append(labels('dv', [
        (30, 26, 'start', 1, .3, 'ship'), (980, 110, 'end', 1, 1, 'air'), (980, 148, 'end', 1, 1, 'air2'), (980, 420, 'end', 1, 2.2, 'lift1'),
        (700, 50, 'start', 2, .5, 'esc'), (980, 408, 'end', 2, 1.6, 'in'), (24, 408, 'start', 2, 3, 'open'),
        (600, 76, 'start', 3, .4, 'lift'), (600, 398, 'start', 3, 1.2, 'wt'), (24, 60, 'start', 3, 2.2, 'trim'), (24, 96, 'start', 3, 2.2, 'trim2'), (24, 408, 'start', 3, 3, 'inout'),
        *[(226, y + 9, 'end', 4, .3 + i * .5, f'b{i}') for i, y in enumerate((64, 172, 280, 388))], (530, 370, 'middle', 4, 2.4, 'sph'), (530, 406, 'middle', 4, 2.4, 'sph2'), (830, 370, 'middle', 4, 3.2, 'box'), (830, 406, 'middle', 4, 3.2, 'box2'),
        (24, 320, 'start', 5, 2.6, 'div'), (24, 356, 'start', 5, 2.6, 'div2'), (510, 398, 'middle', 5, .3, 'in1'), (984, 72, 'end', 5, 1, 'oxy'), (984, 220, 'end', 5, 1.8, 'co2'),
        (640, 60, 'start', 6, .4, 'w1'), (24, 290, 'start', 6, 1.4, 'w2'), (24, 326, 'start', 6, 1.4, 'w2b'), (560, 420, 'start', 6, 2.4, 'w3')]))
    return wrap_svg(''.join(o))


S = '.an.an-dive'
at = lambda i, x, y, k: f'{S}.c{i} .dv-sub{{transform:translate({x}px,{y}px) scale({k})}}'
CSS = ''.join([
    step_css(S, 6), f'{S} .dv-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .dv-s{i}' for i in range(1, 7)) + '{opacity:1;transition:opacity .8s .5s}',
    ','.join(f'{S} .o{i}' for i in (3, 4, 5, 6)) + '{fill:#fff;stroke:#0B2A42;stroke-width:5px;paint-order:stroke;stroke-linejoin:round}',
    f'{S} .dv-bg,{S} .dv-sub{{transition:transform 2.4s ease-in-out,opacity .6s}}', at(1, 560, 246, .8), at(2, 520, 266, .8), at(3, 560, 230, .8), at(4, 560, 300, .6), at(5, 560, 300, .6), at(6, 500, 226, .8),
    f'{S}.c4 .dv-sub,{S}.c5 .dv-sub{{opacity:0}}', ''.join(f'{S}.c{i} .dv-bg{{transform:translateY(-{y}px)}}' for i, y in ((2, 164), (3, 420), (4, 800), (5, 640), (6, 330))),
    f'{S} .dv-tank{{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(1);transition:transform 4s .6s linear}}{S}.c1 .dv-tank{{transform:scaleY(.06)}}{S}.c6 .dv-tank{{transform:scaleY(.12)}}',
    f'{S}.c1 .dv-bob{{animation:dv-bob 2.6s ease-in-out infinite alternate}}{S}.c3 .dv-bob{{animation:dv-bob 4s ease-in-out infinite alternate}}@keyframes dv-bob{{from{{transform:translateY(-3px)}}to{{transform:translateY(5px)}}}}',
    f'{S}.c6 .dv-bob{{animation:dv-rise 7s ease-out both}}@keyframes dv-rise{{from{{transform:translateY(40px)}}to{{transform:none}}}}{S}.c6 .dv-w{{transform:translate(0,86px) rotate(5deg);animation:dv-drop 3.2s 2.4s ease-in both}}@keyframes dv-drop{{from{{transform:none}}}}',
    f'{S}.c2 .dv-up,{S}.c6 .dv-up{{animation:dv-up 2.2s linear infinite}}@keyframes dv-up{{from{{transform:translateY(26px);opacity:0}}40%{{opacity:1}}to{{transform:translateY(-26px);opacity:.2}}}}',
    f'{S}.c3 .dv-lev{{animation:dv-lev 3.4s ease-in-out infinite alternate}}@keyframes dv-lev{{from{{transform:translateY(34px)}}to{{transform:translateY(-20px)}}}}',
    ','.join(f'{S}.c{i} .dv-pulse' for i in range(2, 7)) + '{animation:dv-pulse 1.4s ease-in-out infinite alternate}@keyframes dv-pulse{from{opacity:.45}to{opacity:1}}',
    f'{S}.c5 .dv-flow{{animation:dv-flow .9s linear infinite}}@keyframes dv-flow{{to{{stroke-dashoffset:-20}}}}',
])

ENTRY = """{ id: 'dive', cls: 'an-dive', ms: 12000, words: ['submersible', 'buoyancy', 'ballast', 'pressure-hull', 'drop-weight', 'decompression'], title: t('How a submersible dives'), steps: [
      [t('Afloat beside the mother ship'), t('A crane lifts the submersible into the water. The ballast tanks in her side floats are full of air, so she floats like a boat, with her hatch above the water. She weighs 8 tonnes, so she pushes 8 tonnes of water aside. That is Archimedes\\' principle, and it holds for every ship. The pilot closes the hatch and checks the radio, the air and the seals.')],
      [t('Letting the water in'), t('The pilot opens valves on top of the ballast tanks. The air escapes, and water comes in through openings below. Now she is a little heavier than the water she pushes aside, and sinks slowly. The openings stay open, so the water inside a tank presses as hard as the water outside. That is why ballast tanks can be light and thin.')],
      [t('Hanging still'), t('Now the small trim tank does the fine work. It takes in a little water, or pumps a little out, until she weighs exactly as much as the water she pushes aside. Then she neither sinks nor rises, and can stop beside a reef. Small thrusters correct the rest. Salt water carries her about 200 kg better than fresh water, so she is trimmed again for every sea.')],
      [t('Under pressure'), t('Every 10 m of water adds about 1 bar. At 300 m the water presses on this 2.1 m sphere with the weight of about 1,065 tonnes. In a sphere that load spreads evenly through the whole wall. A flat wall would bend inwards. That is why people sit in a sphere, or in a tube with round ends. The balls on the left show how the same air is squeezed on the way down.')],
      [t('Breathing at normal pressure'), t('Inside the sphere the pressure stays as it is at the surface. Bottles add oxygen: the rules count on about 28 litres an hour for each person. A fan blows the air through a material that takes up CO₂, because too much of it is dangerous. A diver breathes air as strongly pressed as the water. After a long or deep dive, a diver must come up slowly, with stops. This crew can come straight up.')],
      [t('Always a way up'), t('The pilot pumps out trim water and lets the thrusters push her up. Close to the surface, compressed air blows the ballast tanks empty. And if all power fails, the pilot lets go of a heavy weight, and she floats up by herself. These ways do not depend on each other, so one fault cannot keep her down. If she is caught in a net or a wreck, air for about 96 hours gives helpers time.')]] },"""

LAB = {
    'ship': 'Mother ship', 'air': 'Ballast tanks', 'air2': 'full of air', 'lift1': 'She floats',
    'esc': 'Air escapes', 'in': 'Water comes in', 'open': 'Open below',
    'lift': 'Buoyancy', 'wt': 'Weight', 'trim': 'Trim tank', 'trim2': '(enlarged)', 'inout': 'A little in or out',
    **{f'b{i}': f'{z} m: {b} bar' for i, (z, b) in enumerate(BAR)}, 'sph': 'A sphere shares', 'sph2': 'the load evenly', 'box': 'Flat walls', 'box2': 'bend inwards',
    'div': 'A diver must', 'div2': 'come up slowly', 'in1': 'Normal pressure inside', 'oxy': 'Oxygen in', 'co2': 'CO₂ taken up',
    'w1': '1 Thrusters', 'w2': '2 Air into', 'w2b': 'the tanks', 'w3': '3 Drop the weight'}
LABELS = ', '.join("dv_%s: t('%s')" % (k, v.replace("'", "\\'")) for k, v in LAB.items())

TERMS = [
    ('submersible', 'Submersible', 'A small craft that works under water and needs a mother ship to carry her, lift her in and out and stay near. A submarine can sail by herself.', ['submersible']),
    ('pressure-hull', 'Pressure hull', 'The strong shell of a submarine or submersible that keeps the pressure of the water away from the people inside. The best shape is a sphere.', ['pressure hull']),
    ('drop-weight', 'Drop weight', 'A heavy weight under a submersible that the pilot can let go. Without it she is lighter than the water and floats up, even without power.', ['drop weight']),
    ('decompression', 'Decompression', 'Coming back slowly from high to normal pressure, so that the gas taken up by a diver\'s body can leave it without forming bubbles.', ['decompression']),
]


def glossary():
    """Diving words, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:dive\*/.*?/\*end G:dive\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "%s", term: "%s", def: "%s", kw: %s },' % (i, 'Hull and structure' if i in ('submersible', 'pressure-hull') else 'Safety on board', a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:dive*/\n' + rows + '\n  /*end G:dive*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('dive', 'propeller', svg(), CSS, ENTRY, LABELS, 6)
