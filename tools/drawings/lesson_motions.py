"""How it works: how a ship moves in waves (an-motions). Six motions, waves, the roll period, meeting the waves, resonance, what helps.

One ship and one wave run through steps 2 to 5: breadth 30 m, GM 2.25 m (own roll period 16 s), 16 knots, waves of 10 s (156 m long).
Meeting the waves follows IMO MSC.1/Circ.1228: T_e = 3 T_w² / (3 T_w + V cos a), a = 0° from ahead. tools/tests/motions.test.mjs works the labels out again.
"""
import math
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, labels, step_css, arrow, wrap_svg, install
from lesson_damage import rect

OK, DEEP = '#3E8E5E', '#8FC1DC'
OWN, TW, V = 16, 10, 16
meet = lambda v, a: 3 * TW * TW / (3 * TW + v * math.cos(math.radians(a)))


def path(pts, c, w, extra='', fill='none', end=''):
    return '<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + end + f'" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {extra}></path>'


def both(x1, y1, x2, y2, c=RUST):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return arrow(mx, my, x1, y1, '', c, 4, 12) + arrow(mx, my, x2, y2, '', c, 4, 12)


def turn(cx, cy, r, a, b, c=RUST):
    """An arc with a head at both ends, angles in degrees, 0 = right, 90 = up."""
    p = lambda d: (cx + r * math.cos(math.radians(d)), cy - r * math.sin(math.radians(d)))
    pts = [p(a + (b - a) * i / 24) for i in range(25)]
    heads = ''.join(arrow(*pts[i], *pts[j], '', c, 4, 12) for i, j in ((2, 0), (22, 24)))
    return path(pts, c, 4) + heads


def swell(x0, x1, y, lam, amp, bottom, crest, cls='', style=''):
    """Waves with a crest at x = crest, filled down to bottom."""
    pts = [(x, y - amp * math.cos(2 * math.pi * (x - crest) / lam)) for x in range(int(x0), int(x1) + 1, 6)]
    return f'<g class="{cls}" style="{style}">' + path(pts, N, 2.4, '', DEEP, f' V{bottom} H{x0} Z') + '</g>'


