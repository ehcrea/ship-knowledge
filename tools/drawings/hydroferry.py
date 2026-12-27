"""The hydrogen ferry: her four 2D views, her page and her 18 parts.

    python3 tools/drawings/hydroferry.py      (rerun-safe; then hull3d.py, study.py for her sources, tools/build.py)

Our own design with typical sizes. x: metres forward from the stern (0 to 82), y: to port, z: up from the keel, the same numbers
as in m3d/energy.js, so the drawings and the 3D model agree. She is double-ended: both ends of the hull are alike.
"""
import json
import math
import re

from submersible import DARK, F, INK, N, P, SK, STEEL, W, circ, grad, line, path, rect, tube

ID = 'hydroferry'
GREEN, RED, GOLD, WALL, PALE, BLUE = '#2C7A6B', '#B8441A', '#E2B13C', '#E9E4D6', '#F7F5EE', '#2F6E92'
CARS = ['#B8441A', '#4E6E82', '#E2B13C', '#F3F0E8', '#7FA65A', '#8C979D', '#C55A2A']
X = lambda x: 49 + 11 * x
Y = lambda z: 287.4 - 11 * z
V = lambda y: 172 - 11 * y
DECK, T, H = 5.4, 3.4, 8.5
aft = lambda z: 18 * max(0, 1 - z / DECK) ** 1.2


def half(x, z=DECK):
    """half breadth of the hull, the same formula as in energy.js"""
    x = min(x, 82 - x); h = max(0, min(1, z / DECK)); a = aft(z); w = 5 * h * h * (3 - 2 * h)
    return w + (H - w) * (1 - (1 - max(0, min(1, (x - a) / (24 - 8 * h)))) ** 2.2) ** .72


def defs(k):
    return ('<defs>' + grad('hfs' + k, [(0, '#9FC6DB'), ('.62', '#D9E8EC'), (1, '#F7ECD9')]) + grad('hfw' + k, [(0, '#5B95AE'), ('.3', '#3A7089'), (1, '#17405A')])
            + grad('hft' + k, [(0, '#DCE3E6'), ('.28', '#FFFFFF'), ('.6', '#D3DBDF'), (1, '#8796A0')]) + grad('hfh' + k, [(0, '#3B9281'), (1, '#205C51')])
            + grad('hfd' + k, [(0, '#04121C', '.3'), ('.3', '#04121C', '0'), ('.7', '#04121C', '0'), (1, '#04121C', '.3')], False) + '</defs>')


def sky(k, wl=250):
    g = rect(0, 0, 1000, wl, f'url(#hfs{k})') + ''.join(path(f'M{x} {y} q3 -9 12 -8 q4 -12 17 -9 q9 -6 18 3 q12 -4 17 6 q6 1 6 8 Z', '#FFFFFF', 'fill-opacity=".62"') for x, y in ((90, 60), (246, 40), (790, 52), (905, 78)))
    return g + path(f'M0 {wl} V{wl - 10} C60 {wl - 16} 90 {wl - 24} 150 {wl - 20} C230 {wl - 14} 250 {wl - 6} 330 {wl - 4} H700 C760 {wl - 6} 800 {wl - 22} 860 {wl - 20} C930 {wl - 18} 950 {wl - 10} 1000 {wl - 12} V{wl} Z', '#7FA0AE', 'fill-opacity=".55"') + rect(0, wl, 1000, 340 - wl, f'url(#hfw{k})')


def car(x, y, c, s=1):
    """a car seen from the side; (x, y): the ground under its rear bumper, 47 units long"""
    return path(f'M{F(x)} {F(y - 4)} v-5 q1 -3 6 -3.500 l7 -6 h15 l8 6.500 q9 .5 10 3.500 v5 Z', c, SK) + path(f'M{F(x + 9)} {F(y - 12.5)} l5 -4 h6 v4 Z M{F(x + 22)} {F(y - 16.5)} h5 l5 4 h-10 Z', '#22323D') + ''.join(circ(x + d, y - 4, 4, INK) + circ(x + d, y - 4, 1.6, STEEL) for d in (10, 36))


def tidy(g):
    """whole numbers for the places, no spare spaces: half the download, and no difference to see"""
    n = lambda m: m.group(0) if abs(float(m.group(0))) < 12 else str(round(float(m.group(0))))
    g = re.sub(r' (?:d|x|y|x1|x2|y1|y2|cx|cy|width|height)="[^"]*"', lambda a: re.sub(r'-?\d+\.\d+', n, a.group(0)), g)
    g = re.sub(r'(?<=[\d ])-?\d+\.\d{3,}', lambda m: F(float(m.group(0))), g)
    return re.sub(r'\s+>', '>', re.sub(r' {2,}', ' ', g))


def use(i, x, y=0, c=''):
    return f'<use href="#{i}" x="{F(x)}" y="{F(y)}"' + (f' fill="{c}"' if c else '') + '></use>'


def truck(x, y, c):
    return rect(x, y - 38, 96, 31, c, 2, SK) + line(f'M{F(x + 24)} {F(y - 38)} v31 M{F(x + 48)} {F(y - 38)} v31 M{F(x + 72)} {F(y - 38)} v31', N, .8, 'stroke-opacity=".3"') + rect(x + 2, y - 8, 120, 4, DARK) + path(f'M{F(x + 100)} {F(y - 6)} v-29 h14 q6 1 8 15 v14 Z', W, SK) + path(f'M{F(x + 108)} {F(y - 31)} h6 q3 1 5 10 h-11 Z', '#22323D') + ''.join(circ(x + d, y - 4.5, 4.5, INK) + circ(x + d, y - 4.5, 1.8, STEEL) for d in (10, 21, 88, 114))


def row(x0, x1, y0, y1, step, w, c, more=''):
    """upright bars, step apart, as one dashed line: far smaller than a line for each"""
    return f'<path d="M{F(x0)} {F((y0 + y1) / 2)} H{F(x1)}" fill="none" stroke="{c}" stroke-width="{F(abs(y1 - y0))}" stroke-dasharray="{w} {step - w:g}" {more}></path>'


def rail(x0, x1, y, h=11, step=11):
    return line(f'M{F(x0)} {F(y - h)} H{F(x1)} M{F(x0)} {F(y - h / 2)} H{F(x1)}', W, 1.5) + row(x0, x1, y - h, y, step, 1.5, W) + line(f'M{F(x0)} {F(y - h - .8)} H{F(x1)}', N, .7)


def person(x, y, c):
    return line(f'M{F(x - 1.5)} {F(y)} v-8 M{F(x + 1.5)} {F(y)} v-8', '#33424D', 2.2) + rect(x - 3, y - 15, 6, 8, c, 2) + circ(x, y - 17.5, 2.6, '#C99A74')


