"""How it works: keeping the cargo in place (an-securing). Why cargo moves, grip, container stacks, the true weight, trucks and trailers,
how many lashings, stiff ships, a loss in 2019, and four good habits.

The numbers that the drawings, texts and tests share (TILT, GRIP, ...) are checked in tools/tests/securing.test.mjs.
Sources: IMO MSC.1/Circ.1623 (CSS Code, Annex 13: rule of thumb, friction, strength of lashings, accelerations); IMO MSC.479(102) (road vehicles on ro-ro ships);
SOLAS VI/2 (verified gross mass); Dutch Safety Board, Safe container transport north of the Wadden Islands, 2020 (four dangers, roll periods, layers with lashing rods);
IMO briefing of 9 January 2026 (reporting lost containers); World Shipping Council, Containers Lost at Sea, 2026 update.
"""
import json
import math
import re
from lessonkit import P, N, SKY, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install
from lesson_engine import bg, rect, line

RED, BLUE, WATER, DECK, TYRE = '#C0412A', '#2F6E92', '#BFDCE8', '#8FA3AE', '#2C3A44'
TILT = (20, 30, 10)                             # degrees, weight of the box, its pull sideways (t)
GRIP = ((0.0, 0), (0.1, 6), (0.3, 17))          # friction, angle at which a box slides: steel wet, steel dry, rubber or wood on steel
ROAD = (100, 30, 60)                            # least strength of a lashing (kN), best angles
PULL = (40, 100, 4)                             # weight (t), strength of one lashing (kN), lashings on each side
STIFF = (16, 40, 15, 4.7, 28, 3.3)              # roll to each side, height above the roll axis (m), period (s) and acceleration (m/s2), twice
LOST = (2019, 342, 8, 6.5)                      # year, containers lost, wind force, waves (m)
YEAR = (2025, 1480, 280)                        # year, containers lost, millions carried


def box(x, y, w, h, c, sw=2.4):
    """The end of a container: two doors and four corner castings."""
    k = max(4, w * .09)
    return (rect(x, y, w, h, c, sw) + line(f'M{x + w / 2:.1f} {y + 3} V{y + h - 3} M{x + w * .25:.1f} {y + 7} V{y + h - 7} M{x + w * .75:.1f} {y + 7} V{y + h - 7}', N, 1.4, 'stroke-opacity=".45"')
            + ''.join(f'<rect x="{a:.1f}" y="{b:.1f}" width="{k:.1f}" height="{k:.1f}" fill="{N}"></rect>' for a in (x, x + w - k) for b in (y, y + h - k)))


def hull(tiers=2, big=None, k=1.0):
    """A ship from behind around 0,0 (her deck at y = 0), with containers on deck."""
    o = [f'<path d="M-170 0 V84 Q-170 116 -138 116 H138 Q170 116 170 84 V0 Z" fill="{RUST}" stroke="{N}" stroke-width="3.4"></path>', rect(-176, -10, 352, 12, STEEL, 2.6, 2)]
    cs = (BLUE, YELLOW, GREEN, ORANGE, CREAM)
    for r in range(5):
        for t in range(tiers):
            o.append(box(-150 + r * 60, -10 - 52 * (t + 1), 60, 52, RED if (r, t) == big else cs[(r * 2 + t * 3) % 5]))
    return f'<g transform="scale({k})">{"".join(o)}</g>'


def sea(y, c=BLUE, op=.5, a=9):
    return f'<path d="M-60 {y} ' + ' '.join(f'q30 {-2 * a} 60 0 t60 0' for _ in range(10)) + f' V440 H-60 Z" fill="{c}" fill-opacity="{op}" stroke="{c}" stroke-width="3"></path>'


rot = lambda x, y, a: (x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)))


def s1():
    a, c = TILT[0], (420, 268)
    x, y = rot(0, -88, a)                                             # middle of the red box
    x, y, F = c[0] + x, c[1] + y, 190
    p = F * math.sin(math.radians(a))
    dx, dy = rot(p, 0, a)
    o = [bg(), f'<g transform="translate({c[0]} {c[1]})"><g class="sg-lean">{hull(2, (2, 1))}</g></g>', sea(330)]
    o.append(f'<g class="o1" style="--d: 2.6s">{arrow(x, y, x, y + F, color=N, w=6, head=20)}</g><g class="o1" style="--d: 4s">{arrow(x, y, x + dx * 1.9, y + dy * 1.9, color=ORANGE, w=11, head=26)}</g>')
    return ''.join(o)


