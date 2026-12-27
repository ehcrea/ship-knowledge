"""'Ships that sail themselves': eight steps (what is new, who does the work, how a ship sees, one picture, the rules of the road, the people on
shore, who is responsible, what is hard) and five glossary words.

    python3 tools/drawings/lesson_smart.py      (rerun-safe; then study.py, home.py, tools/build.py)

Checked by tools/tests/smart.test.mjs. The sensor lab and the worked examples are in study_smart.py. What the lesson says about the code for
autonomous ships was read in IMO resolution MSC.595(111) itself (paragraphs in docs/PLAN_NEW_ENERGY.md, section 8). Look at it once a year.
"""
import json
import re

from lessonkit import P, N, SKY, SEA, CREAM, STEEL, ORANGE, YELLOW, RUST, arrow, labels, step_css, wrap_svg, install
from lesson_engine import rect, line
from lesson_dive import circ, path, SK
from lesson_fire import man, bottle
from lesson_energy import sea, hull, cloud, chip, OK, WARN, PALE

W, INK, SCR = '#FFFFFF', '#0F3A5A', '#9ADBEB'
BG = rect(0, 0, 1000, 440, PALE, 0)
HULL = 'M0,-34 C9,-24 10,-14 10,-4 L10,30 L-10,30 L-10,-4 C-10,-14 -9,-24 0,-34 Z'      # from above, as in the rules of the road


def top(x, y, h, c=CREAM, k=1.0):
    return f'<g transform="translate({x} {y}) rotate({h}) scale({k})">' + path(HULL, c, SK) + rect(-7, 14, 14, 11, STEEL, 1.6) + '</g>'


def ok(x, y, good=True, r=17):
    return circ(x, y, r, OK if good else '#B3261E', SK) + line(f'M{x - 8} {y} l6 7 l11 -13' if good else f'M{x - 7} {y - 7} l14 14 M{x + 7} {y - 7} l-14 14', W, 4, 'stroke-linecap="round"')


def boat(x, y, k=1.0, c='#C9963A'):
    """A small wooden boat from the side."""
    return f'<g transform="translate({x} {y}) scale({k})">' + path('M-40 -14 H42 L30 8 H-32 Z', c, SK) + '</g>'


def computer(x, y, k=1.0):
    return f'<g transform="translate({x} {y}) scale({k})">' + ''.join(line(f'M{a} -34 V34 M-34 {a} H34', N, 4) for a in (-14, 0, 14)) + rect(-24, -24, 48, 48, INK, 2.6, 6) + circ(0, 0, 8, SCR) + '</g>'


def bolt(x, y):
    return path(f'M{x + 6} {y - 22} l-20 24 h12 l-6 20 l22 -26 h-12 Z', YELLOW, SK)


def s1():
    g = BG + line('M334 30 V424 M668 30 V424', '#C9BFA8', 2, 'stroke-dasharray="6 7"')
    g += f'<rect y="280" width="333" height="40" fill="{SEA}"></rect>' + hull(170, 280, .72) + circ(166, 130, 48, CREAM, f'stroke="{N}" stroke-width="3"') + ''.join(line(f'M166 86 v10', N, 3, f'transform="rotate({a} 166 130)"') for a in range(0, 360, 45)) + '<g transform="translate(166 130)"><g class="au-sway">' + path('M0 -32 L9 0 H-9 Z', RUST, SK) + path('M0 32 L9 0 H-9 Z', W, SK) + '</g></g>'
    # an engine room at night: the engine runs, the chair is empty
    g += rect(352, 80, 298, 240, '#1C3648', 2.6, 8) + circ(604, 122, 20, '#F3E7B0') + circ(613, 116, 17, '#1C3648') + rect(372, 214, 150, 84, '#5E7F6A', 2.6, 5) + ''.join(rect(382 + i * 34, 186, 26, 28, STEEL, 2.4, 3) for i in range(4)) + ''.join(circ(395 + i * 34, 254, 6, YELLOW, SK + ' class="au-blink"') for i in range(4))
    g += line('M572 298 V262 M556 298 H588', N, 6) + line('M572 298 V262 M556 298 H588', STEEL, 3) + rect(552, 250, 42, 12, RUST, 2.2, 4) + rect(586, 206, 10, 48, RUST, 2.2, 4)
    # she plans her own way round a danger, seen from above
    g += rect(686, 80, 298, 240, SEA, 2.6, 8) + path('M800 176 q22 -34 54 -14 q30 10 14 40 q-24 30 -56 12 q-24 -14 -12 -38 Z', '#C9B27A', SK) + line('M742 268 C742 210 740 130 826 118 S930 128 946 112', '#1F6B3F', 6, 'class="au-flow" stroke-dasharray="14 10"') + top(742, 286, 0, ORANGE, .7) + path('M946 96 v28 M946 96 l20 7 l-20 8', RUST, SK)
    return g


