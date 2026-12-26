"""The exploration submersible: her four 2D views, her page and her 17 parts.

    python3 tools/drawings/submersible.py      (rerun-safe; then finedetail.py, home.py, tools/build.py)

Our own design with typical sizes. x: metres forward from the stern, y: to port, z: up from the skids, the same numbers as in
m3d/dive.js, so the drawings and the 3D model agree. The side and top views share X(), 100 units a metre.
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '..', 'design', 'project', 'Main.dc.html')
ID = 'submersible'
N, W, YEL, DARK, STEEL, INK, ORANGE = '#0B2233', '#F3F0E8', '#E2B13C', '#3A4650', '#8E9CA5', '#1E262B', '#D9762B'
F = lambda v: f'{round(v * 2) / 2:g}'   # half a unit is enough, and keeps the download small
X = lambda x: 270 + 100 * x
SK = f'stroke="{N}" stroke-width="1.4"'


def rect(x, y, w, h, fill, r=0, more=''):
    return f'<rect x="{F(x)}" y="{F(y)}" width="{F(w)}" height="{F(h)}"' + (f' rx="{F(r)}"' if r else '') + f' fill="{fill}" {more}></rect>'


def circ(x, y, r, fill, more=''):
    return f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(r)}" fill="{fill}" {more}></circle>'


def path(d, fill='none', more=''):
    return f'<path d="{d}" fill="{fill}" {more}></path>'


def line(d, c=N, w=1.4, more=''):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}></path>'


def tube(d, w, c=STEEL):
    """a round pipe: dark edge, its colour, a light line"""
    return line(d, N, w + 2.2) + line(d, c, w) + line(d, '#FFFFFF', max(.8, w * .28), 'stroke-opacity=".45"')


def grad(i, stops, v=True):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '></stop>' for o, c, *a in stops) + '</linearGradient>'


def defs(k, more=''):
    return ('<defs>' + grad('dvw' + k, [(0, '#6FB6C4'), ('.35', '#3E8AA3'), (1, '#123F5A')]) + grad('dvs' + k, [(0, '#D9C79A'), (1, '#8F8262')])
            + grad('dvy' + k, [(0, '#F7DC8A'), ('.3', YEL), ('.75', '#CF9A2A'), (1, '#8F6A1E')]) + grad('dvm' + k, [(0, '#D5DDE1'), ('.4', '#9AA7AF'), (1, '#4A5A66')])
            + grad('dvh' + k, [(0, '#8F6A1E'), ('.2', '#D9A636'), ('.5', '#F3D077'), ('.8', '#D9A636'), (1, '#8F6A1E')], False)
            + grad('dvr' + k, [(0, '#FFFFFF', '.34'), (1, '#FFFFFF', '0')])
            + f'<radialGradient id="dvg{k}" cx=".36" cy=".28" r=".8"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".5"></stop><stop offset=".45" stop-color="#DDF3F8" stop-opacity=".12"></stop><stop offset=".85" stop-color="#9FD4E2" stop-opacity=".2"></stop><stop offset="1" stop-color="#EAFBFF" stop-opacity=".62"></stop></radialGradient>'
            + f'<radialGradient id="dvl{k}" cx="0" cy=".5" r="1"><stop offset="0" stop-color="#FFF6CF" stop-opacity=".6"></stop><stop offset="1" stop-color="#FFF6CF" stop-opacity="0"></stop></radialGradient>' + more + '</defs>')


def fish(x, y, k, c, face=1):
    """one small fish, looking to the right (face 1) or left"""
    return (f'<g transform="translate({F(x)} {F(y)}) scale({F(k * face)} {F(k)})">' + path('M12 0 Q4 -7 -7 -1.500 L-13 -6 Q-11 0 -13 6 L-7 1.500 Q4 7 12 0 Z', c, f'stroke="{N}" stroke-width=".9" stroke-linejoin="round"')
            + path('M3 -4.500 Q0 0 3 4.500', 'none', 'stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.600"') + circ(7.5, -1, 1.1, N) + '</g>')


def coral(x, y, k, c, kind):
    if kind == 0:     # branches
        d = 'M0 0 V-16 M0 -8 L-9 -20 M0 -11 L9 -23 M-9 -20 V-29 M-5 -14.500 L-15 -17 M9 -23 L5 -32 M5 -18 L16 -21 M0 -16 L-2 -30'
        return f'<g transform="translate({x} {y}) scale({k})">' + line(d, N, 5.6) + line(d, c, 3.8) + '</g>'
    if kind == 1:     # a fan with fine veins
        return f'<g transform="translate({x} {y}) scale({k})">' + path('M0 0 Q-22 -10 -20 -28 Q-12 -44 2 -42 Q20 -40 21 -24 Q18 -8 0 0 Z', c, f'fill-opacity=".85" stroke="{N}" stroke-width="1.200"') + line('M0 0 V-40 M0 -8 L-17 -24 M0 -8 L17 -22 M0 -18 L-11 -38 M0 -18 L12 -36 M-9 -16 L-19 -18 M9 -15 L19 -16', N, 1, 'stroke-opacity=".5"') + '</g>'
    return f'<g transform="translate({x} {y}) scale({k})">' + path('M-20 0 Q-23 -17 0 -19 Q23 -17 20 0 Z', c, f'stroke="{N}" stroke-width="1.200"') + line('M-15 -4 q4 -4 7 0 t7 0 t7 0 t7 0 M-13 -10 q4 -4 7 0 t7 0 t7 0 t6 0 M-7 -15 q4 -3 7 0 t7 0', N, 1.1, 'stroke-opacity=".45"') + '</g>'


def sea(k, bed=312):
    """under water: light from above, a sandy bed with stones, and specks"""
    g = rect(0, 0, 1000, 340, f'url(#dvw{k})') + ''.join(path(f'M{a} 0 L{b} 0 L{b + c + 60} 300 L{a + c - 40} 300 Z', f'url(#dvr{k})') for a, b, c in ((120, 180, 90), (330, 366, 110), (560, 640, 130), (800, 838, 140)))
    g += path(f'M0 {bed + 6} Q140 {bed - 10} 300 {bed + 4} T620 {bed + 2} T1000 {bed - 4} V340 H0 Z', f'url(#dvs{k})') + line(f'M20 {bed + 14} q30 -5 60 0 t60 0 M360 {bed + 15} q30 -5 60 0 t60 0 t60 0 M700 {bed + 12} q30 -5 60 0 t60 0', '#6E6248', 1.3, 'stroke-opacity=".55"')
    return g + ''.join(circ((i * 137) % 1000, 20 + (i * 71) % 270, .9 + i % 3 * .4, '#FFFFFF', 'fill-opacity=".35"') for i in range(12))


def person(x, y, shirt, k=1.0):
    """a seated person seen from the side, looking forward; (x, y): the middle of the seat"""
    p = lambda a, b: f'{F(x + a * k)} {F(y + b * k)}'
    return (rect(x - 30 * k, y - 62 * k, 9 * k, 66 * k, '#1C3A4F', 4, SK) + rect(x - 26 * k, y - 2 * k, 48 * k, 9 * k, '#1C3A4F', 4, SK)
            + line(f'M{p(-6, -9)} L{p(30, -9)} L{p(33, 20)}', N, 14 * k) + line(f'M{p(-6, -9)} L{p(30, -9)} L{p(33, 20)}', '#33424D', 11.5 * k) + line(f'M{p(33, 21)} h{F(8 * k)}', N, 7 * k)
            + path(f'M{p(-19, -3)} Q{p(-22, -46)} {p(-13, -57)} Q{p(-2, -60)} {p(3, -50)} Q{p(7, -26)} {p(4, -3)} Z', shirt, SK) + line(f'M{p(-6, -46)} L{p(-1, -24)} L{p(20, -26)}', N, 9 * k) + line(f'M{p(-6, -46)} L{p(-1, -24)} L{p(20, -26)}', shirt, 6.6 * k) + circ(x + 21 * k, y - 26 * k, 3.6 * k, '#C99A74', f'stroke="{N}" stroke-width=".9"')
            + circ(x - 5 * k, y - 71 * k, 11 * k, '#C99A74', SK) + path(f'M{p(-16, -71)} Q{p(-17, -85)} {p(-4, -84)} Q{p(6, -83)} {p(5, -76)} Q{p(-4, -78)} {p(-7, -69)} L{p(-12, -64)} Z', '#4A3426', f'stroke="{N}" stroke-width=".9"'))


def lamp(x, y, k, s=1):
    return rect(x - 8 if s > 0 else x - 9, y - 7, 17, 14, INK, 4, SK) + rect(x + 7 * s - (4 if s < 0 else 0), y - 8.5, 4, 17, '#FFF3C4', 1.5, f'stroke="{N}" stroke-width="1"')


def side():
    Y = lambda z: 305 - 100 * z; k = 'S'; a = lambda x, z: (X(x), Y(z)); g = sea(k)
    # around her: a diver for scale, a reef and its fish
    g += ''.join(coral(*q) for q in ((60, 320, 1.1, '#C46A5A', 0), (112, 324, .9, '#9A6FA8', 1), (165, 326, .8, '#D08B4A', 2), (824, 322, 1, '#D08B4A', 2), (880, 318, 1.5, '#C46A5A', 0), (938, 322, 1.4, '#9A6FA8', 1)))
    g += ''.join(fish(*q) for q in ((842, 112, 1.1, '#E9B94A', -1), (884, 92, .9, '#E9B94A', -1), (916, 124, 1, '#E9B94A', -1), (876, 142, .8, '#E9B94A', -1), (958, 104, .9, '#E9B94A', -1), (930, 218, 1.3, '#E07B5A', -1), (222, 262, 1, '#7FB3D9', 1), (196, 280, .8, '#7FB3D9', 1)))
    g += ('<g transform="translate(120 142) rotate(-5)">' + path('M-62 6 L-98 -5 L-104 8 L-66 13 Z M-60 14 L-94 20 L-94 32 L-60 21 Z', INK, SK) + line('M-64 9 L-14 5 M-62 17 L-14 9', N, 14) + line('M-64 9 L-14 5 M-62 17 L-14 9', '#2B3B46', 11.5)
          + path('M-20 -7 Q14 -14 42 -9 Q48 2 40 11 Q10 17 -20 15 Z', '#33505F', SK) + path('M-10 9 Q14 12 34 6', 'none', f'stroke="{ORANGE}" stroke-width="3"') + rect(-14, -21, 48, 14, '#E2B13C', 7, SK) + rect(33, -17, 8, 6, STEEL, 2, SK)
          + line('M36 6 L58 22 L76 16', N, 10) + line('M36 6 L58 22 L76 16', '#33505F', 7.6) + circ(79, 15, 4, '#C99A74', SK) + circ(56, -2, 12, '#2B3B46', SK) + rect(58, -8, 12, 11, '#BFE3EE', 4, SK) + line('M66 7 Q58 -24 40 -17', INK, 2.6) + '</g>'
          + ''.join(circ(x, y, r, '#FFFFFF', 'fill-opacity=".28" stroke="#FFFFFF" stroke-opacity=".75" stroke-width="1"') for x, y, r in ((192, 118, 4), (186, 102, 5.5), (197, 86, 4), (189, 66, 6.5), (199, 44, 5))))
    # the light of her lamps
    g += path(f'M{X(3.98)} {Y(1.92)} L{X(6.9)} {Y(2.4)} L{X(6.9)} {Y(1.1)} Z M{X(3.98)} {Y(1)} L{X(6.7)} {Y(1.1)} L{X(6.7)} {Y(.1)} Z', f'url(#dvl{k})')
    # far side: post and the port thrusters just behind their twins; the frame
    g += tube(f'M{X(.55)} {Y(.66)} V{Y(1.95)} H{X(1.9)} V{Y(.6)} M{X(.45)} {Y(.66)} L{X(2)} {Y(.58)} H{X(4)}', 5)
    # body, cut open
    bx, by, bw, bh = X(.35), Y(2.0), 160, 122
    g += rect(bx, by, bw, bh, f'url(#dvy{k})', 20, f'stroke="{N}" stroke-width="2"') + line(f'M{bx + 12} {by + 5} H{bx + bw - 14}', '#FFFFFF', 2.2, 'stroke-opacity=".55"') + ''.join(rect(X(.75 + i * .16), by - 1, 8, 3, INK, 1) for i in range(4))
    g += rect(bx + 10, by + 12, bw - 20, bh - 20, '#EDE6D6', 9, f'stroke="{N}" stroke-width="1.5" stroke-dasharray="5 4"') + line(f'M{X(.55)} {by + 14} V{by + bh - 10} M{X(1.42)} {by + 14} V{by + bh - 10}', STEEL, 3.4)
    for z, c, cap in ((1.79, '#A9B4BA', DARK), (1.60, W, '#2F6E92')):          # bottles
        g += rect(X(.86), Y(z) - 8, 84, 16, c, 8, SK) + rect(X(1.5), Y(z) - 8, 9, 16, cap) + rect(X(1.7), Y(z) - 3, 8, 6, '#B08D57', 1.5, SK) + line(f'M{X(.92)} {Y(z) - 4} h50', '#FFFFFF', 1.8, 'stroke-opacity=".7"')
    g += line(f'M{X(1.78)} {Y(1.60)} H{X(1.88)} V{Y(1.2)} H{X(2.08)}', '#2F6E92', 2.2)
    g += circ(X(1.66), Y(1.12), 24, '#7FA9C0', SK) + path(f'M{X(1.66) - 23} {Y(1.12) + 3} q11.500 -5 23 0 t23 0 A24 24 0 0 1 {X(1.66) - 23} {Y(1.12) + 3} Z', '#3E7FA6', 'fill-opacity=".8"') + rect(X(1.39), Y(1.12) - 2.5, 54, 5, DARK, 2) + circ(X(1.6), Y(1.24), 5, '#FFFFFF', 'fill-opacity=".45"')
    for z in (1.12, .92):                                                       # batteries
        g += rect(X(.5), Y(z) - 9, 82, 17, '#33424D', 8, SK) + rect(X(.56), Y(z) - 9, 7, 17, '#C2412B') + rect(X(1.2), Y(z) - 9, 7, 17, '#C2412B') + line(f'M{X(.68)} {Y(z) - 5} h46', '#FFFFFF', 1.6, 'stroke-opacity=".4"') + path(f'M{X(.95) - 2} {Y(z) - 5} l-5 6 h4 l-2 5 l6 -7 h-4 l3 -4 Z', '#E2B13C')
    g += line(f'M{X(1.32)} {Y(1.12)} h6 v20 M{X(1.38)} {Y(1.02)} q5 0 5 -8', ORANGE, 1.8)
    g += circ(X(.62), Y(1.6), 16, INK, SK) + circ(X(.62), Y(1.6), 11.5, '#24506A') + ''.join(path(f'M{X(.62)} {Y(1.6)} q{F(4 * math.cos(q) - 5 * math.sin(q))} {F(4 * math.sin(q) + 5 * math.cos(q))} {F(10.5 * math.cos(q))} {F(10.5 * math.sin(q))} q{F(-3 * math.cos(q) - 5 * math.sin(q))} {F(-3 * math.sin(q) + 4 * math.cos(q))} {F(-10.5 * math.cos(q))} {F(-10.5 * math.sin(q))} Z', '#C9A34E', f'stroke="{N}" stroke-width=".6"') for q in (.4, 1.97, 3.54, 5.11)) + circ(X(.62), Y(1.6), 2.6, DARK)
    g += rect(X(.47), Y(2.12), 6, 13, STEEL, 0, SK) + rect(X(.43), Y(2.25), 14, 15, INK, 4, SK)
    # stern thruster and the upright one
    g += tube(f'M{X(.52)} {Y(1.3)} H{X(.8)}', 6) + rect(X(.1), Y(1.3) - 6.5, 62, 13, f'url(#dvm{k})', 6, SK)
    g += ('<g data-screw="1">' + ''.join(path(f'M{X(.17) - 3} {Y(1.3) + s * 3} C{X(.17) - 9} {Y(1.3) + s * 9} {X(.17) - 8} {Y(1.3) + s * 17} {X(.17) - 1} {Y(1.3) + s * 19} C{X(.17) + 6} {Y(1.3) + s * 17} {X(.17) + 7} {Y(1.3) + s * 9} {X(.17) + 3} {Y(1.3) + s * 3} Z', '#C9A34E', f'class="sk-sprop" style="transform-origin:{F(X(.17))}px {F(Y(1.3))}px" stroke="{N}" stroke-width="1"') for s in (1, -1)) + '</g>')
    g += path(f'M{X(.02)} {Y(1.535)} H{X(.32)} V{Y(1.5)} H{X(.02)} Z M{X(.02)} {Y(1.065)} H{X(.32)} V{Y(1.1)} H{X(.02)} Z', INK, SK) + rect(X(.02), Y(1.535), 30, 47, INK, 5, f'fill-opacity=".22" stroke="{N}" stroke-width="1.4"') + line(f'M{X(.27)} {Y(1.5)} V{Y(1.1)}', INK, 2.2)
    g += tube(f'M{X(1.3)} {Y(1.44)} V{Y(1.3)}', 8) + rect(X(1.3) - 21, Y(1.68), 42, 24, INK, 5, SK) + rect(X(1.3) - 17, Y(1.66), 34, 5, '#C9A34E', 2.5, f'stroke="{N}" stroke-width=".8"') + line(f'M{X(1.3) - 15} {Y(1.55)} h30', '#FFFFFF', 1.4, 'stroke-opacity=".3"')
    # the clear sphere with her crew
    cx, cy = a(3.05, 1.35)
    g += circ(cx, cy, 103, '#CDEAF1', 'fill-opacity=".34"') + rect(cx - 74, Y(.72), 148, 7, '#6B7880', 3, SK) + path(f'M{cx - 72} {Y(.65)} A103 103 0 0 0 {cx + 72} {Y(.65)} Z', '#33424D', 'fill-opacity=".55"')
    g += rect(X(2.45) - 12, Y(1.12), 24, 38, W, 5, SK) + rect(X(2.45) - 13, Y(1.17), 26, 7, '#2F7A5B', 2, SK) + rect(X(2.45) - 12, Y(.97), 24, 5, '#2F7A5B') + line(f'M{X(2.45) - 7} {Y(.88)} h14 m-14 4 h14 m-14 4 h14', DARK, 1.4)
    g += person(X(3.3), Y(1.0), '#7A9A5A', .95) + person(X(2.78), Y(1.2), ORANGE, .95)
    g += rect(X(3.0), Y(1.52), 18, 6, INK, 2, SK) + line(f'M{X(3.1)} {Y(1.53)} v-8', INK, 3) + rect(X(3.72), Y(1.22), 8, 30, INK, 2, SK) + rect(X(3.695), Y(1.19), 4, 24, '#4BB7C9', 1)
    # its glass: a bright rim, two reflections
    g += circ(cx, cy, 105, f'url(#dvg{k})', f'stroke="{N}" stroke-width="2.2"') + circ(cx, cy, 101.5, 'none', 'stroke="#FFFFFF" stroke-opacity=".6" stroke-width="2"') + path(f'M{cx - 82} {cy - 34} Q{cx - 66} {cy - 78} {cx - 28} {cy - 88} Q{cx - 58} {cy - 66} {cx - 70} {cy - 28} Z', '#FFFFFF', 'fill-opacity=".55"') + line(f'M{cx + 84} {cy + 36} Q{cx + 70} {cy + 66} {cx + 44} {cy + 82}', '#FFFFFF', 3.4, 'stroke-opacity=".5"')
    # hatch
    g += rect(cx - 39, Y(2.4), 78, 10, f'url(#dvm{k})', 3, SK) + path(f'M{cx - 35} {Y(2.4)} Q{cx - 30} {Y(2.475)} {cx} {Y(2.475)} Q{cx + 30} {Y(2.475)} {cx + 35} {Y(2.4)} Z', f'url(#dvy{k})', SK) + line(f'M{cx - 13} {Y(2.5)} h26', INK, 3) + rect(cx - 50, Y(2.42), 16, 12, DARK, 3, SK)
    # clamps and frame at the near side, the post with lamps and camera
    g += ''.join(tube(f'M{X(x)} {Y(.62)} L{X(x) + s * 8} {Y(.47)}', 6, DARK) for x, s in ((2.35, 1), (3.75, -1)))
    g += tube(f'M{X(3.75)} {Y(.68)} V{Y(1.5)} L{X(3.72)} {Y(2)}', 5) + rect(X(3.78), Y(1.36), 20, 12, DARK, 3, SK) + rect(X(3.98), Y(1.34), 5, 8, INK, 1, SK) + ''.join(lamp(X(3.86), Y(z), k) for z in (1.92, 1.62, 1.0)) + circ(X(3.72), Y(2.08), 7, 'none', f'stroke="{N}" stroke-width="5"') + circ(X(3.72), Y(2.08), 7, 'none', 'stroke="#C2412B" stroke-width="3"')
    g += rect(X(1.8), Y(2.03), 17, 9, '#C2412B', 2, SK) + circ(X(1.885), Y(2.1), 8, 'none', f'stroke="{N}" stroke-width="5.4"') + circ(X(1.885), Y(2.1), 8, 'none', 'stroke="#C2412B" stroke-width="3.2"')
    # sonar, basket, arm
    g += rect(X(3.95) - 4, Y(.88), 8, 26, STEEL, 0, SK) + rect(X(3.95) - 10, Y(1.04), 20, 20, INK, 5, SK)
    g += rect(X(4.06), Y(.44), 52, 28, DARK, 2, 'fill-opacity=".25"') + ''.join(rect(X(4.12 + i * .1), Y(.49), 8, 31, '#7FA9C0', 2, SK) + rect(X(4.12 + i * .1) - .5, Y(.51), 9, 5, INK, 1) for i in range(2)) + rect(X(4.34), Y(.32), 18, 15, '#C2412B', 2, SK) + line(f'M{X(4.06)} {Y(.44)} H{X(4.58)} V{Y(.15)} H{X(4.06)} Z', W, 2.8) + line(f'M{X(4.06)} {Y(.44)} H{X(4.58)} V{Y(.15)} H{X(4.06)} Z M{X(4.06)} {Y(.3)} H{X(4.58)} M{X(4.23)} {Y(.44)} V{Y(.15)} M{X(4.41)} {Y(.44)} V{Y(.15)}', N, 1.2)
    # side float with its ballast tank, and the drop weight behind it
    fx, fy = X(.15), Y(.72)
    g += ''.join(tube(f'M{X(x)} {Y(.2)} V{Y(.05)}', 5, DARK) for x in (.8, 2.1, 3.5)) + tube(f'M{X(.4)} {Y(.05)} H{X(3.95)}', 7, INK)
    g += path(f'M{fx} {Y(.42)} Q{fx + 4} {fy + 5} {fx + 46} {fy} H{X(3.55)} Q{X(4.05)} {fy + 3} {X(4.2)} {Y(.42)} Q{X(4.05)} {fy + 57} {X(3.55)} {fy + 60} H{fx + 46} Q{fx + 4} {fy + 55} {fx} {Y(.42)} Z', f'url(#dvy{k})', f'stroke="{N}" stroke-width="2"') + line(f'M{fx + 40} {fy + 9} H{X(3.6)}', '#FFFFFF', 3, 'stroke-opacity=".5"')
    g += ''.join(rect(X(x), fy, 7, 60, DARK) for x in (1.0, 2.2, 3.4)) + ''.join(rect(X(1.3 + i * .17), Y(.48), 11, 12, INK, 2.5) for i in range(5)) + ''.join(rect(X(x) - 5, fy - 7, 10, 8, STEEL, 1, SK) + rect(X(x) - 8, fy - 10, 16, 4, INK, 1.5) for x in (.75, 3.15))
    g += rect(X(2.6), Y(.24), 78, 18, '#5C6B75', 3, f'fill-opacity=".82" stroke="{N}" stroke-width="1.5" stroke-dasharray="4 3"') + rect(X(2.68), Y(.225), 62, 4, YEL)
    g += tube(f'M{X(4)} {Y(.62)} V{Y(.86)} L{X(4.28)} {Y(1.2)}', 9, W) + tube(f'M{X(4.28)} {Y(1.2)} L{X(4.46)} {Y(.9)} L{X(4.49)} {Y(.74)}', 7, ORANGE) + ''.join(circ(*a(x, z), r, DARK, SK) for x, z, r in ((4, .84, 7), (4.28, 1.2, 7), (4.46, .9, 5.6))) + line(f'M{X(4.49)} {Y(.72)} L{X(4.45)} {Y(.64)} L{X(4.49)} {Y(.56)} M{X(4.49)} {Y(.72)} L{X(4.55)} {Y(.65)} L{X(4.52)} {Y(.56)}', N, 3) + line(f'M{X(4.49)} {Y(.72)} L{X(4.45)} {Y(.64)} L{X(4.49)} {Y(.56)} M{X(4.49)} {Y(.72)} L{X(4.55)} {Y(.65)} L{X(4.52)} {Y(.56)}', '#C9D3DA', 1.4)
    return defs(k) + g


def end(rear):
    """from ahead (starboard on the left) or from astern (port on the left); 118 units a metre"""
    k = 'R' if rear else 'F'; s0 = -1 if rear else 1; U = lambda y: 500 + 118 * y * s0; Y = lambda z: 314 - 118 * z; m = 118; g = sea(k, 318); cx, cy = 500, Y(1.35)
    g += ''.join(fish(*q) for q in ((262, 214, 1, '#E9B94A', 1), (290, 238, .8, '#E9B94A', 1), (740, 120, 1, '#7FB3D9', -1)))
    body = lambda: rect(500 - .72 * m, Y(2), 1.44 * m, 1.22 * m, f'url(#dvy{k})', 24, f'stroke="{N}" stroke-width="2"')
    def floats():
        o = ''
        for s in (1, -1):
            x = U(s * 1.15); o += tube(f'M{F(x)} {F(Y(.2))} V{F(Y(.05))}', 6, DARK) + rect(x - 8, Y(.1), 16, 11, INK, 5, SK) + tube(f'M{F(U(s * .78))} {F(Y(.58))} L{F(U(s * .95))} {F(Y(.5))}', 6) + circ(x, Y(.42), .3 * m, f'url(#dvy{k})', f'stroke="{N}" stroke-width="2"') + circ(x, Y(.42), .19 * m, 'none', f'stroke="{N}" stroke-opacity=".35" stroke-width="1.4"') + path(f'M{F(x - 22)} {F(Y(.42) - 16)} Q{F(x)} {F(Y(.42) - 36)} {F(x + 20)} {F(Y(.42) - 18)} Q{F(x)} {F(Y(.42) - 27)} {F(x - 22)} {F(Y(.42) - 16)} Z', '#FFFFFF', 'fill-opacity=".5"') + rect(x - 7, Y(.8), 14, 9, STEEL, 2, SK)
        return o
    def posts(front):
        o = ''
        for s in (1, -1):
            o += tube(f'M{F(U(s * 1.12))} {F(Y(.7))} V{F(Y(1.5))} L{F(U(s * 1.02))} {F(Y(2))}', 6) + circ(U(s * 1.02), Y(2.08), 7.5, 'none', f'stroke="{N}" stroke-width="5.4"') + circ(U(s * 1.02), Y(2.08), 7.5, 'none', 'stroke="#C2412B" stroke-width="3.2"')
            o += ''.join((circ(U(s * y), Y(z), 20, '#FFF6CF', 'fill-opacity=".3"') if front else '') + circ(U(s * y), Y(z), 11.5, INK, SK) + (circ(U(s * y), Y(z), 8.5, '#FFF3C4') + circ(U(s * y) - 2.5, Y(z) - 2.5, 2.6, '#FFFFFF') if front else circ(U(s * y), Y(z), 6, DARK)) for z, y in ((1.92, 1.04), (1.62, 1.1), (1.0, 1.12)))
            o += rect(U(s * 1.12) - 7, Y(1.36), 14, 14, DARK, 3, SK) + (circ(U(s * 1.12), Y(1.3), 4.4, '#24506A', f'stroke="{W}" stroke-width="1"') if front else '')
        return o
    hatch = rect(500 - .39 * m, Y(2.4), .78 * m, 12, f'url(#dvm{k})', 3, SK) + path(f'M{F(500 - .35 * m)} {F(Y(2.4))} Q{F(500 - .3 * m)} {F(Y(2.475))} 500 {F(Y(2.475))} Q{F(500 + .3 * m)} {F(Y(2.475))} {F(500 + .35 * m)} {F(Y(2.4))} Z', f'url(#dvy{k})', SK) + line(f'M486 {F(Y(2.5))} h28', INK, 3)
    glass = circ(cx, cy, 1.05 * m, f'url(#dvg{k})', f'stroke="{N}" stroke-width="2.4"') + circ(cx, cy, 1.05 * m - 3.5, 'none', 'stroke="#FFFFFF" stroke-opacity=".6" stroke-width="2.2"')
    up = lambda s, z0: rect(U(s * 1.02) - .21 * m, Y(1.68), .42 * m, .24 * m, INK, 6, SK) + rect(U(s * 1.02) - .17 * m, Y(1.66), .34 * m, 5, '#C9A34E', 2.5, f'stroke="{N}" stroke-width=".8"') + tube(f'M{F(U(s * 1.02))} {F(Y(1.43))} V{F(Y(1.3))}', 9)
    if not rear:
        g += up(1, 0) + up(-1, 0) + f'<g opacity=".5">{body()}</g>' + circ(cx, cy, 1.03 * m, '#CDEAF1', 'fill-opacity=".45"') + rect(500 - .76 * m, Y(.72), 1.52 * m, 8, '#6B7880', 3, SK) + path(f'M{F(500 - .74 * m)} {F(Y(.65))} A{F(1.03 * m)} {F(1.03 * m)} 0 0 0 {F(500 + .74 * m)} {F(Y(.65))} Z', '#33424D', 'fill-opacity=".55"')
        def crew(y, z, shirt, q=1.0):
            x, b = U(y), Y(z); w = 21 * q
            return (rect(x - 25 * q, b - 76 * q, 50 * q, 84 * q, '#1C3A4F', 10, SK) + path(f'M{F(x - w)} {F(b)} V{F(b - 50 * q)} Q{F(x - w)} {F(b - 65 * q)} {F(x)} {F(b - 65 * q)} Q{F(x + w)} {F(b - 65 * q)} {F(x + w)} {F(b - 50 * q)} V{F(b)} Z', shirt, SK) + ''.join(rect(x + s * 10.5 * q - 7.5 * q, b - 12 * q, 15 * q, 46 * q, '#33424D', 6, SK) + rect(x + s * 10.5 * q - 7.5 * q, b + 29 * q, 15 * q, 8 * q, INK, 3) + line(f'M{F(x + s * w)} {F(b - 44 * q)} Q{F(x + s * 31 * q)} {F(b - 20 * q)} {F(x + s * 13 * q)} {F(b - 13 * q)}', N, 10 * q) + line(f'M{F(x + s * w)} {F(b - 44 * q)} Q{F(x + s * 31 * q)} {F(b - 20 * q)} {F(x + s * 13 * q)} {F(b - 13 * q)}', shirt, 7.4 * q) for s in (1, -1))
                    + circ(x, b - 80 * q, 13.5 * q, '#C99A74', SK) + path(f'M{F(x - 14 * q)} {F(b - 80 * q)} Q{F(x - 15 * q)} {F(b - 97 * q)} {F(x)} {F(b - 96 * q)} Q{F(x + 15 * q)} {F(b - 97 * q)} {F(x + 14 * q)} {F(b - 80 * q)} Q{F(x + 8 * q)} {F(b - 89 * q)} {F(x)} {F(b - 88 * q)} Q{F(x - 8 * q)} {F(b - 89 * q)} {F(x - 14 * q)} {F(b - 80 * q)} Z', '#4A3426', f'stroke="{N}" stroke-width=".9"') + circ(x - 4.5 * q, b - 80 * q, 1.4 * q, N) + circ(x + 4.5 * q, b - 80 * q, 1.4 * q, N) + line(f'M{F(x - 4 * q)} {F(b - 73.5 * q)} q{F(4 * q)} {F(3 * q)} {F(8 * q)} 0', N, 1.2))
        g += crew(0, 1.24, ORANGE, .92) + rect(486, Y(1.5), 28, 8, INK, 3, SK) + crew(-.42, 1.0, '#7A9A5A') + crew(.42, 1.0, '#5E8C9F')
        g += glass + path(f'M{cx - 100} {F(cy - 34)} Q{cx - 80} {F(cy - 88)} {cx - 34} {F(cy - 102)} Q{cx - 68} {F(cy - 76)} {cx - 84} {F(cy - 28)} Z', '#FFFFFF', 'fill-opacity=".5"') + line(f'M{cx + 96} {F(cy + 44)} Q{cx + 80} {F(cy + 78)} {cx + 50} {F(cy + 96)}', '#FFFFFF', 3.6, 'stroke-opacity=".5"') + hatch
        g += tube(f'M{F(U(-.78))} {F(Y(.58))} H{F(U(.78))}', 6) + rect(U(-.4), Y(.22), .8 * m, .14 * m, '#5C6B75', 3, SK) + floats() + posts(True)
        g += rect(U(.9) - 5, Y(.88), 10, 30, STEEL, 0, SK) + rect(U(.9) - 12, Y(1.04), 24, 24, INK, 6, SK) + line(f'M{F(U(.9) - 7)} {F(Y(.94))} h14', '#4BB7C9', 2)
        x0, x1 = U(-.44), U(.44); g += rect(x0, Y(.44), x1 - x0, .29 * m, DARK, 2, 'fill-opacity=".3"') + ''.join(rect(U(y) - 6, Y(.49), 12, 36, '#7FA9C0', 3, SK) + rect(U(y) - 6.5, Y(.52), 13, 6, INK, 1.5) for y in (-.25, -.1, .05)) + rect(U(.12), Y(.31), 32, 17, '#C2412B', 2, SK)
        gr = f'M{F(x0)} {F(Y(.44))} H{F(x1)} V{F(Y(.15))} H{F(x0)} Z' + ''.join(f' M{F(x0 + (x1 - x0) * i / 6)} {F(Y(.44))} V{F(Y(.15))}' for i in range(1, 6)); g += line(gr, W, 3) + line(gr, N, 1.2)
        g += tube(f'M{F(U(-.74))} {F(Y(.62))} L{F(U(-.8))} {F(Y(.86))} L{F(U(-.84))} {F(Y(1.2))}', 11, W) + tube(f'M{F(U(-.84))} {F(Y(1.2))} L{F(U(-.6))} {F(Y(.9))} L{F(U(-.52))} {F(Y(.74))}', 8.5, ORANGE) + ''.join(circ(U(y), Y(z), r, DARK, SK) for y, z, r in ((-.8, .86, 8), (-.84, 1.2, 8.5), (-.6, .9, 7)))
        claw = f'M{F(U(-.52))} {F(Y(.72))} l-7 10 l5 11 M{F(U(-.52))} {F(Y(.72))} l8 9 l-3 11'; g += line(claw, N, 4) + line(claw, '#C9D3DA', 1.8)
    else:
        g += posts(False) + circ(cx, cy, 1.03 * m, '#CDEAF1', 'fill-opacity=".45"') + glass + hatch + up(1, 0) + up(-1, 0) + body() + line(f'M{F(500 - .6 * m)} {F(Y(2) + 6)} H{F(500 + .6 * m)}', '#FFFFFF', 2.6, 'stroke-opacity=".5"')
        g += ''.join(rect(500 - 44, Y(1.72) + i * 15, 88, 7.5, INK, 3) for i in range(5)) + rect(500 - .6 * m, Y(1.02), 1.2 * m, 12, DARK, 3, SK) + ''.join(circ(500 + i * 40, Y(1.02) + 6, 3, '#C9D3DA') for i in (-1.5, -.5, .5, 1.5)) + rect(497, Y(2.12), 6, 15, STEEL, 0, SK) + rect(491, Y(2.25), 18, 18, INK, 5, SK)
        g += ''.join(rect(U(s * .55) - 8, Y(2.04), 16, 9, '#C2412B', 2, SK) + circ(U(s * .55), Y(2.11), 8, 'none', f'stroke="{N}" stroke-width="5.4"') + circ(U(s * .55), Y(2.11), 8, 'none', 'stroke="#C2412B" stroke-width="3.2"') for s in (1, -1)) + rect(U(.4), Y(.2), .8 * m, .12 * m, '#5C6B75', 3, SK) + tube(f'M{F(U(.78))} {F(Y(.58))} H{F(U(-.78))}', 6) + floats()
        for s in (1, -1):
            x, y = U(s * .98), Y(1.3); g += tube(f'M{F(x)} {F(y)} H{F(U(s * .7))}', 7, DARK) + circ(x, y, 27.5, INK, SK) + circ(x, y, 23.5, '#24506A') + ''.join(f'<path transform="rotate({90 * i + 20} {F(x)} {F(y)})" d="M{F(x)} {F(y)} q3 -13 11 -19 q-14 -6 -14 5 Z" fill="#C9A34E" stroke="{N}" stroke-width=".9"></path>' for i in range(4)) + ''.join(line(f'M{F(x)} {F(y)} L{F(x + 24 * math.cos(q))} {F(y + 24 * math.sin(q))}', INK, 2) for q in (.5, 2.594, 4.688)) + circ(x, y, 6.5, f'url(#dvm{k})', SK)
    lab = ('PORT', '#D0453A', 'STARBOARD', '#3FA36B') if rear else ('STARBOARD', '#3FA36B', 'PORT', '#D0453A')
    g += f'<g font-family="Archivo, sans-serif" font-weight="800" font-size="11" letter-spacing="2" fill="#F3F0E8" fill-opacity=".9"><circle cx="236" cy="296" r="4" fill="{lab[1]}"></circle><text x="246" y="300">{lab[0]}</text><text x="754" y="300" text-anchor="end">{lab[2]}</text><circle cx="764" cy="296" r="4" fill="{lab[3]}"></circle></g>'
    return defs(k) + g


def top():
    """from above, bow to the right, port at the top; x as in the side view"""
    k = 'T'; V = lambda y: 172 - 100 * y; g = rect(0, 0, 1000, 340, f'url(#dvw{k})') + ''.join(line(f'M{x} {y} q18 -12 36 0 t36 0 q14 10 34 2', '#FFFFFF', 2, 'stroke-opacity=".16"') for x, y in ((40, 60), (130, 250), (30, 180), (820, 80), (880, 210), (880, 300)))
    g += ''.join(fish(*q) for q in ((90, 110, .9, '#E9B94A', 1), (62, 130, .8, '#E9B94A', 1), (118, 136, .8, '#E9B94A', 1), (900, 140, 1.1, '#7FB3D9', -1), (936, 164, .9, '#7FB3D9', -1)))
    g += path(f'M{X(3.98)} {V(1.05)} L{X(6.6)} {V(1.7)} L{X(6.6)} {V(.35)} Z M{X(3.98)} {V(-1.05)} L{X(6.6)} {V(-.35)} L{X(6.6)} {V(-1.7)} Z', f'url(#dvl{k})')
    g += rect(X(.3), V(1.35), 390, 290, '#04121C', 40, 'fill-opacity=".16" transform="translate(9 12)"')
    fr = f'M{X(.55)} {V(.62)} V{V(-.62)} M{X(3.98)} {V(.78)} V{V(-.78)} M{X(.45)} {V(.6)} L{X(2)} {V(.78)} H{X(4)} M{X(.45)} {V(-.6)} L{X(2)} {V(-.78)} H{X(4)}' + ''.join(f' M{X(x)} {V(s * .7)} V{V(s * .95)}' for x in (.9, 1.9, 3.95) for s in (1, -1)); g += tube(fr, 5)
    for s in (1, -1):                                                           # floats and thrusters
        c = V(s * 1.15); g += path(f'M{X(.15)} {F(c)} Q{X(.17)} {F(c - 25)} {X(.62)} {F(c - 30)} H{X(3.55)} Q{X(4.05)} {F(c - 27)} {X(4.2)} {F(c)} Q{X(4.05)} {F(c + 27)} {X(3.55)} {F(c + 30)} H{X(.62)} Q{X(.17)} {F(c + 25)} {X(.15)} {F(c)} Z', f'url(#dvy{k})', f'stroke="{N}" stroke-width="2"') + ''.join(rect(X(x), c - 30, 7, 60, DARK) for x in (1.0, 2.2, 3.4)) + line(f'M{X(.6)} {F(c - 18)} H{X(3.5)}', '#FFFFFF', 3, 'stroke-opacity=".45"') + ''.join(circ(X(x), c, 8, INK, SK) + circ(X(x), c, 4.5, STEEL) for x in (.75, 3.15))
        t = V(s * .98); g += tube(f'M{X(.52)} {F(t)} V{F(V(s * .7))}', 6, DARK) + rect(X(.08), t - 6.5, 64, 13, f'url(#dvm{k})', 6, SK) + rect(X(.02), t - 23.5, 30, 47, INK, 5, f'fill-opacity=".55" stroke="{N}" stroke-width="1.4"') + rect(X(.14), t - 19, 7, 38, '#C9A34E', 3.5, f'stroke="{N}" stroke-width=".9"')
        x, q = X(1.3), V(s * 1.02); g += tube(f'M{x} {F(q)} V{F(V(s * .66))}', 6, DARK) + circ(x, q, 21, INK, SK) + circ(x, q, 17, '#24506A') + ''.join(f'<path transform="rotate({90 * i + 35} {F(x)} {F(q)})" d="M{F(x)} {F(q)} q2 -10 8 -14 q-10 -5 -10 4 Z" fill="#C9A34E" stroke="{N}" stroke-width=".8"></path>' for i in range(4)) + circ(x, q, 4, STEEL, SK)
    # body from above; the bottles, batteries and trim tank below it are dashed
    g += rect(X(.35), V(.72), 160, 144, f'url(#dvy{k})', 20, f'stroke="{N}" stroke-width="2"') + line(f'M{X(.5)} {V(.64)} H{X(1.8)}', '#FFFFFF', 2.4, 'stroke-opacity=".55"') + ''.join(rect(X(.75 + i * .16), V(.12), 8, 24, INK, 2) for i in range(4))
    dash = f'stroke="{N}" stroke-width="1.3" stroke-dasharray="4 3" fill-opacity=".45"'
    g += ''.join(rect(X(.86), V(y) - 11, 92, 22, W, 11, dash) for y in (.48, -.48)) + ''.join(rect(X(.5), V(y) - 13, 30, 26, '#33424D', 8, dash) for y in (.22, -.22)) + circ(X(1.66), V(0), 23, '#7FA9C0', dash)
    g += circ(X(.5), V(0), 7, INK, SK) + circ(X(.5), V(0), 3, STEEL) + ''.join(rect(X(1.8), V(s * .55) - 5, 17, 10, '#C2412B', 2, SK) + circ(X(1.885), V(s * .55), 3, N) for s in (1, -1))
    # drop weight below the sphere, then the sphere with her crew
    cx, cy = X(3.05), V(0); g += rect(X(2.6), V(.4), 90, 80, '#5C6B75', 4, dash) + circ(cx, cy, 103, '#CDEAF1', 'fill-opacity=".42"') + circ(cx, cy, 76, '#6B7880', f'stroke="{N}" stroke-width="1.2" fill-opacity=".75"')
    def crew(x, y, shirt):
        x, y = X(x), V(y)
        return rect(x - 30, y - 21, 10, 42, '#1C3A4F', 4, SK) + rect(x - 22, y - 20, 44, 40, '#1C3A4F', 8, SK) + ''.join(rect(x - 6, y + s * 9 - 6, 42, 12, '#33424D', 6, SK) + rect(x + 32, y + s * 9 - 5, 12, 10, INK, 4) for s in (1, -1)) + path(f'M{F(x - 17)} {F(y)} Q{F(x - 18)} {F(y - 22)} {F(x - 6)} {F(y - 23)} Q{F(x + 4)} {F(y - 20)} {F(x + 3)} {F(y)} Q{F(x + 4)} {F(y + 20)} {F(x - 6)} {F(y + 23)} Q{F(x - 18)} {F(y + 22)} {F(x - 17)} {F(y)} Z', shirt, SK) + circ(x - 6, y, 10.5, '#4A3426', SK) + circ(x + 3.5, y, 2.6, '#C99A74', f'stroke="{N}" stroke-width=".8"')
    g += circ(X(2.45), V(.34), 12.5, W, SK) + circ(X(2.45), V(.34), 7, INK) + crew(2.68, 0, ORANGE) + crew(3.22, .42, '#5E8C9F') + crew(3.22, -.42, '#7A9A5A') + rect(X(2.88), cy - 12, 14, 24, INK, 3, SK) + circ(X(2.95), cy, 3, STEEL)
    g += circ(cx, cy, 105, f'url(#dvg{k})', f'stroke="{N}" stroke-width="2.2"') + circ(cx, cy, 101.5, 'none', 'stroke="#FFFFFF" stroke-opacity=".6" stroke-width="2"') + path(f'M{cx - 84} {cy - 28} Q{cx - 68} {cy - 74} {cx - 30} {cy - 86} Q{cx - 58} {cy - 64} {cx - 70} {cy - 22} Z', '#FFFFFF', 'fill-opacity=".5"')
    g += circ(cx, cy, 39, 'none', f'stroke="{N}" stroke-width="9.500"') + circ(cx, cy, 39, 'none', 'stroke="#A9B4BA" stroke-width="7"') + circ(cx, cy, 35, YEL, f'fill-opacity=".42" stroke="{N}" stroke-width="1.3"') + circ(cx, cy, 12, 'none', f'stroke="{INK}" stroke-width="3"') + line(f'M{cx - 12} {cy} h24 M{cx} {cy - 12} v24', INK, 2) + rect(cx - 53, cy - 9, 18, 18, DARK, 3, SK)
    # posts with lamps and cameras, sonar, basket, arm
    for s in (1, -1):
        g += circ(X(3.74), V(s * 1.06), 7.5, STEEL, SK) + ''.join(rect(X(3.77), V(s * y) - h, 17, 2 * h, INK, 4, SK) + rect(X(3.93), V(s * y) - h - 1, 4, 2 * h + 2, '#FFF3C4', 1.5, f'stroke="{N}" stroke-width=".9"') for y, h in ((1.02, 8), (1.22, 7)))
    g += circ(X(3.95), V(.9), 10, INK, SK) + circ(X(3.95), V(.9), 4, '#4BB7C9')
    x0, x1 = X(4.06), X(4.58); g += rect(x0, V(.44), x1 - x0, 88, DARK, 2, 'fill-opacity=".4"') + ''.join(circ(X(4.2), V(y), 6, '#7FA9C0', SK) + circ(X(4.2), V(y), 3, INK) for y in (-.25, -.1, .05)) + rect(X(4.32), V(.38), 21, 28, '#C2412B', 2, SK)
    gr = f'M{F(x0)} {F(V(.44))} H{F(x1)} V{F(V(-.44))} H{F(x0)} Z' + ''.join(f' M{F(x0)} {F(V(v))} H{F(x1)}' for v in (.22, 0, -.22)) + f' M{F((x0 + x1) / 2)} {F(V(.44))} V{F(V(-.44))}'; g += line(gr, W, 3) + line(gr, N, 1.2)
    g += tube(f'M{X(4)} {F(V(-.76))} L{X(4.28)} {F(V(-.84))}', 10, W) + tube(f'M{X(4.28)} {F(V(-.84))} L{X(4.46)} {F(V(-.6))} L{X(4.5)} {F(V(-.52))}', 7.5, ORANGE) + ''.join(circ(X(x), V(y), r, DARK, SK) for x, y, r in ((4, -.76, 7.5), (4.28, -.84, 7.5), (4.46, -.6, 6)))
    return defs(k) + g


NAMES = ['Clear sphere', 'Hatch', 'Seats and controls', 'Outer panels', 'Side floats with ballast tanks', 'Trim tank', 'Batteries', 'Main thrusters', 'Upright and side thrusters', 'Drop weight',
         'Oxygen and air bottles', 'CO₂ absorber', 'Robot arm', 'Sample basket', 'Lamps and cameras', 'Sonar and underwater telephone', 'Lifting points']
TEXT = [
    'The crew sits in a thick ball of clear acrylic. A ball spreads the pressure of the water evenly, so it is the strongest shape. Inside, the air stays at the same pressure as on land.',
    'The only way in and out. The water presses the lid onto its seat, so it closes tighter the deeper she goes.',
    'The pilot sits behind and steers with a joystick. The two passengers sit in front, with the best view.',
    'Light panels that give her a smooth outside and protect the equipment. They are not watertight: water flows in and out through the slots, so the pressure cannot crush them.',
    'At the surface these tanks hold air and carry her high in the water. To dive, the valves on top let the air out and water comes in from below.',
    'A small, strong tank. By letting in or pumping out a little water, the pilot makes her exactly as heavy as the water she pushes aside. Then she neither sinks nor rises.',
    'Battery cells in strong tubes. They feed the thrusters, the lamps and the equipment for a dive of several hours.',
    'Two electric propellers at the stern. Together they push her ahead or astern; one stronger than the other turns her.',
    'Upright propellers move her up and down, and one in a tunnel moves her sideways. So she can stay still in front of something, even in a light current.',
    'A heavy block that hangs from a hook under the sphere. In an emergency the pilot lets it go, and she rises by herself, even without power.',
    'Oxygen for the crew to breathe, and compressed air to blow the water out of the ballast tanks.',
    'A fan blows the cabin air through a chemical that takes out the carbon dioxide people breathe out. Oxygen is added from the bottles.',
    'An arm with joints and a gripper. The pilot uses it to pick up a stone, a shell or a water sample from outside.',
    'What the arm picks up travels home in here: bottles with water and a box for stones and shells.',
    'Below a few tens of metres it is dim and nearly everything looks blue. The lamps bring the colours back, and cameras record the dive.',
    'The sonar shows the bottom and obstacles beyond the light. Radio waves hardly travel through sea water, so she talks to the mother ship by sound.',
    'Strong eyes for the slings of the crane. The mother ship lifts her into the water and back on deck.']
CH = [7, 7, 13, 1, 3, 3, 13, 12, 12, 3, 3, 7, 10, 10, 13, 6, 10]


def boxes():
    """(boxes and numbers of every view); boxes in metres [low, high] along and up"""
    sd = lambda n, x0, x1, z0, z1, dx, dz: [n, X(x0), 305 - 100 * z1, 100 * (x1 - x0), 100 * (z1 - z0), [X(dx), 305 - 100 * dz]]
    S = [sd(*q) for q in ((1, 2.0, 4.1, .3, 2.4, 3.42, 2.02), (2, 2.55, 3.45, 2.28, 2.52, 3.05, 2.4), (3, 2.42, 3.75, .74, 2.08, 3.05, 1.3), (4, .35, 1.95, .78, 2.0, .47, 1.9), (5, .13, 4.22, .1, .74, .5, .42), (6, 1.4, 1.92, .86, 1.38, 1.66, 1.12), (7, .48, 1.34, .82, 1.22, .92, 1.02),
                              (8, -.02, .74, 1.04, 1.56, .17, 1.3), (9, 1.07, 1.53, 1.28, 1.7, 1.3, 1.45), (10, 2.55, 3.45, .04, .26, 3.0, .15), (11, .84, 1.82, 1.5, 1.9, 1.05, 1.78), (12, 2.3, 2.6, .72, 1.2, 2.45, .85), (13, 3.92, 4.62, .54, 1.3, 4.3, 1.22), (14, 4.04, 4.62, .12, .53, 4.4, .28), (15, 3.64, 4.06, .92, 2.02, 3.88, 1.92), (16, 3.82, 4.08, .68, 1.06, 3.95, .8), (17, 1.76, 2.0, 1.92, 2.22, 1.885, 2.1))]
    def endv(s0, rows):
        o = []
        for n, y0, y1, z0, z1, dy, dz in rows:
            a, b = sorted((500 + 118 * y0 * s0, 500 + 118 * y1 * s0)); o.append([n, a, 314 - 118 * z1, b - a, 118 * (z1 - z0), [500 + 118 * dy * s0, 314 - 118 * dz]])
        return o
    fr = endv(1, ((1, -1.05, 1.05, .3, 2.4, .5, 2.05), (2, -.4, .4, 2.28, 2.5, 0, 2.4), (3, -.7, .7, .74, 2.12, 0, 1.6), (5, -1.46, -.84, .1, .74, -1.2, .42), (9, .8, 1.24, 1.28, 1.7, .86, 1.5), (10, -.4, .4, .06, .14, .34, .06), (13, -.93, -.44, .54, 1.3, -.84, 1.2), (14, -.46, .46, .13, .53, -.1, .3), (15, .9, 1.24, .9, 2.02, 1.1, 1.76), (16, .78, 1.02, .68, 1.06, .9, .94), (17, -1.12, -.9, 1.98, 2.18, -1.02, 2.12)))
    re_ = endv(-1, ((1, -1.05, 1.05, .3, 2.4, .5, 2.2), (2, -.4, .4, 2.28, 2.5, 0, 2.42), (4, -.72, .72, .78, 2.0, 0, 1.45), (5, -1.46, -.84, .1, .74, -1.15, .42), (8, -1.23, -.74, 1.05, 1.55, -.98, 1.3), (9, .8, 1.24, 1.55, 1.72, 1.02, 1.62), (10, -.4, .4, .06, .22, 0, .14), (15, -1.24, -.9, 1.58, 2.02, -1.06, 1.9), (16, -.1, .1, 2.0, 2.27, .02, 2.1), (17, -.65, -.45, 1.94, 2.2, -.55, 2.1)))
    tp = [[n, X(x0), 172 - 100 * y1, 100 * (x1 - x0), 100 * (y1 - y0), [X(dx), 172 - 100 * dy]] for n, x0, x1, y0, y1, dx, dy in (
        (10, 2.6, 3.5, -.4, .4, 3.55, .1), (1, 2.0, 4.1, -1.05, 1.05, 3.6, .72), (4, .35, 1.95, -.72, .72, 1.0, 0), (5, .13, 4.22, -1.46, -.84, 2.7, -1.2), (2, 2.62, 3.46, -.42, .42, 3.05, 0), (3, 2.36, 3.68, -.66, .66, 3.2, .42), (6, 1.42, 1.9, -.24, .24, 1.66, 0), (7, .48, .82, -.36, .36, .65, .24), (8, 0, .74, .72, 1.23, .2, .98),
        (9, 1.08, 1.52, -1.24, -.78, 1.3, -1.02), (11, .84, 1.8, .36, .6, 1.3, .48), (12, 2.32, 2.58, .2, .48, 2.45, .34), (13, 3.92, 4.56, -.93, -.44, 4.28, -.84), (14, 4.04, 4.6, -.46, .46, 4.45, 0), (15, 3.66, 3.99, -1.3, -.94, 3.83, -1.12), (16, 3.83, 4.07, .78, 1.02, 3.95, .9), (17, 1.78, 2.0, -.64, -.46, 1.885, -.55))]
    return S, fr, re_, tp


def install():
    s = open(P, encoding='utf-8').read(); j = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); r = lambda q: [round(v) for v in q]
    svg = {}
    for face, body in (('', side()), ('F', end(False)), ('R', end(True)), ('T', top())):
        lab = ''
        if face:                                                               # the label with the name of the view, as on every ship
            i = s.index('{{is.minehunter' + face + '}}'); q = s[i:s.index('</sc-if>', i)]; a = max(q.rfind('<g pointer-events="none"', 0, q.index('%s VIEW</text>' % {'F': 'FRONT', 'R': 'REAR', 'T': 'TOP'}[face])), 0); lab = q[a:q.index('</g>', q.index(' VIEW</text>')) + 4]
        svg[face] = f'<svg {"class=" + chr(34) + "sk-turn" + chr(34) + " " if face else ""}viewBox="{"220 0 560 340" if face in ("F", "R") else "0 0 1000 340"}" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">{body}{lab}</svg>'
    s = re.sub(r'<sc-if value="\{\{is\.' + ID + r'[FRT]?\}\}".*?</sc-if>\n', '', s, flags=re.S)
    for face, g in svg.items():
        a = s.index('<sc-if value="{{is.submarine' + face + '}}"'); s = s[:a] + f'<sc-if value="{{{{is.{ID}{face}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{g}\n</sc-if>\n' + s[a:]
    S, fr, re_, tp = boxes(); view = lambda q: [[n, *r((x, y, w, h)), None, r(d)] for n, x, y, w, h, d in q]
    entry = (f"{{ id: '{ID}', /*views*/views: " + '{"front":' + j(view(fr)) + ',"rear":' + j(view(re_)) + ',"top":' + j(view(tp)) + "},/*end*/ group: 'work', label: \"Exploration submersible\", title: \"Three-person exploration submersible\", kicker: \"Research vessels\",\n"
             '  intro: "A submersible is a small submarine that needs a mother ship to carry her, lift her into the water and stay near. The crew looks out through a clear sphere, breathes ordinary air and can stop beside a reef or a wreck. She works down to about 300 m, far deeper than ordinary divers go.",\n'
             '  facts: [["Crew", "1 pilot and 2 passengers"], ["Greatest depth", "about 300 m"], ["Speed", "about 3 knots"], ["Reserve air", "about 96 hours"]],\n'
             '  list: ' + json.dumps(NAMES, ensure_ascii=False) + ',\n  spots: [\n' + ',\n'.join('  ' + j([n, CH[n - 1], *r((x, y, w, h)), TEXT[n - 1], r(d)]) for n, x, y, w, h, d in S) + '] },\n')
    s = re.sub(r"\{ id: '" + ID + r"', /\*views\*/.*?\] \},\n", '', s, flags=re.S)
    a = s.index("{ id: 'submarine', /*views*/"); s = s[:a] + entry + s[a:]
    if ID + ': [4.6]' not in s:
        s = s.replace('submarine: [70],', 'submarine: [70], ' + ID + ': [4.6],', 1)
        s = s.replace("  const line = pitch\n", "  const line = n < 0.75 ? tf('The {ship} is shorter than a bus ({len}).', v) : pitch\n", 1)
        s = s.replace("S.id === 'hull' ? [t('Complete'), t('Hatch cover off')", "S.id === '" + ID + "' ? [t('Complete'), t('Panels off'), t('Floats off'), t('Sphere off')] : S.id === 'hull' ? [t('Complete'), t('Hatch cover off')", 1)
        s = s.replace("    submarine: [[t('R. Burcher", "    " + ID + ": [[t('IMO MSC/Circ.981'), t('Guidelines for the design, construction and operation of passenger submersible craft.')], [t('R. F. Busby, Manned Submersibles (Office of the Oceanographer of the Navy, 1976)'), t('Textbook: pressure hulls, ballast, life support and the history of small submersibles.')]],\n    submarine: [[t('R. Burcher", 1)
    assert s.count(ID + ': [4.6]') == 1 and 'Panels off' in s and 'shorter than a bus' in s and 'Circ.981' in s
    open(P, 'w', encoding='utf-8').write(s)
    print({k or 'side': len(v) for k, v in svg.items()})


if __name__ == '__main__':
    install()
