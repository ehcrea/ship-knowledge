"""How it works: ships and the environment (an-environment). MARPOL, waste, ballast water, sulphur, new fuels, CO2 and speed.

FUELS holds the energy (MJ/kg), density (t/m3) and CO2 (t per t of fuel, at the funnel) behind step 5: oil, LNG, methanol and their CO2 from
IMO resolution MEPC.364(79), ammonia and liquid hydrogen from general tables. tools/tests/environment.test.mjs works the labels out again.
"""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install
from lesson_damage import HULL, rect, sea

FUELS = {'oil': (40.2, .97, 3.114), 'lng': (48.0, .45, 2.750), 'met': (19.9, .79, 1.375), 'amm': (18.6, .682, 0), 'hyd': (120.0, .071, 0)}
OK, NO, PALE, WATER = '#3E8E5E', '#9A3A1E', '#F0D9CF', '#5BA3C9'


def chip(x, y, no, tx, ty, d):
    return (f'<g class="ev-pop" style="--d: {d}s"><path d="M{x} {y} L{tx} {ty}" stroke="{N}" stroke-width="2.4"></path><circle cx="{tx}" cy="{ty}" r="6" fill="{CREAM}" stroke="{N}" stroke-width="2.4"></circle>'
            f'<circle cx="{x}" cy="{y}" r="19" fill="{N}"></circle><text x="{x}" y="{y + 6}" text-anchor="middle" class="ev-no">{no}</text></g>')


def puffs(x, y):
    return ''.join(f'<circle cx="{x - i * 26}" cy="{y - i * 7}" r="{9 + i * 4}" fill="#9AA6AD" opacity="{.75 - i * .15:.2f}" class="ev-puff" style="--d: {i * .5}s"></circle>' for i in range(4))


def ship():
    o = [rect(182, -142, 92, 72, CREAM), rect(168, -152, 116, 14, CREAM), rect(196, -178, 24, 26, RUST)]
    o += [rect(200 + i * 20, y, 11, 9, '#9FB3BF', '') for y in (-124, -102) for i in range(4)]
    o += [rect(310 + c * 62, -70 - 26 * (r + 1), 58, 25, (ORANGE, YELLOW, STEEL, GREEN)[(c * 3 + r) % 4], f'stroke="{N}" stroke-width="1.4"') for r in range(2) for c in range(8)]
    o.append(f'<path d="{HULL}" fill="{STEEL}"></path><path d="M112 0 H890 L888 -8 Q925 2 918 32 Q912 58 884 60 H170 Q130 55 118 15 Z" fill="{RUST}"></path>')
    o.append(f'<path d="{HULL}" fill="none" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path>')
    return ''.join(o)


def scene1():
    return (sea(250, 190) + puffs(196, 62) + f'<g transform="translate(0 250)">{ship()}</g>'
            + chip(330, 40, 'VI', 212, 66, .4) + chip(330, 92, 'V', 262, 124, 1) + chip(620, 66, 'III', 580, 140, 1.6)
            + chip(110, 376, 'I', 205, 296, 2.2) + chip(330, 376, 'IV', 262, 262, 2.8) + chip(600, 376, 'II', 640, 296, 3.4))


X0, X3, X12, X9 = 340, 500, 740, 985


