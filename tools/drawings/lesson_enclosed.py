"""How it works: spaces that kill without warning (an-enclosed). What too little oxygen does, where it hides, rust and cargo, poisonous gases, layers of air,
testing, the entry permit, why nobody rushes in, and the rescue team.

The numbers that the drawings, texts and tests share (LEVELS, RUST_T, DEPTH, LIMITS) are checked in tools/tests/enclosed.test.mjs.
Sources: IMO resolution MSC.581(110) with its appendix 4 (rust in a chain locker), MAIB Safety Bulletins 2/2008 and 3/2014.
"""
import json
import re
from lessonkit import P, N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install
from lesson_engine import bg, rect, line
from lesson_fire import man, cross, tick

RED, PALE, WOOD, AIR, WARM = '#C0412A', '#E6ECEF', '#C9A36A', '#9CCBE3', '#F3D9C2'
LEVELS = (20.9, 16, 10, 6)          # percent of oxygen: fresh air; clumsy; may pass out; death
RUST_T = ((0, 20.9), (1.44, 20), (2.05, 19.5), (3.83, 18), (8.03, 15), (13.25, 12), (17.25, 10), (27.17, 6))   # hours in a closed chain locker at 23 °C, percent of oxygen left
DEPTH = (20.9, 10, 5, 6)            # percent of oxygen at the hatch, just below it, and at the bottom (from, to)
LIMITS = (20.9, 0.5, 1, 50)         # to go in: oxygen (%), CO2 (%), burnable gas (% of its lower limit), poison (% of the limit for a working day)
PERMIT = 8                          # longest validity in hours


def lying(x, y, k=1.0, c=ORANGE):
    """A person lying on the floor at (x, y), head to the left."""
    return f'<g transform="translate({x} {y})"><g transform="translate(0 {-9 * k:.1f}) rotate(-90)">{man(0, 0, k, c)}</g></g>'


def meter(x, y, c=GREEN, k=1.0):
    return f'<g transform="translate({x} {y}) scale({k})"><rect x="-15" y="-23" width="30" height="46" rx="6" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></rect><rect x="-10" y="-17" width="20" height="16" rx="2" fill="{c}" stroke="{N}" stroke-width="1.6"></rect><circle cx="0" cy="10" r="4.500" fill="{N}"></circle></g>'


def ladder(x, y1, y2, w=34):
    return line(f'M{x} {y1} V{y2} M{x + w} {y1} V{y2} ' + ' '.join(f'M{x} {y} H{x + w}' for y in range(int(y1) + 14, int(y2), 22)), STEEL, 4)


def fan(x, y):
    """A blower standing on deck, turning."""
    return f'<g transform="translate({x} {y})"><circle r="31" fill="{YELLOW}" stroke="{N}" stroke-width="3"></circle><circle r="23" fill="{CREAM}" stroke="{N}" stroke-width="2"></circle><g class="es-fan">' + ''.join(f'<path d="M0 0 Q13 -7 6 -20 Q-5 -16 0 0 Z" fill="{STEEL}" transform="rotate({a})"></path>' for a in (0, 120, 240)) + f'</g><circle r="4" fill="{N}"></circle></g>'


def oy(o):
    return 50 + (21 - o) * 16


def s1():
    o = [bg()]
    cuts = [21, 20, *LEVELS[1:], 0]     # only fresh air is green
    for a, b, c in zip(cuts, cuts[1:], (GREEN, YELLOW, ORANGE, RED, '#7E2415')):
        o.append(f'<rect x="60" y="{oy(a):.0f}" width="64" height="{oy(b) - oy(a):.0f}" fill="{c}"></rect>')
    o.append(f'<rect x="60" y="50" width="64" height="336" fill="none" stroke="{N}" stroke-width="3"></rect>' + ''.join(line(f'M124 {oy(v):.0f} H146', N, 3) for v in LEVELS))
    o.append(f'<g class="es-ptr"><path d="M56 {oy(20.9):.0f} L30 {oy(20.9) - 13:.0f} V{oy(20.9) + 13:.0f} Z" fill="{N}"></path></g>')
    for i, x in enumerate((570, 785)):
        o.append(rect(x, 96, 190, 250, '#FFFFFF', 4) + f'<rect x="{x + 66}" y="84" width="58" height="14" fill="{SKY}"></rect>' + ladder(x + 78, 70, 344))
    o += [man(626, 344, 1.35, GREEN), f'<g class="es-fall">{lying(945, 344, 1.35)}</g>', tick(740, 60), cross(955, 60, 14)]
    return ''.join(o)


