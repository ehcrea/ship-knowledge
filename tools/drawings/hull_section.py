"""Ship structure: midship cross-section of a bulk carrier (SHIPS entry 'hull', group 'struct').

    python3 tools/drawings/hull_section.py

Writes the drawing (<sc-if value="{{is.hull}}">) after the push boat's side view and the SHIPS
entry after the push boat's entry, both between markers, so running it again replaces them.
"""
import json
import math
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
N = '#0B2233'
STEEL, PLATE, TANK, HOLD, FLOOR = '#4A5A66', '#33505F', '#C9D9E2', '#F3F0E8', '#DCE3E6'
CX, HB, BASE, DECK, R = 500, 250, 322, 50, 26     # centre, half beam, base line, deck at side, bilge radius
TT = 292                                         # tank top
HOP = (150, 220)                                 # hopper: meets the tank top at CX±150, the side at y 220
TS = (140, 128)                                  # topside tank: from the hatch side at CX±140 down to the side at y 128
LIFT = 6
WL = 141                                         # design waterline (about 12 m)
L, RT = CX - HB, CX + HB


def mirror(pts):
    return [(2 * CX - x, y) for x, y in pts]


def poly(pts, **a):
    attrs = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
    return '<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f' Z" {attrs}></path>'


def bilge(side):
    """Points of the bilge arc, from the side shell down to the bottom."""
    s = -1 if side == 'L' else 1
    cx, cy = CX + s * (HB - R), BASE - R
    return [(cx + s * R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(0, 91, 10)]


def hull_outline():
    left = [(L, DECK)] + bilge('L')[::1]
    # left: side down, round the bilge, along the bottom, round the other bilge, up the other side
    pts = [(L, DECK), (L, BASE - R)] + [(CX - (HB - R) - R * math.cos(math.radians(a)), BASE - R + R * math.sin(math.radians(a))) for a in range(0, 91, 10)]
    pts += [(CX + (HB - R) + R * math.cos(math.radians(a)), BASE - R + R * math.sin(math.radians(a))) for a in range(90, -1, -10)] + [(RT, DECK)]
    return pts


def longis(x1, y1, x2, y2, n, side):
    """n small stiffener sections along a plate from (x1,y1) to (x2,y2), standing on the `side` (+1 / -1) of it."""
    o = []
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln * side, dx / ln * side
    for k in range(1, n + 1):
        t = k / (n + 1)
        x, y = x1 + dx * t, y1 + dy * t
        ex, ey = x + nx * 8, y + ny * 8
        o.append(f'<path d="M{x:.1f} {y:.1f} L{ex:.1f} {ey:.1f} M{ex - dx / ln * 3:.1f} {ey - dy / ln * 3:.1f} L{ex + dx / ln * 3:.1f} {ey + dy / ln * 3:.1f}" stroke="{STEEL}" stroke-width="2"></path>')
    return ''.join(o)


def half(side):
    """Tanks, frames and stiffeners of one half (L or R)."""
    s = -1 if side == 'L' else 1
    m = (lambda p: p) if side == 'R' else mirror
    o = []
    # hopper tank and topside tank
    hop = m([(CX + HOP[0], TT), (RT, HOP[1]), (RT, TT)])
    tst = m([(CX + TS[0], DECK + 4), (RT, DECK), (RT, TS[1])])
    o.append(poly(hop, fill=TANK, stroke=N, stroke_width=2.2))
    o.append(poly(tst, fill=TANK, stroke=N, stroke_width=2.2))
    # web frame inside the tanks, with a lightening hole
    hx, hy = (CX + s * (HB - 34), (HOP[1] + TT) / 2 + 22)
    o.append(f'<ellipse cx="{hx}" cy="{hy:.0f}" rx="9" ry="13" fill="{HOLD}" stroke="{STEEL}" stroke-width="1.4"></ellipse>')
    tx, ty = (CX + s * (HB - 38), DECK + 28)
    o.append(f'<ellipse cx="{tx}" cy="{ty}" rx="13" ry="8" fill="{HOLD}" stroke="{STEEL}" stroke-width="1.4"></ellipse>')
    # longitudinals: hopper plate, topside plate, deck, side in the tanks
    a, b = m([(CX + HOP[0], TT), (RT, HOP[1])])
    o.append(longis(*a, *b, 4, s * -1 if side == 'R' else 1))
    a, b = m([(CX + TS[0], DECK + 4), (RT, TS[1])])
    o.append(longis(*a, *b, 4, 1 if side == 'R' else -1))
    a, b = m([(CX + TS[0], DECK + 3), (RT, DECK)])
    o.append(longis(*a, *b, 4, 1 if side == 'R' else -1))
    for y in (DECK + 22, DECK + 44, DECK + 66, HOP[1] + 18, HOP[1] + 40, HOP[1] + 60):
        x = CX + s * HB
        o.append(f'<path d="M{x} {y} L{x - s * 8} {y} M{x - s * 8} {y - 3} L{x - s * 8} {y + 3}" stroke="{STEEL}" stroke-width="2"></path>')
    # side frame in the hold, with brackets at both ends
    fx = CX + s * (HB - 6)
    o.append(f'<path d="M{fx} {TS[1] - 10} L{fx} {HOP[1] + 10}" stroke="{STEEL}" stroke-width="8"></path>')
    o.append(poly([(fx, TS[1] - 6), (fx - s * 22, TS[1] - 18), (fx, TS[1] + 20)], fill=STEEL))
    o.append(poly([(fx, HOP[1] + 6), (fx - s * 22, HOP[1] + 20), (fx, HOP[1] - 20)], fill=STEEL))
    # hatch coaming and its stay
    cx_ = CX + s * TS[0]
    o.append(f'<path d="M{cx_} {DECK + 4} L{cx_} {DECK - 26} M{cx_ - s * 6} {DECK - 26} L{cx_ + s * 4} {DECK - 26}" stroke="{N}" stroke-width="3.4"></path>')
    o.append(poly([(cx_, DECK - 20), (cx_ + s * 16, DECK + 2), (cx_, DECK + 2)], fill=STEEL))
    # bilge keel
    bx, by = CX + s * (HB - R + R * math.cos(math.radians(45))), BASE - R + R * math.sin(math.radians(45))
    o.append(f'<path d="M{bx:.1f} {by:.1f} L{bx + s * 14:.1f} {by + 14:.1f}" stroke="{N}" stroke-width="4" stroke-linecap="round"></path>')
    # sheer strake: the top strake of the side shell, thicker
    o.append(f'<path d="M{CX + s * HB} {DECK} L{CX + s * HB} {DECK + 34}" stroke="{N}" stroke-width="6"></path>')
    return ''.join(o)


def double_bottom():
    o = [f'<rect x="{CX - HB + 4}" y="{TT}" width="{2 * HB - 8}" height="{BASE - TT}" fill="{FLOOR}"></rect>']
    for x in (300, 350, 440, 560, 650, 700):
        o.append(f'<ellipse cx="{x}" cy="{(TT + BASE) / 2:.0f}" rx="14" ry="8" fill="{TANK}" stroke="{STEEL}" stroke-width="1.4"></ellipse>')
    for x, w in ((CX, 3.4), (CX - 100, 2.4), (CX + 100, 2.4)):
        o.append(f'<path d="M{x} {TT} L{x} {BASE}" stroke="{N}" stroke-width="{w}"></path>')
    o.append(longis(CX - HB + R, BASE, CX - 8, BASE, 9, -1) + longis(CX + 8, BASE, CX + HB - R, BASE, 9, -1))
    o.append(longis(CX - HOP[0], TT, CX - 8, TT, 5, 1) + longis(CX + 8, TT, CX + HOP[0], TT, 5, 1))
    o.append(f'<path d="M{CX - HOP[0]} {TT} L{CX + HOP[0]} {TT}" stroke="{N}" stroke-width="3"></path>')
    o.append(f'<rect x="{CX - 30}" y="{BASE - 1}" width="60" height="6" fill="{N}"></rect>')
    return ''.join(o)


def svg():
    outline = hull_outline()
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in outline)
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         '<defs><linearGradient id="skyhull" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9DAE3"></stop><stop offset="1" stop-color="#EEF3F2"></stop></linearGradient>'
         '<linearGradient id="seahull" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F93A6"></stop><stop offset="1" stop-color="#2F5468"></stop></linearGradient></defs>',
         f'<rect x="0" y="0" width="1000" height="{WL}" fill="url(#skyhull)"></rect>',
         f'<rect x="0" y="{WL}" width="1000" height="{340 - WL}" fill="url(#seahull)"></rect>',
         # hull: inside is the hold, then the double bottom and the tanks on top of it
         f'<path d="{d} Z" fill="{HOLD}"></path>',
         f'<clipPath id="hchull"><path d="{d} Z"></path></clipPath><g clip-path="url(#hchull)">' + double_bottom() + '</g>',
         f'<path d="M{CX - HOP[0] - 20} {TT} Q{CX - 60} {TT - 60} {CX} {TT - 64} Q{CX + 60} {TT - 60} {CX + HOP[0] + 20} {TT} Z" fill="#8A6E4B" stroke="#6B5236" stroke-width="1.4"></path>'
         + ''.join(f'<circle cx="{CX + dx}" cy="{TT - dy}" r="2.2" fill="#6B5236"></circle>' for dx, dy in ((-90, 14), (-50, 30), (-10, 44), (30, 36), (70, 22), (110, 10), (-120, 6), (0, 20), (-40, 12), (50, 10))),
         half('L'), half('R'),
         # deck plating between the side and the coaming, with camber
         f'<path d="M{L} {DECK} L{CX - TS[0]} {DECK + 4} M{CX + TS[0]} {DECK + 4} L{RT} {DECK}" stroke="{N}" stroke-width="3.4"></path>',
         # shell plating
         f'<path d="{d}" fill="none" stroke="{N}" stroke-width="3.4" stroke-linejoin="round"></path>',
         # the shell below the waterline is painted red (antifouling)
         f'<path d="M{L} {WL} L{L} {BASE - R}" stroke="#9A3A1E" stroke-width="2" transform="translate(-3 0)"></path>'
         f'<path d="M{RT} {WL} L{RT} {BASE - R}" stroke="#9A3A1E" stroke-width="2" transform="translate(3 0)"></path>',
         # hatch cover on the coamings
         f'<path d="M{CX - TS[0] - 6} {DECK - 26} Q{CX} {DECK - 46} {CX + TS[0] + 6} {DECK - 26} Z" fill="{STEEL}" stroke="{N}" stroke-width="2"></path>',
         f'<path d="M{CX} {DECK - 36} L{CX} {DECK - 27}" stroke="{N}" stroke-width="1.4"></path>',
         # waterline mark
         f'<path d="M20 {WL} L{L - 10} {WL} M{RT + 10} {WL} L980 {WL}" stroke="#FFFFFF" stroke-width="1.6" stroke-dasharray="8 5"></path>',
         f'<text x="{RT + 18}" y="{WL - 6}" fill="#2F5468" font-family="Archivo, sans-serif" font-weight="700" font-size="13">waterline</text>',
         f'<text x="24" y="28" fill="{STEEL}" font-family="Archivo, sans-serif" font-weight="700" font-size="14" letter-spacing="1">MIDSHIP CROSS-SECTION</text>',
         f'<text x="{CX}" y="{(DECK + TT) / 2 - 20}" text-anchor="middle" fill="{STEEL}" font-family="Archivo, sans-serif" font-weight="700" font-size="16" letter-spacing="1">hold</text>',
         f'<text x="{L + 52}" y="{DECK + 20}" text-anchor="middle" fill="{STEEL}" font-family="Archivo, sans-serif" font-size="11">ballast</text>',
         f'<text x="{L + 50}" y="{TT - 8}" text-anchor="middle" fill="{STEEL}" font-family="Archivo, sans-serif" font-size="11">ballast</text>',
         '</svg>']
    s = ''.join(o)
    i = s.index('<rect x="0" y="0"')
    j = s.index('<path d="M20')       # sky, sea and the waterline marks stay put
    return s[:i] + s[i:i + s[i:].index('</rect>', s[i:].index('seahull')) + 7] + f'<g transform="translate(0 {-LIFT})">' + s[i + s[i:].index('</rect>', s[i:].index('seahull')) + 7:j] + '</g>' + s[j:]


