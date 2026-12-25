"""How it works: finding the way (an-navigation). Latitude and longitude, the chart, compass to true, dead reckoning, a fix from bearings, radar, GPS, checking.

The chart is made up. The numbers that the drawings and texts share (COMPASS, DR, MARKS, SHIP) are checked in tools/tests/navigation.test.mjs.
"""
import math
from lessonkit import N, SKY, SEA, SEA2, SAND, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install

BLUE, RED, SHOAL, LAND, MAG = '#2F5E7A', '#C0412A', '#BBD9E8', '#EAD9A6', '#A3378B'
COMPASS = (79, 2, 4)            # compass course, deviation east, variation east (degrees)
DR = (12, 2, 60)                # speed through the water, current across the track (knots), drawing units per mile
MARKS = ((180, 92), (520, 62), (850, 112))
SHIP = (500, 318)
OFF = (9, -8, 9)                # how far each bearing line misses the ship, in drawing units


def bg(c=SKY):
    return f'<rect width="1000" height="440" fill="{c}"></rect>'


def path(pts, c, w, extra='', fill='none'):
    return '<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f'" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}></path>'


def top(x, y, a, k=1.0, col=ORANGE, cls=''):
    """A ship from above, bow up, turned a degrees clockwise; x, y is her middle."""
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({k})"{cls}><path d="M0 -42 Q13 -26 13 -8 V34 Q13 40 7 40 H-7 Q-13 40 -13 34 V-8 Q-13 -26 0 -42 Z" fill="{col}" stroke="{N}" stroke-width="2.4"></path>'
            f'<rect x="-9" y="14" width="18" height="14" rx="2" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect></g>')


def globe(cx, cy, R, lat0=18.0):
    """A globe seen from above latitude lat0: a function from latitude and longitude to the page, and whether that side is in view."""
    f0 = math.radians(lat0)

    def q(lat, lon):
        f, l = math.radians(lat), math.radians(lon)
        z = math.sin(f0) * math.sin(f) + math.cos(f0) * math.cos(f) * math.cos(l)
        return cx + R * math.cos(f) * math.sin(l), cy - R * (math.cos(f0) * math.sin(f) - math.sin(f0) * math.cos(f) * math.cos(l)), z
    return q


def curve(q, pts, c, w, extra=''):
    seen = [q(*p) for p in pts]
    return path([(x, y) for x, y, z in seen if z >= -0.01], c, w, extra)


def s1():
    q, lons, lats = globe(250, 226, 160), range(-90, 91, 6), range(-90, 91, 6)
    o = [bg(), f'<circle cx="250" cy="226" r="160" fill="#8FC1DC" stroke="{N}" stroke-width="2.6"></circle>']
    o += [curve(q, [(la, lo) for lo in range(-110, 111, 5)], '#EAF4F8', 1.6) for la in (-60, -30, 30, 60)]
    o += [curve(q, [(la, lo) for la in lats], '#EAF4F8', 1.6) for lo in (-90, -60, -30, 30, 60, 90)]
    o += [curve(q, [(0, lo) for lo in range(-110, 111, 5)], N, 2.6), curve(q, [(la, 0) for la in lats], N, 2.6)]
    o += [curve(q, [(la, -40) for la in range(0, 46, 5)], RUST, 6, 'class="nv-draw" pathLength="1"'), curve(q, [(0, lo) for lo in range(0, -41, -5)], MAG, 6, 'class="nv-draw" pathLength="1"')]
    x, y, _ = q(45, -40)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></circle>')
    for i, la in enumerate((0, 45, 60)):
        w, y = 380 * math.cos(math.radians(la)), 142 + i * 100
        o.append(f'<rect x="560" y="{y}" width="380" height="26" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="6 5"></rect><rect class="nv-bar" x="560" y="{y}" width="{w:.1f}" height="26" fill="{MAG}" stroke="{N}" stroke-width="1.8"></rect>')
    return ''.join(o)