def s2():
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="262" width="1000" height="178" fill="{SEA}"></rect>']
    o.append(f'<path d="M50 190 H806 V150 H962 Q930 220 916 290 Q940 336 896 372 H100 Q56 330 50 190 Z" fill="#FFFFFF" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path>')
    o.append(rect(66, 66, 134, 124, '#FFFFFF', 3, 3) + ''.join(rect(80 + i * 28, 82, 18, 13, '#24485F', 1.4) for i in range(4)))
    o.append(rect(66, 196, 158, 128, PALE, 2.4) + rect(92, 262, 96, 58, '#94B29F', 2.4, 4))
    sp = [(rect(230, 196, 24, 128, WARM, 2.4), 0), (rect(102, 330, 786, 38, WARM, 2.4), 1), (''.join(rect(260 + i * 182, 196, 176, 128, WARM, 2.4) for i in range(3)), 2),
          (f'<path d="M820 236 H870 V324 H820 Z" fill="{WARM}" stroke="{N}" stroke-width="2.4"></path>' + line('M845 236 V262 M834 274 a11 9 0 1 0 22 0 a11 9 0 1 0 -22 0 M834 294 a11 9 0 1 0 22 0 a11 9 0 1 0 -22 0', STEEL, 5), 3), (rect(812, 158, 124, 70, WARM, 2.4), 4)]
    o += [f'<g class="es-spot" style="animation-delay:{.4 + i * 1.3:.1f}s">{d}</g>' for d, i in sp]
    o.append(''.join(f'<path d="M{270 + i * 182} 324 L{300 + i * 182} 262 H{396 + i * 182} L{426 + i * 182} 324 Z" fill="{WOOD}" stroke="{N}" stroke-width="2"></path>' for i in range(3)))
    o.append(rect(797, 200, 18, 26, RED, 2.2) + line('M242 404 V330 M470 404 V354 M846 404 V328', N, 2.2) + line('M874 114 V152 M700 118 L798 200', N, 2.2))
    return ''.join(o)


def gx(h):
    return 90 + 17.6 * h


def gy(o):
    return 380 - 15.2 * o


def s3():
    o = [bg(), ''.join(line(f'M90 {gy(v):.0f} H620', '#C9D3D8', 1.6) for v in (5, 10, 15, 20)), f'<rect x="90" y="{gy(10):.0f}" width="530" height="{380 - gy(10):.0f}" fill="{RED}" fill-opacity=".13"></rect>', line('M90 44 V380 H624', N, 3)]
    o.append(f'<path class="es-draw" pathLength="100" d="M' + ' L'.join(f'{gx(h):.1f} {gy(v):.1f}' for h, v in RUST_T) + f'" fill="none" stroke="{RUST}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"></path>')
    o += [f'<circle cx="{gx(h):.0f}" cy="{gy(v):.0f}" r="9" fill="{CREAM}" stroke="{N}" stroke-width="3"></circle>' for h, v in RUST_T if v in (15, 10, 6)]
    o.append(rect(700, 66, 240, 214, '#FFFFFF', 4))
    for r in range(4):
        for k in range(5 - r % 2):
            o.append(f'<ellipse cx="{730 + (r % 2) * 22 + k * 45}" cy="{260 - r * 27}" rx="24" ry="14" fill="none" stroke="{N}" stroke-width="13"></ellipse><ellipse cx="{730 + (r % 2) * 22 + k * 45}" cy="{260 - r * 27}" rx="24" ry="14" fill="none" stroke="{RUST}" stroke-width="8"></ellipse>')
    o += [f'<circle class="es-o2" style="animation-delay:{-i * .5:.1f}s" cx="{730 + i * 36}" cy="{104 + i % 3 * 16}" r="8" fill="{AIR}" stroke="{N}" stroke-width="1.8"></circle>' for i in range(6)]
    return ''.join(o)


