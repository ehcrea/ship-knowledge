"""The uncrewed survey vessel: her four 2D views, her page and her 16 parts.

    python3 tools/drawings/usv.py            (rerun-safe; then hull3d.py, study.py for her sources, tools/build.py)

Our own design with typical sizes. x: metres forward from the stern (0 to 21), y: to port, z: up from the keel, the same numbers as
in m3d/energy.js, so the drawings and the 3D model agree. A steel hull of 21 x 6 m with a well through her bottom for a robot.
"""
from hydroferry import BLUE, GOLD, GREEN, PALE, RED, defs, rail, row, sky
from submersible import DARK, F, INK, N, SK, STEEL, W, circ, line, path, rect, tube
from vessel import Form, install

ID = 'usv'
Q = Form(21, 6, 3, 1.7, 3.6, bulb=0, xb=(.5, .58), xr=(.28, .15))
X = lambda x: 60 + 42 * x
Y = lambda z: 321.4 - 42 * z
V = lambda y: 172 - 42 * y
D, FX, FZ = 3, 16.4, 3.5
HULL, INSIDE, DECKC, GLASS = '#E3A22F', '#DDE4E6', '#8A9A95', '#24506A'


def bx(x0, x1, z0, z1, c, r=2, more=SK):
    return rect(X(x0), Y(z1), 42 * (x1 - x0), 42 * (z1 - z0), c, r, more)


def robot(x, y, s=1):
    """the underwater robot from the side, its middle at x, y"""
    g = rect(x - 40, y - 5, 80, 25, '#2B3A44', 2, SK) + rect(x - 43, y - 22, 86, 19, '#F0C93B', 5, SK) + rect(x - 34, y - 1, 22, 13, '#5C6B75', 2, SK) + circ(x + 2, y + 6, 7, '#8E9CA5', SK) + circ(x + 2, y + 6, 2.4, INK)
    return g + rect(x + 14, y - 1, 20, 10, '#5C6B75', 2, SK) + circ(x + 41, y + 4, 4.6, '#16324A', SK) + circ(x + 42, y + 3, 1.6, W) + circ(x + 41, y + 14, 3, '#FFF3C2', SK) + line(f'M{x - 44} {y + 21} h88', DARK, 3)


def mast(c, y, u, front):
    """the sensor mast: c the middle in the drawing, y(z) the height, u units a metre"""
    g = tube(f'M{F(c)} {F(y(4.7))} V{F(y(6.95))}', 5, W) + ''.join(tube(f'M{F(c + s * .55 * u)} {F(y(4.7))} L{F(c + s * 2)} {F(y(6.1))}', 3, W) for s in (1, -1))
    g += rect(c - .95 * u, y(6.05), 1.9 * u, 5, W, 1, SK) + rect(c - .62 * u, y(6.6), 1.24 * u, 5, W, 1, SK)
    g += rect(c - .75 * u, y(5.52), 1.5 * u, 6.5, W, 2, SK) + rect(c - 6, y(5.36), 12, 8, STEEL, 1, SK)                     # radar
    g += ''.join(rect(c + s * .8 * u - 6, y(6.05) - 13, 12, 13, DARK, 3, SK) + circ(c + s * .8 * u + (0 if front else 4 * s), y(6.05) - 6.5, 3.6, '#5FB0D6', SK) for s in (1, -1))   # cameras
    return g + circ(c, y(7), 4, W, SK) + ''.join(circ(c + s * .5 * u, y(6.6) - 4, 3.4, RED if s > 0 else '#3FA36B', SK) for s in (1, -1)) + line(f'M{F(c - .3 * u)} {F(y(6.6))} V{F(y(7.05))}', N, 1.6)