# (n, x, y, w, h, balloon, name, purpose)
PARTS = [
    (1, 470, 312, 60, 22, (500, 328), 'Keel', 'The backbone of the ship: a thick, flat plate along the middle of the bottom, from bow to stern. The centre girder stands on it.'),
    (2, 280, 312, 180, 18, (400, 327), 'Bottom shell plating', 'The steel plates of the bottom, about 15 to 20 mm thick. Together with the deck, they carry most of the bending of the hull in waves.'),
    (3, 610, 294, 120, 26, (680, 307), 'Double bottom', 'A second, inner bottom about 1.5 to 2 metres above the outer one. If the ship runs aground, the inner bottom keeps the water out of the hold. The space between is used for ballast water and fuel.'),
    (4, 494, 290, 12, 24, (500, 297), 'Centre girder', 'A tall plate standing on the keel along the middle of the ship, inside the double bottom. It stiffens the bottom along its length.'),
    (5, 286, 294, 90, 26, (330, 307), 'Floor', 'An upright plate across the double bottom at every frame or every few frames. The oval lightening holes save weight and let people crawl through to inspect the tanks.'),
    (6, 400, 284, 90, 10, (440, 289), 'Tank top', 'The inner bottom plating, which is also the floor of the hold. In a bulk carrier it is extra thick, because grabs and heavy ore land on it.'),
    (7, 256, 236, 80, 52, (272, 252), 'Hopper tank', 'The sloping tank in the lower corner of the hold. The slope makes bulk cargo slide to the middle, under the hatch, where the grabs can reach it. It holds ballast water.'),
    (8, 230, 300, 32, 30, (244, 320), 'Bilge keel', 'A long fin along the turn of the bilge. It does not steer: it damps the rolling of the ship in a beam sea.'),
    (9, 744, 140, 14, 76, (751, 180), 'Side shell plating', 'The steel plates of the ship\'s side. Below the waterline they are painted with antifouling, so weed and barnacles do not grow on them.'),
    (10, 250, 132, 22, 86, (264, 175), 'Side frame', 'The ribs of the ship: upright stiffeners on the side shell inside the hold, about 0.8 m apart. Brackets at both ends join them to the tanks above and below.'),
    (11, 254, 56, 96, 60, (268, 102), 'Topside tank', 'The sloping tank under the deck at the side of the hatch. It holds ballast water high up, which helps a ship with heavy ore not to roll too quickly, and its slope keeps grain from shifting.'),
    (12, 742, 50, 16, 34, (750, 64), 'Sheer strake', 'The top row of side shell plates, where the side meets the deck. It is thicker than the rest, because the bending stress of the hull is highest at the deck edge.'),
    (13, 640, 42, 96, 12, (694, 48), 'Main deck', 'The uppermost continuous deck. With the bottom it forms the flanges of the hull girder, so it is made of thick plate and stiffened by longitudinals underneath.'),
    (14, 632, 20, 16, 34, (640, 36), 'Hatch coaming', 'The steel wall around the hatch opening, about 1.5 m high. It keeps seas off the hatch and carries the hatch cover.'),
    (15, 360, 6, 280, 22, (430, 22), 'Hatch cover', 'The steel lid on the hatch. It must be watertight; most bulk carriers have covers that fold or roll to the side.'),
    (16, 380, 120, 240, 150, (500, 200), 'Cargo hold', 'The space for the cargo: ore, coal, grain, fertiliser. A large bulk carrier has seven to nine holds in a row, divided by watertight bulkheads.'),
    (17, 664, 64, 76, 24, (722, 80), 'Longitudinals', 'Stiffeners running along the ship under the deck, on the bottom and in the tanks. Long ships are built this way, because longitudinals add to the strength of the hull girder.'),
    (18, 594, 292, 12, 22, (600, 300), 'Side girder', 'A plate like the centre girder, further out in the double bottom. It divides the double bottom into separate tanks.'),
    (19, 728, 294, 28, 28, (742, 309), 'Bilge', 'The rounded turn of the hull between the bottom and the side. Inside the ship, bilge also means the lowest part where water collects.'),
]


