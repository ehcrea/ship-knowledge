"""Top views for every vessel -> out/top.json.

Each function draws one ship. x positions come from the side view (v.X(n) = side x, width of part n),
so the top view lines up with the side view. Run sidespots.js first (out/side.json).
"""
import os, sys, json
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from topkit import *  # noqa

SIDE = json.load(open(os.path.join(_HERE, 'out', 'side.json')))
SHIPS = {}


def ship(fn):
    SHIPS[fn.__name__] = fn
    return fn


C = CY


# ---------------------------------------------------------------- shared layouts
def aft_house(v, n_house, hb, hw=None, funnel=None, boat=None, freefall=None, wings=True, tiers=3):
    x, w = v.X(n_house)
    hw = hw or hb - 12
    v.house(x, w, hw, n_house, tiers=tiers, wings=hb - 3 if wings else None)
    if funnel:
        fx, fw = v.X(funnel)
        if freefall:
            fx = max(fx, 96)  # leave room aft for the free-fall lifeboat
        v.funnel(fx, min(fw, 40), 13, funnel, dot=[fx + min(fw, 40) / 2, C])
    if freefall:
        v.rect(52, C - 9, 34, 18, ORANGE, freefall, rx=8, dot=[69, C])
    return x, w


def stern_gear(v, prop, rudder, x_prop=None, twin=0, r=14):
    if rudder:
        rx, rw = v.X(rudder)
        v.rudder(rx, min(rw, 30), n=rudder, twin=twin, dot=[rx + 8, C - (twin or 0) - 22 if twin else C - 24])
    if prop:
        px, pw = v.X(prop)
        v.prop(x_prop or px + pw / 2, r=r, n=prop, twin=twin, dot=[x_prop or px + pw / 2, C + (twin or 0) + r + 10])


def fore_gear(v, n, hw=22, x=None, w=None):
    fx, fw = v.X(n)
    x = x or fx
    w = w or fw
    v.add(f'<path d="M{x+6} {C-hw} L{x+w*.55} {C} L{x+6} {C+hw}" fill="none" stroke="{N}" stroke-width="3"></path>')
    v.winch(x + w * .55, 18, 12, None)
    v.circ(x + w * .3, C - hw + 6, 4, GREY)
    v.circ(x + w * .3, C + hw - 6, 4, GREY)
    v.spot(n, x, C - hw, w, 2 * hw)


# ---------------------------------------------------------------- Chapter 1
@ship
def capricorn(v):
    hb = 63
    v.hull(40, 976, hb)
    v.spot(21, 40, C - hb, 240, 9, dot=[160, C - hb + 4])
    v.chidden(126, 80, 26, 3)
    v.hidden(210, C + 8, 54, 34, 14)
    aft_house(v, 12, hb, hw=50, funnel=None, tiers=3)
    v.rect(104, C - 18, 40, 36, ROOF, 11, dot=[124, C + 32])
    v.funnel(150, 36, 12, 8, dot=[168, C])
    v.mast(214, 30, 9, dot=[214, C - 38])
    v.radar(208, C + 34, 28, 10)
    v.rect(206, C - 46, 34, 22, HOUSE, 4, dot=[223, C - 35])
    v.crane(282, C - 46, 200, 36, 7, r=7, w=5)
    v.rect(230, C + 30, 34, 16, ORANGE, 5, rx=7)
    v.rect(50, C - 10, 46, 20, ORANGE, 6, rx=8)
    v.boxes(298, 154, 52, 3, 5, 26)
    v.hatches(456, 194, 52, 1, 19)
    v.rect(652, C - 56, 194, 112, 'none', None, sw=4)
    v.hatches(658, 182, 50, 1, 28, dot=[749, C - 53])
    v.hline(447, hb - 4, 23, dot=[447, C + 50])
    v.hline(642, hb - 4, 16, dot=[642, C + 50])
    v.hline(840, hb - 8, 36, dot=[840, C + 44])
    v.add(f'<path d="M868 {C-38} L900 {C} L868 {C+38}" fill="none" stroke="{N}" stroke-width="4"></path>')
    v.spot(34, 862, C - 40, 42, 80, dot=[876, C - 26])
    v.winch(904, 22, 14, 35, dot=[915, C])
    v.mast(934, 16, 33, dot=[938, C + 34])
    v.tunnel(928, 22, 38, dot=[910, C + 46])
    v.bulb(990, n=39, l=44, hw=12, dot=[972, C - 30])
    stern_gear(v, 2, 1)


@ship
def container(v):
    hb = 58
    v.hull(40, 976, hb)
    v.house(160, 70, 46, None, tiers=3, wings=55)
    v.rect(176, C - 12, 30, 24, RED, None, rx=8)
    # container bays fore and aft of the house
    v.boxes(240, 620, 52, 15, 10, 18, dot=[560, C - 30])
    v.rect(440, C - 52, 40, 104, 'none', 16, sw=3, extra=' stroke-dasharray="4 3"', dot=[460, C + 30])
    v.rect(720, C - 52, 40, 104, 'none', 17, sw=3, extra=' stroke-dasharray="4 3"', dot=[740, C + 30])
    v.rect(320, C - 52, 20, 104, 'none', 5, sw=3, extra=f' stroke="{YELLOW}"', dot=[330, C - 30])
    v.rect(520, C + 10, 40, 10.4, 'none', 4, sw=3, extra=f' stroke="{YELLOW}"', dot=[540, C + 15])
    v.hline(472, hb - 4, 8, dot=[472, C - 50])
    v.hidden(800, C - 40, 60, 80, 19, dot=[830, C + 44])
    v.add(f'<path d="M866 {C-44} L902 {C} L866 {C+44}" fill="none" stroke="{N}" stroke-width="4"></path>')
    v.spot(21, 860, C - 44, 44, 88, dot=[880, C - 30])
    v.spot(3, 950, C - 8, 26, 16, dot=[962, C])
    v.bulb(992, n=22, l=44, hw=12, dot=[984, C + 30])
    v.rect(88, C + hb - 6, 56, 10, LGREY, 6, rx=2, dot=[116, C + hb + 2])
    v.rect(184, C - hb - 2, 26, 7, GREY, 7, rx=1, dot=[197, C - hb - 4])
    stern_gear(v, 2, 1)


@ship
def ferry(v):
    hb = 64
    v.hull(30, 976, hb)
    v.house(140, 760, 58, None, tiers=1, front=False)
    v.house(260, 520, 50, 21, tiers=2, dot=[420, C - 30], front=False)
    v.house(260, 480, 40, 29, tiers=2, dot=[520, C], front=False)
    v.house(778, 108, 56, 42, tiers=2, wings=63)
    v.funnel(196, 52, 18, 17)
    v.mast(760, 24, 40, dot=[760, C + 34])
    v.boats(316, 228, 58, 15, count=4, dot=[430, C - 52])
    v.rect(556, C + 46, 38, 12, ORANGE, 22, rx=6, dot=[575, C + 52])
    v.rect(600, C + 46, 32, 12, '#E8E2D4', 36, rx=2, dot=[616, C + 72])
    v.rect(30, C - 40, 22, 80, GREY, 8, dot=[40, C])
    v.spot(12, 140, C - 58, 100, 10, dot=[180, C - 56])
    v.chidden(146, 98, 30, 5, dot=[195, C + 36])
    v.chidden(296, 118, 30, 7, dot=[355, C + 36])
    v.hidden(462, C + hb - 6, 72, 22, 26, dot=[498, C + hb + 6])
    v.hidden(462, C - hb - 16, 72, 22, None)
    v.rect(896, C - 30, 66, 60, DECK2, 44, dot=[930, C - 16])
    v.circ(935, C + 16, 6, GREY, 45, dot=[930, C + 40])
    v.tunnel(925, 20, 47, dot=[950, C + 54])
    v.bulb(992, n=46, l=40, hw=12, dot=[984, C - 34])
    v.rect(140, C + 52, 400, 6, LGREY, 24, rx=1, dot=[290, C + 56])
    stern_gear(v, 2, 1, twin=22)


@ship
def tanker(v):
    hb = 84
    v.hull(40, 976, hb)
    v.house(60, 150, 70, None, tiers=3, wings=hb - 3)
    v.funnel(90, 36, 14, None)
    v.rect(186, C - 16, 34, 32, HOUSE, 5)
    v.rect(228, C - hb + 6, 42, 14, ORANGE, 3, rx=7, dot=[249, C - hb + 13])
    v.rect(228, C + hb - 20, 42, 14, ORANGE, None, rx=7)
    v.chidden(500, 240, 70, 13, dot=[620, C + 56])
    v.hline(383, hb - 4, 16, dot=[383, C + 60])
    v.chidden(238, 24, hb - 6, 7, dot=[250, C + 60])
    for x in range(316, 860, 66):
        v.circ(x, C - 30, 5, YELLOW)
        v.circ(x, C + 30, 5, YELLOW)
    v.spot(8, 306, C - 40, 22, 20, dot=[316, C - 30])
    v.pipes(270, 590, [C - 8, C + 8], None)
    v.rect(536, C - 58, 48, 116, 'none', 11, sw=3, extra=f' stroke="{RED}"', dot=[560, C - 44])
    v.crane(620, C + 52, 300, 50, 10, r=8, w=5)
    v.rect(270, C - 3, 600, 6, '#C9D3DA', None, rx=1)
    v.spot(18, 690, C - 6, 170, 12, dot=[775, C])
    v.hidden(412, C + 30, 26, 24, 17, dot=[425, C + 42])
    v.rect(884, C - 36, 72, 72, DECK2, 23, dot=[920, C])
    v.tunnel(928, 22, 24, dot=[900, C + 44])
    v.bulb(992, n=25, l=42, hw=13, dot=[984, C - 32])
    stern_gear(v, None, 1, r=16)
    v.prop(70, r=18)


