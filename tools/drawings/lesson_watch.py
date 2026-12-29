"""How it works: awake on watch (an-watch). Watches, the body clock, six on and six off, what tiredness does, a grounding, hours of rest,
the bridge watch alarm, safety as a system, and what helps.

The numbers that the drawings, texts and tests share (REST, ALARM, SLEEP, ...) are checked in tools/tests/watch.test.mjs.
Sources: STCW Code A-VIII/1 and MLC 2006 (hours of rest, as quoted in MAIB report 8/2014, 1.6.1); IMO MSC.1/Circ.1598 (sleep, body clock, naps, coffee, judging yourself);
Project Horizon research report 2012 (simulator study, 22 hours awake); MAIB report 8/2014 (the grounding of 2013); IMO MSC.128(75) 4.1.2 (alarm times);
MSIS 2 and the IMO page on the ISM Code. The curve of step 2 is a sketch: only its low points, 3 to 5 at night and in the afternoon, come from Circ.1598.
"""
import json
import math
import re
from lessonkit import P, N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install
from lesson_engine import bg, rect, line
from lesson_fire import man, cross, tick

RED, NIGHT, BLUE, PALE, LIGHT = '#C0412A', '#24485F', '#2F6E92', '#E6ECEF', '#9CC3D6'
REST = (10, 77, 2, 6, 14)       # hours in 24, hours in 7 days, parts at most, longest part at least, hours between two rests at most
ALARM = (3, 12, 15, 15, 90)     # minutes to the light (from, to); seconds to the alarm on the bridge, in a cabin, for everyone
SLEEP = (7, 8)                  # hours needed
LOW = ((3, 5), (15, 17))        # low points of the body clock
SPLIT = ((3, 4), (2, 3))        # hours slept in two parts on six on, six off
AFTER = 50                      # minutes from the end of a night watch to sleep
NODDED = 45                     # percent of a group that nodded off at least once, midnight to 6
NAP = (20, 30)                  # minutes that work best; longer than this makes groggy
COFFEE = (15, 30)               # minutes until it starts
DOZE = (30, 15, 230)            # seconds, knots, metres sailed
CARD = '#FFFFFF'


def ring(cx, cy, r1, r2, a, b, c):
    """A piece of a 24-hour dial from hour a to hour b, midnight on top."""
    p = lambda r, h: (cx + r * math.sin(h / 12 * math.pi), cy - r * math.cos(h / 12 * math.pi))
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p(r2, a), p(r2, b), p(r1, b), p(r1, a)
    return f'<path d="M{x1:.1f} {y1:.1f} A{r2} {r2} 0 0 1 {x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} A{r1} {r1} 0 0 0 {x4:.1f} {y4:.1f} Z" fill="{c}" stroke="{N}" stroke-width="2.4"></path>'


def num(x, y, s, a='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{a}">{s}</text>'


def moon(x, y, r=22):
    return f'<path d="M{x} {y - r} A{r} {r} 0 1 0 {x + r} {y + r * .35:.1f} A{r * .82:.1f} {r * .82:.1f} 0 0 1 {x} {y - r} Z" fill="{YELLOW}" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path>'


def bunk(x, y, w=190):
    """Somebody asleep in a bunk."""
    return (rect(x, y + 34, w, 16, STEEL, 3, 3) + rect(x, y - 26, 10, 96, STEEL, 3) + rect(x + w - 10, y - 4, 10, 74, STEEL, 3) + rect(x + 12, y + 14, 50, 20, '#FFFFFF', 2.4, 8)
            + f'<circle cx="{x + 42}" cy="{y + 6}" r="13" fill="#E8B98C" stroke="{N}" stroke-width="2.4"></circle><path d="M{x + 58} {y + 34} V{y + 12} Q{x + 100} {y - 6} {x + w - 12} {y + 14} V{y + 34} Z" fill="{BLUE}" stroke="{N}" stroke-width="2.6"></path>')


def clock(x, y, r=54):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CARD}" stroke="{N}" stroke-width="4"></circle>' + ''.join(line(f'M{x + (r - 11) * math.sin(k * math.pi / 6):.1f} {y - (r - 11) * math.cos(k * math.pi / 6):.1f} L{x + (r - 4) * math.sin(k * math.pi / 6):.1f} {y - (r - 4) * math.cos(k * math.pi / 6):.1f}', N, 2.6) for k in range(12))


