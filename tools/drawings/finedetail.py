"""Fine detail on the side views of all ships: rounder hulls, draught marks, load line, fairleads, bilge keel, anodes,
single windows instead of dark bars, and hand-made extras for the plainest drawings.

    python3 finedetail.py        (rerun-safe: everything it adds carries the mark fd- and is taken out first)

Run it after changes to a side view and before home.py, which copies the container ship and the yacht to the front page.
"""
import pathlib
import re

import polish

import detail as D

P = pathlib.Path(__file__).resolve().parents[2] / 'design' / 'project' / 'Main.dc.html'
N, W, PALE, GREY, STEEL, GOLD, RED, INK = '#0B2233', '#FFFDF8', '#F3F0E8', '#4A5A66', '#8E9CA5', '#C9A24A', '#B8441A', '#1C3A4F'
F = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
SKIP = {'hull', 'bridgeplan', 'engineroom', 'cargohold'}
CARGO = {'container', 'tanker', 'vlcc', 'bulk', 'lng', 'lpg', 'reefer', 'coaster', 'capricorn', 'drillship', 'pipelay', 'heavylift', 'hopper', 'dredger', 'psv', 'cableship', 'ferry', 'dsv', 'research', 'seismic', 'icebreaker'}
SMALL = {'yacht', 'tallship', 'motoryacht', 'pilotboat', 'sarboat', 'ctv', 'fastcat', 'fireboat', 'pushboat', 'submarine', 'floatingdock', 'fishing', 'cutterdredger'}


def outline(d):
    """The hull path as a list of points."""
    pts, p, tok, i, c = [], (0, 0), re.findall(r'[A-Za-z]|-?[\d.]+', d), 0, ''
    num = lambda: float(tok[i])
    while i < len(tok):
        if tok[i].isalpha():
            c = tok[i]; i += 1
            if c == 'Z':
                break                                        # the first outline is enough
            continue
        if c in 'ML':
            p = (float(tok[i]), float(tok[i + 1])); i += 2; pts.append(p)
        elif c == 'H':
            p = (num(), p[1]); i += 1; pts.append(p)
        elif c == 'V':
            p = (p[0], num()); i += 1; pts.append(p)
        elif c == 'Q':
            a = (float(tok[i]), float(tok[i + 1])); b = (float(tok[i + 2]), float(tok[i + 3])); i += 4
            pts += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * a[0] + t * t * b[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * a[1] + t * t * b[1]) for t in (k / 10 for k in range(1, 11))]
            p = b
        elif c == 'C':
            a, b, e = [(float(tok[i + k]), float(tok[i + k + 1])) for k in (0, 2, 4)]; i += 6
            pts += [tuple((1 - t) ** 3 * p[q] + 3 * t * (1 - t) ** 2 * a[q] + 3 * t * t * (1 - t) * b[q] + t ** 3 * e[q] for q in (0, 1)) for t in (k / 12 for k in range(1, 13))]
            p = e
        else:
            raise ValueError(c)
    return pts


def span(pts, y):
    """Where the hull begins and ends at height y."""
    xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1]) if (a[1] <= y) != (b[1] <= y)]
    return (min(xs), max(xs)) if len(xs) > 1 else None


def column(pts, x):
    """Top and bottom of the hull at x."""
    ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:] + pts[:1]) if (a[0] <= x) != (b[0] <= x)]
    return (min(ys), max(ys)) if len(ys) > 1 else None


def ticks(x, y0, y1, side):
    d = ''.join(f'M{F(x)} {F(y)} h{F((6 if k % 2 == 0 else 3.5) * side)} ' for k, y in enumerate(range(int(y0), int(y1), 6)))
    return f'<path d="{d.strip()}" stroke="{W}" stroke-opacity=".85" stroke-width="1.3" fill="none"></path>'


def rail(x0, x1, y, h=9, color=PALE):
    n = max(2, round((x1 - x0) / 9)); w = (x1 - x0) / n
    return (f'<path d="M{F(x0)} {F(y - h)} H{F(x1)} M{F(x0)} {F(y - h / 2)} H{F(x1)} ' + ' '.join(f'M{F(x0 + w * i)} {F(y)} v{F(-h)}' for i in range(n + 1)) + f'" stroke="{color}" stroke-width="1" fill="none"></path>')


def door(x, y, w=6, h=13):
    return f'<rect x="{F(x)}" y="{F(y - h)}" width="{w}" height="{h}" rx="1.5" fill="#C9BFA9" stroke="{N}" stroke-width=".8"></rect><circle cx="{F(x + w - 1.6)}" cy="{F(y - h / 2)}" r=".8" fill="{N}"></circle>'


def rows(x, y, n, step, w, h, m=1, dy=0, fill=INK):
    return f'<g fill="{fill}">' + ''.join(f'<rect x="{F(x + i * step)}" y="{F(y + j * dy)}" width="{w}" height="{h}" rx="1"></rect>' for j in range(m) for i in range(n)) + '</g>'


def bitts(x, y):
    return f'<path d="M{F(x)} {F(y)} v-6 M{F(x + 6)} {F(y)} v-6 M{F(x - 2)} {F(y - 5.5)} h4 M{F(x + 4)} {F(y - 5.5)} h4" stroke="{N}" stroke-width="2.2" fill="none"></path>'


def winch(x, y):
    return f'<path d="M{F(x - 8)} {F(y)} h16 v-3 h-16 Z" fill="{GREY}"></path><circle cx="{F(x)}" cy="{F(y - 7)}" r="6" fill="{GOLD}" stroke="{N}" stroke-width="1.2"></circle><circle cx="{F(x)}" cy="{F(y - 7)}" r="2" fill="{N}"></circle>'


def raft(x, y):
    return f'<rect x="{F(x)}" y="{F(y - 7)}" width="13" height="6" rx="3" fill="{W}" stroke="{N}" stroke-width=".9"></rect><path d="M{F(x + 4)} {F(y - 7)} v6 M{F(x + 9)} {F(y - 7)} v6 M{F(x + 2)} {F(y)} h9" stroke="{N}" stroke-width=".9"></path>'


def buoy(x, y):
    return f'<circle cx="{F(x)}" cy="{F(y)}" r="2.6" fill="none" stroke="#E07B2A" stroke-width="1.8"></circle>'