def dbox(x0, x1, z0, z1, c, r=2, more=SK):
    return rect(X(x0), Y(z1), 11 * (x1 - x0), 11 * (z1 - z0), c, r, more)


def side():
    k = 'S'; g = sky(k)
    L = [(aft(z), z) for z in [DECK * i / 7 for i in range(7, -1, -1)]]; hull = 'M' + ' L'.join(f'{F(X(x))} {F(Y(z))}' for x, z in L) + ' L' + ' L'.join(f'{F(X(82 - x))} {F(Y(z))}' for x, z in L[::-1]) + ' Z'
    # thrusters first, so the hull covers their stems
    for s, x in ((1, 9), (-1, 73)):
        px = X(x); py = Y(1.05); g += path(f'M{px - 7} {Y(3)} L{px - 5} {py - 4} H{px + 5} L{px + 7} {Y(3)} Z', DARK, SK) + path(f'M{F(px - 15)} {F(py)} Q{px - 13} {F(py - 7)} {px} {F(py - 7)} Q{px + 13} {F(py - 7)} {px + 15} {F(py)} Q{px + 13} {F(py + 7)} {px} {F(py + 7)} Q{px - 13} {F(py + 7)} {px - 15} {F(py)} Z', '#4A5A66', SK)
        q = px - 17 * s; g += '<g data-screw="1">' + ''.join(path(f'M{F(q - 2)} {F(py)} C{F(q - 6)} {F(py + 5 * d)} {F(q - 5)} {F(py + 10 * d)} {F(q)} {F(py + 11 * d)} C{F(q + 5)} {F(py + 9 * d)} {F(q + 5)} {F(py + 4 * d)} {F(q + 2)} {F(py)} Z', '#C9A34E', f'class="sk-sprop" style="transform-origin:{F(q)}px {F(py)}px" stroke="{N}" stroke-width="1"') for d in (1, -1)) + '</g>' + circ(q, py, 2.6, '#C9A34E', SK)
    g += f'<clipPath id="hfc{k}"><path d="{hull}"></path></clipPath><g clip-path="url(#hfc{k})">' + rect(0, 200, 1000, 50, f'url(#hfh{k})') + rect(0, 250, 1000, 60, '#5A2E22') + rect(0, 247, 1000, 4, W)
    # the rooms below the vehicle deck, cut open
    g += rect(X(13), Y(5.1), 11 * 56, 11 * 4.2, '#DDE4E6', 0, SK) + rect(X(13), Y(.95), 11 * 56, 10, '#8FB4C6', 0, SK) + row(X(15), X(68), Y(.95), Y(.05), 33, 1, N, 'stroke-opacity=".5"')
    g += ''.join(rect(X(a), Y(5.1), 11 * (b - a), 46, c) for a, b, c in ((22, 35, '#F1E7C9'), (45, 59, '#E6DDCB'))) + '</g>'
    g += ''.join(row(X(a), X(b), Y(5.1), Y(.95), 26, 2, '#A9B4BA') for a, b in ((15.2, 21), (37.5, 44), (61.5, 67))) + line(''.join(f'M{X(x)} {F(Y(5.1))} V{F(Y(.95))} ' for x in (22, 35, 45, 59)), N, 2)
    g += '<defs><g id="hfb">' + rect(0, Y(4.5), 17, 36, '#33424D', 2, SK) + ''.join(rect(2, Y(4.3) + j * 6.6, 13, 4.6, '#4E6E82', 1) for j in range(5)) + '</g><g id="hfc">' + car(0, 0, '').replace(' fill=""', '', 1) + '</g></defs>' + ''.join(use('hfb', X(23 + i * 1.95)) for i in range(6))   # battery racks
    g += line(f'M{X(23)} {F(Y(4.8))} H{X(34.4)}', RED, 2)
    a = 0; g += '<defs><g id="hfg">' + (rect(a, Y(1.35), 58, 4, DARK) + rect(a + 2, Y(3.1), 32, 19, '#5E7F6A', 2, SK) + ''.join(rect(a + 5 + i * 7, Y(3.55), 5, 5.5, '#A9B4BA', 1, f'stroke="{N}" stroke-width=".8"') for i in range(4)) + rect(a + 35, Y(2.9), 21, 16.5, BLUE, 5, SK) + line(f'M{a + 41} {F(Y(2.7))} v12 M{a + 46} {F(Y(2.7))} v12 M{a + 51} {F(Y(2.7))} v12', W, 1, 'stroke-opacity=".5"') + tube(f'M{a + 6} {F(Y(3.7))} V{F(Y(4.4))} H{a + 30} V{F(Y(5.1))}', 3)) + '</g></defs>' + use('hfg', X(46.4)) + use('hfg', X(52.8))   # backup generators
    for s, x in ((1, 9), (-1, 73)):                                             # the electric motors above the thrusters
        a = X(x); g += rect(a - 24, Y(5.1), 48, 20, '#DDE4E6', 2, SK) + rect(a - 11, Y(4.95), 22, 13, BLUE, 3, SK) + line(f'M{a - 6} {F(Y(4.8))} v9 M{a} {F(Y(4.8))} v9 M{a + 6} {F(Y(4.8))} v9', W, 1, 'stroke-opacity=".55"') + rect(a - 14, Y(3.72), 28, 5, DARK, 1, SK)
    g += path(hull, 'none', f'stroke="{N}" stroke-width="2.2" stroke-linejoin="round"') + line(f'M{X(17)} {F(Y(.05))} H{X(65)}', '#FFFFFF', 1, 'stroke-opacity=".25"')
    # the vehicle deck, open at both ends; the near side is taken away in the middle
    g += dbox(4, 78, 5.4, 10.4, '#C6CFD2', 0) + rect(X(4), Y(10.4), 814, 12, '#04121C', 0, 'fill-opacity=".16"') + ''.join(rect(X(x), Y(9.4), 37, 26, '#A9D0DE', 6, f'stroke="{N}" stroke-opacity=".5" stroke-width="1"') for x in range(14, 68, 6))
    g += row(X(18), X(67), Y(5.4), Y(10.4), 66, 3, '#8E9CA5')
    y = Y(5.4); g += truck(X(23), y, W) + truck(X(48), y, GOLD) + ''.join(use('hfc', X(x), y, CARS[i % 7]) for i, x in enumerate((13, 17.8, 36, 40.8, 60.6, 65)))
    g += person(X(35), y, RED) + person(X(46.6), y, BLUE)
    for a, b in ((4, 12.2), (69.8, 78)):
        g += dbox(a, b, 5.4, 10.4, WALL, 0) + line(f'M{X(a)} {F(Y(6))} H{X(b)}', GREEN, 5) + rect(X(b) - 26 if a < 20 else X(a) + 8, Y(9.4), 20, 22, '#6F93A6', 6, SK)
    g += rect(X(5), Y(8.5), 26, 25, DARK, 3, SK) + rect(X(5) + 3, Y(8.5) + 3, 20, 19, W, 2) + ''.join(circ(X(5) + 13 + dx, Y(8.5) + 12.5 + dy, 2.2, INK) for dx, dy in ((0, -5), (5, 2), (-5, 2))) + path(f'M{X(8.75)} {F(Y(8.4))} l-6 10 h4 l-2 8 l8 -11 h-4 l3 -7 Z', GOLD, f'stroke="{N}" stroke-width="1"')
    # the ramps, folded up
    for s, x in ((1, 1), (-1, 81)):
        a, b = X(x), X(x + 2.2 * s); g += path(f'M{a} {F(Y(5.5))} L{b} {F(Y(11.4))} h{5 * s} L{a + 7 * s} {F(Y(5.5))} Z', '#8E9CA5', SK) + line(''.join(f'M{F(a + (b - a) * t)} {F(Y(5.5 + 5.9 * t))} h{6 * s} ' for t in (.15, .3, .45, .6, .75, .9)), N, 1) + line(f'M{b + 3 * s} {F(Y(11.2))} L{X(x + 5.5 * s)} {F(Y(10.6))}', DARK, 2.4) + circ(a + 3 * s, Y(5.5), 3, DARK, SK)
    # the deck above, with the lounge
    g += dbox(3, 79, 10.4, 10.75, DARK, 1) + rail(X(3.4), X(17.6), Y(10.75)) + rail(X(64.6), X(78.6), Y(10.75))
    g += dbox(18, 64, 10.75, 13.5, PALE, 3) + dbox(19, 63, 11.35, 12.95, '#24506A', 3) + row(X(22), X(62), Y(12.95), Y(11.35), 33, 3, PALE) + path(''.join(f'M{X(x)} {F(Y(12.9))} l-9 16 h6 l9 -16 Z ' for x in range(21, 63, 6)), '#FFFFFF', 'fill-opacity=".22"') + '<defs><g id="hfp">' + circ(0, Y(11.9), 2.6, '#C99A74') + '<rect x="-3.5" y="159" width="7" height="5" rx="2"></rect></g></defs>' + ''.join(use('hfp', X(x), 0, CARS[i % 7]) for i, x in enumerate((20.4, 23.4, 26.2, 30, 36.5, 41.6, 48, 53.8, 60)))
    g += line(f'M{X(18)} {F(Y(11))} H{X(64)}', GREEN, 3) + dbox(16.6, 66, 13.5, 13.78, DARK, 1)
    # rescue boat, slide and rafts at the end away from the hydrogen
    g += path(f'M{X(6.6)} {F(Y(12.3))} q4 12 14 13 h32 q9 -1 11 -13 Z', '#E8762B', SK) + rect(X(8.6), Y(13), 20, 8, '#E8762B', 3, SK) + rect(X(8.9), Y(12.9), 8, 5, '#22323D', 1) + line(f'M{X(7.6)} {F(Y(10.75))} V{F(Y(13.8))} H{X(9.2)} M{X(11.8)} {F(Y(10.75))} V{F(Y(13.8))} H{X(10.4)}', N, 4) + line(f'M{X(7.6)} {F(Y(10.75))} V{F(Y(13.8))} H{X(9.2)} M{X(11.8)} {F(Y(10.75))} V{F(Y(13.8))} H{X(10.4)}', W, 2.2)
    g += rect(X(13.4), Y(12.3), 42, 17, ORANGE_, 2, SK) + line(f'M{X(13.4) + 14} {F(Y(12.3))} v17 M{X(13.4) + 28} {F(Y(12.3))} v17', N, 1) + rect(X(13.6), Y(13), 17, 8, W, 4, SK) + rect(X(15.4), Y(13), 17, 8, W, 4, SK)
    # the fuel cell room, cut open, with its fans on the roof
    z = 13.78; g += dbox(20, 32, z, 16.6, PALE, 2, f'stroke="{N}" stroke-width="2"') + dbox(20.5, 31.5, z + .1, 16.3, '#DDEBE6', 0, SK)
    a = 0; g += '<defs><g id="hff">' + (rect(a, Y(15.9), 32, 22, W, 2, SK) + rect(a + 3, Y(15.7), 26, 10, GREEN, 1) + row(a + 4.5, a + 27, Y(15.6), Y(14.87), 3.4, 1.6, '#CFE9E0') + line(f'M{a + 4} {F(Y(14.55))} h24 M{a + 4} {F(Y(14.25))} h24', DARK, 1)) + '</g></defs>' + ''.join(use('hff', X(x)) for x in (21.3, 24.7, 28.1))
    g += line(f'M{X(20.8)} {F(Y(16.08))} H{X(31.4)}', '#2F6E92', 2) + ''.join(rect(X(x), Y(17.5), 24, 10, STEEL, 2, SK) + rect(X(x) + 4, Y(18), 16, 6, DARK, 2, SK) + line(f'M{X(x) + 3} {F(Y(17.2))} h18 M{X(x) + 3} {F(Y(16.9))} h18', N, .9) for x in (21, 24.9, 28.8))
    # the wheelhouse on its tower
    g += dbox(37.6, 44.4, z, 17, PALE, 1) + rect(X(39.2), Y(15.95), 10, 23.5, '#8E9CA5', 1, SK) + ''.join(rect(X(x), Y(15.9), 11, 8, '#24506A', 2, SK) for x in (40.9, 42.5)) + dbox(35.8, 46.2, 17, 17.3, DARK, 1)
    g += path(f'M{X(36.6)} {F(Y(17.3))} L{X(36)} {F(Y(18.2))} L{X(36.6)} {F(Y(19.7))} H{X(45.4)} L{X(46)} {F(Y(18.2))} L{X(45.4)} {F(Y(17.3))} Z', PALE, SK) + path(f'M{X(36.3)} {F(Y(18.25))} L{X(36.8)} {F(Y(19.45))} H{X(45.2)} L{X(45.7)} {F(Y(18.25))} Z', '#24506A', SK) + line(''.join(f'M{F(X(x))} {F(Y(19.45))} V{F(Y(18.25))} ' for x in (38.2, 39.6, 41, 42.4, 43.8)), PALE, 2) + dbox(35.9, 46.1, 19.7, 20, GREEN, 1)
    g += tube(f'M{X(41)} {F(Y(20))} V{F(Y(22.6))}', 4, W) + rect(X(41) - 17, Y(21.6), 34, 4, W, 1, SK) + rect(X(41) - 12, Y(22.4), 24, 3, W, 1, SK) + circ(X(44), Y(20.5), 5.5, W, SK) + line(f'M{X(38)} {F(Y(20))} V{F(Y(22.4))}', N, 1.2)
    # the hydrogen: tank, connection space, vent mast, filling station
    g += ''.join(path(f'M{X(x) - 9} {F(Y(z))} L{X(x) - 6} {F(Y(14.9))} h12 L{X(x) + 9} {F(Y(z))} Z', DARK, SK) for x in (50.8, 57.6))
    g += rect(X(48.4), Y(17.7), 127, 39.6, f'url(#hft{k})', 19, f'stroke="{N}" stroke-width="2"') + rect(X(48.4) + 7, Y(17.1), 113, 26.5, '#CFE6F1', 13, f'fill-opacity=".85" stroke="{N}" stroke-width="1.2" stroke-dasharray="5 4"')
    lx, rx, ly = X(49.3), X(59), Y(16.1); g += path(f'M{F(lx)} {F(ly)} q14 -3 28 0 t28 0 t28 0 H{F(rx)} Q{F(rx + 1)} {F(Y(14.75))} {F(rx - 10)} {F(Y(14.72))} H{F(lx + 9)} Q{F(lx - 1)} {F(Y(14.75))} {F(lx)} {F(ly)} Z', '#5FB0D6', 'fill-opacity=".75"') + f'<text x="{X(54.2)}" y="{F(Y(15.25))}" text-anchor="middle" font-family="Archivo, sans-serif" font-weight="800" font-size="12" fill="{N}">LH₂</text>'
    g += dbox(59.9, 62.6, 13.9, 17, '#C9D3DA', 2, f'stroke="{N}" stroke-width="1.8"') + rect(X(60.3), Y(16.6), 21, 26, W, 1, SK) + tube(f'M{X(60)} {F(Y(15.2))} H{X(61.2)} V{F(Y(16.2))} H{X(62)}', 2.6, BLUE) + circ(X(61.2), Y(15.2), 3.4, RED, SK) + circ(X(61.2), Y(16.1), 2.8, GOLD, SK)
    g += tube(f'M{X(62.4)} {F(Y(16.4))} H{X(64.6)} V{F(Y(22.8))}', 5, W) + rect(X(64.6) - 6, Y(23.2), 12, 5, STEEL, 2, SK) + line(f'M{X(64.6)} {F(Y(20.6))} L{X(62.6)} {F(Y(13.78))} M{X(64.6)} {F(Y(20.6))} L{X(66)} {F(Y(13.78))}', N, 1.3) + ''.join(rect(X(64.6) - 2.5, Y(q), 5, 5, GOLD) for q in (19, 21))
    g += tube(f'M{X(59.8)} {F(Y(14.3))} H{X(33)} V{F(Y(15))} H{X(32)}', 3.4, GOLD)
    g += tube(f'M{X(62.2)} {F(Y(14.4))} H{X(68)} V{F(Y(12))}', 3.4, BLUE) + dbox(66.8, 70.6, 10.75, 11.1, DARK, 0) + dbox(67.2, 70.2, 11.1, 12.6, '#C9D3DA', 2) + ''.join(circ(X(x), Y(11.85), 5, STEEL, SK) + circ(X(x), Y(11.85), 2.2, INK) for x in (68, 69.4)) + rect(X(67), Y(13.2), 38, 4, GOLD, 1, SK)
    g += rail(X(17), X(19.8), Y(z)) + rail(X(32.6), X(37), Y(z)) + rail(X(44.8), X(48), Y(z))
    for x, q in ((47.4, 16.4), (63.4, 15.3), (33.6, 16)):                        # detectors
        g += line(f'M{X(x)} {F(Y(z))} V{F(Y(q))}', N, 2.6) + rect(X(x) - 4, Y(q + .5), 8, 7, RED, 2, SK) + circ(X(x), Y(q + .5) + 3.5, 1.7, W)
    g += path(f'M0 250 H{F(X(aft(T)) - 2)} q-20 5 -60 4 T0 256 Z', '#FFFFFF', 'fill-opacity=".45"') + line(f'M{X(77)} 252 q14 3 26 0 M0 268 q20 -4 40 0 t40 0 M900 286 q20 -4 40 0 t40 0 M60 312 q20 -4 40 0 t40 0 M820 318 q20 -4 40 0 t40 0', '#FFFFFF', 2, 'stroke-opacity=".4"')
    return defs(k) + g