def s2():
    g = BG
    for i, x in enumerate((420, 640, 860)): g += rect(x - 96, 74, 192, 346, W, 2.2, 10)
    for y in (204, 312): g += line(f'M20 {y} H956', '#C9BFA8', 2)
    # the parts of one voyage
    g += f'<rect x="24" y="180" width="180" height="16" fill="{SEA}"></rect>' + hull(114, 180, .3) + f'<rect x="24" y="288" width="180" height="16" fill="{SEA}"></rect>' + path('M150 288 q16 -30 54 -24 v24 Z', '#7FA36B', SK) + hull(88, 288, .3) + f'<rect x="24" y="398" width="180" height="16" fill="{SEA}"></rect>' + rect(158, 372, 46, 42, '#B9B2A2', 2) + hull(100, 398, .3)
    ic = lambda x, y, k, d: f'<g class="au-pop" style="--d:{d}s">' + circ(x, y, 42, '#E6F2EA', f'stroke="{OK}" stroke-width="4"') + (computer(x, y, .72) if k == 'c' else man(x, y + 32, .95, ORANGE if k == 'b' else '#5FA9C4')) + '</g>'
    return g + ic(860, 144, 'c', .8) + ic(640, 256, 's', 2.2) + ic(420, 366, 'b', 3.6)


def s3():
    g = BG + line('M500 16 V424 M16 220 H984', '#C9BFA8', 2, 'stroke-dasharray="6 7"')
    for ox, oy in ((0, 0), (500, 0), (0, 220), (500, 220)): g += f'<rect x="{ox + 14}" y="{oy + 140}" width="472" height="26" fill="{SEA}"></rect>'
    mast = lambda x, y: line(f'M{x} {y + 66} V{y + 6}', STEEL, 8)
    # radar: the steel ship answers, the wooden boat hardly does
    g += mast(52, 78) + '<g transform="translate(52 82)"><g class="au-turn">' + rect(-32, -7, 64, 13, CREAM, 2.4, 3) + '</g></g>' + ''.join(line(f'M{104 + i * 26} {74 - i * 4} q12 {24 + i * 4} 0 {48 + i * 8}', '#1F6FB2', 4, f'class="au-wave" style="--d:{i * .3:.1f}s"') for i in range(4)) + hull(292, 140, .44) + ok(292, 80) + boat(432, 140, .8) + ok(432, 100, False)
    # AIS: a radio message, only from ships that send it
    g += mast(552, 78) + circ(552, 80, 8, ORANGE, SK) + hull(752, 140, .44) + ''.join(line(f'M{690 - i * 30} {72} q-10 16 0 32', ORANGE, 4, f'class="au-wave" style="--d:{i * .3:.1f}s"') for i in range(4)) + ok(752, 80) + boat(932, 140, .8) + ok(932, 100, False)
    # camera: a good view by day, nothing in fog
    g += mast(52, 298) + rect(34, 290, 38, 26, INK, 2.4, 4) + rect(72, 295, 12, 16, STEEL, 2.2, 2) + path('M88 303 L250 262 V346 Z', '#F7E3A6', 'stroke="none" opacity=".75"') + boat(214, 360, .8) + ok(214, 302) + hull(400, 360, .4) + ''.join(cloud(354 + i * 42, 350 - (i % 2) * 24, .82, '#CBD3D7', 'au-fog') for i in range(3)) + ok(400, 288, False)
    # lidar: exact, but only close by
    g += mast(552, 298) + rect(536, 288, 32, 22, '#5E7F6A', 2.4, 4) + ''.join(line(f'M570 299 L668 {326 + i * 9}', '#2E7D4F', 2.4, 'class="au-flow" stroke-dasharray="7 6"') for i in range(4)) + rect(654, 340, 54, 24, RUST, 2.4, 2) + ok(682, 304) + hull(890, 360, .44) + ok(890, 288, False)
    return g


