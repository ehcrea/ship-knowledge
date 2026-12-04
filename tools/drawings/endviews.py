import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys, json
PORT = 'The left-hand side of the ship when you look forward. At night it shows a red sidelight. Seen from ahead it is on your right; seen from astern, on your left.'
STBD = 'The right-hand side of the ship when you look forward. At night it shows a green sidelight. Seen from ahead it is on your left; seen from astern, on your right.'
sys.path.insert(0, _HERE)
from endkit import *  # noqa

VIEWS = {}   # sid -> {'F': View, 'R': View}


def capricorn():
    cx, wl, half, yd, yk = 500, 236, 91, 200, 312
    out = {}
    for face in ('front', 'rear'):
        v = View('cap' + face[0].upper(), face, wl)
        front = face == 'front'
        v.add(funnel(cx, 80, 46, 40))
        v.add(house(cx, yd, 150, 3, 33.3))
        v.add(wheelhouse(cx, 100, 140, 34, 94, front=front))
        v.add(rail(452, 548, 62, 7))
        v.add(f'<rect x="512" y="50" width="8" height="12" fill="{GREY}"></rect><circle cx="516" cy="48" r="5" fill="#F3F0E8" {S} stroke-width=".8"></circle>'
              f'<path d="M478 62 v-8 h8 v8" fill="{GREY}"></path><path d="M476 52 h12 l-2 -5 h-8 Z" fill="#FFF6C9" {S} stroke-width=".8"></path>')
        v.add(mast(cx, 62, 10, cross=50))
        if front:
            v.add(f'<rect x="430" y="176" width="140" height="24" fill="#2E5570" {S} stroke-width="1.2"></rect>'
                  f'<rect x="426" y="170" width="148" height="6" fill="{LGREY}" {S} stroke-width="1"></rect>')
            v.add(containers(cx, 170, 5, 2, 28, 29))
            v.add(f'<path d="M{cx-1.5} 200 V140 h3 V200 Z" fill="{GREY}"></path><circle cx="{cx}" cy="138" r="3.4" fill="#FFF6C9" {S} stroke-width=".8"></circle>')
            v.add(f'<path d="M416 200 V190 L500 184 L584 190 V200 Z" fill="{LGREY}" {S} stroke-width="1.2"></path>'
                  + ''.join(f'<line x1="{x}" y1="{190 - (6 if 470 < x < 530 else 2)}" x2="{x}" y2="200" stroke="#0B2233" stroke-opacity=".5"></line>' for x in range(428, 584, 16)))
            v.add(f'<rect x="454" y="197" width="92" height="3" fill="{GREY}"></rect><rect x="486" y="186" width="28" height="12" rx="2" fill="#6F7F89" {S} stroke-width="1"></rect>'
                  + ''.join(f'<circle cx="{x}" cy="191" r="7" fill="#8E9CA5" {S} stroke-width="1"></circle><circle cx="{x}" cy="191" r="2" fill="{N}"></circle>' for x in (466, 534)))
        else:
            # free-fall lifeboat on its stern ramp, MOB boat in a davit, provisions crane
            v.add(f'<g stroke="{GREY}" stroke-width="3"><line x1="482" y1="188" x2="482" y2="200"></line><line x1="518" y1="188" x2="518" y2="200"></line><line x1="474" y1="188" x2="526" y2="188"></line></g>')
            v.add(lifeboat_end(cx, 146, 44, davit=0))
            v.add(f'<path d="M424 200 V146 Q424 138 440 140" fill="none" stroke="{GREY}" stroke-width="3"></path><line x1="440" y1="140" x2="440" y2="156" stroke="{N}" stroke-width=".8"></line>')
            v.add(rib_end(440, 156, 30))
            v.add(f'<rect x="570" y="150" width="12" height="50" fill="#C9A34E" {S} stroke-width="1"></rect><rect x="566" y="144" width="20" height="10" fill="#C9A34E" {S} stroke-width="1"></rect>'
                  f'<line x1="576" y1="148" x2="640" y2="112" stroke="{N}" stroke-width="5"></line><line x1="576" y1="148" x2="640" y2="112" stroke="#E2B13C" stroke-width="2.6"></line>'
                  f'<line x1="640" y1="112" x2="640" y2="150" stroke="{N}" stroke-width=".8"></line><path d="M636 150 h8 l-2 5 h-4 Z" fill="{N}"></path>')
        v.add(hull(v, cx, yd, yk, half, 16))
        if front:
            v.add(bow_face(cx, yd, wl, yk, half, bulb=(284, 22)))
            v.add(tunnel(cx, 250, 56, 8))
            v.add(anchor(440, 214, .95), anchor(560, 214, .95, flip=True))
            v.add(bulwark(cx, yd, half, 10))
            v.add(foam_bow(cx, wl, half))
        else:
            v.add(transom(cx, yd, 230, half, 'CAPRICORN'))
            v.add(prop_end(cx, 278, 28))
            v.add(rudder_end(cx, 246, 314, 10))
            v.add(rail(409, 591, yd, 9))
            v.add(foam_stern(cx, wl, half))
            v.add(f'<circle cx="{cx}" cy="56" r="3" fill="#FFFFFF" {S} stroke-width=".8"></circle>')
        v.add(v.sides())
        # parts
        v.spot(8, 476, 36, 48, 26, dot=[cx, 46])
        v.spot(9, 494, 30, 12, 32, dot=[cx, 74])
        v.spot(10, 444, 14, 112, 22, dot=[556, 22])
        v.spot(11, 452, 54, 96, 12, dot=[462, 60])
        if front:
            v.spot(12, 406, 66, 188, 46, dot=[440, 92])
            v.spot(26, 430, 112, 140, 58, dot=[536, 141])
            v.spot(33, 492, 132, 16, 52, dot=[cx, 150])
            v.spot(28, 430, 176, 140, 10, dot=[442, 181])
            v.spot(34, 416, 184, 168, 16, dot=[574, 194])
            v.spot(35, 454, 184, 92, 16, dot=[cx, 192])
            v.spot(21, 409, 200, 182, 10, dot=[420, 206])
            v.spot(41, 409, 212, 46, 76, dot=[424, 232], ch=2, p=STBD)
            v.spot(40, 545, 212, 46, 76, dot=[576, 232], ch=2, p=PORT)
            v.spot(38, 444, 241, 112, 18, dot=[546, 250])
            v.spot(39, 478, 262, 44, 46, dot=[cx, 286])
        else:
            v.spot(12, 425, 66, 150, 80, dot=[560, 112])
            v.spot(6, 478, 144, 44, 42, dot=[cx, 168])
            v.spot(5, 420, 140, 40, 40, dot=[440, 172])
            v.spot(7, 564, 108, 80, 92, dot=[612, 128])
            v.spot(21, 409, 200, 182, 10, dot=[420, 206])
            v.spot(40, 409, 212, 46, 76, dot=[424, 250], ch=2, p=PORT)
            v.spot(41, 545, 212, 46, 76, dot=[576, 250], ch=2, p=STBD)
            v.spot(2, 470, 248, 60, 60, dot=[528, 300])
            v.spot(1, 494, 240, 12, 74, dot=[cx, 318])
        out[face] = v
    # remove duplicate 9 in rear (added once above)
    return out