@ship
def ahts(v):
    hb = 104
    v.hull(30, 930, hb, stern='square', bow='ship')
    v.rect(30, C - 42, 34, 84, LGREY, 1, rx=6, dot=[46, C])
    for y in (C - 22, C + 22):
        v.rect(84, y - 8, 40, 16, YELLOW, None, rx=2)
    v.spot(2, 84, C - 30, 40, 60, dot=[104, C - 44])
    v.add(f'<path d="M64 {C} H446" stroke="#C9A34E" stroke-width="3" stroke-dasharray="10 5"></path>')
    v.winch(446, 50, 44, 16, drums=3, dot=[471, C - 30])
    v.winch(496, 68, 52, 17, drums=3, dot=[530, C + 30])
    v.house(566, 310, 86, None, tiers=2, front=False)
    v.house(600, 280, 74, 18, tiers=3, wings=hb - 4, dot=[740, C + 40])
    v.radar(720, C - 30, 34, 20)
    v.circ(770, C + 6, 8, '#FFFFFF', 21, dot=[770, C + 6])
    v.circ(646, C - 50, 8, RED, 19, dot=[646, C - 50])
    v.crane(596, C - hb + 18, 180, 34, 15, r=7, w=5)
    v.rect(574, C - hb + 6, 40, 16, ORANGE, None, rx=7)
    v.boats(830, 36, hb - 6, 14, count=1, fill='#F3F0E8', dot=[848, C - hb + 18])
    v.chidden(296, 138, 46, 8, dot=[365, C - 36])
    v.chidden(432, 112, 46, 9, dot=[488, C + 66])
    v.hline(287, hb - 6, 7, dot=[287, C + 66])
    v.hline(560, hb - 6, 22, dot=[560, C - 70])
    v.chidden(166, 78, 34, 12, dot=[205, C + 50])
    v.chidden(136, 32, 22, 11, dot=[152, C - 60])
    v.chidden(66, 38, 26, 3, dot=[85, C + 60])
    v.tunnel(118, hb - 10, 6, dot=[118, C - 84])
    v.prop(92, r=16, n=4, twin=40, dot=[92, C + 78])
    v.hidden(876, C - 6, 30, 30, 23, dot=[890, C + 34])
    v.tunnel(920, 34, 25, dot=[918, C - 48])
    v.hidden(870, C + 30, 34, 26, 24, shape='ellipse', dot=[880, C + 64])
    v.rect(830, C + hb - 20, 36, 12, '#F3F0E8', None, rx=6)


@ship
def fishing(v):
    hb = 108
    v.hull(90, 900, hb, stern='round', bow='round')
    v.rect(180, C - 90, 180, 180, WOOD, 18, dot=[240, C - 60])
    v.spot(23, 120, C - hb, 220, 10, dot=[150, C - hb + 4])
    v.add(''.join(f'<path d="M180 {C-90+i*15} H360" stroke="#7A5C30" stroke-width="1"></path>' for i in range(1, 12)))
    v.circ(150, C, 30, GREY, 10, dot=[150, C])
    v.add(f'<rect x="126" y="{C-30}" width="48" height="60" rx="4" fill="{LGREY}" stroke="{N}" stroke-width="1.4"></rect>')
    v.mast(111, 60, 9, dot=[111, C - 44])
    v.rect(414, C - 20, 42, 40, HATCH, 19, dot=[435, C])
    v.winch(396, 58, 30, 27, drums=2, dot=[420, C + 50])
    v.crane(370, C - 60, 200, 60, 33, r=8, w=5)
    v.add(f'<path d="M370 {C-60} L254 {C-10}" stroke="#C9A34E" stroke-width="2"></path>')
    v.spot(32, 254, C - 40, 44, 50, dot=[266, C - 28])
    v.mast(471, 70, 34, dot=[471, C + 70])
    v.radar(471, C - 30, 40, 35, dot=[480, C - 76])
    v.funnel(528, 34, 14, 11, dot=[545, C])
    v.house(556, 158, 70, 12, tiers=1, front=False, dot=[600, C + 50])
    v.house(570, 140, 52, 13, tiers=2, wings=80, dot=[660, C])
    v.add(f'<path d="M718 93 C826 98 884 140 884 186 C884 232 826 274 718 279 Z" fill="{DECK2}" stroke="{N}" stroke-width="1.5"></path>')   # the forecastle deck follows the hull
    v.spot(30, 718, C - 90, 166, 180, dot=[800, C + 40])
    v.chidden(166, 172, 70, 4, dot=[300, C + 60])
    v.chidden(206, 88, 34, 6, dot=[250, C + 20])
    v.hline(346, hb - 10, 5, dot=[346, C + 80])
    v.chidden(356, 148, 60, 21, dot=[470, C + 30])
    v.chidden(506, 88, 60, 7, dot=[520, C - 78])
    v.tunnel(840, 60, 25, dot=[840, C - 64])
    v.prop(105, r=26, n=2, dot=[105, C + 60])
    v.rudder(60, 34, n=1, dot=[60, C - 40])


# ---------------------------------------------------------------- offshore (Chapter 1)
@ship
def jackup(v):
    # a barge with a blunt bow: two legs aft with the cantilever between them, the third leg ahead of them on the centre line
    hb = 118
    d = f'M280 {C-hb} H660 Q756 {C-hb} 770 {C-64} V{C+64} Q756 {C+hb} 660 {C+hb} H280 Q250 {C+hb} 250 {C+hb-30} V{C-hb+30} Q250 {C-hb} 280 {C-hb} Z'
    v.hulls.append(d)
    v.add(f'<path d="{d}" fill="{DECK}" stroke="{HULL}" stroke-width="6"></path><path d="{d}" fill="none" stroke="{N}" stroke-width="1.5"></path>')
    v.spot(11, 430, C + 30, 100, 80, dot=[480, C + 76])
    v.rect(148, C - 60, 262, 120, '#E2B13C', 12, dot=[330, C + 44])
    v.rect(154, C - 57, 114, 114, LGREY, 5, dot=[190, C - 40])
    v.lattice(176, C - 34, 68, 68, 1, dot=[210, C])
    v.rect(194, C - 16, 32, 32, '#F3F0E8', 3, dot=[210, C + 28])
    v.spot(4, 180, C - 34, 62, 10, dot=[230, C - 22])
    v.spot(2, 192, C - 11, 36, 22, dot=[244, C + 48])
    for (x, y) in [(296, C - hb + 6), (296, C + hb - 48), (556, C - 21)]:
        v.lattice(x, y, 42, 42, None, fill='#C9D3DA')
        v.rect(x - 6, y - 6, 54, 54, 'none', None, sw=2)
    v.spot(7, 296, C + hb - 48, 42, 42, dot=[317, C + hb - 27])
    v.spot(6, 550, C - 27, 54, 54, dot=[577, C])
    v.crane(470, C - 80, 140, 60, 8, r=10, w=6, lattice=True)
    v.house(620, 126, 70, 9, tiers=3, dot=[660, C + 40])
    v.heli(800, C, 46, 10, square=False, dot=[800, C + 28])


@ship
def drillship(v):
    hb = 76
    v.hull(40, 976, hb)
    v.lattice(462, C - 45, 90, 90, 1, dot=[507, C])
    v.rect(436, C - 66, 138, 132, 'none', 2, sw=3, extra=f' stroke="{RED}"', dot=[505, C - 58])
    v.chidden(476, 62, 26, None)
    v.rect(594, C - 56, 202, 112, '#C9D3DA', 3, dot=[700, C])
    v.add(''.join(f'<path d="M600 {y} H790" stroke="{RED}" stroke-width="5"></path>' for y in range(C - 46, C + 50, 12)))
    v.crane(260, C - 52, 20, 90, 4, r=12, w=7, lattice=True)
    v.crane(260, C + 52, -20, 90, None, r=12, w=7, lattice=True)
    v.house(818, 144, 66, 5, tiers=3, dot=[870, C + 40])
    v.heli(900, C - 20, 44, None)
    v.house(96, 80, 44, None, tiers=1, front=False)   # the engine casing with its funnel
    v.funnel(118, 34, 16, None)