def cut(x, y, w, h, inner):
    """A window in the hull, drawn like the ones in the other ships."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#E8E2D4"></rect><path d="' + ' '.join(f'M{F(x + 14 * i)} {y} v{h}' for i in range(1, int(w / 14) + 1)) + f'" stroke="{INK}" stroke-opacity=".12"></path>'
            + inner + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{N}" stroke-width="2" stroke-dasharray="6 4"></rect>')


def tank(x, y, w, h, level, color):
    t = y + h * (1 - level)
    return f'<rect x="{F(x)}" y="{F(t)}" width="{F(w)}" height="{F(y + h - t)}" fill="{color}"></rect><path d="M{F(x)} {F(t)} h{F(w)}" stroke="{W}" stroke-opacity=".5" stroke-width="1.4"></path><rect x="{F(x)}" y="{F(y)}" width="{F(w)}" height="{F(h)}" fill="none" stroke="{INK}" stroke-width="2.4"></rect>'


def pod(x, y):
    """An azimuth thruster under the bottom."""
    return f'<path d="M{F(x - 5)} {F(y)} h10 l-2 9 h-6 Z" fill="{GREY}" stroke="{N}" stroke-width="1"></path><rect x="{F(x - 13)}" y="{F(y + 9)}" width="22" height="9" rx="4.5" fill="{STEEL}" stroke="{N}" stroke-width="1.1"></rect><path d="M{F(x - 16)} {F(y + 5)} v17" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"></path>'


def floors(x0, x1, ys):
    return '<path d="' + ' '.join(f'M{x0 - 2} {y} H{x1 + 2}' for y in ys) + f'" stroke="{N}" stroke-opacity=".35" stroke-width="1.6"></path>'


# ---- hand-made extras: 'over' is drawn above the ship (below the numbered dots), 'in' right after the hull
def container():
    h = f'<rect x="150" y="30" width="70" height="120" fill="{PALE}" stroke="{N}" stroke-width="1.2"></rect>' + floors(150, 220, range(45, 150, 15)) + rows(156, 34, 8, 7.8, 4, 6, 7, 15) + ''.join(door(153, y, 5, 10) for y in (150,)) + buoy(214, 141) + buoy(214, 111)
    h += f'<path d="M140 20 h90 v10 h-90 Z" fill="{PALE}" stroke="{N}" stroke-width="1.2"></path><rect x="196" y="9" width="30" height="11" fill="{PALE}" stroke="{N}" stroke-width="1"></rect>' + rows(199, 11, 5, 5.2, 4, 5) + f'<path d="M178 20 V2 M170 7 h16 M172 12 h12" stroke="{N}" stroke-width="1.8"></path>'
    fun = f'<path d="M99 70 v-8 M107 70 v-11 M115 70 v-9 M122 70 v-6" stroke="{GREY}" stroke-width="3.4"></path><path d="M98 100 h30 M98 106 h30 M98 112 h30" stroke="{W}" stroke-opacity=".3" stroke-width="1.4"></path>'
    boat = f'<path d="M52 150 v-14 l6 -6 M84 150 v-14 l-6 -6" stroke="{PALE}" stroke-width="2.4" fill="none"></path><path d="M50 128 q18 14 36 0 l-3 -6 q-15 -8 -30 0 Z" fill="#E07B2A" stroke="{N}" stroke-width="1.2"></path>' + rows(58, 122, 4, 6, 3.4, 3)
    # folds and door ends of the boxes on deck
    ribs = 'M' + ' M'.join(f'{x} 72 V149' for x in range(244, 860, 5) if x % 20) + ' M' + ' M'.join(f'{x} 52 V70' for x in range(284, 800, 5) if x % 20)
    return {'over': h + fun + boat + f'<path d="{ribs}" stroke="{N}" stroke-opacity=".16" stroke-width="1"></path>' + winch(925, 134) + bitts(944, 133) + rail(884, 916, 137) + f'<path d="M908 136 V104 M902 112 h12" stroke="{GOLD}" stroke-width="3"></path>'}


def tanker():
    h = f'<rect x="111" y="46" width="108" height="105" fill="{PALE}"></rect>' + floors(112, 218, (66, 87, 108, 129)) + rows(119, 50, 11, 8.7, 4.4, 8) + rows(119, 72, 11, 8.7, 4.4, 7, 2, 21) + rows(119, 114, 7, 8.7, 4.4, 7) + door(114, 150) + buoy(128, 136) + f'<path d="M110 40 V152 M220 40 V152" stroke="{N}" stroke-width="1.2"></path>'
    deck = f'<rect x="189" y="132" width="28" height="20" fill="#C9BFA9" stroke="{N}" stroke-width="1"></rect><path d="M193 150 v-8 h20 v8 Z" fill="{GREY}"></path>'
    man = ''.join(f'<path d="M{x} 160 v-7 h10 v7" fill="{GREY}" stroke="{N}" stroke-width="1"></path><path d="M{x + 5} 153 v-4" stroke="{N}" stroke-width="1.6"></path>' for x in (300, 420, 480, 640, 700, 820))
    pipes = f'<path d="M270 156 H862" stroke="{STEEL}" stroke-width="3"></path><path d="M270 152 H862" stroke="{RED}" stroke-width="1.6"></path>' + ''.join(f'<circle cx="{x}" cy="156" r="2.6" fill="{GOLD}" stroke="{N}" stroke-width=".9"></circle>' for x in range(330, 860, 66))
    er = cut(132, 178, 98, 82, f'<path d="M134 206 H228" stroke="{GREY}" stroke-width="2.4"></path>' + rail(136, 226, 205, 8, GREY) + D.genset(142, 212, 78, 46))
    return {'in': er, 'over': h + deck + pipes + man + winch(905, 148) + bitts(936, 146) + bitts(66, 160)}


def uptake_in(x, y0, y1):
    """The exhaust pipe inside the hull, from the engine to the deck."""
    return f'<path d="M{x} {y0} V{y1}" stroke="{N}" stroke-width="7"></path><path d="M{x} {y0} V{y1}" stroke="{STEEL}" stroke-width="5"></path><path d="M{x - 4.5} {y1 + 14} h9 M{x - 4.5} {y1 + 34} h9" stroke="{N}" stroke-width="1"></path>'


def bulk():
    # holds filled to a wide heap, a ladder and frames in each; hatch coamings and ribs; the floors of the engine room
    t = ''
    for k in range(7):
        a = 232 + 88 * k; top = 176 if k % 2 == 0 else 188
        t += f'<path d="M{a} 266 V{top + 28} L{a + 34} {top + 4} Q{a + 42} {top - 1} {a + 50} {top + 4} L{a + 84} {top + 28} V266 Z" fill="#8B7B66" stroke="{N}" stroke-opacity=".5" stroke-width="1"></path>'
        t += f'<path d="M{a + 43} {top + 1} L{a + 50} {top + 4} L{a + 84} {top + 28} V266 H{a + 62} Q{a + 66} {top + 40} {a + 43} {top + 1} Z" fill="{N}" fill-opacity=".13"></path>'
        t += '<path d="' + ' '.join(f'M{a + 8 + (j * 29 + k * 13) % 70} {top + 50 + (j * 17) % (212 - top)} h{2 + j % 3}' for j in range(16)) + f'" stroke="{N}" stroke-opacity=".35" stroke-width="1.5" stroke-linecap="round"></path>'
        t += '<path d="' + ' '.join(f'M{a + q} 148 V{top + 12}' for q in (22, 62)) + f'" stroke="{N}" stroke-opacity=".12" stroke-width="3"></path>'
        t += f'<path d="M{a + 4} 148 V{top + 25} M{a + 9} 148 V{top + 21} ' + ' '.join(f'M{a + 4} {y} h5' for y in range(153, top + 21, 6)) + f'" stroke="{STEEL}" stroke-width="1"></path>'
        t += '<path d="' + ' '.join(f'M{a + 8 + q} 125 v12' for q in (8, 17, 26, 42, 51, 60)) + f'" stroke="{N}" stroke-opacity=".3" stroke-width="1.2"></path><path d="M{a + 4} 141 h76" stroke="{STEEL}" stroke-width="2.4"></path>'
    er = platform(74, 206, 176, (82, 112)) + platform(74, 206, 201, (82,)) + uptake_in(192, 218, 148)
    h = floors(66, 170, (76, 94, 112)) + door(72, 140) + door(157, 140) + buoy(112, 131) + buoy(128, 131)
    return {'over': t + er + bottomfloors(246, 846, 268, 16, (740,)) + h + winch(906, 126) + bitts(938, 126) + bitts(66, 140)}


def vlcc():
    # inside: web frames, a ladder, the suction pipe and heating coils in every tank, the floors of the double bottom, levels in the engine room
    t = ''
    for i in range(5):
        x = 236 + i * 122
        t += '<path d="' + ' '.join(f'M{x + k} 167 V267' for k in (24, 47, 71, 94)) + f'" stroke="{W}" stroke-opacity=".13" stroke-width="3"></path><path d="M{x + 1} 186 h116" stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.6"></path>'
        t += f'<path d="M{x + 7} 167 V266 M{x + 12} 167 V266 ' + ' '.join(f'M{x + 7} {y} h5' for y in range(172, 266, 6)) + f'" stroke="{STEEL}" stroke-width="1"></path>'
        t += f'<path d="M{x + 107} 160 V262 M{x + 101} 262 h12 M{x + 98} 266 h18" stroke="{STEEL}" stroke-width="2.6"></path><path d="M{x + 18} 264 ' + ' '.join('q4 -5 8 0' for _ in range(9)) + f'" stroke="{RED}" stroke-width="1.5" fill="none"></path>'
    t += '<path d="' + ' '.join(f'M{x} 269 V285' for x in range(256, 846, 20) if abs(x - 740) > 14) + f'" stroke="{INK}" stroke-opacity=".45" stroke-width="1.6"></path>'
    t += f'<path d="M76 196 H172 M76 217 H172" stroke="{GREY}" stroke-width="2.4"></path>' + rail(76, 172, 195, 8, GREY) + f'<rect x="82" y="184" width="22" height="11" rx="1.5" fill="#5E7F6A" stroke="{N}" stroke-width=".9"></rect><rect x="134" y="184" width="22" height="11" rx="1.5" fill="#5E7F6A" stroke="{N}" stroke-width=".9"></rect>'
    # on deck: tank hatches, pressure valves, winches, the gauge on the manifold, doors, radars, a satellite dome
    o = ''.join(f'<path d="M{x} 160 v-6 h13 v6 Z" fill="{GREY}" stroke="{N}" stroke-width="1"></path><path d="M{x - 2} 154 h17" stroke="{N}" stroke-width="2"></path><path d="M{x + 26} 160 V146" stroke="{PALE}" stroke-width="2.4"></path><circle cx="{x + 26}" cy="145" r="2.8" fill="{RED}" stroke="{N}" stroke-width=".8"></circle>' for x in (262, 384, 640, 780))
    o += winch(448, 160) + winch(706, 160) + winch(905, 149) + bitts(940, 147) + bitts(66, 160) + rail(856, 890, 150) + floors(64, 164, (102, 120, 139)) + door(70, 159) + door(150, 159) + buoy(118, 150) + buoy(142, 150)
    o += f'<path d="M84 64 V52 M76 54 h16" stroke="{N}" stroke-width="1.8"></path><circle cx="136" cy="59" r="4.5" fill="{W}" stroke="{N}" stroke-width="1"></circle><path d="M176 160 v-15 h18 v15 Z" fill="{PALE}" stroke="{N}" stroke-width="1.2"></path>' + door(182, 159, 6, 11)
    o += ''.join(f'<circle cx="{x}" cy="146" r="4.2" fill="none" stroke="{GOLD}" stroke-width="1.6"></circle>' for x in (500, 532))
    return {'over': t + o}                                   # this hull is drawn with its own cut, over anything put inside


def bottomfloors(x0, x1, y, h, skip=()):
    """The floors (upright plates) in a double bottom."""
    return '<path d="' + ' '.join(f'M{x} {y} v{h}' for x in range(x0, x1, 20) if all(abs(x - k) > 14 for k in skip)) + f'" stroke="{INK}" stroke-opacity=".4" stroke-width="1.5"></path>'


def platform(x0, x1, y, sets=()):
    """A floor in the engine room with its rail and small machines."""
    return f'<path d="M{x0} {y} H{x1}" stroke="{GREY}" stroke-width="2.4"></path>' + rail(x0, x1, y - 1, 8, GREY) + ''.join(f'<rect x="{x}" y="{y - 12}" width="22" height="11" rx="1.5" fill="#5E7F6A" stroke="{N}" stroke-width=".9"></rect>' for x in sets)


def capricorn():
    boxes = '<path d="' + ' '.join(f'M{x} {y + 3} v18' for y, a, b in ((88, 302, 450), (65, 327, 425)) for x in range(a + 5, b, 7) if abs(x - 375) > 12) + f'" stroke="{N}" stroke-opacity=".28" stroke-width="1.6"></path>'
    hatch = '<path d="' + ' '.join(f'M{x} 114 V127' for x in range(292, 846, 24) if min(abs(x - 553), abs(x - 749)) > 13) + f'" stroke="{GREY}" stroke-opacity=".6" stroke-width="1.4"></path><path d="M268 119 H540 M566 119 H736 M762 119 H848" stroke="{W}" stroke-opacity=".6" stroke-width="1.6"></path>'
    hold = ''.join(f'<circle cx="{x}" cy="224" r="{r}" fill="none" stroke="{GREY}" stroke-opacity=".55" stroke-width="1.2"></circle>' for x in (680, 716, 788, 824) for r in (4, 9, 13)) + ''.join(f'<circle cx="{x}" cy="212" r="{r}" fill="{f}" stroke="{STEEL}" stroke-width="1.4"></circle>' for x in (330, 420) for r, f in ((8, 'none'), (3.6, '#E8E2D4')))
    hold += '<path d="M284 142 V248 M290 142 V248 ' + ' '.join(f'M284 {y} h6' for y in range(148, 248, 7)) + f'" stroke="{STEEL}" stroke-width="1.1"></path>' + bottomfloors(290, 846, 251, 10, (749,)) + f'<path d="M308 244 l10 -10 M432 244 l-10 -10" stroke="{RED}" stroke-width="1.6"></path>'
    house = floors(120, 240, (70, 91, 112)) + door(124, 126) + door(228, 126) + rows(108, 39, 3, 6, 4.4, 5) + rows(142, 39, 9, 7, 5, 5) + rows(228, 39, 3, 6, 4.4, 5)
    return {'over': boxes + hatch + hold + house + winch(884, 105) + bitts(942, 104)}


def lng():
    t = ''
    for x in (300, 455, 610, 765):
        # the skirt that carries the sphere, the pump tower with its ladder, plates of the cover, the handrail over the top
        t += '<path d="' + ' '.join(f'M{x + d} {y} V267' for d, y in ((-63, 190), (63, 190), (-50, 212), (50, 212), (-36, 226), (36, 226), (-20, 233), (20, 233))) + f'" stroke="{STEEL}" stroke-width="2.4"></path><path d="M{x - 65} 246 h130" stroke="{STEEL}" stroke-width="1.6"></path>'
        t += f'<path d="M{x - 4} 106 V221 M{x + 4} 106 V221 ' + ' '.join(f'M{x - 4} {y} h8' for y in range(158, 222, 7)) + f'" stroke="{GREY}" stroke-width="1.1"></path><path d="M{x - 9} 222 h18 v5 h-18 Z" fill="{GREY}"></path>'
        t += f'<path d="M{x - 34} 150 Q{x - 30} 116 {x - 8} 103 M{x + 34} 150 Q{x + 30} 116 {x + 8} 103 M{x - 57} 134 H{x + 57}" stroke="{N}" stroke-opacity=".2" stroke-width="1.4" fill="none"></path>'
    walk = ''.join(f'<path d="M{a} 90 h{b - a} M{a} 82 h{b - a} ' + ' '.join(f'M{F(a + (b - a) * k / 9)} 82 v8' for k in range(10)) + f'" stroke="{GREY}" stroke-width="1.5"></path>' for a, b in ((170, 291), (309, 446), (464, 601), (619, 756)))
    pipes = ''.join(f'<path d="M{x} 97 C{x + 50} 97 {x + 45} 137 {x + 77} 137 C{x + 110} 137 {x + 100} 97 {x + 155} 97" stroke="{STEEL}" stroke-width="3" fill="none"></path>' for x in (300, 610))
    er = platform(76, 176, 192, (84, 116)) + bottomfloors(246, 846, 269, 16, (740,))
    h = floors(66, 170, (92, 111, 129)) + door(72, 149) + door(157, 149) + buoy(112, 141) + buoy(128, 141)
    return {'over': t + pipes + walk + er + h + winch(905, 137) + bitts(936, 136) + bitts(66, 150)}


def lpg():
    t = ''
    for x in (292, 476, 660):
        t += '<path d="' + ' '.join(f'M{x + d} 169 V245' for d in (62, 85, 108)) + f' M{x + 18} 184 H{x + 152} M{x + 18} 230 H{x + 152}" stroke="{N}" stroke-opacity=".16" stroke-width="1.4"></path>'
        t += f'<path d="M{x + 24} 246 h28 M{x + 119} 246 h28" stroke="#8E6F4E" stroke-width="4"></path><circle cx="{x + 14}" cy="207" r="6" fill="#C9D3DA" stroke="{N}" stroke-width="1.1"></circle>'
        t += f'<path d="M{x + 71} 155 v-8 h14 v8 Z" fill="{RED}" stroke="{N}" stroke-width=".9"></path><path d="M{x + 78} 147 v-6" stroke="{GREY}" stroke-width="2.4"></path>'
    # a window in the middle tank shows the liquid gas and the pump
    t += f'<rect x="530" y="180" width="62" height="56" rx="12" fill="#D7E6EE" stroke="{N}" stroke-width="1.6" stroke-dasharray="5 3"></rect><path d="M531 202 H591 V224 Q591 235 580 235 H542 Q531 235 531 224 Z" fill="#7FA9C0"></path><path d="M561 168 V228" stroke="{GREY}" stroke-width="3"></path><path d="M554 228 h14 v5 h-14 Z" fill="{GREY}"></path>'
    deck = f'<path d="M292 146 H480 M532 146 H838" stroke="{STEEL}" stroke-width="2.4"></path><path d="M292 143 H480 M532 143 H838" stroke="{GOLD}" stroke-width="1.5"></path>' + ''.join(f'<circle cx="{x}" cy="146" r="2.6" fill="{GOLD}" stroke="{N}" stroke-width=".9"></circle>' for x in (320, 402, 440, 590, 676, 760, 800))
    comp = door(268, 149, 6, 12) + f'<path d="M232 118 h44 M236 114 h10 v-5 h-10 Z M258 114 h10 v-5 h-10 Z" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></path><path d="M276 132 h18 v14" stroke="{STEEL}" stroke-width="3" fill="none"></path>'
    h = floors(116, 226, (86, 104, 122)) + door(120, 149) + door(214, 149) + buoy(150, 143) + buoy(180, 143)
    return {'over': t + deck + comp + h + platform(124, 246, 190, (206,)) + bottomfloors(300, 838, 269, 16, (560,)) + winch(890, 150) + bitts(915, 150) + bitts(62, 150)}


def reefer():
    t = ''
    for i in range(4):
        x = 214 + i * 158
        # insulation round the hold, folds of the containers, the edge of the hatch cover, fan blades, the arrows of the cold air
        t += f'<path d="M{x + 1} 148 H{x + 141} M{x + 1} 266 H{x + 141}" stroke="#E9D9A6" stroke-width="3.4"></path>'
        t += '<path d="' + ' '.join(f'M{x + 28 + 48 * j + k} {y + 3} v8' for j in (0, 1) for y in (98, 112) for k in range(14, 45, 5)) + f'" stroke="{N}" stroke-opacity=".25" stroke-width="1.3"></path>'
        t += f'<path d="M{x + 30} 131 h90" stroke="{W}" stroke-opacity=".5" stroke-width="1.4"></path>'
        t += ''.join(f'<path d="M{x + 146} {y} v9 l-2.500 -3 M{x + 146} {y + 9} l2.500 -3" stroke="{W}" stroke-width="1.3" fill="none"></path>' for y in (154, 210, 240) if not (i == 2 and y == 210)) + ''.join(f'<path d="M{x + 141} {y} h-10 l3 -2.500 M{x + 131} {y} l3 2.500" stroke="#4E8FB3" stroke-width="1.3" fill="none"></path>' for y in (155, 185, 215, 245))
    h = floors(66, 170, (81, 99, 117)) + door(72, 140) + door(157, 140) + buoy(112, 131) + buoy(128, 131)
    comp = platform(76, 170, 188, (84, 116)) + f'<path d="M184 186 V152 H214 M202 186 V160 H214" stroke="#4E8FB3" stroke-width="2.4" fill="none"></path>'
    return {'over': t + h + comp + bottomfloors(230, 846, 270, 14) + winch(906, 126) + bitts(938, 126) + bitts(66, 140)}


def coaster():
    hold = '<path d="' + ' '.join(f'M{x} 152 V278' for x in range(222, 842, 22) if abs(x - 480) > 14) + f'" stroke="{GREY}" stroke-opacity=".22" stroke-width="3"></path>'
    # a second layer of coils, rings and lashings, straps and ends of the timber
    coils = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{N}" stroke-width="1"></circle>' for x, y in ((348, 231), (384, 231)) for r, f in ((16, '#A39382'), (6, '#EDE6D6'))) + ''.join(f'<circle cx="{x}" cy="{y}" r="11" fill="none" stroke="{N}" stroke-opacity=".3"></circle>' for x, y in [(222 + 36 * i, 262) for i in range(6)] + [(348, 231), (384, 231)])
    wood = '<path d="' + ' '.join(f'M{x} {y} v{258 - y}' for a, y in ((440, 192), (536, 192), (632, 192), (728, 214)) for x in (a + 18, a + 74) if not (a == 632 and x == 706)) + f'" stroke="{N}" stroke-width="1.8"></path><path d="' + ' '.join(f'M{a + 4} {y} h84' for a, t in ((440, 0), (536, 0), (632, 0), (728, 1)) for y in (198, 209, 220, 231, 242, 253)[2 * t:] if not (a == 632 and y == 209)) + f'" stroke="#7A5A34" stroke-opacity=".5" stroke-width="1"></path>'
    lad = '<path d="M824 152 V276 M830 152 V276 ' + ' '.join(f'M824 {y} h6' for y in range(158, 276, 7)) + f'" stroke="{GREY}" stroke-width="1.2"></path>'
    hatch = '<path d="' + ' '.join(f'M{x} 125 v7' for x in list(range(212, 516, 12)) + list(range(612, 838, 12)) if abs(x - 760) > 13) + f'" stroke="{N}" stroke-opacity=".35" stroke-width="1.3"></path>'
    h = floors(56, 190, (113,)) + door(60, 139) + buoy(120, 128) + f'<path d="M112 64 h14 M112 72 h14 M112 80 h14 M112 88 h14" stroke="{GREY}" stroke-width="1.4"></path>'
    return {'over': hold + coils + wood + lad + hatch + h + platform(72, 186, 188, (80,)) + bitts(934, 111) + bitts(58, 140)}


def heavylift():
    # on the rig: a derrick on its drill floor, a helideck, a crane, cabins; in the hull: frames, pumps and pipes; on deck: a grid
    d = f'<path d="M512 121 h84 v-12 h-84 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path><path d="M530 109 L546 30 H562 L578 109 ' + ' '.join(f'M{F(530 + 16 * k / 5)} {F(109 - 79 * k / 5)} L{F(578 - 16 * (k + 1) / 5)} {F(109 - 79 * (k + 1) / 5)} M{F(578 - 16 * k / 5)} {F(109 - 79 * k / 5)} L{F(530 + 16 * (k + 1) / 5)} {F(109 - 79 * (k + 1) / 5)}' for k in range(5)) + f'" stroke="{RED}" stroke-width="2.2" fill="none"></path><path d="M543 30 h22 v-6 h-22 Z" fill="{N}"></path>'
    cab = f'<rect x="312" y="92" width="86" height="48" fill="{PALE}" stroke="{N}" stroke-width="1.4"></rect>' + rows(319, 98, 8, 9.4, 5, 5, 3, 14) + f'<path d="M172 108 H236 M184 108 L206 128 M224 108 L206 128" stroke="{GREY}" stroke-width="3.4" fill="none"></path>'
    crane = f'<path d="M680 140 v-26" stroke="{GOLD}" stroke-width="8"></path><path d="M680 114 L738 78 v20" stroke="{N}" stroke-width="2.6" fill="none"></path><rect x="672" y="106" width="16" height="11" fill="{GOLD}" stroke="{N}" stroke-width="1"></rect>'
    side = '<path d="' + ' '.join(f'M{x} 153 v31' for x in range(214, 690, 14) if abs(x - 445) > 14) + f'" stroke="{N}" stroke-opacity=".16" stroke-width="1.3"></path>' + rail(296, 414, 140, 7, GREY)
    tanks = ''.join('<path d="' + ' '.join(f'M{x + k} 207 V281' for k in (21, 42, 62, 83) if abs(x + k - 480) > 13) + f'" stroke="{W}" stroke-opacity=".28" stroke-width="2.6"></path><path d="M{x + 92} 208 V274 M{x + 86} 275 h12" stroke="{GREY}" stroke-width="2.2"></path>' for x in range(116, 740, 110))
    h = floors(820, 930, (84, 103, 121)) + door(916, 149) + f'<path d="M50 116 h40 M50 150 h40 M50 170 h40" stroke="{N}" stroke-opacity=".3" stroke-width="1.4"></path>' + door(80, 195) + rail(48, 94, 96, 8, GREY)
    return {'over': d + cab + crane + side + tanks + h + bitts(110, 196) + bitts(750, 196) + bitts(780, 196)}


# the same for the view from above, on the deck and below the numbered dots
def deck(rows, hatch, valve, extra=''):
    """Tank hatches and pressure valves in rows across the deck; rows: x of every row of tanks."""
    o = ''
    for x in rows:
        o += ''.join(f'<circle cx="{F(x + hatch[0])}" cy="{186 + s * y}" r="4.6" fill="{GREY}" stroke="{N}" stroke-width="1"></circle><circle cx="{F(x + hatch[0])}" cy="{186 + s * y}" r="1.8" fill="{STEEL}"></circle>' for y in hatch[1:] for s in (1, -1))
        o += ''.join(f'<circle cx="{F(x + valve[0])}" cy="{186 + s * y}" r="2.8" fill="{RED}" stroke="{N}" stroke-width=".9"></circle>' for y in valve[1:] for s in (1, -1))
    return o + extra


def drum(x, y):
    return f'<rect x="{x - 9}" y="{y - 5}" width="18" height="10" rx="2" fill="{GREY}" stroke="{N}" stroke-width="1"></rect><path d="M{x - 4} {y - 5} v10 M{x} {y - 5} v10 M{x + 4} {y - 5} v10" stroke="{GOLD}" stroke-width="1.6"></path>'


def flanges(x0, x1, n, y):
    w = (x1 - x0) / (n - 1)
    return ''.join(f'<path d="M{F(x0 + w * i)} {186 - y} V{186 + y}" stroke="{RED}" stroke-width="2.2"></path><path d="M{F(x0 + w * i - 2.6)} {186 - y} h5.2 M{F(x0 + w * i - 2.6)} {186 + y} h5.2" stroke="{N}" stroke-width="2.4"></path>' for i in range(n))


def vlccT():
    lines = '<path d="' + ' '.join(f'M{x} 104 V268' for x in (354, 476, 598, 720)) + f' M232 150 H846 M232 222 H846" stroke="{N}" stroke-opacity=".28" stroke-width="1.6" stroke-dasharray="7 5"></path>'
    return lines + deck((236, 358, 480, 602, 724), (92, 24, 58), (24, 58), drum(290, 117) + drum(290, 255) + drum(412, 117) + drum(412, 255) + drum(662, 117) + drum(662, 255) + drum(778, 117) + drum(778, 255) + flanges(505, 526, 4, 58))


def tankerT():
    lines = '<path d="' + ' '.join(f'M{x} 104 V268' for x in (383, 503, 623, 743)) + f'" stroke="{N}" stroke-opacity=".28" stroke-width="1.6" stroke-dasharray="7 5"></path>'
    return lines + deck((262, 382, 502, 622, 742), (64, 50), (96, 50), drum(300, 255) + drum(474, 117) + drum(474, 255) + drum(738, 117) + drum(738, 255) + flanges(541, 579, 6, 54))


def drillship():
    er = cut(112, 196, 176, 76, D.genset(118, 216, 78, 50) + D.genset(202, 216, 78, 50))
    mud = cut(330, 190, 130, 82, ''.join(tank(336 + 41 * i, 206, 36, 60, l, c) for i, (l, c) in enumerate(((.8, '#7B5B3F'), (.65, '#8F7A5C'), (.9, '#5F9DB8')))) + f'<path d="M340 198 H454" stroke="{GREY}" stroke-width="4"></path>')
    pool = f'<rect x="484" y="150" width="42" height="138" fill="#5B95AE" stroke="{N}" stroke-width="2"></rect><path d="M484 232 q5 -4 10.500 0 t10.500 0 t10.500 0 t10.500 0" stroke="{W}" stroke-width="1.6" fill="none"></path><path d="M505 150 V288" stroke="{GREY}" stroke-width="7"></path><path d="M505 150 V288" stroke="{GOLD}" stroke-width="7" stroke-dasharray="3 21"></path>'
    riser = cut(552, 190, 190, 82, ''.join(f'<path d="M560 {y} H734" stroke="{GREY}" stroke-width="8"></path><path d="M560 {y} H734" stroke="{GOLD}" stroke-width="8" stroke-dasharray="4 38" stroke-dashoffset="-14"></path>' for y in (204, 216, 228, 240, 252, 264)))
    pods = ''.join(pod(x, y) for x, y in ((150, 288), (230, 288), (310, 288), (700, 288), (780, 288), (860, 288)))
    return {'in': er + mud + pool + riser, 'under': pods, 'over': bitts(940, 135) + rail(330, 440, 150, 9, GREY) + drillX()}


def pipelay():
    er = cut(700, 196, 172, 76, D.genset(706, 216, 78, 50) + D.genset(788, 216, 78, 50))
    coil = lambda x: f'<path d="M{x - 66} 262 h132 v8 h-132 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path>' + ''.join(f'<rect x="{x - 58}" y="{y}" width="116" height="7" rx="3.500" fill="{GOLD}" stroke="#7A5F2A" stroke-width="1"></rect>' for y in (212, 220, 228, 236, 244, 252)) + f'<path d="M{x - 8} 260 V200 h16 V260 Z" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></path>'
    hold = cut(250, 190, 330, 88, coil(332) + coil(498))
    return {'in': er + hold, 'under': ''.join(pod(x, 288) for x in (160, 240, 640, 720, 800)), 'over': winch(925, 134) + bitts(944, 133) + pipelayX()}


def fpso():
    t = ''.join(tank(410 + 88 * i, 164, 82, 84, l, c) for i, (l, c) in enumerate(((.75, '#4A3526'), (.9, '#4A3526'), (.5, '#4A3526'), (.8, '#4A3526'), (.62, '#4A3526'))))
    return {'in': cut(406, 158, 450, 100, t + f'<rect x="408" y="250" width="446" height="7" fill="#7FB0C5"></rect>'), 'over': fpsoX()}


def tug():
    tyre = lambda x, y: f'<path d="M{x} {y - 6} v-9" stroke="{GREY}" stroke-width="1.4"></path><circle cx="{x}" cy="{y}" r="5" fill="none" stroke="#1E262B" stroke-width="3.6"></circle>'
    stem = f'<path d="M203 280 h36 l-6 26 h-24 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path>'
    house = ''.join(f'<path d="M{x} 81 v12" stroke="{PALE}" stroke-width="2.4"></path>' for x in range(591, 688, 19)) + door(526, 206) + buoy(545, 196) + buoy(708, 196) + rail(700, 718, 138, 9, GREY) + rail(521, 559, 138, 9, GREY) + ''.join(f'<circle cx="{x}" cy="117" r="4" fill="{INK}" stroke="{STEEL}" stroke-width="1.4"></circle>' for x in range(580, 690, 20))
    return {'under': stem, 'over': house + ''.join(tyre(x, 214) for x in range(150, 296, 36)) + ''.join(tyre(x, 214) for x in range(580, 760, 36)) + bitts(132, 194) + bitts(330, 194) + f'<path d="M490 110 h28 M490 126 h28" stroke="{W}" stroke-opacity=".3" stroke-width="1.4"></path>'}


# dark bars that stand for a row of windows get frames, so single windows show: x, y, width, height
BARS = {'frigate': ((608, 96, 74, 12),), 'capricorn': ((130, 58, 98, 6), (130, 78, 98, 6), (130, 98, 98, 6)), 'ahts': ((605, 48, 265, 10), (580, 80, 290, 7), (580, 104, 290, 7)), 'bulk': ((72, 60, 92, 9),), 'vlcc': ((70, 72, 88, 9),), 'lng': ((72, 58, 92, 9),),
        'ferry': ((784, 44, 96, 12), (260, 70, 600, 8), (120, 95, 768, 8), (120, 120, 774, 8), (120, 145, 180, 8), (640, 145, 256, 8)), 'reefer': ((72, 48, 92, 9),), 'roro': ((796, 42, 98, 9),), 'heavylift': ((826, 68, 98, 9),), 'cruise': ((808, 58, 94, 10),),
        'cattle': ((796, 44, 84, 9),), 'icebreaker': ((546, 50, 188, 12),), 'dredger': ((766, 54, 98, 9),), 'cableship': ((726, 58, 128, 9),), 'carrier': ((648, 48, 80, 10),), 'lpg': ((122, 70, 98, 9), (124, 48, 48, 7)), 'research': ((634, 104, 204, 9),), 'wtiv': ((878, 84, 64, 9),)}


def frames(i):
    out = []
    for x, y, w, h in BARS.get(i, ()):
        bridge = h > 8.5; n = max(2, round(w / (13 if bridge else 9))); k = w / n
        out.append(f'<path d="' + ' '.join(f'M{F(x + k * j)} {y - .5} v{h + 1}' for j in range(1, n)) + f'" stroke="{STEEL if i == "carrier" else PALE}" stroke-width="{2 if bridge else 3.8}"></path>')
    return ''.join(out)


def grid(x0, x1, y0, y1, dx, dy):
    return '<path d="' + ' '.join(f'M{x} {y0} V{y1}' for x in range(x0, x1 + 1, dx)) + ' ' + ' '.join(f'M{x0} {y} H{x1}' for y in range(y0, y1 + 1, dy)) + f'" stroke="{N}" stroke-opacity=".2" stroke-width="1.3" fill="none"></path>'


def capricornT():
    return drum(866, 160) + drum(866, 212)


def capricornO():
    # stripes on the hatch covers and folds in the containers
    return '<path d="' + ' '.join(f'M{x} 138 V234' for x in range(468, 646, 12) if abs(x - 553) > 13) + ' ' + ' '.join(f'M{x} 142 V230' for x in range(670, 838, 12)) + f'" stroke="{N}" stroke-opacity=".22" stroke-width="1.2"></path>'


def lngT():
    return grid(238, 846, 116, 256, 38, 35) + drum(384, 126) + drum(384, 246) + drum(700, 126) + drum(700, 246)


def lngO():
    # the plates of the covers, the walkway over the tanks with stairs, the pipes beside it
    r = ''.join(''.join(f'<circle cx="{x}" cy="186" r="{q}" fill="none" stroke="{N}" stroke-opacity=".2" stroke-width="1.3"></circle>' for q in (24, 44)) + '<path d="' + ' '.join(f'M{F(x + 14 * c)} {F(186 + 14 * d)} L{F(x + 64 * c)} {F(186 + 64 * d)}' for c, d in ((.71, .71), (-.71, .71), (.71, -.71), (-.71, -.71), (0, 1), (0, -1))) + f'" stroke="{N}" stroke-opacity=".2" stroke-width="1.3"></path>' for x in (310, 460, 610, 760))
    return r + f'<path d="M196 182 H296 M324 182 H446 M474 182 H596 M624 182 H746 M196 190 H296 M324 190 H446 M474 190 H596 M624 190 H746" stroke="{GREY}" stroke-width="1.6"></path><path d="' + ' '.join(f'M{x} 182 v8' for x in range(200, 746, 9) if all(abs(x - k) > 15 for k in (310, 460, 610, 760))) + f'" stroke="{GREY}" stroke-width="1"></path><path d="M250 196 H296 M324 196 H446 M474 196 H596 M624 196 H746" stroke="{GOLD}" stroke-width="2"></path>'


def lpgT():
    return grid(290, 800, 116, 256, 34, 35) + drum(840, 130) + drum(840, 242)


def lpgO():
    r = ''.join('<path d="' + ' '.join(f'M{x + d} 124 V248' for d in (46, 114)) + f'" stroke="{N}" stroke-opacity=".22" stroke-width="1.4"></path><circle cx="{x + 80}" cy="186" r="5" fill="{RED}" stroke="{N}" stroke-width="1"></circle><circle cx="{x + 100}" cy="180" r="3" fill="{RED}" stroke="{N}" stroke-width=".9"></circle>' for x in (292, 462, 632))
    return r + f'<path d="M278 196 H360 M384 196 H480 M554 196 H700 M724 196 H790 M278 201 H480 M530 201 H790" stroke="{GOLD}" stroke-width="2"></path>'


def reeferT():
    return drum(216, 116) + drum(216, 256) + drum(850, 140) + drum(850, 232) + ''.join(f'<rect x="{x}" y="{y}" width="12" height="12" rx="1.5" fill="{GREY}" stroke="{N}" stroke-width="1"></rect><circle cx="{x + 6}" cy="{y + 6}" r="4" fill="none" stroke="{W}" stroke-width="1.1"></circle>' for x in (384, 530) for y in (122, 238))


def coasterT():
    return drum(864, 152) + drum(864, 220) + drum(48, 160)


def coasterO():
    return '<path d="' + ' '.join(f'M{x} 120 V252' for x in list(range(212, 500, 14)) + list(range(530, 836, 14)) if abs(x - 360) > 15) + f'" stroke="{N}" stroke-opacity=".2" stroke-width="1.2"></path>'


def heavyliftT():
    return grid(110, 800, 106, 266, 30, 32) + drum(780, 122) + drum(780, 250)


def heavyliftO():
    # the rig from above: helideck, derrick on its floor, crane
    return (f'<path d="M176 158 l14 -14 h26 l14 14 v26 l-14 14 h-26 l-14 -14 Z" transform="translate(26 14)" fill="#5E7F6A" stroke="{N}" stroke-width="1.4"></path><path d="M224 177 v16 M236 177 v16 M224 185 h12" stroke="{W}" stroke-width="2.6"></path>'
            f'<rect x="394" y="156" width="52" height="60" fill="{GREY}" stroke="{N}" stroke-width="1.3"></rect><path d="M402 168 h36 v36 h-36 Z M402 168 l36 36 M438 168 l-36 36" fill="none" stroke="{RED}" stroke-width="2.4"></path>'
            f'<circle cx="670" cy="126" r="7" fill="{GOLD}" stroke="{N}" stroke-width="1.2"></circle><path d="M670 126 L618 142" stroke="{N}" stroke-width="3"></path>')


# the views from ahead and from astern: drawn over the ship, below the numbered dots; the middle of the ship is x = 500
def bow(w, y0, y1):
    """The curved lines of a flared bow."""
    return '<path d="' + ' '.join(f'M{500 + s * w * k} {y0} Q{500 + s * w * k * .62} {F(y0 + (y1 - y0) * .55)} {500 + s * 5} {y1}' for k in (.45, .72, .93) for s in (1, -1)) + f'" stroke="{W}" stroke-opacity=".14" stroke-width="1.6" fill="none"></path>'


def lngF():
    dome = '<path d="' + ' '.join(f'M500 81 Q{500 + s * q * 1.05} 96 {500 + s * q} 196' for q in (34, 66) for s in (1, -1)) + f' M418 128 Q500 112 582 128" stroke="{N}" stroke-opacity=".22" stroke-width="1.5" fill="none"></path>'
    stair = f'<path d="M514 82 Q572 92 590 150 M520 78 Q578 88 596 146" stroke="{GREY}" stroke-width="1.6" fill="none"></path><path d="' + ' '.join(f'M{F(514 + 76 * t ** .8)} {F(82 + 68 * t ** 1.7)} l6 -4' for t in (k / 11 for k in range(1, 11))) + f'" stroke="{GREY}" stroke-width="1.2"></path>'
    return dome + stair + bow(108, 200, 262)


def lpgR():
    """The tank inside the hull, two round halves side by side: dashed, as everything that is out of sight."""
    return f'<path d="M500 220.6 A42 42 0 1 0 500 279.4 A42 42 0 1 0 500 220.6 V279.4" fill="none" stroke="{W}" stroke-opacity=".75" stroke-width="1.8" stroke-dasharray="6 4"></path>'


def lpgF():
    return lpgR() + bow(98, 200, 262)


def reeferF():
    grille = ''.join('<path d="' + ' '.join(f'M{x} {y} h15' for y in (155, 158, 161, 164)) + f'" stroke="{GREY}" stroke-width="1.2"></path><circle cx="{x + 7.5}" cy="167.500" r="2.400" fill="{GREY}"></circle>' for x in (454, 480, 506, 532))
    return grille + f'<path d="M397 214 Q450 222 494 240 M603 214 Q550 222 506 240" stroke="#2F5468" stroke-width="4" fill="none"></path>'


def coasterF():
    return bow(98, 150, 246) + rail(428, 484, 112, 8, PALE) + rail(516, 572, 112, 8, PALE)


def heavyliftF():
    d = f'<path d="M484 78 L494 14 H506 L516 78 ' + ' '.join(f'M{F(484 + 2 * k)} {F(78 - 12.8 * k)} L{F(514 - 2 * k)} {F(65.2 - 12.8 * k)}' for k in range(5)) + f'" stroke="{RED}" stroke-width="2" fill="none"></path>'
    return bow(124, 200, 268) + ''.join(f'<path d="M{x} 172 q9 13 18 0 l-2 -7 q-7 -4 -14 0 Z" fill="#E07B2A" stroke="{N}" stroke-width="1.1"></path>' for x in (366, 616))


def coasterR():
    return rail(404, 596, 142, 9, PALE)


# ---- high-sided ships: ferry, ro-ro carrier, car carrier, cruise ship, cattle ship
def posts(x0, x1, dx, y0, y1, o=.3, w=1.6):
    """The pillars between two decks."""
    return '<path d="' + ' '.join(f'M{x} {y0} V{y1}' for x in range(x0, x1 + 1, dx)) + f'" stroke="{N}" stroke-opacity="{o}" stroke-width="{w}" fill="none"></path>'


def dome(x, y, r=6):
    return f'<path d="M{F(x - r * .6)} {F(y)} v{F(-r)} h{F(r * 1.2)} v{F(r)} Z" fill="{GREY}"></path><circle cx="{F(x)}" cy="{F(y - r * 1.5)}" r="{r}" fill="{W}" stroke="{N}" stroke-width="1"></circle>'


def vent(x, y, r=4):
    return f'<path d="M{F(x - r * .5)} {F(y)} v{F(-r * 1.6)} h{F(r)} v{F(r * 1.6)} Z" fill="{STEEL}"></path><path d="M{F(x - r)} {F(y - r * 1.5)} q{r} {F(-r * 1.3)} {2 * r} 0 Z" fill="{PALE}" stroke="{N}" stroke-width=".9"></path>'


def lash(xs, y):
    """Chains that hold a vehicle to the deck."""
    return '<path d="' + ' '.join(f'M{x} {y - 9} l-7 9 M{x + 58} {y - 9} l7 9' for x in xs) + f'" stroke="{GOLD}" stroke-width="1.3" fill="none"></path>'


def ferry():
    d = f'<path d="M111 88 H890 M111 113 H897 M111 138 H901" stroke="{N}" stroke-opacity=".22" stroke-width="1.3"></path>'
    up = ''.join(raft(x, 40) for x in (268, 290, 640, 662)) + vent(340, 41) + vent(362, 41) + vent(600, 41) + dome(560, 40, 7) + dome(706, 40, 5)
    fun = f'<path d="M206 7 v-7 M216 7 v-7 M226 7 v-7 M236 7 v-7" stroke="{GREY}" stroke-width="4"></path><path d="M202 42 h40 M202 47 h40 M202 52 h40" stroke="{W}" stroke-opacity=".35" stroke-width="1.4"></path>'
    side = ''.join(door(x, 170, 6, 13) for x in (128, 298, 640)) + ''.join(buoy(x, 163) for x in (142, 312, 654))
    ramp = f'<path d="M37 194 h9 M37 206 h9 M37 218 h9 M37 230 h9" stroke="{N}" stroke-opacity=".5" stroke-width="1.2"></path><path d="M41 184 L52 168" stroke="{GREY}" stroke-width="1.6"></path>'
    return {'over': d + up + fun + side + ramp + winch(925, 170) + bitts(944, 168)}


def roro():
    ribs = '<path d="' + ' '.join(f'M{x + q} {y} v20' for y, xs in ((69, range(190, 671, 96)), (161, range(110, 479, 92))) for x in xs for q in range(9, 60, 9)) + f'" stroke="{N}" stroke-opacity=".28" stroke-width="1"></path>'
    inside = posts(114, 634, 52, 106, 186, .16) + posts(114, 842, 52, 191, 248, .16) + lash(range(112, 480, 92), 187) + '<path d="' + ' '.join(f'M{x} 104 h16' for x in range(100, 640, 60) if not 540 < x < 620) + ' ' + ' '.join(f'M{x} 193 h16' for x in range(100, 820, 60)) + f'" stroke="{GOLD}" stroke-width="2.4"></path>'
    fans = ''.join(f'<circle cx="{x}" cy="86" r="6.5" fill="{GREY}" stroke="{N}" stroke-width="1"></circle><path d="M{x - 5} 86 h10 M{x} 81 v10" stroke="{W}" stroke-width="1.4"></path>' for x in (131, 171))
    ho = floors(791, 899, (57, 74)) + door(882, 95, 6, 12) + buoy(796, 88) + vent(880, 34) + dome(812, 34, 5)
    fun = f'<path d="M97 45 v-6 M104 45 v-8 M110 45 v-6" stroke="{GREY}" stroke-width="3.4"></path>'
    wires = f'<path d="M46 108 L30 100 M46 108 L30 160" stroke="{GREY}" stroke-width="1.6"></path>'
    return {'over': ribs + inside + fans + ho + fun + wires + rail(186, 780, 96, 7, GREY)}


def pctc():
    decks = ''.join(posts(222, 740, 74, y - 22, y - 2, .2, 1.8) for y in (115, 140, 165, 190, 215, 240)) + '<path d="' + ' '.join(f'M{x} {y - 22} h14' for y in (115, 140, 165, 190, 215, 240) for x in range(236, 740, 74)) + f'" stroke="{GOLD}" stroke-width="1.8"></path>'
    roof = rail(150, 826, 60, 7, GREY) + ''.join(vent(x, 60, 5) for x in range(190, 800, 48)) + rail(934, 948, 62, 6, GREY)
    bow = rows(856, 74, 6, 12, 7, 5) + f'<path d="M946 96 q8 60 14 120" stroke="{N}" stroke-opacity=".3" stroke-width="1.4" fill="none"></path>'
    side = f'<path d="M782 194 v42 M764 200 h36 M764 208 h36 M764 216 h36" stroke="{N}" stroke-opacity=".45" stroke-width="1.1"></path><path d="M768 192 L772 180 M796 192 L792 180" stroke="{GREY}" stroke-width="1.6"></path>'
    pilot = f'<path d="M818 238 v-34 M826 238 v-34 M818 234 h8 M818 229 h8 M818 224 h8 M818 219 h8 M818 214 h8 M818 209 h8" stroke="{GREY}" stroke-width="1.3"></path>'
    ho = door(836, 60, 6, 13) + dome(846, 33, 5) + f'<path d="M880 33 v-22 M870 17 h20 M873 23 h14" stroke="{N}" stroke-width="2"></path>'
    return {'over': decks + roof + bow + side + pilot + ho}


def cruise():
    pub = rows(132, 52, 50, 13, 9, 8) + rows(236, 126, 38, 14.6, 9, 9) + rows(800, 126, 8, 13, 8, 9, 3, 14) + rows(82, 128, 0, 1, 1, 1)
    glass = '<path d="' + ' '.join(f'M{x} {y} v10' for y in (78, 98) for x in range(88, 226, 12)) + f'" stroke="{PALE}" stroke-width="1.6"></path>'
    div = '<path d="' + ' '.join(f'M{x} {y} v12' for y in (79, 99) for x in range(238, 872, 18)) + f'" stroke="{STEEL}" stroke-width="1.6"></path>' + f'<path d="M238 92 H868 M238 112 H868" stroke="{STEEL}" stroke-opacity=".8" stroke-width="1.4"></path>'
    top = f'<path d="M330 46 C330 18 352 14 352 26 S374 40 374 22 S396 10 396 30 V44" fill="none" stroke="#E07B2A" stroke-width="4.5"></path><path d="M334 46 V24 M396 46 V20" stroke="{GREY}" stroke-width="2"></path>' + ''.join(f'<path d="M{x} 45 v-9 M{x - 7} 37 q7 -8 14 0 Z" stroke="{N}" stroke-width="1" fill="{RED if k % 2 else PALE}"></path>' for k, x in enumerate((426, 446, 548, 568))) + f'<path d="M620 45 v-16 h90 v16 M620 37 h90 M642 29 v16 M665 29 v16 M688 29 v16" stroke="{GREY}" stroke-width="1.3" fill="none"></path>' + dome(290, 45, 8) + dome(746, 45, 8) + dome(774, 45, 6)
    dav = '<path d="' + ' '.join(f'M{x} 148 v5 M{x + 26} 148 v5' for x in range(243, 750, 46)) + f'" stroke="{N}" stroke-width="2"></path>'
    fun = f'<path d="M206 0 v-6 M216 0 v-6 M228 0 v-6 M240 0 v-6" stroke="{GREY}" stroke-width="4"></path><path d="M194 32 h60 M193 37 h62" stroke="{N}" stroke-opacity=".3" stroke-width="1.4"></path>'
    low = f'<path d="M560 214 h16 v15 h-16 Z M566 214 v15" fill="{PALE}" stroke="{N}" stroke-width="1.1"></path>' + rail(890, 914, 120, 8, GREY)
    return {'over': pub + glass + div + top + dav + fun + low}


def cattle():
    pens = '<path d="' + ' '.join(f'M122 {y} H778 M122 {y + 5} H778' for y in (76, 106, 136)) + ' ' + ' '.join(f'M122 {y} H708 M122 {y + 5} H708' for y in (176, 206, 236)) + f'" stroke="{GREY}" stroke-opacity=".55" stroke-width="1"></path>' + posts(150, 700, 60, 158, 272, .22)
    trough = ''.join(f'<path d="M{x} {y} h18 l-3 4 h-12 Z" fill="{GOLD}" stroke="{N}" stroke-width=".7"></path>' for y in (82, 112, 142) for x in range(166, 770, 90)) + ''.join(f'<path d="M{x} {y} h14 l-2 4 h-10 Z" fill="#7FB4CF" stroke="{N}" stroke-width=".7"></path>' for y in (182, 212, 242) for x in range(176, 690, 90))
    roof = rail(122, 778, 56, 7, GREY) + ''.join(vent(x, 56, 5) for x in (150, 260, 310, 450, 500, 620, 660, 760)) + ''.join(f'<circle cx="{x + 15}" cy="48" r="5" fill="{GREY}" stroke="{W}" stroke-width="1"></circle><path d="M{x + 11} 48 h8 M{x + 15} 44 v8" stroke="{W}" stroke-width="1.1"></path>' for x in (190, 370, 550, 700))
    silo = ''.join(f'<path d="M{x} 176 h40 M{x} 206 h40 M{x} 236 h40 M{x + 30} 162 v116 M{x + 35} 162 v116" stroke="{N}" stroke-opacity=".35" stroke-width="1.2"></path><path d="M{x + 14} 280 l6 5 l6 -5" fill="none" stroke="{N}" stroke-width="1.4"></path>' for x in (722, 774))
    lift = f'<path d="M712 60 h9 v96 h-9 Z" fill="{STEEL}" stroke="{N}" stroke-width="1"></path><path d="M712 72 h9 M712 84 h9 M712 96 h9 M712 108 h9 M712 120 h9 M712 132 h9 M712 144 h9" stroke="{N}" stroke-opacity=".5"></path>'
    ho = floors(791, 885, (58, 76, 94, 112, 130)) + door(872, 150, 6, 13) + buoy(796, 144) + dome(800, 30, 5)
    stair = f'<path d="M118 148 L98 150 M116 118 L100 150 M112 150 v-30 M106 150 v-20" stroke="{GREY}" stroke-width="1.5"></path>'
    return {'over': pens + trough + roof + silo + lift + ho + stair}


def ferryT():
    return drum(76, 160) + drum(76, 212) + f'<path d="M50 156 v60 M56 156 v60" stroke="{N}" stroke-opacity=".3" stroke-width="1.2"></path>'


def rafts2(xs, ys):
    return ''.join(f'<rect x="{x}" y="{y}" width="14" height="6" rx="3" fill="{W}" stroke="{N}" stroke-width=".9"></rect>' for x in xs for y in ys)


def ferryO():
    sun = '<path d="' + ' '.join(f'M{x} {y} h7' for x in range(286, 470, 12) for y in (156, 163, 209, 216)) + f'" stroke="#2F6E92" stroke-width="3.2"></path>'
    return (sun + f'<rect x="560" y="152" width="70" height="68" rx="4" fill="#5E7F6A" stroke="{N}" stroke-width="1.2"></rect><circle cx="595" cy="186" r="24" fill="none" stroke="{W}" stroke-width="2.2"></circle><path d="M587 174 v24 M603 174 v24 M587 186 h16" stroke="{W}" stroke-width="3"></path>'
            + rafts2((270, 520, 660, 690), (138, 228)) + f'<circle cx="500" cy="186" r="7" fill="{W}" stroke="{N}" stroke-width="1.2"></circle><circle cx="660" cy="186" r="5" fill="{W}" stroke="{N}" stroke-width="1"></circle><path d="M206 180 h8 M206 192 h8 M224 180 h8 M224 192 h8" stroke="{STEEL}" stroke-width="5"></path>' + drum(912, 168))


def roroT():
    return '<path d="' + ' '.join(f'M110 {y} H740' for y in (138, 162, 186, 210, 234)) + f'" stroke="{W}" stroke-width="1.6" stroke-dasharray="14 8"></path><path d="M26 140 h20 M26 156 h20 M26 172 h20 M26 188 h20 M26 204 h20 M26 220 h20 M26 232 h20" stroke="{W}" stroke-opacity=".3" stroke-width="1.4"></path>'


def roroO():
    cab = ''.join(f'<rect x="{x + 72}" y="{y + 2}" width="9" height="18" rx="2" fill="{PALE}" stroke="{N}" stroke-width=".8"></rect><path d="M{x + 14} {y} v22 M{x + 28} {y} v22 M{x + 42} {y} v22 M{x + 56} {y} v22" stroke="{N}" stroke-opacity=".25"></path>' for x, y in ((390, 126), (470, 126), (550, 126), (390, 156), (470, 156), (550, 194), (630, 194), (390, 224), (470, 224), (630, 156)))
    fan = ''.join(f'<circle cx="{x}" cy="{y}" r="7.500" fill="{GREY}" stroke="{N}" stroke-width="1"></circle><path d="M{x - 5} {y} h10 M{x} {y - 5} v10" stroke="{W}" stroke-width="1.4"></path>' for x in (133, 169) for y in (157, 215))
    fun = f'<rect x="82" y="174" width="30" height="24" rx="8" fill="#1C3A4F" stroke="{N}" stroke-width="1.5"></rect><path d="M88 182 h7 M88 190 h7 M100 182 h7 M100 190 h7" stroke="{STEEL}" stroke-width="4.5"></path>'
    boats = ''.join(f'<rect x="{x}" y="{y}" width="32" height="9" rx="4.500" fill="#E07B2A" stroke="{N}" stroke-width="1"></rect><path d="M{x + 7} {y + 4.5} h18" stroke="{W}" stroke-opacity=".7" stroke-width="2"></path>' for x in (798, 838) for y in (112, 251))
    return cab + fan + fun + boats


def pctcO():
    fan = ''.join(f'<rect x="{x - 9}" y="{y - 7}" width="18" height="14" rx="2" fill="#C9D3DA" stroke="{N}" stroke-width="1"></rect><circle cx="{x}" cy="{y}" r="4.600" fill="{GREY}"></circle>' for x in range(210, 800, 58) for y in (132, 240))
    walk = f'<path d="M160 182 H820 M160 190 H820" stroke="{GREY}" stroke-width="1.5"></path><path d="' + ' '.join(f'M{x} 182 v8' for x in range(166, 820, 11)) + f'" stroke="{GREY}" stroke-width="1"></path>'
    hatch = ''.join(f'<rect x="{x}" y="{y}" width="16" height="12" rx="1.500" fill="{PALE}" stroke="{N}" stroke-width="1"></rect>' for x, y in ((250, 156), (420, 204), (590, 156), (740, 204)))
    return fan + walk + hatch + f'<path d="M124 180 h6 M124 192 h6 M137 180 h6 M137 192 h6" stroke="{STEEL}" stroke-width="4"></path><path d="M45 262 L24 298" stroke="{W}" stroke-opacity=".35" stroke-width="10" stroke-dasharray="1.500 6"></path>' + drum(966, 162) + drum(966, 210)


def cruiseO():
    bal = '<path d="' + ' '.join(f'M{x} {y} v5' for x in range(246, 784, 18) for y in (137, 230)) + f'" stroke="{GREY}" stroke-width="1.4"></path>'
    beds = '<path d="' + ' '.join(f'M{x} {y} h8' for x in list(range(392, 412, 14)) + list(range(580, 616, 14)) for y in range(152, 224, 9)) + f'" stroke="#2F6E92" stroke-width="3.4"></path>'
    court = f'<rect x="648" y="156" width="100" height="60" rx="2" fill="#5E7F6A" stroke="{N}" stroke-width="1.2"></rect><path d="M654 162 h88 v48 h-88 Z M698 162 v48 M698 176 a10 10 0 1 0 .1 20 a10 10 0 1 0 -.1 -20" fill="none" stroke="{W}" stroke-width="1.6"></path>'
    slide = f'<path d="M300 160 q34 -14 40 12 t34 18 q18 6 -4 22 q-26 14 -52 -6" fill="none" stroke="#E07B2A" stroke-width="5"></path><circle cx="300" cy="160" r="7" fill="{PALE}" stroke="{N}" stroke-width="1.2"></circle>'
    domes = ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="{W}" stroke="{N}" stroke-width="1.1"></circle>' for x in (278, 770) for y in (150, 222))
    aft = '<path d="' + ' '.join(f'M{x} {y} h8' for x in range(76, 160, 16) for y in (148, 158, 214, 224)) + f'" stroke="#2F6E92" stroke-width="3.2"></path>'
    return bal + beds + court + slide + domes + aft


def cattleO():
    more = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="5" fill="{c}" stroke="{N}" stroke-width=".8"></ellipse>' for x, y, c in ((165, 150, PALE), (195, 214, '#8B5E3C'), (225, 170, '#7A5C30'), (255, 226, PALE), (285, 146, '#8B5E3C'), (315, 196, PALE), (585, 160, PALE), (615, 220, '#7A5C30'), (645, 180, PALE), (675, 146, '#8B5E3C')))
    fence = f'<path d="M120 166 H700 M120 206 H700" stroke="{GREY}" stroke-width="1.6"></path><path d="M120 184 H700 M120 188 H700" stroke="{GOLD}" stroke-width="1.6"></path>'
    fan = ''.join(f'<rect x="{x}" y="{y}" width="26" height="12" rx="1.500" fill="#C6BFAF" stroke="{N}" stroke-width="1"></rect><circle cx="{x + 13}" cy="{y + 6}" r="4" fill="{GREY}"></circle>' for x in (190, 370, 672) for y in (119, 241))
    return fence + more + fan + ''.join(f'<path d="M{x - 14} {y} h28 M{x} {y - 14} v28" stroke="{N}" stroke-opacity=".3" stroke-width="1.3"></path><circle cx="{x}" cy="{y}" r="4" fill="{GOLD}" stroke="{N}" stroke-width="1"></circle>' for x in (730, 778) for y in (160, 212))


def bars(x0, x1, dx, ys, h):
    """Posts in front of long dark bars: balconies, or the fences of the pens."""
    return '<path d="' + ' '.join(f'M{x} {y} v{h}' for y in ys for x in range(x0, x1, dx)) + f'" stroke="{PALE}" stroke-width="2"></path>'


def pctcF():
    seams = '<path d="' + ' '.join(f'M377 {y} H494 M506 {y} H623' for y in range(92, 226, 22)) + f'" stroke="{N}" stroke-opacity=".12" stroke-width="1.2"></path>'
    return bow(116, 66, 246).replace(W, N) + seams + rows(408, 78, 5, 14, 9, 6) + rows(526, 78, 5, 14, 9, 6) + rail(430, 482, 62, 7, GREY) + rail(518, 570, 62, 7, GREY)


def pctcR():
    seams = '<path d="' + ' '.join(f'M378 {y} H570' for y in range(118, 226, 22)) + f'" stroke="{N}" stroke-opacity=".12" stroke-width="1.2"></path>'
    grill = ''.join(f'<rect x="{x}" y="96" width="24" height="12" rx="1.500" fill="{STEEL}" stroke="{N}" stroke-width="1"></rect><path d="M{x + 3} 99.500 h18 M{x + 3} 102 h18 M{x + 3} 104.500 h18" stroke="{N}" stroke-width=".9"></path>' for x in (446, 486, 526, 566))
    port = ''.join(f'<ellipse cx="{x}" cy="206" rx="8" ry="5" fill="{N}" stroke="{W}" stroke-opacity=".6" stroke-width="1.2"></ellipse>' for x in (410, 470, 530))
    return seams + grill + port


def cruiseE():
    return bars(404, 602, 14, (72, 86, 100, 114, 127), 7)


def head(x, y, c):
    """A cow or a sheep that looks over the fence."""
    return f'<ellipse cx="{x}" cy="{y}" rx="4" ry="5" fill="{c}" stroke="{N}" stroke-width=".9"></ellipse><path d="M{x - 4} {y - 3} l-3 -1.500 M{x + 4} {y - 3} l3 -1.500" stroke="{N}" stroke-width="1.6"></path>'


def cattleF():
    return ''.join(head(x, y, c) for y in (136, 160, 184) for x, c in ((416, PALE), (448, '#8B5E3C'), (486, PALE), (530, '#8B5E3C'), (560, PALE), (586, '#8B5E3C'))) + bars(402, 600, 18, (130, 154, 178), 13) + bow(98, 206, 236).replace(W, N)


def cattleR():
    return ''.join(head(x, y, c) for y in (132, 156, 180) for x, c in ((412, PALE), (430, '#8B5E3C'), (572, '#8B5E3C'), (590, PALE)))


def roroF():
    return bow(110, 170, 240).replace(W, N) + rail(396, 484, 166, 7, PALE) + rail(516, 604, 166, 7, PALE)


def roroR():
    return f'<path d="M430 174 L418 150 M570 174 L582 150" stroke="{GREY}" stroke-width="2.4"></path><path d="M432 196 H568 M432 212 H568" stroke="{N}" stroke-opacity=".35" stroke-width="1.6"></path>'


def ferryF():
    return bow(104, 156, 236)


def ferryR():
    return f'<path d="M434 196 H566 M434 206 H566" stroke="{N}" stroke-opacity=".35" stroke-width="1.6"></path><path d="M432 184 L420 166 M568 184 L580 166" stroke="{STEEL}" stroke-width="2.2"></path>'


# ---- session 4: the offshore support ships
def uptake(x, y, w, h, c='#B8432C'):
    """An exhaust casing beside the house, with its pipes."""
    return (f'<path d="M{x + w * .3:.1f} {y} v-7 M{x + w * .7:.1f} {y} v-5" stroke="{GREY}" stroke-width="3"></path><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.500" fill="{PALE}" stroke="{N}" stroke-width="1.2"></rect>'
            f'<rect x="{x}" y="{y + 7}" width="{w}" height="8" fill="{c}"></rect>')


def fender(x0, x1, y):
    return f'<path d="M{x0} {y} H{x1}" stroke="{N}" stroke-opacity=".55" stroke-width="4"></path><path d="M{x0} {y - 1.5} H{x1}" stroke="{W}" stroke-opacity=".25" stroke-width="1"></path>'


def ahts():
    wire = f'<path d="M496 148 L64 160 Q46 160 40 176" stroke="{GREY}" stroke-width="2" fill="none"></path>'
    deck = ''.join(f'<path d="M{x} 169 v-9 M{x} 162 l7 7" stroke="{GREY}" stroke-width="1.8"></path>' for x in range(150, 440, 32)) + f'<path d="M146 160 H440" stroke="{GREY}" stroke-width="2.6"></path>'
    pins = f'<path d="M72 169 v-13 M79 169 v-13" stroke="{STEEL}" stroke-width="4"></path>'
    ho = floors(562, 878, (73, 97, 121)) + door(566, 131, 6, 12) + buoy(700, 125) + buoy(790, 125) + rail(884, 936, 131, 8, GREY) + winch(908, 131) + dome(738, 34, 4)
    return {'in': fender(48, 556, 180), 'over': wire + deck + pins + ho + uptake(562, 22, 15, 40)}


def psv():
    box = ''.join(f'<path d="M{x} 120 v24" stroke="{N}" stroke-opacity=".3" stroke-width="1.2"></path>' for a, n in ((122, 5), (178, 5), (430, 5)) for x in range(a, a + 8 * n, 8))
    ho = floors(642, 886, (82, 98)) + door(644, 119, 6, 11) + buoy(760, 115) + buoy(850, 115) + raft(782, 119) + raft(800, 119) + rail(664, 878, 23, 7, GREY) + dome(690, 23, 4) + dome(800, 23, 5)
    net = f'<path d="M486 146 V120 H540 V146 M486 133 H540 M499 120 V146 M513 120 V146 M526 120 V146" stroke="{GREY}" stroke-width="1.8" fill="none"></path>'
    hose = f'<path d="M606 128 q-12 2 -12 16 M606 140 q-9 2 -9 12" stroke="{N}" stroke-width="2.4" fill="none"></path>'
    return {'in': fender(50, 640, 166), 'over': box + net + hose + ho + uptake(641, 26, 11, 40) + winch(914, 119)}


def dsv():
    ram = f'<path d="M156 106 L216 81" stroke="{GREY}" stroke-width="4"></path><path d="M160 98 L320 32 M186 94 L190 88 M214 82 L218 76 M242 70 L246 64 M270 58 L274 52" stroke="{N}" stroke-opacity=".35" stroke-width="1.2"></path>'
    lars = f'<path d="M206 158 V116 H254 M206 128 L220 116" stroke="{GREY}" stroke-width="3.6" fill="none"></path><path d="M238 116 V134" stroke="{N}" stroke-width="1.4"></path>'
    gas = ''.join(f'<rect x="{x}" y="138" width="5" height="20" rx="2.500" fill="{c}" stroke="{N}" stroke-width=".8"></rect>' for x, c in zip(range(300, 346, 6), ('#8E6F4E', PALE) * 5)) + f'<path d="M298 146 H348 M298 153 H348" stroke="{GREY}" stroke-width="1.4"></path>'
    ho = floors(614, 880, (86, 102)) + door(616, 123, 6, 11) + buoy(740, 118) + buoy(850, 118) + rail(642, 820, 29, 7, GREY) + dome(670, 29, 5) + dome(780, 29, 4)
    pad = f'<path d="M830 52 l-8 5 M966 52 l8 5" stroke="{GREY}" stroke-width="2"></path>'
    return {'in': fender(50, 610, 178), 'over': ram + lars + gas + door(424, 157, 6, 13) + ho + uptake(599, 42, 12, 48) + pad}


def errv():
    lamps = ''.join(f'<path d="M{x} 158 V126" stroke="{GREY}" stroke-width="2.6"></path><path d="M{x - 6} 126 h12 l-3 -7 h-6 Z" fill="#FFF6C9" stroke="{N}" stroke-width="1"></path>' for x in (410, 574))
    craft = f'<path d="M296 126 H384" stroke="{W}" stroke-width="3"></path><path d="M302 97 v-6 h8 M350 111 v-7 h28 v7" stroke="{GREY}" stroke-width="1.5" fill="none"></path>'
    ho = floors(614, 880, (82, 98)) + door(616, 119, 6, 11) + buoy(740, 115) + buoy(850, 115) + raft(700, 119) + raft(718, 119) + rail(664, 820, 25, 7, GREY) + dome(690, 25, 4) + dome(790, 25, 5)
    return {'in': fender(50, 376, 176) + fender(584, 606, 176), 'over': lamps + craft + ho + uptake(599, 38, 12, 48, '#1C3A4F') + winch(922, 119)}


def seismic():
    hall = rail(236, 560, 74, 8, GREY) + posts(318, 462, 72, 86, 152, .5, 3) + ''.join(f'<circle cx="{x}" cy="118" r="{r}" fill="none" stroke="{N}" stroke-opacity=".28" stroke-width="1"></circle>' for x in (282, 354, 426, 498) for r in (22, 25)) + vent(330, 74) + vent(470, 74) + door(538, 151, 9, 18)
    boom = f'<path d="M238 104 L212 132 M238 124 L212 132 V152" stroke="{GREY}" stroke-width="3.4" fill="none"></path><circle cx="212" cy="154" r="4" fill="{GOLD}" stroke="{N}" stroke-width="1"></circle><path d="M212 158 V226" stroke="{N}" stroke-width="1.2"></path>'
    ho = floors(654, 880, (84, 100)) + door(656, 119, 6, 11) + buoy(760, 115) + buoy(850, 115) + rail(676, 730, 29, 7, GREY) + dome(700, 29, 5) + dome(790, 29, 6) + f'<path d="M836 55 l-8 5 M964 55 l8 5" stroke="{GREY}" stroke-width="2"></path>'
    boat = f'<path d="M596 152 V100 Q596 90 606 90 H616 M616 90 V98" stroke="{GREY}" stroke-width="3" fill="none"></path>'
    return {'in': rows(676, 140, 10, 22, 5, 5), 'over': hall + boom + boat + ho + uptake(640, 40, 11, 44)}


def stack(x, y, c='#B8432C'):
    """The same casing from above."""
    return f'<rect x="{x}" y="{y}" width="15" height="17" rx="3" fill="{c}" stroke="{N}" stroke-width="1.2"></rect><circle cx="{x + 5}" cy="{y + 8.5}" r="2.6" fill="{N}"></circle><circle cx="{x + 11}" cy="{y + 8.5}" r="2" fill="{N}"></circle>'


def crash(x0, x1, dx):
    """The rails that keep the cargo off the ship's side."""
    return f'<path d="M{x0} 98 H{x1} M{x0} 274 H{x1} ' + ' '.join(f'M{x} 90 v8 M{x} 274 v8' for x in range(x0, x1 + 1, dx)) + f'" stroke="{GREY}" stroke-width="2"></path>'


