"""How it works: a ship's magnetic field (an-magnet). The steel hull as a magnet, course and place, mines and the compass, degaussing coils, deperming and the range.

Published principles only, no figures of real naval ships. The Earth's field, 30 to 60 microtesla, is checked in tools/tests/protect.test.mjs.
"""
import math
from lessonkit import N, SKY, SEA, WAVE, SAND, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, labels, step_css, arrow, wrap_svg, install

BLUE, RED, FIELD = '#2F5E7A', '#9A3A1E', '#3F6FA8'


def bg(c=SKY):
    return f'<rect width="1000" height="440" fill="{c}"></rect>'


def line(pts, c, w, extra=''):
    return '<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {extra}></path>'


def waves(y, x0=0, x1=1000):
    return f'<path d="M{x0} {y} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range((x1 - x0) // 48)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>'


def side(x, y, k=1.0, col='#74838C'):
    """A naval-grey ship from the side, bow to the right, waterline at y, 400 units long at k = 1."""
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M0 -34 H270 L400 -46 Q388 -4 366 34 H26 Q4 20 0 -34 Z" fill="{col}" stroke="{N}" stroke-width="2.2"></path>'
            f'<path d="M2 0 H378 Q374 18 366 34 H26 Q8 22 2 0 Z" fill="{RED}" stroke="{N}" stroke-width="1.4"></path>'
            f'<path d="M100 -34 V-62 H140 V-78 H232 L250 -34 Z" fill="#96A3AB" stroke="{N}" stroke-width="2"></path><path d="M186 -78 V-124 M172 -106 H200" stroke="{N}" stroke-width="4"></path><path d="M206 -66 H232" stroke="{N}" stroke-width="6"></path></g>')


def top(cx, cy, a, k=1.0):
    """The same ship from above, bow up, turned a degrees."""
    return (f'<g transform="translate({cx} {cy}) rotate({a}) scale({k})"><path d="M0 -110 Q30 -70 30 -20 V84 Q30 100 18 100 H-18 Q-30 100 -30 84 V-20 Q-30 -70 0 -110 Z" fill="#74838C" stroke="{N}" stroke-width="2.2"></path>'
            f'<rect x="-16" y="-14" width="32" height="56" fill="#96A3AB" stroke="{N}" stroke-width="1.6"></rect></g>')


def s1():
    o = [bg(), f'<rect y="220" width="1000" height="220" fill="{SEA}"></rect>', waves(220)]
    for j, y0 in enumerate((60, 105, 150, 195, 245, 290, 335, 380)):
        pull = (218 - y0) * 0.62
        pts = [(x, y0 + pull * math.exp(-((x - 500) / 200) ** 4)) for x in range(20, 981, 12)]
        o.append(line(pts, FIELD, 3, f'class="mg-line" stroke-dasharray="16 9"') + arrow(*pts[-3], *pts[-1], '', FIELD, 3, 13))
    o.append(side(300, 226))
    return ''.join(o)


def bar(cx, cy, a, w, h=26):
    """A bar magnet, its two halves in two colours."""
    return (f'<g transform="translate({cx} {cy}) rotate({a})" stroke="{N}" stroke-width="2"><rect x="{-w / 2}" y="{-h / 2}" width="{w / 2}" height="{h}" fill="#4F7FB5"></rect><rect x="0" y="{-h / 2}" width="{w / 2}" height="{h}" fill="#C0412A"></rect></g>')


def s2():
    o = [bg(SEA)]
    for cx, a, w in ((150, 0, 150), (430, 90, 46)):
        o.append(''.join(arrow(cx + dx, 340, cx + dx, 80, '', FIELD, 2.6, 13) for dx in (-120, -80, 80, 120) if 10 < cx + dx < 575))
        o.append(top(cx, 215, a, .95) + bar(cx, 215, -90, w))
    # the Earth, with the direction of the field at five places
    cx, cy, R = 790, 215, 92
    o.append(f'<rect x="590" width="410" height="440" fill="{SKY}"></rect><path d="M590 0 V440" stroke="{N}" stroke-width="1.5"></path><circle cx="{cx}" cy="{cy}" r="{R}" fill="#8FC1DC" stroke="{N}" stroke-width="2.5"></circle><path d="M{cx - R} {cy} H{cx + R}" stroke="{N}" stroke-width="1.5" stroke-dasharray="6 5"></path>')
    for lat in (90, 45, 0, -45, -90):
        for sx in ((1,) if abs(lat) == 90 else (1, -1)):
            l = math.radians(lat)
            up, nor = (math.cos(l), -math.sin(l)), (-math.sin(l), -math.cos(l))       # outward and northward on the page
            dip = math.atan(2 * math.tan(l)) if abs(lat) < 90 else l
            d = tuple(math.cos(dip) * nor[i] - math.sin(dip) * up[i] for i in (0, 1))
            x, y = cx + sx * (R + 26) * up[0], cy + (R + 26) * up[1]
            o.append(arrow(x - sx * d[0] * 24, y - d[1] * 24, x + sx * d[0] * 24, y + d[1] * 24, 'mg-dip', RUST, 4.5, 13))
    return ''.join(o)


