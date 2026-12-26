"""How it works: a fire on board (an-fire). The fire triangle, spreading, fire walls, detection, the first minutes, what puts out what, the fire team, CO2, water and stability.

The numbers that the drawings, texts and tests share (CO2, WALL, HOSE) are checked in tools/tests/fire.test.mjs.
"""
import json
import math
import re
from lessonkit import P, N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install
from lesson_engine import bg, rect, line

RED, GAS, WARM, WOOL, PALE, WATER = '#C0412A', '#B9C6CC', '#F3D9C2', '#E9D79A', '#E6ECEF', '#7FB2CC'
CO2 = (40, 2)               # percent of the space, minutes
WALL = (945, 140, 60)       # standard fire test: °C in the furnace at the end, warming of the far side (°C), minutes
HOSE = (19, 2.7, 20)        # nozzle (mm), pressure (bar), tonnes an hour in the text ("over")


def flame(x, y, k=1.0, d=0.0):
    """A flame standing on (x, y), about 100 high at k = 1."""
    return (f'<g transform="translate({x} {y}) scale({k})"><g class="fi-fl" style="animation-delay:{-d}s">'
            f'<path d="M0 0 C-46 -4 -44 -44 -22 -62 C-22 -46 -12 -42 -10 -48 C-14 -72 2 -88 8 -104 C10 -80 40 -62 40 -32 C40 -10 24 0 0 0 Z" fill="{ORANGE}" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path>'
            f'<path d="M2 -2 C-22 -4 -20 -28 -6 -40 C-4 -30 4 -32 6 -48 C20 -36 24 -22 20 -12 C17 -5 10 -2 2 -2 Z" fill="{YELLOW}"></path></g></g>')


def smoke(x, y, d=0.0, r=20):
    return f'<circle class="fi-sm" style="animation-delay:{-d}s" cx="{x}" cy="{y}" r="{r}" fill="#7C8790" fill-opacity=".55"></circle>'


def man(x, y, k=1.0, c=STEEL, flip=1):
    return f'<g transform="translate({x} {y}) scale({flip * k} {k})" fill="{c}" stroke="{N}" stroke-width="1.8"><circle cx="0" cy="-57" r="7.500"></circle><path d="M-9 -48 H9 L8 -24 H5 L5 0 H-5 L-5 -24 H-8 Z"></path></g>'


def bottle(x, y, h=96, c=RUST):
    return rect(x, y, 26, h, c, 2.2, 10) + f'<path d="M{x + 13} {y} V{y - 12}" stroke="{N}" stroke-width="5"></path>'


def cross(x, y, r=15):
    return f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" stroke="{RED}" stroke-width="7" stroke-linecap="round"></path>'


def tick(x, y):
    return f'<path d="M{x - 17} {y + 1} L{x - 4} {y + 14} L{x + 19} {y - 14}" fill="none" stroke="#3F7A58" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"></path>'


def s1():
    P = ((260, 82), (110, 336), (410, 336))
    o = [bg(), f'<path d="M260 82 L110 336 H410 Z" fill="{WARM}" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path>', flame(260, 306, 1.35)]
    o += [f'<circle cx="{x}" cy="{y}" r="36" fill="{c}" stroke="{N}" stroke-width="2.6"></circle>' for (x, y), c in zip(P, (RED, '#5A4632', '#9CCBE3'))]
    o.append(line('M248 100 q-10 -10 0 -18 t0 -18 M260 100 q-10 -10 0 -18 t0 -18 M272 100 q-10 -10 0 -18 t0 -18', CREAM, 4))
    o.append(f'<path d="M110 314 C122 332 128 338 128 346 A18 18 0 0 1 92 346 C92 338 98 332 110 314 Z" fill="{YELLOW}" stroke="{N}" stroke-width="2"></path>')
    o.append(f'<circle cx="401" cy="336" r="12" fill="{CREAM}" stroke="{N}" stroke-width="2"></circle><circle cx="421" cy="336" r="12" fill="{CREAM}" stroke="{N}" stroke-width="2"></circle>')
    for i in range(3):
        y = 96 + i * 124
        o.append(f'<g class="fi-pop" style="animation-delay:{1.6 + i * 1.2}s"><path d="M590 {y - 42} L548 {y + 30} H632 Z" fill="{PALE}" stroke="{N}" stroke-width="2.6" stroke-linejoin="round"></path>' + cross(*((590, y - 38), (632, y + 26), (548, y + 26))[i], 13) + '</g>')
    return ''.join(o)