RX = (40, 365, 690)


def s2():
    o = [bg()]
    for i, (x, (_, a)) in enumerate(zip(RX, GRIP)):
        a = a or 1
        mat = f'<rect x="16" y="-10" width="238" height="10" fill="#7A5A3A" stroke="{N}" stroke-width="2"></rect>' if i == 2 else ''
        wet = ''.join(f'<ellipse cx="{e}" cy="-3" rx="26" ry="4" fill="{WATER}" stroke="{BLUE}" stroke-width="1.6"></ellipse>' for e in (44, 116, 190)) if i == 0 else ''
        o.append(f'<path d="M{x} 304 h270" stroke="{GREY}" stroke-width="2.4" stroke-dasharray="8 7"></path>')
        o.append(f'<g transform="translate({x} {304 - 270 * math.sin(math.radians(a)):.1f})"><g class="sg-r{i}" style="transform:rotate({a}deg)">' + rect(0, 0, 270, 15, STEEL, 2.6, 2) + wet + mat
                 + f'<g class="sg-b{i}" style="transform:translate({(130, 80, 30)[i]}px,{-10 if i == 2 else 0}px)">{box(0, -74, 86, 74, (RUST, YELLOW, GREEN)[i])}</g></g></g>')
    return ''.join(o)


def s3():
    x, y, w, h = 120, 372, 104, 70
    o = [bg(), rect(60, y, 440, 18, STEEL, 2.8, 2), rect(82, y + 18, 396, 50, '#DCE6EA', 2.4)]
    cs = (BLUE, YELLOW, GREEN, ORANGE)
    o += [box(x + r * (w + 8), y - (t + 1) * (h + 6), w, h, cs[(r + t * 3) % 4]) for r in range(3) for t in range(4)]
    o.append('<g class="sg-tl">' + ''.join(f'<rect x="{x + r * (w + 8) + d}" y="{y - t * (h + 6) - 6}" width="13" height="6" fill="{RED}"></rect>' for r in range(3) for t in range(4) for d in (0, w - 13)) + '</g>')
    top = y - 2 * (h + 6)
    o.append('<g class="sg-bars">' + ''.join(line(f'M{x + r * (w + 8) + 6} {y - 2} L{x + r * (w + 8) + w - 6} {top + 4} M{x + r * (w + 8) + w - 6} {y - 2} L{x + r * (w + 8) + 6} {top + 4}', N, 6.5) + line(f'M{x + r * (w + 8) + 6} {y - 2} L{x + r * (w + 8) + w - 6} {top + 4} M{x + r * (w + 8) + w - 6} {y - 2} L{x + r * (w + 8) + 6} {top + 4}', '#DCE6EA', 2.6) for r in range(3)) + '</g>')
    # one twistlock, drawn large
    o.append(f'<circle cx="772" cy="214" r="150" fill="#FFFFFF" stroke="{N}" stroke-width="3.4"></circle>' + line('M466 150 L628 186', N, 2.4, 'stroke-dasharray="7 6"'))
    o.append(f'<path d="M680 92 H864 V176 H800 V150 H744 V176 H680 Z" fill="{BLUE}" stroke="{N}" stroke-width="3"></path><path d="M680 252 H744 V278 H800 V252 H864 V336 H680 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3"></path>')
    o.append(rect(690, 180, 164, 68, GREY, 3, 4) + rect(760, 160, 24, 108, STEEL, 2.6))
    o += [f'<g transform="translate(772 {c})"><g class="sg-cone"><path d="M-34 {13 * s} L-20 {-13 * s} H20 L34 {13 * s} Z" fill="{RED}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path></g></g>' for c, s in ((160, 1), (268, -1))]
    o.append(line('M854 214 H904', N, 9) + f'<circle cx="906" cy="214" r="10" fill="{RED}" stroke="{N}" stroke-width="2.6"></circle>')
    return ''.join(o)