def s3():
    o = [bg(), f'<rect y="150" width="620" height="230" fill="{SEA}"></rect><rect y="380" width="620" height="60" fill="{SAND}"></rect>', waves(150, 0, 600)]
    ship = side(0, 156, .8) + ''.join(f'<ellipse cx="160" cy="165" rx="{rx}" ry="{ry}" fill="none" stroke="{FIELD}" stroke-width="2.6" stroke-dasharray="12 8"></ellipse>' for rx, ry in ((190, 90), (220, 150), (250, 212)))
    o.append(f'<clipPath id="mgsea"><rect y="0" width="620" height="440"></rect></clipPath><g clip-path="url(#mgsea)"><g class="mg-pass">{ship}</g></g>')
    o.append(f'<path d="M250 384 q8 -34 48 -34 h30 q40 0 48 34 Z" fill="#3B454B" stroke="{N}" stroke-width="2.4"></path><circle class="mg-alert" cx="313" cy="366" r="8" fill="{YELLOW}" stroke="{N}" stroke-width="1.5"></circle>')
    # the magnetic compass with its correcting magnets
    o.append(f'<rect x="620" width="380" height="440" fill="{CREAM}"></rect><path d="M620 0 V440" stroke="{N}" stroke-width="1.5"></path><path d="M750 250 H870 L888 372 H732 Z" fill="#B98A4B" stroke="{N}" stroke-width="2.4"></path><circle cx="810" cy="170" r="84" fill="#fff" stroke="{N}" stroke-width="5"></circle>')
    o.append(''.join(line([(810 + r * math.sin(math.radians(a)), 170 - r * math.cos(math.radians(a))) for r in (68, 78)], N, 3 if a % 90 == 0 else 1.6) for a in range(0, 360, 15)))
    o.append(f'<g class="mg-needle"><path d="M810 108 L822 170 H798 Z" fill="#C0412A" stroke="{N}" stroke-width="1.5"></path><path d="M810 232 L822 170 H798 Z" fill="#4F7FB5" stroke="{N}" stroke-width="1.5"></path></g>')
    o.append(bar(810, 290, 0, 70, 14) + bar(810, 316, 0, 70, 14))
    return ''.join(o)


def iso(cx, cy):
    return lambda x, y, z: (cx + x * .86 + y * .5, cy - x * .3 + y * .42 - z)


def s4():
    o = [bg(SEA)]
    for i, cx in enumerate((170, 500, 830)):
        q = iso(cx - 8, 215)
        L, B, H = 135, 42, 62
        plan = [(-L, -B), (60, -B), (L + 12, 0), (60, B), (-L, B)]
        deck, keel = [q(x, y, H) for x, y in plan], [q(x * .94, y * .8, 0) for x, y in plan]
        P = lambda pts: 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + ' Z'
        o.append(f'<path d="{P([deck[4], deck[3], deck[2], keel[2], keel[3], keel[4]])}" fill="#8796A0" stroke="{N}" stroke-width="2"></path><path d="{P([deck[0], deck[4], keel[4], keel[0]])}" fill="#74838C" stroke="{N}" stroke-width="2"></path><path d="{P(deck)}" fill="#A9B5BC" stroke="{N}" stroke-width="2"></path>')
        if i == 0:
            loops = [[q(x, y, H * .5) for x, y in plan]]
        elif i == 1:
            loops = [[q(x, -B, H), q(x, B, H), q(x * .97, B * .85, 0), q(x * .97, -B * .85, 0)] for x in (-105, -60, -15, 30)]
        else:
            loops = [[q(-L * .92, y, H), q(62, y, H), q(56, y, 4), q(-L * .9, y, 4)] for y in (-20, 20)]
        o.append(''.join(f'<path d="{P(l)}" fill="none" stroke="{ORANGE}" stroke-width="5" stroke-linejoin="round"></path><path class="mg-cur" d="{P(l)}" fill="none" stroke="#FFF3C4" stroke-width="2.4" stroke-dasharray="8 14"></path>' for l in loops))
        a, b = {0: (q(-20, 0, 74), q(-20, 0, 128)), 1: (q(-50, 0, 92), q(62, 0, 92)), 2: (q(0, -46, 92), q(0, 52, 92))}[i]
        o.append(arrow(*a, *b, '', RUST, 6, 16))
    return ''.join(o)


