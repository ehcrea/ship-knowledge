"""How it works: calling for help at sea (an-radio). VHF and the horizon, the three urgent words, the red button, the spoken call, sea areas, the EPIRB, the radar transponder, the rescue, listening and false alarms.

The numbers that the drawings, texts and tests share (VHF, SEA_MILES, HOURS, SART) are checked in tools/tests/radio.test.mjs.
"""
import json
import math
import re
from lessonkit import P, N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, wrap_svg, install
from lesson_engine import bg, rect, line
from lesson_fire import man, flame, cross, tick

RED, WARM, PALE, WATER, DARK, SAND = '#C0412A', '#F3D9C2', '#E6ECEF', '#7FB2CC', '#24485F', '#D9C7A0'
VHF = (16, 81, 29)          # height of the ship's and of the coast station's antenna (m), range (nautical miles)
SEA_MILES = (30, 150)       # usual reach of sea areas A1 and A2, in nautical miles ("about")
HOURS = 48                  # the beacon must send for at least this long
SART = (12, 1, 5)           # dots on the radar, least height above the sea (m), least range for a ship's radar (nautical miles)


def waves(x, y, a, n=3, c=RED, r0=20, dr=16, w=4, cls='ra-wave'):
    """n arcs spreading from (x, y) in the direction a (degrees, 0 is to the right, 90 is up)."""
    o = []
    for i in range(n):
        r, p, q = r0 + i * dr, math.radians(a - 34), math.radians(a + 34)
        o.append(f'<path class="{cls}" style="animation-delay:{i * .28:.2f}s" d="M{x + r * math.cos(p):.1f} {y - r * math.sin(p):.1f} A{r} {r} 0 0 0 {x + r * math.cos(q):.1f} {y - r * math.sin(q):.1f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"></path>')
    return ''.join(o)


def ship(x, y, k=1.0, hull=RUST, flip=1, cls=''):
    """A small cargo ship on the waterline (x, y), bow to the right."""
    return (f'<g transform="translate({x} {y}) scale({flip * k} {k})"><g class="{cls}" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"><path d="M-70 -20 H52 L74 -28 L62 8 H-62 Q-70 -4 -70 -20 Z" fill="{hull}"></path>'
            f'<path d="M-60 -20 V-52 H-28 V-20 Z M-56 -52 V-64 H-32 V-52 Z" fill="#FFFFFF"></path><path d="M-18 -20 V-32 H42 V-20 Z" fill="{GREY}"></path><path d="M-44 -64 V-92" fill="none"></path></g></g>')


def mast(x, y, h):
    """A lattice radio mast with its foot at (x, y)."""
    b = h * .13
    return line(f'M{x - b:.0f} {y} L{x} {y - h} L{x + b:.0f} {y}' + ''.join(f' M{x - b * (1 - q):.1f} {y - h * q:.0f} L{x + b * (1 - q - .2):.1f} {y - h * (q + .2):.0f} M{x + b * (1 - q):.1f} {y - h * q:.0f} L{x - b * (1 - q - .2):.1f} {y - h * (q + .2):.0f}' for q in (0, .2, .4, .6)), N, 3)


def sat(x, y, k=1.0):
    return f'<g transform="translate({x} {y}) scale({k}) rotate(-14)" stroke="{N}" stroke-width="2.4"><path d="M-58 -13 H-20 V13 H-58 Z M20 -13 H58 V13 H20 Z" fill="{DARK}"></path><path d="M-39 -13 V13 M39 -13 V13" stroke="{CREAM}"></path><path d="M-16 -18 H16 V18 H-16 Z" fill="{YELLOW}"></path><path d="M-10 18 A12 12 0 0 0 10 18 Z" fill="{CREAM}"></path></g>'


def raft(x, y, k=1.0):
    return f'<g transform="translate({x} {y}) scale({k})"><g class="ra-bob"><path d="M-62 -8 Q0 -92 62 -8 Z" fill="{ORANGE}" stroke="{N}" stroke-width="3"></path><path d="M-18 -12 Q0 -48 18 -12 Z" fill="{DARK}"></path><rect x="-72" y="-14" width="144" height="24" rx="12" fill="{N}"></rect></g></g>'


def dash(d, c=RED, w=4):
    return f'<path class="ra-flow" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="12 10" stroke-linecap="round"></path>'


