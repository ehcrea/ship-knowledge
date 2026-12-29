"""How it works: weather and the route (an-weather). The best way across, the great circle, the weather map, wind and waves, heavy weather,
tropical storms, how sure a forecast is, a loss in 2015, and the choices a master has.

The numbers that the drawings, texts and tests share (WAY, GC, BFT, ...) are checked in tools/tests/weather.test.mjs.
Sources: Met Office (Beaufort scale, probable wave heights of the open sea; wind around lows and highs); NOAA Mariners Weather Log April 2006 (highest wave about 2 x significant);
IMO MSC.1/Circ.1228 4.2 (waves longer than 0.8 L and higher than 0.04 L; slow down or change course); Hong Kong Observatory (dangerous semicircle);
NHC verification of 2025 (mean track errors 20.1, 53.4 and 162.0 miles after 12, 48 and 120 hours); NTSB MAR-17/01 (the loss of 2015); IMO A.528(13) (the master decides).
The old "1-2-3 rule" for keeping clear of hurricanes is left out: the US National Hurricane Center no longer endorses it.
"""
import json
import math
import re
from lessonkit import P, N, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install
from lesson_engine import bg, rect, line
from lesson_navigation import top
from lesson_watch import clock, DASH

RED, NIGHT, BLUE, WATER, LAND, PALE = '#C0412A', '#24485F', '#2F6E92', '#BFDCE8', '#E3D3A4', '#E6ECEF'
WAY = (3000, 12, 250, 3300, 15, 220)            # miles, knots, hours: straight through the storm, and round it
PORTS = ((35, 141), (37.5, 237))                # Japan to California: latitude, longitude east
GC = (4420, 4650, 48)                           # miles along the great circle, miles on a constant course, latitude reached
BFT = ((4, 1), (6, 3), (8, 5.5), (10, 9))       # wind force, probable wave height (m)
HEAVY = (200, 160, 8)                           # ship's length, wave length from 0.8 L, wave height from 0.04 L (m)
TWO = (70, 12, 82, 58)                          # wind around the eye, speed of the storm, wind on the right, on the left (knots)
GALE = 34                                       # knots: keep out of this wind
MISS = ((12, 20), (48, 53), (120, 162))         # hours ahead, mean error (miles)
LOST = (33, 12)                                 # people, age of the storm data (hours)


def poly(pts, c, w=4, extra=''):
    return line('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts), c, w, extra)


def blob(d, c=LAND):
    return f'<path d="{d}" fill="{c}" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path>'


def storm(x, y, k=1.0, cls='wx-spin', col=NIGHT, op=1):
    """A storm from above: four arms, turning anticlockwise as in the north."""
    arms = ''
    for a in range(4):
        pts = [((16 + 66 * t) * math.cos(a * math.pi / 2 + t * 2.3), (16 + 66 * t) * math.sin(a * math.pi / 2 + t * 2.3)) for t in [i / 14 for i in range(15)]]
        arms += line('M' + ' L'.join(f'{p:.1f} {q:.1f}' for p, q in pts), col, 15, 'opacity=".75"')
    return f'<g transform="translate({x} {y}) scale({k})" opacity="{op}"><g class="{cls}">{arms}</g><circle r="21" fill="{col}"></circle><circle r="9" fill="{WATER}" stroke="{N}" stroke-width="2"></circle></g>'


bez = lambda a, b, c, t: tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(a, b, c))
A1, B1 = (130, 210), (872, 210)
UP, DOWN = [(A1[0] + (B1[0] - A1[0]) * t / 20, 210) for t in range(21)], [bez(A1, (500, 520), B1, t / 20) for t in range(21)]


def s1():
    o = [f'<rect width="1000" height="440" fill="{WATER}"></rect>', blob('M0 0 H92 L126 70 L98 140 L134 210 L104 290 L128 360 L80 440 H0 Z'), blob('M1000 0 H900 L872 80 L904 150 L868 210 L900 300 L878 380 L910 440 H1000 Z')]
    o += [poly(UP, RED, 5, 'stroke-dasharray="12 9"'), poly(DOWN, GREEN, 6), storm(500, 214, 1.05)]
    o += [f'<g class="wx-a">{top(0, 0, 90, .62, RED)}</g><g class="wx-b">{top(0, 0, 90, .62, GREEN)}</g>']
    o += [f'<circle cx="{x}" cy="210" r="9" fill="{YELLOW}" stroke="{N}" stroke-width="2.6"></circle>' for x in (A1[0], B1[0])]
    return ''.join(o)