def s5():
    o = [bg(), f'<rect y="160" width="1000" height="220" fill="{SEA}"></rect><rect y="380" width="1000" height="60" fill="{SAND}"></rect>', waves(160)]
    o.append(side(50, 166, .95))
    o.append('<g class="mg-wrap">' + ''.join(f'<ellipse cx="{x}" cy="{158}" rx="9" ry="{56 if 130 < x < 300 else 48}" fill="none" stroke="{ORANGE}" stroke-width="4"></ellipse>' for x in range(80, 400, 26)) + '</g>')
    # pulses that change direction and get weaker
    base, x = 318, 90
    pts = [(60, base)]
    for k in range(9):
        h = 46 * .72 ** k * (1 if k % 2 == 0 else -1)
        pts += [(x, base), (x, base - h), (x + 22, base - h), (x + 22, base)]
        x += 36
    pts.append((440, base))
    o.append(f'<rect x="50" y="256" width="400" height="112" rx="6" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>' + line(pts, RUST, 4, 'class="mg-draw" pathLength="1"'))
    o.append(f'<path d="M500 0 V440" stroke="{N}" stroke-width="1.5" stroke-dasharray="6 6"></path>')
    o.append(f'<g class="mg-sail">{side(600, 166, .75)}</g>' + ''.join(f'<path d="M{x} 380 v-12 h16 v12 Z" fill="{YELLOW}" stroke="{N}" stroke-width="1.8"></path>' for x in range(570, 950, 52)))
    curve = lambda k: [(x, 330 - k * (math.exp(-((x - 700) / 46) ** 2) - .7 * math.exp(-((x - 820) / 46) ** 2))) for x in range(550, 961, 8)]
    o.append(line(curve(78), RUST, 4) + line(curve(12), '#3E8E5E', 4))
    return ''.join(o)


def svg():
    o = [f'<g class="mg-sc mg-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5), 1)]
    o.append(labels('mg', [
        (24, 36, 'start', 1, .3, 'earth'), (500, 92, 'middle', 1, 1.2, 'gather'), (500, 418, 'middle', 1, 2.2, 'like'),
        (150, 50, 'middle', 2, .3, 'north'), (430, 50, 'middle', 2, 1.2, 'east'), (150, 392, 'middle', 2, .6, 'along'), (430, 392, 'middle', 2, 1.5, 'across'),
        (790, 36, 'middle', 2, 2.2, 'down'), (790, 206, 'middle', 2, 2.8, 'level'), (790, 420, 'middle', 2, 3.4, 'up'),
        (313, 418, 'middle', 3, .4, 'mine'), (300, 40, 'middle', 3, 1.6, 'change'), (810, 50, 'middle', 3, .8, 'compass'), (810, 412, 'middle', 3, 1.8, 'correct'),
        (170, 350, 'middle', 4, .3, 'm'), (500, 350, 'middle', 4, 1.1, 'l'), (830, 350, 'middle', 4, 1.9, 'a'), (170, 384, 'middle', 4, .3, 'm2'), (500, 384, 'middle', 4, 1.1, 'l2'), (830, 384, 'middle', 4, 1.9, 'a2'), (500, 48, 'middle', 4, 2.6, 'against'),
        (250, 36, 'middle', 5, .3, 'wrap'), (250, 418, 'middle', 5, 1.4, 'pulse'), (750, 36, 'middle', 5, 2, 'range'), (750, 418, 'middle', 5, 2.4, 'sensor'), (640, 262, 'end', 5, 3, 'before'), (940, 300, 'end', 5, 3.6, 'after')]))
    return wrap_svg(''.join(o))


S = '.an.an-magnet'
ST = range(1, 6)
CSS = ''.join([
    step_css(S, 5),
    f'{S} .mg-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .mg-s{i}' for i in ST) + '{opacity:1}',
    f'{S}.c1 .mg-line{{animation:mg-dash 1.6s linear infinite}}@keyframes mg-dash{{to{{stroke-dashoffset:-25}}}}',
    f'{S} .mg-pass{{transform:translateX(150px)}}{S}.c3 .mg-pass{{animation:mg-pass 7s ease-out both}}@keyframes mg-pass{{from{{transform:translateX(-420px)}}to{{transform:translateX(150px)}}}}',
    f'{S}.c3 .mg-alert{{animation:mg-alert .8s 4.5s ease-in-out infinite alternate}}@keyframes mg-alert{{from{{opacity:1}}to{{opacity:.2}}}}',
    f'{S} .mg-needle{{transform-box:view-box;transform-origin:810px 170px;transform:rotate(18deg)}}{S}.c3 .mg-needle{{animation:mg-needle 3s 1s ease-in-out both}}@keyframes mg-needle{{from{{transform:none}}60%{{transform:rotate(26deg)}}to{{transform:rotate(18deg)}}}}',
    f'{S}.c4 .mg-cur{{animation:mg-cur 1s linear infinite}}@keyframes mg-cur{{to{{stroke-dashoffset:-22}}}}',
    f'{S} .mg-draw{{stroke-dasharray:1;stroke-dashoffset:0}}{S}.c5 .mg-draw{{animation:mg-draw 5s linear both}}@keyframes mg-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}',
    f'{S}.c5 .mg-wrap{{animation:mg-alert .55s ease-in-out 9 alternate}}{S}.c5 .mg-sail{{animation:mg-sail 6s ease-out both}}@keyframes mg-sail{{from{{transform:translateX(-90px)}}to{{transform:none}}}}',
])