def ahtsO():
    return (crash(140, 430, 29) + ''.join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{STEEL}" stroke="{N}" stroke-width="1"></circle>' for x in (72, 80) for y in (176, 196)) + stack(568, 116) + stack(568, 239)
            + '<path d="' + ' '.join(f'M{x} 148 v18 M{x} 178 v18 M{x} 208 v18' for x in range(454, 492, 6)) + f'" stroke="{N}" stroke-opacity=".3" stroke-width="1"></path>' + drum(896, 160))


def psvO():
    rib = '<path d="' + ' '.join(f'M{x} {y} v50' for a, y in ((112, 116), (168, 116), (112, 206), (420, 156)) for x in range(a + 9, a + 50, 8)) + f'" stroke="{N}" stroke-opacity=".3" stroke-width="1.2"></path>'
    net = f'<rect x="486" y="116" width="46" height="34" fill="none" stroke="{GREY}" stroke-width="2"></rect><path d="M498 116 v34 M509 116 v34 M520 116 v34 M486 128 h46 M486 139 h46" stroke="{GREY}" stroke-width="1"></path>'
    hose = ''.join(f'<circle cx="{x}" cy="{y}" r="3.600" fill="{c}" stroke="{N}" stroke-width=".9"></circle>' for y in (128, 146, 234, 250) for x, c in ((609, '#3F78D0'), (620, '#7A5E22'), (631, STEEL)) if not (y == 128 and x == 620))
    return rib + net + hose + stack(643, 104) + stack(643, 251) + drum(905, 172)


