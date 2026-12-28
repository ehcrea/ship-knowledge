"""The cargo ship with rotor sails: her four 2D views, her page and her 17 parts.

    python3 tools/drawings/rotorship.py      (rerun-safe; then hull3d.py, study.py for her sources, tools/build.py)

Our own design with typical sizes. x: metres forward from the stern (0 to 180), y: to port, z: up from the keel, the same numbers
as in m3d/energy.js, so the drawings and the 3D model agree. Four rotors of 24 x 4 m that can be laid down beside the hatches.
"""
from hydroferry import BLUE, GOLD, GREEN, PALE, RED, defs, rail, row, sky, use
from submersible import DARK, F, INK, N, SK, STEEL, W, circ, line, path, rect, tube
from vessel import Form, install

ID = 'rotorship'
Q = Form(180, 30, 15, 10, 19)
X = lambda x: 32 + 5.2 * x
Y = lambda z: 302 - 5.2 * z
V = lambda y: 172 - 5.2 * y
D, FX, FZ = 15, 166, 17.8
HOLDS = [45 + 23.4 * i for i in range(6)]
RX, RY, Z0, Z1 = (68.4, 115.2), 11.2, 17.6, 41.6                                  # the rotors: places, and from which height to which
BUFF, HULL, GLASS, DECKC = '#D9D2C1', '#2B5876', '#24506A', '#8A9A95'


def bx(x0, x1, z0, z1, c, r=1, more=SK):
    return rect(X(x0), Y(z1), 5.2 * (x1 - x0), 5.2 * (z1 - z0), c, r, more)


def rotor(x, r, u=5.2, y=Y, cut=False):
    """a rotor seen from the side: x is the place of its middle in the drawing, u units a metre"""
    w = 2 * u; g = path(f'M{F(x - w * .9)} {F(y(15))} L{F(x - w * .7)} {F(y(17.2))} H{F(x + w * .7)} L{F(x + w * .9)} {F(y(15))} Z', DARK, SK)
    if cut:                                                                    # the skin cut open: tower, bearing and motor
        g += rect(x - w, y(Z1), 2 * w, u * 24, '#D7E3E8', 2, SK) + path(f'M{F(x - w * .55)} {F(y(Z0))} L{F(x - w * .3)} {F(y(38))} H{F(x + w * .3)} L{F(x + w * .55)} {F(y(Z0))} Z', STEEL, SK) + line(''.join(f'M{F(x - w * .5)} {F(y(z))} L{F(x + w * .5)} {F(y(z + 3.4))} ' for z in (19, 24, 29)), N, 1, 'stroke-opacity=".45"')
        g += rect(x - w * .45, y(39.6), w * .9, u * 1.7, BLUE, 2, SK) + rect(x - w * .95, y(40.6), w * 1.9, u * .7, GOLD, 1, SK) + ''.join(rect(x + s * w * .74 - 2.5, y(19.4), 5, u * 1.3, GOLD, 1, SK) for s in (-1, 1)) + rect(x - w, y(Z1), 3, u * 24, W) + rect(x + w - 3, y(Z1), 3, u * 24, W) + rect(x - w, y(Z1), 2 * w, u * 24, 'none', 2, f'stroke="{N}" stroke-width="1.8"')
    else:
        g += rect(x - w, y(Z1), 2 * w, u * 24, f'url(#hft{r})', 2, f'stroke="{N}" stroke-width="1.8"') + rect(x - w * .35, y(Z1) + 1, w * .42, u * 24 - 2, GREEN, 0, 'fill-opacity=".85"') + rect(x + w * .72, y(Z1) + 1, w * .16, u * 24 - 2, GREEN, 0, 'fill-opacity=".85"')
    return g + rect(x - w * 1.75, y(Z1 + .7), w * 3.5, u * .7, PALE, 2, SK) + rect(x - w * 1.12, y(Z0 + .1), w * 2.24, u * .5, PALE, 1, SK)


