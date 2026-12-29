"""How it works: stability (an-stab), steps 5 to 10: free surface, GZ curve, sudden push, rules, loll or list, inclining experiment.

Steps 1 to 4 are hand-written in Main.dc.html. The curve is that of the stability lab's own ship with its preset 'Grain and logs on deck':
a box of 180 x 32 x 18 m. tools/tests/stability.test.mjs works the numbers out again with the lab's code.
Sources: IS Code 2008 (MSC.267(85)), Part A 2.2 and 2.3, Part B annex 1 (inclining test); Barrass and Derrett, Ship Stability for Masters and Mates.
"""
import math
from lessonkit import N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, arrow, labels, scene_css, wrap_svg, extend
from lesson_engine import bg, rect, line
from lesson_fire import cross, tick

BLUE, GREEN, LIGHT, OIL = '#2F6E92', '#3F7A58', '#9CC3D6', '#D9A441'
LOAD = ((9000, 10.5), (45000, 9.8), (12000, 21))      # light ship, grain, logs on deck: tonnes and height of G (m)
CURVE = (34, 1.05, 57)      # angle of the largest GZ, that GZ (m), angle where GZ is zero again
PUSH = (0.30, 12, 22)       # heeling lever of the wind (m), angle after a slow push, angle after a sudden one
RULES = (0.055, 0.09, 0.03, 0.2, 25, 0.15)
LOLL = 11                   # angle of loll of the same ship with the cargo's G at 11.9 m
B, D, L, RHO = 32, 18, 180, 1.025


def under(phi, area):
    """Centre of the underwater part of the box section heeled by phi, and the height of the water in the turned axes."""
    R = [(-B / 2, 0), (B / 2, 0), (B / 2, D), (-B / 2, D)]
    d = lambda p: -math.sin(phi) * p[0] + math.cos(phi) * p[1]

    def cut(c):
        o = []
        for i in range(4):
            p, q = R[i], R[(i + 1) % 4]
            a, b = c - d(p), c - d(q)
            if a >= 0:
                o.append(p)
            if (a >= 0) != (b >= 0):
                k = a / (a - b)
                o.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        a = x = y = 0
        for i in range(len(o)):
            p, q = o[i], o[(i + 1) % len(o)]
            c = p[0] * q[1] - q[0] * p[1]
            a += c
            x += (p[0] + q[0]) * c
            y += (p[1] + q[1]) * c
        return (a / 2, x / (3 * a), y / (3 * a)) if a else (0, 0, 0)
    lo, hi = min(map(d, R)), max(map(d, R))
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if cut(m)[0] < area else (lo, m)
    return cut(lo)[1:] + (lo,)


W = sum(w for w, _ in LOAD)
KG = sum(w * k for w, k in LOAD) / W
T = W / (RHO * L * B)
GM = T / 2 + B * B / (12 * T) - KG


def gz(deg):
    p = math.radians(deg)
    x, y, _ = under(p, B * T)
    return math.cos(p) * x + math.sin(p) * (y - KG)


# ---- the chart
CX, CY, CW, CH = 70, 336, 460, 256        # origin, width of 60 degrees, height of 1.2 m
X = lambda a: CX + a / 60 * CW
Y = lambda g: CY - g / 1.2 * CH
PTS = [(a, gz(a)) for a in range(0, 61)]
path = lambda a, b: ' '.join(f'{X(k):.1f} {Y(g):.1f}' for k, g in PTS[a:b + 1])


def chart(extra='', sw=5):
    o = [rect(CX - 56, 26, CW + 86, 388, '#FFFFFF', 2, 8)]
    o += [line(f'M{X(a)} {CY} v7', N, 2) + f'<text x="{X(a)}" y="{CY + 36}" text-anchor="middle">{a}°</text>' for a in (0, 15, 30, 45)]
    o += [extra, line(f'M{CX} 60 V{CY} H{CX + CW + 14}', N, 2.6), line('M' + path(0, 58), RUST, sw), f'<text x="{CX + 10}" y="62">GZ</text>']
    return ''.join(o)