def dsvO():
    gas = ''.join(f'<circle cx="{x}" cy="{y}" r="3.200" fill="{c}" stroke="{N}" stroke-width=".8"></circle>' for i, x in enumerate(range(300, 346, 8)) for j, y in enumerate((110, 118, 126)) for c in ((('#8E6F4E', PALE)[(i + j) % 2]),))
    lars = f'<path d="M206 118 H270 M206 164 H270 M206 118 V164" stroke="{GREY}" stroke-width="3.6" fill="none"></path>'
    roof = f'<path d="M424 150 h168 M424 222 h168 M480 120 v132 M536 120 v132" stroke="{N}" stroke-opacity=".16" stroke-width="1.2"></path>' + rafts2((430, 566), (124, 242))
    return gas + lars + roof + stack(615, 104) + stack(615, 251)


def errvO():
    pad = f'<circle cx="480" cy="186" r="34" fill="none" stroke="{GOLD}" stroke-width="4"></circle><circle cx="480" cy="186" r="5" fill="{GOLD}"></circle><path d="M430 186 h14 M516 186 h14 M480 136 v14 M480 222 v14" stroke="{GOLD}" stroke-width="3"></path>'
    boats = f'<path d="M186 103 h42" stroke="{W}" stroke-width="3"></path><rect x="296" y="98" width="36" height="22" rx="4" fill="{W}" stroke="{N}" stroke-width="1"></rect><path d="M326 101 v16" stroke="{N}" stroke-width="3"></path><path d="M190 124 v14 M224 124 v14 M290 124 v14 M370 124 v14" stroke="{GREY}" stroke-width="4"></path>'
    lamps = ''.join(f'<circle cx="{x}" cy="266" r="4" fill="#FFF6C9" stroke="{N}" stroke-width="1.2"></circle>' for x in (384, 576))
    return pad + boats + lamps + stack(615, 104, '#1C3A4F') + stack(615, 251, '#1C3A4F') + rafts2((690, 720), (98, 268))


def seismicO():
    wind = '<path d="' + ' '.join(f'M{x + q} {y} v48' for x in (254, 326, 398, 470) for y in (86, 162, 238) for q in range(8, 52, 8)) + f'" stroke="#7A5E22" stroke-opacity=".55" stroke-width="1.6"></path>'
    boom = ''.join(f'<path d="M238 {y} L206 {y + d} M238 {y + 14} L206 {y + d}" stroke="{GREY}" stroke-width="3" fill="none"></path>' for y, d in ((82, -2), (276, 14)))
    return boom + wind + rafts2((576, 598), (104,)) + stack(654, 112) + stack(654, 243)


def casing(x, y, h, c='#B8432C'):
    return ''.join(f'<path d="M{500 + s * x - 3} {y} v-8 M{500 + s * x + 4} {y} v-6" stroke="{GREY}" stroke-width="3.4"></path><rect x="{500 + s * x - 9}" y="{y}" width="18" height="{h}" rx="1.500" fill="{PALE}" stroke="{N}" stroke-width="1.2"></rect><rect x="{500 + s * x - 9}" y="{y + 7}" width="18" height="9" fill="{c}"></rect>' for s in (1, -1))


def offF():
    return bow(110, 178, 236) + f'<path d="M382 176 H618" stroke="{N}" stroke-opacity=".5" stroke-width="3"></path>'


def ahtsF():
    return bow(94, 176, 236)


def ahtsR():
    return casing(84, 66, 82) + f'<path d="M398 206 H602" stroke="{N}" stroke-opacity=".5" stroke-width="4"></path><path d="M494 184 V168 M506 184 V168" stroke="{STEEL}" stroke-width="5"></path>'


def psvR():
    rib = '<path d="' + ' '.join(f'M{x} {y} v22' for x in range(424, 578, 8) for y in (146,) if abs(x - 500) > 40) + f'" stroke="{N}" stroke-opacity=".22" stroke-width="1"></path>'
    return casing(93, 62, 46) + rib + f'<path d="M382 180 H618" stroke="{N}" stroke-opacity=".55" stroke-width="4"></path>'


def dsvR():
    mast = f'<path d="M552 170 V126 H576 V170 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path><rect x="544" y="106" width="40" height="22" rx="2" fill="#E2B13C" stroke="{N}" stroke-width="1.4"></rect><rect x="566" y="110" width="12" height="9" fill="{INK}"></rect><path d="M556 108 L522 34" stroke="{N}" stroke-width="9" stroke-linecap="round"></path><path d="M556 108 L522 34" stroke="#E2B13C" stroke-width="5" stroke-linecap="round"></path><path d="M522 34 v20" stroke="{N}" stroke-width="1.4"></path>'
    boat = f'<path d="M396 118 q2 -20 15 -20 t15 20 Z" fill="#E07B2A" stroke="{N}" stroke-width="1.3"></path><path d="M396 118 h30 q-3 12 -15 12 t-15 -12 Z" fill="{W}" stroke="{N}" stroke-width="1.3"></path><rect x="406" y="104" width="10" height="6" fill="{INK}"></rect>'
    rov = f'<rect x="424" y="150" width="34" height="20" rx="3" fill="#E2B13C" stroke="{N}" stroke-width="1.2"></rect><rect x="430" y="156" width="9" height="7" fill="{INK}"></rect>'
    return boat + mast + rov


def errvR():
    return casing(93, 62, 50, '#1C3A4F') + winch(500, 170) + bitts(440, 170) + bitts(554, 170) + ''.join(f'<path d="M{x} 170 V140" stroke="{GREY}" stroke-width="2.6"></path><path d="M{x - 6} 140 h12 l-3 -7 h-6 Z" fill="#FFF6C9" stroke="{N}" stroke-width="1"></path>' for x in (612,))


def seismicR():
    wind = '<path d="' + ' '.join(f'M{x} 116 v28' for a in range(365, 640, 54) for x in range(a - 18, a + 20, 9)) + f'" stroke="#7A5E22" stroke-opacity=".5" stroke-width="1.4"></path>'
    lead = ''.join(f'<path d="M{x - 7} 160 v8 h14 v-8" fill="{GREY}" stroke="{N}" stroke-width="1"></path>' for x in range(365, 640, 54))
    return wind + lead + rail(330, 670, 94, 7, GREY)


def seismicF():
    return bow(100, 168, 236)


# ---- session 5: the special offshore ships. ...X: what stands above the deck in the side view, ...O: from above
def drillX():
    top = f'<rect x="494" y="30" width="22" height="9" rx="2" fill="{GOLD}" stroke="{N}" stroke-width="1.2"></rect><path d="M499 16 V30 M505 16 V30 M511 16 V30" stroke="{N}" stroke-width="1"></path><path d="M505 39 V124" stroke="{GREY}" stroke-width="3"></path><rect x="499" y="48" width="12" height="16" rx="2" fill="{RED}" stroke="{N}" stroke-width="1"></rect>'
    floor = door(448, 143, 7, 14) + door(552, 143, 7, 14) + f'<path d="M444 124 v-9 h38 v9 M528 124 v-9 h38 v9 M444 119.500 h38 M528 119.500 h38" stroke="{GREY}" stroke-width="1.3" fill="none"></path><path d="M440 150 L424 150 L440 134" stroke="{GREY}" stroke-width="2" fill="none"></path>'
    pipes = f'<path d="M624 127 v22 M650 127 v22 M676 127 v22 M724 127 v22 M750 127 v22 M776 127 v22" stroke="{GOLD}" stroke-width="3"></path>'
    ho = floors(818, 932, (93, 111)) + door(822, 149, 6, 13) + buoy(924, 134) + buoy(812, 145) + raft(902, 149) + dome(826, 72, 4) + f'<path d="M840 57 l-8 5 M960 57 l8 5" stroke="{GREY}" stroke-width="2"></path>'
    cas = floors(94, 178, (114,)) + door(100, 149, 6, 13) + f'<path d="M126 70 v-7 M135 70 v-10 M144 70 v-7" stroke="{GREY}" stroke-width="4"></path><rect x="120" y="78" width="30" height="8" fill="#B8432C"></rect>' + rail(152, 176, 96, 8, GREY)
    mud = ''.join(f'<rect x="{x}" y="132" width="20" height="18" rx="2" fill="{c}" stroke="{N}" stroke-width="1.2"></rect>' for x, c in ((348, STEEL), (372, GOLD), (396, STEEL)))
    return top + floor + pipes + ho + cas + mud


def drillshipO():
    ribs = f'<path d="M462 141 L552 231 M552 141 L462 231" stroke="{GREY}" stroke-width="1" stroke-opacity=".5"></path><circle cx="507" cy="186" r="8" fill="{GOLD}" stroke="{N}" stroke-width="1.4"></circle><circle cx="507" cy="186" r="3" fill="{N}"></circle>'
    caps = ''.join(f'<path d="M{x} 138 V234" stroke="{W}" stroke-opacity=".55" stroke-width="2"></path>' for x in (640, 695, 750))
    mud = ''.join(f'<rect x="{x}" y="{y}" width="24" height="20" rx="2" fill="{c}" stroke="{N}" stroke-width="1.2"></rect>' for x, y, c in ((348, 140, STEEL), (378, 140, GOLD), (348, 212, GOLD), (378, 212, STEEL)))
    cat = f'<path d="M574 176 H594 M574 196 H594" stroke="{GREY}" stroke-width="3"></path><path d="' + ' '.join(f'M{x} 176 v20' for x in range(578, 594, 5)) + f'" stroke="{GREY}" stroke-width="1.2"></path>'
    return ribs + caps + mud + cat + drum(944, 214) + rafts2((800,), (120, 242))


def pipelayX():
    pipe = f'<path d="M250 58 L150 1" stroke="{N}" stroke-width="5"></path><path d="M250 58 L150 1" stroke="{STEEL}" stroke-width="2.6"></path>'
    grip = ''.join(f'<rect x="{x}" y="{y}" width="26" height="15" rx="3" transform="rotate(-70 {x + 13} {y + 7.5})" fill="{GOLD}" stroke="{N}" stroke-width="1.4"></rect>' for x, y in ((110, 56), (99, 88), (88, 120)))
    spokes = ''.join(f'<path d="M{x - 42} 102 H{x + 42} M{x} 60 V144 M{x - 30} 72 L{x + 30} 132 M{x - 30} 132 L{x + 30} 72" stroke="#7A5E22" stroke-opacity=".55" stroke-width="2"></path><circle cx="{x}" cy="102" r="8" fill="{N}"></circle>' for x in (250, 360))
    feet = ''.join(f'<path d="M{x - 28} 150 L{x} 102 L{x + 28} 150" stroke="{N}" stroke-width="1.6" fill="none"></path>' for x in (250, 360))
    joints = f'<path d="M520 125 v22 M550 125 v22 M610 125 v22 M650 125 v22" stroke="{GOLD}" stroke-width="3"></path>'
    ho = floors(778, 922, (91, 109)) + door(784, 149, 6, 13) + buoy(910, 136) + buoy(772, 145) + raft(884, 149) + dome(792, 70, 5) + dome(812, 70, 4) + f'<path d="M860 57 l-8 5 M970 57 l8 5" stroke="{GREY}" stroke-width="2"></path>'
    up = f'<path d="M764 92 v-8 M771 92 v-6" stroke="{GREY}" stroke-width="3"></path><rect x="761" y="92" width="14" height="58" fill="{PALE}" stroke="{N}" stroke-width="1.2"></rect><rect x="761" y="99" width="14" height="8" fill="#B8432C"></rect>'
    return pipe + grip + spokes + feet + joints + ho + up


def pipelayO():
    pipe = f'<path d="M210 156 L132 186" stroke="{N}" stroke-width="4.600"></path><path d="M210 156 L132 186" stroke="{STEEL}" stroke-width="2.600"></path><rect x="110" y="172" width="30" height="28" rx="3" fill="{GOLD}" stroke="{N}" stroke-width="1.4"></rect><path d="M118 172 v28 M132 172 v28" stroke="{N}" stroke-width="1.2"></path>'
    caps = ''.join(f'<path d="M{x} 134 V238" stroke="{GOLD}" stroke-opacity=".8" stroke-width="2.4"></path>' for x in (520, 580, 640))
    line = f'<rect x="424" y="172" width="26" height="28" rx="2" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect><path d="M450 186 H464" stroke="{GREY}" stroke-width="4"></path>'
    return pipe + caps + line + stack(761, 200) + stack(761, 224) + rafts2((708,), (118, 246))


def fpsoX():
    ho = floors(318, 422, (90, 106)) + door(412, 139, 6, 12) + buoy(327, 124) + dome(415, 72, 4) + f'<path d="M314 61 l-8 5 M418 61 l8 5" stroke="{GREY}" stroke-width="2"></path>'
    crane = f'<path d="M433 140 V100" stroke="{N}" stroke-width="9"></path><path d="M433 140 V100" stroke="{GOLD}" stroke-width="6"></path><path d="M433 97 L486 62" stroke="{N}" stroke-width="7"></path><path d="M433 97 L486 62" stroke="{GOLD}" stroke-width="4"></path><rect x="426" y="90" width="14" height="13" rx="2" fill="{GOLD}" stroke="{N}" stroke-width="1.2"></rect><path d="M486 62 V80" stroke="{N}" stroke-width="1.4"></path>'
    turret = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="6" rx="1.500" fill="{c}" stroke="{N}" stroke-width="1.1"></rect>' for x, y, w, c in ((862, 112, 28, GOLD), (865, 105, 22, STEEL), (868, 98, 16, GOLD))) + f'<path d="M864 116 H770 V128 H732" stroke="{N}" stroke-width="4.400" fill="none"></path><path d="M864 116 H770 V128 H732" stroke="{GOLD}" stroke-width="2.400" fill="none"></path>'
    risers = f'<path d="M868 150 V250 M876 150 V250 M884 150 V250" stroke="{N}" stroke-opacity=".45" stroke-width="1.6"></path>'
    legs = '<path d="' + ' '.join(f'M{x} 140 v-6' for x in range(446, 732, 13)) + f'" stroke="{GREY}" stroke-width="2.4"></path>'
    reel = f'<circle cx="310" cy="131" r="8" fill="{GREY}" stroke="{N}" stroke-width="1.4"></circle><circle cx="310" cy="131" r="3" fill="#E07B2A"></circle>'
    ship = floors(16, 72, (147,)) + rail(80, 200, 176, 8, GREY) + f'<path d="M104 176 v-6 M128 176 v-6 M152 176 v-6 M176 176 v-6" stroke="{GREY}" stroke-width="2.4"></path>'
    return ho + crane + legs + turret + risers + reel + ship + rail(770, 850, 140, 8, GREY) + bitts(918, 140)


def fpsoO():
    rack = f'<path d="M446 186 H848" stroke="{N}" stroke-width="9"></path><path d="M446 183 H848 M446 189 H848" stroke="{STEEL}" stroke-width="2.600"></path><path d="' + ' '.join(f'M{x} 180 v12' for x in range(456, 846, 16)) + f'" stroke="{N}" stroke-width="1"></path>'
    kit = ''.join(f'<rect x="{x + 28}" y="142" width="16" height="30" rx="8" fill="{W}" stroke="{N}" stroke-width="1.1"></rect><circle cx="{x + 14}" cy="222" r="6" fill="{GOLD}" stroke="{N}" stroke-width="1.1"></circle><rect x="{x + 26}" y="214" width="20" height="14" rx="2" fill="{STEEL}" stroke="{N}" stroke-width="1.1"></rect>' for x in range(446, 730, 58))
    tur = '<path d="' + ' '.join(f'M{F(876 + 20 * a)} {F(186 + 20 * b)} L{F(876 + 27 * a)} {F(186 + 27 * b)}' for a, b in ((1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7))) + f'" stroke="{W}" stroke-opacity=".6" stroke-width="1.6"></path>' + ''.join(f'<circle cx="{876 + 9 * a}" cy="{186 + 9 * b}" r="3" fill="{N}"></circle>' for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (0, 0)))
    crane = f'<path d="M433 146 L486 146" stroke="{N}" stroke-width="7"></path><path d="M433 146 L486 146" stroke="{GOLD}" stroke-width="4"></path><circle cx="433" cy="146" r="8" fill="{GOLD}" stroke="{N}" stroke-width="1.4"></circle>'
    hatch = f'<path d="M80 154 H190 M80 178 H190" stroke="{N}" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="6 4"></path>' + ''.join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{GREY}"></circle>' for x in (92, 116, 140, 164) for y in (152, 180)) + f'<path d="M74 166 H196" stroke="{GOLD}" stroke-width="2.6"></path>'
    return rack + kit + tur + crane + hatch + rafts2((428,), (232,))


def cableship():
    er = cut(700, 196, 150, 76, D.genset(706, 218, 66, 46) + D.genset(778, 218, 66, 46))
    drive = ''.join(f'<circle cx="{x}" cy="129" r="4.600" fill="{STEEL}" stroke="{N}" stroke-width="1"></circle><circle cx="{x}" cy="143" r="4.600" fill="{STEEL}" stroke="{N}" stroke-width="1"></circle>' for x in range(170, 288, 13)) + f'<path d="M150 136 H300" stroke="{N}" stroke-width="2.6"></path><rect x="160" y="146" width="130" height="4" fill="{GOLD}" stroke="{N}" stroke-width=".8"></rect>'
    frame = f'<path d="M92 150 L112 92" stroke="{GREY}" stroke-width="4"></path><path d="M103 54 V78" stroke="{N}" stroke-width="1.6"></path><path d="M98 78 h10 l-5 8 Z" fill="{GREY}"></path>'
    rack = ''.join(f'<rect x="{x}" y="{y}" width="34" height="7" rx="3.500" fill="{GOLD}" stroke="{N}" stroke-width="1"></rect>' for x in (408, 450, 492) for y in (133, 142)) + f'<path d="M404 150 V130 M446 150 V130 M488 150 V130 M530 150 V130" stroke="{GREY}" stroke-width="2.4"></path>'
    ho = floors(718, 862, (68, 85, 103, 121)) + door(724, 149, 6, 13) + buoy(840, 144) + raft(816, 149) + raft(834, 149) + door(380, 149, 6, 13) + rail(300, 390, 104, 8, GREY) + rail(560, 700, 150, 9, GREY)
    up = f'<path d="M706 72 v-8 M713 72 v-6" stroke="{GREY}" stroke-width="3"></path><rect x="702" y="72" width="16" height="78" fill="{PALE}" stroke="{N}" stroke-width="1.2"></rect><rect x="702" y="80" width="16" height="9" fill="#2F5468"></rect>'
    return {'in': er, 'over': drive + frame + rack + ho + up + winch(900, 139) + bitts(926, 137)}


