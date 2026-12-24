"""How it works: tides and passage planning (an-tides). Why tides happen, the height of the tide, clearance, squat, the tidal window, the plan.

One ship and one tide run through steps 2 to 5: low water 1.2 m at 06:00, high water 5.2 m at 12:00, charted depth 9.1 m, draught 10.5 m,
block coefficient 0.8, 10 knots, 1.0 m to spare. tools/tests/tides.test.mjs works the labels out again.
"""
import math
from lessonkit import N, SKY, SEA, WAVE, SAND, CREAM, RUST, STEEL, ORANGE, YELLOW, labels, step_css, arrow, wrap_svg, install
from lesson_damage import rect

LW, HW, DEPTH, DRAUGHT, SQUAT, SPARE = 1.2, 5.2, 9.1, 10.5, .8, 1.0
OK, WATER, DEEP = '#3E8E5E', '#8FC1DC', '#5BA3C9'
tide = lambda h: (LW + HW) / 2 - (HW - LW) / 2 * math.cos(math.pi * h / 6)     # h hours after 06:00


def line(pts, c, w, extra=''):
    return '<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {extra}></path>'


def sky_body(cx, cy, a, b, turn, moon, sun):
    """The Earth from above the pole with its water; the moon at angle `moon` (degrees), sunlight from the left if `sun`."""
    mx, my = cx + 175 * math.cos(math.radians(moon)), cy - 135 * math.sin(math.radians(moon))
    o = [f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{b}" transform="rotate({turn} {cx} {cy})" fill="{WATER}" stroke="{N}" stroke-width="2" class="td-bulge"></ellipse>',
         f'<circle cx="{cx}" cy="{cy}" r="52" fill="#9DBB86" stroke="{N}" stroke-width="2.4"></circle><path d="M{cx - 30} {cy - 20} q18 -20 34 -6 q22 4 14 22 q-20 16 -32 2 q-20 0 -16 -18 z" fill="#7C9C66"></path>',
         f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="17" fill="#E9E4D6" stroke="{N}" stroke-width="2.4"></circle><circle cx="{mx - 5:.0f}" cy="{my - 4:.0f}" r="4" fill="#CFC8B4"></circle>']
    if sun:
        o += [arrow(cx - 215, cy + d, cx - 150, cy + d, '', '#D99A1E', 4, 11) for d in (-26, 0, 26)]
    return ''.join(o)


def scene1():
    return (f'<path d="M500 30 V410" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 6"></path>'
            + sky_body(250, 225, 112, 66, 0, 0, 1) + sky_body(750, 225, 76, 88, 0, 90, 1))


def axes(x0, w, base, hours, step):
    o = [f'<path d="M{x0} {base} H{x0 + w * hours}" stroke="{N}" stroke-width="2.4"></path>']
    for h in range(0, hours + 1, step):
        o.append(f'<path d="M{x0 + w * h} {base} v8" stroke="{N}" stroke-width="2"></path><text x="{x0 + w * h}" y="{base + 32}" text-anchor="middle" class="td-num">{6 + h:02d}:00</text>')
    return ''.join(o)


def scene2():
    x0, w, base, k, o, nos, done = 90, 110, 372, 60, [], [], 0
    for i, n in enumerate((1, 2, 3, 3, 2, 1)):
        y0, y1 = base - k * (LW + (HW - LW) * done / 12), base - k * (LW + (HW - LW) * (done + n) / 12)
        done += n
        o.append(f'<g class="td-pop" style="--d: {.6 + i * .7:.1f}s">' + rect(x0 + w * i, y1, w, y0 - y1, DEEP, f'stroke="{N}" stroke-width="1.6"') + rect(x0 + w * i, y0, w, base - y0, WATER, '') + '</g>')
        nos.append(f'<g class="td-pop" style="--d: {.6 + i * .7:.1f}s"><text x="{x0 + w * i + w / 2}" y="{max(y1 + (y0 - y1) / 2 + 8, y1 + 19):.0f}" text-anchor="middle" class="td-no">{n}</text></g>')
    o.append(line([(x0 + w * h / 10, base - k * tide(h / 10)) for h in range(61)], RUST, 4))
    return ''.join(o + nos) + axes(x0, w, base, 6, 1)


def vessel(x, w, top, keel):
    """A ship from the side, bow to the right: deck at top, keel at keel."""
    low = f'L{x + w - 12} {top + 34} Q{x + w - 24} {keel - 80} {x + w - 6} {keel - 44} Q{x + w + 6} {keel} {x + w - 44} {keel} H{x + 78} Q{x + 50} {keel - 6} {x + 42} {keel - 74} L{x + 4} {top + 34} Z'
    aft = rect(x + 10, keel - 66, 18, 58, STEEL) + f'<ellipse cx="{x + 38}" cy="{keel - 36}" rx="5" ry="25" fill="{YELLOW}" stroke="{N}" stroke-width="2"></ellipse>'
    return (rect(x + 22, top - 48, 46, 48, CREAM) + rect(x + 34, top - 66, 16, 18, RUST) + ''.join(rect(x + 86 + i * 38, top - 20, 35, 20, (ORANGE, YELLOW, STEEL)[i % 3], f'stroke="{N}" stroke-width="1.4"') for i in range(int((w - 130) // 38)))
            + aft + f'<path d="M{x} {top} H{x + w} {low}" fill="{STEEL}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>'
            + f'<path d="M{x + 4} {top + 34} {low}" fill="{RUST}" stroke="{N}" stroke-width="2" stroke-linejoin="round"></path>')


K, TOP, BED = 20, 110, 356     # pixels per metre, the water surface, the seabed


def bay(dip=None):
    s = f'<path d="M0 {TOP} H1000 V{BED} H0 Z" fill="{SEA}"></path>' if not dip else f'<path d="M0 {TOP} H{dip[0] - 60} C{dip[0]} {TOP} {dip[0]} {TOP + 12} {dip[0] + 60} {TOP + 12} H{dip[1] - 60} C{dip[1]} {TOP + 12} {dip[1]} {TOP} {dip[1] + 60} {TOP} H1000 V{BED} H0 Z" fill="{SEA}"></path>'
    return s + rect(0, BED, 1000, 440 - BED, SAND, '') + f'<path d="M0 {BED} H1000" stroke="#8E7A50" stroke-width="3"></path>'


def gauge(x, a, b, c=N):
    m = (a + b) / 2
    return arrow(x, m, x, a + 1, '', c, 2.6, 8) + arrow(x, m, x, b - 1, '', c, 2.6, 8)


def scene3():
    datum = TOP + 3.2 * K
    return (bay() + vessel(400, 340, TOP - 34, TOP + DRAUGHT * K) + f'<path d="M0 {datum} H400 M744 {datum} H1000" stroke="{RUST}" stroke-width="2.6" stroke-dasharray="9 6"></path>'
            + f'<path d="M744 {TOP + DRAUGHT * K} H800" stroke="{N}" stroke-width="1.6"></path>'
            + '<g class="td-pop" style="--d: .5s">' + gauge(80, TOP, datum, RUST) + '</g><g class="td-pop" style="--d: 1.5s">' + gauge(80, datum, BED) + '</g>'
            + '<g class="td-pop" style="--d: 2.5s">' + gauge(780, TOP, TOP + DRAUGHT * K) + '</g><g class="td-pop" style="--d: 3.5s">' + gauge(780, TOP + DRAUGHT * K, BED, OK) + '</g>')


def scene4():
    a, b = TOP + DRAUGHT * K, TOP + (DRAUGHT + SQUAT) * K
    flow = ''.join(f'<path d="M850 {b + 7 + i * 6} H550" stroke="#FFFFFF" stroke-width="2.4" stroke-dasharray="26 18" class="td-flow"></path>' for i in range(2))
    return (bay((540, 860)) + f'<path d="M480 20 V{BED}" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 6"></path>' + vessel(60, 320, TOP - 34, a) + f'<path d="M380 {a} H424" stroke="{N}" stroke-width="1.6"></path>' + gauge(410, a, BED, OK)
            + '<g class="td-sink">' + vessel(540, 320, b - 244, b) + '</g>' + flow + f'<path d="M860 {b} H904" stroke="{N}" stroke-width="1.6"></path>' + gauge(890, b, BED, RUST))


def scene5():
    x0, w, base, k = 90, 65, 372, 50
    need = base - k * 3.2
    return (f'<g class="td-pop" style="--d: 2s">' + rect(x0 + 3 * w, 74, 6 * w, base - 74, '#CDE5CF', '') + f'<path d="M{x0 + 3 * w} 74 V{base} M{x0 + 9 * w} 74 V{base}" stroke="{OK}" stroke-width="3"></path></g>'
            + line([(x0 + w * h / 10, base - k * tide(h / 10)) for h in range(121)], RUST, 4.5) + f'<path d="M{x0} {need} H{x0 + 12 * w}" stroke="{N}" stroke-width="2.6" stroke-dasharray="9 6"></path>'
            + ''.join(f'<circle cx="{x0 + h * w}" cy="{need}" r="7" fill="{CREAM}" stroke="{N}" stroke-width="3"></circle>' for h in (3, 9)) + axes(x0, w, base, 12, 3))


def scene6():
    way = [(70, 372), (190, 300), (330, 268), (430, 160), (590, 92)]
    o = [rect(0, 0, 650, 440, '#DCEBF2', ''), f'<path d="M0 0 H470 Q400 60 300 70 Q240 130 150 130 Q90 190 0 200 Z" fill="#E9D9A6" stroke="{N}" stroke-width="2"></path>',
         f'<path d="M650 440 V230 Q560 250 520 320 Q430 350 390 440 Z" fill="#E9D9A6" stroke="{N}" stroke-width="2"></path>',
         f'<path d="M300 180 q40 -26 62 6 q6 34 -30 32 q-40 0 -32 -38 z M470 250 q34 -20 46 8 q0 26 -30 24 q-26 -6 -16 -32 z" fill="{WATER}" stroke="{RUST}" stroke-width="2.6" stroke-dasharray="6 5"></path>']
    o.append(line(way, N, 3.4, 'stroke-dasharray="14 8" class="td-way"'))
    o += [f'<circle cx="{x}" cy="{y}" r="9" fill="{CREAM}" stroke="{N}" stroke-width="3.4"></circle>' for x, y in way]
    o.append(f'<g transform="translate(258 284) rotate(-13)"><path d="M-26 -9 H12 L28 0 L12 9 H-26 Z" fill="{RUST}" stroke="{N}" stroke-width="2.4"></path></g>')
    o.append(f'<path d="M650 0 V440" stroke="{N}" stroke-width="3"></path>')
    o += [f'<g class="td-pop" style="--d: {.6 + i * .9:.1f}s"><circle cx="694" cy="{84 + i * 88}" r="21" fill="{N}"></circle><text x="694" y="{91 + i * 88}" text-anchor="middle" class="td-no">{i + 1}</text></g>' for i in range(4)]
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    o += [f'<g class="td-sc td-s{i + 1}">{f()}</g>' for i, f in enumerate((scene1, scene2, scene3, scene4, scene5, scene6))]
    o.append(labels('td', [
        (250, 46, 'middle', 1, .3, 'spring'), (750, 46, 'middle', 1, 1.2, 'neap'), (250, 396, 'middle', 1, .8, 'spring2'), (750, 396, 'middle', 1, 1.7, 'neap2'), (425, 264, 'middle', 1, .5, 'moon'), (16, 184, 'start', 1, .5, 'sun'),
        (90, 38, 'start', 2, .2, 'parts'), (100, 346, 'start', 2, .4, 'low'), (770, 72, 'start', 2, 4.6, 'high'),
        (98, 150, 'start', 3, .5, 'h'), (98, 200, 'start', 3, 1, 'datum'), (98, 280, 'start', 3, 1.5, 'cd'), (796, 236, 'start', 3, 2.5, 'dr'), (796, 346, 'start', 3, 3.5, 'uk'),
        (220, 30, 'middle', 4, .3, 'stop'), (720, 30, 'middle', 4, .8, 'go'), (424, 346, 'start', 4, .6, 'c1'), (904, 350, 'start', 4, 2.4, 'c2'), (500, 412, 'middle', 4, 3.4, 'narrow'),
        (90, 42, 'start', 5, .3, 'sum'), (98, 200, 'start', 5, 1, 'need'), (480, 330, 'middle', 5, 2.2, 'pass'),
        *[(728, 92 + i * 88, 'start', 6, .6 + i * .9, k) for i, k in enumerate(('p1', 'p2', 'p3', 'p4'))]]))
    return wrap_svg(''.join(o))


S = '.an.an-tides'
ST = range(1, 7)
CSS = ''.join([
    step_css(S, 6),
    f'{S} .td-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .td-s{i}' for i in ST) + '{opacity:1}',
    f'{S} text.td-num{{font-size:18px}}{S} text.td-no{{font-size:21px;font-weight:800;fill:#fff;stroke:{N};stroke-width:4px;paint-order:stroke}}',
    '@keyframes td-in{from{opacity:0}to{opacity:1}}@keyframes td-dn{from{transform:translateY(-16px)}}@keyframes td-fl{to{stroke-dashoffset:-44}}@keyframes td-bu{from{transform:scale(.86,1.04)}}',
    ''.join(f'{S}.c{i} .td-s{i} .td-pop{{animation:td-in .8s var(--d,0s) both}}' for i in (2, 3, 5, 6)),
    f'{S} .td-bulge{{transform-box:fill-box;transform-origin:center}}{S}.c1 .td-bulge{{animation:td-bu 2.4s .3s ease-out both}}{S}.c4 .td-sink{{animation:td-dn 3s .9s ease-in-out both}}{S}.c4 .td-flow{{animation:td-fl 1s linear infinite}}{S}.c6 .td-way{{animation:td-fl 2.4s linear infinite}}',
])

ENTRY = """{ id: 'tides', cls: 'an-tides', ms: 12000, words: ['tide', 'chart-datum', 'under-keel-clearance', 'squat', 'draught'], title: t('Tides and passage planning'), steps: [
      [t('Why the sea rises and falls'), t('The Moon pulls hardest on the side of the Earth that faces it and least on the far side. The water bulges on both sides, and the Earth turns under the bulges. Most coasts get high water about every 12 hours and 25 minutes. When the Sun pulls along the same line, the tide is larger: spring tide. At half moon it is smaller: neap tide.')],
      [t('How high is the water now?'), t('Tide tables give the times and heights of high and low water. In between, the water rises slowly at first, fastest halfway and slowly again at the end. A rule of thumb splits the rise into twelfths: 1, 2, 3, 3, 2 and 1 in the six hours. Here it is 4 m in all, so 1 m in the third hour.')],
      [t('Water under the keel'), t('A chart shows the depth below chart datum, a level the tide hardly ever falls below. Add the height of the tide to get the real depth: 9.1 + 3.2 = 12.3 m. This ship reaches 10.5 m down, so 1.8 m is left: the under-keel clearance.')],
      [t('Squat'), t('A moving ship pushes the water back past her hull. Under the bottom it speeds up, its pressure falls, and the ship sinks deeper: squat. This ship loses about 0.8 m at 10 knots. Twice the speed gives four times the squat, so slowing down is the quickest cure. In a narrow channel squat is about twice as large.')],
      [t('The tidal window'), t('The master wants 1.0 m to spare. Draught, squat and margin come to 12.3 m. The chart gives 9.1 m, so the tide must add 3.2 m. The curve shows when: from about 9 in the morning until 3 in the afternoon. Best is to pass before high water: if she touches the ground then, the rising water lifts her off.')],
      [t('The passage plan'), t('Every voyage is planned from berth to berth in four stages. 1: collect charts, tides, weather and warnings. 2: draw the route, the dangers to keep away from and the points where the course changes. 3: set times and conditions for sailing. 4: check the position often, and correct when wind or current pushes her off the line.')]] },"""

LAB = {
    'spring': 'Spring tide', 'neap': 'Neap tide', 'spring2': 'Sun and Moon in line', 'neap2': 'Sun and Moon at right angles', 'moon': 'Moon', 'sun': 'Sunlight',
    'parts': 'Parts of the rise in each hour, out of 12', 'low': 'Low water 1.2 m', 'high': 'High water 5.2 m',
    'h': 'Height of tide 3.2 m', 'datum': 'Chart datum', 'cd': 'Charted depth 9.1 m', 'dr': 'Draught 10.5 m', 'uk': 'Clearance 1.8 m',
    'stop': 'Stopped', 'go': 'At 10 knots', 'c1': '1.8 m', 'c2': '1.0 m', 'narrow': 'In a narrow channel: about twice the squat',
    'sum': '10.5 + 0.8 + 1.0 − 9.1 = 3.2 m of tide', 'need': '3.2 m needed', 'pass': 'She can pass', 'p1': 'Appraisal', 'p2': 'Planning', 'p3': 'Execution', 'p4': 'Monitoring'}
LABELS = ', '.join(f"td_{k}: t('{v}')" for k, v in LAB.items())

if __name__ == '__main__':
    install('tides', 'environment', svg(), CSS, ENTRY, LABELS, 6)