def side():
    k = 'S'; g = sky(k); hull = Q.side(X, Y, FX, FZ)
    # propeller and rudder
    zx, zy = X(Q.ap - 1.6 * Q.e), Y(3.24); g += path(f'M{F(X(1.2))} {F(Y(.9))} L{F(X(1))} {F(Y(8.4))} H{F(X(5.2))} L{F(X(4.6))} {F(Y(.9))} Z', '#7A2E1F', SK)
    g += '<g data-screw="1">' + ''.join(path(f'M{F(zx - 2)} {F(zy)} C{F(zx - 6)} {F(zy + 6 * d)} {F(zx - 5)} {F(zy + 13 * d)} {F(zx)} {F(zy + 15 * d)} C{F(zx + 5)} {F(zy + 12 * d)} {F(zx + 5)} {F(zy + 5 * d)} {F(zx + 2)} {F(zy)} Z', '#C9A34E', f'class="sk-sprop" style="transform-origin:{F(zx)}px {F(zy)}px" stroke="{N}" stroke-width="1"') for d in (1, -1)) + '</g>'
    g += f'<clipPath id="rsc"><path d="{hull}"></path></clipPath><g clip-path="url(#rsc)">' + rect(0, 190, 1000, 60, HULL) + rect(0, 250, 1000, 60, '#5A2E22') + rect(0, 248, 1000, 3, W)
    # cut open: double bottom, engine room, methanol tank and holds
    g += bx(10, 162, 0, 1.7, '#8FB4C6', 0) + row(X(14), X(162), Y(1.7), Y(0), 24, 1, N, 'stroke-opacity=".45"') + bx(10, 31, 1.7, 14.6, '#E6DDCB', 0) + bx(162, 172, 1.7, 14.6, '#8FB4C6', 0)
    g += bx(HOLDS[0], 162, 1.7, 14.9, '#D3D8D6', 0) + '</g>' + path(hull, 'none', f'stroke="{N}" stroke-width="2.2" stroke-linejoin="round"')
    for i in range(5):                                                         # the cargo, and the sloping tanks above and below it
        a, b = X(HOLDS[i]), X(HOLDS[i + 1]); m = (a + b) / 2; t = 8.6 + (i % 2) * .9
        g += path(f'M{F(a)} {F(Y(1.7))} V{F(Y(t))} Q{F(m)} {F(Y(t + 5.4))} {F(b)} {F(Y(t))} V{F(Y(1.7))} Z', '#D9B25F' if i % 2 else '#C79A4B', f'stroke="{N}" stroke-width="1" stroke-opacity=".6"') + line(f'M{F(b)} {F(Y(1.7))} V{F(Y(14.9))}', N, 2.4)
    # the engine and its shaft
    g += tube(f'M{F(zx + 4)} {F(zy)} H{F(X(20))}', 3) + bx(19.6, 30, 2.2, 5.4, '#5C6B75', 2) + bx(20, 29.6, 5.4, 9.4, '#6C7A84', 2) + row(X(20.5), X(29.6), Y(11.2), Y(9.4), 8, 5, '#A9B4BA') + tube(f'M{F(X(20.2))} {F(Y(12))} H{F(X(29.4))}', 4, '#A9B4BA') + row(X(20.8), X(29.6), Y(4.8), Y(2.8), 8, 4, N, 'stroke-opacity=".4"')
    # the methanol tank in its cofferdam, the pump room above it
    g += bx(32, 44, 1.7, 12.2, '#F6E3A8', 0, f'stroke="{N}" stroke-width="1.8"') + line(f'M{F(X(32))} {F(Y(1.7))} V{F(Y(15))} M{F(X(44))} {F(Y(1.7))} V{F(Y(15))}', N, 2) + bx(33.4, 42.6, 3, 11, '#DCEFF2', 1, f'stroke="{N}" stroke-width="1.6"') + rect(X(33.4) + 1, Y(9.4), 46, 32.5, '#6FC0B4') + f'<text x="{F(X(38))}" y="{F(Y(5.6))}" text-anchor="middle" font-family="Archivo, sans-serif" font-weight="800" font-size="9" fill="{N}">CH₃OH</text>'
    g += bx(32, 44, 12.2, 15, '#DDEBE6', 0) + ''.join(circ(X(x), Y(13), 3.4, BLUE, SK) for x in (35, 39)) + tube(f'M{F(X(37))} {F(Y(10))} V{F(Y(13))} H{F(X(31))} V{F(Y(12))} H{F(X(29.4))}', 2, GOLD)
    # the deck: hatches, rails, the forecastle with its mast
    g += rail(X(29), X(44), Y(D), 6, 10) + ''.join(bx(HOLDS[i] + 3, HOLDS[i + 1] - 3, D, 16.6, '#5C6B75', 0) + bx(HOLDS[i] + 2.6, HOLDS[i + 1] - 2.6, 16.6, 17.3, '#3E6480', 1) for i in range(5))
    g += rail(X(167), X(178), Y(FZ), 5, 9) + tube(f'M{F(X(171))} {F(Y(FZ))} V{F(Y(27.5))}', 2.4, GOLD) + bx(168.4, 170, FZ, 19.4, DARK) + circ(X(173), Y(12.6), 3, INK) + path(f'M{F(X(173))} {F(Y(12.6))} v9 m-5 -3 q5 6 10 0', 'none', f'stroke="{INK}" stroke-width="2.4"')
    # the rotors; one drawn as if laid down
    a = X(RX[1]); g += f'<rect x="{F(a + 8)}" y="{F(Y(20.2))}" width="125" height="20.8" rx="2" fill="#FFFFFF" fill-opacity=".35" stroke="{N}" stroke-width="1.4" stroke-dasharray="5 4"></rect>' + line(f'M{F(a + 90)} {F(Y(37))} Q{F(a + 100)} {F(Y(30))} {F(a + 98)} {F(Y(23))} m-5 -7 l5 8 l6 -7', N, 1.6, 'stroke-dasharray="0"')
    g += rotor(X(RX[0]), k, cut=True) + rotor(a, k) + ''.join(tube(f'M{F(X(x) + 14)} {F(Y(15.2))} L{F(X(x) + 7)} {F(Y(18.4))}', 2.6, '#A9B4BA') for x in RX)
    g += line(f'M{F(a - 26)} {F(Y(43.6))} q26 11 52 0 m-9 -2 l9 2 l-4 8', RED, 2.2)
    # funnel, house, lifeboat, shore power
    g += path(f'M{F(X(7))} {F(Y(D))} L{F(X(7.6))} {F(Y(31))} H{F(X(12))} V{F(Y(D))} Z', GREEN, SK) + bx(7.6, 12, 29, 31.4, INK) + row(X(8.4), X(11.6), Y(32.8), Y(31.4), 6, 3, STEEL)
    for i in range(5):
        z = D + 2.8 * i; g += bx(13.6, 27, z, z + 2.8, PALE, 1) + row(X(15.4), X(26), Y(z + 2), Y(z + 1), 9, 4.6, GLASS) + bx(12.6, 27.8, z + 2.6, z + 2.9, DARK, 0, '')
    g += bx(17, 27, 29, 32, PALE, 1) + bx(17.8, 27, 30.1, 31.4, GLASS, 1) + row(X(19.6), X(27), Y(31.4), Y(30.1), 9, 1.4, PALE) + bx(16.4, 27.8, 32, 32.4, DARK, 0) + tube(f'M{F(X(22))} {F(Y(32.4))} V{F(Y(40))}', 2.6, W) + bx(19, 25, 35, 35.7, W) + bx(20, 24, 37.2, 37.8, W) + circ(X(18.6), Y(33.4), 4.4, W, SK)
    g += line(f'M{F(X(22))} {F(Y(40))} V{F(Y(41.4))} M{F(X(22) - 8)} {F(Y(41.4))} h12 M{F(X(22) + 4)} {F(Y(41.4))} l6 -4 v8 z', N, 1.8) + circ(X(22) - 8, Y(41.4), 2.4, RED, SK)
    g += line(f'M{F(X(.6))} {F(Y(15.4))} L{F(X(6.6))} {F(Y(20.4))} M{F(X(5.6))} {F(Y(15))} V{F(Y(19.4))}', DARK, 2.4) + f'<g transform="rotate(-38 {F(X(3.4))} {F(Y(19.6))})">' + rect(X(3.4) - 18, Y(19.6) - 6, 36, 12, '#E8762B', 6, SK) + rect(X(3.4) - 14, Y(19.6) - 3, 5, 4, '#22323D', 1) + '</g>'
    g += bx(28.6, 31.2, D, 17.8, PALE) + circ(X(29.9), Y(16.4), 4.4, DARK, SK) + circ(X(29.9), Y(16.4), 1.6, GOLD) + path(f'M{F(X(29.9) + 1)} {F(Y(20.6))} l-5 8 h4 l-2 6 l7 -9 h-4 l3 -5 Z', GOLD, f'stroke="{N}" stroke-width="1"')
    # filling station and vent mast
    g += bx(38.6, 43.4, D, 15.5, DARK, 0) + bx(39.2, 42.8, 15.5, 17.2, '#C9D3DA', 1) + ''.join(circ(X(x), Y(16.3), 2.8, STEEL, SK) for x in (40, 42)) + tube(f'M{F(X(35))} {F(Y(D))} V{F(Y(24.6))}', 3, W) + bx(34, 36, 24.6, 25.4, STEEL)
    g += path(f'M0 250 H{F(X(6))} q-20 4 -60 3 Z', '#FFFFFF', 'fill-opacity=".45"') + line('M0 268 q20 -4 40 0 t40 0 M930 262 q14 3 26 0 M900 292 q20 -4 40 0 t40 0 M60 318 q20 -4 40 0 t40 0 M820 324 q20 -4 40 0 t40 0', '#FFFFFF', 2, 'stroke-opacity=".4"')
    return defs(k) + g