VIEWS['capricorn'] = capricorn()


def stabilizer(cx, half, y, side):
    """Retractable fin stabilizer sticking out at the bilge, seen end-on (a thin foil)."""
    x0 = cx + side * (half - 6)
    x1 = cx + side * (half + 28)
    return (f'<path d="M{f(x0)} {f(y-3)} L{f(x1)} {f(y-2)} Q{f(x1+side*3)} {f(y)} {f(x1)} {f(y+2)} L{f(x0)} {f(y+3)} Z" fill="#6F7F89" {S} stroke-width=".9"></path>')


def bilge_keel(cx, half, y, side):
    x0 = cx + side * (half - 2)
    return f'<path d="M{f(x0)} {f(y)} L{f(x0+side*12)} {f(y+8)}" stroke="{N}" stroke-width="3" stroke-linecap="round"></path>'


def winch_drums(cx, y, r, gap):
    o = [f'<rect x="{f(cx-gap-r*1.4)}" y="{f(y+r-2)}" width="{f(2*gap+r*2.8)}" height="6" fill="{GREY}" {S} stroke-width=".8"></rect>']
    for x in (cx - gap, cx + gap):
        o.append(f'<rect x="{f(x-r*1.2)}" y="{f(y-r)}" width="{f(r*2.4)}" height="{f(2*r)}" rx="3" fill="#8E9CA5" {S} stroke-width="1"></rect>'
                 f'<path d="M{f(x-r*1.2)} {f(y-r*.4)} H{f(x+r*1.2)} M{f(x-r*1.2)} {f(y+r*.2)} H{f(x+r*1.2)}" stroke="#3B4650" stroke-width="1.6"></path>')
    o.append(f'<rect x="{f(cx-7)}" y="{f(y-r*.7)}" width="14" height="{f(r*1.6)}" rx="2" fill="#6F7F89" {S} stroke-width=".8"></rect>')
    return ''.join(o)