def box(k, cargo=True):
    """The lab's ship, seen from astern, with the middle of the keel at 0,0 and up as minus."""
    o = [f'<rect x="{-B / 2 * k}" y="{-D * k}" width="{B * k}" height="{D * k}" fill="{CREAM}"></rect><rect x="{-B / 2 * k}" y="{-T * k:.1f}" width="{B * k}" height="{T * k:.1f}" fill="{RUST}" fill-opacity=".75"></rect>']
    if cargo:
        o.append(f'<path d="M{-11 * k} {-1.8 * k} H{11 * k} L{14 * k} {-5 * k} V{-14 * k} L{8 * k} {-17 * k} H{-8 * k} L{-14 * k} {-14 * k} V{-5 * k} Z" fill="#E3C98B" stroke="{N}" stroke-width="1.6"></path>')
        o += [f'<circle cx="{(i - 3.5 + (.5 if j else 0)) * 3.1 * k:.1f}" cy="{(-D - 1.6 - j * 2.7) * k:.1f}" r="{1.5 * k}" fill="#A9794B" stroke="{N}" stroke-width="1.6"></circle>' for j in (0, 1) for i in range(8 - j)]
    o.append(f'<rect x="{-B / 2 * k}" y="{-D * k}" width="{B * k}" height="{D * k}" fill="none" stroke="{N}" stroke-width="3"></rect>')
    return ''.join(o)


def g_mark(y, r=9):
    return f'<g transform="translate(0 {y:.1f})"><circle r="{r}" fill="{CREAM}" stroke="{N}" stroke-width="2.4"></circle><path d="M{-r} 0 A{r} {r} 0 0 1 0 {-r} L0 0 Z M{r} 0 A{r} {r} 0 0 1 0 {r} L0 0 Z" fill="{N}"></path></g>'


def pose(a, cx, wy, k):
    """Transform of box() heeled to starboard by a degrees, with the right depth in the water."""
    p = math.radians(a)
    c = under(p, B * T)[2]
    return f'translate({cx - D / 2 * k * math.sin(p):.1f}px,{wy + c * k:.1f}px) rotate({a:.1f}deg)'


def water(y, x0=0, x1=1000):
    return f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{440 - y}" fill="{SEA}"></rect>', f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{440 - y}" fill="{SEA}" fill-opacity=".42"></rect><path d="M{x0} {y} H{x1}" stroke="#7FA3B8" stroke-width="2.4"></path>'


HULL = 'M-150 -84 H150 V58 Q150 100 116 100 H-116 Q-150 100 -150 58 Z'


def hull(inner='', top=''):
    return f'{top}<path d="{HULL}" fill="{CREAM}"></path><path d="M-150 10 H150 V58 Q150 100 116 100 H-116 Q-150 100 -150 58 Z" fill="{RUST}" fill-opacity=".7"></path>{inner}<path d="{HULL}" fill="none" stroke="{N}" stroke-width="3.4"></path>'


def tank(x, w, i):
    """A half-full tank: its surface stays level about the tank's own middle, whatever the heel."""
    return (f'<g transform="translate({x} 54)"><clipPath id="stt{i}"><rect x="{-w / 2}" y="-34" width="{w}" height="68"></rect></clipPath><rect x="{-w / 2}" y="-34" width="{w}" height="68" fill="#FFFFFF"></rect>'
            f'<g clip-path="url(#stt{i})"><rect class="st-lev" x="-300" y="0" width="600" height="300" fill="{OIL}"></rect></g><rect x="{-w / 2}" y="-34" width="{w}" height="68" fill="none" stroke="{N}" stroke-width="3"></rect></g>')