def s2():
    o = [bg(), rect(60, 40, 560, 130, '#FFFFFF', 3), rect(60, 176, 560, 236, '#FFFFFF', 3), rect(626, 176, 300, 236, '#FFFFFF', 3)]
    o.append(f'<rect class="fi-warm" x="62" y="162" width="556" height="16" fill="{RED}"></rect><rect class="fi-warm" x="614" y="178" width="16" height="232" fill="{RED}"></rect>')
    o.append(rect(96, 306, 250, 104, '#94B29F', 2.6, 5) + ''.join(rect(112 + i * 56, 278, 40, 30, GREY, 2.2, 4) for i in range(4)))
    o.append(line('M330 292 H470 V196', N, 24) + line('M330 292 H470 V196', '#D08A62', 18))
    o.append(line('M90 226 H300', N, 13) + line('M90 226 H300', YELLOW, 8) + f'<path class="fi-spray" d="M300 226 L392 268 L372 290 Z" fill="{YELLOW}" fill-opacity=".85"></path>')
    o += [flame(420, 284, .95), flame(378, 284, .62, .5), smoke(440, 214, 0, 18), smoke(400, 206, .8, 16), smoke(500, 210, 1.5, 15)]
    o.append(rect(470, 104, 78, 62, '#C9A36A', 2.4, 3) + smoke(500, 92, .3, 11) + smoke(522, 88, 1.2, 10) + rect(676, 330, 90, 80, '#C9A36A', 2.4, 3))
    o += [arrow(300, 158, 300, 104, 'fi-push', RED, 6, 16), arrow(640, 290, 700, 290, 'fi-push', RED, 6, 16)]
    return ''.join(o)


def s3():
    o = [bg(), rect(40, 96, 420, 304, WARM, 3), rect(560, 96, 400, 304, '#FFFFFF', 3)]
    o += [flame(160, 396, 1.7), flame(270, 396, 1.3, .4), flame(76, 396, .9, .8)]
    # steel wall with insulation, and a fire door in it seen from the side
    o.append(f'<rect x="452" y="96" width="16" height="304" fill="{STEEL}" stroke="{N}" stroke-width="2.2"></rect><rect x="470" y="96" width="78" height="304" fill="{WOOL}" stroke="{N}" stroke-width="2.2"></rect>')
    o.append(''.join(f'<path d="M474 {y} q18 -14 36 0 t36 0" fill="none" stroke="#B79A4E" stroke-width="2.4"></path>' for y in range(120, 396, 24)))
    # ventilation duct with a damper
    o.append(rect(40, 40, 920, 46, PALE, 2.6) + '<g transform="translate(508 63)"><g class="fi-damp"><path d="M0 -20 V20" stroke="%s" stroke-width="9" stroke-linecap="round"></path></g><circle r="5" fill="%s"></circle></g>' % (RED, N))
    o += [smoke(120, 63, 0, 14), smoke(240, 63, .9, 14), smoke(360, 63, 1.7, 14)]
    for x, h, c in ((400, 150, RED), (620, 36, GREEN)):
        o.append(rect(x - 11, 150, 22, 190, CREAM, 2.4, 11) + f'<rect class="fi-up" x="{x - 6}" y="{334 - h}" width="12" height="{h}" fill="{c}"></rect><circle cx="{x}" cy="346" r="17" fill="{c}" stroke="{N}" stroke-width="2.4"></circle>')
    o.append(rect(740, 310, 84, 88, PALE, 2.6, 2) + '<g class="fi-door">' + rect(740, 310, 84, 88, RED, 2.6, 2) + f'<circle cx="752" cy="356" r="5" fill="{CREAM}"></circle></g>')
    return ''.join(o)