def cableshipO():
    coil = ''.join(f'<circle cx="{x}" cy="186" r="{r}" fill="none" stroke="{N}" stroke-opacity=".35" stroke-width="1.2"></circle>' for x in (560, 630) for r in (18, 22, 26, 30))
    drive = ''.join(f'<rect x="{x}" y="{y}" width="9" height="9" rx="2" fill="{GREY}" stroke="{N}" stroke-width=".9"></rect>' for x in range(164, 286, 13) for y in (174, 189))
    rack = ''.join(f'<rect x="{x}" y="{y}" width="34" height="8" rx="4" fill="{GOLD}" stroke="{N}" stroke-width="1"></rect>' for x in (408, 450, 492) for y in (118, 130, 234, 246))
    plough = f'<rect x="100" y="128" width="46" height="26" rx="4" fill="{GOLD}" stroke="{N}" stroke-width="1.4"></rect><path d="M146 141 h14 M108 128 v-7 h30 v7 M108 154 v7 h30 v-7" stroke="{N}" stroke-width="2.4" fill="none"></path>'
    return coil + drive + rack + plough + stack(699, 122, '#2F5468') + stack(699, 232, '#2F5468') + drum(880, 146) + drum(880, 226)


def research():
    lab = ''.join(f'<rect x="{x}" y="150" width="46" height="26" fill="{c}" stroke="{N}" stroke-width="1.3"></rect><path d="' + ' '.join(f'M{x + d} 153 v20' for d in range(6, 44, 6)) + f'" stroke="{N}" stroke-opacity=".25" stroke-width="1.2"></path>' for x, c in ((362, '#2F6E92'), (458, PALE))) + door(486, 175, 7, 15)
    boat = f'<path d="M530 156 h60 q-4 14 -14 14 h-36 q-9 0 -10 -14 Z" fill="#E07B2A" stroke="{N}" stroke-width="1.3"></path><path d="M530 156 h60" stroke="{W}" stroke-width="3"></path><rect x="548" y="147" width="16" height="9" rx="2" fill="{PALE}" stroke="{N}" stroke-width="1"></rect><path d="M538 176 V140 h8 M584 176 V140 h-8" stroke="{GREY}" stroke-width="3" fill="none"></path>'
    ho = floors(626, 846, (122,)) + door(632, 149, 6, 13) + buoy(834, 142) + raft(790, 149) + raft(808, 149) + rail(628, 668, 96, 8, GREY) + rail(676, 818, 62, 7, GREY) + dome(800, 62, 6) + winch(884, 149) + bitts(914, 149)
    ram = f'<path d="M96 176 L68 116" stroke="{GREY}" stroke-width="4"></path><path d="M96 176 L84 150" stroke="{STEEL}" stroke-width="6"></path>'
    up = f'<path d="M616 92 v-8 M622 92 v-6" stroke="{GREY}" stroke-width="3"></path><rect x="611" y="92" width="16" height="58" fill="{PALE}" stroke="{N}" stroke-width="1.2"></rect><rect x="611" y="100" width="16" height="9" fill="{INK}"></rect>'
    return {'over': lab + boat + ram + ho + up + winch(140, 175) + rail(180, 238, 176, 9, GREY) + door(320, 175, 7, 15)}


def researchO():
    rib = lambda x, y: '<path d="' + ' '.join(f'M{x + d} {y + 3} v24' for d in range(6, 44, 6)) + f'" stroke="{N}" stroke-opacity=".3" stroke-width="1.2"></path>'
    lab = ''.join(f'<rect x="{x}" y="{y}" width="46" height="30" rx="2" fill="{c}" stroke="{N}" stroke-width="1.4"></rect>' + rib(x, y) for x, y, c in ((362, 112, '#2F6E92'), (362, 228, PALE), (458, 112, PALE)))
    boat = f'<path d="M534 252 h40 q14 3 20 11 q-6 8 -20 11 h-40 Z" fill="#E07B2A" stroke="{N}" stroke-width="1.4"></path><rect x="546" y="257" width="16" height="12" rx="2" fill="{W}" stroke="{N}" stroke-width="1"></rect>'
    wire = f'<path d="M150 186 H52" stroke="{N}" stroke-width="1.4"></path>'
    return lab + boat + wire + drum(150, 186) + stack(604, 116, INK) + stack(604, 238, INK) + rafts2((632,), (116, 240)) + drum(876, 160) + f'<path d="M66 126 L92 130 M66 246 L92 242" stroke="{GREY}" stroke-width="4"></path>'


def specF():
    return bow(110, 200, 236)


def cableR():
    return casing(82, 66, 90, '#2F5468') + f'<path d="M396 214 H484 M516 214 H604" stroke="{N}" stroke-opacity=".3" stroke-width="2.4"></path>' + bitts(420, 196) + bitts(580, 196)


def cableF():
    return bow(96, 200, 236)


def fpsoF():
    kit = ''.join(f'<rect x="{x}" y="{y}" width="38" height="13" rx="6.500" fill="{W}" stroke="{N}" stroke-width="1.1"></rect><path d="M{x} {y + 22} h38 M{x} {y + 34} h38 M{x + 12} {y + 16} v30 M{x + 26} {y + 16} v30" stroke="{N}" stroke-opacity=".45" stroke-width="1.6"></path>' for x, y in ((396, 146), (452, 130), (508, 146), (564, 130)))
    return kit + f'<path d="M390 172 H610" stroke="{GOLD}" stroke-width="3"></path>'


def pipelayR():
    return ''.join(f'<rect x="489" y="{y}" width="22" height="18" rx="3" fill="{GOLD}" stroke="{N}" stroke-width="1.3"></rect><path d="M500 {y} v18" stroke="{GREY}" stroke-width="3"></path>' for y in (60, 92, 124)) + f'<path d="M480 24 a20 12 0 0 1 40 0" fill="none" stroke="{N}" stroke-width="4"></path>'


def researchF():
    return bow(88, 180, 240)


def researchR():
    return casing(68, 84, 60, INK) + f'<path d="M430 176 V150 M570 176 V150" stroke="{STEEL}" stroke-width="6"></path>' + winch(500, 176)


# ---- session 6: the platforms. They have no ship's hull, so nothing is added but what is drawn here
def racks(xs, y0, y1):
    """The toothed racks along a leg, which the pinions climb."""
    return '<path d="' + ' '.join(f'M{x} {y0} V{y1}' for x in xs) + f'" stroke="{GREY}" stroke-width="4.500" stroke-dasharray="2 2.500"></path>'


def hoist(x, y0, y1, y2):
    """The hoist in a derrick: lines from the crown, the travelling block, the drill string."""
    return f'<path d="M{x - 4} {y0} V{y1} M{x + 4} {y0} V{y1}" stroke="{N}"></path><rect x="{x - 6}" y="{y1}" width="12" height="10" rx="2" fill="{GOLD}" stroke="{N}"></rect><path d="M{x} {y1 + 10} V{y2}" stroke="{N}" stroke-width="2.500"></path>'


def seams(xs, y0, y1, o=.22):
    return '<path d="' + ' '.join(f'M{x} {y0} V{y1}' for x in xs) + f'" stroke="{N}" stroke-opacity="{o}" stroke-width="1.2"></path>'


def jib(x0, y0, x1, y1, w, n, c):
    """A lattice jib from its foot to its tip."""
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    p = lambda t, s: f'{F(x0 + ux * L * t - uy * w * s)} {F(y0 + uy * L * t + ux * w * s)}'
    z = 'M' + ' L'.join(p(k / n, 1 - k % 2 * 2) for k in range(n + 1))
    d = f'M{p(0, 1)} L{p(1, .6)} M{p(0, -1)} L{p(1, -.6)}'
    return f'<path d="{d}" stroke="{N}" stroke-width="3.400"></path><path d="{d}" stroke="{c}" stroke-width="1.8"></path><path d="{z}" stroke="{c}" stroke-width="1.3" fill="none"></path>'


def hook(x, y0, y1):
    return f'<path d="M{x} {y0} V{y1}" stroke="{N}" stroke-width="1.2"></path><rect x="{x - 4}" y="{y1}" width="8" height="7" rx="1.500" fill="{GOLD}" stroke="{N}"></rect><path d="M{x} {y1 + 7} v3 q0 4 -4 3" stroke="{N}" stroke-width="1.8" fill="none"></path>'


def jackup():
    return dict(over=racks((303, 331, 563, 591), 42, 138) + racks((303, 331, 563, 591), 210, 316) + hoist(210, 36, 88, 136) + seams((360, 420, 480, 540, 620, 680, 730), 171, 207)
                + floors(612, 748, (130, 146)) + door(738, 169) + raft(716, 169) + dome(632, 100, 5) + door(248, 146, 7, 10) + '<path d="M520 169 h26 M520 163 h26" stroke="#8E6F4E" stroke-width="3"></path>')


def semisub():
    lines = '<path d="M194 196 L120 339 M206 196 L170 339 M806 196 L880 339 M794 196 L830 339" stroke="#E8E2D4" stroke-opacity=".75" stroke-width="1.8" stroke-dasharray="6 4"></path>'
    drums = ''.join(f'<circle cx="{x}" cy="129" r="7" fill="{GOLD}" stroke="{N}"></circle><circle cx="{x}" cy="129" r="2" fill="{N}"></circle>' for x in (191, 809))
    return dict(over=lines + drums + hoist(500, 8, 42, 88) + seams((236, 276, 724, 764), 146, 220) + ticks(256, 176, 268, 1) + ticks(744, 176, 268, 1) + seams(range(250, 821, 80), 109, 141)
                + seams((330, 440, 560, 670), 270, 301) + dome(596, 60, 5) + door(666, 97) + hook(150, 56, 60) + hook(860, 60, 64) + bitts(344, 98) + vent(380, 98))


def cranevessel():
    a2 = f'<path d="M622 94 L654 64 L682 94" fill="none" stroke="{N}" stroke-width="3.500"></path><path d="M654 64 L560 6" stroke="{N}" stroke-width="1.2"></path>'
    cabs = ''.join(f'<rect x="{x}" y="{y}" width="12" height="10" rx="1.500" fill="{INK}" stroke="{W}" stroke-width="1"></rect>' for x, y in ((611, 98), (842, 88)))
    pipe = f'<path d="M216 132 V338" stroke="{N}" stroke-width="5"></path><path d="M216 14 V338" stroke="{GOLD}" stroke-width="2.600"></path><path d="M206 176 h20 l-3 26 h-14 Z" fill="{GREY}" stroke="{N}"></path>'
    base = ''.join(f'<path d="M{x} 132 h{w} l-7 -5 h-{w - 14} Z" fill="{GREY}"></path>' for x, w in ((616, 68), (766, 84)))
    return dict(over=pipe + a2 + base + cabs + jib(648, 94, 560, 6, 5, 11, RED) + jib(812, 84, 930, 4, 6, 13, RED) + hook(560, 6, 58) + hook(930, 58, 62) + seams(range(180, 861, 85), 134, 175)
                + seams((180, 210, 486, 514, 790, 820), 180, 268) + ticks(236, 184, 268, -1) + ticks(846, 184, 268, -1) + seams(range(230, 800, 114), 272, 303) + floors(272, 398, (106, 122)) + dome(388, 88, 5)
                + '<path d="M424 112 v20 M490 112 v20 M556 112 v20" stroke="%s" stroke-width="3"></path>' % GREY)


def wtiv():
    x = lambda t: 174 + 404 * t; y = lambda t: 95 - 82.5 * t
    lat = 'M' + ' L'.join(f'{F(x(k / 20))} {F(y(k / 20) + (3.500 if k % 2 else -3.500))}' for k in range(21))
    return dict(over=racks((123, 153), 8, 84) + racks((823, 853), 8, 112) + f'<path d="{lat}" stroke="{N}" stroke-opacity=".6" stroke-width="1.2" fill="none"></path>' + seams((643, 675), 58, 150, .3)
                + f'<path d="M632 82 h22 M632 108 h22 M664 82 h22 M664 108 h22" stroke="{N}" stroke-opacity=".5" stroke-width="1.4"></path>'
                + ''.join(f'<rect x="246" y="{q}" width="10" height="9" rx="2" fill="{GREY}" stroke="{N}"></rect>' for q in (106, 122, 137)) + floors(868, 950, (98, 114, 131)) + door(944, 150) + raft(872, 150) + dome(944, 56, 4)
                + f'<path d="M700 150 h118" stroke="{GREY}" stroke-width="3.500"></path>' + rail(190, 245, 150, 8, GREY) + bitts(222, 150) + bitts(606, 150))


def floatingdock():
    prop = f'<path d="M262 200 h7 v34 h-7 Z" fill="#7A2E1F" stroke="{N}" stroke-width="1.2"></path><ellipse cx="277" cy="219" rx="3.500" ry="14" fill="{GOLD}" stroke="{N}"></ellipse><path d="M277 219 h12" stroke="{N}" stroke-width="3"></path>'
    pads = ''.join(f'<circle cx="{x}" cy="190" r="8" fill="{GOLD}" stroke="{N}" stroke-width="1.4"></circle><circle cx="{x}" cy="190" r="3" fill="{N}"></circle>' for x in (320, 422, 524, 626))
    ship = ''.join(f'<rect x="{x}" y="144" width="74" height="6" fill="{STEEL}" stroke="{N}"></rect>' for x in (344, 432, 520, 608)) + '<path d="M252 196 H810" stroke="#E9E4D6" stroke-width="2"></path>' + ticks(796, 176, 226, -1) + '<path d="M784 150 v12 m-6 -2 q6 8 12 0" stroke="#F3F0E8" stroke-width="2" fill="none"></path>'
    wall = ''.join(f'<circle cx="{x}" cy="146" r="4" fill="{INK}" stroke="{W}"></circle>' for x in (72, 100, 128, 156, 872, 900, 928)) + door(108, 252, 9, 17) + door(900, 252, 9, 17) + ticks(46, 160, 250, 1) + ticks(954, 160, 250, -1)
    ladder = f'<path d="M160 122 V252 M168 122 V252" stroke="{GREY}" stroke-width="1.4"></path><path d="M164 124 V252" stroke="{GREY}" stroke-width="8" stroke-dasharray="1.2 5"></path>'
    man = f'<g fill="{N}"><circle cx="228" cy="240" r="2"></circle><path d="M226 243 h4 v9 h-4 Z"></path></g>'
    return dict(over=prop + ship + pads + wall + ladder + man + hook(210, 66, 74) + hook(730, 66, 74) + seams(range(120, 900, 60), 262, 298, .16) + dome(940, 72, 4))


def topjib(x, y, a, b):
    return jib(x, y, a, b, 6, 10, RED)


def jackupO():
    return racks_top((317, 95), (317, 277), (577, 186)) + f'<path d="M268 132 V240 M296 132 V240 M324 132 V240 M352 132 V240 M380 132 V240" stroke="{N}" stroke-opacity=".3"></path>' + ''.join(f'<rect x="{x}" y="{y}" width="26" height="18" rx="2" fill="{c}" stroke="{N}"></rect>' for x, y, c in ((430, 150, STEEL), (462, 150, GOLD), (430, 256, GOLD), (494, 256, STEEL))) + ''.join(f'<path d="M424 {y} H540" stroke="#8E6F4E" stroke-width="3"></path>' for y in (186, 192, 198, 204)) + rafts2((640, 690), (108, 264))


def racks_top(*c):
    """The pinions of the jacking gear at the corners of the legs."""
    return ''.join(f'<circle cx="{x + a}" cy="{y + b}" r="5" fill="{GOLD}" stroke="{N}"></circle>' for x, y in c for a in (-24, 24) for b in (-24, 24))


def semisubO():
    return ''.join(f'<path d="M{x} 90 h30 M{x} 98 h30" stroke="#8E6F4E" stroke-width="3"></path>' for x in (330, 372, 414)) + ''.join(f'<rect x="{x}" y="{y}" width="30" height="20" rx="2" fill="{c}" stroke="{N}"></rect>' for x, y, c in ((330, 248, STEEL), (372, 248, GOLD), (414, 248, STEEL), (330, 220, GOLD))) + drum(798, 96) + drum(798, 276) + '<path d="M184 82 L150 40 M184 290 L150 332 M816 82 L850 40 M816 290 L850 332" stroke="#E8E2D4" stroke-width="2" stroke-dasharray="6 4"></path>'


def cranevesselO():
    return topjib(616, 116, 560, 116) + topjib(850, 256, 930, 256) + f'<rect x="566" y="300" width="80" height="32" fill="{PALE}" stroke="{N}"></rect><path d="M586 300 v32 M606 300 v32 M626 300 v32" stroke="{STEEL}"></path><rect x="664" y="300" width="68" height="32" fill="{PALE}" stroke="{N}"></rect>' + rafts2((280,), (98, 266)) + f'<circle cx="216" cy="186" r="6" fill="{GOLD}" stroke="{N}"></circle>'


def wtivO():
    return racks_top((138, 94), (138, 278), (838, 94), (838, 278)) + ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{N}" stroke-opacity=".4"></circle>' for x in (640, 680) for y in (116, 156)) + f'<path d="M758 217 v32 M708 226 h42 M768 226 h42" stroke="{N}" stroke-opacity=".5"></path>' + f'<path d="M250 98 v66 M420 98 v66 M590 98 v66" stroke="{GREY}" stroke-width="4"></path>'


def floatingdockO():
    ship = ''.join(f'<rect x="{x}" y="154" width="74" height="64" rx="2" fill="#5F7F95" stroke="{N}" stroke-width="1.3"></rect><path d="M{x + 25} 154 v64 M{x + 49} 154 v64" stroke="{N}" stroke-opacity=".45"></path>' for x in (344, 432, 520, 608))
    house = f'<rect x="268" y="138" width="60" height="96" rx="3" fill="{W}" stroke="{N}" stroke-width="1.4"></rect><rect x="284" y="176" width="20" height="20" rx="3" fill="{INK}" stroke="{N}"></rect>'
    jibs = ''.join(f'<path d="M{x} {y} l70 {d}" stroke="{N}" stroke-width="6"></path><path d="M{x} {y} l70 {d}" stroke="{GOLD}" stroke-width="3.500"></path>' for x in (150, 670) for y, d in ((79, 34), (293, -34)))
    return ship + house + jibs + f'<path d="M700 186 h30 M716 176 v20" stroke="{GREY}" stroke-width="4"></path><path d="M44 62 H956 M44 310 H878" stroke="{GREY}" stroke-dasharray="8 3" stroke-width="1.6"></path>'


def jackupE(rear=False):
    o = racks((336, 364, 636, 664), 32, 138) + racks((336, 364, 636, 664), 218, 316) + seams((420, 460, 540, 580), 171, 209)
    return o + (hoist(500, 42, 92, 130) + bitts(386, 170) if rear else floors(402, 598, (121, 139)) + door(496, 170, 8, 14))


def semisubE():
    return ''.join(ticks(x, 170, 296, d) for x, d in ((370, 1), (630, -1))) + seams((400, 450, 550, 600), 116, 145) + ''.join(f'<path d="M{a} 186 L{b} 338" stroke="#E8E2D4" stroke-opacity=".75" stroke-width="1.8" stroke-dasharray="6 4"></path>' for a, b in ((325, 292), (673, 708)))


def cranevesselE(rear=False):
    o = ''
    for x, d in ((380, -1), (620, 1)):
        o += jib(x, 80, x + 60 * d, 8, 5, 9, RED) + hook(x + 60 * d, 8, 44) + f'<path d="M{x} 54 L{x + 60 * d} 8" stroke="{N}"></path><rect x="{x + 28 * d - 6}" y="88" width="12" height="10" rx="1.500" fill="{INK}" stroke="{W}"></rect>'
    o += ''.join(ticks(x, 184, 296, d) for x, d in ((360, 1), (640, -1))) + seams((370, 435, 500, 565, 630), 134, 172)
    return o + (f'<path d="M500 14 V338" stroke="{GOLD}" stroke-width="2.600"></path><path d="M490 174 h20 l-3 26 h-14 Z" fill="{GREY}" stroke="{N}"></path>' if rear else dome(470, 84, 5) + door(496, 130, 7, 12))


def wtivE(rear=False):
    o = racks((335, 365, 635, 665), 8, 114) + seams((390, 445, 555, 610), 152, 224, .16) + ticks(344, 196, 262, 1) + ticks(656, 196, 262, -1)
    if rear:
        lat = 'M' + ' L'.join(f'{F(390 + 216 * k / 14)} {F(82.8 - 71.500 * k / 14 + (3.500 if k % 2 else -3.500))}' for k in range(15))
        return o + f'<path d="{lat}" stroke="{N}" stroke-opacity=".6" stroke-width="1.2" fill="none"></path>' + hook(608, 12, 84) + f'<path d="M450 86 h22 M450 116 h22" stroke="{N}" stroke-opacity=".5" stroke-width="1.4"></path>'
    return o + floors(422, 578, (98, 116, 134)) + dome(436, 50, 4) + '<path d="M410 176 v12 m-6 -2 q6 8 12 0 M590 176 v12 m-6 -2 q6 8 12 0" stroke="#F3F0E8" stroke-width="2.4" fill="none"></path>'


def floatingdockE():
    return ''.join(hook(x, 28, 44) + f'<rect x="{x2}" y="22" width="20" height="13" fill="{GOLD}" stroke="{N}"></rect>' for x, x2 in ((376, 290), (624, 690))) + rail(276, 324, 62, 7, GREY) + rail(676, 724, 62, 7, GREY)


# ---- session 7: dredging, harbour and rescue
def tyres(xs, y, r=6):
    """Tyres that hang over the side."""
    return ''.join(f'<path d="M{x} {y - r} v-9" stroke="{GREY}" stroke-width="1.4"></path><circle cx="{x}" cy="{y}" r="{r - 1.5}" fill="none" stroke="#1E262B" stroke-width="3.8"></circle>' for x in xs)


def line(d, c=GREY, w=3):
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linejoin="round"></path>'


def reelh(x, y):
    """A reel with a fire hose."""
    return f'<circle cx="{x}" cy="{y}" r="6" fill="{RED}" stroke="{N}" stroke-width="1"></circle><circle cx="{x}" cy="{y}" r="2.4" fill="{GOLD}"></circle>'


def dredger():
    pipes = line('M270 150 V140 H740 V150', RED, 4) + line('M350 140 v10 M430 140 v10 M560 140 v10 M600 140 v10', RED, 3) + ''.join(f'<rect x="{x - 4}" y="137" width="8" height="6" fill="{GOLD}" stroke="{N}" stroke-width=".9"></rect>' for x in (350, 430, 560, 600))
    hoist = winch(596, 150) + winch(440, 150) + winch(278, 150) + line('M646 100 L604 142 M475 104 L448 142 M313 108 L286 142', N, 1.2)
    joint = ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></circle>' for x, y in ((640, 186), (470, 214))) + line('M300 326 v5 M282 326 v5 M316 324 v5', N, 2)
    ho = floors(762, 868, (69, 87, 105, 123)) + door(764, 136, 7, 13) + buoy(842, 133) + dome(790, 46, 5) + rail(886, 944, 139, 8, GREY) + rail(48, 262, 150, 8, GREY) + vent(150, 150) + vent(180, 150)
    return {'over': pipes + hoist + joint + ho + uptake(738, 118, 12, 32)}


def cutterdredger():
    wire = line('M846 92 L742 188 M846 92 L770 182', N, 1.5) + line('M768 178 L800 176 L812 330', N, 1.2)
    ladder = line('M812 226 L944 290', GOLD, 3) + ''.join(f'<path d="M{x} {y} l5 -11" stroke="{GOLD}" stroke-width="1.6"></path>' for x, y in ((830, 238), (890, 266), (914, 278)))
    ho = floors(432, 578, (158, 174)) + door(432, 177, 6, 12) + door(602, 177, 6, 12) + buoy(566, 178) + dome(690, 96, 4) + rail(432, 578, 140, 8, GREY) + rail(236, 426, 190, 8, GREY) + vent(300, 190) + vent(330, 190) + uptake(408, 158, 13, 32)
    frame = line('M232 178 H262 V190 M160 190 V160 H168 M224 168 V150', STEEL, 3) + line('M530 176 H560 M530 176 V168', GREY, 5)
    return {'in': fender(146, 820, 200) + seams((560, 640, 720), 200, 226), 'over': wire + ladder + ho + frame}