def s4():
    o = [bg()]
    for i, (x, hv) in enumerate(((60, 0), (290, 3))):
        o.append(rect(x - 14, 356, 148, 14, STEEL, 2.6, 2))
        o.append(f'<g transform="translate({x + 60} 356)"><g class="{"sg-bad" if i else "sg-good"}">' + ''.join(box(-60, -66 * (t + 1), 120, 66, '#34424C' if t == hv else ('#76868F' if t == (1 if not i else 2) else '#D3DCE1')) for t in range(4))
                 + '</g></g>')
        o.append(f'<circle cx="{x + 60}" cy="62" r="19" fill="{(GREEN, RED)[i]}" stroke="{N}" stroke-width="2.8"></circle>' + line((f'M{x + 51} 62 l7 8 l13 -16', f'M{x + 52} 54 l16 16 m0 -16 l-16 16')[i], '#FFFFFF', 4.4))
    # a full container on a scale
    o.append(rect(560, 210, 340, 104, ORANGE, 3.2) + ''.join(line(f'M{560 + k * 26} 220 V304', N, 1.6, 'stroke-opacity=".45"') for k in range(1, 13)))
    o.append('<g class="sg-press">' + rect(536, 316, 388, 18, STEEL, 3, 3) + '</g>' + rect(560, 336, 340, 34, '#DCE6EA', 2.8, 3) + rect(646, 118, 168, 62, N, 2.6, 8))
    o.append(line('M730 180 V210', N, 4, 'stroke-dasharray="4 5"') + '<g class="sg-num"><text x="730" y="162" text-anchor="middle" class="sg-lcd">28.4 t</text></g>')
    return ''.join(o)


def wheel(x, y=332, r=30):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{TYRE}" stroke="{N}" stroke-width="3"></circle><circle cx="{x}" cy="{y}" r="{r * .45:.0f}" fill="{GREY}" stroke="{N}" stroke-width="2.4"></circle>'


def s5():
    d = 362
    o = [bg('#E6ECEF'), rect(-10, d, 1020, 90, DECK, 3), line('M0 40 H1000 M0 52 H1000', STEEL, 5)]
    o += [f'<ellipse cx="{x}" cy="{d + 14}" rx="17" ry="6" fill="{N}"></ellipse>' for x in range(60, 1000, 110)]
    o.append('<g class="sg-sway">' + rect(210, 116, 580, 158, CREAM, 3.4, 5) + line('M300 118 V272 M390 118 V272 M480 118 V272 M570 118 V272 M660 118 V272', GREY, 2) + rect(210, 274, 580, 18, STEEL, 3) + '</g>')
    o += [wheel(x) for x in (600, 676, 752)]
    o.append(f'<path d="M790 362 l40 0 l0 -10 q-22 -4 -34 -26 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3"></path><path d="M562 362 l-40 0 l0 -10 q22 -4 34 -26 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3"></path>')
    o.append(f'<path d="M262 292 H348 L372 362 H340 L326 318 H284 L270 362 H238 Z" fill="{ORANGE}" stroke="{N}" stroke-width="3.2" stroke-linejoin="round"></path>' + line('M424 292 V330 M412 330 H436', STEEL, 9))
    # chains at 45 degrees, from the frame to the deck
    ch = ''.join(line(f'M{a} 288 L{b} {d + 8}', N, 7) + line(f'M{a} 288 L{b} {d + 8}', '#F4F7F8', 2.6, 'stroke-dasharray="7 6"') for a, b in ((224, 142), (470, 388), (500, 582), (776, 858)))
    o.append(f'<g class="sg-chain">{ch}</g>' + line('M186 366 A44 44 0 0 0 173 335', RED, 5))
    return ''.join(o)