def s4():
    o = [bg(), rect(40, 70, 560, 340, '#FFFFFF', 3), f'<rect x="38" y="58" width="564" height="14" fill="{STEEL}"></rect>']
    for x, c in ((130, GREY), (310, RUST), (490, YELLOW)):
        o.append(f'<path d="M{x - 30} 72 H{x + 30} L{x + 18} 96 H{x - 18} Z" fill="{c}" stroke="{N}" stroke-width="2.4"></path><circle class="fi-led" cx="{x}" cy="86" r="5" fill="{RED}"></circle>')
    o.append(rect(250, 340, 120, 68, '#C9A36A', 2.6, 3) + flame(300, 342, .8) + ''.join(smoke(282 + i * 9, 236 - i * 14, i * .7, 15) for i in range(4)))
    o.append(rect(660, 96, 290, 150, PALE, 2.8, 8) + ''.join(f'<circle cx="{700 + i * 42}" cy="130" r="11" fill="{RED if i == 2 else CREAM}" class="{"fi-led" if i == 2 else ""}" stroke="{N}" stroke-width="2.2"></circle>' for i in range(6)) + rect(684, 160, 242, 62, '#24485F', 2.2, 4)
             + f'<path d="M700 206 V176 H752 V206 Z M752 206 V176 H820 V206 M820 206 V176 H908 V206 Z" fill="none" stroke="{CREAM}" stroke-width="2.4"></path><rect class="fi-led" x="754" y="178" width="64" height="26" fill="{RED}"></rect>')
    o.append(rect(690, 318, 74, 74, RED, 2.8, 6) + f'<circle cx="727" cy="355" r="20" fill="{CREAM}" stroke="{N}" stroke-width="2.4"></circle>')
    return ''.join(o)


def s5():
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect>', f'<path d="M0 330 H560 V440 H0 Z" fill="{SEA}"></path>', f'<rect x="560" width="440" height="440" fill="{PALE}"></rect><path d="M560 0 V440" stroke="{N}" stroke-width="2"></path>']
    o.append(f'<path d="M50 276 H480 L520 262 L496 372 H74 Q52 330 50 276 Z" fill="{RUST}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>' + rect(84, 188, 120, 88, '#FFFFFF', 2.6, 3) + rect(96, 158, 84, 30, '#FFFFFF', 2.6, 3) + ''.join(rect(98 + i * 24, 166, 16, 12, '#24485F', 1.4) for i in range(3)) + rect(92, 120, 30, 40, STEEL, 2.4, 3))
    o += [flame(150, 340, .55), smoke(110, 108, 0, 18), smoke(86, 92, .8, 22), smoke(58, 76, 1.6, 24)]
    o.append(f'<rect class="fi-warm" x="112" y="284" width="76" height="6" fill="{RED}"></rect>' + ''.join(f'<path class="fi-drip" style="animation-delay:{-i * .3}s" d="M{116 + i * 16} 262 v14" stroke="{WATER}" stroke-width="5" stroke-linecap="round"></path>' for i in range(5)))
    o += [man(300 + i * 34, 276, .82, GREEN if i < 4 else STEEL) for i in range(5)]
    for i in range(5):
        y = 62 + i * 78
        o.append(f'<g class="fi-pop" style="animation-delay:{.5 + i * 1.3}s"><circle cx="606" cy="{y}" r="21" fill="{RED if not i else CREAM}" stroke="{N}" stroke-width="2.6"></circle></g>')
    return ''.join(o)


ROWS = (('wood', 'YYmm'), ('oil', 'nYYY'), ('elec', 'nnYY'), ('metal', 'nnnm'))     # water jet, foam, CO2, powder: Y works, n dangerous, m a little or a special kind


def s6():
    o = [bg('#FFFFFF')]
    for i, (_, v) in enumerate(ROWS):
        y = 122 + i * 84
        o.append(f'<rect x="20" y="{y - 38}" width="960" height="76" rx="6" fill="{PALE if i % 2 else SKY}"></rect>')
        for j, q in enumerate(v):
            x = 480 + j * 140
            o.append(f'<g class="fi-pop" style="animation-delay:{.4 + i * 1.3 + j * .2:.1f}s">' + (tick(x, y) if q == 'Y' else cross(x, y) if q == 'n' else f'<path d="M{x - 18} {y} q9 -13 18 0 t18 0" fill="none" stroke="#B07F1E" stroke-width="7" stroke-linecap="round"></path>') + '</g>')
    return ''.join(o)