@ship
def semisub(v):
    # deck box on four columns, two pontoons below (dashed)
    for y in (C - 106, C + 66):
        v.hidden(170, y, 660, 40, 12 if y > C else None, rx=18, dot=[500, C + 86])
    v.hidden(112, C - 120, 52, 40, 13, dot=[138, C - 100])
    v.hidden(112, C + 80, 52, 40, None)
    v.rect(180, C - 112, 640, 224, DECK, 2, rx=8, dot=[350, C - 30])
    v.add(f'<rect x="180" y="{C-112}" width="640" height="224" rx="8" fill="url(#pl{v.k})" opacity=".6"></rect>')
    v.hulls.append(f'M180 {C-112} H820 V{C+112} H180 Z')
    for x in (216, 704):
        for y in (C - 106, C + 26):
            v.rect(x, y, 80, 80, '#C9D3DA', None, rx=14)
    v.spot(3, 216, C + 26, 80, 80, dot=[256, C + 66])
    v.lattice(456, C - 44, 88, 88, 1, dot=[500, C])
    v.rect(780, C - 108, 36, 36, GREY, 8, dot=[798, C - 90])
    v.rect(780, C + 72, 36, 36, GREY, None)
    v.rect(784, C - 70, 28, 30, LGREY, 7, dot=[798, C - 55])
    v.boats(696, 82, 112, 9, count=2, dot=[737, C - 106])
    v.rect(636, C - 112, 40, 14, ORANGE, 10, rx=7, dot=[656, C - 105])
    v.crane(240, C - 92, 180, 90, 11, r=12, w=7, lattice=True)
    v.crane(752, C + 62, 0, 110, None, r=12, w=7, lattice=True)
    v.hidden(310, C - 10, 160, 20, 5, dot=[390, C + 30])
    v.spot(6, 560, C - 70, 140, 30, dot=[630, C - 55])
    v.line(f'M560 {C-100} L700 {C-40}', LGREY, 6)
    v.spot(4, 206, C - 118, 100, 14, dot=[256, C - 116])
    v.house(584, 96, 56, None, tiers=3)


@ship
def cranevessel(v):
    hb = 100
    v.hull(150, 880, hb, bow='box', stern='square')
    v.lattice(188, C - 28, 56, 56, 1, dot=[216, C])
    v.house(262, 140, 80, 8, tiers=3, dot=[300, C + 40])
    v.heli(350, C - 40, 40, None)
    v.rect(416, C - 70, 148, 140, '#C9D3DA', 9, dot=[490, C])
    v.add(''.join(f'<path d="M422 {y} H558" stroke="{GREY}" stroke-width="5"></path>' for y in range(C - 62, C + 66, 12)))
    v.crane(650, C - 70, 180, 90, 2, r=34, w=18, fill='#F3F0E8', lattice=True, dot=[650, C - 70])
    v.crane(810, C + 70, 0, 120, 3, r=40, w=22, fill='#F3F0E8', lattice=True, dot=[810, C + 70])
    v.rect(780, C + 46, 60, 48, 'none', 4, sw=3, dot=[810, C + 98])
    v.spot(5, 900, C + 50, 40, 44, dot=[920, C + 60])
    # storage barge alongside (starboard) and tug ahead
    v.hulls.append(f'M552 {C+hb+4} H748 V{C+hb+60} H552 Z')
    v.rect(552, C + hb + 4, 196, 52, DECK2, 6, rx=4, dot=[650, C + hb + 30])
    v.hull(880, 996, 26, bow='round', stern='round', cy=C - 70, n=7, wake=False)
    v.house(940, 30, 16, None, cy=C - 70, tiers=2)


@ship
def fpso(v):
    hb = 62
    v.hull(300, 940, hb, bow='blunt', stern='transom', wake=False)
    v.line(f'M876 {C} L992 {C-110} M876 {C} L992 {C+110} M876 {C} L1000 {C-34} M876 {C} L1000 {C+34}', '#E8E2D4', 2, '6 5')
    v.circ(876, C, 28, GREY, 1, dot=[876, C])
    v.circ(876, C, 18, LGREY)
    v.add(f'<path d="M794 {C-hb} L852 {C-hb-60}" stroke="{N}" stroke-width="5"></path><path d="M794 {C-hb} L852 {C-hb-60}" stroke="{LGREY}" stroke-width="3"></path><circle cx="854" cy="{C-hb-62}" r="7" fill="{ORANGE}"></circle>')
    v.spot(2, 790, C - hb - 70, 72, 76, dot=[806, C - hb - 40])
    for i, x in enumerate(range(446, 730, 58)):
        v.rect(x, C - 52, 52, 104, ['#C9D3DA', '#E8E2D4'][i % 2], None, rx=2)
        v.add(f'<circle cx="{x+16}" cy="{C-20}" r="9" fill="{LGREY}" stroke="{N}"></circle><path d="M{x+6} {C+18} H{x+46}" stroke="{YELLOW}" stroke-width="4"></path>')
    v.spot(3, 442, C - 54, 296, 108, dot=[590, C])
    v.house(314, 106, 52, 4, tiers=3, dot=[404, C + 30])
    v.heli(346, C, 30, None)
    v.line(f'M300 {C} C260 {C} 240 {C-30} 208 {C-20}', '#2F2F2F', 5)
    v.spot(5, 206, C - 40, 94, 50, dot=[250, C - 30])
    v.hull(4, 210, 36, cy=C - 20, n=6, wake=False, stern='transom')
    v.house(16, 40, 26, None, cy=C - 20, tiers=2)


@ship
def pipelay(v):
    hb = 76
    v.hull(40, 976, hb, stern='square')
    v.lattice(90, C - 34, 70, 68, 1, dot=[125, C])
    for x, y in ((206, C - 66), (316, C + 6)):   # the reels stand upright: from above you see the pipe between two flanges
        v.rect(x + 6, y, 76, 60, '#C9A34E', None)
        v.add('<path d="' + ' '.join(f'M{x + 7} {y + d} h74' for d in range(8, 58, 6)) + '" stroke="#7A5E22" stroke-width="1.6"></path>')
        v.add(''.join(f'<rect x="{x}" y="{y + d}" width="88" height="6" rx="2" fill="{GREY}" stroke="{N}" stroke-width="1"></rect>' for d in (-3, 57)))
    v.spot(2, 206, C - 69, 198, 138, dot=[250, C - 36])
    v.rect(464, C - 56, 232, 112, '#C9D3DA', 3, dot=[580, C])
    v.add(''.join(f'<path d="M470 {y} H690" stroke="{GREY}" stroke-width="5"></path>' for y in range(C - 48, C + 52, 11)))
    v.crane(760, C - 50, 180, 100, 4, r=14, w=8, lattice=True)
    v.house(778, 140, 66, 5, tiers=3, dot=[820, C - 30])
    v.heli(930, C, 34, None)


# ---------------------------------------------------------------- cargo ships (cargo.py layout)
def cargo_hull(v, hb, n_house, funnel=None, freefall=None, fore=None, bulb=None, prop=None, rudder=None, hw=None, stern='transom'):
    v.hull(48, 985, hb, stern=stern)
    aft_house(v, n_house, hb, hw=hw, funnel=funnel, freefall=freefall)
    if fore:
        fore_gear(v, fore, hw=hb - 34)
    if bulb:
        v.bulb(998, n=bulb, l=44, hw=13, dot=[978, C + hb - 6])
    stern_gear(v, prop, rudder)


@ship
def bulk(v):
    hb = 66
    cargo_hull(v, hb, 6, funnel=7, freefall=13, fore=11, bulb=12, prop=9, rudder=10)
    x, w = v.X(1)
    v.hatches(240, 600, 40, 7, 1, dot=[296, C])
    v.spot(15, 240 + 2 * 92, C - 44, 78, 6, dot=[240 + 2 * 92 + 39, C - 44])
    v.chidden(240 + 3 * 92 - 2, 80, 60, 2, dot=[240 + 3 * 92 + 38, C + 52])
    v.hline(240 + 5 * 92 - 5, hb - 6, 5, dot=[240 + 5 * 92 - 5, C + 54])
    v.hidden(560, C - hb + 6, 80, 16, 3, dot=[600, C - hb + 14])
    v.hidden(560, C + hb - 22, 80, 16, None)
    v.hidden(470, C - hb + 6, 70, 16, 4, dot=[505, C - hb + 32])
    v.chidden(74, 140, 30, 8, dot=[140, C + 44])
    v.spot(14, 700, C + 44, 80, 12, dot=[740, C + 50])
    v.spot(16, 680, C - hb + 6, 20, 14, dot=[690, C - 58])
    v.spot(17, 700, C - 4, 80, 8, dot=[740, C + 24])