ORANGE_ = '#D9762B'


def end(rear):
    """from ahead (starboard on the left) or from astern (port on the left); 12 units a metre"""
    k = 'R' if rear else 'F'; s0 = -1 if rear else 1; U = lambda y: 500 + 12 * y * s0; Q = lambda z: 290.8 - 12 * z; g = sky(k)
    b = lambda y0, y1, z0, z1, c, r=2, more=SK: rect(min(U(y0), U(y1)), Q(z1), 12 * abs(y1 - y0), 12 * (z1 - z0), c, r, more)
    # from the top down: what stands furthest away first
    tank = circ(500, Q(15.9), 21.6, f'url(#hft{k})', f'stroke="{N}" stroke-width="2"') + ''.join(path(f'M{F(500 + s * 21)} {F(Q(13.8))} L{F(500 + s * 17)} {F(Q(15))} L{F(500 + s * 9)} {F(Q(14.3))} V{F(Q(13.8))} Z', DARK, SK) for s in (1, -1))
    vent = tube(f'M500 {F(Q(13.8))} V{F(Q(22.8))}', 6, W) + rect(493, Q(23.2), 14, 5.5, STEEL, 2, SK) + line(f'M500 {F(Q(20.6))} L{F(U(-1.6))} {F(Q(13.8))} M500 {F(Q(20.6))} L{F(U(1.6))} {F(Q(13.8))}', N, 1.4) + ''.join(rect(497, Q(q), 6, 5.5, GOLD) for q in (19, 21))
    mast = tube(f'M500 {F(Q(20))} V{F(Q(22.6))}', 4, W) + rect(478, Q(21.6), 44, 4, W, 1, SK) + rect(484, Q(22.4), 32, 3, W, 1, SK) + circ(U(2.6), Q(20.5), 6, W, SK) + circ(U(-3), Q(20.3), 2.6, '#3FA36B', SK) + circ(U(3.4), Q(20.2), 2.6, '#D0453A', SK)
    house = (b(-3.4, 3.4, 13.78, 17, PALE, 1) + b(-5.4, 5.4, 17, 17.3, DARK, 1) + path(f'M{F(U(-4.7))} {F(Q(17.3))} L{F(U(-5))} {F(Q(18.2))} L{F(U(-4.5))} {F(Q(19.7))} H{F(U(4.5))} L{F(U(5))} {F(Q(18.2))} L{F(U(4.7))} {F(Q(17.3))} Z', PALE, SK) + path(f'M{F(U(-4.75))} {F(Q(18.25))} L{F(U(-4.35))} {F(Q(19.45))} H{F(U(4.35))} L{F(U(4.75))} {F(Q(18.25))} Z', '#24506A', SK)
             + line(''.join(f'M{F(U(y))} {F(Q(19.45))} V{F(Q(18.25))} ' for y in (-3, -1.5, 0, 1.5, 3)), PALE, 2.2) + b(-5, 5, 19.7, 20, GREEN, 1) + mast)
    if rear:
        g += tube(f'M500 {F(Q(19))} V{F(Q(22.8))}', 6, W) + rect(493, Q(23.2), 14, 5.5, STEEL, 2, SK) + house
        g += b(-5.4, 5.4, 13.78, 16.6, PALE, 2, f'stroke="{N}" stroke-width="1.8"') + ''.join(b(y, y + 2.2, 14.2, 15.9, '#8E9CA5', 1) + line(''.join(f'M{F(min(U(y), U(y + 2.2)) + 3)} {F(Q(15.7) + i * 4)} h20 ' for i in range(5)), N, 1) for y in (-4.6, 2.4)) + b(-1, 1, 13.9, 16, GREEN, 1) + f'<text x="500" y="{F(Q(14.7))}" text-anchor="middle" font-family="Archivo, sans-serif" font-weight="800" font-size="10" fill="#FFFFFF">H₂</text>'
        g += ''.join(b(y - 1, y + 1, 16.6, 17.5, STEEL, 2) + b(y - .7, y + .7, 17.5, 18, DARK, 2) for y in (-3.4, 0, 3.4))
    else:
        g += house + tank + b(-1.4, 1.4, 13.9, 17, '#C9D3DA', 2, f'stroke="{N}" stroke-width="1.8"') + b(-.9, .9, 14.1, 16.5, W, 1) + circ(500, Q(15.3), 5, RED, SK) + circ(500, Q(15.3), 1.6, W) + vent
        g += ''.join(line(f'M{F(U(y))} {F(Q(13.78))} V{F(Q(15.3))}', N, 2.8) + rect(U(y) - 4.5, Q(15.8), 9, 7.5, RED, 2, SK) + circ(U(y), Q(15.8) + 3.7, 1.8, W) for y in (3.6, -3.6))
    # the lounge and the deck in front of it
    g += b(-8.2, 8.2, 13.5, 13.78, DARK, 1) + b(-7.4, 7.4, 10.75, 13.5, PALE, 3) + b(-6.9, 6.9, 11.35, 12.95, '#24506A', 3) + line(''.join(f'M{F(U(y))} {F(Q(12.95))} V{F(Q(11.35))} ' for y in (-4.6, -2.3, 0, 2.3, 4.6)), PALE, 2.6) + rail(U(-8.2) if not rear else U(8.2), U(8.2) if not rear else U(-8.2), Q(13.78), 12, 14)
    if rear:
        for s in (1, -1):
            g += b(s * 5.2, s * 8, 10.75, 12.3, ORANGE_, 2) + b(s * 5.6, s * 7.6, 12.3, 13, W, 4)
        g += path(f'M{F(U(-5.6))} {F(Q(12.3))} q2 13 9 14 h14 q8 -1 9 -14 Z', '#E8762B', SK) + line(f'M{F(U(-5.2))} {F(Q(10.75))} V{F(Q(13.8))} H{F(U(-7))}', N, 4) + line(f'M{F(U(-5.2))} {F(Q(10.75))} V{F(Q(13.8))} H{F(U(-7))}', W, 2.2)
    else:
        g += b(-8, -5.2, 11.1, 12.6, '#C9D3DA', 2) + ''.join(circ(U(y), Q(11.85), 5.4, STEEL, SK) + circ(U(y), Q(11.85), 2.4, INK) for y in (-7.2, -6)) + b(-8.2, -5, 13, 13.4, GOLD, 1)
    # thrusters, hull, side walls, the ramp folded up
    g += ''.join(path(f'M{F(500 - 6)} {F(Q(3))} L496 {F(Q(1.05))} h8 L506 {F(Q(3))} Z', DARK, SK) for _ in (0,)) + ''.join(f'<path transform="rotate({90 * i + 25} 500 {F(Q(1.05))})" d="M498 {F(Q(1.05))} q-6 -7 0 -12 q8 1 4 12 Z" fill="#C9A34E" stroke="{N}" stroke-width="1"></path>' for i in range(4)) + circ(500, Q(1.05), 4, STEEL, SK)
    zs = [DECK * i / 10 for i in range(10, -1, -1)]; mid = lambda z: H * (1 if z >= 1.4 else 1 - 1.4 / H + math.sqrt(1.96 - (1.4 - z) ** 2) / H)
    sh = 'M' + ' L'.join(f'{F(500 - 12 * mid(z))} {F(Q(z))}' for z in zs) + ' L' + ' L'.join(f'{F(500 + 12 * mid(z))} {F(Q(z))}' for z in zs[::-1]) + ' Z'
    face = 'M' + ' L'.join(f'{F(500 - 12 * half(aft(z), z))} {F(Q(z))}' for z in zs) + ' L' + ' L'.join(f'{F(500 + 12 * half(aft(z), z))} {F(Q(z))}' for z in zs[::-1]) + ' Z'
    screw = g[g.index('<path d="M494 ' + F(Q(3))):]; g = g[:-len(screw)]
    g += f'<clipPath id="hfc{k}"><path d="{sh}"></path></clipPath><g clip-path="url(#hfc{k})">' + rect(380, 200, 240, 50, f'url(#hfh{k})') + rect(380, 250, 240, 50, '#5A2E22') + rect(380, 246, 240, 4, W) + rect(398, 200, 204, 100, f'url(#hfd{k})') + path(face, '#FFFFFF', 'fill-opacity=".09"') + '</g>' + path(face, 'none', f'stroke="{N}" stroke-opacity=".4" stroke-width="1.2"') + path(sh, 'none', f'stroke="{N}" stroke-width="2.2" stroke-linejoin="round"') + screw
    g += b(-8.5, 8.5, 5.4, 10.4, '#33424D', 1) + ''.join(b(s * 5, s * 8.5, 5.4, 10.4, WALL, 1) + b(s * 5, s * 8.5, 5.75, 6.2, GREEN, 0, '') + b(s * 5.9, s * 7.6, 7.4, 9.4, '#6F93A6', 5) for s in (1, -1)) + b(-8.6, 8.6, 10.4, 10.75, DARK, 1)
    g += b(-4.2, 4.2, 5.4, 11.4, '#8E9CA5', 2, f'stroke="{N}" stroke-width="1.8"') + line(''.join(f'M{F(U(-4))} {F(Q(z))} H{F(U(4))} ' for z in (6.4, 7.4, 8.4, 9.4, 10.4)) + ''.join(f'M{F(U(y))} {F(Q(5.5))} V{F(Q(11.3))} ' for y in (-2, 0, 2)), N, 1, 'stroke-opacity=".5"') + ''.join(path(f'M{F(U(y))} {F(Q(5.5))} l5 -7 h5 l-5 7 Z', GOLD) for y in (-3.6, -2.2, -.8, .6, 2)) + ''.join(tube(f'M{F(U(s * 4.5))} {F(Q(10.4))} V{F(Q(6))}', 3) for s in (1, -1))
    g += line('M270 262 q20 -4 40 0 t40 0 M650 266 q20 -4 40 0 t40 0 M300 306 q20 -4 40 0 t40 0 M640 312 q20 -4 40 0 t40 0', '#FFFFFF', 2, 'stroke-opacity=".35"')
    return defs(k) + g