def low(x, y, c, mask=True):
    """A crouching firefighter looking to the right, with an air cylinder on the back."""
    return (f'<g transform="translate({x} {y})" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"><path d="M-14 -76 L18 -70 L22 -40 L46 -34 L44 0 H28 L28 -18 L2 -22 L-8 0 H-28 L-20 -40 Z" fill="{c}"></path>'
            f'<rect x="-34" y="-84" width="17" height="46" rx="8" fill="{YELLOW}" transform="rotate(8 -26 -60)"></rect><circle cx="14" cy="-94" r="17" fill="{c}"></circle><path d="M16 -102 H33 V-88 Q24 -82 16 -88 Z" fill="#24485F"></path><path d="M10 -62 L52 -58" stroke-width="12" stroke-linecap="round"></path><path d="M10 -62 L52 -58" stroke="{c}" stroke-width="7" stroke-linecap="round"></path></g>')


def s7():
    o = [bg('#D7DCDD'), f'<rect x="0" y="50" width="1000" height="150" fill="#7C8790" fill-opacity=".45"></rect>', f'<path d="M0 396 H1000" stroke="{N}" stroke-width="4"></path>']
    o += [smoke(520, 104, 0, 34), smoke(650, 84, .8, 38), smoke(780, 100, 1.6, 36), smoke(900, 90, .4, 34)]
    o += [flame(880, 394, 1.7), flame(790, 394, 1.1, .5), flame(956, 394, 1.2, .9)]
    o.append(f'<path class="fi-fog" d="M478 330 L700 226 Q742 306 706 386 Z" fill="{WATER}" fill-opacity=".55" stroke="{WATER}" stroke-width="3" stroke-dasharray="4 12"></path>')
    o.append(line('M0 380 H210 Q270 380 300 344 L470 332', N, 13) + line('M0 380 H210 Q270 380 300 344 L470 332', RED, 8) + rect(462, 322, 28, 18, YELLOW, 2.2, 3))
    o.append(line('M0 356 Q120 342 206 336 T352 338', YELLOW, 4, 'stroke-dasharray="12 7"'))
    o += [low(260, 392, GREEN), low(404, 392, GREEN)]
    t = ''.join(f'<path d="M{44 * math.cos(math.radians(q)):.1f} {44 * math.sin(math.radians(q)):.1f} L{35 * math.cos(math.radians(q)):.1f} {35 * math.sin(math.radians(q)):.1f}" stroke="{N}" stroke-width="2.4"></path>' for q in range(-225, 46, 45))
    o.append(f'<g transform="translate(76 120)"><circle r="52" fill="{CREAM}" stroke="{N}" stroke-width="3"></circle>{t}<path d="M-37 37 A52 52 0 0 1 -52 0 L-38 0 A38 38 0 0 0 -27 27 Z" fill="{RED}"></path><g class="fi-air" style="transform:rotate(-170deg)"><path d="M-10 0 H34" stroke="{N}" stroke-width="5" stroke-linecap="round"></path></g><circle r="6" fill="{N}"></circle></g>')
    return ''.join(o)