@ship
def vlcc(v):
    hb = 84
    cargo_hull(v, hb, 9, fore=15, bulb=14, prop=11, rudder=12)
    v.funnel(96, 36, 14, None)
    v.chidden(362, 240, 60, 1, dot=[480, C - 34])
    v.chidden(196, 36, 60, 2, dot=[214, C + 40])
    v.chidden(174, 22, 40, 3, dot=[185, C - 40])
    v.pipes(230, 610, [C - 22, C - 12, C + 12, C + 22], 4, dot=[740, C - 17])
    v.rect(500, C - 70, 30, 140, 'none', 5, sw=3, extra=f' stroke="{RED}"', dot=[515, C + 50])
    v.crane(604, C - 50, 210, 56, 6, r=8, w=5)
    v.rect(230, C - 3, 610, 6, '#C9D3DA', 7, rx=1, dot=[300, C])
    v.mast(232, 14, 8, dot=[232, C + 34])
    v.spot(13, 640, C + hb - 10, 200, 10, dot=[740, C + hb - 4])


@ship
def lng(v):
    hb = 74
    cargo_hull(v, hb, 6, funnel=7, fore=13, bulb=12, prop=9, rudder=10)
    v.pipes(200, 660, [C - 66, C + 66], None, color=LGREY, sw=4)
    for i, x in enumerate([260, 410, 560, 710]):
        v.add(f'<circle cx="{x+50}" cy="{C}" r="66" fill="{HOUSE}" stroke="{N}" stroke-width="2"></circle><circle cx="{x+50}" cy="{C}" r="66" fill="none" stroke="{RED}" stroke-width="6" stroke-opacity=".7" stroke-dasharray="1 0" transform="scale(1)" opacity=".0"></circle>')
    v.spot(2, 566, C - 66, 132, 132, dot=[616, C - 40])
    v.chidden(405, 100, 52, 1, shape='ellipse', dot=[455, C + 36])
    for x in [310, 460, 610, 760]:
        v.circ(x, C, 12, '#C9D3DA', 3 if x == 310 else None, dot=[310, C])
    v.rect(500, C - 6, 60, 12, RED, 4, dot=[530, C - 14])
    v.mast(790, 12, 5, dot=[790, C + 30])
    v.spot(11, 640, C + hb - 10, 200, 10, dot=[700, C + hb - 4])
    v.chidden(74, 140, 34, 8, dot=[150, C + 46])


@ship
def reefer(v):
    hb = 72
    cargo_hull(v, hb, 7, fore=12, bulb=11, prop=9, rudder=10)
    v.funnel(78, 36, 14, None)
    v.hatches(242, 580, 44, 4, 2, dot=[290, C])
    v.chidden(392, 120, 54, 1, dot=[452, C + 40])
    for x in (360, 512, 664):
        v.crane(x, C - 56, 0, 70, 3 if x == 360 else None, r=10, w=6)
    v.boxes(714, 100, 30, 4, 4, 4, dot=[764, C + 20])
    v.chidden(174, 40, 50, 5, dot=[194, C - 30])
    v.rect(660, C - 66, 18, 14, LGREY, 6, dot=[669, C - 40])
    v.rect(660, C + 52, 18, 14, LGREY, None)
    v.chidden(74, 96, 30, 8, dot=[122, C + 40])


@ship
def roro(v):
    hb = 76
    v.hull(44, 985, hb, stern='square')
    v.house(782, 126, 64, 8, tiers=3, wings=hb - 3, dot=[845, C + 30])
    v.funnel(140, 36, 14, None)
    v.rect(22, C - 50, 28, 100, GREY, 1, dot=[36, C])
    v.rect(104, C - 70, 640, 140, '#C9D3DA', 5, dot=[520, C - 50])
    trailers = ''.join(f'<rect x="{x}" y="{y}" width="70" height="22" rx="2" fill="{c}" stroke="{N}" stroke-width=".8"></rect>'
                       for (x, y, c) in [(390, C - 60, '#E8E2D4'), (470, C - 60, '#4A7A5C'), (550, C - 60, '#C9A34E'), (390, C - 30, '#2F6E92'), (470, C - 30, '#E8E2D4'),
                                         (550, C + 8, '#B8441A'), (630, C + 8, '#E8E2D4'), (390, C + 38, '#C9A34E'), (470, C + 38, '#2F6E92'), (630, C - 30, '#8E9CA5')])
    v.add(trailers)
    v.rect(116, C - 40, 70, 22, LGREY, 7, dot=[150, C - 30])
    v.rect(116, C + 18, 70, 22, LGREY, None)
    v.chidden(104, 280, 50, 2, dot=[250, C + 10])
    v.chidden(652, 120, 50, 3, dot=[700, C + 50])
    v.chidden(528, 80, 22, 4, dot=[568, C - 8])
    v.hidden(300, C - hb + 6, 380, 12, 6, dot=[490, C - hb + 12])
    v.tunnel(915, 26, 9, dot=[930, C - 40])
    v.bulb(998, n=12, l=44, hw=13, dot=[978, C + 50])
    stern_gear(v, 10, 11, twin=24)


@ship
def heavylift(v):
    hb = 94
    v.hull(40, 984, hb, stern='square')
    v.rect(46, C - hb + 4, 50, 46, '#C9D3DA', 4, dot=[71, C - hb + 27])
    v.rect(46, C + hb - 50, 50, 46, '#C9D3DA', None)
    v.spot(1, 724, C - 50, 72, 100, dot=[760, C])
    # jack-up rig as cargo: hull with three legs
    v.rect(200, C - 80, 490, 160, '#C9D3DA', 2, rx=10, dot=[300, C - 40])
    for (x, y) in [(220, C - 70), (220, C + 30), (610, C - 20)]:
        v.lattice(x, y, 40, 40, None, fill='#E8E2D4')
    v.house(470, 120, 50, None, tiers=2)
    v.add(''.join(f'<rect x="{x}" y="{C-84}" width="10" height="168" fill="{WOOD}" stroke="{N}" stroke-width=".8"></rect>' for x in range(210, 690, 60)))
    v.spot(3, 196, C + 76, 500, 10, dot=[330, C + 80])
    v.chidden(330, 300, 60, 5, dot=[400, C + 40])
    v.house(812, 126, 80, 6, tiers=3, wings=hb - 3, dot=[870, C])
    fore_gear(v, 7, hw=40, x=914, w=44)
    v.tunnel(911, 30, 8, dot=[900, C + 60])
    stern_gear(v, 9, 10, twin=30)


@ship
def cattle(v):
    hb = 72
    cargo_hull(v, hb, 6, fore=13, bulb=12, prop=9, rudder=10)
    v.funnel(72, 40, 14, 7)
    v.rect(120, C - 60, 580, 120, '#C9D3DA', 1, dot=[340, C - 30])
    v.add(''.join(f'<path d="M{x} {C-60} V{C+60}" stroke="{GREY}" stroke-width="2"></path>' for x in range(150, 700, 30)))
    v.add(''.join(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="5" fill="{c}" stroke="{N}" stroke-width=".8"></ellipse>'
                  for (x, y, c) in [(345, C - 40, WOOD), (375, C + 30, '#E8E2D4'), (405, C - 10, WOOD), (435, C + 40, '#7A5C30'), (465, C - 44, '#E8E2D4'), (495, C + 10, WOOD), (525, C - 30, '#7A5C30'), (555, C + 36, WOOD)]))
    v.chidden(300, 300, 40, 2, dot=[450, C + 10])
    for i, x in enumerate((730, 778)):
        v.circ(x, C - 26, 20, '#E8E2D4', 3 if i == 0 else None, dot=[730, C - 26])
        v.circ(x, C + 26, 20, '#E8E2D4', None)
    v.rect(546, C - 70, 40, 16, LGREY, 4, dot=[566, C - 62])
    v.hidden(130, C - 4, 300, 8, 5, dot=[200, C + 40])
    v.boats(796, 80, hb - 4, 11, count=1, dot=[836, C - hb + 10])
    v.chidden(64, 62, 30, 8, dot=[96, C - 40])


@ship
def cruise(v):
    hb = 58
    v.hull(38, 984, hb, stern='round')
    v.house(60, 880, 54, None, tiers=1, front=False)
    v.house(240, 640, 52, 1, tiers=2, front=False, dot=[300, C - 40])
    v.boats(232, 560, 56, 2, count=12, dot=[400, C + 50])
    v.rect(420, C - 30, 150, 60, '#59A5C8', 3, rx=10, dot=[495, C])
    v.rect(436, C - 20, 60, 40, '#7CC0DC', None, rx=8)
    v.house(790, 130, 56, 4, tiers=2, wings=hb - 2, dot=[855, C])
    v.funnel(188, 72, 22, 5)
    v.chidden(58, 154, 40, 6, dot=[110, C + 20])
    v.hidden(464, C - hb - 16, 90, 18, 8, dot=[509, C - hb - 6])
    v.hidden(464, C + hb - 2, 90, 18, None)
    v.tunnel(907, 26, 9, dot=[940, C + 30])
    v.tunnel(184, 30, 13, dot=[150, C - 30])
    v.circ(930, C - 22, 6, GREY, 12, dot=[930, C - 30])
    stern_gear(v, 10, 11, twin=24)