def side():
    k = 'S'; g = sky(k); hull = Q.side(X, Y, FX, FZ); sx, sy = X(1.35), Y(.62)
    g += path(f'M{F(X(.3))} {F(Y(.1))} L{F(X(.2))} {F(Y(1.5))} H{F(X(.95))} L{F(X(.85))} {F(Y(.1))} Z', '#7A2E1F', SK)
    g += '<g data-screw="1">' + ''.join(path(f'M{F(sx - 3)} {F(sy)} C{F(sx - 8)} {F(sy + 7 * d)} {F(sx - 7)} {F(sy + 16 * d)} {F(sx)} {F(sy + 19 * d)} C{F(sx + 7)} {F(sy + 15 * d)} {F(sx + 7)} {F(sy + 6 * d)} {F(sx + 3)} {F(sy)} Z', '#C9A34E', f'class="sk-sprop" style="transform-origin:{F(sx)}px {F(sy)}px" stroke="{N}" stroke-width="1"') for d in (1, -1)) + '</g>'
    g += path(f'M{F(X(13.5))} {F(Y(.05))} L{F(X(13.75))} {F(Y(-.3))} H{F(X(15.5))} Q{F(X(15.9))} {F(Y(-.25))} {F(X(15.95))} {F(Y(.05))} Z', DARK, SK) + rect(X(14), Y(-.2), 58, 5, '#5FB0D6', 1)
    g += path(f'M{F(X(14.7))} {F(Y(-.3))} L{F(X(12.4))} 340 H{F(X(17))} Z', '#BFE3F2', 'fill-opacity=".35"')
    g += f'<clipPath id="usc"><path d="{hull}"></path></clipPath><g clip-path="url(#usc)">' + rect(0, 150, 1000, 100, HULL) + rect(0, 250, 1000, 80, '#5A2E22') + rect(0, 247, 1000, 5, W)
    # cut open: motors, the well, generators, batteries, thruster
    g += bx(1.9, 17.6, .25, 2.85, INSIDE, 4) + '</g>' + bx(6, 9, 0, 3, '#5E9DBA', 0) + rect(X(6), Y(3), 126, 55, '#DCEAF0', 0) + line(f'M{F(X(6))} {F(Y(1.7))} q15 -4 31.5 0 t31.5 0 t31.5 0 t31.5 0', W, 2)
    g += path(hull, 'none', f'stroke="{N}" stroke-width="2.4" stroke-linejoin="round"') + line(f'M{F(X(6))} {F(Y(0))} h126', '#5E9DBA', 4) + line(''.join(f'M{F(X(x))} {F(Y(3))} V{F(Y(0))} ' for x in (6, 9)) + ''.join(f'M{F(X(x))} {F(Y(2.85))} V{F(Y(.25))} ' for x in (4.9, 11.9, 13.9, 16.4)), N, 2.4)
    g += tube(f'M{F(sx + 4)} {F(sy)} L{F(X(3.2))} {F(Y(1.25))}', 4) + bx(3.1, 4.5, .85, 1.7, BLUE, 5) + row(X(3.3), X(4.4), Y(1.6), Y(.95), 9, 1.4, W, 'stroke-opacity=".6"') + bx(3.4, 4.2, 1.7, 1.95, DARK, 1) + bx(3, 4.6, .25, .85, DARK, 0) + bx(2.2, 2.6, 1.6, 2.6, W, 1) + line(f'M{F(X(2.6))} {F(Y(2.2))} H{F(X(3.8))} V{F(Y(1.95))}', RED, 2.6)
    for i in (0, 1):                                                           # the diesel generators
        a = X(9.15) + i * 58; g += rect(a, Y(.45), 50, 6, DARK) + rect(a + 2, Y(1.5), 28, 44, '#5E7F6A', 3, SK) + ''.join(rect(a + 5 + j * 8, Y(1.72), 6, 10, '#A9B4BA', 1, SK) for j in range(3)) + rect(a + 30, Y(1.35), 18, 34, BLUE, 4, SK) + tube(f'M{F(a + 8)} {F(Y(1.75))} V{F(Y(2.4))} H{F(a + 24)} V{F(Y(3.1))}', 3.4)
    g += ''.join(bx(12.05 + i * .6, 12.58 + i * .6, .45, 2.45, '#33424D') + row(X(12.1 + i * .6), X(12.55 + i * .6), Y(2.3), Y(.65), 30, 17, '#5E8AA0') for i in range(3)) + line(f'M{F(X(11.6))} {F(Y(2.62))} H{F(X(13.6))}', RED, 2.6)
    g += circ(X(17), Y(.85), 17, '#5E9DBA', SK) + ''.join(f'<g transform="rotate({a} {F(X(17))} {F(Y(.85))})">' + path(f'M{F(X(17))} {F(Y(.85))} q-6 -6 -2 -13 q7 3 2 13 Z', '#C9A34E', f'stroke="{N}" stroke-width=".8"') + '</g>' for a in (0, 90, 180, 270)) + circ(X(17), Y(.85), 3, STEEL, SK)
    # the working deck: robot winch, launching frame over the well, the robot, the probe
    g += rail(X(.2), X(5.8), Y(3), 34, 40) + bx(3.1, 4.9, 3, 3.25, DARK, 1) + circ(X(4), Y(3.85), 27, '#5C6B75', SK) + ''.join(circ(X(4), Y(3.85), r, 'none', f'stroke="{GOLD}" stroke-width="2.4"') for r in (20, 15.5, 11)) + circ(X(4), Y(3.85), 5, STEEL, SK) + line(f'M{F(X(3.3))} {F(Y(3.25))} L{F(X(4))} {F(Y(3.85))} L{F(X(4.7))} {F(Y(3.25))}', DARK, 4)
    g += ''.join(tube(f'M{F(X(x))} {F(Y(3))} V{F(Y(5.35))}', 7, W) for x in (6.2, 8.7)) + bx(6, 9, 5.3, 5.6, W, 1) + circ(X(7.45), Y(5.1), 8, GOLD, SK) + line(f'M{F(X(4.2))} {F(Y(4.4))} L{F(X(7.25))} {F(Y(5.18))} M{F(X(7.45))} {F(Y(5))} V{F(Y(2.3))}', INK, 2.4) + robot(X(7.45), Y(1.75))
    g += bx(9.35, 9.95, 3, 3.2, DARK, 1) + circ(X(9.65), Y(3.45), 12, '#5C6B75', SK) + circ(X(9.65), Y(3.45), 4, GOLD, SK) + tube(f'M{F(X(9.65))} {F(Y(3.2))} L{F(X(9.35))} {F(Y(4.3))}', 3.4, W) + line(f'M{F(X(9.35))} {F(Y(4.3))} V{F(Y(3.72))}', INK, 1.6) + rect(X(9.35) - 3.5, Y(3.75), 7, 24, STEEL, 3, SK)
    # the casing without windows: harbour place, computers inside; domes and mast on top
    g += rail(X(17), X(20.6), Y(3.5), 32, 38) + path(f'M{F(X(11.4))} {F(Y(3))} V{F(Y(4.7))} H{F(X(15.3))} L{F(X(16.5))} {F(Y(3.9))} V{F(Y(3))} Z', PALE, SK) + line(f'M{F(X(11.4))} {F(Y(3.25))} H{F(X(16.5))}', GREEN, 5)
    g += bx(12.9, 15, 3.15, 4.5, INSIDE, 3) + ''.join(bx(13.05 + i * .64, 13.6 + i * .64, 3.25, 4.35, '#22323D') + row(X(13.12 + i * .64), X(13.54 + i * .64), Y(4.2), Y(3.4), 6, 2, '#5FB0D6' if i % 2 else '#7CC6A4') for i in range(3))
    g += bx(10.35, 11.4, 3, 3.85, W) + bx(10.5, 10.95, 3.85, 4.35, '#33424D', 4) + path(f'M{F(X(10.95))} {F(Y(3.85))} L{F(X(11.3))} {F(Y(4.45))} H{F(X(11.4))} V{F(Y(3.85))} Z', DARK, SK) + line(f'M{F(X(10.95))} {F(Y(4.05))} l-7 -5', INK, 3) + bx(11.6, 12.5, 3.3, 4.4, W, 4) + circ(X(12.3), Y(3.85), 2.4, INK)
    g += ''.join(path(f'M{F(X(x) - r)} {F(Y(4.72))} V{F(Y(4.72) - r)} a{r} {r} 0 0 1 {2 * r} 0 V{F(Y(4.72))} Z', W, SK) for x, r in ((12, 15), (15, 11))) + mast(X(13.6), Y, 42, False)
    g += path(f'M{F(X(17.5))} {F(Y(3.5))} v-15 h-5 l12 -9 v24 Z', RED, SK) + circ(X(19.3), Y(2.6), 3.6, INK) + path(f'M{F(X(19.3))} {F(Y(2.6))} v13 m-7 -5 q7 9 14 0', 'none', f'stroke="{INK}" stroke-width="3"')
    g += path(f'M0 250 H{F(X(0))} q-14 5 -60 4 Z', '#FFFFFF', 'fill-opacity=".45"') + line('M0 276 q20 -4 40 0 M934 264 q16 -4 32 0 t32 0 M900 306 q20 -4 40 0 t40 0', '#FFFFFF', 2, 'stroke-opacity=".4"')
    return defs(k) + g