def s8():
    h = 296 * CO2[0] / 100
    o = [bg(), rect(330, 84, 380, 300, '#FFFFFF', 4), f'<rect class="fi-up" x="332" y="{382 - h:.0f}" width="376" height="{h:.0f}" fill="#8FA3AE" fill-opacity=".8"></rect>']
    o.append(rect(420, 296, 200, 86, '#94B29F', 2.6, 5) + ''.join(rect(434 + i * 46, 268, 32, 30, GREY, 2.2, 4) for i in range(4)) + f'<g class="fi-out">{flame(520, 268, .6)}</g>')
    o.append(rect(40, 150, 210, 234, PALE, 3) + ''.join(bottle(60 + i * 44, 270) for i in range(4)) + line('M72 246 H290 V120 H640', N, 12) + line('M72 246 H290 V120 H640', '#B9C6CC', 7) + ''.join(f'<path class="fi-jet" d="M{x} 126 L{x - 20} 168 H{x + 20} Z" fill="#8FA3AE" fill-opacity=".8"></path>' for x in (400, 520, 640)))
    o.append(rect(702, 268, 16, 116, RED, 2.4, 2) + rect(470, 60, 100, 24, PALE, 2.6) + f'<path d="M474 72 H566" stroke="{RED}" stroke-width="8" stroke-linecap="round"></path>')
    o += [man(790 + i * 42, 384, .95, GREEN) for i in range(4)]
    return ''.join(o)


def s9():
    wl, a = 250, 12
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect>', f'<rect y="{wl}" width="1000" height="190" fill="{SEA}"></rect>']
    # a ship from behind, leaning: water runs to the low side of an upper deck
    t = math.tan(math.radians(a))
    o.append(f'<g class="fi-heel" style="transform:rotate({a}deg)"><path d="M130 60 H470 V330 Q470 380 420 380 H180 Q130 380 130 330 Z" fill="#FFFFFF" stroke="{N}" stroke-width="4"></path><path d="M130 250 H470 M130 170 H470" stroke="{N}" stroke-width="3"></path><path d="M300 170 V376" stroke="{N}" stroke-width="2"></path>'
             + f'<path d="M468 168 V{168 - 200 * t:.0f} L268 168 Z" fill="{WATER}"></path><path d="M190 60 V36 H410 V60 Z" fill="#FFFFFF" stroke="{N}" stroke-width="3"></path>' + flame(214, 168, .6) + '</g>')
    o.append(f'<path d="M640 86 Q520 40 372 112" fill="none" stroke="{WATER}" stroke-width="9" stroke-linecap="round" stroke-dasharray="16 9" class="fi-flow"></path>' + line('M700 92 L650 84', N, 15) + line('M700 92 L650 84', YELLOW, 9))
    o.append(arrow(462, 206, 520, 262, 'fi-push', RED, 6, 16))
    return ''.join(o)