def s4():
    g = BG + line('M500 24 V424', '#C9BFA8', 2, 'stroke-dasharray="6 7"') + rect(24, 76, 452, 270, INK, 2.6, 12) + rect(524, 76, 452, 270, INK, 2.6, 12)
    el = lambda x, y, rx, ry, a, c, d: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({a} {x} {y})" fill="{c}" fill-opacity=".28" stroke="{c}" stroke-width="3.4" class="au-pop" style="--d:{d}s"></ellipse>'
    for ox in (0, 500):
        g += top(ox + 90, 300, 40, ORANGE, .8) + line(f'M{ox + 110} 276 L{ox + 270} 172', '#5B7380', 2, 'stroke-dasharray="5 7"')
    g += el(300, 176, 26, 84, -33, SCR, .5) + el(306, 180, 92, 22, -33, YELLOW, 1.3) + el(292, 182, 40, 40, 0, '#F3A06B', 2.1) + f'<g class="au-pop" style="--d:3s">' + top(300, 178, -60, W, .62) + '</g>'
    g += el(800, 176, 26, 84, -33, SCR, .5) + el(806, 180, 60, 60, 0, '#F3A06B', 1.3).replace('stroke-width="3.4"', 'stroke-width="3.4" stroke-dasharray="8 8"').replace('fill-opacity=".28"', 'fill-opacity="0"')
    return g + '<g class="au-pop" style="--d:2.4s">' + circ(800, 178, 26, YELLOW, SK) + '<text x="800" y="188" text-anchor="middle">?</text></g>'


def s5():
    g = rect(0, 0, 1000, 440, SEA, 0) + top(250, 340, 0, ORANGE, 1.5) + top(560, 120, 270, CREAM, 1.5) + line('M250 282 V120 H500', N, 3, 'stroke-dasharray="9 8"') + line('M250 282 C254 214 330 190 440 176 S640 160 700 70', '#1F6B3F', 6, 'class="au-flow" stroke-dasharray="14 10"')
    # where should she begin to turn? three places along her way
    g += ''.join(circ(250, y, 11, YELLOW, SK + f' class="au-blink" style="--d:{i * .4:.1f}s"') for i, y in enumerate((262, 214, 166)))
    return g + rect(664, 196, 312, 92, W, 2.6, 14) + rect(664, 308, 312, 92, W, 2.6, 14) + path('M664 226 l-24 14 l24 10 Z M664 340 l-24 14 l24 10 Z', W, SK) + f'<rect x="665" y="224" width="6" height="28" fill="{W}"></rect><rect x="665" y="338" width="6" height="28" fill="{W}"></rect>'