def s1():
    y = lambda x: 290 + (x - 500) ** 2 / 1800
    top = lambda x: y(420) + (420 - 500) / 900 * (x - 420)
    o = [bg(), f'<path d="M0 {y(0):.0f} ' + ' '.join(f'L{x} {y(x):.1f}' for x in range(40, 1001, 40)) + f' V440 H0 Z" fill="{SEA}" stroke="{WATER}" stroke-width="3"></path>']
    o.append(f'<path d="M800 {y(800):.0f} Q850 334 890 340 T1000 330 V440 H800 Z" fill="{SAND}" stroke="{N}" stroke-width="2.4"></path>')
    o.append(ship(150, 364, .72, RUST) + line(f'M118 306 V{top(118):.0f}', N, 4) + mast(880, 342, 342 - top(880)))
    o.append(dash(f'M118 {top(118):.1f} L880 {top(880):.1f}') + waves(118, top(118), 5, 3) + waves(880, top(880), 184, 3))
    o.append(f'<circle cx="420" cy="{y(420):.1f}" r="7" fill="{RED}"></circle>')
    return ''.join(o)


def s2():
    o = [bg('#FFFFFF')]
    for i, (c, d) in enumerate(((WARM, RED), ('#F6E6BC', '#B07F1E'), ('#D5E6EE', STEEL))):
        y = 22 + i * 136
        o.append(f'<g class="ra-pop" style="animation-delay:{.3 + i * 1.6}s"><rect x="20" y="{y}" width="960" height="122" rx="10" fill="{c}"></rect><rect x="20" y="{y}" width="14" height="122" rx="5" fill="{d}"></rect></g>')
    o.append(f'<path d="M800 124 h160" stroke="{WATER}" stroke-width="5"></path><g transform="rotate(16 880 110)">{ship(880, 112, .78)}</g>{flame(862, 80, .42)}')
    o.append(ship(880, 252, .78, GREEN) + f'<path d="M800 262 h160" stroke="{WATER}" stroke-width="5"></path>' + cross(816, 238, 11))
    o.append(f'<path d="M800 392 h160" stroke="{WATER}" stroke-width="5"></path><g transform="translate(880 374) rotate(-12)"><rect x="-46" y="-24" width="92" height="42" fill="{RUST}" stroke="{N}" stroke-width="2.6"></rect><path d="M-30 -24 V18 M-15 -24 V18 M0 -24 V18 M15 -24 V18 M30 -24 V18" stroke="{N}" stroke-width="1.6"></path></g>')
    return ''.join(o)


def s3():
    o = [bg(), rect(40, 96, 430, 260, '#33424C', 3, 14), rect(70, 126, 210, 96, '#BFD8C5', 2.6, 5)]
    o.append(''.join(f'<rect x="{70 + i % 4 * 54}" y="{246 + i // 4 * 44}" width="44" height="32" rx="5" fill="{GREY}" stroke="{N}" stroke-width="2"></rect>' for i in range(8)))
    o.append(rect(326, 214, 116, 116, CREAM, 2.6, 8) + f'<g class="ra-lid"><path d="M326 214 L342 146 H426 L442 214 Z" fill="{YELLOW}" fill-opacity=".85" stroke="{N}" stroke-width="2.6"></path></g><g class="ra-press"><circle cx="384" cy="272" r="38" fill="{RED}" stroke="{N}" stroke-width="3"></circle></g>')
    o.append(line('M470 190 H540 V84', N, 5) + waves(550, 120, -4, 3, RED, 24, 22, 5))
    o.append(f'<path d="M660 176 H1000 V210 H660 Z" fill="{SEA}"></path>' + ship(790, 176, .95, GREEN) + f'<path d="M660 372 Q760 350 1000 356 V400 H660 Z" fill="{SAND}"></path>' + mast(930, 358, 110) + rect(730, 304, 120, 56, '#FFFFFF', 2.6, 3) + ''.join(rect(744 + i * 34, 320, 22, 18, DARK, 1.6) for i in range(3)))
    o.append(''.join(f'<circle class="ra-led" cx="{x}" cy="{y}" r="9" fill="{RED}" stroke="{N}" stroke-width="2"></circle>' for x, y in ((749, 96), (790, 290))))
    o.append(dash('M640 122 L700 122') + dash('M632 150 L716 292'))
    return ''.join(o)