@ship
def yacht(v):
    hb = 104
    v.hull(140, 892, hb, bow='fine', stern='round')
    v.rect(424, C - 40, 220, 80, '#F3F0E8', 6, rx=20, dot=[540, C + 20])
    v.rect(270, C - 34, 46, 68, WOOD, 7, rx=10, dot=[293, C])
    v.circ(296, C, 12, 'none')
    v.line(f'M310 {C} H500', '#8E9CA5', 7)
    v.spot(4, 310, C - 8, 180, 16, dot=[400, C - 20])
    v.add(f'<path d="M500 {C} L330 {C+60}" stroke="#F3F0E8" stroke-width="12" stroke-linecap="round" opacity=".9"></path>')
    v.spot(2, 330, C + 20, 160, 44, dot=[400, C + 50])
    v.add(f'<path d="M500 {C} L760 {C} L640 {C-50} Z" fill="#F3F0E8" fill-opacity=".9" stroke="{N}" stroke-width="1.4"></path>')
    v.spot(3, 560, C - 50, 180, 50, dot=[640, C - 30])
    v.circ(500, C, 9, GREY, 1, dot=[500, C])
    v.line(f'M500 {C} L870 {C} M500 {C} L150 {C}', N, 1.4)
    v.spot(5, 760, C - 6, 110, 12, dot=[820, C])
    v.chidden(466, 80, 18, 8, dot=[506, C + 34], shape='ellipse')
    v.chidden(380, 250, 50, 12, dot=[700, C + 30])
    v.chidden(314, 48, 20, 10, dot=[338, C + 70])
    v.prop(281, r=10, n=11, dot=[281, C - 40])
    v.rudder(222, 34, n=9, dot=[230, C - 30])


@ship
def tug(v):
    hb = 112
    v.hull(118, 892, hb, bow='round', stern='round')
    v.add(f'<path d="{v.hull_d(118, 892, hb, "round", "round")}" fill="none" stroke="#0B2233" stroke-width="12" stroke-opacity=".9"></path>')
    v.spot(7, 820, C - 100, 70, 200, dot=[860, C + 60])
    v.rect(296, C - 80, 80, 160, DECK2, 4, dot=[336, C + 50])
    v.add(f'<path d="M260 {C-hb+12} Q240 {C} 260 {C+hb-12}" fill="none" stroke="{YELLOW}" stroke-width="7"></path>')
    v.spot(5, 226, C - 90, 60, 180, dot=[250, C - 60])
    v.winch(380, 90, 34, 2, drums=2, dot=[425, C - 50])
    v.line(f'M380 {C} H200 Q150 {C} 10 {C+20}', '#C9A34E', 4)
    v.spot(3, 10, C - 10, 120, 40, dot=[60, C + 14])
    v.house(520, 200, 70, 12, tiers=1, front=False, dot=[600, C + 54])
    v.house(556, 148, 54, 1, tiers=2, dot=[640, C - 30])
    v.rect(470, C - 26, 16, 22, '#1C3A4F', 11, dot=[478, C - 60])
    v.rect(470, C + 4, 16, 22, '#1C3A4F', None)
    v.circ(630, C + 30, 9, RED, 6, dot=[630, C + 30])
    v.chidden(320, 200, 60, 10, dot=[430, C + 30])
    v.hidden(630, C - 10, 120, 20, 9, dot=[690, C + 30])
    for y in (C - 50, C + 50):
        v.add(f'<circle cx="222" cy="{y}" r="24" fill="#F3F0E8" fill-opacity=".12" stroke="#F3F0E8" stroke-width="1.8" stroke-dasharray="5 3"></circle>')
    v.spot(8, 198, C - 74, 48, 148, dot=[222, C + 50])


@ship
def icebreaker(v):
    hb = 98
    v.hull(46, 960, hb, bow='round', stern='square')
    v.add(f'<path d="{v.hull_d(46, 960, hb, "round", "square")}" fill="none" stroke="{RED}" stroke-width="9" stroke-opacity=".9"></path>')
    v.spot(2, 560, C + hb - 10, 240, 12, dot=[680, C + hb - 4])
    v.spot(1, 820, C - 60, 130, 120, dot=[890, C + 30])
    v.rect(46, C - 26, 34, 52, GREY, 7, dot=[63, C])
    v.heli(158, C, 76, 5)
    v.rect(250, C - 38, 130, 76, '#F3F0E8', None)
    v.crane(400, C - 60, 160, 70, 6, r=12, w=6)
    v.house(520, 250, 80, 12, tiers=2, front=False, dot=[600, C + 60])
    v.house(536, 208, 66, 3, tiers=2, wings=hb - 3, dot=[700, C - 30])
    v.funnel(440, 70, 22, 4, dot=[475, C])
    v.boats(556, 150, 86, 11, count=3, dot=[630, C - 78])
    v.chidden(304, 192, 50, 8, dot=[390, C + 40])
    stern_gear(v, 9, 10, twin=36, r=18)


@ship
def dredger(v):
    hb = 86
    v.hull(40, 985, hb)
    v.rect(300, C - 62, 440, 124, '#7A6A4F', 1, dot=[620, C])
    v.add(f'<ellipse cx="620" cy="{C}" rx="100" ry="44" fill="#9A8660" stroke="#5E5038" stroke-width="1.4"></ellipse><ellipse cx="406" cy="{C}" rx="90" ry="44" fill="#9A8660" stroke="#5E5038" stroke-width="1.4"></ellipse>')
    v.rect(516, C - 30, 16, 60, GREY, 7, rx=8, dot=[524, C - 52])
    v.spot(8, 316, C - 12, 400, 24, dot=[380, C + 40])
    v.line(f'M450 {C+hb} L350 {C+hb+20} L258 {C+hb+20}', '#4A5A66', 10)
    v.spot(2, 350, C + hb, 100, 30, dot=[400, C + hb + 14])
    v.rect(258, C + hb + 8, 70, 28, GREY, 3, rx=4, dot=[293, C + hb + 22])
    v.rect(616, C + hb - 24, 58, 30, LGREY, 4, dot=[645, C + hb - 10])
    v.rect(680, C + hb - 22, 26, 22, GREY, 5, dot=[693, C + 40])
    v.chidden(232, 52, 22, 6, dot=[258, C - 30])
    v.house(754, 122, 74, 10, tiers=3, wings=hb - 3, dot=[815, C])
    v.rect(896, C - 22, 40, 44, GREY, 9, dot=[916, C])
    v.chidden(106, 64, 30, 11, dot=[138, C + 40])
    v.funnel(120, 40, 16, None)
    stern_gear(v, 12, 13, twin=30)


@ship
def cableship(v):
    hb = 80
    v.hull(48, 985, hb, stern='square')
    for x in (540, 610):
        v.circ(x + 20, C, 34, '#7A6A4F', None)
        v.add(f'<circle cx="{x+20}" cy="{C}" r="14" fill="{GREY}"></circle>')
    v.spot(1, 520, C - 36, 150, 72, dot=[595, C - 48])
    v.line(f'M560 {C} C450 {C+30} 300 {C} 40 {C}', '#E2B13C', 3)
    v.line(f'M40 {C} L0 {C}', '#E2B13C', 3)
    v.spot(2, 0, C - 10, 52, 20, dot=[20, C + 18])
    v.rect(158, C - 16, 134, 32, LGREY, 3, dot=[225, C])
    v.rect(40, C - 26, 50, 52, GREY, 4, dot=[62, C])
    v.add(f'<path d="M84 {C-hb+8} L84 {C+hb-8}" stroke="{YELLOW}" stroke-width="6"></path>')
    v.spot(5, 78, C - hb + 8, 14, 2 * hb - 16, dot=[86, C - 50])
    v.house(298, 94, 46, 6, tiers=2, front=False, dot=[345, C - 20])
    v.house(716, 148, 70, 8, tiers=3, wings=hb - 3, dot=[770, C + 30])
    v.circ(790, C - 30, 9, '#FFFFFF', 9, dot=[800, C - 34])
    v.circ(950, C, 14, GREY, 7, dot=[950, C])
    v.tunnel(895, 30, 10, dot=[900, C + 40])
    v.hidden(184, C - 24, 40, 48, 11, shape='ellipse', dot=[204, C + 50])
    v.prop(130, n=12, twin=36, dot=[130, C - 66])


@ship
def frigate(v):
    hb = 60
    v.hull(38, 962, hb, bow='fine', stern='square')
    v.heli(96, C, 50, 7)
    v.rect(150, C - 50, 130, 100, '#B9C3C8', 6, dot=[215, C])
    v.circ(220, C - 30, 12, '#E8E2D4', 8, dot=[220, C - 30])
    v.funnel(328, 66, 22, 5, fill=GREY)
    v.house(400, 290, 50, None, tiers=2, front=False, fill='#B9C3C8', roof='#C5CDD1')
    v.circ(531, C, 22, '#B9C3C8', 4, dot=[531, C])
    v.house(600, 90, 44, 3, tiers=2, fill='#B9C3C8', roof='#C5CDD1', dot=[645, C + 24])
    v.rect(696, C - 26, 64, 52, '#8E9CA5', 2, dot=[728, C])
    v.add(''.join(f'<rect x="{700+i*15}" y="{C-22+j*12}" width="12" height="10" fill="#6E7E88" stroke="{N}" stroke-width=".6"></rect>' for i in range(4) for j in range(4)))
    v.circ(830, C, 16, '#B9C3C8', 1, dot=[830, C])
    v.line(f'M830 {C} H880', N, 4)
    v.chidden(290, 310, 40, 9, dot=[440, C + 20])
    v.bulb(974, n=10, l=60, hw=16, dot=[950, C + 40])
    stern_gear(v, 11, 12, twin=28)