def s6():
    g = sea(330) + rect(560, 210, 440, 230, '#B9B2A2', 2.4) + rect(590, 96, 390, 272, CREAM, 3, 6) + path('M574 100 L785 40 L996 100 Z', RUST, SK)
    for i in range(3):
        g += rect(612 + i * 120, 128, 106, 76, INK, 2.4, 5) + f'<g{" class=au-blink" if i == 0 else ""}>' + hull(665 + i * 120, 180, .27, '#C9604A' if i == 0 else '#7FB0C8', False) + '</g>'
    g += man(760, 338, 1.3, '#5FA9C4') + rect(650, 300, 220, 14, STEEL, 2.4, 3) + line('M668 314 V366 M852 314 V366', STEEL, 8) + rect(676, 270, 52, 30, INK, 2.2, 3)
    g += hull(196, 330, .92, house=False) + line('M196 302 V232', STEEL, 7) + circ(196, 230, 8, ORANGE, SK) + rect(286, 282, 30, 20, STEEL, 2.2, 3)
    g += '<g transform="translate(420 70)">' + rect(-22, -16, 44, 32, CREAM, 2.4, 4) + rect(-78, -12, 50, 24, INK, 2.2) + rect(28, -12, 50, 24, INK, 2.2) + '</g>'
    g += line('M210 216 L388 92', ORANGE, 4, 'class="au-flow" stroke-dasharray="12 9"') + line('M456 92 L586 150', ORANGE, 4, 'class="au-flow" stroke-dasharray="12 9"')
    g += '<g class="au-pop" style="--d:3s">' + ok(299, 154, False, 20) + '</g><g class="au-pop" style="--d:4s">' + line('M318 340 L384 416', N, 4, 'stroke-dasharray="7 5"') + path('M384 396 v24 m-13 -8 q13 18 26 0 M377 402 h14', 'none', f'stroke="{N}" stroke-width="4.5"') + '</g>'
    return g


def s7():
    g = sea(330) + line('M500 24 V424', '#0B2233', 2, 'stroke-dasharray="6 7"')
    cap = lambda x, y, k: man(x, y, k, INK) + f'<g transform="translate({x} {y}) scale({k})">' + rect(-8, -69, 16, 8, W, 1.4, 2) + line('M-9 -60 H12', N, 3) + '</g>'
    g += hull(250, 330, 1.35) + f'<g transform="translate(250 330)">' + rect(-190, -106, 74, 66, '#CFE3EC', 2.4) + '</g>' + cap(94, 288, .95) + man(250, 290, .8, ORANGE) + man(320, 290, .8, ORANGE)
    g += hull(660, 330, .8, house=False) + line('M660 306 V250', STEEL, 6) + circ(660, 248, 7, ORANGE, SK) + rect(820, 250, 180, 190, '#B9B2A2', 2.4) + rect(836, 158, 148, 152, CREAM, 2.8, 5) + path('M824 162 L910 116 L996 162 Z', RUST, SK) + cap(912, 306, 1.5) + line('M674 244 Q750 170 834 204', ORANGE, 4, 'class="au-flow" stroke-dasharray="12 9"')
    return g


def s8():
    g = BG + line('M500 16 V424 M16 220 H984', '#C9BFA8', 2, 'stroke-dasharray="6 7"')
    fl = lambda x, y, k: f'<g transform="translate({x} {y}) scale({k})"><g class="au-flame">' + path('M0 0 Q-34 -20 -16 -52 Q-10 -36 -4 -44 Q-10 -70 12 -88 Q10 -62 24 -48 Q38 -20 0 0 Z', ORANGE, SK) + path('M2 0 Q-14 -14 0 -36 Q18 -16 2 0 Z', YELLOW, 'stroke="none"') + '</g></g>'
    g += rect(60, 60, 200, 110, STEEL, 2.6, 4) + rect(78, 76, 164, 78, '#2B3F4C', 2.2, 3) + fl(160, 156, .95) + bottle(330, 84, 86)
    # a rope round the propeller
    g += path('M520 60 H700 V120 Q640 130 610 166 H520 Z', '#2E5470', SK) + line('M660 128 H730', STEEL, 12) + '<g transform="translate(744 128)">' + path('M0 0 Q-12 -38 0 -52 Q14 -34 0 0 Q12 38 0 52 Q-14 34 0 0', '#C9963A', SK) + circ(0, 0, 9, '#C9963A', SK) + '</g>' + line('M714 104 q30 -20 48 6 q8 34 -30 40 q-34 -10 -10 -34 q30 -14 60 30 q40 40 110 10', '#0B2233', 8) + line('M714 104 q30 -20 48 6 q8 34 -30 40 q-34 -10 -10 -34 q30 -14 60 30 q40 40 110 10', '#E2B13C', 4.5)
    # a person in the water, far below an empty deck
    g += f'<rect x="16" y="350" width="468" height="70" fill="{SEA}"></rect>' + path('M180 270 H470 V390 H214 Q188 376 180 270 Z', '#2E5470', SK) + circ(90, 346, 12, '#E8B58A', SK) + path('M66 372 q24 -30 48 0 Z', ORANGE, SK) + line('M76 352 l-20 -20 M104 352 l20 -20', N, 5) + line('M16 372 ' + 'q12 -6 24 0 t24 0 ' * 3, '#8FB2C4', 3)
    # somebody breaks in
    g += rect(596, 300, 150, 98, INK, 2.8, 6) + path('M626 398 h90 l14 18 h-118 Z', STEEL, SK) + '<g transform="translate(671 350)">' + rect(-20, -8, 40, 32, YELLOW, 2.4, 4) + line('M-12 -8 V-20 a12 12 0 0 1 24 0', YELLOW, 6) + '</g>' + arrow(850, 350, 762, 350, 'au-blink', '#B3261E', 8, 22) + circ(884, 350, 26, '#B3261E', SK) + line('M874 340 l20 20 M894 340 l-20 20', W, 5)
    return g