def svg():
    o = [f'<g class="fi-sc fi-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9), 1)]
    num = ''.join(f'<text x="606" y="{70 + i * 78}" text-anchor="middle" class="o5" style="--d: {.5 + i * 1.3:.1f}s">{i + 1}</text>' for i in range(5))
    o.append(num + labels('fi', [
        (308, 72, 'start', 1, .3, 'heat'), (110, 408, 'middle', 1, .6, 'fuel'), (410, 408, 'middle', 1, .9, 'oxy'), (660, 104, 'start', 1, 1.8, 'cool'), (660, 228, 'start', 1, 3, 'air'), (660, 352, 'start', 1, 4.2, 'stop'),
        (84, 206, 'start', 2, .4, 'leak'), (606, 340, 'end', 2, 1.2, 'pipe'), (80, 78, 'start', 2, 3.2, 'above'), (650, 226, 'start', 2, 4.4, 'beside'), (320, 146, 'start', 2, 2.4, 'steel'),
        (56, 130, 'start', 3, .4, 'fur'), (56, 164, 'start', 3, .4, 'hour'), (508, 429, 'middle', 3, 1.4, 'wool'), (650, 170, 'start', 3, 2.4, 'far'), (650, 206, 'start', 3, 2.4, 'most'), (650, 290, 'start', 3, 4.4, 'door'), (560, 28, 'middle', 3, 3.4, 'damp'),
        (130, 130, 'middle', 4, .4, 'dsm'), (310, 130, 'middle', 4, 1, 'dhe'), (490, 130, 'middle', 4, 1.6, 'dfl'), (805, 80, 'middle', 4, 2.6, 'panel'), (805, 280, 'middle', 4, 3.2, 'where'), (782, 350, 'start', 4, 4.2, 'button'), (782, 384, 'start', 4, 4.2, 'press'),
        (644, 70, 'start', 5, .5, 'n1'), (644, 148, 'start', 5, 1.8, 'n2'), (644, 226, 'start', 5, 3.1, 'n3'), (644, 304, 'start', 5, 4.4, 'n4'), (644, 382, 'start', 5, 5.7, 'n5'), (364, 214, 'middle', 5, 3.1, 'must'), (270, 420, 'middle', 5, 1.8, 'wind'),
        (480, 56, 'middle', 6, .2, 'wat'), (620, 56, 'middle', 6, .3, 'foam'), (760, 56, 'middle', 6, .4, 'co'), (900, 56, 'middle', 6, .5, 'pow'), (40, 130, 'start', 6, .4, 'r1'), (40, 214, 'start', 6, 1.7, 'r2'), (40, 298, 'start', 6, 3, 'r3'), (40, 382, 'start', 6, 4.3, 'r4'),
        (142, 116, 'start', 7, .4, 'gauge'), (142, 150, 'start', 7, .4, 'mins'), (330, 264, 'middle', 7, 1.4, 'mask'), (590, 212, 'middle', 7, 2.4, 'fog'), (20, 324, 'start', 7, 3.4, 'line'), (500, 430, 'middle', 7, 4.4, 'low'),
        (145, 138, 'middle', 8, .4, 'bott'), (520, 208, 'middle', 8, 1.8, 'pct'), (520, 242, 'middle', 8, 1.8, 'two'), (520, 44, 'middle', 8, 3, 'vent'), (852, 300, 'middle', 8, .9, 'out'), (520, 422, 'middle', 8, 4.2, 'shut'),
        (720, 100, 'start', 9, .4, 'hose'), (720, 134, 'start', 9, .4, 'tph'), (560, 206, 'start', 9, 1.8, 'runs'), (560, 296, 'start', 9, 3, 'lean'), (560, 372, 'start', 9, 4.2, 'drain')]))
    return wrap_svg(''.join(o))


S = '.an.an-fire'
ST = range(1, 10)
every = lambda c, ks: ','.join(f'{S}.c{i} .fi-s{i} .{c}' for i in ks)
CSS = ''.join([
    step_css(S, 9), f'{S} .fi-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .fi-s{i}' for i in ST) + '{opacity:1}',
    f'{S} .fi-fl{{transform-origin:0 0}}' + every('fi-fl', (1, 2, 3, 4, 5, 7, 8, 9)) + '{animation:fi-fl .9s ease-in-out infinite alternate}@keyframes fi-fl{from{transform:scale(1.04,.92) skewX(2deg)}to{transform:scale(.95,1.07) skewX(-3deg)}}',
    every('fi-sm', (2, 3, 4, 5, 7)) + '{animation:fi-sm 2.6s linear infinite}@keyframes fi-sm{from{transform:translate(0,14px);opacity:.2}50%{opacity:1}to{transform:translate(-10px,-22px);opacity:0}}',
    ''.join(f'{S}.c{i} .fi-s{i} .fi-pop{{animation:fi-pop .7s ease-out both}}' for i in (1, 5, 6)) + '@keyframes fi-pop{from{opacity:0}to{opacity:1}}',
    every('fi-warm', (2, 5)) + '{animation:fi-warm 5s ease-in both}@keyframes fi-warm{from{opacity:0}to{opacity:1}}',
    every('fi-push', (2, 9)) + '{animation:fi-push 1.1s ease-in-out infinite alternate}@keyframes fi-push{from{opacity:.35}to{opacity:1}}',
    f'{S}.c2 .fi-spray{{animation:fi-spray .5s linear infinite alternate}}@keyframes fi-spray{{from{{opacity:.55}}to{{opacity:1}}}}',
    f'{S} .fi-damp{{transform:none}}{S}.c3 .fi-damp{{animation:fi-damp 1.2s 3.2s ease-in both}}@keyframes fi-damp{{from{{transform:rotate(90deg)}}to{{transform:none}}}}',
    f'{S} .fi-door{{transform-box:fill-box;transform-origin:100% 50%}}{S}.c3 .fi-door{{animation:fi-door 1.4s 4.4s ease-in both}}@keyframes fi-door{{from{{transform:scaleX(.12)}}to{{transform:none}}}}',
    f'{S} .fi-up{{transform-box:fill-box;transform-origin:50% 100%}}{S}.c3 .fi-up{{animation:fi-up 5s ease-out both}}{S}.c8 .fi-up{{animation:fi-up 6s 1s linear both}}@keyframes fi-up{{from{{transform:scaleY(0)}}to{{transform:none}}}}',
    f'{S}.c4 .fi-led{{animation:fi-led .8s steps(2,jump-none) infinite}}@keyframes fi-led{{from{{opacity:1}}to{{opacity:.25}}}}',
    f'{S}.c5 .fi-drip{{animation:fi-drip .8s linear infinite}}@keyframes fi-drip{{from{{transform:translateY(-12px);opacity:0}}to{{transform:translateY(8px);opacity:1}}}}',
    f'{S}.c7 .fi-fog{{animation:fi-fog .7s linear infinite}}@keyframes fi-fog{{to{{stroke-dashoffset:-16}}}}{S}.c7 .fi-air{{animation:fi-air 9s linear both}}@keyframes fi-air{{from{{transform:rotate(40deg)}}to{{transform:rotate(-170deg)}}}}',
    f'{S} .fi-out{{opacity:0}}{S}.c8 .fi-out{{animation:fi-out 5s 1s linear both}}@keyframes fi-out{{from{{opacity:1}}to{{opacity:0}}}}{S}.c8 .fi-jet{{animation:fi-spray .4s linear infinite alternate}}',
    f'{S} .fi-heel{{transform-origin:300px 250px}}{S}.c9 .fi-heel{{animation:fi-heel 5s ease-in-out both}}@keyframes fi-heel{{from{{transform:rotate(3deg)}}to{{transform:rotate(12deg)}}}}{S}.c9 .fi-flow{{animation:fi-flow .7s linear infinite}}@keyframes fi-flow{{to{{stroke-dashoffset:-25}}}}',
])