def s4():
    o = [bg(), rect(640, 40, 330, 360, '#FFFFFF', 3, 10)]
    for i in range(6):
        y = 52 + i * 66
        o.append(f'<g class="ra-pop" style="animation-delay:{.4 + i * 1.3:.1f}s"><circle cx="56" cy="{y}" r="23" fill="{RED if i == 0 else CREAM}" stroke="{N}" stroke-width="2.6"></circle></g>')
    o.append(f'<g stroke="{N}" stroke-width="3" stroke-linejoin="round"><path d="M700 398 V300 Q700 262 748 256 H786 Q834 262 834 300 V398 Z" fill="{GREEN}"></path><circle cx="768" cy="204" r="46" fill="#E9C6A2"></circle><path d="M722 200 Q722 150 768 150 Q814 150 814 200 Q800 180 768 180 Q736 180 722 200 Z" fill="{N}"></path><path d="M818 330 L862 268 L846 236" fill="none" stroke-width="26" stroke-linecap="round"></path><path d="M818 330 L862 268 L846 236" fill="none" stroke="{GREEN}" stroke-width="20" stroke-linecap="round"></path><rect x="826" y="196" width="28" height="50" rx="8" fill="#33424C"></rect></g>')
    o.append(waves(868, 210, 8, 3, RED, 14, 18, 5))
    return ''.join(o)


def s5():
    X = (0, 80, 290, 520, 800, 1000)
    o = [bg()] + [f'<rect x="{a}" y="250" width="{b - a}" height="190" fill="{c}"></rect>' for a, b, c in zip(X, X[1:], (SAND, '#BBD9CB', '#CFE1D2', SEA, PALE))]
    o += [f'<path d="M{x} 250 V440" stroke="{N}" stroke-width="2" stroke-dasharray="8 7"></path>' for x in X[2:5]] + [f'<path d="M0 250 H1000" stroke="{N}" stroke-width="2.4"></path>']
    o.append(mast(44, 250, 150) + ship(200, 250, .55, RUST, -1) + ship(425, 250, .55, GREEN, -1) + ship(690, 250, .55, RUST) + f'<path d="M830 250 L862 208 L890 232 L922 190 L968 250 Z" fill="#FFFFFF" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path>')
    o.append(waves(44, 100, 0, 3, RED, 18, 18) + dash('M96 100 Q170 110 214 196') + dash('M96 92 Q290 60 440 196'))
    o.append(sat(640, 70, .95) + dash('M668 100 L672 194') + sat(900, 60, .8) + dash('M880 90 L700 192', STEEL))
    return ''.join(o)


def s6():
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="300" width="1000" height="140" fill="{SEA}"></rect>']
    o.append(f'<g class="ra-sink"><g transform="rotate(-34 130 330)">{ship(130, 322, 1.15)}</g></g><rect y="300" width="1000" height="140" fill="{SEA}" fill-opacity=".72"></rect>' + f'<path d="M660 300 Q700 262 780 266 T1000 250 V440 H700 Q690 350 660 300 Z" fill="{SAND}" stroke="{N}" stroke-width="2.4"></path>')
    o.append(f'<g class="ra-bob"><path d="M326 330 Q318 306 326 280 H354 Q362 306 354 330 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path><path d="M340 280 V226" stroke="{N}" stroke-width="4"></path><circle class="ra-led" cx="340" cy="276" r="7" fill="{RED}"></circle><rect x="320" y="304" width="40" height="9" fill="{RED}"></rect></g>')
    o.append(dash('M350 214 L486 96') + sat(520, 66, 1.05) + dash('M556 96 L734 214'))
    o.append(f'<g stroke="{N}" stroke-width="3"><path d="M752 268 V236" stroke-width="7"></path><path d="M722 202 A40 40 0 0 0 778 250 Z" fill="{CREAM}"></path><path d="M750 226 L734 214"></path></g>' + dash('M786 240 Q820 206 852 226', STEEL))
    o.append(rect(840, 200, 130, 62, '#FFFFFF', 2.8, 3) + ''.join(rect(854 + i * 28, 218, 18, 18, DARK, 1.6) for i in range(4)))
    return ''.join(o)