def svg():
    o = [f'<g class="au-sc au-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8), 1)]
    small = lambda k, x: f'<rect x="{x - 112}" y="378" width="224" height="40" rx="20" fill="{OK if k == "use" else WARN}" stroke="{N}" stroke-width="2"></rect>'
    o += [f'<g class="o1" style="--d:{d}s">{small(k, x)}</g>' for k, x, d in (('use', 166, .6), ('use', 500, 1.4), ('new', 835, 2.2))]
    o.append(labels('au', [
        (166, 54, 'middle', 1, .3, 'steer'), (500, 54, 'middle', 1, 1.1, 'night'), (835, 54, 'middle', 1, 1.9, 'plan'), (166, 405, 'middle', 1, .6, 'u1'), (500, 405, 'middle', 1, 1.4, 'u2'), (835, 405, 'middle', 1, 2.2, 'u3'),
        (420, 56, 'middle', 2, .2, 'aboard'), (640, 56, 'middle', 2, .2, 'ashore'), (860, 56, 'middle', 2, .2, 'self'), (24, 128, 'start', 2, .6, 'open'), (24, 240, 'start', 2, 2, 'coast'), (24, 348, 'start', 2, 3.4, 'port'),
        (24, 46, 'start', 3, .3, 'radar'), (524, 46, 'start', 3, 1, 'ais'), (24, 256, 'start', 3, 1.7, 'cam'), (524, 256, 'start', 3, 2.4, 'lidar'), (24, 204, 'start', 3, .6, 'radar2'), (524, 204, 'start', 3, 1.3, 'ais2'), (24, 420, 'start', 3, 2, 'cam2'), (524, 420, 'start', 3, 2.7, 'lidar2'),
        (250, 52, 'middle', 4, .2, 'agree'), (750, 52, 'middle', 4, .2, 'differ'), (250, 390, 'middle', 4, 3, 'sure'), (750, 390, 'middle', 4, 2.6, 'slow'),
        (820, 236, 'middle', 5, 1, 'ample'), (820, 272, 'middle', 5, 1.6, 'ample2'), (820, 348, 'middle', 5, 2.4, 'seaman'), (820, 384, 'middle', 5, 3, 'seaman2'), (230, 220, 'end', 5, .8, 'turn'),
        (785, 242, 'middle', 6, .4, 'roc'), (24, 200, 'start', 6, 3, 'lost'), (404, 414, 'start', 6, 4, 'safe'),
        (250, 56, 'middle', 7, .3, 'crew'), (250, 416, 'middle', 7, 1, 'crew2'), (750, 56, 'middle', 7, 1.8, 'empty'), (664, 416, 'middle', 7, 2.4, 'empty2'),
        (24, 46, 'start', 8, .3, 'fire'), (984, 46, 'end', 8, 1, 'rope'), (24, 256, 'start', 8, 1.7, 'mob'), (984, 256, 'end', 8, 2.4, 'cyber')],
        {k: 'au-chip' for k in ('u1', 'u2', 'u3')}))
    return wrap_svg(''.join(o))


S = '.an.an-smart'
on = lambda cls, *st: ','.join(f'{S}.c{i} .{cls}' for i in st)
CSS = ''.join([
    step_css(S, 8), f'{S} .au-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .au-s{i}' for i in range(1, 9)) + '{opacity:1;transition:opacity .8s .2s}', f'{S} .au-chip{{fill:#fff;stroke:none}}',
    on('au-pop', 2, 4, 6) + '{animation:an-fade .7s var(--d) ease-out both}',
    on('au-flow', 1, 3, 5, 6, 7) + '{animation:au-flow 2s linear infinite}@keyframes au-flow{to{stroke-dashoffset:-168}}',
    on('au-blink', 1, 5, 6, 8) + '{animation:au-blink 1.4s var(--d,0s) ease-in-out infinite alternate}@keyframes au-blink{from{opacity:1}to{opacity:.25}}',
    on('au-sway', 1) + '{transform-origin:0 0;animation:au-sway 3s ease-in-out infinite alternate}@keyframes au-sway{from{transform:rotate(-14deg)}to{transform:rotate(14deg)}}',
    on('au-turn', 3) + '{transform-origin:0 0;animation:au-turn 2.4s ease-in-out infinite alternate}@keyframes au-turn{from{transform:scaleX(1)}to{transform:scaleX(.2)}}',
    on('au-wave', 3) + '{animation:au-blink 1.2s var(--d) ease-in-out infinite alternate}',
    on('au-fog', 3) + '{animation:au-fog 5s ease-in-out infinite alternate}@keyframes au-fog{from{transform:none}to{transform:translateX(14px)}}',
    on('au-flame', 8) + '{transform-origin:0 0;animation:au-flame .7s ease-in-out infinite alternate}@keyframes au-flame{from{transform:none}to{transform:scale(1.06,.9)}}',
])