def s4():
    o = [bg('#FFFFFF')]
    for i, c in enumerate(('#8FA15A', '#8E9CA5', '#9FB4BF', '#D9A05A')):
        x = i * 250
        o.append(f'<rect x="{x}" width="250" height="440" fill="{PALE if i % 2 else SKY}"></rect>' + (f'<path d="M{x} 0 V440" stroke="{N}" stroke-width="2.4"></path>' if i else ''))
        o += [f'<g class="es-gas" style="animation-delay:{-i * .6 - k * .9:.1f}s"><path d="M{x + 82 + k * 38} {196 - k * 26} q-22 -2 -18 -22 q4 -18 24 -14 q8 -20 30 -12 q20 8 12 28 q-6 20 -26 18 Z" fill="{c}" fill-opacity=".75" stroke="{c}" stroke-width="2"></path></g>' for k in range(2)]
    o.append(rect(56, 216, 138, 76, STEEL, 3, 4) + f'<path d="M58 246 q17 -9 34 0 t34 0 t34 0 t32 0 V290 H58 Z" fill="#7A7F3A"></path>')                       # dirty water in a tank
    o.append(f'<path d="M302 292 L332 240 L356 250 L378 222 L408 246 L426 238 L452 292 Z" fill="{N}"></path><path d="M332 240 L344 268 M378 222 L386 262 M426 238 L418 270" stroke="{GREY}" stroke-width="3"></path>')   # coal
    o.append(''.join(f'<circle cx="{x}" cy="{y}" r="19" fill="{WOOD}" stroke="{N}" stroke-width="2.6"></circle><circle cx="{x}" cy="{y}" r="9" fill="none" stroke="#8A6A3A" stroke-width="2.4"></circle>' for x, y in ((587, 272), (625, 272), (663, 272), (606, 239), (644, 239))))   # logs
    o.append(rect(832, 216, 86, 76, RUST, 3, 8) + line('M832 240 H918 M832 268 H918', N, 2.4) + f'<g class="es-led"><path d="M875 262 C858 260 860 244 868 238 C868 246 874 244 874 230 C888 238 892 248 888 256 C885 261 880 262 875 262 Z" fill="{YELLOW}" stroke="{N}" stroke-width="2"></path></g>')
    return ''.join(o)


def tank(x, w, top=112, bot=408, hatch=70, fill='#FFFFFF'):
    """A space under the deck with a hatch in the middle of its roof."""
    m = x + w / 2
    return (rect(x, top, w, bot - top, fill, 4) + f'<path d="M0 {top} H{m - hatch / 2:.0f} M{m + hatch / 2:.0f} {top} H560" stroke="{N}" stroke-width="7"></path><rect x="{m - hatch / 2 + 2:.0f}" y="{top - 6}" width="{hatch - 4}" height="12" fill="{SKY}"></rect>'
            + line(f'M{m - hatch / 2:.0f} {top} V{top - 20} M{m + hatch / 2:.0f} {top} V{top - 20}', N, 6))