def scene2():
    o = [rect(0, 78, 1000, 42, SEA, ''), f'<path d="M0 120 V48 Q120 34 230 58 Q300 74 {X0} 120 Z" fill="#B9C9A0" stroke="{N}" stroke-width="2"></path>']
    o.append(f'<path d="M196 56 L201 16 H213 L218 56 Z" fill="{CREAM}" stroke="{N}" stroke-width="2"></path>' + rect(200, 6, 14, 10, YELLOW))
    o.append(f'<path d="M856 76 H944 L934 94 H864 Z" fill="{STEEL}" stroke="{N}" stroke-width="2"></path>' + rect(866, 56, 20, 20, CREAM) + rect(890, 64, 42, 12, ORANGE))
    o.append(rect(0, 120, 1000, 320, CREAM, '') + f'<path d="M0 120 H1000" stroke="{N}" stroke-width="1.6"></path>')
    for i, x in enumerate((None, X12, X3, X12, X0)):
        y = 146 + i * 58
        o.append(rect(X0, y, X9 - X0, 34, NO if x is None else PALE, f'stroke="{N}" stroke-width="1.4"'))
        if x:
            o.append(f'<g transform="translate({x} {y})"><g class="ev-grow" style="--d: {1.2 + i * .6:.1f}s">' + rect(0, 0, X9 - x, 34, OK, f'stroke="{N}" stroke-width="1.4"') + '</g></g>')
    o.append(''.join(f'<path d="M{x} 62 V426" stroke="{N}" stroke-width="2" stroke-dasharray="6 5"></path>' for x in (X3, X12)))
    return ''.join(o)


def bug(x, y, big, d=None):
    s = f'<ellipse rx="{9 if big else 4}" ry="{6 if big else 3}" fill="{OK}" stroke="{N}" stroke-width="1.2"></ellipse>' + (f'<path d="M-9 0 l-8 -5 v10 z" fill="{OK}" stroke="{N}" stroke-width="1.2"></path>' if big else '')
    cls = '' if d is None else f' class="ev-swim" style="--d: {d:.1f}s"'
    return f'<g transform="translate({x} {y})"><g{cls}>{s}</g></g>'


def scene3():
    pipe = lambda d, w=34: f'<path d="{d}" fill="none" stroke="{N}" stroke-width="{w}"></path><path d="{d}" fill="none" stroke="{WATER}" stroke-width="{w - 6}"></path>'
    o = [rect(0, 84, 130, 356, SEA, ''), f'<path d="M130 60 V440" stroke="{N}" stroke-width="8"></path>']
    o += [pipe('M126 210 H720'), pipe('M300 250 V352 H126', 24), rect(720, 120, 240, 190, CREAM, f'stroke="{N}" stroke-width="4"'), rect(722, 170, 236, 138, WATER, '')]
    o += [rect(248, 140, 104, 130, CREAM, f'stroke="{N}" stroke-width="3"'), f'<path d="' + ' '.join(f'M{264 + i * 12} 152 V258' for i in range(7)) + ' ' + ' '.join(f'M258 {164 + i * 16} H342' for i in range(6)) + f'" stroke="{STEEL}" stroke-width="2"></path>']
    o += [rect(450, 140, 150, 130, '#E4DBF3', f'stroke="{N}" stroke-width="3"')]
    o += [f'<g class="ev-lamp">' + rect(468, y, 114, 12, '#8A5CC2', f'rx="6" stroke="{N}" stroke-width="1.6"') + '</g>' for y in (162, 199, 236)]
    o += [bug(x, y, 1, i * .3) for i, (x, y) in enumerate(((40, 130), (92, 170), (50, 212), (96, 262), (36, 300), (188, 212)))]
    o += [bug(x, y, 0, i * .2) for i, (x, y) in enumerate(((22, 170), (70, 110), (74, 240), (22, 250), (160, 204), (218, 216), (376, 205), (398, 216), (424, 207)))]
    o += [bug(300, 318, 1), bug(236, 352, 1), arrow(200, 352, 150, 352, '', CREAM, 3, 9), arrow(640, 210, 696, 210, '', CREAM, 3, 9)]
    return ''.join(o)