def s6():
    o = [f'<rect width="1000" height="440" fill="{DECK}"></rect>', ''.join(line(f'M0 {y} H1000', '#7F949F', 1.6) for y in range(40, 440, 80))]
    n = PULL[2]
    for i in range(n):
        y = 112 + i * 72
        for s in (-1, 1):
            a, b = 310 + s * 110, 310 + s * 236
            o.append(f'<g class="sg-pull">' + line(f'M{a} {y} L{b} {y}', N, 9) + line(f'M{a} {y} L{b} {y}', '#F4F7F8', 3.4, 'stroke-dasharray="8 7"') + f'</g><circle cx="{b}" cy="{y}" r="9" fill="{N}"></circle><circle cx="{a}" cy="{y}" r="7" fill="{RED}" stroke="{N}" stroke-width="2"></circle>')
    o.append(rect(200, 82, 220, 276, GREEN, 3.6, 8) + ''.join(rect(224 + k * 46, 226, 34, 112, '#4C6A57', 2.2, 4) for k in range(4)))
    # the same piece from behind: a flat lashing counts, a steep one does not
    o.append(rect(630, 60, 350, 316, '#F4F7F8', 3, 10) + rect(646, 318, 318, 14, STEEL, 2.6) + rect(746, 158, 118, 150, GREEN, 3.2, 5) + rect(740, 308, 130, 10, '#7A5A3A', 2))
    o.append(line('M864 228 L954 318', N, 7) + line('M746 172 L710 318', RED, 7, 'stroke-dasharray="11 9"'))
    o.append(f'<circle cx="926" cy="238" r="17" fill="{GREEN}" stroke="{N}" stroke-width="2.6"></circle>' + line('M918 238 l6 7 l11 -14', '#FFFFFF', 4) + f'<circle cx="694" cy="226" r="17" fill="{RED}" stroke="{N}" stroke-width="2.6"></circle>' + line('M687 219 l14 14 m0 -14 l-14 14', '#FFFFFF', 4))
    return ''.join(o)


def s7():
    o = [bg()]
    for i, (x, a) in enumerate(((255, STIFF[3]), (745, STIFF[5]))):
        o.append(f'<g transform="translate({x} 286)"><g class="sg-roll{i}">{hull(3, (4, 2), .78)}</g></g>')
        o.append(f'<g class="sg-push{i}">{arrow(x - a * 15, 78, x + a * 15, 78, color=(RED, ORANGE)[i], w=13, head=26)}{arrow(x + a * 15, 78, x - a * 15, 78, color=(RED, ORANGE)[i], w=13, head=26)}</g>')
    o.append(sea(338) + line('M500 30 V326', N, 2.6, 'stroke-dasharray="9 8"'))
    return ''.join(o)


def s8():
    o = [bg('#B9C9D3'), f'<path d="M0 416 Q250 404 500 414 T1000 410 V440 H0 Z" fill="#D9C7A0" stroke="{N}" stroke-width="2.6"></path>']
    o.append(f'<g transform="translate(540 286) rotate({STIFF[0]})"><g class="sg-heave">{hull(3, None, .92)}</g></g>')
    o.append('<g class="sg-fall">' + box(0, 0, 55, 48, YELLOW) + '</g><g class="sg-fall2">' + box(0, 0, 55, 48, BLUE) + '</g>')
    o.append(f'<path d="M0 252 Q90 176 190 200 Q286 226 372 292 Q470 330 610 312 T1000 300 V416 Q750 404 500 414 T0 416 Z" fill="{BLUE}" fill-opacity=".6" stroke="{BLUE}" stroke-width="4"></path>')
    o.append('<g class="sg-jet">' + line('M364 282 Q352 214 380 148 M346 276 Q322 224 334 172 M382 286 Q388 238 412 196', BLUE, 13) + line('M364 282 Q352 214 380 148 M346 276 Q322 224 334 172 M382 286 Q388 238 412 196', '#FFFFFF', 7) + '</g>')
    o.append(arrow(120, 232, 224, 252, color='#FFFFFF', w=8, head=22))
    return ''.join(o)


