"""'The ocean below': seven steps (light, warm and cold, salt, sound, the seabed, life without the sun, how we know) and eight glossary words.

    python3 tools/drawings/lesson_ocean.py      (rerun-safe; then study.py, home.py, tools/build.py)

Checked by tools/tests/ocean.test.mjs. The dive past eight animals and the worked examples are in study_ocean.py.
"""
import json
import math
import re

from lessonkit import P, N, CREAM, STEEL, ORANGE, YELLOW, RUST, arrow, labels, step_css, wrap_svg, install
from lesson_engine import rect, line
from lesson_dive import circ, path, SK, bub
from submersible import fish, coral

ZONES = (200, 1000, 4000)    # lower edges of the sunlit, twilight and midnight zones (m)
FADE = (('red', '#D2342B', 0.35), ('orange', '#E8822A', 0.245), ('yellow', '#F0C93A', 0.109), ('green', '#3E9E5A', 0.0519), ('blue', '#2E78C8', 0.0175))   # per metre, Smith and Baker 1981
TEMP = ((0, 25), (50, 25), (200, 17), (500, 9), (1000, 5), (2000, 3), (4000, 2))   # example of a warm sea: depth (m), °C; the same as in study_ocean.py
W, INK = '#FFFFFF', '#1E262B'


def temp(z):
    for (a, x), (b, y) in zip(TEMP, TEMP[1:]):
        if z <= b: return x + (y - x) * (z - a) / (b - a)
    return TEMP[-1][1]


def sound(z):
    """Mackenzie (1981), 35 g/kg"""
    T = temp(z); return 1448.96 + 4.591 * T - .05304 * T * T + 2.374e-4 * T ** 3 + .0163 * z + 1.675e-7 * z * z - 7.139e-13 * T * z ** 3