def scene4():
    o = [f'<path d="M40 370 H500" stroke="{N}" stroke-width="3"></path>']
    for i, p in enumerate((3.5, .5, .1)):
        o.append(f'<g transform="translate({70 + i * 155} 370)"><g class="ev-up" style="--d: {.4 + i * .8:.1f}s">' + rect(0, -70 * p, 90, 70 * p, (NO, ORANGE, OK)[i]) + '</g></g>')
    o.append(f'<path d="M560 330 H700" stroke="{N}" stroke-width="44"></path><path d="M560 330 H704" stroke="#8B8580" stroke-width="37"></path>')
    o.append(f'<path d="M700 372 V130 L728 104 V76 H792 V104 L820 130 V372 Z" fill="{CREAM}" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path>')
    o.append(f'<path d="M940 160 H732" stroke="{N}" stroke-width="12"></path><path d="M940 160 H734" stroke="{WATER}" stroke-width="7"></path>')
    o += [f'<path d="M{x} 170 l-9 58 M{x} 170 v60 M{x} 170 l9 58" stroke="{WATER}" stroke-width="3" stroke-dasharray="7 6" class="ev-rain"></path>' for x in (736, 760, 784)]
    o.append(rect(702, 346, 116, 24, WATER, '') + f'<path d="M820 358 H940" stroke="{N}" stroke-width="12"></path><path d="M816 358 H940" stroke="{WATER}" stroke-width="7"></path>')
    o.append(arrow(590, 330, 660, 330, '', CREAM, 3, 10) + arrow(760, 312, 760, 246, '', '#8B8580', 5, 13) + arrow(760, 98, 760, 58, '', OK, 5, 12))
    return ''.join(o)


def volumes():
    a, b, _ = FUELS['oil']
    return [a * b / (q * r) for q, r, _ in FUELS.values()]


def scene5():
    o = [f'<path d="M30 352 H970" stroke="{N}" stroke-width="3"></path>']
    for i, v in enumerate(volumes()):
        x, h = 85 + i * 180, 60 * v
        o.append(f'<g transform="translate({x} 350)"><g class="ev-up" style="--d: {.3 + i * .6:.1f}s">' + rect(0, -h, 110, h, ('#5A4636', '#8CC3DE', '#C9A8D8', '#A9C98B', '#F0D27A')[i], f'rx="8" stroke="{N}" stroke-width="3"') + '</g></g>')
    return ''.join(o)