def s5():
    back, front = water(240)
    o = [bg(), back]
    for x, tanks, up in ((250, [(0, 250)], 46), (750, [(-62.5, 125), (62.5, 125)], 11.5)):
        t = ''.join(tank(a, w, f'{x}{i}') for i, (a, w) in enumerate(tanks))
        o.append(f'<g transform="translate({x} 240)"><g class="st-rock">{hull(t)}<g transform="translate(0 -6)">{g_mark(0)}</g><g class="st-up">{arrow(0, -18, 0, -20 - up, color=RUST, w=5, head=11)}<circle cy="{-30 - up}" r="8" fill="none" stroke="{RUST}" stroke-width="4" stroke-dasharray="5 4"></circle></g></g></g>')
    return ''.join(o) + front + line('M500 20 V420', GREY, 2, 'stroke-dasharray="6 7"')


def s6():
    back, front = water(225)
    k = 6.5
    mark = f'<circle class="st-dot" r="10" fill="{YELLOW}" stroke="{N}" stroke-width="3"></circle>'
    slope = line(f'M{X(0)} {Y(0)} L{X(40):.1f} {Y(GM * math.radians(40)):.1f}', STEEL, 2.6, 'stroke-dasharray="8 7"')
    return bg() + back + f'<g class="st-turn">{box(k)}{g_mark(-KG * k)}</g>' + front + chart(slope) + line(f'M{X(CURVE[0]):.1f} {Y(CURVE[1]):.1f} V{CY}', STEEL, 2, 'stroke-dasharray="4 6"') + mark


def s7():
    h, slow, fast = PUSH
    a = f'<path d="M{X(0)} {Y(h):.1f} L{X(slow)} {Y(h):.1f} L' + ' '.join(f'{X(d):.1f} {Y(g):.1f}' for d, g in reversed(PTS[:slow + 1])) + f' Z" fill="{BLUE}" fill-opacity=".45"></path>'
    b = f'<path d="M{X(slow)} {Y(h):.1f} L{path(slow, fast)} L{X(fast)} {Y(h):.1f} Z" fill="{GREEN}" fill-opacity=".5"></path>'
    lever = line(f'M{X(0)} {Y(h):.1f} H{X(60)}', BLUE, 4)
    back, front = water(240)
    dots = ''.join(line(f'M{X(d)} {Y(gz(d)):.1f} V{CY}', c, 3, 'stroke-dasharray="4 6"') + f'<circle cx="{X(d)}" cy="{Y(gz(d)):.1f}" r="9" fill="{c}" stroke="{N}" stroke-width="2.6"></circle>' for d, c in ((slow, BLUE), (fast, GREEN)))
    wind = '<g class="st-gust">' + ''.join(arrow(596, y, 660, y, color=BLUE, w=6, head=14) for y in (96, 126, 156)) + '</g>'
    return bg() + back + f'<g class="st-push">{box(6.5)}{g_mark(-KG * 6.5)}</g>' + front + chart(a + b + lever) + dots + wind


def s8():
    fill = lambda a, b, c: f'<path d="M{X(a)} {CY} L{path(a, b)} L{X(b)} {CY} Z" fill="{c}" fill-opacity=".55"></path>'
    o = [bg(), chart(fill(0, 30, LIGHT) + fill(30, 40, OIL) + line(f'M{X(30)} {Y(.2):.1f} H{X(60)}', N, 2.6, 'stroke-dasharray="7 6"'))]
    for i in range(6):
        o.append(rect(576, 26 + i * 64, 408, 56, '#FFFFFF', 2, 8) + f'<g class="o8" style="--d: {.8 + i * .9:.1f}s"><g transform="translate(608 {54 + i * 64}) scale(.8)">{tick(0, 0)}</g></g>')
    return ''.join(o)