def s7():
    cx, cy, R = 770, 220, 196
    o = [bg(), f'<rect y="316" width="540" height="124" fill="{SEA}"></rect>', raft(170, 330, 1.35), line('M196 262 V160', N, 5) + rect(182, 130, 28, 40, ORANGE, 2.6, 7), waves(214, 148, 8, 3, RED, 18, 20, 5)]
    o.append(ship(430, 322, .85, DARK, -1) + waves(462, 236, 176, 3, STEEL, 20, 16, 4))
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R + 12}" fill="#33424C"></circle><circle cx="{cx}" cy="{cy}" r="{R}" fill="#0F2E2A" stroke="{N}" stroke-width="3"></circle>' + ''.join(f'<circle cx="{cx}" cy="{cy}" r="{R * q / 3:.0f}" fill="none" stroke="#4F8C78" stroke-width="1.6"></circle>' for q in (1, 2)))
    o.append(f'<g class="ra-sweep" style="transform-origin:{cx}px {cy}px"><path d="M{cx} {cy} L{cx + R} {cy} A{R} {R} 0 0 0 {cx + R * math.cos(.5):.0f} {cy - R * math.sin(.5):.0f} Z" fill="#6FE0B0" fill-opacity=".28"></path></g>')
    a = math.radians(38)
    o += [f'<circle class="ra-dot" style="animation-delay:{.8 + i * .16:.2f}s" cx="{cx + (46 + i * 12) * math.cos(a):.1f}" cy="{cy - (46 + i * 12) * math.sin(a):.1f}" r="{5 if i else 6.5}" fill="{"#B9F5D8" if i else YELLOW}"></circle>' for i in range(SART[0])]
    return ''.join(o)


def s8():
    o = [f'<rect width="1000" height="440" fill="{SEA}"></rect>', f'<path d="M0 0 H200 Q236 110 206 220 T230 440 H0 Z" fill="{SAND}" stroke="{N}" stroke-width="2.4"></path>', rect(38, 176, 130, 72, '#FFFFFF', 3, 3) + ''.join(rect(52 + i * 28, 196, 18, 20, DARK, 1.6) for i in range(4)) + mast(146, 176, 84)]
    x, y, u = 560, 226, 40
    p, d = [(x, y)], ((0, -1), (1, 0), (0, 1), (-1, 0))
    for i in range(8):
        k = i // 2 + 1
        p.append((p[-1][0] + d[i % 4][0] * k * u, p[-1][1] + d[i % 4][1] * k * u))
    o.append('<path class="ra-path" pathLength="100" d="M' + ' L'.join(f'{a} {b}' for a, b in p) + f'" fill="none" stroke="{RED}" stroke-width="5" stroke-linejoin="round"></path><circle cx="{x}" cy="{y}" r="9" fill="{RED}" stroke="{CREAM}" stroke-width="3"></circle>')
    top = lambda x, y, r, c: f'<g transform="translate({x} {y}) rotate({r})"><path d="M0 -42 C14 -26 15 -10 14 36 H-14 C-15 -10 -14 -26 0 -42 Z" fill="{c}" stroke="{N}" stroke-width="2.6"></path><rect x="-10" y="14" width="20" height="14" fill="#FFFFFF" stroke="{N}" stroke-width="2"></rect></g>'
    o += [top(870, 110, -112, RUST), top(860, 330, -62, GREEN), top(330, 316, 62, ORANGE)]
    o.append(f'<g transform="translate(330 104) rotate(20)" stroke="{N}" stroke-width="2.6"><path d="M20 0 H76 M70 -13 V13" stroke-width="7"></path><ellipse rx="34" ry="19" fill="{YELLOW}"></ellipse><g class="ra-rotor"><path d="M-54 0 H54 M0 -54 V54" stroke-width="4"></path></g></g>')
    o += [dash('M176 178 L282 122', STEEL), dash('M176 236 L290 296', STEEL)]
    return ''.join(o)


def s9():
    o = [f'<rect width="490" height="440" fill="#1B3447"></rect><rect y="300" width="490" height="140" fill="#10242F"></rect><rect x="490" width="510" height="440" fill="{PALE}"></rect>']
    o.append(''.join(f'<circle cx="{(i * 97) % 470 + 10}" cy="{(i * 53) % 120 + 12}" r="1.8" fill="{CREAM}"></circle>' for i in range(20)))
    o.append(f'<g transform="rotate(14 120 300)">{ship(120, 306, 1.0, RUST)}</g>' + waves(76, 178, 20, 3, YELLOW, 18, 18, 5) + ship(400, 300, .8, STEEL, -1))
    o.append(f'<g fill="none" stroke="{CREAM}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"><path class="ra-wave" d="M412 206 h20 l-20 22 h20"></path><path class="ra-wave" style="animation-delay:.5s" d="M444 168 h26 l-26 28 h26"></path></g>')
    for i in range(3):
        y = 150 + i * 96
        o.append(f'<g class="ra-pop" style="animation-delay:{1.6 + i * 1.3:.1f}s">{tick(546, y)}</g>')
    return ''.join(o)