def scene6():
    o = []
    for i, p in enumerate((90, 73, 81)):
        y = 112 + i * 110
        o.append(rect(40, y, 400, 36, '#FFFFFF', f'stroke="{N}" stroke-width="1.8" stroke-dasharray="6 5"') + f'<g transform="translate(40 {y})"><g class="ev-grow" style="--d: {.4 + i * .8:.1f}s">' + rect(0, 0, 4 * p, 36, (STEEL, ORANGE, OK)[i]) + '</g></g>'
                 + f'<text x="456" y="{y + 27}" class="ev-num">{{{{an.l.ev_q{i + 1}}}}}</text>')
    for i, c in enumerate(('#2E7D4F', '#7DB05A', '#E2B13C', '#D9601E', '#9A3A1E')):
        y, w = 92 + i * 62, 130 + i * 45
        o.append(f'<g class="ev-pop" style="--d: {2.6 + i * .3:.1f}s"><path d="M640 {y} H{640 + w} l22 24 l-22 24 H640 Z" fill="{c}" stroke="{N}" stroke-width="2"></path><text x="660" y="{y + 32}" class="ev-no ev-big">{"ABCDE"[i]}</text></g>')
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    o += [f'<g class="ev-sc ev-s{i + 1}">{f()}</g>' for i, f in enumerate((scene1, scene2, scene3, scene4, scene5, scene6))]
    v = volumes()
    o.append(labels('ev', [
        (360, 48, 'start', 1, .4, 'air'), (360, 100, 'start', 1, 1, 'garb'), (650, 74, 'start', 1, 1.6, 'pack'), (140, 384, 'start', 1, 2.2, 'oil'), (360, 384, 'start', 1, 2.8, 'sew'), (630, 384, 'start', 1, 3.4, 'chem'),
        (X3, 44, 'middle', 2, .3, 'n3'), (X12, 44, 'middle', 2, .6, 'n12'),
        *[(16, 171 + i * 58, 'start', 2, .6 + i * .6, k) for i, k in enumerate(('w1', 'w2', 'w3', 'w4', 'w5'))], ((X0 + X9) // 2, 171, 'middle', 2, .8, 'never'),
        (16, 46, 'start', 3, .3, 'in'), (300, 122, 'middle', 3, 1, 'filt'), (525, 122, 'middle', 3, 1.8, 'uv'), (840, 104, 'middle', 3, 2.6, 'tank'), (330, 360, 'start', 3, 3.2, 'back'),
        (40, 46, 'start', 4, .2, 'sul'), (115, 116, 'middle', 4, .8, 's1'), (270, 326, 'middle', 4, 1.6, 's2'), (425, 354, 'middle', 4, 2.4, 's3'),
        (115, 402, 'middle', 4, .8, 'y1'), (270, 402, 'middle', 4, 1.6, 'y2'), (425, 402, 'middle', 4, 2.4, 'y3'),
        (560, 46, 'start', 4, 2.8, 'scr'), (560, 296, 'start', 4, 3, 'exh'), (835, 142, 'start', 4, 3.4, 'spray'), (835, 340, 'start', 4, 3.8, 'wash'),
        (30, 42, 'start', 5, .2, 'same'),
        *[(140 + i * 180, round(350 - 60 * v[i] - 12), 'middle', 5, .8 + i * .6, 'v_' + k) for i, k in enumerate(FUELS)],
        *[(140 + i * 180, 382, 'middle', 5, .3 + i * .6, 'f_' + k) for i, k in enumerate(FUELS)],
        *[(140 + i * 180, 416, 'middle', 5, 3.4, 'c_' + k) for i, k in enumerate(FUELS)],
        (40, 46, 'start', 6, .2, 'slow'), (40, 100, 'start', 6, .4, 'sp'), (40, 210, 'start', 6, 1.2, 'pw'), (40, 320, 'start', 6, 2, 'fu'), (640, 46, 'start', 6, 2.6, 'rate')],
        {'never': 'ev-wh', **{'c_' + k: 'sm' for k in FUELS}}))
    return wrap_svg(''.join(o))


S = '.an.an-environment'
ST = range(1, 7)
CSS = ''.join([
    step_css(S, 6),
    f'{S} .ev-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .ev-s{i}' for i in ST) + '{opacity:1}',
    f'{S} text.ev-no{{font-size:17px;font-weight:800;fill:#fff;stroke:none}}{S} text.ev-big{{font-size:26px}}{S} text.ev-wh{{fill:#fff;stroke:{NO}}}{S} text.ev-num{{font-size:24px;font-weight:800}}',
    '@keyframes ev-in{from{opacity:0}to{opacity:1}}@keyframes ev-gx{from{transform:scaleX(0)}to{transform:none}}@keyframes ev-gy{from{transform:scaleY(0)}to{transform:none}}',
    '@keyframes ev-sw{50%{transform:translate(7px,-4px)}}@keyframes ev-ra{to{stroke-dashoffset:-26}}@keyframes ev-la{50%{opacity:.55}}@keyframes ev-pf{50%{transform:translate(-8px,-6px)}}',
    ''.join(f'{S}.c{i} .ev-s{i} .ev-{c}{{animation:{a} {t}s var(--d,0s) ease-out both}}' for i in ST for c, a, t in (('pop', 'ev-in', .8), ('grow', 'ev-gx', 1.2), ('up', 'ev-gy', 1.2)) if (i, c) in ((1, 'pop'), (2, 'grow'), (4, 'up'), (5, 'up'), (6, 'grow'), (6, 'pop'))),
    f'{S}.c1 .ev-puff{{animation:ev-pf 4s var(--d,0s) ease-in-out infinite}}{S}.c3 .ev-swim{{animation:ev-sw 3s var(--d,0s) ease-in-out infinite}}{S}.c3 .ev-lamp{{animation:ev-la 2.4s ease-in-out infinite}}{S}.c4 .ev-rain{{animation:ev-ra 1.2s linear infinite}}',
])