def hopper():
    walk = rail(312, 832, 130, 9, GREY) + ''.join(f'<path d="M{x} 142 v8" stroke="{GREY}" stroke-width="2"></path>' for x in range(270, 850, 40)) + line('M256 146 H846', RED, 2)
    ho = floors(66, 210, (116,)) + door(66, 126, 6, 13) + buoy(190, 126) + door(180, 78, 6, 13) + dome(104, 52, 4) + rail(150, 206, 96, 8, GREY) + raft(168, 96) + reelh(886, 132)
    ram = ''.join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{GREY}" stroke="{N}"></circle>' for x, y in ((262, 128), (302, 96), (800, 128), (840, 96)))
    er = platform(74, 216, 190, (84, 116, 148)) + uptake_in(203, 219, 162)
    sand = '<path d="' + ' '.join(f'M{258 + (j * j * 37 + j * 211) % 582} {182 + (j * j * 13 + j * 53) % 90} h{2 + j % 3}' for j in range(90)) + f'" stroke="{N}" stroke-opacity=".28" stroke-width="1.5" stroke-linecap="round"></path><path d="M252 171 Q420 160 560 168 T848 172" stroke="#7FB3C8" stroke-width="3" stroke-opacity=".8" fill="none"></path>'
    return {'in': fender(54, 246, 158) + fender(854, 946, 158), 'over': walk + ho + ram + er + sand}


def pushboat():
    barge = seams(range(580, 1000, 70), 214, 262) + line('M500 214 H1000', N, 1.2) + bitts(516, 190) + bitts(990, 190) + line('M552 190 v-5 M640 190 v-5 M730 190 v-5 M820 190 v-5 M910 190 v-5', GREY, 3)
    ho = floors(154, 296, (174,)) + door(154, 186, 6, 13) + door(284, 186, 6, 13) + buoy(230, 190) + rail(152, 298, 152, 8, GREY) + vent(180, 152) + uptake(196, 126, 14, 26) + raft(236, 152) + ''.join(f'<path d="M337 {y} h5" stroke="{GREY}" stroke-width="1.4"></path>' for y in range(100, 198, 7)) + line('M342 98 V198', GREY, 1.4)
    wh = door(274, 80, 7, 14) + dome(288, 56, 4) + line('M372 56 v-14', N, 1.6) + rail(262, 398, 98, 7, GREY)
    return {'in': fender(64, 466, 210), 'over': barge + ho + wh + tyres((414, 436, 458), 218) + bitts(400, 200)}


def fireboat():
    main = line('M316 176 V70', GOLD, 3) + line('M340 170 H446 V176 M806 170 H700 V176', RED, 4) + ''.join(f'<path d="M340 {y} h6" stroke="{GREY}" stroke-width="1.4"></path>' for y in range(80, 176, 8)) + line('M346 78 V176', GREY, 1.4) + rail(290, 340, 62, 8, GREY)
    ho = floors(384, 676, (143,)) + door(384, 161, 7, 14) + door(560, 161, 7, 14) + buoy(620, 164) + buoy(430, 164) + reelh(500, 166) + reelh(530, 166) + reelh(228, 168) + rail(384, 456, 110, 8, GREY) + dome(500, 76, 5) + raft(400, 110) + raft(420, 110) + vent(350, 176)
    gun = line('M668 104 l14 -9', GOLD, 4) + f'<rect x="661" y="100" width="8" height="9" fill="{GREY}"></rect>'
    return {'in': fender(78, 780, 186), 'over': main + ho + gun + tyres((110, *range(480, 760, 54)), 198) + bitts(120, 176) + bitts(690, 176)}


def pilotboat():
    strop = '<path d="' + ' '.join(f'M{x} 164 v12' for x in range(120, 700, 36)) + f'" stroke="{STEEL}" stroke-width="2"></path>'
    grab = line('M446 134 H736 M446 134 v5 M540 134 v5 M640 134 v5 M736 134 v5', PALE, 1.6) + line('M700 90 L752 160', PALE, 1.8)
    gear = raft(400, 170) + vent(350, 170) + vent(320, 170) + buoy(404, 150) + door(424, 142, 10, 27) + dome(610, 82, 5) + line('M480 82 V44 M500 82 V50', N, 1.6) + bitts(120, 164) + bitts(700, 160)
    wiper = line('M712 104 l10 16 M690 101 v12', PALE, 1.4)
    lamps = f'<circle cx="560" cy="31" r="3.4" fill="{W}" stroke="{N}"></circle><circle cx="560" cy="24" r="3.4" fill="#C2412B" stroke="{N}"></circle>'
    return {'in': line('M130 250 Q500 252 880 240', '#C9D0D3', 1.2), 'over': strop + grab + gear + wiper + lamps}


def sarboat():
    grab = line('M480 140 H700 M480 140 v4 M590 140 v4 M700 140 v4', PALE, 1.6) + line('M760 152 Q800 140 846 139 M770 152 v8 M808 143 v8 M846 139 v8', PALE, 1.8)
    gear = raft(376, 180) + buoy(388, 156) + vent(330, 180) + dome(420, 98, 5) + line('M440 98 V50 M456 98 V60', N, 1.6) + rail(520, 640, 74, 9, PALE) + bitts(110, 176) + bitts(330, 176)
    boat = f'<path d="M196 172 H240 L248 162 H200 Z" fill="{GOLD}" stroke="{N}" stroke-width="1"></path>' + line('M206 162 V146 H222', GREY, 2.4)
    win = line('M520 110 V132 M570 110 V132 M620 110 V132', '#E07B2A', 3)
    return {'in': line('M96 226 Q560 230 930 196', '#C9D0D3', 1.6), 'over': grab + gear + boat + win}


def oval(x, y, r, c=GREY):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{N}" stroke-width="1.1"></circle>'


def raftT(x, y):
    return f'<rect x="{x}" y="{y}" width="16" height="8" rx="4" fill="{W}" stroke="{N}" stroke-width="1"></rect>'


def dredgerO():
    pipe = line('M258 160 H300 M740 160 H754 M876 160 H886 V180 H900 M258 160 V170', RED, 5) + line('M300 160 H740 M360 124 V248 M450 124 V248 M570 124 V248 M660 124 V248', RED, 4) + ''.join(oval(x, 160, 5, GOLD) for x in (280, 360, 450, 570, 660))
    gan = ''.join(f'<path d="M{x} 254 h44 v17 h-44 Z" stroke="{GOLD}" stroke-width="4" fill="none"></path>' + drum(x + 60, 261) for x in (290, 454))
    return pipe + gan + line('M300 120 H740 M300 252 H740', GREY, 2) + ''.join(oval(x, y, 4) for x in (180, 200) for y in (130, 240)) + raftT(744, 108) + raftT(744, 256)


def cutterdredgerO():
    well = f'<path d="M812 168 H880 M812 204 H880" stroke="{N}" stroke-width="2.4"></path>' + line('M830 172 l20 28 l20 -28 l20 28 l20 -28', N, 1.6) + ''.join(line(f'M950 186 L{950 + 22 * a} {186 + 22 * b}', '#7A5E22', 2) for a, b in ((1, 0), (0, 1), (0, -1), (.7, .7), (.7, -.7)))
    swing = line('M812 132 L880 60 M812 240 L880 312', N, 1.4)
    return well + swing + line('M240 186 H258 M390 186 H404', RED, 5) + oval(290, 130, 5) + oval(320, 130, 5) + raftT(590, 124) + raftT(590, 240) + stack(404, 236)


def hopperO():
    return ''.join(line(f'M262 {y} H838', RED, 2) for y in (112, 260)) + '<path d="' + ' '.join(f'M{x} 110 v6 M{x} 256 v6' for x in range(280, 850, 30)) + f'" stroke="{N}" stroke-width="2"></path>' + raftT(222, 116) + raftT(222, 132) + oval(890, 150, 6, RED) + line('M906 186 H940', N, 3) + drum(920, 158)


def pushboatO():
    hatch = '<path d="' + ' '.join(f'M{x} 100 V272' for x in range(600, 980, 70)) + f'" stroke="{STEEL}" stroke-opacity=".5" stroke-width="2"></path>'
    wires = line('M441 136 L534 106 M441 236 L534 266 M441 136 L560 266 M441 236 L560 106', N, 1.4)
    knees = ''.join(f'<rect x="474" y="{y}" width="20" height="22" rx="3" fill="#1E262B" stroke="{N}"></rect>' for y in (122, 228))
    return hatch + wires + knees + stack(196, 136) + raftT(236, 252) + oval(76, 130, 4) + oval(76, 242, 4)


def fireboatO():
    m = line('M316 186 H366 V100 H700 V186 H798', RED, 4) + ''.join(reelh(x, y) for x, y in ((420, 108), (420, 264), (720, 120), (720, 252)))
    return m + raftT(392, 150) + raftT(392, 214) + f'<circle cx="890" cy="186" r="9" fill="{GREY}" stroke="{N}"></circle>' + line('M880 186 h20', GOLD, 3) + '<path d="' + ' '.join(f'M{x} 80 a5 5 0 1 0 .1 0 M{x} 282 a5 5 0 1 0 .1 0' for x in range(110, 380, 54)) + f'" fill="none" stroke="#1E262B" stroke-width="3.6"></path>'


def pilotboatO():
    r = line('M430 100 H740 L770 146 M430 272 H740 L770 226 M890 146 V226', PALE, 2) + '<path d="' + ' '.join(f'M{x} 96 v8 M{x} 268 v8' for x in range(440, 740, 50)) + f'" stroke="{PALE}" stroke-width="2.4"></path>'
    return r + raftT(400, 140) + raftT(400, 224) + oval(330, 150, 5) + oval(330, 222, 5) + line('M770 160 H880 M770 173 H880 M770 199 H880 M770 212 H880', GREY, 1) + drum(900, 186)


def sarboatO():
    whale = f'<path d="M752 104 Q880 130 940 186 Q880 242 752 268 Q776 186 752 104 Z" fill="#2F5468" stroke="{N}" stroke-width="1.6"></path>' + line('M790 134 Q850 152 890 186 Q850 220 790 238', PALE, 2)
    return whale + f'<path d="M196 236 h46 q12 9 0 18 h-46 Z" fill="{GOLD}" stroke="{N}"></path>' + raftT(380, 120) + raftT(380, 244) + oval(330, 140, 5) + oval(330, 232, 5) + drum(860, 186) + line('M80 96 H236 M306 96 H460 M80 276 H236 M306 276 H460', PALE, 1.8)


def dredgerE(s):   # s: where starboard is, -1 to the left
    x = 500 + s * 104
    return line(f'M{x} 146 V128 H{500 + s * 124} V156', GOLD, 5) + line(f'M{500 + s * 124} 164 V292', RED, 2) + ''.join(line(f'M{500 + s * 112} {y} h{s * 24}', N, 2) for y in (190, 230, 270)) + rail(400, 440, 196, 8, GREY)


def cutterdredgerE(f):
    o = rail(384, 424, 196, 8, GREY) + rail(576, 616, 196, 8, GREY) + tyres((392, 608), 216)
    return o + (line('M462 196 L500 236 M538 196 L500 236', N, 1.6) + line('M392 206 L330 336 M608 206 L670 336', N, 1.4) if f else ''.join(f'<rect x="{x}" y="184" width="28" height="16" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>' for x in (446, 526)))


def pushboatE(f):
    return line('M440 74 V80 M560 74 V80', GREY, 3) + dome(456, 36, 4) + (line('M400 196 V262 M460 196 V262 M540 196 V262 M600 196 V262', N, 1) + bitts(396, 190) + bitts(604, 190) if f else tyres((412, 588), 216) + door(496, 186, 8, 13) + uptake(446, 126, 14, 24))


def fireboatE(f):
    return tyres((408, 592), 196) + reelh(446, 168) + reelh(554, 168) + rail(474, 526, 34, 7, GREY) + ('' if f else door(494, 160, 10, 15))


def pilotboatE(f):
    o = dome(470, 116, 5) + line('M540 116 V84', N, 1.6)
    return o + (line('M482 130 l8 18 M518 130 l-8 18', PALE, 1.4) + line('M424 206 Q500 262 576 206', PALE, 1.4) if f else door(494, 152, 12, 23) + raft(440, 176) + raft(560, 176))


def sarboatE(f):
    o = dome(474, 84, 5) + line('M526 84 V56', N, 1.6) + rail(472, 528, 84, 8, PALE)
    return o + (f'<path d="M430 180 Q440 154 500 152 Q560 154 570 180 Z" fill="#2F5468" stroke="{N}" stroke-width="1.4"></path>' + line('M452 168 Q500 156 548 168', PALE, 1.8) if f else door(494, 160, 12, 20) + raft(446, 180) + raft(554, 180))


# ---- session 8: navy and ice
def plane(x, y, a=0, k=1):
    """A parked aircraft from above, its nose to the right, turned by a."""
    return f'<path transform="translate({x} {y}) rotate({a}) scale({k})" d="M34 0 L22 -3.500 L8 -4 L-8 -20 H-16 L-10 -4 L-20 -4 L-27 -11 H-32 L-29 0 L-32 11 H-27 L-20 4 L-10 4 L-16 20 H-8 L8 4 L22 3.500 Z M22 0 H10" fill="#A9B5BD" stroke="{N}" stroke-width="1.1"></path>'


def frigate():
    ho = floors(280, 600, (130,)) + door(296, 158) + door(404, 158) + door(586, 158) + buoy(312, 146) + buoy(572, 146) + line('M168 160 V100 M262 160 V100', N, 1) + line('M604 118 H686', N, 1.2)
    rib = '<path d="M472 134 h52 l-6 10 h-42 Z" fill="#4A5A66" stroke="#0B2233" stroke-width="1.2"></path>' + line('M466 128 V122 H532 V128 M480 122 v12 M516 122 v12', STEEL, 2)
    miss = ''.join(f'<path d="M{x} 104 l16 -14 l6 5 l-12 9 Z" fill="{STEEL}" stroke="{N}" stroke-width="1"></path>' for x in (424, 446, 468))
    top = dome(622, 84, 5) + line('M676 84 V52 M670 60 h12', N, 1.6) + line('M518 66 H498 M542 66 H562 M498 70 v-8 M562 70 v-8 M530 10 V2', N, 1.6) + ''.join(f'<rect x="{x}" y="50" width="9" height="9" rx="1" fill="{GREY}" stroke="{N}" stroke-width=".8"></rect>' for x in (520, 532)) + rail(284, 324, 104, 7, GREY) + rail(398, 416, 104, 7, GREY) + rail(156, 196, 96, 7, GREY)
    deck = rail(52, 146, 160, 6, GREY) + rail(840, 950, 137, 7, GREY) + bitts(900, 136) + raft(560, 104) + raft(578, 104) + line('M612 150 H690', N, 1)
    num = f'<text x="742" y="196" text-anchor="middle" fill="{W}" font-family="Archivo, sans-serif" font-weight="800" font-size="24" letter-spacing="2">F 802</text>'
    return {'in': line('M40 176 H700 Q840 172 960 156', '#04121C', 1.2).replace('fill=', 'stroke-opacity=".35" fill='), 'over': ho + rib + miss + top + deck + num}


def minehunter():
    ho = floors(502, 714, (112,)) + door(492, 149) + door(700, 149) + buoy(520, 138) + buoy(684, 138) + raft(486, 150) + rail(500, 536, 92, 7, GREY) + rail(700, 716, 92, 7, GREY)
    up = line('M560 56 V30 M690 56 V38', N, 1.6) + dome(676, 54, 5) + rail(828, 922, 130, 8, GREY) + bitts(890, 129) + bitts(204, 150) + vent(420, 150) + vent(446, 150)
    gear = ''.join(f'<path d="M{x} 124 v30" stroke="{GREY}" stroke-width="1.4"></path>' for x in (240, 262, 284)) + line('M232 154 H290', GREY, 3) + winch(140, 150) + line('M836 292 Q900 286 940 262 M842 300 H960 M836 308 Q900 314 940 330', '#BFE3EE', 1.4)
    return {'in': fender(64, 940, 188), 'over': ho + up + gear}


def icebreaker():
    ho = floors(520, 770, (97, 116, 133)) + door(524, 149, 7, 13) + door(752, 149, 7, 13) + buoy(544, 142) + rail(520, 538, 70, 8, GREY) + rail(744, 768, 70, 8, GREY) + dome(570, 40, 6) + dome(610, 40, 4) + line('M700 14 h-14 M700 14 h14', N, 2)
    hangar = f'<path d="M262 110 h44 v40 h-44 Z" fill="#C9D3DA" stroke="{N}" stroke-width="1"></path>' + line('M262 118 H306 M262 126 H306 M262 134 H306 M262 142 H306', GREY, 1) + door(360, 149, 7, 14) + buoy(346, 136) + vent(330, 104) + rail(312, 378, 104, 7, GREY)
    net = line('M66 132 l-10 -6 M250 132 l10 -6', GREY, 2) + rail(780, 940, 147, 9, GREY) + bitts(840, 148) + winch(812, 149) + rail(80, 140, 150, 7, GREY)
    light = ''.join(f'<circle cx="{x}" cy="37" r="3.4" fill="{GOLD}" stroke="{N}"></circle>' for x in (726, 742))
    bow = line('M812 262 Q862 250 906 196', W, 1.6).replace('fill=', 'stroke-opacity=".35" fill=')
    return {'in': fender(60, 830, 196) + bow, 'over': ho + hangar + net + light}


def carrier():
    isl = floors(640, 736, (62, 76)) + rail(640, 684, 40, 6, GREY) + rail(706, 734, 40, 6, GREY) + dome(652, 40, 5) + line('M724 40 V18 M716 26 h16', N, 1.6) + door(644, 94, 6, 12) + line('M684 18 h24', N, 2)
    gal = line('M70 114 H940', N, 1.2) + ''.join(f'<path d="M{x} 108 v8 h20 v-8" fill="{GREY}" stroke="{N}" stroke-width="1"></path>' for x in (106, 250, 860, 900)) + '<path d="' + ' '.join(f'M{x} 108 v5' for x in range(30, 980, 16)) + f'" stroke="{GREY}" stroke-width="1.4"></path>'
    tractor = f'<path d="M560 94 v-7 h8 v-4 h8 v11 Z M596 94 v-6 h20 v6 Z" fill="{GOLD}" stroke="{N}" stroke-width="1"></path>'
    hang = posts(230, 820, 118, 120, 174, .25, 3) + line('M152 124 H828', N, 1).replace('fill=', 'stroke-opacity=".35" fill=')
    raf = ''.join(raft(x, 196) for x in (650, 690, 730, 770))
    return {'in': fender(56, 960, 188), 'over': isl + gal + tractor + hang + raf}


def submarine():
    skin = '<path d="' + ' '.join(f'M{x} 151 v9 M{x} 248 v5' for x in range(180, 920, 46)) + f'" stroke="{STEEL}" stroke-opacity=".3" stroke-width="1"></path>' + line('M290 154 H900', STEEL, 1).replace('fill=', 'stroke-opacity=".5" fill=')
    hatch = ''.join(f'<rect x="{x}" y="146" width="22" height="5" rx="2" fill="#33434D" stroke="{N}" stroke-width="1"></rect>' for x in (262, 440, 700, 830)) + bitts(330, 150) + bitts(780, 149)
    sail = line('M530 100 H596', STEEL, 1.4).replace('fill=', 'stroke-opacity=".6" fill=') + ''.join(f'<rect x="{x}" y="96" width="6" height="5" fill="#BFE3EE" fill-opacity=".8"></rect>' for x in (580, 589)) + line('M564 90 V66 M590 92 V70', GREY, 2.4) + f'<path d="M526 146 h60" stroke="{STEEL}" stroke-opacity=".4" stroke-width="1.4"></path>'
    crew = ''.join(f'<path d="M{x} 236 h44" stroke="#8E9CA5" stroke-width="2"></path>' for x in (500, 556)) + ''.join(f'<rect x="{x}" y="{y}" width="3" height="8" fill="#C2412B"></rect>' for x, y in ((494, 226), (644, 166)))
    screw = line('M112 200 H138', STEEL, 3) + f'<path d="M318 236 H480" stroke="{GOLD}" stroke-width="2"></path>'
    return {'over': skin + hatch + sail + crew + screw}


def frigateO():
    vls = line('M690 154 H766 V218 H690 Z', N, 1.4)
    miss = ''.join(f'<path d="M{x} 158 h9 v20 h-9 Z M{x} 194 h9 v20 h-9 Z" fill="{STEEL}" stroke="{N}" stroke-width="1"></path>' for x in (424, 438, 452, 466))
    ribs = ''.join(f'<path d="M480 {y} h40 q10 5 0 10 h-40 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path>' for y in (128, 234))
    net = '<path d="' + ' '.join(f'M{x} 124 v-7 M{x} 248 v7' for x in range(48, 148, 12)) + f'" stroke="{GREY}" stroke-width="1.6"></path>' + line('M150 146 V226', W, 2)
    return vls + miss + ribs + net + line('M156 186 H274 M196 138 V234', N, 1).replace('fill=', 'stroke-opacity=".4" fill=') + oval(645, 168, 5, W) + raftT(560, 138) + raftT(560, 226) + drum(900, 186) + line('M910 186 H944', N, 2.4)


def minehunterO():
    return drum(160, 222) + line('M112 132 H150 M112 240 H150', GOLD, 3) + oval(430, 122, 5) + oval(450, 122, 5) + raftT(472, 128) + raftT(472, 236) + line('M340 214 H372 M340 226 H372', N, 1.2) + f'<path d="M240 158 v30 M262 158 v30 M280 158 v30" stroke="{GREY}" stroke-width="1.4"></path>' + drum(850, 186) + line('M860 186 H900', N, 2.4) + rail(500, 700, 148, 6, GREY)


def icebreakerO():
    hang = line('M256 156 H374 M256 171 H374 M256 201 H374 M256 216 H374', STEEL, 1) + f'<path d="M250 154 v64" stroke="{GREY}" stroke-width="5"></path>'
    net = '<path d="' + ' '.join(f'M{158 + 77 * c:.0f} {186 + 77 * d:.0f} L{158 + 86 * c:.0f} {186 + 86 * d:.0f}' for c, d in ((0, 1), (.5, .87), (.87, .5), (.5, -.87), (0, -1), (-.5, .87), (-.87, .5), (-.5, -.87), (-.87, -.5), (.87, -.5))) + f'" stroke="{GREY}" stroke-width="2.4"></path>'
    fore = drum(840, 166) + drum(840, 206) + line('M850 166 H900 M850 206 H900', N, 2.4) + oval(800, 130, 4) + oval(800, 242, 4) + f'<rect x="812" y="176" width="20" height="20" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>'
    return hang + net + fore + raftT(500, 110) + raftT(500, 254)


def carrierO():
    land = line('M96 192 L503 82 M92 252 L640 104', W, 2) + ''.join(line(f'M{x} {y} l16 56', STEEL, 2) for x, y in ((122, 192), (150, 184), (178, 177), (206, 169)))
    park = plane(330, 254, -70, .9) + plane(382, 258, -70, .9) + plane(434, 262, -70, .9) + plane(486, 264, -70, .9) + plane(806, 246, -110, .9) + plane(856, 232, -110, .9) + plane(912, 146, 0, .9)
    cat = line('M640 122 L900 128', PALE, 2.4) + f'<path d="M632 104 l16 34" stroke="{STEEL}" stroke-width="9"></path>'
    lift = line('M540 264 H614', GOLD, 2) + line('M800 288 V262 H860 V276', GOLD, 1.6)
    edge = '<path d="' + ' '.join(f'M{x} {288 + (x - 120) * .0136:.0f} v6' for x in range(130, 536, 16)) + f'" stroke="{GREY}" stroke-width="2"></path>'
    return land + park + cat + lift + edge + f'<text x="952" y="224" fill="{W}" font-family="Archivo, sans-serif" font-weight="800" font-size="26" transform="rotate(90 952 224)" text-anchor="middle">07</text>'