def end(rear):
    k = 'R' if rear else 'F'; s0 = -1 if rear else 1; U = lambda y: 500 + 7 * y * s0; q = lambda z: 320 - 7 * z; g = sky(k)
    b = lambda y0, y1, z0, z1, c, r=2, more=SK: rect(min(U(y0), U(y1)), q(z1), 7 * abs(y1 - y0), 7 * (z1 - z0), c, r, more)
    rot = ''.join(rotor(500 + s * 7 * RY, k, 7, q) for s in (1, -1))
    house = b(-15.2, 15.2, 28.9, 29.3, DARK, 1) + ''.join(b(-11, 11, D + 2.8 * i, D + 2.8 * i + 2.8, PALE, 1) + row(U(-9.6 * s0), U(9.8 * s0), q(D + 2.8 * i + 2), q(D + 2.8 * i + 1), 14, 6, GLASS) for i in range(5)) + ''.join(b(s * 8.2, s * 15.2, 29.3, 30.4, PALE, 1) for s in (1, -1)) + b(-8.2, 8.2, 29.2, 32, PALE, 2) + b(-7.6, 7.6, 30.1, 31.4, GLASS, 1) + row(U(-5.6 * s0), U(7 * s0), q(31.4), q(30.1), 14, 1.8, PALE) + b(-8.8, 8.8, 32, 32.4, DARK, 0)
    house += tube(f'M500 {F(q(32.4))} V{F(q(40))}', 3, W) + b(-2.6, 2.6, 35, 35.7, W) + b(-1.8, 1.8, 37.2, 37.8, W) + circ(U(5), q(33.5), 6, W, SK) + line(f'M500 {F(q(40))} V{F(q(41.4))} m-7 0 h14', N, 1.8) + circ(493, q(41.4), 2.6, RED, SK) + circ(507, q(41.4), 2.6, RED, SK)
    boat = b(-2.6, 2.6, 19.8, 21, DARK, 0) + b(-1.4, 1.4, 16.4, 20.4, '#E8762B', 9) + b(-.8, .8, 18.4, 19.2, '#22323D', 1) + ''.join(line(f'M{F(U(s * 1.9))} {F(q(15))} V{F(q(20.6))}', DARK, 3) for s in (1, -1))
    prop = ''.join(f'<g transform="rotate({a} 500 {F(q(3.24))})">' + path(f'M500 {F(q(3.24))} q-8 -10 -2 -19 q9 5 2 19 Z', '#C9A34E', f'stroke="{N}" stroke-width="1"') + '</g>' for a in (0, 72, 144, 216, 288)) + circ(500, q(3.24), 3.4, '#C9A34E', SK)
    if rear:
        g += rot + house + b(-2.4, 2.4, D, 31, GREEN, 3) + b(-2.4, 2.4, 29, 31.4, INK, 2) + boat
        hull = f'M{F(U(12.9))} {F(q(15))} L{F(U(12.9))} {F(q(11.6))} Q{F(U(11.6))} {F(q(9.2))} {F(U(6))} {F(q(8.4))} H{F(U(-6))} Q{F(U(-11.6))} {F(q(9.2))} {F(U(-12.9))} {F(q(11.6))} V{F(q(15))} Z'
        full = f'M{F(U(15))} {F(q(15))} V{F(q(1.8))} Q{F(U(15))} {F(q(0))} {F(U(13))} {F(q(0))} H{F(U(-13))} Q{F(U(-15))} {F(q(0))} {F(U(-15))} {F(q(1.8))} V{F(q(15))} Z'
        g += f'<clipPath id="rsr"><path d="{full}"></path></clipPath><g clip-path="url(#rsr)">' + rect(300, 200, 400, 50, HULL) + rect(300, 250, 400, 80, '#5A2E22') + rect(300, 247, 400, 4, W) + path(f'M{F(U(12.9))} {F(q(11))} Q{F(U(6))} {F(q(6))} {F(U(1))} {F(q(.4))} H{F(U(-1))} Q{F(U(-6))} {F(q(6))} {F(U(-12.9))} {F(q(11))} Z', '#04121C', 'fill-opacity=".28"') + '</g>' + path(full, 'none', f'stroke="{N}" stroke-width="2.2"') + path(hull, HULL, SK) + b(-.45, .45, .7, 8.6, '#7A2E1F', 1) + prop + rail(min(U(12.6), U(-12.6)), max(U(12.6), U(-12.6)), q(15), 8, 14)
        g += ''.join(b(s * 11.7, s * 13.9, 15, 17.8, PALE) + circ(U(s * 12.8), q(16.4), 5, DARK, SK) + circ(U(s * 12.8), q(16.4), 2, GOLD) for s in (1, -1))
    else:
        g += house + rot + tube(f'M500 {F(q(FZ))} V{F(q(27.5))}', 3, GOLD) + b(-1, 1, 25, 25.4, STEEL)
        full = f'M{F(U(-15))} {F(q(15))} V{F(q(1.8))} Q{F(U(-15))} {F(q(0))} {F(U(-13))} {F(q(0))} H{F(U(13))} Q{F(U(15))} {F(q(0))} {F(U(15))} {F(q(1.8))} V{F(q(15))} Q{F(U(14))} {F(q(17))} {F(U(10.4))} {F(q(18.6))} Q500 {F(q(19.2))} {F(U(-10.4))} {F(q(18.6))} Q{F(U(-14))} {F(q(17))} {F(U(-15))} {F(q(15))} Z'
        g += f'<clipPath id="rsf"><path d="{full}"></path></clipPath><g clip-path="url(#rsf)">' + rect(300, 180, 400, 70, HULL) + rect(300, 250, 400, 80, '#5A2E22') + rect(300, 247, 400, 4, W) + ''.join(path(f'M500 {F(q(18.8))} Q{F(500 + s * 40)} {F(q(15))} {F(500 + s * 36)} {F(q(9))} Q{F(500 + s * 30)} {F(q(3))} {F(500 + s * 18)} {F(q(0))} H500 Z', '#FFFFFF', 'fill-opacity=".1"') for s in (1, -1)) + '</g>' + path(full, 'none', f'stroke="{N}" stroke-width="2.2"') + line(f'M500 {F(q(18.9))} V{F(q(7.5))}', N, 1.4, 'stroke-opacity=".6"') + f'<ellipse cx="500" cy="{F(q(4))}" rx="19" ry="25" fill="#7A3D2C" stroke="{N}" stroke-width="1.4"></ellipse>' + ''.join(circ(U(s * 7), q(12.6), 5, INK) + line(f'M{F(U(s * 7))} {F(q(12.6))} v13 m-7 -4 q7 8 14 0', INK, 3) for s in (1, -1))
    return defs(k) + g + line('M240 266 q16 -4 32 0 t32 0 M690 262 q16 -4 32 0 t32 0 M250 316 q16 -4 32 0 M700 320 q16 -4 32 0', '#FFFFFF', 2, 'stroke-opacity=".4"')