@ship
def submarine(v):
    hb = 42
    v.hull(70, 954, hb, bow='sub', stern='sub')
    v.add(f'<path d="{v.hull_d(70, 954, hb, "sub", "sub")}" fill="#2A3640" stroke="{N}" stroke-width="2"></path>')
    v.add(f'<path d="M548 {C-12} L556 {C-46} H578 L594 {C-12} Z M548 {C+12} L556 {C+46} H578 L594 {C+12} Z" fill="#3A4A55" stroke="{N}" stroke-width="1.4"></path>')
    v.spot(4, 546, C - 48, 50, 96, dot=[567, C - 56])
    v.rect(522, C - 14, 86, 28, '#1C2830', 1, rx=14, dot=[534, C - 30])
    v.circ(551, C - 4, 5, LGREY, 2, dot=[551, C + 30])
    v.circ(580, C + 4, 5, LGREY, 3, dot=[598, C + 34])
    v.add(f'<path d="M118 {C-14} L100 {C-62} H82 L78 {C-4} V{C+4} L82 {C+62} H100 L118 {C+14} Z" fill="#3A4A55" stroke="{N}" stroke-width="1.4"></path>')
    v.spot(5, 74, C - 64, 40, 128, dot=[94, C - 50])
    v.prop(52, r=22, n=6, dot=[44, C + 30])
    v.chidden(800, 104, 26, 7, dot=[852, C])
    v.chidden(906, 46, 20, 8, dot=[920, C + 30])
    v.chidden(310, 170, 26, 9, dot=[395, C])
    v.chidden(228, 64, 26, 10, dot=[260, C])
    v.chidden(158, 64, 20, 11, dot=[190, C + 30])
    v.chidden(504, 124, 24, 12, dot=[540, C + 30])
    v.chidden(648, 128, 26, 13, dot=[710, C])


@ship
def cutterdredger(v):
    hb = 74
    v.hull(140, 878, hb, bow='box', stern='square', wake=False)
    v.add(f'<rect x="812" y="{C-16}" width="118" height="32" fill="{YELLOW}" stroke="{N}" stroke-width="1.6"></rect>')
    v.spot(2, 812, C - 16, 118, 32, dot=[870, C + 30])
    v.circ(950, C, 26, '#C9A34E', 1, dot=[960, C])
    v.lattice(822, C - 60, 50, 30, 3, dot=[847, C - 45])
    v.lattice(822, C + 30, 50, 30, None)
    v.chidden(856, 36, 12, 4, dot=[874, C - 22])
    v.circ(178, C - 40, 14, GREY, 5, dot=[178, C - 40])
    v.circ(212, C + 40, 14, GREY, 6, dot=[212, C + 40])
    v.rect(158, C - 60, 74, 40, 'none', 7, sw=3, dot=[195, C - 70])
    v.chidden(404, 58, 30, 8, dot=[433, C])
    v.chidden(258, 130, 40, 9, dot=[323, C + 10])
    v.line(f'M140 {C} H0', '#E8E2D4', 10)
    v.add(''.join(f'<circle cx="{x}" cy="{C}" r="9" fill="{ORANGE}" stroke="{N}"></circle>' for x in range(20, 140, 30)))
    v.spot(10, 0, C - 10, 138, 20, dot=[60, C + 22])
    v.house(598, 116, 40, 11, tiers=3, dot=[656, C])
    v.house(428, 154, 56, 12, tiers=2, dot=[500, C - 20])
    v.winch(734, 74, 24, 13, dot=[770, C + 50], cy=C + 40)
    v.winch(734, 74, 24, None, cy=C - 40)


@ship
def carrier(v):
    hb = 60
    v.hull(52, 980, hb, stern='square', wake=True)
    # flight deck: wider, angled deck
    fd = f'M60 {C-62} L560 {C-110} L760 {C-100} L990 {C-60} L990 {C+56} L700 {C+104} L120 {C+96} L60 {C+70} Z'
    v.add(f'<path d="{fd}" fill="#4A5157" stroke="{N}" stroke-width="2"></path>')
    v.spot(1, 300, C - 90, 300, 60, dot=[450, C - 60])
    v.add(f'<path d="M80 {C+40} L560 {C-90}" stroke="#F3F0E8" stroke-width="2" stroke-dasharray="14 10"></path><path d="M60 {C+20} H990" stroke="{YELLOW}" stroke-width="1.6" stroke-dasharray="10 8"></path>')
    v.add(''.join(f'<path d="M{x} {C-10} L{x+30} {C+40}" stroke="#E8E2D4" stroke-width="2"></path>' for x in (120, 150, 180, 210)))
    v.spot(4, 112, C - 12, 136, 56, dot=[170, C + 40])
    v.line(f'M880 {C-40} H984 M880 {C+0} H984', '#E8E2D4', 2.4)
    v.spot(2, 880, C - 46, 104, 52, dot=[930, C - 20])
    v.rect(840, C - 48, 26, 54, '#8E9CA5', 3, dot=[853, C + 30])
    v.house(638, 100, 26, 5, tiers=3, cy=C + 72, dot=[688, C + 72])
    v.radar(697, C + 72, 40, 6, dot=[697, C + 100])
    v.rect(540, C + 78, 74, 40, '#5B646A', 7, dot=[577, C + 126])
    v.chidden(160, 420, 54, 8, dot=[300, C + 30])
    v.chidden(316, 276, 40, 9, dot=[460, C + 10])
    v.circ(938, C - 74, 10, '#E8E2D4', 10, dot=[938, C - 92])
    v.add(f'<g transform="translate(16 {C+58}) rotate(-15)"><path d="M0 0 L60 0 L66 4 L60 8 L0 8 Z M24 -20 L40 -20 L44 28 L24 28 Z M2 -6 L10 -6 L10 14 L2 14 Z" fill="#8E9CA5" stroke="{N}" stroke-width="1.2"></path></g>')
    v.spot(11, 10, C + 24, 78, 62, dot=[34, C + 92])
    v.prop(150, r=14, n=12, twin=26, dot=[150, C + 70])
    v.rudder(80, 32, n=13, twin=20, dot=[96, C - 46])


@ship
def pctc(v):
    hb = 76
    v.hull(40, 986, hb, bow='blunt', stern='square')
    v.rect(46, C - 70, 940, 140, '#E8E6E0', None, rx=10)
    v.add(f'<rect x="46" y="{C-70}" width="940" height="140" rx="10" fill="url(#pl{v.k})"></rect>')
    v.house(826, 108, 70, 8, tiers=2, wings=hb - 2, dot=[880, C])
    v.funnel(116, 32, 12, 9)
    v.rect(62, C + 26, 58, 18, ORANGE, 10, rx=8, dot=[91, C + 46])
    v.add(f'<path d="M48 {C+70} L20 {C+120}" stroke="{GREY}" stroke-width="16"></path>')
    v.spot(3, 14, C + 66, 40, 60, dot=[34, C + 96])
    v.rect(760, C + hb - 4, 44, 10, GREY, 4, dot=[782, C + hb + 10])
    v.chidden(190, 200, 56, 5, dot=[290, C])
    v.chidden(400, 160, 50, 6, dot=[480, C - 20])
    v.chidden(596, 96, 22, 7, dot=[644, C + 30])
    v.spot(12, 196, C - 72, 614, 10, dot=[500, C - 66])
    v.add(''.join(f'<rect x="{x}" y="{C-72}" width="20" height="5" fill="{GREY}"></rect>' for x in range(200, 810, 40)))
    v.chidden(120, 120, 30, 11, dot=[180, C - 40])
    v.tunnel(900, 30, 14, dot=[930, C + 40])
    v.bulb(1000, n=13, l=44, hw=13, dot=[980, C - 44])
    stern_gear(v, 2, 1)


@ship
def lpg(v):
    hb = 78
    v.hull(42, 984, hb)
    v.house(108, 126, 64, 10, tiers=3, wings=hb - 3, dot=[170, C + 30])
    v.funnel(130, 36, 14, None)
    v.rect(54, C - 9, 50, 18, ORANGE, 12, rx=8)
    for x in (292, 462, 632):
        v.rect(x, C - 64, 160, 128, '#E8E2D4', 3 if x == 292 else None, rx=60, dot=[372, C - 40])
        v.circ(x + 80, C, 12, '#C9D3DA', 4 if x == 292 else None, dot=[372, C])
    v.rect(230, C - 18, 48, 36, '#C9D3DA', 5, dot=[254, C])
    v.pipes(280, 560, [C - 70, C + 70], 6, dot=[720, C + 70])
    v.rect(484, C - 6, 44, 12, RED, 7, dot=[506, C - 18])
    v.mast(651, 10, 8, dot=[651, C + 70 - 30])
    v.crane(573, C - 70, 0, 50, 9, r=7, w=5)
    v.chidden(120, 130, 30, 11, dot=[200, C - 40])
    v.spot(13, 280, C + hb - 8, 560, 8, dot=[400, C + hb - 4])
    v.bulb(998, n=14, l=44, hw=13, dot=[978, C + 44])
    stern_gear(v, 2, 1)