def raft(x, y, r=6):
    return (f'<rect x="{f(x-r)}" y="{f(y-r*1.8)}" width="{f(2*r)}" height="{f(r*3.6)}" rx="{f(r)}" fill="#F3F0E8" {S} stroke-width=".8"></rect>'
            f'<path d="M{f(x-r)} {f(y)} H{f(x+r)}" stroke="{N}" stroke-width=".8"></path>')


ROW11 = 'Rows run across the ship and are numbered from the centreline outwards: odd numbers to starboard, even numbers to port. Row 11 is the sixth row to starboard, the outermost here.'
ROW04 = 'Rows are numbered from the centreline outwards, odd to starboard and even to port. Row 04 is the second row to port of the centreline.'


def container():
    cx, wl, half, yd, yk = 500, 236, 120, 192, 314
    cw, chh, rows, tiers = 19, 21, 12, 4
    x0 = cx - rows * cw / 2
    top = yd - tiers * chh
    out = {}
    for face in ('front', 'rear'):
        front = face == 'front'
        v = View('con' + face[0].upper(), face, wl)
        stacks = containers(cx, yd, rows, tiers, cw, chh, seed=5)
        guides = (f'<g stroke="{GREY}" stroke-width="2">' + ''.join(f'<line x1="{f(x0+i*cw)}" y1="{yd}" x2="{f(x0+i*cw)}" y2="{f(top-4)}"></line>' for i in range(rows + 1))
                  + f'</g><rect x="{f(x0-3)}" y="{f(top-7)}" width="{f(rows*cw+6)}" height="4" fill="{GREY}" {S} stroke-width=".6"></rect>')
        labels = (f'<g font-family="Archivo, sans-serif" font-size="7" font-weight="700" fill="{N}" text-anchor="middle">'
                  + ''.join(f'<text x="{f(x0+i*cw+cw/2)}" y="{f(top-10)}">{lab}</text>' for i, lab in enumerate(
                      (['11', '09', '07', '05', '03', '01', '02', '04', '06', '08', '10', '12'] if front else ['12', '10', '08', '06', '04', '02', '01', '03', '05', '07', '09', '11'])))
                  + ''.join(f'<text x="{f(x0-10)}" y="{f(yd-t*chh-chh/2+2.5)}">{82+2*t}</text>' for t in range(tiers)) + '</g>')
        v.add(funnel(cx + 34, 44, 30, 30, band='#B8441A'))
        if front:
            v.add(house(cx, yd, 112, 5, 26))
            v.add(wheelhouse(cx, 62, 112, 26, 124, front=True))
            v.add(mast(cx, 32, 6, cross=40))
            v.add(stacks, guides, labels)
            v.add(f'<path d="M{cx-116} {yd} V170 L{cx} 160 L{cx+116} 170 V{yd} Z" fill="{LGREY}" {S} stroke-width="1.2"></path>'
                  + ''.join(f'<line x1="{x}" y1="{170 - (116 - abs(x-cx)) * 10 / 116:.1f}" x2="{x}" y2="{yd}" stroke="#0B2233" stroke-opacity=".45"></line>' for x in range(cx - 104, cx + 108, 16)))
        else:
            v.add(stacks, guides, labels)
            v.add(house(cx, yd, 112, 5, 26))
            v.add(wheelhouse(cx, 62, 112, 26, 124, front=False))
            v.add(mast(cx, 32, 6, cross=40))
        v.add(hull(v, cx, yd, yk, half, 18))
        if front:
            v.add(bow_face(cx, yd, wl, yk, half, bulb=(288, 24)))
            v.add(anchor(cx - 70, 208, 1.1), anchor(cx + 70, 208, 1.1, flip=True))
            v.add(bulwark(cx, yd, half, 8))
            v.add(foam_bow(cx, wl, half))
        else:
            v.add(transom(cx, yd, 232, half, 'NEDLLOYD EUROPA', 'ROTTERDAM'))
            v.add(prop_end(cx, 278, 32, blades=5))
            v.add(rudder_end(cx, 244, 316, 11))
            v.add(rail(cx - half + 4, cx + half - 4, yd, 8))
            v.add(foam_stern(cx, wl, half))
        v.add(v.sides())
        if front:
            v.spot(4, x0, top, rows * cw, tiers * chh, dot=[454, 120])
            v.spot(9, x0, top - 8, cw, tiers * chh + 8, dot=[x0 + cw / 2, top - 22], ch=9, p=ROW11)
            v.spot(10, x0 + 7 * cw, top - 8, cw, tiers * chh + 8, dot=[x0 + 7.5 * cw, top - 22], ch=9, p=ROW04)
            v.spot(18, x0 - 16, yd - 3 * chh, rows * cw + 16, chh, dot=[x0 + rows * cw + 14, yd - 2.5 * chh])
            v.spot(8, x0 + 3 * cw - 3, top - 6, 6, tiers * chh + 6, dot=[x0 + 3 * cw, top - 22])
            v.spot(21, cx - 116, 160, 232, 32, dot=[cx + 92, 180])
            v.spot(3, cx - 6, yd, 12, 66, dot=[cx, 214])
            v.spot(22, cx - 26, 262, 52, 52, dot=[cx, 290])
        else:
            v.spot(4, x0, top, 3 * cw, tiers * chh, dot=[x0 + 1.5 * cw, top + 12])
            v.spot(9, x0 + 11 * cw, top - 8, cw, tiers * chh + 8, dot=[x0 + 11.5 * cw, top - 22], ch=9, p=ROW11)
            v.spot(18, x0 - 16, yd - 3 * chh, 3 * cw + 16, chh, dot=[x0 - 12, yd - 3.5 * chh])
            v.spot(8, x0 + 9 * cw - 3, top - 6, 6, tiers * chh + 6, dot=[x0 + 9 * cw, top - 22])
            v.spot(2, cx - 34, 244, 68, 68, dot=[cx + 34, 300])
            v.spot(1, cx - 7, 240, 14, 78, dot=[cx, 320])
        out[face] = v
    return out