def s5():
    o = [bg(), f'<defs><linearGradient id="esair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AIR}"></stop><stop offset=".25" stop-color="{YELLOW}"></stop><stop offset=".6" stop-color="{ORANGE}"></stop><stop offset="1" stop-color="{RED}"></stop></linearGradient></defs>']
    o.append(tank(190, 350, fill='url(#esair)') + rect(20, 112, 170, 296, '#FFFFFF', 4) + ''.join(f'<rect x="{30 + (r % 2) * 10}" y="{378 - r * 27}" width="140" height="23" fill="{WOOD}" stroke="{N}" stroke-width="2"></rect>' for r in range(9)) + f'<path d="M190 150 V180" stroke="{SKY}" stroke-width="8"></path>')
    o.append(ladder(348, 92, 404) + man(276, 108, 1.1, GREEN))
    for i, (y, c) in enumerate(((84, GREEN), (162, ORANGE), (374, RED))):
        o.append(f'<g class="es-pop" style="animation-delay:{.4 + i * 1.6:.1f}s">' + meter(432, y, c) + line(f'M452 {y} H580', N, 2.4, 'stroke-dasharray="5 7"') + '</g>')
    return ''.join(o)


def s6():
    o = [bg(), tank(60, 420, fill='#DCEBF2'), fan(100, 78), line('M130 82 H190 Q240 82 246 150 V330', N, 24) + line('M130 82 H190 Q240 82 246 150 V330', YELLOW, 17)]
    o += [f'<path class="es-flow" d="M246 344 q{d} 40 {d * 2.4:.0f} 30" fill="none" stroke="#1F6FB2" stroke-width="4" stroke-linecap="round" stroke-dasharray="12 9"></path>' for d in (-40, 40)]
    o.append(line('M400 74 H300 Q290 74 290 90 V392', N, 5) + meter(414, 72, GREEN, 1.1) + ''.join(f'<circle class="es-pop" style="animation-delay:{1.6 + i:.1f}s" cx="290" cy="{y}" r="11" fill="{CREAM}" stroke="{N}" stroke-width="3.4"></circle>' for i, y in enumerate((150, 260, 378))) + man(468, 108, 1.1, GREEN))
    for i in range(4):
        y = 52 + i * 92
        o.append(rect(552, y - 34, 430, 76, '#FFFFFF', 2.6, 8) + f'<g class="es-pop" style="animation-delay:{2.4 + i * .9:.1f}s">{tick(590, y + 4)}</g>')
    return ''.join(o)


def s7():
    o = [bg(), tank(60, 420, fill='#DCEBF2'), fan(100, 78), line('M130 82 H190 Q240 82 246 140 V210', N, 24) + line('M130 82 H190 Q240 82 246 140 V210', YELLOW, 17), ladder(268, 92, 404, 28)]
    o += [f'<path class="es-flow" d="M246 226 q{d} 40 {d * 2.4:.0f} 40" fill="none" stroke="#1F6FB2" stroke-width="4" stroke-linecap="round" stroke-dasharray="12 9"></path>' for d in (-36,)]
    o += [man(372, 404, 1.35, ORANGE), man(432, 404, 1.35, ORANGE, -1), f'<g class="es-led">{meter(372, 352, GREEN, .5)}{meter(432, 352, GREEN, .5)}</g>', man(340, 108, 1.2, GREEN)]
    o.append(f'<rect x="356" y="44" width="9" height="19" rx="2" fill="{N}"></rect><path d="M364 45 V32" stroke="{N}" stroke-width="2.6"></path>')
    o.append(rect(620, 40, 360, 360, CREAM, 3.4, 6) + line('M620 104 H980', N, 2.4) + ''.join(f'<g class="es-pop" style="animation-delay:{1.2 + i * 1.2:.1f}s">{tick(654, 150 + i * 70)}</g>' for i in range(4)))
    return ''.join(o)


def s8():
    o = [bg(), tank(70, 400, fill=WARM), ladder(256, 92, 404, 28)]
    o += [lying(222, 402, 1.3), lying(446, 402, 1.3), f'<g class="es-late">{lying(350, 370, 1.3, YELLOW)}</g>', man(330, 108, 1.2, GREEN), f'<g class="es-led">{cross(270, 62, 26)}</g>']
    for i in range(3):
        y = 76 + i * 122
        o.append(f'<g class="es-pop" style="animation-delay:{1.4 + i * 1.6:.1f}s"><circle cx="596" cy="{y}" r="25" fill="{RED if not i else CREAM}" stroke="{N}" stroke-width="3"></circle></g>')
    return ''.join(o)