def s9():
    x = [18 + i * 244 for i in range(4)]
    o = [bg()] + [rect(a, 60, 232, 300, '#FFFFFF', 3, 10) for a in x]
    a = x[0]
    o.append(rect(a + 44, 92, 144, 236, CREAM, 3, 6) + rect(a + 86, 80, 60, 22, STEEL, 2.6, 4) + ''.join(rect(a + 66 + c * 34, 250 - r * 40, 32, 38, ('#34424C', '#76868F', '#D3DCE1')[r], 2) for r in range(3) for c in range(3)) + line(f'M{a + 60} 292 H{a + 172} M{a + 60} 308 H{a + 140}', N, 3))
    a = x[1]
    o.append(box(a + 40, 96, 152, 96, BLUE) + box(a + 40, 206, 152, 96, ORANGE) + rect(a + 40, 193, 26, 12, RED, 2) + rect(a + 166, 193, 26, 12, RED, 2))
    o.append(f'<g class="sg-look"><circle cx="{a + 178}" cy="200" r="40" fill="#FFFFFF" fill-opacity=".35" stroke="{N}" stroke-width="7"></circle>' + line(f'M{a + 150} 230 L{a + 112} 274', N, 12) + '</g>')
    a = x[2] + 116
    o.append(line(f'M{a - 86} 306 L{a + 86} 114', N, 7) + f'<g transform="translate({a} 210) rotate(-48)">' + rect(-52, -21, 104, 42, 'none', 6, 12) + '<g class="sg-turn">' + rect(-8, -46, 16, 92, YELLOW, 3, 5) + '</g></g>')
    o.append(f'<path d="M{a + 34} 288 A62 62 0 0 0 {a + 66} 236" fill="none" stroke="{RED}" stroke-width="6"></path><path d="M{a + 56} 238 l11 -16 l10 18 Z" fill="{RED}"></path>')
    a = x[3] + 116
    o.append(f'<path d="M{a - 84} 226 A84 84 0 0 1 {a + 84} 226" fill="none" stroke="{STEEL}" stroke-width="16"></path><path d="M{a - 84} 226 A84 84 0 0 1 {a} 142" fill="none" stroke="{GREEN}" stroke-width="16"></path><g transform="translate({a} 226)"><g class="sg-needle">{line("M0 0 V-64", N, 7)}</g></g><circle cx="{a}" cy="226" r="11" fill="{N}"></circle>'
             + line(f'M{a - 88} 304 q22 -26 44 0 t44 0 t44 0 t44 0', BLUE, 7) + line(f'M{a - 88} 330 q22 -26 44 0 t44 0 t44 0 t44 0', BLUE, 7))
    return ''.join(o)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9}
LAB = {
    'lean': 'The ship leans 20°', 'w': 'Weight: 30 t', 'side': 'Pull sideways: 10 t',
    'g1': 'Steel, wet', 'g2': 'Steel, dry', 'g3': 'Rubber or wood', 'a1': 'slides at once', 'a2': 'slides at about 6°', 'a3': 'slides at about 17°', 'calc': 'What the rules count on',
    'tl': 'Twistlock: put in, turn, locked', 'bar': 'Lashing bars, crossed', 'only': 'Higher up: only twistlocks', 'up': 'Upper box', 'low': 'Lower box',
    'good': 'Heavy box low', 'bad': 'Heavy box high', 'scale': 'Weighed before loading',
    'brake': 'Parking brake on', 'chock': 'Chock', 'tres': 'Trestle', 'ang': '30° to 60°', 'kn': 'Each chain: at least 100 kN',
    'm': '40 t', 'l4': '4 × 100 kN', 'r4': '4 × 100 kN', 'above': 'From above', 'behind': 'From behind', 'cnt': 'counts', 'nocnt': 'too steep',
    'fast': 'Very stable: 15 seconds', 'slow': 'Less stable: 28 seconds', 'p1': '4.7 m/s²', 'p2': '3.3 m/s²',
    'd1': '1  Hard rolling', 'd2': '2  Little water below', 'd3': '3  Water shoots up', 'd4': '4  Waves hit the hull',
    'c1': 'Plan', 'c2': 'Check', 'c3': 'Tighten', 'c4': 'Slow down'}