merc = lambda la: math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
cx = lambda lo: 70 + (lo - 130) / 120 * 880
cy = lambda la: 400 - (merc(la) - merc(20)) / (merc(56) - merc(20)) * 350


def great(p, q, n=40):
    v = lambda a, b: (math.cos(math.radians(a)) * math.cos(math.radians(b)), math.cos(math.radians(a)) * math.sin(math.radians(b)), math.sin(math.radians(a)))
    a, b = v(*p), v(*q)
    d = math.acos(sum(i * j for i, j in zip(a, b)))
    out = []
    for k in range(n + 1):
        t = k / n
        x, y, z = (math.sin((1 - t) * d) / math.sin(d) * i + math.sin(t * d) / math.sin(d) * j for i, j in zip(a, b))
        out.append((math.degrees(math.asin(z)), math.degrees(math.atan2(y, x)) % 360))
    return out


def s2():
    o = [f'<rect width="1000" height="440" fill="{WATER}"></rect>']
    o += [line(f'M70 {cy(la):.0f} H950', '#FFFFFF', 2) + f'<text x="60" y="{cy(la) + 7:.0f}" text-anchor="end">{la}°</text>' for la in (20, 30, 40, 50)]
    o += [line(f'M{cx(lo):.0f} 50 V400', '#FFFFFF', 2) for lo in range(140, 250, 20)]
    o.append(blob('M70 50 H190 L150 84 L176 128 L128 172 L150 214 L112 252 L70 262 Z') + blob('M950 50 H800 L826 118 L820 176 L842 218 L858 268 L892 330 L900 400 H950 Z'))
    a, b = [(cx(lo), cy(la)) for la, lo in PORTS]
    o.append(poly([a, b], RED, 5, DASH) + poly([(cx(lo), cy(la)) for la, lo in great(*PORTS)], GREEN, 6, 'class="wx-draw" pathLength="1"'))
    o += [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{YELLOW}" stroke="{N}" stroke-width="2.6"></circle>' for x, y in (a, b)]
    return ''.join(o)


def s3():
    L, H = (370, 200), (850, 200)
    o = [f'<rect width="1000" height="440" fill="{WATER}"></rect>']
    o += [f'<ellipse cx="{L[0] + i * 10}" cy="200" rx="{70 + i * 46}" ry="{44 + i * 30}" fill="none" stroke="{NIGHT}" stroke-width="2.6"></ellipse>' for i in range(5)]
    o += [f'<ellipse cx="{H[0]}" cy="200" rx="{60 + i * 60}" ry="{50 + i * 62}" fill="none" stroke="{RUST}" stroke-width="2.2" stroke-opacity=".7"></ellipse>' for i in range(2)]
    # wind anticlockwise around the low, a little inwards: at the bottom it blows to the right
    for a in range(0, 360, 60):
        r = math.radians(a)
        x, y = L[0] + 20 + 172 * math.sin(r), 200 + 112 * math.cos(r)
        dx, dy = 172 * math.cos(r) - 34 * math.sin(r), -112 * math.sin(r) - 24 * math.cos(r)
        k = 30 / math.hypot(dx, dy)
        o.append(f'<g class="wx-gust">{arrow(x - dx * k, y - dy * k, x + dx * k, y + dy * k, color=BLUE, w=6, head=15)}</g>')
    o.append(f'<circle cx="300" cy="392" r="16" fill="{ORANGE}" stroke="{N}" stroke-width="3"></circle><path d="M314 384 l14 8 l-14 8 Z" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></path>')
    o.append(f'<g class="wx-gust">{arrow(204, 392, 272, 392, color=BLUE, w=6, head=15)}</g>' + line('M304 372 L350 250', RED, 4, 'stroke-dasharray="3 9"'))
    o.append(arrow(560, 40, 660, 40, color=N, w=5, head=16))
    return ''.join(o)


def s4():
    M, K = 250, 20
    pts, X = [], [0, 250, 500, 750, 1000]
    for i, (_, h) in enumerate(BFT):
        n = (4, 3, 2, 2)[i]
        for k in range(41):
            x = X[i] + 250 * k / 40
            e = min(1, k / 5, (40 - k) / 5)
            pts.append((x, M - h * K / 2 * math.sin(2 * math.pi * n * k / 40) * (.25 + .75 * e)))
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' V440 H0 Z'
    o = [bg(), f'<path d="{d}" fill="{BLUE}" fill-opacity=".55" stroke="{NIGHT}" stroke-width="4"></path>', ''.join(line(f'M{x} 60 V440', '#FFFFFF', 2) for x in X[1:4])]
    for i, (_, h) in enumerate(BFT):
        x = X[i] + 232
        y = h * K / 2
        o.append(line(f'M{x} {M - y:.0f} V{M + y:.0f} M{x - 8} {M - y:.0f} h16 M{x - 8} {M + y:.0f} h16', RED, 4))
    return ''.join(o)


def s5():
    K, W = 3, HEAVY[1] * 3
    pts = [(x, 270 - HEAVY[2] * K / 2 * math.cos(2 * math.pi * x / W)) for x in range(-W, 1000 + 1, 20)]
    o = [bg(), f'<g transform="translate(480 262)"><g class="wx-pitch"><path d="M-300 -26 H262 L300 -44 L286 30 H-292 Z" fill="{RUST}" stroke="{N}" stroke-width="3.4" stroke-linejoin="round"></path>'
         + rect(-280, -108, 62, 82, CREAM, 3, 3) + rect(-270, -98, 42, 14, NIGHT, 1.6) + ''.join(rect(-200 + i * 60, -58, 56, 32, c, 2.2) for i, c in enumerate((BLUE, YELLOW, GREEN, ORANGE, BLUE, GREEN, YELLOW))) + '</g></g>']
    o.append('<g class="wx-roll"><path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f' V440 H{-W} Z" fill="{BLUE}" fill-opacity=".72" stroke="{NIGHT}" stroke-width="4"></path></g>')
    o.append(line('M180 118 H780 M180 106 v24 M780 106 v24', N, 3.4) + line('M260 338 H740 M260 326 v24 M740 326 v24', '#FFFFFF', 3.4))
    return ''.join(o)


def s6():
    c = (500, 226)
    o = [f'<rect width="1000" height="440" fill="{WATER}"></rect>', f'<path d="M{c[0]} 56 A170 170 0 0 1 {c[0]} 396 Z" fill="{RED}" fill-opacity=".34"></path><path d="M{c[0]} 56 A170 170 0 0 0 {c[0]} 396 Z" fill="{YELLOW}" fill-opacity=".36"></path><circle cx="{c[0]}" cy="{c[1]}" r="170" fill="none" stroke="{N}" stroke-width="3" stroke-dasharray="10 8"></circle>']
    o.append(storm(*c, .95) + arrow(500, 130, 500, 20, color=N, w=7, head=20))
    o.append(f'<g class="wx-gust">{arrow(622, 296, 622, 146, color=RED, w=13, head=30)}</g><g class="wx-gust">{arrow(378, 178, 378, 270, color=NIGHT, w=8, head=22)}</g>')
    o.append(f'<g class="wx-flee">{top(0, 0, 128, .8, ORANGE)}</g>')
    return ''.join(o)


FX = (236, 470, 808)


def s7():
    c = [(96, 230, 0)] + [(x, 230, r) for x, (_, r) in zip(FX, MISS)]
    o = [f'<rect width="1000" height="440" fill="{WATER}"></rect>']
    for (x1, y, r1), (x2, _, r2) in zip(c, c[1:]):
        s = (r2 - r1) / (x2 - x1)
        k = math.sqrt(1 - s * s)
        o.append(f'<path d="M{x1 - r1 * s:.1f} {y - r1 * k:.1f} L{x2 - r2 * s:.1f} {y - r2 * k:.1f} V{y + r2 * k:.1f} L{x1 - r1 * s:.1f} {y + r1 * k:.1f} Z" fill="#FFFFFF" fill-opacity=".6"></path>')
    o += [f'<g class="o7" style="--d: {.6 + i * 2}s"><circle cx="{x}" cy="230" r="{r}" fill="{('#F3E0A8', '#F0C39F', '#E6AFA4')[i]}" stroke="{N}" stroke-width="3"></circle></g>' for i, (x, _, r) in enumerate(c[1:])]
    o.append(line(f'M96 230 H{FX[2]}', N, 3.4, 'stroke-dasharray="10 8"') + storm(96, 230, .62))
    return ''.join(o)


def s8():
    o = [f'<rect width="1000" height="440" fill="{WATER}"></rect>', blob('M0 0 H120 L150 90 L138 200 L104 210 L70 120 L0 60 Z'), blob('M200 330 L420 372 L600 440 H150 Z'), blob('M800 392 L900 380 L930 408 L820 424 Z')]
    o += [blob(f'M{x} {y} l34 10 l10 26 l-30 -8 Z') for x, y in ((250, 150), (320, 214), (410, 250), (500, 296))]
    o.append(poly([(150, 90), (860, 384)], RED, 5, DASH) + '<g class="wx-alt">' + poly([(150, 90), (176, 230), (240, 300), (440, 340), (640, 404), (800, 396)], GREEN, 6) + '</g>')
    o.append(storm(690, 150, .85, 'wx-spin', GREY, .55) + storm(566, 262, 1.0))
    o.append(f'<g class="wx-go">{top(0, 0, 112, .7, ORANGE)}</g>')
    return ''.join(o)


def s9():
    o = [bg()]
    x = [18 + i * 244 for i in range(4)]
    o += [rect(a, 60, 232, 300, '#FFFFFF', 3, 10) for a in x]
    o.append(storm(x[0] + 116, 176, .72) + line(f'M{x[0] + 30} 176 C{x[0] + 40} 340 {x[0] + 192} 340 {x[0] + 202} 176', GREEN, 6) + top(x[0] + 116, 299, 90, .8, ORANGE))
    a = x[1] + 116
    o.append(f'<path d="M{a - 84} 250 A84 84 0 0 1 {a + 84} 250" fill="none" stroke="{STEEL}" stroke-width="16"></path><path d="M{a - 84} 250 A84 84 0 0 1 {a} 166" fill="none" stroke="{GREEN}" stroke-width="16"></path><g transform="translate({a} 250)"><g class="wx-needle">{line("M0 0 V-66", N, 7)}</g></g><circle cx="{a}" cy="250" r="11" fill="{N}"></circle>')
    a = x[2]
    o.append(f'<rect x="{a + 3}" y="250" width="226" height="107" fill="{WATER}"></rect>' + blob(f'M{a + 3} 250 V120 L{a + 60} 150 L{a + 74} 250 Z') + f'<path d="M{a + 92} 236 H{a + 206} L{a + 190} 276 H{a + 104} Z" fill="{RUST}" stroke="{N}" stroke-width="3"></path>' + rect(a + 104, 196, 34, 40, CREAM, 2.6, 2) + line(f'M{a + 198} 250 V318 M{a + 182} 306 q16 24 32 0 M{a + 190} 270 h16', N, 5))
    a = x[3] + 116
    o.append(f'<ellipse cx="{a}" cy="150" rx="86" ry="56" fill="{WATER}" stroke="{NIGHT}" stroke-width="3"></ellipse><ellipse cx="{a}" cy="150" rx="54" ry="34" fill="none" stroke="{NIGHT}" stroke-width="3"></ellipse><ellipse cx="{a}" cy="150" rx="24" ry="14" fill="none" stroke="{NIGHT}" stroke-width="3"></ellipse>' + clock(a, 282, 54) + f'<g transform="translate({a} 282)">{line("M0 0 V-24", N, 6)}<g class="wx-hand">{line("M0 0 V-38", RED, 5)}</g></g>')
    return ''.join(o)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9}
LAB = {
    'thru': '3,000 miles at 12 knots: 250 hours', 'round': '3,300 miles at 15 knots: 220 hours', 'made': 'Made-up example',
    'const': 'Constant course: 4,650 miles', 'gc': 'Great circle: 4,420 miles', 'jp': 'Japan', 'us': 'California',
    'low': 'Low', 'high': 'High', 'east': 'often moves east', 'back': 'Back to the wind:', 'left': 'the low is on your left', 'north': 'North of the equator',
    'f4': 'Force 4', 'f6': 'Force 6', 'f8': 'Force 8: gale', 'f10': 'Force 10: storm', 'm1': '1 m', 'm3': '3 m', 'm5': '5.5 m', 'm9': '9 m', 'twice': 'The highest wave: up to about twice as high',
    'len': 'Ship: 200 m', 'wl': 'Waves: 160 m long, 8 m high', 'act': 'Slow down or change course',
    'lk': '58 knots', 'rk': '82 knots', 'ls': 'Less bad side', 'rs': 'Dangerous side', 'gale': 'Gale: keep out', 'path': 'Path of the storm',
    'e1': '12 hours', 'e2': '2 days', 'e3': '5 days', 'd1': '20 miles', 'd2': '53 miles', 'd3': '162 miles', 'avg': 'Average miss of the forecast', 'now': 'Now',
    'old': 'On the screen: 12 hours old', 'real': 'Where the storm was', 'alt': 'A safer way', 'sch': 'Sketch, not to scale',
    'c1': 'Go round', 'c2': 'Slow down', 'c3': 'Wait', 'c4': 'Look again'}
LABELS = ', '.join(f"wx_{k}: t('{v}')" for k, v in LAB.items())
TXT = labels('wx', [
    (500, 72, 'middle', 1, .6, 'thru'), (500, 424, 'middle', 1, 2.4, 'round'), (500, 34, 'middle', 1, 4, 'made'),
    (512, 330, 'middle', 2, .6, 'const'), (512, 96, 'middle', 2, 3, 'gc'), (78, 38, 'start', 2, .2, 'jp'), (942, 38, 'end', 2, .2, 'us'),
    (370, 209, 'middle', 3, .3, 'low'), (850, 209, 'middle', 3, .6, 'high'), (676, 49, 'start', 3, 2.4, 'east'), (346, 384, 'start', 3, 4.4, 'back'), (346, 420, 'start', 3, 4.8, 'left'), (20, 36, 'start', 3, .3, 'north'),
    (125, 44, 'middle', 4, .3, 'f4'), (375, 44, 'middle', 4, 1.4, 'f6'), (625, 44, 'middle', 4, 2.6, 'f8'), (875, 44, 'middle', 4, 3.8, 'f10'),
    (125, 330, 'middle', 4, .5, 'm1'), (375, 330, 'middle', 4, 1.6, 'm3'), (625, 360, 'middle', 4, 2.8, 'm5'), (875, 376, 'middle', 4, 4, 'm9'), (500, 424, 'middle', 4, 6.4, 'twice'),
    (480, 92, 'middle', 5, .4, 'len'), (500, 386, 'middle', 5, 1.8, 'wl'), (500, 40, 'middle', 5, 5, 'act'),
    (170, 214, 'middle', 6, 2.6, 'ls'), (170, 256, 'middle', 6, 3, 'lk'), (830, 194, 'middle', 6, 1.2, 'rs'), (830, 236, 'middle', 6, 1.6, 'rk'), (500, 428, 'middle', 6, 5, 'gale'), (524, 38, 'start', 6, .3, 'path'),
    (96, 316, 'middle', 7, .2, 'now'), (236, 186, 'middle', 7, .8, 'e1'), (236, 290, 'middle', 7, 1, 'd1'), (470, 156, 'middle', 7, 2.8, 'e2'), (470, 322, 'middle', 7, 3, 'd2'), (808, 180, 'middle', 7, 4.8, 'e3'), (808, 300, 'middle', 7, 5, 'd3'), (320, 50, 'middle', 7, .4, 'avg'),
    (690, 50, 'middle', 8, 1.4, 'old'), (680, 270, 'start', 8, 4, 'real'), (208, 278, 'end', 8, 6, 'alt'), (170, 36, 'start', 8, .3, 'sch'),
    (134, 404, 'middle', 9, .4, 'c1'), (378, 404, 'middle', 9, 2.2, 'c2'), (622, 404, 'middle', 9, 4, 'c3'), (866, 404, 'middle', 9, 5.8, 'c4')])
S = '.an.an-weather'


def move(name, pts, end=100):
    n = len(pts) - 1
    return f'@keyframes {name}{{' + ''.join(f'{k / n * end:.4g}%{{transform:translate({x:.1f}px,{y:.1f}px)}}' for k, (x, y) in enumerate(pts)) + (f'to{{transform:translate({pts[-1][0]:.1f}px,{pts[-1][1]:.1f}px)}}' if end < 100 else '') + '}'


at = lambda p: f'translate({p[0]:.1f}px,{p[1]:.1f}px)'
GO = ((170, 98), (500, 236))
FL = ((752, 306), (860, 384))
CSS = ''.join([
    step_css(S, 9), f'{S} .wx-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .wx-s{i}' for i in SC) + '{opacity:1}',
    ','.join(f'{S}.c{i} .wx-spin' for i in (1, 6, 7, 8, 9)) + '{animation:wx-spin 9s linear infinite}@keyframes wx-spin{to{transform:rotate(-360deg)}}',
    f'{S} .wx-a{{transform:{at(UP[12])}}}{S}.c1 .wx-a{{animation:wx-a 10s linear both}}' + move('wx-a', [UP[0], UP[-1]]),
    f'{S} .wx-b{{transform:{at(DOWN[14])}}}{S}.c1 .wx-b{{animation:wx-b 10s linear both}}' + move('wx-b', DOWN, WAY[5] / WAY[2] * 100),
    f'{S}.c2 .wx-draw{{stroke-dasharray:1;animation:wx-draw 3s 1.6s ease-in-out both}}@keyframes wx-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}',
    ','.join(f'{S}.c{i} .wx-gust' for i in (3, 6)) + '{animation:wx-gust 1.3s ease-in-out infinite alternate}@keyframes wx-gust{from{opacity:1}to{opacity:.5}}',
    f'{S}.c5 .wx-roll{{animation:wx-roll 7s linear infinite}}@keyframes wx-roll{{from{{transform:none}}to{{transform:translateX({HEAVY[1] * 3}px)}}}}',
    f'{S}.c5 .wx-pitch{{animation:wx-pitch 3.5s ease-in-out infinite alternate}}@keyframes wx-pitch{{from{{transform:rotate(-1.6deg)}}to{{transform:rotate(1.6deg)}}}}',
    f'{S} .wx-flee{{transform:{at(FL[0])}}}{S}.c6 .wx-flee{{animation:wx-flee 9s ease-in both}}' + move('wx-flee', FL),
    f'{S} .wx-go{{transform:{at(GO[1])}}}{S}.c8 .wx-go{{animation:wx-go 8s ease-out both}}' + move('wx-go', GO),
    f'{S}.c8 .wx-alt{{animation:an-fade .9s 6s ease-out both}}',
    f'{S} .wx-needle{{transform:rotate(-48deg)}}{S}.c9 .wx-needle{{animation:wx-needle 4s 2s ease-in-out both}}@keyframes wx-needle{{from{{transform:rotate(56deg)}}to{{transform:rotate(-48deg)}}}}',
    f'{S}.c9 .wx-hand{{animation:wx-hand 5s linear infinite}}@keyframes wx-hand{{to{{transform:rotate(360deg)}}}}'])

ENTRY = """{ id: 'weather', cls: 'an-weather', ms: 12000, words: ['weather-routeing', 'great-circle', 'isobar', 'beaufort', 'wave-height', 'tropical-storm', 'dangerous-side'], title: t('Weather and the route'), steps: [
      [t('The best way across'), t('The shortest route is not always the fastest. In this example it is 3,000 miles, but in the storm the ship makes only 12 knots: 250 hours. The way round is 300 miles longer. There she makes 15 knots and arrives after 220 hours, with less fuel and less damage. Choosing the route by the weather is called weather routeing. Advisers ashore can help, but the master decides.')],
      [t('The shortest way is a curve'), t('The Earth is round, and a flat chart stretches it. From Japan to California, the straight line on this chart is about 4,650 miles. The curve is shorter: about 4,420 miles. It is called a great circle, and a string pulled tight over a globe shows it. But it climbs to almost 48° north, and there the winter storms are waiting.')],
      [t('Reading the weather map'), t('Lines on the map join places with the same air pressure: isobars. Where they lie close together, the wind is strong. North of the equator the wind turns anticlockwise around a low, and clockwise around a high. In the south it is the other way round. So stand with your back to the wind: in the north the low is on your left. Outside the tropics, lows often move east.')],
      [t('Wind makes waves'), t('Sailors give the wind a number, its force on the Beaufort scale. On the open sea, force 4 makes waves of about 1 m, force 6 about 3 m, a gale of force 8 about 5.5 m and a storm of force 10 about 9 m. The waves need hours to grow, and they stay for a while when the wind drops. These are typical heights. A single wave can be about twice as high.')],
      [t('When the sea gets too heavy'), t('Waves push against the bow and slow the ship down. They can also roll her so hard that cargo breaks loose. For a ship of 200 m, the IMO guidance gives a warning: watch out for waves longer than 160 m and higher than 8 m, above all from behind. The cure is to slow down or to change course. More power only makes it worse.')],
      [t('Tropical storms'), t('Hurricanes, typhoons and cyclones are the same kind of storm. Say the wind around the eye blows at 70 knots and the storm moves at 12. On the right side of its path the two add up to about 82 knots. On the left about 58 are left. That holds north of the equator; in the south the left side is the dangerous one. Ships keep out of the whole area with gales, 34 knots or more.')],
      [t('How sure is the forecast?'), t('A forecast gets less certain with every day. In 2025, forecasts of where Atlantic storms would go were wrong by 20 nautical miles on average after 12 hours, 53 after two days and 162 after five. For a single storm it can be much more. So leave plenty of room, and look at each new forecast. Many ships help: they send their own weather reports ashore.')],
      [t('A storm that was not avoided'), t('In 2015 a cargo ship with 33 people on board sank in a hurricane near the Bahamas. Nobody survived. The storm data that the captain used was almost 12 hours old at an important moment, although newer data had reached the bridge. Officers had doubts about the route. There was a safer way, longer, behind the islands. The report also names an open hatch, a failed engine and a company that did not watch closely enough.')],
      [t('Four good answers'), t('Before sailing, the officers study the weather and plan a route with room to turn away. At sea they look at every new forecast. If a storm comes near, there are four good answers: go round it, slow down and let it pass ahead, wait in a safe place, and look again. Arriving a day late is annoying. It is never worth a ship or her crew.')]] },"""

TERMS = [
    ('weather-routeing', 'Weather routeing', 'Choosing a route and a speed by the weather that is expected, so that the voyage is safe and uses little time and fuel.', ['weather routeing', 'weather routing']),
    ('great-circle', 'Great circle', 'The shortest way between two places on the round Earth. On most sea charts it looks like a curve.', ['great circle', 'great circles']),
    ('isobar', 'Isobar', 'A line on a weather map that joins places with the same air pressure. Lines close together mean strong wind.', ['isobar', 'isobars']),
    ('beaufort', 'Beaufort scale', 'A scale for the strength of the wind, from 0 for calm to 12 for a hurricane. Force 8 is a gale, 34 to 40 knots.', ['Beaufort scale', 'Beaufort']),
    ('wave-height', 'Significant wave height', 'The average height of the highest third of the waves. Forecasts use it. A single wave can be about twice as high.', ['significant wave height']),
    ('tropical-storm', 'Tropical cyclone', 'A storm that gets its energy from warm sea water and turns around a calm eye. It is called a hurricane in the Atlantic and a typhoon in the west of the Pacific.', ['tropical cyclone', 'hurricane', 'hurricanes', 'typhoon', 'typhoons']),
    ('dangerous-side', 'Dangerous semicircle', 'The half of a tropical cyclone where the wind is strongest and pushes a ship into the path of the storm: right of its path in the north, left in the south.', ['dangerous semicircle']),
]


def svg():
    return wrap_svg(''.join(f'<g class="wx-sc wx-s{i}">{f()}</g>' for i, f in SC.items()) + TXT)


def glossary():
    """Words on weather, after the words of the bridge, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:weather\*/.*?/\*end G:weather\*/', '', s, flags=re.S)
    m = '/*end G:bridge*/'
    e = s.index(m) + len(m)
    rows = '\n'.join('  { id: "%s", cat: "Bridge and navigation", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:weather*/\n' + rows + '\n  /*end G:weather*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('weather', 'navigation', svg(), CSS, ENTRY, LABELS, 9)