def s9():
    o = [bg(), tank(60, 420, fill=WARM), line('M270 24 L186 108 M270 24 L354 108 M270 24 V60', N, 9) + line('M270 24 L186 108 M270 24 L354 108', GREY, 4), f'<circle cx="270" cy="30" r="12" fill="{YELLOW}" stroke="{N}" stroke-width="3"></circle>']
    o.append(f'<g class="es-lift">{line("M270 40 V252", N, 3.4)}{man(270, 330, 1.35, ORANGE)}{line("M258 268 H282 M258 268 L270 252 L282 268", RED, 5)}</g>')
    for x, f in ((150, 1), (400, -1)):
        o.append(f'<g transform="translate({x} 0) scale({f} 1)">' + rect(-29, 322, 15, 42, YELLOW, 2.4, 7) + '</g>' + man(x, 404, 1.35, GREEN, f) + f'<path d="M{x + 2 * f} 320 h{11 * f} v12 h{-11 * f} Z" fill="#24485F" stroke="{N}" stroke-width="1.8"></path>')
    o.append(f'<path d="M548 112 H1000" stroke="{N}" stroke-width="7"></path>' + line('M610 92 H790', N, 10) + line('M610 92 H790', RED, 5) + lying(780, 92, 1.3) + man(850, 108, 1.25, GREEN, -1) + line('M838 60 L742 74', N, 9) + line('M838 60 L742 74', GREEN, 5))
    return ''.join(o)