@ship
def fastcat(v):
    # two demi-hulls and a bridging deck
    for y in (C - 96, C + 56):
        v.hull(70, 972, 20, bow='fine', stern='square', cy=y + 20, wake=True)
    v.spot(2, 260, C + 56, 560, 40, dot=[540, C + 76])
    v.rect(70, C - 86, 880, 172, '#E8E6E0', None, rx=24)
    v.hulls.append(f'M70 {C-86} H950 V{C+86} H70 Z')
    v.rect(150, C - 70, 470, 140, HOUSE, 5, rx=16, dot=[300, C])
    v.rect(400, C - 50, 190, 100, ROOF, 6, rx=12, dot=[495, C - 20])
    v.house(622, 222, 70, 7, tiers=2, dot=[760, C + 30])
    v.radar(727, C - 30, 40, 8)
    v.rect(158, C - 84, 38, 14, '#E8E2D4', 9, dot=[177, C - 60])
    v.boats(216, 60, 84, 10, count=2, fill='#F3F0E8', dot=[246, C - 76])
    for y in (C - 76, C + 76):
        v.hidden(28, y - 8, 56, 16, 1 if y < C else None, dot=[56, C - 100])
        v.hidden(842, y - 10, 36, 20, 11 if y < C else None, dot=[860, C - 106])
        v.hidden(62, y - 6, 22, 12, None)
    v.spot(12, 62, C + 70, 22, 12, dot=[73, C + 100])
    v.chidden(118, 82, 28, 3, dot=[159, C + 40], cy=C + 76)
    v.chidden(98, 22, 16, 4, dot=[109, C + 40], cy=C - 76)


@ship
def research(v):
    hb = 92
    v.hull(38, 966, hb, bow='round', stern='square')
    v.add(f'<path d="M50 {C-60} L50 {C+60}" stroke="{YELLOW}" stroke-width="8"></path>')
    v.spot(3, 40, C - 64, 52, 128, dot=[66, C - 40])
    v.rect(14, C - 9, 36, 18, ORANGE, 4, rx=6, dot=[22, C + 24])
    v.add(f'<path d="M294 {C+hb-4} L350 {C+hb-4}" stroke="{YELLOW}" stroke-width="8"></path>')
    v.spot(5, 294, C + hb - 30, 56, 34, dot=[322, C + hb - 14])
    v.hidden(326, C + hb + 6, 30, 30, 6, shape='ellipse', dot=[341, C + hb + 21])
    v.chidden(120, 110, 40, 7, dot=[175, C - 40])
    v.rect(240, C - 40, 92, 80, HOUSE, 8, dot=[286, C])
    v.chidden(420, 30, 18, 10, dot=[435, C])
    v.chidden(504, 34, 14, 11, dot=[521, C + 30])
    v.chidden(744, 72, 20, 12, dot=[780, C + 40])
    v.chidden(240, 170, 50, 13, dot=[350, C - 40])
    v.house(620, 210, 80, 14, tiers=1, front=False, dot=[640, C + 50])
    v.house(640, 120, 50, 9, tiers=1, front=False, dot=[680, C - 34])
    v.house(668, 158, 64, 15, tiers=2, wings=hb - 3, dot=[790, C - 30])
    v.mast(760, 22, 16, dot=[760, C + 4])
    v.tunnel(910, 40, 17, dot=[910, C + 50])
    stern_gear(v, 2, 1)


@ship
def wtiv(v):
    hb = 116
    v.hull(60, 962, hb, bow='blunt', stern='square')
    legs = [(120, C - hb + 6), (120, C + hb - 42), (820, C - hb + 6), (820, C + hb - 42)]
    for i, (x, y) in enumerate(legs):
        v.lattice(x, y, 36, 36, 1 if i == 3 else None, fill='#C9D3DA', dot=[838, C + hb - 24])
        v.rect(x - 8, y - 8, 52, 52, 'none', 3 if i == 2 else None, sw=2, dot=[838, C - hb + 24])
    v.hidden(112, C + hb - 50, 52, 52, 2, shape='ellipse', dot=[138, C + hb - 24 - 40])
    v.rect(250, C - 90, 352, 70, '#E8E2D4', 5, dot=[430, C - 55])
    v.add(''.join(f'<path d="M256 {y} L596 {y+2}" stroke="#C9D3DA" stroke-width="5" stroke-linecap="round"></path>' for y in range(C - 82, C - 26, 12)))
    for x, y in [(640, C - 70), (680, C - 70), (640, C - 30), (680, C - 30)]:
        v.circ(x, y, 16, '#E8E2D4', 6 if (x, y) == (640, C - 70) else None, dot=[660, C - 50])
    v.rect(698, C + 30, 120, 34, '#E8E2D4', 7, dot=[758, C + 47])
    # the crane stands round the port leg aft; its boom rests forward, over the blades
    lx, ly = 138, C - hb + 24
    v.add(f'<circle cx="{lx}" cy="{ly}" r="33" fill="none" stroke="{N}" stroke-width="13"></circle><circle cx="{lx}" cy="{ly}" r="33" fill="none" stroke="{YELLOW}" stroke-width="10"></circle>')
    v.line(f'M{lx+30} {ly+12} L586 {C+8}', N, 14)
    v.line(f'M{lx+30} {ly+12} L586 {C+8}', YELLOW, 10)
    v.spot(4, 105, ly - 33, 90, 66, dot=[180, ly + 18])
    v.house(866, 88, 70, 8, tiers=2, dot=[900, C + 30])
    v.heli(922, C - 40, 46, 9, dot=[922, C - 40])
    v.hidden(160, C - 60, 30, 30, 10, shape='ellipse', dot=[175, C - 45])
    v.hidden(250, C - 60, 30, 30, None, shape='ellipse')
    v.tunnel(930, 40, 11, dot=[910, C + 70])
    v.chidden(200, 170, 34, 12, dot=[300, C + 50])


@ship
def pilotboat(v):
    hb = 108
    v.hull(90, 962, hb, bow='fine', stern='square')
    v.add(f'<path d="{v.hull_d(90, 962, hb, "fine", "square")}" fill="none" stroke="#0B2233" stroke-width="14"></path>')
    v.spot(3, 100, C + hb - 9, 590, 18, dot=[300, C + hb])
    v.rect(760, C - 40, 130, 80, '#C9D3DA', 4, dot=[825, C])
    v.line(f'M700 {C-70} L760 {C-40} M700 {C+70} L760 {C+40}', LGREY, 3)
    v.spot(5, 696, C - 74, 64, 36, dot=[728, C - 56])
    v.house(430, 306, 76, 6, tiers=2, dot=[520, C + 30])
    v.circ(669, C - 40, 7, '#FFFFFF', 7, dot=[669, C - 40])
    v.radar(560, C, 44, 8, dot=[560, C])
    v.add(f'<text x="590" y="{C-50}" text-anchor="middle" font-family="Archivo, sans-serif" font-weight="800" font-size="20" fill="#B8441A" letter-spacing="3">PILOT</text>')
    v.spot(10, 540, C - 70, 100, 28, dot=[620, C - 56])
    v.chidden(170, 250, 50, 9, dot=[295, C])
    v.rect(64, C - 30, 36, 60, LGREY, 11, dot=[82, C])
    stern_gear(v, 1, 2, twin=40)


@ship
def sarboat(v):
    hb = 108
    v.hull(70, 966, hb, bow='fine', stern='square')
    v.add(f'<path d="{v.hull_d(70, 966, hb, "fine", "square")}" fill="none" stroke="#2F2F2F" stroke-width="12"></path>')
    v.spot(11, 80, C + hb - 9, 610, 18, dot=[560, C + hb])   # the fender along the straight side
    v.house(470, 270, 84, 3, tiers=1, front=False, fill=ORANGE, dot=[520, C + 50])
    v.house(500, 154, 60, 6, tiers=2, dot=[577, C - 20])
    v.rect(540, C + 26, 124, 30, ROOF, 4, dot=[602, C + 41])
    v.circ(531, C + 16, 7, '#FFFFFF', 7, dot=[515, C + 16])
    v.radar(560, C + 6, 36, 8, dot=[640, C + 10])
    v.circ(560, C - 6, 6, '#3F78D0', 9, dot=[612, C - 40])
    v.rect(240, C - 50, 60, 100, '#C9D3DA', 5, dot=[270, C])
    v.circ(181, C, 10, GREY, 10, dot=[181, C])
    v.chidden(190, 180, 50, 2, dot=[370, C])
    for y in (C - 40, C + 40):
        v.hidden(40, y - 12, 52, 24, 1 if y < C else None, dot=[66, C - 74])