def side(x, w, top, wl, keel):
    """A ship from the side, bow to the right."""
    n = int((w - 90) // 24)
    boxes = ''.join(rect(x + 58 + i * 24, top - 14, 22, 14, (ORANGE, YELLOW, STEEL)[i % 3], f'stroke="{N}" stroke-width="1.4"') for i in range(n))
    return (rect(x + 16, top - 34, 32, 34, CREAM) + rect(x + 24, top - 46, 12, 12, RUST) + boxes
            + f'<path d="M{x} {top} H{x + w} L{x + w - 14} {wl} L{x + w - 10} {keel - 8} Q{x + w - 12} {keel} {x + w - 26} {keel} H{x + 34} L{x + 4} {wl} Z" fill="{STEEL}" stroke="{N}" stroke-width="2.6" stroke-linejoin="round"></path>'
            + f'<path d="M{x + 4} {wl} H{x + w - 14} L{x + w - 10} {keel - 8} Q{x + w - 12} {keel} {x + w - 26} {keel} H{x + 34} Z" fill="{RUST}" stroke="{N}" stroke-width="1.8" stroke-linejoin="round"></path>')


def sect(cx, wl, b, up, down, r=34):
    """A ship from ahead: half-breadth b, up above and down below the waterline."""
    low = f'V{wl + down - r} Q{cx + b} {wl + down} {cx + b - r} {wl + down} H{cx - b + r} Q{cx - b} {wl + down} {cx - b} {wl + down - r} V{wl} Z'
    return (rect(cx - b * .62, wl - up - 44, b * 1.24, 44, CREAM) + ''.join(rect(cx - b * .5 + i * b * .27, wl - up - 34, b * .18, 13, DEEP, f'stroke="{N}" stroke-width="1.4"') for i in range(4))
            + rect(cx - b, wl - up, 2 * b, up + 2, STEEL, f'stroke="{N}" stroke-width="3"') + f'<path d="M{cx - b} {wl} H{cx + b} {low}" fill="{RUST}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>')


def water(x, w, y, h=440):
    return rect(x, y, w, h - y, SEA, '') + f'<path d="M{x} {y} H{x + w}" stroke="{WAVE}" stroke-width="3"></path>'


def scene1():
    top = f'<path d="M745 196 H880 Q930 204 946 225 Q930 246 880 254 H745 Q733 225 745 196 Z" fill="{STEEL}" stroke="{N}" stroke-width="3"></path>' + rect(752, 207, 26, 36, CREAM) + ''.join(rect(790 + i * 26, 209, 22, 32, (ORANGE, YELLOW, STEEL, ORANGE)[i], f'stroke="{N}" stroke-width="1.6"') for i in range(4))
    return (water(0, 664, 236) + rect(668, 0, 332, 440, SEA, '') + f'<path d="M334 0 V440 M667 0 V440" stroke="{N}" stroke-width="2"></path>'
            + f'<g class="mo-a">{side(68, 200, 204, 236, 272)}</g><g class="mo-b">{sect(500, 236, 62, 42, 48, 24)}</g><g class="mo-c">{top}</g>'
            + both(167, 88, 167, 148) + turn(167, 236, 132, -24, 24) + turn(500, 236, 122, 62, 118) + both(400, 330, 600, 330) + turn(840, 225, 128, -20, 20) + both(760, 310, 920, 310))


def scene2():
    o = []
    for y, lam, amp, bot, sec, x in ((118, 120, 12, 200, 2.5, 260), (330, 480, 26, 440, 5, 260)):
        o.append(swell(-480, 1000, y, lam, amp, bot, x, 'mo-run', f'--w: {lam}px; --t: {sec}s'))
        o.append(f'<circle cx="{x}" cy="{y}" r="{amp}" fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-dasharray="5 5"></circle><g class="mo-orb" style="transform-origin: {x}px {y}px; --t: {sec}s"><circle cx="{x}" cy="{y - amp}" r="9" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></circle></g>')
        o.append(f'<path d="M{x} {y - amp - 38} v22 M{x + lam} {y - amp - 38} v22" stroke="{N}" stroke-width="2"></path>' + both(x + 3, y - amp - 27, x + lam - 3, y - amp - 27))
    return rect(0, 200, 1000, 12, CREAM, '') + ''.join(o)


def scene3():
    o = [water(0, 1000, 240)]
    for cx, gm, sec, cls in ((250, 2.25, 4, 'mo-stiff'), (750, 1.0, 6, 'mo-soft')):
        m = 190
        g = m + gm * 34
        o.append(f'<g class="{cls}" style="transform-origin: {cx}px 240px">{sect(cx, 240, 105, 64, 86)}<path d="M{cx} {m} V{g}" stroke="{CREAM}" stroke-width="4"></path>'
                 + ''.join(f'<circle cx="{cx}" cy="{y:.0f}" r="7" fill="{c}" stroke="{N}" stroke-width="2.6"></circle><text x="{cx + 16}" y="{y + 7:.0f}" class="mo-no">{k}</text>' for y, c, k in ((m, CREAM, 'M'), (g, YELLOW, 'G'))) + '</g>')
    return ''.join(o)


def scene4():
    o = []
    for x, cls, sec, d in ((0, 'mo-back', meet(V, 0) / 3, -1), (500, 'mo-run', meet(V, 180) / 3, 1)):
        o.append(f'<svg x="{x}" y="0" width="500" height="440" viewBox="0 0 500 440">' + swell(-260, 760, 262, 200, 16, 440, 250, cls, f'--w: 200px; --t: {sec:.2f}s') + f'<g class="mo-nod" style="--t: {sec:.2f}s">{side(135, 230, 214, 258, 304)}</g>'
                 + (arrow(480, 170, 400, 170, '', RUST, 5, 14) if d < 0 else arrow(20, 170, 100, 170, '', RUST, 5, 14)) + arrow(372, 236, 440, 236, '', N, 4, 12) + '</svg>')
    return ''.join(o) + f'<path d="M500 0 V440" stroke="{N}" stroke-width="3"></path>'


X = lambda te: 90 + (te - 4) * 30
Y = lambda te: 372 - 52 / math.sqrt((1 - (OWN / te) ** 2) ** 2 + (.2 * OWN / te) ** 2)


def scene5():
    o = [rect(X(13.4), 80, X(19.6) - X(13.4), 292, '#F3CDBB', ''), f'<path d="M90 60 V372 H890" fill="none" stroke="{N}" stroke-width="2.6"></path>', path([(X(4 + i / 8), Y(4 + i / 8)) for i in range(209)], RUST, 4.5)]
    o += [f'<path d="M{X(s)} 372 v8" stroke="{N}" stroke-width="2"></path><text x="{X(s)}" y="404" text-anchor="middle" class="mo-num">{s} s</text>' for s in (4, 8, 12, 16, 20, 24, 28)]
    for d, te, c in ((.4, meet(V, 135), RUST), (1.6, meet(8, 135), YELLOW), (2.8, meet(V, 45), OK)):
        o.append(f'<circle cx="{X(te):.0f}" cy="{Y(te):.0f}" r="10" fill="{c}" stroke="{N}" stroke-width="3" class="mo-pop" style="--d: {d}s"></circle>')
    return ''.join(o)


def scene6():
    cx, wl = 250, 230
    keel = ''.join(f'<path d="M{cx + s * 118} {wl + 84} L{cx + s * 146} {wl + 112}" stroke="{N}" stroke-width="8" stroke-linecap="round"></path><path d="M{cx + s * 127} {wl + 40} L{cx + s * 190} {wl + 58} L{cx + s * 190} {wl + 70} L{cx + s * 127} {wl + 60} Z" fill="{YELLOW}" stroke="{N}" stroke-width="2.6"></path>' for s in (-1, 1))
    tank = f'<path d="M{cx - 108} {wl - 40} h34 v62 h148 v-62 h34 v92 h-216 z" fill="{CREAM}" stroke="{N}" stroke-width="2.6"></path><path d="M{cx - 107} {wl - 8} h32 v30 h150 v-20 h32 v49 h-214 z" fill="{DEEP}"></path>'
    return (water(0, 550, wl) + sect(cx, wl, 127, 70, 104) + keel + tank + f'<path d="M550 0 V440" stroke="{N}" stroke-width="3"></path>'
            + '<svg x="552" y="0" width="448" height="440" viewBox="0 0 448 440">' + swell(-100, 560, 270, 330, 30, 440, 90, '', '') + f'<g class="mo-slam">{side(90, 250, 176, 226, 276)}</g>' + arrow(330, 150, 350, 210, '', RUST, 6, 16) + '</svg>')


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    o += [f'<g class="mo-sc mo-s{i + 1}">{f()}</g>' for i, f in enumerate((scene1, scene2, scene3, scene4, scene5, scene6))]
    o.append(labels('mo', [
        (167, 36, 'middle', 1, .2, 'fs'), (500, 36, 'middle', 1, .2, 'fa'), (833, 36, 'middle', 1, .2, 'fu'),
        (182, 122, 'start', 1, .8, 'heave'), (324, 316, 'end', 1, 1.4, 'pitch'), (500, 96, 'middle', 1, 2, 'roll'), (500, 366, 'middle', 1, 2.6, 'sway'), (900, 160, 'middle', 1, 3.2, 'yaw'), (840, 346, 'middle', 1, 3.8, 'surge'),
        (400, 86, 'start', 2, .5, 'w5'), (500, 258, 'middle', 2, 1.4, 'w10'), (300, 410, 'start', 2, 2.6, 'ball'),
        (250, 50, 'middle', 3, .3, 'stiff'), (750, 50, 'middle', 3, 1.2, 'soft'), (250, 384, 'middle', 3, .8, 't16'), (750, 384, 'middle', 3, 1.7, 't24'),
        (250, 50, 'middle', 4, .3, 'ahead'), (750, 50, 'middle', 4, 1.2, 'behind'), (250, 390, 'middle', 4, .8, 'e6'), (750, 390, 'middle', 4, 1.7, 'e21'),
        (100, 42, 'start', 5, .2, 'far'), (890, 430, 'end', 5, .2, 'axis'), (562, 130, 'start', 5, .6, 'same'), (318, 286, 'end', 5, 1.8, 'slow'), (110, 340, 'start', 5, 3, 'into'),
        (250, 44, 'middle', 6, .3, 'tank'), (540, 262, 'end', 6, 1, 'fin'), (250, 384, 'middle', 6, 1.7, 'bk'), (776, 60, 'middle', 6, 2.4, 'slam')]))
    return wrap_svg(''.join(o))


S = '.an.an-motions'
ST = range(1, 7)
CSS = ''.join([
    step_css(S, 6),
    f'{S} .mo-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .mo-s{i}' for i in ST) + '{opacity:1}',
    f'{S} text.mo-num{{font-size:18px}}{S} text.mo-no{{font-size:21px;font-weight:800;fill:#fff;stroke:{N};stroke-width:4px;paint-order:stroke}}',
    '@keyframes mo-in{from{opacity:0}to{opacity:1}}@keyframes mo-tilt{from{transform:rotate(calc(-1*var(--a)))}to{transform:rotate(var(--a))}}@keyframes mo-go{to{transform:translateX(var(--w))}}@keyframes mo-gb{to{transform:translateX(calc(-1*var(--w)))}}@keyframes mo-or{to{transform:rotate(360deg)}}',
    f'{S} .mo-orb{{transform-box:view-box}}{S} .mo-stiff,{S} .mo-soft{{transform-box:view-box}}{S} .mo-a,{S} .mo-b,{S} .mo-c,{S} .mo-nod{{transform-box:fill-box;transform-origin:50% 60%}}{S} .mo-slam{{transform-box:fill-box;transform-origin:20% 80%;transform:rotate(-9deg)}}',
    f'{S}.c1 .mo-a{{--a:5deg;animation:mo-tilt 1.8s ease-in-out infinite alternate}}{S}.c1 .mo-b{{--a:12deg;animation:mo-tilt 2.2s ease-in-out infinite alternate}}{S}.c1 .mo-c{{--a:7deg;animation:mo-tilt 2.6s ease-in-out infinite alternate}}',
    ''.join(f'{S}.c{i} .mo-run{{animation:mo-go var(--t) linear infinite}}' for i in (2, 4)) + f'{S}.c4 .mo-back{{animation:mo-gb var(--t) linear infinite}}{S}.c2 .mo-orb{{animation:mo-or var(--t) linear infinite}}{S}.c4 .mo-nod{{--a:3deg;animation:mo-tilt calc(var(--t)/2) ease-in-out infinite alternate}}',
    f'{S}.c3 .mo-stiff{{--a:13deg;animation:mo-tilt 2s ease-in-out infinite alternate}}{S}.c3 .mo-soft{{--a:13deg;animation:mo-tilt 3s ease-in-out infinite alternate}}{S}.c5 .mo-pop{{animation:mo-in .8s var(--d,0s) both}}',
])