ENTRY = """{ id: 'smart', cls: 'an-smart', ms: 13000, words: ['mass', 'remote-operations', 'lidar', 'sensor-fusion', 'fallback', 'autopilot', 'ums', 'ais', 'radar-arpa'], title: t('Ships that sail themselves'), steps: [
      [t('Nothing new, and yet'), t('Machines have helped on board for a long time. Autopilots have held ships on course since the 1920s, and on many ships the engine room is empty at night. What is new: a ship that watches the sea, plans her way and avoids others by herself. Small survey vessels without a crew already work at sea, watched from shore. Big cargo ships are only at the start. In 2026 none of them traded between countries that way.')],
      [t('Who does the work?'), t('There are three answers: people on board, people on shore, or the ship herself. It need not be the same all the time. The ship may keep her own course on the open sea, let somebody on shore steer near the coast, and have a crew on board in port. It can also differ for each job: she keeps the lookout, while a person looks after the engine. So the question is not whether a ship is autonomous, but which job, and when.')],
      [t('How a ship sees'), t('Every sensor misses something. Radar works in the dark and in fog, but a small wooden boat hardly shows. AIS is a radio message with a ship\\'s name, place and course. Boats that do not send it stay hidden, and it can be wrong. A camera sees what people see, so not much in fog or in a low sun. Lidar measures with laser light: very exact, but only close by, and fog weakens it. Microphones listen for sound signals.')],
      [t('Making one picture'), t('The computer lays all sightings on top of each other. Radar knows the distance well, a camera the direction. Together they fix one place better than either could alone. If one breaks down, the others go on. It gets hard when they disagree: radar shows something, the camera sees nothing. Is it a boat or a wave? A careful ship believes the danger until she knows better. She slows down and asks a person.')],
      [t('Rules written for people'), t('A ship without a crew must follow the same collision rules as every other ship. But those rules were written for people. They ask for action “in ample time” and for “good seamanship”. How many minutes is that? A program needs a number. And other ships must be able to read what she does, so she should turn early and clearly. You can practise the rules in the lesson on the rules of the road.')],
      [t('The people on shore'), t('In a remote operations centre, people with a seafarer\\'s training watch the ships on screens, sometimes several each. They do not feel the ship roll and see only what the sensors send. Someone who has watched quietly for hours must suddenly understand everything. And the link can be slow or break. So each ship has a safe state, planned beforehand: she slows down, holds her place or drops the anchor, and raises the alarm.')],
      [t('Who is responsible?'), t('Always a person. In 2026 the countries of the world agreed on a first safety code for such cargo ships. It is voluntary for now. It says that every ship has one human master at any moment, who can step in and take over. If there are people on board, the master is on board too. If there is nobody, the master may be on shore. A computer can steer, but it cannot be blamed or go to court.')],
      [t('What is hard'), t('A crew does far more than steer. Who puts out a fire, cuts a rope from the propeller or pulls a person out of the water? The duty to help people in danger stays, so these ships need a plan for it. A ship steered through a network must also be guarded against attackers. And the jobs? Some work moves from sea to shore, and new work is added. Nobody can say yet how many jobs will go or come. Checked in December 2026.')]] },"""