def end(rear):
    k = 'R' if rear else 'F'; s0 = -1 if rear else 1; U = lambda y: 500 + 36 * y * s0; q = lambda z: 311.2 - 36 * z; g = sky(k)
    b = lambda y0, y1, z0, z1, c, r=2, more=SK: rect(min(U(y0), U(y1)), q(z1), 36 * abs(y1 - y0), 36 * (z1 - z0), c, r, more)
    dome = lambda y, r: path(f'M{F(U(y) - r)} {F(q(4.72))} V{F(q(4.72) - r)} a{r} {r} 0 0 1 {2 * r} 0 V{F(q(4.72))} Z', W, SK)
    frame = ''.join(tube(f'M{F(U(s * 1.55))} {F(q(3))} V{F(q(5.35))}', 7, W) for s in (1, -1)) + b(-1.75, 1.75, 5.3, 5.6, W, 1)
    pod = path(f'M{F(U(-.75))} {F(q(.05))} L{F(U(-.55))} {F(q(-.3))} H{F(U(.55))} L{F(U(.75))} {F(q(.05))} Z', DARK, SK)
    fan = path(f'M500 {F(q(-.3))} L380 340 H620 Z', '#BFE3F2', 'fill-opacity=".35"')
    shape = lambda top, f: f'M{F(500 - 108)} {F(q(3))} V{F(q(1.1))} Q{F(500 - 106)} {F(q(.45))} {F(500 - 62)} {F(q(.2))} L500 {F(q(0))} L{F(562)} {F(q(.2))} Q606 {F(q(.45))} 608 {F(q(1.1))} V{F(q(3))} {top} Z'
    if rear:
        full = shape('', 1); g += mast(500, q, 36, True) + dome(-1, 13) + dome(1, 13) + b(-2.1, 2.1, 3, 4.7, PALE, 3) + b(-2.1, 2.1, 3.15, 3.32, GREEN, 0, '') + b(.5, 1.5, 3.2, 4.4, W, 4) + b(-1.3, -.2, 3, 4.35, '#33424D', 5) + frame + circ(500, q(5.1), 7, GOLD, SK)
        g += fan + pod + f'<clipPath id="usr"><path d="{full}"></path></clipPath><g clip-path="url(#usr)">' + rect(380, 180, 240, 70, HULL) + rect(380, 250, 240, 70, '#5A2E22') + rect(380, 247, 240, 5, W) + '</g>' + path(full, 'none', f'stroke="{N}" stroke-width="2.4" stroke-linejoin="round"')
        g += b(-.9, .9, 3, 3.2, DARK, 1) + b(-.8, .8, 3.35, 4.35, '#5C6B75', 3) + row(U(.7), U(-.7), q(4.25), q(3.45), 5, 2.4, GOLD) + b(-.95, -.8, 3.1, 4.5, STEEL) + b(.8, .95, 3.1, 4.5, STEEL)
        for s in (1, -1):
            c, d = U(s * 1.55), q(.62); g += ''.join(f'<g transform="rotate({a} {F(c)} {F(d)})">' + path(f'M{F(c)} {F(d)} q-9 -8 -3 -16 q9 4 3 16 Z', '#C9A34E', f'stroke="{N}" stroke-width="1"') + '</g>' for a in (0, 90, 180, 270)) + circ(c, d, 3.4, '#C9A34E', SK) + rect(c - 2.5, q(1.5), 5, 50, '#7A2E1F', 1, SK)
        g += rail(U(2.9), U(-2.9), q(3), 29, 34)
    else:
        full = shape(f'Q{F(590)} {F(q(3.45))} 552 {F(q(3.55))} Q500 {F(q(3.64))} 448 {F(q(3.55))} Q{F(410)} {F(q(3.45))} 392 {F(q(3))}', 1)
        g += frame + mast(500, q, 36, True) + dome(1.3, 13) + dome(-1.3, 10) + path(f'M{F(U(-2.1))} {F(q(3))} V{F(q(4.55))} q0 -5 6 -5 H{F(U(2.1) - 6)} q6 0 6 5 V{F(q(3))} Z', PALE, SK) + path(f'M{F(U(-1.9))} {F(q(4.6))} H{F(U(1.9))} L{F(U(2.02))} {F(q(3.9))} H{F(U(-2.02))} Z', '#DAD6CA', SK)
        g += fan + pod + f'<clipPath id="usf"><path d="{full}"></path></clipPath><g clip-path="url(#usf)">' + rect(380, 170, 240, 80, HULL) + rect(380, 250, 240, 70, '#5A2E22') + rect(380, 247, 240, 5, W) + ''.join(path(f'M500 {F(q(3.7))} Q{500 + s * 58} {F(q(3))} {500 + s * 46} {F(q(1.7))} Q{500 + s * 34} {F(q(.5))} 500 {F(q(0))} Z', '#FFFFFF', 'fill-opacity=".14"') for s in (1, -1)) + '</g>'
        g += path(full, 'none', f'stroke="{N}" stroke-width="2.4" stroke-linejoin="round"') + line(f'M500 {F(q(3.55))} V{F(q(.2))}', N, 1.5, 'stroke-opacity=".6"') + ''.join(circ(U(s * .62), q(.85), 8, '#22323D', SK) for s in (1, -1)) + ''.join(circ(U(s * 1.3), q(2.75), 3.4, INK) + line(f'M{F(U(s * 1.3))} {F(q(2.75))} v12 m-6 -4 q6 8 12 0', INK, 2.8) for s in (1, -1)) + rail(U(-1.6), U(1.6), q(3.55), 27, 36)
        g += path(f'M{F(U(.5))} {F(q(3.6))} v-12 q0 -7 7 -7 t7 7 v12 Z', RED, SK) + circ(U(.5) + 7, q(3.6) - 11, 4, INK)
    return defs(k) + g + line('M240 268 q16 -4 32 0 t32 0 M690 264 q16 -4 32 0 t32 0 M250 316 q16 -4 32 0 M700 320 q16 -4 32 0', '#FFFFFF', 2, 'stroke-opacity=".4"')