LABELS = ', '.join(f"sg_{k}: t('{v}')" for k, v in LAB.items())
c = [x + 135 for x in RX]
TXT = labels('sg', [
    (500, 38, 'middle', 1, .5, 'lean'), (490, 408, 'middle', 1, 2.8, 'w'), (640, 190, 'start', 1, 4.2, 'side'),
    (500, 40, 'middle', 2, .3, 'calc'), (c[0], 352, 'middle', 2, .4, 'g1'), (c[1], 352, 'middle', 2, 2, 'g2'), (c[2], 352, 'middle', 2, 3.6, 'g3'), (c[0], 390, 'middle', 2, 1.4, 'a1'), (c[1], 390, 'middle', 2, 3.4, 'a2'), (c[2], 390, 'middle', 2, 6, 'a3'),
    (772, 408, 'middle', 3, 1, 'tl'), (280, 426, 'middle', 3, 3, 'bar'), (280, 48, 'middle', 3, 5, 'only'), (772, 122, 'middle', 3, .6, 'up'), (772, 318, 'middle', 3, .6, 'low'),
    (120, 408, 'middle', 4, .5, 'good'), (350, 408, 'middle', 4, 2, 'bad'), (730, 408, 'middle', 4, 3.6, 'scale'),
    (676, 256, 'middle', 5, .6, 'brake'), (846, 344, 'start', 5, 1.8, 'chock'), (305, 256, 'middle', 5, 6, 'tres'), (30, 326, 'start', 5, 4.4, 'ang'), (500, 94, 'middle', 5, 3, 'kn'),
    (310, 170, 'middle', 6, .3, 'm'), (100, 60, 'middle', 6, 1.6, 'l4'), (520, 60, 'middle', 6, 2.8, 'r4'), (310, 410, 'middle', 6, .3, 'above'), (805, 410, 'middle', 6, 4, 'behind'), (926, 206, 'middle', 6, 4.4, 'cnt'), (712, 146, 'middle', 6, 5.4, 'nocnt'),
    (255, 422, 'middle', 7, .4, 'fast'), (745, 422, 'middle', 7, 1.6, 'slow'), (255, 50, 'middle', 7, 2.6, 'p1'), (745, 50, 'middle', 7, 3.6, 'p2'),
    (770, 60, 'start', 8, 1, 'd1'), (24, 402, 'start', 8, 3, 'd2'), (300, 112, 'middle', 8, 5, 'd3'), (24, 172, 'start', 8, 7, 'd4'),
    (134, 404, 'middle', 9, .4, 'c1'), (378, 404, 'middle', 9, 2.2, 'c2'), (622, 404, 'middle', 9, 4, 'c3'), (866, 404, 'middle', 9, 5.8, 'c4')])
S = '.an.an-securing'
RAMP = [270 * math.sin(math.radians(a or 1)) for _, a in GRIP]


def ramp(i, t0, t1, slide):
    """The deck tilts from t0 to t1 seconds; then the box slides down it."""
    a = GRIP[i][1] or 1
    y = -10 if i == 2 else 0
    return (f'{S}.c2 .sg-r{i}{{animation:sg-r{i} {t1 - t0}s {t0}s linear both}}@keyframes sg-r{i}{{from{{transform:translateY({RAMP[i]:.1f}px) rotate(0deg)}}to{{transform:rotate({a}deg)}}}}'
            f'{S}.c2 .sg-b{i}{{animation:sg-b{i} {slide}s {t1}s ease-in both}}@keyframes sg-b{i}{{from{{transform:translate(12px,{y}px)}}to{{transform:translate(172px,{y}px)}}}}')