def svg():
    o = [f'<g class="es-sc es-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9), 1)]
    o.append(''.join(f'<text x="{gx(h):.0f}" y="410" text-anchor="middle" class="o3" style="--d: .1s">{h}</text>' for h in (10, 20)) + ''.join(f'<text x="80" y="{gy(v) + 9:.0f}" text-anchor="end" class="o3" style="--d: .1s">{v}</text>' for v in (10, 20)))
    o.append(''.join(f'<text x="596" y="{86 + i * 122}" text-anchor="middle" class="o8" style="--d: {1.4 + i * 1.6:.1f}s">{i + 1}</text>' for i in range(3)))
    o.append(labels('es', [
        (160, 62, 'start', 1, .3, 'fresh'), (160, oy(16) + 9, 'start', 1, 1.6, 'o16'), (160, oy(10) + 9, 'start', 1, 3, 'o10'), (160, oy(6) + 9, 'start', 1, 4.4, 'o6'), (665, 384, 'middle', 1, .8, 'good'), (880, 384, 'middle', 1, 3.4, 'bad'), (772, 422, 'middle', 1, 5, 'same'),
        (242, 428, 'middle', 2, .4, 'coff'), (470, 428, 'middle', 2, 1.7, 'ball'), (530, 246, 'middle', 2, 3, 'hold'), (846, 428, 'middle', 2, 4.3, 'chain'), (874, 104, 'middle', 2, 5.6, 'store'), (600, 104, 'middle', 2, 6.4, 'join'),
        (100, 34, 'start', 3, .2, 'oxy'), (620, 414, 'end', 3, .3, 'hrs'), (gx(8.03) + 18, gy(15) - 8, 'start', 3, 1.8, 'h8'), (gx(17.25) + 14, gy(10) - 10, 'start', 3, 3, 'h17'), (gx(27.17) + 8, gy(6) + 38, 'end', 3, 4.2, 'h27'), (820, 316, 'middle', 3, .8, 'rust'), (820, 366, 'middle', 3, 5, 'too'), (820, 400, 'middle', 3, 5, 'too2'),
        (125, 56, 'middle', 4, .3, 'h2s'), (375, 56, 'middle', 4, 1.6, 'co'), (625, 56, 'middle', 4, 2.9, 'co2'), (875, 56, 'middle', 4, 4.2, 'oil'),
        (125, 330, 'middle', 4, .5, 'src1'), (375, 330, 'middle', 4, 1.8, 'src2'), (625, 330, 'middle', 4, 3.1, 'src3'), (875, 330, 'middle', 4, 4.4, 'src4'),
        (125, 376, 'middle', 4, .8, 'sg1'), (125, 410, 'middle', 4, .8, 'sg1b'), (375, 376, 'middle', 4, 2.1, 'sg2'), (625, 376, 'middle', 4, 3.4, 'sg3'), (875, 376, 'middle', 4, 4.7, 'sg4'), (875, 410, 'middle', 4, 4.7, 'sg4b'),
        (104, 96, 'middle', 5, .2, 'timb'), (594, 93, 'start', 5, .5, 'd1'), (594, 171, 'start', 5, 2.1, 'd2'), (594, 383, 'start', 5, 3.7, 'd3'), (594, 270, 'start', 5, 5, 'trust'),
        (270, 36, 'middle', 6, .3, 'vent'), (270, 434, 'middle', 6, 1.6, 'every'), (626, 62, 'start', 6, 2.4, 'l1'), (626, 154, 'start', 6, 3.3, 'l2'), (626, 246, 'start', 6, 4.2, 'l3'), (626, 338, 'start', 6, 5.1, 'l4'), (766, 418, 'middle', 6, 6, 'all'),
        (800, 82, 'middle', 7, .3, 'perm'), (684, 159, 'start', 7, 1.2, 'p1'), (684, 229, 'start', 7, 2.4, 'p2'), (684, 299, 'start', 7, 3.6, 'p3'), (684, 369, 'start', 7, 4.8, 'p4'), (374, 78, 'start', 7, 3.6, 'att'), (270, 434, 'middle', 7, 2.4, 'two'),
        (270, 434, 'middle', 8, .5, 'three'), (636, 86, 'start', 8, 1.4, 'r1'), (636, 208, 'start', 8, 3, 'r2'), (636, 330, 'start', 8, 4.6, 'r3'), (636, 366, 'start', 8, 4.6, 'r3b'),
        (372, 48, 'start', 9, .4, 'hoist'), (270, 434, 'middle', 9, 1.4, 'backs'), (774, 156, 'middle', 9, 2.6, 'aid'), (774, 270, 'middle', 9, 4, 'drill'), (774, 306, 'middle', 9, 4, 'drill2')]))
    return wrap_svg(''.join(o))


S = '.an.an-enclosed'
ST = range(1, 10)
every = lambda c, ks: ','.join(f'{S}.c{i} .es-s{i} .{c}' for i in ks)
CSS = ''.join([
    step_css(S, 9), f'{S} .es-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .es-s{i}' for i in ST) + '{opacity:1}',
    f'{S} .es-ptr{{transform:translateY({oy(3) - oy(20.9):.0f}px)}}{S}.c1 .es-ptr{{animation:es-ptr 6s ease-in both}}@keyframes es-ptr{{from{{transform:none}}to{{transform:translateY({oy(3) - oy(20.9):.0f}px)}}}}',
    every('es-fall', (1,)) + '{animation:es-pop .8s 3.2s ease-out both}', every('es-late', (8,)) + '{animation:es-pop .8s 1s ease-out both}',
    every('es-pop', (5, 6, 7, 8)) + '{animation:es-pop .7s ease-out both}@keyframes es-pop{from{opacity:0}to{opacity:1}}',
    every('es-spot', (2,)) + '{animation:es-spot 1.2s ease-out both}@keyframes es-spot{from{opacity:.15}40%{opacity:1}60%{opacity:.4}to{opacity:1}}',
    f'{S} .es-draw{{stroke-dasharray:100}}{S}.c3 .es-draw{{animation:es-draw 5s linear both}}@keyframes es-draw{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}',
    every('es-o2', (3,)) + '{animation:es-o2 3s ease-in infinite}@keyframes es-o2{from{transform:none;opacity:1}to{transform:translateY(80px);opacity:0}}',
    every('es-gas', (4,)) + '{animation:es-gas 3.6s ease-in-out infinite alternate}@keyframes es-gas{from{transform:translate(-4px,10px);opacity:.5}to{transform:translate(5px,-12px);opacity:1}}',
    every('es-led', (4, 7, 8)) + '{animation:es-led 1.4s ease-in-out infinite alternate}@keyframes es-led{from{opacity:1}to{opacity:.45}}',
    every('es-fan', (6, 7)) + '{animation:es-fan 1s linear infinite}@keyframes es-fan{to{transform:rotate(360deg)}}',
    every('es-flow', (6, 7)) + '{animation:es-flow .8s linear infinite}@keyframes es-flow{to{stroke-dashoffset:-21}}',
    f'{S} .es-lift{{transform:translateY(-10px)}}{S}.c9 .es-lift{{animation:es-lift 5s ease-in-out both}}@keyframes es-lift{{from{{transform:translateY(70px)}}to{{transform:translateY(-10px)}}}}',
])