def num(x, y, v, size=19, col=STEEL):
    return f'<text x="{x}" y="{y}" text-anchor="middle" style="font-size:{size}px;fill:{col};stroke:none;font-weight:500">{v}</text>'


def light(x, y):
    """A lighthouse on the chart: a star with a coloured flare."""
    star = [(x + (11 if i % 2 == 0 else 4.5) * math.sin(i * math.pi / 5), y - (11 if i % 2 == 0 else 4.5) * math.cos(i * math.pi / 5)) for i in range(10)]
    return f'<path d="M{x} {y} q12 -34 34 -40 q6 22 -34 40 Z" fill="{MAG}" stroke="none"></path>' + path(star + star[:1], N, 1.4, '', YELLOW)


def s2():
    o = [bg('#FFFFFF'), f'<path d="M0 0 H640 Q600 110 470 150 T250 236 Q120 290 0 296 Z" fill="{SHOAL}" stroke="{BLUE}" stroke-width="1.5"></path>',
         f'<path d="M0 0 H470 Q440 66 330 92 T160 160 Q90 200 0 206 Z" fill="{LAND}" stroke="{N}" stroke-width="2.4"></path>']
    o += [num(x, y, v) for x, y, v in ((170, 214, 4), (262, 190, 3), (350, 140, 5), (500, 92, 4), (150, 262, 6), (70, 360, 14), (300, 270, 13), (560, 180, 15), (690, 60, 22), (720, 200, 27), (470, 230, 17), (200, 330, 16), (400, 404, 24), (600, 330, 28))]
    o.append(light(318, 84))
    o.append(path([(60, 404), (520, 282), (880, 40)], MAG, 4.5, 'stroke-dasharray="14 8" class="nv-march"') + f'<circle cx="520" cy="282" r="9" fill="none" stroke="{MAG}" stroke-width="3.5"></circle>')
    # compass rose
    cx, cy = 790, 306
    o.append(''.join(path([(cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a))) for r in ((58 if a % 30 == 0 else 66), 76)], MAG, 2.6 if a % 90 == 0 else 1.5) for a in range(0, 360, 10)) + f'<circle cx="{cx}" cy="{cy}" r="76" fill="none" stroke="{MAG}" stroke-width="2"></circle>'
             + path([(cx, cy - 56), (cx + 9, cy), (cx - 9, cy), (cx, cy - 56)], MAG, 1.5, '', MAG) + path([(cx, cy + 40), (cx, cy)], MAG, 2.5))
    # latitude scale down the edge, one minute to a block
    o.append(f'<rect x="968" width="32" height="440" fill="#fff" stroke="{N}" stroke-width="1.6"></rect>' + ''.join(f'<rect x="974" y="{y}" width="10" height="44" fill="{N if i % 2 == 0 else "#fff"}" stroke="{N}" stroke-width="1"></rect>' for i, y in enumerate(range(0, 440, 44))))
    o.append(path([(978, 88), (916, 110), (978, 132)], STEEL, 5, 'class="nv-pop"') + f'<circle class="nv-pop" cx="914" cy="110" r="8" fill="{YELLOW}" stroke="{N}" stroke-width="2"></circle>')
    return ''.join(o)


def s3():
    ox, oy, L = 250, 390, 300
    d = lambda a, l=L: (ox + l * math.sin(math.radians(a)), oy - l * math.cos(math.radians(a)))
    arc = lambda a, b, r, c: path([d(a + (b - a) * i / 14, r) for i in range(15)], c, 7)
    o = [bg(SEA)]
    # the two small angles are drawn larger than they are
    o += [arrow(ox, oy, *d(0), '', N, 4.5, 17), arrow(ox, oy, *d(18), '', RUST, 4.5, 17), arrow(ox, oy, *d(32), '', BLUE, 4.5, 17)]
    o += [arc(1, 17, 200, RUST), arc(19, 31, 200, BLUE), path([(ox, oy), d(85, 330)], ORANGE, 3.5, 'stroke-dasharray="10 7"'), top(*[round(v, 1) for v in d(85, 190)], 85, 1.25)]
    o.append(f'<rect x="640" y="60" width="330" height="290" rx="10" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>' + path([(664, 266), (946, 266)], N, 2.5))
    return ''.join(o)