ENTRY = """{ id: 'motions', cls: 'an-motions', ms: 12000, words: ['roll-and-pitch', 'roll-period', 'encounter-period', 'slamming', 'metacentre'], title: t('How a ship moves in waves'), steps: [
      [t('Six motions'), t('A ship at sea moves in six ways. She turns about three axes: rolling from side to side, pitching bow up and bow down, and yawing left and right. She also moves along them: up and down is heave, sideways is sway, forward and back is surge. Rolling is the largest, because a hull is long but narrow.')],
      [t('Waves'), t('A wave is measured by its period: the seconds between two crests. In deep water its length is about 1.56 × the period squared. A wave of 5 seconds is 39 m long, one of 10 seconds 156 m. Long waves also travel faster. The water itself hardly travels: it goes round in circles, like the orange ball.')],
      [t('A rhythm of her own'), t('Push a ship over in calm water and let go: she rolls back and forth in her own rhythm. A rule of thumb gives the time for one full roll: 0.8 × breadth ÷ √GM. With 30 m and a GM of 2.25 m that is 16 seconds: stiff and quick. With a GM of 1.0 m it is 24 seconds: tender and slow.')],
      [t('Meeting the waves'), t('What counts is how often the ship meets a crest. Here the waves come every 10 seconds and she sails at 16 knots. Heading into them she meets one every 6.5 seconds. With the waves from behind it takes 21 seconds, because they have to catch up with her. Each change of speed or course changes this rhythm.')],
      [t('When the rhythms match'), t('If the waves come in step with her own roll period, each one adds a little and the rolling grows: resonance. At 16 knots with these waves at an angle from behind, that is just what happens: 16 seconds. The cure is to break the rhythm. If she slows down to 8 knots, she meets them every 12 seconds. If she keeps her 16 knots but turns into them, every 7.')],
      [t('What helps'), t('Bilge keels, long fins along the bottom corners, brake the rolling at any speed. Stabiliser fins work like small wings, so they need speed. In an anti-roll tank, water flows from side to side a little late and pushes against the roll. In high waves from ahead the bow can rise out of the water and slam down: then the master slows down.')]] },"""

