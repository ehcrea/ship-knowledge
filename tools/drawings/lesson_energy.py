"""'Clean energy on board': nine steps (energy in a tank, batteries, a fuel cell, storing hydrogen, methanol and ammonia, where the fuel comes from,
wind, shore power, which ship) and six glossary words.

    python3 tools/drawings/lesson_energy.py      (rerun-safe; then study.py, home.py, tools/build.py)

Checked by tools/tests/energy.test.mjs. The fuel lab and the worked examples are in study_energy.py. This subject ages: CHECKED is the month the
facts were last looked up (docs/PLAN_NEW_ENERGY.md, section 8, has the sources). Look at them once a year.
"""
import json
import re

from lessonkit import P, N, SKY, SEA, CREAM, STEEL, ORANGE, YELLOW, RUST, arrow, labels, step_css, wrap_svg, install
from lesson_engine import rect, line
from lesson_dive import circ, path, SK

CHECKED = 'December 2026'
OK, WARN, PALE, OIL, BAT, HYD, MET, AMM = '#2E7D4F', '#C98A1B', '#F3F0E8', '#5A4636', '#3E8E5E', '#F0D27A', '#C9A8D8', '#A9C98B'
W = '#FFFFFF'


def sea(y):
    return f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="{y}" width="1000" height="{440 - y}" fill="{SEA}"></rect>' + path(f'M0 {y} ' + 'q12,-5 24,0 t24,0 ' * 21, 'none', 'stroke="#8FB2C4" stroke-width="2"')


def cells(x, y, nx, ny, w=22, h=16, d=.3):
    """A block of battery modules."""
    return ''.join(f'<g class="ce-pop" style="--d:{d + (i + j * nx) * .03:.2f}s">' + rect(x + i * (w + 4), y + j * (h + 4), w, h, BAT, 1.6, 3) + '</g>' for j in range(ny) for i in range(nx))


def hull(x, y, k, body='#2E5470', house=True):
    """A ship seen from the side; y is the waterline, bow to the right."""
    g = path('M-150 -30 H138 L112 22 H-128 Q-150 18 -150 -30 Z', body, SK) + path('M-146 2 H124 L112 22 H-128 Q-142 18 -146 2 Z', RUST, SK)
    if house: g += rect(-140, -78, 54, 48, CREAM, 2) + rect(-134, -70, 42, 9, '#24506A', 1.4, 2) + rect(-124, -98, 18, 20, ORANGE, 2)
    return f'<g transform="translate({x} {y}) scale({k})">{g}</g>'


def cloud(x, y, k=1, c='#8E9CA5', cls='ce-smoke'):
    return f'<g transform="translate({x} {y}) scale({k})"><g class="{cls}">' + path('M-34 14 Q-50 10 -42 -4 Q-40 -20 -20 -18 Q-8 -34 12 -24 Q34 -28 36 -8 Q52 0 38 14 Z', c, SK) + '</g></g>'


def chip(kind, y=12, x=752):
    return f'<rect x="{x}" y="{y}" width="236" height="40" rx="20" fill="{OK if kind == "use" else WARN}" stroke="{N}" stroke-width="2"></rect>'


def h2(x, y, r=11, c=W):
    return circ(x - r * .75, y, r, c, SK) + circ(x + r * .75, y, r, c, SK)