def s4():
    v, c, k = DR
    a, b, r = (110, 150), (110 + v * k, 150), (110 + v * k, 150 + c * k)
    o = [bg(SEA), path([a, b], BLUE, 4, 'stroke-dasharray="12 8"')]
    o += [f'<circle class="nv-pop" cx="{a[0] + (b[0] - a[0]) * i / 3:.0f}" cy="150" r="{15 * i}" fill="{BLUE}" fill-opacity=".14" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 5"></circle>' for i in (1, 2, 3)]
    o += [''.join(path([(a[0] + (b[0] - a[0]) * i / 4, 140), (a[0] + (b[0] - a[0]) * i / 4, 160)], BLUE, 3.5) for i in range(5)), path([a, r], ORANGE, 5), arrow(b[0], b[1], r[0], r[1] - 26, '', RUST, 5, 15)]
    o.append(f'<circle cx="{a[0]}" cy="{a[1]}" r="9" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></circle><g class="nv-go">{top(*r, 90, .95)}</g>')
    o += [arrow(x, 330, x, 372, 'nv-flow', RUST, 3.5, 12) for x in (150, 300, 450, 600)]
    return ''.join(o)


def bearing_line(m, off, more=70):
    """From a landmark past the ship, missing her by `off`."""
    dx, dy = SHIP[0] - m[0], SHIP[1] - m[1]
    l = math.hypot(dx, dy)
    nx, ny = -dy / l * off, dx / l * off
    return m, (SHIP[0] + nx + dx / l * more, SHIP[1] + ny + dy / l * more), (dx / l, dy / l), (SHIP[0] + nx, SHIP[1] + ny)


def cross(p, q):
    (_, _, u, a), (_, _, w, b) = p, q
    t = ((b[0] - a[0]) * w[1] - (b[1] - a[1]) * w[0]) / (u[0] * w[1] - u[1] * w[0])
    return a[0] + u[0] * t, a[1] + u[1] * t


def s5():
    B = [bearing_line(m, o) for m, o in zip(MARKS, OFF)]
    T = [cross(B[0], B[1]), cross(B[1], B[2]), cross(B[2], B[0])]
    o = [bg('#FFFFFF'), f'<path d="M0 0 H1000 V150 Q900 176 800 140 T560 100 T300 130 T0 150 Z" fill="{SHOAL}" stroke="{BLUE}" stroke-width="1.5"></path><path d="M0 0 H1000 V122 Q900 146 800 114 T560 74 T300 104 T0 122 Z" fill="{LAND}" stroke="{N}" stroke-width="2.4"></path>']
    o += [path([p[0], p[1]], N, 3, f'class="nv-draw" pathLength="1" style="--w:{i * 1.1:.1f}s"') for i, p in enumerate(B)]
    o.append(light(*MARKS[0]))
    x, y = MARKS[1]
    o.append(f'<path d="M{x - 13} {y + 12} V{y - 4} H{x + 13} V{y + 12} Z M{x} {y - 4} V{y - 24} M{x - 7} {y - 17} H{x + 7}" fill="{CREAM}" stroke="{N}" stroke-width="2.6"></path>')
    x, y = MARKS[2]
    o.append(f'<path d="M{x - 6} {y + 12} V{y - 6} H{x + 6} V{y + 12} Z M{x - 13} {y - 6} V{y - 20} H{x + 13} V{y - 6} Z" fill="{CREAM}" stroke="{N}" stroke-width="2.6"></path>')
    o.append(path(T + T[:1], RUST, 3, 'class="nv-pop nv-late"', YELLOW))
    # the crossing, enlarged
    cx, cy, k = 850, 326, 3.0
    mid = (sum(t[0] for t in T) / 3, sum(t[1] for t in T) / 3)
    z = lambda p: (cx + (p[0] - mid[0]) * k, cy + (p[1] - mid[1]) * k)
    far = lambda p, s: (p[3][0] + p[2][0] * s, p[3][1] + p[2][1] * s)
    o.append(f'<clipPath id="nvzoom"><circle cx="{cx}" cy="{cy}" r="84"></circle></clipPath><g class="nv-pop nv-late">' + path([(mid[0] + 22, mid[1]), (cx - 84, cy)], GREY, 1.8, 'stroke-dasharray="5 5"')
             + f'<circle cx="{cx}" cy="{cy}" r="84" fill="#fff" stroke="{N}" stroke-width="3"></circle><g clip-path="url(#nvzoom)">' + ''.join(path([z(far(p, -60)), z(far(p, 60))], N, 3) for p in B) + path([z(t) for t in T + T[:1]], RUST, 3, '', YELLOW) + '</g></g>')
    return ''.join(o)