def top():
    k = 'T'; o = Q.plan(X, V, 0, 20.95, 3.4); g = rect(0, 0, 1000, 340, f'url(#hfw{k})') + path(f'M{F(X(0))} 130 Q20 96 0 70 V274 Q20 248 {F(X(0))} 214 Z', '#FFFFFF', 'fill-opacity=".2"')
    g += '<g transform="translate(7 11)">' + path(o, '#04121C', 'fill-opacity=".28"') + '</g>' + path(o, HULL, f'stroke="{N}" stroke-width="2.4" stroke-linejoin="round"') + path(Q.plan(X, V, .15, 20.6, 3.4, inset=.22), DECKC, SK)
    g += rect(X(6), V(1.3), 126, 109, '#2F6E92', 2, f'stroke="{N}" stroke-width="2.4"') + rect(X(7.45) - 42, V(.62), 84, 52, '#F0C93B', 7, SK) + ''.join(circ(X(7.45) + dx, V(y), 7.5, '#5C6B75', SK) + circ(X(7.45) + dx, V(y), 2.4, INK) for dx in (-25, 25) for y in (.3, -.3)) + ''.join(rect(X(x) - 4, V(1.75), 8, 147, W, 1, SK) for x in (6.2, 8.7)) + rect(X(6.2), V(.1), 105, 8, W, 1, SK) + circ(X(7.45), 172, 6, GOLD, SK)
    g += rect(X(3.1), V(1), 76, 84, DARK, 2, SK) + rect(X(3.35), V(.8), 55, 67, '#5C6B75', 3, SK) + row(X(3.35), X(4.65), V(.72), V(-.72), 6, 2.4, GOLD) + line(f'M{F(X(4.65))} 172 H{F(X(7.3))}', INK, 2.4)
    g += rect(X(9.35), V(2.5), 26, 27, DARK, 2, SK) + rect(X(9.45), V(2.42), 18, 20, '#5C6B75', 2, SK) + tube(f'M{F(X(9.65))} {F(V(2.4))} V{F(V(3.2))}', 3, W) + circ(X(9.65), V(3.25), 4, STEEL, SK)
    g += rect(X(10.35), V(1.3), 44, 46, W, 3, SK) + rect(X(10.5), V(1.05), 19, 24, '#33424D', 5, SK) + rect(X(11.1), V(1.2), 11, 38, DARK, 1, SK)
    g += rect(X(11.4), V(2.1), 214, 176, PALE, 7, SK) + rect(X(15.3), V(1.95), 47, 164, '#DAD6CA', 4, SK) + ''.join(circ(X(x), V(y), r, W, SK) for x, y, r in ((12, 1.3, 15), (15, -1.3, 11), (12, -1.3, 11)))
    g += rect(X(13.6) - 26, V(.06), 52, 5, W, 1, SK) + rect(X(13.6) - 3, V(.95), 6, 80, W, 1, SK) + ''.join(rect(X(13.6) - 7, V(s * .8) - 6, 14, 12, DARK, 3, SK) + circ(X(13.6) + 5, V(s * .8), 3.4, '#5FB0D6', SK) for s in (1, -1)) + f'<g transform="rotate(28 {F(X(13.6))} 172)">' + rect(X(13.6) - 4, V(.75), 8, 63, W, 2, SK) + '</g>' + circ(X(13.6), 172, 5, STEEL, SK) + circ(X(13.6) - 14, V(.5), 3.4, RED, SK) + circ(X(13.6) - 14, V(-.5), 3.4, '#3FA36B', SK)
    g += ''.join(rect(X(x), V(y) - 5, 16, 10, INK, 2, SK) for x in (.8, 9.6 if 0 else 18.2) for y in ((2.2, -2.2) if x < 1 else (.9, -.9))) + path(f'M{F(X(17.5))} {F(V(-.35))} h14 l7 -5 v26 l-7 -5 h-14 Z', RED, SK)
    return defs(k) + g + line('M60 28 q20 -8 40 0 t40 0 M420 24 q20 -8 40 0 t40 0 M760 32 q20 -8 40 0 t40 0 M200 322 q20 -8 40 0 t40 0 M640 324 q20 -8 40 0 t40 0', '#FFFFFF', 2, 'stroke-opacity=".28"')