def submarineO():
    walk = line('M250 172 H520 M250 200 H520 M610 172 H850 M610 200 H850', STEEL, 1.4).replace('fill=', 'stroke-opacity=".7" fill=') + '<path d="' + ' '.join(f'M{x} 146 V226' for x in range(300, 860, 56)) + f'" stroke="{STEEL}" stroke-opacity=".22" stroke-width="1"></path>'
    hat = ''.join(f'<circle cx="{x}" cy="186" r="7" fill="#33434D" stroke="{STEEL}" stroke-width="1.4"></circle><path d="M{x - 4} 186 h8" stroke="{STEEL}" stroke-width="1.4"></path>' for x in (272, 450, 700)) + f'<rect x="826" y="180" width="34" height="12" rx="5" fill="#33434D" stroke="{STEEL}" stroke-width="1.2"></rect>'
    cleat = ''.join(f'<path d="M{x} {y} h10" stroke="{STEEL}" stroke-width="3"></path>' for x in (330, 780) for y in (164, 208))
    sail = f'<path d="M588 178 q14 8 0 16" fill="none" stroke="#BFE3EE" stroke-width="2"></path>' + oval(566, 186, 3) + line('M880 160 Q934 170 942 186 Q934 202 880 212', STEEL, 1.6)
    return walk + hat + cleat + sail


def frigateE(f):
    o = line('M470 60 V44 M530 60 V44', N, 1.6) + dome(466 if f else 534, 62, 4)
    o += f'<path d="M438 150 v26 M562 150 v26" stroke="{GREY}" stroke-width="5"></path>'
    return o + (line('M430 210 Q500 236 570 210', N, 1).replace('fill=', 'stroke-opacity=".35" fill=') if f else line('M500 134 V182', N, 1.6) + rail(456, 544, 130, 7, GREY))


def minehunterE(f):
    return dome(450, 62, 5) + line('M560 62 V40', N, 1.6) + line('M410 206 H590', N, 3).replace('fill=', 'stroke-opacity=".4" fill=') + line('M412 196 H588 M412 200 H588', GOLD, 1.4) + ('' if f else raft(410, 178) + raft(577, 178) + drum(560, 170))


def icebreakerE(f):
    if f:
        return line('M500 214 Q470 262 430 286 M500 214 Q530 262 570 286', W, 1.4).replace('fill=', 'stroke-opacity=".3" fill=') + dome(440, 78, 6) + dome(560, 78, 4) + rail(392, 420, 176, 8, GREY) + rail(580, 608, 176, 8, GREY)
    return f'<path d="M474 134 h72 v42 h-72 Z" fill="{PALE}" stroke="{N}" stroke-width="1.2"></path>' + line('M480 142 H540 M480 150 H540 M480 158 H540 M480 166 H540', GREY, 1.2) + dome(440, 78, 6)


def carrierE(f):
    s = -1 if f else 1
    x = 500 + s * 110
    side = '<path d="' + ' '.join(f'M{v} 108 v8' for v in range(360, 650, 20)) + f'" stroke="{GREY}" stroke-width="2"></path>'
    isl = f'<path d="M{x - 18} 66 h36 M{x - 18} 78 h36" stroke="{N}" stroke-width="3" stroke-dasharray="5 4"></path>' + line(f'M{x + 14} 44 V26 M{x - 14} 44 V32', N, 1.6) + line(f'M{x - 16} 28 h32', N, 2)
    o = side + isl
    if f:
        return o + line('M560 96 L548 96 M610 96 L598 96', GOLD, 3) + line('M424 130 H576 M424 146 H576', N, 1).replace('fill=', 'stroke-opacity=".3" fill=')
    return o + ''.join(f'<circle cx="{v}" cy="102" r="2.4" fill="{c}"></circle>' for v, c in ((300 + 20, '#59B36A'), (334, '#59B36A'), (348, '#E2B13C'))) + line('M424 130 H576 M424 146 H576 M500 120 V170', N, 1).replace('fill=', 'stroke-opacity=".35" fill=')


def submarineE(f):
    o = '<path d="M446 192 A60 60 0 0 1 554 192 M441 214 H452 M548 214 H559 M446 248 A60 60 0 0 0 554 248" fill="none" stroke="#8E9CA5" stroke-opacity=".45" stroke-width="1.2"></path>' + line('M478 161 H522', '#8E9CA5', 2) + line('M491 84 h18', '#BFE3EE', 3) + line('M492 74 V56', GREY, 2.4) + '<path d="M440 112 L436 116 M560 112 L564 116" stroke="#8E9CA5" stroke-width="1.4"></path>'
    if f:
        return o + ''.join(f'<circle cx="{x}" cy="{y}" r="9.500" fill="none" stroke="#8E9CA5" stroke-width="1.4"></circle><path d="M{x - 9} {y} h18" stroke="#8E9CA5" stroke-opacity=".6" stroke-width="1"></path>' for x, y in ((480, 208), (520, 208), (480, 232), (520, 232))) + '<path d="M478 254 Q500 266 522 254" fill="none" stroke="#8E9CA5" stroke-width="2.4"></path><path d="M500 280 v10" stroke="#8E9CA5" stroke-width="2"></path>'
    return o + '<path d="M412 214 v12 M588 214 v12 M494 142 h12 M494 298 h12" stroke="#8E9CA5" stroke-width="2"></path><circle cx="500" cy="220" r="42" fill="none" stroke="#8E9CA5" stroke-opacity=".4" stroke-width="1.2"></circle>'