def s6():
    cx, cy, R = 270, 208, 178
    p = lambda a, r: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
    G = '#7BE08A'
    near = [(-80, 168), (-66, 145), (-52, 136), (-40, 109), (-32, 94), (-22, 102), (-14, 129), (0, 143), (14, 160), (24, 172)]
    coast = [p(a, r) for a, r in near] + [p(a, r + (18 if r < 160 else 5)) for a, r in reversed(near)]
    o = [bg(), f'<circle cx="{cx}" cy="{cy}" r="{R + 10}" fill="#2B3A42" stroke="{N}" stroke-width="3"></circle><circle cx="{cx}" cy="{cy}" r="{R}" fill="#0C1F18"></circle>']
    o += [f'<circle cx="{cx}" cy="{cy}" r="{R * i / 3:.0f}" fill="none" stroke="#3E8E5E" stroke-width="1.8"></circle>' for i in (1, 2, 3)]
    o.append(path([p(-41, 112), p(-41, R - 3)] + [p(a, R - 3) for a in range(-40, -21, 3)] + [p(-21, 107)], '#D7E6DC', 2, 'stroke-dasharray="6 6"'))
    o.append(path(coast + coast[:1], G, 2, '', G))
    o += [f'<ellipse cx="{p(a, r)[0]:.0f}" cy="{p(a, r)[1]:.0f}" rx="10" ry="5" transform="rotate({a} {p(a, r)[0]:.0f} {p(a, r)[1]:.0f})" fill="{G}"></ellipse>' for a, r in ((70, 91), (128, 136), (-120, 114))]
    o += [f'<circle cx="{cx + 26 * math.cos(i * 2.4) * (i % 4 + 1) / 4:.0f}" cy="{cy + 26 * math.sin(i * 2.4) * (i % 4 + 1) / 4:.0f}" r="2" fill="{G}"></circle>' for i in range(16)]
    w = [p(0, 0)] + [p(a, R) for a in range(-28, 1, 4)]
    o.append(f'<g class="nv-sweep">{path(w + w[:1], "none", 0, "opacity=" + chr(34) + ".3" + chr(34), G)}{path([(cx, cy), p(0, R)], G, 4)}</g>')
    # out and back
    o.append(f'<rect x="540" y="284" width="460" height="156" fill="{SEA}"></rect><path d="M880 284 L900 120 Q940 96 1000 104 V284 Z" fill="{LAND}" stroke="{N}" stroke-width="2.4"></path>')
    o.append(f'<path d="M552 262 H706 L728 254 Q722 292 708 306 H566 Q554 292 552 262 Z" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></path><path d="M590 262 V224 H650 V262 Z" fill="{CREAM}" stroke="{N}" stroke-width="2.2"></path><path d="M620 224 V176 M602 176 H638" stroke="{N}" stroke-width="5"></path>')
    bow = lambda x, s: f'<path d="M{x} 150 q{16 * s} 26 0 52" fill="none" stroke="{RUST if s > 0 else BLUE}" stroke-width="6" stroke-linecap="round"></path>'
    o.append(f'<g class="nv-out">{bow(655, 1)}</g><g class="nv-back">{bow(850, -1)}</g>' + arrow(660, 224 - 86, 868, 224 - 86, '', RUST, 3, 12) + arrow(868, 216, 660, 216, '', BLUE, 3, 12))
    return ''.join(o)