def top():
    """from above, bow to the right, port at the top"""
    k = 'T'; g = rect(0, 0, 1000, 340, f'url(#hfw{k})') + line(''.join(f'M{x} {y} q18 -10 36 0 t36 0 ' for x, y in ((40, 40), (240, 28), (560, 36), (840, 50), (90, 306), (380, 318), (700, 304), (880, 292))), '#FFFFFF', 2, 'stroke-opacity=".22"') + path(f'M{X(1)} 150 Q20 158 0 140 V204 Q20 186 {X(1)} 194 Z', '#FFFFFF', 'fill-opacity=".28"')
    b = lambda x0, x1, y0, y1, c, r=2, more=SK: rect(X(x0), V(y1), 11 * (x1 - x0), 11 * (y1 - y0), c, r, more)
    xs = [0, .5, 1, 2, 3, 4.5, 6, 8, 10, 13, 16]; xs += [82 - x for x in xs[::-1]]; o = 'M' + ' L'.join(f'{F(X(x))} {F(V(half(x)))}' for x in xs) + ' L' + ' L'.join(f'{F(X(x))} {F(V(-half(x)))}' for x in xs[::-1]) + ' Z'
    g += path(o, '#04121C', 'fill-opacity=".24" transform="translate(8 11)"') + path(o, '#7E8F88', f'stroke="{N}" stroke-width="2.2"')
    for s, x in ((1, 1), (-1, 81)):                                             # ramps
        a, c = sorted((x, x + 2.7 * s)); g += b(a, c, -4.2, 4.2, '#8E9CA5', 1) + line(''.join(f'M{F(X(a))} {F(V(y))} H{F(X(c))} ' for y in (-3, -1.5, 0, 1.5, 3)), N, 1, 'stroke-opacity=".5"')
    # deck above the vehicles
    d = lambda x: half(x) + .05; ys = [3, 4.5, 6, 8, 10, 13, 16, 66, 69, 72, 74, 76, 77.5, 79]; o = 'M' + ' L'.join(f'{F(X(x))} {F(V(d(x)))}' for x in ys) + ' L' + ' L'.join(f'{F(X(x))} {F(V(-d(x)))}' for x in ys[::-1]) + ' Z'
    g += path(o, '#9FAFA8', f'stroke="{N}" stroke-width="1.8"') + path(o, 'none', f'stroke="{W}" stroke-width="1.4" transform="translate(4.100 1.720) scale(.99)"')
    g += path(f'M{X(6.6)} {F(V(-6.3))} q-3 10 0 20 h40 q14 -2 20 -10 q-6 -8 -20 -10 Z', '#E8762B', SK) + b(8.2, 10, -7.8, -6.6, '#22323D', 2) + ''.join(b(13.4, 17.2, s * 6.6 - 1.4, s * 6.6 + 1.4, ORANGE_, 2) + line(f'M{F(X(14.7))} {F(V(s * 6.6 - 1.4))} v-31 M{F(X(16))} {F(V(s * 6.6 - 1.4))} v-31', N, 1) + b(10.8 if s > 0 else 14, 12.8 if s > 0 else 16.6, s * 6.6 - .6, s * 6.6 + .6, W, 6) for s in (1, -1))
    # top deck
    g += rect(X(16.6) + 5, V(8.2) + 7, 543, 180, '#04121C', 4, 'fill-opacity=".2"') + b(16.6, 66, -8.2, 8.2, '#C9D0CC', 3, f'stroke="{N}" stroke-width="1.8"') + rect(X(16.6) + 4, V(8.2) + 4, 535, 172, 'none', 2, f'stroke="{W}" stroke-width="1.6"')
    g += ''.join(b(x, x + 2.6, y, y + .7, '#4E8FB3', 1, f'stroke="{N}" stroke-width=".7"') for x in (33.4, 37.6, 41.8) for y in (5.4, 6.8, -6.1, -7.5))
    # fuel cell room and its fans
    g += rect(X(20) + 5, V(5.4) + 7, 132, 119, '#04121C', 2, 'fill-opacity=".22"') + b(20, 32, -5.4, 5.4, PALE, 2) + line(f'M{X(20) + 4} {F(V(5.4) + 4)} h124 v111 h-124 Z', '#B9C3C8', 1)
    for x in (22.1, 26, 29.9):
        for y in (-3.4, 0, 3.4):
            g += rect(X(x) - 12, V(y) - 12, 24, 24, STEEL, 3, SK) + circ(X(x), V(y), 9, DARK, SK) + line(f'M{X(x) - 6} {F(V(y) - 4)} L{X(x) + 6} {F(V(y) + 4)} M{X(x) - 4} {F(V(y) + 6)} L{X(x) + 4} {F(V(y) - 6)}', '#C9D3DA', 2)
    # hydrogen
    g += tube(f'M{X(60)} {F(V(-2.6))} H{X(33)} V{F(V(-1.8))} H{X(32)}', 3.4, GOLD) + tube(f'M{X(61.2)} {F(V(-1.6))} V{F(V(-6.4))} H{X(68)}', 3.4, BLUE)
    g += rect(X(48.4) + 5, V(1.8) + 8, 127, 39.6, '#04121C', 19, 'fill-opacity=".25"') + ''.join(b(x - .5, x + .5, -2.3, 2.3, DARK, 1) for x in (50.8, 57.6)) + rect(X(48.4), V(1.8), 127, 39.6, f'url(#hft{k})', 19, f'stroke="{N}" stroke-width="2"') + line(f'M{X(50.8)} {F(V(1.8))} v39 M{X(57.6)} {F(V(1.8))} v39', DARK, 3) + b(59.9, 62.6, -1.7, 1.7, '#C9D3DA', 2, f'stroke="{N}" stroke-width="1.8"') + line(f'M{X(60.5)} {F(V(1.1))} h17 v24 h-17 Z', N, 1, 'stroke-opacity=".5"')
    g += circ(X(64.6) + 4, V(0) + 5, 7, '#04121C', 'fill-opacity=".25"') + tube(f'M{X(62.6)} {F(V(0))} H{X(64.6)}', 5, W) + circ(X(64.6), V(0), 7, W, SK) + circ(X(64.6), V(0), 3.6, INK)
    g += b(67.2, 70.2, -8, -5.2, '#C9D3DA', 2) + ''.join(circ(X(x), V(-7.6), 5, STEEL, SK) + circ(X(x), V(-7.6), 2.2, INK) for x in (68, 69.4)) + line(f'M{X(67.2)} {F(V(-5.2))} h33', GOLD, 4)
    for x, y in ((47.4, 3.2), (63.4, 3.2), (33.6, 4.2), (63.4, -3.4)):
        g += rect(X(x) - 5, V(y) - 5, 10, 10, RED, 2, SK) + circ(X(x), V(y), 2.2, W)
    # wheelhouse
    g += rect(X(35.8) + 7, V(5.4) + 10, 114, 119, '#04121C', 4, 'fill-opacity=".25"') + b(35.8, 46.2, -5.4, 5.4, '#B9C3C8', 3) + b(36, 46, -5, 5, '#24506A', 5) + b(36.8, 45.2, -4.4, 4.4, GREEN, 3) + line(f'M{X(37.4)} {F(V(3.9))} H{X(44.6)}', '#FFFFFF', 2, 'stroke-opacity=".3"') + b(40.7, 41.3, -2, 2, W, 1) + circ(X(41), V(0), 4, W, SK) + circ(X(44), V(2.6), 7, W, SK) + circ(X(44) - 2, V(2.6) - 2, 2, '#FFFFFF')
    return defs(k) + g


