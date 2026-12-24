"""Fine detail on the side views of all ships: rounder hulls, draught marks, load line, fairleads, bilge keel, anodes,
single windows instead of dark bars, and hand-made extras for the plainest drawings.

    python3 finedetail.py        (rerun-safe: everything it adds carries the mark fd- and is taken out first)

Run it after changes to a side view and before home.py, which copies the container ship and the yacht to the front page.
"""
import pathlib
import re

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


def vlcc():
    # inside: web frames, a ladder, the suction pipe and heating coils in every tank, the floors of the double bottom, levels in the engine room
    t = ''
    for i in range(5):
        x = 236 + i * 122
        t += '<path d="' + ' '.join(f'M{x + k} 167 V267' for k in (24, 47, 71, 94)) + f'" stroke="{W}" stroke-opacity=".13" stroke-width="3"></path><path d="M{x + 1} 186 h116" stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.6"></path>'
        t += f'<path d="M{x + 7} 167 V266 M{x + 12} 167 V266 ' + ' '.join(f'M{x + 7} {y} h5' for y in range(172, 266, 6)) + f'" stroke="{STEEL}" stroke-width="1"></path>'
        t += f'<path d="M{x + 107} 160 V262 M{x + 101} 262 h12 M{x + 98} 266 h18" stroke="{STEEL}" stroke-width="2.6"></path><path d="M{x + 18} 264 ' + ' '.join('q4 -5 8 0' for _ in range(9)) + f'" stroke="{RED}" stroke-width="1.5" fill="none"></path>'
    t += '<path d="' + ' '.join(f'M{x} 269 V285' for x in range(256, 846, 20) if abs(x - 740) > 14) + f'" stroke="{INK}" stroke-opacity=".45" stroke-width="1.6"></path>'
    t += f'<path d="M76 196 H172 M98 218 H122 M156 218 H172" stroke="{GREY}" stroke-width="2.4"></path>' + rail(76, 172, 195, 8, GREY) + f'<rect x="82" y="184" width="22" height="11" rx="1.5" fill="#5E7F6A" stroke="{N}" stroke-width=".9"></rect><rect x="134" y="184" width="22" height="11" rx="1.5" fill="#5E7F6A" stroke="{N}" stroke-width=".9"></rect>'
    # on deck: tank hatches, pressure valves, winches, the gauge on the manifold, doors, radars, a satellite dome
    o = ''.join(f'<path d="M{x} 160 v-6 h13 v6 Z" fill="{GREY}" stroke="{N}" stroke-width="1"></path><path d="M{x - 2} 154 h17" stroke="{N}" stroke-width="2"></path><path d="M{x + 26} 160 V146" stroke="{PALE}" stroke-width="2.4"></path><circle cx="{x + 26}" cy="145" r="2.8" fill="{RED}" stroke="{N}" stroke-width=".8"></circle>' for x in (262, 384, 640, 780))
    o += winch(448, 160) + winch(706, 160) + winch(905, 149) + bitts(940, 147) + bitts(66, 160) + rail(856, 890, 150) + floors(64, 164, (102, 120, 139)) + door(70, 159) + door(150, 159) + buoy(118, 150) + buoy(142, 150)
    o += f'<path d="M84 64 V52 M76 54 h16" stroke="{N}" stroke-width="1.8"></path><circle cx="136" cy="59" r="4.5" fill="{W}" stroke="{N}" stroke-width="1"></circle><path d="M176 160 v-15 h18 v15 Z" fill="{PALE}" stroke="{N}" stroke-width="1.2"></path>' + door(182, 159, 6, 11)
    o += ''.join(f'<circle cx="{x}" cy="146" r="4.2" fill="none" stroke="{GOLD}" stroke-width="1.6"></circle>' for x in (500, 532))
    return {'over': t + o}                                   # this hull is drawn with its own cut, over anything put inside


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
    return {'in': er + mud + pool + riser, 'under': pods, 'over': bitts(940, 135) + rail(330, 440, 150, 9, GREY)}


def pipelay():
    er = cut(700, 196, 172, 76, D.genset(706, 216, 78, 50) + D.genset(788, 216, 78, 50))
    coil = lambda x: f'<path d="M{x - 66} 262 h132 v8 h-132 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path>' + ''.join(f'<rect x="{x - 58}" y="{y}" width="116" height="7" rx="3.500" fill="{GOLD}" stroke="#7A5F2A" stroke-width="1"></rect>' for y in (212, 220, 228, 236, 244, 252)) + f'<path d="M{x - 8} 260 V200 h16 V260 Z" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></path>'
    hold = cut(250, 190, 330, 88, coil(332) + coil(498))
    return {'in': er + hold, 'under': ''.join(pod(x, 288) for x in (160, 240, 640, 720, 800)), 'over': winch(925, 134) + bitts(944, 133)}


def fpso():
    t = ''.join(tank(150 + 88 * i, 164, 82, 84, l, c) for i, (l, c) in enumerate(((.75, '#4A3526'), (.9, '#4A3526'), (.5, '#4A3526'), (.8, '#4A3526'), (.62, '#4A3526'))))
    return {'in': cut(144, 158, 450, 100, t + f'<rect x="146" y="250" width="446" height="7" fill="#7FB0C5"></rect>'), 'over': bitts(616, 140) + bitts(660, 140)}