def sat(x, y, a=0):
    return (f'<g transform="translate({x} {y}) rotate({a})"><rect x="-44" y="-9" width="28" height="18" fill="#3F6FA8" stroke="{N}" stroke-width="2"></rect><rect x="16" y="-9" width="28" height="18" fill="#3F6FA8" stroke="{N}" stroke-width="2"></rect>'
            f'<path d="M-16 0 H16" stroke="{N}" stroke-width="3"></path><rect x="-10" y="-13" width="20" height="26" rx="3" fill="{YELLOW}" stroke="{N}" stroke-width="2.2"></rect></g>')


def s7():
    at = (345, 292)
    o = [bg(), f'<rect y="320" width="690" height="120" fill="{SEA}"></rect>']
    S = ((80, 70, -18), (240, 42, -6), (430, 42, 6), (610, 70, 18))
    o += [path([(x, y + 18), at], RUST, 3, f'class="nv-sig" stroke-dasharray="10 9"') for x, y, _ in S] + [sat(*s) for s in S]
    o.append(f'<path d="M235 310 H440 L470 300 Q462 344 444 360 H256 Q238 344 235 310 Z" fill="{ORANGE}" stroke="{N}" stroke-width="2.6"></path><path d="M262 310 V268 H330 V310 Z" fill="{CREAM}" stroke="{N}" stroke-width="2.4"></path><circle cx="345" cy="292" r="9" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></circle>')
    # a bridge screen that shows a false position
    o.append(f'<rect x="690" width="310" height="440" fill="{CREAM}"></rect><path d="M690 0 V440" stroke="{N}" stroke-width="1.5"></path><rect x="714" y="78" width="264" height="270" rx="10" fill="#2B3A42" stroke="{N}" stroke-width="3"></rect><clipPath id="nvscr"><rect x="726" y="90" width="240" height="246"></rect></clipPath>')
    o.append(f'<g clip-path="url(#nvscr)"><rect x="726" y="90" width="240" height="246" fill="#fff"></rect><path d="M726 90 H930 Q900 190 820 214 T726 270 Z" fill="{SHOAL}"></path><path d="M726 90 H890 Q862 170 790 190 T726 236 Z" fill="{LAND}" stroke="{N}" stroke-width="2"></path>' + path([(760, 330), (880, 262), (950, 130)], MAG, 3.5, 'stroke-dasharray="10 7"'))
    o.append(f'<g opacity=".4">{top(880, 262, 45, .55, GREY)}</g><g class="nv-jump">{top(790, 140, 45, .6)}<circle cx="790" cy="140" r="34" fill="none" stroke="{RED}" stroke-width="4"></circle></g></g>')
    return ''.join(o)