def s9():
    back, front = water(240)
    weight = rect(66, -126, 62, 42, BLUE, 2.4)
    low = rect(-112, 58, 108, 34, '#FFFFFF', 2.4) + rect(4, 58, 108, 34, '#FFFFFF', 2.4) + f'<rect class="st-fill" x="5" y="59" width="106" height="32" fill="{BLUE}"></rect>'
    deck = ''.join(rect(-128 + i * 64, -126, 62, 42, c, 2.4) for i, c in enumerate(('#B08D57', BLUE, RUST, '#B08D57')))
    m = lambda y: f'<circle cy="{y}" r="8" fill="{RUST}" stroke="{N}" stroke-width="2.4"></circle><text x="-16" y="{y + 7}" text-anchor="end">M</text>'
    one = f'<g transform="translate(250 240) rotate({LOLL})">{hull("", weight)}{m(-46)}<g transform="translate(10 4)">{g_mark(0)}<text x="16" y="10">G</text></g></g>'
    two = f'<g transform="translate(750 240)"><g class="st-loll">{hull(low, deck)}{m(-6)}{g_mark(-44)}<text x="16" y="-36">G</text></g></g>'
    return bg() + back + one + two + front + line('M500 20 V420', GREY, 2, 'stroke-dasharray="6 7"') + f'<g class="o9" style="--d: 4s">{arrow(836, 92, 700, 92, color=RUST, w=6, head=14)}{cross(768, 92, 17)}</g>'


def s10():
    back, front = water(270)
    ends = ''.join(line(f'M{x} -84 v-14', N, 4) for x in (-150, 150))
    pend = '<g transform="translate(-40 -70)">' + f'<g class="st-pend">{line("M0 0 V128", N, 3)}<circle cy="134" r="11" fill="{RUST}" stroke="{N}" stroke-width="3"></circle></g><circle r="5" fill="{N}"></circle></g>' + line('M-86 82 H10 ' + ' '.join(f'M{-86 + i * 16} 82 v-9' for i in range(7)), N, 2.6)
    block = f'<g class="st-shift">{rect(-24, -122, 48, 38, YELLOW, 3)}</g>'
    return (bg() + back + f'<g transform="translate(295 262) scale(1.25)"><g class="st-tilt">{hull(pend, ends)}{block}</g></g>' + front
            + ''.join(rect(600, y, 384, 84, '#FFFFFF', 2, 8) for y in (36, 136, 236, 336)))


SC = {5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10}
LAB = {
    'one': 'One wide tank', 'full': 'Works as if G rises', 'two': 'Divided by a wall', 'quarter': 'Only a quarter is left',
    'top': 'Largest GZ at 34°', 'end': 'Zero at 57°', 'end2': 'Beyond this she capsizes', 'slope': 'The slope is GM',
    'slow': 'Slow push: she stops at 12°', 'fast': 'Sudden push: 22°', 'lever': 'Push of the wind',
    'r1': 'Area up to 30°: 0.055', 'r2': 'Area up to 40°: 0.090', 'r3': 'From 30° to 40°: 0.030', 'r4': 'GZ of 0.20 m or more', 'r5': 'Highest at 25° or more', 'r6': 'GM of 0.15 m or more',
    'list': 'List: weight on one side', 'listfix': 'Even out the weight', 'loll': 'Loll: G above M', 'lollfix': 'Fill low tanks to lower G',
    'move': 'Move weight w by d', 'read': 'Read the angle φ', 'gm': 'GM = w·d ÷ (Δ·tan φ)', 'kg': 'KG = KM − GM',
}
LABELS = ', '.join(f"sb_{k}: t('{v}')" for k, v in LAB.items())
TXT = labels('sb', [
    (250, 56, 'middle', 5, .4, 'one'), (250, 412, 'middle', 5, 2, 'full'), (750, 56, 'middle', 5, 4, 'two'), (750, 412, 'middle', 5, 5, 'quarter'),
    (786, 52, 'middle', 6, 4.6, 'top'), (786, 390, 'middle', 6, 7.6, 'end'), (786, 425, 'middle', 6, 7.6, 'end2'), (300, 316, 'middle', 6, 1, 'slope'),
    (786, 52, 'middle', 7, .6, 'lever'), (786, 382, 'middle', 7, 2, 'slow'), (786, 418, 'middle', 7, 4.4, 'fast')]
    + [(636, 63 + i * 64, 'start', 8, round(.8 + i * .9, 1), f'r{i + 1}') for i in range(6)] + [
    (250, 52, 'middle', 9, .4, 'list'), (250, 412, 'middle', 9, 1.6, 'listfix'), (750, 52, 'middle', 9, 2.6, 'loll'), (750, 412, 'middle', 9, 5.4, 'lollfix')]
    + [(792, y, 'middle', 10, d, k) for y, d, k in ((87, .6, 'move'), (187, 2.6, 'read'), (287, 4.4, 'gm'), (387, 6.4, 'kg'))])