ENTRY = """{ id: 'fire', cls: 'an-fire', ms: 12000, words: ['breathing-apparatus', 'boundary-cooling', 'fire-damper', 'bulkhead', 'metacentre', 'list'], title: t('Fighting a fire on board'), steps: [
      [t('What a fire needs'), t('A fire needs three things: something that burns, oxygen from the air, and heat. Take one away and it goes out. Water takes away heat. Foam and CO₂ keep the oxygen out. A closed fuel valve starves the fire. At sea no fire brigade comes, so the crew are the fire brigade, and they train for it often.')],
      [t('How it starts and spreads'), t('More than half of all ship fires start in the engine room. Most often, fuel or oil sprays from a leaking pipe onto something hot, such as an exhaust pipe. Steel does not burn, but it carries heat. A fire can light things in the next room without a single flame going through the wall. Smoke spreads faster still, and it kills more people than flames.')],
      [t('Walls that hold a fire back'), t('Ships are divided by fire walls. The strongest kind, A-60, is steel with insulation. In a test the fire side reaches about 945 °C in an hour. The far side may then be at most 140 °C warmer on average. Fire doors close by themselves, and fire dampers shut the air ducts. A fire door tied open is a hole in the wall.')],
      [t('How it is found'), t('Detectors on the ceiling feel smoke, heat or the flicker of flames. A panel on the bridge shows where. Anyone who sees a fire presses the nearest alarm button first, and only then tries to put it out. A small fire can fill a room within minutes, so a late alarm costs more than a false one.')],
      [t('The first minutes'), t('The alarm calls everyone to their stations. The master slows down and turns the ship so that the wind blows the smoke clear of the people. The crew are counted, because a missing person changes the plan. Fans and fuel pumps are stopped. Hoses cool the walls and decks around the fire, so that it cannot spread. This is called boundary cooling.')],
      [t('What puts out what'), t('Water is best for wood, cloth and paper. A jet of water on burning oil throws it about, and water carries electricity. Foam floats on oil and covers it. CO₂ and powder suit oil and electrics, but they hardly cool, so the fire can come back. Burning metal needs a special powder. The wavy sign means: only a little, or only a special kind.')],
      [t('The fire team'), t('Two people go in together, with a hose, a lifeline and air on their backs. The cylinder lasts about 30 minutes, less when they work hard, and an alarm sounds before it is empty. They stay low, where it is cooler and they can see more. A wide water mist shields them and cools the hot smoke. A second team waits outside, ready to help.')],
      [t('CO₂: the last resort'), t('If the engine room cannot be saved with hoses, it is flooded with CO₂: about 40% of the space, most of it within 2 minutes. A fire cannot burn in that, and a person cannot breathe in it. So everyone must be out and counted first. All openings are shut. Then the space stays closed for many hours, because fresh air could light the fire again.')],
      [t('Water can sink the ship'), t('One large hose brings in over 20 tonnes of water an hour. High in the ship that weight makes her less stable, and it runs to the low side and makes her lean more. In 1942 a liner caught fire in New York. So much water was pumped into her that she rolled over at the quay. So the crew use only what they need, and let the water drain away.')]] },"""