def s8():
    o = [bg('#FFFFFF'), f'<path d="M0 0 H470 Q420 86 260 116 T0 214 Z" fill="{SHOAL}" stroke="{BLUE}" stroke-width="1.5"></path><path d="M0 0 H380 Q340 62 216 86 T0 160 Z" fill="{LAND}" stroke="{N}" stroke-width="2.4"></path>']
    a, b, at = (40, 408), (600, 128), (320, 268)
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / l * 34, (b[0] - a[0]) / l * 34
    o.append(path([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny), (a[0] + nx, a[1] + ny)], '#3E8E5E', 1.6, 'fill-opacity=".16" stroke-dasharray="7 6"', '#3E8E5E') + path([a, b], MAG, 4, 'stroke-dasharray="14 8"'))
    m = (160, 60)
    r = math.hypot(at[0] - m[0], at[1] - m[1])
    base = math.degrees(math.atan2(at[1] - m[1], at[0] - m[0]))
    o.append(path([m, (at[0] + (at[0] - m[0]) * .14, at[1] + (at[1] - m[1]) * .14)], N, 3, 'class="nv-draw" pathLength="1"') + path([(m[0] + r * math.cos(math.radians(base + d)), m[1] + r * math.sin(math.radians(base + d))) for d in range(-16, 17, 2)], BLUE, 4, 'class="nv-draw" pathLength="1" style="--w:1s"') + light(*m))
    o.append(top(*at, 63, .8) + f'<circle cx="{at[0]}" cy="{at[1]}" r="8" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></circle>')
    o.append(f'<rect x="640" width="360" height="440" fill="{CREAM}"></rect><path d="M640 0 V440" stroke="{N}" stroke-width="1.5"></path>')
    for i, c in enumerate((YELLOW, N, BLUE, STEEL)):
        y = 78 + i * 68
        o.append(f'<circle cx="684" cy="{y}" r="11" fill="{c}" stroke="{N}" stroke-width="2.2"></circle><g class="nv-pop" style="--w:{1.4 + i * .8:.1f}s">{path([(930, y), (941, y + 12), (962, y - 14)], "#3E8E5E", 6.5)}</g>')
    return ''.join(o)