def top():
    k = 'T'; g = rect(0, 0, 1000, 340, f'url(#hfw{k})') + path(f'M{F(X(0))} 150 Q0 120 0 90 V254 Q0 224 {F(X(0))} 194 Z', '#FFFFFF', 'fill-opacity=".2"')
    o = Q.plan(X, V, 0, 179.8, 16.5); g += f'<g transform="translate(6 9)">' + path(o, '#04121C', 'fill-opacity=".28"') + '</g>' + path(o, DECKC, f'stroke="{N}" stroke-width="2.2" stroke-linejoin="round"') + path(Q.plan(X, V, FX, 179, 17.8, 8, .4), '#7E8F88', SK)
    for i in range(5):                                                         # hatches, each with two covers that roll to the sides
        a, b = X(HOLDS[i] + 2.6), X(HOLDS[i + 1] - 2.6); g += rect(a, V(7.7), b - a, 80, '#3E6480', 2, SK) + row(a + 6, b - 4, V(7.4), V(-7.4), 12, 1.2, '#22323D', 'stroke-opacity=".55"') + line(f'M{F(a)} 172 H{F(b)}', N, 1.6)
    for x in RX:
        for s in (1, -1):
            c, d = X(x), V(s * RY); g += rect(c + 8, d - 10.4, 124, 20.8, '#FFFFFF', 2, f'fill-opacity=".3" stroke="{N}" stroke-width="1.2" stroke-dasharray="5 4"') + rect(c - 13, d - 11, 26, 22, DARK, 2, SK) + circ(c + 5, d + 6, 18.2, '#04121C', 'fill-opacity=".25"') + circ(c, d, 18.2, PALE, SK) + circ(c, d, 10.4, 'none', f'stroke="{GREEN}" stroke-width="2.4"') + line(f'M{F(c - 13)} {F(d)} h26 M{F(c)} {F(d - 13)} v26', N, 1, 'stroke-opacity=".4"')
    # house, bridge wings, funnel, lifeboat
    g += rect(X(12.6), V(11.8), 79, 122.7, '#D5D2C8', 2, SK) + rect(X(23.6), V(15.2), 22, 158, PALE, 2, SK) + rect(X(16.4), V(8.8), 59, 91.5, PALE, 2, SK) + rect(X(17), V(8.2), 52, 85, '#E9E6DC', 2) + rect(X(27), V(7.6), 4.5, 79, GLASS, 1) + rect(X(20.6), V(2.8), 6, 29, W, 1, SK) + circ(X(22), 172, 4, STEEL, SK) + circ(X(18.6), V(5), 5.4, W, SK) + line(f'M{F(X(22))} 172 l14 -7 m-4 -2 l5 2 l-2 5', RED, 2)
    g += rect(X(7), V(2.4), 26, 25, GREEN, 6, SK) + ''.join(circ(X(9 + d), V(y), 2.6, INK) for d, y in ((0, .9), (0, -.9), (1.8, 0))) + rect(X(0) + 1, V(1.4), 32, 14.6, '#E8762B', 7, SK) + rect(X(0) + 5, V(.9), 5, 9, '#22323D', 1)
    # shore power, filling stations with their trays, vent mast
    for s in (1, -1):
        g += rect(X(28.6), V(s * 12.8) - 6, 14, 12, PALE, 1, SK) + circ(X(29.9), V(s * 12.8), 3.6, DARK) + circ(X(29.9), V(s * 12.8), 1.4, GOLD) + rect(X(38.6), V(s * 12.6) - 9, 25, 18, DARK, 1, SK) + ''.join(tube(f'M{F(X(x))} {F(V(s * 9.8))} V{F(V(s * 14))}', 3, '#C9D3DA') for x in (40, 42))
    g += tube(f'M{F(X(41))} {F(V(9.8))} V{F(V(-9.8))}', 2.4, GOLD) + circ(X(35), V(6), 5, W, SK) + circ(X(35), V(6), 2, INK) + rect(X(33), V(-3), 16, 16, '#DDEBE6', 2, SK)
    g += ''.join(rect(X(172) - 6, V(s * 2.4) - 5, 14, 10, '#5C6B75', 2, SK) + line(f'M{F(X(173.5))} {F(V(s * 2.4))} L{F(X(176))} {F(V(s * 3))}', INK, 2) for s in (1, -1)) + circ(X(169.6), 172, 4, GOLD, SK)
    return defs(k) + g + line('M60 40 q20 -8 40 0 t40 0 M300 52 q20 -8 40 0 t40 0 M700 40 q20 -8 40 0 t40 0 M180 300 q20 -8 40 0 t40 0 M620 306 q20 -8 40 0 t40 0', '#FFFFFF', 2, 'stroke-opacity=".28"')