DOME1 = 'A white radome over the satellite antenna that gives passengers and crew internet at sea.'
DOME2 = 'The radome of the Inmarsat satellite antenna, for telephone, data and distress messages (GMDSS).'


def ferry():
    cx, wl, half, yd, yk = 500, 236, 112, 150, 306
    out = {}
    for face in ('front', 'rear'):
        front = face == 'front'
        sg = 1 if front else -1          # +1: port on the viewer's right
        v = View('fer' + face[0].upper(), face, wl)
        v.add(funnel(cx, 40, 92, 30, band='#1C3A4F', pipes=3))
        v.add(house(cx, yd, 200, 4, 22, wcols=14))
        if front:
            v.add(f'<rect x="{cx-100}" y="62" width="200" height="22" fill="{HOUSE}" {S} stroke-width="1.2"></rect>'
                  f'<rect x="{cx-94}" y="66" width="188" height="14" fill="#1C3A4F"></rect>'
                  + ''.join(f'<line x1="{x}" y1="66" x2="{x}" y2="80" stroke="#F3F0E8" stroke-width="1"></line>' for x in range(cx - 80, cx + 94, 16)))
        v.add(wheelhouse(cx, 62, 150, 22, 118, front=front))
        v.add(mast(cx, 36, 8, cross=46))
        v.add(dome(cx - 64 * sg, 36, 9), dome(cx + 64 * sg, 36, 7))
        for side in (-1, 1):
            v.add(lifeboat_end(cx + side * 112, 98, 26, davit=side))
        v.add(f'<rect x="{cx-sg*116-8}" y="128" width="16" height="18" rx="2" fill="#E07B2A" {S} stroke-width=".9"></rect>'
              f'<path d="M{cx-sg*116-4} 132 h8 M{cx-sg*116-4} 137 h8 M{cx-sg*116-4} 142 h8" stroke="#F3F0E8" stroke-width="1"></path>')
        rx = cx + sg * 118
        v.add(f'<path d="M{cx+sg*100} 150 V122 Q{cx+sg*100} 116 {rx} 116" fill="none" stroke="{GREY}" stroke-width="3"></path><line x1="{rx}" y1="116" x2="{rx}" y2="128" stroke="{N}" stroke-width=".8"></line>')
        v.add(rib_end(rx, 128, 24))
        v.add(hull(v, cx, yd, yk, half, 22))
        v.add(f'<g fill="#E9A23B" fill-opacity=".9">' + ''.join(f'<rect x="{x}" y="{y}" width="8" height="5"></rect>' for y in (164, 186) for x in (cx - half + 8, cx + half - 16)) + '</g>')
        for side in (-1, 1):
            v.add(stabilizer(cx, half, 284, side))
        if front:
            v.add(bow_face(cx, yd, wl, yk, half, bulb=(290, 22)))
            v.add(tunnel(cx, 246, 60, 8), tunnel(cx, 266, 54, 8))
            v.add(anchor(cx - 64, 168, 1.1), anchor(cx + 64, 168, 1.1, flip=True))
            v.add(bulwark(cx, yd, half, 10))
            v.add(foam_bow(cx, wl, half))
        else:
            v.add(transom(cx, yd, 232, half))
            v.add(f'<rect x="{cx-38}" y="156" width="76" height="22" fill="#5E6E79" {S} stroke-width="1.2"></rect>'
                  f'<rect x="{cx-70}" y="182" width="140" height="32" fill="#6F7F89" {S} stroke-width="1.4"></rect>'
                  + ''.join(f'<line x1="{x}" y1="184" x2="{x}" y2="212" stroke="#0B2233" stroke-opacity=".4"></line>' for x in range(cx - 60, cx + 70, 12))
                  + f'<rect x="{cx-70}" y="211" width="140" height="4" fill="#3B4650"></rect>'
                  + ''.join(f'<circle cx="{x}" cy="213" r="3" fill="#C9A34E" {S} stroke-width=".6"></circle>' for x in (cx - 56, cx - 18, cx + 18, cx + 56)))
            for side in (-1, 1):
                v.add(prop_end(cx + side * 42, 280, 24, rot=side * 20))
                v.add(rudder_end(cx + side * 42, 246, 312, 11))
                v.add(f'<rect x="{cx+side*42-5.5}" y="296" width="11" height="15" fill="#6F7F89" {S} stroke-width=".7"></rect>')
            v.add(rail(cx - half + 4, cx + half - 4, yd, 8))
            v.add(foam_stern(cx, wl, half))
        v.add(v.sides())
        v.spot(42, cx - 75, 40, 150, 22, dot=[cx - 44, 51])
        v.spot(40, cx - 46, 8, 92, 28, dot=[cx + 14, 26])
        v.spot(17, cx - 46, 8, 92, 32, dot=[cx - 32, 18])
        v.spot(38, cx - 64 * sg - 10, 18, 20, 18, dot=[cx - 64 * sg, 24], ch=13, p=DOME1)
        v.spot(39, cx + 64 * sg - 8, 20, 16, 16, dot=[cx + 64 * sg, 26], ch=13, p=DOME2)
        v.spot(15, cx - 126, 90, 28, 36, dot=[cx - 112, 112])
        v.spot(22, rx - 14, 114, 28, 30, dot=[rx + sg * 4, 150 - 2])
        v.spot(36, cx - sg * 116 - 9, 126, 18, 22, dot=[cx - sg * 116, 160])
        v.spot(26, cx + half - 8, 276, 40, 16, dot=[cx + half + 16, 300])
        if front:
            v.spot(29, cx - 100, 62, 200, 22, dot=[cx + 86, 73])
            v.spot(44, cx - half, 136, 2 * half, 18, dot=[cx + 90, 156])
            v.spot(45, cx - 76, 158, 24, 30, dot=[cx - 64, 192])
            v.spot(47, cx - 60, 236, 120, 40, dot=[cx + 46, 256])
            v.spot(46, cx - 24, 266, 48, 46, dot=[cx, 292])
        else:
            v.spot(21, cx - 100, 84, 200, 44, dot=[cx + 86, 117])
            v.spot(24, cx - 38, 156, 76, 22, dot=[cx, 167])
            v.spot(8, cx - 70, 182, 140, 33, dot=[cx + 40, 198])
            v.spot(12, cx - 70, 206, 140, 9, dot=[cx - 40, 222])
            v.spot(1, cx - 48, 244, 12, 70, dot=[cx - 42, 318])
            v.spot(2, cx + 18, 256, 48, 48, dot=[cx + 64, 300])
        out[face] = v
    return out