def svg():
    o = [f'<g class="nv-sc nv-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8), 1)]
    o.append(labels('nv', [
        (250, 38, 'middle', 1, .3, 'lat'), (250, 424, 'middle', 1, 1.3, 'lon'), (750, 60, 'middle', 1, 2, 'minute'), (560, 130, 'start', 1, 2.5, 'm0'), (560, 230, 'start', 1, 3, 'm45'), (560, 330, 'start', 1, 3.5, 'm60'),
        (110, 60, 'middle', 2, .3, 'land'), (30, 236, 'start', 2, 1, 'shoal'), (610, 420, 'middle', 2, 1.7, 'depth'), (790, 416, 'middle', 2, 2.4, 'rose'), (950, 172, 'end', 2, 3.1, 'mile'),
        (238, 70, 'middle', 3, .3, 'tn'), (354, 88, 'start', 3, 1, 'mn'), (424, 126, 'start', 3, 1.7, 'cn'),
        (664, 106, 'start', 3, 2.4, 'cc'), (664, 162, 'start', 3, 2.9, 'dev'), (664, 218, 'start', 3, 3.4, 'var'), (664, 314, 'start', 3, 4, 'tc'),
        (40, 110, 'start', 4, .3, 'last'), (480, 110, 'middle', 4, 1, 'run'), (830, 88, 'middle', 4, 1.8, 'dr'), (814, 218, 'end', 4, 2.6, 'cur'), (830, 326, 'middle', 4, 3.4, 'real'), (375, 412, 'middle', 4, 4, 'doubt'),
        (180, 40, 'middle', 5, .3, 'light'), (520, 26, 'middle', 5, 1.4, 'church'), (850, 72, 'middle', 5, 2.5, 'tower'), (30, 420, 'start', 5, 3.4, 'cross'), (850, 432, 'middle', 5, 4, 'tri'),
        (24, 30, 'start', 6, .6, 'rings'), (24, 430, 'start', 6, 1.6, 'behind'), (760, 58, 'middle', 6, 2.2, 'time'), (760, 90, 'middle', 6, 2.2, 'time2'), (760, 352, 'middle', 6, 3, 'rng'), (760, 392, 'middle', 6, 3.6, 'brg'),
        (345, 122, 'middle', 7, .4, 'four'), (345, 410, 'middle', 7, 1.4, 'near'), (845, 48, 'middle', 7, 2.4, 'false'), (845, 392, 'middle', 7, 3, 'ashore'),
        (612, 78, 'end', 8, .3, 'plan'), (706, 86, 'start', 8, .8, 'gps'), (706, 154, 'start', 8, 1.6, 'bear'), (706, 222, 'start', 8, 2.4, 'radar'), (706, 290, 'start', 8, 3.2, 'sound'), (820, 372, 'middle', 8, 4.2, 'agree')]))
    return wrap_svg(''.join(o))


S = '.an.an-navigation'
ST = range(1, 9)
CSS = ''.join([
    step_css(S, 8),
    f'{S} .nv-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .nv-s{i}' for i in ST) + '{opacity:1}',
    f'{S} .nv-draw{{stroke-dasharray:1;stroke-dashoffset:0}}' + ','.join(f'{S}.c{i} .nv-s{i} .nv-draw' for i in (1, 5, 8)) + '{animation:nv-draw 1.2s var(--w,.4s) ease-out both}@keyframes nv-draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}',
    f'{S}.c1 .nv-bar{{animation:nv-bar 1.4s 2s ease-out both;transform-box:fill-box;transform-origin:0 50%}}@keyframes nv-bar{{from{{transform:scaleX(0)}}to{{transform:none}}}}',
    ','.join(f'{S}.c{i} .nv-s{i} .nv-pop' for i in (2, 4, 5, 8)) + '{animation:nv-pop .8s var(--w,2.4s) ease-out both}@keyframes nv-pop{from{opacity:0}to{opacity:1}}',
    f'{S}.c5 .nv-late{{--w:3.8s}}{S}.c2 .nv-march{{animation:nv-march 1.6s linear infinite}}@keyframes nv-march{{to{{stroke-dashoffset:-22}}}}',
    f'{S}.c4 .nv-go{{animation:nv-go 6s ease-out both}}@keyframes nv-go{{from{{transform:translate(-720px,-120px)}}to{{transform:none}}}}{S}.c4 .nv-flow{{animation:nv-flow 1.8s ease-in-out infinite}}@keyframes nv-flow{{from{{transform:translateY(-10px);opacity:.3}}to{{transform:translateY(8px);opacity:1}}}}',
    f'{S} .nv-sweep{{transform-box:view-box;transform-origin:270px 208px;transform:rotate(100deg)}}{S}.c6 .nv-sweep{{animation:nv-sweep 4s linear infinite}}@keyframes nv-sweep{{from{{transform:none}}to{{transform:rotate(360deg)}}}}',
    f'{S}.c6 .nv-out{{animation:nv-out 3s linear infinite}}@keyframes nv-out{{0%{{transform:none;opacity:1}}48%{{transform:translateX(205px);opacity:1}}50%,to{{transform:translateX(205px);opacity:0}}}}{S}.c6 .nv-back{{animation:nv-back 3s linear infinite}}@keyframes nv-back{{0%,50%{{transform:none;opacity:0}}52%{{opacity:1}}to{{transform:translateX(-195px);opacity:1}}}}',
    f'{S}.c7 .nv-sig{{animation:nv-sig 1.2s linear infinite}}@keyframes nv-sig{{to{{stroke-dashoffset:-19}}}}{S}.c7 .nv-jump{{animation:nv-jump 2.6s 1.2s ease-in-out both}}@keyframes nv-jump{{from{{transform:translate(90px,122px)}}to{{transform:none}}}}',
])