NAMES = ['Rotor sails', 'End plates', 'Tilting feet', 'Tower and motor of the rotor', 'Wind sensor', 'Wheelhouse with rotor control', 'Methanol tank', 'Empty safety space round the tank', 'Methanol pump room', 'Methanol filling station', 'Tank vent mast',
         'Engine for two fuels', 'Propeller and rudder', 'Shore power connection', 'Cargo holds and hatch covers', 'Ballast tanks', 'Free-fall lifeboat']
TEXT = [
    'Four tall cylinders, 24 m high and 4 m wide, that spin. Wind that blows past a spinning cylinder pulls it to one side, at right angles to the wind. That pull helps the ship forward, so the engine can work less hard.',
    'The wide disc on top of each rotor. It stops air from slipping over the end, so the rotor pulls harder.',
    'Hydraulic cylinders in the foot lay the rotor down beside the hatches. This makes room for a low bridge, or for the cranes in port.',
    'Inside stands a steel tower that does not turn. The rotor hangs on it on bearings. An electric motor spins the rotor, up to about three turns a second. It uses far less power than the wind gives back.',
    'Measures how hard the wind blows, and from where. A computer then chooses the speed of each rotor and which way it turns. In wind from straight ahead the rotors do not help, so they stop.',
    'Screens show the officer how much each rotor pulls. The rotors hide a small part of the view, so cameras and radar help with the look-out.',
    'Methanol is liquid at normal temperatures, so it is easier to store than hydrogen. For the same energy it needs more than twice the room of oil. A gas without oxygen fills the space above it, so nothing can burn in the tank.',
    'This space, called a cofferdam, stays empty. If the tank leaks, the methanol stays in here and sensors give the alarm. It also keeps a fire next door away from the tank.',
    'The pumps that send methanol to the engine. On its way the fuel runs through a pipe inside another pipe, so a leak is caught and noticed.',
    'Here a hose brings new methanol on board, at either side of the ship. It is on open deck, so vapour can blow away, and a tray catches drops. Methanol is poisonous: the crew wears protective clothing.',
    'When the tank is filled, the gas above the methanol leaves through this mast, high above the deck and away from people.',
    'Burns methanol or oil. Methanol does not catch fire easily in this engine, so a little oil is sprayed in to light it.',
    'With help from the wind the propeller needs less power. The rotors also push the ship a little to the side; the rudder holds her on course.',
    'In port a cable from the quay is plugged in here. Then the generators can stop: no smoke and no noise beside the town.',
    'Five holds for dry cargo, such as grain. The ship has no cranes of her own: the port loads and unloads her. The rotors stand at the sides, so the hatches stay free.',
    'Sea water goes in here when the ship sails empty. It keeps her deep enough in the water, and stable.',
    'In an emergency the whole crew straps in and the boat slides off the stern into the sea, away from the ship.']