CSS = ''.join([
    step_css(S, 9), f'{S} .sg-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .sg-s{i}' for i in SC) + '{opacity:1}',
    f'{S} text.sg-lcd{{font-size:32px;fill:#BFF0C4;stroke:none;font-weight:800}}',
    f'{S} .sg-lean{{transform:rotate({TILT[0]}deg)}}{S}.c1 .sg-lean{{animation:sg-lean 2.4s ease-in-out both}}@keyframes sg-lean{{from{{transform:none}}to{{transform:rotate({TILT[0]}deg)}}}}',
    ramp(0, .4, 1, 2.6), ramp(1, 2, 3.2, 2.2), ramp(2, 3.4, 5.8, 2),
    f'{S}.c3 .sg-cone{{animation:sg-cone 2.4s 1s ease-in-out both}}@keyframes sg-cone{{from{{transform:scaleX(.36)}}to{{transform:none}}}}',
    f'{S}.c3 .sg-bars{{animation:an-fade 1.2s 2.8s both}}{S}.c3 .sg-tl{{animation:an-pulse 1s 5s ease-in-out 3}}',
    f'{S} .sg-bad{{transform:rotate(5deg)}}{S}.c4 .sg-bad{{animation:sg-bad 2.2s ease-in-out infinite alternate}}@keyframes sg-bad{{from{{transform:rotate(-5deg)}}to{{transform:rotate(5deg)}}}}',
    f'{S}.c4 .sg-good{{animation:sg-good 2.2s ease-in-out infinite alternate}}@keyframes sg-good{{from{{transform:rotate(-1deg)}}to{{transform:rotate(1deg)}}}}',
    f'{S}.c4 .sg-press{{animation:sg-press 1s 3s ease-out both}}@keyframes sg-press{{from{{transform:translateY(-3px)}}to{{transform:none}}}}{S}.c4 .sg-num{{animation:an-fade .6s 4s both}}',
    f'{S}.c5 .sg-chain{{animation:an-fade 1.2s 2.8s both}}{S}.c5 .sg-sway{{animation:sg-sway 1.1s ease-in-out 3 alternate both}}@keyframes sg-sway{{from{{transform:translateX(-3px)}}to{{transform:none}}}}',
    f'{S}.c6 .sg-pull{{animation:an-pulse 1.2s 1.6s ease-in-out 3}}',
    f'{S} .sg-roll0,{S} .sg-roll1{{transform:rotate({STIFF[0]}deg)}}' + ''.join(f'{S}.c7 .sg-roll{i}{{animation:sg-roll {t / 6:.2f}s ease-in-out infinite alternate}}{S}.c7 .sg-push{i}{{animation:sg-push {t / 6:.2f}s ease-in-out infinite alternate}}' for i, t in ((0, STIFF[2]), (1, STIFF[4])))
    + f'@keyframes sg-roll{{from{{transform:rotate(-{STIFF[0]}deg)}}to{{transform:rotate({STIFF[0]}deg)}}}}@keyframes sg-push{{0%{{opacity:1}}50%{{opacity:.15}}100%{{opacity:1}}}}',
    f'{S} .sg-fall{{transform:translate(748px,232px) rotate(58deg)}}{S}.c8 .sg-fall{{animation:sg-fall 2.6s 2s ease-in both}}@keyframes sg-fall{{from{{transform:translate(716px,150px) rotate(16deg)}}to{{transform:translate(790px,330px) rotate(98deg)}}}}',
    f'{S} .sg-fall2{{transform:translate(860px,288px) rotate(20deg)}}{S}.c8 .sg-fall2{{animation:sg-fall2 3s 1s ease-in both}}@keyframes sg-fall2{{from{{transform:translate(720px,120px) rotate(16deg)}}to{{transform:translate(880px,302px) rotate(120deg)}}}}',
    f'{S}.c8 .sg-jet{{animation:sg-jet 2.4s ease-out infinite}}@keyframes sg-jet{{0%{{transform:translateY(70px);opacity:0}}35%{{transform:none;opacity:1}}100%{{transform:translateY(24px);opacity:0}}}}',
    f'{S}.c8 .sg-heave{{animation:sg-heave 3s ease-in-out infinite alternate}}@keyframes sg-heave{{from{{transform:rotate(-7deg)}}to{{transform:none}}}}',
    f'{S}.c9 .sg-look{{animation:sg-look 3s 2s ease-in-out both}}@keyframes sg-look{{from{{transform:translateX(-126px)}}to{{transform:none}}}}',
    f'{S}.c9 .sg-turn{{animation:sg-turn 2.4s 4s linear 2}}@keyframes sg-turn{{0%,100%{{transform:none}}50%{{transform:scaleY(.2)}}}}',
    f'{S} .sg-needle{{transform:rotate(-48deg)}}{S}.c9 .sg-needle{{animation:sg-needle 3s 6s ease-in-out both}}@keyframes sg-needle{{from{{transform:rotate(56deg)}}to{{transform:rotate(-48deg)}}}}'])