ENTRY = """{ id: 'navigation', cls: 'an-navigation', ms: 12000, words: ['nautical-mile', 'position-fix', 'dead-reckoning', 'variation', 'gnss', 'ecdis'], title: t('Finding the way at sea'), steps: [
      [t('A net around the Earth'), t('Every place has two numbers. Latitude says how far it is north or south of the equator, longitude how far east or west of Greenwich in London. Both are angles, in degrees and minutes. One minute of latitude is one nautical mile, everywhere. A minute of longitude gets shorter towards the poles: at 60° it is only half a mile.')],
      [t('Reading the chart'), t('A chart is a map for ships. Land is yellow, shallow water blue and deep water white. The small numbers are depths in metres. The compass rose gives the directions. You measure distance on the scale at the left or right edge, where one minute of latitude is one mile, and always beside the place where you are.')],
      [t('Three kinds of north'), t('The chart is drawn to true north. A magnetic compass points somewhere else. Variation is the angle between true and magnetic north; it depends on the place, and the chart gives it. Deviation comes from the steel of the ship and depends on her course. Add both when they are east, take them off when they are west.')],
      [t('Dead reckoning'), t('No landmark in sight? Start from the last known position and draw the course. Distance is speed times time: 12 knots for one hour is 12 miles. But wind and current push the ship aside, here 2 miles in that hour. The doubt grows with every hour, so this position needs a check as soon as possible.')],
      [t('A position from bearings'), t('Take the bearing of a landmark that is on the chart and draw it as a line: the ship is somewhere on that line. A second line crosses the first, and there she is. A third line is the check. The three rarely meet in one point, but a small triangle is a good sign. A large one means that something is wrong.')],
      [t('Radar'), t('Radar sends out a short radio pulse and times the echo. One mile out and back takes 12.4 millionths of a second. Radar works in the dark and in fog, and it measures distance better than direction. But it cannot look behind a headland, and rain, waves or a small wooden boat can fool it.')],
      [t('Satellites'), t('GPS and similar systems send time signals. From at least four satellites a receiver works out where it is, most of the time to within about 10 metres. But the signals are weak. They can be drowned out, which is jamming, or faked, which is spoofing. Then the screen shows the ship in the wrong place, sometimes even on land.')],
      [t('Trust it, but check it'), t('The ship\\'s position shows on an electronic chart, on top of the planned track. That is convenient, and it makes people careless. So the officer checks it in another way: a bearing, a radar distance, the depth under the keel. If they agree, sail on. If one does not, find out why before you go further.')]] },"""

c, dv, vr = COMPASS
LAB = {
    'lat': 'Latitude: north or south', 'lon': 'Longitude: east or west', 'minute': 'One minute of longitude', 'm0': 'At the equator: 1 mile', 'm45': 'At 45°: 0.71 mile', 'm60': 'At 60°: 0.50 mile',
    'land': 'Land', 'shoal': 'Shallow', 'depth': 'Depth in metres', 'rose': 'Compass rose', 'mile': '1 minute = 1 mile',
    'tn': 'True north', 'mn': 'Magnetic north', 'cn': 'Compass north', 'cc': f'Compass: 0{c}°', 'dev': f'Deviation: {dv}° east', 'var': f'Variation: {vr}° east', 'tc': f'True course: 0{c + dv + vr}°',
    'last': 'Last known position', 'run': '12 knots, one hour', 'dr': 'Where she should be', 'cur': 'Current: 2 knots', 'real': 'Where she really is', 'doubt': 'The current pushes her aside',
    'light': 'Lighthouse', 'church': 'Church', 'tower': 'Water tower', 'cross': 'She is where the lines cross', 'tri': 'Small triangle: good',
    'rings': 'Rings: distance', 'behind': 'Dashed: nothing seen here', 'time': 'Out and back:', 'time2': '12.4 µs for each mile', 'rng': 'Distance: very exact', 'brg': 'Direction: less exact',
    'four': 'At least four satellites', 'near': 'Within about 10 metres', 'false': 'False signals', 'ashore': 'Ship shown on land',
    'plan': 'Planned track', 'gps': 'GPS', 'bear': 'Bearing', 'radar': 'Radar distance', 'sound': 'Water depth', 'agree': 'All agree: sail on'}
LABELS = ', '.join(f"nv_{k}: t('{v}')" for k, v in LAB.items())

if __name__ == '__main__':
    install('navigation', 'tides', svg(), CSS, ENTRY, LABELS, 8)