def tanker():
    cx, wl, half, yd, yk = 500, 236, 100, 188, 312
    out = {}
    for face in ('front', 'rear'):
        front = face == 'front'
        sg = 1 if front else -1
        v = View('tan' + face[0].upper(), face, wl)
        v.add(funnel(cx, 42, 40, 30, band='#B8441A'))
        v.add(house(cx, yd, 130, 5, 24))
        v.add(wheelhouse(cx, 68, 130, 26, 112, front=front))
        v.add(mast(cx - 30, 38, 12, cross=36))
        lb = cx - sg * 84
        v.add(lifeboat_end(lb, 106, 28, davit=-sg))
        cr = cx + sg * 70
        jib = cx + sg * 136
        if front:
            v.add(f'<g stroke="{GREY}" stroke-width="3">' + ''.join(f'<line x1="{x}" y1="{yd}" x2="{x}" y2="150"></line>' for x in (cx - 62, cx - 40, cx + 40, cx + 62)) + '</g>'
                  + ''.join(f'<rect x="{x-5}" y="142" width="10" height="9" rx="2" fill="#C2412B" {S} stroke-width=".8"></rect>' for x in (cx - 62, cx - 40, cx + 40, cx + 62)))
        v.add(f'<rect x="{cr-5}" y="120" width="10" height="{yd-120}" fill="#3B4650" {S} stroke-width="1"></rect><rect x="{cr-9}" y="114" width="18" height="10" fill="#3B4650" {S} stroke-width="1"></rect>'
              f'<line x1="{cr}" y1="118" x2="{jib}" y2="98" stroke="{N}" stroke-width="5"></line><line x1="{cr}" y1="118" x2="{jib}" y2="98" stroke="#4A5A66" stroke-width="2.6"></line>'
              f'<line x1="{jib}" y1="98" x2="{jib}" y2="134" stroke="{N}" stroke-width=".8"></line><path d="M{jib-4} 134 h8 l-2 5 h-4 Z" fill="{N}"></path>')
        v.add(hull(v, cx, yd, yk, half, 16))
        if front:
            v.add(f'<path d="M{cx-half} {yd} V{yd-12} L{cx} {yd-16} L{cx+half} {yd-12} V{yd} Z" fill="{HULL}" {S} stroke-width="1.2"></path>')
            v.add(winch_drums(cx, yd - 22, 7, 36))
            v.add(bow_face(cx, yd, wl, yk, half, bulb=(288, 22)))
            v.add(tunnel(cx, 254, 50, 8))
            v.add(anchor(cx - 58, 206, 1), anchor(cx + 58, 206, 1, flip=True))
            v.add(foam_bow(cx, wl, half))
        else:
            v.add(transom(cx, yd, 230, half, 'CHEMTRANS', 'MONROVIA'))
            v.add(prop_end(cx, 278, 30))
            v.add(rudder_end(cx, 244, 316, 12))
            v.add(rail(cx - half + 4, cx + half - 4, yd, 8))
            v.add(foam_stern(cx, wl, half))
        v.add(v.sides())
        v.spot(3, lb - 16, 92, 32, 40, dot=[lb, 140])
        v.spot(10, min(cr, jib) - 4, 94, abs(jib - cr) + 12, yd - 94, dot=[jib, 146])
        if front:
            v.spot(5, cx - 65, 140, 130, 24, dot=[cx + 30, 152])
            v.spot(8, cx - 68, 140, 34, 48, dot=[cx - 51, 128])
            v.spot(23, cx - half, 158, 2 * half, 30, dot=[cx, 168])
            v.spot(24, cx - 50, 244, 100, 20, dot=[cx + 40, 254])
            v.spot(25, cx - 24, 264, 48, 48, dot=[cx, 290])
        else:
            v.spot(1, cx - 32, 244, 64, 74, dot=[cx + 32, 300])
        out[face] = v
    return out