def tug():
    tyre = lambda x, y: f'<path d="M{x} {y - 6} v-9" stroke="{GREY}" stroke-width="1.4"></path><circle cx="{x}" cy="{y}" r="5" fill="none" stroke="#1E262B" stroke-width="3.6"></circle>'
    stem = f'<path d="M203 280 h36 l-6 26 h-24 Z" fill="{GREY}" stroke="{N}" stroke-width="1.2"></path>'
    house = ''.join(f'<path d="M{x} 81 v12" stroke="{PALE}" stroke-width="2.4"></path>' for x in range(591, 688, 19)) + door(526, 206) + buoy(545, 196) + buoy(708, 196) + rail(700, 718, 138, 9, GREY) + rail(521, 559, 138, 9, GREY) + ''.join(f'<circle cx="{x}" cy="117" r="4" fill="{INK}" stroke="{STEEL}" stroke-width="1.4"></circle>' for x in range(580, 690, 20))
    return {'under': stem, 'over': house + ''.join(tyre(x, 214) for x in range(150, 296, 36)) + ''.join(tyre(x, 214) for x in range(580, 760, 36)) + bitts(132, 194) + bitts(330, 194) + f'<path d="M490 110 h28 M490 126 h28" stroke="{W}" stroke-opacity=".3" stroke-width="1.4"></path>'}


# dark bars that stand for a row of windows get frames, so single windows show: x, y, width, height
BARS = {'capricorn': ((130, 58, 98, 6), (130, 78, 98, 6), (130, 98, 98, 6)), 'ahts': ((605, 48, 265, 10), (580, 80, 290, 7), (580, 104, 290, 7)), 'bulk': ((72, 60, 92, 9),), 'vlcc': ((70, 72, 88, 9),), 'lng': ((72, 58, 92, 9),),
        'ferry': ((784, 44, 96, 12), (260, 70, 600, 8), (120, 95, 768, 8), (120, 120, 774, 8), (120, 145, 180, 8), (640, 145, 256, 8)), 'reefer': ((72, 48, 92, 9),), 'roro': ((796, 42, 98, 9),), 'heavylift': ((826, 68, 98, 9),), 'cruise': ((808, 58, 94, 10),),
        'cattle': ((796, 44, 84, 9),), 'icebreaker': ((546, 50, 188, 12),), 'dredger': ((766, 54, 98, 9),), 'cableship': ((726, 58, 128, 9),), 'carrier': ((648, 48, 80, 10),), 'lpg': ((122, 70, 98, 9), (124, 48, 48, 7)), 'research': ((634, 104, 204, 9),), 'wtiv': ((878, 84, 64, 9),)}


def frames(i):
    out = []
    for x, y, w, h in BARS.get(i, ()):
        bridge = h > 8.5; n = max(2, round(w / (13 if bridge else 9))); k = w / n
        out.append(f'<path d="' + ' '.join(f'M{F(x + k * j)} {y - .5} v{h + 1}' for j in range(1, n)) + f'" stroke="{STEEL if i == "carrier" else PALE}" stroke-width="{2 if bridge else 3.8}"></path>')
    return ''.join(out)


EXTRA = {'vlcc': vlcc, 'tug': tug, 'container': container, 'tanker': tanker, 'drillship': drillship, 'pipelay': pipelay, 'fpso': fpso}
TOP = {'vlccT': vlccT, 'tankerT': tankerT}


def fine(i, g):
    m = re.search(r'<clipPath id="hc\w*"><path d="([^"]+)"', g)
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
        return g, False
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
            roof = f'<g class="fd-r"><path d="M{F(u)} {F(c - 11)} v22" stroke="{GREY}" stroke-width="3" stroke-linecap="round"></path><circle cx="{F(u)}" cy="{F(c)}" r="2.6" fill="{N}"></circle>' + dome(u, c - h * .27, 4.2) + dome(u, c + h * .27, 3) + '</g>'
    g = g[:m.start()] + f'<g class="fd-w"><path d="{m.group(1)}" transform="translate(8 10)" fill="#04121C" fill-opacity=".26"></path></g>' + m.group(0) + f'<g class="fd-m">{out}</g>' + rest
    return g[:g.rindex('</svg>')] + roof + '</svg>', True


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
    s = P.read_text(encoding='utf-8'); done, left, n0 = [], [], len(s)

    def one(m):
        f = m.group(2)[-1]; g, ok = (top if f == 'T' else fine)(m.group(2), strip(m.group(3))) if f not in 'FR' else (m.group(3), None)
        (done if ok else left if ok is False else []).append(m.group(2))
        return m.group(1) + g
    s = re.sub(r'(<sc-if value="\{\{is\.(\w+)\}\}"[^>]*>\s*)(<svg.*?</svg>)', one, s, flags=re.S)
    P.write_text(s, encoding='utf-8')
    print(f'fine detail on {len(done)} side and top views, not on: {" ".join(left)}; {(len(s) - n0) / 1000:+.0f} kB')