NAMES = ['Liquid hydrogen tank', 'Tank connection space', 'Hydrogen vent mast', 'Hydrogen filling station', 'Fuel cell room', 'Fans of the fuel cell room', 'Battery room', 'Charging socket', 'Electric motors', 'Turning thrusters',
         'Backup generators', 'Open vehicle deck', 'Ramps at both ends', 'Passenger lounge', 'Wheelhouse for both directions', 'Evacuation slides and rafts', 'Rescue boat', 'Gas and flame detectors']
TEXT = [
    'Holds about 4 tonnes of hydrogen as a liquid, at about −253 °C. It is a tank inside a tank: the vacuum between the two walls keeps the heat out, as in a vacuum flask. It stands on the top deck, in the open air, so leaked hydrogen can rise and blow away.',
    'A gastight room at the end of the tank, for the valves and the equipment that warms the liquid until it is a gas. If something leaks here, it stays in this room and does not reach the rest of the ship.',
    'If the pressure in the tank gets too high, hydrogen leaves through this tall pipe. It comes out high above the people, away from doors and air intakes. The height is checked with calculations, also for the case that the gas catches fire.',
    'Here the hose from a tank truck or a filling tower on the quay is connected. The station is on open deck, because a small leak can then blow away.',
    'Fuel cells make electricity from hydrogen and oxygen from the air, without burning. Only water and heat remain. They like a steady load, so the batteries take the peaks.',
    'Hydrogen is the lightest gas and collects under a ceiling. These fans keep blowing fresh air through the room and take the air out at the top.',
    'Big battery packs help when the ferry speeds up, brakes or moors, and are filled again when little power is needed. They stand in their own room, with cooling and their own fire protection.',
    'At the quay a charging tower plugs in here and fills the batteries while cars drive on and off.',
    'An electric motor above each thruster turns its propeller. The electricity comes from the fuel cells, the batteries or the backup generators.',
    'One under each end of the ship. They turn all the way round, so they push and steer at the same time. The ferry needs no rudder.',
    'Diesel generators for when there is no hydrogen or a fuel cell stands still. So the ferry can always reach a quay.',
    'Cars and trucks drive on at one end and off at the other. Nobody has to turn round or drive backwards. The open ends and sides let in plenty of fresh air.',
    'The ramp at the front goes down onto the quay, the other stays up. On the way back they change roles.',
    'Seats with a view for the passengers, between the vehicle deck and the hydrogen on the roof.',
    'It stands in the middle and has windows all round. The captain has controls for both directions and only turns to the other side for the way back.',
    'Slides unfold from the deck down to large rafts, so that everybody can leave the ship quickly. They are far from the hydrogen tank.',
    'A small, fast boat to pick up someone who fell overboard. A davit lowers it into the water.',
    'You cannot smell hydrogen, and its flame is almost invisible in daylight. So sensors keep watch: when they find gas or a flame, the valves close by themselves.']