ENTRY = """{ id: 'environment', cls: 'an-environment', ms: 12000, words: ['marpol', 'emission-control-area', 'scrubber', 'ballast', 'carbon-intensity'], title: t('Ships and the environment'), steps: [
      [t('One set of rules for all seas'), t('MARPOL is the main world agreement against pollution from ships. It has six parts, called annexes: oil, chemicals in tanks, dangerous goods in packages, sewage, garbage and smoke. Ships under the flag of almost every country must follow it, and inspectors in port check them.')],
      [t('What may go overboard'), t('Plastic: never. Food waste only far from land: 12 nautical miles, or 3 if it is ground small. Untreated sewage must wait for 12 miles too. Bilge water is first cleaned to 15 parts of oil in a million or less. In special areas, such as the Baltic Sea, the rules are stricter. Other waste goes ashore in port.')],
      [t('Stowaways in the ballast'), t('Ballast water carries tiny animals, plants and bacteria from one port to the next. Some push out the local species, like the zebra mussel in the Great Lakes of North America. Since September 2024 almost all ships on international voyages must treat the water, often with a filter and ultraviolet light. Others use chemicals.')],
      [t('Cleaner smoke'), t('Sulphur in fuel becomes a gas that harms the lungs and makes rain acid. Since 2020 fuel may hold at most 0.5% of it, and 0.1% in emission control areas such as the North Sea and the Mediterranean. A ship with a scrubber may burn cheaper fuel with more sulphur, because water washes the smoke. Some ports forbid pumping that water overboard.')],
      [t('New fuels need room'), t('To cut CO₂, ships try other fuels. All of them need bigger tanks for the same energy, even without the insulation. The CO₂ here is only what leaves the funnel. Making ammonia or hydrogen can release a lot of it, unless clean electricity is used. Ammonia is also poisonous, and LNG that escapes unburnt warms the climate strongly.')],
      [t('Slower is cleaner'), t('Sailing 10% slower takes about 27% less power. The trip lasts longer, so about 19% of the fuel and the CO₂ is saved. Most large ships get a rating from A to E each year for the CO₂ they make per tonne they can carry and per mile. After three years with a D, or one with an E, the owner must make a plan to improve.')]] },"""

LAB = {
    'air': 'Smoke', 'garb': 'Garbage', 'pack': 'Goods in packages', 'oil': 'Oil', 'sew': 'Sewage', 'chem': 'Chemicals in tanks',
    'n3': '3 miles', 'n12': '12 miles', 'w1': 'Plastic', 'w2': 'Food waste', 'w3': 'Food waste, ground', 'w4': 'Untreated sewage', 'w5': 'Cleaned bilge water', 'never': 'Never',
    'in': 'Sea water with small life', 'filt': 'Filter', 'uv': 'UV light', 'tank': 'Ballast tank', 'back': 'The filter sends the larger life back',
    'sul': 'Most sulphur allowed in fuel', 's1': '3.5%', 's2': '0.5%', 's3': '0.1%', 'y1': 'Until 2019', 'y2': 'Since 2020', 'y3': 'Control areas',
    'scr': 'Scrubber', 'exh': 'Smoke', 'spray': 'Water in', 'wash': 'Water out',
    'same': 'Tank size for the same energy', 'v_oil': '1', 'v_lng': '1.8', 'v_met': '2.5', 'v_amm': '3.1', 'v_hyd': '4.6',
    'f_oil': 'Fuel oil', 'f_lng': 'LNG', 'f_met': 'Methanol', 'f_amm': 'Ammonia', 'f_hyd': 'Hydrogen',
    'c_oil': 'CO₂: 100%', 'c_lng': 'CO₂: 74%', 'c_met': 'CO₂: 89%', 'c_amm': 'CO₂: 0%', 'c_hyd': 'CO₂: 0%',
    'slow': 'The same trip, 10% slower', 'sp': 'Speed', 'pw': 'Engine power', 'fu': 'Fuel for the trip', 'rate': 'Yearly CO₂ rating', 'q1': '90%', 'q2': '73%', 'q3': '81%'}
LABELS = ', '.join(f"ev_{k}: t('{v}')" for k, v in LAB.items())

if __name__ == '__main__':
    install('environment', 'damage', svg(), CSS, ENTRY, LABELS, 6)