LAB = {
    'fs': 'From the side', 'fa': 'From ahead', 'fu': 'From above', 'heave': 'Heave', 'pitch': 'Pitching', 'roll': 'Rolling', 'sway': 'Sway', 'yaw': 'Yawing', 'surge': 'Surge',
    'w5': '5 s: 39 m long', 'w10': '10 s: 156 m long', 'ball': 'The water goes round in circles',
    'stiff': 'Stiff: GM 2.25 m', 'soft': 'Tender: GM 1.0 m', 't16': 'One roll: 16 s', 't24': 'One roll: 24 s',
    'ahead': 'Waves from ahead', 'behind': 'Waves from behind', 'e6': 'A crest every 6.5 s', 'e21': 'A crest every 21 s',
    'far': 'How far she rolls', 'axis': 'Time between two crests that meet the ship', 'same': 'In step: 16 s', 'slow': 'At 8 knots: 12 s', 'into': 'Turned: 7 s',
    'tank': 'Anti-roll tank', 'fin': 'Stabiliser fin', 'bk': 'Bilge keels', 'slam': 'Slamming'}
LABELS = ', '.join(f"mo_{k}: t('{v}')" for k, v in LAB.items())

if __name__ == '__main__':
    install('motions', 'tides', svg(), CSS, ENTRY, LABELS, 6)