def s1():
    o = [bg()]
    for cx, w, cs in ((250, 4, (RUST, BLUE, GREEN)), (750, 6, (RUST, BLUE))):
        o += [ring(cx, 222, 80, 126, k * w, (k + 1) * w, cs[k % len(cs)]) for k in range(24 // w)]
        n = len(cs)
        o += [man(cx + (k - (n - 1) / 2) * 44, 256, 1.05, c) for k, c in enumerate(cs)]
        o += [num(round(cx + 152 * math.sin(h / 12 * math.pi)), round(231 - 146 * math.cos(h / 12 * math.pi)), h) for h in (0, 6, 12, 18)]
        o.append(f'<g transform="translate({cx} 222)"><g class="wt-turn"><path d="M0 -130 L-11 -108 H11 Z M0 -74 V-108" fill="{YELLOW}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path></g></g>')
    return ''.join(o)


KNOTS = ((0, .42), (4, .08), (7, .5), (10, .9), (13, .78), (16, .5), (19, .86), (21, .78), (24, .42))
TX, TW = 90, 860


def alert(h):
    for (a, p), (b, q) in zip(KNOTS, KNOTS[1:]):
        if a <= h <= b:
            k = (1 - math.cos(math.pi * (h - a) / (b - a))) / 2
            return p + (q - p) * k


hx = lambda h: TX + h / 24 * TW
ay = lambda v: 350 - v * 250


def s2():
    o = [f'<rect width="1000" height="440" fill="{CREAM}"></rect>']
    o += [f'<rect x="{hx(a):.0f}" y="40" width="{(b - a) / 24 * TW:.0f}" height="310" fill="{NIGHT}" fill-opacity=".2"></rect>' for a, b in ((0, 6), (21, 24))]
    o += [f'<rect x="{hx(a):.0f}" y="40" width="{(b - a) / 24 * TW:.0f}" height="310" fill="{c}" fill-opacity="{q}"></rect>' for (a, b), c, q in zip(LOW, (RED, ORANGE), (.4, .28))]
    o.append(line(f'M{TX} 40 V350 H{TX + TW}', N, 3) + ''.join(line(f'M{hx(h):.0f} 350 v8', N, 2.4) + num(round(hx(h)), 386, h) for h in range(0, 25, 3)))
    o.append(line('M' + ' L'.join(f'{hx(k / 4):.1f} {ay(alert(k / 4)):.1f}' for k in range(97)), RUST, 6))
    o.append(moon(150, 84) + f'<circle cx="{hx(12):.0f}" cy="80" r="20" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></circle>')
    return ''.join(o) + f'<circle class="wt-dot" r="12" fill="{YELLOW}" stroke="{N}" stroke-width="3.4"></circle>'


def s3():
    X = lambda h: 60 + h / 24 * 880
    o = [bg(CREAM), ''.join(f'<rect x="{X(a):.0f}" y="96" width="220" height="76" fill="{c}" stroke="{N}" stroke-width="3"></rect>' for a, c in ((0, RUST), (6, PALE), (12, RUST), (18, PALE)))]
    o += [man(X(h), 166, .95, YELLOW) for h in (.9, 12.9)]
    o.append(''.join(line(f'M{X(h):.0f} 172 v10', N, 2.4) + num(round(X(h)), 212, h) for h in range(0, 25, 6)))
    first = 6 + AFTER / 60
    for a, (lo, hi) in ((first, SPLIT[0]), (20, SPLIT[1])):
        d = (lo + hi) / 2
        o.append(f'<g class="wt-grow"><rect x="{X(a):.0f}" y="240" width="{d / 24 * 880:.0f}" height="60" fill="{BLUE}" stroke="{N}" stroke-width="3" rx="8"></rect></g>' + num(round(X(a + d / 2)), 279, 'z z z'))
    o.append(line(f'M{X(6):.0f} 240 V300 M{X(6):.0f} 270 H{X(first):.0f}', RED, 5))
    return ''.join(o)


def s4():
    o = [f'<rect width="1000" height="440" fill="{NIGHT}"></rect><clipPath id="wtw"><rect x="60" y="36" width="560" height="250" rx="10"></rect></clipPath><g clip-path="url(#wtw)"><rect x="60" y="36" width="560" height="150" fill="#0F2A3B"></rect><rect x="60" y="186" width="560" height="100" fill="#1B4258"></rect>']
    o += [f'<circle cx="{x}" cy="{y}" r="2.6" fill="{CREAM}"></circle>' for x, y in ((110, 70), (190, 110), (270, 64), (420, 90), (520, 66), (580, 128))]
    o.append(f'<g transform="translate(350 190)"><g class="wt-near"><path d="M-92 -16 H92 L76 24 H-76 Z" fill="{RUST}" stroke="{N}" stroke-width="2"></path><path d="M-36 -62 H36 V-16 H-36 Z" fill="{CREAM}" stroke="{N}" stroke-width="2"></path><circle cx="-50" cy="-24" r="6" fill="{RED}"></circle><circle cx="50" cy="-24" r="6" fill="#58B368"></circle><circle cy="-76" r="5" fill="{YELLOW}"></circle></g></g>')
    o.append('<g class="wt-lid"><rect x="60" y="-90" width="560" height="126" fill="#0B2233"></rect></g><g class="wt-lid2"><rect x="60" y="286" width="560" height="126" fill="#0B2233"></rect></g></g>')
    o.append(f'<rect x="60" y="36" width="560" height="250" rx="10" fill="none" stroke="{STEEL}" stroke-width="12"></rect>' + rect(30, 316, 620, 124, STEEL, 3, 8) + ''.join(rect(70 + i * 110, 338, 80, 44, '#12384C', 2.4, 4) for i in range(5)))
    o.append(f'<g class="wt-nod">{man(340, 452, 2.7, ORANGE)}</g>')
    o += [rect(676, y, 300, 112, CREAM, 2, 10) for y in (36, 164, 292)]
    return ''.join(o)


DASH = 'stroke-dasharray="14 9"'


def s5():
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="250" width="1000" height="190" fill="{SEA}"></rect>']
    o.append(f'<path d="M850 440 L872 300 L905 262 L934 300 L962 240 L1000 280 V440 Z" fill="#7A6A55" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path><path d="M948 250 L954 150 H976 L982 262" fill="{CREAM}" stroke="{N}" stroke-width="3"></path><path d="M950 214 H980 M952 182 H978" stroke="{RED}" stroke-width="13"></path><rect x="954" y="132" width="22" height="18" fill="{YELLOW}" stroke="{N}" stroke-width="2.6"></rect>')
    for i in range(4):
        x = 127 + i * 175
        o.append(f'<path fill-rule="evenodd" d="M{x} 86 h90 v268 h-90 Z M{x + 45} 190 a34 54 0 1 0 .1 0 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3"></path>')
    o.append(line('M120 250 H830', RED, 4, 'stroke-dasharray="4 12"'))
    o.append(f'<g class="wt-run"><path d="M-62 -2 H54 L42 24 H-52 Z" fill="{RUST}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path><path d="M-54 -2 V-30 H-24 V-2 Z" fill="{CREAM}" stroke="{N}" stroke-width="2.6"></path><path d="M-16 -2 V-11 H40 V-2 Z" fill="{STEEL}" stroke="{N}" stroke-width="2"></path></g>')
    return ''.join(o)


def s6():
    X = lambda h: 60 + h / 24 * 880
    o = [bg(CREAM)]
    for a, b, c in ((0, 6, BLUE), (6, 13, PALE), (13, 17, BLUE), (17, 24, PALE)):
        o.append(f'<rect x="{X(a):.0f}" y="96" width="{(b - a) / 24 * 880:.0f}" height="66" fill="{c}" stroke="{N}" stroke-width="3"></rect>')
    o.append(moon(X(3), 129, 18) + moon(X(15), 129, 18))
    o.append(line(f'M{X(6):.0f} 178 v32 H{X(13):.0f} v-32', N, 3))
    for d in range(7):
        x = 60 + d * 128
        o.append(rect(x, 286, 112, 70, PALE, 2.6) + f'<g class="wt-grow"><rect x="{x}" y="286" width="{11 / 24 * 112:.0f}" height="70" fill="{BLUE}" stroke="{N}" stroke-width="2.6"></rect></g>')
    return ''.join(o)


def s7():
    o = [bg()]
    x = [26 + i * 242 for i in range(4)]
    for i in range(4):
        o.append(rect(x[i], 96, 222, 230, CARD, 3, 10))
        if i:
            o.append(arrow(x[i] - 20, 211, x[i] - 2, 211, color=N, w=5, head=12))
    o.append(rect(x[0] + 46, 178, 130, 106, STEEL, 3, 8) + f'<circle class="wt-blink" cx="{x[0] + 111}" cy="150" r="22" fill="{YELLOW}" stroke="{N}" stroke-width="3"></circle><circle cx="{x[0] + 111}" cy="234" r="30" fill="{RED}" stroke="{N}" stroke-width="4"></circle>')
    horn = lambda a, y: f'<path d="M{a} {y - 14} h20 l32 -24 v76 l-32 -24 h-20 Z" fill="{ORANGE}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path><g class="wt-blink">{line(f"M{a + 66} {y - 16} q14 16 0 32 M{a + 82} {y - 30} q28 30 0 60", RED, 5)}</g>'
    o.append(f'<g class="o7" style="--d: 2.4s">{horn(x[1] + 60, 152)}{man(x[1] + 110, 316, 1.7, ORANGE)}</g>')
    o.append(f'<g class="o7" style="--d: 4.2s">{horn(x[2] + 60, 150)}{bunk(x[2] + 16, 236)}</g>')
    o.append(f'<g class="o7" style="--d: 6.4s">{horn(x[3] + 60, 150)}' + ''.join(man(x[3] + 48 + k * 42, 312, 1.4, c) for k, c in enumerate((BLUE, GREEN, YELLOW, RUST))) + '</g>')
    return ''.join(o)


def s8():
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="330" width="640" height="110" fill="{SEA}"></rect><rect x="640" y="330" width="360" height="110" fill="#CFC6B4"></rect>']
    o.append(f'<path d="M40 292 H420 L388 366 H78 Z" fill="{RUST}" stroke="{N}" stroke-width="3.4" stroke-linejoin="round"></path>' + rect(66, 176, 96, 116, CREAM, 3, 3) + ''.join(rect(78 + i * 28, 190, 18, 14, NIGHT, 1.4) for i in range(3)) + ''.join(rect(190 + i * 52, 262, 48, 30, c, 2) for i, c in enumerate((BLUE, YELLOW, GREEN, RUST))))
    o.append(man(114, 288, 1.15, NIGHT))
    o.append(rect(724, 130, 200, 200, CARD, 3.4, 4) + ''.join(rect(742 + i * 44, 146 + j * 46, 30, 28, LIGHT, 1.8) for i in range(4) for j in range(2)) + man(824, 326, 1.3, GREEN) + rect(700, 112, 248, 18, STEEL, 3))
    o.append(f'<g class="wt-go">{line("M430 250 C520 180 610 180 706 214", BLUE, 6, DASH)}{arrow(690, 206, 708, 215, color=BLUE, w=6, head=16)}</g>')
    o.append(f'<g class="wt-go">{line("M706 296 C620 340 520 330 436 306", GREEN, 6, DASH)}{arrow(452, 311, 434, 305, color=GREEN, w=6, head=16)}</g>')
    return ''.join(o)


def s9():
    o = [bg()]
    x = [18 + i * 244 for i in range(4)]
    o += [rect(a, 60, 232, 300, CARD, 3, 10) for a in x]
    o.append(f'<rect x="{x[0] + 3}" y="63" width="226" height="294" rx="8" fill="{NIGHT}" fill-opacity=".45"></rect>' + moon(x[0] + 116, 134, 28) + bunk(x[0] + 21, 250))
    c = (x[1] + 116, 200)
    o.append(clock(*c, 84) + f'<path d="M{c[0]} {c[1]} V{c[1] - 70} A70 70 0 0 1 {c[0] + 70 * math.sin(math.radians(NAP[0] * 6)):.1f} {c[1] - 70 * math.cos(math.radians(NAP[0] * 6)):.1f} Z" fill="{GREEN}" fill-opacity=".6"></path><g transform="translate({c[0]} {c[1]})"><g class="wt-nap">{line("M0 0 V-68", N, 6)}</g></g>')
    a = x[2] + 58
    o.append(f'<path d="M{a} 190 H{a + 96} V262 Q{a + 96} 290 {a + 68} 290 H{a + 28} Q{a} 290 {a} 262 Z" fill="{RUST}" stroke="{N}" stroke-width="3.4"></path><path d="M{a + 96} 208 q38 0 34 30 q-4 26 -36 24" fill="none" stroke="{N}" stroke-width="9"></path><g class="wt-steam">{line(f"M{a + 26} 172 q-14 -18 0 -36 M{a + 50} 172 q-14 -18 0 -36 M{a + 74} 172 q-14 -18 0 -36", GREY, 5)}</g>')
    a = x[3]
    o.append(man(a + 68, 330, 1.9, ORANGE) + man(a + 166, 330, 1.9, BLUE) + f'<path d="M{a + 34} 92 h110 a14 14 0 0 1 14 14 v52 a14 14 0 0 1 -14 14 h-64 l-14 22 l-4 -22 h-28 a14 14 0 0 1 -14 -14 v-52 a14 14 0 0 1 14 -14 Z" fill="{CREAM}" stroke="{N}" stroke-width="3"></path>' + num(a + 92, 142, 'z z z ?'))
    return ''.join(o)


SC = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9}
LAB = {
    'three': 'Three officers', 'w4': '4 hours on, 8 off', 'two': 'Two officers', 'w6': '6 hours on, 6 off',
    'awake': 'Wide awake', 'sleepy': 'Sleepy', 'low': 'Lowest: 3 to 5', 'dip': 'A dip: 3 to 5', 'need': 'You need 7 to 8 hours of sleep',
    'on': 'On watch', 'off': 'Off watch', 'fall': '50 minutes until asleep', 'p1': '3 to 4 hours', 'p2': '2 to 3 hours', 'short': 'Too little, and in two pieces',
    'mic': 'Asleep for 30 s', 'sail': 'at 15 knots: 230 m', 'h22': '22 hours awake', 'alc': 'like too much alcohol', 'self': 'You do not notice', 'self2': 'how tired you are',
    'g1': 'Tired', 'g2': 'Alone', 'g3': 'Alarm off', 'g4': 'False hours', 'gap': 'Every safeguard has a hole', 'time': '03:30',
    'r10': '10 hours of rest in every 24', 'r6': '6 hours or more', 'r4': 'The other part', 'r14': 'At most 14 hours between', 'r77': '77 hours of rest in every 7 days',
    'a1': 'A light flashes', 'a2': 'Alarm on the bridge', 'a3': 'Alarm in a cabin', 'a4': 'Everyone is called', 't1': 'after 3 to 12 min', 't2': '+ 15 s', 't3': '+ 15 s', 't4': '+ 90 s',
    'near': 'Report of a near miss', 'better': 'A safer way to work', 'last': 'The master has the final word', 'ash': 'One contact ashore', 'blame': 'Nobody is blamed',
    'h1': 'Sleep: the only cure', 'h2': 'A nap: 20 minutes', 'h3': 'Coffee: for a while', 'h4': 'Say it in time'}
LABELS = ', '.join(f"wt_{k}: t('{v}')" for k, v in LAB.items())
TXT = labels('wt', [
    (250, 42, 'middle', 1, .3, 'three'), (250, 422, 'middle', 1, .8, 'w4'), (750, 42, 'middle', 1, 2.2, 'two'), (750, 422, 'middle', 1, 2.7, 'w6'),
    (104, 30, 'start', 2, .2, 'awake'), (104, 342, 'start', 2, .6, 'sleepy'), (238, 178, 'middle', 2, 2.2, 'low'), (664, 330, 'middle', 2, 5.6, 'dip'), (520, 426, 'middle', 2, 7.6, 'need'),
    (170, 80, 'middle', 3, .3, 'on'), (390, 80, 'middle', 3, .8, 'off'), (610, 80, 'middle', 3, .3, 'on'), (830, 80, 'middle', 3, .8, 'off'),
    (60, 372, 'start', 3, 2, 'fall'), (376, 334, 'middle', 3, 3, 'p1'), (839, 334, 'middle', 3, 4.4, 'p2'), (940, 412, 'end', 3, 6, 'short'),
    (826, 84, 'middle', 4, 1, 'mic'), (826, 124, 'middle', 4, 1.6, 'sail'), (826, 212, 'middle', 4, 4, 'h22'), (826, 252, 'middle', 4, 4.6, 'alc'), (826, 340, 'middle', 4, 7, 'self'), (826, 380, 'middle', 4, 7.4, 'self2'),
    (172, 70, 'middle', 5, 1, 'g1'), (347, 70, 'middle', 5, 2.6, 'g2'), (522, 70, 'middle', 5, 4.2, 'g3'), (697, 70, 'middle', 5, 5.8, 'g4'), (480, 408, 'middle', 5, 7, 'gap'), (900, 110, 'middle', 5, 8, 'time'),
    (500, 56, 'middle', 6, .3, 'r10'), (60, 196, 'start', 6, 1.4, 'r6'), (610, 196, 'middle', 6, 2.2, 'r4'), (408, 242, 'middle', 6, 3.4, 'r14'), (500, 400, 'middle', 6, 5.4, 'r77'),
    (137, 70, 'middle', 7, .4, 't1'), (379, 70, 'middle', 7, 2.4, 't2'), (621, 70, 'middle', 7, 4.2, 't3'), (863, 70, 'middle', 7, 6.4, 't4'),
    (137, 368, 'middle', 7, .6, 'a1'), (379, 404, 'middle', 7, 2.6, 'a2'), (621, 368, 'middle', 7, 4.4, 'a3'), (863, 404, 'middle', 7, 6.6, 'a4'),
    (540, 150, 'middle', 8, .8, 'near'), (560, 364, 'middle', 8, 3.4, 'better'), (230, 412, 'middle', 8, 6.6, 'last'), (824, 90, 'middle', 8, 2, 'ash'), (556, 262, 'middle', 8, 5, 'blame'),
    (134, 404, 'middle', 9, .4, 'h1'), (378, 40, 'middle', 9, 2.2, 'h2'), (622, 404, 'middle', 9, 4.4, 'h3'), (866, 40, 'middle', 9, 6.6, 'h4')])
S = '.an.an-watch'
every = lambda cls, st: ','.join(f'{S}.c{i} .{cls}' for i in st)
RUN = (90, 905)
CSS = ''.join([
    step_css(S, 9), f'{S} .wt-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .wt-s{i}' for i in SC) + '{opacity:1}',
    every('wt-turn', (1,)) + '{animation:wt-turn 11s linear infinite}@keyframes wt-turn{to{transform:rotate(360deg)}}',
    f'{S} .wt-dot{{transform:translate({hx(4):.1f}px,{ay(alert(4)):.1f}px)}}{S}.c2 .wt-dot{{animation:wt-dot 11s linear infinite}}@keyframes wt-dot{{' + ''.join(f'{k / 48 * 100:.4g}%{{transform:translate({hx(k / 2):.1f}px,{ay(alert(k / 2)):.1f}px)}}' for k in range(49)) + '}',
    f'{S} .wt-grow{{transform-box:fill-box;transform-origin:0 50%}}' + every('wt-grow', (3, 6)) + '{animation:wt-grow 1.6s 2.6s ease-out both}@keyframes wt-grow{from{transform:scaleX(0)}to{transform:none}}',
    f'{S} .wt-near{{transform:scale(1)}}' + every('wt-near', (4,)) + '{animation:wt-near 9s ease-in both}@keyframes wt-near{from{transform:scale(.2)}to{transform:scale(1)}}',
    every('wt-lid', (4,)) + '{animation:wt-lid 9s ease-in-out both}@keyframes wt-lid{0%,14%,46%,62%,100%{transform:none}22%,40%{transform:translateY(126px)}70%,82%{transform:translateY(110px)}}',
    every('wt-lid2', (4,)) + '{animation:wt-lid2 9s ease-in-out both}@keyframes wt-lid2{0%,14%,46%,62%,100%{transform:none}22%,40%{transform:translateY(-126px)}70%,82%{transform:translateY(-110px)}}',
    every('wt-nod', (4,)) + '{animation:wt-nod 9s ease-in-out both}@keyframes wt-nod{0%,14%,46%,62%,100%{transform:none}24%,40%{transform:translateY(12px)}72%,82%{transform:translateY(9px)}}',
    f'{S} .wt-run{{transform:translate({RUN[1] - 90}px,246px)}}{S}.c5 .wt-run{{animation:wt-run 8s linear both}}@keyframes wt-run{{from{{transform:translate({RUN[0]}px,246px)}}96%{{transform:translate({RUN[1] - 90}px,246px)}}98%{{transform:translate({RUN[1] - 90}px,240px) rotate(-5deg)}}to{{transform:translate({RUN[1] - 90}px,246px)}}}}',
    every('wt-blink', (7,)) + '{animation:wt-blink .7s linear infinite alternate}@keyframes wt-blink{from{opacity:1}to{opacity:.25}}',
    every('wt-go', (8,)) + '{animation:wt-go 1.4s ease-in-out infinite alternate}@keyframes wt-go{from{opacity:1}to{opacity:.55}}',
    f'{S} .wt-nap{{transform:rotate({NAP[0] * 6}deg)}}{S}.c9 .wt-nap{{animation:wt-nap 5s 1.6s ease-out both}}@keyframes wt-nap{{from{{transform:none}}to{{transform:rotate({NAP[0] * 6}deg)}}}}',
    every('wt-steam', (9,)) + '{animation:wt-steam 2.4s ease-in-out infinite alternate}@keyframes wt-steam{from{transform:translateY(5px);opacity:.5}to{transform:translateY(-6px);opacity:1}}'])