CH = [3, 3, 3, 3, 3, 3, 13, 13, 12, 12, 3, 7, 7, 7, 13, 15, 15, 15]


def boxes():
    S = [[n, X(a), Y(d), 11 * (b - a), 11 * (d - c), [X(p), Y(q)]] for n, a, b, c, d, p, q in (
        (1, 48.4, 59.9, 13.9, 17.7, 51, 16.9), (12, 4, 78, 5.4, 10.4, 45, 8.6), (14, 18, 64, 10.75, 13.5, 28, 12.2), (2, 59.9, 62.7, 13.9, 17, 61.3, 14.7), (3, 63.7, 65.5, 13.9, 23.3, 64.6, 19.8), (4, 66.8, 70.6, 10.75, 13.3, 70, 12.9), (5, 20, 32, 13.78, 16.6, 26.2, 14.8), (6, 20.8, 31.2, 16.6, 18, 26.1, 17.4), (7, 22, 35, .95, 5.1, 28.6, 2.8),
        (8, 4.8, 7.6, 6.1, 8.7, 6.2, 7.4), (9, 6.8, 11.2, 3.4, 5.1, 9, 4.4), (10, 6.2, 10.6, 0, 3.2, 9.3, 1), (11, 45, 59, .95, 5.1, 52, 2.4), (13, .6, 4, 5.4, 11.5, 2.4, 8.8), (15, 35.8, 46.2, 17, 20, 41, 18.8), (16, 13.3, 17.4, 10.75, 13.1, 15.3, 11.6), (17, 6.5, 12.2, 10.75, 13.9, 8.2, 11.6),
        (18, 46.8, 48, 13.9, 17, 47.4, 16.7))]
    def ev(s0, rows):
        o = []
        for n, y0, y1, z0, z1, dy, dz in rows:
            a, c = sorted((500 + 12 * y0 * s0, 500 + 12 * y1 * s0)); o.append([n, a, 290.8 - 12 * z1, c - a, 12 * (z1 - z0), [500 + 12 * dy * s0, 290.8 - 12 * dz]])
        return o
    fr = ev(1, ((14, -7.4, 7.4, 10.75, 13.5, 3.4, 12.2), (15, -5.4, 5.4, 17, 20, 3, 18.8), (1, -1.8, 1.8, 13.9, 17.7, 1.62, 16.6), (2, -1.4, 1.4, 13.9, 17, -.7, 14.6), (3, -.6, .6, 17.7, 23.3, 0, 21.6), (4, -8.2, -5, 10.75, 13.4, -6.6, 12.8), (10, -1.2, 1.2, 0, 2.4, 0, 1), (12, -8.5, -4.3, 5.4, 10.4, -6.8, 8.3), (13, -4.2, 4.2, 5.4, 11.4, 0, 8.8), (18, 3.1, 4.1, 13.9, 15.9, 3.6, 15.5), (18, -4.1, -3.1, 13.9, 15.9, -3.6, 15.5)))
    re_ = ev(-1, ((14, -7.4, 7.4, 10.75, 13.5, 0, 12.4), (15, -5.4, 5.4, 18, 20, 3, 18.8), (5, -5.4, 5.4, 13.78, 16.6, 1.6, 15.2), (6, -4.5, 4.5, 16.6, 18, 0, 17.3), (3, -.6, .6, 22.6, 23.3, 0, 23), (10, -1.2, 1.2, 0, 2.4, 0, 1), (12, 4.3, 8.5, 5.4, 10.4, 6.8, 8.3), (13, -4.2, 4.2, 5.4, 11.4, 0, 8.8), (16, 5.2, 8, 10.75, 13, 6.6, 11.6), (17, -8.2, -5.1, 10.9, 13.9, -6.6, 11.8)))
    tp = [[n, X(a), V(d), 11 * (b - a), 11 * (d - c), [X(p), V(q)]] for n, a, b, c, d, p, q in (
        (14, 16.6, 66, -8.2, 8.2, 39.5, 6.7), (12, 72, 79, -5.6, 5.6, 74.6, 1.6), (13, .8, 3.9, -4.2, 4.2, 2.3, 0), (13, 78.1, 81.2, -4.2, 4.2, 79.7, 0), (5, 20, 32, -5.4, 5.4, 20.9, 1.7), (6, 21, 31, -4.5, 4.5, 26, 0), (15, 35.8, 46.2, -5.4, 5.4, 38.6, 0), (1, 48.4, 59.9, -1.8, 1.8, 54.2, 0), (2, 59.9, 62.7, -1.7, 1.7, 61.2, .2), (3, 63.8, 65.4, -.8, .8, 64.6, .1), (4, 67, 70.4, -8.2, -5, 68.7, -6.2), (16, 13.3, 17.3, 5.2, 8, 15.3, 6.6), (17, 6.4, 12.2, -8.2, -6.2, 10.9, -7.2),
        (18, 46.9, 47.9, 2.7, 3.7, 47.4, 3.2), (18, 62.9, 63.9, 2.7, 3.7, 63.4, 3.2), (18, 33.1, 34.1, 3.7, 4.7, 33.6, 4.2), (18, 62.9, 63.9, -3.9, -2.9, 63.4, -3.4))]
    return S, fr, re_, tp