LAB = {
    'steer': 'Steers a course', 'night': 'Engine room at night', 'plan': 'Plans her own way', 'u1': 'In use', 'u2': 'In use', 'u3': 'First ships',
    'aboard': 'The crew', 'ashore': 'On shore', 'self': 'The ship herself', 'open': 'Open sea', 'coast': 'Near the coast', 'port': 'Entering port',
    'radar': 'Radar', 'ais': 'AIS', 'cam': 'Camera', 'lidar': 'Lidar', 'radar2': 'Hardly sees a wooden boat', 'ais2': 'Only ships that send', 'cam2': 'Not much in fog', 'lidar2': 'Only close by',
    'agree': 'They agree', 'differ': 'They disagree', 'sure': 'One ship, one place', 'slow': 'Slow down, ask a person',
    'ample': '“In ample time”', 'ample2': 'How many minutes?', 'seaman': '“Good seamanship”', 'seaman2': 'Which number?', 'turn': 'Turn here?',
    'roc': 'Remote operations centre', 'lost': 'Link lost', 'safe': 'Safe state',
    'crew': 'Crew on board', 'crew2': 'Master on board', 'empty': 'Nobody on board', 'empty2': 'Master may be on shore',
    'fire': 'Fire', 'rope': 'Rope in the propeller', 'mob': 'Person in the water', 'cyber': 'Cyber attack'}
LABELS = ', '.join("au_%s: t('%s')" % (k, v.replace("'", "\\'")) for k, v in LAB.items())

TERMS = [
    ('mass', 'Autonomous ship (MASS)', 'A ship that can do some or all of her work without people, to a greater or lesser degree. MASS stands for maritime autonomous surface ship.', ['autonomous ship', 'autonomous ships']),
    ('remote-operations', 'Remote operations centre', 'A place away from the ship, usually on shore, from which some or all of her work can be watched or done.', ['remote operations centre']),
    ('lidar', 'Lidar', 'A device that measures distance with short flashes of laser light. Very exact, but only over a short range.', ['lidar']),
    ('sensor-fusion', 'Sensor fusion', 'Putting what several sensors see together into one picture, so that each makes up for what another misses.', ['sensor fusion']),
    ('fallback', 'Safe state (fallback state)', 'What an autonomous ship does, by a plan made beforehand, when she can no longer work within her limits. For example, she slows down, holds her place or anchors.', ['fallback state']),
]


def glossary():
    """Words on autonomous ships, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:smart\*/.*?/\*end G:smart\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "Bridge and navigation", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:smart*/\n' + rows + '\n  /*end G:smart*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('smart', 'energy', svg(), CSS, ENTRY, LABELS, 8)