SVG = ''.join(f'<g class="st-sc st-s{i}">{f()}</g>' for i, f in SC.items()) + TXT

S = '.an.an-stab'
hot = lambda cls, i, to, frm='from{transform:none}', dur='3s', extra='ease-in-out infinite alternate', name=None: f'{S}.c{i} .{cls}{{animation:{name or cls} {dur} {extra}}}@keyframes {name or cls}{{{frm}{to}}}'
turn = [0, 6, 12, 18, 24, 30, 34, 40, 46, 52, 57]
at = lambda a, i: f'{i * 10}%{{transform:'
CSS = ''.join([
    scene_css(S, 'st', 5, 10, 10),
    f'{S} .st-rock{{transform:rotate(12deg)}}{S} .st-lev{{transform:rotate(-12deg)}}',
    hot('st-rock', 5, 'to{transform:rotate(12deg)}', 'from{transform:rotate(-12deg)}', '2.6s'), hot('st-lev', 5, 'to{transform:rotate(-12deg)}', 'from{transform:rotate(12deg)}', '2.6s'),
    f'{S} .st-turn{{transform:{pose(34, 786, 225, 6.5)}}}{S} .st-dot{{transform:translate({X(34):.1f}px,{Y(gz(34)):.1f}px)}}',
    f'{S}.c6 .st-turn{{animation:st-turn 9s .6s linear both}}@keyframes st-turn{{' + ''.join(f'{i * 10}%{{transform:{pose(a, 786, 225, 6.5)}}}' for i, a in enumerate(turn)) + '}',
    f'{S}.c6 .st-dot{{animation:st-dot 9s .6s linear both}}@keyframes st-dot{{' + ''.join(f'{i * 10}%{{transform:translate({X(a):.1f}px,{Y(gz(a)):.1f}px)}}' for i, a in enumerate(turn)) + '}',
    f'{S} .st-push{{transform:{pose(12, 806, 240, 6.5)}}}',
    f'{S}.c7 .st-push{{animation:st-push 9s ease-in-out both}}@keyframes st-push{{0%{{transform:{pose(0, 806, 240, 6.5)}}}24%,44%{{transform:{pose(12, 806, 240, 6.5)}}}48%{{transform:{pose(0, 806, 240, 6.5)}}}62%{{transform:{pose(22, 806, 240, 6.5)}}}74%{{transform:{pose(5, 806, 240, 6.5)}}}86%{{transform:{pose(16, 806, 240, 6.5)}}}100%{{transform:{pose(12, 806, 240, 6.5)}}}}}',
    hot('st-gust', 7, 'to{opacity:1}', 'from{opacity:.35}', '.9s'),
    f'{S} .st-loll{{transform:rotate({LOLL}deg)}}{S}.c9 .st-loll{{animation:st-loll 9s ease-in-out both}}@keyframes st-loll{{0%{{transform:rotate(1deg)}}16%{{transform:rotate(14deg)}}26%{{transform:rotate(9deg)}}36%,52%{{transform:rotate({LOLL}deg)}}100%{{transform:rotate(3deg)}}}}',
    f'{S} .st-fill{{transform-box:fill-box;transform-origin:50% 100%}}{S}.c9 .st-fill{{animation:st-fill 4s 4.8s linear both}}@keyframes st-fill{{from{{transform:scaleY(0)}}to{{transform:none}}}}',
    f'{S} .st-tilt{{transform:rotate(4deg)}}{S} .st-pend{{transform:rotate(-4deg)}}{S} .st-shift{{transform:translateX(100px)}}',
    f'{S}.c10 .st-tilt{{animation:st-tilt 4s 1s ease-in-out both}}@keyframes st-tilt{{from{{transform:none}}to{{transform:rotate(4deg)}}}}',
    f'{S}.c10 .st-pend{{animation:st-pend 4s 1s ease-in-out both}}@keyframes st-pend{{from{{transform:none}}to{{transform:rotate(-4deg)}}}}',
    f'{S}.c10 .st-shift{{animation:st-shift 3s 1s ease-in-out both}}@keyframes st-shift{{from{{transform:none}}to{{transform:translateX(100px)}}}}'])

