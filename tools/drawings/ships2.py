"""More vessels: side, front, rear and top views, the SHIPS entries, and their place in Main.dc.html.

    python3 tools/drawings/ships2.py            # write them into design/project/Main.dc.html
    python3 tools/drawings/ships2.py preview    # out/ships2.html: every view with its part boxes and balloons

Each ship is one function that returns its side view, part list and the three other views. The drawings go
between <!--S2--> markers after the hull section, the entries between /*S2*/ markers after its entry, so
running it again replaces them. Run animate.py afterwards for propellers, radars and flags.
"""
import json
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import more  # noqa: E402  (the shared side-view helpers; importing it also draws its vessels, which is harmless)
from more import sea, bridge, radar, dome, rails, searchlight, waterjet, STK, N, R, P, B, T  # noqa: E402
from more import tunnel as stunnel  # noqa: E402
from cargo import hull, cut, prop, rudder, funnel, anchor, windlass  # noqa: E402
from other import masked, tbox, portholes  # noqa: E402
from offshore import windows, helideck  # noqa: E402
from detail import diesel, genset, winch, drybulk, mudtank, fueltank, pump, pvessel, console, motor  # noqa: E402
from boats import lifeboat2, rib  # noqa: E402
import endkit as ek  # noqa: E402
from endall import std, S_, CX  # noqa: E402
import topkit as tk  # noqa: E402
from topkit import Top, CY as C  # noqa: E402
from topviews import leaders  # noqa: E402

P_HTML = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
SHIPS = []          # (sid, entry dict, svgs dict)
FLAGS, SPROPS = {}, {}   # for animate.py: ensign staff foot, side-view propellers


def E(cx, cy, rx, ry):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"></ellipse>'


def blades(cx, cy, s=1):
    """The two blade ellipses cargo.prop draws, written the way animate.py looks for them."""
    return [((cx, cy), [E(cx, cy - 13 * s, 6 * s, 13 * s), E(cx, cy + 13 * s, 6 * s, 13 * s)])]


def ship(sid, group, label, title, kicker, intro, facts, parts, side, views):
    """parts: [(name, topic, x, y, w, h, purpose[, dot])]; views: {'front': View, 'rear': View, 'top': Top}."""
    svgs = {sid: side}
    data = {}
    for face, v in views.items():
        if face == 'top':
            leaders(v, v.spots)
            svgs[sid + 'T'] = v.svg()
        else:
            svgs[sid + ('F' if face == 'front' else 'R')] = v.svg()
        data[face] = v.spots
    SHIPS.append((sid, dict(group=group, label=label, title=title, kicker=kicker, intro=intro, facts=facts, parts=parts, views=data), svgs))


def side_list(parts):
    """Side spots in the shape Top.X() wants: [n, x, y, w, h]."""
    return [[i + 1, p[2], p[3], p[4], p[5]] for i, p in enumerate(parts)]


def dot_of(p):
    return p[7] if len(p) > 7 else [p[2] + p[4] / 2, p[3] + p[5] / 2]


# ================================================================ platform supply vessel
def psv():
    k, W = 'psv', 236
    d = ('M48 158 L628 158 L640 120 L930 120 Q956 150 962 196 Q968 232 952 256 Q982 266 962 286 Q926 296 866 294 '
         'L132 294 Q98 292 84 276 L54 254 Q46 230 48 158 Z')
    cols = ['#B8441A', '#2F6E92', '#C9A34E', '#4A7A5C', '#8E9CA5']
    cargo = ''.join(f'<rect x="{x}" y="118" width="{w}" height="28" fill="{c}" {STK} stroke-width="1.2"></rect>'
                    f'<path d="M{x+4} 122 V142 M{x+w-4} 122 V142" stroke="#0B2233" stroke-opacity=".45"></path>'
                    for x, w, c in ((112, 52, cols[0]), (168, 52, cols[1]), (420, 54, cols[3])))
    pipes = ''.join(f'<rect x="232" y="{y}" width="176" height="7" rx="3.5" fill="#8E9CA5" {STK} stroke-width="1"></rect>' for y in (124, 131, 138))
    pipes += '<g stroke="#4A5A66" stroke-width="3">' + ''.join(f'<line x1="{x}" y1="120" x2="{x}" y2="146"></line>' for x in (246, 320, 394)) + '</g>'
    body = f'''
{hull(k, d, W)}
<path d="M48 146 H628 V158 H48 Z" fill="#1C3A4F" {STK} stroke-width="1.2"></path>
<g stroke="#E2B13C" stroke-width="3">''' + ''.join(f'<line x1="{x}" y1="146" x2="{x}" y2="158"></line>' for x in range(60, 628, 40)) + f'''</g>
{cargo}{pipes}
{cut(k, 146, 172, 476, 108)}
{fueltank(154, 180, 86, 92)}
{drybulk(252, 178, 112, 98, 2)}{mudtank(370, 178, 116, 98)}
{fueltank(494, 180, 58, 92, '#3F78D0', .7)}{fueltank(556, 180, 58, 92, '#2A4F6E', .5)}
{cut(k, 640, 200, 172, 80)}{genset(650, 214, 74, 52)}{genset(734, 214, 74, 52)}
<path d="M640 120 L640 58 L872 58 L900 120 Z" fill="#F3F0E8" {STK} stroke-width="1.6"></path>
{windows(656, 868, [70, 88, 104])}
{bridge(660, 24, 222, 34)}
<path d="M660 28 L652 58 M882 28 L890 58" stroke="#0B2233" stroke-width="1.4"></path>
<line x1="742" y1="20" x2="742" y2="6" stroke="#0B2233" stroke-width="2.6"></line>{radar(742, 10, 40)}
<circle cx="760" cy="14" r="4" fill="#FFFFFF" {STK} stroke-width="1"></circle><circle cx="724" cy="14" r="4" fill="#FFFFFF" {STK} stroke-width="1"></circle>
<rect x="600" y="118" width="40" height="40" fill="#C6BFAF" {STK} stroke-width="1.4"></rect>
<g>''' + ''.join(f'<circle cx="{620}" cy="{y}" r="4.5" fill="{c}" {STK} stroke-width=".8"></circle>' for y, c in ((128, '#8E9CA5'), (140, '#3F78D0'), (152, '#7A5E22'))) + f'''</g>
{rib(594, 92, 46)}
{winch(550, 138, 44, 20, 1)}
{rails(900, 934, 120, 10)}{anchor(926, 150)}
{stunnel(872, 266)}{stunnel(900, 266)}
<g>''' + ''.join(f'<rect x="{x-4}" y="280" width="8" height="16" fill="#4A5A66"></rect><ellipse cx="{x}" cy="304" rx="20" ry="8" fill="#8E9CA5" {STK} stroke-width="1.2"></ellipse>' for x in (110, 172)) + f'''</g>
{prop(134, 304, .55)}{prop(196, 304, .55)}
'''
    side = sea(masked(k, W, d, body), W, stern=46, bow=962)
    FLAGS['psv'] = (58, 146)
    SPROPS['psv'] = blades(134, 304, .55) + blades(196, 304, .55)
    parts = [
        ('Wheelhouse', 13, 652, 20, 238, 40, 'Windows face forward and aft. At the aft console the officer watches the deck and keeps the ship exactly in place next to the platform.'),
        ('Accommodation', 7, 640, 60, 250, 60, 'Cabins, mess and offices for a crew of about 15 to 25, set at the bow, away from the cargo deck.', [700, 98]),
        ('Deck cargo', 3, 110, 114, 370, 34, 'Containers, pipes and baskets for the platform, lifted off by the platform’s own crane.', [190, 130]),
        ('Cargo rails', 3, 48, 144, 580, 16, 'Strong rails along both sides of the deck. They protect the cargo and stop it sliding overboard in rough seas.', [80, 152]),
        ('Dry bulk tanks', 7, 252, 176, 112, 102, 'Round tanks for cement and barite powder. Compressed air blows the powder through a hose up to the platform.'),
        ('Liquid mud tanks', 7, 370, 176, 116, 102, 'Tanks for drilling mud and brine. Agitators keep the heavy liquid mixed during the voyage.'),
        ('Fuel and water tanks', 7, 150, 176, 98, 102, 'Diesel and fresh water for the ship and for the platform, plus drill water. Pumps send them across through hoses.', [199, 226]),
        ('Hose station', 3, 600, 118, 40, 40, 'Hoses lowered from the platform are connected here, a different colour-coded connection for each liquid and powder.'),
        ('Tugger winches', 10, 548, 136, 48, 24, 'Small winches for pulling cargo into place on deck, so nobody has to push it by hand.', [572, 128]),
        ('Rescue boat', 15, 592, 88, 50, 28, 'A fast rescue boat, launched by its own davit to pick up anyone who falls into the sea.', [606, 98]),
        ('Diesel-electric engine room', 11, 640, 200, 172, 80, 'Several diesel generators make electricity for the thrusters. Only as many run as the job needs, which saves fuel.'),
        ('Azimuth thrusters', 12, 84, 280, 136, 36, 'Two propellers in pods that turn all the way round. They push the ship in any direction, so no rudder is needed.', [150, 322]),
        ('Bow thrusters', 12, 856, 252, 60, 28, 'Two propellers in tunnels across the bow. With the azimuth thrusters, the dynamic positioning system holds the ship in place within about a metre.', [886, 250]),
        ('Mast and position sensors', 13, 718, 0, 48, 24, 'The radar and the GPS antennas and sensors of the dynamic positioning system, which steers the ship to stay in one spot.', [742, 12]),
    ]

    def front(face):
        fr = face == 'front'
        v, g = std('psv', face, wl=236, half=120, yd=170, yk=300, bilge=22, aft=False, hw=210, tiers=3, th=24, hb=170, whw=230, wing=124, whh=32,
                   fun=None, cross=52, bulb=None, thr=((264, 96),), anch=(196, 72), props=(), rudders=(),
                   cargo=None if fr else (lambda g: ek.containers(CX - 60, 170, 2, 1, 40, 26, seed=1) + ek.containers(CX + 60, 170, 2, 1, 40, 26, seed=4)))
        if fr:
            S_(v, (1, CX - 115, 34, 230, 36, [CX - 70, 50]), (2, CX - 105, 98, 210, 72, [CX + 60, 130]), (14, CX - 52, 0, 104, 34, [CX - 44, 14]),
               (13, CX - 96, 254, 192, 20, [CX + 60, 264]))
        else:
            v.add(''.join(f'<rect x="{CX+dx-4}" y="296" width="8" height="10" fill="#4A5A66"></rect>' + ek.prop_end(CX + dx, 314, 16) for dx in (-60, 60)))
            v.add(f'<path d="M{CX-120} 158 H{CX+120} V170 H{CX-120} Z" fill="#1C3A4F" {ek.S} stroke-width="1"></path>')
            S_(v, (1, CX - 115, 34, 230, 36, [CX - 70, 50]), (2, CX - 105, 98, 210, 46, [CX + 84, 112]), (14, CX - 52, 0, 104, 34, [CX - 44, 14]),
               (3, CX - 140, 144, 280, 26, [CX - 20, 156]), (4, CX - 120, 158, 240, 12, [CX + 100, 164]), (12, CX - 80, 296, 160, 34, [CX, 314]))
        return v

    def top():
        v = Top('psvT', side_list(parts))
        hb = 104
        v.hull(48, 962, hb, bow='ship', stern='square')
        v.add(f'<rect x="54" y="{C-hb+3}" width="574" height="7" fill="#1C3A4F"></rect><rect x="54" y="{C+hb-10}" width="574" height="7" fill="#1C3A4F"></rect>')
        v.spot(4, 54, C + hb - 12, 574, 12, dot=[90, C + hb - 6])
        for x, w, c, y in ((112, 52, '#B8441A', C - 70), (168, 52, '#2F6E92', C - 70), (112, 52, '#C9A34E', C + 20), (420, 54, '#4A7A5C', C - 30)):
            v.rect(x, y, w, 50, c, None)
        v.add(''.join(f'<rect x="232" y="{y}" width="176" height="9" rx="4.5" fill="#8E9CA5" {tk.S(1)}></rect>' for y in range(C + 10, C + 60, 11)))
        v.spot(3, 110, C - 74, 370, 136, dot=[190, C - 45])
        v.hidden(252, C - 60, 112, 120, 5, dot=[308, C + 72], shape='round')
        v.hidden(370, C - 60, 116, 120, 6, dot=[428, C + 76])
        v.hidden(150, C - 60, 98, 120, 7, dot=[199, C + 74])
        v.rect(600, C - 70, 40, 34, '#C6BFAF', 8, dot=[620, C - 53])
        v.rect(600, C + 36, 40, 34, '#C6BFAF', None)
        v.winch(548, 48, 16, 9, cy=C, dot=[572, C])
        v.rect(594, C + 74, 46, 22, tk.ORANGE, 10, rx=9, dot=[617, C + 85])
        v.house(640, 250, 92, 2, tiers=3, dot=[700, C + 40], wings=hb - 3)
        v.rect(660, C - 70, 210, 140, tk.ROOF, None)
        v.spot(1, 660, C - 70, 210, 140, dot=[800, C - 40])
        v.radar(742, C, 40, 14, dot=[742, C])
        v.chidden(640, 172, 50, 11, dot=[726, C + 20])
        v.tunnel(872, 40, 13, dot=[886, C + 56])
        v.tunnel(900, 40, None)
        for y in (C - 50, C + 50):
            v.hidden(116, y - 18, 50, 36, 12 if y < C else None, dot=[141, C - 84], shape='round')
        return v

    ship('psv', 'off', 'Supply vessel', 'Platform supply vessel (PSV)', 'Offshore supply',
         'The delivery van of the oil and gas fields. It carries fuel, water, drilling mud and cement in tanks below deck, and pipes and containers on its long open deck, then holds itself still next to the platform while everything is lifted or pumped across.',
         [['Length', 'about 70 to 90 m'], ['Deck', 'up to about 1,000 m² of open deck'], ['Positioning', 'dynamic positioning (DP2)']],
         parts, side, {'front': front('front'), 'rear': front('rear'), 'top': top()})