NAMES = ['Sensor mast', 'Radar', 'Day and heat cameras', 'Satellite antennas', 'Computers on board', 'Echo sounder', 'Sound speed probe', 'Well through the hull', 'Underwater robot', 'Robot winch and cable', 'Diesel generators', 'Batteries',
         'Electric motors', 'Propellers and rudders', 'Bow thruster', 'Controls for the harbour']
TEXT = [
    'There is nobody on board to look out, so sensors do it. They stand high on this mast, where nothing blocks their view. The mast also carries the navigation lights that every vessel must show at night.',
    'Sends out radio waves and listens for the echo. It finds ships, buoys and the coast, also in fog and in the dark.',
    'One camera sees colours and shapes by day. The other sees heat, so it finds a small boat or a person at night. The pictures go to the people on shore.',
    'The link with the control centre on shore. People there follow the vessel all the time and can take over. If the link fails, the vessel follows a plan made before: for example slow down, or wait at a safe place.',
    'They put together what radar, cameras and position receivers see, keep the vessel on her line and warn the people on shore. Important computers are there twice.',
    'Sends a fan of sound beams to the sea bed and times the echoes. Each pass maps a wide strip. That is the reason this vessel is here.',
    'Sound does not travel at the same speed everywhere in the sea: warmth, salt and depth change it. This probe goes down on a thin cable and measures it, so the depths on the map are right.',
    'An open shaft in the middle of the vessel, from deck to sea. The robot goes down through it. In the middle the vessel moves least, and the water is calmer than beside her.',
    'It dives to the sea bed to look closely at a pipeline, a cable or a wreck. It has cameras, lamps and small propellers. A pilot on shore steers it.',
    'Lowers the robot and lifts it again. The cable carries electricity down and brings pictures back up.',
    'Two engines that make electricity. If one stops, the other brings the vessel home.',
    'They help when much power is needed for a short time, and keep the computers and sensors working if a generator stops.',
    'They turn the propellers. Electric motors run quietly, and that matters: noise from the vessel makes the echoes harder to hear.',
    'Two of each, side by side. If one fails, the other keeps the vessel moving and steering.',
    'A propeller in a tunnel across the bow. With the two main propellers it holds the vessel in one place while the robot is below.',
    'A small seat with a wheel and levers. In a busy harbour, or for a test, a skipper can steer from here. At sea the seat stays empty.']