ENTRY = """{ id: 'enclosed', cls: 'an-enclosed', ms: 12000, words: ['enclosed-space', 'entry-permit', 'attendant', 'gas-meter', 'breathing-apparatus', 'cofferdam'], title: t('Spaces that kill without warning'), steps: [
      [t('Air you cannot trust'), t('Fresh air is 20.9% oxygen. In a closed tank or hold it can be far less, and nobody can see, smell or feel it. Below 16% you think slowly and move clumsily. Below 10% you may pass out, and below 6% you die within minutes. Your body does not warn you, because it feels too much CO₂, not too little oxygen. Many people simply fall down.')],
      [t('Where it hides'), t('An enclosed space has few openings, or little fresh air, or was never made for people to stay in. On a ship that means tanks, cargo holds, chain lockers, cofferdams and pump rooms. A room joined to such a space by a door or an air duct counts too, even if the door is shut. That can be a store the crew use every day.')],
      [t('What eats the oxygen'), t('Rust takes oxygen out of the air. In a test at 23 °C, a closed chain locker was down to 15% after 8 hours, 10% after 17 hours and 6% after 27 hours. Timber, coal, grain and scrap metal use up oxygen as well. On tankers, inert gas is put in on purpose to keep out fire. So a space that was safe yesterday can kill today.')],
      [t('Gases that poison'), t('Hydrogen sulphide, H₂S, comes from rotting waste and some oils. It smells of rotten eggs, but at about 100 parts in a million the nose stops noticing it. Carbon monoxide, CO, and carbon dioxide, CO₂, come from cargoes such as coal, wood and grain, and have no smell. Oil vapour is poisonous and can also explode. Your nose is no gas meter.')],
      [t('Good air above, bad air below'), t('In 2014 three people died in a small space next to a hold full of timber. The air was measured afterwards. At the open hatch it held 20.9% oxygen, just below the deck 10%, and at the foot of the ladder only 5 to 6%. An open hatch does not make a space safe. Three steps down the ladder can be too many.')],
      [t('Air it, then test it'), t('First, fans blow fresh air in for a long time. Then they are stopped for about 10 minutes, so that the readings are true. The air is tested from outside, through a hose, at every depth. All four must be right: oxygen 20.9%, CO₂ under 0.5%, burnable gas under 1% of the amount that can burn, and each poison under half its limit for work.')],
      [t('The permit and the people'), t('An officer in charge signs an entry permit for this space and this job. It lasts at most 8 hours, and it ends at once if the fan stops. Nobody goes in alone. Everyone inside wears a gas meter. One person, the attendant, stays at the entrance, keeps in contact and never leaves. If a meter sounds or the fan stops, all come out at once.')],
      [t('Never rush in to help'), t('In 2007 two seamen were overcome in a chain locker. A third went in to save them, with a small escape mask that is only made for getting out. All three died. This happens again and again, because helping is what people do. If someone collapses, the attendant raises the alarm and stays outside. Holding your breath does not work.')],
      [t('How a rescue works'), t('The rescue team wear breathing apparatus, with their own air on their backs, and lifelines. The gear waits at the entrance before anyone goes in: a hoist to lift a person out, a stretcher and first aid gear. The fan blows in fresh air. Crews must practise this every two months, because in a real accident there are only minutes.')]] },"""