ENTRY = """{ id: 'magnet', cls: 'an-magnet', ms: 12000, words: ['degaussing', 'magnetic-signature', 'gyro'], title: t('A ship\\'s magnetic field'), steps: [
      [t('A steel ship is a magnet'), t('The Earth is a large, weak magnet. Steel draws its field lines together, so a steel ship bends the field around her and becomes a magnet herself. Part of this is permanent: it was hammered and welded into the steel in the shipyard. The other part is induced: it is there only because the ship lies in the Earth\\'s field now.')],
      [t('Course and place matter'), t('The induced part changes all the time. Heading north, the ship is magnetised along her length. Heading east, she is magnetised across. The Earth\\'s field, 30 to 60 microtesla, also changes from place to place: it points down in the north, lies level near the equator and points up in the south.')],
      [t('Why it matters'), t('The ship\\'s own field pulls the magnetic compass off north. Small magnets and pieces of iron near the compass correct that. For a navy it can be deadly: a magnetic mine on the seabed senses how the field changes when a steel ship passes above it. That is why many minehunters have a hull that is not magnetic.')],
      [t('Degaussing coils'), t('Naval ships carry electric cables in large loops inside the hull. The current in them makes a field that is opposite to the ship\\'s own, so little is left to notice. Three sets work in three directions: the M coil up and down, the L coil along the ship and the A coil across. A computer changes the current with the course and the place.')],
      [t('Wiping and measuring'), t('The permanent part can be made smaller. Cables are wound around the whole ship, and strong pulses of current go through them, back and forth and ever weaker. This is deperming. Then the ship sails over a range: a row of sensors on the seabed that measures the field she still has. With the result, the crew sets the coils.')]] },"""

LAB = {
    'earth': 'Field of the Earth', 'gather': 'The lines gather in the steel', 'like': 'The ship becomes a magnet',
    'north': 'Heading north', 'east': 'Heading east', 'along': 'Along the ship', 'across': 'Across the ship', 'down': 'In the north: down', 'level': 'Equator: level', 'up': 'In the south: up',
    'mine': 'Magnetic mine', 'change': 'It senses the field change', 'compass': 'Compass is off', 'correct': 'Small magnets correct it',
    'm': 'M coil', 'l': 'L coil', 'a': 'A coil', 'm2': 'Up and down', 'l2': 'Along the ship', 'a2': 'Across the ship', 'against': 'Each coil works against the field of the ship',
    'wrap': 'Cables around the ship', 'pulse': 'Pulses get weaker', 'range': 'Measuring range', 'sensor': 'Sensors on the seabed', 'before': 'Before', 'after': 'After'}
LABELS = ', '.join(f"mg_{k}: t('{v}')" for k, v in LAB.items())

if __name__ == '__main__':
    install('magnet', 'corrosion', svg(), CSS, ENTRY, LABELS, 5)
