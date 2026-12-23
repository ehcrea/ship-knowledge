"""How it works: resistance and power (an-resist). Friction, waves, from engine to thrust, power against speed, slow steaming.

POWER and the numbers of step 5 are the container ship of the speed and power lab (study_resist.py); tools/tests/resist.test.mjs checks them.
"""
import math
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, labels, step_css, arrow, wrap_svg, install

BLUE, RED, PUSH, GREEN = '#2F5E7A', '#9A3A1E', '#1F6FB2', '#5E7F6A'
POWER = [5.2, 6.6, 8.2, 10.1, 12.3, 14.8, 17.7, 21.2, 25.2, 29.6, 35.2, 42.1, 49.0, 55.9, 64.4]      # MW at 12 .. 26 knots
PANEL = f'<rect x="0" y="216" width="1000" height="224" fill="{CREAM}"></rect><path d="M0 216 H1000" stroke="{N}" stroke-width="1.4"></path>'


def ship(x, wl, w, prop=True):
    """A ship from the side, bow to the right, w long on the waterline, floating at wl."""
    k = w / 740
    P = lambda a, b: f'{x + a * k:.1f} {wl + b * k:.1f}'
    hull = f'M{P(-6, -34)} L{P(752, -34)} L{P(742, -8)} Q{P(756, 14)} {P(736, 41)} L{P(70, 41)} Q{P(40, 37)} {P(30, 14)} L{P(-2, -6)} Z'
    red = f'M{P(-2, -4)} L{P(743, -4)} Q{P(756, 14)} {P(736, 41)} L{P(70, 41)} Q{P(40, 37)} {P(30, 14)} Z'
    r = lambda a, b, c, d, f: f'<rect x="{x + a * k:.1f}" y="{wl + b * k:.1f}" width="{c * k:.1f}" height="{d * k:.1f}" fill="{f}" stroke="{N}" stroke-width="{max(.8, 1.4 * k):.1f}"></rect>'
    o = [f'<path d="{hull}" fill="{BLUE}"></path><path d="{red}" fill="{RED}"></path><path d="{hull}" fill="none" stroke="{N}" stroke-width="{max(1.2, 2 * k):.1f}"></path>']
    o += [r(135 + i * 78, -56, 68, 22, (ORANGE, STEEL, '#C9A24A', GREEN)[i % 4]) for i in range(7)]
    o.append(r(34, -96, 66, 62, CREAM) + r(42, -114, 16, 18, RUST))
    if prop:
        o.append(f'<ellipse cx="{x + 24 * k:.1f}" cy="{wl + 26 * k:.1f}" rx="{3.5 * k:.1f}" ry="{13 * k:.1f}" fill="#D9A441" stroke="{N}" stroke-width="1"></ellipse>')
    return ''.join(o)