LAB = {
    'fresh': 'Fresh air: 20.9%', 'o16': 'Under 16%: slow, clumsy', 'o10': 'Under 10%: you may pass out', 'o6': 'Under 6%: death in minutes', 'good': 'Good air', 'bad': 'No oxygen', 'same': 'They look the same',
    'coff': 'Cofferdam', 'ball': 'Ballast tank', 'hold': 'Cargo hold', 'chain': 'Chain locker', 'store': 'Store room', 'join': 'Joined by a door',
    'oxy': 'Oxygen, %', 'hrs': 'hours', 'h8': '15% after 8 hours', 'h17': '10% after 17 hours', 'h27': '6% after 27 hours', 'rust': 'Rusting chain', 'too': 'Timber, coal and grain', 'too2': 'use up oxygen too',
    'h2s': 'H₂S', 'co': 'CO', 'co2': 'CO₂', 'oil': 'Oil vapour', 'src1': 'Rotting waste', 'src2': 'Coal, wood', 'src3': 'Wood, grain', 'src4': 'Oil tanks',
    'sg1': 'Rotten eggs,', 'sg1b': 'then no smell', 'sg2': 'No smell', 'sg3': 'No smell', 'sg4': 'Poison, and it', 'sg4b': 'can explode',
    'timb': 'Timber', 'd1': '20.9% at the hatch', 'd2': '10% just below the deck', 'd3': '5 to 6% at the bottom', 'trust': 'An open hatch proves nothing',
    'vent': 'Blow in air, stop, wait', 'every': 'Test at every depth', 'l1': 'Oxygen: 20.9%', 'l2': 'CO₂: under 0.5%', 'l3': 'Burnable gas: under 1%', 'l4': 'Poison: under half limit', 'all': 'All four, or nobody goes in',
    'perm': 'Entry permit', 'p1': 'At most 8 hours', 'p2': 'Never alone', 'p3': 'Attendant outside', 'p4': 'Fan keeps running', 'att': 'Attendant', 'two': 'A gas meter on each person',
    'three': 'Three went in, three died', 'r1': 'Do not go in', 'r2': 'Raise the alarm', 'r3': 'Wait for the team', 'r3b': 'with their own air',
    'hoist': 'Hoist', 'backs': 'Air on their backs', 'aid': 'First aid at once', 'drill': 'Practise it', 'drill2': 'every two months'}
LABELS = ', '.join(f"es_{k}: t('{v}')" for k, v in LAB.items())

TERMS = [
    ('enclosed-space', 'Enclosed space', 'A space with few openings or little fresh air, or not made for people to stay in, such as a tank, a hold or a chain locker. The air in it may be deadly.', ['enclosed space', 'enclosed spaces']),
    ('entry-permit', 'Entry permit', 'A signed form that allows named people to go into an enclosed space for one job. It lists the air tests and the rescue gear, and lasts at most 8 hours.', ['entry permit']),
    ('attendant', 'Attendant', 'The person who stays at the entrance of an enclosed space, keeps in contact with those inside and raises the alarm. The attendant never goes in alone to help.', ['attendant']),
    ('gas-meter', 'Gas meter', 'A small instrument that measures oxygen and dangerous gases and sounds an alarm. Everyone in an enclosed space wears one.', ['gas meter', 'gas meters']),
]


def glossary():
    """Words on enclosed spaces, after the fire safety words, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:enclosed\*/.*?/\*end G:enclosed\*/', '', s, flags=re.S)
    m = '/*end G:fire*/'
    e = s.index(m) + len(m)
    rows = '\n'.join('  { id: "%s", cat: "Safety on board", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:enclosed*/\n' + rows + '\n  /*end G:enclosed*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('enclosed', 'propeller', svg(), CSS, ENTRY, LABELS, 9)