def svg():
    o = [f'<g class="ra-sc ra-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9), 1)]
    num = ''.join(f'<text x="56" y="{61 + i * 66}" text-anchor="middle" class="o4" style="--d: {.4 + i * 1.3:.1f}s">{i + 1}</text>' for i in range(6))
    o.append(num + labels('ra', [
        (40, 254, 'start', 1, .3, 'ant'), (40, 220, 'start', 1, .3, 'sh'), (964, 184, 'end', 1, .8, 'mst'), (964, 150, 'end', 1, .8, 'co'), (470, 240, 'middle', 1, 1.6, 'rng'), (480, 366, 'middle', 1, 2.6, 'curve'),
        (56, 76, 'start', 2, .3, 'may'), (56, 116, 'start', 2, .3, 'may2'), (56, 212, 'start', 2, 1.9, 'pan'), (56, 252, 'start', 2, 1.9, 'pan2'), (56, 348, 'start', 2, 3.5, 'sec'), (56, 388, 'start', 2, 3.5, 'sec2'),
        (40, 44, 'start', 3, .3, 'lift'), (40, 78, 'start', 3, .3, 'hold'), (175, 164, 'middle', 3, 1.6, 'who'), (175, 200, 'middle', 3, 1.6, 'when'), (255, 400, 'middle', 3, 4.2, 'then'), (640, 60, 'start', 3, 2.6, 'near'), (730, 264, 'start', 3, 3.2, 'ash')]
        + [(98, 62 + i * 66, 'start', 4, .4 + i * 1.3, f'm{i + 1}') for i in range(6)] + [
        (805, 86, 'middle', 4, .4, 'ch'), (805, 122, 'middle', 4, .4, 'slow'),
        (185, 296, 'middle', 5, .3, 'a1'), (185, 336, 'middle', 5, .3, 'a1b'), (185, 372, 'middle', 5, .3, 'a1c'), (405, 296, 'middle', 5, 1.2, 'a2'), (405, 336, 'middle', 5, 1.2, 'a2b'), (405, 372, 'middle', 5, 1.2, 'a2c'),
        (660, 296, 'middle', 5, 2.1, 'a3'), (660, 336, 'middle', 5, 2.1, 'a3b'), (900, 296, 'middle', 5, 3, 'a4'), (900, 336, 'middle', 5, 3, 'a4b'),
        (300, 376, 'start', 6, .4, 'float'), (300, 410, 'start', 6, 3.6, 'hrs'), (600, 60, 'start', 6, 1.4, 'sat'), (840, 318, 'middle', 6, 2.2, 'grd'), (984, 184, 'end', 6, 3, 'cen'),
        (40, 64, 'start', 7, .4, 'tr'), (40, 98, 'start', 7, .4, 'up'), (270, 392, 'middle', 7, 1.6, 'rays'), (770, 316, 'middle', 7, 2.6, 'dots'), (770, 352, 'middle', 7, 3.4, 'first'),
        (20, 286, 'start', 8, .4, 'mrcc'), (560, 34, 'middle', 8, 1.4, 'grow'), (560, 424, 'middle', 8, 2.4, 'last'), (980, 204, 'end', 8, 3.2, 'must'),
        (24, 392, 'start', 9, .4, 'y12'), (466, 344, 'end', 9, 1, 'slp'), (520, 66, 'start', 9, 1.4, 'mist'), (590, 160, 'start', 9, 1.6, 'c1'), (590, 256, 'start', 9, 2.9, 'c2'), (590, 352, 'start', 9, 4.2, 'c3')],
        {'dots': 'ra-lt', 'first': 'ra-lt', 'y12': 'ra-lt', 'slp': 'ra-lt'}))
    return wrap_svg(''.join(o))


S = '.an.an-radio'
ST = range(1, 10)
every = lambda c, ks: ','.join(f'{S}.c{i} .ra-s{i} .{c}' for i in ks)
CSS = ''.join([
    step_css(S, 9), f'{S} .ra-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .ra-s{i}' for i in ST) + '{opacity:1}', f'{S} text.ra-lt{{fill:{CREAM};stroke:#0F2A33}}',
    every('ra-wave', (1, 3, 4, 7, 9)) + '{animation:ra-wave 1.5s ease-out infinite}@keyframes ra-wave{0%{opacity:.1}35%{opacity:1}100%{opacity:.1}}',
    every('ra-flow', (1, 3, 5, 6, 8)) + '{animation:ra-flow .9s linear infinite}@keyframes ra-flow{to{stroke-dashoffset:-22}}',
    every('ra-pop', (2, 4, 9)) + '{animation:ra-pop .7s ease-out both}@keyframes ra-pop{from{opacity:0}to{opacity:1}}',
    every('ra-led', (3, 6)) + '{animation:ra-led .8s steps(2,jump-none) infinite}@keyframes ra-led{from{opacity:1}to{opacity:.2}}',
    every('ra-bob', (6, 7)) + '{animation:ra-bob 2.4s ease-in-out infinite alternate}@keyframes ra-bob{from{transform:translateY(-5px)}to{transform:translateY(5px)}}',
    f'{S} .ra-lid{{transform-origin:384px 214px}}{S}.c3 .ra-lid{{animation:ra-lid 1s .3s ease-in-out both}}@keyframes ra-lid{{from{{transform:scaleY(-1.5)}}to{{transform:none}}}}',
    f'{S} .ra-press{{transform-origin:384px 272px}}{S}.c3 .ra-press{{animation:ra-press 3.2s 1.4s ease-in-out both}}@keyframes ra-press{{0%,100%{{transform:none}}12%,88%{{transform:scale(.86)}}}}',
    f'{S}.c6 .ra-sink{{animation:ra-sink 7s ease-in both}}@keyframes ra-sink{{from{{transform:translateY(-14px)}}to{{transform:translateY(26px)}}}}',
    f'{S}.c7 .ra-sweep{{animation:ra-turn 4s linear infinite}}@keyframes ra-turn{{to{{transform:rotate(360deg)}}}}{S}.c7 .ra-dot{{animation:ra-pop .3s ease-out both}}',
    f'{S}.c8 .ra-rotor{{animation:ra-turn .7s linear infinite}}{S}.c8 .ra-path{{stroke-dasharray:100;animation:ra-path 7s 1s linear both}}@keyframes ra-path{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}',
])