STEPS = ["""[t('Liquid that runs'), t('In a half-full tank the surface stays level while the ship leans, so the liquid runs to the low side. This works as if G had risen, and GM gets smaller. The breadth of the surface matters most: a wall down the middle leaves only a quarter of the effect. That is why tanks are divided, and kept full or empty where possible. Water on an open car deck is dangerous for the same reason.')]""",
"""[t('The GZ curve'), t('Work out the righting lever for every angle, and you get the GZ curve. This one is for the bulk carrier in the lab below, with grain in the holds and logs on deck. It starts with a slope that shows GM, and it is highest at 34°. At 57° it is back to zero. Up to there, she comes back when nothing pushes her any more. Beyond it, she capsizes.')]""",
"""[t('A slow push and a gust'), t('Wind that grows slowly heels her until the righting lever is as large as the push: 12° here. If the same push comes suddenly, she picks up speed and swings on, to 22°. The area under the curve is the energy she can take up. She stops when the green area is as large as the blue one. So officers look at the whole curve and not only at GM.')]""",
"""[t('What the rules ask'), t('The IMO stability code sets lowest values for the curve of a cargo ship: the area up to 30°, the area up to 40°, the area between the two, the righting lever, the angle of its highest point, and GM. Areas are in metre-radians. A second check counts with strong wind and rolling in waves. The loading computer tests all this before the ship sails.')]""",
"""[t('List or loll?'), t('A ship that leans may have a list: weight that is not evenly spread. Or G lies just above M, and she falls to one side until the wider waterline holds her. That is a loll, and she may flop over to the other side. Moving weight to the high side cures a list, but it can capsize a ship with a loll. She needs G lower: fill low tanks one at a time, starting on the low side.')]""",
"""[t('Finding G of an empty ship'), t('To know G with cargo, you must first know G of the empty ship. So the shipyard does a test. In calm water, a known weight is moved across the deck. The ship leans a few degrees, and long pendulums show the angle. That gives GM. The shape of the hull gives the height of M, and what is left is the height of G above the keel.')]"""]
TERMS = ['{ id: "free-surface", cat: "Stability", term: "Free surface effect", def: "Liquid in a half-full tank runs to the low side when the ship leans. This makes her less stable, as if her centre of gravity had risen.", kw: ["free surface", "free surface effect"] },',
         '{ id: "loll", cat: "Stability", term: "Angle of loll", def: "The angle at which a ship comes to rest when her centre of gravity lies just above the metacentre. She can flop over to the other side. The cure is to bring weight lower, not to move it to the high side.", kw: ["loll", "angle of loll"] },',
         '{ id: "inclining", cat: "Stability", term: "Inclining experiment", def: "A test in calm water: a known weight is moved across the deck and the small heel is measured. It gives the height of the centre of gravity of the empty ship.", kw: ["inclining experiment"] },']


def svg():
    """For the contact sheet: the new scenes on their own."""
    return wrap_svg(SVG)


if __name__ == '__main__':
    assert (max(PTS, key=lambda p: p[1])[0], round(max(g for _, g in PTS), 2), next(a for a, g in PTS[5:] if g < 0)) == CURVE, 'the curve has changed'
    extend('stability', SVG, CSS, STEPS, LABELS, TERMS, 10, 11000, ('free-surface', 'loll', 'inclining'))