def quad(x, y, w, h, c, r=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{N}" stroke-width="1"></rect>'


def dashes(xs, y, h, c=PALE, w=1.6, o=1):
    return '<path d="' + ' '.join(f'M{x} {y} v{h}' for x in xs) + f'" stroke="{c}" stroke-width="{w}" stroke-opacity="{o}" fill="none"></path>'


def fishing():
    net = f'<circle cx="150" cy="140" r="17" fill="#5E7F64" stroke="{N}"></circle>' + line('M136 134 q14 -12 28 0 M136 146 q14 12 28 0 M150 124 V156', '#3F5A45', 1.2) + f'<circle cx="150" cy="140" r="5" fill="{GREY}" stroke="{N}"></circle>'
    board = f'<path d="M64 134 l20 -4 l4 30 l-20 4 Z" fill="#8A6A3E" stroke="{N}" stroke-width="1.2"></path>' + line('M67 143 l19 -4 M69 153 l19 -4', N, 1.4) + line('M78 130 L111 74', N, 1)
    rig = line('M471 22 L112 70 M471 22 L640 66', N, .9) + line('M464 30 V156 M478 30 V156', GREY, 1) + ''.join(f'<path d="M464 {y} h14" stroke="{GREY}"></path>' for y in range(38, 156, 8)) + f'<circle cx="300" cy="40" r="5" fill="{GOLD}" stroke="{N}"></circle><circle cx="471" cy="146" r="5" fill="{GOLD}" stroke="{N}"></circle>'
    boxes = ''.join(quad(x, y, 18, 8, '#5FA8C8') for x, y in ((214, 152), (234, 152), (224, 143))) + ''.join(f'<circle cx="{x}" cy="157" r="3" fill="#E07B2A" stroke="{N}" stroke-width=".7"></circle>' for x in (190, 197, 204))
    ho = floors(556, 712, (112,)) + door(566, 160, 9, 22) + buoy(588, 118) + buoy(690, 118) + raft(584, 64) + dome(640, 64, 5) + line('M600 64 V30 M606 64 V40', N, 1.4) + vent(546, 160)
    return {'in': dashes(range(385, 660, 45), 171, 5, N, 7, .7) + line('M700 188 Q830 178 930 146', '#4E6E84', 3), 'over': rig + net + board + boxes + ho + line('M700 168 Q820 158 938 119', GOLD, 2.6) + bitts(760, 160) + bitts(92, 168)}


def fishingO():
    net = f'<rect x="129" y="160" width="42" height="52" rx="6" fill="#5E7F64" stroke="{N}"></rect>' + dashes(range(134, 170, 6), 161, 50, '#3F5A45', 1.2)
    boards = ''.join(f'<path d="M98 {y} l34 {d} v7 l-34 {-d} Z" fill="#8A6A3E" stroke="{N}"></path>' for y, d in ((118, -10), (240, 10)))
    boxes = ''.join(quad(x, y, 16, 12, '#5FA8C8') for x, y in ((300, 232), (318, 232), (300, 246), (318, 246)))
    poles = line('M378 100 L306 62 M378 272 L306 310', N, 5) + line('M378 100 L306 62 M378 272 L306 310', GOLD, 3)
    fore = drum(766, 172) + drum(766, 192) + line('M776 186 H862', N, 2) + oval(850, 186, 4) + oval(740, 118, 4) + oval(740, 254, 4) + line('M726 98 C822 104 874 142 874 186 C874 230 822 268 726 274', '#D5D2C8', 1.6)
    return poles + net + boards + boxes + fore + raftT(584, 122) + raftT(584, 242) + line('M250 176 L170 176 M250 196 L170 196', GOLD, 1.4)


def fishingE(f):
    o = dome(462, 106, 4) + line('M548 106 V72', N, 1.4) + buoy(452, 178)
    if f:
        return o + line('M436 184 L404 44 M564 184 L596 44', N, 5) + line('M436 184 L404 44 M564 184 L596 44', GOLD, 3) + line('M404 44 L494 60 M596 44 L506 60', N, .9) + line('M420 178 Q500 160 580 178', PALE, 1.6)
    return o + ''.join(f'<path d="M{x} 176 l22 -6 v24 l-22 6 Z" fill="#8A6A3E" stroke="{N}" stroke-width="1.2"></path>' for x in (424, 554)) + line('M500 60 L310 96 M500 60 L690 96', N, .9) + tyres((432, 568), 208)


def motoryacht():
    glass = dashes(range(300, 660, 44), 130, 30, PALE, 2.4) + line('M264 140 L300 132 M352 158 L380 132 M484 158 L512 132', W, 1) + line('M250 124 H664', '#D5D2C8', 2)
    aft = line('M186 120 H256 M190 120 V172', N, 4) + line('M186 120 H256 M190 120 V172', PALE, 2) + rail(132, 186, 172, 12, GREY) + quad(206, 158, 30, 5, '#8A6A3E') + line('M221 163 V172', N, 2) + quad(196, 160, 8, 12, '#7FA9C0') + quad(238, 160, 8, 12, '#7FA9C0')
    steps_ = ''.join(quad(66 - 8 * k, 188 + 12 * k, 10, 4, '#B7A88C', 0) for k in range(4))
    fly = quad(360, 88, 60, 9, '#7FA9C0', 3) + quad(440, 86, 34, 10, '#7FA9C0', 3) + line('M528 90 l8 -8', N, 2) + rail(336, 420, 96, 8, GREY) + line('M438 30 V14 M462 30 V8', N, 1.2)
    more = quad(742, 156, 32, 5, PALE, 2) + quad(780, 156, 26, 5, PALE, 2) + buoy(712, 150) + line('M728 122 l20 34', N, 1.2) + bitts(840, 172) + bitts(150, 172)
    return {'in': line('M62 182 H850 Q912 178 960 152', '#B8441A', 2) + ''.join(f'<circle cx="{x}" cy="236" r="3" fill="{N}"></circle>' for x in (112, 124)) + quad(330, 186, 34, 18, 'none', 2), 'over': glass + aft + steps_ + fly + more}


def motoryachtO():
    teak = ''.join(line(f'M34 {y} H68', '#7A5C30', 1) for y in range(116, 264, 10)) + '<path d="M78 98 H248 V274 H78 Z" fill="#B08D57" stroke="#0B2233" stroke-width="1.2"></path>' + ''.join(line(f'M80 {y} H246', '#7A5C30', 1) for y in range(108, 272, 10))
    seat = f'<path d="M92 130 h16 v112 h-16 Z M108 130 h38 v12 h-38 Z M108 230 h38 v12 h-38 Z" fill="#7FA9C0" stroke="{N}" stroke-width="1.2"></path>' + quad(122, 152, 30, 68, '#8A6A3E', 4)
    fly = f'<path d="M336 136 h18 v100 h-18 Z M354 136 h40 v14 h-40 Z M354 222 h40 v14 h-40 Z" fill="#7FA9C0" stroke="{N}" stroke-width="1.2"></path>' + quad(362, 160, 26, 52, '#8A6A3E', 4) + quad(560, 152, 14, 68, INK, 3) + quad(530, 156, 16, 22, '#7FA9C0', 4) + quad(530, 194, 16, 22, '#7FA9C0', 4) + line('M586 132 Q604 186 586 240', '#7FA9C0', 5)
    sun = line('M740 138 V234 M766 138 V234 M792 138 V234', '#B9B09C', 1.4) + quad(720, 144, 14, 84, PALE, 5)
    return teak + seat + fly + sun + drum(884, 186) + line('M892 186 H950', N, 2) + line('M716 118 L690 126 M716 254 L690 246', GREY, 2) + line('M730 96 Q880 116 944 180 M730 276 Q880 256 944 192', '#D5D2C8', 1.8)


def motoryachtE(f):
    if f:
        return line('M500 132 V160 M464 132 V160 M536 132 V160', PALE, 2.4) + line('M480 136 l10 18 M520 136 l10 18', PALE, 1.2) + line('M424 176 Q500 158 576 176 M462 166 V172 M538 166 V172', PALE, 1.8) + quad(468, 162, 64, 8, '#E8E2D4', 3)
    return line('M430 132 H570 M452 132 V172 M500 132 V172 M548 132 V172', PALE, 2.4) + quad(466, 164, 68, 9, '#7FA9C0', 3) + ''.join(quad(x, 202 + 8 * k, 20, 4, '#B7A88C', 0) for x in (424, 556) for k in range(4)) + line('M430 124 H570', '#D5D2C8', 3)


def ctv():
    cab = door(386, 194, 12, 30) + ''.join(raft(x, 140) for x in (410, 432)) + quad(470, 128, 34, 12, '#C9D0D3') + dashes(range(476, 502, 6), 131, 6, GREY, 1.4) + rail(384, 560, 140, 9, GREY) + buoy(560, 176)
    wh = door(584, 194, 13, 34) + ''.join(f'<rect x="{x}" y="162" width="26" height="14" rx="4" fill="{INK}"></rect>' for x in (620, 660, 700)) + line('M604 96 V60 M612 96 V70', N, 1.4) + line('M752 118 l12 18', N, 1.2) + dashes(range(606, 740, 6), 146, 0, PALE)
    deck_ = quad(150, 160, 56, 36, '#2F6E92') + dashes(range(158, 204, 8), 163, 30, '#1C4A66', 1.6) + quad(266, 180, 18, 16, '#8E9CA5') + line('M784 184 H904', GOLD, 2) + ''.join(quad(900 + 8 * k, 180 - 7 * k, 10, 4, '#B7A88C', 0) for k in range(4)) + line('M930 158 V136 M906 180 V158 M906 158 L930 136', GOLD, 2)
    side = ''.join(f'<path d="M{x} 209 h16 l-14 26 h-16 Z" fill="{W}" fill-opacity=".85"></path>' for x in (720, 750, 780)) + line('M84 214 H930', '#1E262B', 5) + ''.join(f'<ellipse cx="{x}" cy="224" rx="6" ry="4" fill="{N}"></ellipse>' for x in (360, 376))
    return {'in': side, 'over': deck_ + cab + wh + line('M946 156 q14 4 20 2 M954 174 q10 3 18 1 M956 194 q8 2 16 1 M952 212 q8 2 14 1', '#6A6A66', 1.6) + bitts(100, 196) + bitts(880, 186)}


def ctvO():
    grid_ = '<path d="' + ' '.join(f'M{x} 138 V234' for x in range(796, 922, 14)) + ' ' + ' '.join(f'M786 {y} H922' for y in range(148, 234, 14)) + f'" stroke="#7A6E54" stroke-opacity=".5" fill="none"></path>'
    gate = quad(922, 160, 16, 52, '#B7A88C', 1) + line('M926 160 V212 M932 160 V212', GOLD, 2) + line('M790 134 H920 M790 238 H920', GOLD, 2.4)
    con = dashes(range(158, 204, 8), 138, 36, '#1C4A66', 1.6) + ''.join(oval(x, y, 3) for x in (110, 280, 366) for y in (128, 244)) + line('M96 118 H374 M96 254 H374', '#D5D2C8', 1.8) + quad(110, 170, 26, 30, '#8E9CA5')
    cab = ''.join(raftT(x, y) for x in (400, 422) for y in (126, 238)) + quad(476, 150, 34, 24, '#C9D0D3') + quad(476, 198, 34, 24, '#C9D0D3') + ''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="{GREY}" fill-opacity=".6"></circle>' for x in (493,) for y in (162, 210))
    return grid_ + gate + con + cab + line('M940 134 q16 52 0 104', '#5A5A56', 2) + bitts(890, 136) + bitts(890, 246)


def ctvE(f):
    top_ = dome(456, 120, 4) + line('M540 120 V92', N, 1.4) + line('M388 214 H424 M576 214 H612', '#1E262B', 5)
    if f:
        return top_ + line('M476 134 V160 M524 134 V160', PALE, 2.6) + line('M452 138 l10 18 M500 138 l10 18 M546 138 l10 18', PALE, 1.2) + line('M480 166 V146 H520 V166', GOLD, 2.4) + quad(484, 160, 32, 5, '#B7A88C', 0)
    return top_ + door(494, 189, 13, 27) + quad(426, 168, 34, 21, '#2F6E92') + dashes(range(431, 458, 6), 170, 17, '#1C4A66', 1.4) + line('M556 188 V160 L532 144 L520 152', GOLD, 4) + ''.join(line(f'M{x} 206 v30 M{x + 12} 206 v30 M{x} 214 h12 M{x} 222 h12 M{x} 230 h12', PALE, 1.4) for x in (428, 560))


def fastcat():
    lower = ''.join(f'<rect x="{x}" y="181" width="13" height="8" rx="2" fill="{INK}"></rect>' for x in range(300, 850, 26)) + door(170, 194, 13, 16) + door(262, 194, 13, 16) + quad(200, 178, 46, 17, '#C9D0D3', 2) + dashes(range(206, 244, 7), 180, 13, GREY, 1.2)
    up = rail(278, 398, 120, 9, GREY) + rail(592, 622, 120, 9, GREY) + quad(300, 108, 40, 12, '#C9D0D3') + dashes(range(306, 338, 6), 111, 6, GREY, 1.4) + quad(350, 98, 24, 22, '#B8441A') + line('M356 98 V90 M366 98 V90', GREY, 4) + vent(384, 120)
    br = dashes(range(676, 800, 24), 101, 15, PALE, 2) + line('M690 94 V66 M700 94 V74', N, 1.3) + line('M806 103 l12 12', PALE, 1.2) + f'<circle cx="640" cy="106" r="2.6" fill="#3FA36B"></circle>' + dome(660, 94, 5)
    glint = line('M176 160 L200 142 M330 160 L356 142 M506 160 L530 142', W, 1)
    side = dashes(range(300, 900, 60), 214, 30, N, 1, .3) + ''.join(f'<ellipse cx="{x}" cy="224" rx="7" ry="4" fill="{N}"></ellipse>' for x in (106, 122)) + line('M90 254 H900', '#C9D0D3', 1)
    return {'in': side, 'over': lower + up + br + glint + line('M74 188 h64 M74 188 v8 M96 188 v8 M118 188 v8', PALE, 1.6) + bitts(112, 196) + line('M846 272 h28', GOLD, 1.6) + bitts(912, 196)}


def fastcatO():
    win = ''.join(line(f'M160 {y} H606', '#D5D2C8', 1.4) for y in (136, 236)) + '<path d="' + ' '.join(f'M{x} 118 V254' for x in range(200, 400, 40)) + f'" stroke="{GREY}" stroke-opacity=".35" fill="none"></path>'
    gear = quad(300, 150, 40, 72, '#C9D0D3', 2) + ''.join(f'<circle cx="320" cy="{y}" r="10" fill="{GREY}" fill-opacity=".6"></circle>' for y in (168, 204)) + stack(352, 136) + stack(352, 236) + rail(414, 580, 236, 0, GREY)
    lounge = ''.join(quad(x, y, 14, 22, '#7FA9C0', 3) for x in (420, 450, 480, 510, 540) for y in (190, 140))
    bow_ = f'<path d="M850 116 Q894 124 900 186 Q894 248 850 256" fill="none" stroke="{GREY}" stroke-width="2"></path>' + drum(916, 124) + drum(916, 248) + line('M856 106 H930 M856 266 H930', '#B8441A', 3)
    aft = drum(98, 134) + drum(98, 238) + oval(84, 116, 3) + oval(84, 256, 3) + line('M76 108 V264', '#D5D2C8', 2)
    return win + gear + lounge + bow_ + aft


def fastcatE(f):
    o = line('M376 172 H624', '#B8441A', 2.4) + line('M472 96 V70 M480 96 V78', N, 1.3) + line('M392 120 V112 H432 M608 120 V112 H568', GREY, 1.4)
    if f:
        return o + line('M476 100 L472 114 M500 100 V114 M524 100 L528 114', PALE, 2) + line('M430 212 Q500 200 570 212', PALE, 1.6) + dashes((400, 600), 214, 50, N, 1.2, .5) + ''.join(f'<ellipse cx="{x}" cy="224" rx="5" ry="6" fill="{N}"></ellipse>' for x in (388, 612))
    return o + door(436, 195, 14, 26) + door(550, 195, 14, 26) + quad(470, 172, 60, 23, '#C9D0D3', 2) + dashes(range(476, 528, 8), 175, 17, GREY, 1.2) + rail(368, 632, 196, 8, GREY) + ''.join(f'<circle cx="{x}" cy="238" r="4" fill="{GOLD}"></circle>' for x in (400, 600))


def tallship():
    reef = ''.join(line(' '.join(f'M{x} {y} v6' for x in range(m - h + 10, m + h - 4, 12)), '#A89A78', 1) for m in (520, 740) for y, h in ((74, 84), (102, 102), (132, 118)))
    stays = line('M520 12 L306 108 M740 12 L526 108 M300 16 L118 172 M520 116 L330 180 M740 116 L560 180 M740 60 L986 142', N, .9)
    brace = line('M436 46 L304 20 M426 70 L304 60 M656 44 L522 20', N, .6)
    mz = f'<path d="M296 40 L200 64 M296 90 L156 118 M296 140 L146 158" stroke="#A89A78" stroke-width="1" fill="none"></path>'
    tops = ''.join(line(f'M{m - 14} 112 L{m} 62 L{m + 14} 112', N, .9) for m in (300, 520, 740))
    deck_ = rail(610, 676, 166, 0) + door(412, 184, 10, 16) + door(612, 184, 9, 14) + drum(840, 184) + buoy(560, 176) + buoy(360, 176) + ''.join(vent(x, 184) for x in (380, 590)) + quad(690, 172, 24, 12, '#8A6A3E')
    carve = line('M862 192 Q890 184 918 188 M868 200 Q892 192 916 200', GOLD, 2.2) + line('M74 204 Q88 200 104 202 M76 212 Q90 208 104 210', GOLD, 2) + line('M936 160 L916 236 M960 152 L914 236', N, 1) + line('M906 180 L950 160', N, 1.4)
    ports = ''.join(f'<circle cx="{x}" cy="216" r="3" fill="#E8D9A0" stroke="{N}" stroke-width=".9"></circle>' for x in range(130, 190, 20)) + ''.join(f'<circle cx="{x}" cy="216" r="3" fill="#E8D9A0" stroke="{N}" stroke-width=".9"></circle>' for x in range(370, 850, 30))
    return {'in': line('M72 187 H912', GOLD, 2) + line('M76 206 H912', GOLD, 1.4) + ports, 'over': reef + stays + brace + mz + tops + deck_ + carve}


def tallshipO():
    C_ = 186
    planks = ''.join(line(f'M{x0} {y} H{x1}', '#7A5C30', .8) for y, x0, x1 in ((136, 190, 760), (150, 130, 820), (164, 100, 850), (208, 100, 850), (222, 130, 820), (236, 190, 760)))
    upper = ''.join(f'<g transform="rotate({a} {m} {C_})"><rect x="{m - 3 + d}" y="{C_ - h}" width="6" height="{2 * h}" rx="3" fill="#6E563C" stroke="{N}" stroke-width=".8"></rect><path d="M{m + 3 + d} {C_ - h + 4} Q{m + 20 + d} {C_} {m + 3 + d} {C_ + h - 4}" fill="#FBF7EC" fill-opacity=".9" stroke="#6B5B45" stroke-width=".8"></path></g>' for m in (520, 740) for a, h, d in ((-20, 104, 5), (-23, 74, 10)))
    ropes = ''.join(line(f'M{m - 30 + k * 10} {e} L{m} {C_}', N, .8) for m in (300, 520, 740) for k in range(4) for e in (120, 252)) + line('M300 186 H520 M520 186 H740', N, 1)
    gear = quad(560, 168, 24, 36, '#5B4A30') + line('M568 168 V204 M576 168 V204', N, 1) + oval(850, 186, 9, '#8A6A3E') + oval(850, 186, 4) + ''.join(line(f'M850 186 L{850 + 15 * a:g} {186 + 15 * b:g}', '#5A4632', 2.4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) + ''.join(oval(x, y, 3) for x in (140, 360, 640, 800) for y in (130, 242))
    boats = f'<path d="M352 128 q26 -11 52 0 q-26 11 -52 0 Z M170 262 q30 -12 60 0 q-30 12 -60 0 Z" fill="{PALE}" stroke="{N}" stroke-width="1.2"></path>' + line('M196 172 h28 v28 h-28 Z', '#5A4632', 2)
    return planks + gear + boats + ropes + upper


def tallshipE(f):
    seams = line(' '.join(f'M{500 + d} {a} Q{500 + d * 1.05:g} {(a + b) / 2:g} {500 + d * 1.12:g} {b}' for a, b, w in ((44, 61, 70), (70, 86, 86), (98, 115, 104), (128, 146, 120), (160, 170, 134)) for d in (-w * .55, -w * .2, w * .2, w * .55)), '#A89A78', .8)
    lifts = line('M500 14 L426 40 M500 14 L574 40 M500 44 L410 66 M500 44 L590 66 M500 72 L392 94 M500 72 L608 94 M500 100 L376 124 M500 100 L624 124', N, .7)
    hull_ = line('M406 188 H594', GOLD, 2) + line('M406 205 H594', GOLD, 1.4) + ''.join(f'<rect x="{x}" y="191" width="9" height="10" fill="#1E1E1E"></rect>' for x in ((420, 446, 546, 572) if f else (420, 446, 472, 519, 546, 572)))
    if f:
        return seams + lifts + hull_ + line('M500 152 L440 200 M500 152 L560 200', N, 1) + line('M486 190 Q470 196 462 190 M514 190 Q530 196 538 190', GOLD, 2)
    return seams + lifts + hull_ + rows(446, 210, 5, 24, 13, 11, fill='#E8D9A0') + line('M440 226 Q500 236 560 226', GOLD, 2.4) + line('M500 60 L474 172', '#5A4632', 4) + f'<path d="M398 170 q14 12 28 0 l-3 -7 h-22 Z" fill="{W}" stroke="{N}"></path>' + line('M402 163 V148 M422 163 V148', N, 1.6)


def yacht():
    sails = line('M482 60 L500 56 M448 96 L500 88 M414 132 L500 122 M380 164 L500 156', '#9AA3A8', 1.6) + line('M520 60 L560 62 M514 100 L638 104 M510 140 L720 146', '#B9AE96', 1) + f'<path d="M520 176 L700 176 L640 190 L520 190 Z" fill="#BFD6E0" fill-opacity=".55"></path>'
    deck_ = f'<path d="M388 214 Q394 194 424 196 L424 214 Z" fill="#7FA9C0" stroke="{N}" stroke-width="1.2"></path>' + quad(350, 207, 8, 8, '#A9B4BA') + quad(348, 205, 12, 3, STEEL, 1) + quad(370, 207, 8, 8, '#A9B4BA') + quad(368, 205, 12, 3, STEEL, 1) + line('M330 205 L350 211', N, 1) + quad(560, 200, 30, 4, '#A9B4BA') + quad(630, 203, 22, 3, '#A9B4BA')
    return {'in': line('M150 224 H884', GOLD, 1.6), 'over': sails + deck_ + line('M470 74 L530 74 M476 140 L524 140', GREY, 2.6) + line('M500 12 L470 74 L462 214 M500 12 L530 74 L520 214', N, .7) + line('M150 216 V196 H180 V216', '#C9D0D3', 2)}


def yachtO():
    C_ = 186
    teak = ''.join(line(f'M{x0} {y} H{x1}', '#7A5C30', .9) for y, x0, x1 in ((100, 240, 660), (112, 190, 720), (124, 170, 760), (136, 156, 790), (236, 156, 790), (248, 170, 760), (260, 190, 720), (272, 240, 660)))
    pit = f'<path d="M206 142 H396 Q408 142 408 154 V218 Q408 230 396 230 H206 Q196 230 196 218 V154 Q196 142 206 142 Z" fill="{PALE}" stroke="{N}" stroke-width="1.6"></path>' + quad(204, 164, 200, 44, '#B08D57') + ''.join(line(f'M206 {y} H402', '#7A5C30', .8) for y in range(170, 206, 7)) + quad(214, 146, 110, 14, '#3E5C6E', 4) + quad(214, 212, 110, 14, '#3E5C6E', 4) + quad(340, 146, 60, 14, '#3E5C6E', 4) + quad(340, 212, 60, 14, '#3E5C6E', 4)
    wheel = line('M292 164 V208', N, 3) + oval(296, C_, 5, PALE)
    house = quad(560, 172, 28, 28, '#7FA9C0', 3) + quad(604, 176, 20, 20, '#7FA9C0', 3) + quad(700, 172, 26, 28, '#C9D0D3', 3) + line('M436 152 H620 M436 220 H620', '#8A6A3E', 2.4) + f'<path d="M410 146 Q438 142 440 {C_} Q438 230 410 226 Z" fill="#7FA9C0" stroke="{N}" stroke-width="1.2"></path>'
    winch_ = ''.join(oval(x, y, 6, STEEL) + oval(x, y, 2.4) for x in (352, 384) for y in (134, 238))
    main = line('M500 186 L312 214', N, 7) + line('M500 186 L312 214', '#A9B4BA', 4) + f'<path d="M500 186 Q408 232 314 216 Z" fill="#F3F0E8" fill-opacity=".95" stroke="{N}" stroke-width="1.2"></path>' + line('M384 203 L352 238', N, 1.2)
    jib_ = f'<path d="M868 186 Q690 260 470 250 Q640 226 868 186 Z" fill="#EDE6D6" fill-opacity=".95" stroke="{N}" stroke-width="1.2"></path>' + line('M470 250 L384 240', N, 1.2)
    rails = line('M160 130 Q250 88 500 90 Q760 92 872 176 M160 242 Q250 284 500 282 Q760 280 872 196', '#E8E6E0', 1.4) + '<path d="' + ' '.join(f'M{x} 88 v5 M{x} 279 v5' for x in range(300, 720, 60)) + f'" stroke="{W}" stroke-width="3"></path>' + line('M150 150 V222', '#E8E6E0', 2.4)
    return teak + pit + wheel + house + winch_ + rails + main + jib_ + line('M500 186 L494 92 M500 186 L494 280', N, 1) + f'<circle cx="500" cy="186" r="8" fill="{GREY}" stroke="{N}" stroke-width="1.4"></circle>'


EXTRA = {'bulk': bulk, 'vlcc': vlcc, 'capricorn': capricorn, 'lng': lng, 'lpg': lpg, 'reefer': reefer, 'coaster': coaster, 'heavylift': heavylift, 'tug': tug, 'container': container, 'tanker': tanker, 'drillship': drillship, 'pipelay': pipelay, 'fpso': fpso, 'ferry': ferry, 'roro': roro, 'pctc': pctc, 'cruise': cruise, 'cattle': cattle, 'ahts': ahts, 'psv': psv, 'dsv': dsv, 'errv': errv, 'seismic': seismic, 'cableship': cableship, 'research': research, 'jackup': jackup, 'semisub': semisub, 'cranevessel': cranevessel, 'wtiv': wtiv, 'floatingdock': floatingdock}
TOP = {'vlccT': vlccT, 'tankerT': tankerT, 'capricornT': capricornT, 'lngT': lngT, 'lpgT': lpgT, 'reeferT': reeferT, 'coasterT': coasterT, 'heavyliftT': heavyliftT, 'ferryT': ferryT, 'roroT': roroT}
OVER = {'capricornT': capricornO, 'lngT': lngO, 'lpgT': lpgO, 'coasterT': coasterO, 'heavyliftT': heavyliftO, 'ferryT': ferryO, 'roroT': roroO, 'pctcT': pctcO, 'cruiseT': cruiseO, 'cattleT': cattleO, 'ahtsT': ahtsO, 'psvT': psvO, 'dsvT': dsvO, 'errvT': errvO, 'seismicT': seismicO, 'drillshipT': drillshipO, 'pipelayT': pipelayO, 'fpsoT': fpsoO, 'cableshipT': cableshipO, 'researchT': researchO, 'jackupT': jackupO, 'semisubT': semisubO, 'cranevesselT': cranevesselO, 'wtivT': wtivO, 'floatingdockT': floatingdockO}      # on top of what stands on deck
ENDS = {'lngF': lngF, 'lpgF': lpgF, 'lpgR': lpgR, 'reeferF': reeferF, 'coasterF': coasterF, 'heavyliftF': heavyliftF, 'coasterR': coasterR, 'pctcF': pctcF, 'pctcR': pctcR, 'cruiseF': cruiseE, 'cruiseR': cruiseE, 'cattleF': cattleF, 'cattleR': cattleR, 'roroF': roroF, 'roroR': roroR, 'ferryF': ferryF, 'ferryR': ferryR, 'ahtsF': ahtsF, 'ahtsR': ahtsR, 'psvF': offF, 'psvR': psvR, 'dsvF': offF, 'dsvR': dsvR, 'errvF': offF, 'errvR': errvR, 'seismicF': seismicF, 'seismicR': seismicR, 'drillshipF': specF, 'pipelayF': specF, 'pipelayR': pipelayR, 'cableshipF': cableF, 'cableshipR': cableR, 'fpsoF': fpsoF, 'fpsoR': fpsoF, 'researchF': researchF, 'researchR': researchR, 'jackupF': jackupE, 'jackupR': lambda: jackupE(True), 'semisubF': semisubE, 'semisubR': semisubE, 'cranevesselF': cranevesselE, 'cranevesselR': lambda: cranevesselE(True), 'wtivF': wtivE, 'wtivR': lambda: wtivE(True), 'floatingdockF': floatingdockE, 'floatingdockR': floatingdockE}

for _k in ('dredger', 'cutterdredger', 'hopper', 'pushboat', 'fireboat', 'pilotboat', 'sarboat'):
    EXTRA[_k], OVER[_k + 'T'] = globals()[_k], globals()[_k + 'O']
    if _k != 'hopper':
        for _f in 'FR':
            ENDS[_k + _f] = (lambda e, a: lambda: e(a))(globals()[_k + 'E'], (-1 if _f == 'F' else 1) if _k == 'dredger' else _f == 'F')

for _k in ('frigate', 'minehunter', 'icebreaker', 'carrier', 'submarine'):
    EXTRA[_k], OVER[_k + 'T'] = globals()[_k], globals()[_k + 'O']
    for _f in 'FR':
        ENDS[_k + _f] = (lambda e, f: lambda: e(f))(globals()[_k + 'E'], _f == 'F')

for _k in ('fishing', 'motoryacht', 'ctv', 'fastcat', 'tallship', 'yacht'):
    EXTRA[_k], OVER[_k + 'T'] = globals()[_k], globals()[_k + 'O']
    if _k != 'yacht':
        for _f in 'FR':
            ENDS[_k + _f] = (lambda e, f: lambda: e(f))(globals()[_k + 'E'], _f == 'F')


def fine(i, g):
    m = re.search(r'<clipPath id="hc\w*"><path d="([^"]+)"', g)
    if i in EXTRA and not m:   # a platform: only what is drawn by hand
        return g[:g.rindex('</svg>')] + f'<g class="fd-o">{EXTRA[i]()["over"]}</g></svg>', True
    if not m or i in SKIP:
        return g, False
    pts = outline(m.group(1)); wl = float(re.search(r'<rect x="0" y="([\d.]+)" width="1000" height="[\d.]+" fill="url\(#sea', g).group(1))
    cuts = [tuple(map(float, r)) for r in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', g[g.index('url(#hc'):]) if float(r[2]) > 60 and float(r[3]) > 30 and float(r[2]) < 990]
    free = lambda x0, x1, y0, y1: not any(c[0] < x1 and c[0] + c[2] > x0 and c[1] < y1 and c[1] + c[3] > y0 for c in cuts)
    a, b = min(p[0] for p in pts), max(p[0] for p in pts); L = b - a
    # the hull itself, inside its outline: darker towards the ends and the bilge, light under the deck edge, a stain line at the water
    inner = (f'<g class="fd-h"><rect x="{F(a)}" y="0" width="{F(L)}" height="340" fill="url(#fdx{i})"></rect><rect x="{F(a)}" y="{F(max(p[1] for p in pts) - 26)}" width="{F(L)}" height="26" fill="url(#fdy{i})"></rect>'
             f'<path d="M{F(a)} {F(wl + 1.5)} H{F(b)}" stroke="#2F3B2E" stroke-opacity=".35" stroke-width="3"></path></g>')
    out = []
    if i not in ('submarine', 'floatingdock', 'pushboat'):
        lo, hi = wl - (18 if i in SMALL else 30), wl + (20 if i in SMALL else 36)
        ys = [y for y in range(int(lo), int(hi) + 1, 6)]
        ends = [span(pts, y) for y in ys]; ends = [e for e in ends if e]
        if ends and i not in ('ahts', 'capricorn', 'yacht'):
            xb, xs = min(e[1] for e in ends) - 9, max(e[0] for e in ends) + 9
            if free(xb - 7, xb + 1, lo, hi):
                out.append(ticks(xb, lo, hi, -1))
            if free(xs, xs + 7, lo, hi) and i not in SMALL:
                out.append(ticks(xs, lo, hi, 1))
        mid = (a + b) / 2 - 8
        if i in CARGO and free(mid - 9, mid + 22, wl - 22, wl + 4):
            out.append(f'<g stroke="{W}" stroke-width="1.5" fill="none"><circle cx="{F(mid)}" cy="{F(wl - 9)}" r="5.500"></circle><path d="M{F(mid - 9)} {F(wl - 9)} h18 M{F(mid + 14)} {F(wl - 18)} v16 M{F(mid + 14)} {F(wl - 18)} h-4 M{F(mid + 14)} {F(wl - 14)} h5 M{F(mid + 14)} {F(wl - 9)} h5 M{F(mid + 14)} {F(wl - 5)} h5 M{F(mid + 14)} {F(wl - 2)} h5"></path></g>')
        # fairleads below the deck edge, fore and aft; a bilge keel; anodes near the propeller
        for t in ((.03, .07, .89, .93) if i not in SMALL else ()):
            x = a + L * t; c = column(pts, x)
            if c and c[1] - c[0] > 60 and free(x - 6, x + 6, c[0], c[0] + 14):
                out.append(f'<ellipse cx="{F(x)}" cy="{F(c[0] + 8)}" rx="4.500" ry="2.800" fill="{N}" stroke="{W}" stroke-opacity=".55" stroke-width="1.1"></ellipse>')
        x0, x1 = a + L * .36, a + L * .64; c0 = column(pts, (x0 + x1) / 2)
        if c0 and i not in SMALL and free(x0, x1, c0[1] - 9, c0[1] - 5):
            out.append(f'<path d="M{F(x0)} {F(c0[1] - 7)} H{F(x1)} l-5 3 H{F(x0 + 5)} Z" fill="{N}" fill-opacity=".45"></path>')
        for k in range(4):
            x = a + L * .13 + k * 13; c = column(pts, x)
            if c and i not in SMALL and free(x - 1, x + 9, c[1] - 15, c[1] - 9):
                out.append(f'<rect x="{F(x)}" y="{F(c[1] - 14)}" width="7" height="3" rx="1" fill="#C9D0D3" fill-opacity=".8"></rect>')
    ex = EXTRA.get(i, dict)()
    defs = (f'<defs class="fd-d"><linearGradient id="fdx{i}"><stop offset="0" stop-color="#04121C" stop-opacity=".42"></stop><stop offset=".13" stop-color="#04121C" stop-opacity=".06"></stop><stop offset=".45" stop-color="#FFF" stop-opacity=".07"></stop><stop offset=".84" stop-color="#04121C" stop-opacity="0"></stop><stop offset="1" stop-color="#04121C" stop-opacity=".34"></stop></linearGradient>'
            f'<linearGradient id="fdy{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04121C" stop-opacity="0"></stop><stop offset="1" stop-color="#04121C" stop-opacity=".38"></stop></linearGradient></defs>')
    k = g.index('<rect x="0" y="0" width="1000"'); g = g[:k] + defs + g[k:]
    # the group that holds the shading of the hull
    j = re.search(r'<g clip-path="url\(#hc\w*\)">(?:(?!</g>).)*?url\(#(?:hs|pl)\w*\)', g, re.S)
    if not j:
        return g, False
    e = j.end(); depth = 1
    for q in re.finditer(r'<g[ >]|</g>', g[e:]):
        depth += 1 if q.group()[1] == 'g' else -1
        if depth == 0:
            e += q.start(); break
    g = g[:e] + inner + '</g><g class="fd-m">' + ''.join(out) + ex.get('in', '') + '</g>' + g[e + 4:]
    if ex.get('under'):
        g = g[:j.start()] + '<g class="fd-u">' + ex['under'] + '</g>' + g[j.start():]
    ex['over'] = ex.get('over', '') + frames(i)
    if ex['over']:
        g = g[:g.rindex('</svg>')] + '<g class="fd-o">' + ex['over'] + '</g></svg>'
    return g, True


def top(i, g):
    """The view from above: the ship and the things on deck throw a shadow, guard rails, bitts, aerials on the wheelhouse."""
    m = re.search(r'<path d="([^"]+)" fill="[^"]+" stroke="#0B2233" stroke-width="2"></path><path d="([^"]+)" fill="[^"]+"></path><path d="[^"]+" fill="url\(#pl\w+\)" opacity=".6"></path>', g)
    if not m:
        return (g[:g.rindex('</svg>')] + f'<g class="fd-o">{OVER[i]()}</g></svg>', True) if i in OVER else (g, False)
    pts = outline(m.group(2)); a, b = min(p[0] for p in pts), max(p[0] for p in pts); L = b - a; rest = g[m.end():]
    out = f'<path d="{m.group(2)}" fill="none" stroke="{W}" stroke-opacity=".75" stroke-width="1.6" stroke-dasharray="1.6 7"></path>'
    if i[:-1] not in ('submarine', 'floatingdock', 'jackup', 'semisub', 'cranevessel', 'yacht', 'tallship'):
        for t in (.05, .15, .5, .8, .87):
            x = a + L * t; c = column(pts, x)
            if c and c[1] - c[0] > 40:
                out += ''.join(f'<rect x="{F(x - 6)}" y="{F(y - 2)}" width="12" height="4" rx="1" fill="{GREY}"></rect><circle cx="{F(x - 3.5)}" cy="{F(y)}" r="2.3" fill="{N}"></circle><circle cx="{F(x + 3.5)}" cy="{F(y)}" r="2.3" fill="{N}"></circle>' for y in (c[0] + 7, c[1] - 7))

    out += TOP.get(i, str)()

    def shade(q):
        w, h = float(q.group(3)), float(q.group(4)); k = 6 if q.group(6) == '1.6' else 3.5
        return q.group(0) if w < 14 or h < 9 else f'<rect class="fd-s" x="{F(float(q.group(1)) + k)}" y="{F(float(q.group(2)) + k)}" width="{F(w)}" height="{F(h)}" rx="3" fill="#04121C" fill-opacity=".26"></rect>' + q.group(0)
    house = re.search(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="3" fill="[^"]+" stroke="#0B2233" stroke-width="1.6"></rect>', rest)
    rest = re.sub(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="[\d.]+" fill="(#[^"]+)" stroke="#0B2233" stroke-width="(1\.[456])"></rect>', shade, rest)
    roof = ''
    if house:
        x, y, w, h = map(float, house.groups()); c = y + h / 2
        if w > 40 and h > 50:
            dome = lambda u, v, q: f'<circle cx="{F(u + 1.8)}" cy="{F(v + 2)}" r="{q}" fill="#04121C" fill-opacity=".25"></circle><circle cx="{F(u)}" cy="{F(v)}" r="{q}" fill="{W}" stroke="{N}" stroke-width="1"></circle><circle cx="{F(u - q * .3)}" cy="{F(v - q * .3)}" r="{F(q * .3)}" fill="#FFF"></circle>'
            u = x + w - 15
            gear = ''.join(f'<rect x="{F(x + 9)}" y="{F(v)}" width="13" height="9" rx="1.500" fill="{STEEL}" stroke="{N}" stroke-width=".9"></rect><path d="M{F(x + 12)} {F(v + 3)} h7 M{F(x + 12)} {F(v + 6)} h7" stroke="{N}" stroke-width=".9"></path>' for v in (y + 9, y + h - 18)) if i not in ('yachtT', 'cruiseT', 'floatingdockT') else ''
            gear += f'<path d="M{F(x + 3)} {F(y + h * .3)} H{F(x + w - 26)} M{F(x + 3)} {F(y + h * .7)} H{F(x + w - 26)} M{F(x + w * .62)} {F(y + 3)} V{F(y + h - 3)}" stroke="{N}" stroke-opacity=".16" stroke-width="1"></path>'
            roof = f'<g class="fd-r">' + gear + f'<path d="M{F(u)} {F(c - 11)} v22" stroke="{GREY}" stroke-width="3" stroke-linecap="round"></path><circle cx="{F(u)}" cy="{F(c)}" r="2.6" fill="{N}"></circle>' + dome(u, c - h * .27, 4.2) + dome(u, c + h * .27, 3) + '</g>'
    g = g[:m.start()] + f'<g class="fd-w"><path d="{m.group(1)}" transform="translate(8 10)" fill="#04121C" fill-opacity=".26"></path></g>' + m.group(0) + f'<g class="fd-m">{out}</g>' + rest
    more = OVER.get(i, str)()
    return g[:g.rindex('</svg>')] + (f'<g class="fd-o">{more}</g>' if more else '') + roof + '</svg>', True


def ends(i, g):
    """The views from ahead and from astern: only the extras made by hand."""
    if i not in ENDS:
        return g, None
    k = g.find('<g pointer-events="none" transform="translate(221 1)')   # below the label with the name of the view
    k = k if k > 0 else g.rindex('</svg>')
    more = ENDS[i]()
    if 'data-body' in g:                                          # the bow has its true sections: no fan of lines over them
        more = re.sub(r'<path d="(?:M[\d.]+ [\d.]+ Q[\d.]+ [\d.]+ (?:495|505) [\d.]+ ?){2,}"[^>]*></path>', '', more)
    return g[:k] + f'<g class="fd-o">{more}</g>' + g[k:], True


def strip(g):
    g = re.sub(r'<rect class="fd-s"[^>]*></rect>', '', g)
    g = re.sub(r'<defs class="fd-d">.*?</defs>', '', g, flags=re.S)
    while True:
        m = re.search(r'<g class="fd-\w">', g)
        if not m:
            return g
        e, depth = m.end(), 1
        for q in re.finditer(r'<g[ >]|</g>', g[e:]):
            depth += 1 if q.group()[1] == 'g' else -1
            if depth == 0:
                g = g[:m.start()] + g[e + q.end():]; break


if __name__ == '__main__':
    s = polish.plain(P.read_text(encoding='utf-8')); done, left, n0 = [], [], len(s)

    def one(m):
        f = m.group(2)[-1]; g, ok = (top if f == 'T' else fine)(m.group(2), polish.shape(m.group(2), strip(m.group(3)))) if f not in 'FR' else ends(m.group(2), polish.shape(m.group(2), strip(m.group(3))))
        (done if ok else left if ok is False else []).append(m.group(2))
        return m.group(1) + g
    s = re.sub(r'(<sc-if value="\{\{is\.(\w+)\}\}"[^>]*>\s*)(<svg.*?</svg>)', one, s, flags=re.S)
    s = polish.finish(s); P.write_text(s, encoding='utf-8')
    print(f'fine detail on {len(done)} side and top views, not on: {" ".join(left)}; {(len(s) - n0) / 1000:+.0f} kB')
