"""How it works: how a propeller works (an-propeller). The screw, pitch and slip, the blade as a wing, the twist, large and slow, adjustable blades, propeller walk, other kinds.

The numbers that the drawings, texts and tests share (TURN, TWIST, DISC) are checked in tools/tests/propeller.test.mjs.
"""
import json
import math
import re
from lessonkit import P, N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, arrow, labels, step_css, wrap_svg, install
from lesson_engine import bg, rect, line

RED, WARM, PALE, WATER, DARK, SAND, BLUE = '#C0412A', '#F3D9C2', '#E6ECEF', '#7FB2CC', '#24485F', '#D9C7A0', '#1F6FB2'
BRONZE, BRONZE2 = '#D3A045', '#B07F2C'
TURN = (6.0, 100, 17.5, 5.4)            # pitch (m), turns a minute, speed of the ship (knots), way in one turn (m)
TWIST = (6.0, (18, 28, 47), (113, 68, 34))   # diameter (m); at the tip, at 0.6 and at 0.3 of the radius: angle of the blade (degrees) and its speed (km/h)
DISC = (1000, 6.0, 4, 61, 8, 82)        # thrust (kN), speed of the water (m/s); diameter (m) and largest useful share (%), twice


def blade(k=1.0, fill=BRONZE):
    """One blade pointing up, R = 100, for a propeller that turns clockwise: the tip is swept back to the left."""
    return f'<path d="M-13 -14 C-36 -44 -42 -84 -18 -100 C10 -99 34 -58 15 -12 Z" fill="{fill}" stroke="{N}" stroke-width="{2.6 / k:.2f}" stroke-linejoin="round"></path>'


def front(x, y, r, z=4, cls='', flip=1):
    """A propeller seen from astern. flip=-1 mirrors it (a left-handed one)."""
    k = r / 100
    return (f'<g transform="translate({x} {y}) scale({flip * k:.3f} {k:.3f})"><g class="{cls}">' + ''.join(f'<g transform="rotate({i * 360 / z:.1f})">{blade(k)}</g>' for i in range(z))
            + f'<circle r="19" fill="{BRONZE2}" stroke="{N}" stroke-width="{2.6 / k:.2f}"></circle><circle r="6" fill="{N}"></circle></g></g>')


def side(x, y, r, cls=''):
    """A propeller seen from the side, bow to the right: two pairs of blades that take turns, and the hub."""
    k = r / 100
    leaf = f'<path d="M-9 -10 C-24 -40 -16 -86 5 -100 C20 -82 18 -40 9 -10 V10 C24 40 16 86 -5 100 C-20 82 -18 40 -9 10 Z" fill="{{}}" stroke="{N}" stroke-width="{2.4 / k:.2f}" stroke-linejoin="round"></path>'
    return (f'<g transform="translate({x} {y}) scale({k:.3f})"><g transform="scale(1 .34)"><g class="{cls}b">{leaf.format(BRONZE2)}</g></g><g class="{cls}a">{leaf.format(BRONZE)}</g>'
            f'<path d="M20 -15 H-14 Q-34 -9 -36 0 Q-34 9 -14 15 H20 Z" fill="{BRONZE2}" stroke="{N}" stroke-width="{2.4 / k:.2f}"></path></g>')


def flow(d, c=BLUE, w=4, cls='pw-flow'):
    return f'<path class="{cls}" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="14 10" stroke-linecap="round"></path>'


def foil(cx, cy, c, phi, fill=BRONZE):
    """Section of a blade, chord c, middle at (cx, cy). It moves up and ahead (to the right); phi is its angle to the plane of rotation, in degrees. The suction side is on the right."""
    a = math.radians(phi)
    d, n = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    up, lo = [], []
    for i in range(25):
        q = (1 - math.cos(math.pi * i / 24)) / 2
        t = 5 * .11 * (.2969 * math.sqrt(q) - .126 * q - .3516 * q * q + .2843 * q ** 3 - .1036 * q ** 4)
        m = .22 * q * (1 - q)
        for o, h in ((up, m + t), (lo, m - t)):
            o.append((cx + c * ((q - .5) * d[0] + h * n[0]), cy + c * ((q - .5) * d[1] + h * n[1])))
    f = lambda pts: ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return f'<path d="M{f(up)} L{f(lo[::-1])} Z" fill="{fill}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>', f(up), f(lo)