def ahts():
    cx, wl = 500, 236
    out = {}
    for face in ('front', 'rear'):
        front = face == 'front'
        sg = 1 if front else -1
        v = View('aht' + face[0].upper(), face, wl)
        half = 104
        yd = 168 if front else 200
        yk = 300
        # house forward: from the rear it rises behind the work deck
        hb = 168
        v.add(f'<rect x="{cx-86}" y="70" width="12" height="40" fill="{GREY}" {S} stroke-width="1"></rect><rect x="{cx+74}" y="70" width="12" height="40" fill="{GREY}" {S} stroke-width="1"></rect>')
        v.add(house(cx, hb, 190, 3, 24))
        v.add(wheelhouse(cx, 96, 196, 30, 104, front=True))
        v.add(mast(cx, 62, 20, cross=56))
        v.add(dome(cx + sg * 30, 62, 8))
        for side in (-1, 1):
            mx = cx + side * 74
            v.add(f'<rect x="{mx-6}" y="56" width="12" height="10" fill="{GREY}" {S} stroke-width=".8"></rect>'
                  f'<path d="M{mx-4} 56 L{mx+side*2} 46 L{mx+side*10} 44 L{mx+side*10} 49 L{mx+4} 56 Z" fill="#C2412B" {S} stroke-width=".8"></path>')
        for side in (-1, 1):
            v.add(raft(cx + side * 100, 124), raft(cx + side * 100, 142))
        mx = cx + sg * 120
        v.add(f'<path d="M{cx+sg*95} {hb} V112 Q{cx+sg*95} 104 {mx} 104" fill="none" stroke="{GREY}" stroke-width="3"></path><line x1="{mx}" y1="104" x2="{mx}" y2="118" stroke="{N}" stroke-width=".8"></line>')
        v.add(rib_end(mx, 118, 26))
        if not front:
            v.add(f'<rect x="{cx-half+2}" y="150" width="{2*half-4}" height="{yd-150}" fill="#2E5570" {S} stroke-width="1"></rect>')
            v.add(f'<circle cx="{cx}" cy="150" r="22" fill="#4A5A66" {S} stroke-width="1.2"></circle><circle cx="{cx}" cy="150" r="7" fill="#8E9CA5" {S} stroke-width="1"></circle>'
                  f'<rect x="{cx-30}" y="146" width="60" height="8" fill="#C9A34E" {S} stroke-width=".8"></rect>')
            v.add(winch_drums(cx, 182, 12, 46))
        v.add(hull(v, cx, yd, yk, half, 18, flare=8 if front else 0))
        if front:
            v.add(bulwark(cx, yd, half, 12, flare=8))
            v.add(bow_face(cx, yd, wl, yk, half))
            v.add(tunnel(cx, 240, 56, 8), tunnel(cx, 258, 52, 8))
            v.add(anchor(cx - 64, 190, 1), anchor(cx + 64, 190, 1, flip=True))
            v.add(f'<rect x="{cx-3}" y="{yk-2}" width="6" height="8" fill="{GREY}"></rect>' + nozzle_end(cx, yk + 12, 6) + prop_end(cx, yk + 12, 6))
            v.add(foam_bow(cx, wl, half))
        else:
            for side in (-1, 1):
                v.add(f'<rect x="{cx+side*(half-4)-(4 if side>0 else 0)}" y="168" width="4" height="{yd-168}" fill="{GREY}"></rect>')
            v.add(transom(cx, yd, 236, half, 'SUPPLIER'))
            v.add(tunnel(cx, 242, 48, 7))
            for side in (-1, 1):
                v.add(nozzle_end(cx + side * 46, 276, 18), prop_end(cx + side * 46, 276, 18, rot=side * 15))
                v.add(rudder_end(cx + side * 46, 254, 304, 8))
            v.add(f'<rect x="{cx-52}" y="{yd-16}" width="104" height="18" rx="9" fill="#C9A34E" {S} stroke-width="1.2"></rect>'
                  + ''.join(f'<line x1="{x}" y1="{yd-11}" x2="{x}" y2="{yd+5}" stroke="#7A5E22" stroke-width=".8"></line>' for x in range(cx - 40, cx + 44, 10)).replace(f'y1="{yd-11}" ', f'y1="{yd-15}" ').replace(f'y2="{yd+5}"', f'y2="{yd+1}"'))
            v.add(''.join(f'<rect x="{x-3}" y="{yd-30}" width="6" height="20" fill="#E2B13C" {S} stroke-width=".9"></rect>' for x in (cx - 24, cx + 24)))
            v.add(foam_stern(cx, wl, half))
        v.add(v.sides())
        v.spot(18, cx - 98, 66, 196, 30, dot=[cx - 60, 80])
        v.spot(20, cx - 56, 20, 112, 26, dot=[cx - 48, 28])
        v.spot(21, cx + sg * 30 - 10, 46, 20, 18, dot=[cx + sg * 30, 52])
        v.spot(19, cx - 86, 42, 24, 24, dot=[cx - 74, 40] if front else [cx - 82, 40])
        v.spot(14, cx - 108, 110, 16, 50, dot=[cx - 100, 160])
        v.spot(15, mx - 16, 102, 32, 34, dot=[mx, 138])
        if front:
            v.spot(23, cx - 78, 178, 28, 30, dot=[cx - 64, 214])
            v.spot(25, cx - 56, 230, 112, 38, dot=[cx + 46, 249])
            v.spot(24, cx - 16, yk, 32, 22, dot=[cx + 22, yk + 12])
        else:
            v.spot(16, cx - 24, 128, 48, 44, dot=[cx + 28, 140])
            v.spot(17, cx - 66, 168, 132, 26, dot=[cx - 72, 176])
            v.spot(2, cx - 30, yd - 32, 60, 22, dot=[cx, yd - 26])
            v.spot(1, cx - 52, yd - 16, 104, 18, dot=[cx + 62, yd - 6])
            v.spot(6, cx - 48, 234, 96, 16, dot=[cx, 236])
            v.spot(4, cx + 22, 254, 48, 48, dot=[cx + 70, 300])
        out[face] = v
    return out