ENTRY = """{ id: 'watch', cls: 'an-watch', ms: 12000, words: ['watch-duty', 'lookout', 'microsleep', 'hours-of-rest', 'bnwas', 'near-miss', 'safety-system'], title: t('Awake on watch'), steps: [
      [t('A ship never sleeps'), t('At sea, someone looks out and someone looks after the engine, day and night. The crew take turns, and each turn is called a watch. With three officers, each often works 4 hours and then has 8 hours off, twice a day. Many small ships have only two: 6 hours on and 6 hours off, for weeks. In port there is cargo work too. So it is easy to get too tired.')],
      [t('The clock in your body'), t('Your body clock wants you asleep at night, even when you are rested. Its lowest point is between 3 and 5 in the morning, with a smaller dip between 3 and 5 in the afternoon. Most people need 7 to 8 hours of good sleep a day. Sleep in short pieces helps less than one long sleep. The curve is a sketch: everyone is a little different.')],
      [t('Six on, six off'), t('Six hours off are not six hours of sleep. In a study with ship simulators, it took 50 minutes on average after a night watch before people slept. On this rota they slept in two pieces, of 3 to 4 hours and 2 to 3 hours. In one group, about 45% of those on watch from midnight to 6 nodded off at least once.')],
      [t('What tiredness does'), t('Tired people react slowly, skip steps and choose the easy way. Worst of all, they judge themselves badly. After about 22 hours awake, people do as badly as with double the alcohol that drivers may have in most of Europe. The brain can also switch off for some seconds: a microsleep. In 30 seconds, a ship at 15 knots sails about 230 metres.')],
      [t('Aground at half past three'), t('In 2013 a small cargo ship ran aground off England at 03:30. The officer on watch had been asleep for about three hours. Two days before, he had worked 17 hours. He was alone, although someone should have been the lookout. The alarm that should have woken him was off. And the hours in the books were false. Nobody was hurt, but it took more than one mistake: every safeguard had a hole.')],
      [t('The right to rest'), t('World rules give every seafarer at least 10 hours of rest in any 24 hours, and 77 hours in any 7 days. The 10 hours may be split into 2 parts at most, and one of them must be at least 6 hours long. Between two rests there may be no more than 14 hours. The hours are written down, and inspectors check them. In an emergency everyone helps, and rests afterwards.')],
      [t('The alarm that checks on you'), t('Every 3 to 12 minutes a light flashes on the bridge, and the officer presses a button. No answer? After 15 seconds an alarm sounds on the bridge. After 15 more it sounds in the cabin of the master or another officer. After 90 more it calls other crew. On large ships that last step may take up to 3 minutes. The alarm only helps if it is switched on.')],
      [t('Safety as a system'), t('A ferry disaster in 1987 helped to change how the world thinks about safety. Since 1998, one type of ship after another has had to follow a plan. The company writes down how to work safely and checks itself every year. The crew report near misses, so that others can learn, and nobody is blamed for a report. One person ashore can speak to the top of the company. On board, the master has the final word on safety.')],
      [t('What helps'), t('Only sleep takes tiredness away. A nap of about 20 minutes helps for a while, but after more than 30 minutes you can wake up groggy. Coffee starts to work after 15 to 30 minutes, and hours later it can still keep you awake. So say it in time when you are too tired. A good crew then changes the plan: a second person on the bridge, a swap, or a ship that waits.')]] },"""