ENTRY = """{ id: 'securing', cls: 'an-securing', ms: 12000, words: ['lashing', 'twistlock', 'lashing-bar', 'msl', 'verified-mass', 'trestle', 'chock', 'securing-manual'], title: t('Keeping the cargo in place'), steps: [
      [t('Why cargo wants to move'), t('A ship at sea rolls from side to side. Say she leans over to 20°. Then about a third of the weight of everything on board pulls sideways. For a container of 30 tonnes that is about 10 tonnes. The swinging adds more on top, above all high on deck. So before she sails, everything is tied down. This is called lashing or securing.')],
      [t('Grip is not enough'), t('Even something very heavy can slide. The rules count on no grip at all between wet steel and steel. On dry steel, they count on a box sliding when the deck leans about 6°, and on rubber or wood at about 17°. That is why wood or rubber mats go under heavy cargo. They help a lot, but a ship can roll further than that. Lashings must do the rest.')],
      [t('How a stack holds together'), t('A container has a strong steel block in each of its eight corners. Twistlocks sit between two boxes: put in, turned, locked. Long lashing bars, often crossed, tie the lower layers to the deck or to a lashing bridge. On big ships they reach the first three to five layers. Higher up, only the twistlocks hold. If one box low in the stack gives way, the whole stack can fall.')],
      [t('The true weight'), t('Heavy boxes belong at the bottom. One on top strains everything below it. But the planner can only get this right if the weight on paper is true. So since July 2016, the weight of every packed container must be checked: put the full box on a scale, or weigh everything that goes in and add the empty box. Without a checked weight, it may not be loaded.')],
      [t('Trucks and trailers'), t('On a ferry, trucks are tied down too. The parking brake goes on, and chocks can block the wheels. Then chains or straps run from strong points on the truck to the deck, best at an angle between 30° and 60°. In general each must hold at least 100 kN, the weight of about 10 tonnes. A trailer without its truck rests on a trestle, because most trailer legs are not made for the sea.')],
      [t('How many lashings?'), t('There is a simple rule of thumb. Add up what the lashings on one side may carry. That must be at least the weight of the cargo, and the same on the other side. A machine of 40 tonnes weighs about 400 kN. With lashings of 100 kN, that makes four on each side. Lashings steeper than 60° do not count here: they hardly stop it from sliding.')],
      [t('Too stable is hard on the cargo'), t('A very stable ship snaps upright quickly. That sounds safe, but it strains the cargo. In our example a ship rolls 16° to each side, and a container stands 40 m above the point she rolls around. If she rolls there and back in 15 seconds, the push sideways is almost half its weight. In 28 seconds it is about a third. So officers look for a balance: stable enough, but not too much.')],
      [t('A night in 2019'), t('In January 2019 a very large ship lost 342 containers north of the Dutch islands. The wind reached force 8, and waves of 6.5 m came from the side. Investigators named four dangers that can add up: a very stable ship that rolls hard, little water under her, water shooting up to the containers, and waves hitting the hull. Losses are rare: about 1,480 of 280 million containers in 2025.')],
      [t('Four good habits'), t('A ship that carries cargo like this has a book on how to tie it down: the cargo securing manual. Four habits make it work. Plan the lashings before loading. Check them before sailing. Look again on the way, and tighten what has come loose. In heavy seas, slow down or change course. And since 2026, a master who loses containers must report it to ships nearby and to the nearest coast.')]] },"""

TERMS = [
    ('twistlock', 'Twistlock', 'A steel lock between the corners of two containers. Turning its cone locks the upper box to the lower one.', ['twistlock', 'twistlocks']),
    ('lashing-bar', 'Lashing bar', 'A long steel bar that ties a container on deck to the ship. A turnbuckle at its lower end pulls it tight.', ['lashing bar', 'lashing bars']),
    ('msl', 'Maximum securing load', 'The most that a lashing may carry, in kilonewtons. For a chain it is half the load at which it breaks. Short: MSL.', ['maximum securing load', 'MSL']),
    ('verified-mass', 'Verified gross mass', 'The checked weight of a packed container: the box and everything in it. Without it, the container may not be loaded. Short: VGM.', ['verified gross mass', 'VGM']),
    ('trestle', 'Trestle', 'A strong stand that holds up the front of a trailer when its truck has driven off.', ['trestle', 'trestles']),
    ('chock', 'Wheel chock', 'A wedge against a wheel, so that a vehicle cannot roll away.', ['chock', 'chocks', 'wheel chock']),
    ('securing-manual', 'Cargo securing manual', 'The book on board that says how the cargo of this ship must be tied down, and with which equipment.', ['cargo securing manual']),
]


def svg():
    return wrap_svg(''.join(f'<g class="sg-sc sg-s{i}">{f()}</g>' for i, f in SC.items()) + TXT)


def glossary():
    """Words on securing cargo, after the words on weather, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:securing\*/.*?/\*end G:securing\*/', '', s, flags=re.S)
    m = '/*end G:weather*/'
    e = s.index(m) + len(m)
    rows = '\n'.join('  { id: "%s", cat: "Cargo", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:securing*/\n' + rows + '\n  /*end G:securing*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('securing', 'roro', svg(), CSS, ENTRY, LABELS, 9)