def waves(y, w=1000):
    return path(f'M0 {y} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(w // 48 + 1)), 'none', 'stroke="#D6EDF3" stroke-width="3"')


def ship(x, y, k=1):
    return f'<g transform="translate({x} {y}) scale({k})">' + path('M-92 -22 H84 L70 12 H-80 Q-92 10 -92 -22 Z', '#2E5470', SK) + path('M-88 2 H75 L70 12 H-80 Q-86 11 -88 2 Z', RUST) + rect(-22, -56, 58, 34, CREAM, 2) + rect(-14, -49, 42, 9, '#24506A', 1.4, 2) + line('M8 -56 V-84 M-2 -74 h20', N, 3) + line('M-84 -22 V-60 H-104 V-46', ORANGE, 6) + '</g>'


def s1():
    g = ''.join(f'<rect y="{a}" width="1000" height="{b - a}" fill="{c}"></rect>' for a, b, c in ((40, 170, 'url(#oc-l)'), (170, 300, 'url(#oc-t)'), (300, 440, '#04101C')))
    g += '<rect width="1000" height="42" fill="#EEF3F5"></rect>' + waves(41) + circ(70, 18, 12, '#F6C945') + ''.join(path(f'M{x} 44 h{w} l24 {h} h-{w + 22} Z', 'url(#oc-ray)') for x, w, h in ((60, 30, 170), (170, 44, 200), (320, 34, 150)))
    g += line('M0 170 H470 M0 300 H470', '#D6EDF3', 2, 'stroke-dasharray="8 7"') + ''.join(circ(30 + (i * 67) % 420, 58 + (i * 29) % 52, 2.6, '#8FD08A') for i in range(17)) + fish(330, 96, 2, '#E9B94A') + fish(382, 112, 1.7, '#E9B94A')
    g += circ(330, 372, 4, '#7FE3F0') + circ(352, 390, 3, '#7FE3F0') + circ(300, 398, 3, '#7FE3F0')
    # how deep each colour goes: 1% left; its own scale, 300 m over 330 units
    g += rect(500, 54, 486, 372, '#0B2233', 0, 12, 'fill-opacity=".78"') + ''.join(line(f'M590 {74 + z * 1.1:g} H972', '#5B7380', 1.4) for z in (0, 100, 200, 300))
    for i, (_, c, k) in enumerate(FADE):
        d = math.log(100) / k * 1.1; g += f'<g class="oc-bar" style="--d:{.3 + i * .35:g}s"><rect x="{606 + i * 74}" y="74" width="46" height="{d:.1f}" rx="4" fill="{c}"></rect></g>'
    return g


def s2():
    y = lambda z: 60 + 340 * z / 2000
    pts = [(560 + 14 * temp(z), y(z)) for z in (0, 50, 100, 150, 200, 300, 400, 500, 700, 1000, 1500, 2000)]
    g = '<rect width="1000" height="440" fill="#EEF3F5"></rect><rect y="58" width="1000" height="382" fill="url(#oc-w)"></rect>' + waves(59) + circ(120, 28, 17, '#F6C945') + line('M120 4 v-3 M92 28 h-8 M148 28 h8 M100 8 l-6 -5 M140 8 l6 -5', '#F6C945', 4)
    g += line('M0 92 H500 M0 230 H500', W, 2.4, 'stroke-dasharray="9 7"') + ''.join(path(f'M{x} 76 q12 -12 24 0 q-12 12 -24 0', 'none', 'class="oc-stir" stroke="#FFFFFF" stroke-width="3"') for x in (330, 390, 450))
    g += rect(540, 60, 424, 366, '#0B2233', 0, 10, 'fill-opacity=".72"') + ''.join(line(f'M{560 + 14 * t} 60 V400', '#5B7380', 1.4) for t in (0, 10, 20))
    return g + line('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), '#FFB35C', 6, 'class="oc-draw" pathLength="1" stroke-linejoin="round"')


def s3():
    g = rect(0, 0, 330, 440, '#F3F0E8', 0) + rect(66, 96, 150, 190, '#EAF3F6', 0, 12) + '<rect x="70" y="130" width="142" height="152" rx="9" fill="#8CC6DA"></rect>' + rect(66, 96, 150, 190, 'none', 4, 12) + line('M86 150 V250', W, 5, 'stroke-opacity=".6"')
    g += path('M226 286 Q232 262 252 256 Q274 260 282 286 Z', W, SK) + ''.join(circ(236 + i * 9, 279 - (i % 3) * 6, 1.5, STEEL) for i in range(5)) + line('M40 288 H300', N, 4)
    # the deep circulation, cut open from pole to tropics
    g += '<rect x="330" width="670" height="440" fill="#EEF3F5"></rect><rect x="330" y="84" width="670" height="356" fill="url(#oc-w2)"></rect>' + path('M330 440 V396 Q440 404 520 380 Q640 412 780 392 Q900 402 1000 372 V440 Z', '#6B6255', SK)
    g += path('M330 66 H470 L486 82 L468 100 H330 Z', W, SK) + line('M352 82 h40 M410 76 h36', '#B9CBD4', 3)
    d = 'M940 116 H560 Q520 118 506 150 L480 300 Q478 350 540 352 H900 Q956 348 956 290 V160 Q956 120 940 116 Z'
    g += line(d, '#0B2233', 13, 'stroke-opacity=".35"') + line(d, '#CFF1FA', 6, 'class="oc-flow" stroke-dasharray="22 14" stroke-linejoin="round"') + arrow(498, 196, 486, 268, '', W, 7, 20) + arrow(690, 352, 762, 352, '', W, 7, 20) + arrow(956, 250, 956, 190, '', W, 7, 20) + arrow(770, 116, 700, 116, '', '#FFD0A6', 7, 20)
    return g + ''.join(circ(420 + i * 13, 116 + (i % 3) * 13, 3, W, 'class="oc-salt"') for i in range(6))


def s4():
    y = lambda z: 40 + z * .19
    g = '<rect width="1000" height="440" fill="url(#oc-t2)"></rect>' + f'<rect x="330" y="{y(700):g}" width="670" height="{y(1400) - y(700):g}" fill="#5FD0EA" fill-opacity=".14"></rect>' + rect(20, 40, 280, 380, '#0B2233', 0, 10, 'fill-opacity=".75"')
    X = lambda c: 50 + (c - 1480) * 3.8
    g += line(f'M20 {y(1000):g} H300', '#5FD0EA', 2, 'stroke-dasharray="7 7"') + line('M' + ' L'.join(f'{X(sound(z)):.1f} {y(z):.1f}' for z in list(range(0, 1000, 100)) + [1000, 1250, 1500, 2000]), '#FFB35C', 6, 'stroke-linejoin="round" class="oc-draw" pathLength="1"')
    mid = y(1000)
    for a, c in ((46, '#CFF1FA'), (74, '#9ADBEB'), (-60, '#CFF1FA')):
        g += path(f'M380 {mid:g} ' + ' '.join(f'q70 {-2 * a if i % 2 == 0 else 2 * a} 140 0' for i in range(4)), 'none', f'class="oc-flow" stroke="{c}" stroke-width="3" stroke-dasharray="14 9"')
    g += circ(380, mid, 15, YELLOW, SK) + ''.join(circ(380, mid, r, 'none', 'class="oc-ping" stroke="#E2B13C" stroke-width="2.4"') for r in (26, 38)) + rect(940, mid - 22, 15, 44, '#A9B4BA', 2.4, 6) + line(f'M947 {mid - 22:g} V20', '#A9B4BA', 2)
    return g


def s5():
    g = '<rect width="1000" height="440" fill="#EEF3F5"></rect><rect y="56" width="1000" height="384" fill="url(#oc-deep)"></rect>' + waves(57)
    g += path('M0 34 Q40 22 74 44 L92 58 Q150 78 214 84 Q236 150 262 214 Q284 252 340 256 H396 Q420 250 438 176 Q446 158 456 176 Q474 250 500 256 H560 Q610 250 640 190 L652 200 L664 188 Q696 250 744 256 H806 Q822 270 834 402 Q842 414 850 398 Q866 240 900 150 L926 48 Q950 30 1000 36 V440 H0 Z', '#8B7B63', f'stroke="{N}" stroke-width="3" stroke-linejoin="round"')
    g += path('M0 34 Q40 22 74 44 L92 58 H0 Z M926 48 Q950 30 1000 36 V60 H923 Z', '#7FA36B', SK) + path('M632 440 Q640 300 652 214 Q664 300 676 440 Z', '#D9601E', 'fill-opacity=".85"') + arrow(612, 330, 566, 330, 'oc-pulse', W, 5, 13) + arrow(694, 330, 740, 330, 'oc-pulse', W, 5, 13) + arrow(772, 330, 822, 396, 'oc-pulse', W, 5, 13)
    return g + ship(330, 52, .55)


def worm(x, y, h, lean=0):
    return line(f'M{x} {y} q{lean} {-h / 2:g} {lean} {-h}', N, 13) + line(f'M{x} {y} q{lean} {-h / 2:g} {lean} {-h}', '#F1EDE2', 9) + path(f'M{x + lean - 7} {y - h} q-7 -20 7 -28 q14 8 7 28 Z', '#D2342B', SK)


def s6():
    g = '<rect width="1000" height="440" fill="#04101C"></rect>' + path('M0 440 V372 Q120 350 240 366 Q360 336 520 362 Q700 344 1000 376 V440 Z', '#3C3F42', SK)
    for x, y, k in ((430, 356, 1), (552, 362, .72)):
        g += f'<g transform="translate({x} {y}) scale({k})">' + ''.join(circ(dx, dy, r, '#59636A', f'class="oc-smoke" style="--d:{i * .5:g}s" fill-opacity=".75"') for i, (dx, dy, r) in enumerate(((0, -196, 18), (14, -232, 26), (-8, -270, 34)))) + path('M-46 6 Q-30 -40 -28 -96 L-34 -120 L-20 -176 H18 L28 -128 L24 -84 Q34 -30 50 6 Z', '#6E5F52', f'stroke="{N}" stroke-width="3"') + line('M-24 -60 q14 -8 30 2 M-16 -120 q14 6 26 -4 M-30 -14 q24 -8 44 4', '#9C8A75', 4) + '</g>'
    g += ''.join(worm(x, 372 + (i % 2) * 8, h, l) for i, (x, h, l) in enumerate(((250, 92, -14), (274, 120, -8), (298, 80, 4), (322, 112, 8), (346, 70, 14), (228, 62, -18))))
    g += line('M640 420 V392 Q640 380 652 380', '#4FA3D8', 6) + ''.join(arrow(*q, 'oc-pulse', '#7FC4EA', 6, 15) for q in ((690, 356, 660, 398), (170, 350, 200, 396))) + ''.join(path(f'M{x} 384 q10 -14 22 0 q-10 9 -22 0 Z', '#D9C7A0', SK) for x in (372, 484, 504, 604))
    g += circ(842, 204, 92, '#0F2C40', 'stroke="#CFF1FA" stroke-width="4"') + line('M640 330 L768 246', '#CFF1FA', 2.4, 'stroke-dasharray="7 6"') + ''.join(f'<g transform="translate({x} {y}) rotate({a})">' + rect(-17, -8, 34, 16, '#8FD08A', 2, 8) + line('M-9 0 H7', '#2F7A5B', 3) + '</g>' for x, y, a in ((800, 166, 20), (858, 150, -30), (890, 206, 60), (826, 224, -12), (868, 256, 15), (790, 210, 80)))
    return g


def s7():
    g = '<rect width="1000" height="440" fill="#EEF3F5"></rect><rect y="92" width="1000" height="348" fill="url(#oc-deep)"></rect>' + waves(93) + path('M0 440 V400 Q90 372 180 392 Q260 352 340 386 Q520 410 690 384 Q840 366 1000 396 V440 Z', '#8B7B63', SK)
    g += path('M186 96 L60 392 Q120 376 180 392 Q250 354 312 376 Z', '#5FD0EA', 'class="oc-pulse" fill-opacity=".34"') + ship(190, 86, .95)
    # one float: down, drift, deeper, up
    g += line('M430 112 V252 H560 V340 Q580 352 600 330 V112', '#CFF1FA', 4, 'stroke-dasharray="10 8" class="oc-flow"') + '<g class="oc-float">' + rect(-9, -30, 18, 60, YELLOW, 2.4, 8) + line('M0 -30 V-52', N, 3) + '</g>'
    g += line('M740 88 V226', N, 2.4) + rect(712, 226, 56, 62, 'none', 3, 4) + ''.join(rect(718 + i * 12, 232, 9, 50, '#A9B4BA', 1.5, 3) for i in range(4))
    g += ship(812, 86, .8).replace('scale(0.8)', 'scale(.8)') + line('M880 96 Q960 200 900 322', YELLOW, 3.4) + rect(862, 322, 74, 20, YELLOW, 2.4, 5) + rect(868, 342, 62, 20, '#33424D', 2.4, 3) + circ(866, 352, 6, '#FFF3C4', SK) + line('M866 362 L846 372', STEEL, 5) + path('M862 350 L770 330 V396 Z', '#FFF3C4', 'fill-opacity=".25"') + coral(800, 390, .9, '#E07B5A', 0)
    return g


def lg(i, *st):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{a}" stop-color="{c}"{o}></stop>' for a, c, o in [(*q, '')[:3] for q in st]) + '</linearGradient>'


def svg():
    o = ['<defs>' + lg('oc-l', (0, '#6FC0D4'), (1, '#1F6E99')) + lg('oc-t', (0, '#1A5A82'), (1, '#071E33')) + lg('oc-t2', (0, '#2F86A8'), (.5, '#0F3A5A'), (1, '#071E33')) + lg('oc-w', (0, '#E58B4E'), (.09, '#C9875E'), (.45, '#2F7FB0'), (1, '#0B2A48'))
         + lg('oc-w2', (0, '#5FA9C4'), (.4, '#1F6189'), (1, '#0B2A48')) + lg('oc-deep', (0, '#5FB0C8'), (.45, '#1C5B80'), (1, '#071E33')) + lg('oc-ray', (0, W, ' stop-opacity=".3"'), (1, W, ' stop-opacity="0"')) + '</defs>']
    o += [f'<g class="oc-sc oc-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7), 1)]
    y4 = lambda z: 40 + z * .19
    o.append(labels('oc', [
        (20, 156, 'start', 1, .3, 'z1'), (20, 286, 'start', 1, 1, 'z2'), (20, 422, 'start', 1, 1.7, 'z3'), (458, 156, 'end', 1, .3, 'm200'), (458, 286, 'end', 1, 1, 'm1000'), *[(582, 81 + z * 1.1, 'end', 1, 1.2, f'd{z}') for z in (0, 100, 200, 300)], (970, 392, 'end', 1, 2.4, 'one'),
        (20, 84, 'start', 2, .3, 'mix'), (20, 170, 'start', 2, 1.1, 'th'), (20, 206, 'start', 2, 1.1, 'th2'), (20, 340, 'start', 2, 2, 'cold'), (20, 376, 'start', 2, 2, 'cold2'), *[(560 + 14 * t, 424, 'middle', 2, .6, f't{t}') for t in (0, 10, 20)], (948, 250, 'end', 2, 1.4, 'k1'), (948, 392, 'end', 2, 1.4, 'k2'),
        (141, 76, 'middle', 3, .3, 'kg'), (166, 334, 'middle', 3, 1, 'salt'), (166, 370, 'middle', 3, 1, 'salt2'), (346, 40, 'start', 3, 1.4, 'ice'), (540, 210, 'start', 3, 2.2, 'sink'), (540, 246, 'start', 3, 2.2, 'sink2'), (720, 316, 'middle', 3, 3, 'round'),
        (36, 28, 'start', 4, .3, 'sp'), (984, 80, 'end', 4, 1, 'fast1'), (984, 412, 'end', 4, 1.6, 'fast2'), (420, y4(1000) - 92, 'start', 4, 2.2, 'slow'), (290, y4(1000) - 10, 'end', 4, 1.2, 'kmin'),
        (150, 122, 'middle', 5, .3, 'shelf'), (222, 200, 'end', 5, .9, 'slope'), (300, 300, 'middle', 5, 1.5, 'plain'), (448, 142, 'middle', 5, 2.1, 'mount'), (652, 156, 'middle', 5, 2.7, 'ridge'), (826, 230, 'middle', 5, 3.3, 'trench'),
        (372, 60, 'end', 6, .4, 'hot'), (24, 218, 'start', 6, 1.4, 'worm'), (984, 52, 'end', 6, 2.2, 'bac'), (984, 88, 'end', 6, 2.2, 'bac2'), (700, 420, 'start', 6, 3, 'in'),
        (24, 426, 'start', 7, .4, 'fan'), (515, 200, 'middle', 7, 1.2, 'flo'), (516, 236, 'middle', 7, 1.2, 'flo2'), (740, 320, 'middle', 7, 2, 'bot'), (976, 426, 'end', 7, 2.8, 'rov')]))
    return wrap_svg(''.join(o))


S = '.an.an-ocean'
CSS = ''.join([
    step_css(S, 7), f'{S} .oc-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .oc-s{i}' for i in range(1, 8)) + '{opacity:1;transition:opacity .8s .2s}',
    ','.join(f'{S} .o{i}' for i in range(1, 8)) + '{fill:#fff;stroke:#0B2233;stroke-width:5px;paint-order:stroke;stroke-linejoin:round}',
    f'{S}.c1 .oc-bar{{transform-box:fill-box;transform-origin:50% 0;animation:oc-bar 1.4s var(--d) ease-out both}}@keyframes oc-bar{{from{{transform:scaleY(.02)}}}}',
    ','.join(f'{S}.c{i} .oc-draw' for i in (2, 4)) + '{stroke-dasharray:1;animation:oc-draw 3s .5s ease-out both}@keyframes oc-draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}',
    f'{S}.c2 .oc-stir{{transform-box:fill-box;transform-origin:50% 50%;animation:oc-stir 3s linear infinite}}@keyframes oc-stir{{to{{transform:rotate(360deg)}}}}',
    ','.join(f'{S}.c{i} .oc-flow' for i in (3, 4, 7)) + '{animation:oc-flow 1.8s linear infinite}@keyframes oc-flow{to{stroke-dashoffset:-72}}',
    f'{S}.c3 .oc-salt{{animation:oc-salt 3s ease-in infinite}}@keyframes oc-salt{{from{{transform:none}}to{{transform:translate(20px,90px);opacity:0}}}}',
    f'{S}.c4 .oc-ping{{transform-box:fill-box;transform-origin:50% 50%;animation:oc-ping 1.8s ease-out infinite}}@keyframes oc-ping{{from{{transform:scale(.6)}}to{{transform:scale(1.3);opacity:0}}}}',
    ','.join(f'{S}.c{i} .oc-pulse' for i in (5, 6, 7)) + '{animation:oc-pulse 1.4s ease-in-out infinite alternate}@keyframes oc-pulse{from{opacity:.45}to{opacity:1}}',
    f'{S}.c6 .oc-smoke{{animation:oc-smoke 3s var(--d) ease-out infinite}}@keyframes oc-smoke{{from{{transform:translateY(24px);opacity:.2}}40%{{opacity:.9}}to{{transform:translateY(-26px);opacity:0}}}}',
    f'{S} .oc-float{{transform:translate(600px,150px)}}{S}.c7 .oc-float{{animation:oc-float 11s linear both}}@keyframes oc-float{{0%{{transform:translate(430px,122px)}}20%{{transform:translate(430px,252px)}}45%{{transform:translate(560px,252px)}}60%{{transform:translate(566px,330px)}}70%{{transform:translate(600px,320px)}}100%{{transform:translate(600px,150px)}}}}',
])

ENTRY = """{ id: 'ocean', cls: 'an-ocean', ms: 13000, words: ['plankton', 'thermocline', 'salinity', 'continental-shelf', 'seamount', 'hydrothermal-vent', 'bioluminescence', 'marine-snow'], title: t('The ocean below'), steps: [
      [t('Light'), t('Water swallows light, and red goes first. Even in the clearest sea only 1% of the red light is left at 13 m, and 1% of the blue at about 260 m. Down to 200 m lies the sunlit zone. Tiny floating plants live there, and almost all life in the sea depends on them. The twilight zone goes down to 1,000 m. Below it lies the midnight zone, where the sun never reaches.')],
      [t('Warm and cold'), t('Sun and wind make a warm, mixed layer on top. Below it the temperature falls quickly: that is the thermocline. In much of the ocean it ends near 1,000 m. Deeper down the water is about 0 to 4 °C, even in the tropics. The thermocline has no fixed depth. It changes with the place and the season, and near the poles there is hardly one.')],
      [t('Salt'), t('A kilogram of sea water holds about 35 g of salt. Cold makes water heavier, and so does salt. When the sea freezes, most of the salt stays behind in the water. That cold, salty water sinks, spreads slowly along the bottom and comes up again far away. One round through all the oceans takes about 1,000 years.')],
      [t('Sound'), t('Light fades within a few hundred metres, but sound travels far. In the sea it goes about 1,500 m/s, more than four times as fast as in air. Warmth and pressure both make it faster. So in many seas it is slowest near 1,000 m: too deep for warmth, not deep enough for the highest pressure. Sound bends towards that layer and stays in it, and can cross a whole ocean.')],
      [t('The seabed'), t('Around the land lies the shelf, mostly less than 200 m deep. At its edge the slope goes down to the deep plains, about 4,000 to 6,000 m below the surface. Seamounts rise from them, and most are old volcanoes. Where two plates of the Earth move apart, there is a ridge. Where one slides under another, there is a trench. The deepest, the Mariana Trench, goes down about 11,000 m.')],
      [t('Life without the sun'), t('In 1977 researchers near the Galápagos Islands found hot springs on the seabed. Sea water sinks into cracks, is heated deep in the rock and comes out again, sometimes at more than 370 °C. The high pressure keeps it from turning into steam as it would at the surface. Bacteria live on the chemicals in this water, and tube worms and mussels live on the bacteria. Most of these vents lie at about 2,100 m.')],
      [t('How we know'), t('A ship maps the seabed with a fan of sound. About 4,000 floats drift through the oceans. Every ten days each one sinks to 2,000 m, measures temperature and salt on the way up, and sends the numbers by satellite. Bottles on a cable bring water up, and robots on a cable send pictures. Even so, only 28.7% of the seabed had been mapped in detail by April 2026.')]] },"""

LAB = {
    'z1': 'Sunlit zone', 'z2': 'Twilight zone', 'z3': 'Midnight zone', 'm200': '200 m', 'm1000': '1,000 m', 'd0': '0 m', 'd100': '100 m', 'd200': '200 m', 'd300': '300 m', 'one': '1% of each colour left',
    'mix': 'Warm and mixed', 'th': 'Thermocline:', 'th2': 'quickly colder', 'cold': 'Cold and dark,', 'cold2': 'about 0 to 4 °C', 't0': '0 °C', 't10': '10 °C', 't20': '20 °C', 'k1': '1,000 m', 'k2': '2,000 m',
    'kg': '1 kg of sea water', 'salt': 'About 35 g', 'salt2': 'of it is salt', 'ice': 'Ice: the salt stays behind', 'sink': 'Cold, salty', 'sink2': 'water sinks', 'round': 'One round: about 1,000 years',
    'sp': 'Speed of sound', 'fast1': 'Warm: faster', 'fast2': 'High pressure: faster', 'slow': 'Slowest here: sound stays in', 'kmin': '1,000 m',
    'shelf': 'Shelf', 'slope': 'Slope', 'plain': 'Deep plain', 'mount': 'Seamount', 'ridge': 'Ridge', 'trench': 'Trench',
    'hot': 'More than 370 °C', 'worm': 'Tube worms', 'bac': 'Bacteria live', 'bac2': 'on chemicals', 'in': 'Sea water goes in',
    'fan': 'A fan of sound', 'flo': 'A float', 'flo2': 'measures', 'bot': 'Water samples', 'rov': 'Robot on a cable'}
LABELS = ', '.join("oc_%s: t('%s')" % (k, v.replace("'", "\\'")) for k, v in LAB.items())

TERMS = [
    ('plankton', 'Plankton', 'Tiny plants and animals that drift with the water. Almost all life in the sea depends on them.', ['plankton']),
    ('thermocline', 'Thermocline', 'The layer in the sea where the temperature falls quickly with depth, between the warm water on top and the cold deep water.', ['thermocline']),
    ('salinity', 'Salinity', 'How much salt is in the water. The ocean holds about 35 g in every kilogram.', ['salinity']),
    ('continental-shelf', 'Continental shelf', 'The shallow edge of a continent under the sea, mostly less than 200 m deep.', ['continental shelf']),
    ('seamount', 'Seamount', 'A mountain that stands on the seabed and does not reach the surface. Most are old volcanoes.', ['seamount', 'seamounts']),
    ('hydrothermal-vent', 'Hydrothermal vent', 'A hot spring on the seabed. Its water carries chemicals from the rock, and bacteria live on them.', ['hydrothermal vent', 'hydrothermal vents']),
    ('bioluminescence', 'Bioluminescence', 'Light made by a living thing. In the twilight zone about 80% of the animals in the open water can do it.', ['bioluminescence']),
    ('marine-snow', 'Marine snow', 'Bits of dead plants and animals that sink from the upper water like snow. Many animals of the deep sea live on it.', ['marine snow']),
]


def glossary():
    """Ocean words, at the end of GLOSS, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:ocean\*/.*?/\*end G:ocean\*/', '', s, flags=re.S)
    e = s.index('\n];', s.index('const GLOSS = ['))
    rows = '\n'.join('  { id: "%s", cat: "Environment", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:ocean*/\n' + rows + '\n  /*end G:ocean*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('ocean', 'dive', svg(), CSS, ENTRY, LABELS, 7)