TERMS = [
    ('watch-duty', 'Watch', 'A turn of duty on the bridge or in the engine room, often 4 or 6 hours long. The crew take turns, so that the ship is looked after day and night.', ['on watch', 'night watch']),
    ('lookout', 'Lookout', 'The person who does nothing but look and listen for ships, lights and dangers, and tells the officer. In the dark, the officer should not be alone on the bridge.', ['lookout', 'look-out']),
    ('microsleep', 'Microsleep', 'A few seconds of sleep that come without warning while you are working. The brain stops taking in what the eyes and ears tell it.', ['microsleep', 'microsleeps']),
    ('hours-of-rest', 'Hours of rest', 'The rest that every seafarer must get: at least 10 hours in any 24 hours and 77 hours in any 7 days.', ['hours of rest']),
    ('near-miss', 'Near miss', 'Something that almost became an accident. Crews report it, so that the next time it does not go wrong.', ['near miss', 'near misses']),
    ('safety-system', 'Safety management system', 'The written plan of a shipping company for working safely: who does what, how to report, and how to check that it really happens. The ISM Code asks for it.', ['safety management system']),
]


def svg():
    return wrap_svg(''.join(f'<g class="wt-sc wt-s{i}">{f()}</g>' for i, f in SC.items()) + TXT)


def glossary():
    """Words on watchkeeping, after the words on lifeboats, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:watch\*/.*?/\*end G:watch\*/', '', s, flags=re.S)
    m = '/*end G:lifeboats*/'
    e = s.index(m) + len(m)
    rows = '\n'.join('  { id: "%s", cat: "Safety on board", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:watch*/\n' + rows + '\n  /*end G:watch*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('watch', 'enclosed', svg(), CSS, ENTRY, LABELS, 9)