ENTRY = """{ id: 'radio', cls: 'an-radio', ms: 12000, words: ['mayday', 'dsc', 'epirb', 'sart', 'gmdss'], title: t('Calling for help at sea'), steps: [
      [t('Radio on the water'), t('Ships talk by VHF radio. Its waves travel almost in a straight line, so the curved sea hides what lies too far away. The higher the antennas, the farther it reaches. A ship can often talk to a coast station 20 to 30 miles away. Channel 16 is for calling and for emergencies, and ships and many coast stations listen to it all the time.')],
      [t('Three words that mean urgent'), t('Mayday means: a ship or a person is in grave danger and needs help at once. Pan-Pan means: it is urgent, but nobody is in grave danger yet, for example when the engine has failed. Sécurité comes before a warning to others, such as a storm or a drifting container. Whoever hears a Mayday stops talking and listens.')],
      [t('The red button'), t('A ship radio has a red button under a cover. Lift the cover and hold the button down for about 5 seconds; some radios need less. The radio then sends a digital alert by itself, with the ship\\'s number, the time and, from GPS, her position. An alarm sounds on ships nearby and ashore. This system is called DSC. After that, you speak.')],
      [t('What to say'), t('Speak slowly on channel 16, always in the same order. Say Mayday three times, and the ship\\'s name three times. Then say where you are, what is wrong, what help you need and how many people are on board. End with “over”, let go of the button and listen. If only one thing gets through, it should be your position.')],
      [t('How far help can hear you'), t('The sea is divided into four areas, by what can reach the shore. In A1, near the coast, VHF is enough. In A2, up to about 150 miles out, ships use medium wave. In A3, satellites carry the call. A4 is what is left, mostly around the poles, with short wave or satellites that pass over the poles. Ships must carry the radios for the areas they sail in.')],
      [t('A beacon that calls by itself'), t('If a ship sinks too fast to call, a beacon does it: the EPIRB. It floats free, switches on in the water and sends its number to satellites, often with its position. A ground station passes the message to a rescue centre. The beacon must work for at least 48 hours. Its owner registers it, so that rescuers know which ship they are looking for.')],
      [t('Finding the raft'), t('Satellites bring rescuers close, but a raft is hard to see among waves. A radar transponder answers every X-band radar that touches it, the common kind with waves of 3 cm. An S-band radar, with longer waves, cannot see it. The rescuers see a line of 12 dots on their screen, and the dot nearest to them marks the raft. Held at least 1 m above the sea, it is seen by a ship 5 miles away or more. Newer ones appear on the AIS screen instead.')],
      [t('Who comes to help'), t('A rescue centre ashore leads the search. It sends helicopters and lifeboats, and it calls ships nearby. A master who can help must do so. This is one of the oldest rules of the sea, and it holds for anyone in danger. One vessel leads the others at the scene. They start at the most likely place and search in growing squares, because wind and current carry a raft away.')],
      [t('Listen, and cancel mistakes'), t('In 1912 a large liner struck ice and called for help by radio. A ship not far away did not hear her: the only operator was asleep. Today ships must listen day and night. Most alerts turn out to be mistakes. If you send one by accident, do not just switch off. Stop the alert and say on channel 16 that it was false, or people will risk their lives for nothing. If it was a beacon, tell the rescue centre.')]] },"""