@ship
def motoryacht(v):
    hb = 100
    v.hull(60, 966, hb, bow='fine', stern='square')
    v.rect(30, C - 80, 40, 160, WOOD, 11, dot=[50, C])
    v.chidden(60, 74, 50, 10, dot=[97, C + 40])
    v.house(256, 464, 80, None, tiers=1, front=False)
    v.rect(256, C - 80, 300, 160, HOUSE, 4, rx=10, dot=[300, C + 50])
    v.rect(560, C - 80, 160, 160, HOUSE, 5, rx=10, dot=[690, C + 50])
    v.rect(326, C - 70, 280, 140, ROOF, 3, rx=24, dot=[380, C - 40])
    v.add(f'<path d="M418 {C-62} Q453 {C-80} 488 {C-62} M418 {C+62} Q453 {C+80} 488 {C+62}" fill="none" stroke="{N}" stroke-width="5"></path>')
    v.spot(8, 418, C - 72, 70, 144, dot=[453, C - 50])
    v.rect(716, C - 50, 100, 100, '#E8E2D4', 14, rx=20, dot=[766, C])
    v.chidden(376, 180, 40, 6, dot=[466, C + 10])
    v.chidden(140, 170, 50, 7, dot=[225, C - 30])
    v.tunnel(880, 36, 9, dot=[860, C + 50])
    v.circ(912, C, 7, GREY, 12, dot=[930, C])
    v.spot(13, 620, C - hb + 2, 300, 12, dot=[800, C - hb + 10])
    stern_gear(v, 1, 2, twin=36, r=12)


@ship
def fireboat(v):
    hb = 108
    v.hull(70, 962, hb, bow='ship', stern='square')
    v.add(f'<path d="{v.hull_d(70, 962, hb, "ship", "square")}" fill="none" stroke="{RED}" stroke-width="10"></path>')
    v.lattice(296, C - 20, 40, 40, 1, fill=RED, dot=[316, C])
    v.line(f'M316 {C} L380 {C-30}', N, 7)
    v.circ(810, C, 12, RED, 2, dot=[810, C])
    v.line(f'M810 {C} L850 {C}', N, 6)
    v.house(456, 208, 76, 11, tiers=2, dot=[540, C + 40])
    v.circ(641, C - 46, 7, '#FFFFFF', 12, dot=[641, C - 46])
    v.add(''.join(f'<circle cx="{x}" cy="{C-hb+8}" r="3" fill="#BCE0F0"></circle><circle cx="{x}" cy="{C+hb-8}" r="3" fill="#BCE0F0"></circle>' for x in range(380, 681, 20)))
    v.spot(7, 380, C - hb + 2, 300, 12, dot=[600, C - hb + 8])
    v.circ(214, C - 70, 8, RED, 8, dot=[214, C - 70])
    v.circ(214, C + 70, 8, RED, None)
    v.chidden(154, 290, 54, 4, dot=[420, C + 10])
    v.chidden(248, 44, 20, 3, dot=[270, C + 30])
    v.chidden(302, 64, 20, 6, dot=[350, C - 30])
    v.hidden(250, C + hb - 6, 50, 14, 5, dot=[275, C + hb + 10])
    stern_gear(v, 9, 10, twin=40)


@ship
def pushboat(v):
    hb = 80
    v.hull(60, 470, hb, bow='box', stern='square')
    v.rect(470, C - 70, 28, 140, GREY, 1, dot=[484, C])
    v.winch(412, 58, 16, 2, cy=C - 50, dot=[441, C - 50])
    v.winch(412, 58, 16, None, cy=C + 50)
    v.house(150, 150, 60, 10, tiers=1, front=False, dot=[190, C + 40])
    v.house(266, 128, 50, 3, tiers=2, dot=[300, C - 20])
    v.circ(328, C + 30, 10, GREY, 4, dot=[328, C + 30])
    v.radar(346, C - 6, 36, 5, dot=[370, C + 4])
    v.chidden(120, 200, 40, 9, dot=[220, C - 50])
    for y in (-32, 12, 56):                                    # two flanking rudders ahead of each propeller, one behind it
        v.rudder(150, 30, cy=C + y - 12, twin=12)
    v.spot(6, 150, C - 64, 30, 128, dot=[165, C - 74])
    v.rudder(82, 30)
    v.rudder(82, 30, n=7, twin=44, dot=[96, C + 64])
    v.prop(132, n=8, twin=44, r=13, dot=[120, C + 22])
    v.prop(132, r=13)
    # barge
    v.hull(520, 990, 90, bow='box', stern='square', n=11, wake=False, deck='#3A3A3A', rail=6)
    v.add(''.join(f'<ellipse cx="{x}" cy="{C}" rx="40" ry="60" fill="#2A2A2A" stroke="#1A1A1A"></ellipse>' for x in range(600, 960, 70)))
    v.spot(12, 560, C - 70, 420, 140, dot=[770, C])


GAP = 34   # balloon centres closer than this are hard to tell apart (a balloon is at most 28 units wide)


def leaders(v, spots):
    """Balloons that crowd each other move out onto the water above or below the hull, with a
    leader line back to the part: sp[6] becomes the balloon, sp[7] the point the line ends at."""
    top = max(18, min(t for t, b in v.ext) - 22) if v.ext else 18
    bot = min(322, max(b for t, b in v.ext) + 22) if v.ext else 322
    bx, by = (12, 12) if v.badge_at == 'tl' else (12, 282) if v.badge_at == 'bl' else (752, 282)
    keep_out = [(bx - 16, by - 16, bx + 252, by + 62), (906, 0, 1000, 36), (866, 304, 1000, 340)]
    pos = {sp[0]: tuple(sp[6]) for sp in spots}
    area = {sp[0]: sp[3] * sp[4] for sp in spots}
    half = {sp[0]: sp[4] / 2 for sp in spots}
    moved = {}

    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def free(p, me):
        if not 22 <= p[0] <= 978:
            return False
        if any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for x0, y0, x1, y1 in keep_out):
            return False
        return all(d2(p, q) >= GAP ** 2 for n, q in pos.items() if n != me)

    def move(m):
        tx, ty = pos[m]
        lanes = [top, bot] if abs(ty - top) <= abs(ty - bot) else [bot, top]
        spot = None
        for ly in lanes:
            for step in range(160):
                for dx in ((0,) if step == 0 else (step * 6, -step * 6)):
                    if free((tx + dx, ly), m):
                        spot = (tx + dx, ly)
                        break
                if spot:
                    break
            if spot:
                break
        if not spot:
            raise SystemExit(f'{v.k}: no room for balloon {m}')
        if m in v.force:   # point at the rim, so the line and its dot leave the H clear
            ty = ty - half[m] * .82 if spot[1] < ty else ty + half[m] * .82
        moved[m] = (tx, ty)
        pos[m] = spot

    for m in v.force:
        if m in pos and m not in moved:
            move(m)
    for _ in range(80):
        ns = list(pos)
        pairs = sorted((d2(pos[a], pos[b]), a, b) for i, a in enumerate(ns) for b in ns[i + 1:]
                       if d2(pos[a], pos[b]) < GAP ** 2 and not (a in moved and b in moved))
        if not pairs:
            break
        _, a, b = pairs[0]
        move(min([n for n in (a, b) if n not in moved], key=lambda n: area[n]))   # the smaller part gets the arrow
    for sp in spots:
        if sp[0] in moved:
            sp[6] = [round(pos[sp[0]][0]), round(pos[sp[0]][1])]
            sp.append([round(moved[sp[0]][0]), round(moved[sp[0]][1])])
    return moved


def main():
    fix = json.load(open(os.path.join(_HERE, 'topfix.json')))
    out = {'svgs': {}, 'data': {}}
    for k, fn in SHIPS.items():
        v = Top(k + 'T', [[z[0], z[1], z[2], z[3], z[4]] for z in SIDE[k]['side']])
        fn(v)
        ends = SIDE[k]['ends']
        spots = []
        for sp in v.spots:
            n = sp[0]
            if not any(z[0] == n for z in SIDE[k]['side']):
                ex = None
                for face in ends.values():
                    for z in face:
                        if z[0] == n and z[1]:
                            ex = z[1]
                if ex is None:
                    raise SystemExit(f'{k}: part {n} has no text')
                sp[5] = ex
            if f'{k}|{n}' in fix:
                sp[6] = fix[f'{k}|{n}']
            spots.append(sp)
        # one spot per part: keep the first
        seen, uniq = set(), []
        for sp in spots:
            if sp[0] in seen:
                continue
            seen.add(sp[0])
            uniq.append(sp)
        leaders(v, uniq)
        out['svgs'][k + 'T'] = v.svg()
        out['data'][k] = uniq
    json.dump(out, open(os.path.join(_HERE, 'out', 'top.json'), 'w'), ensure_ascii=False)
    print(len(out['svgs']), 'top views')


if __name__ == '__main__':
    main()