# ================================================================ minehunter
def minehunter():
    k, W = 'mhn', 232
    d = ('M60 150 L712 150 L728 132 L930 128 Q950 168 958 208 Q962 238 940 262 Q902 280 840 282 '
         'L170 282 Q122 280 102 264 L66 242 Q54 212 60 150 Z')
    body = f'''
{hull(k, d, W, top='#6F7F89', bottom='#5A4A42', boot='#2B2A28')}
<text x="860" y="200" text-anchor="middle" fill="#FFFFFF" font-family="Archivo, sans-serif" font-weight="800" font-size="24" letter-spacing="2">M 31</text>
<path d="M78 204 H930" stroke="#E2B13C" stroke-width="2" stroke-dasharray="7 5" clip-path="url(#hc{k})"></path>
<path d="M78 210 H930" stroke="#E2B13C" stroke-width="2" stroke-dasharray="7 5" clip-path="url(#hc{k})"></path>
{cut(k, 560, 156, 70, 40)}
<g clip-path="url(#hc{k})"><rect x="560" y="156" width="70" height="6" fill="#C9D3DA"></rect><rect x="560" y="162" width="70" height="26" fill="#E8D9A8"></rect>
<path d="M560 168 H630 M560 175 H630 M560 182 H630" stroke="#C9A34E" stroke-width="1"></path><rect x="560" y="188" width="70" height="6" fill="#C9D3DA"></rect></g>
{cut(k, 270, 210, 250, 58)}{diesel(280, 216, 100, 44)}{diesel(400, 216, 100, 44)}
<path d="M480 150 L500 92 L716 92 L728 132 L712 150 Z" fill="#8E9CA5" {STK} stroke-width="1.5"></path>
{windows(512, 700, [104, 120])}
{bridge(540, 56, 156, 36, '#8E9CA5')}
<path d="M618 52 L622 12 M630 52 L622 12" stroke="#0B2233" stroke-width="2.4"></path>{radar(622, 16, 40)}{dome(600, 46, 7)}
<path d="M604 22 H640" stroke="#0B2233" stroke-width="2"></path>
<rect x="766" y="116" width="44" height="14" rx="4" fill="#6F7F89" {STK} stroke-width="1.2"></rect><rect x="782" y="108" width="40" height="5" fill="#4A5A66"></rect>
<path d="M800 118 L846 108" stroke="#0B2233" stroke-width="4"></path>
<rect x="760" y="128" width="56" height="4" fill="#4A5A66"></rect>
{pvessel(226, 124, 70, 30, '#E8E2D4')}
{rib(330, 122, 58)}
<path d="M92 150 L110 88 L132 150 M110 88 L170 96" fill="none" stroke="#E2B13C" stroke-width="5" stroke-linejoin="round"></path>
<path d="M170 96 V118" stroke="#0B2233" stroke-width="1.2"></path>
<g><rect x="148" y="118" width="44" height="22" rx="6" fill="#E2B13C" {STK} stroke-width="1.2"></rect>
<rect x="152" y="140" width="36" height="8" fill="#4A5A66"></rect><circle cx="158" cy="130" r="4" fill="#0B2233"></circle><rect x="192" y="124" width="8" height="10" fill="#8E9CA5" {STK} stroke-width=".8"></rect></g>
{rails(200, 470, 150, 8)}
<rect x="816" y="268" width="8" height="26" fill="#4A5A66"></rect><ellipse cx="820" cy="300" rx="26" ry="9" fill="#E9E4D6" {STK} stroke-width="1.2"></ellipse>
<path d="M800 300 Q820 290 840 300" fill="none" stroke="#8E9CA5" stroke-width="1"></path>
{stunnel(900, 244)}
{prop(150, 262, .7)}{rudder(98, 238, 32)}
'''
    side = sea(masked(k, W, d, body), W, stern=58, bow=952)
    FLAGS['minehunter'] = (70, 150)
    SPROPS['minehunter'] = blades(150, 262, .7)
    parts = [
        ('Composite hull', 3, 560, 156, 70, 40, 'The hull is glass fibre in resin, not steel. It is not magnetic, so it does not set off magnetic mines, and it takes the shock of an underwater blast well.'),
        ('Bridge', 13, 536, 52, 164, 40, 'The bridge, where the ship is steered slowly and exactly along the search lanes.'),
        ('Operations room', 7, 488, 92, 230, 58, 'Below the bridge, the team watches the sonar picture and plans how to deal with each mine.', [600, 126]),
        ('Mast with radar', 13, 596, 8, 56, 44, 'Radar and antennas on a light mast. Even the fittings are chosen to be as non-magnetic as possible.', [640, 32]),
        ('Minehunting sonar', 6, 790, 268, 60, 42, 'A sonar that is lowered below the hull. It searches the water and seabed ahead for objects shaped like mines.', [790, 300]),
        ('Mine disposal vehicle', 10, 146, 116, 56, 34, 'A small remotely operated underwater vehicle with a camera. It goes down to look at a contact and places a charge next to a mine.'),
        ('Launch crane', 10, 88, 84, 86, 66, 'An A-frame and crane that lift the underwater vehicles and the divers’ boat over the side.', [110, 112]),
        ('Gun', 14, 760, 104, 90, 30, 'A small gun on the foredeck, used to sink mines that come to the surface and for self-defence.', [800, 118]),
        ('Recompression chamber', 7, 222, 118, 80, 36, 'A pressure chamber for the clearance divers. A diver who rises too fast is treated here.'),
        ('Diving boat', 15, 326, 116, 66, 32, 'A rigid inflatable boat that takes clearance divers to a mine.'),
        ('Degaussing cables', 6, 78, 198, 852, 16, 'Electric cables all round the hull. Their current cancels the ship’s own magnetic field, so mines that react to magnetism stay quiet.', [700, 206]),
        ('Low-magnetic engines', 11, 270, 210, 250, 58, 'Diesels built largely from non-magnetic metals and set on soft mounts, so the ship is quiet as well as non-magnetic.'),
        ('Propeller', 12, 134, 242, 32, 40, P),
        ('Rudder', 12, 96, 226, 30, 46, R),
        ('Bow thruster', 12, 888, 232, 24, 24, T),
    ]

    def end(face):
        fr = face == 'front'
        v, g = std('mhn', face, wl=232, half=92, yd=176, yk=290, bilge=26, dr=20, flare=4, aft=True, hw=150, tiers=2, th=28, hb=176, whw=160, wing=86, whh=30,
                   fun=None, cross=40, bulb=None, thr=((248, 76),), anch=(200, 56), props=((-40, 270, 18), (40, 270, 18)), rudders=((-40, 246, 280, 8), (40, 246, 280, 8)),
                   top='#6F7F89', bottom='#5A4A42')
        v.parts[:-1] = [x.replace('fill="#F3F0E8"', 'fill="#B5BEC4"') for x in v.parts[:-1]]
        if fr:
            v.add(f'<rect x="{CX-12}" y="148" width="24" height="16" rx="4" fill="#6F7F89" {ek.S} stroke-width="1"></rect><path d="M{CX} 152 V140" stroke="{N}" stroke-width="4"></path>'
                  f'<rect x="{CX-4}" y="290" width="8" height="12" fill="#4A5A66"></rect><ellipse cx="{CX}" cy="308" rx="16" ry="10" fill="#E9E4D6" {ek.S} stroke-width="1.2"></ellipse>')
            S_(v, (2, CX - 80, 66, 160, 34, [CX - 60, 82]), (3, CX - 75, 120, 150, 56, [CX + 50, 150]), (4, CX - 40, 34, 80, 34, [CX + 52, 40]),
               (8, CX - 14, 138, 28, 28, [CX - 30, 150]), (5, CX - 20, 290, 40, 30, [CX + 40, 310]), (15, CX - 76, 240, 152, 16, [CX - 60, 248]))
        else:
            v.add(f'<path d="M{CX-70} 176 L{CX-40} 112 L{CX+40} 112 L{CX+70} 176" fill="none" stroke="#E2B13C" stroke-width="6" stroke-linejoin="round"></path>'
                  f'<rect x="{CX-22}" y="130" width="44" height="22" rx="6" fill="#E2B13C" {ek.S} stroke-width="1.2"></rect>')
            S_(v, (2, CX - 80, 66, 160, 34, [CX - 60, 82]), (3, CX - 75, 120, 150, 56, [CX + 90, 130]), (4, CX - 40, 34, 80, 34, [CX + 52, 40]),
               (7, CX - 74, 108, 148, 68, [CX - 64, 140]), (6, CX - 24, 128, 48, 26, [CX, 140]), (13, CX - 60, 252, 120, 36, [CX + 70, 270]), (14, CX - 46, 246, 12, 36, [CX - 40, 300]))
        return v

    def top():
        v = Top('mhnT', side_list(parts))
        hb = 84
        v.hull(60, 958, hb, bow='ship', stern='transom')
        v.add(f'<path d="M{70} {C-hb+8} H930 M70 {C+hb-8} H930" stroke="#E2B13C" stroke-width="2" stroke-dasharray="7 5"></path>')
        v.spot(11, 70, C + hb - 14, 600, 12, dot=[700, C + hb - 8])
        v.house(488, 230, 66, 3, tiers=2, fill='#B5BEC4', roof='#C5CDD1', dot=[600, C + 40])
        v.rect(536, C - 44, 164, 88, '#D0D6D9', 2, dot=[650, C - 20])
        v.radar(622, C, 40, 4, dot=[622, C])
        v.circ(782, C, 12, '#6F7F89', 8, dot=[782, C])
        v.line(f'M782 {C} L840 {C}', N, 4)
        v.rect(222, C - 30, 72, 34, '#E8E2D4', 9, rx=14, dot=[258, C - 13])
        v.rect(326, C + 18, 62, 32, tk.ORANGE, 10, rx=12, dot=[357, C + 34])
        v.rect(146, C - 16, 46, 32, tk.YELLOW, 6, rx=6, dot=[169, C])
        v.line(f'M100 {C-60} L118 {C} L100 {C+60}', tk.YELLOW, 5)
        v.spot(7, 92, C - 64, 40, 128, dot=[108, C + 46])
        v.chidden(270, 250, 50, 12, dot=[440, C - 30])
        v.hidden(794, C - 16, 52, 32, 5, dot=[820, C - 34], shape='round')
        v.tunnel(900, 30, 15, dot=[900, C + 40])
        v.rect(560, C - hb + 2, 70, 14, '#E8D9A8', 1, dot=[595, C - hb + 9])
        v.rudder(96, 30, n=14, dot=[104, C + 34])
        v.prop(150, n=13, r=13, dot=[150, C - 34])
        return v

    ship('minehunter', 'work', 'Minehunter', 'Mine countermeasures vessel (minehunter)', 'Navy ships',
         'A small navy ship that finds and destroys sea mines left in shipping lanes. Its hull is made of glass fibre composite, not steel, so it does not trigger magnetic mines. Sonar finds the mines, then an underwater robot or divers deal with them.',
         [['Length', 'about 50 to 60 m'], ['Hull', 'glass fibre composite (GRP), non-magnetic'], ['Speed while hunting', 'a few knots']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ coaster
def coaster():
    k, W = 'cst', 240
    d = ('M46 140 L862 140 L880 112 L944 110 Q956 160 958 200 Q960 240 946 262 Q920 290 862 292 '
         'L142 292 Q102 290 90 272 L52 248 Q42 212 46 140 Z')
    covers = ''.join(f'<rect x="{204 + i * 79.75:.1f}" y="124" width="77" height="10" fill="#2F6E92" {STK} stroke-width="1.2"></rect>' for i in range(8) if i != 4)
    coils = ''.join(f'<circle cx="{x}" cy="262" r="16" fill="#8E9CA5" {STK} stroke-width="1.2"></circle><circle cx="{x}" cy="262" r="6" fill="#EDE6D6" {STK} stroke-width=".8"></circle>' for x in range(222, 420, 36))
    timber = ''.join(f'<rect x="{x}" y="{y}" width="92" height="22" fill="#C9A06A" {STK} stroke-width="1"></rect><path d="M{x+4} {y+11} H{x+88}" stroke="#8A6A3E"></path>'
                     for x in (440, 536, 632, 728) for y in (236, 214, 192) if not (x == 728 and y == 192))
    body = f'''
{hull(k, d, W, top='#2F5468', bottom='#7A2E1F')}
{cut(k, 200, 150, 642, 130)}
<rect x="200" y="276" width="642" height="4" fill="#4A5A66" clip-path="url(#hc{k})"></rect>
{coils}{timber}
<rect x="200" y="132" width="642" height="10" fill="#4A5A66" {STK} stroke-width="1.2"></rect>
{covers}
<rect x="531" y="94" width="77" height="10" fill="#2F6E92" {STK} stroke-width="1.2"></rect>
<path d="M512 132 V80 H628 V132" fill="none" stroke="#E2B13C" stroke-width="7" stroke-linejoin="round"></path>
<path d="M512 132 V80 H628 V132" fill="none" stroke="#0B2233" stroke-width="1" stroke-linejoin="round"></path>
<path d="M546 80 V94 M594 80 V94" stroke="#0B2233" stroke-width="1.4"></path>
<circle cx="512" cy="134" r="4" fill="#0B2233"></circle><circle cx="628" cy="134" r="4" fill="#0B2233"></circle>
{cut(k, 66, 170, 122, 92)}{diesel(78, 192, 96, 52)}
{tbox(56, 96, 134, 44)}{windows(64, 184, [106, 122])}
<rect x="110" y="62" width="18" height="34" fill="#8E9CA5" {STK} stroke-width="1"></rect>
<g stroke="#4A5A66" stroke-width="1"><line x1="110" y1="74" x2="128" y2="74"></line><line x1="110" y1="86" x2="128" y2="86"></line></g>
{bridge(66, 28, 108, 34)}
<path d="M98 24 L102 4" stroke="#0B2233" stroke-width="2.4"></path>{radar(102, 8, 34)}
{funnel(184, 22, 100, 140)}
<path d="M904 110 L904 54 M890 70 H918" stroke="#0B2233" stroke-width="3"></path>
<circle cx="904" cy="110" r="4" fill="#4A5A66"></circle><path d="M904 110 L960 98" stroke="#0B2233" stroke-width="1" stroke-dasharray="3 3"></path>
{windlass(878, 110)}{anchor(934, 136)}
{rails(862, 944, 110, 10)}{rails(46, 196, 140, 8)}
{stunnel(900, 250)}
{prop(126, 264)}{rudder(64, 236, 46)}
'''
    side = sea(masked(k, W, d, body), W, stern=44, bow=950)
    FLAGS['coaster'] = (52, 140)
    SPROPS['coaster'] = blades(126, 264)
    parts = [
        ('Box-shaped hold', 3, 200, 150, 642, 130, 'One long hold with straight sides and no corners to stow around. Coils, timber, containers or grain fit in easily.', [480, 168]),
        ('Steel coils', 3, 204, 244, 210, 36, 'Heavy cargo such as steel coils sits low on the tank top, wedged so it cannot roll.', [300, 230]),
        ('Timber packages', 3, 440, 190, 380, 70, 'Light, bulky cargo such as sawn timber fills the rest of the hold.', [690, 204]),
        ('Pontoon hatch covers', 3, 200, 120, 642, 22, 'Flat steel lids in sections. They are lifted off one by one and stacked to open the hold.', [760, 129]),
        ('Hatch cover gantry', 10, 506, 76, 128, 62, 'A portal crane that runs along the hatch on rails, lifting each hatch cover and carrying it out of the way.', [570, 76]),
        ('Lifting wheelhouse', 13, 62, 24, 116, 72, 'The wheelhouse sits on a hydraulic column. It rises to see over high deck cargo and comes down to pass under bridges on rivers and canals.', [150, 46]),
        ('Accommodation', 7, 56, 96, 134, 44, 'Cabins and mess for a small crew, often only five or six people.', [80, 118]),
        ('Funnel', 11, 184, 96, 24, 44, 'A low funnel that can fold down, like the mast, for low bridges.', [196, 112]),
        ('Folding mast', 13, 886, 50, 36, 60, 'The forward mast with the masthead light. It folds back on a hinge when the ship goes inland.', [904, 64]),
        ('Windlass and anchor', 10, 874, 96, 72, 54, 'The windlass hoists the anchor chain. The anchor sits in its pocket in the bow.', [930, 148]),
        ('Engine room', 11, 66, 170, 122, 92, 'One diesel engine turns the propeller through a gearbox.'),
        ('Propeller', 12, 112, 236, 30, 56, P),
        ('Rudder', 12, 62, 222, 28, 60, R),
        ('Bow thruster', 12, 888, 238, 24, 24, T),
    ]

    def end(face):
        fr = face == 'front'
        hatch = lambda g: (f'<rect x="{CX-90}" y="126" width="180" height="16" fill="#4A5A66" {ek.S} stroke-width="1"></rect>'
                           f'<rect x="{CX-86}" y="114" width="172" height="12" fill="#2F6E92" {ek.S} stroke-width="1.2"></rect>'
                           f'<path d="M{CX-104} 142 V82 H{CX+104} V142" fill="none" stroke="#E2B13C" stroke-width="7"></path>')
        v, g = std('cst', face, wl=240, half=110, yd=142, yk=298, bilge=16, aft=True, hw=150, tiers=2, th=22, hb=142, whw=120, wing=64, whh=34,
                   fun=(22, 36, '#B8441A'), fun_dx=50, cross=None, bulb=None, thr=((250, 100),), anch=(170, 70), props=((0, 268, 26),), rudders=((0, 238, 296, 10),),
                   top='#2F5468', cargo=hatch)
        v.add(f'<rect x="{CX-9}" y="68" width="18" height="30" fill="#8E9CA5" {ek.S} stroke-width="1"></rect>' if not fr else '')
        if fr:
            v.add(f'<path d="M{CX} 112 V54 M{CX-14} 70 H{CX+14}" stroke="{N}" stroke-width="3"></path>')
            S_(v, (4, CX - 88, 112, 176, 16, [CX - 70, 120]), (5, CX - 106, 78, 212, 64, [CX + 80, 92]), (6, CX - 60, 24, 120, 74, [CX - 40, 40]),
               (9, CX - 16, 50, 32, 60, [CX + 24, 64]), (10, CX - 80, 156, 160, 30, [CX - 70, 170]), (14, CX - 100, 242, 200, 18, [CX + 60, 250]))
        else:
            S_(v, (6, CX - 60, 24, 120, 74, [CX - 40, 40]), (7, CX - 75, 98, 150, 44, [CX + 50, 118]), (8, CX + 38, 62, 26, 36, [CX + 76, 70]),
               (12, CX - 26, 242, 52, 52, [CX - 40, 268]), (13, CX - 5, 238, 10, 58, [CX + 30, 290]))
        return v

    def top():
        v = Top('cstT', side_list(parts))
        hb = 88
        v.hull(46, 958, hb, bow='blunt', stern='transom')
        v.rect(200, C - 70, 642, 140, '#4A5A66', None)
        for i in range(8):
            if i != 4:
                v.rect(204 + i * 79.75, C - 64, 77, 128, '#2F6E92', None)
        v.spot(4, 200, C - 70, 300, 140, dot=[360, C])
        v.rect(531, C - 64, 77, 128, '#2F6E92', None, extra=' opacity=".9"')
        v.add(f'<rect x="506" y="{C-84}" width="128" height="10" fill="{tk.YELLOW}" {tk.S(1.2)}></rect><rect x="506" y="{C+74}" width="128" height="10" fill="{tk.YELLOW}" {tk.S(1.2)}></rect>'
              f'<rect x="512" y="{C-84}" width="10" height="168" fill="{tk.YELLOW}" {tk.S(1.2)}></rect><rect x="618" y="{C-84}" width="10" height="168" fill="{tk.YELLOW}" {tk.S(1.2)}></rect>')
        v.spot(5, 506, C - 86, 128, 172, dot=[570, C - 79])
        v.spot(1, 700, C - 70, 140, 140, dot=[780, C])
        v.house(56, 134, 64, 7, tiers=2, dot=[80, C + 40], wings=None)
        v.rect(66, C - 44, 108, 88, tk.ROOF, 6, dot=[150, C - 20])
        v.funnel(184, 22, 12, 8, dot=[195, C + 60])
        v.radar(102, C + 20, 34, None)
        v.circ(904, C, 5, tk.GREY, 9, dot=[904, C])
        v.winch(878, 30, 14, 10, cy=C + 40, dot=[893, C + 40])
        v.chidden(66, 122, 40, 11, dot=[127, C - 60])
        v.tunnel(900, 30, 14, dot=[930, C - 30])
        stern_gear = (v.rudder(62, 28, n=13, dot=[70, C + 30]), v.prop(126, n=12, r=14, dot=[126, C + 40]))
        return v

    ship('coaster', 'cargo', 'Coaster', 'Short-sea general cargo ship (coaster)', 'Short-sea shipping',
         'The workhorse of European coasts and rivers. One long box-shaped hold takes steel, timber, grain or containers. Many coasters can sail far up the big rivers, so the wheelhouse, the mast and the funnel come down for low bridges.',
         [['Length', 'about 80 to 110 m'], ['Cargo', '3,000 to 6,000 t'], ['Crew', 'often only 5 to 8']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ tall ship (barque)
def tallship():
    k, W = 'tal', 246
    d = ('M70 192 L132 184 L856 184 L912 172 Q926 206 916 236 Q900 286 820 292 L244 294 Q172 292 140 278 L98 252 Q78 232 70 192 Z')
    SAIL, LINE = '#F6F1E4', '#6B5B45'
    masts = {'fore': 740, 'main': 520}
    o = []
    # square sails on fore and main: five yards each, sails curve forward a little
    yards = [(40, 70), (66, 86), (94, 104), (124, 120), (156, 136)]
    for mx in masts.values():
        for i, (y, hw) in enumerate(yards):
            y2 = yards[i + 1][0] if i + 1 < len(yards) else 178
            hw2 = yards[i + 1][1] if i + 1 < len(yards) else 140
            if i == 4:
                y2, hw2 = 176, 140
            o.append(f'<path d="M{mx-hw} {y+3} H{mx+hw} Q{mx+hw2+6} {(y+y2)/2} {mx+hw2-2} {y2-2} H{mx-hw2+2} Q{mx-hw2+8} {(y+y2)/2} {mx-hw} {y+3} Z" fill="{SAIL}" stroke="{LINE}" stroke-width="1"></path>')
            o.append(f'<path d="M{mx-hw*.5} {y+6} Q{mx-hw*.45} {(y+y2)/2} {mx-hw2*.5} {y2-4} M{mx+hw*.5} {y+6} Q{mx+hw*.55} {(y+y2)/2} {mx+hw2*.5} {y2-4}" fill="none" stroke="{LINE}" stroke-opacity=".35" stroke-width="1"></path>')
        for y, hw in yards:
            o.append(f'<rect x="{mx-hw-4}" y="{y}" width="{2*hw+8}" height="4" rx="2" fill="#5A4632" {STK} stroke-width=".6"></rect>')
    sails = ''.join(o)
    shrouds = ''
    for mx in (300, 520, 740):
        shrouds += f'<path d="M{mx} 112 L{mx-34} 184 M{mx} 112 L{mx-20} 184 M{mx} 112 L{mx-6} 184" stroke="#2B2A28" stroke-width="1.2"></path>'
        shrouds += ''.join(f'<path d="M{mx-6-28*(y-112)/72:.1f} {y} H{mx-6*(y-112)/72:.1f}" stroke="#2B2A28" stroke-width=".6"></path>' for y in range(122, 184, 8))
    body = f'''
<path d="M300 14 L300 184 M520 10 L520 184 M740 12 L740 184" stroke="#5A4632" stroke-width="7"></path>
<path d="M300 14 L520 10 L740 12 L986 140" fill="none" stroke="#2B2A28" stroke-width="1.2"></path>
<polygon points="752,40 978,142 864,170" fill="{SAIL}" stroke="{LINE}" stroke-width="1"></polygon>
<polygon points="752,72 958,150 850,176" fill="{SAIL}" stroke="{LINE}" stroke-width="1"></polygon>
<polygon points="300,46 300,172 140,172 176,58" fill="{SAIL}" stroke="{LINE}" stroke-width="1"></polygon>
<path d="M300 50 L172 60 M300 174 L134 174" stroke="#5A4632" stroke-width="4"></path>
<polygon points="304,40 304,120 500,120" fill="{SAIL}" stroke="{LINE}" stroke-width="1"></polygon>
{sails}
<rect x="508" y="112" width="24" height="5" fill="#3B2E20"></rect><rect x="728" y="116" width="24" height="5" fill="#3B2E20"></rect><rect x="290" y="112" width="20" height="5" fill="#3B2E20"></rect>
<path d="M880 176 L996 140" stroke="#5A4632" stroke-width="6" stroke-linecap="round"></path>
{hull(k, d, W, top='#1E1E1E', bottom='#7A2E1F', boot='#E9E4D6')}
<path d="M120 196 H900" stroke="#F3F0E8" stroke-width="14" clip-path="url(#hc{k})"></path>
<g fill="#1E1E1E">''' + ''.join(f'<rect x="{x}" y="191" width="10" height="10"></rect>' for x in range(170, 860, 40)) + f'''</g>
{shrouds}
<path d="M896 186 Q918 182 922 196 Q914 210 902 204 Z" fill="#E2B13C" {STK} stroke-width="1"></path>
{tbox(400, 162, 100, 22)}{windows(408, 496, [170])}
{tbox(600, 166, 80, 18)}
<circle cx="112" cy="168" r="10" fill="none" stroke="#8A6A3E" stroke-width="2.4"></circle><path d="M112 156 V180 M100 168 H124 M104 160 L120 176 M120 160 L104 176" stroke="#8A6A3E" stroke-width="1.4"></path>
<rect x="108" y="176" width="8" height="10" fill="#5A4632"></rect>
{lifeboat2(170, 150, 60, True)}
{rails(80, 900, 184, 8)}
{cut(k, 200, 222, 140, 54)}{diesel(212, 228, 110, 40)}
{anchor(880, 204)}
{prop(162, 270, .7)}{rudder(104, 246, 34)}
'''
    side = sea(masked(k, W, d, body), W, stern=70, bow=918)
    FLAGS['tallship'] = (80, 184)
    SPROPS['tallship'] = blades(162, 270, .7)
    parts = [
        ('Foremast', 9, 734, 12, 12, 172, 'The mast nearest the bow. Like the mainmast it carries square sails on yards.', [740, 26]),
        ('Mainmast', 9, 514, 10, 12, 174, 'The tallest mast, in the middle. On a big training ship it rises about 50 m above the deck.', [520, 22]),
        ('Mizzenmast', 9, 294, 14, 12, 170, 'The aftermost mast. On a barque it carries only fore-and-aft sails.', [300, 28]),
        ('Square sails', 9, 600, 120, 120, 56, 'Four-sided sails hung from the yards across the ship. They drive the ship best with the wind from behind or from the side.', [660, 150]),
        ('Yards', 9, 444, 40, 152, 8, 'The spars across the masts that the square sails hang from. The crew braces them round to the wind with ropes.', [450, 44]),
        ('Headsails', 9, 752, 40, 226, 136, 'Triangular sails set on the stays between the foremast and the bowsprit. They help the ship turn and point closer to the wind.', [900, 150]),
        ('Bowsprit', 10, 880, 132, 116, 46, 'The spar sticking out over the bow. The stays of the foremast and the headsails are fixed to it.', [976, 150]),
        ('Spanker', 9, 136, 46, 166, 130, 'The big fore-and-aft sail behind the mizzenmast, set on a gaff above and a boom below. It helps steer the ship.', [190, 96]),
        ('Shrouds and ratlines', 10, 280, 112, 26, 72, 'Ropes that hold each mast up from the sides. The small rungs between them are ratlines: the crew climbs them to go aloft.', [290, 160]),
        ('Mast top', 9, 504, 108, 32, 12, 'A platform part way up each mast, where the crew can stand and rest while working on the sails.', [536, 104]),
        ('Figurehead', 14, 894, 180, 32, 30, 'A carved figure under the bowsprit. Sailors once believed it protected the ship.', [912, 214]),
        ('Deckhouse', 7, 400, 162, 100, 22, 'Mess rooms and the galley on deck. The trainees sleep below deck in bunks.', [450, 172]),
        ('Ship’s wheel', 13, 100, 156, 26, 30, 'The big wooden wheel at the stern. Two people may be needed to steer in a gale.', [112, 168]),
        ('Auxiliary engine', 11, 200, 222, 140, 54, 'A diesel engine for harbours, calms and narrow waters. At sea the ship sails.'),
        ('Ship’s boat', 15, 166, 140, 70, 36, 'A boat on davits for going ashore and for rescue.', [220, 140]),
        ('Propeller', 12, 148, 252, 28, 38, P),
        ('Rudder', 12, 102, 232, 28, 50, R),
    ]

    def end(face):
        fr = face == 'front'
        v = ek.View('tal' + ('F' if fr else 'R'), face, 246)
        half, yd, yk = 96, 184, 300
        dd = f'M{CX-half} {yd} V240 C{CX-half} 278 {CX-44} 292 {CX} {yk} C{CX+44} 292 {CX+half} 278 {CX+half} 240 V{yd} Z'
        v.hull_d = dd
        rig = ''
        YD = [(40, 70), (66, 86), (94, 104), (124, 120), (156, 136)]
        for (y, hw), (y2, h2) in zip(YD, YD[1:] + [(182, 134)]):
            rig += f'<path d="M{CX-hw} {y+3} H{CX+hw} Q{CX+(hw+h2)/2+5:g} {(y+y2)/2+4:g} {CX+h2-4} {y2-2} Q{CX} {y2-12} {CX-h2+4} {y2-2} Q{CX-(hw+h2)/2-5:g} {(y+y2)/2+4:g} {CX-hw} {y+3} Z" fill="url(#tls)" stroke="#6B5B45" stroke-width=".8"></path>'
            rig += f'<rect x="{CX-hw-4}" y="{y}" width="{2*hw+8}" height="4" rx="2" fill="#5A4632"></rect>'
        grad = '<defs><linearGradient id="tls" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#DDD4BD"></stop><stop offset=".3" stop-color="#FBF7EC"></stop><stop offset=".7" stop-color="#F6F1E4"></stop><stop offset="1" stop-color="#D3C9B0"></stop></linearGradient></defs>'
        mast = f'<path d="M{CX} 8 V184" stroke="#5A4632" stroke-width="8"></path>'
        v.add(grad + (mast + rig if fr else rig + mast) +   # the sails hang before the mast
              f'<path d="M{CX} 112 L{CX-96} 184 M{CX} 112 L{CX+96} 184 M{CX} 112 L{CX-80} 184 M{CX} 112 L{CX+80} 184" stroke="#2B2A28" stroke-width="1.2"></path>'
              + ''.join(f'<path d="M{CX-96*(y-112)/72:.1f} {y} H{CX-80*(y-112)/72:.1f} M{CX+80*(y-112)/72:.1f} {y} H{CX+96*(y-112)/72:.1f}" stroke="#2B2A28" stroke-width=".6"></path>' for y in range(124, 184, 10))
              + f'<rect x="{CX-16}" y="108" width="32" height="5" fill="#3B2E20"></rect>')
        v.add(ek.hull(v, CX, yd, yk, half, 30, dr=40, top='#1E1E1E', bottom='#7A2E1F', strake=False))
        v.add(f'<path d="M{CX-half} 196 H{CX+half}" stroke="#F3F0E8" stroke-width="12" clip-path="url(#hc{v.k})"></path>')
        v.add(ek.rail(CX - half + 4, CX + half - 4, yd, 8))
        if fr:
            v.add(f'<path d="M{CX} 176 L{CX} 150" stroke="#5A4632" stroke-width="10" stroke-linecap="round"></path>'
                  f'<path d="M{CX-10} 186 Q{CX} 176 {CX+10} 186 Q{CX+8} 206 {CX} 210 Q{CX-8} 206 {CX-10} 186 Z" fill="#E2B13C" {ek.S} stroke-width="1"></path>'
                  + ek.anchor(CX - 60, 206, 1) + ek.anchor(CX + 60, 206, 1, flip=True) + ek.foam_bow(CX, 246, half))
            S_(v, (1, CX - 5, 8, 10, 176, [CX + 16, 22]), (4, CX - 140, 124, 280, 52, [CX - 110, 160]), (5, CX - 70, 38, 140, 8, [CX + 90, 42]),
               (7, CX - 8, 146, 16, 34, [CX + 24, 154]), (11, CX - 12, 184, 24, 28, [CX - 30, 200]), (9, CX + 60, 140, 40, 44, [CX + 110, 176]), (10, CX - 16, 104, 32, 12, [CX - 34, 108]))
        else:
            v.add(ek.transom(CX, yd, 230, half))
            v.add(f'<circle cx="{CX}" cy="170" r="10" fill="none" stroke="#8A6A3E" stroke-width="2.4"></circle><path d="M{CX-10} 170 H{CX+10}" stroke="#8A6A3E" stroke-width="2"></path>')
            v.add(ek.prop_end(CX, 270, 18) + ek.rudder_end(CX, 244, 300, 9) + ek.foam_stern(CX, 246, half))
            S_(v, (2, CX - 5, 8, 10, 176, [CX + 16, 22]), (4, CX - 140, 124, 280, 52, [CX + 110, 160]), (5, CX - 70, 38, 140, 8, [CX + 90, 42]),
               (13, CX - 12, 158, 24, 24, [CX + 30, 168]), (9, CX - 100, 140, 40, 44, [CX - 120, 176]), (16, CX - 18, 252, 36, 36, [CX - 40, 270]), (17, CX - 5, 244, 10, 56, [CX + 26, 296]))
        v.add(v.sides())
        return v

    def top():
        v = Top('talT', side_list(parts))
        hb = 70
        v.hull(70, 918, hb, bow='ship', stern='round')
        v.line(f'M900 {C} L996 {C}', '#5A4632', 6)
        v.spot(7, 900, C - 8, 96, 16, dot=[966, C])
        for mx, n in ((300, 3), (520, 2), (740, 1)):
            v.circ(mx, C, 6, '#5A4632', n, dot=[mx, C])
        for mx in (520, 740):
            for dy in (-16, 0, 16):
                pass
            v.add(f'<g transform="rotate(-18 {mx} {C})"><rect x="{mx-5}" y="{C-138}" width="10" height="276" rx="4" fill="#5A4632"></rect>'
                  f'<path d="M{mx+5} {C-130} Q{mx+28} {C} {mx+5} {C+130}" fill="#F6F1E4" fill-opacity=".85" stroke="#6B5B45"></path></g>')
        v.spot(5, 470, C - 130, 40, 50, dot=[492, C - 95])
        v.spot(4, 750, C + 20, 40, 60, dot=[772, C + 50])
        v.add(f'<path d="M300 {C} L150 {C+40}" stroke="#5A4632" stroke-width="5"></path><path d="M300 {C} Q240 {C+40} 150 {C+40}" fill="#F6F1E4" fill-opacity=".85" stroke="#6B5B45"></path>')
        v.spot(8, 150, C + 4, 150, 40, dot=[200, C + 40])
        v.add(f'<path d="M740 {C} L990 {C+4}" stroke="#6B5B45" stroke-width="1"></path><path d="M752 {C} Q870 {C+18} 980 {C+3}" fill="#F6F1E4" fill-opacity=".85" stroke="#6B5B45"></path>')
        v.spot(6, 752, C, 228, 18, dot=[860, C + 30])
        for mx in (300, 520, 740):
            v.add(f'<path d="M{mx-30} {C-hb+4} L{mx} {C} L{mx-30} {C+hb-4}" fill="none" stroke="#2B2A28" stroke-width="1.2"></path>')
        v.spot(9, 270, C - hb + 4, 30, 20, dot=[284, C - hb + 18])
        v.rect(400, C - 30, 100, 60, tk.WOOD, 12, dot=[450, C])
        v.rect(600, C - 24, 80, 48, tk.WOOD, None)
        v.circ(112, C, 9, '#8A6A3E', 13, dot=[112, C])
        v.rect(170, C - hb - 14, 60, 22, tk.ORANGE, 15, rx=9, dot=[200, C - hb - 3])
        v.chidden(200, 140, 40, 14, dot=[300, C - 40])
        v.add(f'<path d="M906 {C-6} Q918 {C} 906 {C+6}" fill="{tk.YELLOW}"></path>')
        v.spot(11, 896, C - 10, 24, 20, dot=[906, C - 34])
        v.rudder(102, 26, n=17, dot=[90, C + 30])
        v.prop(162, n=16, r=12, dot=[162, C + 52])
        return v

    ship('tallship', 'pass', 'Tall ship', 'Sail training ship (barque)', 'Sailing ships',
         'A big square-rigged sailing ship, used today to train young sailors and cadets. On a barque the front two masts carry square sails on yards and the back mast carries fore-and-aft sails. The trainees climb the rigging to set and take in the sails.',
         [['Length', 'about 60 to 110 m'], ['Sails', 'over 20 sails, about 2,000 to 3,000 m²'], ['Crew', 'a small permanent crew plus up to about 100 trainees']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ diving support vessel
def dsv():
    k, W = 'dsv', 236
    d = ('M48 158 L600 158 L612 124 L930 124 Q956 152 962 198 Q968 232 952 256 Q982 266 962 286 Q926 296 866 294 '
         'L132 294 Q98 292 84 276 L54 254 Q46 230 48 158 Z')
    body = f'''
{hull(k, d, W, top='#E9E4D6', bottom='#7A2E1F', boot='#1C3A4F')}
<path d="M48 166 H612" stroke="#1C3A4F" stroke-width="10" clip-path="url(#hc{k})"></path>
<g clip-path="url(#hc{k})"><rect x="356" y="158" width="44" height="140" fill="#4F7A90"></rect></g>
<rect x="356" y="158" width="44" height="140" fill="none" stroke="#0B2233" stroke-width="1.5" stroke-dasharray="5 4" clip-path="url(#hc{k})"></rect>
<path d="M360 158 L366 56 H390 L396 158 M362 120 H394 M364 88 H392" fill="none" stroke="#0B2233" stroke-width="3"></path>
<rect x="356" y="48" width="44" height="10" fill="#E2B13C" {STK} stroke-width="1.2"></rect>
<line x1="378" y1="58" x2="378" y2="214" stroke="#0B2233" stroke-width="1.4"></line>
<circle cx="378" cy="226" r="13" fill="#E2B13C" {STK} stroke-width="1.4"></circle><rect x="371" y="236" width="14" height="6" fill="#4A5A66"></rect><circle cx="374" cy="222" r="3" fill="#1C3A4F"></circle>
<rect x="420" y="96" width="176" height="62" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
{cut(k, 426, 104, 164, 50)}
{pvessel(432, 112, 70, 30, '#E2B13C')}{pvessel(512, 112, 70, 30, '#E2B13C')}
<path d="M502 124 H512 M404 128 H432" stroke="#4A5A66" stroke-width="4"></path>
{lifeboat2(450, 66, 64, False)}
<rect x="450" y="90" width="64" height="6" fill="#4A5A66"></rect>
<rect x="126" y="122" width="34" height="36" fill="#4A5A66" {STK} stroke-width="1.2"></rect>
<rect x="114" y="104" width="58" height="22" fill="#E2B13C" {STK} stroke-width="1.5"></rect><rect x="150" y="108" width="14" height="10" fill="#1C3A4F"></rect>
<path d="M140 112 L330 30" stroke="#0B2233" stroke-width="9" stroke-linecap="round"></path><path d="M140 112 L330 30" stroke="#E2B13C" stroke-width="5" stroke-linecap="round"></path>
<line x1="330" y1="30" x2="330" y2="96" stroke="#4A5A66" stroke-width="1.5"></line><path d="M326 96 h8 l-4 8 Z" fill="#4A5A66"></path>
<rect x="218" y="134" width="44" height="24" rx="4" fill="#E2B13C" {STK} stroke-width="1.2"></rect><rect x="222" y="140" width="12" height="8" fill="#1C3A4F"></rect>
<path d="M262 146 Q290 150 300 158" fill="none" stroke="#0B2233" stroke-width="1.4"></path>
<path d="M612 124 L612 64 L870 64 L900 124 Z" fill="#F3F0E8" {STK} stroke-width="1.6"></path>
{windows(624, 870, [76, 94, 110])}
{bridge(636, 30, 190, 34)}
<line x1="720" y1="26" x2="720" y2="6" stroke="#0B2233" stroke-width="2.6"></line>{radar(720, 10, 40)}
<path d="M840 64 L860 52 H966 L940 64 Z" fill="#4A5A66"></path>
<rect x="830" y="46" width="136" height="7" fill="#5E7F6A" {STK} stroke-width="1"></rect>
<path d="M848 64 L870 53 M930 64 L950 53" stroke="#4A5A66" stroke-width="3"></path>
{cut(k, 620, 200, 190, 80)}{genset(628, 214, 84, 52)}{genset(718, 214, 84, 52)}
{rails(48, 356, 158, 8)}
{stunnel(872, 266)}{stunnel(900, 266)}
<g>''' + ''.join(f'<rect x="{x-4}" y="280" width="8" height="16" fill="#4A5A66"></rect><ellipse cx="{x}" cy="304" rx="20" ry="8" fill="#8E9CA5" {STK} stroke-width="1.2"></ellipse>' for x in (110, 172)) + f'''</g>
{prop(134, 304, .55)}{prop(196, 304, .55)}
'''
    side = sea(masked(k, W, d, body), W, stern=46, bow=962)
    FLAGS['dsv'] = (58, 158)
    SPROPS['dsv'] = blades(134, 304, .55) + blades(196, 304, .55)
    parts = [
        ('Saturation chambers', 7, 426, 104, 164, 50, 'Pressure chambers where the divers live for up to four weeks at the same pressure as the seabed they work on, so they need to decompress only once, at the end.'),
        ('Diving bell', 6, 362, 210, 32, 34, 'The bell takes three divers from the chambers down to the work site and back, still under pressure.', [404, 228]),
        ('Moon pool', 6, 356, 160, 44, 136, 'A shaft open to the sea right through the middle of the ship, where the ship moves least. The bell goes down through it.', [378, 280]),
        ('Bell launch tower', 10, 356, 46, 44, 112, 'The tower and winches that lower and raise the bell on its main wire, with guide wires to stop it spinning.', [378, 38]),
        ('Hyperbaric lifeboat', 15, 446, 62, 72, 32, 'A lifeboat with a pressure chamber inside. If the ship must be abandoned, the divers escape without leaving pressure.', [482, 70]),
        ('Offshore crane', 10, 112, 26, 222, 132, 'A large crane with motion compensation, for lowering equipment to the seabed.', [240, 70]),
        ('Work-class ROV', 10, 214, 130, 50, 28, 'A remotely operated underwater vehicle that watches over the divers and does the deeper jobs.', [238, 146]),
        ('Helideck', 15, 830, 40, 136, 24, 'A landing deck over the bow for crew-change helicopters.', [900, 44]),
        ('Bridge', 13, 632, 26, 198, 40, 'The bridge, with an aft-looking control station for the dynamic positioning system.', [800, 46]),
        ('Accommodation', 7, 612, 64, 270, 60, 'Cabins for the ship’s crew, the dive teams and the client’s engineers, often over 100 people.', [660, 100]),
        ('Diesel-electric engine room', 11, 620, 200, 190, 80, 'Diesel generators make the power for the thrusters. They are split into separate rooms, so one fire or flood cannot stop the ship holding position.'),
        ('Azimuth thrusters', 12, 84, 280, 136, 36, 'Pods that turn all the way round. Holding position exactly is a matter of life and death while divers are down.', [150, 322]),
        ('Bow thrusters', 12, 856, 252, 60, 28, 'Tunnel thrusters at the bow, part of the dynamic positioning system.', [886, 250]),
        ('Mast and position sensors', 13, 698, 0, 44, 26, 'Radar, GPS and the position reference sensors that tell the dynamic positioning system where the ship is.', [720, 14]),
    ]

    def end(face):
        fr = face == 'front'
        v, g = std('dsv', face, wl=236, half=120, yd=170, yk=300, bilge=22, aft=False, hw=210, tiers=3, th=24, hb=170, whw=220, wing=124, whh=32,
                   fun=None, cross=52, bulb=None, thr=((264, 96),), anch=(196, 72), props=(), rudders=(), top='#E9E4D6')
        if fr:
            v.add(f'<rect x="{CX-120}" y="46" width="240" height="8" fill="#5E7F6A" {ek.S} stroke-width="1"></rect><path d="M{CX-100} 54 L{CX-60} 98 M{CX+100} 54 L{CX+60} 98" stroke="#4A5A66" stroke-width="3"></path>')
            S_(v, (8, CX - 120, 42, 240, 14, [CX - 100, 50]), (9, CX - 110, 66, 220, 32, [CX + 80, 80]), (10, CX - 105, 98, 210, 72, [CX + 60, 130]),
               (14, CX - 52, 6, 104, 34, [CX - 44, 18]), (13, CX - 96, 254, 192, 20, [CX + 60, 264]))
        else:
            v.add(f'<path d="M{CX-24} 170 L{CX-18} 70 H{CX+18} L{CX+24} 170" fill="none" stroke="{N}" stroke-width="3"></path><rect x="{CX-24}" y="62" width="48" height="10" fill="#E2B13C" {ek.S} stroke-width="1"></rect>'
                  f'<rect x="{CX-22}" y="170" width="44" height="130" fill="#4F7A90" fill-opacity=".8" stroke="#0B2233" stroke-dasharray="5 4"></rect><circle cx="{CX}" cy="250" r="13" fill="#E2B13C" {ek.S} stroke-width="1.4"></circle>'
                  + ''.join(f'<rect x="{CX+dx-4}" y="296" width="8" height="10" fill="#4A5A66"></rect>' + ek.prop_end(CX + dx, 314, 16) for dx in (-70, 70)))
            S_(v, (9, CX - 110, 66, 220, 32, [CX + 80, 80]), (10, CX - 105, 98, 210, 72, [CX + 60, 130]), (14, CX - 52, 6, 104, 34, [CX - 44, 18]),
               (4, CX - 26, 60, 52, 110, [CX - 40, 150]), (3, CX - 22, 170, 44, 66, [CX + 36, 200]), (2, CX - 14, 237, 28, 26, [CX + 34, 256]), (12, CX - 90, 296, 180, 34, [CX + 130, 300]))
        return v

    def top():
        v = Top('dsvT', side_list(parts))
        hb = 104
        v.hull(48, 962, hb, bow='ship', stern='square', deck='#C9C3B4')
        v.rect(356, C - 22, 44, 44, '#4F7A90', 3, dot=[378, C + 40])
        v.rect(360, C - 14, 36, 28, 'none', 4, extra=' stroke-dasharray="4 3"')
        v.circ(378, C, 10, tk.YELLOW, 2, dot=[378, C - 40])
        v.house(420, 176, 70, 1, tiers=1, front=False, dot=[540, C + 40])
        v.rect(446, C - 90, 72, 26, tk.ORANGE, 5, rx=11, dot=[482, C - 77])
        v.crane(141, C + 50, -30, 220, 6, r=18, w=8, dot=[141, C + 50])
        v.rect(214, C - 60, 50, 30, tk.YELLOW, 7, rx=4, dot=[239, C - 45])
        v.house(612, 270, 92, 10, tiers=3, dot=[660, C + 40], wings=hb - 3)
        v.rect(636, C - 60, 190, 120, tk.ROOF, 9, dot=[700, C - 30])
        v.heli(898, C, 66, 8)
        v.radar(720, C + 30, 40, 14, dot=[740, C + 44])
        v.chidden(620, 190, 50, 11, dot=[715, C - 30])
        v.tunnel(872, 40, 13, dot=[886, C + 76])
        v.tunnel(900, 40, None)
        for y in (C - 50, C + 50):
            v.hidden(116, y - 18, 50, 36, 12 if y < C else None, dot=[141, C - 84], shape='round')
        return v

    ship('dsv', 'off', 'Diving support vessel', 'Diving support vessel (DSV)', 'Offshore construction',
         'A ship that sends divers down to work on pipelines and wellheads on the seabed. The divers live for weeks in pressure chambers on board and travel to the seabed in a diving bell lowered through a moon pool in the middle of the ship, while it holds its position to within a metre.',
         [['Length', 'about 100 to 150 m'], ['Divers', 'saturation diving to about 300 m'], ['Positioning', 'dynamic positioning (DP3)']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ seismic survey vessel
def seismic():
    k, W = 'sei', 236
    d = ('M222 152 L640 152 L652 120 L930 120 Q956 150 962 196 Q968 232 952 256 Q982 266 962 286 Q926 296 866 294 '
         'L300 294 Q266 292 252 278 L228 256 Q218 232 222 152 Z')
    streamers = ''.join(f'<path d="M224 {236+i*2} Q150 {244+i*5} 0 {246+i*6}" fill="none" stroke="#F2C44E" stroke-width="3"></path>' for i in range(4))
    guns = ''.join(f'<rect x="{x}" y="232" width="44" height="9" rx="4.5" fill="#E07B2A" {STK} stroke-width="1"></rect>'
                   + ''.join(f'<rect x="{x+4+j*12}" y="250" width="8" height="8" rx="2" fill="#8E9CA5" {STK} stroke-width=".8"></rect><line x1="{x+8+j*12}" y1="241" x2="{x+8+j*12}" y2="250" stroke="#0B2233" stroke-width=".8"></line>' for j in range(3))
                   for x in (96, 150))
    body = f'''
{streamers}
<path d="M224 238 Q200 236 194 236 M224 240 Q180 236 140 236" fill="none" stroke="#0B2233" stroke-width="1.4"></path>
{guns}
{hull(k, d, W, top='#2F5468', bottom='#7A2E1F')}
<path d="M236 80 H560 V152 H236 Z" fill="#E9E4D6" {STK} stroke-width="1.5"></path>
{cut(k, 244, 86, 310, 66, '#D8D1C0')}
<g>''' + ''.join(f'<circle cx="{x}" cy="118" r="28" fill="#E2B13C" {STK} stroke-width="1.5"></circle><circle cx="{x}" cy="118" r="18" fill="#C9A34E" {STK} stroke-width="1"></circle><circle cx="{x}" cy="118" r="5" fill="#4A5A66"></circle>' for x in (282, 354, 426, 498)) + f'''</g>
<rect x="230" y="74" width="336" height="8" fill="#4A5A66" {STK} stroke-width="1"></rect>
{cut(k, 560, 176, 90, 90)}{pump(570, 196, 30, 50)}{pump(610, 196, 30, 50)}
<path d="M652 120 L652 64 L872 64 L900 120 Z" fill="#F3F0E8" {STK} stroke-width="1.6"></path>
{windows(664, 868, [76, 94, 108])}
{bridge(670, 30, 180, 34)}
<line x1="744" y1="26" x2="744" y2="6" stroke="#0B2233" stroke-width="2.6"></line>{radar(744, 10, 40)}
<path d="M842 64 L862 54 H962 L936 64 Z" fill="#4A5A66"></path>
<rect x="836" y="48" width="128" height="7" fill="#5E7F6A" {STK} stroke-width="1"></rect>
{rib(588, 96, 50)}
{cut(k, 660, 200, 170, 80)}{genset(668, 214, 76, 52)}{genset(750, 214, 76, 52)}
{stunnel(890, 266)}
{prop(290, 264, .8)}{rudder(238, 240, 36)}
'''
    side = sea(masked(k, W, d, body), W, stern=220, bow=962)
    FLAGS['seismic'] = (630, 152)
    SPROPS['seismic'] = blades(290, 264, .8)
    parts = [
        ('Streamers', 6, 0, 234, 214, 30, 'Cables up to 10 km long, full of hydrophones that hear the echoes. A big survey ship tows a dozen or more side by side.', [40, 260]),
        ('Air gun arrays', 6, 92, 228, 106, 34, 'Rows of air guns hung under floats. Every few seconds they release a burst of compressed air, a loud sound that travels down into the rock.', [174, 220]),
        ('Streamer reels', 10, 244, 86, 310, 66, 'Huge drums that hold the streamers. They are wound out at the start of a survey line and back in at the end.', [390, 96]),
        ('Air compressors', 11, 560, 176, 90, 90, 'Powerful compressors that keep the air guns supplied with high-pressure air.', [604, 186]),
        ('Instrument room', 7, 652, 64, 248, 56, 'Geophysicists record and check the data here, day and night, while the ship sails along straight survey lines.', [700, 100]),
        ('Bridge', 13, 666, 26, 188, 40, 'The bridge. The ship sails slowly, at about 5 knots, and turns very wide with its streamers out.', [820, 46]),
        ('Helideck', 15, 836, 44, 128, 20, 'A landing deck over the bow for crew changes during surveys that last for weeks.', [904, 48]),
        ('Mast with radar', 13, 722, 0, 44, 26, 'Radar and the satellite positioning that records where every shot was fired.', [744, 14]),
        ('Workboat', 15, 584, 92, 58, 28, 'A small boat for repairing streamers and air guns out on the water.', [612, 106]),
        ('Engine room', 11, 660, 200, 170, 80, 'Diesel generators for the propulsion and the heavy power needed to tow the whole spread.'),
        ('Propeller', 12, 272, 236, 36, 56, P),
        ('Rudder', 12, 236, 226, 28, 50, R),
        ('Bow thruster', 12, 878, 254, 24, 24, T),
        ('Wide stern', 3, 222, 152, 30, 120, 'The hull gets very wide aft, up to about 40 m, so there is room for many streamer reels side by side.', [236, 200]),
    ]

    def end(face):
        fr = face == 'front'
        v = ek.View('sei' + ('F' if fr else 'R'), face, 236)
        half = 110 if fr else 170
        yd, yk = 160, 300
        v.add(ek.house(CX, 160, 200, 3, 24) + ek.wheelhouse(CX, 88, 200, 30, 114, front=fr) + ek.mast(CX, 54, 20, cross=44))
        if not fr:
            v.add(f'<rect x="{CX-170}" y="94" width="340" height="66" fill="#E9E4D6" {ek.S} stroke-width="1.4"></rect>'
                  + ''.join(f'<rect x="{x-24}" y="102" width="48" height="56" fill="#E2B13C" {ek.S} stroke-width="1.2"></rect><path d="M{x-24} 112 H{x+24} M{x-24} 148 H{x+24}" stroke="#7A5E22"></path>' for x in range(CX - 135, CX + 140, 54)))
        v.add(ek.hull(v, CX, yd, yk, half, 18, top='#2F5468'))
        if fr:
            v.add(f'<rect x="{CX-112}" y="40" width="224" height="8" fill="#5E7F6A" {ek.S} stroke-width="1"></rect>'
                  + ek.bow_face(CX, yd, 236, yk, half) + ek.tunnel(CX, 266, 90, 8) + ek.anchor(CX - 70, 186, 1) + ek.anchor(CX + 70, 186, 1, flip=True) + ek.foam_bow(CX, 236, half))
            S_(v, (6, CX - 100, 58, 200, 30, [CX + 80, 72]), (5, CX - 100, 88, 200, 72, [CX - 70, 120]), (8, CX - 44, 14, 88, 40, [CX - 54, 26]),
               (7, CX - 112, 36, 224, 16, [CX + 104, 42]), (13, CX - 90, 256, 180, 20, [CX + 60, 266]))
        else:
            v.add(ek.transom(CX, yd, 230, half) + ''.join(ek.prop_end(CX + dx, 270, 22) + ek.rudder_end(CX + dx, 240, 298, 9) for dx in (-60, 60)) + ek.foam_stern(CX, 236, half))
            v.add(''.join(f'<path d="M{CX+dx} 232 L{CX+dx*2.6} 300" stroke="#E2B13C" stroke-width="2.4"></path>' for dx in (-135, -81, -27, 27, 81, 135)))
            v.add(''.join(f'<rect x="{CX+dx-20}" y="232" width="40" height="9" rx="4.5" fill="#E07B2A" {ek.S} stroke-width="1"></rect>' for dx in (-40, 40)))
            S_(v, (6, CX - 100, 58, 200, 30, [CX + 80, 72]), (3, CX - 170, 94, 340, 66, [CX - 120, 130]), (14, CX - 170, 160, 340, 70, [CX + 150, 190]),
               (1, CX + 140, 236, 220, 64, [CX + 250, 290]), (2, CX - 60, 228, 120, 16, [CX, 222]), (11, CX - 82, 248, 44, 44, [CX - 110, 280]), (12, CX + 55, 240, 10, 58, [CX + 30, 290]))
        v.add(v.sides())
        return v

    def top():
        v = Top('seiT', side_list(parts))
        v.wakes = []
        hb = 100
        for i, y in enumerate(range(C - 150, C + 151, 30)):
            v.add(f'<path d="M222 {C + (y - C) * .65:.0f} Q120 {C + (y - C) * .85:.0f} 0 {y}" fill="none" stroke="#E2B13C" stroke-width="2"></path>')
        v.spot(1, 0, 66, 150, C + 150 - 66, dot=[60, C + 130])  # starts below the TOP VIEW label
        for y in (C - 30, C + 30):
            v.add(f'<path d="M222 {C} L180 {y}" stroke="#0B2233" stroke-width="1.2"></path>')
            v.rect(130, y - 7, 50, 14, tk.ORANGE, None, rx=7)
        v.spot(2, 126, C - 40, 58, 80, dot=[155, C])
        v.hull(222, 962, hb, bow='ship', stern='square', wake=False, wide=(120, 480, 690))  # wide aft, for the reels
        v.add(f'<path d="M222 {C-hb} L330 {C-hb+0}" stroke="none"></path>')
        v.rect(236, C - 112, 324, 224, '#E9E4D6', None)
        for x in (282, 354, 426, 498):
            for y in (C - 76, C, C + 76):
                v.rect(x - 28, y - 24, 56, 48, tk.YELLOW, None, rx=4)
        v.spot(3, 236, C - 112, 324, 224, dot=[390, C - 76])
        v.spot(14, 222, C - 120, 20, 240, dot=[236, C + 100])
        v.chidden(560, 90, 40, 4, dot=[605, C - 50])
        v.house(652, 248, 86, 5, tiers=3, dot=[700, C + 40], wings=hb - 3)
        v.rect(670, C - 60, 180, 120, tk.ROOF, 6, dot=[760, C - 40])
        v.heli(898, C, 62, 7)
        v.radar(744, C + 20, 40, 8, dot=[790, C + 30])
        v.rect(584, C + 66, 56, 24, tk.ORANGE, 9, rx=10, dot=[612, C + 78])
        v.chidden(660, 170, 50, 10, dot=[745, C + 20])
        v.tunnel(890, 40, 13, dot=[870, C + 80])
        stern = (v.rudder(236, 28, n=12, twin=60, dot=[250, C + 30]), v.prop(290, n=11, r=16, twin=60, dot=[300, C - 30]))
        return v

    ship('seismic', 'work', 'Seismic survey vessel', 'Seismic survey vessel', 'Survey ships',
         'A ship that maps the rock layers deep under the seabed, to find oil, gas or places to store carbon dioxide. It tows air guns that send bursts of sound down into the ground and long cables full of hydrophones that listen for the echoes.',
         [['Streamers', 'up to about 16, each up to 10 km long'], ['Survey speed', 'about 5 knots'], ['Stern', 'very wide, up to about 40 m']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ crew transfer vessel
def ctv():
    k, W = 'ctv', 246
    d = 'M80 196 L880 196 Q930 192 960 164 Q956 226 900 262 L150 268 Q110 268 96 256 L80 196 Z'
    body = f'''
{hull(k, d, W, top='#E07B2A', bottom='#2B2A28', boot='#F3F0E8')}
<path d="M80 204 H930" stroke="#F3F0E8" stroke-width="4" clip-path="url(#hc{k})"></path>
{cut(k, 120, 212, 220, 44)}{diesel(130, 216, 92, 36)}{diesel(232, 216, 92, 36)}
<rect x="380" y="140" width="190" height="56" rx="6" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
{portholes(398, 560, 162, 22, 5)}
<path d="M570 196 L570 112 Q570 104 580 104 L726 104 Q750 106 770 140 L784 196 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<path d="M584 116 H724 Q744 118 760 142 H584 Z" fill="#1C3A4F"></path>
<g stroke="#F3F0E8" stroke-width="3">''' + ''.join(f'<line x1="{x}" y1="116" x2="{x}" y2="142"></line>' for x in range(620, 740, 36)) + f'''</g>
<rect x="590" y="100" width="150" height="5" fill="#4A5A66"></rect>
<line x1="660" y1="98" x2="660" y2="58" stroke="#0B2233" stroke-width="2.6"></line>{radar(660, 66, 40)}{searchlight(712, 94)}{dome(630, 98, 7)}
<rect x="784" y="186" width="120" height="10" fill="#B7A88C" {STK} stroke-width="1"></rect>
{rails(784, 904, 186, 16)}
<path d="M902 186 L918 160 L930 160" fill="none" stroke="#4A5A66" stroke-width="3"></path>
<path d="M948 150 Q972 176 956 226" fill="none" stroke="#0B2233" stroke-width="16" stroke-linecap="round"></path>
<path d="M948 150 Q972 176 956 226" fill="none" stroke="#2B2A28" stroke-width="10" stroke-linecap="round"></path>
<rect x="150" y="160" width="56" height="36" fill="#2F6E92" {STK} stroke-width="1.2"></rect><path d="M154 164 V192 M202 164 V192" stroke="#0B2233" stroke-opacity=".4"></path>
<rect x="220" y="176" width="40" height="20" fill="#C9A34E" {STK} stroke-width="1"></rect>
<rect x="292" y="176" width="16" height="20" fill="#4A5A66"></rect>
<path d="M300 178 L330 128 L370 150" fill="none" stroke="#0B2233" stroke-width="7" stroke-linejoin="round"></path>
<path d="M300 178 L330 128 L370 150" fill="none" stroke="#E2B13C" stroke-width="4" stroke-linejoin="round"></path>
<line x1="370" y1="150" x2="370" y2="170" stroke="#0B2233" stroke-width="1"></line>
{rails(90, 380, 196, 10)}
{waterjet(98, 238)}
'''
    side = sea(masked(k, W, d, body), W, stern=80, bow=950)
    FLAGS['ctv'] = (100, 196)
    parts = [
        ('Bow fender', 10, 940, 144, 36, 88, 'A thick rubber fender on the bow. The boat pushes it against the turbine’s landing ladder and holds it there with engine power, so it stays still while technicians step across.', [966, 196]),
        ('Transfer deck', 3, 784, 160, 150, 36, 'The foredeck where the technicians wait, clipped on to a safety line, then step onto the ladder of the turbine.', [840, 176]),
        ('Wheelhouse', 13, 570, 100, 214, 96, 'The skipper sits facing the bow and the turbine, with a clear view of the transfer.', [680, 170]),
        ('Passenger cabin', 7, 380, 140, 190, 56, 'Shock-absorbing seats for about 12 to 24 wind farm technicians. The trip out can take an hour or more.', [430, 178]),
        ('Cargo deck', 3, 120, 156, 180, 40, 'Room for tools, spare parts and small containers for the turbines.', [180, 150]),
        ('Deck crane', 10, 290, 124, 84, 72, 'A small knuckle-boom crane for lifting cargo onto the turbine platform.', [334, 120]),
        ('Engines', 11, 120, 212, 220, 44, 'Two or more high-speed diesels, one in each hull. Some new boats are hybrids with batteries.'),
        ('Waterjets', 12, 62, 228, 40, 36, 'Waterjets instead of propellers: no blades in the water near the turbine, good grip at speed, and fine control when pushing on.', [80, 252]),
        ('Radar mast', 13, 636, 54, 50, 46, 'Radar, searchlight and antennas for finding the right turbine in poor visibility.', [690, 70]),
        ('Catamaran hulls', 3, 150, 208, 760, 52, 'Two slim aluminium hulls joined by the deck. They are stable, light and fast, about 25 knots.', [600, 232]),
    ]

    def end(face):
        fr = face == 'front'
        v = ek.View('ctv' + ('F' if fr else 'R'), face, 246)
        dd = (f'M{CX-120} 190 H{CX+120} V236 Q{CX+117} 264 {CX+98} 271 Q{CX+77} 262 {CX+73} 236 L{CX+67} 212 H{CX-67} L{CX-73} 236 Q{CX-77} 262 {CX-98} 271 Q{CX-117} 264 {CX-120} 236 Z')
        v.hull_d = dd
        v.add(f'<path d="M{CX-80} 190 L{CX-80} 126 H{CX+80} L{CX+80} 190 Z" fill="#F3F0E8" {ek.S} stroke-width="1.4"></path>')
        v.add(f'<path d="M{CX-72} 134 H{CX+72} L{CX+70} 160 H{CX-70} Z" fill="#1C3A4F"></path>' if fr else ''.join(f'<rect x="{x}" y="136" width="26" height="22" fill="#1C3A4F"></rect>' for x in (CX - 62, CX - 13, CX + 36)))
        v.add(f'<rect x="{CX-84}" y="120" width="168" height="6" fill="#4A5A66"></rect><line x1="{CX}" y1="120" x2="{CX}" y2="88" stroke="{N}" stroke-width="2.4"></line><rect x="{CX-20}" y="90" width="40" height="4" rx="2" fill="#F3F0E8" {ek.S} stroke-width=".8"></rect>')
        v.add(f'<path d="{dd}" fill="#E07B2A"></path><path d="{dd}" fill="#2B2A28" clip-path="url(#bw{v.k})"></path><path d="{dd}" fill="none" {ek.S} stroke-width="1.6"></path>')
        v.add(ek.rail(CX - 116, CX + 116, 190, 12))
        if fr:
            v.add(f'<rect x="{CX-48}" y="166" width="96" height="58" rx="14" fill="#2B2A28" {ek.S} stroke-width="1.4"></rect><path d="M{CX-38} 178 H{CX+38} M{CX-38} 195 H{CX+38} M{CX-38} 212 H{CX+38}" stroke="#4A4A48" stroke-width="2"></path>'
                  + ek.foam_bow(CX - 96, 246, 26) + ek.foam_bow(CX + 96, 246, 26))
            S_(v, (1, CX - 48, 166, 96, 58, [CX, 208]), (3, CX - 80, 120, 160, 70, [CX - 60, 150]), (9, CX - 22, 84, 44, 36, [CX + 40, 96]), (10, CX - 120, 230, 50, 40, [CX - 130, 256]))
        else:
            v.add(''.join(f'<rect x="{CX+dx-12}" y="236" width="24" height="18" rx="4" fill="#8E9CA5" {ek.S} stroke-width="1"></rect><circle cx="{CX+dx}" cy="245" r="6" fill="#0B2233"></circle>' for dx in (-96, 96))
                  + ek.foam_stern(CX - 96, 246, 26) + ek.foam_stern(CX + 96, 246, 26))
            S_(v, (3, CX - 80, 120, 160, 70, [CX - 60, 150]), (9, CX - 22, 84, 44, 36, [CX + 40, 96]), (8, CX - 110, 234, 28, 22, [CX - 140, 244]), (10, CX + 72, 230, 50, 40, [CX + 140, 258]))
        v.add(v.sides())
        return v

    def top():
        v = Top('ctvT', side_list(parts))
        for cy in (C - 62, C + 62):
            v.hull(80, 958, 30, bow='fine', stern='square', cy=cy)
        v.spot(10, 300, C + 32, 400, 60, dot=[500, C + 62])
        v.rect(90, C - 76, 860, 152, tk.DECK, None, rx=20)
        v.add(f'<path d="M944 {C-60} Q972 {C} 944 {C+60}" fill="none" stroke="#2B2A28" stroke-width="12" stroke-linecap="round"></path>')
        v.spot(1, 936, C - 64, 40, 128, dot=[968, C])
        v.rect(784, C - 50, 140, 100, '#B7A88C', 2, dot=[850, C])
        v.rect(380, C - 66, 190, 132, tk.HOUSE, 4, rx=10, dot=[430, C + 30])
        v.house(570, 214, 70, 3, tiers=2, dot=[680, C + 40])
        v.radar(660, C, 40, 9, dot=[660, C - 30])
        v.rect(150, C - 50, 56, 40, '#2F6E92', 5, dot=[178, C - 30])
        v.rect(220, C + 10, 40, 30, '#C9A34E', None)
        v.crane(300, C + 30, -60, 70, 6, r=8, w=5, dot=[300, C + 30])
        v.chidden(120, 220, 50, 7, dot=[250, C - 30])
        for cy in (C - 62, C + 62):
            v.rect(62, cy - 10, 20, 20, tk.LGREY, 8 if cy < C else None, dot=[72, C - 62])
        return v

    ship('ctv', 'small', 'Crew transfer vessel', 'Wind farm crew transfer vessel (CTV)', 'Offshore wind',
         'A fast aluminium catamaran that takes technicians out to an offshore wind farm each morning and back each evening. At the turbine it pushes its fendered bow against the tower’s ladder and holds it there, so the technicians can step across.',
         [['Length', 'about 20 to 30 m'], ['Speed', 'about 25 knots'], ['Passengers', '12 to 24 technicians']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ emergency response and rescue vessel
def errv():
    k, W = 'err', 236
    d = ('M48 158 L600 158 L612 120 L930 120 Q956 150 962 196 Q968 232 952 256 Q982 266 962 286 Q926 296 866 294 '
         'L132 294 Q98 292 84 276 L54 254 Q46 230 48 158 Z')
    body = f'''
{hull(k, d, W, top='#E07B2A', bottom='#7A2E1F', boot='#1C3A4F')}
<path d="M380 158 H580 V206 H380 Z" fill="#F3F0E8" {STK} stroke-width="1.2" clip-path="url(#hc{k})"></path>
<path d="M380 158 L404 206 M420 158 L444 206 M460 158 L484 206 M500 158 L524 206 M540 158 L564 206" stroke="#E07B2A" stroke-width="10" clip-path="url(#hc{k})"></path>
<rect x="380" y="158" width="200" height="48" fill="none" {STK} stroke-width="1.6"></rect>
<g stroke="#2B2A28" stroke-width="1.2">''' + ''.join(f'<line x1="{x}" y1="158" x2="{x}" y2="236"></line>' for x in range(400, 570, 14)) + ''.join(f'<line x1="396" y1="{y}" x2="566" y2="{y}"></line>' for y in range(168, 238, 12)) + f'''</g>
{rib(180, 120, 64)}
<path d="M168 158 V108 Q168 96 182 96 H220" fill="none" stroke="#4A5A66" stroke-width="5"></path><line x1="214" y1="96" x2="214" y2="120" stroke="#0B2233" stroke-width="1"></line>
<path d="M270 158 V100 Q270 88 286 88 H330" fill="none" stroke="#4A5A66" stroke-width="5"></path><line x1="324" y1="88" x2="324" y2="110" stroke="#0B2233" stroke-width="1"></line>
<path d="M282 112 L380 112 Q392 112 390 124 L386 140 L290 140 Q280 136 282 112 Z" fill="#E07B2A" {STK} stroke-width="1.2"></path>
<path d="M300 112 L306 98 H340 L346 112 Z" fill="#F3F0E8" {STK} stroke-width="1"></path><rect x="312" y="101" width="22" height="7" fill="#1C3A4F"></rect>
<path d="M612 120 L612 60 L872 60 L900 120 Z" fill="#F3F0E8" {STK} stroke-width="1.6"></path>
{windows(624, 868, [72, 90, 104])}
<rect x="626" y="86" width="34" height="18" fill="#F3F0E8" {STK} stroke-width="1"></rect><path d="M643 89 V101 M637 95 H649" stroke="#D0453A" stroke-width="3.5"></path>
{bridge(636, 26, 210, 34)}
{searchlight(650, 20)}{searchlight(830, 20)}
<line x1="740" y1="22" x2="740" y2="4" stroke="#0B2233" stroke-width="2.6"></line>{radar(740, 8, 40)}
<rect x="886" y="96" width="12" height="24" fill="#4A5A66"></rect><path d="M892 96 L914 84" stroke="#B8441A" stroke-width="6" stroke-linecap="round"></path>
{cut(k, 620, 200, 190, 80)}{diesel(630, 214, 84, 52)}{diesel(722, 214, 84, 52)}
{winch(80, 136, 60, 22, 1)}
{rails(48, 600, 158, 8)}
{stunnel(880, 266)}
{prop(132, 268)}{rudder(70, 240, 46)}
'''
    side = sea(masked(k, W, d, body), W, stern=46, bow=962)
    FLAGS['errv'] = (58, 158)
    SPROPS['errv'] = blades(132, 268)
    parts = [
        ('Rescue zone', 15, 380, 158, 200, 48, 'A marked stretch of the side with low freeboard, kept clear, where people are pulled from the sea. It is lit up at night.', [480, 150]),
        ('Scramble net', 15, 396, 206, 172, 32, 'A net hung over the side so people in the water can climb up, or be lifted with help from the crew.', [440, 222]),
        ('Fast rescue craft', 15, 176, 92, 72, 60, 'A small, very fast rescue boat, launched from its davit in a minute to pick up people in the water.', [212, 136]),
        ('Daughter craft', 15, 266, 84, 130, 62, 'A larger enclosed boat that can work far from the ship for hours, carrying a crew and survivors.', [336, 126]),
        ('Hospital', 7, 624, 84, 40, 22, 'A small hospital with a trained medic, in radio contact with doctors ashore.', [644, 96]),
        ('Survivor cabins', 7, 612, 60, 288, 60, 'Space, blankets, dry clothes and food for hundreds of rescued people from an evacuated platform.', [760, 98]),
        ('Bridge', 13, 632, 22, 218, 40, 'The bridge, keeping watch over the platforms and the rescue zone below.', [700, 46]),
        ('Searchlights', 15, 640, 8, 200, 18, 'Powerful searchlights for finding people in the water at night.', [856, 18]),
        ('Fire monitor', 15, 884, 80, 34, 40, 'A water cannon to fight a fire on a platform or another ship.', [910, 100]),
        ('Engine room', 11, 620, 200, 190, 80, 'Diesels for propulsion. The ship can stand by in the field for weeks without returning to port.'),
        ('Towing winch', 10, 78, 132, 64, 26, 'A winch for towing a disabled ship or a drifting tanker away from a platform.', [110, 128]),
        ('Propeller', 12, 112, 240, 40, 56, P),
        ('Rudder', 12, 68, 226, 30, 60, R),
        ('Bow thruster', 12, 868, 254, 24, 24, T),
        ('Mast with radar', 13, 718, 0, 44, 24, 'Radar that sees ships and platforms in the field, to keep them apart.', [764, 18]),
    ]

    def end(face):
        fr = face == 'front'
        v, g = std('err', face, wl=236, half=120, yd=170, yk=300, bilge=22, aft=False, hw=210, tiers=3, th=24, hb=170, whw=230, wing=124, whh=32,
                   fun=None, cross=52, bulb=None, thr=((264, 96),), anch=(196, 72), props=((0, 268, 26),), rudders=((0, 240, 298, 10),), top='#E07B2A')
        v.add(f'<path d="M{CX-6} 6 h12 l-2 -6 h-8 Z" fill="#FFF6C9" {ek.S} stroke-width=".8"></path>' if False else '')
        if fr:
            v.add(f'<rect x="{CX-6}" y="148" width="12" height="20" fill="#4A5A66"></rect><path d="M{CX} 152 L{CX+13} 138" stroke="#B8441A" stroke-width="6" stroke-linecap="round"></path>')
            S_(v, (7, CX - 115, 34, 230, 36, [CX - 70, 50]), (6, CX - 105, 98, 210, 72, [CX + 60, 130]), (15, CX - 52, 0, 104, 34, [CX - 44, 14]),
               (9, CX - 10, 132, 30, 36, [CX + 34, 146]), (14, CX - 96, 254, 192, 20, [CX + 60, 264]))
        else:
            v.add(f'<path d="M{CX+120} 170 V222" stroke="#2B2A28" stroke-width="10" stroke-dasharray="2 4"></path><path d="M{CX-120} 170 V222" stroke="#2B2A28" stroke-width="10" stroke-dasharray="2 4"></path>'
                  + ek.rib_end(CX - 150, 132, 40) + f'<path d="M{CX-124} 170 V140 Q{CX-124} 128 {CX-140} 128" fill="none" stroke="#4A5A66" stroke-width="4"></path>')
            S_(v, (7, CX - 115, 34, 230, 36, [CX - 70, 50]), (6, CX - 105, 98, 210, 72, [CX + 60, 130]), (15, CX - 52, 0, 104, 34, [CX - 44, 14]),
               (2, CX + 112, 170, 18, 52, [CX + 150, 200]), (3, CX - 172, 128, 44, 26, [CX - 180, 112]), (12, CX - 26, 242, 52, 52, [CX - 50, 270]), (13, CX - 5, 240, 10, 58, [CX + 30, 292]))
        return v

    def top():
        v = Top('errT', side_list(parts))
        hb = 104
        v.hull(48, 962, hb, bow='ship', stern='transom')
        v.add(f'<rect x="380" y="{C+hb-14}" width="200" height="12" fill="#F3F0E8"></rect>' + ''.join(f'<rect x="{x}" y="{C+hb-14}" width="14" height="12" fill="#E07B2A"></rect>' for x in range(380, 580, 40)))
        v.spot(1, 380, C + hb - 16, 200, 16, dot=[480, C + hb - 8])
        v.rect(176, C - hb + 6, 64, 30, tk.ORANGE, 3, rx=12, dot=[208, C - hb + 21])
        v.rect(270, C - hb + 6, 120, 34, tk.ORANGE, 4, rx=14, dot=[330, C - hb + 23])
        v.winch(80, 60, 18, 11, dot=[110, C])
        v.house(612, 288, 92, 6, tiers=3, dot=[660, C + 40], wings=hb - 3)
        v.rect(636, C - 60, 210, 120, tk.ROOF, 7, dot=[700, C - 30])
        v.radar(740, C + 20, 40, 15, dot=[790, C + 30])
        v.circ(892, C, 8, '#B8441A', 9, dot=[892, C])
        v.chidden(620, 190, 50, 10, dot=[715, C + 20])
        v.tunnel(880, 40, 14, dot=[870, C + 80])
        v.rudder(68, 30, n=13, dot=[74, C + 34])
        v.prop(132, n=12, r=16, dot=[132, C - 40])
        return v

    ship('errv', 'off', 'Standby rescue vessel', 'Emergency response and rescue vessel (ERRV)', 'Offshore safety',
         'A ship that stays close to the offshore platforms day and night, ready to pick people out of the sea if someone falls overboard, a helicopter ditches or a platform has to be evacuated. It carries fast rescue boats and has room for hundreds of survivors.',
         [['Length', 'about 50 to 90 m'], ['Survivors', 'room for about 150 to 500 people'], ['Rescue boats', 'fast rescue craft and daughter craft']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ split hopper barge
def hopper():
    k, W = 'shb', 226
    d = ('M50 140 L880 140 L900 118 L946 118 Q958 170 954 210 Q950 246 930 262 Q900 280 840 282 '
         'L150 282 Q110 280 96 262 L56 238 Q46 210 50 140 Z')
    body = f'''
{hull(k, d, W, top='#2F5468', bottom='#7A2E1F')}
{cut(k, 250, 150, 600, 126)}
<g clip-path="url(#hc{k})"><path d="M250 276 V170 Q400 150 550 160 Q700 148 850 168 V276 Z" fill="#C9A06A"></path>
<path d="M270 200 Q400 190 520 198 M300 236 Q460 226 620 234 M600 196 Q720 190 830 200" fill="none" stroke="#A07C4A" stroke-width="1.4"></path></g>
<rect x="250" y="130" width="600" height="12" fill="#4A5A66" {STK} stroke-width="1.2"></rect>
<g>''' + ''.join(f'<circle cx="{x}" cy="136" r="10" fill="#8E9CA5" {STK} stroke-width="1.4"></circle><circle cx="{x}" cy="136" r="3.5" fill="#0B2233"></circle>' for x in (330, 550, 770)) + f'''</g>
<g>''' + ''.join(f'<path d="M{x} 128 L{x+40} 96" stroke="#0B2233" stroke-width="10" stroke-linecap="round"></path><path d="M{x} 128 L{x+40} 96" stroke="#C6BFAF" stroke-width="6" stroke-linecap="round"></path><path d="M{x+18} 114 L{x+40} 96" stroke="#E9E4D6" stroke-width="3" stroke-linecap="round"></path>' for x in (262, 800)) + f'''</g>
<rect x="296" y="90" width="12" height="12" fill="#4A5A66"></rect><rect x="834" y="90" width="12" height="12" fill="#4A5A66"></rect>
<path d="M250 282 V276 M850 282 V276" stroke="#0B2233"></path>
<path d="M250 279 H850" stroke="#E2B13C" stroke-width="2" stroke-dasharray="8 6" clip-path="url(#hc{k})"></path>
{cut(k, 70, 160, 150, 100)}{diesel(80, 186, 110, 50)}
{tbox(62, 96, 150, 44)}{windows(70, 206, [106, 122])}
{bridge(84, 56, 110, 36)}
<path d="M140 52 L144 30" stroke="#0B2233" stroke-width="2.4"></path>{radar(144, 34, 34)}
{funnel(214, 22, 98, 140)}
{windlass(906, 118)}{anchor(934, 142)}{rails(880, 946, 118, 10)}
{prop(124, 258)}{rudder(66, 230, 46)}
'''
    side = sea(masked(k, W, d, body), W, stern=48, bow=950)
    FLAGS['hopper'] = (232, 140)
    SPROPS['hopper'] = blades(124, 258)
    parts = [
        ('Hopper', 3, 250, 150, 600, 126, 'The cargo space, open at the top, filled with sand, gravel or silt from a dredger.', [400, 166]),
        ('Dredged spoil', 3, 260, 200, 580, 70, 'Sand, clay or silt dug up from a harbour or channel, carried out to a dumping site or used to build new land.', [700, 230]),
        ('Hinges', 10, 320, 126, 460, 20, 'Strong hinges along the middle of the deck. The whole ship is built in two halves that pivot on them.', [550, 110]),
        ('Hydraulic cylinders', 10, 256, 90, 594, 44, 'Big cylinders at both ends pull the two halves together, or let them swing apart to open the bottom.', [282, 84]),
        ('Split line', 6, 250, 272, 600, 14, 'The hull opens lengthwise along this line under the hopper. Rubber seals keep it watertight when closed.', [500, 292]),
        ('Wheelhouse', 13, 80, 52, 118, 44, 'The wheelhouse, high enough to see over the hopper when it is full.', [100, 74]),
        ('Accommodation', 7, 62, 96, 150, 44, 'Cabins and mess for a small crew.', [180, 118]),
        ('Funnel', 11, 214, 98, 22, 42, 'The engine exhaust.', [225, 112]),
        ('Engine room', 11, 70, 160, 150, 100, 'The engine, with the hydraulic pumps that work the cylinders.'),
        ('Windlass and anchor', 10, 900, 104, 48, 54, 'The windlass hoists the anchor chain from the forecastle.', [926, 160]),
        ('Propeller', 12, 110, 230, 30, 56, P),
        ('Rudder', 12, 64, 216, 28, 60, R),
    ]

    def end(face):
        fr = face == 'front'
        v = ek.View('shb' + ('F' if fr else 'R'), face, 226)
        if fr:
            # the barge opened: two halves swung apart about the deck hinge, spoil falling out
            a = 9
            left = f'M{CX} 132 L{CX-120} 132 L{CX-120} 250 Q{CX-120} 274 {CX-96} 276 L{CX-6} 276 Z'
            v.hull_d = f'M{CX-150} 132 H{CX+150} V290 H{CX-150} Z'
            v.add(f'<rect x="{CX-75}" y="70" width="150" height="62" fill="#F3F0E8" {ek.S} stroke-width="1.2"></rect>'
                  + ''.join(f'<rect x="{CX+dx-4}" y="84" width="8" height="10" fill="#1C3A4F"></rect>' for dx in (-56, -34, 34, 56)))
            v.add(f'<path d="M{CX-40} 250 Q{CX} 330 {CX+40} 250 L{CX+24} 340 H{CX-24} Z" fill="#C9A06A" opacity=".9"></path>'
                  + ''.join(f'<circle cx="{CX+dx}" cy="{y}" r="{r}" fill="#A07C4A"></circle>' for dx, y, r in ((-14, 300, 4), (10, 316, 3), (-4, 330, 5), (18, 290, 3))))
            for sgn in (-1, 1):
                rot = f'rotate({sgn * a} {CX} 132)'
                half_d = left if sgn < 0 else f'M{CX} 132 L{CX+120} 132 L{CX+120} 250 Q{CX+120} 274 {CX+96} 276 L{CX+6} 276 Z'
                v.add(f'<g transform="{rot}"><path d="{half_d}" fill="#2F5468"></path><path d="{half_d}" fill="#7A2E1F" clip-path="url(#bw{v.k})"></path><path d="{half_d}" fill="none" {ek.S} stroke-width="1.6"></path>'
                      f'<path d="M{CX+sgn*8} 140 L{CX+sgn*100} 140 L{CX+sgn*100} 230 L{CX+sgn*8} 270 Z" fill="#C9A06A" opacity=".85"></path></g>')
            v.add(f'<circle cx="{CX}" cy="132" r="9" fill="#8E9CA5" {ek.S} stroke-width="1.4"></circle><circle cx="{CX}" cy="132" r="3" fill="{N}"></circle>'
                  f'<path d="M{CX-100} 108 L{CX-14} 128 M{CX+100} 108 L{CX+14} 128" stroke="#0B2233" stroke-width="9" stroke-linecap="round"></path><path d="M{CX-100} 108 L{CX-14} 128 M{CX+100} 108 L{CX+14} 128" stroke="#C6BFAF" stroke-width="5" stroke-linecap="round"></path>'
                  f'<rect x="{CX-60}" y="40" width="120" height="30" fill="#F3F0E8" {ek.S} stroke-width="1.4"></rect><path d="M{CX-54} 46 H{CX+54} L{CX+52} 60 H{CX-52} Z" fill="#1C3A4F"></path>')
            S_(v, (3, CX - 14, 120, 28, 26, [CX, 106]), (4, CX - 104, 100, 90, 34, [CX - 120, 96]), (5, CX - 30, 270, 60, 30, [CX + 50, 300]),
               (2, CX - 30, 280, 60, 60, [CX - 50, 318]), (1, CX + 20, 140, 100, 100, [CX + 70, 180]), (6, CX - 60, 40, 120, 30, [CX + 80, 50]))
        else:
            dd = ek.section_d(CX, 140, 284, 120, 22)
            v.hull_d = dd
            v.add(ek.house(CX, 140, 150, 2, 22) + ek.wheelhouse(CX, 96, 110, 36, 64, front=False) + ek.funnel(CX + 56, 96, 20, 30))
            v.add(ek.hull(v, CX, 140, 284, 120, 22, top='#2F5468') + ek.transom(CX, 140, 220, 120) + ek.prop_end(CX, 254, 26) + ek.rudder_end(CX, 226, 284, 10)
                  + ek.rail(CX - 116, CX + 116, 140, 8) + ek.foam_stern(CX, 226, 120))
            S_(v, (6, CX - 55, 56, 110, 40, [CX - 40, 72]), (7, CX - 75, 96, 150, 44, [CX + 60, 120]), (8, CX + 46, 62, 22, 34, [CX + 86, 70]),
               (11, CX - 26, 228, 52, 52, [CX - 50, 254]), (12, CX - 5, 226, 10, 58, [CX + 30, 290]))
        v.add(v.sides())
        return v

    def top():
        v = Top('shbT', side_list(parts))
        hb = 84
        v.hull(50, 954, hb, bow='blunt', stern='transom')
        v.rect(250, C - 70, 600, 140, '#C9A06A', 1, dot=[400, C - 40])
        v.add(f'<path d="M260 {C-40} Q400 {C-60} 560 {C-30} T840 {C-20} M270 {C+30} Q420 {C+50} 600 {C+20} T840 {C+40}" fill="none" stroke="#A07C4A" stroke-width="2"></path>')
        v.spot(2, 270, C - 10, 560, 60, dot=[700, C + 20])
        v.line(f'M250 {C} H850', N, 2, dash='8 6')
        v.spot(5, 250, C - 6, 600, 12, dot=[560, C])
        for x in (330, 550, 770):
            v.rect(x - 10, C - 8, 20, 16, tk.LGREY, None)
        v.spot(3, 320, C - 10, 460, 20, dot=[330, C])
        for x in (262, 838):
            v.rect(x - 8, C - 40, 16, 80, '#C6BFAF', 4 if x < 300 else None, dot=[262, C + 50])
        v.house(62, 150, 66, 7, tiers=2, dot=[100, C + 40])
        v.rect(84, C - 44, 110, 88, tk.ROOF, 6, dot=[160, C - 20])
        v.funnel(214, 22, 12, 8, cy=C + 40, dot=[225, C + 40])
        v.winch(906, 26, 12, 10, cy=C + 30, dot=[920, C + 30])
        v.chidden(70, 150, 40, 9, dot=[145, C - 60])
        v.rudder(64, 28, n=12, dot=[72, C + 34])
        v.prop(124, n=11, r=14, dot=[124, C + 44])
        return v

    ship('hopper', 'work', 'Split hopper barge', 'Self-propelled split hopper barge', 'Dredging',
         'A barge that carries dredged sand and silt away from a harbour or channel and dumps it in seconds. The whole hull is built in two halves joined by hinges on deck: hydraulic cylinders let the halves swing apart, the bottom opens, and the load drops straight out.',
         [['Hopper', 'about 500 to 3,000 m³'], ['Unloading', 'in less than a minute'], ['Hull', 'two halves hinged on deck']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ floating dock
def floatingdock():
    k, W = 'fdk', 250
    d = 'M40 120 H960 V300 H40 Z'
    ship_d = 'M250 150 L700 150 L712 128 L800 128 Q812 170 810 200 Q808 226 790 238 L330 238 Q296 236 286 222 L254 200 Q246 180 250 150 Z'
    body = f'''
<path d="M40 252 H960 V300 H40 Z" fill="#8E9CA5" {STK} stroke-width="1.6"></path>
<g clip-path="url(#hc{k})"><rect x="0" y="0" width="1000" height="340" fill="url(#pl{k})"></rect></g>
<clipPath id="hc{k}"><path d="M40 120 H960 V300 H40 Z"></path></clipPath>
<path d="M40 120 H960 V252 H40 Z" fill="#B5BEC4" {STK} stroke-width="1.6"></path>
<rect x="190" y="120" width="660" height="132" fill="#DCE3E6"></rect>
<path d="M190 120 V252 M850 120 V252" stroke="#0B2233" stroke-width="1.5" stroke-dasharray="5 4"></path>
<path d="{ship_d}" fill="#1C3A4F" {STK} stroke-width="1.5"></path>
<path d="M254 200 Q260 226 286 222 L330 238 H790 Q808 226 810 200 L808 196 H252 Z" fill="#7A2E1F"></path>
<path d="{ship_d}" fill="none" {STK} stroke-width="1.5"></path>
<rect x="270" y="110" width="56" height="40" fill="#F3F0E8" {STK} stroke-width="1.2"></rect>{windows(276, 322, [118, 132])}
<rect x="300" y="92" width="14" height="18" fill="#1C3A4F"></rect>
<path d="M500 150 V60 M730 128 V80" stroke="#0B2233" stroke-width="3"></path>
<g fill="#4A5A66">''' + ''.join(f'<rect x="{x}" y="238" width="22" height="14"></rect>' for x in range(320, 790, 44)) + f'''</g>
<rect x="40" y="252" width="920" height="48" fill="#8E9CA5" {STK} stroke-width="1.6"></rect>
<g clip-path="url(#hc{k})"><rect x="60" y="270" width="880" height="28" fill="#4F7A90" opacity=".75"></rect></g>
<path d="M60 262 H940 M60 262 V298 M940 262 V298" stroke="#0B2233" stroke-width="1.2" stroke-dasharray="5 4"></path>
<path d="M260 262 V298 M460 262 V298 M660 262 V298" stroke="#0B2233" stroke-width="1"></path>
{pump(120, 266, 24, 28)}{pump(860, 266, 24, 28)}
<rect x="40" y="112" width="920" height="10" fill="#4A5A66" {STK} stroke-width="1"></rect>
<g>''' + ''.join(f'<path d="M{x-30} 112 V60 H{x+30} V112" fill="none" stroke="#E2B13C" stroke-width="7"></path><path d="M{x-30} 112 V60 H{x+30} V112" fill="none" stroke="#0B2233" stroke-width="1"></path>'
                 f'<rect x="{x-10}" y="44" width="34" height="16" fill="#E2B13C" {STK} stroke-width="1.2"></rect><path d="M{x+20} 60 L{x+90} 26" stroke="#0B2233" stroke-width="5"></path><path d="M{x+20} 60 L{x+90} 26" stroke="#E2B13C" stroke-width="3"></path><line x1="{x+90}" y1="26" x2="{x+90}" y2="70" stroke="#4A5A66" stroke-width="1.4"></line>' for x in (120, 640)) + f'''</g>
<rect x="880" y="72" width="70" height="40" fill="#F3F0E8" {STK} stroke-width="1.4"></rect><rect x="886" y="80" width="58" height="12" fill="#1C3A4F"></rect>
<path d="M60 300 Q40 320 0 330 M940 300 Q960 320 1000 330" fill="none" stroke="#4A5A66" stroke-width="3" stroke-dasharray="6 3"></path>
{rails(40, 960, 112, 8)}
'''
    side = masked(k, W, d, body)
    side = side.replace(f'<clipPath id="hc{k}"><path d="M40 120 H960 V300 H40 Z"></path></clipPath>', '', 1)
    side = side.replace('</defs>', f'<clipPath id="hc{k}"><path d="M40 120 H960 V300 H40 Z"></path></clipPath></defs>', 1)
    side = sea(side, W)
    parts = [
        ('Pontoon', 3, 40, 252, 920, 48, 'The flat, box-shaped bottom of the dock. The ship rests on its deck.', [200, 276]),
        ('Ballast tanks', 7, 60, 262, 880, 36, 'Tanks in the pontoon and walls. Flooding them sinks the dock so a ship can float in; pumping them out lifts the dock and the ship clear of the water.', [560, 284]),
        ('Wing walls', 3, 40, 120, 150, 132, 'The high side walls. They keep the dock stable while it is sunk, and they hold tanks, pumps and workshops.', [100, 190]),
        ('Ship in the dock', 3, 250, 128, 560, 110, 'The ship sits high and dry, so the crew can paint the hull and repair the propeller, rudder and valves.', [560, 180]),
        ('Keel blocks', 10, 320, 236, 470, 18, 'Rows of blocks that the ship settles onto as the dock rises. Their positions are planned from the ship’s drawings.', [370, 230]),
        ('Dock cranes', 10, 86, 24, 160, 90, 'Cranes running on rails along the top of the walls, lifting parts and equipment to and from the ship.', [170, 34]),
        ('Control room', 13, 880, 72, 70, 40, 'The dock master controls the pumps from here, keeping the dock level while it sinks and rises.', [915, 64]),
        ('Ballast pumps', 11, 116, 262, 32, 34, 'Big pumps that fill and empty the ballast tanks. Lifting a large ship takes a few hours.', [132, 312]),
        ('Mooring chains', 10, 0, 300, 70, 34, 'Chains and anchors, or piles, that keep the dock in place in the harbour.', [30, 316]),
        ('Shores', 10, 412, 180, 20, 20, 'Side supports that keep the ship upright on the keel blocks.', [422, 174]),
    ]

    def end(face):
        fr = face == 'front'
        v = ek.View('fdk' + ('F' if fr else 'R'), face, 250)
        v.hull_d = f'M{CX-220} 70 H{CX-180} V250 H{CX+180} V70 H{CX+220} V300 H{CX-220} Z'
        v.add(f'<path d="M{CX-110} 150 L{CX-100} 100 H{CX+100} L{CX+110} 150 Z" fill="#F3F0E8" {ek.S} stroke-width="1.2"></path>' + ek.mast(CX, 100, 60, cross=30))
        v.add(f'<path d="{ek.section_d(CX, 150, 236, 110, 28)}" fill="#1C3A4F" {ek.S} stroke-width="1.5"></path>'
              f'<path d="M{CX-110} 200 L{CX-110} 208 Q{CX-110} 230 {CX-82} 232 L{CX} 236 L{CX+82} 232 Q{CX+110} 230 {CX+110} 208 V200 Z" fill="#7A2E1F"></path>')
        v.add(f'<rect x="{CX-16}" y="236" width="32" height="14" fill="#4A5A66"></rect><rect x="{CX-80}" y="236" width="24" height="14" fill="#4A5A66"></rect><rect x="{CX+56}" y="236" width="24" height="14" fill="#4A5A66"></rect>'
              f'<path d="M{CX-180} 190 L{CX-110} 196 M{CX+180} 190 L{CX+110} 196" stroke="#E2B13C" stroke-width="4"></path>')
        if fr:   # the bow: the stem, the anchors
            v.add(f'<path d="M{CX} 100 V234" stroke="#0B2233" stroke-opacity=".6" stroke-width="2"></path><path d="M{CX-60} 160 v12 m-6 -2 q6 8 12 0 M{CX+60} 160 v12 m-6 -2 q6 8 12 0" stroke="#F3F0E8" stroke-width="2.4" fill="none"></path>')
        else:    # the stern: propeller and rudder, clear of the water
            v.add(ek.prop_end(CX, 214, 19) + f'<rect x="{CX-3}" y="186" width="6" height="46" rx="2" fill="#7A2E1F" {ek.S} stroke-width="1.2"></rect>')
        v.add(f'<path d="{v.hull_d}" fill="#8E9CA5" {ek.S} stroke-width="1.6"></path>'
              f'<path d="M{CX-212} 260 H{CX+212} V296 H{CX-212} Z M{CX-212} 80 H{CX-188} V256 H{CX-212} Z M{CX+188} 80 H{CX+212} V256 H{CX+188} Z" fill="#4F7A90" fill-opacity=".55" stroke="#0B2233" stroke-dasharray="5 4"></path>'
              f'<rect x="{CX-226}" y="62" width="52" height="10" fill="#4A5A66"></rect><rect x="{CX+174}" y="62" width="52" height="10" fill="#4A5A66"></rect>')
        for sgn in (-1, 1):
            x = CX + sgn * 200
            v.add(f'<path d="M{x-24} 62 V34 H{x+24} V62" fill="none" stroke="#E2B13C" stroke-width="6"></path><path d="M{x} 34 L{x - sgn * 76} 26" stroke="#E2B13C" stroke-width="4"></path>')
        S_(v, (1, CX - 220, 250, 440, 50, [CX + 140, 276]), (2, CX - 212, 80, 24, 176, [CX - 200, 160]), (3, CX + 180, 70, 40, 180, [CX + 200, 110]),
           (4, CX - 110, 100, 220, 136, [CX + 70, 180]), (5, CX - 80, 236, 160, 14, [CX - 30, 243]), (6, CX - 230, 8, 60, 56, [CX - 200, 40]), (10, CX - 180, 184, 70, 16, [CX - 150, 200]))
        v.add(v.sides())
        return v

    def top():
        v = Top('fdkT', side_list(parts))
        v.wakes = []
        v.rect(40, C - 130, 920, 260, '#8E9CA5', 1, rx=2, dot=[200, C + 90])
        v.rect(40, C - 130, 920, 34, '#B5BEC4', 3, dot=[100, C - 113])
        v.rect(40, C + 96, 920, 34, '#B5BEC4', None)
        v.hull(250, 810, 70, bow='ship', stern='transom', wake=False)
        v.spot(4, 250, C - 70, 560, 140, dot=[560, C])
        for x in range(320, 790, 44):
            v.hidden(x, C - 6, 22, 12, None)   # under the ship
        v.spot(5, 320, C - 8, 470, 16, dot=[380, C - 24])
        for x in (120, 640):
            v.rect(x - 30, C - 136, 60, 46, tk.YELLOW, 6 if x < 300 else None, dot=[120, C - 113])
            v.rect(x - 30, C + 90, 60, 46, tk.YELLOW, None)
        v.rect(880, C + 96, 70, 34, tk.HOUSE, 7, dot=[915, C + 113])
        v.hidden(116, C + 40, 32, 34, 8, dot=[132, C + 57])
        v.add('<path d="' + ' '.join(f'M{x} {C+s*96} V{C+s*70}' for x in (320, 422, 524, 626) for s in (-1, 1)) + f'" stroke="{tk.YELLOW}" stroke-width="5"></path>')
        v.spot(10, 412, C + 70, 20, 26, dot=[422, C + 83])
        v.line(f'M40 {C-130} L0 {C-160} M40 {C+130} L0 {C+160} M960 {C-130} L1000 {C-160}', tk.GREY, 3, dash='6 3')
        v.spot(9, 0, C + 100, 40, 60, dot=[22, C + 120])
        return v

    ship('floatingdock', 'work', 'Floating dock', 'Floating dry dock', 'Shipyards',
         'A dry dock that floats. Its tanks are flooded so it sinks low enough for a ship to float in between its walls; then the water is pumped out and the dock rises, lifting the ship clear of the sea so its hull can be cleaned, painted and repaired.',
         [['Lifting capacity', 'from a few thousand to over 100,000 t'], ['Lifting time', 'a few hours'], ['Can be', 'towed to another port']],
         parts, side, {'front': end('front'), 'rear': end('rear'), 'top': top()})


# ================================================================ output
def entry_js(sid, e):
    lst = [p[0] for p in e['parts']]
    sp = []
    for i, p in enumerate(e['parts']):
        name, ch, x, y, w, h, purpose = p[:7]
        pur = purpose if purpose in ('RUDDER', 'PROP', 'BULB', 'BOWT') else json.dumps(purpose, ensure_ascii=False)
        dot = [round(c) for c in dot_of(p)]
        sp.append(f'[{i+1},{ch},{x},{y},{w},{h},{pur},{json.dumps(dot)}]')
    views = json.dumps(e['views'], ensure_ascii=False, separators=(',', ':'))
    return (f"{{ id: '{sid}', /*views*/views: {views},/*end*/ group: '{e['group']}', label: {json.dumps(e['label'], ensure_ascii=False)}, "
            f"title: {json.dumps(e['title'], ensure_ascii=False)}, kicker: {json.dumps(e['kicker'], ensure_ascii=False)},\n"
            f"  intro: {json.dumps(e['intro'], ensure_ascii=False)},\n  facts: {json.dumps(e['facts'], ensure_ascii=False)},\n  list: {json.dumps(lst, ensure_ascii=False)},\n"
            f"  spots: [\n  " + ',\n  '.join(sp) + "] }")


def check():
    """Balloons at least 30 units apart in every view, and every spot's part exists."""
    bad = 0
    for sid, e, _ in SHIPS:
        faces = {'side': [[i + 1, *dot_of(p)] for i, p in enumerate(e['parts'])]}
        for face, spots in e['views'].items():
            faces[face] = [[s[0], *s[6]] for s in spots]
            for s in spots:
                if not 1 <= s[0] <= len(e['parts']):
                    print(f'{sid} {face}: no part {s[0]}'); bad += 1
        for face, dots in faces.items():
            for i, a in enumerate(dots):
                if not (14 <= a[1] <= 986 and 12 <= a[2] <= 328):
                    print(f'{sid} {face}: balloon {a[0]} near the edge at {a[1]:.0f},{a[2]:.0f}')
                for b in dots[i + 1:]:
                    dd = math.hypot(a[1] - b[1], a[2] - b[2])
                    if dd < 30:
                        print(f'{sid} {face}: balloons {a[0]} and {b[0]} only {dd:.0f} apart'); bad += 1
    return bad


def preview():
    rows = []
    for sid, e, svgs in SHIPS:
        for key, face in ((sid, 'side'), (sid + 'F', 'front'), (sid + 'R', 'rear'), (sid + 'T', 'top')):
            spots = ([[i + 1, p[2], p[3], p[4], p[5], None, dot_of(p)] for i, p in enumerate(e['parts'])] if face == 'side' else e['views'][face])
            over = ''.join(f'<rect x="{s[1]}" y="{s[2]}" width="{s[3]}" height="{s[4]}" fill="none" stroke="#E0218A" stroke-width="1" stroke-dasharray="3 2"></rect>' for s in spots)
            over += ''.join((f'<line x1="{s[6][0]}" y1="{s[6][1]}" x2="{s[7][0]}" y2="{s[7][1]}" stroke="#0B2233" stroke-width="1.4"></line>' if len(s) > 7 else '')
                            + f'<circle cx="{s[6][0]}" cy="{s[6][1]}" r="11" fill="#0B2233"></circle><text x="{s[6][0]}" y="{s[6][1]+4}" text-anchor="middle" font-size="11" font-weight="700" fill="#fff" font-family="Inter">{s[0]}</text>' for s in spots)
            rows.append(f'<div class="v"><b>{key}</b><div class="d">{svgs[key]}<svg viewBox="0 0 1000 340" style="position:absolute;inset:0">{over}</svg></div></div>')
    page = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;font:12px Inter,sans-serif;display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:6px;width:2000px}'
            '.d{position:relative;aspect-ratio:1000/340}</style>' + ''.join(rows))
    open(os.path.join(_HERE, 'out', 'ships2.html'), 'w').write(page)


def install():
    s = open(P_HTML, encoding='utf-8').read()
    s = re.sub(r'<!--S2-->.*?<!--end S2-->', '', s, flags=re.S)
    s = re.sub(r'/\*S2\*/.*?/\*end S2\*/', '', s, flags=re.S)
    blocks = ''.join(f'\n<sc-if value="{{{{is.{key}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{svg}\n</sc-if>' for _, _, svgs in SHIPS for key, svg in svgs.items())
    a = s.index('<!--end H:hull-->') + len('<!--end H:hull-->')
    s = s[:a] + '<!--S2-->' + blocks + '<!--end S2-->' + s[a:]
    js = ''.join(',\n' + entry_js(sid, e) for sid, e, _ in SHIPS)
    a = s.index('/*end H:hull*/') + len('/*end H:hull*/')
    s = s[:a] + '/*S2*/' + js + '/*end S2*/' + s[a:]
    open(P_HTML, 'w', encoding='utf-8').write(s)
    # animate.py: ensign staffs and side-view propellers of these vessels
    A = os.path.join(_HERE, 'animate.py')
    a = open(A, encoding='utf-8').read()
    a = re.sub(r'\n# S2: vessels from ships2\.py.*?# end S2\n', '\n', a, flags=re.S)
    block = ('\n# S2: vessels from ships2.py (written by it)\n'
             f'FLAGS.update({json.dumps(FLAGS)})\n'
             f'SPROPS.update({json.dumps({k: [[list(h), e] for h, e in v] for k, v in SPROPS.items()})})\n'
             '# end S2\n')
    i = a.index("s = re.sub(r' class=\"sk-sprop\"")
    a = a[:i] + block.lstrip('\n') + a[i:]
    open(A, 'w', encoding='utf-8').write(a)
    print('installed', [sid for sid, _, _ in SHIPS])


BUILD = [psv, minehunter, coaster, tallship, dsv, seismic, ctv, errv, hopper, floatingdock]

if __name__ == '__main__':
    for fn in BUILD:
        fn()
    bad = check()
    if sys.argv[1:] == ['preview']:
        preview()
        print('preview written, problems', bad)
    else:
        install()
        print('FLAGS', json.dumps(FLAGS))