def flat(y, h, front=False):
    if front:
        return f'<rect x="0" y="{y}" width="1000" height="{h}" fill="{SEA}" opacity=".45"></rect>'
    return (f'<rect x="0" y="{y}" width="1000" height="{h}" fill="{SEA}"></rect><path d="M0,{y} ' + ' '.join('q12,-4 24,0 t24,0' for _ in range(21))
            + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>')


def scene1():
    o = [flat(150, 66), ship(130, 150, 740), flat(150, 66, True), arrow(890, 100, 960, 100, '', N, 4, 13), PANEL,
         f'<rect x="150" y="250" width="700" height="20" fill="{RED}" stroke="{N}" stroke-width="1.6"></rect>',
         f'<rect x="150" y="270" width="700" height="112" fill="{SEA}"></rect>']
    for j, x in enumerate((190, 400, 610)):       # the water nearest the hull is dragged along fastest
        for i, ln in enumerate((150, 92, 52, 24, 8)):
            o.append(f'<g class="rs-pop" style="--d: {1 + j * .5 + i * .15:.2f}s">' + arrow(x, 284 + i * 21, x + ln, 284 + i * 21, '', PUSH, 3, 8 if ln > 12 else 4) + '</g>')
    return ''.join(o)


def waves(y0, h, x, w, n, amp, front=False):
    """Sea whose surface has n waves along a ship of length w that starts at x: a crest at the bow, fading aft."""
    def y(q):
        s = (x + w - q) / w                       # 0 at the bow, 1 at the stern
        if s < 0:
            return y0 - amp * math.exp(-(s * w / 26) ** 2)
        return y0 - amp * math.cos(2 * math.pi * n * s) * (1 - .35 * min(s, 1.3))
    pts = ' L'.join(f'{q} {y(q):.1f}' for q in range(0, 1001, 5))
    if front:
        return f'<path d="M{pts} V{y0 + h} H0 Z" fill="{SEA}" opacity=".55"></path><path d="M{pts}" fill="none" stroke="{PUSH}" stroke-width="2.4"></path>'
    return f'<path d="M{pts} V{y0 + h} H0 Z" fill="{SEA}"></path><path d="M{pts}" fill="none" stroke="{PUSH}" stroke-width="2.4"></path>'


def scene2():
    a, b = (110, 50, 250, 600, 5.45, 5), (320, 120, 250, 600, 1, 20)
    o = [waves(*a), ship(250, 110, 600), waves(*a, True), f'<rect x="0" y="160" width="1000" height="60" fill="{SKY}"></rect>',
         '<g>' + waves(*b) + ship(250, 320, 600) + waves(*b, True) + '</g>',
         f'<g class="rs-pop" style="--d: 1.5s"><path d="M250 268 V396 M850 268 V396" stroke="{RUST}" stroke-width="1.6" stroke-dasharray="5 4"></path>'
         + arrow(550, 390, 254, 390, '', RUST, 2.4, 9) + arrow(550, 390, 846, 390, '', RUST, 2.4, 9) + '</g>']
    return ''.join(o)


def scene3():
    o = [flat(150, 66), ship(130, 150, 740), flat(150, 66, True), arrow(890, 100, 960, 100, '', N, 4, 13), PANEL]
    for i, (w, c) in enumerate(((700, RUST), (686, ORANGE), (508, PUSH))):
        y = 246 + i * 62
        o.append(f'<g class="rs-pop" style="--d: {.6 + i * 1.5}s"><rect x="150" y="{y + 14}" width="{w}" height="26" rx="4" fill="{c}"></rect></g>')
    return ''.join(o)


def scene4():
    x0, x1, y0, y1 = 130, 900, 380, 70
    X = lambda v: x0 + (v - 12) / 14 * (x1 - x0)
    Y = lambda p: y0 - p / 70 * (y0 - y1)
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{CREAM}"></rect><rect x="{x0}" y="{y1}" width="{x1 - x0}" height="{y0 - y1}" fill="#FFFFFF" stroke="{N}" stroke-width="1.4"></rect>']
    for p in range(0, 71, 10):
        o.append(f'<path d="M{x0} {Y(p):.1f} H{x1}" stroke="#E2DCCD"></path>' + (f'<text x="{x0 - 12}" y="{Y(p) + 6:.1f}" text-anchor="end" class="rs-ax">{p}</text>' if p % 20 == 0 else ''))
    for v in range(12, 27, 2):
        o.append(f'<text x="{X(v):.1f}" y="{y0 + 22}" text-anchor="middle" class="rs-ax">{v}</text>')
    o.append(f'<polyline pathLength="1" class="rs-draw" points="' + ' '.join(f'{X(12 + i):.1f},{Y(p):.1f}' for i, p in enumerate(POWER)) + f'" fill="none" stroke="{RUST}" stroke-width="4"></polyline>')
    for i, v in enumerate((16, 20, 24)):
        p = POWER[v - 12]
        o.append(f'<g class="rs-pop" style="--d: {2 + i * .9:.1f}s"><path d="M{X(v):.1f} {y0} V{Y(p):.1f} H{x0}" stroke="{PUSH}" stroke-width="1.8" stroke-dasharray="6 5" fill="none"></path>'
                 f'<circle cx="{X(v):.1f}" cy="{Y(p):.1f}" r="8" fill="{PUSH}" stroke="#FFFFFF" stroke-width="2"></circle><text x="{X(v) - 14:.1f}" y="{Y(p) - 12:.1f}" text-anchor="end" class="rs-pt" style="fill: {PUSH}">{round(p)} MW</text></g>')
    return ''.join(o)


def scene5():
    o = []
    for i, (cls, w, c) in enumerate((('rs-fast', 1197, RUST), ('rs-slow', 740, GREEN))):
        y = 128 + i * 196
        o.append(f'<rect x="0" y="{y}" width="1000" height="26" fill="{SEA}"></rect><path d="M60 {y - 46} V{y + 26} M940 {y - 46} V{y + 26}" stroke="{N}" stroke-width="1.6" stroke-dasharray="5 4"></path>'
                 f'<g class="{cls}">' + ship(740, y + 4, 190) + '</g>' + f'<rect x="0" y="{y + 4}" width="1000" height="22" fill="{SEA}" opacity=".5"></rect>'
                 f'<rect x="60" y="{y + 40}" width="{w / 1197 * 640:.0f}" height="24" rx="4" fill="{c}" class="rs-fuel"></rect>')
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    o += [f'<g class="rs-sc rs-s{i + 1}">{f()}</g>' for i, f in enumerate((scene1, scene2, scene3, scene4, scene5))]
    o.append(labels('rs', [
        (500, 40, 'middle', 1, .5, 'drag'), (500, 240, 'middle', 1, 1, 'plate'), (500, 412, 'middle', 1, 3, 'still'),
        (350, 40, 'start', 2, .5, 'slow'), (350, 206, 'start', 2, .5, 'fast'), (550, 424, 'middle', 2, 1.5, 'long'),
        (150, 250, 'start', 3, .6, 'eng'), (150, 312, 'start', 3, 2.1, 'shaft'), (150, 374, 'start', 3, 3.6, 'tow'),
        (130, 48, 'start', 4, .5, 'mw'), (515, 428, 'middle', 4, .5, 'kn'),
        (60, 60, 'start', 5, .5, 'v1'), (720, 186, 'start', 5, 2, 'f1'), (60, 256, 'start', 5, .5, 'v2'), (476, 382, 'start', 5, 3, 'f2')]))
    return wrap_svg(''.join(o))


S = '.an.an-resist'
CSS = ''.join([
    step_css(S, 5),
    f'{S} .rs-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .rs-s{i}' for i in range(1, 6)) + '{opacity:1}',
    f'{S} text.rs-pt{{font-size:20px;font-weight:800}}{S} text.rs-ax{{font-size:16px;font-weight:600}}',
    '@keyframes rs-in{from{opacity:0}to{opacity:1}}@keyframes rs-line{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}',
    ''.join(f'{S}.c{i} .rs-s{i} .rs-pop{{animation:rs-in .8s var(--d,0s) both}}' for i in (1, 2, 3, 4)),
    f'{S} .rs-draw{{stroke-dasharray:1}}{S}.c4 .rs-draw{{animation:rs-line 2s .4s both}}',
    '@keyframes rs-go{from{transform:translateX(-680px)}to{transform:none}}@keyframes rs-bar{from{transform:scaleX(0)}to{transform:none}}',
    # 17 knots takes 21/17 of the time of 21 knots
    f'{S} .rs-fuel{{transform-origin:60px 0}}{S}.c5 .rs-fast{{animation:rs-go 5s .6s linear both}}{S}.c5 .rs-slow{{animation:rs-go 6.18s .6s linear both}}',
    f'{S}.c5 .rs-s5 .rs-fuel{{animation:rs-bar 5s .6s linear both}}',
])