def boxes():
    S = [[n, X(a), Y(d), 5.2 * (b - a), 5.2 * (d - c), [X(p), Y(q)]] for n, a, b, c, d, p, q in (
        (1, 113, 117.4, 17.6, 41.6, 115.2, 30), (15, 45, 162, 1.7, 17.4, 103.5, 6), (16, 45, 172, 0, 1.7, 80, .8), (2, 111.6, 118.8, 41.4, 42.5, 118, 41.9), (3, 111.2, 119.2, 15, 17.6, 119.4, 15.8), (4, 66.2, 70.6, 17.6, 42.5, 68.4, 27), (5, 19.6, 24.6, 39.6, 43, 24.8, 40.8), (6, 16.4, 27.8, 29, 32.5, 24, 30.7),
        (8, 32, 44, 1.7, 12.2, 32.8, 3.4), (7, 33.4, 42.6, 3, 11, 38, 8.4), (9, 32, 44, 12.2, 15, 42, 13.4), (10, 38.4, 43.6, 15, 17.4, 41, 18), (11, 33.8, 36.2, 15, 25.6, 35, 22), (12, 19.4, 30.2, 2, 13, 24.8, 7.4), (13, .6, 9.4, .3, 8.6, 5, 3.2), (14, 28.4, 31.4, 15, 21, 30.4, 18.8), (17, 0, 6.8, 15.2, 23.2, 3.4, 19.6))]
    def ev(s0, rows):
        o = []
        for n, y0, y1, z0, z1, dy, dz in rows:
            a, c = sorted((500 + 7 * y0 * s0, 500 + 7 * y1 * s0)); o.append([n, a, 320 - 7 * z1, c - a, 7 * (z1 - z0), [500 + 7 * dy * s0, 320 - 7 * dz]])
        return o
    ro = [(1, 9.2, 13.2, 17.6, 41.6, 11.2, 34), (1, -13.2, -9.2, 17.6, 41.6, -11.2, 34), (2, 7.6, 14.8, 41.5, 42.5, 14.2, 41.9), (2, -14.8, -7.6, 41.5, 42.5, -14.2, 41.9)]
    fr = ev(1, ro + [(6, -8.2, 8.2, 29.2, 32.4, 3.6, 30.8), (5, -1.6, 1.6, 39.8, 42, 0, 41), (3, 9.2, 13.2, 15.6, 17.6, 11.2, 16.9), (3, -13.2, -9.2, 15.6, 17.6, -11.2, 16.9)])
    re_ = ev(-1, ro + [(6, -8.2, 8.2, 29.2, 32.4, 5, 30.8), (5, -1.6, 1.6, 39.8, 42, 0, 41), (17, -2.6, 2.6, 15, 21, 0, 17.4), (13, -2.9, 2.9, .3, 8.6, 0, 4.6), (14, 11.6, 14, 15, 17.8, 12.8, 16.4), (14, -14, -11.6, 15, 17.8, -12.8, 16.4)])
    tp = [[n, X(a), V(d), 5.2 * (b - a), 5.2 * (d - c), [X(p), V(q)]] for n, a, b, c, d, p, q in (
        *((15, HOLDS[i] + 2.6, HOLDS[i + 1] - 2.6, -7.7, 7.7, (HOLDS[i] + HOLDS[i + 1]) / 2, 0) for i in (0, 2, 4)), *((3, x + 2, x + 25.6, y - 2, y + 2, x + 16, y) for x in RX for y in (RY, -RY)), *((2, x - 3.5, x + 3.5, y - 3.5, y + 3.5, x, y) for x in RX for y in (RY, -RY)),
        (6, 16.4, 27.8, -8.8, 8.8, 25.4, 4), (5, 20.6, 24.8, -2, 2, 22, 0), (17, 0, 6.4, -1.5, 1.5, 3.6, 0), (14, 28.5, 31.4, 11.6, 14, 30, 12.8), (14, 28.5, 31.4, -14, -11.6, 30, -12.8), (10, 38.4, 43.6, 10.4, 14.6, 41, 12.4), (10, 38.4, 43.6, -14.6, -10.4, 41, -12.4), (11, 34, 36, 5, 7, 35, 6), (9, 32.8, 36.4, -3, .4, 34.6, -1.4))]
    return S, fr, re_, tp


if __name__ == '__main__':
    install(ID, {'': side(), 'F': end(False), 'R': end(True), 'T': top()}, boxes(), dict(
        names=NAMES, texts=TEXT, ch=[7] * 17, group='cargo', label='Rotor sail ship', title='Cargo ship with rotor sails', kicker='Bulk carriers', length=180, before='coaster', peel="'reefer', 'coaster'", lesson=['energy', 'How clean energy on board works'],
        intro='This ship carries dry cargo across the oceans. The wind helps her with four spinning rotor sails, and her engine can run on methanol. This is our own design, with sizes that are typical for such ships.',
        facts=[['Length and width', '180 m × 30 m'], ['Rotor sails', '4, each 24 m high and 4 m wide'], ['Fuel', 'methanol or oil'], ['Saved by the wind', 'about 8% of the fuel in one year, measured on a tanker with two rotors']]))