def s1():
    g = rect(0, 0, 1000, 440, PALE, 0)
    # one litre of fuel oil against the battery that does the same work at the propeller
    g += path('M96 158 h48 v26 q26 12 26 40 v104 q0 12 -12 12 h-76 q-12 0 -12 -12 v-104 q0 -28 26 -40 Z', '#EAF3F6', f'stroke="{N}" stroke-width="3"') + path('M74 236 h92 v90 q0 10 -10 10 h-72 q-10 0 -10 -10 Z', OIL)
    g += line('M204 252 h34 M204 270 h34', N, 5) + cells(272, 142, 8, 10, 22, 16, .8)
    g += line('M520 40 V410', '#C9BFA8', 2, 'stroke-dasharray="6 7"')
    # two needs
    g += f'<rect x="540" y="172" width="460" height="22" fill="{SEA}"></rect><rect x="540" y="382" width="460" height="30" fill="{SEA}"></rect>'
    g += hull(622, 172, .34) + line('M690 166 H930', N, 2.4, 'stroke-dasharray="7 7"') + rect(940, 146, 40, 26, '#7FA36B', 2)
    g += '<g transform="translate(684 382) scale(.76)">' + path('M-146 -44 H150 L122 24 H-124 Q-146 18 -146 -44 Z', '#2E5470', SK) + ''.join(rect(-92 + i * 25, -44 - 19 * (3 + (i * 2) % 3 // 2), 23, 19 * (3 + (i * 2) % 3 // 2), ('#D9601E', '#5E7F6A', '#8CC3DE', '#E2B13C')[i % 4], 1.6) for i in range(8)) + rect(-138, -112, 34, 68, CREAM, 2) + '</g>'
    return g


def s2():
    g = sea(312) + rect(0, 250, 128, 190, '#B9B2A2', 2.4) + line('M0 262 H126', N, 2)
    g += rect(70, 92, 30, 158, STEEL, 2.4, 4) + line('M100 116 H212 V166', STEEL, 10) + line('M100 116 H212 V166', '#FFE08A', 4, 'class="ce-flow" stroke-dasharray="10 12"') + rect(200, 160, 24, 24, YELLOW, 2.4, 4)
    g += path('M150 236 H936 L890 356 H214 Q166 350 150 236 Z', '#DCE6EA', f'stroke="{N}" stroke-width="3" stroke-linejoin="round"') + path('M204 236 V184 H820 L846 236 Z', CREAM, SK) + ''.join(rect(240 + i * 62, 198, 40, 18, '#24506A', 1.6, 3) for i in range(9))
    g += line('M212 184 V276 H300', '#C98A1B', 5) + cells(304, 256, 12, 4, 22, 14, .8) + line('M622 292 H700', '#C98A1B', 5, '') + line('M622 292 H700', '#FFE08A', 3, 'class="ce-flow" stroke-dasharray="10 12"')
    g += rect(702, 262, 92, 58, '#5FA9C4', 2.6, 12) + line('M722 262 v58 M740 262 v58 M758 262 v58 M776 262 v58', N, 1.6) + line('M794 292 H852 V372', STEEL, 9)
    return g + '<g transform="translate(852 384)"><g class="ce-spin">' + path('M0 0 Q-10 -30 0 -40 Q12 -28 0 0 Q30 10 40 0 Q28 -12 0 0 Q10 30 0 40 Q-12 28 0 0 Q-30 -10 -40 0 Q-28 12 0 0', '#C9963A', SK) + circ(0, 0, 8, '#C9963A', SK) + '</g></g>'


def s3():
    g = rect(0, 0, 1000, 440, PALE, 0) + rect(300, 150, 130, 230, '#DCE6EA', 3, 6) + rect(570, 150, 130, 230, '#DCE6EA', 3, 6) + rect(430, 150, 34, 230, STEEL, 3) + rect(536, 150, 34, 230, STEEL, 3) + rect(464, 150, 72, 230, '#F7E3A6', 3)
    # wire over the top with a motor in it
    g += line('M447 150 V94 H553 V150', '#C98A1B', 6) + line('M447 150 V94 H553 V150', '#FFE08A', 3.4, 'class="ce-flow" stroke-dasharray="8 14"') + circ(500, 94, 27, '#5FA9C4', f'stroke="{N}" stroke-width="3"') + '<text x="500" y="102" text-anchor="middle">M</text>'
    g += line('M60 214 H300', '#E9D9A0', 26) + line('M700 214 H940', '#BFDDE8', 26) + line('M640 380 V424', '#8CC6DA', 20)
    g += ''.join(f'<g class="ce-in" style="--d:{i * 1.1:g}s">' + h2(100, 214) + '</g>' for i in range(3)) + ''.join(f'<g class="ce-out" style="--d:{i * 1.1:g}s">' + circ(890, 214, 12, '#D9604A', SK) + circ(908, 214, 12, '#D9604A', SK) + '</g>' for i in range(3))
    g += ''.join(f'<g class="ce-pro" style="--d:{i * .55:g}s">' + circ(450, 240 + i * 34, 9, W, SK) + line(f'M{446} {240 + i * 34} h8 M450 {236 + i * 34} v8', RUST, 2) + '</g>' for i in range(4))
    return g + ''.join(f'<g class="ce-drop" style="--d:{i * .9:g}s">' + path('M640 330 q-14 20 0 28 q14 -8 0 -28 Z', '#3E9DBD', SK) + '</g>' for i in range(2))


def s4():
    g = sea(396) + path('M0 330 H1000 V396 H0 Z', '#2E5470', SK) + line('M0 330 H1000', N, 4)
    # gas in long steel bottles
    g += rect(40, 172, 330, 158, 'none', 5, 4) + ''.join(rect(54, 182 + i * 37, 300, 30, '#D9601E' if i % 2 else '#E98A4A', 2, 15) for i in range(4))
    # liquid: a tank in a tank, with vacuum between
    g += rect(452, 150, 396, 164, '#DCE6EA', 3, 82) + rect(478, 174, 344, 116, W, 2.6, 58) + '<clipPath id="ce-t"><rect x="480" y="176" width="340" height="112" rx="56"></rect></clipPath><rect x="478" y="216" width="344" height="76" fill="#A9DCEB" clip-path="url(#ce-t)"></rect>' + path('M520 314 l-14 16 h50 l-10 -16 Z M750 314 l-10 16 h50 l-14 -16 Z', STEEL, SK)
    g += line('M800 156 V104 H914 V330', STEEL, 9) + line('M914 104 V62', STEEL, 9) + ''.join(f'<g class="ce-up" style="--d:{i * .8:g}s">' + h2(914, 74, 6) + '</g>' for i in range(3))
    return g + ''.join(f'<g class="ce-fizz" style="--d:{i * .5:g}s">' + circ(540 + i * 48, 238, 4, W) + '</g>' for i in range(6))


def s5():
    g = rect(0, 0, 1000, 440, PALE, 0) + line('M500 20 V424', '#C9BFA8', 2, 'stroke-dasharray="6 7"')
    # methanol in the ship's own tank, with an empty space round it
    g += rect(60, 214, 330, 150, '#EEF3F5', 3, 4) + rect(84, 236, 282, 106, W, 3, 4) + f'<rect x="86" y="262" width="278" height="78" fill="{MET}"></rect>' + line('M86 262 ' + 'q9 -5 18 0 t18 0 ' * 7, N, 1.6)
    g += rect(412, 262, 48, 102, ORANGE, 2.6, 3) + cloud(434, 208, .8)
    # ammonia, cold, in a tank of its own
    g += rect(540, 204, 330, 160, '#DCE6EA', 3, 80) + '<clipPath id="ce-a"><rect x="556" y="220" width="298" height="128" rx="64"></rect></clipPath><rect x="556" y="220" width="298" height="128" rx="64" fill="#fff" stroke="#0B2233" stroke-width="2.6"></rect>' + f'<rect x="556" y="266" width="298" height="82" fill="{AMM}" clip-path="url(#ce-a)"></rect>'
    g += rect(900, 262, 48, 102, ORANGE, 2.6, 3) + '<g transform="translate(705 304)">' + path('M0 -34 L38 30 H-38 Z', YELLOW, f'stroke="{N}" stroke-width="3" stroke-linejoin="round"') + line('M0 -12 V10', N, 6) + circ(0, 21, 3.6, N) + '</g>'
    return g


def s6():
    g = rect(0, 0, 1000, 440, PALE, 0) + line('M20 222 H560 M584 24 V420', '#C9BFA8', 2, 'stroke-dasharray="6 7"')
    # from natural gas
    g += line('M34 150 H150', '#8E9CA5', 16) + line('M34 150 H150', '#F0D27A', 6, 'class="ce-flow" stroke-dasharray="10 12"') + path('M150 186 V110 L190 88 V110 L230 88 V110 L270 88 V186 Z', '#A9B4BA', SK) + rect(238, 50, 18, 54, '#8E9CA5', 2) + cloud(320, 62, 1.05, '#6D7A83') + line('M270 150 H400', '#E9D9A0', 16) + arrow(400, 150, 436, 150, '', N, 4, 13) + circ(490, 148, 40, HYD, SK) + h2(490, 148, 12)
    # from clean electricity
    g += line('M84 412 V332', STEEL, 9) + f'<g transform="translate(84 332)"><g class="ce-spin ce-slow">' + ''.join(f'<path d="M0 0 Q9 -22 2 -58 Q-7 -24 0 0 Z" transform="rotate({a})" fill="#FFFFFF" stroke="{N}" stroke-width="2"></path>' for a in (0, 120, 240)) + '</g></g>' + circ(84, 332, 7, STEEL, SK)
    g += line('M104 372 H226', '#C98A1B', 6) + line('M104 372 H226', '#FFE08A', 3.4, 'class="ce-flow" stroke-dasharray="10 12"') + rect(226, 316, 92, 84, '#BFDDE8', 2.6, 6) + line('M252 330 v56 M292 330 v56', N, 5) + ''.join(circ(262 + (i % 3) * 8, 380 - i * 9, 3, W, SK) for i in range(5)) + line('M318 360 H400', '#E9D9A0', 16) + arrow(400, 360, 436, 360, '', N, 4, 13) + circ(490, 358, 40, HYD, SK) + h2(490, 358, 12)
    # what is left of 100 units at the propeller
    for i, (v, c) in enumerate(((100, YELLOW), (85, BAT), (25, HYD))):
        y = 116 + i * 112; g += rect(612, y, 300, 34, W, 1.8, 0, 'stroke-dasharray="6 5"') + f'<g class="ce-grow" style="--d:{.4 + i * .7:.1f}s"><rect x="612" y="{y}" width="{3 * v}" height="34" fill="{c}" stroke="{N}" stroke-width="2.4"></rect></g>'
    return g


def s7():
    g = sea(330) + path('M36 256 H560 L520 372 H96 Q46 360 36 256 Z', '#2E5470', SK) + path('M50 326 H536 L520 372 H96 Q62 364 50 326 Z', RUST, SK) + rect(56, 176, 74, 80, CREAM, 2.4) + rect(64, 188, 58, 14, '#24506A', 1.6, 3) + rect(82, 146, 22, 30, ORANGE, 2.2)
    for x in (236, 420):
        g += rect(x - 10, 248, 72, 10, STEEL, 2) + rect(x, 92, 52, 156, '#F1EDE2', 2.6, 4) + f'<rect class="ce-band" x="{x + 2}" y="150" width="50" height="30" fill="{ORANGE}"></rect>' + rect(x - 8, 82, 68, 12, W, 2.6, 5) + path(f'M{x + 2} 68 q24 -16 48 0', 'none', f'stroke="{N}" stroke-width="3"') + line(f'M{x + 50} 68 l-3 -11 M{x + 50} 68 l-12 1', N, 3)
    # the cylinder from above: wind from below, faster on one side
    g += rect(600, 66, 388, 356, '#0F3A5A', 2.4, 12)
    g += '<g transform="translate(1588 0) scale(-1 1)">'   # mirrored, so that the pull points the way her bow does
    for i, d in enumerate(('M650 410 C650 330 690 300 716 236 C736 180 690 130 676 82', 'M700 410 C704 350 730 316 732 246 C732 190 720 130 716 82', 'M892 410 C890 340 876 310 868 246 C864 190 826 130 806 82', 'M950 410 C948 340 930 300 912 246 C896 190 868 130 852 82')):
        g += line(d, '#9ADBEB', 4, f'class="ce-flow{" ce-fast" if i < 2 else ""}" stroke-dasharray="16 12"')
    g += circ(800, 246, 46, '#F1EDE2', f'stroke="{N}" stroke-width="3"') + '<g transform="translate(800 246)"><g class="ce-spin">' + line('M0 0 V-40', ORANGE, 7) + '</g></g>' + circ(800, 246, 6, N)
    return g + arrow(752, 246, 628, 246, 'ce-pulse', YELLOW, 11, 28) + '</g>'


def s8():
    g = sea(340) + rect(0, 296, 380, 144, '#B9B2A2', 2.4)
    for i, (x, h, c) in enumerate(((16, 120, '#E8B58A'), (92, 156, '#D9C7A0'), (172, 104, '#C9A8A0'))):
        g += rect(x, 296 - h, 70, h, c, 2.4) + path(f'M{x - 6} {296 - h} l41 -34 l41 34 Z', RUST, SK) + ''.join(rect(x + 12 + a * 28, 296 - h + 16 + b * 36, 16, 20, '#FFE9A8', 1.6) for a in range(2) for b in range(2))
    g += path('M420 226 H968 V390 H470 Q428 380 420 226 Z', '#F6F4EE', f'stroke="{N}" stroke-width="3" stroke-linejoin="round"') + path('M452 346 H968 V390 H470 Q458 382 452 346 Z', RUST, SK) + path('M500 226 V172 H968 V226 Z M560 172 V122 H968 V172 Z', W, SK)
    g += ''.join(rect(520 + i * 50, 190, 30, 20, '#24506A', 1.6, 3) for i in range(9)) + ''.join(rect(580 + i * 50, 138, 30, 20, '#24506A', 1.6, 3) for i in range(8)) + rect(800, 70, 60, 52, ORANGE, 2.6, 4)
    g += rect(300, 206, 58, 90, STEEL, 2.6, 5) + path('M334 218 l-16 28 h12 l-6 24 l18 -32 h-12 Z', YELLOW, SK) + line('M358 256 Q396 312 440 268', '#C98A1B', 9) + line('M358 256 Q396 312 440 268', '#FFE08A', 4, 'class="ce-flow" stroke-dasharray="10 12"') + rect(436, 256, 26, 24, YELLOW, 2.4, 4)
    return g


def s9():
    g = rect(0, 0, 1000, 440, PALE, 0) + ''.join(f'<rect y="{y}" width="1000" height="26" fill="{SEA}"></rect>' for y in (112, 254, 396)) + hull(400, 112, .42) + hull(400, 254, .62)
    g += '<g transform="translate(400 396) scale(.8)">' + path('M-176 -48 H180 L150 22 H-150 Q-176 16 -176 -48 Z', '#2E5470', SK) + ''.join(rect(-110 + i * 27, -48 - 20 * (2 + i % 2), 25, 20 * (2 + i % 2), ('#D9601E', '#5E7F6A', '#8CC3DE', '#E2B13C')[i % 4], 1.6) for i in range(9)) + rect(-164, -112, 36, 64, CREAM, 2) + '</g>'
    ico = lambda x, y, c, t: rect(x, y, 66, 50, c, 2.6, 8) + t
    g += cells(560, 58, 5, 3, 22, 14, .4)
    g += cells(560, 200, 5, 3, 22, 14, 1.2) + ico(706, 202, HYD, h2(739, 227, 11))
    g += ico(560, 344, MET, path('M593 354 q-15 20 0 30 q15 -10 0 -30 Z', W, SK)) + ico(640, 344, AMM, path('M673 354 q-15 20 0 30 q15 -10 0 -30 Z', W, SK)) + rect(734, 326, 26, 68, '#F1EDE2', 2.6, 3) + rect(729, 320, 36, 8, W, 2.2, 3) + f'<rect x="735" y="350" width="24" height="14" fill="{ORANGE}"></rect>'
    return g


def svg():
    o = [f'<g class="ce-sc ce-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9), 1)]
    o += [f'<g class="o{s}" style="--d:.2s">{chip(k, *a)}</g>' for s, k, *a in ((2, 'use'), (3, 'new'), (4, 'new'), (5, 'use', 60, 140), (5, 'new', 60, 620), (7, 'use'), (8, 'use'))]
    C = lambda st, k, x=870, y=39: (x, y, 'middle', st, .2, k)
    o.append(labels('ce', [
        (120, 388, 'middle', 1, .3, 'litre'), (376, 388, 'middle', 1, 1.2, 'batt'), (376, 422, 'middle', 1, 1.2, 'batt2'), (252, 60, 'middle', 1, .3, 'same'), (252, 96, 'middle', 1, .3, 'same2'), (556, 60, 'start', 1, 2, 'cross'), (556, 98, 'start', 1, 2, 'cross2'), (556, 232, 'start', 1, 2.8, 'ocean'), (556, 268, 'start', 1, 2.8, 'ocean2'),
        C(2, 'use2'), (30, 66, 'start', 2, .4, 'shore'), (460, 408, 'middle', 2, 1.2, 'cells'), (748, 408, 'middle', 2, 2, 'motor'),
        C(3, 'new3'), (60, 176, 'start', 3, .5, 'h2'), (940, 176, 'end', 3, 1, 'o2'), (420, 84, 'end', 3, 1.8, 'elec'), (500, 420, 'middle', 3, 2.4, 'mem'), (672, 420, 'start', 3, 3, 'water'),
        C(4, 'new4'), (40, 100, 'start', 4, .4, 'gas'), (40, 138, 'start', 4, .4, 'gas2'), (470, 100, 'start', 4, 1.4, 'liq'), (470, 136, 'start', 4, 1.4, 'liq2'), (590, 366, 'middle', 4, 2.2, 'vac'), (984, 366, 'end', 4, 3, 'vent'),
        C(5, 'use5', 258, 87), C(5, 'new5', 738, 87), (258, 40, 'middle', 5, .2, 'met'), (738, 40, 'middle', 5, 1.4, 'amm'), (60, 194, 'start', 5, .8, 'gap'), (225, 400, 'middle', 5, 1.1, 'normal'), (705, 176, 'middle', 5, 2, 'toxic'), (705, 400, 'middle', 5, 2.3, 'cold'), (434, 160, 'middle', 5, .8, 'co2'),
        (24, 40, 'start', 6, .3, 'fg'), (24, 258, 'start', 6, 1, 'fe'), (322, 122, 'middle', 6, .8, 'co2b'), (612, 50, 'start', 6, .3, 'left'), (612, 104, 'start', 6, .5, 'l1'), (612, 216, 'start', 6, 1.2, 'l2'), (612, 328, 'start', 6, 1.9, 'l3'), (924, 142, 'start', 6, .8, 'n1'), (924, 254, 'start', 6, 1.5, 'n2'), (924, 366, 'start', 6, 2.2, 'n3'),
        C(7, 'use7'), (340, 48, 'middle', 7, .5, 'rot'), (290, 418, 'middle', 7, 3, 'save'), (624, 104, 'start', 7, 1.4, 'above'), (966, 304, 'end', 7, 2.2, 'pull'), (794, 406, 'middle', 7, 1.8, 'wind'),
        C(8, 'use8'), (20, 60, 'start', 8, .4, 'quiet'), (20, 96, 'start', 8, .4, 'quiet2'), (206, 352, 'middle', 8, 1.2, 'cable'), (984, 424, 'end', 8, 2, 'off'),
        (560, 40, 'start', 9, .4, 'k1'), (560, 184, 'start', 9, 1.2, 'k2'), (560, 304, 'start', 9, 2, 'k3'), (24, 40, 'start', 9, .4, 'd1'), (24, 184, 'start', 9, 1.2, 'd2'), (24, 304, 'start', 9, 2, 'd3')],
        {k: 'ce-chip' for k in ('use2', 'new3', 'new4', 'use5', 'new5', 'use7', 'use8')} | {k: 'ce-wh' for k in ('above', 'pull', 'wind')}))
    return wrap_svg(''.join(o))


S = '.an.an-energy'
_spin = 'transform-box:fill-box;transform-origin:50% 50%;'
CSS = ''.join([
    step_css(S, 9), f'{S} .ce-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .ce-s{i}' for i in range(1, 10)) + '{opacity:1;transition:opacity .8s .2s}',
    f'{S} .ce-chip{{fill:#fff;stroke:none}}{S} .ce-wh{{fill:#fff;stroke:#0B2233}}',
    ','.join(f'{S}.c{i} .ce-pop' for i in (1, 2, 9)) + '{animation:an-fade .5s var(--d) ease-out both}',
    f'{S} .ce-flow{{animation:ce-flow 1.6s linear infinite paused}}' + ','.join(f'{S}.c{i} .ce-flow' for i in (2, 3, 6, 7, 8)) + '{animation-play-state:running}@keyframes ce-flow{to{stroke-dashoffset:-88}}' + f'{S} .ce-fast{{animation-duration:.8s}}',
    f'{S} .ce-spin{{transform-origin:0 0;animation:ce-spin 2.4s linear infinite paused}}{S} .ce-slow{{animation-duration:5s}}' + ','.join(f'{S}.c{i} .ce-spin' for i in (2, 6, 7)) + '{animation-play-state:running}@keyframes ce-spin{to{transform:rotate(360deg)}}',
    f'{S}.c3 .ce-in{{animation:ce-in 3.3s var(--d) linear infinite both}}@keyframes ce-in{{from{{transform:none}}80%{{opacity:1}}to{{transform:translateX(290px);opacity:0}}}}',
    f'{S}.c3 .ce-out{{animation:ce-out 3.3s var(--d) linear infinite both}}@keyframes ce-out{{from{{transform:none}}80%{{opacity:1}}to{{transform:translateX(-290px);opacity:0}}}}',
    f'{S}.c3 .ce-pro{{animation:ce-pro 2.2s var(--d) ease-in-out infinite both}}@keyframes ce-pro{{from{{transform:none;opacity:0}}20%,80%{{opacity:1}}to{{transform:translateX(104px);opacity:0}}}}',
    f'{S}.c3 .ce-drop{{animation:ce-drop 1.8s var(--d) ease-in infinite both}}@keyframes ce-drop{{from{{transform:translateY(-20px);opacity:0}}40%{{opacity:1}}to{{transform:translateY(74px);opacity:0}}}}',
    f'{S}.c4 .ce-up{{animation:ce-up 2.4s var(--d) ease-out infinite both}}@keyframes ce-up{{from{{transform:translateY(20px);opacity:0}}40%{{opacity:1}}to{{transform:translateY(-66px);opacity:0}}}}',
    f'{S}.c4 .ce-fizz{{animation:ce-fizz 3s var(--d) ease-out infinite both}}@keyframes ce-fizz{{from{{transform:translateY(34px);opacity:0}}50%{{opacity:1}}to{{transform:translateY(-26px);opacity:0}}}}',
    ','.join(f'{S}.c{i} .ce-smoke' for i in (5, 6)) + '{animation:ce-puff 3s ease-in-out infinite alternate}@keyframes ce-puff{from{transform:none}to{transform:translate(8px,-10px)}}',
    f'{S}.c6 .ce-grow{{transform-box:fill-box;transform-origin:0 50%;animation:ce-grow 1.2s var(--d) ease-out both}}@keyframes ce-grow{{from{{transform:scaleX(.02)}}}}',
    f'{S}.c7 .ce-band{{animation:ce-band 1.2s linear infinite}}@keyframes ce-band{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}',
    f'{S}.c7 .ce-pulse{{animation:ce-pulse 1.2s ease-in-out infinite alternate}}@keyframes ce-pulse{{from{{opacity:.55}}to{{opacity:1}}}}',
])

ENTRY = """{ id: 'energy', cls: 'an-energy', ms: 13000, words: ['fuel-cell', 'electrolysis', 'rotor-sail', 'shore-power', 'dual-fuel', 'well-to-wake', 'cofferdam'], title: t('Clean energy on board'), steps: [
      [t('A tank full of energy'), t('Oil won at sea because a small tank holds a lot of energy. One litre moves a ship as far as about 60 kg of batteries. Our example ferry needs about 1 megawatt-hour (MWh) at the propeller for a short crossing. A big container ship needs more than 20,000 MWh for an ocean. So the question is not only which energy is clean, but also how much room and weight it takes.')],
      [t('Sailing on batteries'), t('A battery ferry charges at the quay. Electric motors turn the propellers, with no smoke and little noise. About 85% of the electricity from the shore reaches the propeller. An engine turns less than half of the energy in its fuel into motion. But batteries are heavy, so they suit short, regular crossings. The largest battery ferry so far, 130 m long, carries about 40 MWh.')],
      [t('A fuel cell'), t('A fuel cell makes electricity from hydrogen and oxygen, without burning. On one side hydrogen splits: its small, charged cores pass through a thin layer, but the electrons have to take the wire. That is the current. On the other side they meet oxygen from the air and become water. A marine fuel cell turns up to about half of the energy into electricity. The rest is heat.')],
      [t('Storing hydrogen'), t('Hydrogen holds a lot of energy per kilogram, but very little per litre. So it is pressed into strong bottles, at 250 bar or more, or cooled to −253 °C until it is liquid. The liquid needs a tank within a tank, with a vacuum between. Hydrogen leaks through tiny gaps and catches fire easily. That is why the tank often stands in the open air, with a tall vent mast. The first few ferries use it.')],
      [t('Methanol and ammonia'), t('These are easier to carry than hydrogen. Methanol is a liquid at normal temperature. It burns easily, so an empty safety space surrounds the tank. It still gives CO₂. Ammonia becomes liquid at −33 °C and holds no carbon, but breathing it can kill, so leaks must be found at once. Many ships can already use methanol. The first ocean ship with an ammonia engine was delivered in 2026.')],
      [t('Where does it come from?'), t('Hydrogen is rarely found ready to use: it has to be made. Most is made from natural gas, and that releases CO₂. The EU counts 132 g of greenhouse gas for each megajoule of such hydrogen, and about 91 g for marine diesel. Made with clean electricity it is far better, but much energy is lost on the way. Methanol and ammonia have the same problem, so always ask how a fuel was made.')],
      [t('Wind again'), t('A rotor sail is a tall cylinder that a motor turns. On one side it helps the wind along, on the other it slows it down. The faster side has a lower pressure, so the cylinder is pulled that way. With wind from the side, that is forwards. On one tanker two rotors saved about 8% of the fuel in a year. Wing sails and kites work too. They all help the engine; they rarely replace it.')],
      [t('In port'), t('In port a ship still needs electricity for light, pumps, cooling and kitchens. Usually her own engines make it, right beside the town. With shore power she plugs in, and they can stop. From 2030, container and passenger ships over 5,000 GT must do this in the main ports of the EU, with some exceptions. It helps the climate most when the electricity on land is clean.')],
      [t('Which ship, which energy?'), t('There is no single winner. For a short crossing a battery is hard to beat. On longer trips a battery soon gets too heavy, and a ship may mix it with an engine or a fuel cell. For an ocean she needs a fuel she can carry for weeks, and the wind can help. Sailing slower helps every ship. Try it yourself in the fuel lab below. These facts were checked in December 2026; this subject changes fast.')]] },"""

LAB = {
    'litre': '1 litre of oil', 'batt': 'About 60 kg', 'batt2': 'of batteries', 'same': 'The same work', 'same2': 'at the propeller', 'cross': 'A short crossing:', 'cross2': '1 MWh', 'ocean': 'An ocean:', 'ocean2': 'over 20,000 MWh',
    'use2': 'In use', 'shore': 'Charging at the quay', 'cells': 'Battery packs', 'motor': 'Motor',
    'new3': 'First ships', 'h2': 'Hydrogen', 'o2': 'Oxygen', 'elec': 'Electric current', 'mem': 'Thin layer', 'water': 'Water and heat',
    'new4': 'First ships', 'gas': 'As a gas:', 'gas2': '250 bar or more', 'liq': 'As a liquid:', 'liq2': '−253 °C', 'vac': 'Vacuum keeps it cold', 'vent': 'Vent mast',
    'use5': 'In use', 'new5': 'First ships', 'met': 'Methanol', 'amm': 'Ammonia', 'gap': 'Empty safety space', 'normal': 'At normal temperature', 'toxic': 'Very poisonous', 'cold': 'Liquid at −33 °C', 'co2': 'CO₂',
    'fg': 'From natural gas', 'fe': 'From clean electricity', 'co2b': 'CO₂', 'left': 'What reaches the propeller', 'l1': 'Clean electricity', 'l2': 'By battery', 'l3': 'By liquid hydrogen', 'n1': '100', 'n2': '85', 'n3': '25',
    'use7': 'In use', 'rot': 'Turning cylinders', 'save': 'About 8% less fuel', 'above': 'From above', 'pull': 'Pull', 'wind': 'Wind',
    'use8': 'In use', 'quiet': 'No engine noise', 'quiet2': 'beside the town', 'cable': 'Shore power', 'off': 'Engines stopped',
    'k1': 'A battery', 'k2': 'Battery, or mixed', 'k3': 'Liquid fuel and wind', 'd1': 'Short crossing', 'd2': 'Longer trip', 'd3': 'Across an ocean'}
LABELS = ', '.join("ce_%s: t('%s')" % (k, v.replace("'", "\\'")) for k, v in LAB.items())

TERMS = [
    ('fuel-cell', 'Fuel cell', 'A device that makes electricity from a fuel, often hydrogen, and oxygen from the air, without burning it.', ['fuel cell', 'fuel cells']),
    ('electrolysis', 'Electrolysis', 'Splitting water into hydrogen and oxygen with electricity.', ['electrolysis']),
    ('rotor-sail', 'Rotor sail', 'A tall cylinder on deck that a motor turns. In a wind from the side it pulls the ship forward.', ['rotor sail', 'rotor sails']),
    ('shore-power', 'Shore power', 'Electricity from land for a ship in port, so that her own engines can stop.', ['shore power']),
    ('dual-fuel', 'Dual-fuel engine', 'An engine that can run on two kinds of fuel, for example methanol and oil.', ['dual-fuel engine', 'dual-fuel engines']),
    ('well-to-wake', 'Well-to-wake', 'All greenhouse gas of a fuel, from making and carrying it to using it on board. Counting only what the ship puts out can make a fuel look cleaner than it is.', ['well-to-wake']),
]


def glossary():
    """Energy words, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:energy\*/.*?/\*end G:energy\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "Environment", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:energy*/\n' + rows + '\n  /*end G:energy*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('energy', 'environment', svg(), CSS, ENTRY, LABELS, 9)