POLE = 'A boom swung out over the starboard side. While fishing it spreads the nets and otter boards away from the hull; in port it is topped up against the mast.'


def fishing():
    cx, wl, half, yd, yk = 500, 236, 82, 184, 298
    out = {}
    for face in ('front', 'rear'):
        front = face == 'front'
        sg = 1 if front else -1
        v = View('fis' + face[0].upper(), face, wl)
        v.add(funnel(cx + sg * 30, 112, 22, 44, band='#B8441A', pipes=1))
        if not front:
            for side in (-1, 1):
                v.add(f'<line x1="{cx+side*64}" y1="{yd}" x2="{cx+side*190}" y2="96" stroke="{N}" stroke-width="5"></line><line x1="{cx+side*64}" y1="{yd}" x2="{cx+side*190}" y2="96" stroke="#C9A34E" stroke-width="3"></line>'
                      f'<line x1="{cx+side*190}" y1="96" x2="{cx+side*190}" y2="{wl}" stroke="{N}" stroke-width=".8"></line><path d="M{cx+side*186} {wl-4} h8 v6 h-8 Z" fill="{N}"></path>')
        v.add(house(cx, yd, 110, 2, 24))
        v.add(wheelhouse(cx, 136, 96, 26, 62, front=front))
        v.add(mast(cx, 106, 40, cross=34))
        if not front:
            v.add(f'<g fill="{GREY}" {S} stroke-width="1"><rect x="{cx-56}" y="104" width="8" height="{yd-104}"></rect><rect x="{cx+48}" y="104" width="8" height="{yd-104}"></rect>'
                  f'<rect x="{cx-60}" y="98" width="120" height="8"></rect></g>')
            v.add(f'<rect x="{cx-44}" y="140" width="88" height="30" rx="4" fill="#5E7F64" {S} stroke-width="1.2"></rect>'
                  + ''.join(f'<path d="M{x} 141 V169" stroke="#3F5A45" stroke-width="1.2"></path>' for x in range(cx - 38, cx + 44, 8))
                  + f'<rect x="{cx-48}" y="138" width="6" height="34" rx="2" fill="#4A5A66" {S} stroke-width=".8"></rect><rect x="{cx+42}" y="138" width="6" height="34" rx="2" fill="#4A5A66" {S} stroke-width=".8"></rect>')
            v.add(winch_drums(cx, 176, 6, 30))
        v.add(hull(v, cx, yd, yk, half, 20, dr=10))
        for side in (-1, 1):
            v.add(bilge_keel(cx, half - 10, 280, side))
        if front:
            v.add(f'<path d="M{cx-half} {yd} V{yd-14} L{cx} {yd-20} L{cx+half} {yd-14} V{yd} Z" fill="{HULL}" {S} stroke-width="1.2"></path>')
            v.add(bow_face(cx, yd, wl, yk, half))
            v.add(tunnel(cx, 252, 46, 7))
            v.add(anchor(cx - 44, 198, .85), anchor(cx + 44, 198, .85, flip=True))
            v.add(foam_bow(cx, wl, half))
        else:
            v.add(transom(cx, yd, 230, half, 'Z 575', 'ZEEBRUGGE'))
            v.add(nozzle_end(cx, 270, 18), prop_end(cx, 270, 18))
            v.add(rudder_end(cx, 248, 300, 9))
            v.add(rail(cx - half + 4, cx + half - 4, yd, 7))
            v.add(foam_stern(cx, wl, half))
        v.add(v.sides())
        v.spot(13, cx - 48, 110, 96, 26, dot=[cx - 36, 122])
        v.spot(34, cx - 6, 40, 12, 66, dot=[cx - sg * 14, 92])
        v.spot(35, cx - 34, 46, 68, 18, dot=[cx - sg * 26, 52])
        v.spot(11, cx + sg * 30 - 12, 64, 24, 46, dot=[cx + sg * 30, 76])
        v.spot(23, cx - half, yd, 2 * half, 12, dot=[cx - half + 8, yd + 6])
        v.spot(22, cx + half - 14, 276, 24, 16, dot=[cx + half + 12, 288])
        if front:
            v.spot(12, cx - 55, 136, 110, 26, dot=[cx + 40, 148])
            v.spot(30, cx - half, yd - 20, 2 * half, 20, dot=[cx + 56, yd - 10])
            v.spot(25, cx - 46, 244, 92, 16, dot=[cx + 34, 252])
        else:
            v.spot(10, cx - 44, 138, 88, 34, dot=[cx - 22, 155])
            v.spot(9, cx - 60, 96, 120, 88, dot=[cx + 52, 102])
            v.spot(27, cx - 40, 168, 80, 16, dot=[cx + 30, 176])
            v.spot(8, cx + 62, 92, 130, 96, dot=[cx + 160, 118], ch=3, p=POLE)
            v.spot(26, cx - 60, 196, 120, 26, dot=[cx - 50, 204])
            v.spot(2, cx - 24, 248, 48, 46, dot=[cx + 22, 290])
            v.spot(1, cx - 6, 244, 12, 58, dot=[cx, 306])
        out[face] = v
    return out


for _sid, _fn in (('container', container), ('ferry', ferry), ('tanker', tanker), ('ahts', ahts), ('fishing', fishing)):
    VIEWS[_sid] = _fn()


def emit():
    svgs, data = {}, {}
    for sid, faces in VIEWS.items():
        for face, v in faces.items():
            svgs[sid + ('F' if face == 'front' else 'R')] = v.svg()
        data[sid] = {face: v.spots for face, v in faces.items()}
    return svgs, data


if __name__ == '__main__':
    svgs, data = emit()
    json.dump({'svgs': svgs, 'data': data}, open(os.path.join(_HERE, 'out', 'views.json'), 'w'))
    print({k: len(v) for k, v in svgs.items()})