def entry():
    spots = ',\n'.join('  ' + json.dumps([n, 3, x, y - LIFT, w, h, p, [b[0], b[1] - LIFT]], ensure_ascii=False) for n, x, y, w, h, b, name, p in PARTS)
    return ("{ id: 'hull', group: 'struct', label: \"Hull structure\", title: \"Hull structure: midship section of a bulk carrier\", kicker: \"Ship structure\",\n"
            "  intro: \"A cut straight across the middle of a bulk carrier, looking forward. A steel hull is a long box girder: plates for the skin, and frames, longitudinals and girders inside that keep the plates from buckling.\",\n"
            "  facts: [[\"Ship\", \"Panamax bulk carrier\"], [\"Breadth\", \"32.2 m\"], [\"Depth\", \"18 m\"], [\"Plating\", \"12 to 20 mm steel\"]],\n"
            "  list: " + json.dumps([x[6] for x in PARTS], ensure_ascii=False) + ",\n"
            "  spots: [\n" + spots + "\n  ] }")


def check():
    pts = [(n, b) for n, x, y, w, h, b, *_ in PARTS]
    for i, (a, p) in enumerate(pts):
        for b, q in pts[i + 1:]:
            dd = math.hypot(p[0] - q[0], p[1] - q[1])
            if dd < 30:
                print('balloons too close', a, b, round(dd))
    for n, x, y, w, h, b, *_ in PARTS:
        if not (x <= b[0] <= x + w and y <= b[1] <= y + h):
            print('balloon outside its part', n)


if __name__ == '__main__':
    check()
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n<!--H:hull-->.*?<!--end H:hull-->', '', s, flags=re.S)
    m = re.search(r'<sc-if value="\{\{is\.pushboat\}\}".*?</sc-if>', s, re.S)
    s = s[:m.end()] + '\n<!--H:hull--><sc-if value="{{is.hull}}" hint-placeholder-val="{{ false }}">\n' + svg() + '\n</sc-if><!--end H:hull-->' + s[m.end():]
    s = re.sub(r'\n/\*H:hull\*/.*?/\*end H:hull\*/', '', s, flags=re.S)
    a = s.index("{ id: 'pushboat',")
    # the push boat entry ends where the SHIPS list closes or the next entry starts
    end = s.index('\n];', a)
    nxt = s.find('\n{ id:', a + 10)
    pos = nxt if 0 <= nxt < end else end
    s = s[:pos] + '\n/*H:hull*/,' + entry() + '/*end H:hull*/' + s[pos:]
    open(P, 'w', encoding='utf-8').write(s)
    print('hull section written')