def s1():
    o = [f'<rect width="1000" height="216" fill="{SAND}"></rect>', ''.join(f'<path d="M0 {y} Q250 {y - 9} 500 {y + 3} T1000 {y - 4}" fill="none" stroke="#B99F6C" stroke-width="2"></path>' for y in range(24, 210, 26)),
         f'<rect y="216" width="1000" height="224" fill="{SEA}"></rect><path d="M0 216 H1000" stroke="{N}" stroke-width="3"></path>']
    th = ''.join(f'<path d="M{x} -20 L{x + 16} 20" stroke="{N}" stroke-width="5"></path>' for x in range(-168, 90, 28))
    o.append(f'<g transform="translate(720 116)"><g class="pw-in"><path d="M-240 -12 H100 L146 0 L100 12 H-240 Z" fill="{GREY}" stroke="{N}" stroke-width="2.6" stroke-linejoin="round"></path>{th}<path d="M-240 -36 L-222 -12 V12 L-240 36 Q-262 0 -240 -36 Z" fill="{GREY}" stroke="{N}" stroke-width="2.6"></path></g></g>')
    o.append(f'<g class="pw-go"><path d="M560 336 H690 V352 H560 Z" fill="{GREY}" stroke="{N}" stroke-width="2.6"></path><path d="M640 300 Q700 372 800 392 H1100 V262 H600 Q606 290 640 300 Z" fill="{RUST}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>{side(552, 344, 76, "pw-sp")}</g>')
    o += [flow(f'M480 {y} H{x}') for y, x in ((296, 330), (344, 280), (392, 330))]
    return ''.join(o)


def helix(x0, w, y, a, c, extra=''):
    pts = [(x0 + w * i / 40, y - a * math.cos(2 * math.pi * i / 40)) for i in range(41)]
    return f'<path d="M{" L".join(f"{x:.1f} {q:.1f}" for x, q in pts)}" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"{extra}></path>'


def dim(x1, x2, y, c=N, w=3):
    return line(f'M{x1} {y - 11} V{y + 11} M{x2} {y - 11} V{y + 11}', c, w) + line(f'M{x1} {y} H{x2}', c, w)


def s2():
    k, x0 = 110, 150
    xp, xs = x0 + k * TURN[0], x0 + k * TURN[3]
    o = [bg(SEA), f'<path d="M0 160 H1000" stroke="{STEEL}" stroke-width="2" stroke-dasharray="4 8"></path>', helix(x0, k * TURN[0], 160, 92, GREY, ' stroke-dasharray="10 9"'), helix(x0, k * TURN[3], 160, 92, BLUE)]
    o.append(f'<g opacity=".35">{side(x0, 160, 92, "pw-no")}</g><g transform="translate({xs:.0f} 0)"><g class="pw-turn1">{side(0, 160, 92, "pw-sp")}</g></g>')
    o += [dim(x0, xp, 306, N), dim(x0, xs, 380, BLUE), f'<rect x="{xs:.0f}" y="368" width="{xp - xs:.0f}" height="24" fill="{RED}"></rect>', f'<path d="M{xs:.0f} 270 V400 M{xp:.0f} 270 V400" stroke="{N}" stroke-width="1.6" stroke-dasharray="5 6"></path>']
    return ''.join(o)


BETA, PHI = 20, 29