def boxes():
    S = [[n, X(a), Y(d), 42 * (b - a), 42 * (d - c), [X(p), Y(q)]] for n, a, b, c, d, p, q in (
        (1, 12.6, 14.6, 4.7, 7.1, 13.6, 6.86), (2, 12.8, 14.4, 5.25, 5.6, 14.62, 5.42), (3, 12.5, 14.7, 6, 6.4, 12.4, 6.2), (4, 11.6, 12.4, 4.7, 5.5, 12, 5.05), (5, 12.9, 15, 3.15, 4.5, 14.9, 3.8), (6, 13.4, 16, -.35, .1, 15.9, -.12), (7, 9.1, 10, 3, 4.4, 9.4, 4.5), (8, 6, 9, 0, 3, 8.6, 2.7),
        (9, 6.3, 8.6, 1.2, 2.3, 7.1, 1.98), (10, 3, 5, 3, 4.6, 4, 3.85), (11, 9.1, 11.8, .3, 2.6, 10.5, 1), (12, 12, 13.85, .4, 2.6, 12.9, 1.5), (13, 2.9, 4.6, .25, 2, 3.8, 1.25), (14, .1, 1.7, .05, 1.5, .6, .9), (15, 16.55, 17.45, .4, 1.3, 17, .85), (16, 10.35, 11.4, 3, 4.5, 10.8, 3.4))]
    def ev(s0, rows):
        o = []
        for n, y0, y1, z0, z1, dy, dz in rows:
            a, c = sorted((500 + 36 * y0 * s0, 500 + 36 * y1 * s0)); o.append([n, a, 311.2 - 36 * z1, c - a, 36 * (z1 - z0), [500 + 36 * dy * s0, 311.2 - 36 * dz]])
        return o
    m = [(1, -1, 1, 4.7, 7.1, 0, 6.95), (2, -.8, .8, 5.25, 5.6, -.95, 5.42), (3, .5, 1.1, 6, 6.45, 1.2, 6.25), (3, -1.1, -.5, 6, 6.45, -1.2, 6.25), (4, .9, 1.7, 4.7, 5.45, 1.3, 5.05), (6, -.8, .8, -.35, .05, 0, -.12)]
    fr = ev(1, m + [(5, -2, 2, 3.2, 4.6, -1, 4.2), (15, .35, .9, .6, 1.1, .62, .85), (15, -.9, -.35, .6, 1.1, -.62, .85)])
    re_ = ev(-1, [q if q[0] != 4 else (4, .6, 1.4, 4.7, 5.45, 1, 5.05) for q in m] + [(10, -1, 1, 3, 4.6, 0, 3.85), (16, -1.4, -.1, 3, 4.4, -1.35, 4.1), (14, 1.1, 2, .05, 1.5, 1.55, .62), (14, -2, -1.1, .05, 1.5, -1.55, .62)])
    tp = [[n, X(a), V(d), 42 * (b - a), 42 * (d - c), [X(p), V(q)]] for n, a, b, c, d, p, q in ((1, 12.8, 14.4, -1, 1, 13.95, .32), (2, 13.2, 14, -.8, .8, 13.3, -.5), (3, 13.4, 13.9, .6, 1, 13.95, .95), (3, 13.4, 13.9, -1, -.6, 13.95, -.95), (4, 11.6, 12.4, .9, 1.7, 12, 1.3), (4, 14.7, 15.3, -1.6, -1, 15, -1.3),
        (7, 9.3, 10, 1.8, 3.4, 9.7, 2.1), (8, 6, 9, -1.3, 1.3, 8.35, 1.02), (9, 6.4, 8.5, -.65, .65, 7, 0), (10, 3.1, 4.9, -1, 1, 4, 0), (16, 10.35, 11.4, .2, 1.3, 10.75, .75))]
    return S, fr, re_, tp


if __name__ == '__main__':
    install(ID, {'': side(), 'F': end(False), 'R': end(True), 'T': top()}, boxes(), dict(
        names=NAMES, texts=TEXT, ch=[7] * 16, group='work', label='Uncrewed survey vessel', title='Uncrewed survey vessel', kicker='Research vessels', length=21, before='cableship', peel="'fastcat', 'hydroferry'", lesson=['smart', 'How a ship sails without a crew'],
        intro='A small vessel that maps the sea bed with nobody on board. People in a control centre on shore watch her and can take over. She has no bridge and no windows. This is our own design, with sizes that are typical for such vessels.',
        facts=[['Length and width', '21 m × 6 m'], ['Crew at sea', 'none; a team on shore watches and steers'], ['Power', 'diesel generators, batteries and electric motors'], ['Speed while surveying', '4 to 5 knots']]))