def install():
    s = open(P, encoding='utf-8').read(); j = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); r = lambda q: [round(v) for v in q]
    svg = {}
    for face, body in (('', side()), ('F', end(False)), ('R', end(True)), ('T', top())):
        lab = ''
        if face:                                                               # the label with the name of the view, as on every ship
            i = s.index('{{is.minehunter' + face + '}}'); q = s[i:s.index('</sc-if>', i)]; a = max(q.rfind('<g pointer-events="none"', 0, q.index('%s VIEW</text>' % {'F': 'FRONT', 'R': 'REAR', 'T': 'TOP'}[face])), 0); lab = q[a:q.index('</g>', q.index(' VIEW</text>')) + 4]
        svg[face] = f'<svg {"class=" + chr(34) + "sk-turn" + chr(34) + " " if face else ""}viewBox="{"220 0 560 340" if face in ("F", "R") else "0 0 1000 340"}" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">{tidy(body)}{lab}</svg>'
    s = re.sub(r'<sc-if value="\{\{is\.' + ID + r'[FRT]?\}\}".*?</sc-if>\n', '', s, flags=re.S)
    for face, g in svg.items():
        a = s.index('<sc-if value="{{is.fastcat}}"'); s = s[:a] + f'<sc-if value="{{{{is.{ID}{face}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{g}\n</sc-if>\n' + s[a:]
    S, fr, re_, tp = boxes(); view = lambda q: [[n, *r((x, y, w, h)), None, r(d)] for n, x, y, w, h, d in q]
    entry = (f"{{ id: '{ID}', /*views*/views: " + '{"front":' + j(view(fr)) + ',"rear":' + j(view(re_)) + ',"top":' + j(view(tp)) + "},/*end*/ group: 'pass', label: \"Hydrogen ferry\", title: \"Double-ended car ferry on liquid hydrogen\", kicker: \"Car ferries\",\n"
             '  intro: "This ferry crosses a fjord or a strait many times a day. Fuel cells make her electricity from liquid hydrogen, batteries help with the peaks, and both ends are alike, so she never has to turn round. This is our own design, with sizes that are typical for such ferries.",\n'
             '  facts: [["Length and width", "82 m × 17 m"], ["Room for", "about 80 cars and 290 passengers"], ["Hydrogen", "about 4 tonnes, at −253 °C"], ["Fuel cells", "about 400 kW"]],\n'
             '  list: ' + json.dumps(NAMES, ensure_ascii=False) + ',\n  spots: [\n' + ',\n'.join('  ' + j([n, CH[n - 1], *r((x, y, w, h)), TEXT[n - 1], r(d)]) for n, x, y, w, h, d in S) + '] },\n')
    s = re.sub(r"\{ id: '" + ID + r"', /\*views\*/.*?\] \},\n", '', s, flags=re.S)
    a = s.index("{ id: 'fastcat', /*views*/"); s = s[:a] + entry + s[a:]
    if ID + ': [82]' not in s:
        s = s.replace('fastcat: [100],', 'fastcat: [100], ' + ID + ': [82],', 1)
        s = s.replace("'ctv', 'fastcat'].includes(S.id)", "'ctv', 'fastcat', '" + ID + "'].includes(S.id)", 1)
        s = s.replace("S.id === 'tallship' || S.id === 'submersible', href:", "S.id === 'tallship' || S.id === 'submersible' || S.id === '" + ID + "', href: S.id === '" + ID + "' ? '#learn/energy' :", 1)
        s = s.replace("? t('Dive with the submersible') : t('How a yacht sails')", "? t('Dive with the submersible') : S.id === '" + ID + "' ? t('How clean energy on board works') : t('How a yacht sails')", 1)
    assert s.count(ID + ': [82]') == 1 and 'How clean energy on board works' in s
    open(P, 'w', encoding='utf-8').write(s)
    print({k or 'side': len(v) for k, v in svg.items()})


if __name__ == '__main__':
    install()