LAB = {
    'sh': "Ship's antenna:", 'ant': f'{VHF[0]} m high', 'co': 'Coast station:', 'mst': f'{VHF[1]} m high', 'rng': f'about {VHF[2]} miles', 'curve': 'The sea curves away',
    'may': 'MAYDAY', 'may2': 'Grave danger: help at once', 'pan': 'PAN-PAN', 'pan2': 'Urgent, but no grave danger', 'sec': 'SÉCURITÉ', 'sec2': 'A warning for others',
    'lift': 'Lift the cover', 'hold': 'and hold it: about 5 seconds', 'who': 'who, where', 'when': 'and when', 'then': 'Then speak on channel 16', 'near': 'Alarm on ships nearby', 'ash': 'Alarm ashore',
    'm1': 'Mayday, three times', 'm2': 'Your name, three times', 'm3': 'Where you are', 'm4': 'What is wrong', 'm5': 'What help you need', 'm6': 'How many people. Over.', 'ch': 'Channel 16', 'slow': 'Speak slowly',
    'a1': 'A1', 'a1b': 'VHF', 'a1c': f'to {SEA_MILES[0]} miles', 'a2': 'A2', 'a2b': 'Medium wave', 'a2c': f'to {SEA_MILES[1]} miles', 'a3': 'A3', 'a3b': 'Satellites', 'a4': 'A4', 'a4b': 'The poles',
    'float': 'It floats free', 'hrs': f'and sends for {HOURS} hours', 'sat': 'Satellite', 'grd': 'Ground station', 'cen': 'Rescue centre',
    'tr': 'Radar transponder', 'up': f'at least {SART[1]} m up', 'rays': 'It answers the radar', 'dots': f'{SART[0]} dots', 'first': 'Yellow: the raft',
    'mrcc': 'Rescue centre', 'grow': 'Search in growing squares', 'last': 'Start: the likeliest place', 'must': 'Ships must help',
    'y12': '1912: a ship nearby misses it', 'slp': 'Asleep', 'mist': 'Sent by mistake?', 'c1': 'Stop the alert', 'c2': 'Go to channel 16', 'c3': 'Say it was false'}
LABELS = ', '.join("ra_%s: t('%s')" % (k, v.replace("'", "\\'")) for k, v in LAB.items())

TERMS = [
    ('mayday', 'Mayday', 'The spoken distress call: a ship or a person is in grave danger and needs help at once. It is said three times.', ['mayday']),
    ('dsc', 'DSC', 'Digital selective calling: a radio sends a short digital message by itself. The red button sends the ship\'s number, position and time to everyone in reach.', ['DSC']),
    ('epirb', 'EPIRB', 'Emergency beacon that floats free when a ship sinks and sends her number to satellites, so that a rescue centre knows who needs help and where.', ['EPIRB']),
    ('sart', 'Radar transponder (SART)', 'A small device for the liferaft. When an X-band radar touches it, it answers, and a line of 12 dots on that radar screen points to the raft.', ['radar transponder', 'SART']),
]


def glossary():
    """Distress words, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:radio\*/.*?/\*end G:radio\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "Bridge and navigation", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:radio*/\n' + rows + '\n  /*end G:radio*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('radio', 'fire', svg(), CSS, ENTRY, LABELS, 9)