def s3():
    cx, cy, c = 440, 224, 300
    b = math.radians(BETA)
    w, l = (-math.sin(b), math.cos(b)), (math.cos(b), math.sin(b))     # the way of the water, and the lift at right angles to it
    body, up, lo = foil(cx, cy, c, PHI)
    o = [bg()]
    o.append(f'<path class="pw-low" d="M{up}" fill="none" stroke="#9CC7E4" stroke-width="58" stroke-linecap="round" stroke-linejoin="round"></path><path class="pw-high" d="M{lo}" fill="none" stroke="#E9AE95" stroke-width="44" stroke-linecap="round" stroke-linejoin="round"></path>')
    for off in (-150, -92, 92, 150):
        pts = []
        for i in range(-13, 14):
            q = i * 20
            h = off + (1 if off > 0 else -.4) * 26 * math.exp(-(q / 120) ** 2) * math.exp(-(abs(off) - 60) / 90)
            t = max(0, q) ** 2 / 1500
            pts.append((cx + q * w[0] + h * l[0] - t * .45, cy + q * w[1] + h * l[1]))
        pts = [p for p in pts if 4 < p[1] < 436]
        o.append(flow('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts), BLUE, 3.4))
    o.append(body)
    x, y = cx + 38, cy - 40
    L = 220
    o.append(arrow(x, y, x + L * l[0], y, '', RED, 9, 24) + arrow(x, y, x, y + L * l[1] * 1.0, '', STEEL, 7, 18) + arrow(x, y, x + L * l[0], y + L * l[1], '', N, 6, 20))
    o.append(line(f'M{x + L * l[0]:.0f} {y + 8} V{y + L * l[1] - 10:.0f} M{x + 6} {y + L * l[1]:.0f} H{x + L * l[0] - 12:.0f}', N, 1.6).replace('<path ', '<path stroke-dasharray="6 6" ', 1))
    o.append(arrow(96, 330, 96, 150, 'pw-pulse', N, 7, 20))
    o.append(front(874, 104, 82) + line('M838 52 H908', RED, 5))
    return ''.join(o)


def s4():
    o = [bg(), front(198, 220, 184, 4, 'pw-rot')]
    o.append(''.join(f'<circle cx="198" cy="220" r="{184 * q:.0f}" fill="none" stroke="{c}" stroke-width="3.4" stroke-dasharray="9 7"></circle>' for q, c in ((1, RED), (.6, BLUE), (.3, GREEN))))
    k = 80 / TURN[0]
    for i, (q, c) in enumerate(((1, RED), (.6, BLUE), (.3, GREEN))):
        y, w = 128 + i * 142, 2 * math.pi * q * TWIST[0] / 2 * k
        o.append(f'<path d="M430 {y} H{430 + w:.1f} V{y - 80} Z" fill="{PALE}" stroke="{STEEL}" stroke-width="2"></path><path d="M430 {y} L{430 + w:.1f} {y - 80}" stroke="{c}" stroke-width="11" stroke-linecap="round"></path>')
    return ''.join(o)


def s5():
    o = [bg(SEA), f'<path d="M500 0 V440" stroke="{N}" stroke-width="3"></path>']
    for x0, D, v, rows in ((0, DISC[2], '.45s', 3), (500, DISC[4], '1.35s', 6)):
        r = D * 10
        o.append(f'<path d="M{x0 + 254} 214 H{x0 + 360} V226 H{x0 + 254} Z" fill="{GREY}" stroke="{N}" stroke-width="2.4"></path><path d="M{x0 + 330} 180 Q{x0 + 380} 300 {x0 + 498} 316 V96 H{x0 + 290} Q{x0 + 296} 160 {x0 + 330} 180 Z" fill="{RUST}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>')
        o.append(f'<path d="M{x0 + 250} {220 - r} C{x0 + 190} {220 - r * .86:.0f} {x0 + 120} {220 - r * .8:.0f} {x0 + 16} {220 - r * .8:.0f} V{220 + r * .8:.0f} C{x0 + 120} {220 + r * .8:.0f} {x0 + 190} {220 + r * .86:.0f} {x0 + 250} {220 + r} Z" fill="#9CC7E4"></path>')
        o += [f'<path class="pw-flow" style="animation-duration:{v}" d="M{x0 + 222} {220 - r * .68 + r * 1.36 * i / (rows - 1):.0f} H{x0 + 26}" fill="none" stroke="{BLUE}" stroke-width="{5 if D == DISC[2] else 3}" stroke-dasharray="14 10" stroke-linecap="round"></path>' for i in range(rows)]
        o.append(side(x0 + 250, 220, r, 'pw-sp' if D == DISC[2] else 'pw-sl'))
    return ''.join(o)


def s6():
    o = [bg(SEA), f'<rect y="288" width="1000" height="152" fill="{PALE}"></rect><path d="M0 288 H1000 M333 0 V288 M667 0 V288" stroke="{N}" stroke-width="2.4" fill="none"></path>']
    for i, a in enumerate((34, 0, -34)):
        x = 175 + i * 333
        o.append(rect(x, 138, 150, 24, GREY, 2.6, 0) + f'<rect x="{x - 42}" y="112" width="84" height="76" rx="18" fill="{BRONZE2}" stroke="{N}" stroke-width="3"></rect>')
        o.append(f'<g transform="translate({x} 150)"><g class="pw-set" style="--a:{-a}deg"><g transform="rotate({a})"><path d="M0 -74 C15 -40 15 40 0 74 C-9 40 -9 -40 0 -74 Z" fill="{BRONZE}" stroke="{N}" stroke-width="3"></path></g></g><circle r="8" fill="{N}"></circle></g>')
        if a:
            o += [flow(f'M{x - 62} {y} H{x - 148}') for y in (120, 150, 180)] if a > 0 else [flow(f'M{x + 58} {y} H{x + 144}') for y in (112, 188)]
            o.append(arrow(x + 62, 214, x + 142, 214, 'pw-pulse', RED, 8, 20) if a > 0 else arrow(x + 142, 214, x + 62, 214, 'pw-pulse', RED, 8, 20))
    for x, cls, f in ((90, 'pw-rot', 1), (560, 'pw-rotb', 1)):
        o.append(front(x, 364, 58, 4, cls, f))
    return ''.join(o)


def s7():
    o = [bg(SEA), f'<circle cx="150" cy="222" r="140" fill="{SKY}" stroke="{N}" stroke-width="3"></circle><path d="M66 112 V180 Q80 268 150 292 Q220 268 234 180 V112 A140 140 0 0 0 66 112 Z" fill="{RUST}" fill-opacity=".45" stroke="{N}" stroke-width="2.4"></path>', front(150, 232, 74, 4, 'pw-rotb')]
    o.append(flow('M232 268 C252 226 250 196 226 166', BLUE, 6) + arrow(226, 166, 214, 150, '', BLUE, 6, 16))
    hull = f'<path d="M-250 -52 Q-262 0 -250 52 H120 Q214 46 262 0 Q214 -46 120 -52 Z" fill="{RUST}" stroke="{N}" stroke-width="3.4" stroke-linejoin="round"></path><rect x="-226" y="-34" width="70" height="68" fill="{CREAM}" stroke="{N}" stroke-width="2.6"></rect>' + ''.join(f'<rect x="{x}" y="-34" width="58" height="68" fill="{GREY}" stroke="{N}" stroke-width="2.2"></rect>' for x in (-134, -64, 6, 76))
    o.append(f'<g opacity=".28" transform="translate(690 220)">{hull}</g><g transform="translate(690 220)"><g class="pw-walk"><g transform="rotate(11)">{hull}<path d="M-256 0 H-276" stroke="{N}" stroke-width="7"></path><ellipse cx="-282" cy="0" rx="8" ry="34" fill="{BRONZE}" stroke="{N}" stroke-width="2.6"></ellipse>'
             + flow('M-272 26 C-240 66 -200 74 -110 68', BLUE, 5) + flow('M-268 40 C-240 92 -190 96 -110 88', BLUE, 5) + '</g></g></g>')
    o.append(arrow(396, 210, 396, 92, 'pw-pulse', RED, 9, 24) + arrow(950, 232, 950, 330, 'pw-pulse', RED, 9, 24))
    return ''.join(o)


def s8():
    o = [bg(SEA), f'<path d="M333 0 V440 M667 0 V440" stroke="{N}" stroke-width="2.4"></path>']
    # nozzle
    o.append(side(160, 190, 78, 'pw-sp') + rect(176, 180, 156, 20, GREY, 2.6, 0))
    o += [f'<path d="M206 {190 + s * 84} Q196 {190 + s * 118} 150 {190 + s * 110} L112 {190 + s * 96} L150 {190 + s * 84} Z" fill="{DARK}" stroke="{N}" stroke-width="2.6" stroke-linejoin="round"></path>' for s in (-1, 1)]
    o += [flow(f'M108 {y} H26') for y in (140, 190, 240)]
    # thruster that turns
    o.append(f'<path d="M334 0 H666 V84 H334 Z" fill="{RUST}"></path><path d="M334 84 H666" stroke="{N}" stroke-width="3"></path><path d="M478 84 H522 L516 176 H484 Z" fill="{DARK}" stroke="{N}" stroke-width="2.6"></path><ellipse cx="500" cy="116" rx="70" ry="15" fill="none" stroke="{YELLOW}" stroke-width="5" stroke-dasharray="16 9"></ellipse>'
             f'<g class="pw-pod"><g transform="translate(500 200)"><path d="M-52 -26 H40 Q66 -20 68 0 Q66 20 40 26 H-52 Z" fill="{DARK}" stroke="{N}" stroke-width="2.6"></path></g>{side(438, 200, 66, "pw-sp")}</g>')
    # waterjet
    o.append(f'<rect x="668" width="332" height="214" fill="{SKY}"></rect><path d="M800 60 H1000 V262 H800 Z" fill="{RUST}" stroke="{N}" stroke-width="3"></path><path d="M958 262 L900 194 Q884 178 860 178 H770 V146 H870 Q904 146 924 172 L1000 262 Z" fill="{SEA}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>'
             f'<g transform="translate(846 162)"><ellipse class="pw-spa" rx="6" ry="15" fill="{BRONZE}" stroke="{N}" stroke-width="2.4"></ellipse></g>' + flow('M984 262 L916 186 Q900 162 872 162 H774', BLUE, 5) + flow('M764 156 Q716 160 686 204', BLUE, 6) + flow('M764 168 Q728 174 706 210', BLUE, 5))
    return ''.join(o)


def svg():
    o = [f'<g class="pw-sc pw-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8), 1)]
    o.append(labels('pw', [
        (30, 48, 'start', 1, .3, 'wood'), (30, 192, 'start', 1, 1.2, 'full'), (30, 256, 'start', 1, .3, 'sea'), (30, 424, 'start', 1, 2.2, 'back'),
        (480, 40, 'middle', 2, .3, 'one'), (480, 342, 'middle', 2, 1, 'pit'), (447, 420, 'middle', 2, 2, 'way'), (980, 388, 'end', 2, 3, 'slip'),
        (128, 250, 'start', 3, .3, 'mov'), (330, 34, 'end', 3, .8, 'in'), (596, 80, 'start', 3, 1.6, 'low'), (338, 372, 'end', 3, 2.2, 'high'), (700, 190, 'start', 3, 3, 'thr'), (700, 270, 'start', 3, 3.6, 'lift'), (500, 330, 'start', 3, 4.2, 'drag'), (874, 220, 'middle', 3, .3, 'cut'),
        (984, 70, 'end', 4, .6, 'tip'), (984, 106, 'end', 4, .6, 'tip2'), (984, 212, 'end', 4, 1.6, 'mid'), (984, 248, 'end', 4, 1.6, 'mid2'), (984, 354, 'end', 4, 2.6, 'hub'), (984, 390, 'end', 4, 2.6, 'hub2'),
        (250, 44, 'middle', 5, .3, 'd1'), (250, 360, 'middle', 5, 1.4, 'j1'), (250, 408, 'middle', 5, 2.4, 'e1'), (750, 44, 'middle', 5, .3, 'd2'), (750, 360, 'middle', 5, 1.4, 'j2'), (750, 408, 'middle', 5, 2.4, 'e2'),
        (167, 42, 'middle', 6, .3, 'ah'), (500, 42, 'middle', 6, 1.2, 'no'), (833, 42, 'middle', 6, 2.1, 'as'), (167, 268, 'middle', 6, .3, 'thr2'), (833, 268, 'middle', 6, 2.1, 'thr3'), (166, 356, 'start', 6, 3, 'fix'), (166, 392, 'start', 6, 3, 'fixa'), (636, 356, 'start', 6, 3.6, 'fix2'), (636, 392, 'start', 6, 3.6, 'fixb'),
        (150, 44, 'middle', 7, .3, 'ast'), (150, 408, 'middle', 7, .8, 'wash'), (690, 44, 'middle', 7, .3, 'abo'), (420, 116, 'start', 7, 2, 'port'), (930, 352, 'end', 7, 2.6, 'stb'), (690, 420, 'middle', 7, 3.2, 'why'),
        (167, 342, 'middle', 8, .3, 'noz'), (167, 382, 'middle', 8, .3, 'noz2'), (500, 342, 'middle', 8, 1.2, 'azi'), (500, 382, 'middle', 8, 1.2, 'azi2'), (833, 342, 'middle', 8, 2.1, 'jet'), (833, 382, 'middle', 8, 2.1, 'jet2')]))
    return wrap_svg(''.join(o))


S = '.an.an-propeller'
ST = range(1, 9)
every = lambda c, ks: ','.join(f'{S}.c{i} .pw-s{i} .{c}' for i in ks)
CSS = ''.join([
    step_css(S, 8), f'{S} .pw-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .pw-s{i}' for i in ST) + '{opacity:1}',
    every('pw-flow', (1, 3, 5, 6, 7, 8)) + '{animation:pw-flow .8s linear infinite}@keyframes pw-flow{to{stroke-dashoffset:-24}}',
    every('pw-spa', (1, 2, 5, 8)) + '{animation:pw-spin .45s ease-in-out infinite alternate}' + every('pw-spb', (1, 2, 5, 8)) + '{animation:pw-back .45s ease-in-out infinite alternate}',
    every('pw-sla', (5,)) + '{animation:pw-spin 1.3s ease-in-out infinite alternate}' + every('pw-slb', (5,)) + '{animation:pw-back 1.3s ease-in-out infinite alternate}@keyframes pw-spin{from{transform:scaleY(1)}to{transform:scaleY(.3)}}@keyframes pw-back{from{transform:scaleY(1)}to{transform:scaleY(2.9)}}',
    every('pw-rot', (4, 6)) + '{animation:pw-rot 5s linear infinite}' + every('pw-rotb', (6, 7)) + '{animation:pw-rot 4s linear infinite reverse}@keyframes pw-rot{to{transform:rotate(360deg)}}',
    f'{S}.c1 .pw-in{{animation:pw-in 6s linear both}}@keyframes pw-in{{from{{transform:translateX(-330px)}}to{{transform:none}}}}{S}.c1 .pw-go{{animation:pw-go 6s linear both}}@keyframes pw-go{{from{{transform:translateX(-200px)}}to{{transform:none}}}}',
    f'{S}.c2 .pw-turn1{{animation:pw-t1 5s linear both}}@keyframes pw-t1{{from{{transform:translateX(-{110 * TURN[3]:.0f}px)}}to{{transform:none}}}}',
    every('pw-pulse', (3, 6, 7)) + '{animation:pw-pulse 1.4s ease-in-out infinite alternate}@keyframes pw-pulse{from{opacity:.45}to{opacity:1}}',
    f'{S}.c6 .pw-set{{animation:pw-set 1.6s .3s ease-in-out both}}@keyframes pw-set{{from{{transform:rotate(var(--a))}}to{{transform:none}}}}',
    f'{S}.c7 .pw-walk{{animation:pw-walk 6s ease-in-out both}}@keyframes pw-walk{{from{{transform:rotate(-11deg)}}to{{transform:none}}}}',
    f'{S} .pw-pod{{transform-origin:500px 200px}}{S}.c8 .pw-pod{{animation:pw-pod 5s ease-in-out infinite alternate}}@keyframes pw-pod{{0%,15%{{transform:scaleX(1)}}85%,100%{{transform:scaleX(-1)}}}}',
])

ENTRY = """{ id: 'propeller', cls: 'an-propeller', ms: 12000, words: ['propeller', 'pitch', 'slip', 'cavitation', 'propeller-walk', 'nozzle'], title: t('How a propeller works'), steps: [
      [t('A screw in water'), t('Turn a screw in wood and it moves forward, the same distance with every turn. A propeller has twisted blades too, and sailors also call it the screw. But wood stays where it is, and water does not. The blades throw water aft, and that pushes the ship ahead. So the propeller moves less far than a screw would.')],
      [t('Pitch and slip'), t('The pitch is how far a propeller would move in one turn if nothing gave way. Here it is 6 m. At 100 turns a minute that would be 19.4 knots. The ship makes 17.5 knots, so she moves only 5.4 m in each turn. The missing part, here 10%, is called slip. Some slip is needed: without it, the blades would hardly push the water.')],
      [t('Each blade is a wing'), t('Cut through a blade and you see the shape of a wing. It meets the water at a small angle. On its front side the pressure falls, and on its back side it rises. Together they push the blade forward: that is the thrust. A smaller part of the force holds the blade back, and the engine must work against it. In air, the wing of a plane does the same.')],
      [t('Why the blades are twisted'), t('In one turn every part of the blade moves the same way ahead, but the tip goes round a much larger circle. With a propeller of 6 m at 100 turns a minute, the tip races round at 113 km/h, and the part near the hub at only 34. So the blade stands steep near the hub and flatter towards the tip. That way each part meets the water at a good angle.')],
      [t('Large and slow is best'), t('Both propellers give the same thrust. The small one takes hold of little water and must throw it back fast. The energy in that fast water is lost. The large one pushes much more water, but gently. Even a perfect 4 m propeller could use only 61% of the power here, and one of 8 m 82%. The space under the stern sets the limit. The largest are about 10 m wide and weigh over 100 tonnes.')],
      [t('Fixed or adjustable blades'), t('Most large cargo ships have a propeller cast in one piece. To go astern, the engine must stop and turn the other way. On a controllable pitch propeller the blades turn on the hub while the shaft keeps turning. Flat blades give almost no thrust, and blades turned the other way pull the ship astern. Ferries and tugs like this, because they change speed so often.')],
      [t('The stern walks sideways'), t('Going astern, most ships with one propeller do not back straight. Seen from astern, their propeller then turns to the left and throws swirling water forward. It hits the hull harder on the starboard side and pushes the stern to port, so the bow swings to starboard. This is called propeller walk. A good master plans for it, and even uses it to turn. Wind, or a ship already turning, can hide it.')],
      [t('Other ways to push water'), t('A ring around the propeller, the nozzle, can give up to about 30% more pull at low speed. Tugs and trawlers use it, but above about 10 knots it holds a ship back. A thruster that turns all the way round pushes in any direction, so no rudder is needed. A waterjet sucks water in and shoots it out astern. Fast ferries and rescue boats use it. All of them do the same: push water one way to go the other.')]] },"""

LAB = {
    'wood': 'In wood', 'full': 'Each turn: one full pitch', 'sea': 'In water', 'back': 'The water gives way',
    'one': 'One turn', 'pit': f'Pitch: {TURN[0]:.0f} m', 'way': f'The ship moves {TURN[3]} m', 'slip': f'Slip: {TURN[0] - TURN[3]:.1f} m',
    'mov': 'The blade moves', 'in': 'Water flows past', 'low': 'Low pressure', 'high': 'High pressure', 'thr': 'Thrust', 'lift': 'The whole force', 'drag': 'Holds it back', 'cut': 'We cut here',
    'tip': 'Tip', 'tip2': f'{TWIST[2][0]} km/h, {TWIST[1][0]}°', 'mid': 'Middle', 'mid2': f'{TWIST[2][1]} km/h, {TWIST[1][1]}°', 'hub': 'Near the hub', 'hub2': f'{TWIST[2][2]} km/h, {TWIST[1][2]}°',
    'd1': f'{DISC[2]} m wide', 'j1': 'Little water, fast', 'e1': f'{DISC[3]}% useful at best', 'd2': f'{DISC[4]} m wide', 'j2': 'Much water, gently', 'e2': f'{DISC[5]}% useful at best',
    'ah': 'Ahead', 'no': 'No thrust', 'as': 'Astern', 'thr2': 'Thrust ahead', 'thr3': 'Thrust astern', 'fix': 'Fixed blades', 'fixa': 'turn this way: ahead', 'fix2': 'The other way:', 'fixb': 'astern',
    'ast': 'Seen from astern', 'wash': 'Water hits the hull', 'abo': 'Seen from above, going astern', 'port': 'Stern to port', 'stb': 'Bow to starboard', 'why': 'Propeller walk',
    'noz': 'Nozzle', 'noz2': 'strong at low speed', 'azi': 'Turning thruster', 'azi2': 'pushes any way', 'jet': 'Waterjet', 'jet2': 'for fast boats'}
LABELS = ', '.join("pw_%s: t('%s')" % (k, v.replace("'", "\\'")) for k, v in LAB.items())

TERMS = [
    ('pitch', 'Pitch', 'How far a propeller would move in one turn if the water did not give way, like a screw in wood. The word also means the bow and stern going up and down in waves.', ['pitch']),
    ('slip', 'Slip', 'The difference between the pitch and how far the ship really moves in one turn of the propeller, in percent.', ['slip']),
    ('propeller-walk', 'Propeller walk', 'The sideways push of a propeller on the stern. It is strongest going astern, and most ships with one propeller then swing their stern to port.', ['propeller walk']),
    ('nozzle', 'Nozzle', 'A ring around a propeller that gives extra pull at low speed. Tugs and trawlers often have one.', ['nozzle']),
]


def glossary():
    """Propeller words, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:propeller\*/.*?/\*end G:propeller\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "Moving and steering", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:propeller*/\n' + rows + '\n  /*end G:propeller*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('propeller', 'radio', svg(), CSS, ENTRY, LABELS, 8)