ENTRY = """{ id: 'resist', cls: 'an-resist', ms: 11000, words: ['knot', 'froude-number', 'propeller', 'bulbous-bow', 'antifouling'], title: t('Resistance and power'), steps: [
      [t('Friction'), t('A moving hull drags along the water that touches it, and that layer drags the next one. This is friction. At normal speeds it is the largest part of the resistance of a big cargo ship. It grows with the wetted surface of the hull, and a rough or overgrown hull makes it worse.')],
      [t('Making waves'), t('A ship also spends energy on waves. The faster she goes, the longer her waves become. At low speed many short waves fit along the hull. As the wave gets longer compared with the ship, she digs a trough for herself and this resistance shoots up. The Froude number shows how close she is to that.')],
      [t('From the engine to the water'), t('Power is force times speed: the resistance times the speed of the ship. But the engine must give more than that. A little is lost in the shaft and its bearings, and much more at the propeller, which leaves behind a stream of swirling water. Of the power of the engine, about 70% moves the ship.')],
      [t('A little faster, a lot more power'), t('Resistance grows at least with the square of the speed. Power is resistance times speed, so it grows roughly with the cube: twice the speed needs about eight times the power. When the waves grow, it is even more. This is a container ship 300 m long.')],
      [t('Slow steaming'), t('Over the same distance, the slower ship needs far less power, but for a longer time. The fuel for the voyage falls roughly with the square of the speed. Here she goes from 21 to 17 knots: she arrives over two days later and burns 38% less. Try it in the lab below.')]] },"""

LABELS = ("rs_drag: t('The hull drags water along with it'), rs_plate: t('Close up: the hull and the water beside it'), rs_still: t('Further away, the water stays still'), "
          "rs_slow: t('A ship 180 m long at 14 knots: short waves'), rs_fast: t('The same ship at 33 knots: one long wave'), rs_long: t('The wave is as long as the ship'), "
          "rs_eng: t('Engine: 100%'), rs_shaft: t('After the shaft: 98%'), rs_tow: t('Moves the ship: about 70%'), "
          "rs_mw: t('Power of the engine (MW)'), rs_kn: t('Speed (knots)'), "
          "rs_v1: t('21 knots: 9.9 days for 5,000 nautical miles'), rs_f1: t('1,200 t of fuel'), rs_v2: t('17 knots: 12.3 days'), rs_f2: t('740 t of fuel')")

if __name__ == '__main__':
    install('resist', 'propulsion', svg(), CSS, ENTRY, LABELS, 5)