LAB = {
    'heat': 'Heat', 'fuel': 'Fuel to burn', 'oxy': 'Oxygen', 'cool': 'Cool it: water', 'air': 'Shut out air: foam, CO₂', 'stop': 'Stop the fuel: valves',
    'leak': 'Leaking fuel pipe', 'pipe': 'Hot exhaust', 'above': 'Heats up too', 'beside': 'The next room', 'steel': 'Heat',
    'fur': f'Fire side: {WALL[0]} °C', 'hour': 'after one hour', 'wool': 'Steel and insulation', 'far': 'Far side:', 'most': f'at most {WALL[1]} °C more', 'door': 'Doors shut themselves', 'damp': 'Fire damper: shut',
    'dsm': 'Smoke', 'dhe': 'Heat', 'dfl': 'Flames', 'panel': 'Fire panel', 'where': 'It shows where', 'button': 'Alarm button', 'press': 'Press it first',
    'n1': 'Sound the alarm', 'n2': 'Slow down and turn', 'n3': 'Count everyone', 'n4': 'Stop fans and fuel', 'n5': 'Cool the walls', 'must': 'Everyone here?', 'wind': 'Smoke blows clear',
    'wat': 'Water jet', 'foam': 'Foam', 'co': 'CO₂', 'pow': 'Powder', 'r1': 'Wood, cloth, paper', 'r2': 'Oil and fuel', 'r3': 'Live electrics', 'r4': 'Burning metal',
    'gauge': 'Air left', 'mins': 'about 30 minutes', 'mask': 'Two together', 'fog': 'Water mist', 'line': 'Lifeline', 'low': 'Stay low: cooler, clearer',
    'bott': 'CO₂ bottles', 'pct': f'{CO2[0]}% of the space', 'two': f'in {CO2[1]} minutes', 'vent': 'Air shut off', 'out': 'All out, all counted', 'shut': 'Keep it shut',
    'hose': 'One large hose:', 'tph': f'over {HOSE[2]} t an hour', 'runs': 'It runs to the low side', 'lean': 'She leans more', 'drain': 'Let it drain away'}
LABELS = ', '.join(f"fi_{k}: t('{v}')" for k, v in LAB.items())

TERMS = [
    ('breathing-apparatus', 'Breathing apparatus', 'A mask with a cylinder of compressed air on the back, so that a person can breathe in smoke. The cylinder lasts about 30 minutes.', ['breathing apparatus']),
    ('boundary-cooling', 'Boundary cooling', 'Spraying water on the walls and decks around a fire, so that the heat does not light things in the next room.', ['boundary cooling']),
    ('fire-damper', 'Fire damper', 'A flap in an air duct that shuts in a fire, so that smoke and flames cannot travel through the duct and no fresh air reaches the fire.', ['fire damper', 'fire dampers']),
]


def glossary():
    """Fire safety words, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:fire\*/.*?/\*end G:fire\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "Safety on board", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:fire*/\n' + rows + '\n  /*end G:fire*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('fire', 'engine', svg(), CSS, ENTRY, LABELS, 9)
